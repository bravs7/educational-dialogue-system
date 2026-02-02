"""
Vector store wrapper for ChromaDB.
"""

from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings

from src.config import get_config
from src.core.exceptions import VectorStoreError
from src.core.logger import get_logger
from src.infrastructure.embedder import OllamaEmbedder

logger = get_logger(__name__)


class ChromaVectorStore:
    """Wrapper for ChromaDB vector database."""

    def __init__(self, collection_name: str | None = None, embedder: OllamaEmbedder | None = None):
        """
        Initialize ChromaDB vector store.
        """
        config = get_config()
        self.persist_dir = Path(config.vector_store.persist_directory)
        self.collection_name = collection_name or config.vector_store.collection_name
        self.embedder = embedder or OllamaEmbedder()

        # Ensure persist directory exists
        self.persist_dir.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True,
            ),
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name, metadata={"hnsw:space": "cosine"}
        )

        logger.info(f"Initialized ChromaVectorStore with collection: {self.collection_name}")
        logger.info(f"Collection size: {self.collection.count()} documents")

    def add_documents(
        self,
        texts: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str] | None = None,
    ) -> None:
        """Add documents to the vector store."""
        if not texts:
            logger.warning("No texts provided to add_documents")
            return

        try:
            # Generate embeddings
            logger.info(f"Generating embeddings for {len(texts)} documents...")
            embeddings = self.embedder.embed_batch(texts)

            # Generate IDs if not provided
            if ids is None:
                current_count = self.collection.count()
                ids = [f"doc_{current_count + i}" for i in range(len(texts))]

            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids,
            )

            logger.info(f"Added {len(texts)} documents to collection")

        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise VectorStoreError(f"Cannot add documents: {e}")

    def query(
        self,
        query_text: str,
        top_k: int | None = None,
        filter_metadata: dict[str, Any] | None = None,
    ) -> tuple[list[str], list[dict[str, Any]], list[float]]:
        """Query the vector store."""
        config = get_config()
        top_k = top_k or config.retrieval.top_k

        try:
            # Generate query embedding
            query_embedding = self.embedder.embed_text(query_text)

            # Query collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=filter_metadata,
            )

            documents = results["documents"][0] if results["documents"] else []
            metadatas = results["metadatas"][0] if results["metadatas"] else []
            distances = results["distances"][0] if results["distances"] else []

            logger.debug(f"Retrieved {len(documents)} documents for query")

            return documents, metadatas, distances

        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise VectorStoreError(f"Cannot query vector store: {e}")

    def get_by_id(self, doc_id: str) -> tuple[str | None, dict[str, Any] | None]:
        """Get document by ID."""
        try:
            results = self.collection.get(ids=[doc_id])

            if results["documents"]:
                return results["documents"][0], results["metadatas"][0]
            return None, None

        except Exception as e:
            logger.error(f"Get by ID failed: {e}")
            raise VectorStoreError(f"Cannot get document: {e}")

    def delete_by_id(self, doc_id: str) -> None:
        """Delete document by ID."""
        try:
            self.collection.delete(ids=[doc_id])
            logger.info(f"Deleted document: {doc_id}")
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            raise VectorStoreError(f"Cannot delete document: {e}")

    def delete_documents_by_source(self, source_path: str) -> bool:
        """
        Delete all chunks associated with a specific source file.
        This method is now correctly indented inside the class.
        """
        try:
            # ChromaDB wymaga usunięcia po metadanych
            logger.info(f"Deleting documents for source: {source_path}")
            self.collection.delete(where={"source": source_path})
            return True
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            raise VectorStoreError(f"Cannot delete documents: {e}")

    def count(self) -> int:
        """Get the number of documents in the collection."""
        return self.collection.count()

    def reset(self) -> None:
        """Clear all documents from the collection."""
        try:
            self.client.delete_collection(self.collection_name)
            self.collection = self.client.create_collection(
                name=self.collection_name, metadata={"hnsw:space": "cosine"}
            )
            logger.warning(f"Reset collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Reset failed: {e}")
            raise VectorStoreError(f"Cannot reset collection: {e}")
