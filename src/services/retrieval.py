"""
Retrieval service for RAG pipeline - SMART PAGE FILTERING
"""

import re

from src.config import get_config
from src.core.logger import get_logger
from src.infrastructure.vector_store import ChromaVectorStore

logger = get_logger(__name__)


class RetrievalService:
    """Service for retrieving relevant documents for RAG."""

    def __init__(self, vector_store: ChromaVectorStore | None = None):
        """
        Initialize retrieval service.
        """
        self.vector_store = vector_store or ChromaVectorStore()
        config = get_config()
        self.top_k = config.retrieval.top_k
        self.similarity_threshold = config.retrieval.similarity_threshold

        logger.info("Initialized RetrievalService")

    def _extract_page_filter(self, query: str) -> dict | None:
        """
        Extract page number from query to apply strict metadata filtering.
        Handles: "strona 20", "na stronie 20", "20 strona", "page 20"
        """
        # Wzorce dla polskiego i angielskiego
        patterns = [
            r"stron[aieęy]\s+(\d+)",  # strona 20, stronie 20
            r"(\d+)\s+stron[aieęy]",  # 20 strona
            r"page\s+(\d+)",  # page 20
        ]

        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                try:
                    page_num = int(match.group(1))
                    return {"page": page_num}
                except ValueError:
                    continue
        return None

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        score_threshold: float | None = None,
        filter_metadata: dict | None = None,
    ) -> list[tuple[str, dict, float]]:
        """
        Retrieve relevant documents for a query.
        """
        top_k = top_k or self.top_k

        # Użyj podanego progu LUB domyślnego z configu
        threshold = score_threshold if score_threshold is not None else self.similarity_threshold

        # 1. Automatyczne wykrywanie filtru strony
        auto_page_filter = False
        if filter_metadata is None:
            page_filter = self._extract_page_filter(query)
            if page_filter:
                logger.info(f"🎯 Detected page filter: {page_filter}")
                filter_metadata = page_filter
                auto_page_filter = True
                # Jeśli szukamy konkretnej strony, zwiększamy limit, żeby na pewno ją znaleźć
                top_k = max(top_k, 10)

        logger.debug(f"Retrieving documents... (threshold={threshold}, filter={filter_metadata})")

        # 2. Zapytanie do bazy wektorowej
        documents, metadatas, distances = self.vector_store.query(
            query_text=query,
            top_k=top_k,
            filter_metadata=filter_metadata,
        )

        # Convert cosine distance to similarity (1 - dist)
        similarities = [1 - dist for dist in distances]

        # 3. Filtrowanie wyników
        filtered_results = []
        for doc, meta, sim in zip(documents, metadatas, similarities):
            # ZASADA: Jeśli użytkownik podał numer strony (auto_page_filter),
            # to IGNORUJEMY próg podobieństwa. Chcemy zobaczyć tę stronę,
            # nawet jeśli system "nie widzi" związku semantycznego.
            if auto_page_filter or sim >= threshold:
                filtered_results.append((doc, meta, sim))
            else:
                logger.debug(f"Rejected chunk (score {sim:.2f} < {threshold})")

        logger.info(f"Retrieved {len(filtered_results)} documents")

        return filtered_results

    def format_context(self, results: list[tuple[str, dict, float]]) -> str:
        """Format retrieved documents into context string."""
        if not results:
            return "Brak dostępnego kontekstu."

        context_parts = []
        for i, (doc, meta, score) in enumerate(results, 1):
            source = meta.get("source", "Unknown")
            page = meta.get("page", "?")

            context_parts.append(
                f"[Źródło {i} - {source}, strona {page}, trafność: {score:.2f}]\n{doc}\n"
            )

        return "\n".join(context_parts)

    def retrieve_and_format(
        self, query: str, top_k: int | None = None, score_threshold: float | None = None
    ) -> str:
        """Retrieve documents and format them into context."""
        results = self.retrieve(query, top_k, score_threshold=score_threshold)
        return self.format_context(results)
