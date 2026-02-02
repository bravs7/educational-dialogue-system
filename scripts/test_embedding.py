"""
Test embedding generation with the first chunk from the PDF
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.logger import get_logger, setup_logger
from src.infrastructure.document_parser import PDFParser, TextChunker

setup_logger()
logger = get_logger(__name__)


def main():
    # Parse the PDF
    pdf_path = Path(
        "C:/Users/bravs/OneDrive - bravs/Documents/Claude/Profile/Przewodnik_po_historii_Polski.pdf"
    )

    print("Parsing PDF...")
    parser = PDFParser()
    pages_data = parser.parse_pdf(pdf_path)

    print(f"Extracted {len(pages_data)} pages")

    # Chunk the pages
    print("Creating chunks...")
    chunker = TextChunker()
    chunks = chunker.chunk_pages(pages_data)

    print(f"Created {len(chunks)} chunks")

    # Get the first chunk
    first_chunk_text, first_chunk_meta = chunks[0]

    print("\n" + "=" * 60)
    print("FIRST CHUNK ANALYSIS")
    print("=" * 60)
    print(f"Length: {len(first_chunk_text)} characters")
    print(f"Metadata: {first_chunk_meta}")
    print("\nFirst 500 characters:")
    print("-" * 60)
    print(first_chunk_text[:500])
    print("-" * 60)

    # Test encoding
    print("\nTesting encoding...")
    try:
        encoded = first_chunk_text.encode("utf-8")
        print(f"✓ UTF-8 encoding successful ({len(encoded)} bytes)")
    except Exception as e:
        print(f"✗ UTF-8 encoding failed: {e}")

    # Try to embed it
    print("\nTesting embedding with Ollama API...")

    import requests

    payload = {
        "model": "mxbai-embed-large",
        "prompt": first_chunk_text,
    }

    try:
        response = requests.post(
            "http://localhost:11434/api/embeddings",
            json=payload,
            timeout=120,
        )

        print(f"Status code: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            embedding = result.get("embedding", [])
            print("✓ Embedding successful!")
            print(f"  Dimension: {len(embedding)}")
            print(f"  First 5 values: {embedding[:5]}")
        else:
            print("✗ Embedding failed!")
            print(f"  Response: {response.text}")

    except Exception as e:
        print(f"✗ Exception occurred: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
