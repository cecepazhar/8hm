# 8 House Manglayang

Simulator rumah keluarga 3 lantai (lahan 10×35 m, lereng Kab. Bandung) dalam cangkang **Tauri 2**, mengikuti pola CACalm
(`app.toml`, workspace Cargo edisi 2024, rilis GitHub Actions pada tag `v*`).

- `frontend/index.html` — simulator Three.js satu berkas (apa adanya; sumber: artifact "Rumah Lereng 3 Lantai")
- `crates/house-app` — cangkang Tauri (tanpa logika game di Rust)
- `scripts/install-fedora.sh` — pasang dependensi, build RPM, dan install di Fedora

## Pasang di Fedora
```bash
git clone <repo> 8house && cd 8house   # atau salin folder ini
bash scripts/install-fedora.sh
```
Catatan jujur: scaffold ini BELUM dikompilasi di lingkungan pembuatnya (tidak ada webkit2gtk). Build pertama dijalankan oleh skrip di mesin Anda.

## Perbarui simulator
Salin `index.html` terbaru ke `frontend/index.html`, lalu build ulang.
