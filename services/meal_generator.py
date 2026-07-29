"""Token-efficient meal selection service.

Gemini returns only food IDs and portion multipliers. All nutritional totals,
prices, and validation are performed by Python.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Iterable

from services.gemini_service import GeminiService
from services.meal_processing import MealProcessor


MEAL_SELECTION_SCHEMA: Dict[str, Any] = {
    "type": "object",
    "properties": {
        "meals": {
            "type": "object",
            "properties": {
                meal: {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "food_id": {"type": "integer"},
                            "portion_multiplier": {"type": "number"},
                        },
                        "required": ["food_id", "portion_multiplier"],
                    },
                }
                for meal in ("breakfast", "lunch", "dinner", "snack")
            },
            "required": ["breakfast", "lunch", "dinner", "snack"],
        }
    },
    "required": ["meals"],
}


class MealGenerator:
    def __init__(self, gemini_service: GeminiService) -> None:
        self.gemini = gemini_service

    @staticmethod
    def _compact_foods(foods: Iterable[Dict[str, Any]]) -> list[Dict[str, Any]]:
        return [
            {
                "id": int(food["id"]),
                "name": str(food["name"]),
                "kcal": round(float(food.get("calories", 0.0)), 1),
                "protein_g": round(float(food.get("proteins", 0.0)), 1),
                "fat_g": round(float(food.get("fat", 0.0)), 1),
                "carb_g": round(float(food.get("carbohydrate", 0.0)), 1),
                "category": str(food.get("category", "other")),
            }
            for food in foods
        ]

    def generate_meal_plan(
        self,
        nutrition_summary: Dict[str, Any],
        retrieved_foods: list[Dict[str, Any]],
        system_prompt: str,
        user_preferences: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        processor = MealProcessor(retrieved_foods)
        fallback = processor.deterministic_selection(float(nutrition_summary["target_calories"]))
        preferences = user_preferences or {}
        payload = {
            "targets": {
                "calories": round(float(nutrition_summary["target_calories"])),
                "protein_g": round(float(nutrition_summary["protein_target"])),
                "goal": nutrition_summary["user"]["goal"],
                "daily_budget_idr": int(preferences.get("daily_budget_idr", 0) or 0),
            },
            "preferences": {
                "diet_type": preferences.get("diet_type", "no_restriction"),
                "allergies": preferences.get("allergies", []),
                "disliked_foods": preferences.get("disliked_foods", []),
            },
            "available_foods": self._compact_foods(retrieved_foods),
        }
        user_prompt = (
            "Select a balanced one-day meal plan from the supplied food IDs. "
            "Use 2-3 items for each main meal and 1-2 items for snack. "
            "Use each food ID only if it exists in available_foods. "
            "Portion multipliers must be between 0.5 and 2.0. "
            "Prioritize protein, food variety, the diet goal, and budget.\n\n"
            + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        )
        compact_plan = self.gemini.generate_json_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            response_schema=MEAL_SELECTION_SCHEMA,
            temperature=0.0,
            max_output_tokens=2048,
            fallback=fallback,
        )
        selection = processor.normalize_selection(compact_plan)
        selection = processor.ensure_meals(selection, float(nutrition_summary["target_calories"]))
        selection = processor.rebalance_calories(selection, float(nutrition_summary["target_calories"]))
        return {
            "compact_selection": selection,
            "daily_meal_plan": processor.expand(selection),
            "generation_meta": compact_plan.get("_meta", {}),
        }
