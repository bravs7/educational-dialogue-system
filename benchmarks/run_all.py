"""
Master Benchmark Orchestrator - FIXED CLASS NAMES
Runs all benchmarks and aggregates results

FIXES:
1. Zmieniono PDFChunkingBenchmark → ChunkingBenchmark (correct class name)
2. Dodano lepszą obsługę błędów i logowanie
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from src.core.logger import get_logger

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

logger = get_logger(__name__)


class BenchmarkOrchestrator:
    """Orchestrates all benchmark suites"""

    BENCHMARK_SUITES = {
        "llm": {
            "module": "benchmarks.benchmark_llm",
            "class": "LLMBenchmark",
            "name": "LLM Models",
        },
        "thinking": {
            "module": "benchmarks.benchmark_thinking",
            "class": "ThinkingBenchmark",
            "name": "Thinking Models",
        },
        "embedding": {
            "module": "benchmarks.benchmark_embedding",
            "class": "EmbeddingBenchmark",
            "name": "Embedding Models",
        },
        "rag": {
            "module": "benchmarks.benchmark_rag_pipeline",
            "class": "RAGBenchmark",
            "name": "RAG Pipeline",
        },
        "pdf_chunking": {
            "module": "benchmarks.benchmark_pdf_chunking",
            "class": "ChunkingBenchmark",  # ✅ POPRAWIONO z PDFChunkingBenchmark
            "name": "PDF Parsers & Chunking",
        },
    }

    def __init__(self):
        """Initialize orchestrator"""
        # Create output directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_dir = project_root / "data" / "experiments" / "benchmarks" / f"run_{timestamp}"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"Benchmark run directory: {self.output_dir}")
        self.results = {}

    def run_suite(self, suite_name: str) -> dict[str, Any]:
        """Run a single benchmark suite"""
        if suite_name not in self.BENCHMARK_SUITES:
            logger.error(f"Unknown suite: {suite_name}")
            return {"status": "error", "message": f"Unknown suite: {suite_name}"}

        suite_info = self.BENCHMARK_SUITES[suite_name]
        logger.info(f"🚀 Running {suite_name} benchmark...")

        try:
            # Dynamic import
            module = __import__(suite_info["module"], fromlist=[suite_info["class"]])
            benchmark_class = getattr(module, suite_info["class"])

            # Instantiate and run
            benchmark = benchmark_class(output_dir=self.output_dir)
            benchmark.run_benchmark()

            logger.info(f"✅ {suite_name} benchmark completed")
            return {"status": "success"}

        except AttributeError as e:
            logger.error(f"❌ {suite_name} benchmark failed: Class not found - {str(e)}")
            logger.error(f"Available classes in module: {dir(module)}")
            import traceback

            logger.error(traceback.format_exc())
            return {"status": "error", "message": f"Class not found: {str(e)}"}

        except Exception as e:
            logger.error(f"❌ {suite_name} benchmark failed: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            return {"status": "error", "message": str(e)}

    def run_all(self, suites: list = None):
        """Run all or specified benchmarks"""
        if suites is None or "all" in suites:
            suites = list(self.BENCHMARK_SUITES.keys())

        logger.info(f"🎯 Running {len(suites)} benchmark suite(s)")

        for suite_name in suites:
            result = self.run_suite(suite_name)
            self.results[suite_name] = result

        # Save summary
        summary_file = self.output_dir / "benchmark_summary.json"
        with open(summary_file, "w") as f:
            json.dump(self.results, f, indent=2)

        logger.info(f"📊 Results saved to: {summary_file}")

        # Print summary
        self._print_summary()

    def _print_summary(self):
        """Print benchmark summary to console"""
        print("\n" + "=" * 80)
        print("📊 BENCHMARK SUMMARY")
        print("=" * 80)

        for suite_name, result in self.results.items():
            suite_info = self.BENCHMARK_SUITES.get(suite_name, {})
            name = suite_info.get("name", suite_name.upper())

            if result.get("status") == "success":
                summary = result.get("summary", {})
                total = summary.get("total_tests", 0)
                success = summary.get("successful", 0)
                print(f"✅ {name}: {success}/{total} tests passed")
            else:
                error_msg = result.get("message", result.get("status", "error"))
                print(f"❌ {name}: {error_msg}")

        print("=" * 80)
        print(f"📁 Full results: {self.output_dir}")
        print("=" * 80 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Run Educational Dialogue System Benchmarks")
    parser.add_argument(
        "--suite",
        nargs="+",
        choices=list(BenchmarkOrchestrator.BENCHMARK_SUITES.keys()) + ["all"],
        default=["all"],
        help="Benchmark suite(s) to run",
    )
    args = parser.parse_args()

    orchestrator = BenchmarkOrchestrator()
    orchestrator.run_all(args.suite)


if __name__ == "__main__":
    main()
