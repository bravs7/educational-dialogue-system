# Setup Public Assets Folder for Chainlit
# Creates directory structure and files

$projectRoot = Split-Path -Parent $PSScriptRoot
$publicDir = Join-Path $projectRoot "public"

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  SETTING UP PUBLIC ASSETS" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Create public directory
if (-not (Test-Path $publicDir)) {
    New-Item -ItemType Directory -Path $publicDir -Force | Out-Null
    Write-Host "✅ Created: public/" -ForegroundColor Green
} else {
    Write-Host "✅ Public folder already exists" -ForegroundColor Green
}

# Create custom.css (the artifact contains the full CSS)
$cssPath = Join-Path $publicDir "custom.css"
Write-Host "`n📝 Creating custom.css..." -ForegroundColor Yellow
Write-Host "⚠️  Please copy the CSS content from the artifact to: $cssPath" -ForegroundColor Yellow

# Create README in public folder
$readmePath = Join-Path $publicDir "README.md"
if (-not (Test-Path $readmePath)) {
    @"
# Public Assets

This folder contains static assets for the Chainlit web interface.

## Files

- **custom.css** - Custom styling for the UI (REQUIRED)
- **logo_dark.png** - Logo for dark theme (optional)
- **logo_light.png** - Logo for light theme (optional)
- **favicon.ico** - Browser favicon (optional)

## Usage

### 1. Custom CSS (Required)
Copy the CSS content from the artifact to ``custom.css``.

### 2. Logos (Optional)
Add your custom logo files:
- **Format:** PNG or SVG
- **Size:** ~200x50px for logos
- **Naming:** Must match exactly (logo_dark.png, logo_light.png)

### 3. Favicon (Optional)
Add a browser icon:
- **Format:** ICO
- **Size:** 32x32px
- **Name:** favicon.ico

## Enable in Configuration

Logos and favicon are already enabled in ``.chainlit/config.toml``:

``toml
[UI]
custom_css = "/public/custom.css"
# logo_dark = "/public/logo_dark.png"
# logo_light = "/public/logo_light.png"
# favicon = "/public/favicon.ico"
``

Uncomment the logo lines after adding your files.
"@ | Out-File -FilePath $readmePath -Encoding UTF8
    Write-Host "✅ Created: public/README.md" -ForegroundColor Green
}

Write-Host "`n✅ Public folder setup complete!`n" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Copy the CSS content from the artifact to public/custom.css" -ForegroundColor White
Write-Host "2. (Optional) Add logo files to public/" -ForegroundColor White
Write-Host "3. (Optional) Add favicon.ico to public/" -ForegroundColor White
Write-Host "4. Run Chainlit: .\scripts\run_chainlit.ps1`n" -ForegroundColor Cyan