#!/usr/bin/env python3
"""
BENCHMARK: LLM Models - 15 Best Models + Polish Bielik 🇵🇱

TOP 15 MODELI dla RTX 3060 Ti 8GB VRAM (styczeń 2026):
✅ Wszystkie zweryfikowane i dostępne w Ollama
✅ POLSKI MODEL BIELIK dodany!
✅ Posortowane według popularności i jakości

TIER S (Must-Have - International):
1. llama3.1:8b - Meta flagship (8B)
2. mistral-nemo:12b - Mistral best compact (12B)
3. qwen2.5:7b - Alibaba SOTA (7B)
4. qwen2.5:14b - Qwen bigger (14B, Q4)

TIER S+ (Must-Have - POLSKI! 🇵🇱):
5. bielik:11b-v2.2-instruct - NAJNOWSZY polski model!
6. bielik:7b-v0.1 - Pierwszy polski LLM

TIER A (Excellent):
7. gemma2:9b - Google best small (9B)
8. phi4:14b - Microsoft compact reasoning (14B, Q4)

TIER B (Good - Fast):
9. llama3.2:3b - Meta fast & efficient (3B)
10. mistral:7b - Classic reliable (7B)

TIER B (Good - Specialized):
11. openchat:7b - Fine-tuned for dialogue (7B)
12. aya:8b - Multilingual champion (8B)

TIER C (Experimental):
13. neural-chat:7b - Intel optimized (7B)
14. command-r:35b - Cohere (35B, Q4 ~14GB)
15. codestral:22b - Mistral coding (22B, Q4 ~11GB)

Metryki:
- Czas generacji (ms)
- Tokens/second
- Długość odpowiedzi
- Jakość odpowiedzi (szczególnie język polski!)
- Poprawność faktyczna
"""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import requests

# Test prompts - POLSKIE pytania edukacyjne
TEST_PROMPTS = [
    {
        "id": "basic_fact",
        "difficulty": "easy",
        "query": "Kiedy Polska przyjęła chrzest?",
        "expected_year": "966",
        "context": "Polska przyjęła chrzest w 966 roku za panowania księcia Mieszka I.",
    },
    {
        "id": "complex_reasoning",
        "difficulty": "medium",
        "query": "Jakie były konsekwencje chrztu Polski dla rozwoju państwa?",
        "expected_keywords": ["kultura", "Europa", "polityka", "religia"],
        "context": "Chrzest Polski w 966 roku miał ogromne znaczenie. Włączył Polskę do europejskiej wspólnoty chrześcijańskiej, co wpłynęło na rozwój kultury, sztuki i organizacji państwa.",
    },
    {
        "id": "teaching_socratic",
        "difficulty": "hard",
        "query": "Pomóż mi zrozumieć, dlaczego Mieszko I podjął decyzję o przyjęciu chrztu.",
        "expected_style": "pytania naprowadzające",
        "context": "Mieszko I przyjął chrzest w 966 roku. Decyzja ta była podyktowana wieloma czynnikami politycznymi i strategicznymi.",
    },
]

# TOP 15 MODELS - Verified January 2026 for RTX 3060 Ti
MODELS_TO_TEST = [
    # --- TIER S: International Must-Have ---
    "llama3.1:8b",  # ✅ Meta flagship
    "mistral-nemo:12b",  # ✅ Mistral best compact (ciasno w VRAM, ale top quality)
    "qwen2.5:7b",  # ✅ Alibaba SOTA (bardzo szybki)
    "qwen2.5:14b",  # ✅ Qwen bigger (będzie działać wolniej - split GPU/CPU)
    # --- TIER S+: POLSKI! 🇵🇱 (Pełne nazwy z biblioteki SpeakLeash) ---
    "SpeakLeash/bielik-11b-v2.2-instruct:Q4_K_M",  # ✅ Twój główny cel (Instruct)
    "SpeakLeash/bielik-7b-instruct-v0.1-gguf:Q4_K_M",  # ✅ Mniejszy brat
    # --- TIER A: Excellent ---
    "gemma2:9b",  # ✅ Google best small
    "phi4:14b",  # ✅ Microsoft (ciasno, test wydajności)
    # --- TIER B: Good Fast ---
    "llama3.2:3b",  # ✅ Meta fast (błyskawica)
    "mistral:7b",  # ✅ Classic reliable
    # --- TIER B: Specialized Dialogue ---
    "openchat:7b",  # ✅ Dialogue optimized
    "aya:8b",  # ✅ Multilingual
    "zephyr:7b-beta",  # ✅ Mistral fine-tuned na "Helpfulness" (Nauczyciel)
    # --- TIER C: Experimental ---
    "neural-chat:7b",  # ✅ Intel optimized
    "solar:10.7b",  # ✅ Top 11B model (zamiast command-r)
]


class LLMBenchmark:
    """Benchmark suite for LLM models."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.ollama_url = "http://localhost:11434"
        self.results = []

    def check_ollama(self) -> bool:
        """Check if Ollama is running."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False

    def ensure_model_pulled(self, model: str) -> bool:
        """Ensure model is downloaded."""
        try:
            print(f"  📥 Checking {model}...")
            response = requests.post(
                f"{self.ollama_url}/api/pull",
                json={"name": model, "stream": False},
                timeout=600,
            )
            return response.status_code == 200
        except Exception as e:
            print(f"  ❌ Failed to pull {model}: {e}")
            return False

    @staticmethod
    def _calculate_polish_quality(answer: str) -> float:
        """
        Heurystyka jakości języka polskiego.

        - Więcej polskich znaków = lepiej
        - Obecność angielskich fraz = gorzej
        """
        if not answer:
            return 0.0

        polish_chars = sum(1 for c in answer if c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ")
        english_phrases = sum(1 for phrase in ["The ", "However", "Therefore"] if phrase in answer)

        score = (polish_chars / len(answer)) * 100 - english_phrases * 5
        return max(0, min(100, score))

    def test_model(self, model: str, prompt_data: dict) -> dict:
        """Test a single model with a prompt."""
        # Detect if Polish model
        is_polish_model = "bielik" in model.lower()

        if is_polish_model:
            system_prompt = "Jesteś pomocnym polskim nauczycielem historii. Odpowiadaj zwięźle i konkretnie w języku polskim."
        else:
            system_prompt = (
                "Jesteś pomocnym nauczycielem historii Polski. Odpowiadaj zwięźle i konkretnie."
            )

        user_message = f"KONTEKST: {prompt_data['context']}\n\nPYTANIE: {prompt_data['query']}"

        payload = {
            "model": model,
            "prompt": user_message,
            "system": system_prompt,
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 512},
        }

        try:
            start_time = time.time()
            response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=180)
            end_time = time.time()

            if response.status_code != 200:
                return {
                    "status": "error",
                    "error": f"HTTP {response.status_code}",
                    "generation_time_ms": 0,
                }

            result = response.json()
            answer = result.get("response", "")
            generation_time_ms = (end_time - start_time) * 1000

            tokens_generated = len(answer.split())
            tokens_per_second = (
                tokens_generated / (generation_time_ms / 1000) if generation_time_ms > 0 else 0
            )

            answer_length = len(answer)
            contains_expected = False
            if "expected_year" in prompt_data:
                contains_expected = prompt_data["expected_year"] in answer
            elif "expected_keywords" in prompt_data:
                contains_expected = any(
                    kw in answer.lower() for kw in prompt_data["expected_keywords"]
                )

            return {
                "status": "success",
                "answer": answer,
                "generation_time_ms": round(generation_time_ms, 2),
                "tokens_generated": tokens_generated,
                "tokens_per_second": round(tokens_per_second, 2),
                "answer_length_chars": answer_length,
                "contains_expected": contains_expected,
                "is_polish_model": is_polish_model,
                "polish_quality_score": round(self._calculate_polish_quality(answer), 2),
            }

        except Exception as e:
            return {"status": "error", "error": str(e), "generation_time_ms": 0}

    def run_benchmark(self):
        """Run full benchmark."""
        print("🚀 Starting LLM Benchmark - 15 Models + Polski Bielik 🇵🇱")
        print("=" * 80)

        if not self.check_ollama():
            print("❌ Ollama is not running!")
            return

        for model in MODELS_TO_TEST:
            is_polish = "bielik" in model.lower()
            flag = "🇵🇱" if is_polish else "🌍"
            print(f"\n{flag} Testing {model}...")

            if not self.ensure_model_pulled(model):
                print(f"  ⏭️  Skipping {model} (not available)")
                continue

            model_results = {"model": model, "is_polish_model": is_polish, "tests": []}

            for prompt_data in TEST_PROMPTS:
                print(f"  🧪 Prompt: {prompt_data['id']} ({prompt_data['difficulty']})")
                result = self.test_model(model, prompt_data)

                test_result = {
                    "prompt_id": prompt_data["id"],
                    "difficulty": prompt_data["difficulty"],
                    "query": prompt_data["query"],
                    **result,
                }

                model_results["tests"].append(test_result)

                if result["status"] == "success":
                    quality_icon = "✅" if result["contains_expected"] else "⚠️"
                    print(
                        f"    {quality_icon} {result['generation_time_ms']:.0f}ms, "
                        f"{result['tokens_per_second']:.1f} tok/s"
                    )
                else:
                    print(f"    ❌ {result.get('error', 'Unknown error')}")

            self.results.append(model_results)

        self._save_results()
        self._print_summary()

    def _save_results(self):
        """Save results to JSON."""
        output_file = self.output_dir / "benchmark_llm_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "benchmark": "llm_models",
                    "note": "15 models including Polish Bielik 🇵🇱",
                    "models_tested": len(self.results),
                    "prompts_per_model": len(TEST_PROMPTS),
                    "results": self.results,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"\n💾 Results saved to: {output_file}")

    def _print_summary(self):
        """Print summary table."""
        print("\n" + "=" * 90)
        print("📊 LLM BENCHMARK SUMMARY - 15 Models")
        print("=" * 90)
        print(f"{'Model':<30} {'Flag':<6} {'Avg Time (ms)':<15} {'Avg Tok/s':<15} {'Success'}")
        print("-" * 90)

        for model_result in self.results:
            model = model_result["model"]
            is_polish = model_result.get("is_polish_model", False)
            flag = "🇵🇱" if is_polish else "🌍"
            tests = model_result["tests"]

            successful_tests = [t for t in tests if t["status"] == "success"]
            if successful_tests:
                avg_time = sum(t["generation_time_ms"] for t in successful_tests) / len(
                    successful_tests
                )
                avg_toks = sum(t["tokens_per_second"] for t in successful_tests) / len(
                    successful_tests
                )
                success_rate = f"{len(successful_tests)}/{len(tests)}"
            else:
                avg_time = 0
                avg_toks = 0
                success_rate = "0/3"

            print(f"{model:<30} {flag:<6} {avg_time:<15.0f} {avg_toks:<15.1f} {success_rate}")

        print("=" * 90)
        print("\n🇵🇱 POLSKIE MODELE:")
        polish_models = [r for r in self.results if r.get("is_polish_model", False)]
        if polish_models:
            for model_result in polish_models:
                print(f"  • {model_result['model']}")
        else:
            print("  (brak polskich modeli w wynikach)")
        print("=" * 90)


def main():
    parser = argparse.ArgumentParser(description="Benchmark LLM Models - 15 Models + Bielik")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("./data/experiments/benchmarks"),
        help="Output directory",
    )
    args = parser.parse_args()

    benchmark = LLMBenchmark(output_dir=args.output)
    benchmark.run_benchmark()


if __name__ == "__main__":
    main()
