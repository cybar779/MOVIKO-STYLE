# -*- coding: utf-8 -*-
"""overlays.py — subtitle, judul hook, watermark, ikon emosi (dipasang ke posisi kepala 3D), outro."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from config import WIDTH, HEIGHT, PALETTE, FONT_SUB, FONT_TITLE, FONT_SEMI, SUBTITLES, KEYWORDS_YELLOW
from textures import get_font
from shots import get_shot, project


def ease_out_back(t):
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def text_soft(draw, pos, text, font, fill, stroke=2, shadow=(0, 4), anchor=None, align="center"):
    x, y = pos
    if shadow:
        # bayangan lembut (bukan stroke tebal)
        draw.multiline_text((x + shadow[0], y + shadow[1]), text, font=font, fill=(0, 0, 0, 120), anchor=anchor, align=align)
        draw.multiline_text((x + shadow[0] * 0.5, y + shadow[1] * 0.5 + 1), text, font=font, fill=(0, 0, 0, 90), anchor=anchor, align=align)
    draw.multiline_text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(20, 16, 14, 235), anchor=anchor, align=align)


def active_subtitle(frame):
    for s in SUBTITLES:
        if s["start"] <= frame < s["end"]:
            return s
    return None


def draw_subtitle(d, cx, cy, text, font):
    words = text.split()
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > 20:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    line_h = int(font.size * 1.12)
    y0 = cy - (len(lines) - 1) * line_h / 2
    for li, lw in enumerate(lines):
        full = " ".join(lw)
        tw = d.textlength(full, font=font)
        x = cx - tw / 2
        y = y0 + li * line_h
        for wi, w in enumerate(lw):
            clean = w.strip('",.!?')
            col = (*PALETTE["title_yellow"], 255) if (clean in KEYWORDS_YELLOW or w in KEYWORDS_YELLOW) else (255, 255, 255, 255)
            piece = w + (" " if wi < len(lw) - 1 else "")
            text_soft(d, (x, y), piece, font, col, stroke=2, shadow=(0, 5), anchor="lm")
            x += d.textlength(piece, font=font)


def _sweat(d, x, y, s, frame):
    ph = (frame % 26) / 26.0
    yy = y + ph * 60 * s
    a = int(255 * (1 - ph * 0.6))
    col = (*PALETTE["sweat_blue"], a)
    r = 15 * s
    d.polygon([(x, yy - 30 * s), (x - r, yy), (x + r, yy)], fill=col)
    d.ellipse([x - r, yy - r * 0.6, x + r, yy + r * 1.4], fill=col, outline=(40, 90, 140, a), width=2)


def _bulb(d, x, y, s, pop):
    r = 40 * s * pop
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 90, 240), outline=(60, 50, 20, 255), width=4)
    d.rectangle([x - r * 0.45, y + r * 0.85, x + r * 0.45, y + r * 1.25], fill=(130, 130, 135, 255), outline=(60, 60, 60, 255), width=3)
    for k in range(8):
        a = k * math.pi / 4
        d.line([x + math.cos(a) * r * 1.35, y + math.sin(a) * r * 1.35, x + math.cos(a) * r * 1.8, y + math.sin(a) * r * 1.8],
               fill=(255, 220, 60, 255), width=5)


def overlay(img_rgb, frame, meta):
    pil = Image.fromarray(img_rgb).convert("RGBA")
    shot = get_shot(frame)
    sid = shot["id"]
    cam = meta.get("cam")
    heads = meta.get("heads", {})

    if sid == "outro":
        pil = pil.filter(ImageFilter.GaussianBlur(radius=7))
        pil = Image.alpha_composite(pil, Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 120)))
        d = ImageDraw.Draw(pil)
        k = ease_out_back((frame - shot["start"]) / 12.0)
        f_ber = get_font(FONT_TITLE, int(96 * max(0.3, k)))
        f_sub = get_font(FONT_SUB, 46)
        text_soft(d, (WIDTH // 2, HEIGHT // 2 - 75), "BERSAMBUNG...", f_ber, (*PALETTE["title_yellow"], 255), stroke=3, anchor="mm")
        text_soft(d, (WIDTH // 2, HEIGHT // 2 + 30), "Bagian 2: Les Privat Dadakan", f_sub, (255, 255, 255, 255), stroke=2, anchor="mm")
        f_logo = get_font(FONT_TITLE, 40)
        w1 = d.textlength("KACA", font=f_logo)
        w2 = d.textlength("URUS", font=f_logo)
        lx = (WIDTH - (w1 + w2)) / 2
        text_soft(d, (lx, HEIGHT - 180), "KACA", f_logo, (255, 255, 255, 255), stroke=2, shadow=None)
        text_soft(d, (lx + w1, HEIGHT - 180), "URUS", f_logo, (*PALETTE["title_yellow"], 255), stroke=2, shadow=None)
        return np.array(pil.convert("RGB"))

    d = ImageDraw.Draw(pil)
    # watermark berpindah pojok tiap ~20 dtk
    right = ((frame // 600) % 2 == 1)
    wx = WIDTH - 215 if right else 44
    f_b = get_font(FONT_TITLE, 28)
    f_h = get_font(FONT_SEMI, 21)
    wk = d.textlength("KACA", font=f_b)
    text_soft(d, (wx, 44), "KACA", f_b, (255, 255, 255, 140), stroke=1, shadow=(1, 2))
    text_soft(d, (wx + wk, 44), "URUS", f_b, (*PALETTE["title_yellow"], 140), stroke=1, shadow=(1, 2))
    d.text((wx, 80), "@kacaurus", font=f_h, fill=(255, 255, 255, 125))

    # ikon emosi menempel ke kepala (proyeksi 3D)
    def at(name, off=(0.0, 0.0, 0.0)):
        if cam is None or name not in heads:
            return None
        h = heads[name] + np.array(off, np.float32)
        return project(cam, h)

    rel = frame - shot["start"]
    if sid in ("1c", "4a", "4b", "8b", "1a", "1b"):
        p = at("raka", (0.34, 0.20, 0.10))
        if p:
            _sweat(d, p[0], p[1], max(0.6, min(2.2, p[2] / 330.0)), frame)
    if sid == "2d":
        p = at("raka", (0.0, 0.50, 0.30))
        if p:
            f_z = get_font(FONT_TITLE, int(max(34, min(80, p[2] / 9))))
            zy = p[1] - ((frame - shot["start"]) % 45) * 3.0
            d.text((p[0] + 70, zy), "Zzz...", font=f_z, fill=(240, 245, 255, 215), anchor="lm")
    if sid == "5a" and rel > 14:
        p = at("raka", (0.0, 0.62, 0.0))
        if p:
            _bulb(d, p[0], p[1], max(0.5, min(1.8, p[2] / 380.0)), ease_out_back(min(1.0, (rel - 14) / 10.0)))
    if sid == "6c" and rel < 40:
        p = at("raka", (0.0, 0.62, 0.0))
        if p:
            f_s = get_font(FONT_TITLE, int(max(50, min(120, p[2] / 5))))
            text_soft(d, (p[0], p[1]), "!!", f_s, (255, 80, 60, 255), stroke=3, anchor="mm")

    # judul hook
    if frame < 106:
        k = ease_out_back(frame / 10.0)
        yo = int((1 - k) * 26)
        f_t = get_font(FONT_TITLE, 96)
        text_soft(d, (WIDTH // 2, 235 + yo), "KETAHUAN", f_t, (255, 255, 255, 255), stroke=3, anchor="mm")
        text_soft(d, (WIDTH // 2, 340 + yo), "NYONTEK!", f_t, (*PALETTE["title_yellow"], 255), stroke=3, anchor="mm")

    # subtitle (~68% tinggi) + pill pembicara
    s = active_subtitle(frame)
    if s:
        lf = frame - s["start"]
        pop = ease_out_back(lf / 6.0)
        sy = 1310 + int((1 - pop) * 10)
        draw_subtitle(d, WIDTH // 2, sy, s["text"], get_font(FONT_SUB, 66))
        if s["speaker"]:
            spk = s["speaker"]
            pill = PALETTE["speaker_guru"] if spk == "BU GURU" else (PALETTE["speaker_teman"] if spk == "TEMAN SEBELAH" else PALETTE["speaker_gue"])
            txt = (17, 17, 17, 255) if spk in ("BU GURU", "TEMAN SEBELAH") else (255, 255, 255, 255)
            f_sp = get_font(FONT_SUB, 26)
            bb = d.textbbox((0, 0), spk, font=f_sp)
            pw = (bb[2] - bb[0]) + 34
            py = sy - 122
            d.rounded_rectangle([WIDTH // 2 - pw // 2, py, WIDTH // 2 + pw // 2, py + 42], radius=12, fill=(*pill, 240))
            d.text((WIDTH // 2, py + 20), spk, font=f_sp, fill=txt, anchor="mm")
    return np.array(pil.convert("RGB"))
