# 8hm — 8 House Manglayang (Rumah Ku Syurga Ku VR)

Simulator rumah 3 lantai (lahan 350 m², lereng Kab. Bandung) — Three.js, satu berkas HTML.

- `app/index.html` — versi utama (memuat Three.js dari CDN jsdelivr). Buka lewat server statis, mis. `python3 -m http.server`.
- `app-lokal/` — versi offline (Three.js di `vendor/`), buka `index.html` lewat server statis.
- `tauri/` — scaffold aplikasi desktop Tauri (Fedora): `scripts/install-fedora.sh`. Belum dikompilasi.
- `tools/` — skrip RAB/denah/tampak; `release.sh` (path lama /home/claude — sesuaikan).
- `test/` — tes puppeteer (`mk.py` membangun `index.test.html`; `n*.mjs` skenario). Butuh `npm i` (three, puppeteer-core) + Chrome.
- `docs/rumah/` — ringkasan, RAB, potongan & tampak.

Sumber kebenaran: `app/index.html`. Artifact online: https://claude.ai/artifact/RXBAskfrNGWd6BB7zhz84D
Dokumen backlog & mode kisah ada di Project "Rumah Ku Syurga Ku VR" (claude.ai).
Fitur terbaru: Mode Foto (P), info performa (F3), Mode Kisah bab 1–5, jalan tanpa tembok melintang, lubang plafon tangga rooftop.
