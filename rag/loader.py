"""Load the food spreadsheet as normalized records or LangChain documents."""

from __future__ import annotations

import functools
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from services.food_utils import infer_food_category, is_reasonable_food
from services.path_utils import FOOD_DATA_PATH

try:
    from langchain_core.documents import Document
except ImportError:  # pragma: no cover
    Document = None  # type: ignore[assignment]


class FoodDataLoader:
    REQUIRED_COLUMNS = {"id", "name", "calories", "proteins", "fat", "carbohydrate"}

    def __init__(self, file_path: str | Path = FOOD_DATA_PATH) -> None:
        self.file_path = Path(file_path)

    @staticmethod
    @functools.lru_cache(maxsize=2)
    def _read_excel(file_path_str: str) -> pd.DataFrame:
        dataframe = pd.read_excel(file_path_str)
        for column in ("calories", "proteins", "fat", "carbohydrate"):
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce").fillna(0.0)
        dataframe["name"] = dataframe["name"].astype(str).str.strip()
        return dataframe

    def load_dataframe(self) -> pd.DataFrame:
        if not self.file_path.exists():
            raise FileNotFoundError(f"Food dataset not found: {self.file_path}")
        dataframe = self._read_excel(str(self.file_path.resolve()))
        missing = self.REQUIRED_COLUMNS.difference(dataframe.columns)
        if missing:
            raise ValueError(f"Food dataset is missing columns: {sorted(missing)}")
        return dataframe.copy()

    def load_records(self, healthy_only: bool = True) -> List[Dict[str, Any]]:
        records: List[Dict[str, Any]] = []
        for row in self.load_dataframe().to_dict(orient="records"):
            record = {
                "id": int(row["id"]),
                "name": str(row["name"]),
                "calories": float(row["calories"]),
                "proteins": float(row["proteins"]),
                "fat": float(row["fat"]),
                "carbohydrate": float(row["carbohydrate"]),
            }
            record["category"] = infer_food_category(record)
            if healthy_only and not is_reasonable_food(record):
                continue
            records.append(record)
        return records

    def load_documents(self) -> List[Any]:
        if Document is None:
            raise ImportError("langchain-core is required to build the vector database.")
        documents = []
        for food in self.load_records(healthy_only=False):
            content = (
                f"Food: {food['name']}; category: {food['category']}; "
                f"calories: {food['calories']} kcal; protein: {food['proteins']} g; "
                f"fat: {food['fat']} g; carbohydrate: {food['carbohydrate']} g"
            )
            documents.append(Document(page_content=content, metadata=food))
        return documents
