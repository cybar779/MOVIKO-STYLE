# -*- coding: utf-8 -*-
"""render_engine.py — komposisi satu frame: 3D + transisi + overlay."""
import numpy as np
from config import SHOTS
from shots import render_3d, get_shot
from overlays import overlay

XFADE = 6   # frame dissolve saat pergantian lokasi


def _prev_shot(shot):
    i = SHOTS.index(shot)
    return SHOTS[i - 1] if i > 0 else None


def render_frame(frame: int) -> np.ndarray:
    shot = get_shot(frame)
    img, meta = render_3d(frame)
    prev = _prev_shot(shot)
    rel = frame - shot["start"]
    if prev is not None and prev["loc"] != shot["loc"] and rel < XFADE and shot["id"] != "outro":
        img_prev, _ = render_3d(shot["start"] - 1)
        a = (rel + 1) / (XFADE + 1)
        img = (img_prev.astype(np.float32) * (1 - a) + img.astype(np.float32) * a).astype(np.uint8)
    return overlay(img, frame, meta)
