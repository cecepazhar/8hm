# GDD — *Lereng: Hillside Life*
### Cozy life-sim isometrik 2.5D · Godot 4.7 · solo dev

> Dokumen ini adalah konsep lengkap v1. Semua angka adalah **target yang bisa diuji**, bukan janji.
> Judul final: **Lereng: Hillside Life** · Studio: **Fathforce Studio** · Repo: `fathforce/lereng`.
> Rangkaian dokumen: `ANALISA-PRODUK.md` (audit 8HM) → `KONSEP-GAME-2.5D.md` (pilihan genre & engine) → dokumen ini (GDD) → `BRAND-GUIDE.md` · `STORY-BIBLE.md` · `MARKETING-PLAN.md`.

---

## 0. Jawaban jujur atas dua pertanyaan

### "Bisakah jadi Stardew Valley berikutnya?"

Mekanismenya bisa; hasilnya tidak bisa dijanjikan. Angka dasarnya:

| Fakta | Angka |
|---|---|
| Stardew Valley | 41 jt kopi, dibuat ~4,5 tahun oleh 1 orang |
| Balatro (solo) | 5 jt+ kopi — pembuatnya memperkirakan "mungkin 10 kopi" |
| Rilis Steam 2025 | **47,5% terjual <100 kopi**, hanya **1,8% >100.000 kopi** |
| Median game berbayar (rilis Jan 2026) | ~**US$1.000** kotor dalam 8 bulan |
| 10% teratas | >US$49.000; 7–9% menembus US$100.000 |

Artinya: "Stardew berikutnya" adalah **outlier 1 dari 10.000**. Yang bisa direncanakan bukan takdirnya, tapi **probabilitasnya**:

- Target realistis tahun pertama: **10.000–30.000 kopi** (US$100k–300k kotor). Itu sudah mengubah hidup solo dev di Indonesia tanpa perlu menjadi fenomena dunia.
- Syaratnya bukan gameplay lebih inovatif dari Stardew, tapi: **satu loop yang enak, identitas yang tidak bisa ditiru, demo yang bagus, dan wishlist yang cukup sebelum rilis.**

Stardew menang karena (a) Harvest Moon sedang mati, (b) 4 tahun polishing, (c) loop-nya bisa dijelaskan dalam satu kalimat. Anda punya (a) celah yang sama: **belum ada life-sim berlatar Indonesia yang serius**; (b) harus dibatasi; (c) harus satu kalimat.

### "Bisakah Godot mengcover semuanya?"

**90% ya, tanpa plugin berbayar.** Rinciannya:

| Kebutuhan | Status di Godot 4.7 | Catatan |
|---|---|---|
| Grid isometrik | ✅ `TileMapLayer` (isometric) | Native |
| Urutan kedalaman | ✅ `y_sort_enabled` | Native |
| NPC jalan & menghindar | ✅ `NavigationRegion2D` + `NavigationAgent2D` | Native |
| Siklus waktu/ cuaca | ✅ `Timer` + shader + `CanvasModulate` | Native |
| Cahaya 2D + normal map | ✅ `Light2D`, `CanvasItemMaterial` | Kualitas bagus |
| Animasi karakter | ✅ `AnimatedSprite2D` / `AnimationTree` | Native |
| Data item/ tanaman | ✅ `Resource` kustom | Lebih rapi dari JSON |
| Dialog bercabang | ⚠️ Addon `Dialogue Manager` (gratis) | Jangan tulis sendiri |
| Impor Aseprite | ⚠️ Addon `Aseprite Wizard` | Hemat berjam-jam |
| Steam (achievement, cloud) | ⚠️ `GodotSteam` | Perlu build khusus |
| Android (IAP, haptic) | ⚠️ Plugin `Godot Play Billing` | Sedikit kerja |
| Konsol (Switch/PS) | ❌ | Butuh porting house + publisher |
| Analytics/ crash report | ❌ | Pakai layanan eksternal |
| Open world besar | ⚠️ | Perlu chunking manual; bukan masalah untuk 1 desa |

Kesimpulan: untuk satu desa, satu rumah, 6 NPC — **Godot lebih dari cukup**, dan jauh lebih ringan untuk solo dev daripada Unity/Unreal.

**Catatan versi:** stable terbaru **4.7.2** (18 Agu 2026). **4.8 masih RC2** (27 Nov 2026) — jangan dipakai produksi.

---

## 1. Identitas Game

**Judul kerja:** *Tepi Lereng* (EN: *Hillside Seasons*)
Alternatif: *Rumah di Tepi Lereng*, *Cileuweung*, *Musim di Lereng*, *Warisan Lereng*.

**Satu kalimat:**
> Kamu kembali ke rumah warisan di lereng, dengan istri dan satu anak; dalam 2 tahun (2 musim hujan/ kemarau, 4 kali Ramadan), kamu harus membuat rumah itu layak ditinggali dan desa itu percaya lagi padamu.

**Fantasi pemain:** bukan "jadi petani super", tapi **"hidup cukup, rumah membaik, tetangga rukun"**. Tenang, tidak mengejar, tapi setiap hari ada yang berubah secara fisik.

**Pilar desain:**
1. **Rumah adalah progres.** Setiap uang yang keluar mengubah bangunan yang bisa dilihat & dimasuki.
2. **Desa punya memori.** NPC mengingat perbuatan; harga pasar & bantuan bergantung reputasi.
3. **Tidak ada game over, ada konsekuensi.** Tagihan, sakit, panen gagal — bukan kematian.
4. **Mobile-first, satu tangan.** Bisa dimainkan 5 menit sambil menunggu; tidak ada menu bertingkat.

---

## 2. Dunia & Tokoh

**Latar:** Kampung Cileuweung, lereng utara, 2027. Fiktif, bukan rumah/ keluarga nyata (8HM tetap milik pribadi).

**Peta v1** (3 area, ± 6 layar):
- **Rumah & pekarangan** — rumah 3 tingkat kecil yang rusak bertahap.
- **Kebun & saung** — 2 petak tanam, kolam, kandang ayam.
- **Pasar & jalan kampung** — 1 pasar pagi (buka 05.00–11.00), bengkel, warung, musala.

**Tokoh (6):**

| Nama | Peran | Fungsi |
|---|---|---|
| **Aki Umar** (72) | Kakek, pemilik awal rumah | Pemberi tugas, penjaga memori keluarga |
| **Teh Neng** (38) | Tetangga, pedagang pasar | Harga jual, gosip, bantuan benih |
| **Pak RT Darman** (50) | Ketua RT | Proyek gotong royong, izin bangunan |
| **Bu Yati** (45) | Guru ngaji/ warung | Kebutuhan anak, acara sekolah |
| **Jaka** (17) | Anak tetangga, pemuda | Tenaga bantu, konflik modern vs adat |
| **Keluarga pemain** | Istri + 1 anak (nama & gender dipilih) | Kebutuhan emosional & harian |

**Bahasa:** Indonesia utama, Inggris tersedia (Steam global). Tidak ada terjemahan harfiah — tulis ulang, bukan diterjemahkan.

---

## 3. Struktur Waktu

- **1 hari in-game = 12 menit nyata** (06.00–24.00; tidur mempercepat).
- **1 musim = 28 hari**; 2 musim (hujan & kemarau) = 1 tahun.
- **v1 = 1 tahun** (± 11–13 jam bermain santai), **2 tahun** untuk ending lengkap.
- Hari libur: Jumat (pasar sepi, kegiatan keagamaan), Ramadan (30 hari, puasa, tarawih, belanja naik), Lebaran (acara puncak).

**Kurva tekanan (bukan kesulitan):**

| Fase | Hari | Fokus pemain | Uang |
|---|---|---|---|
| Bertahan | 1–14 | Makan, tidur, tagihan pertama | ~Rp 250k |
| Membangun | 15–56 | Panen pertama, renovasi 1–2 | Rp 1–3 jt |
| Membuka | 57–112 | Gotong royong, cerita, renovasi 3–4 | Rp 5–10 jt |
| Warisan | 113–224 | Keputusan akhir: jual / rawat / wariskan | ≥ Rp 20 jt |

---

## 4. Core Loop

```
PAGI 06.00  rencanakan (3 slot: kerja / sosial / istirahat)
   ↓
SIANG       tanam, rawat, bangun, antar anak, pasar
   ↓
SORE        jual hasil, beli bahan, gotong royong
   ↓
MALAM       makan bersama (dialog), doa, evaluasi hari
   ↓
TIDUR       simpan, kartu "besok" (1 kalimat), cuaca
```

Setiap siklus memberi **3 hal**: uang, 1 bahan/ perabot, 1 potong cerita. Tidak ada hari yang kosong.

---

## 5. Sistem v1 (7 inti, tidak lebih)

### 5.1 Bertani
9 tanaman (cabai, tomat, sawi, kangkung, ubi, jagung, pisang, kopi, jahe). Tiap tanaman: 4–8 hari, 3 fase visual. Kualitas dipengaruhi cuaca & perawatan (bukan RNG murni).

### 5.2 Ekonomi & pasar
- Harga berubah tiap hari (permintaan pasar), pemain bisa **menawar** (minigame 1 tombol).
- Pengeluaran: benih, pakan, listrik, air, sekolah, perbaikan.
- **Tidak ada mata uang premium.** Rupiah saja.
- Uang awal Rp 250.000 (dari penjualan motor).

### 5.3 Renovasi rumah (progres utama)
5 tingkat, tiap tingkat mengubah interior + eksterior yang bisa dimasuki:

| Tkt | Biaya | Yang berubah |
|---|---|---|
| 0 | — | Atap bocor, 1 kamar, dapur tanah |
| 1 | Rp 1,5 jt | Atap baru, kasur, listrik |
| 2 | Rp 4 jt | Dapur, kamar anak, kamar mandi |
| 3 | Rp 9 jt | Ruang tamu, teras, jendela |
| 4 | Rp 18 jt | Lantai 2, musala kecil, taman |

### 5.4 Hubungan & reputasi
- 6 NPC, masing-masing punya 3 tahap kedekatan; hadiah & dialog berubah.
- **Reputasi desa** (0–100): memengaruhi harga, bantuan, dan akhir cerita.
- Bukan sistem "hadiah tiap hari" — cukup 1 percakapan/ hari.

### 5.5 Gotong royong (pembeda utama)
Proyek desa yang butuh kontribusi pemain + NPC: perbaikan jembatan, irigasi, atap pasar, musala. Bukan "bundle" ala Stardew — **kerja bersama yang terlihat** (NPC benar-benar ikut bekerja di layar). Membuka akses area & menurunkan biaya.

### 5.6 Cuaca & musim
Hujan (tanaman cepat, jemuran basah, NPC mengungsi), kemarau (perlu menyiram, sumur kering), angin (atap rusak kalau belum diperbaiki). Efek visual + mekanik, bukan sekadar partikel.

### 5.7 Cerita
12 beat, 4 pilihan besar (jual rumah / buka usaha / rawat / wariskan). Dialog 100% data (`dialogue/*.json`), bukan hardcode.

---

## 6. Konten v1 (anggaran produksi)

| Aset | Jumlah | Catatan |
|---|---|---|
| Tile isometrik | 180 | tanah, rumput, jalan, air, atap, interior |
| Props | 120 | perabot, pohon, kendaraan, pasar |
| Karakter | 7 (6 NPC + pemain) × 4 arah × 6 animasi | jalan, kerja, duduk, tidur, bicara, emote |
| Item icon | 60 | 24×24 |
| UI panel | 12 layar | tanpa submenu dalam |
| Dialog | ± 12.000 kata | ID; EN ditulis ulang |
| Musik | 6 track (10 menit loop) | gamelan, kecapi, ambient hujan |
| SFX | 80 | langkah, ayam, jangkrik, pasar, hujan |

Total realistis: **± 400–450 aset**. Ini pekerjaan terbesar — bukan kode.

---

## 7. Arah Visual & Audio

**Visual (2.5D isometrik):** tile 48×48, kamera ortografis 2:1, palet 40 warna (hijau lumut, tanah, krem, merah bata). Sprite dengan **normal map** + `Light2D`; bayangan elips; 3 lapis parallax (langit → bukit → kampung); `CanvasModulate` untuk pagi/siang/sore/malam; hujan dengan shader garis + riak.

**Audio:** gamelan salendro + kecapi untuk pagi, ambient jangkrik untuk malam, hujan & angin berlapis. Suara adzan **opsional** (default mati, bisa dinyalakan) — jangan pernah dipaksa. Tidak ada musik "epik"; harus bisa didengar 10 jam.

---

## 7.1 Bahasa: Inggris dulu, Indonesia tetap rilis bersamaan

**Keputusan:** tulis konten dalam **Inggris sebagai sumber kebenaran**, Indonesia sebagai bahasa kedua yang rilis di hari yang sama. **Bukan English-only**, dan bukan Indonesia-dulu-terjemah-belakangan.

Alasan:
- Steam = pasar utama pendapatan; halaman toko, review, dan streamer global berbahasa Inggris.
- Identitas tidak hilang karena bahasa. Bukti: *Coffee Talk* (Toge Productions, Indonesia) meraup **US$550 ribu dalam <1 bulan**; *A Space for the Unbound* (Mojiken, Surabaya) berlatar Indonesia, teks Inggris, menang Indonesia Game Awards 2023 dan Japan Future Award.
- Pasar Indonesia besar untuk unduhan & viralitas TikTok, tetapi kecil untuk pembelian di Steam. Karena itu Indonesia jadi **alat pemasaran + versi mobile**, bukan sumber pendapatan utama.

Aturan penulisan:
- Istilah budaya **tidak diterjemahkan**: warung, gotong royong, angkot, bedug, musala, teh, aki. Beri konteks lewat kalimat, bukan catatan kaki.
- Dialog Indonesia **ditulis ulang**, bukan terjemahan harfiah. Nada: hangat, sederhana, tidak puitis berlebihan.
- Glosarium 1 halaman untuk konsistensi (nama tempat, sapaan, mata uang).

Teknis:
- Semua teks lewat `tr()` + CSV (`localization/strings.csv`), kunci stabil (`npc.neng.greet.01`). Tidak ada string di dalam scene.
- Font Latin dengan dukungan diakritik; siapkan ruang UI untuk **text expansion ±30%**.
- Subtitle untuk semua dialog bersuara; tidak ada teks yang hanya muncul sebagai gambar.

Biaya: 12.000 kata. Draf Inggris oleh Anda + Claude, lalu **editor berbayar US$300–800** — ini pengeluaran paling berdampak per rupiah. Terjemahan ID: tulis ulang sendiri (±3 minggu malam).

Bahasa tambahan **setelah** rilis, berdasarkan data wishlist: Mandarin Sederhana, Rusia, Spanyol, Portugis Brasil, Jerman.

---

## 8. UI/UX Mobile-first

- **Satu tangan:** joystick kiri, satu tombol aksi kanan (konteks otomatis: tanam/ panen/ bicara/ masuk).
- Tidak ada menu bersarang lebih dari 1 level. Inventori = grid 4×5, satu layar.
- Teks 16 px minimum, kontras WCAG AA, subtitle untuk semua dialog.
- Simpan otomatis setiap pagi + manual; satu slot + export/ import.
- Target: bisa menyelesaikan hari pertama **tanpa membaca bantuan**.

---

## 9. Arsitektur Teknis (Godot 4.7.2)

```
project.godot
autoload/
  Game.gd        # state global, referensi
  Clock.gd       # waktu, musim, cuaca
  Save.gd        # simpan/muat berversi
  Audio.gd       # bus, crossfade, oklusi sederhana
  Events.gd      # signal bus (decoupling)
scenes/
  world/World.tscn (TileMapLayer + YSort)
  actors/Player.tscn, NPC.tscn
  house/House.tscn (5 varian)
  ui/HUD.tscn, Pasar.tscn, Dialog.tscn
data/
  crops/*.tres, items/*.tres, npcs/*.tres, dialogue/*.json
```

**Aturan teknis:**
- Semua data = `Resource` (bukan dictionary di script). Konten bisa ditambah tanpa menyentuh kode.
- Komunikasi antar sistem lewat **signal bus**, bukan `get_node("../../..")`.
- Simpan: satu `save.json` berversi `{v, seed, clock, money, house, npc, story, inventory}` + migrasi per versi. Autosave atomik (tulis `.tmp`, rename).
- Target performa: 60 fps di laptop iGPU; 30–60 fps di Android mid-range; ≤ 250 MB RAM; load < 5 detik.
- Test: `godot --headless` untuk logika ekonomi, waktu, simpan; 1 scene demo per sistem.

---

## 10. Alur Kerja Solo + Claude

| Waktu | Aktivitas | Aturan |
|---|---|---|
| 09.00–11.00 | 1 sistem: desain → kode | Satu sistem per sesi, jangan campur |
| 11.00–12.00 | Uji headless + main sendiri | Kalau tidak enak dimainkan, perbaiki sekarang |
| 13.00–16.00 | Aset/ art pass | Palet dikunci; AI hanya untuk konsep & props |
| 16.00–17.00 | Catat devlog (1 paragraf + 1 GIF) | Bahan marketing gratis |
| Jumat | Review mingguan: apa yang dipotong | Wajib memotong 1 hal tiap minggu |

**Prompt discipline:** satu file, satu tujuan, sertakan tipe data & acceptance test. Jangan minta "buatkan game life-sim". Minta "buat `Clock.gd` yang memajukan menit, memancarkan signal `hour_changed(h)`, dengan tes headless".

---

## 11. Roadmap 9 bulan (solo)

| Bulan | Milestone | Gate (lulus/ tidak) |
|---|---|---|
| 1 | Prototipe isometrik: gerak, kamera, 1 ruangan, 1 NPC, siang-malam | 60 fps, rasa jalan enak |
| 2 | Loop 1 hari: waktu, tanam, panen, jual, uang, simpan | Bisa main 3 hari berturut |
| 3 | Renovasi 2 tingkat + rumah bisa dimasuki | Rumah "berubah" terasa |
| 4 | Vertical slice + **Steam page** + devlog publik | 10 penguji: 6 mau lanjut |
| 5 | Konten: 9 tanaman, 6 NPC, pasar, cuaca | 1 musim penuh bisa diselesaikan |
| 6 | Cerita 12 beat + gotong royong + Ramadan | Emosi: pemain peduli pada NPC |
| 7 | Art pass total, audio, UI mobile, Android build | APK stabil di 3 HP |
| 8 | **Demo publik** + Next Fest + trailer | Wishlist ≥ 3.000 |
| 9 | Polish, bug, lokal Inggris, rilis 1.0 | Wishlist ≥ 7.000 |

Rilis 1.0 realistis: **bulan 9–10**. Kalau bulan 4 gate gagal → pivot ke Konsep 3 (RTS-lite) atau perkecil jadi game 3 jam.

---

## 12. Biaya & Monetisasi

| Item | Estimasi |
|---|---|
| Aset outsourcing (kalau tidak dikerjakan sendiri) | Rp 15–40 jt |
| Musik (6 track) | Rp 3–8 jt |
| Steam Direct | US$100 |
| Android dev account | US$25 sekali |
| Total modal minimal (semua dikerjakan sendiri + AI) | **< Rp 2 jt** |

**Harga:** Steam US$9,99 (regional Rp 89.000) · Android "unlock penuh" Rp 49.000 · DLC kosmetik/perabot US$3,99 · soundtrack US$4,99. Tanpa iklan, tanpa gacha, tanpa energy.

**Proyeksi konservatif** (bukan janji): 7.000 wishlist → 700–1.400 kopi minggu pertama → 5.000–15.000 kopi tahun pertama. Di harga US$10 dengan potongan 30% + refund + pajak, itu ± US$25k–75k bersih — cukup untuk membiayai game berikutnya.

---

## 13. Marketing (Indonesia-first, global-second)

1. **Devlog mingguan** (TikTok/ IG Reels/ YouTube Shorts): 30 detik "sebelum → sesudah" rumah. Format ini yang paling mudah viral.
2. **Steam page di bulan 4**, bukan bulan 9. Wishlist butuh waktu.
3. **Demo di itch.io** lebih awal; minta feedback tertulis, bukan pujian.
4. **Next Fest** = satu-satunya momen besar gratis. Siapkan demo 20 menit yang berakhir dengan cliffhanger.
5. **Streamer kecil Indonesia** (10–50k viewer) lebih efektif daripada satu streamer besar.
6. **English store page** sejak awal; pasar utama Steam tetap US/EU.

---

## 14. Risiko & kriteria berhenti

| Risiko | Tanda awal | Tindakan |
|---|---|---|
| Scope creep | Bulan 2 sudah menambah sistem ke-8 | Aturan: fitur baru hanya masuk jika menggantikan fitur lama |
| Rasa jalan tidak enak | Testir: "kayak jalan di lumpur" | Perbaiki di bulan 1, jangan ditunda |
| Aset tidak konsisten | 3 gaya berbeda di 1 layar | Kunci palet + 1 art bible 1 halaman |
| Tidak ada yang peduli | Wishlist < 500 di bulan 5 | Perkecil skop; rilis versi 3 jam |
| Godot 4.8 menggoda | Upgrade di tengah proyek | Pin 4.7.2 sampai rilis 1.0 |

**Kill criteria:** jika di bulan 6 vertical slice tidak membuat 6 dari 10 orang berkata "mau lanjut", hentikan atau perkecil — jangan menambah 6 bulan lagi.

---

## 15. Nama & positioning

**Status: FINAL — *Lereng: Hillside Life*.** Studio: **Fathforce Studio**. Repo: `fathforce/lereng`.

### 15.1 Kriteria penilaian
1. Bisa diucapkan orang Inggris tanpa ragu.
2. Memberi sinyal genre/ suasana **tanpa perlu dijelaskan**.
3. Kosong di Steam (bukan tabrakan nama).
4. Domain & handle sosial tersedia.
5. Bisa jadi seri.
6. Tidak mencampur IP dengan 8HM.

### 15.2 Hasil uji kandidat (7 Des 2026)

| Nama | Arti | Dipahami orang asing | Steam | Domain | Verdict |
|---|---|---|---|---|---|
| **Rice & Rain** | beras & hujan = 2 musim | ✅ langsung | bebas (0 hasil) | `riceandrain.com` bebas | **kandidat utama** |
| **Lereng** | lereng/ kemiringan | ❌ nol makna | bebas | `lereng.game`, `.app`, `.dev` bebas | kandidat kedua |
| Tepi Lereng | tepi lereng | ❌ | bebas | `tepilereng.com` bebas | cadangan |
| Monsoon Valley | lembah monsun | ✅ | bebas | `.com` terpakai (2013) | cadangan |
| Sawah | sawah | ❌ | ❌ sudah ada game "SAWAH" | `sawah.game` bebas | ditolak |
| Hillside Seasons | — | ✅ | "Hillside" sudah ada | — | ditolak |
| Manglayang | nama gunung | ❌ | bebas | — | ditolak |

### 15.3 Keputusan
**Judul: *Lereng: Hillside Life*. Studio: *Fathforce Studio*.**

Alasan: judul harus dipahami dalam 2 detik oleh pembeli Steam; studio tidak. "Rice & Rain" menyebut dua hal yang langsung menjelaskan loop (tanam + hujan), mudah diingat, kosong di Steam, dan domainnya bebas. "Lereng" tetap hidup sebagai nama studio, domain `lereng.game`, dan nama wilayah di dalam game — jadi identitas lokal tidak hilang.

Alternatif yang sah: **tetap *Lereng*** dan terima biaya pemasaran tambahan (setiap trailer harus menjelaskan "a cozy farm life on an Indonesian hillside"). Bukan kesalahan fatal, tapi friksi.

Catatan: **"Hillside Seasons" dibatalkan** — (a) "Hillside" sudah dipakai game lain di Steam; (b) "Seasons" menempel ke **STORY OF SEASONS**, merek dagang terdaftar Marvelous Inc.; (c) dua nama memecah ekuitas merek.

### 15.4 Catatan "Manglayang"
**Jangan dipakai di judul/ store.** Tiga alasan:
1. **Nol nilai pencarian.** Tidak ada yang mencari "Manglayang" di Steam; kata itu tidak membantu ditemukan, malah menyulitkan pengucapan di pasar Inggris.
2. **Memisahkan IP.** 8HM adalah rumah & cita-cita keluarga — biarkan tetap pribadi. Game komersial yang memakai nama yang sama akan mencampur keduanya; kalau game gagal, namanya ikut terbawa.
3. **Sudah dipakai banyak merek lokal** (sepatu Rubtrack "Manglayang Series", kopi Supresso, produk obat tradisional) → tidak distintif dan berpotensi benturan merek.

Cara memakai sebagai penghormatan: **di dalam game saja** — nama gunung/ wilayah, satu buku legenda di rumah, satu baris kredit ("inspired by the hillsides of Bandung"). Kalau ingin sepenuhnya lepas, gunakan nama fiktif (mis. *Gunung Mayang*).

Hasil pengecekan ketersediaan domain & handle: lihat §17.

---

## 16. 14 hari pertama (mulai besok)

1. Install **Godot 4.7.2** + buat repo `~/Product/<nama-final>` (git, README 1 paragraf).
2. Buat scene isometrik: `TileMapLayer` 20×20, kamera ortografis, 1 karakter jalan 4 arah.
3. Tambah `Light2D` + `CanvasModulate` siang→malam (1 tombol T untuk menggeser waktu).
4. Tambah 1 NPC dengan `NavigationAgent2D` berjalan acak.
5. Tambah interaksi: tekan E di dekat petak → tanam → 5 detik → panen.
6. Rekam 15 detik. Kirim ke 3 orang. Tanya satu hal: **"kelihatan seperti game yang mau kamu mainkan?"**

Kalau jawabannya "ya" — lanjut bulan 1. Kalau "belum" — perbaiki visual/ rasa jalan sebelum menulis satu baris sistem lain.

---

## 17. Validasi aset (dicek 7 Des 2026)

| Aset | Status | Catatan |
|---|---|---|
| `lereng.game` | ✅ bebas | whois: DOMAIN NOT FOUND |
| `lereng.app` | ✅ bebas | RDAP 404 |
| `lereng.dev` | ✅ bebas | RDAP 404 |
| `lereng.co.id` | ✅ bebas | alternatif lokal |
| `tepilereng.com` | ✅ bebas | cadangan dua kata |
| `riceandrain.com` | ✅ bebas | whois: No match |
| `sawah.game` | ✅ bebas | nama game tetap ditolak (Steam sudah ada) |
| `lereng.id` | ❌ terpakai | sejak 2023, expiry 2027 |
| `lereng.com` | ❌ terpakai | sejak 2011, diparkir |
| `monsoonvalley.com` | ❌ terpakai | sejak 2013 |
| `lereng.studio` / `.games` | ⚠️ tidak pasti | registry tidak menjawab; cek di registrar |
| Steam "Lereng" | ✅ 0 hasil | nama belum dipakai |
| Steam "Rice & Rain" | ✅ 0 hasil | nama belum dipakai |
| GitHub `@lereng` | ❌ terpakai | akun dorman, 0 repo, dibuat Feb 2023 |
| GitHub `lereng-game`, `lerengstudio`, `lerengdev` | ✅ bebas | |
| itch.io `lereng` | ❌ terpakai | profil ada, tanpa game |
| itch.io `lereng-game`, `lerenggame` | ✅ bebas | |
| YouTube `@lereng` | ✅ bebas | |
| Instagram `@lereng` | ✅ bebas | "Profile tidak tersedia" |
| TikTok `@lereng` | ❌ terpakai | pakai `@lerenggame` (bebas) |
| X `@lereng` | ⚠️ tidak bisa dicek | diblokir tanpa login |

**Naming kit final:** `lereng.game` (utama) + `lereng.app` (redirect) · GitHub `fathforce/lereng` · itch `lerenggame` · IG + YouTube `@lereng` · TikTok `@lerenggame` · Steam page bulan ke-4 (US$100, sekaligus mengunci nama).

Status domain bisa berubah dalam hitungan jam. Amankan sebelum mengumumkan.

---

## 18. Realitas pasar & profitabilitas

**Verdict: tidak profitable secara default.** Untung datang dari pemasaran + eksekusi, bukan dari genre.

Angka dasar (Steam):

| Fakta | Angka |
|---|---|
| Rilis 2025 terjual <100 kopi | **47,5%** |
| Rilis 2025 >100.000 kopi | **1,8%** |
| Median game berbayar (rilis Jan 2026) | ~**US$1.000** kotor dalam 8 bulan |
| 10% teratas | >US$49.000 |
| Menembus US$100.000 | 7–9% |

Genre cozy farm sudah padat: Stardew Valley, Coral Island, Sun Haven, Fields of Mistria, My Time at Sandrock, Roots of Pacha, Fae Farm, Dinkum. Diferensiasi "desa lereng Indonesia" nyata tetapi modest — pengalinya tetap pemasaran.

**Opportunity cost:** 9 bulan × 4 jam ≈ 1.080 jam ≈ Rp 72–135 jt waktu. Pada ~US$6 bersih/kopi, titik impas ≈ **1.500 kopi**.

| Skenario | Kopi | Bersih (setelah potongan) |
|---|---|---|
| Gagal | <500 | <Rp 3 jt |
| Basis | 3.000–8.000 | Rp 17–46 jt |
| Bagus | 15.000–30.000 | Rp 86–172 jt |
| Outlier | 100.000+ | >Rp 500 jt (langka) |

Modal uang <Rp 2 jt. **Risiko utama = waktu, bukan uang** — karena itu gate bulan ke-4 (10 penguji, 6 mau lanjut) penting: berhenti murah sebelum 1.000 jam terbuang.

Yang benar-benar menggerakkan penjualan, berurutan: wishlist sebelum rilis → demo yang enak → Next Fest → streamer kecil → review awal 2 minggu pertama. Bukan kualitas grafis.

---

## 19. Target pasar, bahasa, platform

**Pasar utama: global (US/EU) sejak hari pertama.** Indonesia bukan sumber pendapatan premium — pembelian PC rendah, pembajakan tinggi. Peran Indonesia: identitas, viralitas TikTok, dan pasar mobile.

| Platform | Peran | Model |
|---|---|---|
| PC Steam | pendapatan utama | premium US$9,99 (regional Rp 89.000) |
| Android | jangkauan + pendapatan kedua | unlock penuh Rp 49.000 |
| itch.io | demo & komunitas awal | gratis/ bayar seikhlasnya |
| Web | marketing (trailer, devlog) | — |

**Bahasa:** Inggris sebagai sumber kebenaran, Indonesia rilis hari pertama (detail §7.1). Tambahan setelah rilis: Mandarin Sederhana, Rusia, Spanyol, Portugis BR, Jerman — berdasarkan data wishlist, bukan tebakan.

**Konten budaya tidak diterjemahkan:** warung, gotong royong, angkot, bedug, musala. Beri konteks lewat kalimat.

---

## 20. Log keputusan

### Sudah final
| Keputusan | Alasan |
|---|---|
| 8HM tetap privat, tidak dikomersialkan | Rumah & cita-cita keluarga; game komersial IP terpisah |
| Engine Godot 4.7.2 | Stable; 4.8 masih RC (27 Nov 2026) |
| 2D isometrik 2.5D (bukan HD-2D 3D) | Biaya aset & performa mobile |
| Cozy life-sim, bukan MOBA/ RTS PvP | Netcode & live ops tidak mungkin solo |
| Tanpa combat di v1 | Scope; combat = 6 bulan tambahan |
| Premium + kosmetik, tanpa gacha/ energy | Etika, rating keluarga, retensi jangka panjang |
| Inggris sumber, Indonesia hari pertama | Pasar Steam global; §7.1 |
| 2 musim, bukan 4 | Iklim Indonesia; juga memangkas aset |
| Satu slot simpan + export/ import | Lindungi pemain dari kehilangan progres |

### Masih terbuka
| Keputusan | Pilihan | Batas waktu |
|---|---|---|
| ~~Judul~~ | **FINAL: *Lereng: Hillside Life*** | selesai |
| Nama desa | Cileuweung vs nama Sunda lain | sebelum vertical slice |
| Harga Android | Rp 49.000 vs F2P + iklan | sebelum build Android |

### Ditolak (jangan dibuka lagi tanpa data baru)
| Usulan | Alasan penolakan |
|---|---|
| MOBA ala Mobile Legends | Live ops, netcode, anti-cheat, 100+ hero |
| RTS PvP | Lockstep determinism + pathfinding massal |
| English-only | Pasar lokal hilang; biaya terjemahan kecil |
| Nama "Manglayang" | Merek lokal sudah banyak; mencampur IP 8HM |
| "Hillside Seasons" | Tabrakan "Hillside"; kedekatan merek STORY OF SEASONS |
| Nama "Sawah" | Sudah ada game SAWAH di Steam |
| CACoin / koin emas | Tidak cocok produk konsumen; risiko kepercayaan |
| Metaverse kota (Kota Syari, pointball) | Konten & moderasi; bukan loop inti |

