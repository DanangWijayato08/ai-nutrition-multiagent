"""Deterministic Nutrition Agent."""

from __future__ import annotations

from typing import Any, Dict

from services.calculator import calculate_nutrition_summary


class NutritionAgent:
    """Validate profile input and calculate nutrition targets without an LLM."""

    VALID_ACTIVITY = {"sedentary", "light", "moderate", "very_active", "extra_active"}
    VALID_GOALS = {"weight_loss", "weight_maintenance", "weight_gain"}

    def validate_input(
        self,
        age: int,
        gender: str,
        weight: float,
        height: float,
        activity_level: str,
        goal: str,
    ) -> None:
        if not 15 <= int(age) <= 100:
            raise ValueError("Age must be between 15 and 100 years.")
        if not 30 <= float(weight) <= 300:
            raise ValueError("Weight must be between 30 and 300 kg.")
        if not 120 <= float(height) <= 230:
            raise ValueError("Height must be between 120 and 230 cm.")
        if str(gender).lower() not in {"male", "female"}:
            raise ValueError("Gender must be male or female.")
        if str(activity_level).lower() not in self.VALID_ACTIVITY:
            raise ValueError("Invalid activity level.")
        if str(goal).lower() not in self.VALID_GOALS:
            raise ValueError("Invalid diet goal.")

    def analyze_user(
        self,
        age: int,
        gender: str,
        weight: float,
        height: float,
        activity_level: str,
        goal: str,
    ) -> Dict[str, Any]:
        self.validate_input(age, gender, weight, height, activity_level, goal)
        return calculate_nutrition_summary(
            age=int(age),
            gender=str(gender).lower(),
            weight=float(weight),
            height_cm=float(height),
            activity_level=str(activity_level).lower(),
            goal=str(goal).lower(),
        )

    def get_summary(self, **kwargs: Any) -> Dict[str, Any]:
        return self.analyze_user(**kwargs)
