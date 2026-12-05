# QA Report — v2 → v3

## Penyebab masalah (hasil membaca kode v2 + menonton video v2)

| Keluhan | Penyebab sebenarnya di v2 | Perbaikan di v3 |
|---|---|---|
| Objek kurang jelas, terasa bukan 3D | Flat shading (nilai terang dijepit 0,70–1,04), "bevel" palsu dari 3 kotak yang ditumpuk, tanpa AO | Mesh membulat (rounded box/kapsul/bola) dengan normal halus; pencahayaan hemisphere + key + fill + rim + specular; ambient occlusion (lantai, dinding, langit-langit); outline tipis hanya di siluet; bayangan lembut di lantai; DOF pada close-up |
| Banyak objek tembus (terutama detik 23) | **Painter's algorithm** (urut segi-empat berdasar pusat) → urutan gambar salah untuk objek besar/berdekatan; quad dekat kamera dibuang utuh; kamera 3a berada di tengah barisan murid; blok rambut murid menutupi layar | **Z-buffer per piksel**, near-plane clipping benar; kamera 3a dipindah ke sudut depan-kanan dengan jalur guru bebas (lorong depan, bukan menembus meja); murid/meja latar yang menghalangi garis pandang atau terlalu dekat kamera disembunyikan otomatis per shot |
| Video geter-geter | `rng = mulberry32(frame*13+7)` memberi **noise acak ±3 mm per frame** pada posisi kamera (white noise, tidak berkorelasi antar frame); ditambah urutan segi-empat yang berkedip | Tanpa noise acak. Dolly smoothstep + drift sinus berfrekuensi rendah. Dither statis (tidak berkedip). Gerak kamera antar frame: median 3,2 mm, maks 2,2 cm; perubahan arah maks 0,4°/frame; perubahan kecepatan maks 1,7 mm/frame² |
| Path sandbox (`/working_dir/...`) | Seluruh path dan font di v2 menunjuk ke mesin sandbox → tidak jalan di komputer Anda | Semua path relatif terhadap folder project; font dari `public/fonts/`; tanpa `pydub` |

## Yang sudah diperiksa (bukti)

- Render **tengah-shot** untuk 23 shot pada kualitas penuh (SS=2) dan **awal+akhir** tiap shot (46 frame) pada SS=1; semua dilihat langsung. Contact sheet: `qa/`.
- Adegan guru datang (shot 3a, frame 667–761) dicek per frame: guru berjalan di lorong depan tanpa menembus meja/murid.
- `scripts/collision_check.py`: 208 frame disampel (tiap 12 frame), **tidak ada penetrasi > 3 cm** antara badan karakter (torso/kepala/pinggul) dengan dudukan, sandaran, permukaan meja, dan antar karakter. Pemeriksa sendiri diuji dengan kasus tembus sengaja (terdeteksi 13 cm).
- Klip pratinjau draft adegan guru datang: `qa/preview-guru-datang-draft.mp4`.
- Waktu render diukur: ±1,8–3,0 dtk/frame/core (kualitas penuh).

## Yang BELUM / batasan (jujur)

- **Video penuh 2355 frame belum saya render** (sandbox 1 core; butuh ±1,5 jam CPU). Itu yang Anda jalankan dengan `render_video.py`. Pipeline end-to-end (render paralel → ffmpeg → gabung segmen) sudah diuji pada 60 frame.
- Collision check hanya mencakup kotak badan; **lengan/tangan vs furnitur dicek secara visual**, bukan otomatis.
- Gaya shading: Gouraud per-vertex, jadi highlight specular pada bentuk kecil tampak sedikit bersegi; bayangan karakter berupa blob lembut, bukan shadow-map.
- Font final Oswald belum ada → memakai Inter (lihat README).
- Audio sama dengan v2; tawa kelas, jangkrik, dan musik latar masih placeholder.
- Rambut belakang kepala Raka (dilihat dari belakang di 4a) berbentuk seperti helm; stilistik, bisa diubah di `characters.py`.
