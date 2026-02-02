"""
Command-line interface for the educational dialogue system.
"""

import sys
from pathlib import Path

from src.config import get_config
from src.core.logger import get_logger, setup_logger
from src.infrastructure.llm import OllamaLLM
from src.services.ingestion import IngestionService
from src.services.prompt_manager import PromptManager
from src.services.retrieval import RetrievalService

# Setup logger
setup_logger()
logger = get_logger(__name__)


class EducationalChatCLI:
    """Command-line interface for educational chat."""

    def __init__(self):
        """Initialize the CLI application."""
        logger.info("Initializing Educational Dialogue System...")

        # Initialize components
        self.config = get_config()
        self.llm = OllamaLLM()
        self.retrieval = RetrievalService()
        self.prompt_manager = PromptManager()
        self.ingestion = IngestionService()

        # Get system prompt
        self.system_prompt = self.prompt_manager.get_system_prompt()

        logger.info("System initialized successfully")

    def ingest_documents(self, path: str | None = None) -> None:
        """
        Ingest documents from a path or default directory.

        Args:
            path: Path to PDF file or directory (if None, uses default)
        """
        if path:
            path_obj = Path(path)
            if path_obj.is_file():
                count = self.ingestion.ingest_pdf(path_obj)
            elif path_obj.is_dir():
                count = self.ingestion.ingest_directory(path_obj)
            else:
                logger.error(f"Invalid path: {path}")
                return
        else:
            count = self.ingestion.ingest_default_directory()

        print(f"\n✅ Zindeksowano {count} fragmentów dokumentów")

        stats = self.ingestion.get_collection_stats()
        print(f"📊 Kolekcja: {stats['collection_name']}")
        print(f"📚 Łączna liczba fragmentów: {stats['document_count']}\n")

    def chat(self, query: str) -> str:
        """
        Process a user query and generate a response.

        Args:
            query: User query

        Returns:
            Teacher's response
        """
        # Retrieve relevant context
        logger.info(f"Processing query: {query}")
        context = self.retrieval.retrieve_and_format(query)

        # Format message with context
        user_message = self.prompt_manager.format_user_message(query, context)

        # Generate response
        response = self.llm.generate(
            prompt=user_message,
            system=self.system_prompt,
        )

        return response

    def run_interactive(self) -> None:
        """Run interactive chat loop."""
        print("\n" + "=" * 60)
        print("🎓 SYSTEM DIALOGOWY DLA EDUKACJI - HISTORIA POLSKI")
        print("=" * 60)
        print(f"Model: {self.config.llm.model}")
        print(f"Tryb nauczyciela: {self.config.prompts.teaching_mode}")
        print(f"Fragmentów w bazie: {self.retrieval.vector_store.count()}")
        print("\nKomendy specjalne:")
        print("  /quit lub /exit - Zakończ program")
        print("  /stats - Pokaż statystyki")
        print("  /help - Pokaż pomoc")
        print("=" * 60 + "\n")

        while True:
            try:
                # Get user input
                query = input("Ty: ").strip()

                if not query:
                    continue

                # Handle special commands
                if query.lower() in ["/quit", "/exit"]:
                    print("\nDo widzenia! 👋\n")
                    break

                elif query.lower() == "/stats":
                    stats = self.ingestion.get_collection_stats()
                    print("\n📊 Statystyki:")
                    print(f"  Kolekcja: {stats['collection_name']}")
                    print(f"  Fragmentów: {stats['document_count']}\n")
                    continue

                elif query.lower() == "/help":
                    print("\n📖 Pomoc:")
                    print("  Zadawaj pytania dotyczące historii Polski")
                    print("  System odpowie na podstawie zindeksowanych dokumentów")
                    print("  Używaj komend /quit, /stats, /help\n")
                    continue

                # Process query
                print("\nNauczyciel: ", end="", flush=True)
                response = self.chat(query)
                print(response + "\n")

            except KeyboardInterrupt:
                print("\n\nDo widzenia! 👋\n")
                break
            except Exception as e:
                logger.error(f"Error during chat: {e}")
                print(f"\n❌ Błąd: {e}\n")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Educational Dialogue System CLI")
    parser.add_argument(
        "--ingest",
        type=str,
        help="Path to PDF file or directory to ingest",
        default=None,
    )
    parser.add_argument(
        "--no-chat",
        action="store_true",
        help="Don't start interactive chat after ingestion",
    )

    args = parser.parse_args()

    try:
        cli = EducationalChatCLI()

        # Ingest documents if specified
        if args.ingest:
            cli.ingest_documents(args.ingest)

        # Run interactive chat unless disabled
        if not args.no_chat:
            cli.run_interactive()

    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Błąd krytyczny: {e}\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
