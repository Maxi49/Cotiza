from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware

from find_materials.connectors import ScraperOrchestrator
from find_materials.models import HealthResponse, Product, ScrapeRun, Store
from find_materials.storage import Database
from find_materials.stores import load_stores


def create_app(
    database_path: str | Path = "data/find_materials.sqlite",
    scraper: ScraperOrchestrator | None = None,
) -> FastAPI:
    app = FastAPI(title="Find Materials Backend", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Total-Count"],
    )
    db = Database(database_path)
    db.initialize()
    orchestrator = scraper or ScraperOrchestrator()

    @app.get("/health", response_model=HealthResponse)
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/stores", response_model=list[Store])
    async def stores() -> list[Store]:
        return load_stores()

    @app.post("/scrape/{store_id}", response_model=ScrapeRun)
    async def scrape_store(store_id: str) -> ScrapeRun:
        return await _run_scrape(db, orchestrator, store_id)

    @app.post("/scrape", response_model=list[ScrapeRun])
    async def scrape_all() -> list[ScrapeRun]:
        runs = []
        for store in load_stores():
            if store.enabled:
                runs.append(await _run_scrape(db, orchestrator, store.id))
        return runs

    @app.get("/products", response_model=list[Product])
    async def products(
        response: Response,
        query: str | None = None,
        store_id: str | None = None,
        store_ids: list[str] = Query(default=[]),
        stock_status: str | None = None,
        sort_by: str | None = None,
        price_min: float | None = Query(default=None, ge=0),
        price_max: float | None = Query(default=None, ge=0),
        limit: int = Query(default=48, ge=1, le=200),
        offset: int = Query(default=0, ge=0),
    ) -> list[Product]:
        effective_store_ids = store_ids if store_ids else None
        items = db.list_products(
            query=query, store_id=store_id, store_ids=effective_store_ids,
            stock_status=stock_status, sort_by=sort_by,
            price_min=price_min, price_max=price_max,
            limit=limit, offset=offset,
        )
        total = db.count_products(
            query=query, store_id=store_id, store_ids=effective_store_ids,
            stock_status=stock_status, price_min=price_min, price_max=price_max,
        )
        response.headers["X-Total-Count"] = str(total)
        return items

    @app.get("/products/{product_id}", response_model=Product)
    async def get_product(product_id: str) -> Product:
        product = db.get_product(product_id)
        if not product:
            raise HTTPException(status_code=404, detail="product not found")
        return product

    @app.get("/runs/{run_id}", response_model=ScrapeRun)
    async def get_run(run_id: str) -> ScrapeRun:
        run = db.get_run(run_id)
        if not run:
            raise HTTPException(status_code=404, detail="run not found")
        return run

    return app


async def _run_scrape(db: Database, scraper: ScraperOrchestrator, store_id: str) -> ScrapeRun:
    started = datetime.now(UTC)
    run = ScrapeRun(run_id=str(uuid4()), store_id=store_id, status="partial", started_at=started)
    try:
        products, warnings = await scraper.scrape_store(store_id)
        db.upsert_products(products)
        run.product_count = len(products)
        run.warnings = warnings
        run.status = "completed" if not warnings else "partial"
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        run.status = "failed"
        run.errors = [str(exc)]
    finally:
        run.finished_at = datetime.now(UTC)
        db.save_run(run)
    return run
