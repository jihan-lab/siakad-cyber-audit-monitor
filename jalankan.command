#!/bin/bash
# Klik dua kali berkas ini di Finder untuk menjalankan dashboard di komputer sendiri.
cd "$(dirname "$0")"
if [ ! -x .venv/bin/uvicorn ]; then
  echo "Menyiapkan lingkungan Python (hanya sekali, butuh internet)..."
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt || { echo "Gagal memasang paket."; read -r; exit 1; }
fi
echo "Dashboard berjalan di http://localhost:8000  (tutup jendela ini atau tekan Ctrl+C untuk berhenti)"
(sleep 4; open http://localhost:8000) &
.venv/bin/uvicorn app:app --port 8000
