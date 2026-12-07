#!/bin/bash
set -e
cd "$(dirname "$0")"
source venv/bin/activate
PORT="${PORT:-7860}"
echo "Membuka WD14 Tagger di http://127.0.0.1:${PORT}"
exec python app.py
