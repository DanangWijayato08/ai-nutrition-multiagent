"""Hybrid food retriever with Chroma and deterministic spreadsheet fallback."""

from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List

from rag.loader import FoodDataLoader
from services.food_utils import health_score, infer_food_category, normalize_name

ANIMAL_KEYWORDS = ("ayam", "ikan", "daging", "udang", "sapi", "kambing", "kerbau", "babi", "bebek", "itik", "cumi", "kepiting", "kerang")


class FoodRetriever:
    def __init__(self, use_vector_db: bool | None = None) -> None:
        configured = os.getenv("USE_VECTOR_DB", "true").strip().casefold() in {"1", "true", "yes", "on"}
        self.use_vector_db = configured if use_vector_db is None else bool(use_vector_db)
        self.records = FoodDataLoader().load_records(healthy_only=True)
        self._vectorstore = None
        self.vector_error: str | None = None

    def _load_vectorstore(self):
        if self._vectorstore is not None or not self.use_vector_db:
            return self._vectorstore
        try:
            from rag.vectorstore import FoodVectorStore

            self._vectorstore = FoodVectorStore().load_vectorstore()
        except Exception as exc:
            self.vector_error = str(exc)
            self._vectorstore = False
        return self._vectorstore if self._vectorstore is not False else None

    @staticmethod
    def _excluded(food: Dict[str, Any], excluded_terms: Iterable[str]) -> bool:
        name = normalize_name(food.get("name", ""))
        return any(term and normalize_name(term) in name for term in excluded_terms)

    def _local_rank(
        self,
        query: str,
        k: int,
        goal: str,
        diet_type: str,
        excluded_terms: Iterable[str],
    ) -> List[Dict[str, Any]]:
        tokens = {token for token in re.findall(r"[a-zA-ZÀ-ÿ]+", query.casefold()) if len(token) > 2}
        scored: list[tuple[float, Dict[str, Any]]] = []
        for food in self.records:
            if self._excluded(food, excluded_terms):
                continue
            name = normalize_name(food["name"])
            if diet_type == "vegetarian" and any(word in name for word in ANIMAL_KEYWORDS):
                continue
            lexical = sum(8.0 for token in tokens if token in name)
            category = infer_food_category(food)
            diversity_bonus = {"protein": 5.0, "carbohydrate": 3.0, "vegetable": 6.0, "fruit": 5.0}.get(category, 0.0)
            score = health_score(food, goal) + lexical + diversity_bonus
            scored.append((score, food))
        scored.sort(key=lambda item: item[0], reverse=True)

        # Preserve diversity instead of returning only high-protein items.
        selected: list[Dict[str, Any]] = []
        category_counts: dict[str, int] = {}
        for _, food in scored:
            category = infer_food_category(food)
            cap = 6 if category == "protein" else 4
            if category_counts.get(category, 0) >= cap:
                continue
            selected.append(dict(food))
            category_counts[category] = category_counts.get(category, 0) + 1
            if len(selected) >= k:
                break
        return selected

    def _vector_rank(self, query: str, k: int) -> List[Dict[str, Any]]:
        vectorstore = self._load_vectorstore()
        if vectorstore is None:
            return []
        try:
            documents = vectorstore.similarity_search(query=query, k=max(k, 10))
        except Exception as exc:
            self.vector_error = str(exc)
            return []
        results = []
        for document in documents:
            metadata = dict(getattr(document, "metadata", {}) or {})
            if metadata.get("id") is None:
                continue
            metadata["id"] = int(metadata["id"])
            metadata["calories"] = float(metadata.get("calories", 0.0))
            metadata["proteins"] = float(metadata.get("proteins", 0.0))
            metadata["fat"] = float(metadata.get("fat", 0.0))
            metadata["carbohydrate"] = float(metadata.get("carbohydrate", 0.0))
            metadata["category"] = infer_food_category(metadata)
            results.append(metadata)
        return results

    def retrieve(
        self,
        query: str,
        k: int = 20,
        goal: str = "weight_maintenance",
        diet_type: str = "no_restriction",
        excluded_terms: Iterable[str] = (),
    ) -> List[Dict[str, Any]]:
        if not str(query).strip():
            raise ValueError("Query cannot be empty.")
        k = max(8, min(int(k), 30))
        local = self._local_rank(query, k * 2, goal, diet_type, excluded_terms)
        vector = self._vector_rank(query, k * 2)

        merged: list[Dict[str, Any]] = []
        seen: set[int] = set()
        for food in [*vector, *local]:
            food_id = int(food["id"])
            if food_id in seen or self._excluded(food, excluded_terms):
                continue
            if diet_type == "vegetarian" and any(
                word in normalize_name(food["name"])
                for word in ANIMAL_KEYWORDS
            ):
                continue
            food = dict(food)
            food["category"] = infer_food_category(food)
            merged.append(food)
            seen.add(food_id)
            if len(merged) >= k:
                break
        return merged

    def retrieve_with_scores(self, query: str, k: int = 10):
        return [(food, health_score(food)) for food in self.retrieve(query, k=k)]
