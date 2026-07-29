"""Create and load the optional Chroma vector database."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

from services.path_utils import VECTOR_DB_DIR


class FoodVectorStore:
    def __init__(self, persist_directory: str | Path = VECTOR_DB_DIR) -> None:
        self.persist_directory = Path(persist_directory)

    def _embedding(self) -> Any:
        from rag.embedding import FoodEmbedding

        return FoodEmbedding().get_embedding_model()

    def create_vectorstore(self, documents: Iterable) -> Any:
        from langchain_chroma import Chroma

        documents = list(documents)
        if not documents:
            raise ValueError("No food documents are available.")
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        return Chroma.from_documents(
            documents=documents,
            embedding=self._embedding(),
            persist_directory=str(self.persist_directory),
        )

    def load_vectorstore(self) -> Any:
        from langchain_chroma import Chroma

        if not self.persist_directory.exists():
            raise FileNotFoundError(f"Vector database not found: {self.persist_directory}")
        return Chroma(
            persist_directory=str(self.persist_directory),
            embedding_function=self._embedding(),
        )
