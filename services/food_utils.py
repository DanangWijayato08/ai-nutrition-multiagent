"""Food normalization, categorization, and deterministic price heuristics."""

from __future__ import annotations

import re
from typing import Any, Dict

PROTEIN_KEYWORDS = (
    "ayam", "telur", "ikan", "daging", "udang", "tuna", "salmon", "lele",
    "bandeng", "kakap", "sarden", "tempe", "tahu", "kedelai", "susu",
)
CARB_KEYWORDS = (
    "nasi", "beras", "kentang", "ubi", "singkong", "jagung", "roti", "mi ",
    "mie", "oat", "bubur", "ketupat", "lontong",
)
VEGETABLE_KEYWORDS = (
    "bayam", "wortel", "kangkung", "sawi", "kubis", "kol ", "buncis",
    "tomat", "labu", "terong", "brokoli", "kembang kol", "selada", "rebung",
)
FRUIT_KEYWORDS = (
    "pisang", "apel", "jeruk", "pepaya", "mangga", "semangka", "melon",
    "jambu", "belimbing", "kesemek", "nanas", "anggur", "alpukat",
)
BEVERAGE_KEYWORDS = ("teh", "kopi", "sirup", "soda", "minuman", "jus")
FRIED_OR_PROCESSED_KEYWORDS = (
    "goreng", "keripik", "kripik", "kentucky", "sosis", "nugget", "abon",
    "manis", "kental", "martabak", "dendeng", "jeroan", "kue ", "kerupuk",
)
WHOLE_FOOD_KEYWORDS = (
    "nasi", "beras merah", "kentang", "ubi", "jagung", "ayam", "telur ayam",
    "ikan segar", "tempe", "tahu", "bayam", "wortel", "kangkung", "sawi",
    "pisang", "apel", "jeruk", "pepaya", "semangka", "melon", "jambu",
)


def normalize_name(name: str) -> str:
    return re.sub(r"\s+", " ", str(name).strip()).casefold()


def infer_food_category(food: Dict[str, Any]) -> str:
    name = f" {normalize_name(food.get('name', ''))} "
    if any(keyword in name for keyword in BEVERAGE_KEYWORDS):
        return "beverage"
    if any(keyword in name for keyword in FRUIT_KEYWORDS):
        return "fruit"
    if any(keyword in name for keyword in VEGETABLE_KEYWORDS):
        return "vegetable"
    if any(keyword in name for keyword in PROTEIN_KEYWORDS):
        return "protein"
    if any(keyword in name for keyword in CARB_KEYWORDS):
        return "carbohydrate"

    calories = float(food.get("calories", 0.0) or 0.0)
    protein = float(food.get("proteins", 0.0) or 0.0)
    carbs = float(food.get("carbohydrate", 0.0) or 0.0)
    if protein >= 12 and protein * 4 >= calories * 0.25:
        return "protein"
    if carbs >= 20:
        return "carbohydrate"
    if calories <= 100 and carbs <= 20:
        return "vegetable"
    return "other"


PREFERRED_FOOD_NAMES = (
    "nasi beras merah", "nasi", "kentang", "jagung muda", "ubi jalar",
    "telur ayam", "tahu", "tempe kedelai murni mentah", "ikan cakalang segar",
    "ikan kakap segar", "ikan gabus segar", "ayam", "bayam segar",
    "wortel segar", "kangkung segar", "sawi hijau", "pisang ambon",
    "apel", "jeruk manis", "pepaya segar", "semangka",
)


def preferred_food_score(name: str) -> float:
    normalized = normalize_name(name)
    for index, preferred in enumerate(PREFERRED_FOOD_NAMES):
        if normalized == preferred:
            return 220.0 - (index * 3.0)
    return 0.0


def health_score(food: Dict[str, Any], goal: str = "weight_maintenance") -> float:
    calories = max(float(food.get("calories", 0.0) or 0.0), 1.0)
    protein = max(float(food.get("proteins", 0.0) or 0.0), 0.0)
    fat = max(float(food.get("fat", 0.0) or 0.0), 0.0)
    name = normalize_name(food.get("name", ""))
    category = infer_food_category(food)

    score = preferred_food_score(food.get("name", "")) + (protein * 3.0) - (fat * 0.25)
    if category in {"vegetable", "fruit"}:
        score += 20.0
    if category == "beverage":
        score -= 55.0
    if any(keyword in name for keyword in FRIED_OR_PROCESSED_KEYWORDS):
        score -= 80.0
    if any(keyword in name for keyword in WHOLE_FOOD_KEYWORDS):
        score += 45.0
    if goal == "weight_loss":
        score += max(0.0, 300.0 - calories) / 30.0
    elif goal == "weight_gain":
        score += min(calories, 500.0) / 40.0
    return round(score, 4)


def is_reasonable_food(food: Dict[str, Any]) -> bool:
    try:
        calories = float(food.get("calories", 0.0))
        protein = float(food.get("proteins", 0.0))
        fat = float(food.get("fat", 0.0))
        carbs = float(food.get("carbohydrate", 0.0))
    except (TypeError, ValueError):
        return False
    if not str(food.get("name", "")).strip():
        return False
    return 10 <= calories <= 900 and 0 <= protein <= 100 and 0 <= fat <= 120 and 0 <= carbs <= 200


def heuristic_price_idr(food: Dict[str, Any], city: str = "Indonesia") -> int:
    """Conservative per-serving fallback used only when Gemini/cache is unavailable."""
    category = infer_food_category(food)
    name = normalize_name(food.get("name", ""))
    words = set(re.findall(r"[a-zA-ZÀ-ÿ]+", name))
    base = {
        "protein": 8_000,
        "carbohydrate": 3_000,
        "vegetable": 2_500,
        "fruit": 4_000,
        "beverage": 3_000,
        "other": 5_000,
    }[category]
    if any(word in words for word in ("telur", "tempe", "tahu", "kedelai")):
        base = 3_500
    elif any(word in words for word in ("ayam", "lele", "bandeng", "tongkol")):
        base = 8_000
    elif any(word in words for word in ("salmon", "kakap", "udang", "daging")):
        base = 12_000
    elif "ikan" in words:
        base = 9_000
    if any(keyword in name for keyword in FRIED_OR_PROCESSED_KEYWORDS):
        base += 1_000
    return max(2_000, int(round(base / 500.0) * 500))


FOOD_EMOJI_MAP = {
    "protein": "🍗",
    "carbohydrate": "🍚",
    "vegetable": "🥬",
    "fruit": "🍎",
    "beverage": "🥤",
    "other": "🥗",
}


def food_emoji(food_name: str, category: str | None = None) -> str:
    if category is None:
        category = infer_food_category({"name": food_name, "calories": 100, "proteins": 5, "fat": 1, "carbohydrate": 10})
    return FOOD_EMOJI_MAP.get(category, "🥗")
