"""Supervisor Agent coordinating the optimized recommendation workflow.

Input contract
--------------
``user_data``:
    gender, age, height, weight, activity_level, goal

``preferences``:
    daily_budget_idr, city, diet_type, allergies, disliked_foods

Output contract
---------------
A complete recommendation object containing nutrition targets, retrieved food
candidates, expanded meal cards, deterministic totals, budget status,
evaluation, and Gemini usage metadata.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict
from uuid import uuid4

from agents.evaluation_agent import EvaluationAgent
from agents.food_retrieval_agent import FoodRetrievalAgent
from agents.meal_planner_agent import MealPlannerAgent
from agents.nutrition_agent import NutritionAgent
from agents.price_estimation_agent import PriceEstimationAgent
from services.gemini_service import GeminiService
from services.meal_processing import MealProcessor
from services.recommendation_store import RecommendationStore


class SupervisorAgent:
    def __init__(self) -> None:
        shared_gemini = GeminiService()
        self.nutrition_agent = NutritionAgent()
        self.food_agent = FoodRetrievalAgent()
        self.meal_agent = MealPlannerAgent(shared_gemini)
        self.price_agent = PriceEstimationAgent(shared_gemini)
        self.evaluation_agent = EvaluationAgent()
        self.store = RecommendationStore()

    @staticmethod
    def _normalize_preferences(preferences: Dict[str, Any] | None) -> Dict[str, Any]:
        preferences = dict(preferences or {})
        preferences["daily_budget_idr"] = max(0, int(preferences.get("daily_budget_idr", 0) or 0))
        preferences["city"] = str(preferences.get("city", "Indonesia")).strip() or "Indonesia"
        preferences["diet_type"] = str(preferences.get("diet_type", "no_restriction"))
        for key in ("allergies", "disliked_foods"):
            value = preferences.get(key, [])
            if isinstance(value, str):
                value = [part.strip() for part in value.split(",") if part.strip()]
            preferences[key] = list(value)
        return preferences

    def run(self, user_data: Dict[str, Any], preferences: Dict[str, Any] | None = None) -> Dict[str, Any]:
        preferences = self._normalize_preferences(preferences)

        nutrition_summary = self.nutrition_agent.get_summary(
            age=user_data["age"],
            gender=user_data["gender"],
            weight=user_data["weight"],
            height=user_data["height"],
            activity_level=user_data["activity_level"],
            goal=user_data["goal"],
        )

        foods = self.food_agent.get_foods(
            nutrition_summary=nutrition_summary,
            preferences=preferences,
            k=20,
        )
        if len(foods) < 8:
            raise RuntimeError("Not enough eligible foods were found in the knowledge base.")

        plan_result = self.meal_agent.get_meal_plan(
            nutrition_summary=nutrition_summary,
            foods=foods,
            preferences=preferences,
        )
        meals = plan_result["daily_meal_plan"]
        processor = MealProcessor(foods)
        selected_items = processor.flatten_meals(meals)

        price_result = self.price_agent.estimate_prices(
            items=selected_items,
            city=preferences["city"],
        )
        totals = processor.recalculate_totals(meals)

        daily_budget = int(preferences["daily_budget_idr"])
        evaluation = self.evaluation_agent.get_result(
            nutrition_summary=nutrition_summary,
            meal_plan={"daily_meal_plan": meals},
            totals=totals,
            daily_budget_idr=daily_budget,
        )
        total_price = int(round(totals["price_idr"]))
        budget_status = (
            "not_set" if daily_budget <= 0 else "within_budget" if total_price <= daily_budget else "over_budget"
        )

        generated_at = datetime.now(timezone.utc).isoformat()
        recommendation_id = uuid4().hex
        meal_plan = {
            "diet_goal": nutrition_summary["user"]["goal"],
            "water_recommendation": f"{nutrition_summary['water_recommendation']:.2f} L",
            "daily_meal_plan": meals,
            "daily_nutrition_summary": {
                "estimated_total_calories": totals["calories"],
                "target_calories": nutrition_summary["target_calories"],
                "estimated_total_protein": totals["protein"],
                "target_protein": nutrition_summary["protein_target"],
                "estimated_total_fat": totals["fat"],
                "estimated_total_carbohydrate": totals["carbohydrate"],
            },
            "estimated_daily_cost_idr": total_price,
            "budget_status": budget_status,
        }

        result = {
            "recommendation_id": recommendation_id,
            "generated_at": generated_at,
            "user_profile": dict(user_data),
            "preferences": preferences,
            "nutrition_summary": nutrition_summary,
            "foods": foods,
            "meal_plan": meal_plan,
            "meals": meals,
            "totals": totals,
            "budget": {
                "daily_budget_idr": daily_budget,
                "estimated_daily_cost_idr": total_price,
                "remaining_budget_idr": daily_budget - total_price if daily_budget > 0 else None,
                "status": budget_status,
                "city": preferences["city"],
                "cache_hits": price_result["cache_hits"],
                "new_estimates": price_result["new_estimates"],
            },
            "evaluation": evaluation,
            "meta": {
                "workflow": "python_nutrition -> hybrid_retrieval -> gemini_meal_selection -> batch_price_cache -> python_validation",
                "meal_generation": plan_result.get("generation_meta", {}),
                "price_generation": price_result.get("generation_meta", {}),
                "retrieval_count": len(foods),
            },
        }
        self.store.save(result)
        return result

    def get_recommendation(self, user_data: Dict[str, Any], preferences: Dict[str, Any] | None = None) -> Dict[str, Any]:
        return self.run(user_data=user_data, preferences=preferences)
