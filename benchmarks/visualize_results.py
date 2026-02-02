#!/usr/bin/env python3
"""
BENCHMARK RESULTS VISUALIZER
Converts JSON results to readable tables and charts

Usage:
    python benchmarks/visualize_results.py --run run_20260117_143022
    python benchmarks/visualize_results.py --latest
"""

import argparse
import json
from pathlib import Path

import pandas as pd


class BenchmarkVisualizer:
    """Visualize benchmark results."""

    def __init__(self, run_dir: Path):
        self.run_dir = run_dir
        if not self.run_dir.exists():
            raise ValueError(f"Run directory not found: {run_dir}")

    def load_results(self, benchmark_type: str) -> dict | None:
        """Load results file."""
        file_path = self.run_dir / f"benchmark_{benchmark_type}_results.json"
        if not file_path.exists():
            return None

        with open(file_path, encoding="utf-8") as f:
            return json.load(f)

    def visualize_llm_results(self):
        """Visualize LLM benchmark results."""
        data = self.load_results("llm")
        if not data:
            print("⚠️  No LLM results found")
            return

        print("\n" + "=" * 100)
        print("📊 LLM BENCHMARK RESULTS")
        print("=" * 100)

        # Convert to DataFrame
        rows = []
        for model_result in data["results"]:
            model = model_result["model"]
            tests = model_result.get("tests", [])

            # Calculate averages
            successful = [t for t in tests if t.get("status") == "success"]
            if successful:
                avg_time = sum(t["generation_time_ms"] for t in successful) / len(successful)
                avg_tps = sum(t["tokens_per_second"] for t in successful) / len(successful)
                accuracy = sum(1 for t in successful if t.get("contains_expected", False)) / len(
                    successful
                )

                rows.append(
                    {
                        "Model": model,
                        "Avg Time (ms)": round(avg_time, 0),
                        "Avg Tok/s": round(avg_tps, 1),
                        "Success Rate": f"{len(successful)}/{len(tests)}",
                        "Accuracy": f"{accuracy * 100:.0f}%",
                    }
                )

        df = pd.DataFrame(rows)
        print(df.to_string(index=False))

        # Export to CSV
        csv_path = self.run_dir / "llm_results_summary.csv"
        df.to_csv(csv_path, index=False)
        print(f"\n💾 Saved to: {csv_path}")

    def visualize_embedding_results(self):
        """Visualize embedding benchmark results."""
        data = self.load_results("embedding")
        if not data:
            print("⚠️  No embedding results found")
            return

        print("\n" + "=" * 100)
        print("📊 EMBEDDING BENCHMARK RESULTS")
        print("=" * 100)

        rows = []
        for result in data["results"]:
            model = result["model"]
            speed_tests = result.get("speed_tests", [])
            quality_tests = result.get("quality_tests", [])

            if speed_tests:
                avg_time = sum(t["time_ms"] for t in speed_tests) / len(speed_tests)
                dimension = speed_tests[0]["dimension"]
            else:
                avg_time = 0
                dimension = 0

            if quality_tests:
                quality = sum(1 for t in quality_tests if t["correct"]) / len(quality_tests)
            else:
                quality = 0

            rows.append(
                {
                    "Model": model,
                    "Avg Time (ms)": round(avg_time, 1),
                    "Dimension": dimension,
                    "Quality": f"{quality * 100:.0f}%",
                }
            )

        df = pd.DataFrame(rows)
        print(df.to_string(index=False))

        csv_path = self.run_dir / "embedding_results_summary.csv"
        df.to_csv(csv_path, index=False)
        print(f"\n💾 Saved to: {csv_path}")

    def visualize_rag_results(self):
        """Visualize RAG pipeline results."""
        data = self.load_results("rag_pipeline")
        if not data:
            print("⚠️  No RAG results found")
            return

        print("\n" + "=" * 100)
        print("📊 RAG PIPELINE BENCHMARK RESULTS")
        print("=" * 100)

        rows = []
        for config_result in data["results"]:
            config = config_result["config"]
            tests = config_result.get("tests", [])

            successful = [t for t in tests if t.get("status") == "success"]
            if successful:
                avg_total = sum(t["total_time_ms"] for t in successful) / len(successful)
                avg_retrieval = sum(t["retrieval_time_ms"] for t in successful) / len(successful)
                avg_generation = sum(t["generation_time_ms"] for t in successful) / len(successful)
                quality = sum(1 for t in successful if t.get("has_expected_content", False)) / len(
                    successful
                )

                config_str = f"{config['embedding'][:15]}+{config['llm'][:12]}"

                rows.append(
                    {
                        "Config": config_str,
                        "Total (ms)": round(avg_total, 0),
                        "Retrieval (ms)": round(avg_retrieval, 0),
                        "Generation (ms)": round(avg_generation, 0),
                        "Quality": f"{quality * 100:.0f}%",
                    }
                )

        df = pd.DataFrame(rows)
        print(df.to_string(index=False))

        csv_path = self.run_dir / "rag_results_summary.csv"
        df.to_csv(csv_path, index=False)
        print(f"\n💾 Saved to: {csv_path}")

    def visualize_all(self):
        """Visualize all available results."""
        self.visualize_llm_results()
        self.visualize_embedding_results()
        self.visualize_rag_results()

        print("\n" + "=" * 100)
        print("✅ VISUALIZATION COMPLETE")
        print("=" * 100)
        print(f"\n📁 All results saved to: {self.run_dir}")
        print("\n📊 CSV files created:")
        for csv_file in self.run_dir.glob("*_summary.csv"):
            print(f"  • {csv_file.name}")


def find_latest_run(base_dir: Path) -> Path | None:
    """Find latest benchmark run directory."""
    runs = sorted(base_dir.glob("run_*"), reverse=True)
    return runs[0] if runs else None


def main():
    parser = argparse.ArgumentParser(description="Visualize Benchmark Results")
    parser.add_argument(
        "--run",
        type=str,
        help="Run directory name (e.g., run_20260117_143022)",
    )
    parser.add_argument(
        "--latest",
        action="store_true",
        help="Use latest run",
    )
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("./data/experiments/benchmarks"),
        help="Base benchmarks directory",
    )

    args = parser.parse_args()

    # Determine run directory
    if args.latest:
        run_dir = find_latest_run(args.base_dir)
        if not run_dir:
            print("❌ No benchmark runs found")
            return
        print(f"📁 Using latest run: {run_dir.name}")
    elif args.run:
        run_dir = args.base_dir / args.run
    else:
        print("❌ Please specify --run or --latest")
        return

    # Visualize
    visualizer = BenchmarkVisualizer(run_dir)
    visualizer.visualize_all()


if __name__ == "__main__":
    main()
