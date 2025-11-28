#!/bin/bash
# Ön Muhasebe Programı - Çalıştırma Scripti

cd "$(dirname "$0")"

# Virtual environment kontrolü
if [ ! -d "venv" ]; then
    echo "Virtual environment bulunamadı. Önce ./setup.sh çalıştırın."
    exit 1
fi

# Virtual environment'ı aktif et
source venv/bin/activate

# Python path'i ayarla
export PYTHONPATH="$(pwd):${PYTHONPATH}"

# Qt plugin path'ini ayarla
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
QT_PLUGIN_DIR="$(pwd)/venv/lib/python${PYTHON_VERSION}/site-packages/PyQt5/Qt5/plugins"
if [ -d "$QT_PLUGIN_DIR" ]; then
    export QT_PLUGIN_PATH="$QT_PLUGIN_DIR"
    export QT_QPA_PLATFORM_PLUGIN_PATH="$QT_PLUGIN_DIR/platforms"
fi

# CLI ile programı çalıştır
python3 src/cli.py run
