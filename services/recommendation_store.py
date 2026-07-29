"""SQLite persistence for generated recommendations."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from services.path_utils import RUNTIME_DIR


class RecommendationStore:
    def __init__(self, database_path: str | Path | None = None) -> None:
        self.database_path = Path(database_path) if database_path else RUNTIME_DIR / "recommendations.sqlite3"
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
                CREATE TABLE IF NOT EXISTS recommendations (
                    recommendation_id TEXT PRIMARY KEY,
                    generated_at TEXT NOT NULL,
                    city TEXT NOT NULL,
                    goal TEXT NOT NULL,
                    total_calories REAL NOT NULL,
                    total_protein REAL NOT NULL,
                    total_price_idr INTEGER NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )

    def save(self, recommendation: Dict[str, Any]) -> None:
        totals = recommendation.get("totals", {})
        nutrition = recommendation.get("nutrition_summary", {})
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO recommendations (
                    recommendation_id, generated_at, city, goal,
                    total_calories, total_protein, total_price_idr, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(recommendation_id) DO UPDATE SET
                    generated_at = excluded.generated_at,
                    city = excluded.city,
                    goal = excluded.goal,
                    total_calories = excluded.total_calories,
                    total_protein = excluded.total_protein,
                    total_price_idr = excluded.total_price_idr,
                    payload_json = excluded.payload_json
                """,
                (
                    recommendation["recommendation_id"],
                    recommendation["generated_at"],
                    recommendation.get("budget", {}).get("city", "Indonesia"),
                    nutrition.get("user", {}).get("goal", "unknown"),
                    float(totals.get("calories", 0.0)),
                    float(totals.get("protein", 0.0)),
                    int(round(float(totals.get("price_idr", 0.0)))),
                    json.dumps(recommendation, ensure_ascii=False),
                ),
            )

    def get(self, recommendation_id: str) -> Dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload_json FROM recommendations WHERE recommendation_id = ?",
                (recommendation_id,),
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    def latest(self) -> Dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload_json FROM recommendations ORDER BY generated_at DESC LIMIT 1"
            ).fetchone()
        return json.loads(row["payload_json"]) if row else None

    def list_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT recommendation_id, generated_at, city, goal,
                       total_calories, total_protein, total_price_idr
                FROM recommendations
                ORDER BY generated_at DESC
                LIMIT ?
                """,
                (max(1, min(int(limit), 100)),),
            ).fetchall()
        return [dict(row) for row in rows]
