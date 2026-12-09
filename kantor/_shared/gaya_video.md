# Gaya Video Referensi (Sumber Kebenaran Visual & Ritme)

Disarikan dari `D:\KANTOR AI\referensi_komponen_video_basement.md` sebagai acuan utama produksi video edukasi pendek 20–30 detik.

## 1. Spesifikasi & Format
- **Format:** Vertikal 9:16 (`1080x1920`), `30 fps`, codec `H.264 (yuv420p)`.
- **Durasi target:** 20–30 detik untuk konten harian (hook 3–4 detik, 3 poin isi masing-masing 4–6 detik, penutup 3 detik).
- **Zona aman wajib:** Tidak menaruh teks penting di `200 px` teratas (`y < 200`) maupun `380 px` terbawah (`y > 1540`).

## 2. Gaya Visual & Penceritaan
- **Gaya *Stylized Cross-Section / Cutaway*:** Visual 2D/2.5D *orthographic front-view* yang membelah objek/struktur secara bersih sehingga proses di dalamnya terlihat jelas (misalnya lapisan struktur, potongan melintang, ruang tertutup, atau diagram gaya fisika).
- **Pola Penceritaan Berantai:** **Hook (Mitos/Pertanyaan)** $\rightarrow$ **Masalah / Mekanisme Internal** $\rightarrow$ **Solusi / Fakta Inti** $\rightarrow$ **Kesimpulan & CTA**.
- **Ritme (*Tight Pacing*):** Ada perubahan visual, pergerakan komponen, atau penekanan grafis setiap 2–4 detik. Tidak ada layar diam lama. Semua gerak memakai *cubic easing* halus.
- **Tanpa aset pihak ketiga:** Semua bentuk, diagram, ikon, dan animasi digambar sendiri dengan kode Python (Pillow) + font sistem terpasang (`Segoe UI Bold` / `Segoe UI`). Dilarang memakai karakter/maskot/logo/gambar/musik berhak cipta milik pihak lain.

## 3. Tipografi & Palet Warna
- **Font:** Sans-serif tebal (`segoeuib.ttf` untuk judul/subtitle/penekanan, `segoeui.ttf` untuk label sekunder).
- **Warna:**
  - Latar studio gelap kebiruan: gradien `#0E1526` $\rightarrow$ `#17233D`
  - Biru *Bounding Box* sorotan kata kunci: `#1D7AFC` (garis tipis + 4 kotak sudut putih `#FFFFFF`)
  - Kuning Penekanan Istilah & Gaya Dorong: `#FFD426`
  - Merah Masalah / Mitos / Bahaya: `#FF4D5A`
  - Hijau Solusi / Penahan / Selesai: `#2ED573`
  - Biru Aliran / Fluida / Udara: `#38BDF8`
  - Teks utama & kapsul callout: `#F8FAFC` / `#FFFFFF`

## 4. Daftar Komponen Visual Resmi (di `kantor\komponen\`)
Semua deskripsi visual di `04_scenes.json` **wajib** memakai nama komponen berikut (lihat detail parameter di `kantor\komponen\KATALOG.md`):
1. **`backdrop_studio`** — Latar belakang gradien studio/blueprint dengan grid tipis opsional, partikel melayang, dan opsi pembagian *cross-section* tanah/permukaan.
2. **`header_status`** — Header konsisten di kiri atas (`y >= 224`): titik status berwarna + label kategori kapital (`FAKTA`, `MASALAH`, `SOLUSI`, `MEKANISME`, `SELESAI`) di atas judul pendek dengan sorotan **kotak biru *bounding box* ber-4 titik sudut putih** pada `kata_kunci`.
3. **`subtitle_highlight`** — Subtitle tebal putih di bagian bawah zona aman (`y ~ 1295–1500`) dengan *drop shadow* halus dan sorotan kotak biru *bounding box* otomatis pada `kata_kunci` (maks 2 baris, maks 6 kata/baris).
4. **`progress_bar`** — Garis progress tipis di atas zona aman (`y = 204`) sebagai penanda durasi video.
5. **`cross_section_box`** — Wadah/struktur potongan melintang (*orthographic cutaway*) berlapis (dinding, ruang dalam, lapisan material/anatomi/struktur).
6. **`blok_geometri`** — Bentuk geometris bersih (`lingkaran`, `kubus_iso`, `persegi`, `kapsul`, `silinder`, `segitiga`, `cincin_potong`) dengan animasi (`diam`, `berputar`, `berdenyut`, `naik_turun`, `menggelinding`, `menekan`, `pecah`).
7. **`bar_perbandingan`** — Diagram perbandingan proporsi atau nilai dua/tiga kolom dengan animasi tumbuh (*ease-out*) dan angka/label jelas.
8. **`callout_label`** — Kapsul putih bertepi bulat (`#FFFFFF`) berisi label kapital gelap (`#0F172A`), dihubungkan garis putih tipis berujung titik kuning (`#FFD426`) ke objek target.
9. **`term_emphasis`** — Teks istilah kuning tebal (`#FFD426`) ber-outline gelap (`#080C16`), sedikit miring, muncul dengan efek *pop* berskala.
10. **`force_arrow`** — Panah gaya fisika/aliran bergaya diagram (kuning = tekanan/dorongan, hijau = penahan/stabil, biru = aliran air/udara, merah = bahaya/miskonsepsi).
11. **`lapisan_air`** — Lapisan cairan/gelombang beranimasi dengan permukaan sinusoidal halus dan level yang bisa naik/turun.
12. **`partikel_aliran`** — Partikel titik/tetesan bergerak searah (`turun`, `naik`, `kanan`, `kiri`, `melingkar`) untuk hujan, gelembung, rembesan, atau aliran energi.
13. **`retakan_overlay`** — Animasi garis retak bertahap di atas blok/dinding untuk menggambarkan kegagalan atau tekanan berlebih.
14. **`time_indicator`** — Ikon `>>` (*fast-forward*) atau `<<` (*rewind*) berkedip halus untuk menandai percepatan proses atau pengulangan skenario gagal.
15. **Transisi antar scene:** `potong_cepat`, `fade_hitam`, `geser_kiri`, `zoom_halus`.
