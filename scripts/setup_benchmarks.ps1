# Setup Benchmark Suite
# Educational Dialogue System - Automated Benchmark Setup

Write-Host ""
Write-Host "===========================================================" -ForegroundColor Cyan
Write-Host "  BENCHMARK SUITE SETUP" -ForegroundColor Cyan
Write-Host "===========================================================" -ForegroundColor Cyan
Write-Host ""

$projectRoot = Split-Path -Parent $PSScriptRoot

# 1. Create benchmarks directory
$benchmarksDir = Join-Path $projectRoot "benchmarks"
if (-not (Test-Path $benchmarksDir)) {
    New-Item -ItemType Directory -Path $benchmarksDir -Force | Out-Null
    Write-Host "Created benchmarks/ directory" -ForegroundColor Green
} else {
    Write-Host "benchmarks/ already exists" -ForegroundColor Green
}

# 2. Create __init__.py
$initFile = Join-Path $benchmarksDir "__init__.py"
if (-not (Test-Path $initFile)) {
    New-Item -ItemType File -Path $initFile -Force | Out-Null
    Write-Host "Created __init__.py" -ForegroundColor Green
}

# 3. Create output directory
$dataDir = Join-Path $projectRoot "data"
$experimentsDir = Join-Path $dataDir "experiments"
$outputDir = Join-Path $experimentsDir "benchmarks"
if (-not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
    Write-Host "Created output directory" -ForegroundColor Green
}

# 4. Check if Ollama is running
Write-Host ""
Write-Host "Checking Ollama status..." -ForegroundColor Yellow
try {
    $ollamaResponse = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
    Write-Host "Ollama is running" -ForegroundColor Green
    
    # List installed models
    $models = ($ollamaResponse.Content | ConvertFrom-Json).models
    Write-Host ""
    Write-Host "Installed models: $($models.Count)" -ForegroundColor White
    foreach ($model in $models) {
        Write-Host "  - $($model.name)" -ForegroundColor Cyan
    }
}
catch {
    Write-Host "Ollama is NOT running!" -ForegroundColor Yellow
    Write-Host "Start Ollama: ollama serve" -ForegroundColor White
}

# 5. Suggest models to download
Write-Host ""
Write-Host "Recommended models for benchmarking:" -ForegroundColor Yellow
Write-Host "   LLM Models (10):" -ForegroundColor White
$llmModels = @(
    "llama3.3:8b", "llama3.1:8b", "mistral:7b", "gemma2:9b", "qwen2.5:7b",
    "phi4:14b", "aya:8b", "dolphin-llama3:8b", "openchat:7b", "neural-chat:7b"
)
foreach ($model in $llmModels) {
    Write-Host "     - $model" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "   Thinking Models (5):" -ForegroundColor White
$thinkingModels = @("deepseek-r1:8b", "llama3.3:8b", "qwen2.5:7b", "mistral:7b", "gemma2:9b")
foreach ($model in $thinkingModels) {
    Write-Host "     - $model" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "   Embedding Models (5):" -ForegroundColor White
$embeddingModels = @(
    "nomic-embed-text", "mxbai-embed-large", "bge-m3",
    "all-minilm", "snowflake-arctic-embed"
)
foreach ($model in $embeddingModels) {
    Write-Host "     - $model" -ForegroundColor Cyan
}

# 6. Offer to download models
Write-Host ""
Write-Host "Download all recommended models now? (This may take 30-60 minutes)" -ForegroundColor Yellow
$userResponse = Read-Host "   [y/n]"

if ($userResponse -eq "y" -or $userResponse -eq "Y") {
    Write-Host ""
    Write-Host "Downloading models..." -ForegroundColor Yellow
    
    $allModels = $llmModels + $thinkingModels + $embeddingModels | Select-Object -Unique
    $total = $allModels.Count
    $current = 0
    
    foreach ($model in $allModels) {
        $current++
        Write-Host ""
        Write-Host "[$current/$total] Pulling $model..." -ForegroundColor Cyan
        
        try {
            & ollama pull $model
            if ($LASTEXITCODE -eq 0) {
                Write-Host "  $model downloaded" -ForegroundColor Green
            }
            else {
                Write-Host "  $model failed to download" -ForegroundColor Yellow
            }
        }
        catch {
            Write-Host "  Error: $_" -ForegroundColor Red
        }
    }
    
    Write-Host ""
    Write-Host "Model download complete!" -ForegroundColor Green
}
else {
    Write-Host ""
    Write-Host "Skipping model download. You can download them later with:" -ForegroundColor White
    Write-Host "   ollama pull MODEL-NAME" -ForegroundColor Cyan
    Write-Host ""
}

# 7. Summary
Write-Host ""
Write-Host "===========================================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE!" -ForegroundColor Green
Write-Host "===========================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Benchmark files location:" -ForegroundColor Yellow
Write-Host "   $benchmarksDir" -ForegroundColor White
Write-Host ""

Write-Host "Output directory:" -ForegroundColor Yellow
Write-Host "   $outputDir" -ForegroundColor White
Write-Host ""

Write-Host "Run benchmarks:" -ForegroundColor Yellow
Write-Host "   # All benchmarks (2-4 hours)" -ForegroundColor White
Write-Host "   uv run python benchmarks/run_all.py --suite all" -ForegroundColor Cyan
Write-Host ""

Write-Host "   # Single benchmark suite" -ForegroundColor White
Write-Host "   uv run python benchmarks/run_all.py --suite llm" -ForegroundColor Cyan
Write-Host "   uv run python benchmarks/run_all.py --suite embedding" -ForegroundColor Cyan
Write-Host "   uv run python benchmarks/run_all.py --suite rag" -ForegroundColor Cyan
Write-Host ""

Write-Host "Documentation:" -ForegroundColor Yellow
Write-Host "   See benchmarks/README.md for full guide" -ForegroundColor White
Write-Host ""

Write-Host "===========================================================" -ForegroundColor Cyan
Write-Host ""