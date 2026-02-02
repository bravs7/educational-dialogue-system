# Educational Dialogue System - Setup Script for Windows

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  EDUCATIONAL DIALOGUE SYSTEM - SETUP" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

$projectRoot = Split-Path -Parent $PSScriptRoot

# Check if uv is installed
Write-Host "Checking for uv..." -ForegroundColor Yellow
$uvInstalled = Get-Command uv -ErrorAction SilentlyContinue

if (-not $uvInstalled) {
    Write-Host "ERROR: uv is not installed or not in PATH" -ForegroundColor Red
    Write-Host "`nPlease install uv first:" -ForegroundColor Yellow
    Write-Host "  https://docs.astral.sh/uv/getting-started/installation/" -ForegroundColor White
    Write-Host "`n"
    exit 1
}

Write-Host "uv found: $(uv --version)`n" -ForegroundColor Green

# Check Python version requirement
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersionFile = Join-Path $projectRoot ".python-version"
if (Test-Path $pythonVersionFile) {
    $pythonVersion = Get-Content $pythonVersionFile
    Write-Host "Required Python version: $pythonVersion`n" -ForegroundColor White
} else {
    Write-Host "Python version file not found, using default`n" -ForegroundColor Yellow
}

# Sync dependencies with uv
Write-Host "Installing dependencies with uv..." -ForegroundColor Yellow
Set-Location $projectRoot

try {
    uv sync
    if ($LASTEXITCODE -ne 0) {
        throw "uv sync failed"
    }
    Write-Host "Dependencies installed successfully`n" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

# Copy .env.example to .env if it doesn't exist
if (-not (Test-Path "$projectRoot\.env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item "$projectRoot\.env.example" "$projectRoot\.env"
    Write-Host ".env file created`n" -ForegroundColor Green
} else {
    Write-Host ".env file already exists`n" -ForegroundColor Green
}

# Check if Ollama is installed
Write-Host "Checking for Ollama..." -ForegroundColor Yellow
$ollamaInstalled = Get-Command ollama -ErrorAction SilentlyContinue

if (-not $ollamaInstalled) {
    Write-Host "WARNING: Ollama is not installed or not in PATH" -ForegroundColor Yellow
    Write-Host "`nPlease install Ollama:" -ForegroundColor Yellow
    Write-Host "  https://ollama.ai/download`n" -ForegroundColor White
} else {
    Write-Host "Ollama found`n" -ForegroundColor Green
    
    # Ask if user wants to download models
    $downloadModels = Read-Host "Do you want to download required Ollama models now? (y/n)"
    
    if ($downloadModels -eq "y" -or $downloadModels -eq "Y") {
        Write-Host "`nDownloading models..." -ForegroundColor Yellow
        uv run python scripts/download_models.py
    }
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  SETUP COMPLETE!" -ForegroundColor Green
Write-Host "============================================================`n" -ForegroundColor Cyan

Write-Host "Next steps:`n" -ForegroundColor Yellow
Write-Host "1. Make sure Ollama is running:" -ForegroundColor White
Write-Host "     ollama serve`n" -ForegroundColor Cyan

Write-Host "2. Download models (if not done already):" -ForegroundColor White
Write-Host "     uv run python scripts/download_models.py`n" -ForegroundColor Cyan

Write-Host "3. Copy your PDF file to data/raw/ or update the path in .env`n" -ForegroundColor White

Write-Host "4. Ingest documents:" -ForegroundColor White
Write-Host "     uv run python app/cli.py --ingest data/raw --no-chat`n" -ForegroundColor Cyan

Write-Host "5. Start the chat:" -ForegroundColor White
Write-Host "     uv run python app/cli.py`n" -ForegroundColor Cyan

Write-Host "For more information, check PROJECT_STRUCTURE.md`n" -ForegroundColor Yellow
