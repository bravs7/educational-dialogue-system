"""
Setup script to create the complete directory structure for the educational dialogue system.
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent

# Directory structure
DIRECTORIES = [
    # Config
    "config",
    
    # Data directories
    "data/raw",
    "data/cached/docling_json",
    "data/cached/docling_markdown",
    "data/chroma_db",
    "data/evaluation",
    "data/experiments",
    
    # Logs
    "logs",
    
    # Models
    "models",
    
    # Notebooks
    "notebooks",
    
    # Scripts
    "scripts",
    
    # Source code
    "src/assets/prompts",
    "src/assets/templates",
    "src/core",
    "src/infrastructure",
    "src/services",
    "src/schemas",
    "src/middleware",
    "src/evaluation",
    
    # Application
    "app",
    
    # Tests
    "tests/unit",
    "tests/integration",
    "tests/evaluation",
]

def create_directories():
    """Create all required directories."""
    for directory in DIRECTORIES:
        dir_path = BASE_DIR / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        
        # Create __init__.py for Python packages
        if directory.startswith("src/") or directory.startswith("tests/") or directory == "app":
            init_file = dir_path / "__init__.py"
            if not init_file.exists():
                init_file.write_text("")
        
        # Create .gitkeep for empty data directories
        if directory.startswith("data/") or directory in ["logs", "models", "notebooks"]:
            gitkeep = dir_path / ".gitkeep"
            if not gitkeep.exists():
                gitkeep.write_text("")
    
    print("✅ Directory structure created successfully!")

if __name__ == "__main__":
    create_directories()
