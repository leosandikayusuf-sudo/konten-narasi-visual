---
name: konten-narasi-visual
description: Buat video animasi 2D vertikal dari naskah ke video untuk tema apa pun (horor interaktif, edukasi, fakta, cerita, tips). Voice over direkam pengguna sendiri dan jadi acuan waktu. Dipakai saat pengguna minta konten storyboard, narasi, atau video animasi bergaya flat.
---

# Konten Narasi Visual

Alur: ide -> naskah -> **voice over pengguna** -> timing otomatis -> visual SVG -> animasi halus 60 fps -> audio -> video 9:16.
Semua interaksi dengan pengguna dalam Bahasa Indonesia, jawaban singkat. Isi folder skill ini: `engine/` (mesin render), `scripts/`, `examples/wartel/` (contoh lengkap), `references/spec.md` (format spec).

Beda dengan skill animasi-2d-psikologi-lirik: tidak terkunci ke satu mood. Tema, palet, dan karakter ganti per proyek. Waktu shot mengikuti rekaman suara pengguna, bukan tebakan.

## Alur kerja (tiap tahap berhenti untuk persetujuan bila disebut)

### 0. Brief (maks 3 pertanyaan, lewati yang sudah jelas)
Tema, format (lihat tabel), durasi (default 30 dtk, maks 60), karakter utama. Jangan tanya palet atau gaya: pilih dari preset.

### 1. Naskah
- Satu baris = satu shot = satu subtitle. Maks 12 kata per baris. Kecepatan baca santai 2,3 kata/dtk.
- Struktur beat: **Hook (0-3 dtk)** -> Situasi -> Eskalasi (naik tiap 2-4 dtk) -> Puncak/twist -> **Penutup** (pertanyaan, pilihan, atau satu kalimat bawa-pulang).
- Hook harus visual dan bikin bertanya. Jangan buka dengan salam atau logo.
- Cerita orisinal. Jangan salin cerita, karakter, atau nama dari kreator lain; ambil hanya pola format.
- Keluaran: `script.txt` (satu baris per frasa) + tabel shot (nomor, detik perkiraan, visual, kamera, subtitle, SFX). **Minta persetujuan.**

### 2. Voice over (dibuat pengguna)
Kirim `script.txt` dan panduan rekam singkat:
- Ruang kecil berlapis lembut (kamar, lemari baju), mic HP 10-15 cm dari mulut, tanpa kipas/AC.
- Baca satu baris, **diam 0,6-1 dtk**, baca baris berikutnya. Jeda inilah yang dideteksi mesin.
- Nada pelan dan rata. Boleh ulang baris: potong take buruk sebelum kirim.
- Format apa pun (wav/mp3/m4a). Hanya suara pengguna sendiri; jangan suara tiruan tokoh atau kreator lain.

Setelah file masuk:
`python scripts/make_timing.py vo.wav script.txt timing.json`
Baca peringatan. "pecah/gabung segmen" berarti jeda kurang jelas: minta rekam ulang bagian itu atau koreksi `t0/t1` di `timing.json` secara manual. Jika pengguna belum punya VO, lanjut dengan waktu manual di spec dan nanti dirender ulang.

### 3. Desain visual
- Pilih preset palet (tabel). **Satu palet dominan per video**; perubahan palet = perubahan emosi.
- Tulis `world.svg` (isi dunia di ruang kamera, 720x1280) dan `screen.svg` bila perlu (lapisan layar penuh, mis. close-up wajah). Wajib ada grup kosong `<g id="stars">`, `<g id="fog">`, `<g id="leaves">` hanya bila efeknya dipakai.
- Aturan gambar: bentuk datar, outline tebal berwarna tua (bukan hitam murni), tanpa gradasi rumit. Karakter: kepala bulat, mata titik, ekspresi hanya lewat alis dan mulut. **Pisahkan tiap bagian yang bergerak jadi grup ber-id** (pintu, lengan, mulut, cahaya). Jangan beri atribut `transform` pada elemen yang dianimasikan; bungkus dengan `<g>`.
- Setiap objek punya fungsi cerita. Cahaya adalah narasi: satu sumber cahaya hangat di adegan gelap.
- Font bawaan yang aman: Anton (judul), DM Sans (subtitle). Jangan pakai font yang tidak terpasang.

### 4. Spec animasi
Salin `examples/wartel/spec.json` dan ubah. Detail format ada di `references/spec.md`. Aturan kehalusan (wajib):
1. **Tidak ada potongan keras antar shot biasa.** Pakai transisi `move` (kamera menyapu 0,35 dtk, ease in-out). Pakai `dip` hanya untuk lompatan ke adegan lain (mis. close-up layar penuh) atau lompatan waktu.
2. Gerak kamera dalam shot: push-in pelan 5-15% dengan ease `sine`. Tambah `drift` (amp 2-3 px) supaya kamera terasa bernapas.
3. Semua properti memakai ease `io` kecuali efek berkedip (`step`).
4. Karakter selalu punya loop kecil: napas (`sin` pada y), kedip tiap 2,5-4 dtk. Satu gerak besar per shot.
5. Waktu mengikuti VO: pakai `"line": i` pada shot dan subtitle, atau referensi `"L3"`, `"L3e"`, `"L3+0.4"` pada keyframe. Mulai gerak 0,1-0,2 dtk **sebelum** kata yang menjelaskannya.
6. Ganti visual tiap 2-4 dtk, ganti ritme tiap 10-15 dtk. Hening 1-2 dtk sebelum puncak (`hush`).
7. Zona aman: sisakan 120 px atas dan 280 px bawah (skala 1920) untuk UI platform; subtitle di `layout.sub_bottom`.

### 5. Preview cepat (wajib sebelum render final)
`python scripts/render.py --spec spec.json --world world.svg --screen screen.svg --vo vo.wav --timing timing.json --out prev.mp4 --fps 10`
Buat contact sheet dari frame kunci (awal, tengah, puncak, akhir tiap shot), lihat dengan Read, perbaiki teks terpotong, objek tumpang tindih, dan shot yang membosankan. Kirim preview ke pengguna bila perubahan besar.

### 6. Render final
`python scripts/render.py ... --out final.mp4 --fps 60 --blur 2`
(60 fps + motion blur 2 sub-frame = paling halus. Lama: kira-kira 4x durasi video di 2 inti CPU; jalankan di latar dan pantau log.)

### 7. QA sebelum kirim
- Durasi file = durasi VO + ekor 0,8 dtk (`ffprobe`).
- Tidak ada subtitle terpotong atau tertutup HUD. Kata di subtitle sama dengan naskah.
- Suara VO jelas (bed turun otomatis saat bicara). Loudness -14 LUFS.
- Bagian akhir punya ajakan jelas (CTA/voting/pertanyaan) dan frame penutup tidak kosong.
- Tidak ada merek, watermark, atau karakter milik pihak lain. Fakta pada konten edukasi dicek lewat pencarian; tambahkan catatan "edukasi, bukan pengganti bantuan profesional" untuk topik kesehatan atau mental. Hindari adegan yang memicu menyakiti diri.

### 8. Paket publikasi
Judul pendek, caption 1-2 kalimat, 3-5 hashtag, teks CTA komentar, dan satu kalimat arah Part berikutnya (cabang pilihan jika format interaktif).

## Preset format dan tema

| Format | Cocok untuk | Penutup |
|---|---|---|
| Interaktif bercabang | horor, misteri, petualangan | voting 1 atau 2 + "KOMEN 1 ATAU 2", lanjut Part 2 per cabang |
| Edukasi satu konsep | psikologi, keuangan, kesehatan umum, sains | solusi kecil hari ini + kalimat bawa-pulang |
| Fakta mengejutkan | sejarah, teknologi, alam | twist di sepertiga akhir + pertanyaan |
| Cerita pendek | drama, kehidupan, humor | frame hening 2 dtk atau loop ke shot pembuka |
| Tips cepat | produktivitas, kuliner, karier | daftar 3 poin + ajakan simpan |

| Preset palet | latar | aksen | mood |
|---|---|---|---|
| malam-horor | #121a3d | #ffc13d | tegang, cahaya hangat satu titik |
| pagi-pucat | #e9e4d8 | #3f5f85 | tenang, reflektif |
| senja | #3a2d5c | #ff9a5a | nostalgia |
| neon-malam | #0b0b1a | #19e3c1 | teknologi, thriller |
| hangat-krem | #f4e8d0 | #d6542b | kuliner, tips, ringan |
| hijau-alam | #16302b | #f2c14e | alam, sains |

## Perintah ringkas
```
python scripts/make_timing.py vo.wav script.txt timing.json
python scripts/render.py --spec spec.json --world world.svg [--screen screen.svg] [--vo vo.wav --timing timing.json] --out out.mp4 [--fps 60] [--blur 2] [--workers 2]
python scripts/build_audio.py spec.json out.wav [--vo vo.wav] [--duration N]
```
Butuh: Python 3, Playwright (Chromium), numpy, Pillow, ffmpeg. Jalankan dari folder skill atau pakai path lengkap.

## Yang tidak dilakukan
- Tidak membuat suara narasi sendiri untuk menggantikan pengguna kecuali diminta; VO milik pengguna.
- Tidak memakai audio, musik, karakter, atau cerita milik pihak lain.
- Tidak menambah detail yang bersaing dengan inti cerita; tidak lebih dari satu palet dominan per video.
