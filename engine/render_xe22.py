"""Render tron tap XE22 "Xe may bi say song" (166s, 18 canh, kich-ban/XE22.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE19).
Gag: xe tren mu say song o bong bong -> moi thu trong gio bien thanh do bien
(banh mi thanh hai sam, dep thanh ca duoi) -> xem phim duong bang cho xe quen
song -> cap ben banh mi tro lai, dep ca duoi nhay khoi chau doi boi ve bien.
Pha lac that (xoay khung), song bien dong, bong bong/ca duoi/man hinh phim
chuyen dong tung canh. Phu de dot + SRT.
Am thanh: NHAC-022 loop + nen song bien lien tuc + SFX synth (o bong bong,
coi pha, song vo, vo canh ca duoi, bien hinh pop, truot, te nuoc) + SFX ke
thua xe22 (SFX-085..088).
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

# Thuyen truong pha: ao trang vien navy, toc bac + ria (khung "tho")
chars.DESIGNS["captain"] = dict(top=(245, 248, 252, 255),
                                top_sh=(205, 218, 235, 255),
                                pants=(34, 52, 92, 255), shoe=(30, 34, 44, 255),
                                hair="grey", chubby=1.08,
                                skin=(248, 196, 156, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE22.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Thuyền trưởng phà": (120, 205, 255)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
NAVY = (28, 62, 120, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
SEA = (24, 140, 190, 255)
SEA_D = (16, 104, 158, 255)
SEA_L = (110, 205, 240, 255)
SAND = (246, 220, 160, 255)
WOOD = (186, 138, 88, 255)
WOOD_D = (140, 98, 60, 255)
BREAD = (238, 176, 92, 255)
BREAD_D = (196, 128, 56, 255)
CUC = (74, 110, 76, 255)
CUC_D = (48, 80, 56, 255)
RAY = (96, 140, 190, 255)
RAY_D = (64, 102, 152, 255)
SICK = (150, 225, 150)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="pha"):
    key = ("bg22", kind)

    def make():
        img = Image.new("RGB", (W, H), (170, 225, 250))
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
                   stroke_fill=(20, 26, 40, 255))

        def line(pts, fill, w=4):
            d.line([(X(x), X(y)) for x, y in pts], fill=fill,
                   width=max(1, int(w * S)), joint="curve")

        def poly(pts, fill, outline=OUTLINE):
            d.polygon([(X(x), X(y)) for x, y in pts], fill=fill,
                      outline=outline)

        def sky_sea(horizon=440):
            top, bot = (80, 168, 242), (205, 244, 252)
            for i in range(8):
                k = i / 7
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * horizon / 8), W,
                             X((i + 1) * horizon / 8)], fill=col)
            for i in range(8):  # tia nang
                a = i * math.pi / 4
                line([(630 + math.cos(a) * 60, 84 + math.sin(a) * 60),
                      (630 + math.cos(a) * 82, 84 + math.sin(a) * 82)],
                     (255, 214, 64, 255), 7)
            el(578, 32, 682, 136, (255, 224, 92, 255), OUTLINE, 4)
            el(598, 52, 662, 116, (255, 242, 166, 255))
            # dao xa + hai dang
            poly([(-30, horizon), (90, horizon - 74), (220, horizon)],
                 (86, 166, 128, 255))
            poly([(500, horizon), (610, horizon - 58), (740, horizon)],
                 (104, 180, 140, 255))
            rr(96, horizon - 150, 122, horizon - 66, 5,
               (245, 248, 252, 255), OUTLINE, 3)
            line([(96, horizon - 122), (122, horizon - 122)], RED, 12)
            line([(96, horizon - 96), (122, horizon - 96)], RED, 12)
            el(92, horizon - 172, 126, horizon - 146, GOLD, OUTLINE, 3)
            # mat bien
            d.rectangle([0, X(horizon), W, H], fill=SEA[:3])
            for i in range(7):
                y = horizon + 26 + i * 62
                col = SEA_L if i % 2 == 0 else SEA_D
                for j in range(5):
                    x = j * 168 + (i % 2) * 70 - 40
                    line([(x, y), (x + 46, y - 13), (x + 92, y)],
                         col + (200,) if len(col) == 3 else col, 7)

        def sign(cx, cy, s, fill, size=36):
            rr(cx - 118, cy - 34, cx + 118, cy + 34, 16, fill,
               (255, 255, 255, 255), 4)
            txt(cx, cy, s, size)

        def life_ring(cx, cy, r=52):
            el(cx - r, cy - r, cx + r, cy + r, (255, 255, 255, 255),
               OUTLINE, 4)
            for a in (45, 135, 225, 315):
                ar = math.radians(a)
                x, y = cx + math.cos(ar) * r * 0.82, cy + math.sin(ar) * r * 0.82
                el(x - 17, y - 17, x + 17, y + 17, RED)
            el(cx - r * 0.52, cy - r * 0.52, cx + r * 0.52, cy + r * 0.52,
               (170, 225, 250, 255), OUTLINE, 3)

        if kind == "pha":
            sky_sea(440)
            sign(552, 262, "PHÀ BIỂN", NAVY, 40)
            rr(544, 296, 562, 560, 5, WOOD_D, OUTLINE, 3)
            life_ring(96, 560, 54)
            # lan can pha
            for px in range(20, 720, 86):
                rr(px, 700, px + 14, 952, 5, (240, 246, 252, 255), OUTLINE, 2)
            line([(-10, 712), (730, 712)], (240, 246, 252, 255), 16)
            line([(-10, 712), (730, 712)], NAVY, 5)
            line([(-10, 828), (730, 828)], (240, 246, 252, 255), 11)
            # san pha
            d.rectangle([0, X(948), W, H], fill=(96, 140, 170))
            line([(0, 948), (720, 948)], NAVY, 8)
            for i in range(6):
                line([(i * 140 - 40, 1280), (i * 140 + 30, 952)],
                     (76, 116, 148, 255), 6)
            for i in range(5):
                rr(i * 168 + 26, 1036, i * 168 + 116, 1052, 7,
                   (255, 240, 180, 220))
            return img.convert("RGBA")

        if kind == "khoang":
            top, bot = (255, 240, 205), (250, 222, 178)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 96), W, X((i + 1) * 96)], fill=col)
            sign(536, 262, "KHOANG PHÀ", TEAL, 33)
            # cua so lon nhin ra bien
            for (wx0, wx1) in [(36, 300), (356, 520)]:
                rr(wx0, 330, wx1, 610, 26, (120, 200, 240, 255), OUTLINE, 5)
                poly([(wx0 + 6, 520), (wx0 + 90, 452), (wx0 + 170, 520)],
                     (86, 166, 128, 255), outline=None)
                d.rectangle([X(wx0 + 6), X(516), X(wx1 - 6), X(604)],
                            fill=SEA[:3])
                for j in range(3):
                    y = 540 + j * 24
                    line([(wx0 + 24 + j * 30, y), (wx0 + 70 + j * 30, y - 10),
                          (wx0 + 116 + j * 30, y)], SEA_L, 6)
                el(wx1 - 74, 356, wx1 - 30, 400, (255, 224, 92, 255),
                   OUTLINE, 3)
                line([((wx0 + wx1) / 2, 334), ((wx0 + wx1) / 2, 606)],
                     OUTLINE, 5)
            life_ring(630, 560, 50)
            # ghe dai + san
            rr(30, 880, 330, 918, 9, WOOD, OUTLINE, 3)
            rr(52, 918, 72, 968, 4, WOOD_D)
            rr(288, 918, 308, 968, 4, WOOD_D)
            rr(30, 800, 330, 838, 9, (150, 110, 230, 255), OUTLINE, 3)
            d.rectangle([0, X(968), W, H], fill=(170, 140, 104))
            line([(0, 968), (720, 968)], WOOD_D, 7)
            for i in range(6):
                line([(i * 140 - 40, 1280), (i * 140 + 20, 972)],
                     (146, 116, 82, 255), 6)
            return img.convert("RGBA")

        # ben: ben pha cap bo
        sky_sea(470)
        sign(552, 262, "BẾN PHÀ", (62, 150, 84, 255), 40)
        rr(544, 296, 562, 600, 5, WOOD_D, OUTLINE, 3)
        # cau dan xuong phai
        poly([(470, 700), (740, 640), (740, 712), (470, 786)],
             (120, 130, 148, 255))
        for i in range(5):
            x = 492 + i * 56
            line([(x, 692 - i * 12), (x, 770 - i * 12)], (90, 100, 120, 255), 8)
        line([(462, 664), (740, 600)], (240, 246, 252, 255), 13)
        # san ben be tong
        d.rectangle([0, X(940), W, H], fill=(188, 194, 204))
        line([(0, 940), (720, 940)], (120, 130, 148, 255), 8)
        for i in range(6):
            line([(i * 140 - 40, 1280), (i * 140 + 26, 944)],
                 (158, 166, 180, 255), 6)
        for i in range(4):
            rr(i * 190 + 30, 1036, i * 190 + 130, 1052, 7,
               (255, 240, 180, 220))
        # coc neo + thung go + day neo
        for px in (66, 640):
            rr(px, 862, px + 34, 952, 9, (52, 60, 78, 255), OUTLINE, 3)
            el(px - 5, 848, px + 39, 880, (74, 84, 104, 255), OUTLINE, 3)
        rr(28, 760, 132, 850, 8, WOOD, OUTLINE, 3)
        line([(28, 760), (132, 850)], WOOD_D, 7)
        line([(132, 760), (28, 850)], WOOD_D, 7)
        life_ring(150, 560, 50)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def bubbles(st, cx, cy, t, n=7, rise=170, spread=54, seed=0, fish=False):
    """Bong bong o tu xe tren mu bay len, mot bong thanh ca nho."""
    for i in range(n):
        ph = ((t * 0.42 + i / n + seed * 0.13) % 1.0)
        x = cx + math.sin(ph * 7 + i * 2.1 + seed) * spread * (0.3 + ph)
        y = cy - ph * rise
        r = 9 + ph * 17
        a = int(235 * (1 - ph * 0.55))
        st.el(x - r, y - r, x + r, y + r, (205, 242, 252, 110),
              (255, 255, 255, a), 4)
        st.el(x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15,
              (255, 255, 255, a))
    if fish:
        ph = ((t * 0.30 + seed * 0.2) % 1.0)
        fx = cx + 66 + ph * 60
        fy = cy - 60 - ph * 130
        s = 30 + ph * 16
        st.poly([(fx - s, fy), (fx - s * 0.2, fy - s * 0.55),
                 (fx + s * 0.55, fy - s * 0.3), (fx + s * 0.55, fy + s * 0.3),
                 (fx - s * 0.2, fy + s * 0.55)], (120, 205, 245, 235))
        st.poly([(fx - s, fy), (fx - s * 1.45, fy - s * 0.5),
                 (fx - s * 1.45, fy + s * 0.5)], (80, 170, 225, 235))
        st.el(fx + s * 0.22, fy - s * 0.22, fx + s * 0.42, fy - s * 0.02,
              (24, 28, 40, 255))


def sick_tint(st, gx, gy, h, k=1.0):
    """Vet xanh tai quanh xe tren mu (khong che xe vang) + vong choang."""
    if k <= 0.03:
        return
    cx, cy = gx + h * 0.02, gy - h * 1.20
    ov = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([D(cx - h * 0.26), D(cy - h * 0.14), D(cx + h * 0.26),
                D(cy + h * 0.10)], fill=SICK + (int(62 * k),))
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")
    for i in range(3):
        a = i * 2.1
        x = cx + math.cos(a) * h * 0.30
        y = cy - h * 0.16 + math.sin(a) * h * 0.05
        st.text(x, y, "~", int(h * 0.11), (70, 180, 110, int(230 * k)),
                stroke=2)


def bread(st, cx, cy, w=170, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    pts = [P(math.cos(a) * w / 2, math.sin(a) * w * 0.21)
           for a in [i * math.pi / 12 for i in range(25)]]
    st.poly(pts, BREAD)
    pts2 = [P(math.cos(a) * w * 0.42, -w * 0.05 + math.sin(a) * w * 0.13)
            for a in [i * math.pi / 12 for i in range(25)]]
    st.poly(pts2, (250, 204, 132, 255), outline=None)
    for dx in (-0.28, -0.09, 0.10, 0.28):
        x0, y0 = P(dx * w - 14, -w * 0.10)
        x1, y1 = P(dx * w + 14, w * 0.02)
        st.line([(x0, y0), (x1, y1)], BREAD_D, 8)


def sea_cucumber(st, cx, cy, w=170, t=0.0, shrink=0.0):
    w = w * (1 - 0.35 * shrink)
    squash = 1 - 0.25 * abs(math.sin(t * 3.2)) * (0.4 + shrink)
    hh = w * 0.30 * squash
    pts = [(cx + math.cos(a) * w / 2, cy + math.sin(a) * hh)
           for a in [i * math.pi / 14 for i in range(29)]]
    st.poly(pts, CUC)
    for i in range(9):  # gai mem tren lung
        dx = -w * 0.4 + i * w * 0.1
        dy = -hh * math.sqrt(max(0.0, 1 - (dx / (w / 2)) ** 2))
        st.el(cx + dx - 10, cy + dy - 12, cx + dx + 10, cy + dy + 8, CUC_D,
              OUTLINE, 2)
    for dx in (-0.25, 0.0, 0.25):  # vet sang uot
        st.el(cx + dx * w - 16, cy - hh * 0.45, cx + dx * w + 16,
              cy - hh * 0.45 + 13, (190, 230, 200, 200))
    # mat nguoi quen: mat lim dim o dau phai
    st.arc(cx + w * 0.30, cy - 16, cx + w * 0.44, cy + 8, 200, 340,
           OUTLINE, 5)


def stingray(st, cx, cy, w=180, t=0.0, flap=1.0, strap=True, flip=1):
    """Ca duoi dep: canh vo, duoi dai, quai dep tren lung."""
    f = math.sin(t * 6.0) * 0.30 * flap
    hh = w * 0.34
    pts = [(cx - flip * w / 2, cy + f * hh * 1.6),
           (cx - flip * w * 0.18, cy - hh),
           (cx + flip * w * 0.30, cy - hh * 0.72),
           (cx + flip * w / 2, cy - f * hh * 0.4),
           (cx + flip * w * 0.22, cy + hh * 0.78),
           (cx - flip * w * 0.20, cy + hh * 0.9)]
    st.poly(pts, RAY)
    st.poly([(cx - flip * w * 0.30, cy - hh * 0.3),
             (cx + flip * w * 0.10, cy - hh * 0.62),
             (cx + flip * w * 0.26, cy), (cx - flip * w * 0.05, cy + hh * 0.4)],
            (150, 195, 235, 255), outline=None)
    # duoi uon
    tail = [(cx - flip * w * (0.42 + i * 0.09),
             cy + hh * 0.55 + math.sin(t * 6 - i * 1.1) * 13 * flap)
            for i in range(6)]
    st.line(tail, RAY_D, 8)
    # dom trang + mat
    for dx, dy in [(-0.22, -0.2), (0.02, 0.25), (0.2, -0.35)]:
        st.el(cx + flip * dx * w - 8, cy + dy * hh - 8,
              cx + flip * dx * w + 8, cy + dy * hh + 8,
              (255, 255, 255, 220))
    ex = cx + flip * w * 0.33
    st.el(ex - 11, cy - hh * 0.42, ex + 11, cy - hh * 0.42 + 22,
          (255, 255, 255, 255), OUTLINE, 3)
    st.el(ex - 5, cy - hh * 0.36, ex + 6, cy - hh * 0.36 + 11,
          (24, 28, 40, 255))
    if strap:  # quai dep
        st.arc(cx - w * 0.16, cy - hh * 1.05, cx + w * 0.16, cy + hh * 0.25,
               180, 360, RED, 13)
        st.el(cx - 13, cy - hh * 1.02, cx + 13, cy - hh * 1.02 + 26, GOLD,
              OUTLINE, 3)


def sandal(st, cx, cy, w=110, ang=0.0, col=RED):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    pts = [P(math.cos(a) * w / 2, math.sin(a) * w * 0.20)
           for a in [i * math.pi / 12 for i in range(25)]]
    st.poly(pts, col)
    x0, y0 = P(-w * 0.30, 0)
    x1, y1 = P(0, -w * 0.34)
    x2, y2 = P(w * 0.30, 0)
    st.line([(x0, y0), (x1, y1), (x2, y2)], (255, 255, 255, 255), 11)


def basket(st, cx, cy, w=300, contents=None, t=0.0, lid_k=0.0):
    """Gio xe: contents ve truoc mieng gio, than gio de len phan duoi.
    cy = mieng gio. contents: list ten 'bread'/'cuc'/'ray'/'sandal'."""
    contents = contents or []
    hh = w * 0.52
    slots = {1: [0], 2: [-0.24, 0.24], 3: [-0.30, 0.0, 0.30]}[max(1, len(contents))]
    for i, item in enumerate(contents):
        dx = slots[i] * w
        bob = math.sin(t * 3.4 + i * 1.7) * 7
        if item == "bread":
            bread(st, cx + dx, cy - 42 + bob, w=w * 0.52,
                  ang=math.sin(t * 2 + i) * 0.06)
        elif item == "cuc":
            sea_cucumber(st, cx + dx, cy - 38 + bob, w=w * 0.52, t=t + i)
        elif item == "ray":
            stingray(st, cx + dx, cy - 50 + bob, w=w * 0.54, t=t + i * 0.7,
                     flip=1 if i % 2 == 0 else -1)
        elif item == "sandal":
            sandal(st, cx + dx, cy - 36 + bob, w=w * 0.40,
                   ang=-0.25 + i * 0.4)
    # than gio luoi
    st.poly([(cx - w / 2, cy), (cx + w / 2, cy),
             (cx + w * 0.38, cy + hh), (cx - w * 0.38, cy + hh)],
            (120, 150, 175, 235))
    for i in range(7):
        x0 = cx - w / 2 + i * w / 6
        x1 = cx - w * 0.38 + i * w * 0.76 / 6
        st.line([(x0, cy), (x1, cy + hh)], (70, 95, 120, 255), 6)
    for j in range(3):
        y = cy + hh * (0.30 + j * 0.26)
        half = w / 2 - (w * 0.12) * (j + 1) / 3.4
        st.line([(cx - half, y), (cx + half, y)], (70, 95, 120, 255), 6)
    st.rr(cx - w / 2 - 8, cy - 16, cx + w / 2 + 8, cy + 16, 14, NAVY,
          OUTLINE, 3)
    if lid_k > 0.03:  # nap gio mo nghieng
        st.line([(cx - w / 2, cy - 10),
                 (cx - w / 2 - 60 * lid_k, cy - 110 * lid_k)], NAVY, 15)


def screen_film(st, cx, cy, w=330, t=0.0):
    """Man hinh chieu phim duong bang thang tap qua dong co."""
    hh = w * 0.72
    st.rr(cx - w / 2 - 10, cy - hh / 2 - 10, cx + w / 2 + 10,
          cy + hh / 2 + 10, 22, (34, 40, 56, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2, 14,
          (150, 220, 250, 255))
    # dong co + duong thang phoi canh, vach ke chay ve phia nguoi xem
    st.poly([(cx - w / 2, cy + hh * 0.08), (cx + w / 2, cy + hh * 0.08),
             (cx + w / 2, cy + hh / 2), (cx - w / 2, cy + hh / 2)],
            (110, 205, 120, 255), outline=None)
    st.poly([(cx - 26, cy + hh * 0.08), (cx + 26, cy + hh * 0.08),
             (cx + w * 0.30, cy + hh / 2), (cx - w * 0.30, cy + hh / 2)],
            (96, 102, 116, 255), outline=None)
    for i in range(4):
        ph = ((t * 0.85 + i / 4) % 1.0)
        y = cy + hh * 0.10 + ph * hh * 0.38
        ww = 4 + ph * 15
        st.rr(cx - ww / 2, y, cx + ww / 2, y + 6 + ph * 26, 4,
              (255, 240, 180, 255))
    st.el(cx + w * 0.30, cy - hh * 0.40, cx + w * 0.44, cy - hh * 0.40 + w * 0.14,
          (255, 224, 92, 255), OUTLINE, 3)
    for dx in (-0.38, 0.38):  # cay hai ben duong
        tx, ty = cx + dx * w, cy + hh * 0.22
        st.rr(tx - 6, ty, tx + 6, ty + 44, 3, WOOD_D)
        st.el(tx - 34, ty - 62, tx + 34, ty + 6, (62, 176, 92, 255),
              OUTLINE, 3)
    st.text(cx, cy - hh / 2 + 30, "ĐƯỜNG BẰNG THẲNG TẮP", int(w * 0.085),
            (255, 255, 255, 255), stroke=2)
    # nut play + thanh tien trinh
    st.poly([(cx - w * 0.44, cy + hh * 0.36), (cx - w * 0.44, cy + hh * 0.46),
             (cx - w * 0.38, cy + hh * 0.41)], (255, 255, 255, 255),
            outline=None)
    st.rr(cx - w * 0.34, cy + hh * 0.40, cx + w * 0.44, cy + hh * 0.44, 5,
          (255, 255, 255, 160))
    prog = (t % 12) / 12
    st.rr(cx - w * 0.34, cy + hh * 0.40,
          cx - w * 0.34 + w * 0.78 * prog, cy + hh * 0.44, 5, RED)


def basin(st, cx, cy, w=330, t=0.0):
    hh = w * 0.40
    st.poly([(cx - w / 2, cy), (cx + w / 2, cy),
             (cx + w * 0.40, cy + hh), (cx - w * 0.40, cy + hh)],
            (66, 160, 220, 255))
    st.el(cx - w / 2, cy - 30, cx + w / 2, cy + 30, (150, 220, 250, 255),
          OUTLINE, 4)
    for i in range(4):
        x = cx - w * 0.36 + ((i * 97 + t * 46) % (w * 0.72))
        st.line([(x, cy + 2), (x + 34, cy - 7), (x + 68, cy + 2)],
                (255, 255, 255, 210), 6)
    st.line([(cx - w * 0.44, cy + hh * 0.42), (cx + w * 0.44, cy + hh * 0.42)],
            (40, 120, 190, 255), 8)


def captain(st, gx, gy, h=425, expr="cuoi", pose="hold", blink=0, look=0.0):
    st.person("captain", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look)
    hy = gy - h * 0.985
    # mu thuyen truong trang, vanh navy, neo vang
    dome = [(gx + math.cos(a) * h * 0.27, hy + 4 - math.sin(a) * h * 0.20)
            for a in [math.pi * i / 12 for i in range(13)]]
    st.poly(dome, (248, 250, 252, 255))
    st.el(gx - h * 0.30, hy - 6, gx + h * 0.30, hy + 22, NAVY, OUTLINE, 3)
    st.text(gx, hy - h * 0.115, "⚓", int(h * 0.13), GOLD, stroke=1)
    # cau vai + khan navy + cuc ao
    for sgn in (-1, 1):
        st.rr(gx + sgn * h * 0.20 - h * 0.075, gy - h * 0.615,
              gx + sgn * h * 0.20 + h * 0.075, gy - h * 0.565, 7, GOLD,
              OUTLINE, 2)
    st.poly([(gx - h * 0.09, gy - h * 0.60), (gx + h * 0.09, gy - h * 0.60),
             (gx, gy - h * 0.47)], NAVY)
    for i in range(3):
        st.el(gx - 8, gy - h * (0.44 - i * 0.07) - 8,
              gx + 8, gy - h * (0.44 - i * 0.07) + 8, GOLD, OUTLINE, 2)


def waves_fg(st, t, y=966, amp=1.0, n=6):
    """Song vo tien canh duoi san pha/ben."""
    for i in range(n):
        x = ((i * 173 + t * 90) % 860) - 90
        yy = y + math.sin(t * 2.6 + i * 1.9) * 9 * amp
        st.line([(x, yy), (x + 44, yy - 15 * amp), (x + 88, yy)],
                (255, 255, 255, 215), 8)
        st.el(x + 30, yy - 22 * amp, x + 58, yy - 22 * amp + 22,
              (255, 255, 255, 190))


def gulls(st, t, n=3):
    for i in range(n):
        x = ((i * 263 + t * (26 + i * 7)) % 840) - 60
        y = 150 + i * 56 + math.sin(t * 2 + i * 2) * 12
        f = math.sin(t * 7 + i * 2.2) * 12
        st.line([(x - 30, y + f), (x, y - 6), (x + 30, y + f)],
                (255, 255, 255, 255), 7)
        st.el(x - 9, y - 10, x + 9, y + 8, (255, 255, 255, 255), OUTLINE, 2)


def splash(st, cx, cy, t, n=8, power=1.0):
    for i in range(n):
        ph = ((t * 1.5 + i / n) % 1.0)
        a = math.pi * (0.15 + 0.7 * (i / max(1, n - 1)))
        x = cx + math.cos(a) * (30 + ph * 86) * power
        y = cy - math.sin(a) * ph * 92 * power + ph * ph * 60
        r = 7 + (1 - ph) * 9
        st.el(x - r, y - r, x + r, y + r, (170, 228, 252, int(230 * (1 - ph))),
              (255, 255, 255, int(200 * (1 - ph))), 3)


def sparkle_sea(st, cx, cy, t, n=7, rad=96):
    st.sparkles(cx, cy, t, n=n, rad=rad, col=(140, 230, 255, 255))


def plate(st, gx, gy, length=340, code="XE22"):
    px, py = gx - length * 0.44, gy - length * 0.34
    st.rr(px - 52, py - 26, px + 52, py + 26, 8, (255, 255, 255, 255),
          OUTLINE, 3)
    st.text(px, py, code, 34, INK)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.02), (372, 662, 1.05))
CAM[9] = ((360, 690, 1.01), (368, 684, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))
# bien do lac pha (do) theo canh: manh luc ra khoi, giam dan khi cap ben
ROCK = {1: 1.5, 2: 2.0, 3: 1.7, 4: 1.7, 5: 1.6, 6: 1.6, 7: 1.5, 8: 1.3,
        9: 1.1, 10: 1.0, 11: 0.7, 12: 0.45, 13: 0.25, 14: 0.2, 15: 0.2,
        16: 0.1, 17: 0.0, 18: 0.0}


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9
    sway = math.sin(t * 1.9) * 10          # lac theo song
    sway2 = math.sin(t * 1.9 + 1.4) * 10

    if sn <= 6:
        st = Stage(_bg("pha"))
    elif sn <= 12:
        st = Stage(_bg("khoang"))
    else:
        st = Stage(_bg("ben"))
    if sn not in (7, 8, 9, 10, 11, 12):
        st.clouds(t)
        gulls(st, t)

    if sn == 1:
        # Can mat Tu: xe tren mu tai xanh, o bong bong, guong cup
        st.scooter(520, gy + 44, length=330, tilt=math.sin(t * 1.9) * 2.4)
        plate(st, 520, gy + 44, 330)
        basket(st, 520, gy - 236, w=250, contents=["bread", "sandal"], t=t)
        st.tu(216 + sway, gy, 460, expr="ngac", pose=talk(t, "point_up", "point"),
              blink=blink_at(t), look=0.6)
        sick_tint(st, 216 + sway, gy, 460, 1.0)
        bubbles(st, 250 + sway, gy - 560, t, n=8, rise=190)
        st.bubble(430, 612, "Ợ… BONG BÓNG!", 32, tail=(268 + sway, gy - 540))
        st.badge(360, 478, "XE TRÊN MŨ TÁI XANH?!", 37, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Pha lac manh, doan xe nghieng theo song, Tu giu chat mu
        for (sx, ln) in [(118, 240), (622, 240)]:
            st.scooter(sx, gy + 52, length=ln,
                       tilt=math.sin(t * 1.9 + sx) * 4.5)
        st.person("na", 196 + sway, gy, 425, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(512 + sway2, gy, 440, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.8)
        sick_tint(st, 512 + sway2, gy, 440, 1.0)
        bubbles(st, 546 + sway2, gy - 536, t, n=7, rise=160, seed=1)
        basket(st, 356, gy - 128, w=270, contents=["bread", "sandal"], t=t)
        waves_fg(st, t, y=1088, amp=1.2)
        st.badge(360, 478, "XE SAY SÓNG RỒI!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Xe con gat guong yeu ot, bong bong thanh ca nho
        st.scooter(452, gy + 44, length=360, tilt=math.sin(t * 1.9) * 2.2)
        plate(st, 452, gy + 44, 360)
        basket(st, 452, gy - 252, w=270, contents=["sandal", "bread"], t=t)
        st.tu(176 + sway, gy, 450, expr="ngac", pose=talk(t, "scratch", "point_up"),
              blink=blink_at(t), look=0.7)
        sick_tint(st, 176 + sway, gy, 450, 1.0)
        bubbles(st, 214 + sway, gy - 548, t, n=8, rise=210, fish=True)
        st.badge(360, 478, "XE MÁY CŨNG SAY SÓNG?", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Na mo gio: banh mi thanh hai sam, Bap ha hoc, Tu ngac
        st.person("na", 132 + sway, gy, 420, expr="lo",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.person("bap", 540 + sway2, gy, 425, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.tu(638, gy - 96, 300, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        sick_tint(st, 638, gy - 96, 300, 0.9)
        bubbles(st, 660, gy - 470, t, n=5, rise=120, seed=2)
        basket(st, 338, gy - 196, w=320, contents=["cuc", "sandal"], t=t,
               lid_k=seg(lt, 0.4, 1.6))
        sparkle_sea(st, 338, gy - 262, t, n=8, rad=140)
        st.badge(360, 478, "GIỎ BIẾN THÀNH ĐỒ BIỂN!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap cam hai sam banh mi, no co lai, dat xuong gio tho dai
        k = seg(lt, 4.6, 6.4)
        hx = lerp(452, 560, k)
        hy = lerp(gy - 262 + bob, gy - 196, k)
        st.person("bap", 452 + sway, gy, 440, expr="lo",
                  pose=talk(t, "hold", "wide"), blink=blink_at(t, 0.6),
                  look=0.3)
        basket(st, 588, gy - 140, w=230, contents=["sandal"], t=t)
        sea_cucumber(st, hx, hy, w=210, t=t, shrink=seg(lt, 1.2, 4.2))
        st.tu(162 + sway2, gy, 430, expr="lo", pose="hold",
              blink=blink_at(t), look=0.9)
        sick_tint(st, 162 + sway2, gy, 430, 0.95)
        bubbles(st, 196 + sway2, gy - 524, t, n=6, rise=150, seed=3)
        if lt > 6.4:
            st.bubble(452, 620, "HẾT BÁNH RỒI…", 32, tail=(452, gy - 470))
        st.badge(360, 478, "BÁNH MÌ THÀNH HẢI SÂM!", 36,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Thuyen truong chi doi dep dang bien thanh ca duoi trong gio
        basket(st, 380, gy - 200, w=320, contents=["ray", "ray"], t=t)
        sparkle_sea(st, 380, gy - 260, t, n=8, rad=150)
        captain(st, 142 + sway, gy, 430, expr="cuoi",
                pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.5),
                look=0.9)
        st.tu(612 + sway2, gy, 420, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.9)
        sick_tint(st, 612 + sway2, gy, 420, 1.0)
        bubbles(st, 646 + sway2, gy - 512, t, n=7, rise=160, seed=4)
        st.badge(360, 478, "DÉP THÀNH CÁ ĐUỐI!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Hai ca duoi dep vo canh trong gio, Tu giu chat mieng gio (khoang)
        basket(st, 392, gy - 190, w=340, contents=["ray", "ray"], t=t)
        splash(st, 392, gy - 250, t, n=7, power=0.8)
        st.tu(160 + sway, gy, 445, expr="ngac",
              pose=talk(t, "hold", "wide"), blink=blink_at(t), look=0.9)
        sick_tint(st, 160 + sway, gy, 445, 0.95)
        bubbles(st, 196 + sway, gy - 542, t, n=7, rise=170, seed=5)
        st.bubble(520, 612, "SẮP BƠI MẤT RỒI!", 31, tail=(420, gy - 300))
        st.badge(360, 478, "GIỮ CHẶT GIỎ KẺO BƠI MẤT!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Na mo man hinh phim duong bang, xe con he guong xem
        st.person("na", 138 + sway, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(632 + sway2, gy - 30, 380, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-0.9)
        sick_tint(st, 632 + sway2, gy - 30, 380, 0.8)
        bubbles(st, 660 + sway2, gy - 500, t, n=5, rise=130, seed=6)
        screen_film(st, 384, gy - 352, w=350, t=t)
        basket(st, 384, gy - 84, w=240, contents=["ray", "cuc"], t=t)
        st.badge(360, 478, "CHO XE XEM PHIM ĐƯỜNG BẰNG!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Xe xem phim, mau xanh tai nhat dan, bong bong it di
        k = seg(lt, 0.5, 8.5)
        st.tu(196 + sway * (1 - k * 0.6), gy, 455, expr="tit",
              pose=talk(t, "point", "hold"), blink=blink_at(t), look=0.9)
        sick_tint(st, 196 + sway * (1 - k * 0.6), gy, 455, 1.0 - k * 0.85)
        bubbles(st, 232 + sway, gy - 554, t, n=max(2, int(7 * (1 - k))),
                rise=150 * (1 - k * 0.4), seed=7)
        screen_film(st, 518, gy - 330, w=330, t=t)
        basket(st, 196, gy - 84, w=230, contents=["cuc", "ray"], t=t)
        if k > 0.55:
            st.sparkles(196, gy - 560, t, n=6, rad=86)
            st.bubble(292, 600, "ĐỠ SAY RỒI NÈ!", 32, tail=(230, gy - 540))
        st.badge(360, 478, "THẲNG TẮP, KHÔNG LẮC NỮA!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bap ngoi canh xe xem phim, pha van lac nhung ca hai yen tinh
        st.person("bap", 150 + sway * 0.5, gy, 425, expr="tit", pose="hold",
                  blink=blink_at(t, 0.6), look=0.9)
        st.tu(610 + sway2 * 0.5, gy - 24, 390, expr="tit", pose="hold",
              blink=blink_at(t), look=-0.9)
        sick_tint(st, 610 + sway2 * 0.5, gy - 24, 390, 0.35)
        bubbles(st, 638 + sway2 * 0.5, gy - 492, t, n=3, rise=110, seed=8)
        for i in range(3):  # Zzz yen tinh
            ph = ((t * 0.5 + i / 3) % 1.0)
            st.text(210 + ph * 40, gy - 500 - ph * 70, "Z",
                    int(22 + ph * 26), (90, 130, 220, int(255 * (1 - ph * 0.7))),
                    stroke=2)
        screen_film(st, 378, gy - 352, w=340, t=t)
        basket(st, 378, gy - 84, w=240, contents=["cuc", "ray"], t=t)
        st.badge(360, 478, "XEM PHIM HẾT SAY SÓNG!", 35,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Sap cap ben, song nho dan, xe ngan guong khoe khoan
        captain(st, 150 + sway * 0.5, gy, 430, expr="cuoi",
                pose=talk(t, "point_up", "wave_a"), blink=blink_at(t, 0.5),
                look=0.9)
        st.tu(628, gy - 24, 390, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.sparkles(628, gy - 500, t, n=7, rad=92)
        screen_film(st, 392, gy - 352, w=320, t=t)
        basket(st, 392, gy - 84, w=240, contents=["cuc", "ray"], t=t)
        st.bubble(248, 588, "SẮP CẬP BẾN!", 32, tail=(220, gy - 470))
        st.badge(360, 478, "GIỮ PHIM TỚI LÚC PHÀ DỪNG!", 33, NAVY,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Hai sam bien lai thanh banh mi, Bap reo om banh
        k = seg(lt, 1.0, 4.6)
        st.person("na", 130, gy, 420, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.9)
        jump = abs(math.sin(t * 5.5)) * 22 if lt > 4.6 else 0
        st.person("bap", 560, gy - jump, 430, expr="tit",
                  pose=talk(t, "cheer", "hold"), blink=blink_at(t, 0.6),
                  look=-0.8)
        if lt > 4.6:
            bread(st, 560, gy - jump - 288, w=170, ang=math.sin(t * 4) * 0.1)
        st.tu(662, gy - 110, 290, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        basket(st, 336, gy - 182, w=310, contents=["ray"], t=t)
        if k < 0.55:
            sea_cucumber(st, 282, gy - 240 + bob, w=190 * (1 - k * 0.7), t=t,
                         shrink=k)
        else:
            bread(st, 282, gy - 246 + bob, w=200 * (0.6 + 0.4 * k),
                  ang=math.sin(t * 3) * 0.07)
            st.sparkles(282, gy - 262, t, n=8, rad=104)
        st.badge(360, 478, "BÁNH MÌ TRỞ LẠI RỒI!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Tu luc gio: banh mi ve, dep van la ca duoi vo canh doi xuong nuoc
        basket(st, 452, gy - 200, w=330, contents=["bread", "ray"], t=t)
        stingray(st, 560, gy - 300 + math.sin(t * 4.5) * 16, w=170, t=t + 1)
        splash(st, 560, gy - 240, t, n=6, power=0.7)
        st.tu(176, gy, 450, expr="ngac", pose=talk(t, "scratch", "point"),
              blink=blink_at(t), look=0.9)
        st.bubble(360, 612, "DÉP ĐÂU RỒI?", 34, tail=(240, gy - 500))
        waves_fg(st, t, y=1088, amp=0.7)
        st.badge(360, 478, "CÒN ĐÔI DÉP ĐÂU?", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Bap xo chan vao dep ca duoi, bi keo truot ve phia man pha
        k = seg(lt, 1.4, 7.6)
        bx = lerp(392, 540, k)
        st.person("bap", bx, gy, 435, expr="ngac",
                  pose=talk(t, "wide", "wave_a"), blink=blink_at(t, 0.6),
                  look=0.7, leg=leg * 0.6)
        stingray(st, bx + 66, gy - 26, w=190, t=t, flap=1.3)
        stingray(st, bx - 90, gy - 60 + math.sin(t * 5) * 12, w=150, t=t + 2,
                 flip=-1)
        for i in range(4):  # vet truot
            x = bx - 60 - i * 46 - (t * 60 % 46)
            st.line([(x, gy + 18), (x + 34, gy + 18)],
                    (255, 255, 255, 200), 7)
        splash(st, 664, gy - 60, t, n=7, power=0.9)
        st.tu(150, gy, 430, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9)
        basket(st, 150, gy - 92, w=230, contents=["bread"], t=t)
        st.badge(360, 478, "DÉP CÁ ĐUỐI KÉO TRƯỢT!", 35,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Tu va Na keo Bap lai, ca duoi vung vay huong ra bien
        lean = math.sin(t * 3.6) * 14
        st.tu(138, gy, 430, expr="lo", pose="push",
              blink=blink_at(t), look=0.9, leg=leg * 0.5)
        st.person("na", 268, gy, 420, expr="lo", pose="push",
                  blink=blink_at(t, 0.3), look=0.9, leg=-leg * 0.5)
        st.person("bap", 492 + lean, gy, 435, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=0.8)
        stingray(st, 596 + lean, gy - 120 + math.sin(t * 5.5) * 18, w=190,
                 t=t, flap=1.4)
        stingray(st, 540 + lean, gy - 30, w=165, t=t + 1.5, flap=1.3)
        splash(st, 664, gy - 90, t, n=8, power=1.0)
        st.line([(330, gy - 300), (430 + lean, gy - 300)], OUTLINE, 6)
        st.badge(360, 478, "GIỮ BẮP LẠI, DÉP ĐÒI BƠI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Doan xuong pha, Tu om gio ca duoi vo canh, thuyen truong chao
        walk = seg(lt, 0.4, 8.4)
        tx = lerp(300, 470, walk)
        captain(st, 138, gy, 430, expr="tit", pose="wave_a",
                blink=blink_at(t, 0.5), look=0.9)
        st.tu(tx, gy - abs(math.sin(t * 8)) * 9, 435, expr="cuoi",
              pose="hold", blink=blink_at(t), look=0.6, leg=leg)
        basket(st, tx, gy - 238, w=250, contents=["ray", "ray"], t=t)
        st.scooter(640, gy + 48, length=250, wheel=t * 2.2)
        waves_fg(st, t, y=1088, amp=0.6)
        st.badge(360, 478, "CẬP BẾN! MANG DÉP ĐẶC BIỆT!", 33, NAVY,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Tu dat ca duoi vao chau nuoc o ben, chung boi vong vong
        basin(st, 452, gy - 150, w=360, t=t)
        for i in range(2):
            a = t * 1.5 + i * math.pi
            rx = 452 + math.cos(a) * 104
            ry = gy - 178 + math.sin(a) * 22
            stingray(st, rx, ry, w=158, t=t + i * 1.3, flap=0.8,
                     flip=1 if math.cos(a + 0.4) >= 0 else -1)
        splash(st, 452, gy - 180, t, n=7, power=0.8)
        st.tu(158, gy, 445, expr="tit", pose=talk(t, "point", "hold"),
              blink=blink_at(t), look=0.9)
        basket(st, 158, gy - 92, w=230, contents=["bread"], t=t)
        st.bubble(452, 612, "NUÔI CÁ TRONG CHẬU!", 31, tail=(452, gy - 230))
        st.badge(360, 478, "THẢ DÉP VÀO CHẬU NƯỚC!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Ca duoi nhay khoi chau huong ra bien, ca nhom duoi theo cuoi am
        basin(st, 196, gy - 128, w=300, t=t)
        for i in range(2):
            ph = clamp((lt - 0.8 - i * 0.9) / 5.2)
            rx = lerp(196 + i * 60, 640, ph)
            ry = gy - 190 - math.sin(ph * math.pi) * 190 + i * 56
            stingray(st, rx, ry, w=172, t=t + i, flap=1.4)
            if ph > 0.85:
                splash(st, 664, gy - 120 + i * 56, t, n=8, power=1.0)
        chase = abs(math.sin(t * 8.5)) * 12
        st.tu(140, gy - chase, 430, expr="tit", pose="push",
              blink=blink_at(t), look=0.9, leg=leg)
        st.person("na", 300, gy - chase * 0.7, 410, expr="tit", pose="push",
                  blink=blink_at(t, 0.3), look=0.9, leg=-leg)
        st.person("bap", 452, gy - chase, 400, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=0.8, leg=leg * 0.7)
        waves_fg(st, t, y=1088, amp=0.8)
        st.badge(360, 478, "DÉP VẪN ĐÒI BƠI VỀ BIỂN!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.4:
            st.badge(360, 558, "XE CỘ HOẠT HÌNH • XE22", 34, RED,
                     pop=seg(lt, 5.6, 6.3, "back"))

    img = st.img
    rock = ROCK.get(sn, 0.0) * math.sin(t * 1.9)
    if abs(rock) > 0.05:  # pha lac: xoay khung, phong to de khong lo goc
        big = img.resize((int(W * 1.07), int(H * 1.07)), Image.LANCZOS)
        rot = big.rotate(rock, resample=Image.BICUBIC, expand=False)
        x0 = (rot.width - W) // 2
        y0 = (rot.height - H) // 2
        img = rot.crop((x0, y0, x0 + W, y0 + H))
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
    txt = "XE22 • XE MÁY BỊ SAY SÓNG"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 20, 34, 225), outline=(255, 214, 64, 255),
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
                        fill=(13, 17, 28, 228), outline=(255, 255, 255, 90),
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
# cuong do song bien nen theo canh (lac manh -> khoang -> cap ben em)
SEA_KEYS = [(0, 0.85), (3, 1.0), (13, 0.95), (23, 0.95), (33, 0.9),
            (43, 0.95), (53, 0.8), (63, 0.7), (73, 0.62), (83, 0.58),
            (93, 0.5), (103, 0.42), (112, 0.5), (121, 0.55), (130, 0.6),
            (139, 0.55), (148, 0.5), (157, 0.62), (166, 0.55)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(22)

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

    def burp_bubbles(t0, count=5, gain=0.16, pan=0.0):
        """Xe o bong bong: tieng oc oc tram + pop nho."""
        for i in range(count):
            f = 300 + (i % 3) * 90
            add(tone(f, f * 0.45, 0.20, gain, "sine", decay=0.10),
                t0 + i * 0.34, pan=pan)
            add(tone(900 + i * 140, 1500 + i * 140, 0.09, gain * 0.4,
                     "sine", decay=0.05), t0 + i * 0.34 + 0.13, pan=pan)

    def ferry_horn(t0, count=2, gain=0.20):
        """Coi pha tram dai."""
        for i in range(count):
            add(tone(174, 174, 0.85, gain, "square", decay=0.7), t0 + i * 1.1)
            add(tone(261, 261, 0.85, gain * 0.65, "square", decay=0.7),
                t0 + i * 1.1)
            add(noise(0.8, gain * 0.18, lp=30, decay=0.6), t0 + i * 1.1)

    def wave_slap(t0, dur=2.6, gain=0.16):
        """Song vo man pha."""
        add(noise(dur, gain, sweep=(36, 8), decay=dur * 0.75), t0)
        add(noise(dur * 0.6, gain * 0.55, lp=6, decay=dur * 0.4), t0 + 0.25)

    def splash_sfx(t0, gain=0.17, pan=0.3):
        add(noise(0.55, gain, lp=7, decay=0.32), t0, pan=pan)
        for i in range(5):
            f = 1000 + rng.random() * 900
            add(tone(f, f * 0.55, 0.11, gain * 0.5, "sine", decay=0.05),
                t0 + 0.08 + i * 0.12, pan=pan)

    def flap(t0, count=6, gain=0.13, pan=0.2):
        """Ca duoi vo canh phach phach."""
        for i in range(count):
            add(noise(0.16, gain, sweep=(4, 20), decay=0.09),
                t0 + i * 0.30, pan=pan)
            add(tone(420, 240, 0.14, gain * 0.5, "sine", decay=0.07),
                t0 + i * 0.30, pan=pan)

    def transform(t0, gain=0.20):
        """Bien hinh do bien: pop + arp leng keng."""
        add(tone(520, 150, 0.18, gain, "sine", decay=0.07), t0)
        for i, f in enumerate([784, 988, 1319, 1568]):
            add(tone(f, f, 0.32, gain * 0.55, "pluck", decay=0.18),
                t0 + 0.10 + i * 0.11)
        splash_sfx(t0 + 0.15, gain * 0.7, pan=-0.2)

    def pop(t0, gain=0.26, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def gulls_sfx(t0, count=3, gain=0.06):
        for i in range(count):
            f = 1900 + (i % 2) * 350
            add(tone(f, f * 0.72, 0.28, gain, "sine", decay=0.18),
                t0 + i * 0.55, pan=-0.5 + i * 0.5)

    def slide(t0, dur=1.6, gain=0.14):
        """Truot tren san ben."""
        add(tone(700, 1500, dur, gain, "sine", decay=dur * 0.8), t0, pan=0.3)
        add(noise(dur, gain * 0.5, sweep=(20, 5), decay=dur * 0.7), t0)

    def screen_chime(t0, gain=0.11):
        for i, f in enumerate([659, 784, 988]):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.22), t0 + i * 0.16)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.12, "pluck", decay=0.30),
                t0 + i * 0.36)

    def engine(t0, dur=3.0, gain=0.15):
        for i, (f0, f1) in enumerate([(85, 150), (115, 195), (140, 220),
                                      (160, 115)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.3, lp=22), t0 + i * dur / 4)

    def creak(t0, count=4, gain=0.08):
        """Than pha keu cot ket theo song."""
        for i in range(count):
            add(tone(120 + (i % 2) * 40, 90, 0.5, gain, "sine", decay=0.35),
                t0 + i * 1.65, pan=-0.3 + (i % 2) * 0.6)

    # ---------- nhac nen ke thua NHAC-022 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-022*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.94), (53, 0.98), (73, 0.92),
                     (93, 0.95), (112, 1.0), (130, 0.98), (148, 1.0),
                     (166, 0.9)]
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

    # ---------- nen song bien lien tuc (stereo, nhip song ~3.3s)
    tt = np.arange(n) / SR
    sea_env = np.array([track(float(x), SEA_KEYS) for x in tt[::441]])
    sea_env = np.interp(tt, tt[::441], sea_env)
    swell = 0.62 + 0.38 * np.sin(2 * np.pi * tt / 3.3) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(26) / 26, mode="same") * math.sqrt(26)
        hp = raw - np.convolve(raw, np.ones(70) / 70, mode="same")
        mix[:, ch] += (lp * 0.075 + hp * 0.020) * sea_env * swell

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-085*.wav", 0.3, 0.9)      # mo man bong bong o
    asset_at("assets/sfx/SFX-086*.wav", 23.4, 0.85)    # luat gio bien do bien
    asset_at("assets/sfx/SFX-087*.wav", 121.4, 0.85)   # rac roi dep ca duoi
    asset_at("assets/sfx/SFX-088*.wav", 157.4, 0.9)    # chot dep nhay ve bien

    # ---------- SFX synth theo canh
    burp_bubbles(0.4, 4, 0.17, pan=-0.3)               # 1 xe o bong bong
    wave_slap(0.6, 2.2, 0.15)
    gulls_sfx(1.2, 2, 0.05)
    wave_slap(3.6, 3.2, 0.19)                         # 2 pha lac manh
    creak(4.2, 4, 0.08)
    burp_bubbles(6.4, 5, 0.15, pan=0.3)
    ferry_horn(10.4, 1, 0.16)
    burp_bubbles(13.6, 6, 0.16, pan=-0.3)              # 3 bong bong thanh ca
    arp(17.4, [784, 988, 1319], 0.14, 0.10)
    wave_slap(19.4, 2.8, 0.16)
    transform(23.8, 0.20)                              # 4 banh mi -> hai sam
    pop(27.4, 0.20)
    sad(29.4)
    burp_bubbles(33.6, 4, 0.14, pan=0.2)               # 5 hai sam co lai
    sad(37.4)
    pop(40.4, 0.18)
    ferry_horn(43.6, 2, 0.19)                          # 6 thuyen truong + coi pha
    transform(46.4, 0.18)
    flap(49.4, 5, 0.12)
    flap(53.6, 8, 0.15)                                # 7 ca duoi vo canh
    splash_sfx(56.4, 0.16)
    burp_bubbles(59.4, 4, 0.13, pan=-0.3)
    screen_chime(63.6, 0.12)                           # 8 mo phim duong bang
    engine(66.4, 2.8, 0.10)
    arp(70.4, [523, 659, 784], 0.14, 0.10)
    screen_chime(73.6, 0.10)                           # 9 xe xem phim do say
    burp_bubbles(75.4, 3, 0.10, pan=-0.3)
    arp(79.4, [659, 784, 988, 1175], 0.13, 0.11)
    engine(83.6, 3.0, 0.09)                            # 10 yen tinh xem phim
    arp(88.4, [523, 659, 784], 0.16, 0.09)
    ferry_horn(93.6, 2, 0.18)                          # 11 sap cap ben
    wave_slap(97.4, 2.6, 0.12)
    cheer(100.4, 5, 0.10)
    transform(104.4, 0.19)                             # 12 hai sam -> banh mi
    cheer(107.4, 7, 0.12)
    arp(110.4, [784, 988, 1175, 1319], 0.12, 0.11)
    flap(112.6, 6, 0.13)                               # 13 dep van la ca duoi
    splash_sfx(116.4, 0.15)
    pop(119.4, 0.18)
    slide(122.4, 1.8, 0.15)                            # 14 dep keo Bap truot
    flap(124.4, 7, 0.15)
    splash_sfx(128.4, 0.17)
    flap(130.6, 8, 0.16)                               # 15 giu Bap lai
    splash_sfx(134.4, 0.18)
    cheer(137.4, 5, 0.10)
    ferry_horn(139.6, 2, 0.18)                         # 16 cap ben xuong pha
    engine(143.4, 2.8, 0.12)
    flap(146.4, 4, 0.11)
    splash_sfx(148.6, 0.18, pan=0.1)                   # 17 tha vao chau nuoc
    flap(151.4, 5, 0.10)
    arp(154.4, [659, 784, 988], 0.14, 0.10)
    flap(157.8, 8, 0.16)                               # 18 nhay khoi chau
    splash_sfx(160.4, 0.19)
    cheer(161.4, 7, 0.12)
    arp(163.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    st = Stage(_bg("pha"))
    st.clouds(1.6)
    gulls(st, 1.6)
    captain(st, 648, 1106, 330, expr="cuoi", pose="wave_a", blink=0, look=-0.8)
    basket(st, 420, 886, w=300, contents=["ray", "cuc"], t=1.6)
    stingray(st, 520, 742, w=196, t=1.6, flap=1.2)
    splash(st, 520, 812, 1.6, n=7, power=0.8)
    st.tu(182, 1106, 490, expr="ngac", pose="point_up", blink=0, look=0.7)
    sick_tint(st, 182, 1106, 490, 1.0)
    bubbles(st, 220, 540, 1.6, n=8, rise=190, fish=True)
    waves_fg(st, 1.6, y=1146, amp=1.0)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("XE MÁY", (255, 214, 64)),
                                    ("BỊ SAY SÓNG?!", (255, 255, 255)),
                                    ("GIỎ BIẾN ĐỒ BIỂN", (140, 220, 255)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE22", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "DÉP BIẾN THÀNH CÁ ĐUỐI!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(28, 62, 120, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE22.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE22"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE22.mp4", "srt": "XE22.srt",
                    "thumbnail": "XE22.jpg", "seo_json": "XE22-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE22.json",
                    "engine": "engine/render_xe22.py"}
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
        times = [float(x) for x in sys.argv[3].split(",")] \
            if len(sys.argv) > 3 else \
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 107.5, 116.5,
             125.5, 134.5, 143.5, 152.5, 161.5]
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
