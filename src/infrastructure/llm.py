"""
LLM wrapper for Ollama integration.
"""

from typing import Any

import requests
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import get_config
from src.core.exceptions import OllamaError
from src.core.logger import get_logger

logger = get_logger(__name__)


class OllamaLLM:
    """Wrapper for Ollama LLM API."""

    def __init__(self, model: str | None = None):
        """
        Initialize Ollama LLM.

        Args:
            model: Model name (if None, uses config default)
        """
        config = get_config()
        self.host = config.llm.base_url
        self.model = model or config.llm.model
        self.temperature = config.llm.temperature
        self.max_tokens = config.llm.max_tokens
        self.timeout = config.llm.timeout

        logger.info(f"Initialized OllamaLLM with model: {self.model}")

        # Verify Ollama is running
        self._verify_connection()

    def _verify_connection(self) -> None:
        """Verify Ollama is accessible."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            response.raise_for_status()
            logger.info("Successfully connected to Ollama")
        except Exception as e:
            logger.error(f"Failed to connect to Ollama: {e}")
            raise OllamaError(f"Cannot connect to Ollama at {self.host}: {e}")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate(
        self,
        prompt: str,
        system: str | None = None,
        context: list[str] | None = None,
        stream: bool = False,
    ) -> str:
        """
        Generate text completion.

        Args:
            prompt: User prompt
            system: System prompt
            context: Additional context
            stream: Whether to stream the response

        Returns:
            Generated text
        """
        # Construct full prompt
        full_prompt = prompt
        if context:
            context_str = "\n\n".join(context)
            full_prompt = f"KONTEKST:\n{context_str}\n\nPYTANIE: {prompt}"

        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": stream,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        if system:
            payload["system"] = system

        try:
            logger.debug(f"Generating completion with model: {self.model}")

            response = requests.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=self.timeout,
                stream=stream,
            )
            response.raise_for_status()

            if stream:
                # Handle streaming response
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        import json

                        chunk = json.loads(line)
                        if "response" in chunk:
                            full_response += chunk["response"]
                        if chunk.get("done", False):
                            break
                return full_response
            else:
                # Handle non-streaming response
                result = response.json()
                return result["response"]

        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            raise OllamaError(f"Request timed out after {self.timeout}s")
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            raise OllamaError(f"Request failed: {e}")
        except Exception as e:
            logger.error(f"Unexpected error during generation: {e}")
            raise OllamaError(f"Generation failed: {e}")

    def chat(
        self,
        messages: list[dict[str, str]],
        stream: bool = False,
    ) -> str:
        """
        Chat completion with conversation history.

        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response

        Returns:
            Generated response
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens,
            },
        }

        try:
            logger.debug(f"Chat completion with {len(messages)} messages")

            response = requests.post(
                f"{self.host}/api/chat",
                json=payload,
                timeout=self.timeout,
                stream=stream,
            )
            response.raise_for_status()

            if stream:
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        import json

                        chunk = json.loads(line)
                        if "message" in chunk and "content" in chunk["message"]:
                            full_response += chunk["message"]["content"]
                        if chunk.get("done", False):
                            break
                return full_response
            else:
                result = response.json()
                return result["message"]["content"]

        except Exception as e:
            logger.error(f"Chat completion failed: {e}")
            raise OllamaError(f"Chat failed: {e}")

    def list_models(self) -> list[dict[str, Any]]:
        """
        List available models.

        Returns:
            List of model information
        """
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            response.raise_for_status()
            return response.json().get("models", [])
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            raise OllamaError(f"Cannot list models: {e}")
