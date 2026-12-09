# Katalog Komponen Render Video (`kantor/komponen`)

Referensi gaya: `D:\KANTOR AI\referensi_komponen_video_basement.md`.  
Kanvas: `1080x1920` (9:16), `30 fps`. Zona aman teks: `y = 200 .. 1540` (hindari `200 px` atas & `380 px` bawah).  
Area panggung visual aman berada di `x = 80 .. 1000`, `y = 370 .. 1255`.

---

## 1. Skema Resmi `04_scenes.json`

```json
{
  "judul": "Judul singkat video",
  "resolusi": [1080, 1920],
  "fps": 30,
  "palet": {
    "latar_atas": "#0E1526",
    "latar_bawah": "#17233D"
  },
  "scenes": [
    {
      "id": "hook",
      "durasi_detik": 4.0,
      "transisi_masuk": "fade_hitam",
      "transisi_keluar": "potong_cepat",
      "latar": {"mode": "studio", "grid": true, "partikel": true, "warna_aksen": "aliran"},
      "header": {
        "kategori": "FAKTA",
        "warna_titik": "biru",
        "judul": "Judul singkat dengan kata kunci",
        "kata_kunci": "kata kunci"
      },
      "komponen": [
        {"jenis": "cross_section_box", "parameter": {"...": "..."}},
        {"jenis": "callout_label", "parameter": {"...": "..."}}
      ],
      "subtitle": {
        "y": 1320,
        "baris": [
          {"teks": "Baris pertama maks 6 kata", "kata_kunci": "pertama", "muncul_di_detik": 0.15, "ukuran": "besar"},
          {"teks": "Baris kedua maks 6 kata", "kata_kunci": "kedua", "muncul_di_detik": 0.75, "ukuran": "besar"}
        ]
      },
      "narasi": "Satu kalimat narasi santai untuk dibacakan VO."
    }
  ]
}
```

**Alias warna tersedia:** `biru` / `biru_bbox` (`#1D7AFC`), `aliran` / `cyan` (`#38BDF8`), `kuning` (`#FFD426`), `merah` (`#FF4D5A`), `hijau` (`#2ED573`), `ungu` (`#A78BFA`), `oranye` (`#FB923C`), `putih` (`#F8FAFC`), `redup` (`#94A3B8`), `beton`, `bata`, `tanah`, `hitam`, atau hex `#RRGGBB`.

---

## 2. Daftar Komponen

### A. Latar & Progress (`latar.py`)

#### 1. `backdrop_studio` (dipakai di `scene.latar`)
- **Kapan dipakai:** Selalu aktif sebagai latar belakang setiap scene. Gunakan `mode: "cross_section"` saat menjelaskan struktur bawah permukaan/lapisan (tanah, kulit, kerak), atau `mode: "studio"` untuk diagram umum.
- **Parameter:**
  - `mode`: `"studio" | "cross_section"` (default `"studio"`)
  - `grid`: `bool` (default `true`) — garis blueprint tipis
  - `partikel`: `bool` (default `true`) — partikel mengambang lembut
  - `warna_aksen`: alias warna / hex (default `"aliran"`)
  - `garis_permukaan_y`: `int` (default `1180`, khusus `cross_section`)
  - `warna_lapisan_atas`, `warna_lapisan_bawah`: warna tanah/lapisan bawah permukaan
- **Contoh:** `{"mode": "cross_section", "grid": true, "partikel": true, "garis_permukaan_y": 1160}`

#### 2. `progress_bar` (otomatis di bagian atas zona aman)
- **Kapan dipakai:** Otomatis dirender pada `y = 204` di seluruh scene untuk menandai progres durasi video.

---

### B. Tipografi & Sistem UI (`tipografi.py`)

#### 3. `header_status` (dipakai di `scene.header`)
- **Kapan dipakai:** Wajib di tiap scene untuk penanda konteks konsisten di kiri atas (`y = 230..330`), mengikuti gaya referensi (`• MASALAH`, `• SOLUSI`, `• SELESAI`).
- **Parameter:**
  - `kategori`: teks kapital pendek (mis. `"FAKTA"`, `"MITOS"`, `"MEKANISME"`, `"SOLUSI"`, `"SELESAI"`)
  - `warna_titik`: warna titik indikator (`"biru"`, `"merah"`, `"hijau"`, `"kuning"`)
  - `judul`: judul singkat maksimal ~6 kata
  - `kata_kunci`: kata/frasa dalam `judul` yang disorot kotak biru *bounding box* ber-4 titik sudut putih
- **Contoh:**
  ```json
  {"kategori": "MEKANISME", "warna_titik": "kuning", "judul": "Tekanan di dalam ruang tertutup", "kata_kunci": "ruang tertutup"}
  ```

#### 4. `subtitle_highlight` (dipakai di `scene.subtitle`)
- **Kapan dipakai:** Wajib di tiap scene untuk teks layar di bagian bawah zona aman (`y = 1290..1500`). Maksimal 2 baris, tiap baris maksimal 6 kata.
- **Parameter:**
  - `y`: posisi y awal baris pertama (default `1320`, otomatis dijaga agar tidak melewati `y = 1540`)
  - `baris`: array maks 2 objek `{ "teks": str, "kata_kunci": str|null, "muncul_di_detik": float, "ukuran": "besar|sedang|kecil" }`
- **Contoh:**
  ```json
  {
    "y": 1320,
    "baris": [
      {"teks": "Tekanan air naik sangat cepat", "kata_kunci": "sangat cepat", "muncul_di_detik": 0.2, "ukuran": "besar"}
    ]
  }
  ```

#### 5. `callout_label` (di `scene.komponen`)
- **Kapan dipakai:** Menunjuk bagian penting pada diagram cutaway/objek dengan kapsul putih dan garis putih berujung titik kuning.
- **Parameter:**
  - `teks`: label singkat (otomatis kapital)
  - `x`, `y`: koordinat pusat kapsul putih
  - `target`: `[target_x, target_y]` koordinat ujung titik kuning
  - `muncul_di_detik`: float (default `0.3`)
- **Contoh:** `{"jenis": "callout_label", "parameter": {"teks": "LAPISAN PELINDUNG", "x": 270, "y": 460, "target": [420, 620], "muncul_di_detik": 0.4}}`

#### 6. `term_emphasis` (di `scene.komponen`)
- **Kapan dipakai:** Menekankan istilah teknis atau angka paling penting dengan teks kuning tebal ber-outline gelap dan miring tipis.
- **Parameter:**
  - `teks`: istilah/angka singkat
  - `x`, `y`: koordinat pusat (area panggung `y = 400..1200`)
  - `sudut_miring`: float derajat (default `-4.0`)
  - `ukuran_font`: int (default `68`)
  - `warna`: default `"kuning"`
  - `muncul_di_detik`: float (default `0.2`)
- **Contoh:** `{"jenis": "term_emphasis", "parameter": {"teks": "250 KALI", "x": 540, "y": 470, "ukuran_font": 76, "muncul_di_detik": 0.35}}`

---

### C. Objek, Diagram & Indikator (`objek.py`)

#### 7. `cross_section_box`
- **Kapan dipakai:** Menggambar potongan melintang (*cutaway*) wadah, ruang, struktur berlapis, atau panel bingkai panggung.
- **Parameter:**
  - `x`, `y`, `w`, `h`: posisi & ukuran
  - `gaya`: `"panel" | "wadah" | "lapisan" | "blok"`
  - `terbuka_atas`: bool (khusus `wadah`)
  - `ketebalan_dinding`: int (default `18`)
  - `warna_dinding`, `warna_isi`: warna
  - `lapisan`: (khusus `lapisan`) array `[{"label": str, "porsi": float, "warna": str}]`
  - `judul`: teks opsional di atas kotak
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "cross_section_box", "parameter": {"x": 160, "y": 500, "w": 760, "h": 540, "gaya": "wadah", "terbuka_atas": true, "warna_dinding": "beton"}}`

#### 8. `blok_geometri`
- **Kapan dipakai:** Objek utama yang bergerak, berputar, berdenyut, menekan, atau membandingkan bentuk.
- **Parameter:**
  - `bentuk`: `"lingkaran" | "kubus_iso" | "persegi" | "kapsul" | "silinder" | "segitiga" | "cincin_potong"`
  - `x`, `y`, `ukuran`: pusat & ukuran
  - `warna`: warna objek
  - `animasi`: `"diam" | "berputar" | "berdenyut" | "naik_turun" | "menggelinding" | "menekan"`
  - `label`: teks opsional di bawah objek
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "blok_geometri", "parameter": {"bentuk": "kubus_iso", "x": 540, "y": 780, "ukuran": 180, "warna": "aliran", "animasi": "berputar"}}`

#### 9. `bar_perbandingan`
- **Kapan dipakai:** Membandingkan 2–4 angka, durasi, tekanan, atau proporsi secara visual dengan batang animasi.
- **Parameter:**
  - `x`, `y`, `w`, `h`: posisi & ukuran area grafik
  - `items`: array `[{"label": str, "nilai": float, "teks_nilai": str, "warna": str}]`
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "bar_perbandingan", "parameter": {"x": 140, "y": 480, "w": 800, "h": 560, "items": [{"label": "Normal", "nilai": 1, "teks_nilai": "1x", "warna": "redup"}, {"label": "Ekstrem", "nilai": 4, "teks_nilai": "4x", "warna": "kuning"}]}}`

#### 10. `force_arrow`
- **Kapan dipakai:** Menunjukkan gaya dorong, tekanan, penahan, atau arah aliran pada diagram.
- **Parameter:**
  - `dari`: `[x1, y1]`, `ke`: `[x2, y2]`
  - `jenis`: `"dorong_kuning" | "tahan_hijau" | "aliran_biru" | "bahaya_merah"`
  - `label`: teks opsional di tengah panah
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "force_arrow", "parameter": {"dari": [240, 760], "ke": [440, 760], "jenis": "dorong_kuning", "label": "TEKANAN"}}`

#### 11. `lapisan_air`
- **Kapan dipakai:** Memvisualkan cairan, genangan, asam, atau fluida yang levelnya naik/turun dalam wadah *cutaway*.
- **Parameter:**
  - `x`, `y`, `w`, `h`: area wadah cairan
  - `level_awal`, `level_akhir`: rasio tinggi cairan `0.05..0.95`
  - `warna`: default `"aliran"`
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "lapisan_air", "parameter": {"x": 190, "y": 530, "w": 700, "h": 480, "level_awal": 0.2, "level_akhir": 0.75, "warna": "aliran"}}`

#### 12. `partikel_aliran`
- **Kapan dipakai:** Hujan, gelembung, pergerakan molekul, atau aliran sinyal/cairan dalam area tertentu.
- **Parameter:**
  - `area`: `[x1, y1, x2, y2]`
  - `arah`: `"turun" | "naik" | "kanan" | "kiri" | "melingkar"`
  - `jumlah`: int, `kecepatan`: float (px/detik)
  - `bentuk`: `"titik" | "tetes"`, `warna`: warna
  - `muncul_di_detik`: float
- **Contoh:** `{"jenis": "partikel_aliran", "parameter": {"area": [200, 460, 880, 960], "arah": "turun", "jumlah": 20, "kecepatan": 190, "bentuk": "tetes"}}`

#### 13. `retakan_overlay`
- **Kapan dipakai:** Menunjukkan kerusakan, retak, atau batas kegagalan suatu struktur/mitos.
- **Parameter:** `x`, `y`, `skala` (default `1.0`), `warna` (default `"merah"`), `muncul_di_detik`
- **Contoh:** `{"jenis": "retakan_overlay", "parameter": {"x": 540, "y": 760, "skala": 1.1, "muncul_di_detik": 0.5}}`

#### 14. `time_indicator`
- **Kapan dipakai:** Ikon `>>` (*fast-forward*) saat proses berlangsung cepat atau `<<` (*rewind*) saat mengulang skenario gagal/mitos.
- **Parameter:** `jenis`: `"ff" | "rw"`, `x` (default `920`), `y` (default `420`)
- **Contoh:** `{"jenis": "time_indicator", "parameter": {"jenis": "ff", "x": 910, "y": 420}}`

---

### D. Transisi (`transisi.py`)
Nilai valid untuk `transisi_masuk` dan `transisi_keluar` di tiap objek scene:
- `"potong_cepat"` — *hard cut* langsung untuk ritme cepat.
- `"fade_hitam"` — pudar singkat (~0,18 detik).
- `"geser_kiri"` — geser masuk dari kanan.
- `"zoom_halus"` — perbesaran halus saat masuk scene.
