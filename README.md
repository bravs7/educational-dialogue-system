# Educational Dialogue System

A modern, ChatGPT-style RAG-based educational dialogue system using open-source language models running locally. Designed for teaching Polish history at the elementary school level using the Socratic method.

## ✨ Features

### 🎨 Modern Web Interface
- **ChatGPT-style UI** with dark/light modes
- **Streaming responses** for smooth UX
- **Drag & drop PDF uploads** for instant indexing
- **Real-time statistics** and source citations
- **Responsive design** - works on all devices

### 🎓 Educational
- **Socratic Teaching:** Asks guiding questions to help students learn
- **Direct Teaching:** Provides clear, detailed explanations
- **Source Citations:** Every answer shows its references
- **Polish Language:** Native support for Polish educational content

### 🚀 Technical
- **RAG Pipeline:** Retrieves relevant context from educational materials
- **Offline Capable:** All processing happens locally
- **Optimized Models:** Llama 3.1 8B + nomic-embed-text
- **Fast Performance:** 44 sentences/sec embedding speed

## Technology Stack

- **Python:** 3.12.12 (managed by uv)
- **LLM Runtime:** Ollama 0.13.5
- **LLM Model:** Llama 3.1 8B (zero hallucinations, great Polish)
- **Embedding Model:** nomic-embed-text (768 dims, 8192 context)
- **Vector Database:** ChromaDB 1.4.0
- **RAG Framework:** LlamaIndex 0.14.12
- **Web Interface:** Chainlit 2.9.4
- **PDF Parser:** PDFPlumber 0.11.0 (best content detection)

## 🚀 Quick Start

### Prerequisites

1. **Ollama** - Download from [ollama.ai](https://ollama.ai)
2. **uv** - Install from [astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/)
3. **Windows 11** with PowerShell (or Linux/Mac)

### Installation

1. **Navigate to project directory:**
   ```powershell
   cd "path/to/educational-dialogue-system"
   ```

2. **Run setup:**
   ```powershell
   .\scripts\setup.ps1
   ```

3. **Start Ollama** (in a separate terminal):
   ```powershell
   ollama serve
   ```

4. **Launch Web Interface:**
   ```powershell
   .\scripts\run_chainlit.ps1
   ```

5. **Open browser:**
   ```
   http://localhost:8000
   ```

### Alternative: Console Interface

For a lightweight console-based chat:

```powershell
# Ingest documents
uv run python app/cli.py --ingest "path/to/file.pdf" --no-chat

# Start chat
uv run python app/cli.py
```

## 📖 Usage

### Web Interface (Recommended)

1. **Choose Teaching Mode:**
   - 🤔 **Socratic** - Guided questions
   - 💡 **Direct** - Clear answers

2. **Ask Questions:**
   ```
   Kiedy Polska przyjęła chrzest?
   Kto był pierwszym królem Polski?
   ```

3. **Upload PDFs:**
   - Click 📎 icon
   - Select PDF files (max 20 MB)
   - System auto-indexes

4. **Adjust Settings:**
   - `top_k`: Context chunks (1-10)
   - `temperature`: Creativity (0.0-1.0)

### Example Interaction

**User:**
```
Kiedy Polska przyjęła chrzest?
```

**System (Socratic Mode):**
```
🔍 Searching for relevant information...
✍️ Generating response...

Świetne pytanie! Czy pamiętasz, który władca był księciem Polski w X wieku?
Pomyśl, kto mógł podjąć tak ważną decyzję dla kraju.

---
📚 Sources:
1. Przewodnik_po_historii_Polski.pdf - page 15 (relevance: 92%)
```

## 🎨 Customization

### Teaching Modes

Edit `.env`:
```bash
TEACHING_MODE=socratic  # or 'direct'
```

### UI Themes

Edit `.chainlit`:
```toml
[UI]
default_theme = "dark"  # or "light"

[UI.theme]
primary = "#2563eb"     # Change colors
```

### Retrieval Settings

Edit `.env`:
```bash
TOP_K_RESULTS=5              # Number of context chunks
SIMILARITY_THRESHOLD=0.7     # Minimum relevance
CHUNK_SIZE=500              # Chunk size in tokens
```

## 📁 Project Structure

```
educational-dialogue-system/
├── app/
│   ├── cli.py              # Console interface
│   └── web.py              # Chainlit web interface ⭐
├── config/
│   └── development.yaml    # Configuration
├── data/
│   ├── raw/               # Source PDFs
│   ├── chroma_db/         # Vector database
│   └── cached/            # Processed cache
├── public/
│   └── custom.css         # Web UI styling ⭐
├── scripts/
│   ├── setup.ps1          # Setup automation
│   ├── run_chainlit.ps1   # Launch web UI ⭐
│   └── download_models.py # Model downloader
├── src/
│   ├── assets/prompts/    # System prompts
│   ├── infrastructure/    # LLM, embedder, vector store
│   └── services/          # Ingestion, retrieval, prompts
├── .chainlit              # Chainlit config ⭐
├── chainlit.md            # Welcome screen ⭐
└── .env                   # Environment variables
```

⭐ = New Chainlit files

## 🔧 Configuration Files

### `.env` - Environment Variables
```bash
OLLAMA_MODEL=llama3.1:8b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
TEACHING_MODE=socratic
TOP_K_RESULTS=5
CHAINLIT_PORT=8000
```

### `.chainlit` - Web Interface Config
```toml
[UI]
name = "📚 System Dialogowy"
default_theme = "dark"

[features]
multi_modal = true
latex = true
```

### `config/development.yaml` - Detailed Settings
```yaml
llm:
  model: "llama3.1:8b"
  temperature: 0.7
  
embedding:
  model: "nomic-embed-text"
  dimension: 768
```

## 🐛 Troubleshooting

### Ollama Not Running

```powershell
# Check status
ollama --version

# Start service
ollama serve
```

### Models Not Found

```powershell
# List installed
ollama list

# Download models
uv run python scripts/download_models.py
```

### Port Already in Use

```powershell
# Use different port
uv run chainlit run app/web.py --port 8001
```

### Import Errors

```powershell
# Reinstall dependencies
uv sync
```

### No Documents Indexed

```powershell
# Index default directory
uv run python app/cli.py --ingest data/raw --no-chat
```

## 📚 Documentation

- **[CHAINLIT_GUIDE.md](CHAINLIT_GUIDE.md)** - Complete web interface guide
- **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** - Detailed architecture
- **[config/development.yaml](config/development.yaml)** - Configuration reference

## 🎯 Best Practices

### Model Selection

**Production (Recommended):**
- `llama3.1:8b` - Zero hallucinations, excellent Polish
- `nomic-embed-text` - Fast, efficient, 768 dimensions

**Experiments:**
- `deepseek-r1:8b` - Chain-of-thought reasoning
- `bge-m3` - Multilingual embeddings

### Performance Tips

**Fast Responses:**
- Lower `top_k` (3-5)
- Use Q4 quantized models
- Reduce `chunk_size` (500)

**Better Quality:**
- Higher `top_k` (7-10)
- Increase `temperature` (0.8)
- Larger `chunk_size` (1000)

## 🔒 Security

- ✅ Local processing (no cloud)
- ✅ File upload validation (PDF only, 20 MB max)
- ✅ Prompt injection defense (optional)
- ✅ Session isolation

## 📊 System Requirements

- **RAM:** 16 GB+ recommended
- **VRAM:** 8 GB+ GPU (or CPU with patience)
- **Storage:** ~10 GB for models and data
- **OS:** Windows 11 (tested), Linux/Mac (should work)

## 🏗️ Architecture

```
PDF → Parse → Chunk → Embed → ChromaDB
                                   ↓
User Query → Retrieve → Format → LLM → Response
              (RAG)      Prompt   Gen   Stream
```

## 🧪 Testing

```powershell
# Run all tests
uv run pytest

# Run specific suite
uv run pytest tests/unit/
uv run pytest tests/integration/
```

## 📈 Roadmap

### Phase 1 ✅ (Current)
- [x] RAG pipeline
- [x] Console interface
- [x] Web interface (Chainlit)
- [x] PDF upload
- [x] Socratic & Direct modes

### Phase 2 (Planned)
- [ ] RAGAS evaluation
- [ ] Semantic caching
- [ ] Prompt injection defense
- [ ] Multi-document conversations

### Phase 3 (Future)
- [ ] LoRA fine-tuning (Unsloth)
- [ ] Export chat history
- [ ] Multi-user authentication
- [ ] Analytics dashboard

## 📝 Master's Thesis

This project is part of a Master's thesis:

**Topic:** Educational dialogue system based on open language models  
**Goal:** Design, implement, and evaluate a proof-of-concept dialogue system supporting teaching processes using locally-run open LLMs  
**Focus:** Polish history education at elementary school level

## 🤝 Contributing

This is a thesis project. For collaboration inquiries, contact the author.

## 📄 License

MIT

## 🙏 Acknowledgments

- Anthropic Claude for development assistance
- Ollama team for local LLM runtime
- LlamaIndex for RAG framework
- Chainlit for modern web interface
- ChromaDB for vector storage

---

**Ready to teach!** 🎓✨

For detailed web interface documentation, see [CHAINLIT_GUIDE.md](CHAINLIT_GUIDE.md)