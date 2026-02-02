# Educational Dialogue System - Project Structure

## Created: January 2026
## Technology Stack Version: Production-Ready

---

## Quick Start

### Prerequisites
1. **Ollama** (v0.13.5+) - Running locally
2. **uv** (v0.9.22+) - Python package manager
3. **Python** 3.12.12 (managed by uv)
4. **Windows 11** with PowerShell

### Setup Steps

1. **Navigate to project directory:**
   ```powershell
   cd "C:\Users\bravs\OneDrive - bravs\Documents\Claude\Profile 2\educational-dialogue-system"
   ```

2. **Run setup script:**
   ```powershell
   .\scripts\setup.ps1
   ```

3. **Start Ollama (if not running):**
   ```powershell
   ollama serve
   ```

4. **Quick test with the PDF:**
   ```powershell
   .\scripts\quickstart.ps1
   ```

---

## Project Architecture

### Core Components

#### 1. **Infrastructure Layer** (`src/infrastructure/`)
- `llm.py` - Ollama LLM wrapper with retry logic
- `embedder.py` - Embedding model wrapper  
- `vector_store.py` - ChromaDB integration
- `document_parser.py` - PDF parsing (PyMuPDF + future Docling)

#### 2. **Service Layer** (`src/services/`)
- `ingestion.py` - Document ingestion pipeline
- `retrieval.py` - RAG retrieval service
- `prompt_manager.py` - Prompt template management

#### 3. **Application Layer** (`app/`)
- `cli.py` - Console-based interactive interface

#### 4. **Core Utilities** (`src/core/`)
- `config.py` - Configuration management
- `logger.py` - Logging setup
- `exceptions.py` - Custom exceptions
- `constants.py` - Global constants

---

## Configuration

### Environment Variables (`.env`)
```
OLLAMA_MODEL=llama3.3:8b
OLLAMA_EMBEDDING_MODEL=mxbai-embed-large
TEACHING_MODE=socratic
TOP_K_RESULTS=5
CHUNK_SIZE=1000
```

### YAML Configuration (`config/development.yaml`)
Detailed settings for:
- Model parameters (temperature, max_tokens)
- Chunking strategy
- Retrieval thresholds
- Teacher behavior

---

## Usage

### 1. Ingest Documents

**Single PDF:**
```powershell
uv run python app/cli.py --ingest "path/to/file.pdf" --no-chat
```

**Directory of PDFs:**
```powershell
uv run python app/cli.py --ingest "data/raw" --no-chat
```

**Default directory (./data/raw):**
```powershell
uv run python app/cli.py --ingest data/raw --no-chat
```

### 2. Interactive Chat

```powershell
uv run python app/cli.py
```

**Special commands:**
- `/quit` or `/exit` - Exit
- `/stats` - Show collection statistics
- `/help` - Show help

---

## Teaching Modes

### Socratic Mode (Default)
- Asks guiding questions
- Encourages step-by-step thinking
- Uses positive reinforcement
- Example: "Jaki król był pierwszym władcą Polski?"

### Direct Mode
- Provides direct answers
- Clear explanations
- Uses examples
- Example: "Polska przyjęła chrzest w 966 roku..."

Switch mode in `.env`: `TEACHING_MODE=socratic` or `TEACHING_MODE=direct`

---

## Data Flow

```
PDF File
  ↓
PDFParser (PyMuPDF)
  ↓
TextChunker (1000 tokens, 200 overlap)
  ↓
OllamaEmbedder (mxbai-embed-large)
  ↓
ChromaDB Vector Store
  ↓
User Query
  ↓
RetrievalService (Top 5, similarity > 0.7)
  ↓
PromptManager (Formats with context)
  ↓
OllamaLLM (llama3.3:8b)
  ↓
Response to User
```

---

## File Organization

### Source Code (`src/`)
```
src/
├── config.py              # Main config loader
├── assets/
│   └── prompts/          # System prompts
│       ├── teacher_socratic.txt
│       ├── teacher_direct.txt
│       └── safety_guidelines.txt
├── core/                 # Core utilities
├── infrastructure/       # External integrations
├── services/            # Business logic
└── schemas/             # Data models (future)
```

### Data (`data/`)
```
data/
├── raw/                 # Source PDFs
├── cached/              # Processed cache
├── chroma_db/          # Vector database
├── evaluation/         # Test data
└── experiments/        # Results
```

---

## Testing

### Run All Tests
```powershell
uv run pytest
```

### Run Specific Test Suite
```powershell
uv run pytest tests/unit/
uv run pytest tests/integration/
```

---

## Troubleshooting

### Ollama Connection Issues
1. Check if Ollama is running: `ollama --version`
2. Verify service: `curl http://localhost:11434/api/tags`
3. Restart: `ollama serve`

### Model Not Found
```powershell
ollama list                    # Check installed models
ollama pull llama3.3:8b       # Download LLM
ollama pull mxbai-embed-large # Download embedder
```

### Import Errors
```powershell
uv sync  # Reinstall dependencies
```

### Vector Store Errors
```powershell
# Reset collection (WARNING: deletes all data)
uv run python -c "from src.infrastructure.vector_store import ChromaVectorStore; ChromaVectorStore().reset()"
```

---

## Next Steps

### Phase 1 (Current - Prototype)
- ✅ Basic RAG pipeline
- ✅ Console interface
- ✅ PyMuPDF parser
- ✅ Socratic & Direct modes

### Phase 2 (Planned)
- [ ] Docling integration for better PDF parsing
- [ ] Semantic caching
- [ ] Prompt injection defense
- [ ] RAGAS evaluation

### Phase 3 (Future)
- [ ] Chainlit web interface
- [ ] LoRA fine-tuning (Unsloth)
- [ ] Multi-document conversation
- [ ] Export chat history

---

## Dependencies

### Core (Required)
- `llama-index==0.14.12` - RAG framework
- `chromadb==1.4.0` - Vector database
- `pymupdf==1.26.7` - PDF parsing
- `pydantic>=2.0.0` - Data validation

### Infrastructure
- `loguru>=0.7.0` - Logging
- `tenacity>=8.0.0` - Retry logic
- `pyyaml>=6.0.0` - Config files

### Future Additions
- `chainlit==2.9.4` - Web UI
- `docling==2.66.0` - Advanced PDF parsing
- `ragas==0.4.2` - RAG evaluation
- `pytest==9.0.2` - Testing

---

## License
MIT

---

## Support
For issues or questions, refer to:
- Thesis supervisor meetings notes
- Project documentation in `docs/`
- Configuration examples in `config/`
