"""SQLite cache for estimated market prices."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable

from services.path_utils import PRICE_CACHE_PATH


class PriceCache:
    def __init__(self, database_path: str | Path = PRICE_CACHE_PATH) -> None:
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS food_price_cache (
                    food_id INTEGER NOT NULL,
                    food_name TEXT NOT NULL,
                    city TEXT NOT NULL,
                    price_period TEXT NOT NULL,
                    estimated_price_idr INTEGER NOT NULL,
                    unit TEXT NOT NULL,
                    source TEXT NOT NULL,
                    confidence TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (food_id, city, price_period)
                )
                """
            )

    @staticmethod
    def current_period() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m")

    def get_many(self, food_ids: Iterable[int], city: str, price_period: str | None = None) -> Dict[int, Dict[str, Any]]:
        ids = sorted({int(food_id) for food_id in food_ids})
        if not ids:
            return {}
        period = price_period or self.current_period()
        placeholders = ",".join("?" for _ in ids)
        query = f"SELECT * FROM food_price_cache WHERE food_id IN ({placeholders}) AND city = ? AND price_period = ?"
        with self._connect() as connection:
            rows = connection.execute(query, [*ids, city.strip().casefold(), period]).fetchall()
        return {int(row["food_id"]): dict(row) for row in rows}

    def upsert_many(self, records: Iterable[Dict[str, Any]]) -> None:
        now = datetime.now(timezone.utc).isoformat()
        prepared = []
        for record in records:
            prepared.append(
                (
                    int(record["food_id"]),
                    str(record["food_name"]),
                    str(record["city"]).strip().casefold(),
                    str(record.get("price_period") or self.current_period()),
                    int(record["estimated_price_idr"]),
                    str(record.get("unit", "1 serving")),
                    str(record.get("source", "unknown")),
                    str(record.get("confidence", "medium")),
                    now,
                )
            )
        if not prepared:
            return
        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO food_price_cache (
                    food_id, food_name, city, price_period, estimated_price_idr,
                    unit, source, confidence, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(food_id, city, price_period) DO UPDATE SET
                    food_name = excluded.food_name,
                    estimated_price_idr = excluded.estimated_price_idr,
                    unit = excluded.unit,
                    source = excluded.source,
                    confidence = excluded.confidence,
                    updated_at = excluded.updated_at
                """,
                prepared,
            )

    def summary(self) -> Dict[str, Any]:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS total_records, MAX(updated_at) AS last_updated FROM food_price_cache"
            ).fetchone()
        return {"total_records": int(row["total_records"] or 0), "last_updated": row["last_updated"]}
