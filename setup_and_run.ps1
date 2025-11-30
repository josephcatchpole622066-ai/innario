#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Script automatico per setup ambiente, dipendenze e esecuzione
.DESCRIPTION
    - Crea/attiva virtual environment
    - Installa dipendenze Python
    - Scarica e installa Tesseract OCR
    - Esegue lo script principale
#>

param(
    [switch]$SkipTesseract = $false
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath = Join-Path $ScriptDir "venv"
$RequirementsFile = Join-Path $ScriptDir "requirements.txt"
$MainScript = Join-Path $ScriptDir "download_and_ocr.py"

Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  SETUP INNARIO - OCR + PDF                            ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# ============================================================================
# 1. VERIFICA E CREA VIRTUAL ENVIRONMENT
# ============================================================================
Write-Host "📦 [1/4] Verifica Virtual Environment..." -ForegroundColor Yellow

if (Test-Path $VenvPath) {
    Write-Host "   ✅ Virtual environment trovato: $VenvPath" -ForegroundColor Green
} else {
    Write-Host "   🔄 Creazione virtual environment..." -ForegroundColor Cyan
    try {
        python -m venv $VenvPath
        Write-Host "   ✅ Virtual environment creato!" -ForegroundColor Green
    } catch {
        Write-Host "   ❌ Errore nella creazione del venv: $_" -ForegroundColor Red
        exit 1
    }
}

# ============================================================================
# 2. ATTIVA VIRTUAL ENVIRONMENT
# ============================================================================
Write-Host "📦 [2/4] Attivazione Virtual Environment..." -ForegroundColor Yellow

$ActivateScript = Join-Path $VenvPath "Scripts\Activate.ps1"

if (-not (Test-Path $ActivateScript)) {
    Write-Host "   ❌ Script di attivazione non trovato!" -ForegroundColor Red
    exit 1
}

try {
    & $ActivateScript
    Write-Host "   ✅ Virtual environment attivato!" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Errore nell'attivazione: $_" -ForegroundColor Red
    exit 1
}

# ============================================================================
# 3. INSTALLA DIPENDENZE PYTHON
# ============================================================================
Write-Host "📦 [3/4] Installazione dipendenze Python..." -ForegroundColor Yellow

if (-not (Test-Path $RequirementsFile)) {
    Write-Host "   ❌ File requirements.txt non trovato!" -ForegroundColor Red
    exit 1
}

try {
    pip install --upgrade pip setuptools wheel | Out-Null
    pip install -r $RequirementsFile
    Write-Host "   ✅ Dipendenze Python installate!" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Errore nell'installazione: $_" -ForegroundColor Red
    exit 1
}

# ============================================================================
# 4. ESECUZIONE SCRIPT PRINCIPALE
# ============================================================================
Write-Host "📦 [4/4] Avvio script principale..." -ForegroundColor Yellow
Write-Host ""

Write-Host ""
Write-Host "🚀 Avvio script principale..." -ForegroundColor Cyan
Write-Host ""

try {
    python $MainScript
} catch {
    Write-Host "❌ Errore durante l'esecuzione: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  ✅ COMPLETATO!                                       ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
