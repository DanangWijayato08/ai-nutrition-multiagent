"""Food Retrieval Agent using hybrid RAG with spreadsheet fallback."""

from __future__ import annotations

from typing import Any, Dict, List

from rag.retriever import FoodRetriever


class FoodRetrievalAgent:
    def __init__(self) -> None:
        self.retriever = FoodRetriever()

    @staticmethod
    def build_query(nutrition_summary: Dict[str, Any], preferences: Dict[str, Any] | None = None) -> str:
        preferences = preferences or {}
        user = nutrition_summary["user"]
        return (
            f"balanced Indonesian foods for {user['goal']} with high protein, "
            f"target {nutrition_summary['target_calories']:.0f} kcal and "
            f"{nutrition_summary['protein_target']:.0f} g protein; "
            f"diet type {preferences.get('diet_type', 'no_restriction')}"
        )

    def retrieve_foods(
        self,
        nutrition_summary: Dict[str, Any],
        preferences: Dict[str, Any] | None = None,
        k: int = 20,
    ) -> List[Dict[str, Any]]:
        preferences = preferences or {}
        excluded = [
            *preferences.get("allergies", []),
            *preferences.get("disliked_foods", []),
        ]
        return self.retriever.retrieve(
            query=self.build_query(nutrition_summary, preferences),
            k=k,
            goal=nutrition_summary["user"]["goal"],
            diet_type=preferences.get("diet_type", "no_restriction"),
            excluded_terms=excluded,
        )

    def get_foods(self, nutrition_summary: Dict[str, Any], preferences: Dict[str, Any] | None = None, k: int = 20):
        return self.retrieve_foods(nutrition_summary, preferences, k)
