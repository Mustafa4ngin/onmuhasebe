#!/bin/bash
# Ön Muhasebe Programı - Kurulum Scripti

cd "$(dirname "$0")"

# Python kontrolü
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 bulunamadı!"
    echo "Lütfen Python3 kurun: sudo apt-get install python3 python3-pip python3-venv"
    exit 1
fi

# PostgreSQL kontrolü
if ! command -v psql &> /dev/null; then
    echo "⚠️  PostgreSQL bulunamadı"
    read -p "PostgreSQL kurmak ister misiniz? (y/n): " install_pg
    if [ "$install_pg" = "y" ] || [ "$install_pg" = "Y" ]; then
        echo "PostgreSQL kuruluyor..."
        sudo apt-get update
        sudo apt-get install -y postgresql postgresql-contrib
        sudo systemctl start postgresql
        sudo systemctl enable postgresql
    else
        echo "❌ PostgreSQL olmadan program çalışmaz!"
        exit 1
    fi
fi

# PostgreSQL servisini başlat
if ! sudo systemctl is-active --quiet postgresql; then
    sudo systemctl start postgresql
fi

# Virtual environment oluştur
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# Virtual environment'ı aktif et
source venv/bin/activate

# Bağımlılıkları kur
pip install --upgrade pip --quiet 2>/dev/null || pip install --upgrade pip
pip install -r requirements.txt

# CLI ile kurulum yap
python3 src/cli.py setup

echo ""
echo "Programı çalıştırmak için: ./run.sh"

