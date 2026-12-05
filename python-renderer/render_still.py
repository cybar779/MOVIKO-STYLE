# -*- coding: utf-8 -*-
"""
render_still.py — render frame tertentu / contact sheet QA (cepat, untuk memeriksa tampilan).
  python render_still.py 0 500 1400            -> output/stills/frame_XXXXX.png
  python render_still.py --sheet               -> output/qa_sheet_*.png (1 frame di tengah tiap shot)
Gunakan KACAURUS_SS=1 untuk preview lebih cepat.
"""
import os, sys
import numpy as np
import cv2
from config import OUT_DIR, SHOTS, WIDTH, HEIGHT
from render_engine import render_frame


def save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, cv2.cvtColor(img, cv2.COLOR_RGB2BGR))


def main():
    args = sys.argv[1:]
    if args and args[0] == "--sheet":
        tiles = []
        for s in SHOTS:
            f = (s["start"] + s["end"]) // 2
            img = render_frame(f)
            tiles.append(cv2.resize(img, (270, 480), interpolation=cv2.INTER_AREA))
            print("shot", s["id"], "frame", f, flush=True)
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.concatenate(tiles[i:i + 8], 1) for i in range(0, len(tiles), 8)]
        for i in range(0, len(rows), 1):
            save(rows[i], os.path.join(OUT_DIR, "qa_sheet_%d.png" % (i + 1)))
        return
    for a in args:
        f = int(a)
        save(render_frame(f), os.path.join(OUT_DIR, "stills", "frame_%05d.png" % f))
        print("saved frame", f, flush=True)


if __name__ == "__main__":
    main()
