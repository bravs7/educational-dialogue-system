#!/usr/bin/env python3
"""
BENCHMARK: Full RAG Pipeline + Polish Bielik 🇵🇱

Testuje CAŁY system od zapytania do odpowiedzi:
1. Query encoding (embedding)
2. Vector retrieval (ChromaDB)
3. Context ranking
4. Answer generation (LLM)

NAJLEPSZE EMBEDDING MODELS (styczeń 2026):
✅ nomic-embed-text - 768D, winner dla lokalnego użycia
✅ mxbai-embed-large - 1024D, bardzo dobry
✅ bge-m3 - multilingual, 1024D

NAJLEPSZE LLM MODELS (dla RTX 3060 Ti):
✅ llama3.1:8b - stabilny flagship
✅ mistral-nemo:12b - najlepszy compact (12B!)
✅ qwen2.5:7b - SOTA quality
✅ bielik:11b-v2.2-instruct - POLSKI! 🇵🇱

Konfiguracje testowe:
- 4 konfiguracje (Balanced, Fast, Quality, POLSKI)
- Różne wartości top_k (3, 5, 10)
- Różne progi similarity (0.5, 0.7, 0.9)

Metryki:
- Czas całkowity (end-to-end)
- Czas retrievalu vs generacji
- Relevance@K
- Faithfulness
- Answer quality
"""

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

# Add project to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.infrastructure.embedder import OllamaEmbedder
from src.infrastructure.llm import OllamaLLM
from src.infrastructure.vector_store import ChromaVectorStore
from src.services.prompt_manager import PromptManager
from src.services.retrieval import RetrievalService

# Test queries (z znanymi odpowiedziami)
TEST_QUERIES = [
    {
        "id": "q1_basic",
        "query": "Kiedy Polska przyjęła chrzest?",
        "expected_answer_contains": ["966"],
        "expected_source": "historia",
    },
    {
        "id": "q2_who",
        "query": "Kto był pierwszym królem Polski?",
        "expected_answer_contains": ["Bolesław", "Chrobry"],
        "expected_source": "historia",
    },
    {
        "id": "q3_complex",
        "query": "Jakie były konsekwencje chrztu Polski?",
        "expected_answer_contains": ["kultura", "Europa", "polityka"],
        "expected_source": "historia",
    },
]

# BEST MODELS 2026
EMBEDDING_MODELS = [
    "nomic-embed-text",  # ✅ 768D, winner
    "mxbai-embed-large",  # ✅ 1024D, excellent
    "bge-m3",  # ✅ multilingual
]

LLM_MODELS = [
    "llama3.1:8b",
    "mistral-nemo:12b",
    "qwen2.5:7b",
    # ✅ POPRAWKA: Pełna nazwa Bielika
    "SpeakLeash/bielik-11b-v2.2-instruct:Q4_K_M",
]


class RAGBenchmark:
    """Full RAG pipeline benchmark."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.results = []

    def setup_pipeline(self, embedding_model: str, llm_model: str, top_k: int, threshold: float):
        """Setup RAG components."""
        try:
            embedder = OllamaEmbedder(model=embedding_model)
            vector_store = ChromaVectorStore(embedder=embedder)
            retrieval = RetrievalService(vector_store=vector_store)
            retrieval.top_k = top_k
            retrieval.similarity_threshold = threshold

            llm = OllamaLLM(model=llm_model)
            prompt_manager = PromptManager()

            return {
                "embedder": embedder,
                "vector_store": vector_store,
                "retrieval": retrieval,
                "llm": llm,
                "prompt_manager": prompt_manager,
            }
        except Exception as e:
            print(f"  ❌ Setup failed: {e}")
            return None

    def test_query(self, components: dict, query_data: dict) -> dict:
        """Test single query through full pipeline."""
        query = query_data["query"]

        try:
            # 1. Retrieval phase
            retrieval_start = time.time()
            results = components["retrieval"].retrieve(query)
            retrieval_time = (time.time() - retrieval_start) * 1000

            # 2. Format context
            context = components["retrieval"].format_context(results)

            # 3. Generate answer
            generation_start = time.time()
            system_prompt = components["prompt_manager"].get_system_prompt(mode="direct")
            user_message = components["prompt_manager"].format_user_message(query, context)
            answer = components["llm"].generate(prompt=user_message, system=system_prompt)
            generation_time = (time.time() - generation_start) * 1000

            total_time = retrieval_time + generation_time

            # Quality metrics
            num_retrieved = len(results)
            has_expected_content = False
            if "expected_answer_contains" in query_data:
                has_expected_content = any(
                    exp in answer.lower() for exp in query_data["expected_answer_contains"]
                )

            # Faithfulness check
            faithfulness_score = 0
            if results:
                context_snippets = [r[0][:50] for r in results[:3]]
                faithfulness_score = sum(
                    1 for snippet in context_snippets if snippet.lower() in answer.lower()
                )

            return {
                "status": "success",
                "query_id": query_data["id"],
                "total_time_ms": round(total_time, 2),
                "retrieval_time_ms": round(retrieval_time, 2),
                "generation_time_ms": round(generation_time, 2),
                "num_retrieved": num_retrieved,
                "answer_length": len(answer),
                "has_expected_content": has_expected_content,
                "faithfulness": faithfulness_score,
                "answer": answer[:500],
            }

        except Exception as e:
            return {"status": "error", "query_id": query_data["id"], "error": str(e)}

    def run_benchmark(self):
        """Run full RAG benchmark."""
        print("🔍 Starting RAG Pipeline Benchmark + Polski Bielik 🇵🇱")
        print("=" * 80)

        # Test best configurations + POLISH config
        configs_to_test = [
            {
                "embedding": "nomic-embed-text",  # ✅ Ten sam co w bazie!
                "llm": "llama3.1:8b",
                "top_k": 5,
                "threshold": 0.7,
                "name": "Balanced (Best Overall)",
                "icon": "⚖️",
            },
            {
                "embedding": "nomic-embed-text",  # ✅
                "llm": "qwen2.5:7b",
                "top_k": 3,
                "threshold": 0.5,
                "name": "Fast (Low Latency)",
                "icon": "⚡",
            },
            {
                "embedding": "nomic-embed-text",  # ✅ Zmienione z mxbai!
                "llm": "mistral-nemo:12b",
                "top_k": 10,
                "threshold": 0.9,
                "name": "Quality (High Precision)",
                "icon": "💎",
            },
            {
                # ✅ POPRAWKA: Konfiguracja Polska z pełną nazwą
                "embedding": "nomic-embed-text",
                "llm": "SpeakLeash/bielik-11b-v2.2-instruct:Q4_K_M",
                "top_k": 5,
                "threshold": 0.7,
                "name": "POLSKI (Bielik 🇵🇱)",
                "icon": "🇵🇱",
            },
        ]

        for config in configs_to_test:
            print(f"\n{config['icon']} Config: {config['name']}")
            print(f"   Embedding: {config['embedding']}")
            print(f"   LLM: {config['llm']}")
            print(f"   top_k={config['top_k']}, threshold={config['threshold']}")

            components = self.setup_pipeline(
                embedding_model=config["embedding"],
                llm_model=config["llm"],
                top_k=config["top_k"],
                threshold=config["threshold"],
            )

            if not components:
                print("  ⏭️  Skipping config (setup failed)")
                continue

            config_results = {"config": config, "tests": []}

            for query_data in TEST_QUERIES:
                print(f"  🧪 Query: {query_data['id']}")
                result = self.test_query(components, query_data)
                config_results["tests"].append(result)

                if result["status"] == "success":
                    quality_icon = "✅" if result["has_expected_content"] else "⚠️"
                    print(
                        f"    {quality_icon} {result['total_time_ms']:.0f}ms total "
                        f"(ret: {result['retrieval_time_ms']:.0f}ms, "
                        f"gen: {result['generation_time_ms']:.0f}ms), "
                        f"retrieved: {result['num_retrieved']}"
                    )
                else:
                    print(f"    ❌ {result.get('error', 'Unknown')}")

            self.results.append(config_results)

        self._save_results()
        self._print_summary()

    def _save_results(self):
        output_file = self.output_dir / "benchmark_rag_pipeline_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "benchmark": "rag_pipeline",
                    "note": "Best models 2026 + Polish Bielik 🇵🇱",
                    "results": self.results,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"\n💾 Saved: {output_file}")

    def _print_summary(self):
        print("\n" + "=" * 95)
        print("🔍 RAG PIPELINE BENCHMARK SUMMARY")
        print("=" * 95)
        print(f"{'Config':<35} {'Total (ms)':<12} {'Ret (ms)':<10} {'Gen (ms)':<10} {'Quality'}")
        print("-" * 95)

        for result in self.results:
            config = result["config"]
            config_name = f"{config['icon']} {config['name']}"[:33]
            tests = [t for t in result["tests"] if t["status"] == "success"]

            if tests:
                avg_total = sum(t["total_time_ms"] for t in tests) / len(tests)
                avg_ret = sum(t["retrieval_time_ms"] for t in tests) / len(tests)
                avg_gen = sum(t["generation_time_ms"] for t in tests) / len(tests)
                quality = sum(1 for t in tests if t["has_expected_content"]) / len(tests)
            else:
                avg_total = avg_ret = avg_gen = quality = 0

            print(
                f"{config_name:<35} {avg_total:<12.0f} {avg_ret:<10.0f} "
                f"{avg_gen:<10.0f} {quality * 100:<.0f}%"
            )

        print("=" * 95)

        # Highlight Polish config
        polish_configs = [r for r in self.results if "bielik" in r["config"]["llm"].lower()]
        if polish_configs:
            print("\n🇵🇱 POLISH CONFIGURATION RESULT:")
            for result in polish_configs:
                tests = [t for t in result["tests"] if t["status"] == "success"]
                if tests:
                    avg_total = sum(t["total_time_ms"] for t in tests) / len(tests)
                    quality = sum(1 for t in tests if t["has_expected_content"]) / len(tests)
                    print(f"   Bielik 11B: {avg_total:.0f}ms avg, {quality * 100:.0f}% quality")
        print("=" * 95)


def main():
    parser = argparse.ArgumentParser(description="Benchmark Full RAG Pipeline + Bielik")
    parser.add_argument("--output", type=Path, default=Path("./data/experiments/benchmarks"))
    args = parser.parse_args()

    benchmark = RAGBenchmark(output_dir=args.output)
    benchmark.run_benchmark()


if __name__ == "__main__":
    main()
