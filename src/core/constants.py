"""
Global constants for the educational dialogue system.
"""

# Model types
MODEL_TYPE_LLM = "llm"
MODEL_TYPE_EMBEDDING = "embedding"

# Document types
DOC_TYPE_PDF = "pdf"
DOC_TYPE_TEXT = "text"
DOC_TYPE_MARKDOWN = "markdown"

# Teaching modes
TEACHING_MODE_SOCRATIC = "socratic"
TEACHING_MODE_DIRECT = "direct"
TEACHING_MODE_ADAPTIVE = "adaptive"

# Metadata keys
META_SOURCE = "source"
META_PAGE = "page"
META_CHUNK_ID = "chunk_id"
META_DOC_TYPE = "doc_type"
META_CREATED_AT = "created_at"

# Response types
RESPONSE_ANSWER = "answer"
RESPONSE_QUESTION = "question"
RESPONSE_CLARIFICATION = "clarification"
RESPONSE_UNCERTAINTY = "uncertainty"

# Cache keys
CACHE_TYPE_SEMANTIC = "semantic"
CACHE_TYPE_EXACT = "exact"
