#!/usr/bin/env python3
"""
BENCHMARK: Embedding Models (5 Models) - FIXED JSON SERIALIZATION
Tests embedding models for Polish text vectorization

Modele:
1. nomic-embed-text (768D) - WINNER aktualny
2. mxbai-embed-large (1024D)
3. bge-m3 (1024D) - Multilingual
4. all-minilm (384D)
5. snowflake-arctic-embed (1024D)

Metryki:
- Czas embeddingu (ms/text)
- Throughput (texts/second)
- Dimension (rozmiar wektora)
- Semantic similarity accuracy
- Polish language quality

FIX: Dodano default=str do json.dump() oraz konwersję bool → int
"""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import requests

# Test texts - różne długości
TEST_TEXTS = [
    {
        "id": "short",
        "text": "Polska przyjęła chrzest w 966 roku.",
        "length": "short",
    },
    {
        "id": "medium",
        "text": "Chrzest Polski w 966 roku był kluczowym wydarzeniem w historii państwa polskiego. Książę Mieszko I przyjął chrześcijaństwo, co włączyło Polskę do europejskiej wspólnoty chrześcijańskiej.",
        "length": "medium",
    },
    {
        "id": "long",
        "text": "Historia Polski sięga X wieku, kiedy to księstwo Mieszka I zostało ochrzczone w 966 roku. To wydarzenie miało fundamentalne znaczenie dla kształtowania się polskiej tożsamości narodowej i kulturowej. Przyjęcie chrześcijaństwa otworzyło Polsce drogę do europejskiej polityki i kultury. W kolejnych stuleciach Polska rozwijała się jako jedno z najważniejszych państw w Europie Środkowej, odgrywając kluczową rolę w regionie.",
        "length": "long",
    },
]

# Semantic similarity pairs (for quality testing)
SIMILARITY_PAIRS = [
    {
        "text1": "Mieszko I przyjął chrzest w 966 roku.",
        "text2": "W roku 966 książę Mieszko I został ochrzczony.",
        "expected_similarity": "high",  # Should be > 0.85
    },
    {
        "text1": "Chrzest Polski nastąpił w X wieku.",
        "text2": "Powstanie warszawskie miało miejsce w 1944 roku.",
        "expected_similarity": "low",  # Should be < 0.5
    },
]

MODELS_TO_TEST = [
    "nomic-embed-text",
    "mxbai-embed-large",
    "bge-m3",
    "all-minilm",  # Fallback if above unavailable
    "snowflake-arctic-embed",
]


class EmbeddingBenchmark:
    """Benchmark suite for embedding models."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.ollama_url = "http://localhost:11434"
        self.results = []

    def check_ollama(self) -> bool:
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

    def ensure_model_pulled(self, model: str) -> bool:
        try:
            print(f"  📥 Ensuring {model} is available...")
            response = requests.post(
                f"{self.ollama_url}/api/pull",
                json={"name": model, "stream": False},
                timeout=600,
            )
            return response.status_code == 200
        except Exception as e:
            print(f"  ❌ Failed: {e}")
            return False

    def embed_text(self, model: str, text: str) -> dict:
        """Embed single text."""
        payload = {"model": model, "prompt": text}

        try:
            start_time = time.time()
            response = requests.post(f"{self.ollama_url}/api/embeddings", json=payload, timeout=60)
            end_time = time.time()

            if response.status_code != 200:
                return {"status": "error", "error": f"HTTP {response.status_code}"}

            result = response.json()
            embedding = result.get("embedding", [])
            time_ms = (end_time - start_time) * 1000

            return {
                "status": "success",
                "embedding": embedding,
                "time_ms": round(time_ms, 2),
                "dimension": len(embedding),
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def cosine_similarity(self, vec1: list, vec2: list) -> float:
        """Calculate cosine similarity."""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

    def test_model(self, model: str) -> dict:
        """Test embedding model."""
        print(f"\n📊 Testing {model}...")

        model_results = {"model": model, "speed_tests": [], "quality_tests": []}

        # Speed tests
        for test_text in TEST_TEXTS:
            print(f"  🧪 Embedding {test_text['length']} text...")
            result = self.embed_text(model, test_text["text"])

            if result["status"] == "success":
                model_results["speed_tests"].append(
                    {
                        "text_id": test_text["id"],
                        "length": test_text["length"],
                        "chars": len(test_text["text"]),
                        "time_ms": result["time_ms"],
                        "dimension": result["dimension"],
                    }
                )
                print(f"    ✅ {result['time_ms']:.1f}ms, dim={result['dimension']}")
            else:
                print(f"    ❌ {result.get('error', 'Unknown error')}")

        # Quality tests (semantic similarity)
        for pair in SIMILARITY_PAIRS:
            result1 = self.embed_text(model, pair["text1"])
            result2 = self.embed_text(model, pair["text2"])

            if result1["status"] == "success" and result2["status"] == "success":
                similarity = self.cosine_similarity(result1["embedding"], result2["embedding"])

                # ✅ FIX: Konwertuj bool na int (1/0) przed zapisem
                is_correct = (
                    similarity > 0.85 if pair["expected_similarity"] == "high" else similarity < 0.5
                )

                model_results["quality_tests"].append(
                    {
                        "pair": f"{pair['text1'][:30]}... vs {pair['text2'][:30]}...",
                        "expected": pair["expected_similarity"],
                        "similarity": round(similarity, 3),
                        "correct": int(is_correct),  # ✅ KONWERSJA bool → int
                    }
                )

        return model_results

    def run_benchmark(self):
        """Run full benchmark."""
        print("🚀 Starting Embedding Benchmark...")
        print("=" * 80)

        if not self.check_ollama():
            print("❌ Ollama not running!")
            return

        for model in MODELS_TO_TEST:
            if not self.ensure_model_pulled(model):
                print(f"  ⏭️  Skipping {model}")
                continue

            result = self.test_model(model)
            self.results.append(result)

        self._save_results()
        self._print_summary()

    def _save_results(self):
        output_file = self.output_dir / "benchmark_embedding_results.json"

        # ✅ FIX: Dodano default=str do obsługi nieserializowalnych obiektów
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "benchmark": "embedding_models",
                    "results": self.results,
                },
                f,
                indent=2,
                ensure_ascii=False,
                default=str,  # ✅ KLUCZOWA NAPRAWA
            )
        print(f"\n💾 Saved: {output_file}")

    def _print_summary(self):
        print("\n" + "=" * 80)
        print("📊 EMBEDDING BENCHMARK SUMMARY")
        print("=" * 80)
        print(f"{'Model':<30} {'Avg Time (ms)':<15} {'Dimension':<12} {'Quality'}")
        print("-" * 80)

        for result in self.results:
            model = result["model"]
            speed_tests = result["speed_tests"]
            quality_tests = result["quality_tests"]

            if speed_tests:
                avg_time = sum(t["time_ms"] for t in speed_tests) / len(speed_tests)
                dimension = speed_tests[0]["dimension"]
            else:
                avg_time = 0
                dimension = 0

            if quality_tests:
                quality_score = sum(1 for t in quality_tests if t["correct"]) / len(quality_tests)
                quality_pct = f"{quality_score * 100:.0f}%"
            else:
                quality_pct = "N/A"

            print(f"{model:<30} {avg_time:<15.1f} {dimension:<12} {quality_pct}")

        print("=" * 80)


def main():
    parser = argparse.ArgumentParser(description="Benchmark Embedding Models")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("./data/experiments/benchmarks"),
    )
    args = parser.parse_args()

    benchmark = EmbeddingBenchmark(output_dir=args.output)
    benchmark.run_benchmark()


if __name__ == "__main__":
    main()
