// Cangkang Tauri untuk simulator 8 House Manglayang.
// Simulator (frontend/index.html) berjalan apa adanya di webview; tidak ada logika game di Rust.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() {
    tauri::Builder::default()
        .run(tauri::generate_context!())
        .expect("H8-001: gagal menjalankan 8 House Manglayang");
}
