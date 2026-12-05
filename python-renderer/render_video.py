# -*- coding: utf-8 -*-
"""
render_video.py — render seluruh video (paralel, dapat DILANJUTKAN, hemat disk).

  python render_video.py                 -> kualitas penuh (SS=2.0), semua core CPU
  python render_video.py --draft         -> pratinjau cepat (SS=1.0)
  python render_video.py --fast          -> kompromi (SS=1.5)
  python render_video.py --workers 4     -> batasi jumlah proses
  python render_video.py --start 660 --end 780 --out test.mp4   -> hanya sebagian frame

Cara kerja: video dipecah jadi segmen 60 frame. Tiap proses merender segmennya lalu langsung
mengirim frame mentah ke ffmpeg (tidak menulis ribuan PNG). Segmen yang sudah jadi dilewati,
jadi kalau terhenti cukup jalankan lagi perintah yang sama.
Prasyarat: Python 3.9+, numpy, opencv-python, pillow, dan ffmpeg di PATH.
"""
import argparse
import os
import subprocess
import sys
import time


def parse():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--seg", type=int, default=60)
    ap.add_argument("--no-audio", action="store_true")
    return ap.parse_args()


ARGS = parse() if __name__ == "__main__" else None
if ARGS is not None:
    if ARGS.draft:
        os.environ["KACAURUS_SS"] = "1.0"
    elif ARGS.fast:
        os.environ["KACAURUS_SS"] = "1.5"
    if ARGS.workers:
        os.environ["KACAURUS_WORKERS"] = str(ARGS.workers)

from config import (OUT_DIR, WIDTH, HEIGHT, FPS, TOTAL_FRAMES, MIX_WAV_PATH, WORKERS, SS_SCALE)  # noqa: E402


def seg_path(seg_dir, idx):
    return os.path.join(seg_dir, "seg_%04d.mp4" % idx)


def render_segment(task):
    idx, f0, f1, seg_dir, tag = task
    out = seg_path(seg_dir, idx)
    if os.path.exists(out):
        return idx, 0.0
    from render_engine import render_frame
    t0 = time.time()
    tmp = out + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (WIDTH, HEIGHT),
           "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-pix_fmt", "yuv420p", "-g", str(FPS), "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        img = render_frame(f)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("ffmpeg gagal pada segmen %d" % idx)
    os.replace(tmp, out)
    return idx, time.time() - t0


def main():
    a = ARGS
    f_start = a.start
    f_end = a.end if a.end is not None else TOTAL_FRAMES
    tag = "ss%.1f" % SS_SCALE
    seg_dir = os.path.join(OUT_DIR, "segments_%s" % tag)
    os.makedirs(seg_dir, exist_ok=True)
    tasks = []
    # segmen selalu sejajar dengan kelipatan seg agar bisa dipakai ulang
    first = (f_start // a.seg) * a.seg
    for i, f0 in enumerate(range(first, f_end, a.seg)):
        s0, s1 = max(f0, f_start), min(f0 + a.seg, f_end)
        if f_start != first or f_end % a.seg:
            # sebagian: nama segmen unik agar tidak bentrok dengan segmen penuh
            pass
        idx = f0 // a.seg
        tasks.append((idx, s0, s1, seg_dir, tag))
    print("Kualitas SS=%.1f | %d frame | %d segmen | %d proses" % (SS_SCALE, f_end - f_start, len(tasks), WORKERS), flush=True)
    t0 = time.time()
    done = 0
    if WORKERS <= 1:
        for t in tasks:
            idx, dt = render_segment(t)
            done += 1
            print("segmen %d selesai (%d/%d)  %.0fs" % (idx, done, len(tasks), dt), flush=True)
    else:
        import multiprocessing as mp
        with mp.Pool(WORKERS) as pool:
            for idx, dt in pool.imap_unordered(render_segment, tasks):
                done += 1
                el = time.time() - t0
                eta = el / done * (len(tasks) - done)
                print("segmen %d selesai (%d/%d)  elapsed %.0fs  perkiraan sisa %.0fs" % (idx, done, len(tasks), el, eta), flush=True)

    # gabungkan segmen
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w") as fh:
        for t in sorted(tasks):
            fh.write("file '%s'\n" % seg_path(seg_dir, t[0]).replace("\\", "/"))
    default_name = "kartun-3d-ketahuan-nyontek-v3%s.mp4" % ("-draft" if a.draft else "")
    final = a.out or os.path.join(OUT_DIR, default_name)
    if not os.path.isabs(final):
        final = os.path.join(OUT_DIR, final)
    joined = os.path.join(seg_dir, "joined.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined], check=True)
    if a.no_audio or a.end is not None or a.start:
        os.replace(joined, final)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", joined, "-i", MIX_WAV_PATH, "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("SELESAI ->", final, "(total %.0fs)" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
