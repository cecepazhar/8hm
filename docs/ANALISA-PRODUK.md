# Analisa Produk & Rekomendasi — 8 House Manglayang

> Dokumen kerja untuk Prof. Cecep · Fathforce Studio · 7 Des 2026
> Basis analisa: `app/index.html` v1.0.1 (4.726 baris, 623 KB), `docs/rumah/`, `tauri/`, `vercel/`, riwayat git, plus uji jalan di browser.

---

## 0. Ringkasan Eksekutif

1. **Yang ada sekarang bukan game — tapi diorama rumah yang sangat kaya.** 24 modul fitur, 8 karakter, 5 bab cerita, ekonomi, VR. Semua *sistem* ada; yang tidak ada adalah **alasan bermain** (goal, tekanan, konsekuensi).
2. **Aset paling berharga bukan 3D-nya, tapi cerita + rumah nyata 350 m².** Itu moat yang tidak bisa ditiru kompetitor. 3D prosedural bisa disamai dalam 2 minggu; kisah "gubuk → rumah dua kamar → rumah ini" tidak.
3. **Pasar membuktikan simulator kehidupan lokal laku keras di Indonesia**: Bus Simulator Indonesia 100 jt+ unduhan, Sakura School Simulator 100 jt+, Toca Life World ~4,6 jt unduhan/30 hari. Tidak ada pemain dominan untuk *kehidupan keluarga Indonesia*.
4. **Rekomendasi utama: produk hibrida dua sisi** — (A) *Rumah Kita*, cozy family life sim untuk konsumen (Play Store + web), dan (B) mesin renovasi + RAB yang sama dijual sebagai alat prosumer/kontraktor. Satu engine, dua pasar, dua aliran pendapatan.
5. **Sebelum menambah fitur apa pun: potong 60%, bikin onboarding 10 menit pertama, dan bongkar monolith.** Menambah modul ke-25 tidak akan menambah retensi; menghapus 15 modul akan.

Skor kesiapan saat ini: **prototipe kaya / produk belum jadi** — 7/10 untuk keunikan, 3/10 untuk "layak dipakai orang luar".

---

## 1. Inventaris: apa yang sebenarnya sudah dibangun

| Aspek | Fakta terukur |
|---|---|
| Ukuran | `app/index.html` 4.726 baris / 623 KB, satu berkas, tanpa build step |
| Modul gameplay | 24 blok (`game8` … `game31`): mini-game, catur AI, drone/RC, jamaah, murotal, Iqra, builder, FathStore, sakit/wudhu, tidur, puasa, sekolah, editor penampilan, pointball, kehamilan, misi kota, kisah, performa, foto, ekonomi, kota syari, 3 bahasa |
| Karakter | 8 NPC dengan kebutuhan (8 need), jadwal, bobot aktivitas, follow/escort |
| Cerita | 5 bab (2015–2019), 31 node, flag pilihan → modal awal ekonomi |
| Dunia | Rumah 3 lantai + rooftop, 6 kavling kota, arena kuda, pointball, FathStore |
| Simpanan | 23 kunci `localStorage` terpisah (`res13`, `story16`, `city16`, `econ16`, `fam16`, …), tanpa skema/versi/migrasi |
| Platform | Web (CDN), web offline (`app-lokal`), PWA Vercel, Tauri (scaffold, **belum dikompilasi**) |
| Bahasa | EN / ID / AR (default mengikuti browser) |
| Kontrol | 21 handler `keydown`, joystick sentuh, pointer lock, WebXR |
| QA | 27 skrip puppeteer (`test/n*.mjs`), tanpa CI, tanpa unit test |
| Salinan berkas | 4 versi berbeda: 4.726 / 4.675 / 4.354 / 1.008 baris → sudah divergen |

**Yang belum ada sama sekali** (hasil grep): `tutorial`, `onboarding`, `pertama kali`, `selamat datang` = **0 kemunculan**. Tidak ada layar "apa yang harus saya lakukan sekarang".

---

## 2. Diagnosis: 7 masalah struktural

### 2.1 Identitas produk kabur
Satu build mencoba jadi empat produk sekaligus:
- **Portofolio rumah** (tur 3D rumah nyata, denah, RAB, tampak)
- **Life sim keluarga** (kebutuhan, jadwal, ekonomi)
- **Game anak** (Iqra, kuis, memori, puzzle)
- **Metaverse** (Kota Syari, FathStore, pointball, arena kuda, CACoin)

Akibatnya pesan ke pengguna tidak bisa satu kalimat. Di store, "aplikasi dengan 24 fitur" kalah dari "game di mana kamu jadi ayah dari 7 anak di rumah lereng bukit".

### 2.2 Tidak ada core loop & tidak ada kegagalan
Yang ada: daftar misi chore (kerja 4 dtk, sholat 6 dtk, jemur 4 dtk) + poin. Tidak ada:
- tekanan waktu atau sumber daya yang habis,
- konsekuensi (anak sakit, tagihan, rumah rusak),
- target menang/kalah,
- kurva kesulitan.

Tanpa itu, pemain berhenti setelah 6 menit karena tidak ada yang "mengejar" mereka. Ini masalah #1, bukan grafis.

### 2.3 Onboarding nol, beban kognitif maksimal
Sekali masuk: 8 karakter, 24 panel, 21 tombol keyboard (E, T, V, U, J, G, K, L, Z, X, C, N, P, F3…), 3 mode kamera, pengaturan 3 bahasa, volume, adzan, batas waktu. Tidak ada urutan "lakukan ini dulu". Pemain luar (bukan pembuatnya) akan menyerah di 90 detik pertama.

### 2.4 Ekonomi tidak konsisten dan tidak terbaca
- Mulai dengan **Rp 1.000.000** tanpa dijelaskan asalnya (kecuali setelah cerita).
- Label mata uang kontradiktif: `1 CAC = Rp1.000` **dan** `1 CAC = 1 dinar emas = 2,5 g emas ≈ Rp6,5 jt` (2,5 × Rp2.623.000). Dua makna di layar yang sama.
- CACoin (koin emas) sebagai mata uang game membawa implikasi regulasi/kepercayaan (nilai tukar, "investasi") yang tidak perlu untuk produk hiburan.
- Tidak ada *sink* yang jelas: pemain kaya cepat, lalu misi kehilangan arti.

### 2.5 Konten bercampur rating → risiko store
Build yang sama memuat: Iqra & kuis untuk anak **dan** kehamilan, kelahiran, adegan mesra "disensor 16+". Google Play Families Policy dan App Store rating akan menolak/meragukan kombinasi ini. Harus dipisah jadi dua edisi/DLC, bukan satu build.

### 2.6 Teknis: monolith + 4 salinan + simpanan terfragmentasi
- 623 KB satu berkas: mustahil kolaborasi, mustahil code splitting, mustahil tree-shaking.
- 4 salinan divergen (app / app-lokal / tauri / vercel) = bug yang diperbaiki di satu tempat, hidup di tempat lain.
- 23 kunci `localStorage` tanpa namespace & versi: tidak bisa export/import save, tidak bisa migrasi, hilang saat clear data, mustahil cloud sync.
- Tauri hanya scaffold (`main.rs` 370 byte, belum build) → klaim "aplikasi desktop" belum benar.
- Aset 100% prosedural (box/cylinder), tanpa pipeline glTF → tidak ada jalan ke artis/aset eksternal.
- Tanpa CI, tanpa test otomatis yang jalan di push, tanpa crash reporting, tanpa analytics.

### 2.7 Distribusi belum ada
Artifact `claude.ai/artifact/...` (mati), paket Vercel tanpa landing/funnel, tanpa halaman store, tanpa privacy policy, tanpa build Android, tanpa metrik. Jadi walau game-nya bagus, tidak ada jalur orang menemukannya.

---

## 3. Benchmark: pelajaran dari yang menang

| Produk | Skala | Kenapa menang | Pelajaran untuk 8HM |
|---|---|---|---|
| **Bus Simulator Indonesia** (Maleo) | 100 jt+ unduhan, 3,6 jt review | Lokal banget (PO Bus, bahasa, jalan Indonesia), gratis, bisa main 5 menit | "Indonesia" adalah fitur, bukan batasan |
| **Sakura School Simulator** | 100 jt+ unduhan | Kebebasan sandbox + eksplorasi, tanpa tekanan | Pemain muda suka *bermain peran*, bukan menyelesaikan misi |
| **Toca Life World** | ~4,6 jt unduhan & ~US$5,5 jt/30 hari | Dunia kecil, karakter lucu, cerita buatan pemain, langganan kosmetik | Konten anak = kosmetik + update rutin, bukan sistem kompleks |
| **House Flipper** | 2,3–5,6 jt kopi Steam, 94% positif | Loop renovasi jelas: beli → perbaiki → jual → naik kelas | Renovasi adalah loop, bukan fitur sampingan |
| **The Sims** | kategori sendiri | Simulasi kebutuhan + aspirasi + drama | Need & konsekuensi > jumlah fitur |

**Tiga pola yang berulang:** (1) satu loop yang bisa dijelaskan dalam satu kalimat; (2) identitas lokal/spesifik; (3) progres visual yang terlihat (rumah berubah, bukan angka poin).

---

## 4. Tiga arah produk

### A. *Rumah Kita* — cozy family life sim (konsumen)
Pemain menjadi salah satu anggota keluarga; menjalani hari (subuh → malam), memenuhi kebutuhan, bekerja, menabung, merenovasi rumah, menyelesaikan bab cerita. Target: keluarga & remaja 10+, orang tua yang main bersama anak. Platform: web gratis (bab 1) + Android premium.

### B. *Renovasi + RAB* — simulator desain/kontraktor (prosumer/B2B)
Engine yang sudah ada (denah, RAB, tampak, material) dijadikan alat: desain rumah, hitung RAB otomatis, walkthrough 3D untuk klien. Pasar: kontraktor, arsitek, developer kecil, agen properti. Monetisasi: lisensi/langganan, bukan store.

### C. *8HM World* — metaverse kota (FathStore, pointball, kavling)
Sandbox sosial. Biaya konten & moderasi paling tinggi, diferensiasi paling lemah, risiko rating paling besar.

### Matriks keputusan

| Kriteria (bobot) | A | B | C |
|---|---|---|---|
| Keunikan / moat (25%) | 9 | 7 | 3 |
| Ukuran pasar (20%) | 8 | 5 | 5 |
| Effort realistis solo+AI (20%) | 7 | 8 | 2 |
| Waktu ke pendapatan (15%) | 5 | 8 | 2 |
| Risiko kepatuhan/rating (10%) | 6 | 9 | 3 |
| Sinergi aset yang sudah ada (10%) | 10 | 9 | 6 |
| **Skor** | **7,9** | **7,5** | **3,4** |

### Rekomendasi: **A sebagai produk utama, B sebagai mesin pendapatan, C ditunda.**

Alasannya: A memakai seluruh aset naratif + rumah nyata dan bisa dijual ke pasar massal; B memakai aset teknis (plan-data, `build_rab.py`, `quantities.py`, tampak) yang sudah ada dan bisa menghasilkan uang lebih cepat tanpa menunggu viralitas; C menyerap energi tanpa bukti permintaan.

---

## 5. Blueprint v1 — *Rumah Kita* (scope ketat)

**Satu kalimat produk:** "Jadi bagian dari keluarga yang baru pindah ke rumah kecil di lereng Manglayang; jalani 30 hari, tata rumah, dan ubah gubuk jadi rumah impian."

### 5.1 Tiga pilar desain
1. **Hangat, bukan menantang.** Tidak ada game over; kegagalan = konsekuensi sosial (anak rewel, uang habis, rumah bocor).
2. **Rumah sebagai progres.** Setiap upgrade terlihat secara fisik (cat, perabot, kamar baru, rooftop).
3. **Kisah nyata sebagai kerangka.** 5 bab = 5 zona waktu; rumah berubah mengikuti cerita.

### 5.2 Core loop (target 3–5 menit per siklus)
```
PAGI (pilih 1 prioritas)  →  SIANG (kerja/ sekolah/ urus rumah)  →  SORE (belanja/ renovasi)
        ↑                                                                  ↓
        └────────────  MALAM (makan bersama, evaluasi, cerita)  ←──────────┘
```
Setiap siklus memberi: **uang** + **1 bahan/ perabot** + **1 potong cerita**.

### 5.3 Day loop & tekanan
- Waktu in-game 1 hari = 12–15 menit nyata (bisa dipercepat).
- Kebutuhan turun; kalau shalat/ makan/ tidur terlewat → konsekuensi halus (mood turun, anak sakit, malu).
- Tagihan mingguan (listrik, air, sekolah) = *sink* uang alami.
- Cuaca & acara: hujan (jemuran basah), tamu, Ramadan, hari raya.

### 5.4 Progres 30 hari
Hari 1–5: bertahan (kebutuhan dasar). Hari 6–15: renovasi 1 (kamar anak, dapur). Hari 16–30: renovasi 2 (rooftop, taman) + satu keputusan besar (pindah/ perluas/ buka usaha). Tiap 10 hari: bab cerita.

### 5.5 "10 menit pertama" (skrip onboarding — wajib)
| Detik | Yang terjadi |
|---|---|
| 0–8 | Cold open: 1 kalimat + 1 gambar rumah lama (2019). Tanpa menu, tanpa setting. |
| 8–25 | Kamu = Abi. Kamera turun ke badan. Prompt tunggal: "Buka pintu." Hanya 1 tombol. |
| 25–90 | Tugas 1: bangunkan anak (jalan + tekan E). Suara rumah aktif. |
| 90–180 | Tugas 2: shalat subuh berjamaah (mengajarkan sistem waktu & ruhani). |
| 180–300 | Tugas 3: masak & sarapan (mengajarkan inventory + kebutuhan). |
| 300–420 | Konflik kecil: uang tinggal Rp 250k, tagihan 3 hari lagi → buka peta misi. |
| 420–600 | Pemain memilih: kerja lembur (uang) atau bantu anak (hubungan). **Pilihan pertama yang berarti.** |
| Akhir | Kartu "Hari 1 selesai" + 3 hal yang bisa dilakukan besok. Baru di sini menu lengkap muncul. |

Prinsip: **satu tombol per langkah**, tidak ada panel sebelum pemain membutuhkannya.

### 5.6 Sistem inti v1 (hanya 6)
1. Waktu & kebutuhan (sudah ada)
2. Uang & tagihan (perbaiki makna CACoin)
3. Renovasi/ perabot (dari builder mode)
4. Relasi keluarga (dialog + kepercayaan)
5. Cerita 5 bab (sudah ada 31 node)
6. Simpan/ muat (schema v2)

### 5.7 Fitur yang dipotong dari v1 (dan alasannya)
| Fitur | Aksi | Alasan |
|---|---|---|
| Kota Syari, 6 kavling | Tunda | Butuh konten & balancing besar; bukan loop inti |
| FathStore (e-commerce in-game) | Tunda → ganti "toko bangunan" 1 layar | Metafora belanja online mengganggu fokus |
| Pointball, arena kuda, drone, RC | Tunda → "arcade" setelah bab 3 | Isi waktu, bukan tujuan |
| Catur AI, kuis, puzzle, memori | Tunda | Kompetitor lebih baik; bukan pembeda |
| 16+ (kehamilan, adegan mesra) | Pisah ke edisi "Kisah" 13+/16+ | Rating & kepercayaan orang tua |
| Puasa/ adzan/ murotal | Pertahankan, jadikan opsi | Diferensiasi budaya; jangan dipaksa |
| Mode VR | Tunda ke v1.2 | <2% pemain, biaya QA tinggi |
| Batas waktu 5–60 menit | Default mati; jadikan parental control | Membunuh retensi sesi |

---

## 6. Arsitektur teknis target

**Fase 0 — bongkar (wajib sebelum fitur baru)**
- Pisahkan `index.html` → `src/{engine,world,sim,ui,story,data}` (ESM) + Vite + TypeScript strict.
- Satu sumber data: `plan-data.json`, `story/*.yaml`, `items.json` — bukan literal di dalam JS.
- Hapus 3 salinan; `app-lokal` & `tauri` & `vercel` menjadi **output build**, bukan sumber.
- Aset: pipeline glTF + DRACO/KTX2; primitif tetap untuk prototipe.
- Simpanan: satu `save.json` berversi (`{v:2, profile, world, story, econ}`), autosave + export/import + migrasi.
- CI: typecheck + unit (Vitest) + smoke puppeteer + build Android (Capacitor) di tag.
- Telemetry opt-in, lokal-first: sesi, drop-off, fps, crash (tanpa PII).
- Anggaran performa: ≤150 draw call, ≤250k tri, 60 fps di GPU lemah / 30 fps di Android mid-range, load ≤8 detik.

**Fase 1 — v1.0 web + Android**
- PWA (installable) + Capacitor untuk Play Store; target APK <60 MB.
- Kontrol: default *one-thumb* (joystick + 1 tombol aksi), keyboard opsional.
- Simpan di cloud opsional (Supabase/ self-host) untuk lintas perangkat — fitur Pro.

---

## 7. Monetisasi & distribusi

| Jalur | Model | Harga | Catatan |
|---|---|---|---|
| Web | Demo gratis Bab 1 | Rp 0 | Akuisisi + SEO ("simulator rumah Indonesia") |
| Play Store | Premium unlock | Rp 49.000–79.000 sekali | Tanpa iklan (penting untuk rating keluarga) |
| Kosmetik | Paket pakaian/ perabot | Rp 15.000–25.000 | Tidak pay-to-win; anak aman |
| Pro (B2B) | Lisensi renovasi + RAB | Rp 1,5–5 jt/ tahun | Kontraktor, arsitek, agen properti |
| Steam | Early Access (nanti) | US$9,99 | Setelah v1 stabil & ada wishlist |

Aturan: **jangan jual CACoin/ koin emas.** Mata uang game yang bisa dibeli dengan uang nyata mendekati "virtual currency" yang diatur dan merusak kepercayaan orang tua. Semua transaksi = produk nyata (unlock, kosmetik, lisensi).

---

## 8. KPI & eksperimen 30 hari

| Metrik | Target v1 | Cara ukur |
|---|---|---|
| Completion Bab 1 | ≥ 45% | funnel event |
| Waktu sesi median | 12–20 menit | telemetry |
| D1 retention (web) | ≥ 25% | returning device |
| Crash-free session | ≥ 99% | error boundary + log |
| Load time (4G, Android mid) | ≤ 8 detik | Lighthouse/ WebPageTest |
| "Bingung" (help dibuka > 3×/sesi) | ≤ 10% | event |

Eksperimen pertama (2 minggu, 20 penguji): bandingkan **cold open cerita** vs **menu pilih karakter**. Hipotesis: cold open menaikkan completion Bab 1 ≥ 2×.

---

## 9. Roadmap

| Fase | Durasi | Output | Selesai bila |
|---|---|---|---|
| 0. Rapikan | 2 minggu | Monolith dipecah, 1 save v2, CI, 1 build (web+PWA), 15 modul diparkir | `pnpm build` hijau, 1 sumber kode, smoke test jalan |
| 1. v1 inti | 5–6 minggu | Onboarding 10 menit, 30-hari loop, renovasi, 5 bab, 6 sistem | 10 penguji luar menyelesaikan Bab 1 tanpa dibantu |
| 2. Rilis | 3–4 minggu | Play Store (premium), landing + trailer, privacy policy, rating 7+/13+ | 100 install, crash-free ≥99%, rating ≥4,2 |
| 3. Pro/B2B | 4 minggu | Mode renovasi + ekspor RAB/PDF, halaman lisensi | 3 kontraktor pilot bersedia bayar |
| 4. Ekspansi | berkelanjutan | Kosmetik, event Ramadan, Steam | D30 ≥ 10% |

Total ke rilis konsumen: **± 10–12 minggu** kerja fokus, bukan 12 bulan.

---

## 10. Risiko & mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Rating store ditolak (konten campur) | Rilis gagal | Pisahkan edisi 7+ dan 13+/16+ sejak desain |
| Konten agama dinilai keliru | Reputasi | Review ustadz/ ahli; sediakan mode "tanpa konten agama" |
| Mata uang ala emas | Regulasi/ kepercayaan | Hapus CACoin dari produk konsumen |
| Performa Android kelas bawah | Retensi | Budget draw call, kualitas adaptif, uji di 3 device nyata |
| Bus factor 1 (solo) | Proyek berhenti | CI + dokumentasi + data terpisah dari kode |
| Monolith makin besar | Mustahil dirawat | Fase 0 tidak boleh dilewati |

---

## 11. Aksi 7 hari ke depan

1. **Tetapkan kalimat produk** dan tulis di README + splash (1 kalimat, bukan 4).
2. **Bekukan fitur**: daftar 15 modul yang diparkir, komentari di kode, jangan dihapus.
3. **Buat `docs/GDD.md`**: loop, 30 hari, 6 sistem, skrip 10 menit pertama.
4. **Pisahkan cerita ke `story/ch1.yaml`** (31 node → data, bukan JS).
5. **Prototipe onboarding** di salinan terpisah, uji ke 3 orang non-gamer, rekam layar.
6. **Hapus 3 salinan kode**, jadikan build target.
7. **Tulis privacy policy + rencana rating** sebelum menulis kode Android.

---

## 12. Verdict

> Ini bukan proyek yang perlu ditambah fitur; ini proyek yang perlu **diberi bentuk**.
> Bahan mentahnya luar biasa: rumah nyata, keluarga nyata, cerita nyata, dan 24 sistem yang sudah jalan.
> Yang hilang cuma tiga: **alasan bermain, 10 menit pertama yang jelas, dan satu sumber kode.**
> Kalau tiga itu dibereskan, 8HM bisa jadi *Toca Life World*-nya Indonesia — dengan sesuatu yang tidak dimiliki Toca: kisah nyata sebuah keluarga.
