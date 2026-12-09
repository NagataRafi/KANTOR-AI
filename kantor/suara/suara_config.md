# Konfigurasi Suara Multi-Mesin

- **mesin:** `piper` *(pilihan: `piper`, `gemini`, `elevenlabs`)*
- **mesin_cadangan:** `piper` *(default: `piper`; dipakai otomatis jika mesin utama gagal karena error akun, kuota, atau jaringan)*

## Pengaturan per Mesin

### 1. Piper (Offline, Tanpa Kuota)
- **Model:** `kantor/suara/models/id_ID-news_tts-medium.onnx`
- **Format Keluaran:** `wav` (22050 Hz)
- **Paket / Lisensi:** Open-source offline (MIT untuk Piper; cek `kantor/suara/models/MODEL_CARD` untuk lisensi dataset model)

### 2. Gemini TTS (Google AI Studio, Ada Kuota Harian)
- **Model:** `gemini-2.5-flash-preview-tts` *(alternatif resmi `v1beta`: `gemini-3.8-flash-tts`, `gemini-3.8-flash-lite-tts`)*
- **Nama Suara (`prebuiltVoiceConfig`):** `Kore` *(30 suara prebuilt tersedia, misalnya `Kore`, `Puck`, `Fenrir`, `Aoede`, `Zephyr`)*
- **Gaya Prompt:** `Bacakan dengan suara bahasa Indonesia yang santai, jelas, dan enerjik:`
- **Kredensial:** `GEMINI_API_KEY` di `.env` (jangan pernah ditulis di sini)
- **Catatan Kuota:** Free Tier memiliki batas ketat RPM/RPD (~10–20 RPD); wajib minta persetujuan karakter sebelum membuat audio.

### 3. ElevenLabs (Ada Kuota Karakter)
- **Nama Suara:** Liam - Energetic, Social Media Creator
- **Voice ID:** `TX3LPaxmHKxFdv7VOQHJ`
- **Model:** `eleven_v4`
- **Format Keluaran:** `mp3_44100_128`
- **Pengaturan Suara:** `stability: 0.5`, `similarity_boost: 0.75`
- **Paket ElevenLabs:** `free` (`10.000` karakter/bulan)
- **Catatan Lisensi & Atribusi:** Paket `free` ElevenLabs umumnya mewajibkan atribusi (*"Audio by ElevenLabs"*) dan membatasi penggunaan komersial penuh.
