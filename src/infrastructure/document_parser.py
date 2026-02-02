"""
Document parsing utilities for PDF files.
"""

from pathlib import Path

from src.config import get_config
from src.core.exceptions import DocumentProcessingError
from src.core.logger import get_logger

logger = get_logger(__name__)


class PDFParser:
    """PDF document parser supporting multiple backends."""

    def __init__(self):
        """Initialize PDF parser."""
        config = get_config()
        self.parser_type = config.pdf.parser
        logger.info(f"Initialized PDFParser (parser={self.parser_type})")

    def parse_pdf(self, file_path: Path) -> list[tuple[str, dict]]:
        """
        Parse PDF file and extract text with metadata.

        Args:
            file_path: Path to PDF file

        Returns:
            List of (text, metadata) tuples, one per page
        """
        if not file_path.exists():
            raise DocumentProcessingError(f"File not found: {file_path}")

        if self.parser_type == "pdfplumber":
            return self._parse_with_pdfplumber(file_path)
        elif self.parser_type == "pymupdf":
            return self._parse_with_pymupdf(file_path)
        elif self.parser_type == "docling":
            logger.warning("Docling parsing not yet implemented, falling back to PDFPlumber")
            return self._parse_with_pdfplumber(file_path)
        else:
            logger.warning(f"Unknown parser: {self.parser_type}, using PDFPlumber")
            return self._parse_with_pdfplumber(file_path)

    def _parse_with_pdfplumber(self, file_path: Path) -> list[tuple[str, dict]]:
        """
        Parse PDF using PDFPlumber (WINNER - best content detection).

        Args:
            file_path: Path to PDF file

        Returns:
            List of (text, metadata) tuples
        """
        try:
            import pdfplumber
        except ImportError:
            logger.error("pdfplumber not installed, falling back to PyMuPDF")
            return self._parse_with_pymupdf(file_path)

        try:
            logger.info(f"Parsing PDF with PDFPlumber: {file_path.name}")
            pages_data = []

            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)

                for page_num, page in enumerate(pdf.pages):
                    # Extract text
                    text = page.extract_text()

                    # Skip empty pages
                    if not text or not text.strip():
                        logger.debug(f"Skipping empty page {page_num + 1}")
                        continue

                    metadata = {
                        "source": str(file_path),
                        "page": page_num + 1,
                        "total_pages": total_pages,
                    }

                    pages_data.append((text, metadata))

            logger.info(f"Extracted {len(pages_data)} pages from {file_path.name}")
            return pages_data

        except Exception as e:
            logger.error(f"Failed to parse PDF with PDFPlumber: {e}")
            raise DocumentProcessingError(f"Cannot parse PDF {file_path}: {e}")

    def _parse_with_pymupdf(self, file_path: Path) -> list[tuple[str, dict]]:
        """
        Parse PDF using PyMuPDF (fallback).

        Args:
            file_path: Path to PDF file

        Returns:
            List of (text, metadata) tuples
        """
        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise DocumentProcessingError("Neither pdfplumber nor PyMuPDF is installed")

        try:
            logger.info(f"Parsing PDF with PyMuPDF: {file_path.name}")
            doc = fitz.open(file_path)
            pages_data = []

            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()

                # Skip empty pages
                if not text.strip():
                    logger.debug(f"Skipping empty page {page_num + 1}")
                    continue

                metadata = {
                    "source": str(file_path),
                    "page": page_num + 1,
                    "total_pages": len(doc),
                }

                pages_data.append((text, metadata))

            doc.close()
            logger.info(f"Extracted {len(pages_data)} pages from {file_path.name}")
            return pages_data

        except Exception as e:
            logger.error(f"Failed to parse PDF: {e}")
            raise DocumentProcessingError(f"Cannot parse PDF {file_path}: {e}")

    def parse_directory(self, directory: Path) -> list[tuple[str, dict]]:
        """
        Parse all PDF files in a directory.

        Args:
            directory: Directory containing PDF files

        Returns:
            List of (text, metadata) tuples from all PDFs
        """
        if not directory.exists() or not directory.is_dir():
            raise DocumentProcessingError(f"Invalid directory: {directory}")

        all_pages = []
        pdf_files = list(directory.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {directory}")
            return []

        logger.info(f"Found {len(pdf_files)} PDF files in {directory}")

        for pdf_file in pdf_files:
            try:
                pages = self.parse_pdf(pdf_file)
                all_pages.extend(pages)
            except Exception as e:
                logger.error(f"Failed to parse {pdf_file.name}: {e}")
                continue

        logger.info(f"Total pages extracted: {len(all_pages)}")
        return all_pages


class TextChunker:
    """Text chunking utility with improved multi-level splitting."""

    def __init__(self):
        """Initialize text chunker."""
        config = get_config()
        self.chunk_size = config.pdf.chunk_size
        self.chunk_overlap = config.pdf.chunk_overlap

        # Multiple separators in order of preference
        self.separators = [
            "\n\n\n",  # Multiple blank lines (paragraphs)
            "\n\n",  # Double newline (paragraph break)
            "\n",  # Single newline
            ". ",  # Sentence end
            ", ",  # Comma
            " ",  # Space (word boundary)
        ]

        logger.info(
            f"Initialized TextChunker (size={self.chunk_size}, overlap={self.chunk_overlap})"
        )

    def _split_text_recursive(self, text: str, separators: list[str]) -> list[str]:
        """
        Recursively split text using multiple separators.

        Args:
            text: Text to split
            separators: List of separators to try (in order)

        Returns:
            List of text segments
        """
        if not separators:
            # No more separators, return as-is
            return [text] if text else []

        separator = separators[0]
        remaining_separators = separators[1:]

        # Split by current separator
        segments = text.split(separator)

        # Process each segment
        final_segments = []
        for segment in segments:
            if not segment.strip():
                continue

            # If segment is still too long, split recursively
            if len(segment) > self.chunk_size:
                sub_segments = self._split_text_recursive(segment, remaining_separators)
                final_segments.extend(sub_segments)
            else:
                final_segments.append(segment)

        return final_segments

    def chunk_text(self, text: str, metadata: dict | None = None) -> list[tuple[str, dict]]:
        """
        Split text into chunks with improved multi-level splitting.

        Args:
            text: Input text
            metadata: Base metadata to include with each chunk

        Returns:
            List of (chunk_text, metadata) tuples
        """
        if not text.strip():
            return []

        # First, try to split into segments using our separator hierarchy
        segments = self._split_text_recursive(text, self.separators)

        # Now combine segments into chunks of appropriate size
        chunks = []
        current_chunk = ""
        chunk_id = 0

        for segment in segments:
            segment = segment.strip()
            if not segment:
                continue

            # Calculate if adding this segment would exceed chunk size
            potential_length = len(current_chunk) + len(segment)

            if potential_length > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_metadata = {**(metadata or {}), "chunk_id": chunk_id}
                chunks.append((current_chunk.strip(), chunk_metadata))

                # Start new chunk with overlap
                if self.chunk_overlap > 0:
                    # Take last N characters as overlap
                    overlap_text = current_chunk[-self.chunk_overlap :].strip()
                    current_chunk = overlap_text + " " + segment if overlap_text else segment
                else:
                    current_chunk = segment

                chunk_id += 1
            else:
                # Add to current chunk
                if current_chunk:
                    current_chunk += " " + segment
                else:
                    current_chunk = segment

        # Add final chunk
        if current_chunk.strip():
            chunk_metadata = {**(metadata or {}), "chunk_id": chunk_id}
            chunks.append((current_chunk.strip(), chunk_metadata))

        logger.debug(f"Created {len(chunks)} chunks from text")
        return chunks

    def chunk_pages(self, pages_data: list[tuple[str, dict]]) -> list[tuple[str, dict]]:
        """
        Chunk multiple pages of text.

        Args:
            pages_data: List of (text, metadata) tuples

        Returns:
            List of (chunk_text, metadata) tuples
        """
        all_chunks = []

        for text, metadata in pages_data:
            chunks = self.chunk_text(text, metadata)
            all_chunks.extend(chunks)

        logger.info(f"Created {len(all_chunks)} total chunks from {len(pages_data)} pages")
        return all_chunks
