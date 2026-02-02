# Quick Start Script - Test with Przewodnik_po_historii_Polski.pdf
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  QUICK START - Educational Dialogue System" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

$projectRoot = Split-Path -Parent $PSScriptRoot
$pdfPath = "C:\Users\bravs\OneDrive - bravs\Documents\Claude\Profile\Przewodnik_po_historii_Polski.pdf"

# Check if PDF exists
if (-not (Test-Path $pdfPath)) {
    Write-Host "ERROR: PDF file not found at:" -ForegroundColor Red
    Write-Host "  $pdfPath`n" -ForegroundColor Yellow
    exit 1
}

Write-Host "Found PDF file: Przewodnik_po_historii_Polski.pdf`n" -ForegroundColor Green

# Check if Ollama is running
Write-Host "Checking if Ollama is running..." -ForegroundColor Yellow

$ollamaRunning = $false
for ($i = 1; $i -le 3; $i++) {
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
        $ollamaRunning = $true
        Write-Host "Ollama is running`n" -ForegroundColor Green
        break
    } catch {
        if ($i -lt 3) {
            Write-Host "Attempt $i/3 failed, retrying..." -ForegroundColor Yellow
            Start-Sleep -Seconds 2
        }
    }
}

if (-not $ollamaRunning) {
    Write-Host "ERROR: Cannot connect to Ollama" -ForegroundColor Red
    Write-Host "`nTroubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Verify Ollama process is running:" -ForegroundColor White
    Write-Host "   Get-Process ollama`n" -ForegroundColor Cyan
    Write-Host "2. If not running, start Ollama:" -ForegroundColor White
    Write-Host "   ollama serve`n" -ForegroundColor Cyan
    Write-Host "3. Test API manually:" -ForegroundColor White
    Write-Host "   Invoke-WebRequest http://localhost:11434/api/tags -UseBasicParsing`n" -ForegroundColor Cyan
    exit 1
}

# Set location
Set-Location $projectRoot

# Ingest the PDF
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  STEP 1: Ingesting PDF" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan
Write-Host "This will index the PDF file..." -ForegroundColor Yellow
Write-Host "Press Enter to continue or Ctrl+C to cancel`n" -ForegroundColor White
Read-Host

try {
    uv run python app/cli.py --ingest "$pdfPath" --no-chat
    
    if ($LASTEXITCODE -ne 0) {
        throw "Ingestion failed"
    }
} catch {
    Write-Host "`nERROR: Failed to ingest PDF" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

# Start interactive chat
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  STEP 2: Starting Interactive Chat" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan
Write-Host "The system is ready!" -ForegroundColor Green
Write-Host "You can now ask questions about Polish history.`n" -ForegroundColor White
Write-Host "Press Enter to start the chat..." -ForegroundColor Yellow
Read-Host

uv run python app/cli.py