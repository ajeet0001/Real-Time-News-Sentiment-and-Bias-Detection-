# Nuclear fix: delete broken venv and reinstall everything cleanly.
# Run from backend/:  .\reset_venv.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "=== News AI — clean venv reinstall ===" -ForegroundColor Cyan

if (Get-Command py -ErrorAction SilentlyContinue) {
    $py311 = & py -3.11 -c "import sys; print(sys.executable)" 2>$null
    if ($py311) {
        $python = "py -3.11"
        Write-Host "Using Python 3.11" -ForegroundColor Green
    } else {
        $python = "python"
        Write-Host "Python 3.11 not found — using default python" -ForegroundColor Yellow
    }
} else {
    $python = "python"
}

if (Test-Path "venv") {
    Write-Host "Removing old venv..."
    Remove-Item -Recurse -Force "venv"
}

Write-Host "Creating new venv..."
if ($python -eq "py -3.11") {
    & py -3.11 -m venv venv
} else {
    & python -m venv venv
}

$pip = ".\venv\Scripts\pip.exe"
$py = ".\venv\Scripts\python.exe"

Write-Host "Upgrading pip, setuptools, wheel..."
& $py -m pip install --upgrade pip setuptools wheel

Write-Host "Installing dependencies (may take several minutes)..."
& $pip install -r requirements.txt

Write-Host "Verifying imports..."
& $py -c @"
import fastapi
import pydantic
import pydantic_core
import numpy
import lxml_html_clean
from newspaper import Article
print('fastapi', fastapi.__version__)
print('pydantic', pydantic.__version__)
print('numpy', numpy.__version__)
print('newspaper/lxml OK')
"@

Write-Host ""
Write-Host "=== Done ===" -ForegroundColor Green
Write-Host "  .\venv\Scripts\activate"
Write-Host "  uvicorn main:app --reload --host 127.0.0.1 --port 8000"
