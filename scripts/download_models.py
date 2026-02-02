#!/usr/bin/env python3
"""
Download Required Ollama Models - OPTIMIZED VERSIONS
Educational Dialogue System
"""

import subprocess
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.core.logger import setup_logger

logger = setup_logger()

# Models to download - OPTIMIZED WINNERS from testing
REQUIRED_MODELS = {
    "llm_fast": "llama3.1:8b",  # WINNER: Zero hallucinations, great Polish
    "llm_thinking": "deepseek-r1:8b",  # WINNER: Chain-of-Thought reasoning
    "embedding": "nomic-embed-text",  # WINNER: Fast (44 sent/s), 768 dims
}

OPTIONAL_MODELS = {
    "llm_thinking": "deepseek-r1:8b",  # Optional: for complex queries
}


def check_ollama_installed() -> bool:
    """Check if Ollama is installed and accessible."""
    try:
        subprocess.run(["ollama", "--version"], capture_output=True, text=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def list_installed_models() -> list[str]:
    """Get list of currently installed Ollama models."""
    try:
        result = subprocess.run(["ollama", "list"], capture_output=True, text=True, check=True)
        # Parse output (skip header)
        lines = result.stdout.strip().split("\n")[1:]
        models = [line.split()[0] for line in lines if line.strip()]
        return models
    except subprocess.CalledProcessError:
        return []


def pull_model(model_name: str) -> bool:
    """Pull a model from Ollama registry."""
    logger.info(f"Pulling model: {model_name}")
    print(f"\n📥 Pobieranie modelu: {model_name}")
    print("To może potrwać kilka minut...")

    try:
        subprocess.run(["ollama", "pull", model_name], check=True)
        logger.info(f"Successfully pulled {model_name}")
        print(f"✅ Pomyślnie pobrano {model_name}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to pull {model_name}: {e}")
        print(f"❌ Błąd podczas pobierania {model_name}")
        return False


def main():
    print("=" * 60)
    print("📦 POBIERANIE MODELI OLLAMA - WERSJE ZOPTYMALIZOWANE")
    print("=" * 60)

    # Check Ollama installation
    if not check_ollama_installed():
        print("\n❌ Ollama nie jest zainstalowana!")
        print("Pobierz ze strony: https://ollama.com/download")
        sys.exit(1)

    print("\n✅ Ollama jest zainstalowana")

    # List currently installed models
    print("\n📋 Sprawdzanie zainstalowanych modeli...")
    installed = list_installed_models()

    if installed:
        print("Zainstalowane modele:")
        for model in installed:
            print(f"  • {model}")
    else:
        print("Brak zainstalowanych modeli")

    # Determine which models need to be downloaded
    to_download = []

    # Required models
    for model_type, model_name in REQUIRED_MODELS.items():
        if model_type == "llm_thinking":
            continue  # Skip thinking model in required (it's optional)

        base_name = model_name.split(":")[0]
        if not any(base_name in inst for inst in installed):
            to_download.append((model_name, model_type, True))

    # Optional models
    for model_type, model_name in OPTIONAL_MODELS.items():
        base_name = model_name.split(":")[0]
        if not any(base_name in inst for inst in installed):
            to_download.append((model_name, model_type, False))

    if not to_download:
        print("\n✅ Wszystkie wymagane modele są już zainstalowane!")
        print("\n🏆 Modele zoptymalizowane (zwycięzcy testów):")
        print(f"  • {REQUIRED_MODELS['llm_fast']} - Szybki LLM (zero halucynacji)")
        print(f"  • {REQUIRED_MODELS['embedding']} - Embedding (44 zdania/s)")
        print("\n💡 Opcjonalny model:")
        print(f"  • {OPTIONAL_MODELS['llm_thinking']} - Myślący LLM (Chain-of-Thought)")
        return

    # Separate required and optional
    required_downloads = [m for m in to_download if m[2]]
    optional_downloads = [m for m in to_download if not m[2]]

    # Download required models
    if required_downloads:
        print(f"\n📥 Wymagane modele do pobrania: {len(required_downloads)}")
        for model_name, model_type, _ in required_downloads:
            print(f"  • {model_name} ({model_type})")

        success_count = 0
        for model_name, model_type, _ in required_downloads:
            if pull_model(model_name):
                success_count += 1

        if success_count != len(required_downloads):
            print(f"\n⚠️ Pobrano {success_count}/{len(required_downloads)} wymaganych modeli")
            sys.exit(1)

    # Ask about optional models
    if optional_downloads:
        print(f"\n💡 Dostępne opcjonalne modele: {len(optional_downloads)}")
        for model_name, model_type, _ in optional_downloads:
            print(f"  • {model_name} ({model_type})")

        response = input("\nCzy pobrać opcjonalne modele? (t/n): ")

        if response.lower() in ["t", "tak", "y", "yes"]:
            for model_name, model_type, _ in optional_downloads:
                pull_model(model_name)

    # Summary
    print("\n" + "=" * 60)
    print("✅ INSTALACJA ZAKOŃCZONA!")
    print("=" * 60)

    print("\n🏆 Zainstalowane modele zoptymalizowane:")
    installed_now = list_installed_models()

    for model_type, model_name in REQUIRED_MODELS.items():
        if model_type == "llm_thinking":
            continue
        base_name = model_name.split(":")[0]
        status = "✅" if any(base_name in inst for inst in installed_now) else "❌"
        print(f"  {status} {model_name} ({model_type})")

    print("\n💡 Opcjonalny model:")
    for model_type, model_name in OPTIONAL_MODELS.items():
        base_name = model_name.split(":")[0]
        status = "✅" if any(base_name in inst for inst in installed_now) else "⏭️"
        print(f"  {status} {model_name} ({model_type})")


if __name__ == "__main__":
    main()
