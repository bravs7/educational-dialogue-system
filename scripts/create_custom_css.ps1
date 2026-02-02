# Create custom.css for Chainlit
# This script creates the custom CSS file with modern ChatGPT-style design

$projectRoot = Split-Path -Parent $PSScriptRoot
$publicDir = Join-Path $projectRoot "public"
$cssPath = Join-Path $publicDir "custom.css"

Write-Host "`nCreating custom.css..." -ForegroundColor Yellow

# Create public directory if it doesn't exist
if (-not (Test-Path $publicDir)) {
    New-Item -ItemType Directory -Path $publicDir -Force | Out-Null
    Write-Host "✅ Created public/ directory" -ForegroundColor Green
}

# CSS content
$cssContent = @'
/* ============================================================
   EDUCATIONAL DIALOGUE SYSTEM - CUSTOM CSS
   Modern ChatGPT-style UI with Polish educational theme
   ============================================================ */

/* ============================================================
   ROOT VARIABLES - Color Palette
   ============================================================ */
:root {
  /* Primary colors - Blue theme (educational, trustworthy) */
  --primary-500: #3b82f6;
  --primary-600: #2563eb;
  --primary-700: #1d4ed8;

  /* Semantic colors */
  --success: #10b981;
  --warning: #f59e0b;
  --error: #ef4444;
  --info: #3b82f6;

  /* Backgrounds */
  --bg-primary: #0f172a;
  --bg-secondary: #1e293b;
  --bg-tertiary: #334155;
  --bg-hover: #475569;

  /* Text colors */
  --text-primary: #f1f5f9;
  --text-secondary: #cbd5e1;
  --text-tertiary: #94a3b8;

  /* Borders */
  --border-color: #334155;
  --border-hover: #475569;
}

/* Light mode overrides */
[data-theme="light"] {
  --bg-primary: #ffffff;
  --bg-secondary: #f8fafc;
  --bg-tertiary: #f1f5f9;
  --bg-hover: #e2e8f0;

  --text-primary: #0f172a;
  --text-secondary: #475569;
  --text-tertiary: #64748b;

  --border-color: #e2e8f0;
  --border-hover: #cbd5e1;
}

/* ============================================================
   GLOBAL STYLES
   ============================================================ */
body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  background: var(--bg-primary) !important;
  color: var(--text-primary) !important;
}

* {
  scroll-behavior: smooth;
}

/* ============================================================
   MESSAGE BUBBLES - ChatGPT Style
   ============================================================ */
.message-container {
  margin-bottom: 1.5rem !important;
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* User messages - Right aligned, blue */
.user-message {
  background: var(--primary-600) !important;
  color: white !important;
  border-radius: 1rem !important;
  padding: 0.875rem 1.125rem !important;
  margin-left: auto !important;
  max-width: 80% !important;
  box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2) !important;
}

/* Assistant messages - Left aligned */
.assistant-message {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
  border-radius: 1rem !important;
  padding: 1rem 1.25rem !important;
  max-width: 85% !important;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05) !important;
}

/* ============================================================
   MESSAGE CONTENT
   ============================================================ */
.message-content {
  line-height: 1.7 !important;
  font-size: 0.95rem !important;
}

.message-content h1, .message-content h2, .message-content h3 {
  color: var(--primary-500) !important;
  font-weight: 600 !important;
  margin-top: 1.5rem !important;
}

/* ============================================================
   CODE BLOCKS
   ============================================================ */
.message-content pre {
  background: #1e1e1e !important;
  border: 1px solid #333 !important;
  border-radius: 0.75rem !important;
  padding: 1.25rem !important;
  overflow-x: auto !important;
  margin: 1rem 0 !important;
}

.message-content code {
  font-family: 'Consolas', 'Monaco', monospace !important;
  font-size: 0.875rem !important;
}

.message-content :not(pre) > code {
  background: rgba(37, 99, 235, 0.1) !important;
  color: var(--primary-400) !important;
  padding: 0.2rem 0.5rem !important;
  border-radius: 0.375rem !important;
}

/* ============================================================
   INPUT AREA
   ============================================================ */
.chainlit-input-container {
  background: var(--bg-secondary) !important;
  border: 2px solid var(--border-color) !important;
  border-radius: 1.5rem !important;
  padding: 0.75rem 1.25rem !important;
  transition: all 0.3s ease !important;
}

.chainlit-input-container:focus-within {
  border-color: var(--primary-500) !important;
  box-shadow: 0 4px 16px rgba(37, 99, 235, 0.2) !important;
}

/* Send button */
.chainlit-send-button {
  background: var(--primary-600) !important;
  color: white !important;
  border-radius: 50% !important;
  width: 40px !important;
  height: 40px !important;
  transition: all 0.2s ease !important;
}

.chainlit-send-button:hover {
  background: var(--primary-700) !important;
  transform: scale(1.05) !important;
}

/* ============================================================
   LINKS
   ============================================================ */
.message-content a {
  color: var(--primary-400) !important;
  text-decoration: none !important;
  transition: all 0.2s ease !important;
}

.message-content a:hover {
  color: var(--primary-300) !important;
  border-bottom: 1px solid var(--primary-300) !important;
}

/* ============================================================
   LOADING INDICATORS
   ============================================================ */
.chainlit-loading-dot {
  width: 8px !important;
  height: 8px !important;
  border-radius: 50% !important;
  background: var(--primary-500) !important;
  animation: pulse 1.4s ease-in-out infinite !important;
}

@keyframes pulse {
  0%, 100% { opacity: 0.4; transform: scale(0.8); }
  50% { opacity: 1; transform: scale(1.2); }
}

/* ============================================================
   SCROLLBAR
   ============================================================ */
::-webkit-scrollbar {
  width: 10px;
  height: 10px;
}

::-webkit-scrollbar-track {
  background: var(--bg-primary);
}

::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 5px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--bg-hover);
}

/* ============================================================
   RESPONSIVE DESIGN
   ============================================================ */
@media (max-width: 768px) {
  .user-message, .assistant-message {
    max-width: 90% !important;
  }
  
  .message-content {
    font-size: 0.9rem !important;
  }
}

/* ============================================================
   ACCESSIBILITY
   ============================================================ */
*:focus-visible {
  outline: 2px solid var(--primary-500) !important;
  outline-offset: 2px !important;
}

/* ============================================================
   END OF CUSTOM STYLES
   ============================================================ */
'@

# Write to file
$cssContent | Out-File -FilePath $cssPath -Encoding UTF8 -Force

Write-Host "✅ Created: $cssPath" -ForegroundColor Green
Write-Host "`nCustom CSS file created successfully!" -ForegroundColor Cyan
Write-Host "File size: $((Get-Item $cssPath).Length) bytes" -ForegroundColor White