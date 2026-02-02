# Launch Chainlit Web Interface
# Educational Dialogue System

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "   CHAINLIT WEB INTERFACE - Educational Dialogue System" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

$projectRoot = Split-Path -Parent $PSScriptRoot

# 1. Sprawdzenie czy Ollama działa (żeby uniknąć błędów w aplikacji)
Write-Host "Checking Ollama status..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
    Write-Host "✅ Ollama is running`n" -ForegroundColor Green
} catch {
    Write-Host "❌ Ollama is NOT running!" -ForegroundColor Red
    Write-Host "Starting Ollama..." -ForegroundColor Yellow
    try {
        Start-Process "ollama" -ArgumentList "serve" -NoNewWindow
        Start-Sleep -Seconds 5
        Write-Host "✅ Ollama started`n" -ForegroundColor Green
    } catch {
        Write-Host "⚠️ Could not start Ollama automatically. Please run 'ollama serve' manually." -ForegroundColor Red
    }
}

# 2. Ustawienie ścieżki projektu
Set-Location $projectRoot

# 3. Uruchomienie Chainlit
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   STARTING SERVER..." -ForegroundColor Green
Write-Host "   The app will open automatically in your browser." -ForegroundColor Yellow
Write-Host "============================================================`n" -ForegroundColor Cyan

# ZMIANA: Używamy --host 127.0.0.1
# To sprawia, że Chainlit:
# 1. Nasłuchuje na localhost (bezpiecznie)
# 2. Sam otwiera poprawne okno przeglądarki (http://127.0.0.1:8000)
# 3. Nie generuje błędu 0.0.0.0

uv run chainlit run app/web.py --host 127.0.0.1 --port 8000 --watch