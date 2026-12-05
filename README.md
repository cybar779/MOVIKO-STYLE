# Kartun-3D: Ketahuan Nyontek Saat Ujian — v3

Video vertikal `1080×1920`, `30 fps`, `78,5 detik` (2355 frame). Voice over `public/audio/vo.mp3` dipakai utuh.

## Cara render (yang perlu Anda jalankan)

Prasyarat: **Python 3.9+** dan **ffmpeg** di PATH.

```bash
pip install -r requirements.txt
cd python-renderer
python render_video.py            # kualitas penuh (hasil terbaik)
```

Hasil: `output/kartun-3d-ketahuan-nyontek-v3.mp4` (video + audio dari `public/audio/mix.wav`).

| Perintah | Kegunaan |
|---|---|
| `python render_video.py --fast` | kualitas 1,5× (lebih cepat, tepi sedikit lebih kasar) |
| `python render_video.py --draft` | pratinjau cepat |
| `python render_video.py --workers 4` | batasi jumlah proses (default: semua core) |
| `python render_video.py --start 660 --end 768 --out cuplikan.mp4` | render sebagian frame saja |
| `python render_still.py 700 1400` | simpan frame tertentu ke `output/stills/` |
| `python render_still.py --sheet` | contact sheet 1 frame per shot ke `output/qa_sheet_*.png` |
| `python ../scripts/collision_check.py` | cek objek saling tembus |
| `python ../scripts/mix_audio.py` | bangun ulang `public/audio/mix.wav` |

- Render **bisa dilanjutkan**: video dipecah jadi segmen 60 frame di `output/segments_ss*/`. Jika terhenti, jalankan perintah yang sama; segmen yang sudah jadi dilewati.
- Perkiraan waktu: rata-rata ±2–3 detik per frame per core pada kualitas penuh (diukur). Total ±1,5–2 jam CPU, jadi dengan 8 core ±12–15 menit, 4 core ±25–30 menit. Memori ±0,4 GB per proses.
- Set kualitas manual lewat variabel lingkungan: `KACAURUS_SS=2.0` (default), `KACAURUS_WORKERS=N`.

## Struktur

- `python-renderer/engine3d.py` — mesin 3D: z-buffer per piksel, mesh membulat dengan normal halus, pencahayaan (hemisphere + key + fill + rim + specular + ambient occlusion), outline siluet, depth-of-field.
- `python-renderer/characters.py` — karakter membulat bersendi (IK 2-tulang), rambut/hijab utuh, wajah menyatu dengan kepala.
- `python-renderer/sets.py` — koridor, kelas, kamar tidur, meja & kursi.
- `python-renderer/shots.py` — **kamera & blocking tiap shot** (tabel `CAMS`, mudah diubah), culling penghalang otomatis.
- `python-renderer/overlays.py` — subtitle, judul, watermark, ikon emosi, outro.
- `python-renderer/config.py` — naskah, subtitle, daftar 23 shot (timing tidak diubah).
- `scripts/` — `collision_check.py`, `mix_audio.py` (SFX/ambience prosedural + loudnorm −14 LUFS).
- `public/` — VO, mix audio, font. `qa/` — contact sheet hasil pemeriksaan.
- `legacy-remotion/` — arsip versi lama, tidak dipakai.

## Menyesuaikan

- **Kamera:** edit `CAMS` di `shots.py` (tiap shot: posisi awal→akhir, target, fov, roll). Aturan yang dipakai: wajah ≤ ~60% tinggi frame, gerak dolly mulus.
- **Font final:** taruh `Oswald-Bold.ttf`, `Oswald-SemiBold.ttf`, `Oswald-Medium.ttf` di `public/fonts/`; otomatis dipakai. Tanpa itu dipakai Inter.
- **Audio placeholder** (belum ada): tawa kelas, jangkrik, musik latar — lihat `AUDIO_CREDITS.md`.
