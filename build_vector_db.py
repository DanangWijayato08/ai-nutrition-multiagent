"""Build the optional Chroma food vector database.

Run from the project root:
    python build_vector_db.py
"""

from rag.loader import FoodDataLoader
from rag.vectorstore import FoodVectorStore


def main() -> None:
    documents = FoodDataLoader().load_documents()
    FoodVectorStore().create_vectorstore(documents)
    print(f"Vector database created successfully with {len(documents)} foods.")


if __name__ == "__main__":
    main()
