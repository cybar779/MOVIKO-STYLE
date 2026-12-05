# -*- coding: utf-8 -*-
"""sets.py — lokasi: koridor, kelas, kamar tidur + meja/kursi (v3). Semua objek bentuk rapi & padat detail."""
import math
import numpy as np
import cv2
from engine3d import (Scene, rounded_box, capsule, sphere, cylinder, quad, rot_matrix, norm)
from characters import RB, add_character
from config import PALETTE
import textures as T

WOOD = PALETTE["desk_wood"]
WOOD_D = (150, 104, 62)
METAL = PALETTE["desk_leg"]
DESK_TOP_Y = 0.74


def _put(scene, mesh, center, color, Rl=None, **kw):
    m = mesh.transformed(R=Rl, t=np.asarray(center, np.float32))
    return scene.add(m, color, **kw)


def _box(scene, center, size, color, r=0.02, k=2, yaw=0.0, collide=None, **kw):
    Rl = rot_matrix(ry=yaw) if yaw else None
    oid = _put(scene, RB(size, r, k), center, color, Rl=Rl, **kw)
    if collide:
        scene.add_collider(collide, "box", center, size, Rl if Rl is not None else np.eye(3, dtype=np.float32))
    return oid


def _leg(scene, x, z, h, r, color, owner=None):
    scene.add(cylinder((x, 0.0, z), (x, h, z), r, seg=8), color, spec=0.2)


def build_desk_and_chair(scene, x, z, paper=None, bag=True, owner="furn"):
    """Meja di (x, z). Karakter duduk di (x, z-0.45) menghadap +z. Permukaan meja y=0.74, dudukan y=0.45."""
    # meja
    g = scene.new_group()
    _box(scene, (x, DESK_TOP_Y - 0.02, z), (0.92, 0.04, 0.62), WOOD, r=0.018, k=2, collide=owner, oid=g, spec=0.10)
    _box(scene, (x, DESK_TOP_Y - 0.075, z), (0.84, 0.06, 0.54), WOOD_D, r=0.015, k=1, oid=g)
    for lx in (-0.40, 0.40):
        for lz in (-0.25, 0.25):
            _leg(scene, x + lx, z + lz, DESK_TOP_Y - 0.07, 0.027, METAL)
    # palang bawah
    scene.add(cylinder((x - 0.40, 0.22, z + 0.25), (x + 0.40, 0.22, z + 0.25), 0.014, seg=6), METAL)
    scene.add(cylinder((x - 0.40, 0.22, z - 0.25), (x + 0.40, 0.22, z - 0.25), 0.014, seg=6), METAL)
    if bag:
        _box(scene, (x - 0.52, 0.44, z - 0.02), (0.13, 0.36, 0.28), (52, 82, 130), r=0.05, k=2, spec=0.1)
        _box(scene, (x - 0.585, 0.44, z - 0.02), (0.03, 0.18, 0.18), (38, 62, 105), r=0.012, k=1)
    # kursi (karakter z-0.45): dudukan di z-0.45, sandaran di z-0.70
    cz = z - 0.45
    gc = scene.new_group()
    _box(scene, (x, 0.425, cz - 0.01), (0.46, 0.05, 0.44), WOOD, r=0.02, k=2, collide=owner, oid=gc, spec=0.10)
    _box(scene, (x, 0.74, cz - 0.255), (0.42, 0.30, 0.035), WOOD, r=0.016, k=2, oid=gc, spec=0.10, collide=owner)
    for lx in (-0.20, 0.20):
        scene.add(cylinder((x + lx, 0.40, cz - 0.24), (x + lx, 0.90, cz - 0.24), 0.017, seg=6), METAL)
        for lz in (-0.19, 0.17):
            _leg(scene, x + lx, cz + lz, 0.40, 0.020, METAL)
    if paper:
        scene.add(quad((x - 0.17, DESK_TOP_Y + 0.003, z + 0.20), (x + 0.17, DESK_TOP_Y + 0.003, z + 0.20),
                       (x + 0.17, DESK_TOP_Y + 0.003, z - 0.20), (x - 0.17, DESK_TOP_Y + 0.003, z - 0.20)),
                  (255, 255, 255), tex=T.make_exam_paper_tex(paper), double=True, ao=False, oid=scene.new_group())
        # pensil
        scene.add(cylinder((x + 0.20, DESK_TOP_Y + 0.008, z + 0.14), (x + 0.30, DESK_TOP_Y + 0.008, z + 0.02), 0.007, seg=6), (240, 190, 50))


# ---------------------------------------------------------------------------
def _floor_tex(extent, ppm, tile, c1, c2, grout, shadows=(), vignette_walls=True):
    xmin, xmax, zmin, zmax = extent
    w = int((xmax - xmin) * ppm)
    h = int((zmax - zmin) * ppm)
    xs = (np.arange(w) / ppm + xmin)
    zs = (np.arange(h) / ppm + zmin)
    ix = np.floor(xs / tile).astype(int)
    iz = np.floor(zs / tile).astype(int)
    chk = ((ix[None, :] + iz[:, None]) % 2).astype(np.float32)
    col = np.array(c1, np.float32)[None, None, :] * (1 - chk[..., None]) + np.array(c2, np.float32)[None, None, :] * chk[..., None]
    fx = np.abs(((xs / tile) % 1.0) - 0.5)
    fz = np.abs(((zs / tile) % 1.0) - 0.5)
    g = 0.5 - 0.0085 / tile * 1.0
    line = np.maximum((fx[None, :] > g), (fz[:, None] > g)).astype(np.float32)
    col = col * (1 - 0.8 * line[..., None]) + np.array(grout, np.float32) * (0.8 * line[..., None])
    # gelap dekat dinding (AO)
    if vignette_walls:
        dx = np.minimum(xs - xmin, xmax - xs)
        dz = np.minimum(zs - zmin, zmax - zs)
        ao = (1 - 0.28 * np.exp(-dx / 0.35))[None, :] * (1 - 0.28 * np.exp(-dz / 0.35))[:, None]
        col = col * ao[..., None]
    img = np.clip(col, 0, 255).astype(np.uint8)
    # bayangan lembut (blob)
    if shadows:
        sh = np.zeros((h, w), np.float32)
        for (sx, sz, rx, rz, a) in shadows:
            cx = int((sx - xmin) * ppm)
            cz = int((sz - zmin) * ppm)
            tmp = np.zeros((h, w), np.float32)
            cv2.ellipse(tmp, (cx, cz), (max(1, int(rx * ppm)), max(1, int(rz * ppm))), 0, 0, 360, a, -1, cv2.LINE_AA)
            sh = np.maximum(sh, tmp)
        sh = cv2.GaussianBlur(sh, (0, 0), 0.10 * ppm)
        img = np.clip(img.astype(np.float32) * (1 - sh[..., None]), 0, 255).astype(np.uint8)
    return img


_FLOOR_CACHE = {}


def _get_floor(key, extent, ppm, tile, c1, c2, grout, shadows):
    # lantai dasar di-cache; bayangan di-bake per frame dengan cepat lewat blend
    if key not in _FLOOR_CACHE:
        _FLOOR_CACHE[key] = _floor_tex(extent, ppm, tile, c1, c2, grout, ())
    base = _FLOOR_CACHE[key]
    if not shadows:
        return base
    xmin, xmax, zmin, zmax = extent
    h, w = base.shape[:2]
    sh = np.zeros((h, w), np.float32)
    for (sx, sz, rx, rz, a) in shadows:
        cx = int((sx - xmin) * ppm)
        cz = int((sz - zmin) * ppm)
        x0 = max(0, cx - int(rx * ppm * 2.2)); x1 = min(w, cx + int(rx * ppm * 2.2))
        z0 = max(0, cz - int(rz * ppm * 2.2)); z1 = min(h, cz + int(rz * ppm * 2.2))
        if x1 <= x0 or z1 <= z0:
            continue
        tmp = np.zeros((z1 - z0, x1 - x0), np.float32)
        cv2.ellipse(tmp, (cx - x0, cz - z0), (max(1, int(rx * ppm)), max(1, int(rz * ppm))), 0, 0, 360, a, -1, cv2.LINE_AA)
        tmp = cv2.GaussianBlur(tmp, (0, 0), 0.11 * ppm)
        sh[z0:z1, x0:x1] = np.maximum(sh[z0:z1, x0:x1], tmp)
    out = base.astype(np.float32) * (1 - sh[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)


def _wainscot_walls(scene, rect, ymax, lower=PALETTE["wall_green"], upper=PALETTE["wall_cream"], split=1.25, skip=()):
    xmin, xmax, zmin, zmax = rect
    walls = {
        "back":  ((xmin, 0, zmin), (xmax, 0, zmin)),   # z = zmin, menghadap +z
        "right": ((xmax, 0, zmin), (xmax, 0, zmax)),   # x = xmax, menghadap -x
        "front": ((xmax, 0, zmax), (xmin, 0, zmax)),   # z = zmax, menghadap -z
        "left":  ((xmin, 0, zmax), (xmin, 0, zmin)),   # x = xmin, menghadap +x
    }
    for name, (a, b) in walls.items():
        if name in skip:
            continue
        scene.add_env_wall(a, b, 0.0, split, lower, nx=6, ny=8)
        scene.add_env_wall(a, b, split, ymax, upper, nx=6, ny=10)
        # list pembatas hijau/krem
        d = np.asarray(b, np.float32) - np.asarray(a, np.float32)
    # langit-langit
    scene.add_env_poly([(xmin, ymax, zmax), (xmax, ymax, zmax), (xmax, ymax, zmin), (xmin, ymax, zmin)], (246, 242, 232), normal=(0, -1, 0))


def _wall_deco(scene, name, rect, pos_along, y, w, h, tex, depth=0.012):
    """Tempel tekstur pada dinding 'name'. pos_along = koordinat sepanjang dinding (x untuk back/front, z untuk left/right)."""
    xmin, xmax, zmin, zmax = rect
    hw, hh = w * 0.5, h * 0.5
    if name == "back":
        z = zmin + depth
        pts = [(pos_along - hw, y - hh, z), (pos_along + hw, y - hh, z), (pos_along + hw, y + hh, z), (pos_along - hw, y + hh, z)]
    elif name == "front":
        z = zmax - depth
        pts = [(pos_along + hw, y - hh, z), (pos_along - hw, y - hh, z), (pos_along - hw, y + hh, z), (pos_along + hw, y + hh, z)]
    elif name == "left":
        x = xmin + depth
        pts = [(x, y - hh, pos_along + hw), (x, y - hh, pos_along - hw), (x, y + hh, pos_along - hw), (x, y + hh, pos_along + hw)]
    else:
        x = xmax - depth
        pts = [(x, y - hh, pos_along - hw), (x, y - hh, pos_along + hw), (x, y + hh, pos_along + hw), (x, y + hh, pos_along - hw)]
    return scene.add(quad(*pts), (255, 255, 255), tex=tex, double=True, ao=False, oid=scene.new_group())


def _louver_window(scene, name, rect, pos_along, y=1.95, w=1.3, h=1.15):
    """Jendela berlouvre + kaca biru langit + bingkai (3D, bukan datar)."""
    xmin, xmax, zmin, zmax = rect
    hw, hh = w * 0.5, h * 0.5
    frame = (245, 241, 230)
    if name in ("back", "front"):
        zc = zmin + 0.03 if name == "back" else zmax - 0.03
        sgn = 1 if name == "back" else -1
        sky = quad((pos_along - hw, y - hh, zc), (pos_along + hw, y - hh, zc), (pos_along + hw, y + hh, zc), (pos_along - hw, y + hh, zc))
        if name == "front":
            sky = quad((pos_along + hw, y - hh, zc), (pos_along - hw, y - hh, zc), (pos_along - hw, y + hh, zc), (pos_along + hw, y + hh, zc))
        scene.add(sky, (176, 218, 238), unlit=True, double=True, oid=scene.new_group())
        for ix in (-1, 1):
            scene.add(RB((0.06, h + 0.06, 0.07), 0.015, 1).transformed(t=(pos_along + ix * (hw + 0.0), y, zc + sgn * 0.02)), frame, oid=scene.new_group())
        for iy in (-1, 1):
            scene.add(RB((w + 0.06, 0.06, 0.07), 0.015, 1).transformed(t=(pos_along, y + iy * (hh + 0.0), zc + sgn * 0.02)), frame, oid=scene.new_group())
        n = 6
        for i in range(n):
            yy = y - hh + (i + 0.5) * h / n
            scene.add(RB((w - 0.02, 0.028, 0.12), 0.008, 1).transformed(R=rot_matrix(rx=-0.5 * sgn), t=(pos_along, yy, zc + sgn * 0.045)), (205, 228, 238), spec=0.3, oid=scene.new_group())
    else:
        xc = xmin + 0.03 if name == "left" else xmax - 0.03
        sgn = 1 if name == "left" else -1
        a, b = (pos_along + hw, pos_along - hw) if name == "left" else (pos_along - hw, pos_along + hw)
        sky = quad((xc, y - hh, a), (xc, y - hh, b), (xc, y + hh, b), (xc, y + hh, a))
        scene.add(sky, (176, 218, 238), unlit=True, double=True, oid=scene.new_group())
        for iz in (-1, 1):
            scene.add(RB((0.07, h + 0.06, 0.06), 0.015, 1).transformed(t=(xc + sgn * 0.02, y, pos_along + iz * hw)), frame, oid=scene.new_group())
        for iy in (-1, 1):
            scene.add(RB((0.07, 0.06, w + 0.06), 0.015, 1).transformed(t=(xc + sgn * 0.02, y + iy * hh, pos_along)), frame, oid=scene.new_group())
        n = 6
        for i in range(n):
            yy = y - hh + (i + 0.5) * h / n
            scene.add(RB((0.12, 0.028, w - 0.02), 0.008, 1).transformed(R=rot_matrix(rz=0.5 * sgn), t=(xc + sgn * 0.045, yy, pos_along)), (205, 228, 238), spec=0.3, oid=scene.new_group())


def _occluded(cam, target, pos, radius):
    """Apakah objek di 'pos' menghalangi garis pandang kamera->target (bidang XZ + tinggi)?"""
    if cam is None:
        return False
    c = np.array([cam[0], cam[2]], np.float32)
    t = np.array([target[0], target[2]], np.float32)
    p = np.array([pos[0], pos[2]], np.float32)
    d = t - c
    L2 = float(d @ d)
    if L2 < 1e-6:
        return False
    if float(np.linalg.norm(p - t)) < 0.95:      # objek di sekitar subjek tidak disembunyikan
        return False
    s = float((p - c) @ d) / L2
    if s < 0.02 or s > 0.98:
        return False
    q = c + d * s
    return float(np.linalg.norm(p - q)) < radius


# ---------------------------------------------------------------------------
# Koridor
# ---------------------------------------------------------------------------
CORR = dict(xmin=-4.6, xmax=4.6, zmin=-1.6, zmax=7.5, ymax=3.5)


def build_corridor(frame=0, characters_xz=()):
    sc = Scene(room=CORR, bg=(178, 214, 232))
    r = CORR
    rect = (r["xmin"], r["xmax"], r["zmin"], r["zmax"])
    shadows = [(x, z, 0.30, 0.24, 0.55) for (x, z) in characters_xz]
    tex = _get_floor("corr", rect, 150, 0.9, (236, 224, 196), (224, 211, 181), (200, 186, 154), shadows)
    sc.set_floor(rect, tex, None)
    _wainscot_walls(sc, rect, r["ymax"], split=1.22)
    zb = r["zmin"]
    # list dinding krem (chair rail)
    sc.add(RB((9.2, 0.06, 0.05), 0.015, 1).transformed(t=(0, 1.24, zb + 0.03)), (250, 246, 234), oid=sc.new_group())
    sc.add(RB((9.2, 0.10, 0.04), 0.012, 1).transformed(t=(0, 0.05, zb + 0.025)), (232, 226, 210), oid=sc.new_group())
    # pintu RUANG BK (kiri) dan RUANG 9 (kanan)
    for dx, label in ((-1.55, "RUANG BK"), (1.55, "RUANG 9")):
        g = sc.new_group()
        sc.add(RB((1.30, 2.30, 0.10), 0.02, 1).transformed(t=(dx, 1.15, zb + 0.06)), (246, 242, 232), oid=g)
        sc.add(RB((1.08, 2.14, 0.08), 0.02, 1).transformed(t=(dx, 1.09, zb + 0.10)), PALETTE["door_wood"], spec=0.10, oid=sc.new_group())
        # panel pintu
        for py in (1.55, 0.62):
            sc.add(RB((0.78, 0.62 if py > 1 else 0.70, 0.03), 0.015, 1).transformed(t=(dx, py, zb + 0.15)), (128, 82, 46), oid=sc.new_group())
        sc.add(RB((0.30, 0.34, 0.025), 0.01, 1).transformed(t=(dx, 1.62, zb + 0.152)), (196, 220, 232), spec=0.5, oid=sc.new_group())
        sc.add(sphere((dx + 0.40, 1.02, zb + 0.16), (0.04, 0.04, 0.04), 6, 8), (225, 190, 85), spec=0.6)
        _wall_deco(sc, "back", rect, dx, 2.52, 0.92, 0.28, T.make_sign_tex(label), depth=0.05)
    _wall_deco(sc, "back", rect, 0.0, 2.80, 0.62, 0.62, T.make_clock_tex(7, 30, frame // 30), depth=0.04)
    _wall_deco(sc, "back", rect, 0.0, 1.62, 0.70, 0.92, T.make_poster_tex(), depth=0.03)
    _wall_deco(sc, "back", rect, 3.35, 1.80, 1.40, 0.95, T.make_bulletin_tex(), depth=0.03)
    # jendela berlouvre di dinding belakang kiri dan dinding kanan
    _louver_window(sc, "back", rect, -3.5, y=1.9, w=1.3, h=1.2)
    _louver_window(sc, "back", rect, 4.0, y=1.9, w=0.0001, h=0.0001) if False else None
    # bangku, tempat sampah, pemadam api, lampu
    _box(sc, (-3.0, 0.27, zb + 0.5), (1.3, 0.07, 0.42), (150, 104, 62), r=0.025, spec=0.1)
    for lx in (-3.5, -2.5):
        _box(sc, (lx, 0.12, zb + 0.5), (0.07, 0.24, 0.36), METAL, r=0.02, k=1)
    sc.add(cylinder((2.55, 0.0, zb + 0.55), (2.55, 0.58, zb + 0.55), 0.20, seg=14), (66, 132, 98), spec=0.2, oid=sc.new_group())
    sc.add(cylinder((2.55, 0.58, zb + 0.55), (2.55, 0.60, zb + 0.55), 0.21, seg=14), (50, 100, 76), oid=sc.new_group())
    sc.add(cylinder((4.1, 0.55, zb + 0.15), (4.1, 1.05, zb + 0.15), 0.07, seg=10), (214, 52, 48), spec=0.4, oid=sc.new_group())
    for lx in (-2.5, 0.0, 2.5):
        sc.add(RB((1.2, 0.05, 0.28), 0.02, 1).transformed(t=(lx, r["ymax"] - 0.04, 1.0)), (255, 252, 240), unlit=True, oid=sc.new_group())
    return sc, rect


# ---------------------------------------------------------------------------
# Kelas
# ---------------------------------------------------------------------------
CLASS = dict(xmin=-3.8, xmax=3.8, zmin=-3.6, zmax=3.2, ymax=3.5)
ROWS_Z = (1.55, -0.30, -2.15)        # z meja per baris (depan, tengah=Raka, belakang)
COLS_X = (-1.60, 0.0, 1.35)
BG_STUDENTS = {
    (-1.60, 1.55): ("siswa_f", (232, 178, 122), (245, 245, 240), True),
    (0.0, 1.55):   ("siswa_m", (200, 138, 82), (24, 24, 26), False),
    (1.35, 1.55):  ("siswa_f", (217, 154, 91), (40, 80, 120), True),
    (-1.60, -0.30): ("siswa_m", (232, 178, 122), (60, 40, 25), False),
    (-1.60, -2.15): ("siswa_f", (200, 138, 82), (245, 245, 240), True),
    (0.0, -2.15):   ("siswa_m", (217, 154, 91), (24, 24, 26), False),
    (1.35, -2.15):  ("siswa_f", (232, 178, 122), (156, 74, 47), True),
}


def build_classroom(frame=0, laugh=False, views=None, extra_shadows=(), near_only=False):
    """Kelas lengkap. 'cam'/'target' dipakai untuk menyembunyikan murid/meja latar yang menghalangi pandangan."""
    sc = Scene(room=CLASS, bg=(180, 214, 232))
    r = CLASS
    rect = (r["xmin"], r["xmax"], r["zmin"], r["zmax"])
    shadows = []
    for (cx, cz) in [(c, z) for c in COLS_X for z in ROWS_Z]:
        shadows.append((cx, cz - 0.15, 0.62, 0.55, 0.40))
    shadows += list(extra_shadows)
    sc.set_floor(rect, _get_floor("class", rect, 120, 0.95, (236, 224, 196), (225, 212, 182), (200, 186, 154), shadows), None)
    _wainscot_walls(sc, rect, r["ymax"], split=1.20)

    # papan tulis (dinding depan, menghadap -z) + bingkai
    bb = sc.new_group()
    sc.add(RB((3.20, 1.55, 0.06), 0.02, 1).transformed(t=(0.0, 1.95, r["zmax"] - 0.04)), PALETTE["board_frame"], oid=bb)
    _wall_deco(sc, "front", rect, 0.0, 1.95, 2.98, 1.34, T.make_blackboard_tex(), depth=0.085)
    sc.add(RB((2.9, 0.04, 0.10), 0.01, 1).transformed(t=(0.0, 1.22, r["zmax"] - 0.10)), (230, 225, 210), oid=sc.new_group())
    _wall_deco(sc, "front", rect, -2.7, 2.2, 0.55, 0.55, T.make_clock_tex(7, 30, frame // 30), depth=0.03)
    # jendela di dinding kiri + kanan
    for wz in (-1.2, 1.3):
        _louver_window(sc, "left", rect, wz, y=2.0, w=1.3, h=1.2)
    _wall_deco(sc, "right", rect, 0.6, 1.9, 0.9, 1.15, T.make_poster_tex(), depth=0.03)
    _wall_deco(sc, "right", rect, -1.4, 1.9, 1.5, 1.0, T.make_bulletin_tex(), depth=0.03)
    # pintu kelas (dinding kiri, dekat depan)
    sc.add(RB((0.10, 2.2, 1.05), 0.02, 1).transformed(t=(r["xmin"] + 0.07, 1.10, 2.35)), (246, 242, 232), oid=sc.new_group())
    sc.add(RB((0.08, 2.08, 0.90), 0.02, 1).transformed(t=(r["xmin"] + 0.11, 1.04, 2.35)), PALETTE["door_wood"], spec=0.1, oid=sc.new_group())
    # lampu panel + kipas langit-langit
    for lx in (-1.6, 1.4):
        for lz in (-1.5, 1.2):
            sc.add(RB((1.2, 0.05, 0.28), 0.02, 1).transformed(t=(lx, r["ymax"] - 0.04, lz)), (255, 252, 240), unlit=True, oid=sc.new_group())
    fan_rot = frame * 0.20
    fx, fz, fy = 0.0, 0.2, r["ymax"] - 0.02
    sc.add(cylinder((fx, fy, fz), (fx, fy - 0.30, fz), 0.03, seg=8), (90, 95, 100), oid=sc.new_group())
    sc.add(cylinder((fx, fy - 0.30, fz), (fx, fy - 0.38, fz), 0.11, seg=12), (210, 214, 218), spec=0.3, oid=sc.new_group())
    gf = sc.new_group()
    for k in range(3):
        a = fan_rot + k * 2 * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        sc.add(RB((0.70, 0.022, 0.15), 0.01, 1).transformed(R=rot_matrix(ry=-a), t=(fx + c * 0.46, fy - 0.36, fz + s * 0.46)), (232, 230, 222), spec=0.15, oid=gf)
    # meja guru + barang
    td = sc.new_group()
    _box(sc, (2.1, 0.72, 2.4), (1.40, 0.06, 0.70), WOOD, r=0.025, oid=td, spec=0.1)
    _box(sc, (2.1, 0.36, 2.4), (1.30, 0.66, 0.62), (170, 118, 70), r=0.04, oid=td)
    _box(sc, (1.7, 0.80, 2.4), (0.34, 0.09, 0.26), (60, 110, 180), r=0.015, k=1)
    _box(sc, (2.55, 0.83, 2.45), (0.12, 0.14, 0.12), (214, 90, 70), r=0.04, k=1)
    # rak buku & tempat sampah
    _box(sc, (3.55, 0.85, -1.5), (0.40, 1.7, 1.8), (170, 118, 70), r=0.03, spec=0.08)
    for i in range(3):
        _box(sc, (3.32, 0.45 + i * 0.5, -1.5), (0.04, 0.34, 1.6), (210, 190, 150), r=0.01, k=1)
    sc.add(cylinder((3.3, 0.0, 2.6), (3.3, 0.5, 2.6), 0.20, seg=12), (66, 132, 98), spec=0.2, oid=sc.new_group())

    # meja + murid latar (otomatis disembunyikan bila menghalangi kamera)
    for z in ROWS_Z:
        for x in COLS_X:
            is_main = (abs(z - (-0.30)) < 1e-3 and (abs(x) < 1e-3 or abs(x - 1.35) < 1e-3))
            if is_main:
                continue
            if views:
                hide = False
                for (vc, vt) in views:
                    # objek terlalu dekat kamera -> jadi blob besar di depan lensa: sembunyikan
                    if math.hypot(vc[0] - x, vc[2] - (z - 0.3)) < (2.3 if near_only else 1.55) and abs(vc[2] - (z - 0.3)) < 2.4 and \
                            math.hypot(vt[0] - x, vt[2] - (z - 0.45)) > 0.95:
                        hide = True
                        break
                    if near_only:
                        continue
                    if _occluded(vc, vt, (x, 0, z - 0.2), 0.80) or _occluded(vc, vt, (x, 0, z - 0.45), 0.60):
                        hide = True
                        break
                if hide:
                    continue
            build_desk_and_chair(sc, x, z, paper="answers", owner="furn")
            spec = BG_STUDENTS.get((x, z))
            if spec:
                role, skin, hair, hij = spec
                add_character(sc, (x, 0.0, z - 0.45), role=role, pose=("laugh" if laugh else "sit_write"),
                              expr=("laugh" if laugh else "neutral"), frame=frame, skin=skin, hair=hair, hijab=hij,
                              seed=200 + int(x * 10 + z * 7), lod=1,
                              yaw=((0.35 if x < 0 else -0.35) if laugh else 0.0))
    return sc, rect


# ---------------------------------------------------------------------------
# Kamar tidur (flashback)
# ---------------------------------------------------------------------------
ROOM_BED = dict(xmin=-2.8, xmax=2.4, zmin=-2.3, zmax=3.0, ymax=3.0)


def build_bedroom(frame=0):
    sc = Scene(room=ROOM_BED, bg=(150, 160, 185), key_i=0.50, amb_i=0.74)
    r = ROOM_BED
    rect = (r["xmin"], r["xmax"], r["zmin"], r["zmax"])
    sc.set_floor(rect, _get_floor("bed", rect, 110, 0.8, (176, 160, 138), (166, 150, 128), (140, 126, 106), [(-0.3, -0.8, 0.95, 1.25, 0.5), (1.2, -1.3, 0.55, 0.45, 0.4)]), None)
    _wainscot_walls(sc, rect, r["ymax"], lower=(176, 186, 214), upper=(200, 208, 230), split=0.9)
    # jendela dengan bulan (dinding kiri)
    wy, wz = 1.9, -0.6
    sc.add(RB((0.08, 1.30, 1.20), 0.02, 1).transformed(t=(r["xmin"] + 0.05, wy, wz)), (230, 232, 240), oid=sc.new_group())
    sc.add(quad((r["xmin"] + 0.10, wy - 0.55, wz + 0.5), (r["xmin"] + 0.10, wy - 0.55, wz - 0.5), (r["xmin"] + 0.10, wy + 0.55, wz - 0.5), (r["xmin"] + 0.10, wy + 0.55, wz + 0.5)),
           (28, 36, 70), unlit=True, double=True, oid=sc.new_group())
    sc.add(sphere((r["xmin"] + 0.12, wy + 0.18, wz - 0.1), (0.04, 0.16, 0.16), 8, 12), (255, 248, 210), unlit=True, oid=sc.new_group())
    sc.add(sphere((r["xmin"] + 0.12, wy + 0.22, wz - 0.02), (0.05, 0.14, 0.14), 8, 12), (28, 36, 70), unlit=True, oid=sc.new_group())
    sc.add(RB((0.04, 1.2, 0.05), 0.01, 1).transformed(t=(r["xmin"] + 0.11, wy, wz)), (230, 232, 240), oid=sc.new_group())
    _wall_deco(sc, "back", rect, 0.4, 2.2, 0.55, 0.55, T.make_clock_tex(23, 30, frame // 30), depth=0.04)
    # tempat tidur
    gb = sc.new_group()
    _box(sc, (-0.3, 0.22, -0.55), (1.50, 0.34, 2.15), PALETTE["door_wood"], r=0.05, oid=gb, spec=0.1)
    _box(sc, (-0.3, 0.48, -0.55), (1.42, 0.20, 2.05), PALETTE["bed_sheet"], r=0.08, k=3, spec=0.05)
    _box(sc, (-0.3, 0.52, -0.35), (1.46, 0.10, 1.35), (70, 108, 160), r=0.05, k=2)       # selimut
    _box(sc, (-0.3, 0.70, -1.36), (0.80, 0.16, 0.42), PALETTE["pillow"], r=0.07, k=3, spec=0.05)
    _box(sc, (-0.3, 0.95, -1.62), (1.50, 0.95, 0.10), PALETTE["door_wood"], r=0.04, oid=gb)
    # meja belajar + buku tertutup + lampu
    gd = sc.new_group()
    _box(sc, (1.35, 0.76, -1.5), (0.90, 0.05, 0.60), WOOD, r=0.02, oid=gd, spec=0.1)
    for lx in (-0.40, 0.40):
        for lz in (-0.25, 0.25):
            sc.add(cylinder((1.35 + lx, 0.0, -1.5 + lz), (1.35 + lx, 0.74, -1.5 + lz), 0.03, seg=8), METAL)
    _box(sc, (1.2, 0.81, -1.5), (0.34, 0.07, 0.44), (60, 110, 180), r=0.02, k=2, spec=0.1)
    sc.add(cylinder((1.62, 0.78, -1.62), (1.62, 1.12, -1.55), 0.015, seg=6), (80, 85, 90))
    sc.add(rounded_box((0.22, 0.14, 0.22), 0.05, 2).transformed(t=(1.62, 1.18, -1.52)), (255, 226, 140), emissive=0.5, oid=sc.new_group())
    # rak & poster
    _box(sc, (-2.45, 0.7, 1.2), (0.40, 1.4, 0.9), (170, 118, 70), r=0.03)
    # tas sekolah
    _box(sc, (1.7, 0.2, 0.2), (0.34, 0.40, 0.24), (52, 82, 130), r=0.06, k=2)
    return sc, rect
