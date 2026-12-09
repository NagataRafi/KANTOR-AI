# Setup ElevenLabs CLI (`kantor/suara`)

Dokumen ini merangkum konfigurasi dan perintah terverifikasi untuk **ElevenLabs CLI** di server Linux Kantor Konten AI.

## 1. Versi & Autentikasi
- **CLI:** `@elevenlabs/cli` versi `1.17.0` (`elevenlabs --version`)
- **Skill Pendamping:** `elevenlabs/skills` (14 skill terpasang di `.agents/skills/`)
- **Autentikasi:** Kredensial `ELEVENLABS_API_KEY` disimpan di `.env` (izin `600`, diabaikan di `.gitignore`) dan sudah ditautkan ke keyring CLI (`elevenlabs auth login --with-token`).

## 2. Perintah Terverifikasi

### (a) Daftar Suara
```bash
elevenlabs voices search --page-size 100 --format json
```
Untuk filter suara bahasa Indonesia:
```bash
elevenlabs voices search --language id --format json
```

### (b) Membuat Audio dari Teks (`text-to-speech convert`)
```bash
elevenlabs text-to-speech convert \
  --voice-id <VOICE_ID> \
  --model-id eleven_v4 \
  --output-format mp3_44100_128 \
  --text "<TEKS_NARASI>" \
  --output <PATH_OUTPUT.mp3>
```
- **Pilihan Format Keluaran (`--output-format`):** default `mp3_44100_128` (tersedia juga `mp3_22050_32`, `mp3_24000_48`, `mp3_44100_64`, `mp3_44100_96`, `opus_48000_128`, `pcm_16000`–`pcm_48000`, `wav_16000`–`wav_48000`; `mp3_44100_192` butuh paket Creator+, `pcm_44100`/`wav_44100` butuh paket Pro+).
- **Pilihan Model (`--model-id`) yang mendukung bahasa Indonesia (`id`):**
  - `eleven_v4` (kualitas tertinggi, mendukung `stability` & `similarity_boost`)
  - `eleven_v4_turbo` (latensi rendah)
  - `eleven_multilingual_v2` (stabil untuk narasi panjang)
  - `eleven_flash_v2_5` (paling hemat kredit & latensi terendah)
  - `eleven_v3` (ekspresif)
- **Pengaturan Suara Opsional:** `--voice-settings.stability <0..1>`, `--voice-settings.similarity-boost <0..1>`, `--voice-settings.speed <NUMBER>` (tidak didukung di `eleven_v4`), `--language-code id` (tidak didukung di `eleven_multilingual_v2`).

### (c) Cek Sisa Kredit & Paket Akun
```bash
elevenlabs user subscription get --format json
```
- Hasil cek awal: `tier: free`, `character_count: 0`, `character_limit: 10000` (sisa `10.000` karakter).

## 3. Langkah Berikutnya
Pemilik channel memilih suara dan mengisi `kantor/suara/suara_config.md`. Agen Suara hanya membaca `suara_config.md` dan tidak memilih suara sendiri.
