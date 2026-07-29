"""Deterministic Evaluation Agent.

Numerical checks are performed in Python, eliminating a repeated LLM call.
"""

from __future__ import annotations

from typing import Any, Dict

from services.meal_processing import MEAL_ORDER


class EvaluationAgent:
    CALORIE_TOLERANCE = 0.10
    MIN_PROTEIN_RATIO = 0.85

    def evaluate(
        self,
        nutrition_summary: Dict[str, Any],
        meal_plan: Dict[str, Any],
        totals: Dict[str, float] | None = None,
        daily_budget_idr: int = 0,
    ) -> Dict[str, Any]:
        meals = meal_plan.get("daily_meal_plan", meal_plan)
        if totals is None:
            totals = meal_plan.get("daily_totals", {})

        target_calories = float(nutrition_summary["target_calories"])
        target_protein = float(nutrition_summary["protein_target"])
        total_calories = float(totals.get("calories", 0.0))
        total_protein = float(totals.get("protein", 0.0))
        total_price = int(round(float(totals.get("price_idr", 0.0))))

        checks = {
            "all_meals_present": all(meals.get(name, {}).get("food_list") for name in MEAL_ORDER),
            "calories_within_target": abs(total_calories - target_calories) <= target_calories * self.CALORIE_TOLERANCE,
            "protein_sufficient": total_protein >= target_protein * self.MIN_PROTEIN_RATIO,
            "within_budget": daily_budget_idr <= 0 or total_price <= daily_budget_idr,
        }

        feedback: list[str] = []
        if not checks["all_meals_present"]:
            feedback.append("One or more meal periods do not contain food items.")
        if not checks["calories_within_target"]:
            difference = total_calories - target_calories
            direction = "above" if difference > 0 else "below"
            feedback.append(f"Calories are {abs(difference):.0f} kcal {direction} the target.")
        if not checks["protein_sufficient"]:
            feedback.append(f"Protein is {max(0.0, target_protein - total_protein):.1f} g below the minimum target.")
        if not checks["within_budget"]:
            feedback.append(f"Estimated cost exceeds the daily budget by Rp{total_price - daily_budget_idr:,.0f}.")

        passed = all(checks.values())
        return {
            "status": "PASS" if passed else "REVIEW",
            "checks": checks,
            "feedback": feedback or ["Meal plan meets calorie, protein, completeness, and budget checks."],
            "calorie_difference": round(total_calories - target_calories, 2),
            "protein_difference": round(total_protein - target_protein, 2),
            "budget_difference_idr": total_price - int(daily_budget_idr or 0),
        }

    def get_result(self, nutrition_summary: Dict[str, Any], meal_plan: Dict[str, Any], totals: Dict[str, float] | None = None, daily_budget_idr: int = 0):
        return self.evaluate(nutrition_summary, meal_plan, totals, daily_budget_idr)
