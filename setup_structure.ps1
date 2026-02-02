# Setup script for educational dialogue system directory structure

$baseDir = $PSScriptRoot

$directories = @(
    "config",
    "data\raw",
    "data\cached\docling_json",
    "data\cached\docling_markdown",
    "data\chroma_db",
    "data\evaluation",
    "data\experiments",
    "logs",
    "models",
    "notebooks",
    "scripts",
    "src\assets\prompts",
    "src\assets\templates",
    "src\core",
    "src\infrastructure",
    "src\services",
    "src\schemas",
    "src\middleware",
    "src\evaluation",
    "app",
    "tests\unit",
    "tests\integration",
    "tests\evaluation"
)

foreach ($dir in $directories) {
    $fullPath = Join-Path $baseDir $dir
    if (!(Test-Path $fullPath)) {
        New-Item -ItemType Directory -Path $fullPath -Force | Out-Null
        Write-Host "Created: $dir" -ForegroundColor Green
    }
    
    # Create __init__.py for Python packages
    if ($dir -match "^src\\" -or $dir -match "^tests\\" -or $dir -eq "app") {
        $initFile = Join-Path $fullPath "__init__.py"
        if (!(Test-Path $initFile)) {
            New-Item -ItemType File -Path $initFile -Force | Out-Null
        }
    }
    
    # Create .gitkeep for data directories
    if ($dir -match "^data\\" -or $dir -in @("logs", "models", "notebooks")) {
        $gitkeepFile = Join-Path $fullPath ".gitkeep"
        if (!(Test-Path $gitkeepFile)) {
            New-Item -ItemType File -Path $gitkeepFile -Force | Out-Null
        }
    }
}

Write-Host "`n✅ Directory structure created successfully!" -ForegroundColor Cyan
