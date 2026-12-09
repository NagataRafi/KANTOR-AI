#!/usr/bin/env bash
set -euo pipefail

# Skrip headless untuk menjalankan alur produksi konten harian Kantor Konten AI.
# Pemakaian: ./jalankan_harian.sh [YYYY-MM-DD]
# Tidak dijadwalkan otomatis; jalankan manual atau via cron nanti.

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TANGGAL="${1:-$(date +%Y-%m-%d)}"
HARIAN_DIR="$REPO_DIR/kantor/edukasi/$TANGGAL"
AGEN_DIR="$REPO_DIR/kantor/agen"
LOG_FILE="$HARIAN_DIR/jalankan_harian.log"

export PATH="$HOME/.local/bin:$REPO_DIR/.venv/bin:$PATH"

if ! command -v agy >/dev/null 2>&1; then
  echo "ERROR: Antigravity CLI (agy) tidak ditemukan di PATH." >&2
  exit 1
fi

mkdir -p "$REPO_DIR/kantor/_shared" "$HARIAN_DIR"
cd "$REPO_DIR"

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

jalankan_agen() {
  local nama="$1"
  local file_prompt="$2"
  local instruksi_tambahan="$3"

  log "=== Mulai $nama ($file_prompt) ==="
  local prompt
  prompt="$(cat <<EOF
Konteks lingkungan server Linux:
- Root repositori: $REPO_DIR
- Folder kantor: $REPO_DIR/kantor (ganti seluruh rujukan path lama D:\\KANTOR AI\\kantor menjadi $REPO_DIR/kantor)
- Folder harian hari ini: $HARIAN_DIR
- Tanggal hari ini: $TANGGAL
- Python venv: $REPO_DIR/.venv/bin/python

Instruksi peran dari $file_prompt:
$(cat "$file_prompt")

Tugas saat ini:
$instruksi_tambahan
EOF
)"

  agy -p "$prompt" \
    --dangerously-skip-permissions \
    --output-format text \
    2>&1 | tee -a "$LOG_FILE"

  log "=== Selesai $nama ==="
}

log "Memulai produksi konten harian untuk tanggal $TANGGAL"

# 1. Manajer (persiapan folder & cek awal)
jalankan_agen "Manajer (Persiapan)" "$AGEN_DIR/01_manajer.md" \
  "Lakukan persiapan folder harian $HARIAN_DIR dan pastikan file _shared tersedia. Jangan menulis konten agen lain; cukup pastikan kesiapan awal dan catat jika ada prasyarat yang kurang."

# 2. Riset Fakta
jalankan_agen "Agen 2: Riset Fakta" "$AGEN_DIR/02_riset_fakta.md" \
  "Kerjakan riset fakta untuk tanggal $TANGGAL dan tulis hasilnya ke $HARIAN_DIR/01_riset.md."

# 3. Hook
jalankan_agen "Agen 3: Hook" "$AGEN_DIR/03_hook.md" \
  "Buat pilihan hook berdasarkan $HARIAN_DIR/01_riset.md dan tulis hasilnya ke $HARIAN_DIR/02_hooks.md."

# 4. Naskah & Scene
jalankan_agen "Agen 4: Naskah & Scene" "$AGEN_DIR/04_naskah_dan_scene.md" \
  "Susun naskah dan spesifikasi scene untuk tanggal $TANGGAL, lalu tulis ke $HARIAN_DIR/03_naskah.md dan $HARIAN_DIR/04_scenes.json."

# 5. Render
jalankan_agen "Agen 5: Render" "$AGEN_DIR/05_render.md" \
  "Buat $HARIAN_DIR/render.py (memakai $REPO_DIR/.venv/bin/python), cek --preview, lalu render penuh ke $HARIAN_DIR/05_video.mp4 dan tulis $HARIAN_DIR/05_render_log.md."

# 6. QA
jalankan_agen "Agen 6: QA" "$AGEN_DIR/06_qa.md" \
  "Periksa kualitas seluruh hasil untuk tanggal $TANGGAL dan tulis keputusan ke $HARIAN_DIR/06_qa.md."

# 7. Packager
jalankan_agen "Agen 7: Packager" "$AGEN_DIR/07_packager.md" \
  "Jika $HARIAN_DIR/06_qa.md berstatus KEPUTUSAN: LOLOS, susun paket upload ke $HARIAN_DIR/07_paket_upload.md."

# 8. Manajer (rekap akhir)
jalankan_agen "Manajer (Laporan Akhir)" "$AGEN_DIR/01_manajer.md" \
  "Periksa seluruh output di $HARIAN_DIR (01_riset.md s.d. 07_paket_upload.md). Jika 06_qa.md LOLOS dan 07_paket_upload.md SELESAI, perbarui $REPO_DIR/kantor/_shared/riwayat_topik.md dan tulis laporan akhir ke $HARIAN_DIR/00_laporan.md."

log "Alur jalankan_harian.sh selesai untuk $TANGGAL."
