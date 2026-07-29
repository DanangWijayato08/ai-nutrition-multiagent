"""Batch Price Estimation Agent with monthly SQLite caching."""

from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List

from services.food_utils import heuristic_price_idr
from services.gemini_service import GeminiService
from services.price_cache import PriceCache
from services.prompt_loader import PromptLoader

PRICE_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "prices": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "food_id": {"type": "integer"},
                    "estimated_price_idr": {"type": "integer"},
                    "unit": {"type": "string"},
                    "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "required": ["food_id", "estimated_price_idr", "unit", "confidence"],
            },
        }
    },
    "required": ["prices"],
}


class PriceEstimationAgent:
    def __init__(self, gemini_service: GeminiService | None = None, cache: PriceCache | None = None) -> None:
        self.gemini = gemini_service or GeminiService()
        self.cache = cache or PriceCache()
        self.system_prompt = PromptLoader().load("price_estimation_prompt.md")

    @staticmethod
    def _unique_foods(items: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        unique: Dict[int, Dict[str, Any]] = {}
        for item in items:
            food_id = int(item["food_id"])
            unique[food_id] = {
                "id": food_id,
                "name": item["food_name"],
                "calories": item.get("estimated_calories", 0.0) / max(float(item.get("portion_multiplier", 1.0)), 0.01),
                "protein": item.get("estimated_protein", 0.0) / max(float(item.get("portion_multiplier", 1.0)), 0.01),
            }
        return list(unique.values())

    def _fallback_records(self, foods: Iterable[Dict[str, Any]], city: str) -> List[Dict[str, Any]]:
        period = self.cache.current_period()
        return [
            {
                "food_id": int(food["id"]),
                "food_name": str(food["name"]),
                "city": city,
                "price_period": period,
                "estimated_price_idr": heuristic_price_idr(food, city),
                "unit": "1 serving",
                "source": "fallback_heuristic",
                "confidence": "low",
            }
            for food in foods
        ]

    def estimate_prices(self, items: List[Dict[str, Any]], city: str = "Indonesia") -> Dict[str, Any]:
        city = city.strip() or "Indonesia"
        foods = self._unique_foods(items)
        cached = self.cache.get_many((food["id"] for food in foods), city)
        missing = [food for food in foods if int(food["id"]) not in cached]
        generated_records: List[Dict[str, Any]] = []
        generation_meta: Dict[str, Any] = {"generation_source": "cache_only"}

        if missing:
            fallback = {"prices": [
                {
                    "food_id": int(record["food_id"]),
                    "estimated_price_idr": int(record["estimated_price_idr"]),
                    "unit": record["unit"],
                    "confidence": record["confidence"],
                }
                for record in self._fallback_records(missing, city)
            ]}
            prompt_payload = {"city": city, "period": self.cache.current_period(), "foods": missing}
            response = self.gemini.generate_json_response(
                system_prompt=self.system_prompt,
                user_prompt=json.dumps(prompt_payload, ensure_ascii=False, separators=(",", ":")),
                response_schema=PRICE_SCHEMA,
                temperature=0.0,
                max_output_tokens=1536,
                fallback=fallback,
            )
            generation_meta = response.get("_meta", {})
            by_food = {int(food["id"]): food for food in missing}
            for estimated in response.get("prices", []):
                try:
                    food_id = int(estimated["food_id"])
                    price = int(estimated["estimated_price_idr"])
                except (KeyError, TypeError, ValueError):
                    continue
                if food_id not in by_food or not 1_000 <= price <= 500_000:
                    continue
                source = "gemini" if generation_meta.get("generation_source") == "gemini" else "fallback_heuristic"
                generated_records.append(
                    {
                        "food_id": food_id,
                        "food_name": by_food[food_id]["name"],
                        "city": city,
                        "price_period": self.cache.current_period(),
                        "estimated_price_idr": price,
                        "unit": str(estimated.get("unit", "1 serving")),
                        "source": source,
                        "confidence": str(estimated.get("confidence", "medium")),
                    }
                )

            generated_ids = {record["food_id"] for record in generated_records}
            generated_records.extend(
                record for record in self._fallback_records(missing, city)
                if record["food_id"] not in generated_ids
            )
            self.cache.upsert_many(generated_records)
            cached.update({record["food_id"]: record for record in generated_records})

        for item in items:
            record = cached.get(int(item["food_id"]))
            if record is None:
                fallback_record = self._fallback_records(
                    [{"id": item["food_id"], "name": item["food_name"], "calories": item.get("estimated_calories", 0)}],
                    city,
                )[0]
                record = fallback_record
            multiplier = float(item.get("portion_multiplier", 1.0))
            item["estimated_price_idr"] = int(round(int(record["estimated_price_idr"]) * multiplier / 500.0) * 500)
            item["price_source"] = record.get("source", "cache")
            item["price_confidence"] = record.get("confidence", "medium")
            item["price_unit"] = record.get("unit", "1 serving")

        return {
            "items": items,
            "city": city,
            "cache_hits": len(foods) - len(missing),
            "new_estimates": len(missing),
            "generation_meta": generation_meta,
        }
