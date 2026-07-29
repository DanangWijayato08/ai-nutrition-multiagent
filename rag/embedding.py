"""Embedding model factory for optional Chroma semantic retrieval."""

from __future__ import annotations

import os
from typing import Any


class FoodEmbedding:
    DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

    def __init__(self, model_name: str | None = None) -> None:
        from langchain_huggingface import HuggingFaceEmbeddings

        resolved_model = model_name or os.getenv("EMBEDDING_MODEL", self.DEFAULT_MODEL)
        self.embedding = HuggingFaceEmbeddings(
            model_name=resolved_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    def get_embedding_model(self) -> Any:
        return self.embedding
