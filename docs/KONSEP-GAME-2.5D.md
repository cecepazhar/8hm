# Konsep Game Baru — 2.5D, Godot 4.x

> Lanjutan dari `ANALISA-PRODUK.md`. GDD lengkap: `GDD-LERENG.md` (*Lereng: Hillside Life*), plus `BRAND-GUIDE.md`, `STORY-BIBLE.md`, `MARKETING-PLAN.md`. 8HM tetap jadi cita-cita keluarga (tidak dikomersialkan); dokumen ini untuk **IP baru** yang bisa dirilis, disukai, dan menghasilkan.
> Modal: Claude (AI coding) + aset high-fidelity. Engine: Godot 4.

---

## 0. Jawaban singkat

Keinginan "2D tapi terasa 3D" itu sah dan sudah jadi kategori besar: namanya **2.5D isometrik**. Tapi genre yang disebut (RTS / RPG / Mobile Legends) punya biaya produksi yang jauh berbeda. Untuk solo + AI:

- **MOBA (Mobile Legends-style)** → jangan. Bukan soal sulit coding, tapi soal *live ops*: netcode 60 Hz, anti-cheat, 100+ hero, balancing tiap 2 minggu, tim 100+ orang. MLBB menghasilkan >US$1 M/hari karena punya 200+ staf, bukan karena gameplay-nya.
- **RTS PvP** → jangan. Pathfinding massal + lockstep determinism + netcode. Alternatifnya RTS-lite single-player (Bad North / Kingdom).
- **RPG / cozy sim 2.5D** → **ya**. Kontennya aset + cerita, bukan server. Bisa single-player, bisa mobile, bisa premium.

**Pilihan saya: cozy management sim isometrik 2.5D, mobile-first, premium + kosmetik.**
Kalau tetap ingin ada combat, tambahkan action-RPG ringan setelah vertical slice laku — jangan di versi pertama.

---

## 1. Gaya visual: tiga resep 2.5D (pilih satu)

| Resep | Contoh | Cara di Godot 4 | Biaya aset | Mobile |
|---|---|---|---|---|
| **A. HD-2D** — sprite 2D di dunia 3D, DOF + bloom | Octopath Traveler, Sea of Stars (5 jt pemain) | Scene 3D + `Sprite3D` billboard + kamera ortografis + `WorldEnvironment` (glow, DOF) | Tinggi (perlu 3D + sprite) | Berat |
| **B. Isometrik flat** — sprite di grid isometrik, lighting 2D | Fallout Shelter (US$100 jt), Project Highrise | `TileMapLayer` isometrik + `y_sort_enabled` + `Light2D` + normal map | Sedang | Ringan |
| **C. Vector/chunky 2.5D** — bentuk tebal, bayangan panjang | Cult of the Lamb (4,5–7 jt), Don't Starve | `Node2D` + `Polygon2D`/sprite + shader outline + `CanvasModulate` | Rendah–sedang | Ringan |

**Rekomendasi: B+ (isometrik dengan normal map, dynamic light, parallax, dan bayangan panjang).**
Alasan: terlihat "3D" karena cahaya dan bayangan, bukan karena poligon; asetnya bisa digambar 2D (murah, konsisten, AI-assisted); jalan di Android kelas menengah; dan tidak terkunci ke pipeline 3D yang mahal.

Resep teknis konkret:
- Tile 48×48 px, kamera ortografis 3/4, tile isometrik 2:1.
- Sprite punya **normal map** (Laigter) → `Light2D` memberi dimensi.
- `CanvasModulate` + shader untuk siklus pagi/siang/sore/malam; lampu jendela menyala otomatis.
- Bayangan: sprite elips di bawah karakter, bukan shadow map (mahal di mobile).
- Depth: 3 lapis parallax (langit, bukit, rumah), `y_sort` untuk pohon/orang.
- Air/daun: shader geser UV halus. Ini yang membuat flat terasa hidup.

---

## 2. Tiga konsep yang layak, dengan referensi

### Konsep 1 — *Tepi Lereng* (rekomendasi)
**Satu kalimat:** Kamu mewarisi rumah tua di lereng; kelola keluarga kecil, tanam, jual ke pasar, renovasi rumah, dan buka cerita desa selama 1 tahun (4 musim).

- **Loop:** pagi (rencanakan) → siang (kerja/ tanam/ bangun) → pasar (jual-beli) → malam (makan bersama, cerita, evaluasi) → musim baru.
- **Referensi:** Stardew Valley (41 jt kopi, solo dev), Fallout Shelter (US$100 jt, F2P), Cult of the Lamb (4,5–7 jt).
- **Diferensiasi:** latar **desa lereng Indonesia** (hujan, angkot, pasar pagi, gotong royong, bedug) — belum ada yang menggarap serius.
- **Monetisasi:** premium PC (US$9,99) + mobile "full unlock" sekali bayar + paket kosmetik (perabot, pakaian) + ekspansi musim.
- **Effort:** sedang. Tidak ada netcode, tidak ada balancing combat.

### Konsep 2 — *Rimba* (kalau ingin RPG/aksi)
**Satu kalimat:** Siang kelola rumah & keluarga, malam turun ke hutan untuk mengambil bahan dan melawan penjaga; hasilnya untuk membangun kembali rumah.

- **Loop:** homestead (manage) ↔ run (action 2.5D isometrik, 10–15 menit).
- **Referensi:** Moonlighter, Children of Morta, Cult of the Lamb, Hades (struktur run).
- **Monetisasi:** premium + kosmetik; DLC senjata/area.
- **Effort:** tinggi (combat feel, enemy AI, item balance, animasi 8 arah). Ini proyek 9–12 bulan, bukan 3.

### Konsep 3 — *Benteng* (RTS-lite)
**Satu kalimat:** Pertahankan kampung lereng dari banjir/ perambah dengan menempatkan pos, jalan, dan warga; tiap malam gelombang datang.

- **Referensi:** Kingdom Two Crowns, Bad North, They Are Billions (versi ringan).
- **Monetisasi:** premium murah + DLC peta.
- **Effort:** rendah–sedang, tapi **konten cepat habis** dan retensi pendek. Bagus sebagai proyek latihan 6 minggu, bukan flagship.

### Matriks

| Kriteria (bobot) | 1. Tepi Lereng | 2. Rimba | 3. Benteng |
|---|---|---|---|
| Fit brand keluarga/Islami (20%) | 9 | 6 | 7 |
| Pasar & monetisasi (25%) | 9 | 8 | 5 |
| Effort realistis solo+AI (25%) | 8 | 5 | 9 |
| Retensi/ konten panjang (15%) | 8 | 9 | 4 |
| Risiko teknis (15%) | 9 | 6 | 6 |
| **Skor** | **8,6** | **6,9** | **6,3** |

**Pilih Konsep 1.** Konsep 2 menyusul sebagai ekspansi ("mode hutan") kalau penjualan cukup.

---

## 3. Kenapa "cozy sim" bisa dimonetisasi tanpa gacha

| Model | Contoh | Angka | Catatan etis |
|---|---|---|---|
| Premium sekali bayar | Stardew Valley | 41 jt kopi @ US$15 | Paling disukai pemain |
| Premium + DLC | Dave the Diver | 10 jt kopi | DLC menambah cerita, bukan paywall |
| F2P + IAP kosmetik | Fallout Shelter | US$100 jt | Butuh retensi harian & live ops |
| F2P + gacha | Legend of Mushroom | besar, tapi... | Kontroversial, regulasi, tidak cocok brand |

**Aturan:** jual **produk** (unlock, kosmetik, ekspansi), bukan **mata uang** atau **peluang**. Tidak ada energy timer, tidak ada loot box untuk anak-anak.

Rekomendasi jalur: **PC premium dulu (Steam) → mobile "unlock penuh" sekali bayar → kosmetik**. Ini yang membuat review positif dan umur panjang; F2P hanya kalau punya tim live ops.

---

## 4. Tech: Godot 4 (dan catatan versi)

Fakta versi (per Des 2026): **stable terbaru = 4.7.2** (18 Agu 2026); **4.8 masih RC** (RC2, 27 Nov 2026). Jadi:

- **Produksi: Godot 4.7.2.** Stabil, dokumentasi cocok, ekspor Android/Steam matang.
- **4.8 hanya untuk eksperimen** di cabang terpisah; jangan rilis di RC.
- Naik ke 4.8 stable setelah rilis + 2 minggu patch.

### Struktur proyek yang disarankan
```
res://
  scenes/        main, world, house, ui
  scripts/       game_state.gd, clock.gd, economy.gd, save.gd
  data/          items.tres, rooms.tres, crops.tres, dialogue/*.json
  art/           tiles/, chars/, props/, ui/
  audio/
  addons/        dialogue_manager, aseprite_wizard, godotsteam
```

### Fitur engine yang dipakai (bukan plugin ajaib)
| Kebutuhan | Solusi Godot 4 |
|---|---|
| Grid isometrik | `TileMapLayer` (isometric) + `y_sort_enabled` |
| Urutan kedalaman | `YSort`/`y_sort_enabled` pada `Node2D` |
| NPC jalan | `NavigationRegion2D` + `NavigationAgent2D` |
| Siklus waktu | `Timer` + `CanvasModulate` + shader langit |
| Simpan | `ResourceSaver` (`.tres`) atau JSON berversi; **satu slot + export** |
| Dialog/ cerita | Addon `Dialogue Manager` (JSON) — jangan hardcode di script |
| Data item | `Resource` kustom, bukan dictionary di script |
| Musik adaptif | `AudioStreamPlayer` + bus + crossfade `Tween` |
| Ekspor | Android (arm64), Linux, Windows; Steam via `GodotSteam` |

### Peran Claude (realistis)
- **Bisa:** 70–80% boilerplate GDScript, sistem simpan, UI, tooling, generator konten, test headless (`godot --headless`), konversi data ke `Resource`, shader dasar.
- **Tidak bisa:** konsistensi gaya visual, *game feel*, balancing rasa, animasi karakter yang enak. Itu jam kerja manusia.
- **Pola kerja:** satu modul = satu tes headless + satu scene demo. Jangan biarkan AI menulis 3.000 baris sekaligus.

---

## 5. Scope vertical slice (6 minggu, target: bisa dimainkan 20 menit)

**Wajib ada:**
1. Satu rumah + halaman isometrik (1 layar besar, bukan open world).
2. 3 karakter (pemain + 2 NPC) dengan jadwal harian.
3. Siklus 1 hari (8 menit) + 7 hari berturut-turut.
4. 4 tanaman, 6 item, 1 pasar, uang, 3 tagihan.
5. Renovasi: 3 upgrade yang terlihat (atap bocor → kamar → dapur).
6. Simpan/ muat + pengaturan (bahasa ID/EN, kualitas, volume).
7. Onboarding 5 menit tanpa teks dinding.

**Tidak ada di slice:** combat, multiplayer, VR, kota, toko online, mini-game (catur/kuis), cuaca ekstrem, 8 karakter.

**Kriteria lulus:** 10 orang di luar keluarga menyelesaikan hari ke-3 tanpa dibantu, dan minimal 6 dari 10 bilang "mau lanjut".

---

## 6. Rencana 90 hari

| Minggu | Fokus | Output terukur |
|---|---|---|
| 1–2 | Prototipe isometrik: gerak, klik, 1 ruangan, 1 NPC, kamera | Bisa jalan 5 menit, 60 fps di laptop |
| 3–4 | Loop inti: waktu, kebutuhan, tanam, jual, uang | 1 hari penuh bisa diselesaikan |
| 5–6 | Renovasi + simpan + onboarding | Vertical slice 20 menit |
| 7–8 | Art pass: normal map, cahaya, 1 musim, UI final | Screenshot layak dipublikasikan |
| 9–10 | Android build + Steam page + trailer 40 detik | APK + halaman wishlist |
| 11–12 | Playtest 20 orang, perbaikan, demo publik | Demo di itch.io + Steam Next Fest |

Target realistis: **demo publik di hari ke-90**, rilis 1.0 di bulan ke-7–9.

---

## 7. Risiko yang harus dijaga

| Risiko | Mitigasi |
|---|---|
| Godot 4.8 RC dipakai di produksi | Pin 4.7.2; upgrade hanya setelah stable + patch |
| Aset AI tidak konsisten | AI untuk konsep & props; karakter final digambar/ di-retouch manusia; palet dikunci 32–48 warna |
| Volume aset membengkak | Batasi 1 musim untuk v1; tile reuse; style guide 1 halaman |
| Mobile kontrol canggung | Uji di HP nyata sejak minggu 3, bukan setelah selesai |
| Scope creep ala 8HM (24 modul) | Aturan: fitur baru hanya masuk kalau menggantikan fitur lama |
| Steam butuh capsule & trailer | Sisihkan 1 minggu khusus marketing asset |

---

## 8. Langkah berikutnya (pilih satu)

1. **Prototipe isometrik 2 hari** di Godot 4.7.2: satu ruangan, satu karakter bisa jalan & berinteraksi, kamera isometrik, cahaya 2D. Ini menjawab "apakah rasa 2.5D-nya sudah benar" sebelum menulis desain 20 halaman.
2. Tulis **GDD 1 halaman** *Tepi Lereng* (loop, 7 hari, daftar aset).

Saran saya: kerjakan (1) dulu — 2 hari, dan hasilnya menentukan apakah arah ini layak dilanjutkan.
