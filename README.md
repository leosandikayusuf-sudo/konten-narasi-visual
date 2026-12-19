# Konten Narasi Visual

Buat video animasi 2D vertikal (9:16) dari naskah. Tema bebas: horor interaktif, edukasi, fakta, cerita, tips.
Voice over direkam sendiri, lalu waktu tiap shot dan subtitle disesuaikan otomatis dengan suaramu.

![contoh](examples/wartel/preview.jpg)

## Fitur
- Alur kerja lengkap: naskah, voice over, timing otomatis, visual, render 60 fps, audio.
- Kamera bergerak halus, transisi sapuan, motion blur.
- Subtitle, HUD, judul, dan voting 1 atau 2 di akhir.
- Efek suara sintetis (dering, derit, detak jantung, dll.), tanpa perlu file audio lisensi.
- Contoh lengkap di `examples/wartel/`.

## Pasang
Butuh Python 3.9+, ffmpeg, dan font Anton + DM Sans (gratis di Google Fonts).

```bash
git clone https://github.com/leosandikayusuf-sudo/konten-narasi-visual.git
cd konten-narasi-visual
pip install -r requirements.txt
playwright install chromium
```

## Coba contoh
```bash
cd examples/wartel
python ../../scripts/render.py --spec spec.json --world world.svg --screen screen.svg --out hasil.mp4 --fps 30
```

## Pakai dengan voice over sendiri
```bash
# 1. ukur waktu per baris naskah dari rekamanmu (jeda 0,6-1 detik antar baris)
python scripts/make_timing.py suara.wav naskah.txt timing.json

# 2. render video mengikuti suaramu
python scripts/render.py --spec spec.json --world world.svg --vo suara.wav --timing timing.json --out final.mp4 --fps 60 --blur 2
```
Format `spec.json`: lihat [references/spec.md](references/spec.md).

## Pakai sebagai skill Claude
Folder ini juga skill (`SKILL.md`). Zip folder ini menjadi `konten-narasi-visual.skill` untuk diunggah ke Claude.

## Catatan
- Voice over harus suaramu sendiri. Jangan pakai suara, musik, karakter, atau cerita milik orang lain.
- Render 60 fps + blur lama (kira-kira 4x durasi video). Pakai `--fps 10` untuk preview cepat.

## Lisensi
MIT, lihat [LICENSE](LICENSE).
