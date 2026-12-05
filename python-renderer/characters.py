# -*- coding: utf-8 -*-
"""
characters.py — karakter 3D bergaya mainan/clay (v3)

* Semua bagian memakai mesh MEMBULAT dengan normal halus (bukan kotak tajam).
* Rig sederhana bersendi: pelvis, torso, leher, kepala, bahu, siku (IK 2-tulang), pinggul, lutut.
* Wajah ditempel pada mesh kepala (UV) sehingga tidak "mengambang" / tembus.
* Rambut/hijab satu massa (satu outline group), diberi offset keluar dari kepala.
* Kontak: pantat tepat di atas dudukan, tangan di atas permukaan meja, tanpa tembus.
"""
import math
import numpy as np
from engine3d import (rounded_box, capsule, sphere, cylinder, rot_matrix, norm)
from config import PALETTE
import textures as T

_RB = {}


def RB(size, r, k=2, faces=None):
    key = (tuple(round(float(s), 4) for s in size), round(float(r), 4), k, faces)
    m = _RB.get(key)
    if m is None:
        if faces is None:
            m = rounded_box(size, r, k)
        else:
            m = rounded_box(size, r, k, faces=faces)
        _RB[key] = m
    return m


def mulberry32(seed: int):
    state = seed & 0xFFFFFFFF

    def rand():
        nonlocal state
        state = (state + 0x6D2B79F5) & 0xFFFFFFFF
        t = state
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
    return rand


def two_bone_ik(root, target, l1, l2, pole):
    """Posisi sendi tengah (siku/lutut) untuk rantai root->mid->tujuan. Panjang tulang konstan."""
    root = np.asarray(root, np.float32)
    target = np.asarray(target, np.float32)
    d = target - root
    dist = float(np.linalg.norm(d))
    dist = min(max(dist, abs(l1 - l2) + 1e-3), l1 + l2 - 1e-3)
    dirn = norm(d)
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    pole = np.asarray(pole, np.float32)
    pdir = pole - dirn * float(np.dot(pole, dirn))
    pdir = norm(pdir) if np.linalg.norm(pdir) > 1e-5 else np.array([0, 1, 0], np.float32)
    mid = root + dirn * a + pdir * h
    tgt = root + dirn * dist
    return mid, tgt


ROLES = {
    "raka": dict(skin=PALETTE["skin"], shirt=PALETTE["shirt_white"], pants=PALETTE["pants_gray"],
                 hair=PALETTE["hair_black"], style="swoosh", glasses=False, hijab=False,
                 tag="RAKA", badge=True, blazer=False),
    "teman": dict(skin=PALETTE["skin_3"], shirt=PALETTE["shirt_white"], pants=PALETTE["pants_gray"],
                  hair=PALETTE["friend_hair"], style="side", glasses=True, hijab=False,
                  tag="ANDI", badge=True, blazer=False),
    "guru": dict(skin=PALETTE["skin"], shirt=PALETTE["teacher_blazer"], pants=(38, 42, 48),
                 hair=PALETTE["teacher_hijab"], style="hijab", glasses=True, hijab=True,
                 tag=None, badge=False, blazer=True),
    "siswa_m": dict(skin=PALETTE["skin_2"], shirt=PALETTE["shirt_white"], pants=PALETTE["pants_gray"],
                    hair=(40, 30, 24), style="short", glasses=False, hijab=False, tag=None, badge=True, blazer=False),
    "siswa_f": dict(skin=PALETTE["skin_3"], shirt=PALETTE["shirt_white"], pants=PALETTE["pants_gray"],
                    hair=PALETTE["girl_hijab"], style="hijab", glasses=False, hijab=True, tag=None, badge=True, blazer=False),
}

SHOE = (30, 30, 34)
COLLAR = (244, 244, 238)

# konstanta tubuh
HIP_STAND_Y = 0.59
HIP_SIT_Y = 0.53
L_LEG = 0.26
L_ARM = 0.19
TORSO_H = 0.46


def add_character(scene, pos, yaw=0.0, role="raka", pose="stand", expr="neutral", frame=0,
                  look=(0.0, 0.0), head_yaw=0.0, head_pitch=0.0, mouth=0.0, walk=0.0, seed=101,
                  skin=None, hair=None, hijab=None, lod=2, pitch=0.0, jitter=0.0, tilt_back=0.0,
                  sleeve_override=None):
    """Tambahkan satu karakter ke scene. pos = titik di lantai tepat di bawah pinggul (x, y, z)."""
    cfg = dict(ROLES[role])
    if skin is not None:
        cfg["skin"] = skin
    if hair is not None:
        cfg["hair"] = hair
    if hijab is not None:
        cfg["hijab"] = hijab
        if hijab:
            cfg["style"] = "hijab"
    skin_c, shirt_c, pants_c, hair_c = cfg["skin"], cfg["shirt"], cfg["pants"], cfg["hair"]
    seated = pose.startswith("sit") or pose in ("laugh",)
    k_big = 3 if lod >= 2 else 2
    k_small = 2 if lod >= 2 else 1

    R = rot_matrix(rx=pitch, ry=yaw)
    base = np.asarray(pos, np.float32)

    # animasi halus (tanpa noise acak per-frame)
    rng = mulberry32(seed + (frame // 96) * 37)
    blink_at = int(rng() * 70) + 12
    blink = (frame % 96) in (blink_at, blink_at + 1, blink_at + 2, blink_at + 3)
    breath = math.sin(frame * 0.085 + seed) * 0.006
    sway = math.sin(frame * 0.031 + seed * 1.7) * 0.012
    jx = math.sin(frame * 1.9 + seed) * jitter

    def W(p):
        return R @ np.asarray(p, np.float32) + base

    def put(mesh, center, Rl=None, color=skin_c, spec=0.0, oid=None, tex=None, **kw):
        Rm = R if Rl is None else (R @ Rl)
        m = mesh.transformed(R=Rm, t=W(center))
        return scene.add(m, color, spec=spec, tex=tex, **kw)

    hip_y = HIP_SIT_Y if seated else HIP_STAND_Y
    if pose == "walk":
        hip_y += abs(math.sin(walk)) * 0.025

    # ---- kaki ------------------------------------------------------------
    pelvis_c = (0.0 + jx, hip_y + 0.02, 0.0)
    g_legs = scene.new_group()
    g_shoes = scene.new_group()
    if not seated:
        for sx in (-1, 1):
            ph = walk + (0.0 if sx < 0 else math.pi)
            swing = math.sin(ph) * 0.17 if pose == "walk" else 0.0
            lift = max(0.0, math.cos(ph)) * 0.07 if pose == "walk" else 0.0
            hip = (sx * 0.105, hip_y, 0.0)
            ank = (sx * 0.105, 0.09 + lift, swing)
            knee, ank2 = two_bone_ik(hip, ank, L_LEG, L_LEG, (0, 0.0, 1.0))
            scene.add(capsule(W(hip), W(knee), 0.080, 0.072, seg=8, rings=2), pants_c, oid=g_legs)
            scene.add(capsule(W(knee), W(ank2), 0.072, 0.064, seg=8, rings=2), pants_c, oid=g_legs)
            put(RB((0.15, 0.09, 0.27), 0.04, k_small), (sx * 0.105, 0.045 + lift, swing + 0.055), color=SHOE, spec=0.18, oid=None)
    else:
        for sx in (-1, 1):
            hip = (sx * 0.105, hip_y, 0.0)
            knee = (sx * 0.105, hip_y, 0.28)
            ank = (sx * 0.105, 0.10, 0.31)
            scene.add(capsule(W(hip), W(knee), 0.078, 0.072, seg=8, rings=2), pants_c, oid=g_legs)
            scene.add(capsule(W(knee), W(ank), 0.070, 0.062, seg=8, rings=2), pants_c, oid=g_legs)
            put(RB((0.15, 0.09, 0.27), 0.04, k_small), (sx * 0.105, 0.045, 0.37), color=SHOE, spec=0.18)

    # ---- pelvis + torso ---------------------------------------------------
    put(RB((0.40, 0.17, 0.25), 0.07, k_small), pelvis_c, color=pants_c)
    torso_y = hip_y + 0.255 + breath
    if tilt_back:
        pass
    torso_c = (jx, torso_y, 0.0)
    put(RB((0.43, TORSO_H, 0.26), 0.075, k_big), torso_c, color=shirt_c, spec=0.06)
    tz = 0.13 + 0.004
    if cfg["blazer"]:
        # inner blouse + lapel
        put(RB((0.10, 0.30, 0.02), 0.008, 1), (jx, torso_y + 0.06, tz + 0.0), color=(236, 236, 230), ao=False)
        put(RB((0.10, 0.30, 0.025), 0.01, 1), (jx - 0.075, torso_y + 0.05, tz), Rl=rot_matrix(rz=0.22), color=(34, 54, 72), ao=False)
        put(RB((0.10, 0.30, 0.025), 0.01, 1), (jx + 0.075, torso_y + 0.05, tz), Rl=rot_matrix(rz=-0.22), color=(34, 54, 72), ao=False)
        # kancing
        put(sphere((0, 0, 0), (0.014, 0.014, 0.01), 4, 6), (jx, torso_y - 0.07, tz + 0.01), color=(210, 190, 120), spec=0.5)
    else:
        # kerah putih
        put(RB((0.26, 0.07, 0.20), 0.03, 2), (jx, torso_y + TORSO_H * 0.5 - 0.005, 0.01), color=COLLAR)
        if cfg["badge"]:
            put(_quad_xy(0.075, 0.09), (jx + 0.095, torso_y + 0.07, tz), color=(255, 255, 255), tex=T.make_badge_tex(), double=True, ao=False, outline=False)
        if cfg["tag"]:
            put(_quad_xy(0.115, 0.042), (jx - 0.088, torso_y + 0.075, tz), color=(255, 255, 255), tex=T.make_nametag_tex(cfg["tag"]), double=True, ao=False, outline=False)

    # leher
    put(cylinder((0, 0, 0), (0, 0.10, 0), 0.075, seg=8), (jx, torso_y + TORSO_H * 0.5 - 0.03, 0.0), color=skin_c)

    # ---- lengan --------------------------------------------------------------
    sh_y = torso_y + 0.155
    sleeve_short = not cfg["blazer"] if sleeve_override is None else sleeve_override
    g_arm = scene.new_group()
    for sx in (-1, 1):
        shoulder = (sx * 0.255 + jx, sh_y, 0.0)
        hand, pole = _arm_target(pose, sx, frame, torso_y, sh_y, expr, walk, hip_y)
        elbow, hand2 = two_bone_ik(shoulder, hand, L_ARM, L_ARM, pole)
        # bahu bulat
        put(sphere((0, 0, 0), (0.075, 0.075, 0.075), 6, 10), shoulder, color=shirt_c)
        up_c = shirt_c
        fo_c = skin_c if sleeve_short else shirt_c
        scene.add(capsule(W(shoulder), W(elbow), 0.064, 0.054, seg=8, rings=2), up_c, oid=g_arm)
        scene.add(capsule(W(elbow), W(hand2), 0.060, 0.050, seg=8, rings=2), fo_c, oid=g_arm)
        # tangan "mitten" (satu group dengan lengan -> tidak ada garis retak di sambungan)
        scene.add(sphere(W(hand2), (0.062, 0.058, 0.066), 6, 10), skin_c, spec=0.06, oid=g_arm)

    # ---- kepala --------------------------------------------------------------
    head_y = torso_y + TORSO_H * 0.5 + 0.30 + breath * 0.5
    head_c = np.array([jx + sway * 0.4, head_y, 0.0], np.float32)
    Rh = R @ rot_matrix(rx=head_pitch, ry=head_yaw + sway * 0.5)
    HW, HH, HD, HR = 0.62, 0.54, 0.52, 0.14

    def hput(mesh, local, color, Rl=None, **kw):
        Rm = Rh if Rl is None else (Rh @ Rl)
        t = R @ head_c + base + Rh @ np.asarray(local, np.float32)
        return scene.add(mesh.transformed(R=Rm, t=t), color, **kw)

    body = RB((HW, HH, HD), HR, k_big, faces=("+x", "-x", "+y", "-y", "-z"))
    hput(body, (0, 0, 0), skin_c, spec=0.12)
    face_patch = RB((HW, HH, HD), HR, k_big, faces=("+z",))
    tex = T.make_face_tex(skin_c, expr=expr, glasses=cfg["glasses"], look_dir=look, blink=blink, mouth_open=mouth)
    hput(face_patch, (0, 0, 0), skin_c, spec=0.12, tex=tex, oid=scene.last_oid)

    g_hair = scene.new_group()
    if cfg["style"] == "hijab":
        hc = hair_c
        hput(RB((0.74, 0.72, 0.62), 0.22, k_big), (0, 0.045, -0.07), hc, oid=g_hair, spec=0.04)
        # selempang kain di bahu
        put(RB((0.56, 0.17, 0.36), 0.07, 2), (jx, torso_y + TORSO_H * 0.5 - 0.01, 0.015), color=hc, oid=g_hair)
    elif cfg["style"] == "swoosh":
        hput(RB((0.68, 0.22, 0.58), 0.10, k_big), (0, 0.235, -0.03), hair_c, oid=g_hair, spec=0.15)
        hput(RB((0.66, 0.44, 0.16), 0.07, k_small), (0, 0.02, -0.25), hair_c, oid=g_hair, spec=0.12)
        hput(RB((0.07, 0.24, 0.42), 0.03, 1), (-0.325, 0.12, -0.03), hair_c, oid=g_hair)
        hput(RB((0.07, 0.24, 0.42), 0.03, 1), (0.325, 0.12, -0.03), hair_c, oid=g_hair)
        hput(RB((0.40, 0.085, 0.10), 0.035, k_small), (-0.06, 0.205, 0.255), hair_c, Rl=rot_matrix(rz=0.12), oid=g_hair, spec=0.15)
        hput(RB((0.22, 0.075, 0.10), 0.03, k_small), (0.17, 0.215, 0.245), hair_c, Rl=rot_matrix(rz=-0.18), oid=g_hair, spec=0.15)
    elif cfg["style"] == "side":
        hput(RB((0.66, 0.20, 0.56), 0.09, k_big), (0, 0.24, -0.03), hair_c, oid=g_hair, spec=0.12)
        hput(RB((0.64, 0.42, 0.15), 0.07, k_small), (0, 0.03, -0.25), hair_c, oid=g_hair)
        hput(RB((0.07, 0.22, 0.42), 0.03, 1), (-0.325, 0.13, -0.03), hair_c, oid=g_hair)
        hput(RB((0.07, 0.22, 0.42), 0.03, 1), (0.325, 0.13, -0.03), hair_c, oid=g_hair)
        hput(RB((0.34, 0.10, 0.10), 0.04, k_small), (0.12, 0.215, 0.26), hair_c, Rl=rot_matrix(rz=-0.28), oid=g_hair, spec=0.12)
    else:  # short
        hput(RB((0.66, 0.20, 0.56), 0.09, k_big), (0, 0.24, -0.03), hair_c, oid=g_hair)
        hput(RB((0.64, 0.40, 0.15), 0.07, k_small), (0, 0.03, -0.25), hair_c, oid=g_hair)
        hput(RB((0.07, 0.22, 0.42), 0.03, 1), (-0.325, 0.13, -0.03), hair_c, oid=g_hair)
        hput(RB((0.07, 0.22, 0.42), 0.03, 1), (0.325, 0.13, -0.03), hair_c, oid=g_hair)

    # kolider (untuk collision_check)
    scene.add_collider(role + "@%d" % seed, "torso", W(torso_c), (0.43, TORSO_H, 0.26), R)
    scene.add_collider(role + "@%d" % seed, "head", R @ head_c + base, (HW, HH, HD), Rh)
    scene.add_collider(role + "@%d" % seed, "pelvis", W(pelvis_c), (0.40, 0.17, 0.25), R)
    return dict(head=R @ head_c + base, torso=W(torso_c), hip=W((0, hip_y, 0)))


def _quad_xy(w, h):
    from engine3d import quad
    hw, hh = w * 0.5, h * 0.5
    return quad((-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0))


def _arm_target(pose, sx, frame, torso_y, sh_y, expr, walk, hip_y):
    """Target tangan (koordinat lokal karakter) + pole elbow."""
    out = (sx * 1.0, -0.2, -0.35)   # siku keluar-bawah-belakang
    if pose == "stand":
        return (sx * 0.31, sh_y - 0.34, 0.03), out
    if pose == "walk":
        sw = math.sin(walk + (math.pi if sx < 0 else 0.0)) * 0.14
        return (sx * 0.30, sh_y - 0.33, sw), (sx * 1.0, -0.2, -0.5)
    if pose in ("sit_write", "sit"):
        # tangan di atas meja (permukaan y=0.74, tangan r=0.056 -> y=0.80)
        wob = math.sin(frame * 0.5) * 0.018 if (pose == "sit_write" and sx > 0) else 0.0
        wob2 = math.cos(frame * 0.5) * 0.010 if (pose == "sit_write" and sx > 0) else 0.0
        if pose == "sit_write":
            tgt = (sx * 0.17 + wob, 0.805, 0.30 + wob2)
        else:
            tgt = (sx * 0.20, 0.805, 0.26)
        return tgt, (sx * 1.0, 0.1, -0.5)
    if pose == "sit_panic":
        shake = math.sin(frame * 1.7) * 0.006
        return (sx * 0.385 + shake, sh_y - 0.02, 0.17), (sx * 1.0, -0.3, -0.2)
    if pose == "sit_relax":
        return (sx * 0.15, sh_y + 0.36, -0.13), (sx * 1.0, 0.2, -0.3)
    if pose == "laugh":
        b = abs(math.sin(frame * 0.33)) * 0.025
        return (sx * 0.20, 0.805 + b, 0.27), (sx * 1.0, 0.1, -0.5)
    if pose == "hips":
        return (sx * 0.27, hip_y + 0.12, 0.07), (sx * 1.0, 0.0, -0.55)
    if pose == "point":
        if sx > 0:
            return (0.22, sh_y - 0.02, 0.36), (0.2, 1.0, 0.0)
        return (sx * 0.31, sh_y - 0.34, 0.03), out
    if pose == "papers":
        # memegang tumpukan kertas di depan perut
        return (sx * 0.17, sh_y - 0.20, 0.27), (sx * 1.0, -0.4, -0.2)
    return (sx * 0.31, sh_y - 0.34, 0.03), out
