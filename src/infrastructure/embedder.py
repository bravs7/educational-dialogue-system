"""
Optimized embedding with connection pooling and improved batching
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.config import get_config
from src.core.logger import get_logger

logger = get_logger(__name__)


class OllamaEmbedder:
    """Optimized embedder with connection pooling and retry logic."""

    def __init__(self, model: str | None = None):
        """Initialize embedder with connection pooling."""
        config = get_config()
        self.host = config.llm.base_url
        self.model = model or config.embedding.model
        self.timeout = config.llm.timeout
        self.max_chars = 6000
        self.dimension = config.embedding.dimension

        # Batching configuration
        self.batch_size = 32
        self.max_workers = 8

        # Create session with connection pooling
        self.session = self._create_session()

        logger.info(
            f"Initialized OllamaEmbedder (batch={self.batch_size}, "
            f"workers={self.max_workers}, dim={self.dimension})"
        )

    def _create_session(self) -> requests.Session:
        """Create HTTP session with connection pooling and retry logic."""
        session = requests.Session()

        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["POST"],
        )

        # Configure connection pooling
        adapter = HTTPAdapter(
            pool_connections=self.max_workers,
            pool_maxsize=self.max_workers * 2,
            max_retries=retry_strategy,
        )

        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def _clean_and_truncate_text(self, text: str) -> str:
        """Clean and truncate text to fit model limits."""
        text = text.strip()

        # Ensure UTF-8 encoding
        try:
            text.encode("utf-8")
        except UnicodeEncodeError:
            text = text.encode("utf-8", errors="ignore").decode("utf-8")

        # Smart truncation
        if len(text) > self.max_chars:
            text = text[: self.max_chars]
            # Try to cut at sentence boundary
            last_period = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
            if last_period > self.max_chars * 0.8:
                text = text[: last_period + 1]
            else:
                # Fall back to word boundary
                last_space = text.rfind(" ")
                if last_space > 0:
                    text = text[:last_space]

        return text

    def _embed_single(self, text: str, index: int = 0) -> list[float]:
        """Embed single text using pooled connection."""
        text = self._clean_and_truncate_text(text)

        if not text:
            return [0.0] * self.dimension

        payload = {"model": self.model, "prompt": text}

        try:
            response = self.session.post(
                f"{self.host}/api/embeddings", json=payload, timeout=self.timeout
            )

            if response.status_code != 200:
                logger.error(f"Embedding failed for text {index}: {response.status_code}")
                return [0.0] * self.dimension

            result = response.json()
            embedding = result.get("embedding")

            if not embedding:
                logger.error(f"No embedding in response for text {index}")
                return [0.0] * self.dimension

            return embedding

        except Exception as e:
            logger.error(f"Error embedding text {index}: {e}")
            return [0.0] * self.dimension

    def embed_text(self, text: str) -> list[float]:
        """Embed single text."""
        return self._embed_single(text, 0)

    def embed_batch(self, texts: list[str], batch_size: int | None = None) -> list[list[float]]:
        """
        Embed batch of texts with parallel processing.

        Args:
            texts: List of texts to embed
            batch_size: Batch size (uses instance default if None)

        Returns:
            List of embeddings
        """
        total = len(texts)
        logger.info(f"Embedding {total} texts with {self.max_workers} workers...")

        embeddings = [None] * total
        failed_count = 0
        start_time = time.time()

        # Use ThreadPoolExecutor for parallel requests
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_index = {
                executor.submit(self._embed_single, text, i): i for i, text in enumerate(texts)
            }

            # Collect results as they complete
            completed = 0
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    embeddings[index] = future.result()
                    completed += 1

                    # Log progress periodically
                    if completed % 25 == 0 or completed == total:
                        elapsed = time.time() - start_time
                        rate = completed / elapsed if elapsed > 0 else 0
                        eta = (total - completed) / rate if rate > 0 else 0
                        logger.info(
                            f"Progress: {completed}/{total} ({completed * 100 // total}%) | "
                            f"Rate: {rate:.1f} emb/s | ETA: {eta:.0f}s"
                        )
                except Exception as e:
                    logger.error(f"Failed to get result for text {index}: {e}")
                    embeddings[index] = [0.0] * self.dimension
                    failed_count += 1

        elapsed = time.time() - start_time
        rate = total / elapsed if elapsed > 0 else 0
        logger.info(
            f"Embedded {total} texts in {elapsed:.1f}s ({rate:.1f} emb/s, {failed_count} failed)"
        )

        return embeddings

    def get_embedding_dimension(self) -> int:
        """Get embedding dimension."""
        return self.dimension

    def close(self):
        """Close the HTTP session."""
        if hasattr(self, "session"):
            self.session.close()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with cleanup."""
        self.close()
