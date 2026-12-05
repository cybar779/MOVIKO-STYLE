# -*- coding: utf-8 -*-
"""textures.py — tekstur prosedural (jam, papan nama, poster, papan tulis, kertas ujian, wajah)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from config import PALETTE, FONT_SUB, FONT_TITLE, FONT_BODY, FONT_SEMI

FONT_EXTRABOLD = FONT_SUB
FONT_BLACK = FONT_TITLE
FONT_BOLD = FONT_BODY
FONT_SEMIBOLD = FONT_SEMI



_TEX_CACHE = {}

def get_font(path, size):
    key = ("font", path, size)
    if key not in _TEX_CACHE:
        _TEX_CACHE[key] = ImageFont.truetype(path, size)
    return _TEX_CACHE[key]


def make_clock_tex(hour: int, minute: int, second: int = 0):
    key = ("clock", hour, minute, second % 60)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    s = 256
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([8, 8, s-8, s-8], fill=(250, 248, 242, 255), outline=(35, 35, 35, 255), width=12)
    cx, cy = s // 2, s // 2
    for i in range(12):
        ang = math.radians(i * 30 - 90)
        d.line([cx + math.cos(ang)*84, cy + math.sin(ang)*84,
                cx + math.cos(ang)*102, cy + math.sin(ang)*102], fill=(30, 30, 30, 255), width=5)
    hang = math.radians(((hour % 12) + minute / 60.0) * 30 - 90)
    d.line([cx, cy, cx + math.cos(hang)*54, cy + math.sin(hang)*54], fill=(25, 25, 25, 255), width=10)
    mang = math.radians(minute * 6 - 90)
    d.line([cx, cy, cx + math.cos(mang)*80, cy + math.sin(mang)*80], fill=(25, 25, 25, 255), width=7)
    sang = math.radians((second % 60) * 6 - 90)
    d.line([cx, cy, cx + math.cos(sang)*88, cy + math.sin(sang)*88], fill=(210, 45, 45, 255), width=3)
    d.ellipse([cx-7, cy-7, cx+7, cy+7], fill=(25, 25, 25, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_sign_tex(text: str, bg=(30, 74, 138), fg=(255, 255, 255), w=320, h=96, font_size=42):
    key = ("sign", text, bg, fg, w, h, font_size)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    img = Image.new("RGBA", (w, h), (*bg, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([3, 3, w-4, h-4], radius=12, outline=(245, 241, 230, 255), width=5)
    f = get_font(FONT_SUB, font_size)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((w - tw) / 2, (h - th) / 2 - 4), text, font=f, fill=(*fg, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_poster_tex():
    key = ("poster_nyontek",)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 360, 480
    img = Image.new("RGBA", (w, h), (250, 246, 236, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w-1, h-1], outline=(70, 60, 52, 255), width=6)
    d.rectangle([20, 4, 70, 20], fill=(210, 215, 220, 230))
    d.rectangle([w-70, 4, w-20, 20], fill=(210, 215, 220, 230))
    d.rectangle([20, 28, w-20, 82], fill=(30, 74, 138, 255))
    f1 = get_font(FONT_SUB, 26)
    d.text((54, 40), "TATA TERTIB UJIAN", font=f1, fill=(255, 255, 255, 255))
    f2 = get_font(FONT_SEMI, 19)
    y = 104
    for ln in ["1. Kerjakan soal sendiri.", "2. Dilarang membuka buku.", "3. Dilarang melirik teman.", "4. Ketahuan = Nilai NOL!"]:
        d.text((28, y), ln, font=f2, fill=(35, 35, 35, 255))
        y += 38
    d.rounded_rectangle([24, 285, w-24, 445], radius=14, fill=(229, 57, 53, 255))
    f3 = get_font(FONT_TITLE, 40)
    d.text((68, 312), "DILARANG", font=f3, fill=(255, 255, 255, 255))
    d.text((54, 368), "MENYONTEK!", font=f3, fill=(255, 217, 61, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_bulletin_tex():
    key = ("bulletin",)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 440, 300
    img = Image.new("RGBA", (w, h), (196, 154, 108, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w-1, h-1], outline=(110, 74, 42, 255), width=14)
    d.rectangle([24, 26, 190, 140], fill=(250, 248, 230, 255), outline=(180, 180, 170, 255), width=2)
    d.rectangle([215, 32, 405, 160], fill=(230, 245, 255, 255), outline=(170, 185, 200, 255), width=2)
    d.rectangle([42, 165, 260, 270], fill=(255, 242, 205, 255), outline=(190, 175, 140, 255), width=2)
    f = get_font(FONT_BODY, 18)
    d.text((38, 42), "JADWAL UTS", font=f, fill=(30, 74, 138, 255))
    d.text((230, 48), "PENGUMUMAN", font=f, fill=(195, 45, 45, 255))
    d.text((58, 182), "RUANG 9: LANTAI 2", font=f, fill=(40, 40, 40, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_blackboard_tex():
    key = ("blackboard",)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 640, 320
    img = Image.new("RGBA", (w, h), (38, 86, 60, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w-1, h-1], outline=(150, 102, 58, 255), width=14)
    f1 = get_font(FONT_SUB, 36)
    f2 = get_font(FONT_BODY, 24)
    d.text((92, 42), "UJIAN TENGAH SEMESTER", font=f1, fill=(245, 245, 235, 255))
    d.line([80, 92, w-80, 92], fill=(220, 220, 200, 180), width=3)
    d.text((135, 118), "WAKTU: 07.30 - 09.00 WIB", font=f2, fill=(235, 235, 220, 255))
    d.text((140, 165), "KERJAKAN SENDIRI-SENDIRI", font=f2, fill=(255, 217, 61, 255))
    d.text((175, 212), "DILARANG MENYONTEK!", font=f2, fill=(255, 130, 120, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_exam_paper_tex(mode="alien"):
    key = ("paper", mode)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 320, 420
    img = Image.new("RGBA", (w, h), (252, 250, 244, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w-1, h-1], outline=(180, 175, 165, 255), width=4)
    f_head = get_font(FONT_SUB, 22)
    f_body = get_font(FONT_BODY, 20)
    f_big = get_font(FONT_TITLE, 28)
    if mode == "alien":
        d.text((48, 22), "SOAL UJIAN - NO. 1", font=f_head, fill=(25, 25, 25, 255))
        d.line([24, 54, w-24, 54], fill=(40, 40, 40, 255), width=3)
        d.text((28, 72), "1. Hitunglah:", font=f_body, fill=(30, 30, 30, 255))
        d.text((34, 108), "Ω(Δ²) × ∑(φ) / ∞", font=f_big, fill=(195, 45, 45, 255))
        gx, gy = 48, 175
        d.ellipse([gx-14, gy-14, gx+14, gy+14], outline=(30, 74, 138, 255), width=4)
        d.line([gx-10, gy-10, gx+10, gy+10], fill=(30, 74, 138, 255), width=4)
        d.line([gx-10, gy+10, gx+10, gy-10], fill=(30, 74, 138, 255), width=4)
        gx2 = 104
        d.polygon([(gx2, gy-15), (gx2-15, gy+13), (gx2+15, gy+13)], outline=(30, 74, 138, 255))
        d.ellipse([gx2-5, gy-2, gx2+5, gy+8], fill=(195, 45, 45, 255))
        gx3 = 160
        d.rectangle([gx3-13, gy-13, gx3+13, gy+13], outline=(30, 74, 138, 255), width=4)
        d.ellipse([gx3-6, gy-6, gx3+6, gy+6], outline=(195, 45, 45, 255), width=3)
        d.text((192, 156), "≠ ???", font=f_big, fill=(30, 74, 138, 255))
        for yy in range(220, 380, 32):
            d.line([28, yy, w-28, yy], fill=(190, 195, 205, 255), width=2)
        d.text((34, 232), "JAWAB:  ???", font=f_big, fill=(210, 50, 50, 255))
    else:
        d.text((38, 22), "LEMBAR JAWABAN", font=f_head, fill=(25, 25, 25, 255))
        d.line([24, 54, w-24, 54], fill=(40, 40, 40, 255), width=3)
        y = 80
        for ans in ["1. B  (24.5)", "2. C  (42.0)", "3. A  (18.2)", "4. D  (90.0)", "5. B  (12.8)"]:
            d.text((36, y), ans, font=f_big, fill=(25, 85, 165, 255))
            y += 58
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_nametag_tex(name="RAKA"):
    key = ("nametag", name)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 160, 54
    img = Image.new("RGBA", (w, h), (22, 22, 22, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, w-3, h-3], radius=6, outline=(230, 230, 230, 255), width=2)
    f = get_font(FONT_SUB, 28)
    bbox = d.textbbox((0, 0), name, font=f)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    d.text(((w-tw)/2, (h-th)/2 - 3), name, font=f, fill=(255, 255, 255, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_badge_tex():
    key = ("badge",)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]
    w, h = 96, 112
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(10, 10), (w-10, 10), (w-10, 62), (w//2, h-10), (10, 62)]
    d.polygon(pts, fill=(30, 74, 138, 255), outline=(245, 241, 230, 255))
    cx, cy, r1, r2 = w//2, 50, 22, 9
    spts = []
    for i in range(10):
        ang = math.radians(i * 36 - 90)
        r = r1 if i % 2 == 0 else r2
        spts.append((cx + math.cos(ang)*r, cy + math.sin(ang)*r))
    d.polygon(spts, fill=(255, 217, 61, 255))
    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


def make_face_tex(skin_rgb, expr="neutral", glasses=False, look_dir=(0.0, 0.0), blink=False, mouth_open=0.0):
    """
    2x crisp face texture (512x448) with:
    - Eye gaze (dx, dy)
    - Seeded blinking
    - Lip-flap mouth_open (0.0 .. 1.0)
    - Smooth anti-aliased eyes, specular highlights, eyebrows, blush
    """
    ldx = round(look_dir[0], 1)
    ldy = round(look_dir[1], 1)
    mo = round(mouth_open, 1)
    key = ("face2", skin_rgb, expr, glasses, ldx, ldy, blink, mo)
    if key in _TEX_CACHE:
        return _TEX_CACHE[key]

    w, h = 512, 448
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Soft pink blush
    blush = (242, 150, 150, 135)
    d.ellipse([54, 268, 140, 316], fill=blush)
    d.ellipse([w-140, 268, w-54, 316], fill=blush)

    # Eyes
    lx = 152 + int(ldx * 16)
    rx = 360 + int(ldx * 16)
    ey = 208 + int(ldy * 12)
    ew, eh = 24, 36

    if expr == "sleep" or blink:
        d.arc([lx-30, ey-6, lx+30, ey+22], 0, 180, fill=(24, 24, 24, 255), width=10)
        d.arc([rx-30, ey-6, rx+30, ey+22], 0, 180, fill=(24, 24, 24, 255), width=10)
    elif expr == "smug":
        d.ellipse([lx-ew, ey-eh//2, lx+ew, ey+eh//2], fill=(22, 22, 22, 255))
        d.ellipse([rx-ew, ey-eh//2, rx+ew, ey+eh//2], fill=(22, 22, 22, 255))
        d.ellipse([lx-10, ey-6, lx+2, ey+6], fill=(255, 255, 255, 255))
        d.ellipse([rx-10, ey-6, rx+2, ey+6], fill=(255, 255, 255, 255))
    else:
        if expr == "shock":
            ew, eh = 30, 42
        d.ellipse([lx-ew, ey-eh, lx+ew, ey+eh], fill=(22, 22, 22, 255))
        d.ellipse([rx-ew, ey-eh, rx+ew, ey+eh], fill=(22, 22, 22, 255))
        d.ellipse([lx-12, ey-eh+8, lx+2, ey-eh+22], fill=(255, 255, 255, 255))
        d.ellipse([rx-12, ey-eh+8, rx+2, ey-eh+22], fill=(255, 255, 255, 255))

    if glasses:
        d.rounded_rectangle([lx-50, ey-42, lx+50, ey+42], radius=10, outline=(28, 28, 28, 255), width=9)
        d.rounded_rectangle([rx-50, ey-42, rx+50, ey+42], radius=10, outline=(28, 28, 28, 255), width=9)
        d.line([lx+50, ey-6, rx-50, ey-6], fill=(28, 28, 28, 255), width=9)

    # Eyebrows
    by = 136
    if expr in ("worried", "panic", "sad"):
        d.line([lx-34, by+12, lx+28, by-8], fill=(22, 22, 22, 255), width=11)
        d.line([rx-28, by-8, rx+34, by+12], fill=(22, 22, 22, 255), width=11)
    elif expr == "angry":
        d.line([lx-36, by-12, lx+32, by+18], fill=(22, 22, 22, 255), width=13)
        d.line([rx-32, by+18, rx+36, by-12], fill=(22, 22, 22, 255), width=13)
    elif expr == "shock":
        d.arc([lx-34, by-26, lx+34, by+12], 180, 360, fill=(22, 22, 22, 255), width=11)
        d.arc([rx-34, by-26, rx+34, by+12], 180, 360, fill=(22, 22, 22, 255), width=11)
    elif expr == "smug":
        d.line([lx-34, by-6, lx+32, by-6], fill=(22, 22, 22, 255), width=11)
        d.arc([rx-34, by-24, rx+34, by+10], 180, 360, fill=(22, 22, 22, 255), width=11)
    else:
        d.line([lx-30, by, lx+30, by], fill=(22, 22, 22, 255), width=10)
        d.line([rx-30, by, rx+30, by], fill=(22, 22, 22, 255), width=10)

    # Mouth + Lip-Flap
    mx, my = w // 2, 330
    if mo > 0.15:
        mh = int(10 + mo * 28)
        mw = int(32 + mo * 16)
        d.ellipse([mx-mw, my-mh//2, mx+mw, my+mh], fill=(65, 22, 22, 255), outline=(22, 22, 22, 255), width=7)
        d.line([mx-mw+10, my-mh//4, mx+mw-10, my-mh//4], fill=(255, 255, 255, 255), width=6)
    elif expr in ("worried", "panic"):
        pts = [(mx-44, my+4), (mx-26, my-9), (mx-8, my+8), (mx+10, my-9), (mx+28, my+8), (mx+44, my-4)]
        d.line(pts, fill=(24, 24, 24, 255), width=10)
    elif expr in ("smile", "smug"):
        d.arc([mx-42, my-24, mx+42, my+26], 10, 170, fill=(24, 24, 24, 255), width=10)
    elif expr == "shock":
        d.ellipse([mx-24, my-18, mx+24, my+26], fill=(55, 22, 22, 255), outline=(22, 22, 22, 255), width=8)
    elif expr in ("angry", "laugh"):
        d.chord([mx-44, my-18, mx+44, my+36], 0, 180, fill=(65, 22, 22, 255), outline=(22, 22, 22, 255), width=8)
        d.line([mx-34, my+4, mx+34, my+4], fill=(255, 255, 255, 255), width=8)
    elif expr == "sleep":
        d.ellipse([mx-12, my-8, mx+12, my+10], fill=(45, 28, 28, 255))
    elif expr == "sad":
        d.arc([mx-34, my+4, mx+34, my+36], 190, 350, fill=(24, 24, 24, 255), width=9)
    else:
        d.line([mx-34, my, mx+34, my], fill=(24, 24, 24, 255), width=10)

    arr = np.array(img)
    _TEX_CACHE[key] = arr
    return arr


# ---------------------------------------------------------------------------
