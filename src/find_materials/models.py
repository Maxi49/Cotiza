from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl

StockStatus = Literal["in_stock", "out_of_stock", "unknown", "quote_only"]
RunStatus = Literal["completed", "failed", "partial"]


class Store(BaseModel):
    id: str
    name: str
    base_url: str
    platform: str
    scrape_mode: Literal["catalog", "quote_only"]
    enabled: bool = True
    logo_url: str | None = None
    seed_urls: list[str] = Field(default_factory=list)


class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    store_id: str
    external_id: str | None = None
    name: str
    sku: str | None = None
    brand: str | None = None
    category: str | None = None
    price: float | None = None
    currency: str = "ARS"
    stock_status: StockStatus = "unknown"
    stock_quantity: int | None = None
    image_url: str | None = None
    source_url: str
    scraped_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ScrapeRun(BaseModel):
    run_id: str
    store_id: str
    status: RunStatus
    started_at: datetime
    finished_at: datetime | None = None
    product_count: int = 0
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: Literal["ok"]
