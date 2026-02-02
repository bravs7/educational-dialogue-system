"""
Custom exceptions for the educational dialogue system.
"""


class BaseAppException(Exception):
    """Base exception for application errors."""
    pass


class ConfigurationError(BaseAppException):
    """Raised when there's a configuration error."""
    pass


class OllamaError(BaseAppException):
    """Raised when Ollama API fails."""
    pass


class DocumentProcessingError(BaseAppException):
    """Raised when document processing fails."""
    pass


class VectorStoreError(BaseAppException):
    """Raised when vector store operations fail."""
    pass


class EmbeddingError(BaseAppException):
    """Raised when embedding generation fails."""
    pass


class RetrievalError(BaseAppException):
    """Raised when retrieval fails."""
    pass


class PromptInjectionDetected(BaseAppException):
    """Raised when potential prompt injection is detected."""
    pass
