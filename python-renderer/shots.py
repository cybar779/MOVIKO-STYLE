# -*- coding: utf-8 -*-
"""
shots.py — kamera + blocking tiap shot (v3)

Perubahan penting dibanding v2:
  * Kamera TIDAK lagi diberi noise acak per-frame (itu penyebab video "geter-geter").
    Sekarang: dolly/push-in mulus (smoothstep) + drift sangat halus berfrekuensi rendah.
  * Posisi kamera dipilih supaya tidak menembus/terhalang kepala murid; murid/meja latar
    yang menghalangi garis pandang disembunyikan otomatis (set dressing per-shot).
  * Guru berjalan lewat jalur bebas (lorong depan kelas), bukan menembus meja.
"""
import math
import subprocess
import numpy as np
import cv2
from config import (WIDTH, HEIGHT, RENDER_W, RENDER_H, FPS, SHOTS, VO_PATH)
from engine3d import Camera, outline_pass, downsample, apply_dof, smoothstep
from characters import add_character
from sets import (build_corridor, build_classroom, build_bedroom, build_desk_and_chair)

PI = math.pi


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(a[i], b[i], t) for i in range(3))


# ---------------------------------------------------------------------------
# Envelope VO untuk lip-flap (tanpa pydub: decode lewat ffmpeg)
# ---------------------------------------------------------------------------
_ENV = None


def mouth_open(frame):
    global _ENV
    if _ENV is None:
        env = np.zeros(2400, np.float32)
        try:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO_PATH, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                 capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
            spf = 16000 // FPS
            n = min(2400, len(x) // spf)
            seg = x[: n * spf].reshape(n, spf)
            rms = np.sqrt((seg ** 2).mean(1))
            env[:n] = np.clip(rms * 6.0, 0, 1)
            k = np.array([0.25, 0.5, 0.25], np.float32)
            env = np.convolve(env, k, mode="same")
        except Exception:
            pass
        _ENV = env
    return float(_ENV[frame]) if 0 <= frame < len(_ENV) else 0.0


# ---------------------------------------------------------------------------
# Definisi kamera: tiap shot = daftar segmen (f0, f1, (pos,tgt,fov,roll)_A, ..._B)
# ---------------------------------------------------------------------------
def C(pos, tgt, fov, roll=0.0):
    return (pos, tgt, fov, roll)


CAMS = {
    "1a": [(0, 106, C((0.0, 1.55, 5.2), (0.0, 1.25, -0.4), 44), C((0.0, 1.55, 4.5), (0.0, 1.25, -0.4), 44))],
    "1b": [(106, 169, C((0.30, 1.38, 2.9), (-1.05, 1.22, 0.1), 40), C((0.00, 1.38, 2.45), (-1.05, 1.22, 0.1), 40))],
    "1c": [(169, 269, C((0.75, 1.46, 3.3), (0.35, 1.30, 0.0), 38), C((0.55, 1.44, 2.65), (0.35, 1.30, 0.0), 38))],
    "2a": [(269, 448, C((-2.7, 2.45, 2.7), (0.3, 1.0, -0.5), 54), C((-2.2, 2.35, 2.4), (0.3, 1.0, -0.5), 54))],
    "2b": [(448, 513, C((0.15, 1.58, 1.0), (-1.55, 1.22, -0.75), 42), C((-0.15, 1.55, 0.8), (-1.55, 1.22, -0.75), 42))],
    "2c": [(513, 566, C((0.45, 1.46, 1.50), (0.0, 1.28, -0.75), 38), C((0.38, 1.44, 1.30), (0.0, 1.28, -0.75), 38))],
    "2d": [(566, 667, C((1.55, 1.85, 0.75), (-0.3, 0.85, -0.95), 46), C((0.60, 2.35, -0.25), (-0.3, 0.95, -1.20), 42))],
    "3a": [(667, 761, C((3.45, 1.80, 3.0), (-0.9, 1.20, 2.2), 52), C((3.15, 1.75, 2.9), (-0.6, 1.20, 2.1), 50))],
    "4a": [(761, 846, C((1.65, 2.30, -2.45), (0.12, 0.88, -0.28), 40, 3.0), C((1.50, 2.15, -2.20), (0.12, 0.88, -0.28), 40, 3.5))],
    "4b": [(846, 880, C((0.0, 1.32, 0.60), (0.0, 0.76, -0.28), 36), C((0.0, 1.26, 0.48), (0.0, 0.76, -0.28), 36)),
           (880, 992, C((0.30, 1.44, 1.45), (0.0, 1.30, -0.75), 38, 2.0), C((0.22, 1.42, 1.25), (0.0, 1.30, -0.75), 38, 2.5))],
    "5a": [(992, 1097, C((0.68, 1.75, 2.55), (0.68, 1.12, -0.75), 52), C((0.68, 1.70, 2.35), (0.68, 1.12, -0.75), 52))],
    "5b": [(1097, 1155, C((-1.05, 1.50, 1.35), (0.0, 1.28, -0.75), 38), C((-0.90, 1.48, 1.20), (0.0, 1.28, -0.75), 38)),
           (1155, 1211, C((0.04, 1.40, -0.38), (1.35, 0.80, -0.30), 42), C((0.10, 1.40, -0.38), (1.25, 0.80, -0.30), 42))],
    "5c": [(1211, 1300, C((0.40, 1.46, 1.55), (0.0, 1.28, -0.75), 38), C((0.30, 1.44, 1.30), (0.0, 1.28, -0.75), 38))],
    "6a": [(1300, 1332, C((-1.55, 1.50, 1.40), (-0.10, 1.25, -1.15), 42), C((-1.35, 1.48, 1.20), (-0.10, 1.25, -1.15), 42))],
    "6b": [(1332, 1384, C((-1.55, 0.95, 0.45), (-0.15, 1.30, -1.55), 42), C((-1.38, 1.00, 0.25), (-0.15, 1.30, -1.55), 42))],
    "6c": [(1384, 1497, C((2.1, 1.55, 1.9), (-0.10, 1.20, -1.05), 52, 2.5), C((1.65, 1.50, 1.45), (-0.10, 1.20, -1.05), 46, 0.0))],
    "7a": [(1497, 1651, C((0.60, 1.44, 1.60), (0.0, 1.28, -0.75), 38), C((0.50, 1.42, 1.38), (0.0, 1.28, -0.75), 38))],
    "7b": [(1651, 1739, C((-2.45, 1.35, 0.95), (-0.15, 1.35, -1.55), 40), C((-2.25, 1.38, 0.70), (-0.15, 1.35, -1.55), 40))],
    "7c": [(1739, 1812, C((3.2, 2.8, 2.9), (-0.2, 0.95, -0.6), 56), C((2.9, 2.7, 2.6), (-0.2, 0.95, -0.6), 56))],
    "7d": [(1812, 1900, C((0.70, 1.62, 2.60), (0.62, 1.15, -0.90), 52), C((0.70, 1.58, 2.30), (0.62, 1.15, -0.90), 52)),
           (1900, 2033, C((0.35, 1.42, 1.20), (1.35, 1.28, -0.75), 38), C((0.42, 1.42, 1.22), (1.35, 1.28, -0.75), 38))],
    "8a": [(2033, 2210, C((0.55, 1.48, 1.70), (0.10, 1.18, -0.70), 40), C((0.35, 1.42, 1.45), (0.10, 1.18, -0.70), 40))],
    "8b": [(2210, 2279, C((0.55, 1.88, 1.40), (0.0, 1.05, -0.55), 42), C((0.40, 1.78, 1.15), (0.0, 1.05, -0.55), 42))],
    "outro": [(2279, 2355, C((-2.6, 2.5, 2.7), (0.2, 1.0, -0.3), 54), C((-3.0, 2.65, 3.0), (0.2, 1.0, -0.3), 58))],
}


def handheld(frame, amp=0.0025):
    """Drift sangat halus (frekuensi rendah, kontinu antar frame) — BUKAN noise acak."""
    t = frame / FPS
    a = np.array([math.sin(2 * PI * 0.23 * t + 1.1) + 0.45 * math.sin(2 * PI * 0.47 * t),
                  math.sin(2 * PI * 0.19 * t + 2.3),
                  math.sin(2 * PI * 0.29 * t + 0.7)], np.float32)
    return a * amp


def camera_at(frame):
    shot = get_shot(frame)
    segs = CAMS[shot["id"]]
    seg = segs[-1]
    for s in segs:
        if s[0] <= frame < s[1]:
            seg = s
            break
    f0, f1, A, B = seg
    t = smoothstep((frame - f0) / max(1, f1 - f0 - 1))
    pos = np.array(lerp3(A[0], B[0], t), np.float32)
    tgt = np.array(lerp3(A[1], B[1], t), np.float32)
    fov = lerp(A[2], B[2], t)
    roll = lerp(A[3], B[3], t)
    h = handheld(frame)
    return Camera(pos + h, tgt + h * 0.6, fov, roll), seg


def views_of(shot_id):
    """Pasangan (cam,target) awal & akhir tiap segmen — untuk menyembunyikan penghalang."""
    out = []
    for (_, _, A, B) in CAMS[shot_id]:
        out.append((A[0], A[1]))
        out.append((B[0], B[1]))
    return out


def get_shot(frame):
    for s in SHOTS:
        if s["start"] <= frame < s["end"]:
            return s
    return SHOTS[-1]


# ---------------------------------------------------------------------------
# Blocking per shot
# ---------------------------------------------------------------------------
RAKA = (0.0, 0.0, -0.75)
TEMAN = (1.35, 0.0, -0.75)
GURU_BEHIND = (-0.15, 0.0, -1.55)

WIDE_SHOTS = ("2a", "3a", "outro", "2d")
DOF_SHOTS = {"1c": 0.7, "2c": 0.8, "4b": 0.8, "5c": 0.8, "7a": 0.8, "8a": 0.7, "8b": 0.7, "6b": 0.7}


def _guru_walk(frame, shot):
    """Jalur guru di 3a: pintu kiri-depan -> lorong depan kelas (z=2.5) -> berhenti menghadap kelas."""
    t = (frame - shot["start"]) / max(1, shot["end"] - shot["start"] - 1)
    walk_t = min(1.0, t / 0.80)
    e = smoothstep(walk_t)
    x = lerp(-3.15, -0.30, e)
    z = 2.55
    turn = smoothstep((t - 0.78) / 0.22)
    yaw = lerp(PI * 0.5, PI, turn)
    moving = walk_t < 1.0
    return (x, 0.0, z), yaw, (frame * 0.30 if moving else 0.0), ("walk" if moving else "papers")


def compose(frame):
    """Bangun Scene untuk frame ini. Return (scene, meta)."""
    shot = get_shot(frame)
    sid = shot["id"]
    f = frame
    rel = (frame - shot["start"]) / max(1, shot["end"] - shot["start"] - 1)
    heads = {}
    views = None if sid in ("3a", "2d") else views_of(sid)
    near_only = sid in ("2a", "outro")
    mo = mouth_open(frame)
    meta = dict(sid=sid, heads=heads)

    def chars(sc, items):
        for name, kw in items:
            r = add_character(sc, **kw)
            heads[name] = r["head"]

    # ------------------------------ KORIDOR ----------------------------------
    if sid in ("1a", "1b", "1c"):
        pos = {"1a": (0.0, 0.0, -0.05), "1b": (-1.05, 0.0, 0.15), "1c": (0.35, 0.0, 0.10)}[sid]
        sc, _ = build_corridor(frame, [(pos[0], pos[2])])
        if sid == "1a":
            kw = dict(pos=pos, role="raka", pose="stand", expr="worried", frame=f, head_yaw=math.sin(f * 0.05) * 0.10)
        elif sid == "1b":
            kw = dict(pos=pos, role="raka", pose="stand", expr="worried", frame=f, yaw=0.20, head_yaw=-0.32 + math.sin(f * 0.06) * 0.06, look=(-1.0, 0.0))
        else:
            kw = dict(pos=pos, role="raka", pose="stand", expr="panic", frame=f, yaw=-0.12, jitter=0.0025)
        chars(sc, [("raka", kw)])
        return sc, meta

    # ------------------------------ KAMAR TIDUR ------------------------------
    if sid == "2d":
        sc = build_bedroom(f)[0]
        # Raka berbaring terlentang: kepala di bantal, badan tertutup selimut tebal
        kw = dict(pos=(-0.3, 1.0, -0.03), role="raka", pose="stand", expr="sleep", frame=f, pitch=-PI / 2,
                  head_pitch=0.0, seed=7)
        chars(sc, [("raka", kw)])
        # selimut tebal menutupi badan (di atas karakter)
        from sets import _box
        _box(sc, (-0.3, 0.80, 0.05), (1.46, 0.46, 1.95), (70, 108, 160), r=0.14, k=3, spec=0.04)
        return sc, meta

    # ------------------------------ KELAS ------------------------------------
    laugh = (sid == "7c")
    guru_xz = None
    guru_kw = None
    if sid == "3a":
        gp, gyaw, gwalk, gpose = _guru_walk(f, shot)
        guru_kw = dict(pos=gp, role="guru", yaw=gyaw, pose=gpose, expr="neutral", frame=f, walk=gwalk, seed=301)
        guru_xz = (gp[0], gp[2])
    elif sid in ("6a", "6b", "6c", "7a", "7b", "7c", "7d"):
        guru_kw = dict(pos=GURU_BEHIND, role="guru", yaw=0.0, pose="hips", expr="angry", frame=f, seed=302,
                       mouth=(mo if (sid == "6b" or (sid == "7b" and 1683 <= f < 1732)) else 0.0))
        guru_xz = (GURU_BEHIND[0], GURU_BEHIND[2])
    shadows = [(guru_xz[0], guru_xz[1], 0.30, 0.26, 0.55)] if guru_xz else []
    sc, _ = build_classroom(f, laugh=laugh, views=views, extra_shadows=shadows, near_only=near_only)

    # kertas ujian
    papers_on = f >= 761 or (sid == "3a" and rel > 0.6)
    pr = "alien" if papers_on else None
    pt = "answers" if papers_on else None
    build_desk_and_chair(sc, 0.0, -0.30, paper=pr)
    build_desk_and_chair(sc, 1.35, -0.30, paper=pt)

    # pose/ekspresi Raka & Andi per shot
    r_pose, r_expr, r_kw = "sit", "neutral", {}
    t_pose, t_expr, t_kw = "sit_write", "neutral", {}
    if sid == "2a":
        r_pose, r_expr = "sit", "neutral"
    elif sid in ("2b",):
        r_pose, r_expr = "sit", "neutral"
    elif sid == "2c":
        r_pose, r_expr = "sit_relax", "smile"
    elif sid == "3a":
        r_pose, t_pose = "sit", "sit"
    elif sid in ("4a", "4b"):
        r_pose, r_expr, r_kw = "sit_panic", "panic", dict(look=(0.0, 0.8), jitter=0.002)
    elif sid in ("5a", "5b"):
        r_pose, r_expr, r_kw = "sit_write", "smug", dict(look=(1.0, 0.0), head_yaw=0.42)
    elif sid == "5c":
        r_pose, r_expr = "sit_write", "smug"
    elif sid == "6a":
        r_pose, r_expr, r_kw = "sit_write", "smug", dict(look=(1.0, 0.0), head_yaw=0.35)
    elif sid == "6b":
        r_pose, r_expr = "sit_write", "shock"
    elif sid == "6c":
        k = min(1.0, (f - shot["start"]) / 14.0)
        r_pose, r_expr = "sit", "shock"
        r_kw = dict(head_yaw=-0.30 * smoothstep(k * 2), pos_y=max(0.0, math.sin(k * PI)) * 0.12)
        t_pose, t_expr, t_kw = "sit", "shock", dict(head_yaw=-0.30)
    elif sid == "7a":
        r_pose, r_expr = "sit", "smile"
        r_kw = dict(head_yaw=0.12, mouth=(mo if 1561 <= f < 1645 else 0.0))
    elif sid == "7b":
        r_pose, r_expr = "sit", "worried"
    elif sid == "7c":
        r_pose, r_expr, t_pose, t_expr = "sit_write", "sad", "laugh", "laugh"
    elif sid == "7d":
        r_pose, r_expr = "sit_write", "sad"
        t_pose, t_expr = "laugh", "laugh"
        t_kw = dict(head_yaw=-0.40, mouth=(mo if 1904 <= f < 2027 else 0.0))
    elif sid in ("8a",):
        r_pose, r_expr, r_kw = "sit_write", "sad", dict(look=(0.0, 0.8))
        t_expr = "smile"
    elif sid == "8b":
        r_pose, r_expr, r_kw = "sit_panic", "shock", dict(look=(0.0, 0.7))
    elif sid == "outro":
        r_pose, r_expr = "sit_write", "sad"

    ry = r_kw.pop("pos_y", 0.0)
    chars(sc, [
        ("raka", dict(pos=(RAKA[0], ry, RAKA[2]), role="raka", pose=r_pose, expr=r_expr, frame=f, seed=101, **r_kw)),
        ("teman", dict(pos=TEMAN, role="teman", pose=t_pose, expr=t_expr, frame=f, seed=102, **t_kw)),
    ])
    if guru_kw is not None:
        chars(sc, [("guru", guru_kw)])
    return sc, meta


# ---------------------------------------------------------------------------
def flashback_grade(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gray = np.clip((gray - 118.0) * 1.12 + 108.0, 0, 255)
    cool = np.stack([gray * 0.90, gray * 0.95, gray * 1.06], -1)
    Y, X = np.ogrid[:HEIGHT, :WIDTH]
    d = ((X - WIDTH / 2) / (WIDTH * 0.60)) ** 2 + ((Y - HEIGHT / 2) / (HEIGHT * 0.56)) ** 2
    vig = np.clip(1.0 - 0.40 * d, 0.50, 1.0)[..., None]
    soft = cv2.GaussianBlur(cool, (0, 0), 9)
    out = cool * 0.8 + soft * 0.2
    return np.clip(out * vig, 0, 255).astype(np.uint8)


_DITHER = None


def _dither():
    global _DITHER
    if _DITHER is None:
        rng = np.random.RandomState(7)
        _DITHER = ((rng.rand(HEIGHT, WIDTH, 1) - 0.5) * 2.2).astype(np.float32)   # statis (tidak berkedip)
    return _DITHER


def render_3d(frame):
    shot = get_shot(frame)
    sid = shot["id"]
    cam, seg = camera_at(frame)
    sc, meta = compose(frame)
    img, ibuf, depth = sc.render(cam, RENDER_W, RENDER_H, want_depth=(sid in DOF_SHOTS))
    img = outline_pass(img, ibuf, sc.last_zbuf)
    img = downsample(img, WIDTH, HEIGHT)
    if sid in DOF_SHOTS:
        focus = float(np.linalg.norm(cam.target - cam.pos))
        img = apply_dof(img, depth, focus, strength=DOF_SHOTS[sid], max_blur=8)
    img = np.clip(img.astype(np.float32) + _dither(), 0, 255).astype(np.uint8)
    if sid == "2d":
        img = flashback_grade(img)
    meta["cam"] = cam
    return img, meta


def project(cam, p):
    """Proyeksi titik dunia ke koordinat layar 1080x1920."""
    right, up, fwd = cam.basis()
    d = np.asarray(p, np.float32) - cam.pos
    x, y, z = float(d @ right), float(d @ up), float(d @ fwd)
    if z < 0.1:
        return None
    focal = (HEIGHT * 0.5) / math.tan(math.radians(cam.fov * 0.5))
    return (WIDTH * 0.5 + focal * x / z, HEIGHT * 0.5 - focal * y / z, focal / z)
