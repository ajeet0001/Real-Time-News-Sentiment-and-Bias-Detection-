# Build PDF report (requires MiKTeX or TeX Live)
# Run from docs/report/:  .\build_report.ps1

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command pdflatex -ErrorAction SilentlyContinue)) {
    Write-Host "pdflatex not found." -ForegroundColor Red
    Write-Host "Install MiKTeX: https://miktex.org/download" -ForegroundColor Yellow
    Write-Host "Or TeX Live: https://tug.org/texlive/" -ForegroundColor Yellow
    exit 1
}

Write-Host "Building PDF (2 passes for TOC)..." -ForegroundColor Cyan
pdflatex -interaction=nonstopmode main.tex | Out-Null
pdflatex -interaction=nonstopmode main.tex | Out-Null

if (Test-Path "main.pdf") {
    Write-Host "Success: $PSScriptRoot\main.pdf" -ForegroundColor Green
    # Optional: open PDF
    # Start-Process main.pdf
} else {
    Write-Host "Build failed. Check main.log" -ForegroundColor Red
    exit 1
}

# Cleanup aux files (optional)
Remove-Item -ErrorAction SilentlyContinue main.aux, main.log, main.out, main.toc, main.lot, main.lof
