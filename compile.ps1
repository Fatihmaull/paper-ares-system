# One-command PDF build (MiKTeX)
$ErrorActionPreference = "Stop"
$miktex = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64"
if (-not (Test-Path $miktex)) {
    Write-Error "MiKTeX not found at $miktex"
}
$env:PATH = "$miktex;$env:PATH"
Push-Location $PSScriptRoot
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
Pop-Location
Write-Host "Built main.pdf"
