#!/usr/bin/env bash
# Build & pasang 8 House Manglayang di Fedora (RPM). Jalankan dari akar repo: bash scripts/install-fedora.sh
set -euo pipefail
cd "$(dirname "$0")/.."
echo "==> Paket sistem (butuh sudo)"
sudo dnf install -y webkit2gtk4.1-devel gtk3-devel libappindicator-gtk3-devel librsvg2-devel openssl-devel \
  libxdo-devel rpm-build gcc gcc-c++ curl wget file patchelf
if ! command -v cargo >/dev/null; then
  echo "==> Memasang Rust (rustup)"; curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y; . "$HOME/.cargo/env"
fi
rustc --version
if ! cargo tauri --version >/dev/null 2>&1; then echo "==> Memasang tauri-cli"; cargo install tauri-cli --version '^2' --locked; fi
echo "==> Build RPM"
( cd crates/house-app && cargo tauri build --bundles rpm )
RPM=$(ls -t target/release/bundle/rpm/*.rpm crates/house-app/target/release/bundle/rpm/*.rpm 2>/dev/null | head -1)
[ -n "$RPM" ] || { echo "RPM tidak ditemukan"; exit 1; }
echo "==> Memasang $RPM"; sudo dnf install -y "$RPM"
echo "Selesai. Jalankan: 8-house-manglayang (atau cari '8 House Manglayang' di menu aplikasi)"
