#!/usr/bin/env sh
# Jalankan server lokal, lalu buka http://localhost:8080
cd "$(dirname "$0")"
echo "Buka: http://localhost:8080"
if command -v python3 >/dev/null; then exec python3 -m http.server 8080
elif command -v npx >/dev/null; then exec npx --yes serve -l 8080 .
else echo "Perlu python3 atau node"; exit 1; fi
