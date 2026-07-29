"""Deterministic nutrition and meal calculations.

The LLM is deliberately not used for arithmetic. This keeps results stable,
reduces token usage, and prevents numerical hallucination.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Literal

Gender = Literal["male", "female"]
ActivityLevel = Literal["sedentary", "light", "moderate", "very_active", "extra_active"]
DietGoal = Literal["weight_loss", "weight_maintenance", "weight_gain"]

ACTIVITY_FACTORS: dict[str, float] = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "very_active": 1.725,
    "extra_active": 1.9,
}

BMI_CATEGORIES = [
    (18.5, "Underweight"),
    (25.0, "Normal"),
    (30.0, "Overweight"),
    (float("inf"), "Obese"),
]


def _positive(value: float, field: str) -> float:
    value = float(value)
    if value <= 0:
        raise ValueError(f"{field} must be greater than zero.")
    return value


def validate_gender(gender: str) -> Gender:
    normalized = str(gender).strip().lower()
    if normalized not in {"male", "female"}:
        raise ValueError("Gender must be 'male' or 'female'.")
    return normalized  # type: ignore[return-value]


def validate_activity_level(activity_level: str) -> ActivityLevel:
    normalized = str(activity_level).strip().lower()
    if normalized not in ACTIVITY_FACTORS:
        raise ValueError(f"Invalid activity level: {activity_level}")
    return normalized  # type: ignore[return-value]


def validate_goal(goal: str) -> DietGoal:
    normalized = str(goal).strip().lower()
    if normalized not in {"weight_loss", "weight_maintenance", "weight_gain"}:
        raise ValueError(f"Invalid goal: {goal}")
    return normalized  # type: ignore[return-value]


def calculate_bmi(weight: float, height_cm: float) -> float:
    weight = _positive(weight, "Weight")
    height_m = _positive(height_cm, "Height") / 100.0
    return round(weight / (height_m**2), 2)


def calculate_bmi_category(bmi: float) -> str:
    bmi = _positive(bmi, "BMI")
    for threshold, category in BMI_CATEGORIES:
        if bmi < threshold:
            return category
    return "Unknown"


def calculate_bmr(gender: Gender, age: int, weight: float, height_cm: float) -> float:
    gender = validate_gender(gender)
    age_value = _positive(age, "Age")
    weight_value = _positive(weight, "Weight")
    height_value = _positive(height_cm, "Height")
    base = (10 * weight_value) + (6.25 * height_value) - (5 * age_value)
    return round(base + 5 if gender == "male" else base - 161, 2)


def calculate_tdee(bmr: float, activity_level: ActivityLevel) -> float:
    bmr = _positive(bmr, "BMR")
    activity_level = validate_activity_level(activity_level)
    return round(bmr * ACTIVITY_FACTORS[activity_level], 2)


def calculate_calorie_target(tdee: float, goal: DietGoal) -> float:
    tdee = _positive(tdee, "TDEE")
    goal = validate_goal(goal)
    adjustment = {"weight_loss": -500.0, "weight_maintenance": 0.0, "weight_gain": 500.0}[goal]
    # A practical floor prevents an unsafe accidental target from the fixed deficit.
    return round(max(1200.0, tdee + adjustment), 2)


def calculate_protein_target(weight: float, goal: DietGoal) -> float:
    weight = _positive(weight, "Weight")
    goal = validate_goal(goal)
    factor = {"weight_loss": 1.6, "weight_maintenance": 1.2, "weight_gain": 1.8}[goal]
    return round(weight * factor, 2)


def calculate_water_intake(weight: float) -> float:
    return round(_positive(weight, "Weight") * 35.0 / 1000.0, 2)


def calculate_nutrition_summary(
    gender: Gender,
    age: int,
    weight: float,
    height_cm: float,
    activity_level: ActivityLevel,
    goal: DietGoal,
) -> Dict[str, Any]:
    gender = validate_gender(gender)
    activity_level = validate_activity_level(activity_level)
    goal = validate_goal(goal)
    bmi = calculate_bmi(weight, height_cm)
    bmr = calculate_bmr(gender, age, weight, height_cm)
    tdee = calculate_tdee(bmr, activity_level)
    return {
        "user": {
            "gender": gender,
            "age": int(age),
            "weight": float(weight),
            "height": float(height_cm),
            "activity_level": activity_level,
            "goal": goal,
        },
        "bmi": {"value": bmi, "category": calculate_bmi_category(bmi)},
        "bmr": bmr,
        "activity_factor": ACTIVITY_FACTORS[activity_level],
        "tdee": tdee,
        "target_calories": calculate_calorie_target(tdee, goal),
        "protein_target": calculate_protein_target(weight, goal),
        "water_recommendation": calculate_water_intake(weight),
    }


def calculate_item_nutrition(food: Dict[str, Any], multiplier: float) -> Dict[str, float]:
    multiplier = max(0.25, min(float(multiplier), 3.0))
    return {
        "calories": round(float(food.get("calories", 0.0)) * multiplier, 2),
        "protein": round(float(food.get("proteins", food.get("protein", 0.0))) * multiplier, 2),
        "fat": round(float(food.get("fat", 0.0)) * multiplier, 2),
        "carbohydrate": round(float(food.get("carbohydrate", food.get("carbs", 0.0))) * multiplier, 2),
    }


def sum_nutrition(items: Iterable[Dict[str, Any]]) -> Dict[str, float]:
    totals = {"calories": 0.0, "protein": 0.0, "fat": 0.0, "carbohydrate": 0.0, "price_idr": 0.0}
    for item in items:
        totals["calories"] += float(item.get("estimated_calories", item.get("calories", 0.0)))
        totals["protein"] += float(item.get("estimated_protein", item.get("protein", 0.0)))
        totals["fat"] += float(item.get("estimated_fat", item.get("fat", 0.0)))
        totals["carbohydrate"] += float(item.get("estimated_carbohydrate", item.get("carbohydrate", 0.0)))
        totals["price_idr"] += float(item.get("estimated_price_idr", 0.0))
    return {key: round(value, 2) for key, value in totals.items()}
