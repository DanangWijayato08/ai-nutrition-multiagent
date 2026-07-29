"""Centralized project paths.

All paths are resolved from the repository root so the application can be
started from any working directory.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = PROJECT_ROOT / "app"
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"
PROMPT_DIR = KNOWLEDGE_BASE_DIR / "prompts"
FOOD_DATA_PATH = KNOWLEDGE_BASE_DIR / "data" / "foods.xlsx"
VECTOR_DB_DIR = PROJECT_ROOT / "vector_db"
RUNTIME_DIR = PROJECT_ROOT / "runtime"
PRICE_CACHE_PATH = RUNTIME_DIR / "price_cache.sqlite3"

RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
