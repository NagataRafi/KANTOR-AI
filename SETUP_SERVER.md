# Catatan Setup Server Kantor Konten AI

Dokumen ini mencatat konfigurasi lingkungan server Linux (Ubuntu 26.04.1 LTS di WSL2) sebagai tempat kerja tetap **Kantor Konten AI**.

## 1. Spesifikasi & Versi Tool

- **OS:** Ubuntu 26.04.1 LTS (`Linux 6.18.58.1-microsoft-standard-WSL2 x86_64`)
- **Lokasi Repo:** `/home/tarica/KANTOR-AI` (sisa disk `/home/tarica`: ~939 GB dari 1007 GB)
- **Git:** `2.53.0` (`/usr/bin/git`)
- **GitHub CLI (`gh`):** Terpasang (`/usr/bin/gh`), sudah login sebagai `NagataRafi`
- **Python:** `3.14.4` (`/usr/bin/python3`)
- **Virtual Environment:** `/home/tarica/KANTOR-AI/.venv`
  - **Pillow:** `13.0.0` (satu-satunya dependensi eksternal Python yang dipakai `kantor/komponen`)
- **FFmpeg & FFprobe:** `N-129650-g2b5f17425f-20261208` (dipasang sebagai biner statis di `/home/tarica/.local/bin/ffmpeg` dan `/home/tarica/.local/bin/ffprobe`)
- **Antigravity CLI (`agy`):** `1.5.27` (`/home/tarica/.local/bin/agy`)
- **Font Linux (`fc-list`):** `DejaVuSans-Bold.ttf`, `DejaVuSans.ttf`, `UbuntuSans[wdth,wght].ttf`, `Ubuntu[wdth,wght].ttf`

## 2. Perintah Menjalankan

### A. Uji Render / Preview Video
Gunakan Python dari `.venv`:
```bash
cd /home/tarica/KANTOR-AI
.venv/bin/python kantor/edukasi/2026-12-09/render.py --preview
.venv/bin/python kantor/edukasi/2026-12-09/render.py --render
```

### B. Jalankan Alur Konten Harian (Headless)
Skrip `jalankan_harian.sh` menjalankan Manajer lalu semua agen berurutan (`Riset Fakta` -> `Hook` -> `Naskah & Scene` -> `Render` -> `QA` -> `Packager` -> `Manajer Laporan Akhir`) menggunakan `agy -p --dangerously-skip-permissions`:
```bash
cd /home/tarica/KANTOR-AI
./jalankan_harian.sh              # otomatis memakai tanggal hari ini (YYYY-MM-DD)
./jalankan_harian.sh 2026-12-10   # opsional: tentukan tanggal manual
```
Catatan: Jadwal otomatis (`cron`/`systemd`) belum diaktifkan sesuai instruksi.

## 3. Masalah yang Ditemui & Solusi

1. **Path Font Windows di `kantor/komponen/tema.py`:**
   - Sebelumnya `find_font_path()` hanya mencari font di `C:\Windows\Fonts\...`.
   - **Solusi:** Ditambahkan kandidat path font Linux (`/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf`, `DejaVuSans.ttf`, `UbuntuSans`, `Ubuntu`) sebelum fallback Windows agar berjalan lintas platform.
2. **`ffmpeg` & `python3-pip` belum terpasang, serta `sudo` meminta password:**
   - Karena `sudo apt-get` membutuhkan password interaktif, biner statis `ffmpeg` dan `ffprobe` dipasang langsung ke `/home/tarica/.local/bin/` (sudah di `PATH`), sedangkan `pip` di-bootstrap via `python3 -m ensurepip` di dalam `.venv` lalu menginstal `Pillow==13.0.0`.
3. **Rujukan path lama `D:\KANTOR AI\kantor` di file prompt agen (`kantor/agen/*.md`):**
   - Prompt agen masih menyebut path Windows `D:\KANTOR AI\kantor\...`.
   - **Solusi:** Skrip `jalankan_harian.sh` menyuntikkan konteks path Linux (`/home/tarica/KANTOR-AI/kantor` dan `.venv/bin/python`) saat memanggil tiap agen.
4. **File rahasia & konfigurasi yang belum ada / masih draf:**
   - Tidak ada file `.env`, token, atau kredensial rahasia di repo (memang dikecualikan di `.gitignore`). Jika nanti ingin menambah auto-upload atau API TTS/riset, file rahasia perlu dikirim lewat SSH.
   - `kantor/_shared/aturan_brand.md` masih berisi nilai draf `[ISI]` (`FaktaLapis`, `@faktalapis`).
