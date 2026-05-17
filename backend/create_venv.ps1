# Create a Python 3.11 venv (matches Render runtime.txt). Run from backend/:
#   .\create_venv.ps1

$ErrorActionPreference = "Stop"
$venvPath = Join-Path $PSScriptRoot "venv"

if (Get-Command py -ErrorAction SilentlyContinue) {
    $pyList = & py -0p 2>$null
    Write-Host "Installed Python versions:" -ForegroundColor Cyan
    Write-Host $pyList

    if ($pyList -match "3\.11") {
        Write-Host "`nCreating venv with Python 3.11..." -ForegroundColor Green
        if (Test-Path $venvPath) {
            Write-Host "Removing old venv..."
            Remove-Item -Recurse -Force $venvPath
        }
        & py -3.11 -m venv $venvPath
    } else {
        Write-Host "`nPython 3.11 not found. Install from https://www.python.org/downloads/" -ForegroundColor Red
        Write-Host "Or creating venv with default python..." -ForegroundColor Yellow
        & python -m venv $venvPath
    }
} else {
    Write-Host "Creating venv with default python..." -ForegroundColor Yellow
    & python -m venv $venvPath
}

Write-Host "`nActivate with:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\activate"
Write-Host "Then run:"
Write-Host "  pip install --upgrade pip"
Write-Host "  pip install -r requirements.txt"
Write-Host "  .\setup_windows.ps1"
