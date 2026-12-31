"""Render tron tap XE42 "Tui ngu cho khach di lac" (162s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale lanczos 1080x1920 @30fps khi ghep.
Gag: tui ngu moc vao chia xe thi di theo noi chu mo thay -> Tu thuc day xep
hang o ben xe -> thao moc cat chia rieng -> dem cam trai Na mo di bien, Bap
mo len nui an banh, leu bi keo hai phia -> mo tieng no may quen thuoc, ca
nhom cung mo ve gara -> sang ra o gara do choi cua em ut Tu.
Am thanh: NHAC-042 loop + nen rung thong (gio, chim sang, de dem) + SFX
synth (khoa keo, ngap, ngay, leu cang/coc bat, no may xe theo kich ban,
truot tui ngu, cua gara, bip chao buoi sang) + SFX ke thua xe42
(SFX-165..168) + sting NCH-014.
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai; tieng
no may/bip xe la tieng dong theo kich ban, khong phai gia thoai).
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
from render_xe01 import clamp, lerp, ease, seg, track
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE42.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Em út của Tú": (120, 230, 170)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
TEAL_L = (15, 181, 168, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
CREAM = (255, 244, 214, 255)
PINK = (244, 130, 160, 255)
GREEN = (74, 200, 110, 255)
PINE = (34, 120, 78, 255)
PINE_D = (22, 88, 60, 255)
PURPLE = (150, 110, 230, 255)
ORANGE = (255, 138, 42, 255)
SKIN = (255, 201, 163, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _pine_shape(d, X, cx, base, h, col, trunk=(110, 74, 48, 255)):
    wdt = h * 0.42
    d.rectangle([X(cx - h * 0.035), X(base - h * 0.16),
                 X(cx + h * 0.035), X(base)], fill=trunk)
    for i, k in enumerate((1.0, 0.78, 0.54)):
        yb = base - h * (0.10 + i * 0.27)
        yt = yb - h * 0.42
        d.polygon([(X(cx - wdt * k / 2), X(yb)), (X(cx), X(yt)),
                   (X(cx + wdt * k / 2), X(yb))], fill=col)


def _bg(kind="forest_day"):
    key = ("bg42", kind)

    def make():
        img = Image.new("RGB", (W, H), (140, 205, 240))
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

        def star(cx, cy, s, fill=(255, 238, 170, 235)):
            pts = []
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5
                r = s if i % 2 == 0 else s * 0.46
                pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            poly(pts, fill, outline=None)

        def grad(top, bot, y1=1280):
            for i in range(14):
                k = i / 13
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * y1 / 14), W, X((i + 1) * y1 / 14)],
                            fill=col)

        if kind.startswith("garage"):
            night = kind == "garage_night"
            grad((52, 58, 96) if night else (168, 214, 232),
                 (84, 88, 128) if night else (226, 238, 240), 900)
            # tuong + cua cuon giua
            rr(150, 210, 570, 900, 18, (196, 206, 220, 255) if not night
               else (96, 104, 142, 255), OUTLINE, 4)
            for i in range(9):
                y = 300 + i * 66
                line([(168, y), (552, y)], (150, 162, 182, 255), 7)
            rr(316, 830, 404, 862, 12, (90, 100, 120, 255), OUTLINE, 3)
            # bien gara tren cua
            rr(196, 118, 524, 196, 20, (16, 20, 44, 255),
               (255, 214, 64, 255), 5)
            txt(360, 157, "GARA ĐỒ CHƠI", 40, (255, 240, 205, 255))
            # ke xe do choi trai
            rr(18, 330, 140, 760, 12, (150, 104, 66, 255), OUTLINE, 4)
            for r in range(3):
                y = 440 + r * 140
                line([(26, y), (132, y)], (110, 74, 44, 255), 9)
                for c, col in enumerate([(232, 64, 64, 255),
                                         (64, 160, 230, 255),
                                         (255, 198, 26, 255)]):
                    cx = 48 + c * 34
                    rr(cx - 15, y - 34, cx + 15, y - 8, 7, col, OUTLINE, 2)
                    el(cx - 11, y - 14, cx - 1, y - 4, OUTLINE)
                    el(cx + 2, y - 14, cx + 12, y - 4, OUTLINE)
            # cua so phai: sao dem / nang sang
            rr(588, 320, 700, 560, 16, (18, 26, 66, 255) if night
               else (170, 225, 250, 255), (255, 214, 64, 255), 5)
            if night:
                for i in range(10):
                    star(606 + (i * 37) % 76, 346 + (i * 53) % 190, 9)
                el(638, 348, 686, 396, (244, 240, 210, 255), OUTLINE, 3)
            else:
                el(622, 348, 690, 416, (255, 226, 110, 255), OUTLINE, 3)
                el(640, 366, 672, 398, (255, 244, 180, 255))
            line([(644, 320), (644, 560)], (255, 214, 64, 255), 5)
            line([(588, 440), (700, 440)], (255, 214, 64, 255), 5)
            # bang dung cu nho phai duoi cua so
            rr(592, 600, 698, 740, 12, (240, 226, 196, 255), OUTLINE, 3)
            for i, col in enumerate([RED, TEAL, GOLD]):
                cx = 618 + i * 28
                line([(cx, 626), (cx, 690)], col, 9)
                el(cx - 9, 616, cx + 9, 634, col, OUTLINE, 2)
            # san gach
            d.rectangle([0, X(900), W, H],
                        fill=(104, 112, 140) if night else (150, 166, 188))
            for i in range(5):
                line([(0, 960 + i * 76), (720, 960 + i * 76)],
                     (120, 132, 156, 160), 4)
            for i in range(6):
                line([(i * 144 - 60, 1280), (i * 110 + 60, 900)],
                     (120, 132, 156, 130), 4)
            el(90, 940, 630, 1240, (255, 214, 64, 60))
            return img.convert("RGBA")

        # ---- rung thong: dawn / day / dusk / night
        pal = {
            "forest_dawn": ((150, 190, 235), (255, 214, 170),
                            (86, 170, 96), (58, 140, 78)),
            "forest_day": ((120, 200, 245), (205, 240, 250),
                           (96, 190, 100), (64, 156, 84)),
            "forest_dusk": ((110, 110, 190), (255, 170, 120),
                            (70, 140, 84), (48, 112, 70)),
            "camp_night": ((16, 24, 66), (44, 58, 112),
                           (38, 96, 70), (28, 76, 58)),
        }[kind]
        grad(pal[0], pal[1], 900)
        night = kind == "camp_night"
        if night:
            for i in range(52):
                x = (i * 173 + 41) % 700 + 10
                y = 30 + (i * 97) % 400
                if i % 6 == 0:
                    star(x, y, 11)
                else:
                    el(x - 3, y - 3, x + 3, y + 3, (255, 255, 240, 220))
            el(560, 70, 660, 170, (244, 240, 210, 255), OUTLINE, 3)
            el(586, 88, 622, 124, (214, 208, 182, 255))
        else:
            sx, sy = (118, 150) if kind != "forest_dusk" else (600, 210)
            for i in range(8):
                a = i * math.pi / 4
                line([(sx + math.cos(a) * 62, sy + math.sin(a) * 62),
                      (sx + math.cos(a) * 88, sy + math.sin(a) * 88)],
                     (255, 214, 64, 255), 8)
            el(sx - 56, sy - 56, sx + 56, sy + 56, (255, 226, 110, 255),
               OUTLINE, 4)
            el(sx - 32, sy - 32, sx + 32, sy + 32, (255, 244, 180, 255))
            for (bx, by) in [(330, 110), (430, 84), (520, 126)]:
                if kind == "forest_dusk" and bx > 400:
                    continue
                line([(bx - 22, by), (bx - 4, by - 13), (bx + 12, by)],
                     (52, 62, 110, 255), 6)
                line([(bx + 12, by), (bx + 28, by - 13), (bx + 44, by)],
                     (52, 62, 110, 255), 6)
        # day nui xa + rung thong xa
        poly([(-40, 700), (170, 430), (360, 700)], (96, 150, 170, 160),
             outline=None)
        poly([(300, 700), (540, 400), (760, 700)], (84, 138, 162, 150),
             outline=None)
        for i in range(11):
            cx = 20 + i * 68
            _pine_shape(d, X, cx, 760, 250 + (i % 3) * 46,
                        PINE_D if not night else (20, 66, 52, 255))
        # mat dat bai trai
        d.rectangle([0, X(740), W, H], fill=pal[2])
        el(-160, 800, 880, 1320, pal[3] + (255,))
        el(60, 900, 660, 1240, pal[2] + (255,))
        # loi dat giua
        poly([(300, 1280), (352, 900), (392, 900), (470, 1280)],
             (222, 192, 140, 210), outline=None)
        # thong gan hai ben khung (khong che giua)
        _pine_shape(d, X, 44, 1010, 560, PINE if not night else (24, 80, 60, 255))
        _pine_shape(d, X, 682, 1030, 600, PINE if not night else (24, 80, 60, 255))
        _pine_shape(d, X, 116, 900, 330, PINE_D if not night else (20, 66, 52, 255))
        _pine_shape(d, X, 612, 890, 310, PINE_D if not night else (20, 66, 52, 255))
        # hoa / co / dom dom tinh
        for i in range(26):
            x = 40 + (i * 149) % 640
            y = 930 + (i * 83) % 300
            if night:
                el(x - 4, y - 4, x + 4, y + 4, (255, 240, 150, 200))
            else:
                col = [(255, 150, 180, 255), (255, 240, 150, 255),
                       (255, 255, 255, 255)][i % 3]
                el(x - 6, y - 6, x + 6, y + 6, col)
        # bien go rung thong (tren trai, tranh badge giua)
        line([(150, 372), (150, 520)], (110, 74, 48, 255), 13)
        rr(34, 302, 266, 374, 14, (150, 104, 66, 255), OUTLINE, 4)
        txt(150, 338, "RỪNG THÔNG", 29, (255, 244, 214, 255))
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def twinkles(st, t, n=9, seed=0, y0=240, y1=720):
    for i in range(n):
        x = 50 + ((i * 173 + seed * 61) % 620)
        y = y0 + ((i * 97 + seed * 37) % max(10, y1 - y0))
        s = 7 + 6 * (0.5 + 0.5 * math.sin(t * 3.4 + i * 1.9))
        st.star(x, y, s, (255, 238, 170, 205))


def fireflies(st, t, n=12, seed=0):
    for i in range(n):
        x = 70 + ((i * 137 + seed * 53) % 580) + math.sin(t * 1.7 + i * 2.1) * 22
        y = 640 + ((i * 89 + seed * 31) % 330) + math.cos(t * 2.3 + i) * 16
        a = int(120 + 110 * (0.5 + 0.5 * math.sin(t * 3.1 + i * 1.7)))
        st.el(x - 7, y - 7, x + 7, y + 7, (255, 240, 150, a // 3))
        st.el(x - 3, y - 3, x + 3, y + 3, (255, 246, 180, a))


def zzz(st, cx, cy, t, n=3, col=(200, 225, 255, 255)):
    for i in range(n):
        ph = ((t * 0.42 + i / n) % 1.0)
        x = min(cx + ph * 62, 668) + math.sin(ph * 6 + i) * 11
        y = cy - ph * 140
        a = int(255 * (1 - ph * 0.5))
        st.text(x, y, "Z", int(28 + ph * 34), col[:3] + (a,), stroke=2)


def dream_trail(st, pts, t, col=(255, 224, 130, 255)):
    """Vet sang duong mo: cham sang chay doc duong cong qua cac diem."""
    for i in range(26):
        k = i / 25
        # noi suy Catmull-Rom don gian qua 3-4 diem bang Bezier bac cao
        x = y = 0.0
        m = len(pts) - 1
        for j, (px, py) in enumerate(pts):
            c = math.comb(m, j) * (k ** j) * ((1 - k) ** (m - j))
            x += c * px
            y += c * py
        pulse = 0.5 + 0.5 * math.sin(t * 5 - k * 14)
        r = 4 + 6 * pulse
        a = int(90 + 150 * pulse)
        st.el(x - r, y - r, x + r, y + r, col[:3] + (a,))
        if i % 6 == 2:
            st.star(x, y - 16, 9 + 4 * pulse, col[:3] + (a,))


def _icon_bus(st, cx, cy, s=1.0):
    st.rr(cx - 62 * s, cy - 40 * s, cx + 62 * s, cy + 26 * s, 14 * s,
          (64, 160, 230, 255), OUTLINE, 3)
    for i in range(3):
        x = cx - 48 * s + i * 36 * s
        st.rr(x, cy - 30 * s, x + 28 * s, cy - 4 * s, 6 * s,
              (205, 240, 250, 255), OUTLINE, 2)
    st.rr(cx - 62 * s, cy + 8 * s, cx + 62 * s, cy + 26 * s, 6 * s,
          GOLD, OUTLINE, 2)
    for sgn in (-1, 1):
        st.el(cx + sgn * 38 * s - 13 * s, cy + 18 * s,
              cx + sgn * 38 * s + 13 * s, cy + 44 * s, OUTLINE)
        st.el(cx + sgn * 38 * s - 6 * s, cy + 25 * s,
              cx + sgn * 38 * s + 6 * s, cy + 37 * s, (240, 244, 248, 255))


def _icon_cake(st, cx, cy, s=1.0):
    st.el(cx - 58 * s, cy + 26 * s, cx + 58 * s, cy + 46 * s,
          (205, 216, 228, 255), OUTLINE, 3)
    st.rr(cx - 46 * s, cy - 6 * s, cx + 46 * s, cy + 34 * s, 10 * s,
          (255, 182, 213, 255), OUTLINE, 3)
    st.rr(cx - 34 * s, cy - 38 * s, cx + 34 * s, cy - 2 * s, 10 * s,
          CREAM, OUTLINE, 3)
    for i in range(5):
        x = cx - 36 * s + i * 18 * s
        st.el(x - 7 * s, cy - 16 * s, x + 7 * s, cy - 2 * s, PINK)
    st.el(cx - 11 * s, cy - 58 * s, cx + 11 * s, cy - 36 * s, RED, OUTLINE, 2)
    st.line([(cx, cy - 56 * s), (cx + 8 * s, cy - 70 * s)], PINE, 4)


def _icon_mountain_cake(st, cx, cy, s=1.0):
    st.poly([(cx - 66 * s, cy + 44 * s), (cx - 8 * s, cy - 44 * s),
             (cx + 46 * s, cy + 44 * s)], (110, 150, 190, 255))
    st.poly([(cx - 26 * s, cy - 16 * s), (cx - 8 * s, cy - 44 * s),
             (cx + 12 * s, cy - 16 * s), (cx, cy - 26 * s)],
            (255, 255, 255, 255))
    st.poly([(cx + 6 * s, cy + 44 * s), (cx + 44 * s, cy - 18 * s),
             (cx + 72 * s, cy + 44 * s)], (84, 128, 170, 255))
    _icon_cake(st, cx - 6 * s, cy - 62 * s, 0.52 * s)


def _icon_sea(st, cx, cy, s=1.0):
    st.el(cx + 26 * s, cy - 58 * s, cx + 66 * s, cy - 18 * s,
          (255, 226, 110, 255), OUTLINE, 3)
    for r in range(3):
        yy = cy - 6 * s + r * 24 * s
        pts = [(cx - 64 * s + i * 16 * s,
                yy + math.sin(i * 1.5 + r) * 7 * s) for i in range(9)]
        st.line(pts, (32, 140, 200, 255), max(3, int(8 * s)))
    st.poly([(cx - 30 * s, cy - 24 * s), (cx - 30 * s, cy - 58 * s),
             (cx + 2 * s, cy - 24 * s)], (255, 255, 255, 255))
    st.poly([(cx - 42 * s, cy - 22 * s), (cx + 14 * s, cy - 22 * s),
             (cx + 2 * s, cy - 6 * s), (cx - 30 * s, cy - 6 * s)],
            (232, 64, 64, 255))


def _icon_garage(st, cx, cy, s=1.0):
    st.rr(cx - 56 * s, cy - 22 * s, cx + 56 * s, cy + 44 * s, 8 * s,
          (196, 206, 220, 255), OUTLINE, 3)
    st.poly([(cx - 66 * s, cy - 20 * s), (cx, cy - 62 * s),
             (cx + 66 * s, cy - 20 * s)], (150, 104, 66, 255))
    for i in range(3):
        y = cy - 6 * s + i * 16 * s
        st.line([(cx - 44 * s, y), (cx + 44 * s, y)],
                (150, 162, 182, 255), 4)
    st.rr(cx - 30 * s, cy - 52 * s, cx + 30 * s, cy - 30 * s, 6 * s,
          (16, 20, 44, 255), GOLD, 2)
    st.text(cx, cy - 41 * s, "GARA", int(19 * s), (255, 240, 205, 255))


def dream_bubble(st, cx, cy, t, kind="bus", scale=1.0, tail=None,
                 alpha=245):
    bob = math.sin(t * 2.2) * 7
    cy = cy + bob
    w, h = 190 * scale, 150 * scale
    if tail:
        for i, k in enumerate((0.25, 0.55, 0.85)):
            x = lerp(tail[0], cx, k)
            y = lerp(tail[1], cy + h * 0.42, k)
            r = (10 + 12 * k) * scale
            st.el(x - r, y - r, x + r, y + r, (255, 255, 255, alpha), OUTLINE, 3)
    for (dx, dy, r) in [(-0.34, 0.10, 0.30), (0.0, -0.16, 0.38),
                        (0.34, 0.10, 0.30), (-0.18, 0.26, 0.30),
                        (0.18, 0.26, 0.30), (0.0, 0.08, 0.42)]:
        st.el(cx + dx * w - r * w * 0.62, cy + dy * h - r * h * 0.72,
              cx + dx * w + r * w * 0.62, cy + dy * h + r * h * 0.72,
              (255, 255, 255, alpha))
    st.arc(cx - w * 0.52, cy - h * 0.55, cx + w * 0.52, cy + h * 0.55,
           150, 390, (170, 205, 240, 255), 5)
    fn = {"bus": _icon_bus, "cake": _icon_cake,
          "mountain": _icon_mountain_cake, "sea": _icon_sea,
          "garage": _icon_garage}[kind]
    fn(st, cx, cy + 6 * scale, scale)


def tent(st, cx, gy, w=430, h=330, t=0.0, stretch=0.0, shake=0.0,
         flap=0.5, col=(255, 150, 60, 255), col_d=(232, 116, 36, 255),
         door_dark=True):
    """Leu tam giac. stretch -1..1 keo lech, shake rung, flap mo cua."""
    sh = math.sin(t * 22) * 5 * shake
    apex_x = cx + stretch * 46 + sh
    apex_y = gy - h
    lx, rx = cx - w / 2 - abs(stretch) * 26, cx + w / 2 + abs(stretch) * 26
    # day neo + coc
    for (px, sgn) in [(lx - 46, -1), (rx + 46, 1)]:
        st.line([(cx + sgn * w * 0.30, gy - h * 0.34), (px, gy - 6)],
                (240, 230, 200, 255), 4)
        st.line([(px, gy - 26), (px + sgn * 8, gy + 4)], (120, 90, 60, 255), 7)
    st.shadow(cx, gy + 8, w * 1.05)
    st.poly([(lx, gy), (apex_x, apex_y), (rx, gy)], col)
    st.poly([(lx, gy), (apex_x, apex_y), (cx - w * 0.06, gy)], col_d)
    # soc vai + vien
    st.line([(lx + w * 0.10, gy - 4), (apex_x - 8, apex_y + 26)],
            (255, 214, 120, 255), 7)
    st.line([(rx - w * 0.10, gy - 4), (apex_x + 8, apex_y + 26)],
            (255, 214, 120, 255), 7)
    # cua leu
    dw = w * 0.30
    if door_dark:
        st.poly([(cx - dw / 2, gy), (apex_x, gy - h * 0.72),
                 (cx + dw / 2, gy)], (46, 36, 52, 255))
    flap_x = cx + dw / 2 + flap * dw * 0.55
    st.poly([(apex_x, gy - h * 0.72), (cx + dw / 2, gy), (flap_x, gy - 8)],
            (255, 190, 90, 255))
    st.line([(apex_x, gy - h * 0.72), (cx, gy)], (120, 70, 30, 255), 4)
    # cot dinh + co nho
    st.line([(apex_x, apex_y), (apex_x, apex_y - 34)], OUTLINE, 6)
    wave = math.sin(t * 6) * 5
    st.poly([(apex_x, apex_y - 34), (apex_x + 44, apex_y - 24 + wave),
             (apex_x, apex_y - 12)], TEAL_L)
    st.star(apex_x + 16, apex_y - 23 + wave * 0.5, 8, GOLD)
    return apex_x, apex_y


def _sleep_head(st, cx, cy, who, t, awake=False):
    r = 44
    if who == "na":
        st.poly([(cx - r, cy - 10), (cx - r - 16, cy + 52),
                 (cx - r + 16, cy + 58), (cx - r + 8, cy)], (28, 30, 40, 255))
    st.el(cx - r, cy - r, cx + r, cy + r, SKIN, OUTLINE, 3)
    if who == "tu":
        # mu xanh ngoc + xe vang tren dinh (khong che mat)
        st.poly([(cx - r, cy - 12), (cx - r + 6, cy - r - 6),
                 (cx + r - 6, cy - r - 6), (cx + r, cy - 12)],
                TEAL_L)
        st.rr(cx - r - 8, cy - 20, cx + r + 8, cy - 6, 7, TEAL, OUTLINE, 3)
        st.scooter(cx, cy - r - 4, length=66, wheel=t * 2.2, shadow=False)
    elif who == "na":
        st.poly([(cx - r, cy - 6), (cx - r, cy - r), (cx + r, cy - r),
                 (cx + r, cy - 6), (cx + 16, cy - 26), (cx, cy - 16),
                 (cx - 16, cy - 26)], (28, 30, 40, 255))
        st.poly([(cx + 22, cy - r + 2), (cx + 44, cy - r - 14),
                 (cx + 44, cy - r + 14)], PINK)
        st.poly([(cx + 22, cy - r + 2), (cx + 2, cy - r - 12),
                 (cx + 4, cy - r + 14)], (255, 140, 185, 255))
        st.el(cx + 16, cy - r - 4, cx + 28, cy - r + 8, RED, OUTLINE, 2)
        # kinh cua Na
        for sgn in (-1, 1):
            st.el(cx + sgn * 19 - 15, cy - 14, cx + sgn * 19 + 15, cy + 16,
                  None, OUTLINE, 3)
    else:  # bap: chom toc nho, ma phinh
        for (dx, hh) in [(-22, 26), (0, 36), (22, 26)]:
            st.poly([(cx + dx - 11, cy - r + 8), (cx + dx, cy - r - hh),
                     (cx + dx + 11, cy - r + 8)], (28, 30, 40, 255))
        st.rr(cx - r, cy - r - 2, cx + r, cy - r + 18, 8, (28, 30, 40, 255))
    # mat nham / mo + mieng
    for sgn in (-1, 1):
        ex = cx + sgn * 19
        if awake:
            st.el(ex - 9, cy - 8, ex + 9, cy + 12, (255, 255, 255, 255),
                  OUTLINE, 2)
            st.el(ex - 4, cy - 2, ex + 4, cy + 7, OUTLINE)
        else:
            st.arc(ex - 11, cy - 10, ex + 11, cy + 12, 200, 340, OUTLINE, 4)
    st.el(cx - 26, cy + 14, cx - 8, cy + 26, (255, 150, 140, 150))
    st.el(cx + 8, cy + 14, cx + 26, cy + 26, (255, 150, 140, 150))
    if awake:
        st.el(cx - 10, cy + 16, cx + 10, cy + 34, (140, 52, 48, 255),
              OUTLINE, 2)
    else:
        st.arc(cx - 13, cy + 12, cx + 13, cy + 32, 15, 165, OUTLINE, 4)


BAG_COL = {"tu": (15, 181, 168, 255), "na": PURPLE, "bap": ORANGE}
BAG_COL_D = {"tu": (8, 148, 138, 255), "na": (122, 84, 196, 255),
             "bap": (232, 108, 22, 255)}


def sleeping_bag(st, cx, gy, who="tu", w=330, t=0.0, flip=False,
                 awake=False, wiggle=0.0, head=True, zzz_on=True):
    """Tui ngu nam ngang, dau lo o mot dau. Tra ve diem moc (vong treo)."""
    bob = math.sin(t * 3.2 + (1 if who == "na" else 2)) * 3
    wig = math.sin(t * 9) * 6 * wiggle
    cx = cx + wig
    gy = gy + bob * 0.4
    h = w * 0.34
    sgn = -1 if flip else 1
    head_x = cx - sgn * w * 0.40
    foot_x = cx + sgn * w * 0.46
    st.shadow(cx, gy + 10, w * 1.02)
    # goi
    st.rr(head_x - 52, gy - h - 6, head_x + 52, gy - h + 34, 18,
          CREAM, OUTLINE, 3)
    # than tui
    st.rr(cx - w / 2, gy - h, cx + w / 2, gy, h * 0.48, BAG_COL[who],
          OUTLINE, 4)
    st.rr(cx - w / 2, gy - h, cx - w * 0.05, gy, h * 0.48, BAG_COL_D[who])
    # soc + khoa keo
    for i in range(4):
        x = cx - w * 0.34 + i * w * 0.22
        st.line([(x, gy - h + 10), (x + 14, gy - 10)],
                (255, 255, 255, 170), 6)
    st.line([(cx - w * 0.44, gy - h * 0.52), (cx + w * 0.44, gy - h * 0.52)],
            (40, 44, 58, 255), 5)
    zx = cx + math.sin(t * 2.4) * w * 0.10
    st.rr(zx - 10, gy - h * 0.52 - 9, zx + 10, gy - h * 0.52 + 15, 5,
          GOLD, OUTLINE, 2)
    # mieng tui quanh co
    st.el(head_x - 40, gy - h - 16, head_x + 40, gy - h + 30,
          BAG_COL_D[who], OUTLINE, 3)
    if head:
        _sleep_head(st, head_x, gy - h - 34, who, t, awake=awake)
        if zzz_on and not awake:
            zzz(st, head_x + 40, gy - h - 86, t, n=3)
    # vong moc o duoi tui
    st.el(foot_x - 16, gy - h * 0.72, foot_x + 16, gy - h * 0.72 + 32,
          None, GOLD, 6)
    return (foot_x, gy - h * 0.72 + 16)


def key_prop(st, cx, cy, s=1.0, t=0.0, glow=0.0, tilt=0.0):
    """Chia khoa xe: vong + remote xanh ngoc + than chia vang. Tra diem vong."""
    if glow > 0:
        r = (58 + 14 * math.sin(t * 6)) * s
        st.el(cx - r, cy - r, cx + r, cy + r, (255, 224, 130, int(70 * glow)))
        st.sparkles(cx, cy, t, n=6, rad=64 * s)
    # vong chia
    st.el(cx - 30 * s, cy - 62 * s, cx + 30 * s, cy - 2 * s, None,
          (205, 216, 228, 255), max(3, int(8 * s)))
    # remote
    st.rr(cx - 30 * s, cy - 8 * s, cx + 30 * s, cy + 62 * s, 16 * s,
          TEAL, OUTLINE, 3)
    st.el(cx - 13 * s, cy + 8 * s, cx + 13 * s, cy + 34 * s, GOLD, OUTLINE, 2)
    st.el(cx - 8 * s, cy + 40 * s, cx + 8 * s, cy + 54 * s, RED, OUTLINE, 2)
    # than chia cheo xuong phai
    x0, y0 = cx + 22 * s, cy + 48 * s
    x1, y1 = cx + 78 * s, cy + 104 * s
    st.line([(x0, y0), (x1, y1)], GOLD, max(4, int(13 * s)))
    st.line([(x1 - 16 * s, y1 - 8 * s), (x1 - 2 * s, y1 + 14 * s)],
            GOLD, max(3, int(9 * s)))
    st.line([(x1 - 34 * s, y1 - 22 * s), (x1 - 20 * s, y1 + 0 * s)],
            GOLD, max(3, int(9 * s)))
    return (cx, cy - 32 * s)


def hook_link(st, p0, p1, t=0.0, sag=36):
    """Moc noi tui ngu voi vong chia: day cong + moc vang."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + sag
    pts = []
    for i in range(17):
        k = i / 16
        x = (1 - k) ** 2 * p0[0] + 2 * (1 - k) * k * mx + k ** 2 * p1[0]
        y = (1 - k) ** 2 * p0[1] + 2 * (1 - k) * k * my + k ** 2 * p1[1]
        pts.append((x, y))
    st.line(pts, (255, 214, 64, 255), 7)
    st.line(pts, (255, 244, 190, 255), 3)
    for p in (p0, p1):
        st.el(p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13, None, GOLD, 6)


def toy_car(st, cx, gy, w=130, col=(232, 64, 64, 255), t=0.0):
    h = w * 0.42
    bob = abs(math.sin(t * 5 + cx)) * 2
    gy = gy - bob
    st.shadow(cx, gy + 6, w)
    st.rr(cx - w / 2, gy - h * 0.62, cx + w / 2, gy - h * 0.10, 16,
          col, OUTLINE, 3)
    st.rr(cx - w * 0.28, gy - h, cx + w * 0.24, gy - h * 0.52, 14,
          col, OUTLINE, 3)
    st.rr(cx - w * 0.20, gy - h * 0.92, cx - w * 0.02, gy - h * 0.58, 7,
          (205, 240, 250, 255), OUTLINE, 2)
    st.rr(cx + w * 0.04, gy - h * 0.92, cx + w * 0.18, gy - h * 0.58, 7,
          (205, 240, 250, 255), OUTLINE, 2)
    for sgn in (-1, 1):
        wx = cx + sgn * w * 0.32
        st.el(wx - 16, gy - 30, wx + 16, gy + 2, OUTLINE)
        st.el(wx - 7, gy - 21, wx + 7, gy - 7, (240, 244, 248, 255))


def toy_house(st, cx, gy, w=150, col=(255, 182, 213, 255)):
    h = w * 0.95
    st.shadow(cx, gy + 6, w)
    st.rr(cx - w / 2, gy - h * 0.68, cx + w / 2, gy, 10, col, OUTLINE, 3)
    st.poly([(cx - w * 0.58, gy - h * 0.64), (cx, gy - h),
             (cx + w * 0.58, gy - h * 0.64)], (150, 104, 66, 255))
    st.rr(cx - 22, gy - 62, cx + 22, gy, 8, (110, 74, 48, 255), OUTLINE, 3)
    st.el(cx + 10, gy - 36, cx + 20, gy - 26, GOLD)
    for sgn in (-1, 1):
        st.rr(cx + sgn * w * 0.30 - 17, gy - h * 0.58,
              cx + sgn * w * 0.30 + 17, gy - h * 0.58 + 34, 6,
              (255, 240, 180, 255), OUTLINE, 2)


def bus_sign(st, cx, cy, t=0.0):
    st.line([(cx, cy + 60), (cx, cy + 250)], (90, 100, 120, 255), 11)
    st.rr(cx - 92, cy - 62, cx + 92, cy + 62, 18, (32, 120, 200, 255),
          (255, 255, 255, 255), 5)
    _icon_bus(st, cx, cy - 14, 0.78)
    st.text(cx, cy + 40, "BẾN XE", 30, (255, 255, 255, 255))


def queue_person(st, cx, gy, h=300, col=(100, 140, 200, 255), t=0.0,
                 phase=0.0):
    bob = abs(math.sin(t * 3.4 + phase)) * 5
    gy = gy - bob
    st.shadow(cx, gy + 6, h * 0.42)
    # chan + than don gian (nguoi xep hang o sau)
    for sgn in (-1, 1):
        st.line([(cx + sgn * h * 0.07, gy - h * 0.36),
                 (cx + sgn * h * 0.09, gy - 8)], (70, 76, 96, 255), 17)
        st.rr(cx + sgn * h * 0.09 - 18, gy - 14, cx + sgn * h * 0.09 + 22,
              gy, 6, (240, 240, 240, 255), OUTLINE, 2)
    st.rr(cx - h * 0.17, gy - h * 0.72, cx + h * 0.17, gy - h * 0.32, 20,
          col, OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx + sgn * h * 0.16, gy - h * 0.66),
                 (cx + sgn * h * 0.24, gy - h * 0.40)], col, 16)
        st.el(cx + sgn * h * 0.24 - 11, gy - h * 0.42,
              cx + sgn * h * 0.24 + 11, gy - h * 0.42 + 22, SKIN, OUTLINE, 2)
    r = h * 0.155
    hy = gy - h * 0.72 - r + 8
    st.el(cx - r, hy - r, cx + r, hy + r, SKIN, OUTLINE, 3)
    st.poly([(cx - r, hy - 6), (cx - r, hy - r), (cx + r, hy - r),
             (cx + r, hy - 6), (cx + r * 0.4, hy - r * 0.55),
             (cx - r * 0.4, hy - r * 0.55)], (52, 46, 44, 255))
    for sgn in (-1, 1):
        st.el(cx + sgn * r * 0.42 - 5, hy - 2, cx + sgn * r * 0.42 + 5,
              hy + 10, OUTLINE)
    st.arc(cx - 13, hy + r * 0.28, cx + 13, hy + r * 0.72, 15, 165,
           OUTLINE, 4)


def campfire(st, cx, gy, t=0.0, s=1.0):
    st.shadow(cx, gy + 8, 150 * s)
    for i in range(7):
        a = i / 7 * math.pi
        x = cx + math.cos(a) * 62 * s
        y = gy - math.sin(a) * 14 * s
        st.el(x - 15 * s, y - 12 * s, x + 15 * s, y + 10 * s,
              (140, 146, 160, 255), OUTLINE, 2)
    st.line([(cx - 46 * s, gy - 6), (cx + 40 * s, gy - 26 * s)],
            (110, 74, 48, 255), 13)
    st.line([(cx + 46 * s, gy - 6), (cx - 40 * s, gy - 26 * s)],
            (130, 88, 54, 255), 13)
    for i, (dx, hh, col) in enumerate([(0, 96, (255, 138, 42, 235)),
                                       (-24, 68, (255, 180, 60, 235)),
                                       (24, 74, (255, 120, 40, 235)),
                                       (0, 54, (255, 226, 110, 245))]):
        sway = math.sin(t * 7 + i * 1.8) * 9 * s
        st.poly([(cx + (dx - 24) * s, gy - 22 * s),
                 (cx + dx * s + sway, gy - (22 + hh) * s),
                 (cx + (dx + 24) * s, gy - 22 * s)], col, outline=None)
    for i in range(6):
        ph = ((t * 0.7 + i / 6) % 1.0)
        x = cx + math.sin(ph * 7 + i * 2.4) * 30 * s
        y = gy - 70 * s - ph * 110 * s
        st.el(x - 4, y - 4, x + 4, y + 4,
              (255, 200, 90, int(230 * (1 - ph))))


def key_box(st, cx, gy, t=0.0, open_k=0.0):
    st.shadow(cx, gy + 8, 190)
    st.rr(cx - 86, gy - 96, cx + 86, gy, 16, (150, 104, 66, 255), OUTLINE, 4)
    st.rr(cx - 86, gy - 96, cx + 86, gy - 62, 14, (176, 128, 80, 255),
          OUTLINE, 3)
    # nap mo xoay len theo open_k
    lid_y = gy - 96 - open_k * 74
    lid_x = cx - open_k * 30
    st.rr(lid_x - 90, lid_y - 34, lid_x + 90, lid_y + 6, 14,
          (196, 146, 92, 255), OUTLINE, 4)
    st.el(cx - 17, gy - 74, cx + 17, gy - 40, GOLD, OUTLINE, 3)
    st.el(cx - 6, gy - 64, cx + 6, gy - 52, OUTLINE)
    st.text(cx, gy - 24, "HỘP CHÌA", 24, (255, 244, 214, 255))


def pull_arrow(st, cx, cy, sgn=1, t=0.0, col=(255, 224, 130, 255)):
    bob = math.sin(t * 5) * 8 * sgn
    x0 = cx + bob
    st.line([(x0, cy), (x0 + sgn * 74, cy)], col, 13)
    st.poly([(x0 + sgn * 74, cy - 26), (x0 + sgn * 118, cy),
             (x0 + sgn * 74, cy + 26)], col)


def cake_table(st, cx, gy, t=0.0):
    st.shadow(cx, gy + 8, 260)
    st.rr(cx - 120, gy - 78, cx + 120, gy - 48, 10, CREAM, OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx + sgn * 96, gy - 48), (cx + sgn * 104, gy)],
                (110, 74, 48, 255), 11)
    _icon_cake(st, cx, gy - 118, 1.05)
    st.sparkles(cx, gy - 140, t, n=6, rad=92)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.04), (366, 662, 1.07))
CAM[8] = ((348, 690, 1.01), (374, 686, 1.02))
CAM[9] = ((360, 690, 1.01), (360, 678, 1.06))
CAM[13] = ((374, 690, 1.01), (348, 686, 1.03))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1048
    leg = math.sin(t * 7.5) * 0.9

    if sn == 1:
        kind = "forest_dawn"
    elif sn <= 5:
        kind = "forest_day"
    elif sn == 6:
        kind = "forest_dusk"
    elif sn <= 12:
        kind = "camp_night"
    elif sn == 13:
        kind = "camp_night"
    elif sn == 14:
        kind = "garage_night"
    else:
        kind = "garage_day"
    st = Stage(_bg(kind))
    if kind == "camp_night":
        fireflies(st, t, n=12, seed=sn)
        twinkles(st, t, n=7, seed=sn, y0=250, y1=620)
    elif kind.startswith("forest"):
        twinkles(st, t, n=6, seed=sn, y0=280, y1=640)

    if sn == 1:
        # Tu chui ra tui ngu, thay minh xep hang o ben xe, leu phia sau
        tent(st, 205, gy - 118, w=330, h=262, t=t, flap=0.8)
        bus_sign(st, 598, 640, t)
        queue_person(st, 462, gy - 66, h=272,
                     col=(100, 140, 200, 255), t=t, phase=0.4)
        queue_person(st, 556, gy - 30, h=300,
                     col=(90, 184, 130, 255), t=t, phase=1.6)
        dream_bubble(st, 512, 570, t, kind="bus", scale=0.76,
                     tail=(268, 800))
        hook = sleeping_bag(st, 250, gy + 6, who="tu", w=360, t=t,
                            head=False, wiggle=0.5)
        pop = seg(lt, 0.15, 0.9, "back")
        st.tu(250, gy - 26 - pop * 16 - abs(math.sin(t * 6)) * 7, 392,
              expr="ngac", pose=talk(t, "cheer", "wide"),
              blink=blink_at(t), look=0.9)
        # ve lai mep tui truoc chan Tu cho ro dang chui ra
        st.rr(96, gy - 66, 404, gy + 8, 34, BAG_COL["tu"], OUTLINE, 4)
        st.line([(120, gy - 38), (380, gy - 38)], (255, 255, 255, 170), 6)
        kp = key_prop(st, 428, gy - 128, s=0.72, t=t, glow=1.0)
        hook_link(st, hook, kp, t, sag=22)
        st.bubble(300, 560, "Ơ? BẾN XE KÌA!", 32, tail=(262, 700))
        st.badge(360, 462, "XẾP HÀNG Ở BẾN XE?!", 37, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na chi moc tui ngu gan vao chia khoa, vet sang mo con vuong
        tent(st, 360, gy - 150, w=470, h=330, t=t, flap=0.35)
        hook = sleeping_bag(st, 238, gy + 4, who="tu", w=330, t=t,
                            head=False, wiggle=0.3)
        kp = key_prop(st, 452, 828, s=1.05, t=t, glow=1.0)
        hook_link(st, hook, kp, t, sag=30)
        dream_trail(st, [(190, 900), (300, 760), (452, 800)], t)
        st.person("na", 168, gy, 384, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(574, gy - 44, 330, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.9)
        st.badge(360, 462, "MÓC VÀO CHÌA XE LÀ ĐI THEO MƠ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Tu om tui ngu, nguoi xep hang nhin ngo ngac, xe may canh leu
        tent(st, 168, gy - 96, w=300, h=240, t=t, flap=0.5)
        queue_person(st, 560, gy - 92, h=288,
                     col=(244, 160, 90, 255), t=t, phase=0.9)
        queue_person(st, 648, gy - 40, h=312,
                     col=(150, 140, 235, 255), t=t, phase=2.1)
        dream_bubble(st, 536, 562, t, kind="bus", scale=0.84,
                     tail=(380, 760), alpha=215)
        st.scooter(520, gy + 2, length=250, wheel=t * 0.6)
        sleeping_bag(st, 318, gy + 8, who="tu", w=320, t=t, head=False)
        st.tu(300, gy - 30 - abs(math.sin(t * 5.4)) * 6, 404, expr="lo",
              pose=talk(t, "hug", "plead"), blink=blink_at(t), look=0.7)
        kp = key_prop(st, 448, gy - 150, s=0.66, t=t, glow=0.7)
        hook_link(st, (452, gy - 64), kp, t, sag=16)
        st.badge(360, 462, "MƠ ĐÓN BẠN, TÚI NGỦ CHỞ TỚI LUÔN!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Bap kiem tra moc tui cua minh: chua moc nen nam yen, mo an tiec
        tent(st, 560, gy - 110, w=330, h=262, t=t, flap=0.4)
        dream_bubble(st, 168, 574, t, kind="cake", scale=0.82,
                     tail=(230, 770))
        hook = sleeping_bag(st, 252, gy + 6, who="bap", w=350, t=t,
                            head=False, wiggle=0.15)
        # chia xe o xa, dau X do = chua moc
        kp = key_prop(st, 520, gy - 176, s=0.78, t=t, glow=0.0)
        mx, my = (hook[0] + kp[0]) / 2, (hook[1] + kp[1]) / 2 - 18
        st.line([(hook[0] + 18, hook[1] - 8), (mx - 30, my + 8)],
                 (255, 214, 64, 200), 6)
        st.el(mx - 34, my - 34, mx + 34, my + 34, (255, 255, 255, 235),
              RED, 5)
        st.line([(mx - 18, my - 18), (mx + 18, my + 18)], RED, 9)
        st.line([(mx + 18, my - 18), (mx - 18, my + 18)], RED, 9)
        st.person("bap", 252, gy - 118, 330, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.5),
                  look=0.8)
        st.tu(572, gy - 20, 372, expr="cuoi",
              pose=talk(t, "wide", "point_l"), blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "CHƯA MÓC THÌ NẰM YÊN!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Na thao moc khoi chia, cat chia vao hop rieng
        tent(st, 360, gy - 150, w=460, h=296, t=t, flap=0.3)
        hook = sleeping_bag(st, 228, gy + 6, who="tu", w=330, t=t,
                            head=False, wiggle=0.2)
        k = seg(lt, 1.2, 6.5)
        kx = lerp(420, 548, k)
        ky = lerp(820, gy - 150, k) - math.sin(k * math.pi) * 70
        key_box(st, 556, gy + 4, t, open_k=seg(lt, 0.6, 1.6)
                * (1 - seg(lt, 7.2, 8.6)))
        kp = key_prop(st, kx, ky, s=0.92, t=t, glow=1.0 - k)
        if k < 0.92:
            hook_link(st, hook, kp, t, sag=26 + k * 30)
        else:
            st.sparkles(556, gy - 130, t, n=7, rad=70)
        st.person("na", 392, gy - 30, 388, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.8)
        st.tu(150, gy - 96, 320, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9)
        st.badge(360, 462, "THÁO MÓC, CẤT CHÌA RIÊNG!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Dung leu rung thong chieu, Tu dan dung mo di xa, Bap gat dau
        tent(st, 360, gy - 132, w=500, h=356, t=t, flap=0.65)
        campfire(st, 138, gy + 2, t, s=0.92)
        sleeping_bag(st, 572, gy + 8, who="bap", w=270, t=t, head=False)
        sleeping_bag(st, 168, gy + 10, who="tu", w=250, t=t, head=False,
                     flip=True)
        st.tu(330, gy - abs(math.sin(t * 6)) * 7, 410, expr="cuoi",
              pose=talk(t, "point_up", "wide"), blink=blink_at(t), look=0.6)
        nod = abs(math.sin(t * 4.6)) * 0.05
        st.person("bap", 566, gy - 26, 352, expr="tit",
                  pose=talk(t, "plead", "hug"), blink=blink_at(t, 0.5),
                  look=-0.8, squash=1.0 - nod)
        st.bubble(330, 566, "MƠ GẦN THÔI NHÉ!", 31, tail=(330, 690))
        st.badge(360, 462, "ĐÊM NAY ĐỪNG MƠ ĐI XA!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Dem xuong, leu rung, hai tui ngu keo hai phia
        shake = seg(lt, 1.0, 4.0)
        tent(st, 360, gy - 96, w=470, h=350, t=t, shake=shake, flap=0.9)
        campfire(st, 360, gy + 14, t, s=0.72)
        dream_bubble(st, 168, 566, t, kind="sea", scale=0.80,
                     tail=(196, 800))
        dream_bubble(st, 556, 566, t, kind="mountain", scale=0.80,
                     tail=(528, 800))
        pull = shake * (26 + math.sin(t * 3.4) * 12)
        sleeping_bag(st, 214 - pull, gy + 6, who="na", w=310, t=t,
                      flip=True, wiggle=shake)
        sleeping_bag(st, 510 + pull, gy + 6, who="bap", w=310, t=t,
                      wiggle=shake)
        st.tu(360, gy - 128, 322, expr="lo",
              pose=talk(t, "wide", "plead"), blink=blink_at(t))
        st.badge(360, 462, "HAI GIẤC MƠ KÉO HAI PHÍA!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Leu keo cang hai phia, Tu giu cot, tui truot ra cua leu
        tent(st, 360, gy - 88, w=540, h=338, t=t, shake=0.8,
             stretch=math.sin(t * 2.6) * 0.8, flap=1.0)
        pull = 30 + math.sin(t * 3.8) * 14
        sleeping_bag(st, 212 - pull, gy + 8, who="na", w=286, t=t,
                      flip=True, wiggle=0.9)
        sleeping_bag(st, 512 + pull, gy + 8, who="bap", w=286, t=t,
                      wiggle=0.9)
        pull_arrow(st, 150, 806, sgn=-1, t=t, col=(120, 220, 255, 255))
        pull_arrow(st, 574, 806, sgn=1, t=t, col=(255, 200, 110, 255))
        st.text(132, 756, "BIỂN", 27, (160, 230, 255, 255), stroke=2)
        st.text(592, 756, "NÚI", 27, (255, 220, 150, 255), stroke=2)
        # cot leu Tu giu
        st.line([(360, gy - 430), (360, gy - 60)], (150, 104, 66, 255), 11)
        st.tu(360, gy - 30, 386, expr="lo", pose="wide",
              blink=blink_at(t), leg=leg * 0.5)
        st.badge(360, 462, "LỀU BỊ KÉO CĂNG HAI PHÍA!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Tu het trong mo, Na Bap van ngu say, leu cang nhu day dan
        tent(st, 360, gy - 120, w=530, h=352, t=t, shake=1.0,
             stretch=math.sin(t * 5.2) * 0.55, flap=1.0)
        for sgn in (-1, 1):
            for i in range(3):
                y = 700 + i * 62 + math.sin(t * 26 + i) * 3
                st.line([(360 + sgn * 60, y), (360 + sgn * 252, y - 34)],
                        (255, 240, 200, 190), 4)
        sleeping_bag(st, 188, gy + 8, who="na", w=296, t=t, flip=True,
                      wiggle=0.7)
        sleeping_bag(st, 536, gy + 8, who="bap", w=296, t=t, wiggle=0.7)
        st.tu(360, gy - 44 - abs(math.sin(t * 8)) * 10, 412, expr="ngac",
              pose=talk(t, "cheer", "wide"), blink=0, leg=leg * 0.6)
        st.bubble(360, 570, "MƠ CÙNG MỘT NƠI ĐI!", 33, tail=(360, 700))
        st.badge(360, 462, "LỀU SẮP RÁCH RỒI!", 40, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bap noi mo leo nui, tui keo manh, coc leu bat khoi dat
        tent(st, 300, gy - 110, w=460, h=336, t=t, shake=0.7,
             stretch=0.85, flap=0.9)
        dream_bubble(st, 552, 570, t, kind="mountain", scale=0.88,
                     tail=(540, 790))
        pull = seg(lt, 0.8, 5.0) * 52 + math.sin(t * 4.2) * 12
        sleeping_bag(st, 520 + pull * 0.55, gy + 6, who="bap", w=322, t=t,
                      wiggle=1.0)
        # coc bat bay + dat vung
        peg_k = seg(lt, 2.2, 3.4)
        px = lerp(596, 632, peg_k)
        py = gy - 30 - math.sin(peg_k * math.pi) * 210 - peg_k * 90
        st.line([(px, py), (px + 26, py + 40)], (120, 90, 60, 255), 9)
        st.sparkles(px, py, t, n=5, rad=42)
        for i in range(6):
            x = 584 + (i * 23) % 90
            y = gy - 8 - ((i * 37 + int(t * 40)) % 54)
            st.el(x - 7, y - 7, x + 7, y + 7, (150, 116, 76, 230))
        # day neo dut bay phat phoi
        st.line([(512, gy - 150),
                 (580 + math.sin(t * 9) * 16, gy - 96 + math.cos(t * 7) * 12)],
                (240, 230, 200, 255), 5)
        st.tu(196, gy - 20, 388, expr="lo",
              pose=talk(t, "push", "point"), blink=blink_at(t), look=0.9,
              leg=leg * 0.7)
        st.badge(360, 462, "CỌC LỀU BẬT KHỎI ĐẤT!", 39, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na bam chia xe, tieng no may vang, bong bong mo doi huong ve gara
        tent(st, 360, gy - 140, w=470, h=332, t=t, shake=0.35, flap=0.8)
        st.scooter(584, gy + 2, length=216, wheel=t * 3.0)
        st.rings(584, gy - 170, t, col=(255, 224, 130, 255), n=3, r0=30)
        dream_bubble(st, 360, 578, t, kind="garage", scale=0.86,
                     tail=(360, 770))
        dream_trail(st, [(196, 880), (300, 760), (452, 800), (556, 880)], t)
        sleeping_bag(st, 210, gy + 8, who="na", w=280, t=t, flip=True,
                      head=False, wiggle=0.4)
        sleeping_bag(st, 470, gy + 10, who="bap", w=280, t=t, head=False,
                      wiggle=0.4)
        kp = key_prop(st, 300, 812, s=0.98, t=t, glow=1.0)
        st.person("na", 168, gy - 34, 392, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(404, gy - 96, 322, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.7)
        st.text(584, gy - 300, "BRỪM… BRỪM…", 26, (255, 240, 190, 255),
                stroke=2)
        st.badge(360, 462, "MỞ TIẾNG NỔ MÁY QUEN THUỘC!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Ca nhom cung mo ve gara, tui ngu quay dau truot cung huong
        tent(st, 196, gy - 118, w=340, h=272, t=t, flap=0.7)
        dream_bubble(st, 512, 574, t, kind="garage", scale=0.90,
                     tail=(470, 780))
        slide = (lt * 34) % 90
        for i, who in enumerate(("na", "bap", "tu")):
            x = 236 + i * 128 + slide * 0.5
            sleeping_bag(st, x, gy + 10 - i * 44, who=who, w=262, t=t,
                         wiggle=0.6, head=(who != "tu"),
                         zzz_on=(who != "tu"))
        dream_trail(st, [(180, 950), (360, 860), (560, 920)], t)
        pull_arrow(st, 470, 806, sgn=1, t=t)
        st.tu(206, gy - 150 - abs(math.sin(t * 6.4)) * 8, 356, expr="cuoi",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.9)
        st.bubble(300, 566, "MƠ VỀ GARA THÔI!", 32, tail=(240, 700))
        st.badge(360, 462, "TÚI NGỦ QUAY ĐẦU CÙNG HƯỚNG!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Tui ngu truot qua rung thong huong ve tieng no may am ap
        # thong truot nguoc tao chuyen dong, cong gara sang phia phai
        for i in range(5):
            x = 720 - ((i * 190 + lt * 150) % 950)
            hh = 330 + (i % 3) * 70
            st.poly([(x - hh * 0.21, gy - 60), (x, gy - 60 - hh),
                     (x + hh * 0.21, gy - 60)],
                    (24, 80, 60, 235))
            st.line([(x, gy - 60), (x, gy - 6)], (90, 62, 40, 255), 13)
        # anh sang gara phai
        st.el(552, 596, 764, 1052, (255, 214, 120, 72))
        st.rr(600, 656, 714, 1016, 16, (255, 226, 160, 210), GOLD, 5)
        for i in range(5):
            st.line([(606, 716 + i * 62), (706, 716 + i * 62)],
                    (220, 180, 110, 220), 6)
        st.text(656, 682, "GARA", 30, (120, 80, 30, 255))
        st.rings(640, 880, t, col=(255, 224, 130, 255), n=3, r0=26)
        dream_trail(st, [(120, 960), (320, 880), (560, 930)], t)
        slide = math.sin(t * 3.6) * 16
        sleeping_bag(st, 232 - slide * 0.6, gy - 92, who="bap", w=292, t=t,
                      wiggle=0.8)
        sleeping_bag(st, 344 + slide, gy + 6, who="tu", w=340, t=t,
                     wiggle=0.8)
        # mui banh nuong: khoi huong + banh nho bay
        for i in range(3):
            ph = ((t * 0.5 + i / 3) % 1.0)
            x = 560 - ph * 190 + math.sin(ph * 6 + i) * 18
            y = 760 - ph * 90
            st.el(x - 22, y - 15, x + 22, y + 15,
                  (255, 240, 220, int(150 * (1 - ph))))
        _icon_cake(st, 512, 700 + math.sin(t * 3) * 8, 0.55)
        st.badge(360, 462, "GARA MƠ MÙI BÁNH NƯỚNG!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Leu ha xuong nhe trong gara, ca nhom ngu yen, sao lap lanh
        drop = seg(lt, 0.4, 3.2)
        ty = lerp(gy - 230, gy - 104, drop)
        tent(st, 360, ty, w=470, h=336, t=t, flap=0.55)
        if drop < 1:
            for sgn in (-1, 1):
                st.line([(360 + sgn * 190, ty - 60),
                         (360 + sgn * 260, ty + 60)],
                        (255, 240, 200, 180), 4)
        twinkles(st, t, n=10, seed=14, y0=250, y1=560)
        sleeping_bag(st, 238, gy + 8, who="na", w=300, t=t, flip=True,
                     head=False)
        sleeping_bag(st, 496, gy + 8, who="tu", w=300, t=t, head=False)
        zzz(st, 300, gy - 150, t, n=3)
        zzz(st, 470, gy - 150, t, n=3)
        st.person("na", 150, gy - 24, 340, expr="tit", pose="plead",
                  blink=1, look=0.6)
        st.tu(580, gy - 24, 340, expr="tit", pose="plead", blink=1,
              look=-0.6)
        st.badge(360, 462, "MƠ CÙNG MỘT NƠI THÀNH CÔNG!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Sang: Tu chui ra, xe/nha do choi cao bang dau goi quanh minh
        tent(st, 170, gy - 84, w=300, h=240, t=t, flap=0.8)
        toy_house(st, 574, gy + 4, w=168)
        toy_car(st, 470, gy + 10, w=150, col=(64, 160, 230, 255), t=t)
        toy_car(st, 150, gy + 12, w=128, col=(232, 64, 64, 255), t=t + 2)
        st.scooter(596, gy - 118, length=150, wheel=t * 0.8)
        sleeping_bag(st, 330, gy + 8, who="tu", w=340, t=t, head=False,
                     wiggle=0.4)
        st.tu(330, gy - 24 - abs(math.sin(t * 5.6)) * 7, 408, expr="ngac",
              pose=talk(t, "wide", "scratch"), blink=blink_at(t), look=0.8)
        st.rr(178, gy - 62, 482, gy + 10, 32, BAG_COL["tu"], OUTLINE, 4)
        st.line([(202, gy - 34), (458, gy - 34)], (255, 255, 255, 170), 6)
        st.bubble(330, 562, "SAO NHỎ XÍU VẬY?", 32, tail=(330, 700))
        st.badge(360, 462, "ĐANG Ở ĐÂU THẾ NÀY?!", 39, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Em ut mo cua gara do choi, tron mat nhin doan cam trai
        door_k = seg(lt, 0.6, 3.4)
        # cua cuon mo dan: tam cua truot len
        st.rr(226, 330, 494, 896, 14, (52, 58, 84, 255), OUTLINE, 4)
        panel_h = 300 * (1 - door_k)
        if panel_h > 8:
            st.rr(210, 300, 510, 300 + panel_h, 14,
                  (170, 182, 202, 255), OUTLINE, 4)
            for i in range(5):
                y = 352 + i * 58
                if y < 292 + panel_h:
                    st.line([(226, y), (494, y)], (140, 152, 176, 255), 6)
        tent(st, 216, gy - 70, w=310, h=248, t=t, flap=0.8)
        toy_car(st, 150, gy + 10, w=136, col=(255, 198, 26, 255), t=t)
        sleeping_bag(st, 330, gy + 10, who="bap", w=280, t=t, head=False)
        st.tu(300, gy - 30, 368, expr="ngac",
              pose=talk(t, "wide", "point"), blink=blink_at(t), look=0.9)
        st.person("bap", 452, gy - 96, 304, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.5), look=0.9)
        # em ut lon hon han (doan dang o trong gara do choi)
        st.person("khach", 596, gy - 6, 470, expr="ngac",
                  pose=talk(t, "point_l", "hug"), blink=blink_at(t, 0.2),
                  look=-0.9)
        st.badge(360, 462, "GARA ĐỒ CHƠI CỦA EM ÚT!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Em ut om xe do choi, Tu gai dau, Na Bap cuoi nghieng nga
        tent(st, 360, gy - 150, w=440, h=316, t=t, flap=0.7)
        toy_car(st, 128, gy + 10, w=126, col=(64, 184, 110, 255), t=t)
        toy_house(st, 612, gy + 6, w=140, col=(170, 225, 250, 255))
        st.person("na", 164, gy - 22 - abs(math.sin(t * 7)) * 9, 340,
                  expr="tit", pose=talk(t, "cheer", "wide"),
                  blink=1, look=0.7)
        st.tu(322, gy - 16, 384, expr="cuoi", pose="scratch",
              blink=blink_at(t), look=0.7)
        st.person("bap", 478, gy - 60 - abs(math.sin(t * 7 + 1.4)) * 9, 322,
                  expr="tit", pose=talk(t, "wide", "cheer"), blink=1,
                  look=0.6)
        st.person("khach", 606, gy - 130, 360, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.2), look=-0.8)
        st.scooter(612, gy - 214, length=138, wheel=t * 1.6, shadow=False)
        st.bubble(404, 562, "CẮM TRẠI TRONG GARA?!", 30, tail=(560, 700))
        st.badge(360, 462, "ANH TÚ VÀO ĐÂY LÚC NÀO VẬY?", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Thu leu trong gara do choi, xe that ngoai san keu bip chao sang
        fold = seg(lt, 0.8, 6.0)
        tent(st, 262, gy - 66, w=lerp(430, 286, fold),
             h=lerp(322, 176, fold), t=t, flap=0.4)
        toy_car(st, 132, gy + 10, w=132, col=(232, 64, 64, 255), t=t)
        toy_house(st, 560, gy - 150, w=132)
        sleeping_bag(st, 520, gy + 10, who="na", w=260, t=t, head=False)
        kp = key_prop(st, 470, gy - 210, s=0.72, t=t, glow=0.8)
        hook_link(st, (622, gy - 70), kp, t, sag=18)
        st.person("na", 196, gy - 20, 378, expr="cuoi",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.8)
        st.tu(420, gy - 14 - abs(math.sin(t * 6)) * 7, 398, expr="cuoi",
              pose=talk(t, "cheer", "point_up"), blink=blink_at(t), look=0.7)
        # xe that ngoai cua, bip chao
        st.scooter(588, gy - 196, length=178, wheel=t * 2.4)
        st.rings(588, gy - 330, t, col=(255, 224, 130, 255), n=3, r0=24)
        st.text(588, gy - 404, "BÍP! BÍP!", 28, (255, 240, 190, 255),
                stroke=2)
        if lt > 5.2:
            st.badge(360, 462, "ĐĂNG KÝ XEM TẬP SAU NHÉ!", 38, RED,
                     pop=seg(lt, 5.2, 5.9, "back"))
        else:
            st.badge(360, 462, "GARA ĐỒ CHƠI CŨNG TÍNH!", 38, TEAL,
                     pop=seg(lt, 0.2, 0.9, "back"))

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
    txt = "XE42 • TÚI NGỦ CHỞ KHÁCH ĐI LẠC"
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
# nen rung: sang chim/gio, dem de/gio manh hon khi leu keo, sang gara chim
FOREST_KEYS = [(0, 0.55), (23, 0.5), (43, 0.6), (53, 0.85), (72, 1.0),
               (90, 0.9), (108, 0.8), (126, 0.45), (144, 0.35), (162, 0.3)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(42)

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
            sig = np.sign(np.sin(ph)) * 0.6 + 0.35 * np.sin(ph)
        elif kind == "pluck":
            sig = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)
            decay = decay or dur * 0.55
        elif kind == "box":
            sig = np.sin(ph) + 0.30 * np.sin(3 * ph) + 0.10 * np.sin(5 * ph)
            decay = decay or dur * 0.42
        elif kind == "saw":
            sig = 2 * (ph / (2 * np.pi) - np.floor(ph / (2 * np.pi) + 0.5))
            sig = sig * 0.7 + 0.3 * np.sin(ph)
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
            csum = np.concatenate([[0], np.cumsum(sig)])
            idx = np.arange(length)
            lo = np.maximum(0, idx - lp)
            sig = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def zipper(t0, gain=0.16, pan=0.0, up=True):
        add(noise(0.55, gain, sweep=(4, 16) if up else (16, 4),
                  decay=0.45), t0, pan=pan)
        for i in range(7):
            f = (1500 + i * 220) if up else (2800 - i * 220)
            add(tone(f, f, 0.05, gain * 0.35, "square", decay=0.03),
                t0 + i * 0.07, pan=pan)

    def yawn(t0, gain=0.16, pan=0.0):
        add(noise(0.8, gain * 0.8, sweep=(8, 30), decay=0.55), t0, pan=pan)
        add(tone(380, 180, 0.75, gain * 0.7, "sine", decay=0.5),
            t0 + 0.05, pan=pan)

    def snore(t0, count=3, gain=0.13, gap=1.6, pan=0.0):
        for i in range(count):
            add(noise(0.5, gain * 0.8, sweep=(34, 14), decay=0.38),
                t0 + i * gap, pan=pan)
            add(tone(115, 80, 0.45, gain * 0.9, "sine", decay=0.34),
                t0 + i * gap, pan=pan)

    def pop(t0, gain=0.20, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def sparkle(t0, gain=0.10):
        for i, f in enumerate([1568, 2093, 2637, 2093]):
            add(tone(f, f, 0.34, gain, "box", decay=0.22), t0 + i * 0.11)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.20), t0 + i * gap)

    def cheer(t0, count=7, gain=0.10):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def bird(t0, gain=0.045, pan=-0.4):
        for i in range(3):
            f = 2400 + (i % 2) * 420
            add(tone(f, f * 1.25, 0.13, gain, "sine", decay=0.08),
                t0 + i * 0.2, pan=pan)

    def cricket(t0, gain=0.032, pan=0.5):
        for i in range(5):
            add(tone(4200, 4200, 0.05, gain, "sine", decay=0.03),
                t0 + i * 0.11, pan=pan)

    def owl(t0, gain=0.07, pan=-0.4):
        add(tone(392, 349, 0.34, gain, "sine", decay=0.26), t0, pan=pan)
        add(tone(392, 330, 0.44, gain, "sine", decay=0.34), t0 + 0.48,
            pan=pan)

    def tent_creak(t0, gain=0.12, pan=0.0):
        add(tone(220, 330, 0.7, gain, "saw", decay=0.55), t0, pan=pan)
        add(noise(0.7, gain * 0.6, sweep=(20, 8), decay=0.55), t0, pan=pan)

    def slide_whoosh(t0, dur=1.6, gain=0.14, pan=0.0):
        add(noise(dur, gain, sweep=(30, 6), decay=dur * 0.8), t0, pan=pan)

    def engine(t0, dur=3.2, gain=0.20, pan=0.25):
        """Tieng no may quen thuoc theo kich ban (khong phai gia thoai)."""
        # de may: cac xung putt-putt nhanh dan roi ga deu
        tt = 0.0
        gap = 0.16
        while tt < dur:
            f = 82 + 40 * min(1.0, tt / 1.2)
            add(tone(f, f * 0.92, 0.13, gain, "saw", decay=0.09),
                t0 + tt, pan=pan)
            add(noise(0.08, gain * 0.35, lp=24, decay=0.05), t0 + tt,
                pan=pan)
            tt += gap
            gap = max(0.085, gap * 0.94)
        add(tone(150, 165, dur, gain * 0.35, "saw"), t0 + 0.4, pan=pan)

    def horn_bip(t0, count=2, gain=0.12, pan=0.35):
        """Bip xe chao buoi sang theo kich ban canh 18."""
        for i in range(count):
            add(tone(740, 740, 0.20, gain, "square", decay=0.16),
                t0 + i * 0.42, pan=pan)
            add(tone(1480, 1480, 0.20, gain * 0.4, "sine", decay=0.14),
                t0 + i * 0.42, pan=pan)

    def key_jingle(t0, gain=0.10, pan=0.2):
        for i, f in enumerate([2637, 3136, 2637, 3520]):
            add(tone(f, f, 0.16, gain, "box", decay=0.10), t0 + i * 0.09,
                pan=pan)

    def thud(t0, gain=0.22, pan=0.0):
        add(tone(120, 55, 0.4, gain, "sine", decay=0.28), t0, pan=pan)
        add(noise(0.25, gain * 0.5, lp=30, decay=0.18), t0, pan=pan)

    def door_rattle(t0, gain=0.13, pan=0.3):
        for i in range(8):
            add(noise(0.09, gain, lp=10, decay=0.06), t0 + i * 0.34,
                pan=pan)
            add(tone(300 + (i % 3) * 70, 220, 0.10, gain * 0.7, "square",
                     decay=0.07), t0 + i * 0.34, pan=pan)

    # ---------- nhac nen ke thua NHAC-042 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-042*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (53, 0.90), (72, 0.94),
                     (90, 0.96), (108, 0.94), (126, 1.0), (144, 0.98),
                     (162, 0.92)]
        pos = 0
        while pos < n:
            seg_len = min(len(loop), n - pos)
            t_mid = (pos + seg_len / 2) / SR
            g = track(t_mid, gain_keys)
            mix[pos:pos + seg_len] += loop[:seg_len] * g
            pos += seg_len
    else:
        chords = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6),
                  (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
        tcur, bi = 0.0, 0
        while tcur < DUR - 0.2:
            for f in chords[bi % 4]:
                add(tone(f, f, 2.0, 0.07, "sine"), tcur)
            add(tone(chords[bi % 4][0] / 2, chords[bi % 4][0] / 2, 1.8,
                     0.16, "pluck", decay=0.9), tcur)
            tcur += 2.0
            bi += 1

    # ---------- nen rung thong: gio la thong + chim sang / de + cu dem
    tt = np.arange(n) / SR
    f_env = np.array([track(float(x), FOREST_KEYS) for x in tt[::441]])
    f_env = np.interp(tt, tt[::441], f_env)
    swell = 0.72 + 0.28 * np.sin(2 * np.pi * tt / 5.7) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        csum = np.concatenate([[0], np.cumsum(raw)])
        idx = np.arange(n)
        lo = np.maximum(0, idx - 56)
        lp = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * math.sqrt(56)
        mix[:, ch] += lp * 0.040 * f_env * swell
    for bt in list(range(2, 52, 6)) + list(range(128, 160, 5)):
        bird(bt + (bt % 3) * 0.7, gain=0.040, pan=-0.5 + (bt % 4) * 0.33)
    for ct in range(54, 124, 6):
        cricket(ct + (ct % 3) * 0.8, gain=0.028, pan=-0.5 + (ct % 4) * 0.33)
    owl(58.5)
    owl(104.5, pan=0.4)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-165*.wav", 0.3, 0.9)      # mo man tui ngu moc chia
    asset_at("assets/sfx/SFX-166*.wav", 3.4, 0.85)     # luat mo dau di do
    asset_at("assets/sfx/SFX-167*.wav", 63.4, 0.85)    # rac roi leu keo hai phia
    asset_at("assets/sfx/SFX-168*.wav", 153.4, 0.9)    # chot gara do choi cung tinh
    asset_at("assets/nhac-chuyen/NCH-014*.wav", 135.4, 0.55)  # sting ngac nhien

    # ---------- SFX synth theo canh
    zipper(0.45, 0.17, pan=-0.2)                       # 1 chui ra tui ngu
    pop(1.1, 0.18, pan=-0.2)
    sparkle(1.7, 0.10)
    yawn(2.2, 0.13)
    key_jingle(3.7, 0.10)                              # 2 moc chia sang
    sparkle(5.2, 0.10)
    arp(8.6, [659, 784, 988, 1319], 0.13, 0.09)
    zipper(13.6, 0.13, pan=-0.2)                       # 3 om tui ngu
    yawn(15.4, 0.15)
    key_jingle(18.6, 0.09)
    pop(23.6, 0.15, pan=-0.3)                          # 4 kiem tra moc
    sparkle(26.4, 0.10)
    thud(30.6, 0.10)                                   # tui nam yen
    key_jingle(33.6, 0.11)                             # 5 thao moc
    zipper(36.2, 0.11, up=False)
    pop(40.4, 0.17, pan=0.35)                          # cat vao hop
    thud(41.6, 0.13, pan=0.35)
    tent_creak(43.8, 0.08)                             # 6 dung leu chieu
    pop(46.4, 0.14, pan=-0.3)
    pop(47.6, 0.14, pan=0.3)
    arp(50.6, [523, 659, 784, 1047], 0.14, 0.09)
    snore(54.2, 2, 0.11, gap=1.7, pan=-0.35)           # 7 dem, hai giac mo
    snore(55.0, 2, 0.11, gap=1.7, pan=0.35)
    tent_creak(58.6, 0.13)
    slide_whoosh(60.4, 1.8, 0.11)
    tent_creak(63.8, 0.15)                             # 8 leu keo cang
    slide_whoosh(66.4, 2.0, 0.13, pan=-0.3)
    slide_whoosh(68.6, 2.0, 0.13, pan=0.3)
    tent_creak(72.6, 0.16)                             # 9 cang nhu day dan
    snore(75.2, 2, 0.10, gap=1.8)
    tent_creak(78.4, 0.14)
    snore(81.6, 2, 0.13, gap=1.7, pan=0.35)            # 10 Bap noi mo
    tent_creak(84.2, 0.15, pan=0.3)
    pop(86.4, 0.24, pan=0.45)                          # coc bat
    thud(87.0, 0.14, pan=0.45)
    key_jingle(90.5, 0.12)                             # 11 bam chia xe
    engine(91.2, 4.6, 0.20, pan=0.3)
    sparkle(95.6, 0.11)
    engine(99.5, 3.4, 0.16, pan=0.2)                   # 12 cung mo ve gara
    slide_whoosh(101.6, 2.4, 0.13)
    arp(104.6, [659, 784, 988, 1319], 0.12, 0.10)
    slide_whoosh(108.6, 3.2, 0.15)                     # 13 truot qua rung
    engine(111.4, 3.0, 0.13, pan=0.45)
    sparkle(114.6, 0.10)
    slide_whoosh(117.6, 1.8, 0.11)                     # 14 leu ha xuong
    thud(120.2, 0.18)
    snore(122.2, 2, 0.11, gap=1.8)
    sparkle(124.6, 0.09)
    zipper(126.6, 0.16, pan=-0.1)                      # 15 sang, chui ra
    yawn(128.4, 0.15)
    pop(131.6, 0.15)
    door_rattle(135.8, 0.11)                           # 16 mo cua gara
    pop(139.6, 0.18, pan=0.35)
    sparkle(141.6, 0.10)
    cheer(144.6, 6, 0.09)                              # 17 ca nhom cuoi (nhac)
    key_jingle(148.6, 0.09)
    arp(150.6, [784, 988, 1175, 1319], 0.12, 0.09)
    zipper(153.8, 0.12, up=False)                      # 18 thu leu
    tent_creak(155.4, 0.08)
    horn_bip(157.6, 2, 0.11)                           # xe bip chao sang
    cheer(159.2, 7, 0.10)
    arp(160.6, [659, 784, 988, 1175, 1319], 0.11, 0.10)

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
    st = Stage(_bg("camp_night"))
    fireflies(st, 1.6, n=14, seed=42)
    tent(st, 452, 1128, w=470, h=356, t=1.6, shake=0.5, flap=0.9)
    dream_bubble(st, 548, 618, 1.6, kind="garage", scale=0.84,
                 tail=(470, 820))
    sleeping_bag(st, 572, 1152, who="bap", w=292, t=1.6, wiggle=0.6)
    sleeping_bag(st, 248, 1156, who="tu", w=340, t=1.6, head=False)
    st.tu(232, 1124, 492, expr="ngac", pose="point", blink=0, look=0.8)
    st.rr(72, 1066, 424, 1162, 36, BAG_COL["tu"], OUTLINE, 4)
    st.line([(100, 1112), (396, 1112)], (255, 255, 255, 170), 7)
    kp = key_prop(st, 414, 1036, s=0.78, t=1.6, glow=0.7)
    hook_link(st, (404, 1096), kp, 1.6, sag=16)
    st.sparkles(232, 620, 1.6, n=8, rad=96)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("TÚI NGỦ", (255, 214, 64)),
                                    ("CHỞ KHÁCH ĐI LẠC!", (255, 255, 255)),
                                    ("MƠ ĐÂU ĐI ĐÓ", (140, 240, 200)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([794, 444, 1044, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((824, 458), "XE42", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MÓC CHÌA XE LÀ ĐI THEO MƠ!"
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
    src = os.path.join(ROOT, "seo", "XE42.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE42"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE42.mp4", "srt": "XE42.srt",
                    "thumbnail": "XE42.jpg", "seo_json": "XE42-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE42.json",
                    "engine": "engine/render_xe42.py"}
    seo.setdefault("declarations", {"made_for_kids": None, "ai_content": None,
                                    "note": "Chưa tự khai — chờ quyết định của Tu khi đăng"})
    seo["declarations"]["made_for_kids"] = None
    seo["declarations"]["ai_content"] = None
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 76.5, 85.5, 94.5, 103.5,
             112.5, 121.5, 130.5, 139.5, 148.5, 157.5]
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
