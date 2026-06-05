from __future__ import annotations

import json
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path

from find_materials.models import Product, ScrapeRun


class Database:
    def __init__(self, path: str | Path = "data/find_materials.sqlite"):
        self.path = Path(path)

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS products (
                    id TEXT NOT NULL,
                    store_id TEXT NOT NULL,
                    external_id TEXT,
                    name TEXT NOT NULL,
                    sku TEXT,
                    brand TEXT,
                    category TEXT,
                    price REAL,
                    currency TEXT NOT NULL,
                    stock_status TEXT NOT NULL,
                    stock_quantity INTEGER,
                    image_url TEXT,
                    source_url TEXT NOT NULL,
                    scraped_at TEXT NOT NULL,
                    PRIMARY KEY (store_id, source_url)
                );

                CREATE TABLE IF NOT EXISTS scrape_runs (
                    run_id TEXT PRIMARY KEY,
                    store_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    finished_at TEXT,
                    product_count INTEGER NOT NULL,
                    warnings TEXT NOT NULL,
                    errors TEXT NOT NULL
                );
                """
            )

    def upsert_products(self, products: list[Product]) -> None:
        if not products:
            return
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO products (
                    id, store_id, external_id, name, sku, brand, category, price,
                    currency, stock_status, stock_quantity, image_url, source_url, scraped_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(store_id, source_url) DO UPDATE SET
                    external_id=excluded.external_id,
                    name=excluded.name,
                    sku=excluded.sku,
                    brand=excluded.brand,
                    category=excluded.category,
                    price=excluded.price,
                    currency=excluded.currency,
                    stock_status=excluded.stock_status,
                    stock_quantity=excluded.stock_quantity,
                    image_url=excluded.image_url,
                    scraped_at=excluded.scraped_at
                """,
                [_product_row(product) for product in products],
            )

    def list_products(
        self,
        query: str | None = None,
        store_id: str | None = None,
        store_ids: list[str] | None = None,
        stock_status: str | None = None,
        sort_by: str | None = None,
        price_min: float | None = None,
        price_max: float | None = None,
        limit: int = 48,
        offset: int = 0,
    ) -> list[Product]:
        where, params = _build_where(query, store_id, store_ids, stock_status, price_min, price_max)
        order = _sort_clause(sort_by)
        params.extend([limit, offset])
        with self._connect() as conn:
            rows = conn.execute(
                f"SELECT * FROM products {where} ORDER BY {order} LIMIT ? OFFSET ?",
                params,
            ).fetchall()
        return [_product_from_row(row) for row in rows]

    def count_products(
        self,
        query: str | None = None,
        store_id: str | None = None,
        store_ids: list[str] | None = None,
        stock_status: str | None = None,
        price_min: float | None = None,
        price_max: float | None = None,
    ) -> int:
        where, params = _build_where(query, store_id, store_ids, stock_status, price_min, price_max)
        with self._connect() as conn:
            return conn.execute(f"SELECT COUNT(*) FROM products {where}", params).fetchone()[0]

    def save_run(self, run: ScrapeRun) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO scrape_runs (
                    run_id, store_id, status, started_at, finished_at,
                    product_count, warnings, errors
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(run_id) DO UPDATE SET
                    status=excluded.status,
                    finished_at=excluded.finished_at,
                    product_count=excluded.product_count,
                    warnings=excluded.warnings,
                    errors=excluded.errors
                """,
                (
                    run.run_id,
                    run.store_id,
                    run.status,
                    run.started_at.isoformat(),
                    run.finished_at.isoformat() if run.finished_at else None,
                    run.product_count,
                    json.dumps(run.warnings),
                    json.dumps(run.errors),
                ),
            )

    def get_product(self, product_id: str) -> Product | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM products WHERE id = ?", (product_id,)
            ).fetchone()
        return _product_from_row(row) if row else None

    def get_run(self, run_id: str) -> ScrapeRun | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM scrape_runs WHERE run_id = ?", (run_id,)).fetchone()
        return _run_from_row(row) if row else None

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.create_function("nrm", 1, _normalize_text)
        return conn


def _normalize_text(text: str | None) -> str | None:
    if text is None:
        return None
    return "".join(
        c for c in unicodedata.normalize("NFD", text.lower())
        if unicodedata.category(c) != "Mn"
    )


def _build_where(
    query: str | None,
    store_id: str | None,
    store_ids: list[str] | None,
    stock_status: str | None,
    price_min: float | None = None,
    price_max: float | None = None,
) -> tuple[str, list[object]]:
    clauses: list[str] = []
    params: list[object] = []
    if query:
        clauses.append("(nrm(name) LIKE ? OR nrm(COALESCE(sku, '')) LIKE ?)")
        normalized = _normalize_text(query)
        params.extend([f"%{normalized}%", f"%{normalized}%"])
    if store_id:
        clauses.append("store_id = ?")
        params.append(store_id)
    elif store_ids:
        placeholders = ",".join("?" * len(store_ids))
        clauses.append(f"store_id IN ({placeholders})")
        params.extend(store_ids)
    if stock_status:
        clauses.append("stock_status = ?")
        params.append(stock_status)
    if price_min is not None:
        clauses.append("price >= ?")
        params.append(price_min)
    if price_max is not None:
        clauses.append("price <= ?")
        params.append(price_max)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where, params


def _sort_clause(sort_by: str | None) -> str:
    return {
        "price_asc": "price ASC NULLS LAST",
        "price_desc": "price DESC NULLS LAST",
        "name_asc": "LOWER(name) ASC",
    }.get(sort_by or "", "scraped_at DESC")


def _product_row(product: Product) -> tuple[object, ...]:
    return (
        product.id,
        product.store_id,
        product.external_id,
        product.name,
        product.sku,
        product.brand,
        product.category,
        product.price,
        product.currency,
        product.stock_status,
        product.stock_quantity,
        product.image_url,
        product.source_url,
        product.scraped_at.isoformat(),
    )


def _product_from_row(row: sqlite3.Row) -> Product:
    return Product(
        id=row["id"],
        store_id=row["store_id"],
        external_id=row["external_id"],
        name=row["name"],
        sku=row["sku"],
        brand=row["brand"],
        category=row["category"],
        price=row["price"],
        currency=row["currency"],
        stock_status=row["stock_status"],
        stock_quantity=row["stock_quantity"],
        image_url=row["image_url"],
        source_url=row["source_url"],
        scraped_at=datetime.fromisoformat(row["scraped_at"]),
    )


def _run_from_row(row: sqlite3.Row) -> ScrapeRun:
    return ScrapeRun(
        run_id=row["run_id"],
        store_id=row["store_id"],
        status=row["status"],
        started_at=datetime.fromisoformat(row["started_at"]),
        finished_at=datetime.fromisoformat(row["finished_at"]) if row["finished_at"] else None,
        product_count=row["product_count"],
        warnings=json.loads(row["warnings"]),
        errors=json.loads(row["errors"]),
    )
