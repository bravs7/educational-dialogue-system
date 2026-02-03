"""
Document ingestion pipeline for loading PDFs into the vector store.
"""

from pathlib import Path

from src.config import get_config
from src.core.logger import get_logger
from src.infrastructure.document_parser import PDFParser, TextChunker
from src.infrastructure.vector_store import ChromaVectorStore

logger = get_logger(__name__)


class IngestionService:
    """Service for ingesting documents into the vector store."""

    def __init__(
        self,
        vector_store: ChromaVectorStore | None = None,
        parser: PDFParser | None = None,
        chunker: TextChunker | None = None,
    ):
        """Initialize ingestion service."""
        self.vector_store = vector_store or ChromaVectorStore()
        self.parser = parser or PDFParser()
        self.chunker = chunker or TextChunker()

        logger.info("Initialized IngestionService")

    def ingest_pdf(self, file_path: Path | str) -> int:
        """Ingest a single PDF file."""
        file_path = Path(file_path)

        logger.info(f"Ingesting PDF: {file_path.name}")
        try:
            file_size_mb = file_path.stat().st_size / (1024 * 1024)
            logger.info(f"File size: {file_size_mb:.2f} MB")
        except OSError as exc:
            logger.warning(f"Unable to read file size for {file_path.name}: {exc}")

        # Parse PDF
        pages_data = self.parser.parse_pdf(file_path)
        logger.info(f"Parsed {len(pages_data)} pages from {file_path.name}")

        if not pages_data:
            logger.warning(f"No content extracted from {file_path.name}")
            return 0

        # Chunk pages
        chunks = self.chunker.chunk_pages(pages_data)

        if not chunks:
            logger.warning(f"No chunks created from {file_path.name}")
            return 0

        # Prepare data for vector store
        texts = [chunk_text for chunk_text, _ in chunks]
        metadatas = [metadata for _, metadata in chunks]

        # Generate IDs
        base_id = file_path.stem
        ids = [f"{base_id}_chunk_{i}" for i in range(len(chunks))]

        # Add to vector store
        self.vector_store.add_documents(texts, metadatas, ids)

        logger.info(f"Successfully ingested {file_path.name}: {len(chunks)} chunks")
        return len(chunks)

    def ingest_directory(self, directory: Path | str) -> int:
        """Ingest all PDFs in a directory."""
        directory = Path(directory)

        logger.info(f"Ingesting directory: {directory}")

        pdf_files = list(directory.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {directory}")
            return 0

        total_chunks = 0

        for pdf_file in pdf_files:
            try:
                chunks_added = self.ingest_pdf(pdf_file)
                total_chunks += chunks_added
            except Exception as e:
                logger.error(f"Failed to ingest {pdf_file.name}: {e}")
                continue

        logger.info(
            f"Directory ingestion complete: {total_chunks} total chunks from {len(pdf_files)} files"
        )
        return total_chunks

    def ingest_default_directory(self) -> int:
        """Ingest PDFs from the default source directory."""
        config = get_config()
        source_dir = Path(config.paths.pdf_source)

        return self.ingest_directory(source_dir)

    def delete_document(self, filename: str) -> bool:
        """
        Delete a document by filename.
        This finds the full source path in metadata and deletes corresponding chunks.
        """
        try:
            # 1. Get all metadata to find the full path matches
            # Limiting to 10k to prevent OOM on large DBs
            result = self.vector_store.collection.get(include=["metadatas"], limit=10000)
            metadatas = result.get("metadatas", [])

            target_source = None
            for meta in metadatas:
                if meta and "source" in meta:
                    # Check if filename matches the source path's name
                    if Path(meta["source"]).name == filename:
                        target_source = meta["source"]
                        break

            if target_source:
                logger.info(f"Found source path for {filename}: {target_source}")
                return self.vector_store.delete_documents_by_source(target_source)
            else:
                logger.warning(f"File not found in database: {filename}")
                return False

        except Exception as e:
            logger.error(f"Error executing delete_document: {e}")
            return False

    def get_collection_stats(self) -> dict:
        """Get statistics about the vector store collection."""
        count = self.vector_store.count()

        return {
            "collection_name": self.vector_store.collection_name,
            "document_count": count,
        }
