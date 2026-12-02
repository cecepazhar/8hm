# Rumah Lereng 3 Lantai — paket lokal

## Cara buka di localhost
- Linux/macOS: `./jalankan.sh`  → buka http://localhost:8080
- Windows: klik dua kali `jalankan.bat`
- Manual: `python3 -m http.server 8080` di folder ini
- Docker: `docker build -t rumah . && docker run -p 8080:80 rumah`

Jangan buka `index.html` langsung dengan klik dua kali (file://): modul JavaScript diblokir browser, harus lewat server lokal.
Font Google masih dimuat dari internet; tanpa internet tampilan memakai font cadangan, model 3D tetap jalan.

## Isi
- `index.html` — model 3D/VR (three.js lokal di `vendor/`)
- `dokumen/` — RAB (xlsx), ringkasan, checklist dokumen, asumsi, dan gambar tampak/potongan (`gambar/`)

## Kontrol mode Jalan-jalan
Klik layar = kunci mouse, WASD jalan, Shift lari, E atau klik = buka/tutup pintu, Esc = lepas mouse.
VR (WebXR) butuh HTTPS atau localhost, dan headset yang mendukung.
