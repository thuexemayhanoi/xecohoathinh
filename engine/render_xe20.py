"""Render tron tap XE20 "Mat troi mac vao guong" (170s, 18 canh, kich-ban/XE20.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE18).
Gag: guong xe dau tien hung binh minh giu luon mat troi mini; gap guong bai
bien toi om, mo guong nang tran theo huong guong; tra mat troi qua guong hai
dang xoay ra bien; chot mat trang xep hang trong guong.
Am thanh: NHAC-020 + SFX-077..080 ke thua xe20 + SFX synth song bien/hai au/
guong gap/mat troi ngap/tia nang/banh xeo/kem chay/xe chay/hai dang/boi.
GIONG THOAI: HOLD cho TTS. Ke thua Stage/sprites tu render_xe14 (tu.py/chars.py).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt> | seo <out.json>
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_xe14 as B
from render_xe14 import Stage, blink_at, FONT_B, FONT_R, W, H, FPS, S, D
from tu import OUTLINE
from render_xe01 import clamp, lerp, ease, seg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE20.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ bãi biển": (120, 230, 170)}
TEAL = (13, 178, 160, 255)
SUN = (255, 205, 40, 255)
SUN2 = (255, 150, 30, 255)

# trang thai hieu ung toi/nang cua khung hien tai (dat trong tung canh)
FX = {}


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="dawn"):
    """dawn: bo bien binh minh | beach: bai bien ngay | light: chan hai dang
    | dusk: hoang hon | night: dem trang."""
    def make():
        img = Image.new("RGB", (W, H), (255, 190, 140))
        d = ImageDraw.Draw(img, "RGBA")
        skies = {
            "dawn": [(255, 150, 130), (255, 190, 130), (255, 226, 170)],
            "beach": [(92, 184, 252), (150, 216, 252), (205, 242, 252)],
            "light": [(110, 195, 250), (165, 224, 252), (215, 244, 252)],
            "dusk": [(120, 90, 180), (240, 130, 110), (255, 190, 120)],
            "night": [(16, 24, 64), (34, 48, 104), (70, 86, 140)],
        }[variant]
        for i in range(24):
            k = i / 23
            c = tuple(int(lerp(skies[0][j], skies[2][j], k)) if k > 0.5
                      else int(lerp(skies[0][j], skies[1][j], k * 2))
                      for j in range(3))
            d.rectangle([0, int(H * 0.46 * i / 24), W,
                         int(H * 0.46 * (i + 1) / 24) + 1], fill=c)
        if variant == "night":
            for i in range(46):
                x = (i * 173) % 720
                y = 30 + (i * 97) % 380
                r = 2 + (i % 3)
                d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                          fill=(255, 250, 220, 255))
            d.ellipse([D(566), D(64), D(650), D(148)], fill=(250, 244, 205, 255),
                      outline=OUTLINE, width=3)
            d.ellipse([D(540), D(52), D(624), D(136)], fill=skies[0] + (255,))
        elif variant in ("dawn", "dusk"):
            sy = 520 if variant == "dawn" else 548
            d.ellipse([D(268), D(sy - 92), D(452), D(sy + 92)],
                      fill=(255, 214, 92, 110))
            d.ellipse([D(306), D(sy - 54), D(414), D(sy + 54)],
                      fill=(255, 224, 110, 255), outline=(255, 160, 40, 255),
                      width=4)
        # bien
        sea = {"dawn": (64, 178, 200), "beach": (40, 170, 220),
               "light": (44, 174, 216), "dusk": (70, 110, 180),
               "night": (24, 52, 104)}[variant]
        d.rectangle([0, D(560), W, D(848)], fill=sea + (255,))
        d.rectangle([0, D(560), W, D(592)], fill=tuple(min(255, c + 46) for c in sea) + (255,))
        if variant in ("dawn", "dusk"):  # vet nang tren mat nuoc
            for i in range(9):
                y = 596 + i * 27
                wdt = 130 - i * 7
                d.rounded_rectangle([D(360 - wdt / 2 + (i % 3 - 1) * 22), D(y),
                                     D(360 + wdt / 2 + (i % 3 - 1) * 22), D(y + 11)],
                                    radius=D(5), fill=(255, 220, 130, 200))
        # cat
        sand = {"night": (150, 138, 120), "dusk": (238, 196, 140)}.get(
            variant, (250, 222, 160))
        d.rectangle([0, D(848), W, H], fill=sand + (255,))
        d.rectangle([0, D(848), W, D(884)], fill=(255, 246, 214, 255)
                    if variant != "night" else (176, 166, 148, 255))
        for i in range(70):
            x = (i * 211) % 720
            y = 900 + (i * 53) % 350
            d.ellipse([D(x), D(y), D(x + 9), D(y + 5)],
                      fill=(232, 198, 130, 255) if variant != "night"
                      else (128, 118, 104, 255))
        # co + bang bai bien trai
        if variant != "light":
            d.rectangle([D(36), D(612), D(48), D(880)],
                        fill=(120, 80, 48, 255), outline=OUTLINE)
            d.rounded_rectangle([D(10), D(616), D(196), D(676)], radius=D(14),
                                fill=(13, 148, 138, 255), outline=OUTLINE, width=3)
            f = ImageFont.truetype(FONT_B, int(34 * S))
            d.text((D(103), D(646)), "BÃI BIỂN", font=f, anchor="mm",
                   fill=(255, 255, 255, 255))
            for i, col in enumerate(((232, 64, 64), (255, 214, 64), (64, 190, 120))):
                x = 58 + i * 52
                d.polygon([(D(x), D(560)), (D(x + 44), D(584)), (D(x), D(608))],
                          fill=col + (255,), outline=OUTLINE)
            d.line([(D(52), D(548)), (D(52), D(620))], fill=OUTLINE, width=3)
        # o du xa + khan tam
        for (ux, uy, col) in ((596, 862, (232, 64, 64)), (120, 900, (64, 130, 220))):
            if variant == "light" and ux > 400:
                continue
            d.line([(D(ux), D(uy)), (D(ux + 8), D(uy + 96))],
                   fill=(120, 80, 48, 255), width=5)
            d.pieslice([D(ux - 86), D(uy - 66), D(ux + 86), D(uy + 40)],
                       start=180, end=360, fill=col + (255,), outline=OUTLINE,
                       width=3)
            for i in range(4):
                a = math.pi + i * math.pi / 3
                d.line([(D(ux), D(uy - 13)),
                        (D(ux + math.cos(a) * 84), D(uy - 13 + math.sin(a) * 52))],
                       fill=(255, 255, 255, 255), width=4)
        d.rounded_rectangle([D(468), D(1022), D(600), D(1086)], radius=D(10),
                            fill=(255, 150, 180, 255), outline=OUTLINE, width=3)
        for i in range(4):
            d.line([(D(486 + i * 30), D(1024)), (D(486 + i * 30), D(1084))],
                   fill=(255, 255, 255, 255), width=5)
        # hai dang phai
        if variant == "light":
            lx = 588
            for i in range(6):
                y0 = 806 - i * 82
                wdt = 118 - i * 7
                col = (232, 64, 64, 255) if i % 2 == 0 else (250, 248, 240, 255)
                d.polygon([(D(lx - wdt / 2), D(y0)), (D(lx + wdt / 2), D(y0)),
                           (D(lx + (wdt - 7) / 2), D(y0 - 82)),
                           (D(lx - (wdt - 7) / 2), D(y0 - 82))],
                          fill=col, outline=OUTLINE)
            d.rounded_rectangle([D(lx - 26), D(640), D(lx + 26), D(712)],
                                radius=D(16), fill=(52, 58, 74, 255),
                                outline=OUTLINE, width=3)
            d.rounded_rectangle([D(lx - 16), D(652), D(lx + 16), D(700)],
                                radius=D(10), fill=(255, 240, 180, 255),
                                outline=OUTLINE, width=2)
            d.polygon([(D(lx - 74), D(316)), (D(lx + 74), D(316)),
                       (D(lx), D(232))], fill=(52, 58, 74, 255), outline=OUTLINE)
            d.rectangle([D(lx - 80), D(316), D(lx + 80), D(336)],
                        fill=(52, 58, 74, 255), outline=OUTLINE)
            # da chan hai dang
            for (rx, ry, rw) in ((470, 880, 130), (586, 896, 170), (668, 872, 110)):
                d.ellipse([D(rx - rw / 2), D(ry - 40), D(rx + rw / 2), D(ry + 34)],
                          fill=(130, 138, 152, 255), outline=OUTLINE, width=3)
        return img.convert("RGBA")
    return B.cached((f"bg20{variant}",), make)


# ---------------------------------------------------------------- dao cu
def waves(st, t, y0=812):
    """Bot song vo bo chay vao + gon song tren mat bien."""
    for i in range(5):
        k = (t * 0.16 + i / 5) % 1.0
        y = lerp(700, y0 + 66, k)
        alpha = int(215 * (1 - abs(k - 0.75) * 2.2)) if k > 0.3 else int(90 * k / 0.3)
        pts = [(x, y + math.sin(x * 0.028 + t * 3.2 + i * 2) * 7)
               for x in range(-20, 761, 40)]
        st.line(pts, (255, 255, 255, max(0, min(230, alpha))), 7)
    for i in range(7):
        x = (i * 137 + int(t * 26)) % 780 - 40
        y = 616 + (i * 41) % 150
        st.arc(x - 34, y - 12, x + 34, y + 14, 15, 165,
               (255, 255, 255, 150), 5)


def gulls(st, t, n=3, col=(52, 58, 74, 255)):
    for i in range(n):
        x = ((i * 260 + t * (34 + i * 7)) % 860) - 80
        y = 300 + i * 62 + math.sin(t * 2.2 + i * 2) * 16
        flap = math.sin(t * 7 + i * 1.7) * 13
        st.line([(x - 30, y - flap), (x - 6, y + 4), (x, y)], col, 6)
        st.line([(x, y), (x + 8, y + 4), (x + 32, y - flap)], col, 6)


def palm(st, gx, gy, h, t, lean=1):
    top_x = gx + lean * h * 0.22 + math.sin(t * 1.6 + gx) * 5
    top_y = gy - h
    pts = [(lerp(gx, top_x, k / 8) + math.sin(k / 8 * math.pi) * lean * 12,
            lerp(gy, top_y, k / 8)) for k in range(9)]
    st.line(pts, (140, 96, 58, 255), 20)
    for i in range(7):
        a = -math.pi * (0.08 + i * 0.14) + math.sin(t * 2.0 + i + gx) * 0.05
        ex = top_x + math.cos(a) * h * 0.52
        ey = top_y + math.sin(a) * h * 0.34 + h * 0.16
        mx = top_x + math.cos(a) * h * 0.30
        my = top_y + math.sin(a) * h * 0.30 - h * 0.05
        st.line([(top_x, top_y), (mx, my), (ex, ey)], (44, 168, 92, 255), 13)
    for dx in (-18, 14):
        st.el(top_x + dx - 17, top_y + 4, top_x + dx + 17, top_y + 38,
              (96, 168, 72, 255), OUTLINE, 3)


def mini_sun(st, cx, cy, r, t, expr="yawn", glow=True):
    """Mat troi mini co mat: tia xoay cham, ngap/cuoi/lo, ma hong."""
    if glow:
        st.el(cx - r * 1.75, cy - r * 1.75, cx + r * 1.75, cy + r * 1.75,
              (255, 220, 90, 66), outline=None)
        st.el(cx - r * 1.38, cy - r * 1.38, cx + r * 1.38, cy + r * 1.38,
              (255, 226, 110, 92), outline=None)
    for i in range(8):
        a = t * 0.55 + i * math.pi / 4
        wob = 1 + 0.10 * math.sin(t * 4 + i * 1.7)
        bx, by = cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98
        tx, ty = cx + math.cos(a) * r * 1.52 * wob, cy + math.sin(a) * r * 1.52 * wob
        px, py = -math.sin(a) * r * 0.20, math.cos(a) * r * 0.20
        st.poly([(bx + px, by + py), (tx, ty), (bx - px, by - py)],
                SUN2, OUTLINE)
    st.el(cx - r, cy - r, cx + r, cy + r, SUN, OUTLINE, 4)
    st.el(cx - r * 0.72, cy - r * 0.86, cx + r * 0.1, cy - r * 0.18,
          (255, 236, 150, 255), outline=None)
    ex = r * 0.36
    for sgn in (-1, 1):
        if expr in ("yawn", "sleep") or blink_at(t, 0.31):
            st.arc(cx + sgn * ex - r * 0.17, cy - r * 0.30,
                   cx + sgn * ex + r * 0.17, cy + r * 0.02, 200, 340,
                   OUTLINE, max(3, int(r * 0.09)))
        elif expr == "lo":
            st.el(cx + sgn * ex - r * 0.15, cy - r * 0.34,
                  cx + sgn * ex + r * 0.15, cy - r * 0.02,
                  (255, 255, 255, 255), OUTLINE, 3)
            st.el(cx + sgn * ex - r * 0.07, cy - r * 0.24,
                  cx + sgn * ex + r * 0.07, cy - r * 0.10,
                  (30, 32, 42, 255), outline=None)
        else:
            st.el(cx + sgn * ex - r * 0.13, cy - r * 0.32,
                  cx + sgn * ex + r * 0.13, cy - r * 0.04,
                  (30, 32, 42, 255), outline=None)
            st.el(cx + sgn * ex - r * 0.04, cy - r * 0.29,
                  cx + sgn * ex + r * 0.05, cy - r * 0.19,
                  (255, 255, 255, 255), outline=None)
        st.el(cx + sgn * r * 0.58 - r * 0.16, cy + r * 0.10,
              cx + sgn * r * 0.58 + r * 0.16, cy + r * 0.34,
              (255, 140, 110, 170), outline=None)
    if expr == "yawn":
        mh = r * (0.30 + 0.13 * abs(math.sin(t * 2.4)))
        st.el(cx - r * 0.20, cy + r * 0.16, cx + r * 0.20, cy + r * 0.16 + mh,
              (140, 52, 48, 255), OUTLINE, 3)
        st.el(cx - r * 0.11, cy + r * 0.16 + mh * 0.55,
              cx + r * 0.11, cy + r * 0.16 + mh * 0.92,
              (255, 120, 130, 255), outline=None)
    elif expr == "lo":
        pts = [(cx - r * 0.26 + i * r * 0.13,
                cy + r * 0.34 + (r * 0.06 if i % 2 else -r * 0.06))
               for i in range(5)]
        st.line(pts, OUTLINE, max(3, int(r * 0.08)))
    elif expr == "sleep":
        st.arc(cx - r * 0.16, cy + r * 0.10, cx + r * 0.16, cy + r * 0.36,
               15, 165, OUTLINE, max(3, int(r * 0.08)))
        st.text(cx + r * 1.15, cy - r * 0.95 - math.sin(t * 2) * 6, "z z",
                max(20, int(r * 0.55)), (140, 180, 255, 255), stroke=2)
    else:
        st.arc(cx - r * 0.34, cy - r * 0.02, cx + r * 0.34, cy + r * 0.52,
               15, 165, OUTLINE, max(3, int(r * 0.09)))


def mirror_sun(st, mx, my, r, t, fold=0.0, sun=True, expr="yawn",
               stalk_to=None, label=None, moons=False):
    """Guong xe phong to chua mat troi mini. fold 0 mo - 1 gap (bep ngang)."""
    if stalk_to:
        st.line([stalk_to, (mx, my + r * 0.92)], (52, 58, 74, 255), 13)
        st.el(stalk_to[0] - 15, stalk_to[1] - 15, stalk_to[0] + 15,
              stalk_to[1] + 15, (52, 58, 74, 255), OUTLINE, 3)
    sx = max(0.14, math.cos(fold * math.pi / 2 * 0.92))
    tilt_y = fold * r * 0.55
    my2 = my + tilt_y
    st.el(mx - r * sx - 13, my2 - r - 13, mx + r * sx + 13, my2 + r + 13,
          TEAL, OUTLINE, 4)
    st.el(mx - r * sx, my2 - r, mx + r * sx, my2 + r,
          (196, 240, 250, 255) if not moons else (24, 36, 84, 255), OUTLINE, 3)
    if sun and fold < 0.85:
        mini_sun(st, mx, my2, r * 0.66 * (0.35 + 0.65 * sx), t, expr=expr)
    if moons:
        for i in range(3):
            cx = mx - r * 0.52 + i * r * 0.52
            cy = my2 + math.sin(t * 3 + i * 1.4) * 7
            rr = r * (0.40 - i * 0.05)
            st.el(cx - rr, cy - rr, cx + rr, cy + rr,
                  (250, 244, 205, 255), OUTLINE, 3)
            st.el(cx - rr * 0.18, cy - rr * 1.02, cx + rr * 1.45, cy + rr * 0.98,
                  (24, 36, 84, 255), outline=None)
            st.el(cx - rr * 0.52, cy - rr * 0.18, cx - rr * 0.30, cy + rr * 0.04,
                  (30, 32, 42, 255), outline=None)
            st.badge(cx - rr * 0.55, cy + rr + 24, str(i + 1), 24,
                     (150, 110, 230, 255))
        st.sparkles(mx, my2 - r * 0.62, t, n=6, rad=r * 0.8,
                    col=(255, 250, 205, 255))
    # vet sang tren mat guong
    st.line([(mx - r * sx * 0.62, my2 + r * 0.55),
             (mx - r * sx * 0.18, my2 - r * 0.72)],
            (255, 255, 255, 165), 10)
    if label:
        st.badge(mx, my2 - r - 42, label, 30, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.6)
    return (mx, my2)


def beam_to(st, mx, my, tx, ty, wid, t, alpha=120):
    """Con nang tu guong toi diem dich + hat bui nang nhay mua."""
    dx, dy = tx - mx, ty - my
    ln = max(1.0, math.hypot(dx, dy))
    px, py = -dy / ln, dx / ln
    for k, a in ((1.0, alpha // 3), (0.66, alpha // 2), (0.36, alpha)):
        w2 = wid * k
        st.poly([(mx, my), (tx + px * w2, ty + py * w2),
                 (tx - px * w2, ty - py * w2)],
                (255, 224, 110, a), outline=None)
    st.el(tx - wid, ty - wid * 0.42, tx + wid, ty + wid * 0.42,
          (255, 232, 140, alpha), outline=None)
    for i in range(12):
        k = (t * 0.34 + (i * 0.618) % 1.0) % 1.0
        off = math.sin(i * 7.3) * wid * k * 0.8
        x = lerp(mx, tx, k) + px * off
        y = lerp(my, ty, k) + py * off
        s = 5 + 5 * abs(math.sin(t * 5 + i))
        st.poly([(x, y - s), (x + s * 0.35, y), (x, y + s), (x - s * 0.35, y)],
                (255, 244, 180, 235), outline=None)
    FX["beam"] = (mx, my, tx, ty, wid)


def set_dark(alpha, sun=None, moons=None):
    FX["alpha"] = alpha
    FX["sun"] = sun      # (mx, my, r, expr)
    FX["moons"] = moons  # (mx, my, r)


def apply_dark(img, t):
    alpha = FX.get("alpha", 0)
    if alpha <= 4:
        return img
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    beam = FX.get("beam")
    if beam:
        mx, my, tx, ty, wid = beam
        dx, dy = tx - mx, ty - my
        ln = max(1.0, math.hypot(dx, dy))
        px, py = -dy / ln, dx / ln
        md.polygon([(D(mx), D(my)), (D(tx + px * wid), D(ty + py * wid)),
                    (D(tx - px * wid), D(ty - py * wid))], fill=255)
        md.ellipse([D(tx - wid), D(ty - wid * 0.45), D(tx + wid),
                    D(ty + wid * 0.45)], fill=255)
    sun = FX.get("sun")
    if sun:
        md.ellipse([D(sun[0] - sun[2] * 1.8), D(sun[1] - sun[2] * 1.8),
                    D(sun[0] + sun[2] * 1.8), D(sun[1] + sun[2] * 1.8)],
                   fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(15))
    marr = np.asarray(mask).astype(np.float64) / 255.0
    overlay = Image.new("RGBA", (W, H), (8, 14, 46, 255))
    overlay.putalpha(Image.fromarray(
        ((1.0 - marr) * alpha).astype(np.uint8)))
    img = img.convert("RGBA")
    img.alpha_composite(overlay)
    # sao lo ra khi toi
    if alpha > 70:
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(70):
            x = (i * 173 + 41) % 720
            y = 26 + (i * 97) % 430
            if marr[int(D(y)), int(D(x))] > 0.35:
                continue
            r = 2 + (i % 3)
            tw = 0.55 + 0.45 * math.sin(t * 4 + i * 1.9)
            d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                      fill=(255, 250, 220, int(235 * tw)))
    # ve lai mat troi/trang trong guong cho sang ro tren nen toi
    st2 = Stage(img)
    if sun:
        mirror_sun(st2, sun[0], sun[1], sun[2], t, expr=sun[3])
    if FX.get("moons"):
        mx, my, r = FX["moons"]
        mirror_sun(st2, mx, my, r, t, sun=False, moons=True)
    return st2.img


def chu_bai(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0):
    """Chu bai bien = tho + mu rom + kinh ram tren mu."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.3), look=look, squash=squash)
    top = gy - h * squash
    hw = h * 0.34
    st.el(gx - hw, top - h * 0.015, gx + hw, top + h * 0.085,
          (240, 210, 130, 255), OUTLINE, 3)
    st.d.pieslice([D(gx - h * 0.21), D(top - h * 0.16), D(gx + h * 0.21),
                   D(top + h * 0.10)], start=180, end=360,
                  fill=(246, 222, 150, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - h * 0.21, top - h * 0.015, gx + h * 0.21, top + h * 0.03, 8,
          (232, 64, 64, 255), OUTLINE, 2)


def crowd(st, spots, t, expr="ngac"):
    for i, (x, h, kind) in enumerate(spots):
        bob = abs(math.sin(t * 5.2 + i * 1.8)) * 9
        st.person(kind, x, 1064 - bob, h, expr=expr,
                  pose="cheer" if expr == "tit" else "wide",
                  blink=blink_at(t, i * 0.13), look=0.6 if x < 360 else -0.6,
                  squash=1.0 - 0.03 * abs(math.sin(t * 6 + i)))


def laundry(st, x0, x1, y, t, dry=0.0):
    """Day phoi khan/ao phap phoi; dry 0 uot -> 1 kho (hoi nuoc + sang)."""
    st.line([(x0, y), ((x0 + x1) / 2, y + 26), (x1, y)], OUTLINE, 5)
    cols = [(232, 64, 64), (64, 130, 220), (255, 214, 64), (120, 220, 160),
            (255, 150, 180)]
    n = 5
    for i in range(n):
        k = (i + 0.5) / n
        cx = lerp(x0, x1, k)
        cy = y + 26 * (1 - (2 * k - 1) ** 2)
        sway = math.sin(t * 4.4 + i * 1.6) * (6 + 14 * dry)
        wdt, hgt = 62, 84 - 10 * dry
        st.poly([(cx - wdt / 2, cy), (cx + wdt / 2, cy),
                 (cx + wdt / 2 + sway, cy + hgt), (cx - wdt / 2 + sway, cy + hgt)],
                cols[i] + (255,), OUTLINE)
        st.line([(cx - wdt / 2 + 6, cy + hgt * 0.55 + sway * 0.4),
                 (cx + wdt / 2 - 6, cy + hgt * 0.55 + sway * 0.4)],
                (255, 255, 255, 255), 7)
        if dry > 0.25:
            for j in range(2):
                kk = (t * 0.7 + i * 0.37 + j * 0.5) % 1.0
                st.arc(cx - 16 + j * 30, cy - 14 - kk * 52,
                       cx + 8 + j * 30, cy + 12 - kk * 52, 200, 340,
                       (255, 255, 255, int(190 * (1 - kk) * dry)), 6)


def cake(st, cx, cy, t, crisp=0.0):
    """Banh kho cua Bap: cong dan + boc hoi khi phoi nang guong."""
    bend = crisp * 26
    st.poly([(cx - 58, cy + 16), (cx - 30, cy - 22 - bend * 0.4),
             (cx + 6, cy - 30 - bend), (cx + 44, cy - 18 - bend * 0.5),
             (cx + 58, cy + 12), (cx + 20, cy + 24), (cx - 24, cy + 24)],
            (246, 206, 120, 255), OUTLINE)
    for i in range(6):
        x = cx - 38 + i * 16
        st.el(x - 5, cy - 8 - bend * (0.5 + 0.1 * i), x + 5,
              cy + 2 - bend * (0.5 + 0.1 * i), (190, 130, 60, 255),
              outline=None)
    if crisp > 0.15:
        for j in range(3):
            kk = (t * 0.8 + j / 3) % 1.0
            x = cx - 30 + j * 30 + math.sin(t * 6 + j) * 6
            st.arc(x - 13, cy - 66 - kk * 56, x + 13, cy - 36 - kk * 56,
                   200, 340, (255, 255, 255, int(200 * (1 - kk))), 7)
        st.text(cx, cy - 118, "giòn!", 30, (232, 130, 30, 255), stroke=2)


def cooler(st, cx, base_y, t, melt=0.5, open_k=1.0):
    """Thung kem: mo nap, kem chay thanh sup (melt) hoac dong lai."""
    st.shadow(cx, base_y, 210)
    st.rr(cx - 96, base_y - 128, cx + 96, base_y, 20,
          (64, 160, 220, 255), OUTLINE, 4)
    st.rr(cx - 96, base_y - 128, cx + 96, base_y - 96, 16,
          (140, 210, 250, 255), OUTLINE, 3)
    st.text(cx, base_y - 58, "KEM", 36, (255, 255, 255, 255), stroke=2)
    if open_k > 0.05:
        lid_y = base_y - 128 - 84 * open_k
        st.rr(cx - 104, lid_y - 26, cx + 60, lid_y + 8, 14,
              (40, 130, 200, 255), OUTLINE, 3)
        # hop kem ben trong
        st.rr(cx - 62, base_y - 168, cx + 62, base_y - 116, 14,
              (255, 246, 230, 255), OUTLINE, 3)
        if melt > 0.45:  # sup kem long, giot chay
            st.el(cx - 56, base_y - 178, cx + 56, base_y - 146,
                  (255, 170, 200, 255), OUTLINE, 3)
            for i in range(4):
                kk = (t * 0.9 + i * 0.27) % 1.0
                x = cx - 44 + i * 30
                y = base_y - 150 + kk * 66
                st.poly([(x, y - 13), (x + 8, y + 7), (x - 8, y + 7)],
                        (255, 150, 190, 240), outline=None)
            st.text(cx, base_y - 208, "súp kem!", 30, (232, 64, 120, 255),
                    stroke=2)
        else:  # kem dong lai: vien kem tron + bong tuyet
            for dx in (-32, 0, 32):
                st.el(cx + dx - 27, base_y - 196, cx + dx + 27, base_y - 144,
                      (255, 170, 200, 255) if dx else (190, 235, 250, 255),
                      OUTLINE, 3)
            st.sparkles(cx, base_y - 190, t, n=6, rad=76,
                        col=(190, 240, 255, 255))


def coconut(st, cx, cy, t, straw=True):
    st.el(cx - 34, cy - 30, cx + 34, cy + 34, (84, 168, 84, 255), OUTLINE, 3)
    st.el(cx - 20, cy - 38, cx + 20, cy - 16, (250, 246, 230, 255), OUTLINE, 3)
    if straw:
        st.line([(cx + 6, cy - 30), (cx + 30, cy - 76)], (232, 64, 64, 255), 9)


def umbrella(st, cx, base_y, t, open_k=1.0):
    st.line([(cx, base_y), (cx - 14, base_y - 392)], (120, 80, 48, 255), 11)
    top_x, top_y = cx - 14, base_y - 392
    wdt = 196 * (0.18 + 0.82 * ease(open_k, "out"))
    cols = [(232, 64, 64, 255), (255, 255, 255, 255)]
    for i in range(6):
        a0 = math.pi + i * math.pi / 6
        a1 = math.pi + (i + 1) * math.pi / 6
        st.poly([(top_x, top_y - 44),
                 (top_x + math.cos(a0) * wdt, top_y - 44 - math.sin(a0) * wdt * 0.42),
                 (top_x + math.cos(a1) * wdt, top_y - 44 - math.sin(a1) * wdt * 0.42)],
                cols[i % 2], OUTLINE)
    st.line([(top_x, top_y - 44), (top_x, top_y - 86)], OUTLINE, 7)
    st.el(top_x - 11, top_y - 98, top_x + 11, top_y - 76,
          (255, 214, 64, 255), OUTLINE, 3)


def law_panel(st, cx, cy, t):
    st.rr(cx - 172, cy - 118, cx + 172, cy + 118, 26,
          (255, 252, 240, 248), OUTLINE, 4)
    st.text(cx, cy - 88, "LUẬT BÌNH MINH", 32, (232, 130, 30, 255), stroke=2)
    mini_sun(st, cx - 104, cy + 2, 40, t, expr="yawn")
    for i in range(3):
        yy = cy - 34 + i * 36
        st.line([(cx - 44, yy), (cx + 6, yy)], SUN2, 9)
        st.poly([(cx + 30, yy), (cx + 4, yy - 13), (cx + 4, yy + 13)],
                SUN2, outline=None)
    mirror_sun(st, cx + 104, cy + 2, 46, t, expr="sleep")
    st.text(cx, cy + 88, "hứng nắng đầu tiên → giữ luôn!", 21,
            (24, 28, 40, 255))


def lighthouse_mirror(st, cx, cy, r, t, rot=0.0, glow=0.0):
    """Guong lon tren dinh hai dang, xoay duoc (rot -1..1)."""
    st.line([(cx, cy + r + 26), (cx, cy + r * 0.8)], (52, 58, 74, 255), 12)
    sx = max(0.22, math.cos(rot * 1.15))
    if glow > 0.05:
        st.el(cx - r * 1.9, cy - r * 1.9, cx + r * 1.9, cy + r * 1.9,
              (255, 224, 110, int(90 * glow)), outline=None)
    st.el(cx - r * sx - 12, cy - r - 12, cx + r * sx + 12, cy + r + 12,
          (232, 64, 64, 255), OUTLINE, 4)
    st.el(cx - r * sx, cy - r, cx + r * sx, cy + r,
          (210, 244, 252, 255), OUTLINE, 3)
    st.line([(cx - r * sx * 0.6, cy + r * 0.55), (cx - r * sx * 0.1, cy - r * 0.7)],
            (255, 255, 255, 200), 11)
    if glow > 0.3:
        st.sparkles(cx, cy, t, n=8, rad=r * 1.25)


def swimmer_bap(st, cx, cy, t):
    """Bap tam bien: dau + tay dap nuoc, bong tung toe."""
    bob = math.sin(t * 3.4) * 9
    cy = cy + bob
    for sgn in (-1, 1):
        hx = cx + sgn * (66 + math.sin(t * 6.4 + (0 if sgn > 0 else math.pi)) * 22)
        hy = cy + 30 - abs(math.cos(t * 6.4 + (0 if sgn > 0 else math.pi))) * 40
        st.line([(cx + sgn * 34, cy + 36), (hx, hy)], (255, 206, 170, 255), 24)
        st.el(hx - 15, hy - 15, hx + 15, hy + 15, (255, 206, 170, 255),
              OUTLINE, 3)
    st.el(cx - 58, cy - 58, cx + 58, cy + 58, (255, 206, 170, 255), OUTLINE, 4)
    for (dx, hgt) in ((-34, 40), (0, 56), (34, 42)):
        st.poly([(cx + dx - 17, cy - 44), (cx + dx, cy - 44 - hgt),
                 (cx + dx + 17, cy - 44)], (28, 30, 40, 255), OUTLINE)
    for sgn in (-1, 1):
        st.arc(cx + sgn * 26 - 15, cy - 22, cx + sgn * 26 + 15, cy + 6,
               200, 340, OUTLINE, 6)
        st.el(cx + sgn * 40 - 13, cy + 8, cx + sgn * 40 + 13, cy + 28,
              (255, 150, 140, 170), outline=None)
    st.arc(cx - 26, cy + 2, cx + 26, cy + 40, 15, 165, OUTLINE, 7)
    st.el(cx - 96, cy + 34, cx + 96, cy + 78, (120, 220, 250, 190), outline=None)
    for i in range(10):
        kk = (t * 1.5 + i / 10) % 1.0
        x = cx + math.sin(i * 2.4) * (60 + kk * 56)
        y = cy + 46 - kk * 62
        st.el(x - 7, y - 7, x + 7, y + 7, (200, 245, 255, int(235 * (1 - kk))),
              outline=None)


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.12), (356, 672, 1.20))
CAM[7] = ((360, 690, 1.06), (368, 684, 1.16))
CAM[12] = ((360, 700, 1.04), (364, 694, 1.10))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (1, 7):
        cx += math.sin(t * 21) * 3
        cy += math.cos(t * 25) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    FX.clear()
    variant = ("dawn" if sn <= 6 else "beach" if sn <= 12
               else "light" if sn <= 16 else "dusk" if sn == 17 else "night")
    st = Stage(_bg(variant))
    if variant not in ("night",):
        st.clouds(t)
    waves(st, t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    def bubble(*a, **k):
        defer.append(("bubble", a, k))

    # guong xe mac dinh: tren xe tay ga that (cx, base, L) -> (mx, my, r)
    def bike_mirror(cx, base, L):
        return cx + L * 0.30, base - L * 0.98, 62

    if sn == 1:  # hook 3s: gap guong -> toi om
        k = seg(lt, 0.35, 1.5)
        palm(st, 84, gy + 10, 330, t, lean=1)
        crowd(st, [(640, 300, "khach")], t)
        st.scooter(452, gy + 14, 400, t=t)
        mx, my, r = bike_mirror(452, gy + 14, 400)
        if k < 0.55:
            beam_to(st, mx, my, 250, 1010, 150, t, alpha=int(110 * (1 - k * 1.6)))
        mirror_sun(st, mx, my, r, t, fold=k, expr="sleep",
                   stalk_to=(mx - 26, my + 128))
        st.tu(216, gy + bob, 452, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        set_dark(int(142 * k), sun=(mx, my, r, "sleep") if k < 0.8 else None)
        badge(350, 252, "GẬP GƯƠNG — BÃI BIỂN TỐI OM?!", 44,
              (232, 64, 64, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # mo guong, nang tran ra, mat troi trong guong ngap
        k = seg(lt, 0.6, 3.2)
        palm(st, 76, gy + 10, 320, t, lean=1)
        st.scooter(520, gy + 14, 370, t=t)
        mx, my, r = bike_mirror(520, gy + 14, 370)
        beam_to(st, mx, my, 240, 1020, 190, t, alpha=int(60 + 70 * k))
        mirror_sun(st, mx, my, r, t, fold=1 - k, expr="yawn",
                   stalk_to=(mx - 24, my + 118))
        st.person("na", 118, gy, 398, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(336, gy, 410, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        set_dark(int(160 * (1 - k) + 46), sun=(mx, my, r, "yawn"))
        bubble(252, 452, "mặt trời đang ở trong gương kìa!", 30,
               tail=(230, 552), fill=(240, 230, 255, 255))
        badge(350, 252, "MỞ GƯƠNG — NẮNG TRÀN RA!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 3:  # hoi tuong: mat troi truot vao guong luc binh minh
        k = seg(lt, 1.4, 7.6)
        gulls(st, t, n=3)
        st.scooter(452, gy + 14, 390, t=t)
        mx, my, r = bike_mirror(452, gy + 14, 390)
        sx = lerp(300, mx, ease(k, "io"))
        sy = lerp(486, my, ease(k, "io")) - math.sin(k * math.pi) * 90
        if k < 0.96:
            beam_to(st, sx, sy, mx, my, 44, t, alpha=90)
            mini_sun(st, sx, sy, lerp(74, 42, k), t, expr="sleep")
            mirror_sun(st, mx, my, r, t, sun=False,
                       stalk_to=(mx - 25, my + 122))
        else:
            mirror_sun(st, mx, my, r, t, expr="sleep",
                       stalk_to=(mx - 25, my + 122), label="MẮC LUÔN!")
        st.tu(196, gy + bob, 440, expr="ngac", pose="scratch",
              blink=blink_at(t), look=1.0, t=t)
        # khung bong bong hoi tuong
        for i in range(26):
            a = i / 26 * 2 * math.pi
            x = 360 + math.cos(a) * 338
            y = 640 + math.sin(a) * 452
            if y < 1080:
                st.el(x - 13, y - 13, x + 13, y + 13, (255, 255, 255, 190),
                      outline=None)
        badge(350, 252, "HỒI TƯỞNG BÌNH MINH…", 44, (150, 110, 230, 255),
              pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 4:  # Na giai thich luat + bang so do
        law_panel(st, 472, 452, t)
        st.scooter(512, gy + 14, 300, t=t)
        mx, my, r = bike_mirror(512, gy + 14, 300)
        beam_to(st, mx, my, 380, 1030, 130, t, alpha=95)
        mirror_sun(st, mx, my, r, t, expr="yawn",
                   stalk_to=(mx - 20, my + 96))
        st.tu(158, gy, 424, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 356, gy, 404, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=0.9)
        set_dark(52, sun=(mx, my, r, "yawn"))
        badge(350, 252, "GƯƠNG HỨNG BÌNH MINH — GIỮ MẶT TRỜI!", 42,
              (232, 64, 64, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # Bap phoi banh bang nang guong
        k = seg(lt, 1.2, 6.4)
        st.scooter(552, gy + 14, 350, t=t)
        mx, my, r = bike_mirror(552, gy + 14, 350)
        beam_to(st, mx, my, 216, 786, 96, t, alpha=125)
        mirror_sun(st, mx, my, r, t, expr="cuoi",
                   stalk_to=(mx - 22, my + 112))
        st.person("bap", 158, gy, 414, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.15), look=1.0)
        cake(st, 216, 782, t, crisp=k)
        st.tu(408, gy, 420, expr="cuoi", pose="point",
              blink=blink_at(t), look=-0.8, t=t)
        set_dark(66, sun=(mx, my, r, "cuoi"))
        bubble(300, 452, "phơi bánh khô giòn luôn!", 31, tail=(280, 552),
               fill=(255, 240, 205, 255))
        badge(350, 252, "NẮNG THEO TÚ — BÁNH GIÒN TAN!", 44,
              (232, 130, 30, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 6:  # ca bai chay theo xin phoi do
        laundry(st, 320, 700, 496, t, dry=0.55)
        st.scooter(520, gy + 14, 340, t=t)
        mx, my, r = bike_mirror(520, gy + 14, 340)
        beam_to(st, mx, my, 470, 1026, 210, t, alpha=115)
        mirror_sun(st, mx, my, r, t, expr="lo",
                   stalk_to=(mx - 22, my + 108))
        chu_bai(st, 140, gy, 420, "cuoi", "give", t, look=1.0)
        st.tu(344, gy, 414, expr="lo", pose="plead",
              blink=blink_at(t), look=-0.7, t=t)
        crowd(st, [(652, 292, "khach")], t, expr="cuoi")
        set_dark(88, sun=(mx, my, r, "lo"))
        bubble(262, 452, "đứng yên cho cả bãi phơi nhờ nhé!", 29,
               tail=(240, 552), fill=(210, 245, 225, 255))
        badge(350, 252, "CẢ BÃI BIỂN XIN PHƠI ĐỒ!", 44, (64, 130, 220, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:  # dam dong vay, quay guong dau nang do, cho khac toi
        ang = math.sin(lt * 0.85) * 0.95
        st.scooter(452, gy + 14, 370, t=t)
        mx, my, r = bike_mirror(452, gy + 14, 370)
        tx = mx + math.sin(ang) * 430
        ty = my + 330
        beam_to(st, mx, my, tx, ty, 128, t, alpha=130)
        mirror_sun(st, mx, my, r, t, expr="lo",
                   stalk_to=(mx - 24, my + 118))
        st.tu(238, gy + bob, 444, expr="lo", pose="crank",
              blink=blink_at(t), look=math.sin(ang), t=t)
        st.sweat(238, gy - 540, t, n=4)
        crowd(st, [(92, 300, "khach"), (648, 306, "khach2"),
                   (560, 262, "khach")], t)
        set_dark(152, sun=(mx, my, r, "lo"))
        badge(350, 252, "QUAY ĐÂU NẮNG ĐÓ — CHỖ KHÁC TỐI OM!", 42,
              (232, 64, 64, 255), pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 8:  # kem trong cop chay thanh sup
        st.scooter(168, gy + 14, 320, t=t)
        mx, my, r = bike_mirror(168, gy + 14, 320)
        beam_to(st, mx, my, 486, 946, 110, t, alpha=125)
        mirror_sun(st, mx, my, r, t, expr="cuoi",
                   stalk_to=(mx - 21, my + 104))
        st.tu(92, gy, 392, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=1.0, t=t)
        cooler(st, 486, gy + 6, t, melt=0.9, open_k=seg(lt, 0.6, 2.2))
        st.person("na", 368, gy, 400, expr="lo", pose="give",
                  blink=blink_at(t, 0.2), look=0.9)
        st.person("bap", 628, gy, 406, expr="cuoi", pose="eat",
                  blink=blink_at(t, 0.15), look=-0.9)
        st.line([(588, gy - 300), (540, gy - 196)], (205, 216, 228, 255), 10)
        st.el(522, gy - 216, 558, gy - 182, (205, 216, 228, 255), OUTLINE, 3)
        set_dark(72, sun=(mx, my, r, "cuoi"))
        bubble(360, 452, "kem chảy thành súp rồi!", 31, tail=(360, 552),
               fill=(240, 230, 255, 255))
        badge(350, 252, "NẮNG GƯƠNG NÓNG QUÁ!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 9:  # Bap muon tam bien, bien ngoai vung nang toi om
        st.scooter(552, gy + 14, 350, t=t)
        mx, my, r = bike_mirror(552, gy + 14, 350)
        beam_to(st, mx, my, 500, 1030, 150, t, alpha=120)
        mirror_sun(st, mx, my, r, t, expr="sleep",
                   stalk_to=(mx - 22, my + 112))
        st.person("bap", 196, gy, 418, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.15), look=-1.0)
        st.tu(428, gy, 414, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8, t=t)
        set_dark(150, sun=(mx, my, r, "sleep"))
        bubble(300, 452, "mình muốn tắm biển hơn…", 31, tail=(300, 552),
               fill=(255, 240, 205, 255))
        badge(350, 252, "BIỂN NGOÀI VÙNG NẮNG ĐEN NGÒM!", 42,
              (64, 90, 180, 255), pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 10:  # Tu gio guong len cao, mat troi bam chat
        k = seg(lt, 1.0, 4.2)
        st.scooter(500, gy + 14, 360, t=t)
        mx, my0, r = bike_mirror(500, gy + 14, 360)
        my = my0 - 150 * k
        beam_to(st, mx, my, 430, 1040, 170, t, alpha=120)
        mirror_sun(st, mx, my, r, t, expr="lo",
                   stalk_to=(mx - 24, my0 + 116))
        # tay mat troi bam mep guong
        for sgn in (-1, 1):
            hx = mx + sgn * (r + 8)
            hy = my + math.sin(t * 9 + sgn) * 5
            st.line([(mx + sgn * r * 0.55, my + r * 0.3), (hx, hy)],
                    SUN2, 15)
            st.el(hx - 16, hy - 16, hx + 16, hy + 16, SUN, OUTLINE, 3)
        st.tu(258, gy + bob, 450, expr="lo", pose="point_up",
              blink=blink_at(t), look=1.0, t=t)
        st.sweat(258, gy - 548, t, n=3)
        set_dark(128, sun=(mx, my, r, "lo"))
        bubble(300, 446, "bay ra đi mà, mặt trời ơi!", 31, tail=(330, 546),
               fill=(255, 240, 205, 255))
        badge(350, 252, "MẶT TRỜI BÁM CHẶT GƯƠNG!", 44, (232, 64, 64, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 11:  # Na chi hai dang cuoi bai
        lighthouse_mirror(st, 612, 392, 56, t, rot=math.sin(t * 1.8) * 0.5,
                          glow=0.5 + 0.5 * math.sin(t * 4))
        st.line([(612, 474), (612, 806)], (52, 58, 74, 255), 14)
        st.poly([(548, 806), (676, 806), (652, 560), (572, 560)],
                (250, 248, 240, 255), OUTLINE)
        st.poly([(556, 716), (668, 716), (660, 630), (564, 630)],
                (232, 64, 64, 255), OUTLINE)
        st.scooter(478, gy + 14, 330, t=t)
        mx, my, r = bike_mirror(478, gy + 14, 330)
        beam_to(st, mx, my, 400, 1036, 140, t, alpha=110)
        mirror_sun(st, mx, my, r, t, expr="yawn",
                   stalk_to=(mx - 21, my + 104))
        st.person("na", 140, gy, 408, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(344, gy, 414, expr="cuoi", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        set_dark(84, sun=(mx, my, r, "yawn"))
        bubble(300, 452, "hứng nắng vào gương hải đăng kia!", 29,
               tail=(280, 552), fill=(240, 230, 255, 255))
        badge(350, 252, "GƯƠNG HẢI ĐĂNG ĐANG CHỜ NẮNG!", 42,
              (13, 148, 138, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # Tu chay xe doc bai, vet nang quet, do phoi kho
        k = seg(lt, 0.4, 9.2)
        laundry(st, 40, 700, 520, t, dry=k)
        bx = lerp(170, 500, k)
        base = gy + 16 + abs(math.sin(t * 9)) * 7
        st.speed_lines(bx - 90, base - 220, t, n=6)
        for i in range(8):  # cat tung sau banh
            kk = (t * 1.9 + i / 8) % 1.0
            x = bx - 150 - kk * 130
            y = base - 6 - math.sin(kk * math.pi) * 66
            st.el(x - 8, y - 6, x + 8, y + 6, (238, 206, 140, 235),
                  outline=None)
        st.scooter(bx, base, 380, t=t * 2.4)
        mx, my, r = bike_mirror(bx, base, 380)
        beam_to(st, mx, my, min(700, mx + 240), 1000, 130, t, alpha=125)
        mirror_sun(st, mx, my, r, t, expr="cuoi",
                   stalk_to=(mx - 24, my + 120))
        st.tu(bx - 46, base - 118, 392, expr="cuoi", pose="grip",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 7) * 0.5, t=t)
        crowd(st, [(84, 272, "khach"), (668, 286, "khach2")], t, expr="tit")
        set_dark(96, sun=(mx, my, r, "cuoi"))
        badge(350, 252, "TRÁNH ĐƯỜNG CHO NẮNG ĐI!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 13:  # chieu guong xe vao guong hai dang, bung sang
        k = seg(lt, 2.2, 7.6)
        lighthouse_mirror(st, 588, 392, 62, t, rot=lerp(-0.7, 0, k),
                          glow=k)
        st.scooter(256, gy + 14, 350, t=t)
        mx, my, r = bike_mirror(256, gy + 14, 350)
        beam_to(st, mx, my, 588, 392, 62, t, alpha=int(70 + 80 * k))
        mirror_sun(st, mx, my, r, t, expr="ngac" if k < 0.6 else "cuoi",
                   stalk_to=(mx - 23, my + 114))
        st.tu(128, gy, 420, expr="cuoi", pose="point_up",
              blink=blink_at(t), look=1.0, t=t)
        chu_bai(st, 516, gy, 404, "cuoi", "cheer", t, look=-0.8)
        if k > 0.55:
            st.sparkles(500, 640, t, n=10, rad=210)
        set_dark(int(138 * (1 - k) + 26),
                 sun=(mx, my, r, "ngac" if k < 0.6 else "cuoi"))
        bubble(360, 452, "xoay gương ra biển đi cháu!", 30, tail=(470, 552),
               fill=(210, 245, 225, 255))
        badge(350, 252, "NẮNG TỚI HẢI ĐĂNG RỒI!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # guong hai dang xoay ra bien, mat troi bay ve troi
        k = seg(lt, 2.6, 8.6)
        lighthouse_mirror(st, 588, 392, 62, t, rot=lerp(0, 1, k), glow=1 - k * 0.5)
        st.scooter(478, gy + 14, 340, t=t)
        mx, my, r = bike_mirror(478, gy + 14, 340)
        if k < 0.12:
            beam_to(st, mx, my, 588, 392, 56, t, alpha=120)
            mirror_sun(st, mx, my, r, t, expr="cuoi",
                       stalk_to=(mx - 22, my + 108))
            sun_pos = (mx, my, r, "cuoi")
        else:
            mirror_sun(st, mx, my, r, t, sun=False,
                       stalk_to=(mx - 22, my + 108))
            sx = lerp(mx, 588, ease(min(1, k * 1.25), "io"))
            sy = lerp(my, 392, ease(min(1, k * 1.25), "io"))
            if k > 0.55:
                kk = seg(k, 0.55, 1.0)
                sx = lerp(588, 360, ease(kk, "io"))
                sy = lerp(392, 470, ease(kk, "io")) - math.sin(kk * math.pi) * 130
            beam_to(st, 588, 392, sx, sy, 52, t, alpha=95)
            mini_sun(st, sx, sy, lerp(42, 66, k), t, expr="cuoi")
            sun_pos = (sx, sy, lerp(42, 66, k) / 0.66, "cuoi")
        st.person("na", 138, gy, 406, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(344, gy, 416, expr="ngac", pose="cheer",
              blink=blink_at(t), look=0.9, t=t)
        set_dark(int(110 * (1 - k)), sun=sun_pos if k < 0.9 else None)
        badge(350, 252, "MẶT TRỜI THEO ÁNH SÁNG VỀ TRỜI!", 42,
              (13, 148, 138, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 15:  # nang phu deu, moi nguoi tam, kem dong lai
        mini_sun(st, 292, 398, 68, t, expr="cuoi")
        gulls(st, t, n=3)
        swimmer_bap(st, 622, 786, t)
        st.scooter(500, gy + 14, 320, t=t)
        mx, my, r = bike_mirror(500, gy + 14, 320)
        mirror_sun(st, mx, my, r, t, sun=False, stalk_to=(mx - 20, my + 100))
        cooler(st, 142, gy + 6, t, melt=0.1, open_k=1.0)
        st.tu(330, gy, 440, expr="tit", pose="cheer", blink=0, look=0.8,
              squash=laugh_sq(), t=t)
        st.sparkles(360, 700, t, n=9, rad=190)
        badge(350, 252, "BÃI BIỂN SÁNG ĐỀU KHẮP NƠI!", 44, (64, 130, 220, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # Bap lao xuong bien, dung o, xe tren mu deo kinh ram
        k = seg(lt, 0.8, 3.4)
        mini_sun(st, 560, 400, 58, t, expr="cuoi")
        umbrella(st, 386, gy + 8, t, open_k=seg(lt, 1.6, 4.2))
        swimmer_bap(st, lerp(300, 132, k), lerp(896, 772, k), t)
        st.scooter(636, gy + 14, 260, t=t)
        mx, my, r = bike_mirror(636, gy + 14, 260)
        mirror_sun(st, mx, my, r, t, sun=False, stalk_to=(mx - 17, my + 84))
        st.person("na", 336, gy, 406, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(2))
        st.tu(522, gy, 428, expr="tit", pose="cheer", blink=0, look=-0.9,
              squash=laugh_sq(), t=t)
        # kinh ram mini cho xe tren mu Tu (tren dinh mu)
        kx, ky = 522, gy - 428 - 104
        for sgn in (-1, 1):
            st.rr(kx + sgn * 34 - 26, ky - 15, kx + sgn * 34 + 26, ky + 15, 12,
                  (24, 28, 40, 255), OUTLINE, 3)
        st.line([(kx - 10, ky - 4), (kx + 10, ky - 4)], OUTLINE, 7)
        badge(350, 252, "TẮM BIỂN THÔI!", 46, (64, 130, 220, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 17:  # chu bai tang dua, mat troi lan
        palm(st, 664, gy + 10, 340, t, lean=-1)
        chu_bai(st, 190, gy, 432, "cuoi", "give", t, look=1.0)
        coconut(st, 300, gy - 252, t)
        st.tu(430, gy, 434, expr="cuoi", pose="hold",
              blink=blink_at(t), look=-0.9, t=t)
        coconut(st, 430, gy - 238, t + 1)
        st.person("na", 586, gy, 406, expr="tit", pose="eat", blink=0,
                  look=-0.7, squash=laugh_sq(3))
        coconut(st, 540, gy - 206, t + 2)
        st.scooter(84, gy + 14, 240, t=t)
        bubble(330, 452, "mai đừng hứng nắng đầu tiên nữa nhé!", 28,
               tail=(280, 552), fill=(210, 245, 225, 255))
        badge(350, 252, "CẢM ƠN CHÁU — DỪA TƯƠI NÈ!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    else:  # 18 chot: guong sang, mat trang xep hang
        st.scooter(408, gy + 14, 340, t=t)
        mx, my, r = bike_mirror(408, gy + 14, 340)
        r = 74
        beam_to(st, mx, my, 380, 1036, 150, t, alpha=62)
        st.person("bap", 104, gy, 396, expr="tit", pose="cover_mouth",
                  blink=0, look=1.0, squash=laugh_sq(3))
        st.tu(262, gy, 428, expr="tit", pose="cover_mouth", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        st.person("na", 644, gy, 392, expr="tit", pose="point_l", blink=0,
                  look=-1.0, squash=laugh_sq(5))
        mirror_sun(st, mx, my, r, t, sun=False, moons=True,
                   stalk_to=(mx - 22, my + 110), label="MẶT TRĂNG XẾP HÀNG!")
        set_dark(58, moons=(mx, my, r))
        badge(350, 252, "TỐI RỒI MÀ GƯƠNG VẪN SÁNG?!", 44,
              (150, 110, 230, 255), pop=abs(math.sin(t * 4.0)) * 0.8)

    img = apply_dark(st.img, t)
    st3 = Stage(img)
    for kind, a, k in defer:
        getattr(st3, kind)(*a, **k)
    img = B.apply_camera(st3.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def wrap_text(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_overlays(img, t, sc):
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(FONT_B, 15)
    txt = "XE20 • MẶT TRỜI MẮC VÀO GƯƠNG"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 20, 34, 225), outline=(255, 214, 64, 255), width=2)
    d.text((28, 20), txt, font=f, fill=(255, 240, 205, 255))
    if t < 5.0:
        txt2 = "bản chờ giọng TTS"
        tw2 = d.textlength(txt2, font=f)
        d.rounded_rectangle([W - tw2 - 42, 12, W - 14, 46], radius=17,
                            fill=(232, 64, 64, 230), outline=(255, 255, 255, 255),
                            width=2)
        d.text((W - tw2 - 28, 20), txt2, font=f, fill=(255, 255, 255, 255))
    f_name = ImageFont.truetype(FONT_B, 17)
    f_txt = ImageFont.truetype(FONT_B, 21)
    lines = wrap_text(d, sc["text"], f_txt, W - 72)[:3]
    box_h = 46 + len(lines) * 27
    y0 = H - box_h - 16
    d.rounded_rectangle([16, y0, W - 16, H - 16], radius=18,
                        fill=(13, 17, 28, 228), outline=(255, 255, 255, 90), width=2)
    name = sc["speaker"].upper()
    nw = d.textlength(name, font=f_name) + 22
    col = SPEAKER_COLOR.get(sc["speaker"], (255, 255, 255))
    d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 40], radius=15, fill=col + (255,))
    d.text((41, y0 + 15), name, font=f_name, fill=(24, 28, 40, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f_txt)
        d.text(((W - tw) / 2, y0 + 48 + i * 27), ln, font=f_txt,
               fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    return img


# ---------------------------------------------------------------- am thanh
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(20)

    def add(sig, t0, gain=1.0, pan=0.0):
        if sig.ndim == 1:
            sig = np.stack([sig * (1 - max(0.0, pan)),
                            sig * (1 + min(0.0, pan))], axis=1)
        i0 = int(t0 * SR)
        i1 = min(n, i0 + len(sig))
        if i1 > i0:
            mix[i0:i1] += sig[:i1 - i0] * gain

    def env(length, attack=0.01, decay=None):
        tt = np.arange(length) / SR
        e = np.minimum(1.0, tt / max(attack, 1e-4))
        if decay:
            e = e * np.exp(-tt / decay)
        else:
            rel = int(0.04 * SR)
            if length > rel:
                e[-rel:] *= np.linspace(1, 0, rel)
        return e

    def tone(f0, f1, dur, gain=0.25, kind="sine", decay=None):
        length = int(dur * SR)
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        if kind == "square":
            sig = np.sign(np.sin(ph)) * 0.65 + 0.35 * np.sin(ph)
        elif kind == "pluck":
            sig = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)
            decay = decay or dur * 0.55
        else:
            sig = np.sin(ph) + 0.25 * np.sin(2 * ph)
        return sig * env(length, 0.008, decay) * gain

    def noise(dur, gain=0.25, lp=40, decay=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def waves_amb(t0, dur=10.0, gain=0.10, dark=False):
        """Song bien ri rao: nhieu loc thap + swell cham theo dot song."""
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.5
        tt = np.arange(length) / SR
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * tt)) ** 2
        if dark:
            swell = swell * 0.8
            sig = np.convolve(sig, np.ones(60) / 60, mode="same") * 7.7
        add(sig * swell * env(length, 0.5) * gain, t0)

    def gull(t0, gain=0.09, pan=0.3):
        for i in range(2):
            add(tone(2100, 1350, 0.34, gain, "sine", decay=0.24),
                t0 + i * 0.42, pan=pan)

    def click(t0, gain=0.16):
        add(noise(0.06, gain, lp=6, decay=0.03), t0)
        add(tone(740, 420, 0.12, gain * 0.7, "square", decay=0.07), t0)

    def creak(t0, dur=0.9, gain=0.10):
        length = int(dur * SR)
        f = 160 + 90 * np.sin(2 * np.pi * 3.1 * np.arange(length) / SR)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(2.7 * ph)) * env(length, 0.08, dur * 0.6)
        add(sig * gain, t0)

    def yawn(t0, gain=0.12):
        add(tone(620, 300, 0.85, gain, "sine", decay=0.6), t0)
        add(tone(930, 450, 0.85, gain * 0.4, "sine", decay=0.6), t0)

    def shimmer(t0, dur=5.0, gain=0.055):
        """Tia nang lap lanh: chuong nho rac rac."""
        i = 0
        while i * 0.42 < dur:
            f = (1568, 2093, 2637, 1760)[i % 4]
            add(tone(f, f, 0.4, gain, "sine", decay=0.2), t0 + i * 0.42,
                pan=-0.3 if i % 2 else 0.3)
            i += 1

    def sizzle(t0, dur=4.0, gain=0.09):
        i = 0
        while i * 0.11 < dur:
            add(noise(0.08, gain * (0.5 + 0.5 * abs(math.sin(i * 2.3))),
                      lp=5, decay=0.05), t0 + i * 0.11, pan=0.2)
            i += 1

    def plop(t0, gain=0.14, pan=0.0):
        add(tone(520, 180, 0.22, gain, "sine", decay=0.13), t0, pan=pan)

    def crowd_murmur(t0, dur=6.0, gain=0.07):
        i = 0
        while i * 0.31 < dur:
            f = 300 + 260 * abs(math.sin(i * 1.37))
            add(tone(f, f * 0.82, 0.2, gain, "sine", decay=0.14),
                t0 + i * 0.31, pan=-0.4 if i % 2 else 0.4)
            i += 1

    def engine(t0, dur=8.6, gain=0.13):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 82 + 26 * np.sin(2 * np.pi * 0.5 * tt) + 30 * np.minimum(1, tt / 2)
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt)
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * am
        add(sig * env(length, 0.25) * gain, t0)

    def splash(t0, dur=3.4, gain=0.13):
        i = 0
        while i * 0.36 < dur:
            add(noise(0.3, gain, lp=14, decay=0.2), t0 + i * 0.36,
                pan=-0.25 if i % 2 else 0.25)
            plop(t0 + i * 0.36 + 0.12, 0.07, pan=0.2 if i % 2 else -0.2)
            i += 1

    def whoosh(t0, dur=2.2, gain=0.15, up=True):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(50) / 50,
                          mode="same") * 7.1
        f = np.linspace(320, 1250, length) if up else np.linspace(1100, 340, length)
        whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18
        tt = np.arange(length) / SR
        swell = np.sin(np.pi * np.minimum(1, tt / dur)) ** 1.5
        add((sig + whistle) * swell * gain, t0)

    def bip(t0, gain=0.14, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def ting(t0, gain=0.12, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.16):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.12):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    # nhac nen ke thua xe20: NHAC-020 hanh trinh bo bien binh minh (loop)
    p = B._asset("assets/nhac/NHAC-020*xe20.wav")
    if p:
        clip0 = B._read_wav(p)
        tcur = 0.0
        while tcur < DUR:
            clip = clip0.copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.58)
            tcur += len(clip) / SR - 2.0
    # SFX ke thua xe20
    for pat, t0, g in (("assets/sfx/SFX-077*xe20.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-078*xe20.wav", 23.3, 0.85),
                       ("assets/sfx/SFX-079*xe20.wav", 53.3, 0.9),
                       ("assets/sfx/SFX-080*xe20.wav", 161.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # song bien nen suot tap (toi hon o canh toi om)
    tcur = 0.0
    while tcur < DUR:
        waves_amb(tcur, min(12.0, DUR - tcur), 0.085,
                  dark=(tcur < 3 or 53 <= tcur < 93))
        tcur += 10.0

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,83,
    # 93,103,113,123,133,143,152,161)
    creak(0.5, 0.9, 0.10); click(1.25, 0.18); whoosh(1.3, 1.5, 0.13, up=False)
    boing(2.0, 0.11)                                          # 1 gap guong toi om
    creak(3.8, 0.9, 0.09); click(4.6, 0.16); whoosh(4.7, 2.4, 0.14)
    yawn(6.4, 0.12); shimmer(6.8, 5.0, 0.05); gull(9.6, 0.08)  # 2 mo guong
    arp(14.6, [784, 988, 1175], gain=0.09); whoosh(16.2, 3.4, 0.10, up=False)
    pop(20.4, 0.16); yawn(21.2, 0.10)                         # 3 hoi tuong
    arp(23.8, [523, 659, 784], gain=0.11); yawn(27.6, 0.11)
    shimmer(28.6, 3.6, 0.05); ting(31.6, 0.10, 1760)          # 4 luat
    sizzle(35.4, 5.4, 0.09); shimmer(36.0, 5.0, 0.05)
    pop(41.4, 0.14)                                           # 5 phoi banh
    crowd_murmur(44.0, 7.6, 0.07); gull(48.6, 0.08, pan=-0.3)
    boing(51.4, 0.10)                                         # 6 ca bai phoi do
    crowd_murmur(54.0, 7.6, 0.08); creak(56.0, 1.4, 0.08)
    whoosh(59.4, 2.6, 0.11); boing(61.6, 0.11)                # 7 quay guong
    pop(64.6, 0.14); sizzle(66.0, 4.6, 0.07)
    for i in range(5):
        plop(67.2 + i * 1.05, 0.13, pan=0.25)                 # 8 sup kem
    waves_amb(74.0, 8.6, 0.11, dark=True); yawn(78.6, 0.10)
    boing(81.4, 0.10)                                         # 9 bien toi
    creak(85.0, 1.6, 0.09); whoosh(86.6, 2.2, 0.10)
    boing(89.6, 0.12); boing(91.2, 0.10)                      # 10 bam chat
    arp(94.6, [523, 659, 784], gain=0.11); ting(98.6, 0.11, 2093)
    shimmer(99.6, 3.0, 0.05)                                  # 11 hai dang cho
    engine(103.6, 8.8, 0.12); whoosh(106.6, 3.0, 0.11)
    crowd_murmur(108.6, 3.6, 0.06); bip(111.6, 0.12, count=2)  # 12 chay doc bai
    whoosh(115.6, 3.2, 0.13); shimmer(117.6, 4.6, 0.06)
    ting(121.6, 0.12, 2093)                                   # 13 bung sang
    creak(124.6, 1.8, 0.08); whoosh(127.6, 4.2, 0.15)
    arp(130.6, [659, 784, 988, 1319], gap=0.12, gain=0.12)    # 14 ve troi
    arp(133.8, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    splash(137.6, 3.6, 0.11); gull(140.6, 0.09); bip(141.8, 0.11, count=2)  # 15
    splash(144.2, 6.4, 0.13); pop(147.6, 0.14)
    arp(149.6, [784, 988, 1175], gain=0.10)                   # 16 tam bien
    pop(154.6, 0.15)
    for i in range(3):
        plop(156.2 + i * 1.3, 0.09, pan=-0.2 + i * 0.2)       # 17 dua tuoi
    gull(159.4, 0.07, pan=-0.3)
    shimmer(162.4, 6.4, 0.06); arp(164.6, [1047, 1319, 1568, 2093],
                                    gap=0.12, gain=0.10)
    pop(167.6, 0.15); bip(168.6, 0.10, count=2)               # 18 trang xep hang

    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix * (0.89 / peak)
    rel = int(0.6 * SR)
    mix[-rel:] *= np.linspace(1, 0, rel)[:, None]
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return path


# ---------------------------------------------------------------- SRT / thumb / SEO
def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(path):
    lines = []
    for i, sc in enumerate(SCENES, 1):
        lines.append(f"{i}\n{ts(sc['start'] + 0.25)} --> {ts(sc['end'] - 0.30)}\n"
                     f"{sc['speaker']}: {sc['text']}\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def make_thumbnail(path):
    st = Stage(_bg("dawn"))
    waves(st, 1.6)
    palm(st, 76, 1074, 330, 1.6, lean=1)
    gulls(st, 1.6, n=2)
    st.scooter(556, 1078, 360, t=1.6)
    mx, my, r = 556 + 360 * 0.30, 1078 - 360 * 0.98, 68
    beam_to(st, mx, my, 280, 1030, 170, 1.6, alpha=115)
    st.tu(218, 1064, 492, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 436, 1064, 398, expr="ngac", pose="point_up", blink=0,
              look=0.8)
    mirror_sun(st, mx, my, r, 1.6, expr="yawn", stalk_to=(mx - 22, my + 116))
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("MẶT TRỜI", (255, 214, 64)),
                                    ("MẮC VÀO GƯƠNG!", (255, 255, 255)),
                                    ("GẬP GƯƠNG LÀ TỐI OM?!", (140, 220, 255)))):
        size = 132 if i < 2 else 66
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 52 + i * 140 if i < 2 else 356
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 130, 30, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE20", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "NẮNG THEO TÚ — CẢ BÃI BIỂN RẮC RỐI!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 120, 110, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE20.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE20"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE20.mp4", "srt": "XE20.srt",
                    "thumbnail": "XE20.jpg", "seo_json": "XE20-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE20.json",
                    "engine": "engine/render_xe20.py"}
    seo.setdefault("declarations", {"made_for_kids": None, "ai_content": None,
                                    "note": "Chưa tự khai — chờ quyết định của Tu khi đăng"})
    seo["voice_status"] = ("HOLD — chờ TTS tiếng Việt: bản này có nhạc nền + "
                           "SFX + phụ đề đốt/SRT, chưa có giọng thoại; "
                           "mux giọng sau theo SRT, không render lại hình")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(seo, f, ensure_ascii=False, indent=2)
    return path


# ---------------------------------------------------------------- render doan
def render_segment(t0, t1, out_path):
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
           "-pix_fmt", "yuv420p", "-r", str(FPS), out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    frames = int(round((t1 - t0) * FPS))
    for i in range(frames):
        t = t0 + i / FPS
        proc.stdin.write(draw_frame(t).tobytes())
        if i % 150 == 0:
            print(f"seg {t0}-{t1} frame {i}/{frames} t={t:.1f}", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "replace")
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg loi {proc.returncode}:\n{err[-2000:]}")
    print(f"seg {t0}-{t1} DONE {out_path}", flush=True)
    return out_path


def make_stills(out_path, times):
    cols = 4
    rows = math.ceil(len(times) / cols)
    pw, ph = 360, 640
    sheet = Image.new("RGB", (cols * pw, rows * (ph + 34)), (24, 28, 40))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT_B, 20)
    for i, t in enumerate(times):
        img = draw_frame(t).resize((pw, ph), Image.LANCZOS)
        x, y = (i % cols) * pw, (i // cols) * (ph + 34)
        sheet.paste(img, (x, y + 34))
        sc = scene_at(t)
        d.text((x + 10, y + 7), f"t={t:.1f}s canh {sc['scene']} {sc['speaker']}",
               font=f, fill=(255, 240, 205))
    sheet.save(out_path, quality=90)
    return out_path


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if what == "stills":
        times = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else \
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108,
             118, 128, 138, 147, 156, 165]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
    elif what == "seo":
        print(write_seo(sys.argv[2]))
