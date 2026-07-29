"""Meal Planner Agent.

Only this planning decision uses Gemini. The LLM returns compact food IDs and
portion multipliers; Python expands and calculates the final output.
"""

from __future__ import annotations

from typing import Any, Dict, List

from services.gemini_service import GeminiService
from services.meal_generator import MealGenerator
from services.prompt_loader import PromptLoader


class MealPlannerAgent:
    def __init__(self, gemini_service: GeminiService | None = None) -> None:
        self.gemini = gemini_service or GeminiService()
        self.generator = MealGenerator(self.gemini)
        self.system_prompt = PromptLoader().load("meal_planner_prompt.md")

    def generate_plan(
        self,
        nutrition_summary: Dict[str, Any],
        foods: List[Dict[str, Any]],
        preferences: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        return self.generator.generate_meal_plan(
            nutrition_summary=nutrition_summary,
            retrieved_foods=foods,
            system_prompt=self.system_prompt,
            user_preferences=preferences,
        )

    def get_meal_plan(self, nutrition_summary: Dict[str, Any], foods: List[Dict[str, Any]], preferences: Dict[str, Any] | None = None):
        return self.generate_plan(nutrition_summary, foods, preferences)
