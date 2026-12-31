"""Render tron tap XE43 "Bep da ngoai nau ra phu tung" (169s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE33).
Gag: bep bo suoi bien nguyen lieu thanh mon xe gan nhat dang thieu -> bugi,
bong den, day ga, ca doan doi -> bac kiem lam chi bien canh bao -> day xe that
ra xa, dat xe do choi "thieu bua toi" canh bep -> nau com that -> an cung bac
-> ghi so quy tac -> nau bugi du phong -> dap lua -> hat com be ti dung co xe
do choi. Suoi chay, lua bep reo, hoi nuoc, la roi dong moi canh.
Phu de dot + SRT.
Am thanh: NHAC-043 loop + nen suoi chay lien tuc + chim hot + lua reo/noi soi
+ SFX synth (nang bugi ting, no may, bien hinh pop, day xe, an com, tat lua
nuoc) + SFX ke thua xe43 (SFX-169..172).
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai).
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
from tu import OUTLINE
import chars
from render_xe01 import clamp, lerp, ease, seg, track
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

# Bac kiem lam: ao xanh la rung, toc bac, mu vanh rong (overlay), co ria nho
chars.DESIGNS["kiemlam"] = dict(top=(46, 128, 74, 255), top_sh=(34, 100, 56, 255),
                                pants=(96, 78, 54, 255), shoe=(74, 52, 36, 255),
                                hair="grey", chubby=1.02,
                                skin=(250, 202, 168, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE43.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác kiểm lâm": (120, 220, 150)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
CREAM = (255, 240, 205, 255)
WOOD = (150, 98, 58, 255)
WOOD_D = (112, 70, 40, 255)
LEAF = (52, 168, 84, 255)
LEAF_D = (32, 122, 62, 255)
WATER = (86, 196, 232, 255)
WATER_D = (42, 140, 200, 255)
POT = (70, 78, 92, 255)
POT_D = (48, 54, 66, 255)
STEEL = (205, 216, 228, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="suoi"):
    key = ("bg43", kind)

    def make():
        warm = kind == "bep"
        img = Image.new("RGB", (W, H), (150, 216, 248) if not warm
                        else (252, 206, 150))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
            rad = max(0.0, min(X(r), (x1 - x0) * S / 2 - 1,
                               (y1 - y0) * S / 2 - 1))
            d.rounded_rectangle([int(X(x0)), int(X(y0)), int(X(x1)),
                                 int(X(y1))], radius=rad, fill=fill,
                                outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=None, ow=3):
            d.ellipse([X(x0), X(y0), X(x1), X(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def txt(cx, cy, s, size, fill=(255, 255, 255, 255)):
            f = ImageFont.truetype(FONT_B, int(size * S))
            d.text((X(cx), X(cy)), s, font=f, fill=fill, anchor="mm",
                   stroke_width=max(1, int(2 * S)),
                   stroke_fill=(20, 40, 30, 255))

        def line(pts, fill, w=4):
            d.line([(X(x), X(y)) for x, y in pts], fill=fill,
                   width=max(1, int(w * S)), joint="curve")

        def poly(pts, fill, outline=OUTLINE):
            d.polygon([(X(x), X(y)) for x, y in pts], fill=fill,
                      outline=outline)

        # troi gradient
        top = (110, 196, 246) if not warm else (248, 176, 110)
        bot = (206, 242, 252) if not warm else (255, 226, 170)
        for i in range(64):
            y0 = i * 560 / 64
            c = tuple(int(lerp(top[j], bot[j], i / 63)) for j in range(3))
            d.rectangle([0, X(y0), W, X(y0 + 560 / 64 + 1)], fill=c + (255,))
        # mat troi + tia
        sx, sy = (618, 118) if not warm else (104, 150)
        el(sx - 74, sy - 74, sx + 74, sy + 74, (255, 226, 110, 90))
        el(sx - 50, sy - 50, sx + 50, sy + 50, (255, 214, 64, 255), OUTLINE, 3)
        el(sx - 34, sy - 40, sx + 6, sy - 8, (255, 240, 170, 255))
        # nui xa
        poly([(-40, 560), (150, 300), (330, 560)], (104, 168, 150, 255), None)
        poly([(240, 560), (470, 270), (700, 560)], (84, 150, 138, 255), None)
        poly([(430, 560), (620, 340), (780, 560)], (104, 168, 150, 255), None)
        poly([(132, 330), (150, 300), (172, 332), (158, 344), (146, 332)],
             (255, 255, 255, 255), None)
        poly([(448, 304), (470, 270), (496, 306), (478, 318), (462, 306)],
             (255, 255, 255, 255), None)
        # doi co + dat trai
        el(-220, 500, 420, 780, (118, 204, 110, 255))
        el(320, 490, 940, 790, (96, 190, 96, 255))
        d.rectangle([0, X(700), W, H], fill=(110, 196, 102, 255))
        el(-160, 660, 520, 900, (128, 212, 112, 255))
        el(280, 680, 900, 920, (104, 198, 98, 255))
        # thong hai ben
        def pine(cx, base, hgt, col=LEAF_D):
            rr(cx - 9, base - hgt * 0.22, cx + 9, base, 6, WOOD_D, OUTLINE, 2)
            for i, k in enumerate((1.0, 0.78, 0.54)):
                yb = base - hgt * (0.16 + i * 0.26)
                yt = yb - hgt * 0.42
                poly([(cx - 74 * k, yb), (cx, yt), (cx + 74 * k, yb)], col)
                poly([(cx - 74 * k, yb), (cx, yt), (cx - 8, yb)],
                     (70, 180, 96, 255), None)
        pine(58, 720, 330)
        pine(128, 740, 250, LEAF)
        pine(664, 726, 340)
        pine(596, 748, 246, LEAF)
        if kind != "suoi":
            pine(212, 706, 190, LEAF)
            pine(512, 700, 180)
        # leu trai (trai: leu lon; bep: leu nho ben phai; suoi: leu xa trai)
        if kind == "trai":
            tx, ty, tw = 118, 742, 250
        elif kind == "bep":
            tx, ty, tw = 614, 756, 196
        else:
            tx, ty, tw = 96, 726, 168
        poly([(tx - tw / 2, ty), (tx, ty - tw * 0.72), (tx + tw / 2, ty)],
             (255, 150, 60, 255))
        poly([(tx - tw / 2, ty), (tx, ty - tw * 0.72), (tx - tw * 0.08, ty)],
             (255, 178, 92, 255), None)
        poly([(tx - tw * 0.20, ty), (tx, ty - tw * 0.46), (tx + tw * 0.20, ty)],
             (120, 62, 36, 255))
        line([(tx, ty - tw * 0.72), (tx, ty - tw * 0.86)], WOOD_D, 5)
        poly([(tx, ty - tw * 0.86), (tx + 44, ty - tw * 0.80),
              (tx, ty - tw * 0.73)], RED)
        # day den trai (trai/bep)
        if kind != "suoi":
            pts = [(40 + i * 80, 520 + math.sin(i / 8 * math.pi) * 44)
                   for i in range(9)]
            line(pts, (90, 70, 50, 255), 4)
            cols = [(255, 110, 130, 255), GOLD, TEAL, (150, 110, 230, 255)]
            for i, (px, py) in enumerate(pts[1:-1]):
                poly([(px - 15, py + 4), (px + 15, py + 4), (px, py + 34)],
                     cols[i % 4])
        # suoi ngang sau nhan vat (dai nuoc 838-946) + bo da
        d.rectangle([0, X(838), W, X(946)], fill=WATER)
        el(-120, 806, 360, 880, WATER)
        el(380, 812, 840, 886, WATER)
        for i in range(14):  # vet nuoc tinh (dong ve sau)
            x = (i * 97 + 30) % 700
            y = 862 + (i * 37) % 64
            line([(x, y), (x + 52, y)], (210, 244, 255, 170), 6)
        for (rx, ry, rw) in [(70, 936, 66), (210, 952, 48), (560, 940, 74),
                             (668, 958, 52), (430, 956, 42)]:
            el(rx - rw / 2, ry - 18, rx + rw / 2, ry + 18,
               (168, 178, 188, 255), OUTLINE, 3)
            el(rx - rw / 4, ry - 14, rx + rw / 6, ry - 2,
               (214, 222, 230, 255))
        # dat trai truoc + co + hoa + duong mon
        d.rectangle([0, X(946), W, H], fill=(116, 200, 100, 255))
        el(-140, 920, 480, 1100, (132, 214, 112, 255))
        el(300, 930, 880, 1120, (108, 202, 96, 255))
        poly([(250, 1280), (330, 1000), (420, 1000), (540, 1280)],
             (238, 216, 168, 255), None)
        for i in range(26):
            x = (i * 137 + 41) % 700 + 10
            y = 972 + (i * 53) % 250
            line([(x, y), (x - 5, y - 18)], LEAF_D, 4)
            line([(x + 7, y), (x + 13, y - 15)], LEAF, 4)
            if i % 4 == 0:
                el(x + 18, y - 16, x + 34, y, (255, 150, 190, 255), OUTLINE, 2)
                el(x + 23, y - 11, x + 29, y - 5, GOLD)
        # bien khu vuc (tren, duoi badge ten tap)
        bx = 360
        rr(bx - 176, 128, bx + 176, 196, 16, WOOD, OUTLINE, 4)
        rr(bx - 164, 138, bx + 164, 186, 12, (255, 246, 220, 255), None)
        label = {"suoi": "BỜ SUỐI CẮM TRẠI",
                 "trai": "BÃI TRẠI BỜ SUỐI",
                 "bep": "GÓC BẾP DÃ NGOẠI"}[kind]
        txt(bx, 162, label, 28, (96, 58, 30, 255))
        rr(bx - 8, 196, bx + 8, 252, 4, WOOD_D, OUTLINE, 2)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dong nen
def stream_flow(st, t):
    for i in range(9):
        x = ((i * 113 + t * (46 + i * 7)) % 800) - 60
        y = 856 + (i * 29) % 72
        st.line([(x, y), (x + 58, y)], (235, 250, 255, 190), 6)
        st.el(x + 66, y - 4, x + 78, y + 4, (255, 255, 255, 200))


def leaves(st, t, n=7, seed=0):
    for i in range(n):
        ph = (t * 0.11 + i / n + seed * 0.13) % 1.0
        x = 60 + ((i * 149 + seed * 71) % 600) + math.sin(t * 1.8 + i * 2.2) * 26
        y = 240 + ph * 640
        s = 10 + (i % 3) * 3
        col = (120, 214, 110, 220) if i % 2 else (255, 196, 90, 220)
        st.poly([(x, y - s), (x + s, y), (x, y + s), (x - s, y)], col, None)


def birds(st, t):
    for i in range(3):
        x = ((i * 260 + t * 34) % 860) - 70
        y = 250 + i * 44 + math.sin(t * 3 + i * 2) * 8
        flap = math.sin(t * 9 + i * 2.4) * 8
        st.line([(x - 20, y + flap), (x, y), (x + 20, y + flap)],
                (50, 80, 110, 230), 5)


def steam(st, cx, cy, t, n=3, scale=1.0, col=(255, 255, 255, 190)):
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 36 * scale + math.sin(t * 2.4 + i * 2.1) * 10
        y = cy - ph * 104 * scale
        r = (13 + ph * 24) * scale
        st.el(x - r, y - r * 0.62, x + r, y + r * 0.62,
              col[:3] + (int(col[3] * (1 - ph * 0.75)),))


def exhaust(st, cx, cy, t, n=5, flip=-1):
    for i in range(n):
        ph = (t * 1.5 + i / n) % 1.0
        x = cx + flip * ph * 96
        y = cy - ph * 44
        r = 9 + ph * 20
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              (235, 240, 246, int(200 * (1 - ph))))


# ---------------------------------------------------------------- dao cu
def ranger(st, gx, gy, h=420, expr="cuoi", pose="point", blink=0, look=0.0,
           leg=0.0):
    """Bac kiem lam: mu vanh rong xanh la + huy hieu la + coi (overlay)."""
    st.person("kiemlam", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    # huy hieu la tren nguc + that lung
    st.el(gx + h * 0.07, gy - h * 0.545, gx + h * 0.16, gy - h * 0.465,
          GOLD, OUTLINE, 2)
    st.poly([(gx + h * 0.115, gy - h * 0.535), (gx + h * 0.145, gy - h * 0.50),
             (gx + h * 0.115, gy - h * 0.475), (gx + h * 0.09, gy - h * 0.50)],
            LEAF)
    st.rr(gx - h * 0.20, gy - h * 0.355, gx + h * 0.20, gy - h * 0.315, 6,
          (90, 62, 40, 255), OUTLINE, 2)
    st.rr(gx - 14, gy - h * 0.352, gx + 14, gy - h * 0.318, 4, GOLD, OUTLINE, 2)
    # mu: vom + vanh rong, khong che mat (mat o gy-0.815h)
    st.el(gx - h * 0.30, gy - h * 1.015, gx + h * 0.30, gy - h * 0.925,
          (34, 100, 56, 255), OUTLINE, 3)
    st.poly([(gx - h * 0.19, gy - h * 0.965), (gx - h * 0.15, gy - h * 1.13),
             (gx + h * 0.15, gy - h * 1.13), (gx + h * 0.19, gy - h * 0.965)],
            (46, 128, 74, 255))
    st.rr(gx - h * 0.175, gy - h * 1.005, gx + h * 0.175, gy - h * 0.962, 6,
          (255, 214, 64, 255), OUTLINE, 2)
    st.el(gx - 13, gy - h * 1.10, gx + 13, gy - h * 1.025, GOLD, OUTLINE, 2)


def spark_plug(st, cx, cy, s=1.0, tilt=0.0, glow=True):
    """Bugi: su trang, ren kim loai, dau dien cuc. s=1 -> cao ~110."""
    if glow:
        st.el(cx - 62 * s, cy - 72 * s, cx + 62 * s, cy + 72 * s,
              (255, 230, 130, 70))
    dx = math.sin(tilt) * 30 * s
    # than su trang
    st.poly([(cx - 17 * s + dx, cy - 52 * s), (cx + 17 * s + dx, cy - 52 * s),
             (cx + 13 * s, cy - 6 * s), (cx - 13 * s, cy - 6 * s)],
            (250, 250, 246, 255))
    for i in range(3):
        y = cy - (44 - i * 12) * s
        st.line([(cx - 16 * s + dx * (1 - i * 0.25), y),
                 (cx + 16 * s + dx * (1 - i * 0.25), y)], (190, 205, 220, 255), 5)
    st.el(cx - 9 * s + dx, cy - 66 * s, cx + 9 * s + dx, cy - 48 * s,
          STEEL, OUTLINE, 3)
    # luc giac + ren
    st.poly([(cx - 26 * s, cy - 8 * s), (cx + 26 * s, cy - 8 * s),
             (cx + 20 * s, cy + 14 * s), (cx - 20 * s, cy + 14 * s)], STEEL)
    for i in range(4):
        y = cy + (20 + i * 10) * s
        st.rr(cx - 15 * s, y, cx + 15 * s, y + 7 * s, 3,
              (170, 182, 196, 255), OUTLINE, 2)
    # dien cuc moc cau
    st.line([(cx, cy + 58 * s), (cx, cy + 72 * s)], OUTLINE, 6)
    st.line([(cx - 14 * s, cy + 72 * s), (cx + 2 * s, cy + 72 * s),
             (cx + 2 * s, cy + 60 * s)], OUTLINE, 6)
    st.star(cx + 34 * s, cy - 40 * s, 13 * s, GOLD)


def bulb(st, cx, cy, s=1.0, t=0.0, glow=True):
    if glow:
        r = (66 + 8 * math.sin(t * 6)) * s
        st.el(cx - r, cy - r, cx + r, cy + r, (255, 236, 150, 80))
        for i in range(8):
            a = i / 8 * 2 * math.pi + t * 0.7
            st.line([(cx + math.cos(a) * 52 * s, cy + math.sin(a) * 52 * s),
                     (cx + math.cos(a) * 72 * s, cy + math.sin(a) * 72 * s)],
                    GOLD, 6)
    st.el(cx - 42 * s, cy - 48 * s, cx + 42 * s, cy + 36 * s,
          (255, 244, 180, 255), OUTLINE, 3)
    st.line([(cx - 16 * s, cy + 22 * s), (cx - 8 * s, cy - 8 * s),
             (cx, cy + 10 * s), (cx + 8 * s, cy - 8 * s),
             (cx + 16 * s, cy + 22 * s)], (255, 160, 40, 255), 5)
    for i in range(3):
        y = cy + (38 + i * 11) * s
        st.rr(cx - 17 * s, y, cx + 17 * s, y + 8 * s, 3, STEEL, OUTLINE, 2)


def cable_coil(st, cx, cy, s=1.0, t=0.0):
    for i, r in enumerate((58, 44, 30)):
        st.el(cx - r * s, cy - r * 0.62 * s, cx + r * s, cy + r * 0.62 * s,
              None, (52, 56, 68, 255), 9)
        st.el(cx - r * s, cy - r * 0.62 * s, cx + r * s, cy + r * 0.62 * s,
              None, (255, 150, 60, 255), 3)
    # dau day ga + tay nam
    ex = cx + 62 * s + math.sin(t * 4) * 6
    st.line([(cx + 50 * s, cy - 18 * s), (ex, cy - 58 * s)], (52, 56, 68, 255), 9)
    st.el(ex - 13 * s, cy - 76 * s, ex + 13 * s, cy - 50 * s, STEEL, OUTLINE, 3)
    st.rr(ex - 30 * s, cy - 92 * s, ex + 30 * s, cy - 72 * s, 9,
          (40, 44, 54, 255), OUTLINE, 2)


def mirror_part(st, cx, cy, s=1.0, dashed=False):
    col = (150, 160, 175, 255) if dashed else STEEL
    st.line([(cx - 8 * s, cy + 44 * s), (cx + 6 * s, cy + 6 * s)], col, 8)
    st.el(cx - 34 * s, cy - 44 * s, cx + 40 * s, cy + 14 * s,
          (190, 235, 250, 160 if dashed else 255), col, 5)
    if dashed:
        st.text(cx + 3 * s, cy - 15 * s, "?", int(40 * s), RED, stroke=2)
    else:
        st.arc(cx - 22 * s, cy - 36 * s, cx + 20 * s, cy + 4 * s, 120, 240,
               (255, 255, 255, 255), 6)


def rice_mound(st, cx, cy, w=220, tiny=False, t=0.0):
    """Dom com trang tren mieng noi/bat. cy = day dom."""
    hgt = w * (0.16 if tiny else 0.30)
    st.el(cx - w / 2, cy - hgt * 2, cx + w / 2, cy + 8, (255, 252, 246, 255),
          OUTLINE, 3)
    n = 26 if not tiny else 40
    for i in range(n):
        gx = cx + ((i * 67) % int(w * 0.86)) - w * 0.43
        k = 1 - abs(gx - cx) / (w / 2)
        gy = cy - hgt * 1.55 * k - ((i * 29) % 16)
        if tiny:
            st.el(gx - 3, gy - 2, gx + 3, gy + 2, (255, 255, 255, 255),
                  (200, 196, 180, 255), 1)
        else:
            st.el(gx - 11, gy - 5, gx + 11, gy + 5, (255, 255, 255, 255),
                  (216, 208, 188, 255), 2)


def stove_pot(st, cx, cy, w=300, t=0.0, contents="bugi", open_k=1.0,
              fire=1.0, steam_n=3, lid_side=1):
    """Bep da ngoai + noi. cy = tam mieng noi. contents: bugi/bongden/dayga/
    com/comti/phutung/trung/mi/gao/trong/guong."""
    ph = w * 0.52                      # chieu cao noi
    base_y = cy + ph + w * 0.20        # day bep
    st.shadow(cx, base_y + 14, w * 1.18, alpha=58)
    # da xep quanh bep + cui
    for i, dx in enumerate((-0.52, -0.30, 0.30, 0.52)):
        st.el(cx + dx * w - 34, base_y - 26, cx + dx * w + 34, base_y + 22,
              (158, 168, 178, 255), OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx - 40 * sgn, base_y - 8), (cx + 52 * sgn, base_y - 34)],
                WOOD_D, 17)
        st.el(cx + 52 * sgn - 12, base_y - 46, cx + 52 * sgn + 12,
              base_y - 22, (222, 182, 130, 255), OUTLINE, 2)
    # lua (3 ngon, nhay theo t) sau noi, lo hai ben + duoi day noi
    if fire > 0.03:
        for i, (dx, fh, col) in enumerate(((-0.30, 0.34, (255, 120, 40, 255)),
                                           (0.0, 0.46, (255, 160, 40, 255)),
                                           (0.30, 0.34, (255, 120, 40, 255)))):
            fl = fh * w * fire * (0.88 + 0.18 * math.sin(t * 11 + i * 2.3))
            fx = cx + dx * w + math.sin(t * 9 + i * 1.7) * 7
            fy = base_y - 16
            st.poly([(fx - 30, fy), (fx - 8, fy - fl * 0.55), (fx, fy - fl),
                     (fx + 14, fy - fl * 0.5), (fx + 30, fy)], col)
            st.poly([(fx - 15, fy), (fx, fy - fl * 0.62), (fx + 15, fy)],
                     (255, 226, 110, 255))
    # than bep kim loai + chan
    st.rr(cx - w * 0.40, cy + ph * 0.72, cx + w * 0.40, base_y - 30, 14,
          (92, 100, 112, 255), OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx + sgn * w * 0.30, base_y - 34),
                 (cx + sgn * w * 0.42, base_y + 8)], POT_D, 13)
    # noi
    st.poly([(cx - w / 2, cy), (cx + w / 2, cy),
             (cx + w * 0.42, cy + ph), (cx - w * 0.42, cy + ph)], POT)
    st.poly([(cx - w / 2, cy), (cx - w * 0.30, cy),
             (cx - w * 0.26, cy + ph), (cx - w * 0.42, cy + ph)],
            (96, 106, 122, 255), None)
    st.rr(cx - w * 0.44, cy + ph * 0.52, cx + w * 0.44, cy + ph * 0.66, 8,
          RED, OUTLINE, 2)
    st.text(cx, cy + ph * 0.59, "BẾP KỲ LẠ", int(w * 0.085), (255, 255, 255, 255))
    for sgn in (-1, 1):  # quai noi
        st.arc(cx + sgn * w * 0.50 - 26, cy + 6, cx + sgn * w * 0.50 + 26,
               cy + 58, 270 if sgn < 0 else 90, 90 if sgn < 0 else 270,
               POT_D, 9)
    # mieng noi + mat nuoc soi
    st.el(cx - w / 2, cy - w * 0.085, cx + w / 2, cy + w * 0.085,
          (255, 214, 140, 255), OUTLINE, 3)
    for i in range(6):
        bx = cx + ((i * 83 + int(t * 30)) % int(w * 0.8)) - w * 0.4
        by = cy + math.sin(t * 7 + i * 1.9) * 6
        r = 7 + 4 * abs(math.sin(t * 5 + i * 2.4))
        st.el(bx - r, by - r * 0.6, bx + r, by + r * 0.6,
              (255, 240, 200, 220), (232, 170, 80, 255), 2)
    # noi dung nho len
    rise = math.sin(t * 2.6) * 7
    if contents == "bugi":
        spark_plug(st, cx, cy - w * 0.32 + rise, s=w / 300 * 1.22,
                   tilt=math.sin(t * 2.2) * 0.14)
    elif contents == "bongden":
        bulb(st, cx, cy - w * 0.30 + rise, s=w / 300 * 1.28, t=t)
    elif contents == "dayga":
        cable_coil(st, cx, cy - w * 0.20 + rise, s=w / 300 * 1.05, t=t)
    elif contents == "guong":
        mirror_part(st, cx, cy - w * 0.26 + rise, s=w / 300 * 1.1)
    elif contents == "com":
        rice_mound(st, cx, cy + 4, w=w * 0.86, t=t)
    elif contents == "comti":
        rice_mound(st, cx, cy + 4, w=w * 0.80, tiny=True, t=t)
    elif contents == "phutung":
        spark_plug(st, cx - w * 0.26, cy - w * 0.20 + rise, s=w / 300 * 0.72)
        bulb(st, cx + w * 0.05, cy - w * 0.26 - rise, s=w / 300 * 0.78, t=t)
        cable_coil(st, cx + w * 0.30, cy - w * 0.12 + rise, s=w / 300 * 0.62, t=t)
    elif contents == "trung":
        st.el(cx - 30, cy - 78 + rise, cx + 30, cy + 2,
              (255, 246, 226, 255), OUTLINE, 3)
    elif contents == "mi":
        for i in range(5):
            x0 = cx - 70 + i * 34
            pts = [(x0 + math.sin(t * 6 + j + i) * 9, cy - j * 20)
                   for j in range(5)]
            st.line(pts, (255, 214, 110, 255), 9)
    elif contents == "gao":
        rice_mound(st, cx, cy + 4, w=w * 0.7, tiny=True, t=t)
    # nap noi mo lech sang ben
    if open_k > 0.03:
        lx = cx + lid_side * (w * 0.44) * open_k
        ly = cy - 20 - 48 * open_k + math.sin(t * 3.1) * 4
        st.el(lx - w * 0.34, ly - 20, lx + w * 0.34, ly + 20, STEEL, OUTLINE, 3)
        st.el(lx - w * 0.24, ly - 26, lx + w * 0.24, ly + 6,
              (232, 240, 248, 255))
        st.el(lx - 15, ly - 38, lx + 15, ly - 12, RED, OUTLINE, 3)
    else:
        st.el(cx - w * 0.52, cy - 34, cx + w * 0.52, cy + 10, STEEL, OUTLINE, 3)
        st.el(cx - 15, cy - 52, cx + 15, cy - 24, RED, OUTLINE, 3)
    if steam_n:
        steam(st, cx, cy - w * 0.34, t, n=steam_n, scale=w / 300)


def toy_scooter(st, cx, gy, t=0.0, sign=True, length=170):
    st.scooter(cx, gy, length=length, wheel=0.6)
    if sign:
        bob = math.sin(t * 3.4) * 4
        st.line([(cx - 6, gy - length * 0.52), (cx - 6, gy - length * 0.52 - 86)],
                WOOD_D, 6)
        st.rr(cx - 108, gy - length * 0.52 - 152 + bob,
              cx + 108, gy - length * 0.52 - 84 + bob, 12,
              (255, 252, 240, 255), OUTLINE, 3)
        st.text(cx, gy - length * 0.52 - 132 + bob, "THIẾU MỘT", 27, RED)
        st.text(cx, gy - length * 0.52 - 102 + bob, "BỮA TỐI NGON!", 27, INK)


def warn_sign(st, cx, cy, w=310, t=0.0):
    st.rr(cx - 10, cy + 60, cx + 10, cy + 190, 5, WOOD_D, OUTLINE, 2)
    st.rr(cx - w / 2, cy - 86, cx + w / 2, cy + 72, 16, WOOD, OUTLINE, 4)
    st.rr(cx - w / 2 + 12, cy - 74, cx + w / 2 - 12, cy + 60, 12,
          (255, 246, 220, 255), None)
    st.poly([(cx, cy - 66), (cx - 30, cy - 14), (cx + 30, cy - 14)], GOLD)
    st.text(cx, cy - 34, "!", 38, INK)
    st.text(cx, cy + 8, "BẾP NẤU THEO XE", 25, RED)
    st.text(cx, cy + 42, "GẦN NHẤT ĐANG THIẾU!", 23, INK)


def bowl_rice(st, cx, cy, w=170, t=0.0, tiny=False):
    rice_mound(st, cx, cy - w * 0.06, w=w * 0.82, tiny=tiny, t=t)
    st.poly([(cx - w / 2, cy), (cx + w / 2, cy), (cx + w * 0.34, cy + w * 0.42),
             (cx - w * 0.34, cy + w * 0.42)], (64, 150, 210, 255))
    st.rr(cx - w * 0.52, cy - 10, cx + w * 0.52, cy + 12, 9,
          (255, 255, 255, 255), OUTLINE, 3)
    st.line([(cx + w * 0.10, cy - w * 0.16), (cx + w * 0.52, cy - w * 0.52)],
            WOOD_D, 7)
    st.line([(cx + w * 0.20, cy - w * 0.10), (cx + w * 0.60, cy - w * 0.40)],
            WOOD_D, 7)
    steam(st, cx - 16, cy - w * 0.30, t, n=2, scale=0.62)


def notebook(st, cx, cy, w=240, t=0.0):
    st.rr(cx - w / 2 + 8, cy - w * 0.36 + 10, cx + w / 2 + 8, cy + w * 0.36 + 10,
          12, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - w * 0.36, cx + w / 2, cy + w * 0.36, 12,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - w * 0.36, cx + w / 2, cy - w * 0.16, 12, TEAL,
          OUTLINE, 3)
    st.text(cx, cy - w * 0.26, "SỔ CẮM TRẠI", int(w * 0.10))
    st.text(cx, cy - w * 0.02, "NẤU ĂN → XE ĐỒ CHƠI", int(w * 0.074), INK)
    st.text(cx, cy + w * 0.13, "SỬA XE → XE THẬT", int(w * 0.074), RED)
    # but chi dang viet dong cuoi
    px = cx - w * 0.30 + (t % 2.4) / 2.4 * w * 0.55
    st.poly([(px, cy + w * 0.24), (px + 34, cy + w * 0.10),
             (px + 44, cy + w * 0.20)], GOLD)
    st.poly([(px, cy + w * 0.24), (px + 10, cy + w * 0.20),
             (px + 13, cy + w * 0.26)], INK)


def stomach(st, cx, cy, t=0.0, phase=0.0):
    k = 0.5 + 0.5 * math.sin(t * 7 + phase)
    for i in range(3):
        r = 16 + i * 15 + k * 6
        st.arc(cx - r, cy - r, cx + r, cy + r, -50, 50,
               (255, 150, 60, 220), 6)
    st.text(cx + 64, cy - 34, "ỌT ỌT", 27, (214, 110, 30, 255), stroke=2)


def smell_curls(st, cx, cy, t):
    for i in range(3):
        ph = (t * 0.5 + i / 3) % 1.0
        x = cx + (i - 1) * 62 + math.sin(t * 3 + i * 2) * 12
        y = cy - ph * 120
        st.heart(x, y, 17 + ph * 8, (255, 140, 170, int(230 * (1 - ph * 0.6))))


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 674, 1.03), (368, 666, 1.06))
CAM[8] = ((366, 692, 1.01), (352, 688, 1.04))
CAM[9] = ((360, 696, 1.02), (360, 700, 1.08))
CAM[17] = ((360, 690, 1.02), (360, 694, 1.08))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    kind = "suoi" if sn <= 6 else ("trai" if sn <= 12 else "bep")
    st = Stage(_bg(kind))
    birds(st, t)
    stream_flow(st, t)
    leaves(st, t, n=6, seed=sn)

    if sn == 1:
        # Na gap bugi trong noi, Tu ngac nhin
        stove_pot(st, 372, 884, w=310, t=t, contents="bugi", lid_side=1)
        # dua gap bugi tu tay Na
        st.line([(232, 800), (352, 762)], WOOD_D, 7)
        st.line([(238, 822), (356, 780)], WOOD_D, 7)
        st.person("na", 152, gy, 436, expr="ngac",
                  pose=talk(t, "eat", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(596, gy - abs(math.sin(t * 7)) * 9, 424, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=-0.9,
              leg=leg * 0.6)
        st.sparkles(372, 760, t, n=7, rad=104)
        st.bubble(360, 556, "BUGI TRONG NỒI?!", 34, tail=(372, 660))
        st.badge(360, 462, "NẤU RA BUGI LUÔN!", 37, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na giai thich luat, chi xe Tu canh bep hong bugi
        stove_pot(st, 282, 922, w=244, t=t, contents="bugi", lid_side=-1,
                  steam_n=2)
        st.scooter(512, gy + 40, length=306, wheel=0.6)
        st.person("na", 142, gy, 436, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(634, gy - 96, 288, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.rr(380, gy - 292, 644, gy - 240, 24, (255, 252, 240, 245), RED, 3)
        st.text(512, gy - 266, "XE THIẾU BUGI", 27, RED)
        st.badge(360, 462, "XE THIẾU GÌ, BẾP NẤU NẤY!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Tu lap bugi, xe no may gion tan
        rev = math.sin(t * 16) * 3
        st.scooter(448 + rev, gy + 42, length=352, wheel=t * 2.4)
        exhaust(st, 292 + rev, gy - 2, t, n=6, flip=-1)
        # bugi bay vong cung vao xe roi sparkle o dong co
        ph = clamp(lt / 2.6)
        if ph < 1:
            fx = lerp(238, 448, ease(ph, "io"))
            fy = lerp(760, gy - 120, ease(ph, "io")) - math.sin(ph * math.pi) * 130
            spark_plug(st, fx, fy, s=0.85, tilt=ph * 2.4)
        else:
            st.sparkles(448, gy - 150, t, n=8, rad=96)
            st.rings(448, gy - 140, t, col=(120, 230, 160, 255), n=3, r0=54)
        stove_pot(st, 150, 958, w=190, t=t, contents="trong", lid_side=-1,
                  steam_n=2)
        st.tu(212, gy - abs(math.sin(t * 6)) * 8, 440, expr="tit",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.9,
              leg=leg * 0.6)
        st.bubble(300, 552, "NỔ MÁY GIÒN TAN!", 33, tail=(250, gy - 500))
        st.badge(360, 462, "LẮP BUGI, XE CHẠY NGAY!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Bap bo trung, mo ra bong den sang
        stove_pot(st, 420, 888, w=308, t=t, contents="bongden", lid_side=1)
        ph = (lt % 3.2) / 3.2
        if ph < 0.45:  # trung roi vao noi theo nhip
            k = ph / 0.45
            ex = lerp(252, 420, ease(k, "io"))
            ey = lerp(700, 856, k * k) - math.sin(k * math.pi) * 60
            st.el(ex - 27, ey - 36, ex + 27, ey + 36, (255, 246, 226, 255),
                  OUTLINE, 3)
            st.text(ex, ey, "TRỨNG", 19, (190, 140, 70, 255))
        st.person("bap", 150, gy, 438, expr="ngac",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(600, gy - 56, 330, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "TRỨNG → BÓNG ĐÈN?!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Mi bien day ga, Bap om bung doi; bep khong doc bung nguoi
        st.tu(360, gy - 150, 292, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.7)
        stove_pot(st, 360, 930, w=272, t=t, contents="dayga", lid_side=-1)
        # soi mi bien thanh day: soi vang cuon quanh
        for i in range(4):
            x0 = 288 + i * 46
            pts = [(x0 + math.sin(t * 6 + j + i) * 8, 884 - j * 22)
                   for j in range(4)]
            st.line(pts, (255, 214, 110, 200), 7)
        st.person("na", 138, gy, 430, expr="cuoi",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.person("bap", 590, gy, 432, expr="lo",
                  pose=talk(t, "hug", "plead"), blink=blink_at(t, 0.6),
                  look=-0.7)
        stomach(st, 548, gy - 190, t)
        st.badge(360, 462, "MÌ → DÂY GA, BỤNG VẪN ĐÓI!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Ca doan doi, noi day phu tung
        st.person("na", 118, gy - 30, 352, expr="lo", pose="hug",
                  blink=blink_at(t, 0.3), look=0.8)
        st.tu(238, gy, 428, expr="lo", pose=talk(t, "wide", "plead"),
              blink=blink_at(t), look=0.6)
        st.person("bap", 566, gy, 430, expr="lo",
                  pose=talk(t, "hug", "plead"), blink=blink_at(t, 0.6),
                  look=-0.7)
        stove_pot(st, 400, 916, w=288, t=t, contents="phutung", lid_side=1)
        stomach(st, 206, gy - 196, t, phase=0.0)
        stomach(st, 520, gy - 198, t, phase=2.1)
        st.badge(360, 462, "BỤNG RÉO, NỒI TOÀN PHỤ TÙNG!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Bac kiem lam chi bien canh bao canh bep
        stove_pot(st, 430, 952, w=216, t=t, contents="bugi", lid_side=1,
                  steam_n=2)
        ranger(st, 158, gy, 440, expr="cuoi",
               pose=talk(t, "wave_a", "point_up"), blink=blink_at(t, 0.5),
               look=0.9)
        st.tu(640, gy - 84, 296, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        warn_sign(st, 414, 706, w=262, t=t)
        st.badge(360, 462, "BÁC KIỂM LÂM TỚI TRẠI!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Bap day xe Tu ra xa, xe Na lai gan bep thieu guong
        k = ease(clamp(lt / 8.6), "io")
        push_x = lerp(330, 208, k)
        # lop sau: xe Na gan bep thieu guong
        st.scooter(574, gy - 6, length=238, wheel=0.6)
        mirror_part(st, 642, gy - 222, s=0.92, dashed=True)
        st.person("na", 668, gy - 150, 268, expr="ngac", pose="wide",
              blink=blink_at(t, 0.3), look=-0.8)
        stove_pot(st, 438, 902, w=236, t=t, contents="guong", lid_side=-1,
                  steam_n=2)
        # lop truoc: Bap day xe Tu ra xa ben trai
        st.scooter(push_x, gy + 58, length=286, wheel=t * 3.0)
        st.person("bap", push_x - 162, gy + 18, 404, expr="lo", pose="push",
                  blink=blink_at(t, 0.6), look=0.9, leg=leg)
        st.rr(380, gy - 348, 636, gy - 300, 22, (255, 252, 240, 245), RED, 3)
        st.text(508, gy - 324, "XE NA THIẾU GƯƠNG", 25, RED)
        st.badge(360, 462, "ĐẨY XE RA XA... VẪN DÍNH XE NA!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Na dat xe do choi thieu bua toi canh bep, xe that day ra mep
        st.scooter(96, gy - 44, length=178, wheel=0.6)
        st.scooter(640, gy - 44, length=178, wheel=0.6)
        stove_pot(st, 300, 900, w=282, t=t, contents="gao", lid_side=-1)
        st.person("na", 150, gy, 434, expr="cuoi",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(632, gy - 164, 292, expr="ngac", pose="point_up",
              blink=blink_at(t), look=-0.7)
        toy_scooter(st, 528, gy + 56, t=t, length=192)
        st.sparkles(528, 776, t, n=7, rad=92)
        st.badge(360, 462, "XE ĐỒ CHƠI THIẾU BỮA TỐI!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Tu bo gao vao noi, mui com chin thom khap bo suoi
        stove_pot(st, 392, 892, w=308, t=t, contents="com", lid_side=1,
                  fire=1.15)
        toy_scooter(st, 612, gy + 54, t=t, sign=False, length=168)
        smell_curls(st, 392, 760, t)
        st.tu(150, gy, 438, expr="tit", pose=talk(t, "hold", "cheer"),
              blink=blink_at(t), look=0.9)
        # bao gao do gao
        gx, gy2 = 322, 676 + bob
        st.poly([(gx - 52, gy2 - 66), (gx + 52, gy2 - 66), (gx + 62, gy2 + 66),
                 (gx - 62, gy2 + 66)], (250, 238, 205, 255))
        st.rr(gx - 52, gy2 - 66, gx + 52, gy2 - 34, 8, TEAL, OUTLINE, 3)
        st.text(gx, gy2 + 6, "GẠO", 36, INK)
        for i in range(7):  # hat gao roi
            ph = (t * 1.4 + i / 7) % 1.0
            rx = lerp(gx + 58, 386, ph)
            ry = lerp(gy2 + 30, 852, ph * ph)
            st.el(rx - 9, ry - 4, rx + 9, ry + 4, (255, 255, 255, 255),
                  (200, 190, 165, 255), 1)
        st.badge(360, 462, "NẤU BỮA TỐI THẬT CHO ĐOÀN!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na mo noi com trang boc hoi, Bap cam bat san
        stove_pot(st, 360, 896, w=314, t=t, contents="com", lid_side=1)
        smell_curls(st, 360, 752, t)
        st.person("na", 140, gy, 434, expr="tit",
                  pose=talk(t, "cheer", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(360, gy - 150, 304, expr="tit", pose="cheer",
              blink=blink_at(t), look=0.4)
        st.person("bap", 586, gy, 434, expr="tit",
                  pose=talk(t, "hold", "eat"), blink=blink_at(t, 0.6),
                  look=-0.8)
        bowl_rice(st, 500, 872 + bob, w=150, t=t)
        st.bubble(360, 556, "CƠM THẬT RỒI!", 35, tail=(360, 650))
        st.badge(360, 462, "CƠM CHÍN THƠM PHỨC!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Bac kiem lam an cung doan ben bo suoi
        stove_pot(st, 360, 936, w=238, t=t, contents="com", lid_side=-1,
                  fire=0.55, steam_n=2)
        toy_scooter(st, 612, gy + 56, t=t, sign=False, length=150)
        ranger(st, 152, gy, 436, expr="tit",
               pose=talk(t, "eat", "point"), blink=blink_at(t, 0.5), look=0.9)
        bowl_rice(st, 248, 852 + bob, w=144, t=t)
        st.tu(572, gy, 428, expr="tit", pose=talk(t, "eat", "cheer"),
              blink=blink_at(t), look=-0.8)
        bowl_rice(st, 492, 860 - bob, w=144, t=t)
        st.badge(360, 462, "ĂN CÙNG BÁC KIỂM LÂM!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Na ghi so cam trai, xe do choi canh bep, xe that dau xa
        st.scooter(636, gy + 28, length=190, wheel=0.6)
        stove_pot(st, 452, 934, w=232, t=t, contents="com", lid_side=1,
                  fire=0.6, steam_n=2)
        toy_scooter(st, 452, gy + 62, t=t, sign=False, length=138)
        st.person("na", 140, gy, 436, expr="cuoi",
                  pose=talk(t, "eat", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        nod = abs(math.sin(t * 3.2)) * 10
        st.tu(612, gy - 92 - nod, 330, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        notebook(st, 392, 736 + bob, w=276, t=t)
        st.badge(340, 462, "NẤU ĂN: XE ĐỒ CHƠI • SỬA XE: XE THẬT", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Tu dat xe that lai gan bep, nau bugi du phong
        rev = math.sin(t * 14) * 2.5
        st.scooter(520 + rev, gy + 40, length=310, wheel=t * 1.6)
        exhaust(st, 382 + rev, gy, t, n=5, flip=-1)
        stove_pot(st, 306, 900, w=286, t=t, contents="bugi", lid_side=-1)
        st.sparkles(306, 742, t, n=7, rad=96)
        st.tu(150, gy, 436, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        st.bubble(372, 552, "BUGI DỰ PHÒNG!", 34, tail=(316, 650))
        st.badge(360, 462, "ĂN NO RỒI, NẤU PHỤ TÙNG DỰ PHÒNG!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Bap an them bat com, xe do choi ngoi mam nhu khach moi
        st.el(150, 952, 590, 1078, (255, 170, 120, 255), OUTLINE, 3)
        st.el(182, 966, 558, 1064, (255, 196, 150, 255))
        stove_pot(st, 398, 872, w=244, t=t, contents="com", lid_side=1,
                  fire=0.5, steam_n=2)
        toy_scooter(st, 520, 1036, t=t, sign=False, length=156)
        bowl_rice(st, 520, 928 + bob, w=104, t=t, tiny=True)
        st.person("bap", 152, gy, 440, expr="tit",
                  pose=talk(t, "eat", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        bowl_rice(st, 268, 862 - bob, w=156, t=t)
        st.tu(624, gy - 84, 322, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 462, "NHÀ BẾP + XƯỞNG SỬA XE!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Bac nhac dap lua, Tu doi nuoc tat bep, xe chuan bi ve
        fire_k = clamp(1 - lt / 6.5)
        stove_pot(st, 408, 912, w=276, t=t, contents="trong", lid_side=1,
                  fire=0.15 + 0.85 * fire_k, steam_n=3)
        ranger(st, 140, gy, 436, expr="cuoi",
               pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.5),
               look=0.9)
        st.tu(600, gy, 424, expr="tit", pose=talk(t, "hold", "cheer"),
              blink=blink_at(t), look=-0.8)
        # xo nuoc do + tia nuoc
        bx, by = 306, 700 + bob
        st.poly([(bx - 48, by - 40), (bx + 48, by - 40), (bx + 38, by + 52),
                 (bx - 38, by + 52)], (64, 150, 210, 255))
        st.el(bx - 48, by - 52, bx + 48, by - 28, WATER, OUTLINE, 3)
        st.text(bx, by + 12, "NƯỚC", 25)
        for i in range(9):
            ph = (t * 1.8 + i / 9) % 1.0
            wx = lerp(bx + 52, 408, ph)
            wy = lerp(by - 20, 880, ph * ph) - math.sin(ph * math.pi) * 70
            st.el(wx - 8, wy - 11, wx + 8, wy + 11, (140, 220, 250, 235))
        st.scooter(612, gy + 52, length=190, wheel=t * 1.2)
        st.badge(360, 462, "DẬP LỬA TRƯỚC KHI RỜI SUỐI!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Noi com nau them: hat com be bang dau kim
        stove_pot(st, 372, 900, w=308, t=t, contents="comti", lid_side=1,
                  fire=0.7)
        st.person("na", 140, gy, 434, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(606, gy - 58, 336, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        # kinh lup phong to hat com ti hon
        mx, my = 384, 640 + math.sin(t * 2.4) * 6
        st.line([(mx + 74, my + 74), (mx + 132, my + 138)], WOOD_D, 20)
        st.el(mx - 104, my - 104, mx + 104, my + 104, (168, 224, 248, 232),
              OUTLINE, 6)
        for i in range(12):
            gx = mx + ((i * 53) % 140) - 70
            gy2 = my + ((i * 37) % 110) - 55
            st.el(gx - 14, gy2 - 7, gx + 14, gy2 + 7, (255, 255, 255, 255),
                  (150, 132, 96, 255), 3)
        st.rr(mx - 112, my + 58, mx + 112, my + 104, 18, (255, 252, 240, 245), RED, 3)
        st.text(mx, my + 81, "HẠT CƠM BÉ TÍ!", 25, RED)
        st.badge(360, 462, "CƠM CHÍN... MÀ BÉ LẠ THƯỜNG!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Ca nhom cuoi, Bap gap tung hat com bang tam
        stove_pot(st, 360, 924, w=272, t=t, contents="comti", lid_side=-1,
                  fire=0.45, steam_n=2)
        toy_scooter(st, 548, gy + 54, t=t, sign=False, length=164)
        bowl_rice(st, 548, 946 + bob, w=104, t=t, tiny=True)
        st.person("na", 118, gy - 26, 350, expr="tit", pose="cheer",
              blink=blink_at(t, 0.3), look=0.8)
        st.tu(252, gy, 430, expr="tit", pose=talk(t, "cheer", "point"),
              blink=blink_at(t), look=0.8)
        st.person("bap", 612, gy - 108, 330, expr="tit",
                  pose=talk(t, "eat", "cheer"), blink=blink_at(t, 0.6),
                  look=-0.8)
        # tam gap hat com ti hon bay len mieng Bap
        ph = (lt % 1.8) / 1.8
        fx = lerp(470, 600, ease(ph, "io"))
        fy = lerp(902, gy - 108 - 238, ease(ph, "io")) - math.sin(ph * math.pi) * 54
        st.line([(fx + 44, fy - 40), (fx, fy)], WOOD_D, 6)
        st.el(fx - 14, fy - 7, fx + 14, fy + 7, (255, 255, 255, 255),
              (150, 132, 96, 255), 3)
        st.heart(360, 620 - abs(math.sin(t * 3.4)) * 18, 26)
        st.badge(360, 462, "ĐÚNG CỠ XE ĐỒ CHƠI LUÔN!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.2:
            st.badge(360, 542, "XE CỘ HOẠT HÌNH • XE43", 34, RED,
                     pop=seg(lt, 5.4, 6.1, "back"))

    img = st.img
    img = apply_camera(img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    k = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, k)
    return (lerp(x0, x1, k), lerp(y0, y1, k), 1 + (z - 1) * 0.55)


def apply_camera(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))) \
              .resize((W, H), Image.LANCZOS)


def draw_overlays(img, t, sc):
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(FONT_B, 15)
    txt = "XE43 • BẾP DÃ NGOẠI NẤU RA PHỤ TÙNG"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 34, 26, 225), outline=(255, 214, 64, 255),
                        width=2)
    d.text((28, 20), txt, font=f, fill=(255, 240, 205, 255))
    if t < 5.0:
        txt2 = "bản chờ giọng TTS"
        tw2 = d.textlength(txt2, font=f)
        d.rounded_rectangle([W - tw2 - 42, 12, W - 14, 46], radius=17,
                            fill=(232, 64, 64, 230),
                            outline=(255, 255, 255, 255), width=2)
        d.text((W - tw2 - 28, 20), txt2, font=f, fill=(255, 255, 255, 255))
    f_name = ImageFont.truetype(FONT_B, 17)
    f_txt = ImageFont.truetype(FONT_B, 21)
    lines = wrap_text(d, sc["text"], f_txt, W - 72)[:3]
    box_h = 46 + len(lines) * 27
    y0 = H - box_h - 16
    d.rounded_rectangle([16, y0, W - 16, H - 16], radius=18,
                        fill=(13, 26, 20, 228), outline=(255, 255, 255, 90),
                        width=2)
    name = sc["speaker"].upper()
    nw = d.textlength(name, font=f_name) + 22
    col = SPEAKER_COLOR.get(sc["speaker"], (255, 255, 255))
    d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 40], radius=15,
                        fill=col + (255,))
    d.text((41, y0 + 15), name, font=f_name, fill=(24, 28, 40, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f_txt)
        d.text(((W - tw) / 2, y0 + 48 + i * 27), ln, font=f_txt,
               fill=(255, 255, 255, 255), stroke_width=2,
               stroke_fill=(0, 0, 0, 255))
    return img


# ---------------------------------------------------------------- am thanh
SR = 44100
STREAM_KEYS = [(0, 0.85), (23, 0.9), (43, 0.95), (63, 0.9), (83, 1.0),
               (103, 0.9), (123, 0.85), (143, 0.9), (160, 0.95), (169, 0.85)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(43)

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

    def noise(dur, gain=0.25, lp=40, decay=None, sweep=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if sweep:
            out = np.zeros(length)
            csum = np.concatenate([[0], np.cumsum(sig)])
            for i in range(length):
                kk = max(1, int(lerp(sweep[0], sweep[1], i / length)))
                lo = max(0, i - kk)
                out[i] = (csum[i + 1] - csum[lo]) / (i + 1 - lo) * math.sqrt(kk)
            sig = out
        elif lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def bubble(t0, count=6, gain=0.13, pan=0.0):
        """Noi soi ung uc: bong nuoc tram noi len (khong phai beep thoai)."""
        for i in range(count):
            f = 150 + (i % 4) * 45
            add(tone(f, f * 1.9, 0.16, gain, "sine", decay=0.09),
                t0 + i * 0.34, pan=pan)
            add(noise(0.10, gain * 0.4, lp=18, decay=0.06), t0 + i * 0.34,
                pan=pan)

    def crackle(t0, dur=3.0, gain=0.10, pan=0.0):
        """Lua bep reo: no li ti ngau nhien xac dinh."""
        steps = int(dur * 9)
        for i in range(steps):
            if rng.random() < 0.72:
                add(noise(0.045, gain * (0.5 + rng.random()), lp=6,
                          decay=0.025), t0 + i / 9 + rng.random() * 0.06,
                    pan=pan + (rng.random() - 0.5) * 0.5)

    def engine(t0, dur=3.0, gain=0.12, pan=0.0):
        for i, (f0, f1) in enumerate([(78, 132), (104, 168), (122, 188),
                                      (138, 100)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4, pan=pan)
            add(noise(dur / 4, gain * 0.35, lp=20), t0 + i * dur / 4, pan=pan)

    def pop(t0, gain=0.20, pan=0.0):
        add(tone(560, 180, 0.15, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.08, gain * 0.35, lp=14, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.10, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.36, gain, "pluck", decay=0.22), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.38, gain, "pluck", decay=0.24), t0 + i * gap)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(659 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def whoosh(t0, dur=1.6, gain=0.15, pan=0.0):
        add(noise(dur, gain, sweep=(28, 5), decay=dur * 0.7), t0, pan=pan)

    def clank(t0, gain=0.13, pan=0.0):
        """Kim loai phu tung cham nhau."""
        for i, f in enumerate((1244, 1866, 932)):
            add(tone(f, f * 0.97, 0.28, gain * (1 - i * 0.22), "pluck",
                     decay=0.16), t0 + i * 0.07, pan=pan)
        add(noise(0.06, gain * 0.5, lp=8, decay=0.03), t0, pan=pan)

    def eat(t0, count=4, gain=0.12, pan=0.2):
        for i in range(count):
            add(noise(0.16, gain, lp=10, decay=0.09), t0 + i * 0.52, pan=pan)
            add(tone(320, 210, 0.13, gain * 0.7, "sine", decay=0.07),
                t0 + i * 0.52 + 0.18, pan=pan)

    def splash(t0, dur=2.2, gain=0.16):
        add(noise(dur, gain, sweep=(6, 26), decay=dur * 0.75), t0)
        for i in range(7):
            add(tone(420 + i * 60, 240, 0.14, gain * 0.5, "sine", decay=0.08),
                t0 + 0.2 + i * 0.24, pan=-0.4 + i * 0.13)
        add(noise(1.2, gain * 0.8, lp=4, decay=0.8), t0 + 0.3)  # xi hoi nuoc

    def bird(t0, gain=0.05, pan=0.0):
        for i in range(3):
            f = 2800 + (i % 2) * 500
            add(tone(f, f * 1.25, 0.11, gain, "sine", decay=0.07),
                t0 + i * 0.17, pan=pan)

    def stomach_growl(t0, gain=0.14, pan=0.0):
        add(tone(92, 64, 0.55, gain, "square", decay=0.4), t0, pan=pan)
        add(tone(138, 96, 0.45, gain * 0.6, "sine", decay=0.32),
            t0 + 0.12, pan=pan)

    # ---------- nhac nen ke thua NHAC-043 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-043*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.94), (53, 0.98), (83, 0.95),
                     (103, 1.0), (123, 0.97), (142, 0.98), (160, 1.0),
                     (169, 0.9)]
        pos = 0
        while pos < n:
            seg_len = min(len(loop), n - pos)
            t_mid = (pos + seg_len / 2) / SR
            g = track(t_mid, gain_keys)
            mix[pos:pos + seg_len] += loop[:seg_len] * g
            pos += seg_len
    else:
        chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
                  (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
        tcur, bi = 0.0, 0
        while tcur < DUR - 0.2:
            for f in chords[bi % 4]:
                add(tone(f, f, 2.0, 0.07, "sine"), tcur)
            add(tone(chords[bi % 4][0] / 2, chords[bi % 4][0] / 2, 1.8,
                     0.16, "pluck", decay=0.9), tcur)
            tcur += 2.0
            bi += 1

    # ---------- nen suoi chay lien tuc + chim hot rai rac
    tt = np.arange(n) / SR
    s_env = np.array([track(float(x), STREAM_KEYS) for x in tt[::441]])
    s_env = np.interp(tt, tt[::441], s_env)
    swell = 0.74 + 0.26 * np.sin(2 * np.pi * tt / 5.7) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(26) / 26, mode="same") * math.sqrt(26)
        mix[:, ch] += lp * 0.042 * s_env * swell
        raw2 = rng.standard_normal(n)
        lp2 = np.convolve(raw2, np.ones(5) / 5, mode="same") * math.sqrt(5)
        mix[:, ch] += lp2 * 0.012 * s_env * swell
    for bt in range(4, 166, 11):
        bird(bt + (bt % 3) * 1.3, gain=0.042, pan=-0.5 + (bt % 4) * 0.33)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-169*.wav", 0.3, 0.9)      # mo man noi nau bugi
    asset_at("assets/sfx/SFX-170*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-171*.wav", 43.4, 0.85)    # rac roi ca doan doi
    asset_at("assets/sfx/SFX-172*.wav", 160.4, 0.9)    # chot com ti hon

    # ---------- SFX synth theo canh
    crackle(0.3, 2.6, 0.10)                            # 1 gap bugi
    bubble(0.4, 5, 0.13, pan=0.1)
    clank(1.1, 0.13, pan=0.1)
    ting(1.8, 0.11, 1760)
    bubble(3.5, 8, 0.12, pan=-0.2)                     # 2 giai thich luat
    crackle(4.0, 4.0, 0.08)
    arp(8.4, [659, 784, 988], 0.14, 0.09)
    clank(13.5, 0.12, pan=0.2)                         # 3 lap bugi, no may
    engine(15.6, 4.6, 0.14, pan=0.2)
    cheer(19.4, 6, 0.11)
    pop(23.5, 0.18, pan=-0.3)                          # 4 trung -> bong den
    bubble(24.0, 6, 0.12)
    ting(26.4, 0.12, 2093)
    arp(27.4, [880, 1109, 1319], 0.13, 0.10)
    bubble(33.5, 9, 0.13)                              # 5 mi -> day ga
    clank(36.4, 0.11, pan=0.2)
    stomach_growl(39.4, 0.15, pan=0.4)
    stomach_growl(44.4, 0.15, pan=-0.3)                # 6 ca doan doi
    stomach_growl(47.4, 0.16, pan=0.4)
    bubble(45.0, 7, 0.11)
    crackle(48.0, 3.6, 0.08)
    arp(53.5, [523, 659, 784], 0.15, 0.10)             # 7 bac kiem lam
    clank(57.4, 0.10, pan=0.3)
    bubble(59.4, 5, 0.11, pan=0.3)
    whoosh(63.5, 3.2, 0.14, pan=-0.3)                  # 8 day xe ra xa
    engine(64.0, 2.6, 0.09, pan=-0.3)
    clank(69.4, 0.12, pan=0.4)                         # guong xe Na
    ting(71.4, 0.10, 1568, pan=0.4)
    pop(73.5, 0.17, pan=0.3)                           # 9 dat xe do choi
    arp(75.4, [784, 988, 1175], 0.13, 0.10)
    bubble(78.4, 6, 0.12)
    crackle(83.5, 4.2, 0.11)                           # 10 bo gao, com chin
    bubble(84.4, 9, 0.13)
    arp(89.4, [659, 784, 988, 1319], 0.13, 0.10)
    pop(93.5, 0.18)                                    # 11 mo noi com that
    cheer(94.4, 7, 0.12)
    eat(97.4, 4, 0.12, pan=0.3)
    eat(103.5, 5, 0.12, pan=-0.2)                      # 12 an cung bac
    eat(106.4, 4, 0.11, pan=0.3)
    arp(110.4, [659, 784, 988], 0.14, 0.09)
    for i in range(10):                                # 13 ghi so: but soat
        add(noise(0.14, 0.07, lp=8, decay=0.09), 113.6 + i * 0.72, pan=-0.2)
    ting(120.4, 0.10, 1319)
    engine(123.5, 3.4, 0.12, pan=0.3)                  # 14 xe that lai gan bep
    bubble(125.4, 7, 0.12, pan=-0.2)
    clank(128.4, 0.13, pan=-0.2)
    ting(130.4, 0.11, 1760, pan=-0.2)
    eat(133.5, 6, 0.13, pan=-0.3)                      # 15 Bap an them
    cheer(137.4, 5, 0.10)
    arp(139.4, [784, 988, 1319], 0.13, 0.10)
    splash(143.4, 2.6, 0.17)                           # 16 dap lua bang nuoc
    crackle(143.2, 1.6, 0.12)
    engine(147.4, 3.0, 0.11, pan=0.3)
    arp(149.4, [523, 659, 784], 0.15, 0.09)
    pop(151.5, 0.16)                                   # 17 hat com be ti
    bubble(152.4, 5, 0.10)
    ting(155.4, 0.11, 2093)
    arp(157.4, [1319, 1568, 2093], 0.12, 0.09)
    cheer(160.6, 7, 0.12)                              # 18 cuoi, gap com bang tam
    eat(162.4, 4, 0.10, pan=0.4)
    arp(166.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)

    fade = int(0.25 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    mix *= 0.94 / max(1e-6, np.abs(mix).max())
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------- SRT/thumb/SEO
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
    st = Stage(_bg("trai"))
    stream_flow(st, 1.6)
    stove_pot(st, 436, 928, w=364, t=1.6, contents="bugi", lid_side=1)
    bulb(st, 592, 676, s=0.92, t=1.6)
    toy_scooter(st, 588, 1116, t=1.6, sign=False, length=176)
    st.tu(162, 1106, 492, expr="ngac", pose="cheer", blink=0, look=0.8)
    st.sparkles(436, 730, 1.6, n=8, rad=118)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 40, 28, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BẾP DÃ NGOẠI", (255, 214, 64)),
                                    ("NẤU RA", (255, 255, 255)),
                                    ("PHỤ TÙNG!", (140, 255, 180)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 40, 28))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE43", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "BUGI TRONG NỒI CƠM?!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(13, 148, 138, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE43.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE43"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE43.mp4", "srt": "XE43.srt",
                    "thumbnail": "XE43.jpg", "seo_json": "XE43-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE43.json",
                    "engine": "engine/render_xe43.py"}
    seo["declarations"] = {"made_for_kids": None, "ai_content": None,
                           "note": "Chưa tự khai — chờ quyết định của Tu khi đăng"}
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
    sheet = Image.new("RGB", (cols * pw, rows * (ph + 34)), (24, 40, 32))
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
        times = [float(x) for x in sys.argv[3].split(",")] \
            if len(sys.argv) > 3 else \
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108,
             118, 128, 138, 147, 156, 165.5]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]),
                             sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
    elif what == "seo":
        print(write_seo(sys.argv[2]))
