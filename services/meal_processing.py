"""Convert compact LLM decisions into a complete, validated meal plan."""

from __future__ import annotations

import copy
from typing import Any, Dict, Iterable, List

from services.calculator import calculate_item_nutrition, sum_nutrition
from services.food_utils import health_score, infer_food_category

MEAL_ORDER = ("breakfast", "lunch", "dinner", "snack")
MEAL_LABELS = {
    "breakfast": "Breakfast",
    "lunch": "Lunch",
    "dinner": "Dinner",
    "snack": "Snack",
}
MEAL_TARGET_RATIOS = {"breakfast": 0.25, "lunch": 0.35, "dinner": 0.30, "snack": 0.10}


class MealProcessor:
    def __init__(self, foods: Iterable[Dict[str, Any]]) -> None:
        self.foods = [dict(food) for food in foods]
        self.food_by_id = {int(food["id"]): food for food in self.foods}

    def normalize_selection(self, compact_plan: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        raw_meals = compact_plan.get("meals", compact_plan)
        normalized: Dict[str, List[Dict[str, Any]]] = {meal: [] for meal in MEAL_ORDER}
        used_ids: set[int] = set()

        for meal_name in MEAL_ORDER:
            entries = raw_meals.get(meal_name, []) if isinstance(raw_meals, dict) else []
            if not isinstance(entries, list):
                entries = []
            for entry in entries[:4]:
                if not isinstance(entry, dict):
                    continue
                try:
                    food_id = int(entry.get("food_id"))
                    multiplier = round(max(0.5, min(float(entry.get("portion_multiplier", 1.0)), 2.0)), 2)
                except (TypeError, ValueError):
                    continue
                if food_id not in self.food_by_id:
                    continue
                # Repetition is allowed once for a staple, but duplicates inside one meal are not.
                if any(item["food_id"] == food_id for item in normalized[meal_name]):
                    continue
                normalized[meal_name].append({"food_id": food_id, "portion_multiplier": multiplier})
                used_ids.add(food_id)

        return normalized

    def deterministic_selection(self, target_calories: float) -> Dict[str, Any]:
        """Create a compact fallback plan without any LLM call."""
        categorized: Dict[str, List[Dict[str, Any]]] = {
            "protein": [],
            "carbohydrate": [],
            "vegetable": [],
            "fruit": [],
            "other": [],
            "beverage": [],
        }
        for food in self.foods:
            categorized[infer_food_category(food)].append(food)

        for category in categorized:
            categorized[category].sort(
                key=lambda food: (
                    health_score(food),
                    float(food.get("proteins", 0.0)) if category == "protein" else -abs(float(food.get("calories", 0.0)) - 150.0),
                ),
                reverse=True,
            )

        used: set[int] = set()

        def take(category: str, fallback_category: str = "other") -> Dict[str, Any] | None:
            for pool_name in (category, fallback_category, "protein", "carbohydrate", "vegetable", "fruit", "other"):
                for food in categorized.get(pool_name, []):
                    food_id = int(food["id"])
                    if food_id not in used:
                        used.add(food_id)
                        return food
            return None

        meals: Dict[str, List[Dict[str, Any]]] = {meal: [] for meal in MEAL_ORDER}
        templates = {
            "breakfast": ("carbohydrate", "protein", "fruit"),
            "lunch": ("carbohydrate", "protein", "vegetable"),
            "dinner": ("carbohydrate", "protein", "vegetable"),
            "snack": ("fruit",),
        }
        for meal_name, categories in templates.items():
            meal_target = max(120.0, target_calories * MEAL_TARGET_RATIOS[meal_name])
            selected = [take(category) for category in categories]
            selected = [food for food in selected if food is not None]
            base_calories = sum(float(food.get("calories", 0.0)) for food in selected) or 1.0
            multiplier = round(max(0.5, min(meal_target / base_calories, 1.75)), 2)
            meals[meal_name] = [
                {"food_id": int(food["id"]), "portion_multiplier": multiplier}
                for food in selected
            ]

        return {"meals": meals, "_meta": {"generation_source": "deterministic_fallback"}}

    def ensure_meals(self, selection: Dict[str, List[Dict[str, Any]]], target_calories: float) -> Dict[str, List[Dict[str, Any]]]:
        fallback = self.normalize_selection(self.deterministic_selection(target_calories))
        result = copy.deepcopy(selection)
        for meal_name in MEAL_ORDER:
            if not result.get(meal_name):
                result[meal_name] = fallback[meal_name]
        return result

    def rebalance_calories(
        self,
        selection: Dict[str, List[Dict[str, Any]]],
        target_calories: float,
        tolerance: float = 0.10,
    ) -> Dict[str, List[Dict[str, Any]]]:
        """Scale portions deterministically instead of requesting an AI revision."""
        result = copy.deepcopy(selection)
        current = self._selection_calories(result)
        if current <= 0:
            return result
        lower = target_calories * (1 - tolerance)
        upper = target_calories * (1 + tolerance)
        if lower <= current <= upper:
            return result

        scale = target_calories / current
        for meal_name in MEAL_ORDER:
            for item in result[meal_name]:
                item["portion_multiplier"] = round(
                    max(0.5, min(float(item["portion_multiplier"]) * scale, 2.0)), 2
                )
        return result

    def _selection_calories(self, selection: Dict[str, List[Dict[str, Any]]]) -> float:
        total = 0.0
        for meal_name in MEAL_ORDER:
            for item in selection.get(meal_name, []):
                food = self.food_by_id.get(int(item["food_id"]))
                if food:
                    total += float(food.get("calories", 0.0)) * float(item["portion_multiplier"])
        return total

    def expand(self, selection: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Dict[str, Any]]:
        expanded: Dict[str, Dict[str, Any]] = {}
        for meal_name in MEAL_ORDER:
            items: List[Dict[str, Any]] = []
            for selected in selection.get(meal_name, []):
                food = self.food_by_id.get(int(selected["food_id"]))
                if food is None:
                    continue
                multiplier = float(selected["portion_multiplier"])
                nutrition = calculate_item_nutrition(food, multiplier)
                items.append(
                    {
                        "food_id": int(food["id"]),
                        "food_name": str(food["name"]),
                        "category": infer_food_category(food),
                        "portion_multiplier": multiplier,
                        "portion": f"{multiplier:g} serving",
                        "estimated_calories": nutrition["calories"],
                        "estimated_protein": nutrition["protein"],
                        "estimated_fat": nutrition["fat"],
                        "estimated_carbohydrate": nutrition["carbohydrate"],
                        "estimated_price_idr": 0,
                        "price_source": "pending",
                    }
                )
            meal_totals = sum_nutrition(items)
            expanded[meal_name] = {
                "label": MEAL_LABELS[meal_name],
                "food_list": items,
                "totals": meal_totals,
                # Compatibility with the original output contract.
                "estimated_calories": meal_totals["calories"],
                "estimated_protein": meal_totals["protein"],
            }
        return expanded

    @staticmethod
    def flatten_meals(meals: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [item for meal in MEAL_ORDER for item in meals.get(meal, {}).get("food_list", [])]

    @staticmethod
    def recalculate_totals(meals: Dict[str, Dict[str, Any]]) -> Dict[str, float]:
        for meal_name in MEAL_ORDER:
            meal = meals.get(meal_name, {})
            totals = sum_nutrition(meal.get("food_list", []))
            meal["totals"] = totals
            meal["estimated_calories"] = totals["calories"]
            meal["estimated_protein"] = totals["protein"]
        return sum_nutrition(MealProcessor.flatten_meals(meals))
