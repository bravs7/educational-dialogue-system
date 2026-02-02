# Complete Chainlit Setup Script
# Sets up the web interface with custom CSS and configuration

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  CHAINLIT WEB INTERFACE - COMPLETE SETUP" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

$projectRoot = Split-Path -Parent $PSScriptRoot

# Step 1: Verify .chainlit/config.toml
Write-Host "Step 1: Verifying Chainlit configuration..." -ForegroundColor Yellow

$chainlitDir = Join-Path $projectRoot ".chainlit"
$configPath = Join-Path $chainlitDir "config.toml"

if (Test-Path $configPath) {
    $configContent = Get-Content $configPath -Raw
    
    # Check for generated_by field
    if ($configContent -match 'generated_by\s*=\s*"[\d\.]+"') {
        Write-Host "✅ Config has generated_by field" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Config missing generated_by field - needs update!" -ForegroundColor Yellow
        Write-Host "   Please update .chainlit/config.toml from the artifact" -ForegroundColor White
    }
    
    # Check for custom_css
    if ($configContent -match 'custom_css\s*=\s*"/public/custom\.css"') {
        Write-Host "✅ Custom CSS enabled in config" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Custom CSS not enabled in config" -ForegroundColor Yellow
    }
} else {
    Write-Host "❌ .chainlit/config.toml not found!" -ForegroundColor Red
    exit 1
}

# Step 2: Create public directory
Write-Host "`nStep 2: Setting up public assets..." -ForegroundColor Yellow

$publicDir = Join-Path $projectRoot "public"
if (-not (Test-Path $publicDir)) {
    New-Item -ItemType Directory -Path $publicDir -Force | Out-Null
    Write-Host "✅ Created public/ directory" -ForegroundColor Green
} else {
    Write-Host "✅ Public directory exists" -ForegroundColor Green
}

# Step 3: Create custom.css
Write-Host "`nStep 3: Creating custom.css..." -ForegroundColor Yellow

& "$PSScriptRoot\create_custom_css.ps1"

# Step 4: Verify files
Write-Host "`nStep 4: Verifying installation..." -ForegroundColor Yellow

$requiredFiles = @{
    ".chainlit/config.toml" = "Chainlit configuration"
    "chainlit.md" = "Welcome screen"
    "public/custom.css" = "Custom CSS"
    "app/web.py" = "Web application"
}

$allGood = $true
foreach ($file in $requiredFiles.Keys) {
    $filePath = Join-Path $projectRoot $file
    if (Test-Path $filePath) {
        $size = (Get-Item $filePath).Length
        Write-Host "✅ $($requiredFiles[$file]): $file ($size bytes)" -ForegroundColor Green
    } else {
        Write-Host "❌ Missing: $file" -ForegroundColor Red
        $allGood = $false
    }
}

# Step 5: Check Ollama
Write-Host "`nStep 5: Checking Ollama status..." -ForegroundColor Yellow

try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 5 -UseBasicParsing
    Write-Host "✅ Ollama is running" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Ollama not responding" -ForegroundColor Yellow
    Write-Host "   Start Ollama: ollama serve" -ForegroundColor White
}

# Step 6: Check vector database
Write-Host "`nStep 6: Checking vector database..." -ForegroundColor Yellow

$dbPath = Join-Path $projectRoot "data\chroma_db"
if (Test-Path $dbPath) {
    $dbSize = (Get-ChildItem $dbPath -Recurse | Measure-Object -Property Length -Sum).Sum
    Write-Host "✅ Vector database found ($('{0:N0}' -f $dbSize) bytes)" -ForegroundColor Green
} else {
    Write-Host "⚠️  No vector database found" -ForegroundColor Yellow
    Write-Host "   Index documents: uv run python app/cli.py --ingest data/raw --no-chat" -ForegroundColor White
}

# Summary
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  SETUP SUMMARY" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

if ($allGood) {
    Write-Host "✅ All required files present" -ForegroundColor Green
    Write-Host "✅ Chainlit is ready to launch!`n" -ForegroundColor Green
    
    Write-Host "🚀 Launch Chainlit:" -ForegroundColor Yellow
    Write-Host "   .\scripts\run_chainlit.ps1`n" -ForegroundColor Cyan
    
    Write-Host "🌐 Then open in browser:" -ForegroundColor Yellow
    Write-Host "   http://localhost:8000`n" -ForegroundColor Cyan
} else {
    Write-Host "⚠️  Some files are missing" -ForegroundColor Yellow
    Write-Host "   Please create missing files from artifacts`n" -ForegroundColor White
}

Write-Host "📚 For help, see: CHAINLIT_GUIDE.md`n" -ForegroundColor White