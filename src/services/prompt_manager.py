"""
Prompt management service for loading and managing prompts.
"""

from pathlib import Path

from src.config import get_config
from src.core.constants import TEACHING_MODE_DIRECT, TEACHING_MODE_SOCRATIC
from src.core.logger import get_logger

logger = get_logger(__name__)


class PromptManager:
    """Manager for loading and selecting prompts."""

    def __init__(self):
        """Initialize prompt manager."""
        self.prompts_dir = Path(__file__).parent.parent / "assets" / "prompts"
        self.config = get_config()
        self._prompts = {}

        # Load prompts
        self._load_prompts()

        if not self._prompts.get("socratic") or not self._prompts.get("direct"):
            raise ValueError("Missing required prompt files (socratic/direct)")

        logger.info("Initialized PromptManager")

    def _load_prompts(self) -> None:
        """Load all prompt templates from files."""
        prompt_files = {
            "socratic": "teacher_socratic.txt",
            "direct": "teacher_direct.txt",
            "safety": "safety_guidelines.txt",
        }

        for name, filename in prompt_files.items():
            file_path = self.prompts_dir / filename

            if file_path.exists():
                with open(file_path, encoding="utf-8") as f:
                    self._prompts[name] = f.read().strip()
                logger.debug(f"Loaded prompt: {name}")
            else:
                logger.warning(f"Prompt file not found: {filename}")

    def get_system_prompt(self, mode: str | None = None) -> str:
        """
        Get the system prompt for a teaching mode.

        Args:
            mode: Teaching mode (if None, uses config default)

        Returns:
            System prompt text
        """
        mode = mode or self.config.prompts.teaching_mode

        if mode == TEACHING_MODE_SOCRATIC:
            base_prompt = self._prompts.get("socratic", "")
        elif mode == TEACHING_MODE_DIRECT:
            base_prompt = self._prompts.get("direct", "")
        else:
            logger.warning(f"Unknown teaching mode: {mode}, using direct")
            base_prompt = self._prompts.get("direct", "")

        # Add safety guidelines
        safety_prompt = self._prompts.get("safety", "")

        if safety_prompt:
            return f"{base_prompt}\n\n{safety_prompt}"

        return base_prompt

    def format_user_message(self, query: str, context: str | None = None) -> str:
        """
        Format user query with optional context.

        Args:
            query: User query
            context: Retrieved context

        Returns:
            Formatted message
        """
        if context:
            return f"KONTEKST:\n{context}\n\nPYTANIE UCZNIA: {query}"
        return query
