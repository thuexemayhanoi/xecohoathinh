"""Render tron tap XE18 "Gio co so lui" (156s, 18 canh, kich-ban/XE18.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE15).
Gag: quat tren mu Tu luu gio roi phat nguoc khi quay nguoc chieu -> khan bay
nguoc, dieu roi; quay xuoi tra gio thi la kho bay nguoc ve san vua quet;
xa not gio vao bao dung la, san sach, chot toc gia cua bac truong doan trong bao.
Am thanh: NHAC-018 + SFX-069..072 ke thua xe18 + SFX synth gio nguoc/quat/
dieu phanh phach/la xao xac/choi quet/bao la/bip xe. GIONG THOAI: HOLD cho TTS.
Ke thua Stage/sprites tu render_xe14 (tu.py/chars.py).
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
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_xe14 as B
from render_xe14 import Stage, blink_at, FONT_B, FONT_R, W, H, FPS, S, D
from tu import OUTLINE
from render_xe01 import clamp, lerp, ease, seg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE18.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (120, 230, 170)}
TEAL = (13, 178, 160, 255)
LEAF_COLS = [(232, 150, 52, 255), (214, 110, 44, 255), (240, 190, 70, 255),
             (196, 84, 52, 255), (160, 190, 80, 255)]


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="co"):
    """co: dong co tha dieu | san: san vua quet | goc: goc san co bao la."""
    def make():
        img = Image.new("RGB", (W, H), (140, 210, 250))
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(20):
            c = (int(lerp(92, 202, i / 19)), int(lerp(184, 242, i / 19)), 252)
            d.rectangle([0, int(H * 0.66 * i / 20), W,
                         int(H * 0.66 * (i + 1) / 20) + 1], fill=c)
        d.ellipse([D(566), D(36), D(670), D(140)], fill=(255, 224, 92, 255),
                  outline=(255, 176, 0, 255), width=4)
        for i in range(8):
            a = i * math.pi / 4 + 0.4
            d.line([(D(618 + math.cos(a) * 60), D(88 + math.sin(a) * 60)),
                    (D(618 + math.cos(a) * 80), D(88 + math.sin(a) * 80))],
                   fill=(255, 196, 40, 255), width=5)
        # doi xa
        d.polygon([(D(-20), D(760)), (D(150), D(600)), (D(330), D(700)),
                   (D(500), D(590)), (D(740), D(740)), (D(740), D(900)),
                   (D(-20), D(900))], fill=(126, 206, 120, 255), outline=OUTLINE)
        d.polygon([(D(-20), D(840)), (D(220), D(720)), (D(460), D(810)),
                   (D(740), D(720)), (D(740), D(980)), (D(-20), D(980))],
                  fill=(102, 192, 102, 255), outline=OUTLINE)
        # cay xa hai ben
        for (px, py, s) in ((64, 830, 1.0), (656, 820, 0.92), (128, 880, 0.7)):
            d.rectangle([D(px - 8 * s), D(py - 70 * s), D(px + 8 * s), D(py)],
                        fill=(120, 80, 48, 255), outline=OUTLINE)
            for (dx, dy, r) in ((-34, -86, 40), (0, -118, 52), (36, -84, 40)):
                d.ellipse([D(px + (dx - r) * s), D(py + (dy - r * 0.8) * s),
                           D(px + (dx + r) * s), D(py + (dy + r * 0.8) * s)],
                          fill=(58, 164, 92, 255), outline=OUTLINE)
        if variant in ("san", "goc"):
            # nha sau san: tuong + mai ngoi + cua so
            d.rectangle([D(430), D(560), D(740), D(920)],
                        fill=(255, 238, 205, 255), outline=OUTLINE, width=3)
            d.polygon([(D(408), D(566)), (D(586), D(452)), (D(762), D(566))],
                      fill=(214, 92, 64, 255), outline=OUTLINE)
            for i in range(5):
                yy = 500 + i * 15
                d.line([(D(470 - i * 14), D(yy)), (D(700 + i * 14), D(yy))],
                       fill=(184, 70, 48, 255), width=3)
            d.rounded_rectangle([D(492), D(640), D(596), D(744)], radius=D(12),
                                fill=(170, 226, 250, 255), outline=OUTLINE, width=3)
            d.line([(D(544), D(640)), (D(544), D(744))], fill=OUTLINE, width=3)
            d.line([(D(492), D(692)), (D(596), D(692))], fill=OUTLINE, width=3)
            d.rounded_rectangle([D(628), D(700), D(706), D(920)], radius=D(14),
                                fill=(150, 96, 56, 255), outline=OUTLINE, width=3)
            d.ellipse([D(640), D(800), D(656), D(816)], fill=(255, 214, 64, 255),
                      outline=OUTLINE)
            # hang rao trai
            for i in range(6):
                x = 8 + i * 52
                d.rectangle([D(x), D(770), D(x + 30), D(920)],
                            fill=(222, 190, 140, 255), outline=OUTLINE)
            d.rectangle([D(0), D(806), D(320), D(830)],
                        fill=(196, 158, 104, 255), outline=OUTLINE)
        # mat dat tien canh
        if variant == "co":
            d.rectangle([0, D(920), W, H], fill=(92, 188, 92, 255))
            d.rectangle([0, D(920), W, D(950)], fill=(126, 214, 110, 255))
            d.polygon([(D(250), H), (D(360), D(950)), (D(430), D(950)),
                       (D(590), H)], fill=(238, 214, 160, 255))
            for i in range(42):
                x = (i * 173) % 720
                y = 962 + (i * 41) % 300
                if 300 < x < 520 and y > 1030:
                    continue
                d.line([(D(x), D(y)), (D(x - 5), D(y - 22))],
                       fill=(52, 150, 70, 255), width=3)
                d.line([(D(x), D(y)), (D(x + 6), D(y - 24))],
                       fill=(52, 150, 70, 255), width=3)
                if i % 3 == 0:
                    d.ellipse([D(x - 7), D(y - 34), D(x + 7), D(y - 20)],
                              fill=(255, 150, 180, 255) if i % 6 == 0
                              else (255, 230, 110, 255), outline=OUTLINE)
        else:
            # san be tong vua quet + vien co
            d.rectangle([0, D(900), W, H], fill=(92, 188, 92, 255))
            d.polygon([(D(-20), D(1010)), (D(740), D(1010)), (D(740), H),
                       (D(-20), H)], fill=(216, 208, 192, 255), outline=OUTLINE)
            d.polygon([(D(-20), D(1010)), (D(740), D(1010)), (D(740), D(1042)),
                       (D(-20), D(1042))], fill=(234, 226, 210, 255))
            for i in range(1, 5):
                x = i * 144
                d.line([(D(x), D(1014)), (D(x - 30), H)],
                       fill=(190, 182, 166, 255), width=3)
            for yy in (1108, 1196):
                d.line([(0, D(yy)), (W, D(yy))], fill=(190, 182, 166, 255), width=3)
            # vet choi quet
            for i in range(9):
                x = 60 + i * 74
                d.arc([D(x - 46), D(1022), D(x + 46), D(1086)], start=15,
                      end=165, fill=(196, 188, 170, 255), width=3)
            for i in range(18):
                x = (i * 211) % 720
                y = 928 + (i * 29) % 62
                d.line([(D(x), D(y)), (D(x - 5), D(y - 20))],
                       fill=(52, 150, 70, 255), width=3)
                if i % 4 == 0:
                    d.ellipse([D(x - 6), D(y - 30), D(x + 6), D(y - 18)],
                              fill=(255, 150, 180, 255), outline=OUTLINE)
        return img.convert("RGBA")
    return B.cached((f"bg18{variant}",), make)


# ---------------------------------------------------------------- dao cu XE18
def fan(st, cx, cy, r, t, direction=-1, speed=9.0, on=True, label=None,
        gauge=None):
    """Quat mini tren mu: direction -1 quay nguoc (phat gio nguoc), +1 quay xuoi.
    gauge 0..1 = luong gio luu con lai (thanh nho duoi quat)."""
    if on:
        for i in range(3):  # vong gio xoay quanh quat
            a0 = direction * t * speed * 0.55 + i * 2.09
            pts = []
            for j in range(9):
                a = a0 + direction * j * 0.16
                rr = r + 12 + j * 3.2
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            st.line(pts, (120, 220, 245, 210), 6)
            ex, ey = pts[-1]
            st.poly([(ex, ey), (ex - direction * 16, ey - 9),
                     (ex - direction * 4, ey + 12)], (120, 220, 245, 230),
                    outline=None)
    st.el(cx - r, cy - r, cx + r, cy + r, (240, 248, 255, 255), OUTLINE, 4)
    st.el(cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86,
          (190, 232, 250, 255), outline=None)
    ang = direction * t * speed if on else 0.7
    for i in range(3):
        a = ang + i * 2.094
        bx, by = cx + math.cos(a) * r * 0.52, cy + math.sin(a) * r * 0.52
        # canh quat hinh giot lech
        px, py = -math.sin(a), math.cos(a)
        st.poly([(cx + px * r * 0.10, cy + py * r * 0.10),
                 (bx + px * r * 0.34, by + py * r * 0.34),
                 (cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82),
                 (bx - px * r * 0.16, by - py * r * 0.16)],
                (255, 150, 60, 255) if direction < 0 else TEAL, OUTLINE)
    st.el(cx - r * 0.20, cy - r * 0.20, cx + r * 0.20, cy + r * 0.20,
          (255, 214, 64, 255), OUTLINE, 3)
    if not on:
        st.line([(cx - r * 0.7, cy - r * 0.7), (cx + r * 0.7, cy + r * 0.7)],
                (232, 64, 64, 255), 8)
        st.line([(cx + r * 0.7, cy - r * 0.7), (cx - r * 0.7, cy + r * 0.7)],
                (232, 64, 64, 255), 8)
    if label:
        st.badge(cx, cy - r - 30, label, 27,
                 (232, 64, 64, 255) if direction < 0 else (13, 148, 138, 255))
    if gauge is not None:
        gw = r * 1.9
        gy0 = cy - r - (96 if label else 44)
        st.rr(cx - gw / 2, gy0, cx + gw / 2, gy0 + 24, 12,
              (24, 28, 40, 235), (255, 255, 255, 255), 3)
        if gauge > 0.02:
            st.rr(cx - gw / 2 + 5, gy0 + 5,
                  cx - gw / 2 + 5 + (gw - 10) * clamp(gauge), gy0 + 19, 7,
                  (255, 170, 40, 255), outline=None)
        st.text(cx, gy0 + 12, "GIÓ LƯU", 17, (255, 255, 255, 255), stroke=2)
    return (cx, cy)


def fan_on_cap(st, gx, gy, h, t, direction=-1, speed=9.0, on=True,
               label=None, gauge=None, r=54):
    """Quat gan canh mu Tu (khong che mat, khong che xe tren mu)."""
    cx, cy = gx + h * 0.30, gy - h - 58
    st.line([(gx + h * 0.16, gy - h - 18), (cx - r * 0.5, cy + r * 0.55)],
            (52, 58, 74, 255), 10)
    return fan(st, cx, cy, r, t, direction, speed, on, label, gauge)


def scarf_flow(st, gx, gy, h, t, direction=1, strength=1.0):
    """Duoi khan xanh ngoc bay: direction +1 bay nguoc ve phia truoc (phai),
    -1 bay xuoi ve sau (trai)."""
    nx, ny = gx + h * 0.08, gy - h * 0.545
    length = h * 0.52 * strength
    pts_top, pts_bot = [], []
    for i in range(9):
        k = i / 8
        x = nx + direction * length * k
        y = ny - math.sin(k * math.pi) * h * 0.07 \
            + math.sin(t * 9 - k * 6) * 13 * k
        wdt = h * 0.055 * (1 - k * 0.45)
        pts_top.append((x, y - wdt))
        pts_bot.append((x, y + wdt))
    st.poly(pts_top + pts_bot[::-1], TEAL, OUTLINE)
    for i in range(1, 8, 2):
        st.line([pts_top[i], pts_bot[i]], (10, 140, 128, 255), 5)
    ex, ey = pts_top[-1]
    for j in range(3):  # tua rua dau khan
        st.line([(ex, ey + j * 9), (ex + direction * 20,
                                    ey + j * 9 + math.sin(t * 11 + j) * 6)],
                TEAL, 6)


def wind_spirals(st, t, direction=1, n=5, y0=430, y1=820, col=(255, 255, 255)):
    """Vet gio xoay chay theo chieu gio (direction +1 sang phai)."""
    for i in range(n):
        k = (t * 0.42 + i / n) % 1.0
        x = lerp(-120, 840, k) if direction > 0 else lerp(840, -120, k)
        y = lerp(y0, y1, (i * 0.37) % 1.0) + math.sin(t * 3.4 + i * 2.1) * 16
        pts = [(x + direction * j * 22,
                y + math.sin(j * 1.15 + t * 7 + i) * 15) for j in range(6)]
        st.line(pts, col + (205,), 7)
        ex, ey = pts[-1]
        st.poly([(ex + direction * 20, ey), (ex - direction * 2, ey - 13),
                 (ex - direction * 2, ey + 13)], col + (220,), outline=None)


def kite(st, cx, cy, s, col, t, tilt=0.0, anchor=None, tail=True):
    sway = math.sin(t * 2.6 + cx * 0.01) * 0.16 + tilt
    ca, sa = math.cos(sway), math.sin(sway)

    def P(dx, dy):
        return (cx + (dx * ca - dy * sa) * s, cy + (dx * sa + dy * ca) * s)
    if anchor:
        mx = (cx + anchor[0]) / 2 + math.sin(t * 2.2 + cx) * 26
        my = (cy + anchor[1]) / 2 + 60
        pts = []
        for i in range(13):
            k = i / 12
            x = (1 - k) ** 2 * anchor[0] + 2 * (1 - k) * k * mx + k * k * cx
            y = (1 - k) ** 2 * anchor[1] + 2 * (1 - k) * k * my \
                + k * k * (cy + 70 * s)
            pts.append((x, y))
        st.line(pts, (52, 58, 74, 190), 3)
    st.poly([P(0, -86), P(62, -6), P(0, 96), P(-62, -6)], col, OUTLINE)
    st.poly([P(0, -86), P(62, -6), P(0, -6)], (255, 255, 255, 120), outline=None)
    st.line([P(0, -86), P(0, 96)], OUTLINE, 4)
    st.line([P(-62, -6), P(62, -6)], OUTLINE, 4)
    st.el(cx - 13 * s, cy - 19 * s, cx + 13 * s, cy + 7 * s,
          (255, 255, 255, 255), OUTLINE, 3)
    if tail:
        pts = [P(math.sin(t * 5 + j * 1.2) * 16, 96 + j * 30) for j in range(6)]
        st.line(pts, OUTLINE, 4)
        for j, (x, y) in enumerate(pts[1:], 1):
            c2 = LEAF_COLS[j % len(LEAF_COLS)]
            st.poly([(x - 17 * s, y - 9 * s), (x, y), (x - 17 * s, y + 9 * s)],
                    c2, OUTLINE)
            st.poly([(x + 17 * s, y - 9 * s), (x, y), (x + 17 * s, y + 9 * s)],
                    c2, OUTLINE)


def leaf_shape(st, x, y, s, col, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for (dx, dy) in ((0, -16), (11, -4), (7, 12), (0, 17), (-7, 12), (-11, -4)):
        pts.append((x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s))
    st.poly(pts, col, OUTLINE)
    st.line([(x - ca * 13 * s, y - sa * 13 * s),
             (x + ca * 15 * s, y + sa * 15 * s)], (120, 76, 36, 255), 3)


def leaves_flow(st, t, n=22, direction=1, y0=560, y1=1020, speed=0.30):
    for i in range(n):
        k = (t * speed + (i * 0.618) % 1.0) % 1.0
        x = lerp(-60, 780, k) if direction > 0 else lerp(780, -60, k)
        y = lerp(y0, y1, (i * 0.37) % 1.0) + math.sin(t * 4.6 + i * 1.7) * 30
        leaf_shape(st, x, y, 0.85 + (i % 3) * 0.22, LEAF_COLS[i % 5],
                   t * (3 + i % 4) * direction + i)


def leaves_to_bag(st, t, bx, by, n=24):
    """La bay nguoc chui vao mieng bao (bx,by)."""
    for i in range(n):
        k = (t * 0.34 + (i * 0.618) % 1.0) % 1.0
        sx = 60 + (i * 173) % 560
        sy = 980 + (i * 53) % 70
        x = lerp(sx, bx, ease(k, "io")) + math.sin(k * 9 + i) * 34 * (1 - k)
        y = lerp(sy, by, ease(k, "io")) - math.sin(k * math.pi) * 150
        if k < 0.96:
            leaf_shape(st, x, y, 0.9, LEAF_COLS[i % 5], t * 5 + i)


def leaf_pile(st, cx, cy, wdt, hgt, t, rustle=0.0):
    if wdt < 30 or hgt < 12:
        return
    st.el(cx - wdt / 2, cy - hgt, cx + wdt / 2, cy + hgt * 0.28,
          (196, 110, 44, 255), OUTLINE, 3)
    st.el(cx - wdt * 0.32, cy - hgt * 1.18, cx + wdt * 0.30, cy - hgt * 0.1,
          (214, 138, 58, 255), OUTLINE, 3)
    for i in range(34):
        fx = ((i * 0.618) % 1.0 - 0.5) * wdt * 0.92
        fy = -((i * 0.37) % 1.0) * hgt * (1 - abs(fx) / (wdt / 2 + 1)) \
            + math.sin(t * 8 + i * 2.3) * 5 * rustle
        leaf_shape(st, cx + fx, cy + fy, 0.95, LEAF_COLS[i % 5], i * 1.3)


def leaf_bag(st, cx, base_y, s=1.0, fill=0.4, t=0.0, open_mouth=True,
             tied=False, tremble=0.0):
    """Bao dung la: phinh theo fill, mieng mo/hop, buoc khi tied."""
    sh = math.sin(t * 13) * 4 * tremble
    cx = cx + sh
    wdt = (150 + 90 * fill) * s
    hgt = (210 + 90 * fill) * s
    st.shadow(cx, base_y, wdt * 1.05)
    st.poly([(cx - wdt * 0.34, base_y - hgt), (cx + wdt * 0.34, base_y - hgt),
             (cx + wdt / 2, base_y - hgt * 0.34),
             (cx + wdt * 0.42, base_y), (cx - wdt * 0.42, base_y),
             (cx - wdt / 2, base_y - hgt * 0.34)],
            (96, 168, 92, 255), OUTLINE)
    st.poly([(cx - wdt * 0.34, base_y - hgt), (cx, base_y - hgt),
             (cx - wdt * 0.1, base_y), (cx - wdt * 0.42, base_y),
             (cx - wdt / 2, base_y - hgt * 0.34)],
            (76, 146, 78, 255), outline=None)
    for i in range(7):  # la in tren bao / la that tho ra
        lx = cx - wdt * 0.3 + i * wdt * 0.1
        ly = base_y - hgt * (0.28 + (i % 3) * 0.2)
        leaf_shape(st, lx, ly, 0.62 * s, LEAF_COLS[i % 5], i * 0.9)
    my = base_y - hgt
    if tied:
        st.poly([(cx - 34 * s, my), (cx + 34 * s, my), (cx + 14 * s, my - 52 * s),
                 (cx - 14 * s, my - 52 * s)], (76, 146, 78, 255), OUTLINE)
        st.line([(cx - 40 * s, my - 6), (cx + 40 * s, my - 6)],
                (214, 92, 64, 255), 9)
        st.el(cx - 12 * s, my - 22 * s, cx + 12 * s, my + 2 * s,
              (214, 92, 64, 255), OUTLINE, 3)
    elif open_mouth:
        mw = wdt * 0.44
        st.el(cx - mw, my - 34 * s, cx + mw, my + 34 * s,
              (52, 96, 58, 255), OUTLINE, 4)
        st.el(cx - mw * 0.82, my - 20 * s, cx + mw * 0.82, my + 20 * s,
              (34, 66, 42, 255), outline=None)
        for i in range(6):
            lx = cx - mw * 0.62 + i * mw * 0.25
            leaf_shape(st, lx, my - 20 * s + math.sin(t * 9 + i) * 5 * (0.4 + tremble),
                       0.72 * s, LEAF_COLS[i % 5], i * 1.1)
    return (cx, my)


def broom(st, cx, base_y, t, sweep=0.0, tilt=0.32):
    ang = tilt + math.sin(t * 5.2) * 0.22 * sweep
    hx = cx + math.sin(ang) * 300
    hy = base_y - math.cos(ang) * 300
    st.line([(cx, base_y - 64), (hx, hy)], (150, 96, 56, 255), 13)
    for i in range(-4, 5):
        st.line([(cx, base_y - 66),
                 (cx + i * 17 + math.sin(t * 5.2) * 8 * sweep, base_y)],
                (232, 196, 92, 255), 8)
    st.rr(cx - 34, base_y - 92, cx + 34, base_y - 58, 10,
          (214, 92, 64, 255), OUTLINE, 3)


def wig(st, cx, cy, s=1.0, t=0.0):
    """Toc gia mau xam mem mem."""
    for i in range(7):
        dx = (i - 3) * 21 * s
        top = cy - (52 - abs(i - 3) * 7) * s
        st.line([(cx + dx, cy + 26 * s),
                 (cx + dx * 1.12 + math.sin(t * 6 + i) * 3, top + 26 * s),
                 (cx + dx * 0.8, top)], (168, 172, 182, 255), int(15 * s))
    st.el(cx - 72 * s, cy - 58 * s, cx + 72 * s, cy + 30 * s,
          (186, 190, 200, 150), outline=None)
    for i in range(5):
        dx = (i - 2) * 26 * s
        st.arc(cx + dx - 22 * s, cy - 62 * s, cx + dx + 22 * s, cy + 6 * s,
               180, 350, (140, 146, 158, 255), max(3, int(6 * s)))


def kid(st, kind, gx, gy, h, expr, pose, t, look=0.8, squash=1.0):
    st.person(kind, gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, gx * 0.01), look=look, squash=squash)


def tears(st, cx, cy, t):
    for sgn in (-1, 1):
        for i in range(3):
            k = (t * 1.7 + i / 3 + (0.2 if sgn > 0 else 0)) % 1.0
            x = cx + sgn * (34 + k * 30)
            y = cy + k * 74
            st.poly([(x, y - 13), (x + 8, y + 6), (x - 8, y + 6)],
                    (110, 200, 245, 235), outline=None)


def law_panel(st, cx, cy, t):
    """Bang giai thich luat: quat luu gio -> quay nguoc -> phat nguoc."""
    st.rr(cx - 168, cy - 126, cx + 168, cy + 126, 26,
          (255, 252, 240, 248), OUTLINE, 4)
    st.text(cx, cy - 96, "QUẠT LƯU GIÓ", 32, (232, 64, 64, 255), stroke=2)
    fan(st, cx - 92, cy - 6, 50, t, direction=-1, speed=8.0)
    st.text(cx - 92, cy + 72, "quay ngược", 24, (24, 28, 40, 255))
    for i in range(3):
        yy = cy - 52 + i * 44
        pts = [(cx - 22 + j * 24, yy + math.sin(j * 1.6 + t * 8) * 9)
               for j in range(5)]
        st.line(pts, (13, 178, 160, 255), 8)
        st.poly([(cx + 92, yy), (cx + 64, yy - 13), (cx + 64, yy + 13)],
                TEAL, outline=None)
    st.text(cx + 82, cy + 72, "gió ngược!", 24, (13, 120, 110, 255))
    st.text(cx, cy + 104, "gió hôm qua → thổi ngược", 22,
            (90, 96, 110, 255))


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


KITE_COLS = [(232, 64, 64, 255), (64, 130, 220, 255), (255, 170, 40, 255),
             (150, 110, 230, 255)]


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "co" if sn <= 6 else ("san" if sn <= 12 else "goc")
    st = Stage(_bg(variant))
    st.clouds(t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))

    if sn == 1:  # khan bay nguoc, dieu roi (hook 3s)
        k = seg(lt, 0.2, 2.8)
        wind_spirals(st, t, direction=1, n=5, y0=400, y1=760)
        for i, (kx, ky0) in enumerate(((520, 430), (632, 520), (438, 560))):
            ky = lerp(ky0, ky0 + 210, k) + math.sin(t * 6 + i * 2) * 12
            kite(st, kx, ky, 0.82, KITE_COLS[i], t + i, tilt=0.5 * k,
                 anchor=(kx - 60, gy - 190))
        st.tu(238, gy + bob, 452, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        scarf_flow(st, 238, gy + bob, 452, t, direction=1, strength=1.15)
        fan_on_cap(st, 238, gy + bob, 452, t, direction=-1, speed=13,
                   gauge=1.0)
        st.badge(350, 252, "KHĂN BAY NGƯỢC?!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na chi quat quay nguoc
        wind_spirals(st, t, direction=1, n=4, y0=460, y1=800)
        kite(st, 600, 700 + math.sin(t * 5) * 14, 0.78, KITE_COLS[1], t,
             tilt=0.45, anchor=(560, gy - 180))
        kite(st, 486, 790, 0.7, KITE_COLS[2], t + 2, tilt=0.7,
             anchor=(470, gy - 170))
        st.person("na", 162, gy, 420, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(392, gy, 428, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.7, t=t)
        scarf_flow(st, 392, gy, 428, t, direction=1)
        fan_on_cap(st, 392, gy, 428, t, direction=-1, speed=12,
                   label="QUAY NGƯỢC!", gauge=0.95)
        st.bubble(268, 452, "quạt quay ngược chiều kìa!", 30, tail=(240, 552),
                  fill=(240, 230, 255, 255))
        st.badge(340, 252, "QUẠT TRÊN MŨ QUAY NGƯỢC!", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:  # Tu: quay cho mat thoi ma
        wind_spirals(st, t, direction=1, n=5, y0=430, y1=840)
        leaves_flow(st, t, n=14, direction=1, y0=620, y1=980, speed=0.36)
        kite(st, 590, 760 + math.sin(t * 4.4) * 16, 0.8, KITE_COLS[0], t,
             tilt=0.6, anchor=(548, gy - 180))
        st.tu(300, gy + bob, 458, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        scarf_flow(st, 300, gy + bob, 458, t, direction=1, strength=1.2)
        fan_on_cap(st, 300, gy + bob, 458, t, direction=-1, speed=13,
                   gauge=0.92)
        st.sweat(300, gy - 540, t, n=4)
        st.bubble(330, 448, "mình quay cho mát thôi mà?", 31, tail=(320, 548),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "SAO GIÓ NGƯỢC THẾ?!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:  # Na giai thich luat + bang so do
        wind_spirals(st, t, direction=1, n=3, y0=760, y1=940)
        law_panel(st, 520, 472, t)
        st.tu(166, gy, 424, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        scarf_flow(st, 166, gy, 424, t, direction=1, strength=0.9)
        fan_on_cap(st, 166, gy, 424, t, direction=-1, speed=11, gauge=0.9)
        st.person("na", 408, gy, 420, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.badge(350, 252, "QUẠT LƯU GIÓ — PHÁT NGƯỢC!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # Bap: dieu roi, lu tre khoc
        wind_spirals(st, t, direction=1, n=3, y0=480, y1=760)
        for i, kx in enumerate((112, 622)):
            kid(st, ("khach2", "khach")[i], kx, gy,
                248, "lo", "cover_mouth", t + i, look=-0.6 if i else 0.6)
            tears(st, kx, gy - 200, t + i)
        st.person("bap", 262, gy, 414, expr="lo", pose="point",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(452, gy, 418, expr="lo", pose="plead",
              blink=blink_at(t), look=-0.7, t=t)
        scarf_flow(st, 452, gy, 418, t, direction=1, strength=0.85)
        fan_on_cap(st, 452, gy, 418, t, direction=-1, speed=10, gauge=0.88)
        kite(st, 150, gy - 66, 0.7, KITE_COLS[0], t, tilt=1.15, anchor=None)
        kite(st, 574, gy - 66, 0.7, KITE_COLS[1], t + 1, tilt=-1.15, anchor=None)
        st.bubble(356, 452, "diều rơi hết, các em khóc kìa!", 30,
                  tail=(320, 552), fill=(255, 240, 205, 255))
        st.badge(350, 252, "ĐÀN DIỀU RƠI HẾT RỒI!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 6:  # Tu quay quat xuoi tra gio: dieu len, la bay ve san
        k = seg(lt, 1.2, 3.2)          # doi chieu quat
        rise = seg(lt, 3.0, 8.4)
        wind_spirals(st, t, direction=1, n=5, y0=420, y1=860)
        leaves_flow(st, t, n=int(6 + 18 * rise), direction=1, y0=640,
                    y1=1000, speed=0.42)
        for i, kx in enumerate((512, 628)):
            ky = lerp(790, 452, rise) + math.sin(t * 3.4 + i * 2) * 16
            kite(st, kx, ky, 0.8, KITE_COLS[i + 1], t + i,
                 tilt=lerp(0.6, 0.05, rise), anchor=(kx - 70, gy - 190))
            kid(st, ("khach", "khach2")[i], kx - 86, gy, 258,
                "cuoi" if rise > 0.4 else "lo", "point_up", t + i, look=0.7)
        st.tu(238, gy + bob, 446, expr="cuoi", pose="crank",
              blink=blink_at(t), look=1.0, t=t)
        scarf_flow(st, 238, gy + bob, 446, t,
                   direction=1 if k < 0.5 else -1, strength=1.05)
        fan_on_cap(st, 238, gy + bob, 446, t,
                   direction=-1 if k < 0.5 else 1, speed=13,
                   label="QUAY XUÔI!" if k >= 0.5 else None,
                   gauge=lerp(0.88, 0.55, rise))
        st.badge(350, 252, "TRẢ GIÓ CHO DIỀU NÈ!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:  # la bay nguoc ve san vua quet
        k = seg(lt, 0.6, 8.4)
        wind_spirals(st, t, direction=1, n=5, y0=500, y1=920)
        leaves_flow(st, t, n=26, direction=1, y0=600, y1=1010, speed=0.44)
        leaf_pile(st, 520, gy + 6, lerp(120, 330, k), lerp(36, 104, k), t,
                  rustle=0.7)
        broom(st, 648, gy + 4, t, tilt=0.42)
        st.person("na", 158, gy, 420, expr="ngac", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(348, gy, 420, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=1.0, t=t)
        scarf_flow(st, 348, gy, 420, t, direction=-1, strength=0.8)
        fan_on_cap(st, 348, gy, 420, t, direction=1, speed=11, gauge=0.5)
        st.bubble(262, 452, "lá bay ngược về sân rồi!", 31, tail=(240, 552),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "THỔI NGƯỢC CẢ ĐÁM LÁ!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 8:  # Bac cam choi ngo ngac, la day san
        leaves_flow(st, t, n=12, direction=1, y0=680, y1=1000, speed=0.3)
        leaf_pile(st, 440, gy + 4, 380, 132, t, rustle=0.5)
        st.bac(196, gy, 432, expr="ngac", pose="hold",
               blink=blink_at(t, 0.3), look=1.0)
        broom(st, 306, gy + 2, t, sweep=0.25, tilt=0.2)
        st.tu(596, gy, 404, expr="lo", pose="plead",
              blink=blink_at(t), look=-0.9, t=t)
        fan_on_cap(st, 596, gy, 404, t, direction=1, speed=8, gauge=0.46)
        st.bubble(300, 452, "sân bác vừa quét xong mà!", 31, tail=(250, 552),
                  fill=(210, 245, 225, 255))
        st.badge(350, 252, "LÁ LẠI VỀ ĐẦY SÂN!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # Tu xin loi, quat con luu gio
        leaf_pile(st, 540, gy + 4, 330, 122, t, rustle=1.0)
        leaves_flow(st, t, n=8, direction=1, y0=780, y1=1000, speed=0.22)
        st.tu(272, gy + bob * 0.5, 448, expr="lo", pose="plead",
              blink=blink_at(t), look=0.9, t=t)
        scarf_flow(st, 272, gy, 448, t, direction=-1, strength=0.7)
        fan_on_cap(st, 272, gy, 448, t, direction=1, speed=9,
                   label="CÒN GIÓ LƯU!", gauge=0.44)
        st.sweat(272, gy - 540, t, n=3)
        st.bubble(238, 448, "cháu xin lỗi, quạt chưa xả hết…", 30,
                  tail=(320, 548), fill=(255, 240, 205, 255))
        st.badge(350, 252, "QUẠT CHƯA XẢ HẾT GIÓ!", 44, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 10:  # Bap om bao la rung theo gio
        leaf_pile(st, 150, gy + 8, 240, 76, t, rustle=0.8)
        leaf_bag(st, 548, gy + 6, s=1.02, fill=0.35, t=t, tremble=1.0)
        leaves_flow(st, t, n=10, direction=1, y0=700, y1=1000, speed=0.26)
        st.person("bap", 356, gy, 422, expr="lo", pose="hug",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(112, gy, 400, expr="lo", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        fan_on_cap(st, 112, gy, 400, t, direction=1, speed=8, gauge=0.42)
        st.bubble(360, 452, "xả gió vào đâu bây giờ?", 31, tail=(360, 552),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "XẢ GIÓ VÀO ĐÂU ĐÂY?", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 11:  # Na mo bao, Tu huong quat vao bao
        k = seg(lt, 1.6, 5.0)
        leaf_pile(st, 128, gy + 8, 220, 70, t, rustle=0.8)
        bx, by = leaf_bag(st, 528, gy + 6, s=1.08, fill=0.38, t=t, tremble=0.5)
        st.person("na", 656, gy, 380, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=-0.9)
        st.tu(256, gy, 436, expr="cuoi", pose="point",
              blink=blink_at(t), look=1.0, squash=1.0 - 0.03 * k, t=t)
        scarf_flow(st, 256, gy, 436, t, direction=-1, strength=0.75)
        fx, fy = fan_on_cap(st, 256, gy, 436, t, direction=1, speed=12,
                            gauge=lerp(0.42, 0.3, k))
        if k > 0.15:  # con gio tu quat vao mieng bao
            for i in range(4):
                off = (i - 1.5) * 26
                pts = []
                for j in range(9):
                    kk = j / 8
                    pts.append((lerp(fx + 40, bx, kk),
                                lerp(fy, by - 16, kk) + off * (1 - kk * 0.6)
                                + math.sin(t * 10 + j * 1.4 + i) * 9))
                st.line(pts, (13, 178, 160, 235), 9)
            leaves_to_bag(st, t, bx, by - 14, n=20)
        st.bubble(320, 446, "hướng quạt vào bao lá này!", 30, tail=(330, 546),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "XẢ GIÓ VÀO BAO LÁ!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # la chui vao bao, san sach dan, bao phong
        k = seg(lt, 0.6, 8.2)
        leaf_pile(st, 150, gy + 8, lerp(300, 10, k), lerp(92, 6, k), t,
                  rustle=0.6)
        bx, by = leaf_bag(st, 516, gy + 6, s=1.1, fill=lerp(0.4, 1.0, k),
                          t=t, tremble=0.4)
        leaves_to_bag(st, t, bx, by - 14, n=26)
        wind_spirals(st, t, direction=1, n=3, y0=640, y1=900)
        st.tu(252, gy + bob, 444, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=1.0, t=t)
        scarf_flow(st, 252, gy + bob, 444, t, direction=-1, strength=0.8)
        fan_on_cap(st, 252, gy + bob, 444, t, direction=1, speed=12,
                   gauge=lerp(0.3, 0.05, k))
        st.sparkles(150, gy - 120, t, n=7, rad=110, col=(140, 230, 140, 255))
        st.badge(350, 252, "LÁ CHUI VÀO BAO LUÔN!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 13:  # Bac buoc bao, san bong loang
        leaf_bag(st, 602, gy + 6, s=0.98, fill=1.0, t=t, tied=True)
        for i in range(4):  # vet sang san sach
            x = 70 + i * 120 + math.sin(t * 2 + i) * 8
            st.line([(x, gy + 44), (x + 74, gy + 30)], (255, 255, 255, 200), 7)
        st.sparkles(220, gy - 60, t, n=8, rad=130, col=(255, 240, 160, 255))
        st.bac(378, gy, 428, expr="cuoi", pose="hold",
               blink=blink_at(t, 0.3), look=0.7)
        st.tu(168, gy, 424, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=0.9, t=t)
        fan_on_cap(st, 168, gy, 424, t, direction=1, speed=5, gauge=0.03)
        st.bubble(330, 452, "sân sạch hơn cả lúc bác quét!", 30,
                  tail=(380, 552), fill=(210, 245, 225, 255))
        st.badge(350, 252, "SÂN SẠCH BÓNG LOÁNG!", 44, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # quat het gio luu, gio mat dung chieu, dieu cao
        wind_spirals(st, t, direction=-1, n=3, y0=430, y1=720,
                     col=(190, 240, 255))
        for i, kx in enumerate((520, 632)):
            kite(st, kx, 448 + math.sin(t * 2.8 + i * 2) * 18, 0.8,
                 KITE_COLS[i], t + i, anchor=(kx - 76, gy - 190))
        leaf_bag(st, 606, gy + 6, s=0.88, fill=1.0, t=t, tied=True)
        st.person("na", 156, gy, 420, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(372, gy, 432, expr="cuoi", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        scarf_flow(st, 372, gy, 432, t, direction=-1, strength=0.85)
        fan_on_cap(st, 372, gy, 432, t, direction=1, speed=6,
                   label="HẾT GIÓ LƯU!", gauge=0.0)
        st.bubble(226, 452, "giờ quay chỉ mát thôi!", 31, tail=(220, 552),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "GIÓ MÁT ĐÚNG CHIỀU RỒI!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 15:  # dieu bay, san sach, gio ngoan; xe tren mu bip
        for i, kx in enumerate((492, 614)):
            kite(st, kx, 420 + (i % 2) * 90 + math.sin(t * 3 + i * 2) * 18,
                 0.78, KITE_COLS[i], t + i, anchor=(kx - 60, gy - 196))
            kid(st, ("khach2", "khach")[i], kx - 78, gy, 262,
                "tit", "cheer", t + i, look=0.7,
                squash=1.0 - 0.03 * abs(math.sin(t * 6 + i)))
        leaf_bag(st, 662, gy + 6, s=0.78, fill=1.0, t=t, tied=True)
        st.tu(196, gy, 446, expr="tit", pose="cheer",
              blink=0, look=0.9, squash=laugh_sq(), t=t)
        scarf_flow(st, 196, gy, 446, t, direction=-1, strength=0.8)
        fan_on_cap(st, 196, gy, 446, t, direction=1, speed=6, gauge=0.0)
        st.sound_waves(196, gy - 566, t, col=(255, 170, 40), n=3, big=0.8)
        st.text(196, gy - 664, "BÍP BÍP!", 34, (232, 130, 30, 255), stroke=2)
        st.sparkles(360, 620, t, n=8, rad=170)
        st.badge(350, 252, "DIỀU BAY — SÂN SẠCH — GIÓ NGOAN!", 40,
                 (64, 130, 220, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # Bap so bao, loi ra vat mem xam
        k = seg(lt, 2.4, 7.6)
        kite(st, 604, 440 + math.sin(t * 2.8) * 16, 0.76, KITE_COLS[3], t,
             anchor=(548, gy - 190))
        bx, by = leaf_bag(st, 520, gy + 6, s=1.1, fill=1.0, t=t,
                          open_mouth=True, tremble=0.3 * k)
        if k > 0.05:
            wig(st, bx, lerp(by + 6, by - 104, k), s=lerp(0.6, 1.18, k), t=t)
            st.text(bx - 30, by - 214, "cộm cộm…?", 32, (90, 96, 110, 255),
                    stroke=2)
        st.person("bap", 318, gy, 424, expr="ngac", pose="give",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(132, gy, 406, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        fan_on_cap(st, 132, gy, 406, t, direction=1, speed=5, gauge=0.0)
        st.bubble(330, 452, "trong bao có gì cộm cộm thế?", 30,
                  tail=(340, 552), fill=(255, 240, 205, 255))
        st.badge(350, 252, "TRONG BAO LÁ CÓ GÌ VẬY?", 44, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:  # toc gia cua bac! doi lai, ca nhom cuoi
        k = seg(lt, 1.0, 4.6)
        kite(st, 612, 430 + math.sin(t * 2.8) * 16, 0.76, KITE_COLS[0], t,
             anchor=(560, gy - 190))
        leaf_bag(st, 648, gy + 6, s=0.84, fill=0.95, t=t, open_mouth=True)
        # Bac khong doi mu bao hiem o canh nay de doi toc gia
        st.person("tho", 362, gy, 430, expr="ngac" if k < 0.6 else "tit",
                  pose="cover_ears" if k >= 0.6 else "wide",
                  blink=blink_at(t, 0.3), look=0.5,
                  squash=laugh_sq(1) if k >= 0.6 else 1.0)
        wx = lerp(560, 362, ease(k, "io"))
        wy = lerp(gy - 330, gy - 430 + 34, ease(k, "io")) \
            - math.sin(k * math.pi) * 90
        wig(st, wx, wy, s=1.02, t=t)
        st.tu(150, gy, 424, expr="tit", pose="cover_mouth",
              blink=0, look=1.0, squash=laugh_sq(), t=t)
        fan_on_cap(st, 150, gy, 424, t, direction=1, speed=5, gauge=0.0)
        st.person("bap", 540, gy, 398, expr="tit", pose="eat",
                  blink=0, look=-0.8, squash=laugh_sq(3))
        st.bubble(330, 446, "tóc giả của bác đấy!", 32, tail=(370, 546),
                  fill=(210, 245, 225, 255))
        st.badge(350, 252, "GIÓ THỔI BAY TÓC GIẢ!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    else:  # 18 chot: toc gia khong co so lui, Tu tat quat, yen binh
        wind_spirals(st, t, direction=-1, n=2, y0=460, y1=680,
                     col=(190, 240, 255))
        for i, kx in enumerate((540, 640)):
            kite(st, kx, 436 + i * 84 + math.sin(t * 2.8 + i * 2) * 16, 0.76,
                 KITE_COLS[i + 1], t + i, anchor=(kx - 70, gy - 190))
        leaf_bag(st, 636, gy + 6, s=0.88, fill=0.95, t=t, tied=True)
        st.person("tho", 488, gy, 426, expr="tit", pose="cover_ears",
                  blink=0, look=-0.6, squash=laugh_sq(2))
        wig(st, 488, gy - 426 + 34, s=1.02, t=t)
        st.person("na", 96, gy, 392, expr="tit", pose="cover_mouth",
                  blink=0, look=1.0, squash=laugh_sq())
        st.tu(268, gy, 434, expr="tit", pose="cheer",
              blink=0, look=0.9, squash=laugh_sq(4), t=t)
        scarf_flow(st, 268, gy, 434, t, direction=-1, strength=0.55)
        fan_on_cap(st, 268, gy, 434, t, direction=1, on=False,
                   label="TẮT QUẠT!", gauge=0.0)
        st.sparkles(360, 600, t, n=8, rad=160)
        st.badge(350, 252, "GIÓ CÓ SỐ LÙI!", 48, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)

    img = B.apply_camera(st.img, cam_at(t, sc))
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
    txt = "XE18 • GIÓ CÓ SỐ LÙI"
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
    rng = np.random.default_rng(18)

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

    def wind(t0, dur=7.0, gain=0.13, reverse=False, pan=0.0):
        """Gio vu vu: nguoc = cao do ha dan + swell nguoc."""
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(70) / 70,
                          mode="same") * 8.4
        tt = np.arange(length) / SR
        f = np.linspace(900, 380, length) if reverse else np.linspace(420, 760, length)
        whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.16
        swell = 0.4 + 0.6 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.22 * tt + pan))
        add((sig + whistle) * swell * env(length, 0.4) * gain, t0, pan=pan)

    def fan_whirr(t0, dur=6.0, gain=0.07, reverse=False):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        base = np.linspace(240, 170, length) if reverse else np.linspace(180, 250, length)
        ph = 2 * np.pi * np.cumsum(base) / SR
        am = 0.55 + 0.45 * np.sin(2 * np.pi * 13 * tt)
        sig = (np.sin(ph) + 0.4 * np.sin(3 * ph)) * am
        add(sig * env(length, 0.15) * gain, t0)

    def flutter(t0, dur=3.0, gain=0.13, pan=0.3):
        """Dieu phanh phach."""
        i = 0
        while i * 0.16 < dur:
            add(noise(0.09, gain * (0.6 + 0.4 * math.sin(i * 2.1)), lp=10,
                      decay=0.06), t0 + i * 0.16, pan=pan)
            i += 1

    def rustle(t0, dur=5.0, gain=0.13, pan=0.0):
        """La kho xao xac."""
        i = 0
        while i * 0.23 < dur:
            add(noise(0.16, gain * (0.55 + 0.45 * abs(math.sin(i * 1.7))),
                      lp=7, decay=0.1), t0 + i * 0.23,
                pan=pan + (0.25 if i % 2 else -0.25))
            i += 1

    def sweep(t0, dur=4.0, gain=0.14):
        i = 0
        while i * 0.85 < dur:
            add(noise(0.55, gain, lp=18, decay=0.4), t0 + i * 0.85,
                pan=-0.3 if i % 2 else 0.1)
            i += 1

    def suck(t0, dur=7.0, gain=0.15):
        """Gio + la bi hut vao bao."""
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(46) / 46,
                          mode="same") * 6.8
        f = np.linspace(300, 980, length)
        whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.20
        tt = np.arange(length) / SR
        swell = np.minimum(1.0, tt / 1.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * tt))
        add((sig + whistle) * swell * env(length, 0.3) * gain, t0)
        rustle(t0 + 0.6, dur - 1.2, 0.12, pan=0.2)

    def bip(t0, gain=0.15, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def ting(t0, gain=0.13, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.18):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.14):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    # nhac nen ke thua xe18: NHAC-018 ky ao dong co tha dieu (loop)
    p = B._asset("assets/nhac/NHAC-018*xe18.wav")
    if p:
        clip0 = B._read_wav(p)
        tcur = 0.0
        while tcur < DUR:
            clip = clip0.copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.60)
            tcur += len(clip) / SR - 2.0
    # SFX ke thua xe18
    for pat, t0, g in (("assets/sfx/SFX-069*xe18.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-070*xe18.wav", 21.3, 0.85),
                       ("assets/sfx/SFX-071*xe18.wav", 48.3, 0.9),
                       ("assets/sfx/SFX-072*xe18.wav", 147.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc canh: 0,3,12,21,30,39,48,57,66,
    # 75,84,93,102,111,120,129,138,147)
    wind(0.3, 2.6, 0.17, reverse=True); fan_whirr(0.3, 2.6, 0.08, reverse=True)
    flutter(0.8, 2.0, 0.13)                                   # 1 dieu roi
    wind(3.4, 8.4, 0.13, reverse=True); fan_whirr(3.4, 8.0, 0.06, reverse=True)
    flutter(6.0, 3.0, 0.11)                                   # 2 quat nguoc
    wind(12.4, 8.4, 0.15, reverse=True); rustle(14.0, 5.0, 0.11)
    fan_whirr(12.4, 8.0, 0.07, reverse=True)                  # 3 gio nguoc
    arp(21.6, [523, 659, 784], gain=0.11); wind(23.0, 7.0, 0.10, reverse=True)
    ting(27.6, 0.11, 1760)                                    # 4 luat
    flutter(30.6, 4.0, 0.14); boing(33.4, 0.11)
    wind(30.4, 8.4, 0.11, reverse=True)                       # 5 dieu roi, tre khoc
    pop(40.4, 0.16); fan_whirr(40.6, 8.0, 0.08)               # 6 quay xuoi
    wind(41.6, 6.4, 0.16); flutter(43.0, 3.4, 0.10, pan=-0.3)
    rustle(44.6, 3.4, 0.13, pan=0.35)
    wind(48.4, 8.4, 0.16, reverse=True); rustle(48.8, 7.6, 0.16)  # 7 la ve san
    boing(55.4, 0.12)
    sweep(57.6, 3.4, 0.13); rustle(59.0, 5.0, 0.12)           # 8 bac ngo ngac
    boing(63.6, 0.11)
    fan_whirr(66.4, 8.0, 0.06); rustle(68.0, 5.6, 0.11)       # 9 xin loi
    rustle(75.6, 6.4, 0.13); boing(80.6, 0.11)                # 10 bao rung
    arp(84.6, [523, 659, 784], gain=0.11); suck(86.4, 6.8, 0.13)  # 11 xa vao bao
    suck(93.4, 8.2, 0.16); fan_whirr(93.4, 8.0, 0.07)         # 12 la vao bao
    ting(100.6, 0.12, 2093)
    arp(102.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)    # 13 san sach
    sweep(105.6, 2.6, 0.09); ting(108.6, 0.10, 1760)
    wind(111.4, 8.4, 0.09); flutter(114.0, 3.0, 0.08, pan=-0.3)  # 14 gio mat
    arp(116.6, [659, 784, 988], gain=0.11)
    flutter(120.6, 4.0, 0.10); bip(124.6, 0.14, count=3)      # 15 dieu bay, bip
    arp(126.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    rustle(130.6, 4.6, 0.12); pop(135.6, 0.17)                # 16 com com
    boing(137.0, 0.13)
    pop(139.6, 0.18); arp(142.6, [784, 988, 1175], gain=0.11)  # 17 toc gia
    flutter(144.6, 2.6, 0.08, pan=0.3)
    pop(148.4, 0.14); wind(148.6, 6.4, 0.07)                  # 18 tat quat
    arp(150.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    bip(153.4, 0.11, count=2)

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
    st = Stage(_bg("co"))
    st.clouds(1.6)
    wind_spirals(st, 1.6, direction=1, n=4, y0=560, y1=860)
    leaves_flow(st, 1.6, n=16, direction=1, y0=700, y1=1010, speed=0.3)
    kite(st, 606, 580, 0.92, KITE_COLS[0], 1.6, tilt=0.55,
         anchor=(500, 900))
    kite(st, 648, 800, 0.78, KITE_COLS[1], 3.0, tilt=0.7, anchor=(600, 920))
    st.tu(224, 1064, 500, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    scarf_flow(st, 224, 1064, 500, 1.6, direction=1, strength=1.2)
    fan_on_cap(st, 224, 1064, 500, 1.6, direction=-1, speed=12, r=66,
               label="QUAY NGƯỢC!", gauge=1.0)
    st.person("na", 470, 1064, 414, expr="ngac", pose="point_up", blink=0,
              look=0.8)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("GIÓ CÓ", (255, 214, 64)),
                                    ("SỐ LÙI!", (255, 255, 255)),
                                    ("QUẠT TRÊN MŨ PHÁT NGƯỢC?!", (140, 220, 255)))):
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
    d.text((66, 458), "XE18", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "DIỀU RƠI — LÁ BAY NGƯỢC VỀ SÂN!"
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
    src = os.path.join(ROOT, "seo", "XE18.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE18"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE18.mp4", "srt": "XE18.srt",
                    "thumbnail": "XE18.jpg", "seo_json": "XE18-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE18.json",
                    "engine": "engine/render_xe18.py"}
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
            [1.6, 8, 17, 26, 35, 45, 54, 63, 72, 81, 90, 99, 108, 117,
             126, 135, 144, 153]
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
