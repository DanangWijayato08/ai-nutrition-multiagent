"""Offline regression test: no Gemini key and no vector model required."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agents.supervisor_agent import SupervisorAgent  # noqa: E402
from services.price_cache import PriceCache  # noqa: E402
from services.recommendation_store import RecommendationStore  # noqa: E402

# Override after imports so python-dotenv's load_dotenv(override=True) does not restore .env values.
os.environ["GEMINI_API_KEY"] = ""
os.environ["USE_VECTOR_DB"] = "false"


class OfflineWorkflowTest(unittest.TestCase):
    def test_recommendation_survives_without_gemini(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
            supervisor = SupervisorAgent()
            supervisor.price_agent.cache = PriceCache(Path(directory) / "prices.sqlite3")
            supervisor.store = RecommendationStore(Path(directory) / "recommendations.sqlite3")

            result = supervisor.get_recommendation(
                user_data={
                    "gender": "male",
                    "age": 25,
                    "height": 170,
                    "weight": 65,
                    "activity_level": "moderate",
                    "goal": "weight_loss",
                },
                preferences={
                    "daily_budget_idr": 60_000,
                    "city": "Surabaya",
                    "diet_type": "no_restriction",
                    "allergies": [],
                    "disliked_foods": [],
                },
            )

            self.assertIn(result["evaluation"]["status"], {"PASS", "REVIEW"})
            self.assertEqual(set(result["meals"]), {"breakfast", "lunch", "dinner", "snack"})
            self.assertGreater(result["totals"]["calories"], 0)
            self.assertGreater(result["totals"]["price_idr"], 0)
            self.assertIn(
                result["meta"]["meal_generation"]["generation_source"],
                {"fallback_no_api", "fallback_after_error", "gemini"},
            )


if __name__ == "__main__":
    unittest.main()
