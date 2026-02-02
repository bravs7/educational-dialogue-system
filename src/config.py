"""
Configuration Management
Educational Dialogue System
"""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field

# ============================================================
# NESTED CONFIG MODELS
# ============================================================


class AppConfig(BaseModel):
    """Application metadata."""

    name: str = "Educational Dialogue System"
    version: str = "0.1.0"
    environment: str = "development"
    debug: bool = True


class LoggingConfig(BaseModel):
    """Logging configuration."""

    level: str = "INFO"
    format: str = "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    rotation: str = "10 MB"
    retention: str = "1 week"
    log_dir: str = "./logs"


class PathsConfig(BaseModel):
    """File paths configuration."""

    pdf_source: str = "./data/raw"
    docling_cache: str = "./data/cached/docling_json"
    markdown_cache: str = "./data/cached/docling_markdown"
    vector_db: str = "./data/chroma_db"
    evaluation: str = "./data/evaluation"
    experiments: str = "./data/experiments"


class PDFConfig(BaseModel):
    """PDF processing configuration."""

    parser: Literal["pymupdf", "docling", "pdfplumber"] = "pdfplumber"  # Added pdfplumber
    chunk_size: int = 500
    chunk_overlap: int = 100
    chunk_strategy: Literal["sentence", "fixed", "semantic"] = "sentence"


class EmbeddingConfig(BaseModel):
    """Embedding model configuration."""

    provider: str = "ollama"
    model: str = "nomic-embed-text"
    dimension: int = 768
    batch_size: int = 32
    max_context_length: int = 8192  # Added for nomic-embed-text


class LLMConfig(BaseModel):
    """LLM configuration."""

    provider: str = "ollama"
    model: str = "llama3.1:8b"
    base_url: str = "http://localhost:11434"
    temperature: float = 0.7
    max_tokens: int = 2048
    top_p: float = 0.9
    timeout: int = 120
    max_retries: int = 3


class VectorStoreConfig(BaseModel):
    """Vector store configuration."""

    type: str = "chromadb"
    collection_name: str = "polish_history_docs"
    distance_metric: Literal["cosine", "l2", "ip"] = "cosine"
    persist_directory: str = "./data/chroma_db"


class RetrievalConfig(BaseModel):
    """RAG retrieval configuration."""

    top_k: int = 5
    similarity_threshold: float = 0.7
    reranking: bool = False
    hybrid_search: bool = False


class PromptsConfig(BaseModel):
    """Prompts configuration."""

    system_prompt_path: str = "./src/assets/prompts/teacher_socratic.txt"
    teaching_mode: Literal["socratic", "direct"] = "socratic"
    language: str = "polish"
    safety_guidelines_path: str = "./src/assets/prompts/safety_guidelines.txt"


class SecurityConfig(BaseModel):
    """Security configuration."""

    enable_prompt_injection_defense: bool = True
    max_input_length: int = 4096
    allowed_file_types: list[str] = [".pdf"]
    enable_content_filtering: bool = True


class PerformanceConfig(BaseModel):
    """Performance configuration."""

    enable_semantic_cache: bool = True
    cache_similarity_threshold: float = 0.95
    batch_size: int = 10
    max_concurrent_requests: int = 5


class EvaluationConfig(BaseModel):
    """Evaluation configuration."""

    metrics: list[str] = ["faithfulness", "context_precision", "answer_relevancy"]
    ground_truth_path: str = "./data/evaluation/ground_truth.jsonl"
    test_cases_path: str = "./data/evaluation/manual_test_cases.yaml"


class ThinkingLLMConfig(BaseModel):
    """Optional thinking LLM configuration (e.g., DeepSeek-R1)."""

    enabled: bool = False
    model: str = "deepseek-r1:8b"
    use_for_complex_queries: bool = True
    min_query_length: int = 50


# ============================================================
# MAIN CONFIG
# ============================================================


class Config(BaseModel):
    """Main application configuration."""

    app: AppConfig = Field(default_factory=AppConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)
    pdf: PDFConfig = Field(default_factory=PDFConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    vector_store: VectorStoreConfig = Field(default_factory=VectorStoreConfig)
    retrieval: RetrievalConfig = Field(default_factory=RetrievalConfig)
    prompts: PromptsConfig = Field(default_factory=PromptsConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    thinking_llm: ThinkingLLMConfig = Field(default_factory=ThinkingLLMConfig)

    class Config:
        # Allow extra fields during development
        extra = "allow"


# ============================================================
# CONFIG LOADER
# ============================================================


def load_config(environment: str = "development") -> Config:
    """
    Load configuration from YAML file.

    Args:
        environment: Environment name (development, production, testing)

    Returns:
        Config object
    """
    # Determine project root
    project_root = Path(__file__).parent.parent
    config_path = project_root / "config" / f"{environment}.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    # Load YAML
    with open(config_path, encoding="utf-8") as f:
        config_data = yaml.safe_load(f)

    # Convert to Config object
    return Config(**config_data)


# ============================================================
# SINGLETON PATTERN
# ============================================================

_config: Config | None = None


def get_config(environment: str | None = None) -> Config:
    """
    Get configuration singleton.

    Args:
        environment: Environment name (development, production, testing)
                    If None, uses 'development'

    Returns:
        Config object
    """
    global _config
    if _config is None:
        env = environment or "development"
        _config = load_config(env)
    return _config


def reset_config():
    """Reset configuration singleton (useful for testing)."""
    global _config
    _config = None


# ============================================================
# CONVENIENCE FUNCTIONS
# ============================================================


def get_project_root() -> Path:
    """Get project root directory."""
    return Path(__file__).parent.parent


def get_data_dir() -> Path:
    """Get data directory."""
    return get_project_root() / "data"


def get_log_dir() -> Path:
    """Get log directory."""
    config = get_config()
    log_dir = Path(config.logging.log_dir)
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir


def get_vector_db_path() -> Path:
    """Get vector database path."""
    config = get_config()
    db_path = Path(config.vector_store.persist_directory)
    db_path.mkdir(parents=True, exist_ok=True)
    return db_path
