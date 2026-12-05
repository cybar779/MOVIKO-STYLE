# Audio Credits & Inventory

- **Voice Over (`public/audio/vo.mp3`):** Rekaman asli user (digunakan utuh tanpa pemotongan/pitch-shift).
- **Procedural SFX & Ambience (`scripts/mix_audio.py`):** Dihasilkan secara prosedural dengan `numpy` (CC0 / bebas pakai):
  - Room tone & dengung kipas kelas kontinu
  - Transisi whoosh, detak jam, langkah kaki (stereo panning), detak jantung, efek sci-fi alien, ting bohlam, impact, boing, sad trombone
- **Placeholder (Menunggu file CC0 dari user, sesuai Bagian 5.G):**
  - `public/audio/music/lofi-suspense.wav` — Musik latar
  - `public/audio/sfx/class-laugh.wav` — Tawa satu kelas (58.0s & 63.5s)
  - `public/audio/sfx/crickets.wav` — Suara jangkrik canggung (49.9s & 67.8s)

## Catatan v3
- Audio tidak diubah dari v2 (VO utuh + SFX/ambience prosedural). `scripts/mix_audio.py` kini tidak butuh `pydub` (decode lewat ffmpeg); hasil `mix.wav` panjangnya identik (78,5 dtk).
- Placeholder di atas **masih belum ada**. Jika Anda menaruh file CC0 di `public/audio/music/` dan `public/audio/sfx/`, jalankan ulang `python scripts/mix_audio.py`.
