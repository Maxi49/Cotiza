from __future__ import annotations

import argparse
import asyncio
import json

import uvicorn

from find_materials.api import _run_scrape, create_app
from find_materials.connectors import ScraperOrchestrator
from find_materials.diagnostics import diagnose_stores
from find_materials.storage import Database
from find_materials.stores import load_stores


def main() -> None:
    parser = argparse.ArgumentParser(prog="find-materials")
    parser.add_argument("--database", default="data/find_materials.sqlite")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scrape = subparsers.add_parser("scrape", help="Run a scrape and persist results.")
    scrape.add_argument("--store", required=True, help="Store id, for example polo_positivo.")

    diagnose = subparsers.add_parser("diagnose", help="Fetch robots and seed URLs for response diagnostics.")
    diagnose.add_argument("--store", help="Optional store id. If omitted, all stores are diagnosed.")

    serve = subparsers.add_parser("serve", help="Start the FastAPI backend.")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)

    args = parser.parse_args()
    if args.command == "scrape":
        run = asyncio.run(_scrape_command(args.database, args.store))
        print(json.dumps(run.model_dump(mode="json"), indent=2, ensure_ascii=False))
    elif args.command == "diagnose":
        report = asyncio.run(_diagnose_command(args.store))
        print(json.dumps({key: value.model_dump(mode="json") for key, value in report.items()}, indent=2, ensure_ascii=False))
    elif args.command == "serve":
        import logging
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
        app = create_app(database_path=args.database)
        uvicorn.run(app, host=args.host, port=args.port)


async def _scrape_command(database_path: str, store_id: str):
    db = Database(database_path)
    db.initialize()
    scraper = ScraperOrchestrator()
    return await _run_scrape(db, scraper, store_id)


async def _diagnose_command(store_id: str | None):
    stores = load_stores()
    if store_id:
        stores = [store for store in stores if store.id == store_id]
        if not stores:
            raise SystemExit(f"Unknown store id: {store_id}")
    return await diagnose_stores(stores)


if __name__ == "__main__":
    main()
