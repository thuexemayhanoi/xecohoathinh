"""Render tron tap XE40 "Ca phe lam xe thuc trang" (166s, 18 canh,
kich-ban/XE40.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE38).
Gag: mot giot ca phe vao binh xang -> xe thuc trang 3h sang lam het
lich trinh doan (lau nan hoa, dung/ha trai, den pha don binh minh,
xep hanh ly, goi doan tap the duc) -> Na them muc "nam yen ngam sao"
-> xe nghi, roi lai bat den pha hoi ten tung ngoi sao.
Am thanh: NHAC-040 loop + SFX synth (lau nan hoa, giot ca phe, dung
trai, coi the duc, ga gay nham, gio dem, de men, tra nong, bip hoi sao)
+ SFX ke thua xe40 (157..160).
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

# Chu quan deo: ao nau am + toc bac (khung "tho" cua chars.py)
chars.DESIGNS["tho"] = dict(top=(196, 120, 66, 255),
                            top_sh=(164, 92, 46, 255),
                            pants=(84, 66, 54, 255), shoe=(52, 40, 32, 255),
                            hair="grey", chubby=1.10,
                            skin=(248, 190, 150, 255))
chars.DESIGNS["khach2"] = dict(top=(255, 110, 160, 255),
                               top_sh=(232, 84, 136, 255),
                               pants=(70, 90, 160, 255),
                               shoe=(255, 255, 255, 255), hair="ponytail",
                               chubby=0.95, skin=(255, 214, 182, 255))
chars.DESIGNS["khach3"] = dict(top=(64, 150, 230, 255),
                               top_sh=(44, 118, 196, 255),
                               pants=(52, 64, 84, 255),
                               shoe=(240, 240, 240, 255), hair="tuft_small",
                               chubby=1.05, skin=(255, 201, 163, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE40.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ quán đèo": (255, 196, 140)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
COFFEE = (110, 64, 34, 255)
COFFEE_D = (74, 42, 22, 255)
NIGHT_T, NIGHT_B = (16, 24, 64), (64, 74, 140)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _stars(d, seed=7, n=90, ymax=640):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rng.uniform(8, 712), rng.uniform(10, ymax)
        r = rng.uniform(1.6, 4.2)
        a = int(rng.uniform(120, 255))
        d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                  fill=(255, 246, 200, a))


def _sky_night(d, dawn=0.0):
    bot = tuple(int(lerp(NIGHT_B[i], (255, 176, 120)[i], dawn))
                for i in range(3))
    for y in range(0, int(1280 * S), 4):
        k = y / (1280 * S)
        col = tuple(int(lerp(NIGHT_T[i], bot[i], k)) for i in range(3))
        d.rectangle([0, y, W, y + 4], fill=col + (255,))


def _pine(st, x, gy, h=300, col=(24, 84, 66, 255)):
    st.rr(x - 10, gy - h * 0.22, x + 10, gy, 6, (92, 62, 40, 255), OUTLINE, 3)
    for i in range(3):
        wdt = h * (0.42 - i * 0.10)
        yb = gy - h * (0.16 + i * 0.26)
        st.poly([(x - wdt / 2, yb), (x + wdt / 2, yb), (x, yb - h * 0.42)],
                col, OUTLINE)


def _mountains(st, base=880):
    st.poly([(-20, base), (150, 560), (330, base)], (38, 52, 96, 255), OUTLINE)
    st.poly([(240, base), (470, 500), (700, base)], (30, 44, 86, 255), OUTLINE)
    st.poly([(470, base), (640, 590), (740, base)], (42, 58, 104, 255), OUTLINE)
    for (px, py) in [(150, 560), (470, 500), (640, 590)]:  # tuyet dinh
        st.poly([(px - 42, py + 62), (px, py), (px + 42, py + 62),
                 (px + 16, py + 44), (px, py + 66), (px - 18, py + 42)],
                (232, 242, 255, 255), OUTLINE)


def _bg(kind="quan", dawn=0.0):
    key = ("bg40", kind, round(dawn, 2))

    def make():
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        st = Stage(img)
        d = st.d
        _sky_night(d, dawn)
        _stars(d, seed=11 if kind == "sao" else 7,
               n=150 if kind == "sao" else 90,
               ymax=760 if kind == "sao" else 600)
        # trang khuyet
        st.el(578, 58, 662, 142, (255, 242, 190, 255), OUTLINE, 3)
        st.el(606, 48, 676, 132, NIGHT_T + (255,))
        if kind == "quan":
            _mountains(st, 920)
            # quan deo: nha go, mai ngoi, cua so am, bien
            st.rr(36, 430, 684, 1052, 16, (146, 96, 62, 255), OUTLINE, 4)
            for i in range(6):  # van go ngang
                st.line([(44, 540 + i * 84), (676, 540 + i * 84)],
                        (122, 78, 48, 255), 5)
            st.poly([(8, 448), (360, 316), (712, 448), (648, 448),
                     (360, 366), (72, 448)], (110, 54, 44, 255), OUTLINE)
            st.rr(150, 452, 570, 536, 22, (84, 50, 30, 255), OUTLINE, 4)
            st.text(360, 495, "QUÁN ĐÈO • CÀ PHÊ", 46, (255, 226, 160, 255),
                    stroke=3)
            for wx in (86, 470):  # cua so sang den
                st.rr(wx, 586, wx + 164, 760, 12, (255, 214, 120, 255),
                      OUTLINE, 4)
                st.line([(wx + 82, 586), (wx + 82, 760)], OUTLINE, 4)
                st.line([(wx, 673), (wx + 164, 673)], OUTLINE, 4)
                st.el(wx + 56, 622, wx + 108, 674, (255, 240, 190, 255))
            st.rr(306, 640, 414, 1052, 12, (96, 60, 38, 255), OUTLINE, 4)
            st.el(386, 836, 404, 854, GOLD, OUTLINE, 2)
            # day den treo hien
            pts = [(60 + i * 60, 566 + math.sin(i / 10 * math.pi) * 26)
                   for i in range(11)]
            st.line(pts, (40, 34, 30, 255), 4)
            for i, (lx, ly) in enumerate(pts[1:-1]):
                st.el(lx - 13, ly + 4, lx + 13, ly + 34,
                      (255, 196, 92, 255) if i % 2 == 0 else (255, 150, 90, 255),
                      OUTLINE, 2)
            _pine(st, 30, 1052, 340)
            _pine(st, 696, 1052, 380)
            st.rr(-10, 1052, 730, 1290, 0, (52, 58, 84, 255))
            for i in range(6):
                st.rr(26 + i * 124, 1158, 88 + i * 124, 1174, 6,
                      (255, 240, 180, 255))
        elif kind == "trai":
            _mountains(st, 900)
            _pine(st, 44, 1020, 460)
            _pine(st, 676, 1020, 500)
            _pine(st, 120, 980, 300, (30, 96, 74, 255))
            _pine(st, 606, 980, 320, (30, 96, 74, 255))
            st.rr(-10, 980, 730, 1290, 0, (36, 84, 62, 255))
            for i in range(26):  # co dem
                gx_ = 20 + (i * 67) % 690
                st.line([(gx_, 1090 + (i * 37) % 150),
                         (gx_ + 8, 1062 + (i * 37) % 150)],
                        (52, 130, 88, 255), 5)
            # day den trai
            pts = [(70 + i * 58, 470 + math.sin(i / 10 * math.pi) * 40)
                   for i in range(11)]
            st.line(pts, (30, 30, 36, 255), 4)
            cols = [(255, 196, 92), (255, 130, 130), (130, 220, 255),
                    (170, 255, 170)]
            for i, (lx, ly) in enumerate(pts[1:-1]):
                st.el(lx - 12, ly + 6, lx + 12, ly + 32,
                      cols[i % 4] + (255,), OUTLINE, 2)
        else:  # sao: dinh deo ngam sao
            # dai ngan ha cheo
            for i in range(46):
                k = i / 45
                x = lerp(60, 660, k) + math.sin(i * 7.3) * 46
                y = lerp(120, 620, k) + math.cos(i * 5.1) * 30
                r = 3 + 5 * math.sin(k * math.pi)
                d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                          fill=(210, 220, 255, 150))
            _mountains(st, 980)
            _pine(st, 40, 1060, 420)
            _pine(st, 688, 1060, 460)
            st.rr(-10, 1000, 730, 1290, 0, (34, 76, 60, 255))
        return st.img

    return cached(key, make)


def twinkle(st, t, n=16, seed=3):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x, y = rng.uniform(24, 696), rng.uniform(36, 560)
        s = 7 + 6 * (0.5 + 0.5 * math.sin(t * 4.4 + i * 1.7))
        st.star(x, y, s, (255, 246, 190, 235))


# ---------------------------------------------------------------- dao cu
def beam(st, x, y, ang=-0.5, length=430, width=120, alpha=110):
    """Chum den pha tu (x,y) theo huong ang (rad, 0=phai, -len)."""
    ex, ey = x + math.cos(ang) * length, y + math.sin(ang) * length
    px, py = -math.sin(ang), math.cos(ang)
    st.poly([(x, y), (ex + px * width, ey + py * width),
             (ex - px * width, ey - py * width)],
            (255, 236, 160, alpha), None)
    st.el(x - 30, y - 30, x + 30, y + 30, (255, 244, 190, min(255, alpha + 90)))
    st.el(ex - width * 0.7, ey - width * 0.45, ex + width * 0.7,
          ey + width * 0.45, (255, 240, 180, int(alpha * 0.55)))


def coffee_cup(st, cx, cy, s=54, t=0.0, steam_n=3):
    bob = math.sin(t * 4.6 + cx) * 3
    cy += bob
    st.rr(cx - s, cy - s * 0.55, cx + s, cy + s * 0.62, 14,
          (255, 252, 244, 255), OUTLINE, 4)
    st.el(cx - s * 0.86, cy - s * 0.72, cx + s * 0.86, cy - s * 0.34, COFFEE,
          OUTLINE, 3)
    st.el(cx - s * 0.4, cy - s * 0.62, cx + s * 0.15, cy - s * 0.46,
          (168, 112, 70, 255))
    st.arc(cx + s * 0.72, cy - s * 0.34, cx + s * 1.42, cy + s * 0.34,
           -80, 80, OUTLINE, 9)
    st.text(cx, cy + s * 0.16, "☕", int(s * 0.62), COFFEE)
    for i in range(steam_n):
        ph = (t * 0.6 + i / max(1, steam_n)) % 1.0
        x = cx + (i - (steam_n - 1) / 2) * s * 0.55 + math.sin(t * 3 + i * 2) * 7
        y = cy - s * 0.85 - ph * 74
        r = 9 + ph * 15
        st.arc(x - r, y - r * 0.7, x + r, y + r * 0.7, 200, 340,
               (255, 255, 255, int(210 * (1 - ph))), 6)


def drop(st, cx, cy, s=20, t=0.0):
    st.poly([(cx, cy - s * 1.5), (cx + s * 0.72, cy + s * 0.3),
             (cx - s * 0.72, cy + s * 0.3)], COFFEE, OUTLINE)
    st.el(cx - s * 0.72, cy - s * 0.35, cx + s * 0.72, cy + s * 0.95,
           COFFEE, OUTLINE, 3)
    st.el(cx - s * 0.38, cy - s * 0.1, cx - s * 0.05, cy + s * 0.42,
           (196, 140, 96, 255))


def schedule_board(st, cx, cy, t, done=3, extra=None, w=430):
    items = ["DỰNG TRẠI", "NẤU ĂN", "ĐÓN BÌNH MINH", "KIỂM TRA LỐP",
             "XẾP HÀNH LÝ", "GỌI ĐOÀN DẬY"]
    if extra is not None:
        items = items + [extra]
    rows = len(items)
    hgt = 74 + rows * 46
    st.rr(cx - w / 2, cy - hgt / 2, cx + w / 2, cy + hgt / 2, 20,
          (255, 250, 232, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - hgt / 2, cx + w / 2, cy - hgt / 2 + 58, 20,
          TEAL, OUTLINE, 3)
    st.text(cx, cy - hgt / 2 + 30, "LỊCH TRÌNH ĐOÀN", 36, (255, 255, 255, 255))
    for i, it in enumerate(items):
        y = cy - hgt / 2 + 88 + i * 46
        is_extra = extra is not None and i == rows - 1
        st.rr(cx - w / 2 + 26, y - 17, cx - w / 2 + 60, y + 17, 7,
              (255, 255, 255, 255), OUTLINE, 3)
        if i < done:
            st.line([(cx - w / 2 + 31, y), (cx - w / 2 + 42, y + 12),
                     (cx - w / 2 + 56, y - 13)], GREEN, 8)
        col = (196, 60, 40, 255) if is_extra else INK
        if i < done and not is_extra:
            col = (130, 140, 150, 255)
        st.text(cx - w / 2 + 76, y, it, 30 if not is_extra else 29, col,
                anchor="lm")
        if i == done and extra is None:  # muc dang lam nhap nhay
            st.star(cx + w / 2 - 40, y, 15 + 4 * math.sin(t * 7), GOLD)
    return hgt


def tent(st, cx, gy, w=300, h=230, col=(255, 150, 60, 255), open_k=1.0):
    hh = h * max(0.12, open_k)
    st.shadow(cx, gy, w * 1.05)
    st.poly([(cx - w / 2, gy), (cx, gy - hh), (cx + w / 2, gy)], col, OUTLINE)
    st.poly([(cx, gy - hh), (cx + w / 2, gy), (cx + w * 0.16, gy)],
            tuple(max(0, c - 34) for c in col[:3]) + (255,), OUTLINE)
    dw = w * 0.20 * open_k
    st.poly([(cx - dw, gy), (cx, gy - hh * 0.66), (cx + dw, gy)],
            (70, 44, 40, 255), OUTLINE)
    st.line([(cx, gy - hh), (cx, gy - hh - 30)], OUTLINE, 5)
    st.poly([(cx, gy - hh - 30), (cx + 44, gy - hh - 18), (cx, gy - hh - 4)],
            RED, OUTLINE)
    for sx in (-1, 1):
        st.line([(cx + sx * w * 0.34, gy - hh * 0.42),
                 (cx + sx * w * 0.62, gy)], (230, 230, 220, 255), 4)


def luggage(st, cx, gy, t=0.0, n=3):
    cols = [(232, 84, 84, 255), TEAL, (150, 110, 230, 255), GOLD]
    for i in range(n):
        y = gy - i * 62
        wdt = 168 - i * 22
        bob = math.sin(t * 6 + i * 1.4) * 2 if i == n - 1 else 0
        st.rr(cx - wdt / 2, y - 58 + bob, cx + wdt / 2, y + bob, 14,
              cols[i % 4], OUTLINE, 4)
        st.line([(cx - wdt / 2 + 18, y - 58 + bob), (cx - wdt / 2 + 18, y + bob)],
                OUTLINE, 4)
        st.line([(cx + wdt / 2 - 18, y - 58 + bob), (cx + wdt / 2 - 18, y + bob)],
                OUTLINE, 4)
        st.arc(cx - 30, y - 82 + bob, cx + 30, y - 44 + bob, 180, 360,
               OUTLINE, 7)


def clock_badge(st, cx, cy, t, label="3:00 SÁNG"):
    st.el(cx - 74, cy - 74, cx + 74, cy + 74, CREAM, OUTLINE, 5)
    for i in range(12):
        a = i / 12 * 2 * math.pi
        st.el(cx + math.cos(a) * 58 - 4, cy + math.sin(a) * 58 - 4,
              cx + math.cos(a) * 58 + 4, cy + math.sin(a) * 58 + 4, INK)
    st.line([(cx, cy), (cx, cy - 46)], INK, 9)          # kim phut 12
    st.line([(cx, cy), (cx + 40, cy)], RED, 10)         # kim gio 3
    st.el(cx - 9, cy - 9, cx + 9, cy + 9, RED, OUTLINE, 2)
    st.rr(cx - 108, cy + 84, cx + 108, cy + 132, 22, RED, OUTLINE, 3)
    st.text(cx, cy + 109, label, 30, (255, 255, 255, 255))


def zzz(st, cx, cy, t, n=3, col=(200, 220, 255, 255)):
    for i in range(n):
        ph = (t * 0.45 + i / n) % 1.0
        st.text(cx + ph * 56, cy - ph * 96, "Z", int(30 + ph * 34),
                col[:3] + (int(240 * (1 - ph)),))


def rooster(st, cx, cy, t):
    bob = abs(math.sin(t * 7)) * 8
    cy -= bob
    st.el(cx - 56, cy - 44, cx + 52, cy + 34, (255, 252, 244, 255), OUTLINE, 4)
    st.el(cx + 30, cy - 88, cx + 84, cy - 34, (255, 252, 244, 255), OUTLINE, 4)
    for i in range(3):  # mao do
        st.el(cx + 38 + i * 16, cy - 108 - (8 if i == 1 else 0),
              cx + 60 + i * 16, cy - 78, RED, OUTLINE, 2)
    st.poly([(cx + 82, cy - 66), (cx + 118, cy - 54), (cx + 82, cy - 42)],
            ORANGE, OUTLINE)
    st.el(cx + 58, cy - 72, cx + 72, cy - 58, (30, 30, 40, 255))
    for i in range(3):  # duoi cong
        st.arc(cx - 118, cy - 96 + i * 20, cx - 28, cy + 6 + i * 14,
               130, 300, TEAL if i % 2 == 0 else GREEN, 11)
    st.line([(cx - 14, cy + 32), (cx - 14, cy + 66)], ORANGE, 6)
    st.line([(cx + 20, cy + 32), (cx + 20, cy + 66)], ORANGE, 6)
    for i in range(2):  # not gay
        nx, ny = cx + 128 + i * 38, cy - 96 - i * 34 + math.sin(t * 8 + i) * 5
        st.el(nx - 11, ny - 8, nx + 11, ny + 8, GOLD, OUTLINE, 2)
        st.line([(nx + 10, ny), (nx + 10, ny - 34)], GOLD, 5)


def teapot(st, cx, cy, t, s=1.0):
    bob = math.sin(t * 4.4) * 3
    cy += bob
    st.el(cx - 74 * s, cy - 52 * s, cx + 74 * s, cy + 58 * s, TEAL, OUTLINE, 4)
    st.el(cx - 30 * s, cy - 78 * s, cx + 30 * s, cy - 44 * s,
          (10, 116, 108, 255), OUTLINE, 3)
    st.el(cx - 11 * s, cy - 92 * s, cx + 11 * s, cy - 70 * s, GOLD, OUTLINE, 2)
    st.poly([(cx + 62 * s, cy - 22 * s), (cx + 128 * s, cy - 58 * s),
             (cx + 122 * s, cy - 18 * s), (cx + 68 * s, cy + 16 * s)],
            TEAL, OUTLINE)
    st.arc(cx - 122 * s, cy - 44 * s, cx - 52 * s, cy + 40 * s, 90, 270,
           OUTLINE, 10)
    st.star(cx, cy + 4 * s, 20 * s, GOLD_L)
    for i in range(3):
        ph = (t * 0.55 + i / 3) % 1.0
        x = cx + 124 * s + math.sin(t * 3 + i * 2) * 7
        y = cy - 66 * s - ph * 66
        r = 8 + ph * 14
        st.arc(x - r, y - r * 0.7, x + r, y + r * 0.7, 200, 340,
               (255, 255, 255, int(205 * (1 - ph))), 6)


def polish_wheel(st, cx, cy, t, r=64):
    """Khan lau nan hoa quay tron + tia sang."""
    for i in range(8):  # nan hoa sang dan
        a = i / 8 * 2 * math.pi + t * 0.7
        on = (i / 8) < ((t * 0.35) % 1.0)
        st.line([(cx, cy), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
                GOLD_L if on else (190, 198, 210, 255), 6)
    a = t * 3.6
    kx, ky = cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82
    st.el(kx - 34, ky - 26, kx + 34, ky + 26, (140, 220, 255, 255), OUTLINE, 3)
    st.el(kx - 20, ky - 16, kx + 12, ky + 8, (205, 240, 255, 255))
    st.sparkles(cx, cy - r - 14, t, n=7, rad=74)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 665, 1.04), (374, 652, 1.07))
CAM[5] = ((360, 680, 1.02), (360, 664, 1.05))
CAM[9] = ((360, 680, 1.02), (360, 672, 1.05))
CAM[13] = ((340, 680, 1.01), (384, 672, 1.04))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def group_exercise(st, xs, gy, t, h=320, sleepy=False):
    kinds = ("khach", "khach2", "khach3", "bap")
    for i, x in enumerate(xs):
        jump = abs(math.sin(t * 5.4 + i * 0.9)) * (10 if sleepy else 26)
        pose = "cheer" if int(t * 1.7 + i) % 2 else "wide"
        st.person(kinds[i % len(kinds)], x, gy - jump, h,
                  expr="tit" if sleepy else "cuoi", pose=pose,
                  blink=blink_at(t, i * 0.31), look=0.3,
                  squash=1 - 0.05 * math.sin(t * 5.4 + i * 0.9))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1050
    leg = math.sin(t * 7.5) * 0.9
    wave = talk(t, "wave_a", "wave_b")

    if sn <= 6:
        st = Stage(_bg("quan"))
    elif sn <= 12:
        st = Stage(_bg("trai"))
    else:
        dawn = 0.35 * seg(lt, 4.0, 9.0) if sn == 18 else 0.0
        st = Stage(_bg("sao", dawn))
    twinkle(st, t, seed=sn)

    if sn == 1:
        # 3h sang: xe tu lau nan hoa, den pha sang trung
        beam(st, 596, 806, ang=-0.42, length=330, width=104, alpha=96)
        st.scooter(486, gy, 380, wheel=t * 1.4)
        polish_wheel(st, 590, 972, t, r=62)
        clock_badge(st, 172, 330, t)
        st.tu(196, gy, 436, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9)
        if lt > 0.6:
            st.badge(462, 330, "XE TỰ LAU NAN HOA!", 35, RED,
                     pop=seg(lt, 0.6, 1.0))
    elif sn == 2:
        # Chu quan ke: giot ca phe vao binh xang chieu qua
        st.scooter(360, gy, 330, wheel=0.6)
        st.person("tho", 146, gy, 424, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.4), look=0.8)
        st.tu(592, gy, 420, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.7)
        coffee_cup(st, 360, 386, 64, t)
        dk = (lt * 0.55) % 1.0
        drop(st, 360, lerp(486, 726, dk * dk), 30, t)
        if dk > 0.86:
            st.rings(360, 742, t, col=(255, 196, 120, 255), n=2, r0=18)
        if lt > 1.2:
            st.badge(360, 292, "MỘT GIỌT CÀ PHÊ VÀO BÌNH XĂNG!", 37, COFFEE,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 3:
        done = 1 + int(clamp(lt / 3.0, 0, 2.99))
        schedule_board(st, 360, 420, t, done=done)
        beam(st, 612, 838, ang=-2.55, length=300, width=86, alpha=80)
        st.scooter(566, gy, 300, wheel=t * 2.0)
        st.person("na", 132, gy, 404, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(362, gy, 392, expr="ngac", pose="hug",
              blink=blink_at(t), look=0.7)
        if lt > 1.0:
            st.badge(360, 205, "LÀM HẾT LỊCH TRÌNH TRONG ĐÊM!", 36, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 4:
        # Xe dung trai xong lai ha trai roi dung lai
        cyc = 0.5 + 0.5 * math.sin(lt * 1.45 - 1.2)
        tent(st, 310, gy, 330, 250, (255, 150, 60, 255), open_k=0.25 + 0.75 * cyc)
        tent(st, 560, gy, 250, 190, TEAL, open_k=1.0 - 0.7 * cyc)
        zzz(st, 560, 806, t)
        sx = lerp(330, 500, 0.5 + 0.5 * math.sin(lt * 1.45))
        st.scooter(sx, gy + 4, 300, wheel=t * 4.0)
        beam(st, sx + 112, 850, ang=-0.25, length=250, width=76, alpha=84)
        st.tu(112, gy, 404, expr="lo", pose="plead",
              blink=blink_at(t), look=0.8)
        if lt > 1.0:
            st.badge(360, 372, "DỰNG TRẠI… LẠI HẠ TRẠI?!", 42, RED,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 5:
        # Den pha chieu len troi nhu mat troi nho don binh minh
        beam(st, 470, 812, ang=-1.25, length=470, width=150, alpha=120)
        st.el(330, 252, 520, 442, (255, 226, 120, 90))
        st.el(378, 300, 472, 394, (255, 240, 170, 160))
        st.scooter(452, gy, 360, wheel=0.6)
        st.person("bap", 168, gy, 436, expr="tit", pose="point",
                  blink=blink_at(t, 0.5), look=0.8,
                  squash=1 + 0.02 * math.sin(t * 4.6))
        st.tu(622, gy, 380, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.7)
        zzz(st, 150, 640, t, n=2)
        if lt > 1.2:
            st.badge(360, 512, "ĐÈN PHA LÀ MẶT TRỜI?!", 37, ORANGE,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 6:
        # Den pha quet khap bai, ga rung gay nham tuong sang
        ang = -0.9 + 0.75 * math.sin(lt * 1.1)
        beam(st, 404, 826, ang=ang, length=440, width=118, alpha=104)
        st.scooter(380, gy, 340, wheel=t * 1.2)
        st.line([(520, 918), (712, 918)], (120, 84, 52, 255), 12)
        for fx in (548, 640, 700):
            st.line([(fx, 918), (fx, 986)], (120, 84, 52, 255), 10)
        rooster(st, 472, 852, t)
        st.person("tho", 148, gy, 428, expr="tit", pose="point",
                  blink=blink_at(t, 0.4), look=0.8)
        st.tu(668, gy, 340, expr="cuoi", pose="hug",
              blink=blink_at(t), look=-0.6)
        if lt > 1.4:
            st.badge(320, 392, "GÀ GÁY NHẦM TƯỞNG SÁNG!", 39, ORANGE,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 7:
        done = 3 + int(clamp(lt / 3.2, 0, 2.99))
        schedule_board(st, 348, 420, t, done=done)
        luggage(st, 642, gy, t, n=3)
        st.scooter(512, gy, 262, wheel=t * 2.4)
        st.person("na", 130, gy, 404, expr="lo", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(330, gy, 390, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.7)
        if lt > 1.0:
            st.badge(348, 205, "CÒN KIỂM TRA LỐP, XẾP HÀNH LÝ…", 34, RED,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 8:
        # Xe bam coi goi doan day tap the duc giua dem
        st.scooter(150, gy, 300, wheel=0.6)
        st.rings(252, 826, t, col=GOLD, n=3, r0=24)
        for i in range(3):
            nx, ny = 268 + i * 40, 742 - i * 30 + math.sin(t * 7 + i) * 5
            st.el(nx - 11, ny - 8, nx + 11, ny + 8, GOLD, OUTLINE, 2)
            st.line([(nx + 10, ny), (nx + 10, ny - 34)], GOLD, 5)
        group_exercise(st, [442, 548, 650], gy, t, h=292, sleepy=True)
        st.tu(286, gy, 406, expr="ngac", pose="point",
              blink=blink_at(t), look=0.8)
        if lt > 0.8:
            st.badge(392, 392, "BÍP BÍP! TẬP THỂ DỤC 3H SÁNG!", 36, RED,
                     pop=seg(lt, 0.8, 1.2))
    elif sn == 9:
        # Bap vua tap vua ngu gat, Na do
        st.scooter(652, gy, 238, wheel=0.6)
        st.rings(556, 842, t, col=GOLD, n=2, r0=20)
        tilt = math.sin(t * 2.2) * 10
        st.person("bap", 360 + tilt, gy, 442, expr="tit", pose="wide",
                  blink=1, look=0.0, squash=0.97 + 0.02 * math.sin(t * 3.0))
        zzz(st, 430, 620, t)
        st.person("na", 142, gy, 404, expr="lo", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(548, gy, 380, expr="tit", pose="hug",
              blink=blink_at(t), look=-0.6)
        if lt > 1.0:
            st.badge(330, 400, "TẬP TRONG MƠ CÒN HƠN…", 42, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 10:
        # Na viet them muc cuoi: nam yen ngam sao den sang
        extra = "NẰM YÊN NGẮM SAO" if lt > 2.4 else "NẰM YÊN NGẮM…"
        schedule_board(st, 372, 430, t, done=6, extra=extra, w=470)
        pen_x = lerp(210, 540, seg(lt, 0.6, 2.6))
        st.line([(pen_x, 620), (pen_x + 54, 552)], GOLD, 13)
        st.poly([(pen_x - 8, 634), (pen_x + 12, 628), (pen_x + 2, 608)],
                INK, OUTLINE)
        beam(st, 606, 850, ang=-2.7, length=320, width=92, alpha=88)
        st.scooter(580, gy, 286, wheel=0.6)
        st.person("na", 134, gy, 406, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(340, gy, 390, expr="ngac", pose="hug",
              blink=blink_at(t), look=0.7)
        if lt > 3.0:
            st.badge(360, 192, "THÊM MỤC: NGHỈ NGẮM SAO!", 39, GREEN,
                     pop=seg(lt, 3.0, 3.4))
    elif sn == 11:
        # Xe tat may, guong huong len troi ngam sao, yen tinh
        tent(st, 150, gy, 260, 200, (255, 150, 60, 255))
        tent(st, 604, gy, 240, 184, TEAL)
        st.scooter(392, gy, 356, wheel=0.6, tilt=-4)
        for mx in (500, 548):  # guong huong len sao + tia lap lanh
            st.line([(mx - 26, 800), (mx, 736)], OUTLINE, 7)
            st.el(mx - 24, 706, mx + 24, 744, (196, 232, 255, 255), OUTLINE, 3)
        st.sparkles(524, 660, t, n=8, rad=88)
        zzz(st, 300, 800, t, n=2)
        st.tu(196, gy, 428, expr="cuoi", pose="point",
              blink=blink_at(t), look=0.8)
        if lt > 1.0:
            st.badge(360, 400, "XE NẰM YÊN NGẮM SAO THẬT KÌA!", 39, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 12:
        st.person("tho", 142, gy, 428, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.4), look=0.8)
        st.tu(592, gy, 420, expr="tit", pose="hug",
              blink=blink_at(t), look=-0.7)
        st.rr(216, 862, 504, 892, 12, (120, 84, 52, 255), OUTLINE, 3)
        st.line([(252, 892), (252, 1006)], (96, 64, 40, 255), 12)
        st.line([(468, 892), (468, 1006)], (96, 64, 40, 255), 12)
        teapot(st, 360, 760, t, s=0.92)
        coffee_cup(st, 262, 812, 40, t, steam_n=2)
        coffee_cup(st, 462, 812, 40, t + 1.3, steam_n=2)
        if lt > 1.0:
            st.badge(360, 400, "TRÀ NÓNG CHO ĐOÀN ĐÂY!", 44, ORANGE,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 13:
        # Bap nam canh xe ngam sao, chi tung chom sao, xe bip nhe
        pts = [(180, 470), (300, 392), (428, 442), (540, 350), (622, 438)]
        k = seg(lt, 0.6, 6.5)
        npts = max(2, int(len(pts) * k) + 1)
        st.line(pts[:npts], (255, 240, 180, 220), 5)
        for i, (px, py) in enumerate(pts[:npts]):
            st.star(px, py, 20 + 5 * math.sin(t * 5 + i * 1.6), GOLD_L)
        st.scooter(500, gy, 330, wheel=0.6, tilt=-3)
        for i in range(2):
            nx, ny = 600 + i * 42, 760 - i * 34 + math.sin(t * 6 + i) * 5
            st.el(nx - 11, ny - 8, nx + 11, ny + 8, TEAL, OUTLINE, 2)
            st.line([(nx + 10, ny), (nx + 10, ny - 34)], TEAL, 5)
        st.person("bap", 176, gy, 430, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.5), look=0.7)
        st.tu(396, gy, 396, expr="tit", pose="hug",
              blink=blink_at(t), look=0.6)
        if lt > 1.2:
            st.badge(360, 560, "SAO SÁNG NHƯ ĐÈN PHA!", 38, TEAL,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 14:
        # Den pha mo dan, xe lim dim ngap
        dim = 1 - seg(lt, 0.6, 7.5)
        beam(st, 508, 820, ang=-0.55, length=380, width=110,
             alpha=int(14 + 96 * dim))
        st.scooter(430, gy, 368, wheel=0.6, tilt=-3 - 2 * (1 - dim))
        zzz(st, 330, 776, t, n=3)
        st.person("na", 148, gy, 420, expr="tit", pose="point",
              blink=blink_at(t, 0.2), look=0.8)
        st.tu(626, gy, 396, expr="tit", pose="hug",
              blink=blink_at(t), look=-0.7)
        if lt > 1.2:
            st.badge(340, 410, "ĐÈN PHA MỜ DẦN… XE LIM DIM RỒI", 37, TEAL,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 15:
        # Tu dap khan len yen xe, xe ngu yen duoi troi sao
        st.scooter(452, gy, 386, wheel=0.6, tilt=-3)
        dk = seg(lt, 0.8, 3.2)
        kx = lerp(300, 428, dk)
        ky = lerp(700, 818, dk * dk)
        st.rr(kx - 118, ky - 34, kx + 118, ky + 52, 26, TEAL, OUTLINE, 4)
        st.rr(kx - 118, ky - 34, kx + 118, ky - 2, 20, (20, 176, 164, 255),
              OUTLINE, 3)
        for i in range(4):
            st.star(kx - 76 + i * 50, ky + 24, 13, GOLD_L)
        zzz(st, 540, 740, t)
        st.tu(186, gy, 434, expr="tit", pose="point",
              blink=blink_at(t), look=0.8)
        st.heart(330, 560 + math.sin(t * 3.4) * 8, 24)
        if lt > 1.4:
            st.badge(360, 420, "NGỦ NGON NHÉ XE!", 46, TEAL,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 16:
        # Chu quan tat den quan, bai trai yen tinh (ve lai quan nho ben trai)
        st.rr(36, 560, 330, 1052, 14, (120, 78, 52, 255), OUTLINE, 4)
        st.poly([(14, 574), (183, 470), (352, 574), (306, 574),
                 (183, 516), (60, 574)], (92, 46, 40, 255), OUTLINE)
        st.rr(84, 592, 282, 648, 16, (70, 42, 26, 255), OUTLINE, 3)
        st.text(183, 621, "QUÁN ĐÈO", 34, (255, 226, 160, 255))
        for i, wx in enumerate((66, 196)):
            on = lt < 2.0 + i * 2.2
            st.rr(wx, 690, wx + 104, 820, 10,
                  (255, 214, 120, 255) if on else (44, 52, 84, 255),
                  OUTLINE, 4)
            st.line([(wx + 52, 690), (wx + 52, 820)], OUTLINE, 3)
        tent(st, 560, gy, 280, 214, (255, 150, 60, 255))
        zzz(st, 560, 790, t, n=2)
        st.person("tho", 404, gy, 412, expr="cuoi", pose=wave,
              blink=blink_at(t, 0.4), look=0.7)
        st.tu(636, gy, 382, expr="tit", pose="hug",
              blink=blink_at(t), look=-0.6)
        coffee_cup(st, 183, 902, 40, t)
        if lt > 1.2:
            st.badge(392, 420, "SÁNG MAI CÀ PHÊ CHO NGƯỜI!", 35, ORANGE,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 17:
        # Xe lai bat den pha chieu len troi, bip hoi tung ngoi sao
        beam(st, 472, 806, ang=-1.15 + 0.35 * math.sin(lt * 1.3),
             length=480, width=132, alpha=118)
        st.scooter(404, gy, 362, wheel=0.6)
        for i in range(3):
            qx = 300 + i * 130
            qy = 430 - i * 46 + math.sin(t * 4.6 + i * 1.8) * 9
            st.text(qx, qy, "?", 58, GOLD_L, stroke=3)
            st.star(qx + 44, qy - 30, 16, GOLD_L)
        st.rings(540, 800, t, col=GOLD, n=3, r0=22)
        st.person("bap", 142, gy, 428, expr="ngac", pose="point_up",
                  blink=blink_at(t, 0.5), look=0.7)
        st.tu(636, gy, 384, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.6)
        if lt > 1.0:
            st.badge(360, 560, "SAO XE BẬT ĐÈN PHA NỮA?!", 38, RED,
                     pop=seg(lt, 1.0, 1.4))
    else:  # 18: ca doan ngoi day ngam sao, Na doc ten tung ngoi sao
        beam(st, 596, 842, ang=-1.5, length=430, width=120, alpha=92)
        st.scooter(540, gy, 300, wheel=0.6, tilt=-3)
        names = [("SAO MAI", 150, 452), ("SAO HÔM", 330, 372),
                 ("BẮC ĐẨU", 512, 452)]
        for i, (nm, nx, ny) in enumerate(names):
            if lt > 1.0 + i * 2.0:
                st.star(nx, ny - 52, 22 + 5 * math.sin(t * 5 + i), GOLD_L)
                st.rr(nx - 86, ny - 26, nx + 86, ny + 24, 22,
                      (52, 64, 130, 235), (255, 242, 200, 255), 3)
                st.text(nx, ny, nm, 32, (255, 242, 200, 255))
        st.person("na", 122, gy, 404, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=0.7)
        st.person("bap", 272, gy, 410, expr="tit", pose="hug",
                  blink=blink_at(t, 0.5), look=0.4)
        st.tu(430, gy, 398, expr="cuoi", pose="point_up",
              blink=blink_at(t), look=0.6)
        st.person("tho", 640, gy, 356, expr="tit", pose="hug",
                  blink=blink_at(t, 0.4), look=-0.6)
        if lt > 5.6:
            st.badge(360, 560, "HỎI TÊN TỪNG NGÔI SAO!", 39, TEAL,
                     pop=seg(lt, 5.6, 6.0))

    img = apply_camera(st.img, cam_at(t, sc))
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
    txt = "XE40 • CÀ PHÊ LÀM XE THỨC TRẮNG"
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


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(40)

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

    def polish(t0, dur=2.4, gain=0.12):
        """Lau nan hoa: tieng rit rit + leng keng kim loai."""
        for i in range(int(dur / 0.42)):
            add(tone(1400 + (i % 3) * 320, 1900 + (i % 3) * 320, 0.20,
                     gain, "sine", decay=0.13), t0 + i * 0.42,
                pan=-0.3 + (i % 3) * 0.3)
            add(noise(0.12, gain * 0.5, lp=6, decay=0.07), t0 + i * 0.42)

    def plip(t0, gain=0.20, pan=0.0):
        add(tone(880, 240, 0.22, gain, "sine", decay=0.10), t0, pan=pan)
        add(noise(0.10, gain * 0.35, lp=16, decay=0.05), t0, pan=pan)

    def rustle(t0, dur=1.6, gain=0.13):
        """Dung/ha trai: vai bat + coc dong."""
        add(noise(dur, gain, sweep=(30, 9), decay=dur * 0.8), t0)
        for i in range(3):
            add(tone(180, 90, 0.14, gain * 1.1, "sine", decay=0.07),
                t0 + 0.3 + i * 0.45)

    def honk(t0, count=4, gain=0.13, base=1046, gap=0.46):
        for i in range(count):
            add(tone(base, base, 0.20, gain, "square", decay=0.15),
                t0 + i * gap, pan=0.15)

    def bip(t0, count=2, pan=0.2, gain=0.10, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def rooster_sfx(t0, gain=0.14):
        for (f0, f1, dur, off) in [(620, 980, 0.32, 0), (980, 1240, 0.36, 0.34),
                                    (1240, 760, 0.5, 0.72)]:
            add(tone(f0, f1, dur, gain, "square", decay=dur * 0.8), t0 + off,
                pan=0.35)

    def wind(t0, dur=4.0, gain=0.07):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = noise(dur, gain, lp=60)
        add(sig * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * tt)), t0)

    def crickets(t0, dur=5.0, gain=0.045):
        for i in range(int(dur / 0.34)):
            add(tone(4400, 4300, 0.09, gain, "sine", decay=0.05),
                t0 + i * 0.34, pan=-0.5 + (i % 3) * 0.5)

    def yawn(t0, gain=0.13, pan=0.0):
        add(tone(420, 180, 0.9, gain, "sine", decay=0.55), t0, pan=pan)
        add(noise(0.8, gain * 0.4, sweep=(24, 10), decay=0.5), t0, pan=pan)

    def engine(t0, dur=5.0, gain=0.08):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 84 + 24 * np.sin(2 * np.pi * 1.7 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph)
        add(sig * env(length, 0.3) * gain, t0)
        add(noise(dur, gain * 0.5, lp=30), t0)

    def pour(t0, dur=1.8, gain=0.12):
        add(noise(dur, gain, sweep=(8, 26), decay=dur * 0.85), t0)
        add(tone(520, 760, dur * 0.8, gain * 0.5, "sine", decay=dur * 0.6), t0)

    def scratch_pen(t0, dur=2.0, gain=0.09):
        for i in range(int(dur / 0.28)):
            add(noise(0.16, gain, lp=4, decay=0.09), t0 + i * 0.28, pan=-0.2)

    def arp(t0, notes, gap=0.14, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.22), t0 + i * gap)

    def twinkle_sfx(t0, count=6, gain=0.08):
        notes = [1568, 2093, 2637, 2093, 3136, 2637]
        for i in range(count):
            add(tone(notes[i % len(notes)], notes[i % len(notes)], 0.4,
                     gain, "sine", decay=0.26), t0 + i * 0.3,
                pan=-0.5 + (i % 3) * 0.5)

    def pop(t0, gain=0.20, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.13, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def cheer(t0, count=5, gain=0.09):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    # ---------- nhac nen ke thua NHAC-040 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-040*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (43, 0.98), (63, 0.96),
                     (83, 1.0), (103, 0.90), (121, 0.88), (139, 0.92),
                     (157, 0.98), (166, 0.9)]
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

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-157*.wav", 0.3, 0.9)      # mo man giot ca phe
    asset_at("assets/sfx/SFX-158*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-159*.wav", 63.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-160*.wav", 157.4, 0.9)    # chot hai

    # ---------- SFX synth theo canh
    crickets(0.4, 2.6, 0.04)                           # 1 dem deo 3h sang
    polish(0.4, 2.4, 0.12)
    bip(2.2, 2)
    pour(3.6, 2.2, 0.11)                               # 2 giot ca phe
    plip(5.4, 0.20)
    plip(7.6, 0.17, pan=0.2)
    engine(8.6, 3.6, 0.07)
    arp(11.2, [523, 659, 784], 0.14, 0.10)
    wind(13.4, 5.0, 0.06)                              # 3 lich trinh
    rustle(14.2, 2.0, 0.12)
    pop(17.4, 0.16)
    polish(19.2, 1.8, 0.10)
    arp(21.4, [659, 784, 988], 0.14, 0.10)
    rustle(23.5, 3.0, 0.14)                            # 4 dung/ha trai
    rustle(27.2, 2.6, 0.13)
    yawn(30.4, 0.11, pan=-0.3)
    bip(32.2, 2)
    whoosh(33.5, 1.2, 0.12, down=False)                # 5 den pha binh minh
    arp(35.4, [784, 988, 1175, 1568], 0.16, 0.10)
    yawn(38.6, 0.12, pan=-0.35)
    crickets(40.2, 2.6, 0.035)
    engine(43.5, 4.0, 0.07)                            # 6 quet den + ga gay
    rooster_sfx(46.2, 0.14)
    rooster_sfx(50.4, 0.11)
    wind(53.4, 4.6, 0.06)                              # 7 con viec trong lich
    polish(55.2, 2.0, 0.11)
    pop(58.6, 0.17)
    pop(60.2, 0.15, pan=0.3)
    honk(63.6, 8, 0.13)                                # 8 coi tap the duc
    honk(68.2, 6, 0.12, base=1175)
    cheer(71.4, 4, 0.08)
    honk(73.5, 5, 0.11)                                # 9 Bap ngu gat
    yawn(76.4, 0.14, pan=-0.1)
    yawn(79.6, 0.12, pan=0.3)
    bip(82.0, 2)
    scratch_pen(83.6, 2.4, 0.10)                       # 10 Na viet muc moi
    arp(86.6, [659, 784, 988, 1319], 0.15, 0.11)
    engine(88.6, 2.6, 0.06)
    pop(92.0, 0.18)
    crickets(93.5, 6.0, 0.045)                         # 11 yen tinh ngam sao
    twinkle_sfx(95.2, 7, 0.08)
    wind(99.4, 3.4, 0.05)
    pour(103.5, 2.4, 0.12)                             # 12 tra nong
    plip(106.4, 0.14, pan=-0.3)
    plip(108.2, 0.14, pan=0.3)
    arp(110.0, [587, 740, 880], 0.15, 0.10)
    twinkle_sfx(112.5, 8, 0.085)                       # 13 chi chom sao
    bip(115.6, 2, gain=0.08)
    bip(118.4, 2, gain=0.08)
    crickets(119.6, 2.2, 0.035)
    engine(121.5, 4.4, 0.055)                          # 14 den mo, xe lim dim
    yawn(124.6, 0.13, pan=0.25)
    twinkle_sfx(126.6, 5, 0.07)
    whoosh(130.5, 1.1, 0.11)                           # 15 dap khan len yen
    arp(132.4, [523, 659, 784], 0.18, 0.10)
    crickets(134.6, 4.0, 0.04)
    pop(139.6, 0.15)                                   # 16 tat den quan
    pop(141.8, 0.14, pan=0.25)
    pour(143.6, 1.8, 0.10)
    crickets(145.8, 2.0, 0.035)
    whoosh(148.4, 1.2, 0.12, down=False)                # 17 den pha lai bat
    honk(150.2, 4, 0.11, base=1568, gap=0.5)
    twinkle_sfx(153.2, 6, 0.08)
    bip(156.0, 2)
    twinkle_sfx(157.6, 9, 0.085)                       # 18 doc ten ngoi sao
    bip(161.2, 2, gain=0.09)
    arp(163.2, [659, 784, 988, 1175, 1319], 0.13, 0.11)
    cheer(164.6, 4, 0.08)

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
    st = Stage(_bg("quan"))
    twinkle(st, 1.6, n=20, seed=40)
    beam(st, 540, 920, ang=-1.0, length=430, width=112, alpha=92)
    st.scooter(472, 1160, 400, wheel=0.6)
    polish_wheel(st, 586, 1068, 1.6, r=64)
    coffee_cup(st, 368, 612, 60, 1.6)
    drop(st, 368, 742, 28, 1.6)
    clock_badge(st, 584, 566, 1.6)
    st.tu(196, 1170, 512, expr="ngac", pose="point", blink=0, look=0.9)
    st.person("bap", 604, 1160, 408, expr="tit", pose="hug", blink=0,
              look=-0.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CÀ PHÊ LÀM XE", (255, 214, 64)),
                                    ("THỨC TRẮNG", (255, 255, 255)),
                                    ("CẢ ĐÊM?!", (255, 176, 92)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE40", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "3H SÁNG XE TỰ LÀM HẾT LỊCH TRÌNH!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(110, 64, 34, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE40.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE40"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE40.mp4", "srt": "XE40.srt",
                    "thumbnail": "XE40.jpg", "seo_json": "XE40-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE40.json",
                    "engine": "engine/render_xe40.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 107.5, 116.5,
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
