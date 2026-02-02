# 🎯 Comprehensive Benchmark Suite
## Educational Dialogue System - Performance Testing

Profesjonalny system testowania wydajności zgodny z najlepszymi praktykami 2026 (MLOps/LLMOps).

---

## 📋 Przegląd Benchmarków

### 1. **LLM Models** (10 modeli)
Testuje standardowe modele językowe dla polskiej edukacji.

**Modele:**
- llama3.3:8b, llama3.1:8b
- mistral:7b, gemma2:9b
- qwen2.5:7b, phi4:14b
- aya:8b, dolphin-llama3:8b
- openchat:7b, neural-chat:7b

**Metryki:**
- Czas generacji (ms)
- Tokens/second
- Długość odpowiedzi
- Jakość odpowiedzi (poprawność faktyczna)

### 2. **Thinking Models** (5 modeli)
Testuje modele z rozumowaniem Chain-of-Thought.

**Modele:**
- deepseek-r1:8b (reasoning leader)
- llama3.3:8b (z CoT)
- qwen2.5:7b (z CoT)
- mistral:7b, gemma2:9b

**Metryki:**
- Czas myślenia
- Głębokość rozumowania
- Jakość końcowej odpowiedzi

### 3. **Embedding Models** (5 modeli)
Testuje modele wektoryzacji dla języka polskiego.

**Modele:**
- nomic-embed-text (768D)
- mxbai-embed-large (1024D)
- bge-m3 (multilingual)
- multilingual-e5-large
- paraphrase-multilingual-mpnet

**Metryki:**
- Czas embeddingu (ms/text)
- Throughput (texts/s)
- Semantic similarity accuracy
- Polish language quality

### 4. **PDF Parsers** (3 parsery)
Testuje różne metody ekstrakcji tekstu z PDF.

**Parsery:**
- PDFPlumber (winner)
- PyMuPDF (fallback)
- Docling (advanced)

**Metryki:**
- Czas parsowania
- Jakość ekstrakcji tekstu
- Obsługa wzorów matematycznych

### 5. **Chunking Strategies** (4 strategie)
Testuje różne metody podziału dokumentów.

**Strategie:**
- Sentence-based (default)
- Fixed-size
- Semantic
- Recursive

**Metryki:**
- Liczba chunków
- Średnia długość
- Semantic coherence

### 6. **RAG Pipeline** (End-to-End)
Testuje pełny pipeline od zapytania do odpowiedzi.

**Konfiguracje:**
- 3 embedding models
- 3 LLM models
- Różne top_k i similarity thresholds

**Metryki:**
- Czas całkowity
- Czas retrievalu vs generacji
- Relevance@K
- Faithfulness
- Answer quality

---

## 🚀 Quick Start

### Instalacja

```powershell
# 1. Utwórz folder benchmarks
New-Item -ItemType Directory -Path "benchmarks" -Force

# 2. Skopiuj skrypty z artifacts do folderu benchmarks/
# (Master orchestrator + wszystkie benchmark_*.py)

# 3. Upewnij się, że Ollama działa
ollama serve
```

### Uruchomienie

#### Wszystkie benchmarki (PEŁNY TEST)
```powershell
uv run python benchmarks/run_all.py --suite all
```

⏱️ **Szacowany czas:** 2-4 godziny (w zależności od sprzętu)

#### Pojedyncze benchmarki
```powershell
# LLM Models
uv run python benchmarks/run_all.py --suite llm

# Thinking Models
uv run python benchmarks/run_all.py --suite thinking

# Embedding Models
uv run python benchmarks/run_all.py --suite embedding

# RAG Pipeline
uv run python benchmarks/run_all.py --suite rag
```

#### Bezpośrednie uruchomienie pojedynczego benchmarku
```powershell
uv run python benchmarks/benchmark_llm.py --output ./data/experiments/benchmarks
```

---

## 📊 Wyniki

### Lokalizacja
Wszystkie wyniki są zapisywane w:
```
data/experiments/benchmarks/run_YYYYMMDD_HHMMSS/
```

### Pliki wynikowe

**1. benchmark_summary.json** - Podsumowanie całego run'u
```json
{
  "timestamp": "20260117_143022",
  "suites_run": ["llm", "embedding", "rag"],
  "results": { ... }
}
```

**2. benchmark_llm_results.json** - Wyniki LLM
```json
{
  "models_tested": 10,
  "results": [
    {
      "model": "llama3.1:8b",
      "tests": [
        {
          "prompt_id": "basic_fact",
          "generation_time_ms": 1243.5,
          "tokens_per_second": 45.2,
          "answer": "Polska przyjęła chrzest...",
          "contains_expected": true
        }
      ]
    }
  ]
}
```

**3. benchmark_embedding_results.json** - Wyniki embedding
**4. benchmark_thinking_results.json** - Wyniki thinking models
**5. benchmark_rag_pipeline_results.json** - Wyniki RAG

### Wizualizacja

Wyniki można wizualizować używając:
- Pandas (Python)
- Excel/CSV export
- Plotly (interactive charts)

Przykład:
```python
import json
import pandas as pd

with open("benchmark_llm_results.json") as f:
    data = json.load(f)

# Convert to DataFrame
df = pd.json_normalize(data["results"], record_path="tests", meta=["model"])
print(df.groupby("model")["generation_time_ms"].mean())
```

---

## 🎯 Best Practices

### 1. Przed uruchomieniem
- ✅ Sprawdź czy Ollama działa: `ollama list`
- ✅ Pobierz modele ręcznie (opcjonalnie): `ollama pull llama3.1:8b`
- ✅ Upewnij się, że masz ~20GB wolnego miejsca (modele + wyniki)

### 2. Podczas testów
- 🔥 GPU będzie pracować na 100% - to normalne
- ⏱️ Pierwsze uruchomienie może być wolniejsze (pobieranie modeli)
- 💾 Wyniki są zapisywane na bieżąco (safe)

### 3. Po testach
- 📊 Sprawdź `benchmark_summary.json` dla quick overview
- 📈 Analizuj szczegółowe wyniki w poszczególnych plikach JSON
- 🗑️ Opcjonalnie usuń modele, których nie używasz: `ollama rm <model>`

---

## 🔧 Dostosowanie

### Zmiana zestawu modeli
Edytuj `MODELS_TO_TEST` w odpowiednim pliku:
```python
# benchmarks/benchmark_llm.py
MODELS_TO_TEST = [
    "llama3.1:8b",
    "mistral:7b",
    # Dodaj swoje modele tutaj
]
```

### Zmiana promptów testowych
Edytuj `TEST_PROMPTS`:
```python
TEST_PROMPTS = [
    {
        "id": "custom_test",
        "query": "Twoje pytanie testowe",
        "expected_year": "966",
    }
]
```

### Zmiana timeout'ów
W każdym pliku benchmark:
```python
response = requests.post(
    ...,
    timeout=180  # Zwiększ dla wolniejszych modeli
)
```

---

## 📝 Format Wyników

### Standard Output
Każdy benchmark wyświetla:
```
🚀 Starting LLM Benchmark...
================================================================================

📊 Testing llama3.1:8b...
  📥 Checking llama3.1:8b...
  🧪 Prompt: basic_fact (easy)
    ✅ 1243ms, 45.2 tok/s

...

================================================================================
📊 LLM BENCHMARK SUMMARY
================================================================================
Model                     Avg Time (ms)   Avg Tok/s       Success Rate
--------------------------------------------------------------------------------
llama3.1:8b              1243            45.2            3/3
mistral:7b               987             52.1            3/3
================================================================================
```

### JSON Schema
Każdy wynik zawiera:
- **timestamp** - Czas wykonania
- **benchmark** - Typ benchmarku
- **results** - Lista wyników per model
  - **model** - Nazwa modelu
  - **tests** - Lista testów
    - **status** - "success" | "error"
    - **<metryki>** - Zależne od benchmarku

---

## 🐛 Troubleshooting

### Ollama nie odpowiada
```powershell
# Sprawdź proces
Get-Process ollama

# Restart
taskkill /F /IM ollama.exe
ollama serve
```

### Model nie został pobrany
```powershell
# Pobierz ręcznie
ollama pull llama3.1:8b
```

### Timeout podczas generacji
Zwiększ `timeout` w pliku benchmark:
```python
timeout=180  # 3 minuty
```

### Brak pamięci GPU
- Użyj quantized models (Q4)
- Zmniejsz batch size
- Testuj modele sekwencyjnie

---

## 📚 Referencje

### MLOps Best Practices
- Reproducible experiments (timestamps, configs saved)
- Artifact tracking (all outputs saved)
- Versioning (model versions recorded)

### Evaluation Standards
- RAGAS framework (RAG evaluation)
- Human-in-the-loop (quality checks)
- A/B testing (model comparisons)

### Tools Ecosystem
- **Ollama** - Local LLM runtime
- **ChromaDB** - Vector store
- **Requests** - HTTP client
- **Pandas** - Data analysis

---

## 📄 License
MIT - Part of Educational Dialogue System

---

**Created:** January 2026  
**Author:** Bartek Barski  
**Project:** Master's Thesis - Educational Dialogue System