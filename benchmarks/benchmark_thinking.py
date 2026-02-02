#!/usr/bin/env python3
"""
BENCHMARK: Thinking/Reasoning Models - 6 Models

⚠️ UWAGA: Prawdziwych reasoning models dla RTX 3060 Ti jest TYLKO 3!

TRUE REASONING MODELS (styczeń 2026):
1. 🧠 DeepSeek-R1:8b - DeepSeek R1 8B (WINNER)
2. 🧠 DeepSeek-R1:14b - DeepSeek R1 14B (Q4, lepszy ale wolniejszy)
3. 🧠 DeepSeek-R1:32b - DeepSeek R1 32B (Q4, ~16GB - RYZYKOWNE!)

BASELINE COMPARISON (nie są to thinking models, ale z CoT promptem):
4. 📚 llama3.1:8b + CoT - Meta flagship z CoT
5. 📚 qwen2.5:7b + CoT - Qwen z CoT
6. 📚 bielik:11b + CoT - POLSKI model z CoT 🇵🇱

Dlaczego tylko 6?
- Inne reasoning models (QwQ:32b, Marco-O1) nie są dostępne lub za duże
- Reszta to zwykłe LLM - dodanie ich jako "thinking" byłoby mylące
- 3 prawdziwe + 3 baseline to optymalna liczba do porównania

Metryki:
- Czas myślenia (ms)
- Długość procesu rozumowania (tokens)
- Głębokość rozumowania (thinking depth)
- Jakość końcowej odpowiedzi
- Structured thinking output (dla R1)
"""

import argparse
import json
import time
from datetime import datetime
from pathlib import Path

import requests

# Complex reasoning prompts - wymagające głębokiego rozumowania
REASONING_PROMPTS = [
    {
        "id": "historical_chain",
        "query": "Wyjaśnij krok po kroku, jak chrzest Polski wpłynął na późniejsze wydarzenia historyczne, aż do rozbiorów. Pokazuj swój proces myślowy.",
        "expected_steps": ["chrzest", "kultura", "polityka", "wojny", "rozbiory"],
    },
    {
        "id": "cause_effect",
        "query": "Przeanalizuj przyczyny i skutki przyjęcia chrztu przez Mieszka I. Rozważ wszystkie aspekty: polityczne, religijne i kulturowe. Myśl na głos.",
        "expected_aspects": ["polityka", "religia", "kultura"],
    },
    {
        "id": "socratic_teaching",
        "query": "Jestem uczniem klasy 7. Pomóż mi zrozumieć, dlaczego chrzest Polski był ważny. Zadawaj mi pytania naprowadzające, które pomogą mi samemu dojść do wniosków.",
        "expected_style": "pytania naprowadzające",
    },
]

# THINKING MODELS - 3 TRUE + 3 BASELINE
MODELS_TO_TEST = [
    # TRUE REASONING MODELS
    {
        "name": "deepseek-r1:8b",
        "type": "reasoning",
        "icon": "🧠",
        "description": "DeepSeek R1 8B - True reasoning",
    },
    {
        "name": "deepseek-r1:14b",
        "type": "reasoning",
        "icon": "🧠",
        "description": "DeepSeek R1 14B - Better reasoning (Q4)",
    },
    {
        "name": "deepseek-r1:32b",
        "type": "reasoning",
        "icon": "🧠⚠️",
        "description": "DeepSeek R1 32B - Best (Q4, may not fit!)",
    },
    # BASELINE (Standard LLM with CoT)
    {
        "name": "llama3.1:8b",
        "type": "baseline",
        "icon": "📚",
        "description": "Meta Llama 3.1 + CoT prompt",
    },
    {
        "name": "qwen2.5:7b",
        "type": "baseline",
        "icon": "📚",
        "description": "Qwen 2.5 + CoT prompt",
    },
    {
        # ✅ POPRAWKA: Pełna nazwa Bielika
        "name": "SpeakLeash/bielik-11b-v2.2-instruct:Q4_K_M",
        "type": "baseline",
        "icon": "📚🇵🇱",
        "description": "Polski Bielik + CoT prompt",
    },
]


class ThinkingBenchmark:
    """Benchmark for thinking/reasoning models."""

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

    def ensure_model_pulled(self, model_name: str) -> bool:
        try:
            print(f"  📥 Checking {model_name}...")
            requests.post(
                f"{self.ollama_url}/api/pull",
                json={"name": model_name, "stream": False},
                timeout=600,
            )
            return True
        except:
            return False

    def test_model(self, model_config: dict, prompt_data: dict) -> dict:
        """Test thinking model."""
        model_name = model_config["name"]
        model_type = model_config["type"]

        # Different prompts for reasoning vs baseline
        if model_type == "reasoning":
            # For true reasoning models: minimal prompt, let them think naturally
            system = "You are a helpful Polish history teacher. Think step-by-step and show your reasoning. Respond in Polish."
        else:
            # For baseline LLM: explicit CoT prompt
            system = "Jesteś pomocnym nauczycielem historii Polski. WAŻNE: Przed podaniem ostatecznej odpowiedzi, myśl krok po kroku i wyjaśnij swój proces rozumowania. Pokaż wszystkie kroki myślowe."

        payload = {
            "model": model_name,
            "prompt": prompt_data["query"],
            "system": system,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "num_predict": 2048,  # More tokens for thinking
            },
        }

        try:
            start_time = time.time()
            response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=300)
            end_time = time.time()

            if response.status_code != 200:
                return {"status": "error", "error": f"HTTP {response.status_code}"}

            result = response.json()
            answer = result.get("response", "")
            time_ms = (end_time - start_time) * 1000

            # Analyze thinking process
            thinking_markers = [
                "krok",
                "po pierwsze",
                "następnie",
                "ponieważ",
                "dlatego",
                "rozważmy",
                "zastanówmy",
                "myślę",
                "analizując",
                "wniosek",
            ]
            thinking_depth = sum(1 for marker in thinking_markers if marker in answer.lower())

            # Check for structured thinking (R1 specific)
            has_think_tags = "<think>" in answer.lower() or "reasoning:" in answer.lower()

            # Measure reasoning length
            total_tokens = len(answer.split())

            # Check for expected content
            has_expected = 0
            if "expected_steps" in prompt_data:
                has_expected = sum(
                    1 for step in prompt_data["expected_steps"] if step in answer.lower()
                )
            elif "expected_aspects" in prompt_data:
                has_expected = sum(
                    1 for aspect in prompt_data["expected_aspects"] if aspect in answer.lower()
                )

            return {
                "status": "success",
                "answer": answer[:1000],  # First 1000 chars
                "full_length": len(answer),
                "time_ms": round(time_ms, 2),
                "total_tokens": total_tokens,
                "thinking_depth": thinking_depth,
                "has_think_tags": has_think_tags,
                "has_expected_content": has_expected,
                "model_type": model_type,
            }

        except Exception as e:
            return {"status": "error", "error": str(e)}

    def run_benchmark(self):
        """Run thinking benchmark."""
        print("🧠 Starting Thinking Models Benchmark - 6 Models")
        print("=" * 80)
        print("3 TRUE Reasoning Models + 3 Baseline LLMs with CoT")
        print("=" * 80)

        if not self.check_ollama():
            print("❌ Ollama not running!")
            return

        for model_config in MODELS_TO_TEST:
            model_name = model_config["name"]
            icon = model_config["icon"]
            description = model_config["description"]

            print(f"\n{icon} Testing {model_name}")
            print(f"   {description}")

            if not self.ensure_model_pulled(model_name):
                print(f"  ⏭️  Skipping {model_name}")
                continue

            model_results = {
                "model": model_name,
                "model_type": model_config["type"],
                "description": description,
                "tests": [],
            }

            for prompt_data in REASONING_PROMPTS:
                print(f"  🧪 Prompt: {prompt_data['id']}")
                result = self.test_model(model_config, prompt_data)

                test_result = {"prompt_id": prompt_data["id"], **result}
                model_results["tests"].append(test_result)

                if result["status"] == "success":
                    think_icon = "🧠" if result.get("has_think_tags") else "📝"
                    print(
                        f"    ✅ {think_icon} {result['time_ms']:.0f}ms, "
                        f"tokens={result['total_tokens']}, "
                        f"depth={result['thinking_depth']}, "
                        f"content={result['has_expected_content']}"
                    )
                else:
                    print(f"    ❌ {result.get('error', 'Unknown')}")

            self.results.append(model_results)

        self._save_results()
        self._print_summary()

    def _save_results(self):
        output_file = self.output_dir / "benchmark_thinking_results.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "timestamp": datetime.now().isoformat(),
                    "benchmark": "thinking_models",
                    "note": "3 TRUE reasoning + 3 baseline with CoT",
                    "results": self.results,
                },
                f,
                indent=2,
                ensure_ascii=False,
            )
        print(f"\n💾 Saved: {output_file}")

    def _print_summary(self):
        print("\n" + "=" * 90)
        print("🧠 THINKING MODELS SUMMARY")
        print("=" * 90)
        print(
            f"{'Model':<30} {'Type':<12} {'Avg Time':<12} {'Tokens':<10} {'Depth':<8} {'Quality'}"
        )
        print("-" * 90)

        for result in self.results:
            model = result["model"]
            model_type = result["model_type"]
            type_display = "REASONING" if model_type == "reasoning" else "Baseline"
            tests = [t for t in result["tests"] if t["status"] == "success"]

            if tests:
                avg_time = sum(t["time_ms"] for t in tests) / len(tests)
                avg_tokens = sum(t["total_tokens"] for t in tests) / len(tests)
                avg_depth = sum(t["thinking_depth"] for t in tests) / len(tests)
                avg_content = sum(t["has_expected_content"] for t in tests) / len(tests)
            else:
                avg_time = avg_tokens = avg_depth = avg_content = 0

            print(
                f"{model:<30} {type_display:<12} {avg_time:<12.0f} {avg_tokens:<10.0f} "
                f"{avg_depth:<8.1f} {avg_content:.1f}"
            )

        print("=" * 90)
        print("\n💡 Expected: REASONING models should have higher Depth & Tokens")
        print("=" * 90)


def main():
    parser = argparse.ArgumentParser(description="Benchmark Thinking Models - 6 Models")
    parser.add_argument("--output", type=Path, default=Path("./data/experiments/benchmarks"))
    args = parser.parse_args()

    benchmark = ThinkingBenchmark(output_dir=args.output)
    benchmark.run_benchmark()


if __name__ == "__main__":
    main()
