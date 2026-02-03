# Project Recommendations & Alignment Notes

This document summarizes the current state of the Educational Dialogue System, the fixes applied, and the remaining recommendations to keep the implementation aligned with documentation and thesis goals.

## ✅ Fixes Applied (Now in Code)

1. **Lowered retrieval threshold**
   - Updated `similarity_threshold` to **0.35** to avoid dropping relevant chunks for harder queries.
   - File: `config/development.yaml`.

2. **Prompt validation (fail-fast)**
   - `PromptManager` now validates that *both* `socratic` and `direct` prompts are loaded.
   - Prevents runtime failures caused by missing prompt files.
   - File: `src/services/prompt_manager.py`.

3. **Ingestion progress logging**
   - Added file size and parsed page count logs for large PDF ingest operations.
   - File: `src/services/ingestion.py`.

4. **Chainlit persistence resilience**
   - Added `try/except` around persistence writes so chat UI doesn’t crash on DB issues.
   - File: `src/infrastructure/chainlit_persistence.py`.

5. **Polish language quality metric**
   - Added `polish_quality_score` metric to LLM benchmark outputs.
   - Simple heuristic based on Polish diacritics and English phrases.
   - File: `benchmarks/benchmark_llm.py`.

---

## ⚠️ Recommended Follow-ups (Docs & Consistency)

### 1) Documentation alignment
Some documentation files still conflict with the actual runtime configuration.

**Mismatch examples:**
- `README.md` declares Llama 3.1 + nomic-embed-text.
- `PROJECT_STRUCTURE.md` mentions Llama 3.3 + mxbai-embed-large and PyMuPDF as primary parser.

**Recommendation:**
- Choose the canonical stack (currently used in `config/development.yaml`) and align all docs.

---

### 2) `.env` vs YAML config
Code reads only `config/development.yaml`, but README references `.env`.

**Recommendation:**
- Either add `.env` integration in `src/config.py` **or** remove `.env` from docs and update the README.

---

### 3) Chainlit upload restrictions
Your README says “PDF-only, 20 MB max” but Chainlit is set to accept any file type up to 500 MB.

**Recommendation:**
- Update `.chainlit/config.toml` to enforce PDF-only and size limits consistent with README and security goals.

---

### 4) Docling configuration
`docling` is listed in config and dependencies but is not implemented in the parser.

**Recommendation:**
- Implement Docling parsing, or remove it from config options until ready.

---

## ✅ Thesis Alignment Checklist

| Requirement | Status | Notes |
|---|---|---|
| RAG pipeline | ✅ Done | PDF → Chunk → Embed → ChromaDB → Retrieve |
| Local LLMs | ✅ Done | Ollama + Llama/Bielik support |
| Polish language focus | ✅ Done | Prompts in PL + new quality metric |
| Socratic teaching | ✅ Done | Configurable modes |
| Offline operation | ✅ Done | No cloud dependencies |
| Evaluation | 🟡 Partial | Benchmarks OK; RAGAS still optional |
| Web interface | ✅ Done | Chainlit UI |
| Reproducibility | ✅ Done | Scripts + README |

---

## 🧭 Suggested Next Steps (Priority)

### Priority 1 (Docs & Consistency)
- Update `README.md` and `PROJECT_STRUCTURE.md` to match current config.
- Decide on `.env` vs YAML config and align docs accordingly.

### Priority 2 (System Hardening)
- Enforce file upload restrictions in Chainlit config.
- Decide whether Docling is supported or remove from config.

### Priority 3 (Evaluation)
- Add RAGAS evaluation pipeline once time allows.
- Extend Polish language quality metric beyond heuristics (optional).

---

If you want, I can implement the documentation and Chainlit upload fixes in the next pass.
