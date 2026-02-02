# Create Public Folder for Chainlit Assets
$projectRoot = Split-Path -Parent $PSScriptRoot
$publicDir = Join-Path $projectRoot "public"

Write-Host "`nCreating public assets folder..." -ForegroundColor Yellow

# Create public directory
if (-not (Test-Path $publicDir)) {
    New-Item -ItemType Directory -Path $publicDir -Force | Out-Null
    Write-Host "✅ Created: public/" -ForegroundColor Green
} else {
    Write-Host "✅ Public folder already exists" -ForegroundColor Green
}

# Create a minimal custom.css
$cssPath = Join-Path $publicDir "custom.css"
if (-not (Test-Path $cssPath)) {
    @"
/* Custom CSS for Educational Dialogue System */

/* Improve readability */
.message-content {
    line-height: 1.6;
    font-size: 0.95rem;
}

/* Better code blocks */
.message-content pre {
    background: #1e293b !important;
    border-radius: 0.5rem;
    padding: 1rem;
    overflow-x: auto;
}

.message-content code {
    background: rgba(37, 99, 235, 0.1);
    padding: 0.2rem 0.4rem;
    border-radius: 0.25rem;
    font-size: 0.875rem;
}

/* Smooth animations */
.message-container {
    animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateY(10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}
"@ | Out-File -FilePath $cssPath -Encoding UTF8
    Write-Host "✅ Created: public/custom.css" -ForegroundColor Green
} else {
    Write-Host "✅ custom.css already exists" -ForegroundColor Green
}

# Create README
$readmePath = Join-Path $publicDir "README.md"
if (-not (Test-Path $readmePath)) {
    @"
# Public Assets

Static files for the Chainlit web interface.

## Files

- **custom.css** - Custom styling (created automatically)
- **logo_dark.png** - Dark theme logo (optional, add your own)
- **logo_light.png** - Light theme logo (optional, add your own)
- **favicon.ico** - Browser icon (optional, add your own)

## To Enable Custom Assets

1. Add your logo files (PNG format, ~200x50px)
2. Add favicon.ico (32x32px)
3. Edit `.chainlit` and uncomment:
   ```toml
   logo_dark = "/public/logo_dark.png"
   logo_light = "/public/logo_light.png"
   favicon = "/public/favicon.ico"
   custom_css = "/public/custom.css"
   ```
"@ | Out-File -FilePath $readmePath -Encoding UTF8
    Write-Host "✅ Created: public/README.md" -ForegroundColor Green
} else {
    Write-Host "✅ README.md already exists" -ForegroundColor Green
}

Write-Host "`n✅ Public folder setup complete!`n" -ForegroundColor Green