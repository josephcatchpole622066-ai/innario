#!/bin/bash

#############################################################################
#  SETUP INNARIO - PDF + EMAIL
#  Script per setup ambiente, dipendenze e esecuzione
#############################################################################

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_PATH="$SCRIPT_DIR/venv"
REQUIREMENTS_FILE="$SCRIPT_DIR/requirements.txt"
MAIN_SCRIPT="$SCRIPT_DIR/download_and_ocr.py"

echo "╔════════════════════════════════════════════════════════╗"
echo "║  SETUP INNARIO - PDF + EMAIL                          ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""

# ============================================================================
# 1. VERIFICA E CREA VIRTUAL ENVIRONMENT
# ============================================================================
echo "📦 [1/3] Verifica Virtual Environment..."

if [ -d "$VENV_PATH" ]; then
    echo "   ✅ Virtual environment trovato: $VENV_PATH"
else
    echo "   🔄 Creazione virtual environment..."
    python -m venv "$VENV_PATH" || {
        echo "   ❌ Errore nella creazione del venv"
        exit 1
    }
    echo "   ✅ Virtual environment creato!"
fi

# ============================================================================
# 2. ATTIVA VIRTUAL ENVIRONMENT
# ============================================================================
echo "📦 [2/3] Attivazione Virtual Environment..."

ACTIVATE_SCRIPT="$VENV_PATH/Scripts/activate"

# Prova entrambi i percorsi (Windows e Unix-style)
if [ ! -f "$ACTIVATE_SCRIPT" ]; then
    ACTIVATE_SCRIPT="$VENV_PATH/bin/activate"
fi

if [ ! -f "$ACTIVATE_SCRIPT" ]; then
    echo "   ❌ Script di attivazione non trovato!"
    exit 1
fi

source "$ACTIVATE_SCRIPT" || {
    echo "   ❌ Errore nell'attivazione del venv"
    exit 1
}

echo "   ✅ Virtual environment attivato!"

# ============================================================================
# 3. INSTALLA DIPENDENZE PYTHON
# ============================================================================
echo "📦 [3/3] Installazione dipendenze Python..."

if [ ! -f "$REQUIREMENTS_FILE" ]; then
    echo "   ❌ File requirements.txt non trovato!"
    exit 1
fi

pip install --upgrade pip setuptools wheel > /dev/null 2>&1 || true
pip install -r "$REQUIREMENTS_FILE" || {
    echo "   ❌ Errore nell'installazione"
    exit 1
}

echo "   ✅ Dipendenze Python installate!"
echo ""

# ============================================================================
# 4. ESECUZIONE SCRIPT PRINCIPALE
# ============================================================================
echo "🚀 Avvio script principale..."
echo ""

python "$MAIN_SCRIPT" || {
    echo ""
    echo "❌ Errore durante l'esecuzione"
    exit 1
}

echo ""
echo "╔════════════════════════════════════════════════════════╗"
echo "║  ✅ COMPLETATO!                                       ║"
echo "╚════════════════════════════════════════════════════════╝"
echo ""
