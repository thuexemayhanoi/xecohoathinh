"""Render tron tap XE35 "Tram sac bang loi ru" (167s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE29).
Gag: khach san sao, xe dien chi tich dien khi ngu mo -> ru xe ngu de sac ->
xe cua Tu thuc canh so mat trom, pin khong day -> cho xe om khoa chong trom
nhu gau bong, xe yen tam ngu sau, mo thay ve dich, pin day -> sang xe ngu
say khong chiu day, ca doan ngoi cho.
Am thanh: NHAC-035 loop + nen dem sao (hum tram, tieng de, chuong sao) +
SFX synth (ngap, hop nhac ru, bip sac pin, ngay kho kho, pop, chim sang) +
SFX ke thua xe35 (SFX-137..140).
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai; bip sac
pin va hop nhac ru la tieng dong theo kich ban, khong phai gia thoai).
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE35.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ khách sạn sao": (120, 230, 200)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
MINT = (64, 205, 190, 255)        # than xe dien
MINT_D = (32, 160, 150, 255)
MINT_L = (150, 240, 225, 255)
CREAM = (255, 244, 214, 255)
NAVY = (26, 34, 72, 255)
PINK = (244, 130, 160, 255)
GREEN = (74, 220, 110, 255)
LAV = (150, 140, 235, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="sanh"):
    key = ("bg35", kind)

    def make():
        img = Image.new("RGB", (W, H), (30, 38, 84))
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

        def star(cx, cy, s, fill=(255, 224, 110, 255)):
            pts = []
            for i in range(10):
                a = -math.pi / 2 + i * math.pi / 5
                r = s if i % 2 == 0 else s * 0.46
                pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
            poly(pts, fill)

        def stars_field(y0, y1, n=46, seed=7):
            for i in range(n):
                x = (i * 173 + seed * 61) % 700 + 10
                y = y0 + (i * 97 + seed * 37) % max(10, (y1 - y0))
                r = 3 + (i % 3) * 2
                if i % 5 == 0:
                    star(x, y, r + 6, (255, 238, 170, 235))
                else:
                    el(x - r, y - r, x + r, y + r, (255, 255, 240, 220))

        def window(cx, cy, w, h, dawn=False):
            rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w / 2,
               (255, 196, 130, 255) if dawn else (18, 26, 66, 255),
               (255, 214, 64, 255), 6)
            if dawn:
                el(cx - 34, cy + 30, cx + 34, cy + 98, (255, 236, 160, 255))
            else:
                for i in range(9):
                    x = cx - w / 2 + 26 + (i * 53) % int(w - 52)
                    y = cy - h / 2 + 40 + (i * 71) % int(h - 90)
                    star(x, y, 9 if i % 3 else 13, (255, 238, 170, 255))
                el(cx + w * 0.16, cy - h * 0.30, cx + w * 0.42,
                   cy - h * 0.30 + w * 0.26, (244, 240, 210, 255), OUTLINE, 3)
                el(cx + w * 0.22, cy - h * 0.26, cx + w * 0.30,
                   cy - h * 0.26 + 16, (214, 208, 182, 255))
            line([(cx, cy - h / 2), (cx, cy + h / 2)], (255, 214, 64, 255), 6)
            line([(cx - w / 2, cy), (cx + w / 2, cy)], (255, 214, 64, 255), 6)

        def building(x0, y0, w, h, dawn=False):
            rr(x0, y0, x0 + w, y0 + h, 18, (52, 62, 118, 255), OUTLINE, 4)
            poly([(x0 - 14, y0 + 6), (x0 + w / 2, y0 - 74), (x0 + w + 14, y0 + 6)],
                 (36, 44, 92, 255))
            star(x0 + w / 2, y0 - 88, 26)
            for r in range(3):
                for c in range(3):
                    wx = x0 + 30 + c * (w - 60) / 2
                    wy = y0 + 128 + r * 148
                    lit = (r * 3 + c) % 3 != 1 or dawn
                    rr(wx - 24, wy - 30, wx + 24, wy + 30, 10,
                       (255, 224, 130, 255) if lit else (30, 38, 84, 255),
                       OUTLINE, 3)
            rr(x0 + w / 2 - 104, y0 + 14, x0 + w / 2 + 104, y0 + 72,
               14, (16, 20, 44, 255), (255, 214, 64, 255), 4)
            txt(x0 + w / 2, y0 + 43, "KHÁCH SẠN SAO", 29,
                (255, 240, 205, 255))

        if kind == "sanh":
            top, bot = (30, 38, 92), (66, 62, 128)
            for i in range(12):
                k = i / 11
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 78), W, X((i + 1) * 78)], fill=col)
            stars_field(30, 300, 30, 3)
            window(118, 470, 168, 380)
            window(602, 470, 168, 380)
            # bien ten khach san
            rr(196, 150, 524, 228, 24, (16, 20, 44, 255),
               (255, 214, 64, 255), 5)
            star(238, 189, 24)
            star(482, 189, 24)
            txt(360, 189, "KHÁCH SẠN SAO", 38, (255, 240, 205, 255))
            # den sao treo
            for (lx, ly) in [(150, 300), (360, 272), (570, 300)]:
                line([(lx, 0), (lx, ly - 30)], (200, 200, 220, 200), 4)
                el(lx - 52, ly - 52, lx + 52, ly + 52, (255, 224, 120, 70))
                star(lx, ly, 34)
            # san + tham
            d.rectangle([0, X(880), W, H], fill=(44, 48, 102))
            el(-120, 900, 840, 1250, (72, 66, 140, 255))
            el(60, 960, 660, 1220, (92, 84, 168, 255))
            for i in range(7):
                star(90 + i * 90, 1010 + (i % 2) * 90, 15,
                    (255, 224, 110, 160))
            # chau cay sao hai ben
            for cx in (64, 656):
                poly([(cx - 34, 920), (cx + 34, 920), (cx + 24, 980),
                      (cx - 24, 980)], (150, 90, 60, 255))
                line([(cx, 920), (cx, 852)], (46, 140, 80, 255), 9)
                star(cx, 828, 34, (110, 220, 140, 255))
        else:
            dawn = kind == "bai_sang"
            if dawn:
                top, bot = (120, 150, 220), (255, 205, 150)
            else:
                top, bot = (16, 22, 62), (52, 58, 118)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 66), W, X((i + 1) * 66)], fill=col)
            if dawn:
                for i in range(8):
                    a = i * math.pi / 4
                    line([(118 + math.cos(a) * 62, 150 + math.sin(a) * 62),
                          (118 + math.cos(a) * 86, 150 + math.sin(a) * 86)],
                         (255, 214, 64, 255), 8)
                el(58, 90, 178, 210, (255, 226, 110, 255), OUTLINE, 4)
                el(82, 114, 154, 186, (255, 244, 180, 255))
                for (bx, by) in [(300, 120), (380, 92), (452, 132)]:
                    line([(bx - 22, by), (bx - 4, by - 13), (bx + 12, by)],
                         (52, 62, 110, 255), 6)
                    line([(bx + 12, by), (bx + 28, by - 13), (bx + 44, by)],
                         (52, 62, 110, 255), 6)
            else:
                stars_field(24, 420, 52, 11)
                el(52, 60, 152, 160, (244, 240, 210, 255), OUTLINE, 4)
                el(84, 84, 116, 116, (214, 208, 182, 255))
                el(566, 120, 646, 200, (170, 140, 235, 255), OUTLINE, 4)
                el(540, 148, 672, 178, None, (255, 214, 64, 255), 7)
            building(408, 300, 288, 560, dawn)
            # mat bai xe + vach ke
            d.rectangle([0, X(856), W, H], fill=(66, 72, 120) if not dawn
                        else (96, 104, 150))
            for i in range(4):
                x = 30 + i * 180
                poly([(x, 1280), (x + 52, 880), (x + 76, 880), (x + 66, 1280)],
                     (255, 240, 200, 200), outline=None)
            # cot den sao
            line([(86, 920), (86, 560)], (52, 62, 110, 255), 13)
            el(34, 508, 138, 612, (255, 224, 120, 80))
            star(86, 560, 38)
            rr(150, 700, 330, 762, 14, (16, 20, 44, 255),
               (120, 230, 200, 255), 4)
            txt(240, 731, "BÃI XE SAO", 30, (200, 255, 240, 255))
            line([(232, 762), (232, 900)], (52, 62, 110, 255), 11)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def twinkles(st, t, n=10, seed=0, y0=240, y1=760):
    for i in range(n):
        x = 40 + ((i * 173 + seed * 61) % 640)
        y = y0 + ((i * 97 + seed * 37) % max(10, y1 - y0))
        s = 7 + 6 * (0.5 + 0.5 * math.sin(t * 3.4 + i * 1.9))
        st.star(x, y, s, (255, 238, 170, 210))


def notes(st, cx, cy, t, n=5, col=(255, 224, 130, 255), spread=150):
    for i in range(n):
        ph = ((t * 0.30 + i / n) % 1.0)
        x = cx + math.sin(ph * 5 + i * 2.2) * spread * 0.55 + (i % 3 - 1) * 46
        y = cy - ph * 230
        a = int(255 * (1 - ph * 0.45))
        st.text(x, y, "♪" if i % 2 else "♫", 44 + (i % 3) * 8,
                col[:3] + (a,), stroke=2)


def zzz(st, cx, cy, t, n=3, col=(200, 225, 255, 255)):
    for i in range(n):
        ph = ((t * 0.42 + i / n) % 1.0)
        x = min(cx + ph * 66, 668) + math.sin(ph * 6 + i) * 12
        y = cy - ph * 150
        a = int(255 * (1 - ph * 0.5))
        st.text(x, y, "Z", int(30 + ph * 34), col[:3] + (a,), stroke=2)


def lock(st, cx, cy, s=1.0, t=0.0, soft=False):
    """Khoa chong trom (ban goi om mem khi soft): quai, than, mat cuoi."""
    bob = math.sin(t * 3.0 + cx * 0.05) * 4
    cy = cy + bob
    body = (255, 170, 190, 255) if soft else GOLD
    body_d = (240, 130, 160, 255) if soft else (232, 160, 20, 255)
    # quai khoa
    st.arc(cx - 34 * s, cy - 96 * s, cx + 34 * s, cy - 8 * s, 180, 360,
           (120, 130, 150, 255), int(17 * s))
    st.arc(cx - 34 * s, cy - 96 * s, cx + 34 * s, cy - 8 * s, 180, 360,
           OUTLINE, int(4 * s))
    # than
    st.rr(cx - 52 * s, cy - 44 * s, cx + 52 * s, cy + 58 * s, 20 * s, body,
          OUTLINE, 4)
    st.rr(cx - 52 * s, cy + 30 * s, cx + 52 * s, cy + 58 * s, 16 * s, body_d)
    # mat: mat tit cuoi + ma hong
    for sgn in (-1, 1):
        st.arc(cx + sgn * 24 * s - 13 * s, cy - 26 * s,
               cx + sgn * 24 * s + 13 * s, cy + 2 * s, 200, 340, OUTLINE, 5)
        st.el(cx + sgn * 38 * s - 10 * s, cy + 2 * s, cx + sgn * 38 * s + 10 * s,
              cy + 16 * s, (255, 150, 170, 200))
    # lo khoa = mui/mieng
    st.el(cx - 11 * s, cy + 8 * s, cx + 11 * s, cy + 30 * s, INK)
    st.poly([(cx - 6 * s, cy + 24 * s), (cx + 6 * s, cy + 24 * s),
             (cx + 9 * s, cy + 44 * s), (cx - 9 * s, cy + 44 * s)], INK)
    if soft:  # duong chi goi om
        for i in range(5):
            x = cx - 40 * s + i * 20 * s
            st.line([(x, cy - 36 * s), (x + 10 * s, cy - 36 * s)],
                    (255, 255, 255, 220), 4)


def bed_back(st, cx, gy, w=360):
    """Dau giuong + goi + dem (ve truoc xe)."""
    st.rr(cx - w / 2, gy - 300, cx - w / 2 + 44, gy - 30, 20,
          (120, 84, 160, 255), OUTLINE, 4)
    st.star(cx - w / 2 + 22, gy - 268, 17)
    st.rr(cx - w / 2 + 30, gy - 118, cx + w / 2, gy - 62, 18,
          (240, 244, 255, 255), OUTLINE, 4)
    st.pillow(cx - w / 2 + 108, gy - 138, 150)


def bed_front(st, cx, gy, w=360, t=0.0):
    """Chan dap truoc than xe + chan giuong."""
    wave = math.sin(t * 2.2 + cx * 0.04) * 5
    pts = [(cx - w / 2 + 36, gy - 96 + wave), (cx - w * 0.1, gy - 112 - wave),
           (cx + w * 0.22, gy - 100 + wave), (cx + w / 2 - 6, gy - 88)]
    pts += [(cx + w / 2 - 6, gy - 26), (cx - w / 2 + 36, gy - 26)]
    st.poly(pts, (110, 130, 235, 255))
    for i in range(4):
        st.star(cx - w / 2 + 90 + i * 74, gy - 66 + (i % 2) * 14, 14,
                (255, 224, 110, 255))
    st.rr(cx + w / 2 - 30, gy - 150, cx + w / 2, gy - 24, 14,
          (120, 84, 160, 255), OUTLINE, 4)
    for dx in (-w / 2 + 52, w / 2 - 52):
        st.line([(cx + dx, gy - 30), (cx + dx, gy)], (84, 58, 120, 255), 14)


def battery_gauge(st, cx, cy, s, level, t=0.0):
    """Vach pin tren than xe: level 0..1, day thi phat sang xanh."""
    w, h = 104 * s, 40 * s
    if level > 0.92:
        glow = 0.6 + 0.4 * math.sin(t * 6)
        st.el(cx - w * 0.75, cy - h * 1.1, cx + w * 0.75, cy + h * 1.1,
              (140, 255, 170, int(90 * glow)))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10 * s,
          (24, 32, 52, 255), OUTLINE, 3)
    st.rr(cx + w / 2, cy - h * 0.28, cx + w / 2 + 10 * s, cy + h * 0.28,
          4 * s, (24, 32, 52, 255), OUTLINE, 3)
    segs = 4
    filled = level * segs
    for i in range(segs):
        k = clamp(filled - i)
        if k <= 0.03:
            continue
        x0 = cx - w / 2 + 7 * s + i * (w - 14 * s) / segs
        x1 = x0 + ((w - 14 * s) / segs - 5 * s) * k
        col = GREEN if level > 0.35 else (255, 170, 60, 255)
        if level <= 0.12 and math.sin(t * 9) > 0:
            col = RED
        st.rr(x0, cy - h / 2 + 6 * s, x1, cy + h / 2 - 6 * s, 5 * s, col)
    # tia set
    bx, by = cx, cy
    st.poly([(bx + 6 * s, by - 26 * s), (bx - 12 * s, by + 4 * s),
             (bx - 1 * s, by + 4 * s), (bx - 7 * s, by + 26 * s),
             (bx + 13 * s, by - 6 * s), (bx + 2 * s, by - 6 * s)],
            (255, 224, 64, 255))


def ev(st, cx, gy, s=1.0, t=0.0, eye=1.0, battery=0.5, beam=0.0, yawn=0.0,
       shake=0.0, hug=False, flip=1, sleep_bob=0.0, peek=0.0):
    """Xe dien nhan hoa: den pha la mat, guong la tai, vach pin tren than.

    eye: do mo mat 0..1 (peek: mo mot mat). beam: den pha chieu canh.
    hug: om khoa chong trom truoc nguc.
    """
    bob = math.sin(t * 2.4 + cx * 0.05) * 5 * sleep_bob
    gy = gy + bob
    f = flip
    # tia den pha
    hx = cx + f * 96 * s
    hy = gy - 238 * s
    if beam > 0.03:
        flick = 0.85 + 0.15 * math.sin(t * 17)
        st.poly([(hx, hy - 30 * s), (hx + f * 330 * s * beam, hy - 120 * s),
                 (hx + f * 330 * s * beam, hy + 150 * s), (hx, hy + 40 * s)],
                (255, 240, 170, int(95 * beam * flick)), outline=None)
    st.shadow(cx, gy + 6, 300 * s)
    # banh xe
    for wx in (cx - f * 98 * s, cx + f * 108 * s):
        st.el(wx - 44 * s, gy - 88 * s, wx + 44 * s, gy, (40, 44, 60, 255),
              OUTLINE, 4)
        st.el(wx - 24 * s, gy - 68 * s, wx + 24 * s, gy - 20 * s,
              (200, 210, 225, 255), OUTLINE, 3)
        st.el(wx - 8 * s, gy - 52 * s, wx + 8 * s, gy - 36 * s, MINT_D)
    # than sau + yen
    st.rr(cx - f * 150 * s if f > 0 else cx - 60 * s, gy - 212 * s,
          cx + f * 60 * s if f > 0 else cx + 150 * s, gy - 84 * s, 46 * s,
          MINT, OUTLINE, 4)
    st.rr(cx - f * 138 * s if f > 0 else cx - 34 * s, gy - 224 * s,
          cx + f * 34 * s if f > 0 else cx + 138 * s, gy - 186 * s, 20 * s,
          (52, 58, 84, 255), OUTLINE, 4)
    # san de chan + cot truoc
    st.rr(cx - 52 * s, gy - 96 * s, cx + f * 92 * s if f > 0 else cx + 52 * s,
          gy - 66 * s, 14 * s, MINT_D, OUTLINE, 4)
    st.line([(cx + f * 88 * s, gy - 80 * s), (hx, hy + 44 * s)], MINT, int(34 * s))
    st.line([(cx + f * 88 * s, gy - 80 * s), (hx, hy + 44 * s)], OUTLINE,
            int(4 * s))
    # vach pin tren than
    battery_gauge(st, cx - f * 52 * s, gy - 140 * s, s, battery, t)
    # tay nho
    arm_sway = math.sin(t * 3.2 + cx * 0.04) * 6
    if hug:
        lock(st, cx + f * 44 * s, gy - 168 * s, 0.92 * s, t, soft=True)
        st.line([(cx - f * 10 * s, gy - 176 * s),
                 (cx + f * 30 * s, gy - 150 * s)], MINT_D, int(17 * s))
        st.line([(cx + f * 74 * s, gy - 190 * s),
                 (cx + f * 62 * s, gy - 148 * s)], MINT_D, int(17 * s))
        st.el(cx + f * 24 * s - 11 * s, gy - 162 * s, cx + f * 24 * s + 11 * s,
              gy - 140 * s, MINT_L, OUTLINE, 3)
        st.el(cx + f * 64 * s - 11 * s, gy - 160 * s, cx + f * 64 * s + 11 * s,
              gy - 138 * s, MINT_L, OUTLINE, 3)
    else:
        st.line([(cx - f * 6 * s, gy - 180 * s),
                 (cx - f * 44 * s, gy - 128 * s + arm_sway)], MINT_D,
                int(16 * s))
        st.el(cx - f * 44 * s - 11 * s, gy - 140 * s + arm_sway,
              cx - f * 44 * s + 11 * s, gy - 118 * s + arm_sway, MINT_L,
              OUTLINE, 3)
    # dau: mat na den pha
    st.rr(hx - 76 * s, hy - 80 * s, hx + 76 * s, hy + 74 * s, 46 * s, MINT,
          OUTLINE, 4)
    st.rr(hx - 63 * s, hy - 67 * s, hx + 63 * s, hy + 61 * s, 38 * s, CREAM)
    # guong tai rung
    for sgn in (-1, 1):
        mx = hx + sgn * 70 * s + math.sin(t * 22 + sgn) * 9 * shake
        my = hy - 112 * s + math.cos(t * 19 + sgn * 2) * 6 * shake
        st.line([(hx + sgn * 42 * s, hy - 64 * s), (mx, my + 16 * s)],
                (90, 100, 120, 255), int(9 * s))
        st.el(mx - 21 * s, my - 26 * s, mx + 21 * s, my + 26 * s,
              (190, 235, 250, 255), OUTLINE, 4)
        st.el(mx - 11 * s, my - 17 * s, mx + 3 * s, my + 1 * s,
              (255, 255, 255, 220))
    # mat den pha
    blink = 1 if ((t * 0.45 + cx * 0.01) % 1.0) < 0.05 else 0
    for i, sgn in enumerate((-1, 1)):
        ex = hx + sgn * 33 * s
        ey = hy - 12 * s
        open_k = eye
        if peek > 0 and i == 1:
            open_k = max(open_k, peek)
        if blink and eye > 0.6:
            open_k = 0.08
        if open_k < 0.22:
            st.arc(ex - 16 * s, ey - 12 * s, ex + 16 * s, ey + 14 * s,
                   15, 165, OUTLINE, 5)
        else:
            eh = 21 * s * open_k
            st.el(ex - 17 * s, ey - eh, ex + 17 * s, ey + eh,
                  (255, 255, 255, 255), OUTLINE, 3)
            st.el(ex - 9 * s, ey - 10 * s, ex + 9 * s, ey + 11 * s,
                  (30, 34, 48, 255))
            st.el(ex - 4 * s, ey - 8 * s, ex + 3 * s, ey - 1 * s,
                  (255, 255, 255, 255))
            if beam > 0.03:  # den pha sang ruc
                st.el(ex - 13 * s, ey - 14 * s, ex + 13 * s, ey + 14 * s,
                      (255, 244, 170, int(190 * beam)))
    # mieng: ngap / cuoi / ngu
    my = hy + 36 * s
    if yawn > 0.05:
        yw, yh = (13 + 15 * yawn) * s, (9 + 19 * yawn) * s
        st.el(hx - yw, my - yh, hx + yw, my + yh, (150, 60, 80, 255),
              OUTLINE, 3)
        st.el(hx - yw * 0.55, my + yh * 0.25, hx + yw * 0.55, my + yh * 0.9,
              (244, 130, 160, 255))
    elif eye < 0.22:
        st.el(hx - 9 * s, my - 7 * s, hx + 9 * s, my + 9 * s,
              (150, 60, 80, 255), OUTLINE, 3)
    else:
        st.arc(hx - 20 * s, my - 14 * s, hx + 20 * s, my + 16 * s, 15, 165,
               OUTLINE, 5)
    for sgn in (-1, 1):
        st.el(hx + sgn * 52 * s - 12 * s, hy + 20 * s,
              hx + sgn * 52 * s + 12 * s, hy + 36 * s, (255, 160, 170, 190))
    return (hx, hy)


def dream_bubble(st, cx, cy, t, kind="cake", scale=1.0):
    """Bong bong mo: banh nuong / duong sao ve dich / co dich."""
    for i, (dx, dy, r) in enumerate([(0, 128, 15), (-30, 94, 23), (8, 56, 32)]):
        st.el(cx + dx * scale - r * scale, cy + dy * scale - r * scale,
              cx + dx * scale + r * scale, cy + dy * scale + r * scale,
              (255, 255, 255, 242), OUTLINE, 3)
    w, h = 380 * scale, 216 * scale
    for (dx, dy, r) in [(-w * 0.34, 8, h * 0.42), (0, -h * 0.20, h * 0.56),
                        (w * 0.34, 8, h * 0.42), (-w * 0.18, h * 0.22, h * 0.40),
                        (w * 0.18, h * 0.22, h * 0.40), (0, h * 0.08, h * 0.52)]:
        st.el(cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r,
              (255, 255, 255, 248), OUTLINE, 3)
    st.el(cx - w * 0.44, cy - h * 0.42, cx + w * 0.44, cy + h * 0.42,
          (255, 255, 255, 248))
    bob = math.sin(t * 3.0) * 5
    if kind == "cake":
        bx, by = cx, cy + bob
        st.rr(bx - 86, by + 6, bx + 86, by + 66, 14, (255, 190, 110, 255),
              OUTLINE, 4)
        st.rr(bx - 70, by - 38, bx + 70, by + 12, 14, (255, 150, 180, 255),
              OUTLINE, 4)
        for i in range(5):
            x = bx - 56 + i * 28
            st.el(x - 11, by - 52, x + 11, by - 30, (255, 240, 250, 255),
                  OUTLINE, 3)
        st.el(bx - 13, by - 84, bx + 13, by - 58, RED, OUTLINE, 3)
        st.line([(bx, by - 84), (bx + 10, by - 100)], (46, 140, 80, 255), 5)
        st.star(bx - 118, by - 40, 16)
        st.star(bx + 118, by - 30, 14)
    else:  # road: xe chay duong sao ve dich
        ry = cy + 52 * scale
        st.poly([(cx - w * 0.40, ry + 34), (cx - 40, ry - 26),
                 (cx + w * 0.40, ry - 26), (cx + w * 0.44, ry + 34)],
                (70, 80, 150, 255), outline=None)
        for i in range(4):
            x = cx - w * 0.32 + ((t * 130 + i * 74) % (w * 0.66))
            st.line([(x, ry + 6), (x + 34, ry + 6)], (255, 240, 200, 255), 7)
        ev(st, cx - 30 + math.sin(t * 2.6) * 14, ry + 26, s=0.42 * scale,
           t=t, eye=0.12, battery=0.85, sleep_bob=0.6)
        # co dich caro
        fx = cx + w * 0.33
        st.line([(fx, ry - 96), (fx, ry + 30)], (90, 100, 120, 255), 8)
        for r in range(3):
            for c in range(4):
                st.rr(fx + c * 17, ry - 96 + r * 17, fx + (c + 1) * 17,
                      ry - 96 + (r + 1) * 17, 2,
                      (30, 34, 48, 255) if (r + c) % 2 else (255, 255, 255, 255),
                      OUTLINE, 2)
        st.star(cx - w * 0.34, cy - 52, 15)
        st.star(cx + 10, cy - 66, 13)


def charge_sign(st, cx, cy, t):
    """Bien tram sac bang loi ru."""
    st.rr(cx - 190, cy - 64, cx + 190, cy + 64, 22, (16, 20, 44, 255),
          (120, 230, 200, 255), 5)
    st.text(cx, cy - 28, "TRẠM SẠC", 40, (160, 255, 225, 255))
    st.text(cx, cy + 26, "BẰNG LỜI RU ♪", 40, (255, 240, 205, 255))
    st.star(cx - 158, cy, 20)
    st.star(cx + 158, cy, 20)
    st.sparkles(cx, cy, t, n=6, rad=210, col=(160, 255, 225, 255))


def mini_bed_ev(st, cx, gy, t, battery=0.7, seed=0):
    bed_back(st, cx, gy, 300)
    ev(st, cx + 16, gy - 58, s=0.62, t=t + seed, eye=0.08, battery=battery,
       sleep_bob=1.0)
    bed_front(st, cx, gy, 300, t + seed)
    zzz(st, cx + 96, gy - 300, t + seed, n=2)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.04), (366, 662, 1.07))
CAM[9] = ((360, 690, 1.01), (366, 682, 1.06))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    kind = "sanh" if sn <= 12 else ("bai_dem" if sn == 13 else "bai_sang")
    st = Stage(_bg(kind))
    twinkles(st, t, n=8, seed=sn, y0=260, y1=700)

    if sn == 1:
        # Xe dien ngap dai, pin sang day, Tu tron mat
        yawn_k = seg(lt, 0.2, 1.1) * (1 - seg(lt, 2.0, 2.9))
        ev(st, 452, gy + 30, s=1.06, t=t, eye=0.85 - yawn_k * 0.55,
           battery=lerp(0.55, 1.0, seg(lt, 0.8, 2.2)), yawn=yawn_k)
        st.sparkles(452, gy - 300, t, n=8, rad=120)
        st.tu(188, gy - abs(math.sin(t * 6)) * 10, 460, expr="ngac",
              pose=talk(t, "point_up", "wide"), blink=blink_at(t), look=0.8)
        st.bubble(292, 556, "Ơ? ĐẦY PIN KÌA!", 33, tail=(214, gy - 500))
        st.badge(360, 462, "XE NGÁP RỒI ĐẦY PIN?!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Chu khach san chi bien tram sac + giuong xe
        charge_sign(st, 438, 578, t)
        mini_bed_ev(st, 462, gy + 52, t, battery=0.8, seed=2)
        st.person("tho", 168, gy, 438, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(634, gy - 56, 306, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "SẠC BẰNG LỜI RU!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na hat ru khe khe, xe lim dim pin nhich len
        bed_back(st, 462, gy + 44, 380)
        ev(st, 478, gy - 20, s=0.98, t=t, eye=lerp(0.8, 0.18, seg(lt, 1, 7)),
           battery=lerp(0.3, 0.72, seg(lt, 1.5, 9)), sleep_bob=0.7)
        bed_front(st, 462, gy + 44, 380, t)
        notes(st, 300, 700, t, n=5)
        st.person("na", 164, gy, 432, expr="tit",
                  pose=talk(t, "hug", "plead"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(626, gy - 40, 300, expr="tit", pose="plead",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "RU XE NGỦ LÀ SẠC PIN!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Doan xep xe vao giuong sac, tat den sanh
        mini_bed_ev(st, 186, gy + 30, t, battery=0.55, seed=1)
        mini_bed_ev(st, 534, gy + 30, t, battery=0.45, seed=4)
        notes(st, 360, 720, t, n=4, spread=200)
        st.tu(360, gy + 96 - abs(math.sin(t * 7.5)) * 8, 408, expr="tit",
              pose=talk(t, "wide", "point_up"), blink=blink_at(t), look=0.3,
              leg=leg * 0.6)
        st.bubble(360, 566, "ĐÊM NAY RU XE NGỦ!", 32, tail=(360, gy - 420))
        st.badge(360, 462, "XẾP XE VÀO GIƯỜNG SẠC!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap hat ru bai banh nuong, bong bong mo hinh banh
        bed_back(st, 470, gy + 44, 380)
        ev(st, 486, gy - 20, s=0.98, t=t, eye=0.1,
           battery=lerp(0.45, 0.88, seg(lt, 1, 9)), sleep_bob=1.0)
        bed_front(st, 470, gy + 44, 380, t)
        dream_bubble(st, 486, 620, t, kind="cake", scale=0.92)
        zzz(st, 596, gy - 330, t, n=2)
        notes(st, 250, 730, t, n=5, col=(255, 190, 130, 255))
        st.person("bap", 162, gy, 428, expr="tit",
                  pose=talk(t, "cheer", "hug"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(626, gy - 36, 298, expr="tit", pose="plead",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "MƠ BÁNH NƯỚNG, NO PIN!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Ca sanh ngu yen, rieng xe Tu mo den pha canh, pin khong nhich
        mini_bed_ev(st, 176, gy + 44, t, battery=0.9, seed=3)
        bed_back(st, 496, gy + 44, 370)
        ev(st, 512, gy - 20, s=0.98, t=t, eye=1.0, battery=0.1,
           beam=0.85 + 0.15 * math.sin(t * 3), shake=0.25, flip=-1)
        bed_front(st, 496, gy + 44, 370, t)
        st.person("na", 330, gy + 60, 372, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(118, gy - 96, 300, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.8)
        st.bubble(330, 576, "XE TÚ THỨC CANH!", 32, tail=(330, gy - 360))
        st.badge(360, 462, "PIN KHÔNG NHÍCH NỔI!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Tu nan ni, xe lac guong so mat trom
        bed_back(st, 470, gy + 44, 390)
        ev(st, 486, gy - 20, s=1.0, t=t, eye=1.0, battery=0.1, beam=0.55,
           shake=1.0, flip=-1)
        bed_front(st, 470, gy + 44, 390, t)
        # bong nghi: khoa + dau cham hoi
        st.el(560, 512, 676, 628, (255, 255, 255, 242), OUTLINE, 4)
        lock(st, 618, 580, 0.62, t)
        st.text(652, 528, "?", 44, RED, stroke=2)
        st.tu(176, gy, 448, expr="lo", pose=talk(t, "plead", "hug"),
              blink=blink_at(t), look=0.9)
        st.bubble(268, 566, "NGỦ ĐI XE ƠI!", 33, tail=(214, gy - 490))
        st.badge(360, 462, "XE SỢ MẤT TRỘM!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Chu khach san dua goi om hinh khoa, Tu nay y tuong
        st.person("tho", 164, gy, 440, expr="cuoi",
                  pose=talk(t, "hold", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        lock(st, 300 + math.sin(t * 3) * 6, 760 + bob, 1.05, t, soft=True)
        st.sparkles(300, 730, t, n=6, rad=96)
        bed_back(st, 528, gy + 52, 310)
        ev(st, 538, gy - 4, s=0.80, t=t, eye=0.95, battery=0.12, beam=0.4,
           shake=0.5)
        bed_front(st, 528, gy + 52, 310, t)
        st.tu(430, gy + 40, 384, expr="ngac", pose="point_up",
              blink=blink_at(t), look=-0.6)
        st.bubble(430, 560, "CÓ CÁCH RỒI!", 33, tail=(430, gy - 380))
        st.badge(360, 462, "GỐI ÔM HÌNH KHÓA!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Tu dat khoa vao long xe, xe om khoa lim dim
        k = seg(lt, 0.6, 4.2, "io")
        bed_back(st, 462, gy + 44, 390)
        ev(st, 478, gy - 20, s=1.0, t=t,
           eye=lerp(0.95, 0.16, seg(lt, 3.4, 8.6)),
           battery=lerp(0.12, 0.4, seg(lt, 4.5, 9.6)), hug=(k > 0.55),
           sleep_bob=seg(lt, 4, 9))
        bed_front(st, 462, gy + 44, 390, t)
        if k <= 0.55:  # khoa dang duoc dat vao
            lock(st, lerp(300, 522, k), lerp(700, gy - 188, k), 0.92, t,
                 soft=True)
        notes(st, 300, 740, t, n=4)
        st.person("na", 158, gy, 424, expr="tit",
                  pose=talk(t, "hug", "plead"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(626, gy - 30, 306, expr="tit", pose="plead",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "ÔM KHÓA NHƯ GẤU BÔNG!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Tu hat ru, xe ngu sau, bong bong mo duong ve dich
        bed_back(st, 462, gy + 44, 390)
        ev(st, 478, gy - 20, s=1.0, t=t, eye=0.08,
           battery=lerp(0.4, 0.75, seg(lt, 0.5, 9.5)), hug=True, sleep_bob=1.0)
        bed_front(st, 462, gy + 44, 390, t)
        dream_bubble(st, 478, 616, t, kind="road", scale=0.94)
        zzz(st, 606, gy - 340, t, n=3)
        notes(st, 240, 740, t, n=5)
        st.tu(168, gy, 440, expr="tit", pose=talk(t, "hug", "plead"),
              blink=blink_at(t), look=0.9)
        st.bubble(252, 572, "NGỦ NGOAN NHÉ XE!", 32, tail=(206, gy - 480))
        st.badge(360, 462, "XE MƠ ĐƯỜNG VỀ ĐÍCH!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Bap: xe mo ve dich, pin day nhanh
        bed_back(st, 470, gy + 44, 380)
        ev(st, 486, gy - 20, s=0.98, t=t, eye=0.08,
           battery=lerp(0.75, 0.97, seg(lt, 0.5, 8.5)), hug=True,
           sleep_bob=1.0)
        bed_front(st, 470, gy + 44, 380, t)
        dream_bubble(st, 486, 612, t, kind="road", scale=0.98)
        st.sparkles(486, gy - 170, t, n=7, rad=110)
        zzz(st, 610, gy - 340, t, n=2)
        st.person("bap", 162, gy, 428, expr="ngac",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(626, gy - 36, 298, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.8)
        st.bubble(250, 566, "PIN ĐẦY NHANH THẬT!", 31, tail=(196, gy - 470))
        st.badge(360, 462, "MƠ VỀ ĐÍCH, PIN ĐẦY VÙ VÙ!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Pin day xanh, ca sanh ngu yen, loi ru vang khap
        mini_bed_ev(st, 188, gy + 40, t, battery=1.0, seed=5)
        bed_back(st, 520, gy + 40, 360)
        ev(st, 534, gy - 16, s=0.94, t=t, eye=0.08, battery=1.0, hug=True,
           sleep_bob=1.0)
        bed_front(st, 520, gy + 40, 360, t)
        st.sparkles(534, gy - 190, t, n=8, rad=120)
        notes(st, 360, 700, t, n=6, spread=230)
        st.person("na", 360, gy + 92, 404, expr="tit",
              pose=talk(t, "hug", "cheer"), blink=blink_at(t, 0.3), look=0.2)
        st.tu(128, gy - 70, 300, expr="tit", pose="plead",
              blink=blink_at(t), look=0.8)
        st.badge(360, 462, "PIN ĐẦY RỒI!", 40, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Chu khach san tat den, chuc ngu ngon (bai xe dem)
        bed_back(st, 496, gy + 52, 370)
        ev(st, 512, gy - 4, s=0.96, t=t, eye=0.08, battery=1.0, hug=True,
           sleep_bob=1.0)
        bed_front(st, 496, gy + 52, 370, t)
        zzz(st, 626, gy - 330, t, n=3)
        st.person("tho", 176, gy, 442, expr="tit",
              pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t, 0.3),
              look=0.9)
        st.tu(356, gy + 56, 372, expr="tit", pose="wave_a",
              blink=blink_at(t), look=-0.4)
        st.bubble(262, 566, "NGỦ NGON NHÉ!", 33, tail=(212, gy - 480))
        st.badge(360, 462, "CHÚC XE MƠ ĐẸP!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Sang roi pin day, xe Tu van om khoa ngu ngon
        bed_back(st, 486, gy + 52, 380)
        ev(st, 502, gy - 4, s=0.98, t=t, eye=0.08, battery=1.0, hug=True,
           sleep_bob=1.0)
        bed_front(st, 486, gy + 52, 380, t)
        zzz(st, 620, gy - 330, t, n=3, col=(90, 120, 200, 255))
        st.tu(176, gy - abs(math.sin(t * 7.5)) * 9, 452, expr="cuoi",
              pose=talk(t, "cheer", "point_up"), blink=blink_at(t), look=0.8,
              leg=leg * 0.7)
        st.bubble(272, 562, "LÊN ĐƯỜNG THÔI!", 33, tail=(212, gy - 490))
        st.badge(360, 462, "SÁNG RỒI, PIN ĐẦY!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Xe ngay kho kho om khoa, pin day sang ruc
        bed_back(st, 462, gy + 52, 400)
        snore_k = 0.5 + 0.5 * math.sin(t * 2.6)
        ev(st, 478, gy - 4, s=1.02, t=t, eye=0.06, battery=1.0, hug=True,
           sleep_bob=1.4)
        bed_front(st, 462, gy + 52, 400, t)
        zzz(st, 612, gy - 340, t, n=3, col=(90, 120, 200, 255))
        st.text(612, 620 - snore_k * 16, "khò khò…", 34, (70, 90, 160, 255),
                stroke=2)
        st.sparkles(478, gy - 180, t, n=7, rad=116)
        st.person("bap", 162, gy, 430, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(626, gy - 30, 304, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.bubble(252, 566, "NÓ NGỦ SAY QUÁ!", 33, tail=(196, gy - 470))
        st.badge(360, 462, "XE NGÁY KHÒ KHÒ!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Na xuyt, Tu go nhe yen xe, xe he den pha, mo sap ve dich
        bed_back(st, 486, gy + 52, 380)
        peek_k = seg(lt, 2.6, 3.6) * (1 - seg(lt, 6.4, 7.6))
        ev(st, 502, gy - 4, s=0.98, t=t, eye=0.08, battery=1.0, hug=True,
           sleep_bob=1.0, peek=peek_k * 0.75)
        bed_front(st, 486, gy + 52, 380, t)
        dream_bubble(st, 502, 612, t, kind="road", scale=0.9)
        zzz(st, 622, gy - 330, t, n=2, col=(90, 120, 200, 255))
        st.person("na", 158, gy, 430, expr="lo",
                  pose=talk(t, "plead", "hug"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(330, gy + 62, 384, expr="lo", pose="push",
              blink=blink_at(t), look=0.9)
        st.bubble(238, 566, "SUỴT… NHẸ THÔI!", 32, tail=(190, gy - 470))
        st.badge(360, 462, "ĐANG MƠ ĐOẠN HAY NHẤT!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Tu goi day, xe lac guong om khoa chat hon ngu tiep
        bed_back(st, 470, gy + 52, 390)
        shake_k = seg(lt, 2.2, 3.0) * (1 - seg(lt, 4.6, 5.8))
        ev(st, 486, gy - 4, s=1.0, t=t, eye=0.07, battery=1.0, hug=True,
           sleep_bob=1.2, shake=shake_k)
        bed_front(st, 470, gy + 52, 390, t)
        zzz(st, 614, gy - 340, t, n=3, col=(90, 120, 200, 255))
        st.heart(486, 600 - abs(math.sin(t * 3.2)) * 18, 24)
        st.tu(172, gy, 450, expr="lo", pose=talk(t, "plead", "wide"),
              blink=blink_at(t), look=0.9)
        st.bubble(266, 562, "DẬY ĐI XE ƠI!", 33, tail=(208, gy - 490))
        st.badge(360, 462, "ÔM KHÓA NGỦ TIẾP!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        # Ca doan cuoi ngoi cho, Bap an sang, xe ngu not giac mo
        bed_back(st, 548, gy + 56, 330)
        ev(st, 560, gy, s=0.88, t=t, eye=0.07, battery=1.0, hug=True,
           sleep_bob=1.2)
        bed_front(st, 548, gy + 56, 330, t)
        dream_bubble(st, 548, 596, t, kind="road", scale=0.78)
        zzz(st, 640, gy - 320, t, n=2, col=(90, 120, 200, 255))
        st.person("tho", 122, gy - 16, 364, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=0.9)
        st.person("bap", 272, gy + 52, 384, expr="tit",
                  pose=talk(t, "eat", "hug"), blink=blink_at(t, 0.6), look=0.7)
        # banh sang tren tay Bap
        st.rr(286, gy - 252 + bob, 372, gy - 210 + bob, 14,
              (255, 190, 110, 255), OUTLINE, 4)
        st.el(314, gy - 276 + bob, 344, gy - 246 + bob, RED, OUTLINE, 3)
        st.tu(432, gy + 84, 348, expr="tit", pose=talk(t, "cheer", "wave_a"),
              blink=blink_at(t), look=0.6)
        st.badge(330, 462, "XE XIN NGỦ THÊM!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.2:
            st.badge(360, 542, "XE CỘ HOẠT HÌNH • XE35", 34, RED,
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
    txt = "XE35 • TRẠM SẠC BẰNG LỜI RU"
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
NIGHT_KEYS = [(0, 0.85), (23, 0.9), (43, 1.0), (73, 0.9), (93, 0.85),
              (113, 0.8), (122, 0.55), (140, 0.3), (158, 0.22), (167, 0.2)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(35)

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
        elif kind == "box":   # hop nhac ru
            sig = np.sin(ph) + 0.30 * np.sin(3 * ph) + 0.10 * np.sin(5 * ph)
            decay = decay or dur * 0.42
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

    def yawn(t0, gain=0.20, pan=0.25):
        """Tieng ngap xe dien: hoi tho xuong tram + rung nhe."""
        add(noise(0.85, gain * 0.75, sweep=(8, 30), decay=0.6), t0, pan=pan)
        add(tone(420, 190, 0.8, gain * 0.8, "sine", decay=0.55), t0 + 0.05,
            pan=pan)
        add(tone(840, 380, 0.7, gain * 0.3, "sine", decay=0.5), t0 + 0.08,
            pan=pan)

    # giai dieu ru tu sang (hop nhac), khong phai giong nguoi
    LULLABY = [659, 784, 1047, 988, 880, 784, 659, 587,
               659, 784, 880, 784, 659, 587, 523, 0,
               587, 659, 784, 880, 988, 880, 784, 659,
               587, 523, 587, 659, 523, 0, 0, 0]

    def lullaby(t0, gain=0.11, notes_n=16, gap=0.52):
        for i in range(notes_n):
            f = LULLABY[i % len(LULLABY)]
            if f:
                add(tone(f, f, 0.9, gain, "box", decay=0.38), t0 + i * gap,
                    pan=math.sin(i * 0.7) * 0.25)

    def charge_beep(t0, count=4, gain=0.10, up=True):
        """Bip sac pin: cao dan khi pin len, bip dai khi day."""
        for i in range(count):
            f = 880 + i * 180 if up else 1420 - i * 180
            add(tone(f, f, 0.14, gain, "square", decay=0.09), t0 + i * 0.42,
                pan=0.25)

    def full_chime(t0, gain=0.13):
        for i, f in enumerate([1047, 1319, 1568, 2093]):
            add(tone(f, f, 0.55, gain, "box", decay=0.34), t0 + i * 0.14)

    def snore(t0, count=4, gain=0.16, gap=1.5):
        for i in range(count):
            add(noise(0.55, gain * 0.8, sweep=(36, 14), decay=0.4),
                t0 + i * gap, pan=0.3)
            add(tone(120, 82, 0.5, gain * 0.9, "sine", decay=0.36),
                t0 + i * gap, pan=0.3)
            add(noise(0.4, gain * 0.45, sweep=(14, 34), decay=0.3),
                t0 + i * gap + 0.62, pan=0.3)

    def pop(t0, gain=0.22, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def sparkle(t0, gain=0.10):
        for i, f in enumerate([1568, 2093, 2637, 2093]):
            add(tone(f, f, 0.34, gain, "box", decay=0.22), t0 + i * 0.11)

    def mirror_shake(t0, gain=0.12):
        for i in range(6):
            add(tone(1180 + (i % 2) * 240, 1180 + (i % 2) * 240, 0.09,
                     gain, "square", decay=0.05), t0 + i * 0.16, pan=0.3)
            add(noise(0.06, gain * 0.5, lp=10, decay=0.03), t0 + i * 0.16,
                pan=0.3)

    def beam_hum(t0, dur=3.0, gain=0.07):
        add(tone(196, 196, dur, gain, "sine"), t0, pan=0.3)
        add(tone(392, 392, dur, gain * 0.5, "sine"), t0, pan=0.3)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def bird(t0, gain=0.05, pan=-0.4):
        for i in range(3):
            f = 2400 + (i % 2) * 420
            add(tone(f, f * 1.25, 0.13, gain, "sine", decay=0.08),
                t0 + i * 0.2, pan=pan)

    def cricket(t0, gain=0.035, pan=0.5):
        for i in range(5):
            add(tone(4200, 4200, 0.05, gain, "sine", decay=0.03),
                t0 + i * 0.11, pan=pan)

    def tap(t0, count=3, gain=0.16):
        for i in range(count):
            add(noise(0.07, gain, lp=16, decay=0.04), t0 + i * 0.55, pan=0.2)
            add(tone(300, 180, 0.1, gain * 0.8, "sine", decay=0.05),
                t0 + i * 0.55, pan=0.2)

    # ---------- nhac nen ke thua NHAC-035 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-035*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (53, 0.9), (73, 0.94),
                     (93, 0.96), (113, 0.94), (131, 1.0), (149, 0.98),
                     (167, 0.92)]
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

    # ---------- nen dem sao: hum tram + de keu, sang thi chim hot
    tt = np.arange(n) / SR
    n_env = np.array([track(float(x), NIGHT_KEYS) for x in tt[::441]])
    n_env = np.interp(tt, tt[::441], n_env)
    swell = 0.75 + 0.25 * np.sin(2 * np.pi * tt / 6.3) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(48) / 48, mode="same") * math.sqrt(48)
        mix[:, ch] += lp * 0.042 * n_env * swell
    for ct in range(4, 122, 6):
        cricket(ct + (ct % 3) * 0.8, gain=0.03, pan=-0.5 + (ct % 4) * 0.33)
    for bt in range(124, 164, 5):
        bird(bt + (bt % 3) * 0.6, gain=0.045, pan=-0.5 + (bt % 4) * 0.33)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-137*.wav", 0.3, 0.9)      # mo man xe ngap day pin
    asset_at("assets/sfx/SFX-138*.wav", 3.4, 0.85)     # luat sac bang loi ru
    asset_at("assets/sfx/SFX-139*.wav", 43.4, 0.85)    # rac roi xe thuc canh
    asset_at("assets/sfx/SFX-140*.wav", 158.4, 0.9)    # chot xe xin ngu them

    # ---------- SFX synth theo canh
    yawn(0.45, 0.22)                                   # 1 xe ngap
    charge_beep(1.5, 3, 0.10)
    full_chime(2.3, 0.12)
    sparkle(3.6, 0.10)                                 # 2 bien tram sac
    lullaby(5.4, 0.09, notes_n=12)
    snore(8.6, 2, 0.10, gap=1.6)
    lullaby(13.6, 0.12, notes_n=16)                    # 3 Na hat ru
    charge_beep(17.6, 4, 0.09)
    snore(20.2, 2, 0.11, gap=1.6)
    pop(23.6, 0.16, pan=-0.3)                          # 4 xep xe vao giuong
    pop(24.8, 0.16, pan=0.3)
    lullaby(26.0, 0.10, notes_n=12)
    snore(30.0, 2, 0.11, gap=1.7)
    lullaby(33.6, 0.11, notes_n=16)                    # 5 Bap ru bai banh
    sparkle(37.4, 0.10)
    charge_beep(39.6, 4, 0.09)
    snore(41.2, 1, 0.12)
    beam_hum(43.6, 4.5, 0.07)                          # 6 den pha canh chung
    mirror_shake(45.4, 0.09)
    charge_beep(48.6, 2, 0.08, up=False)
    snore(50.4, 2, 0.09, gap=1.7)
    mirror_shake(53.6, 0.13)                           # 7 xe lac guong so trom
    beam_hum(54.6, 3.4, 0.06)
    pop(57.6, 0.15, pan=0.3)
    sparkle(63.6, 0.11)                                # 8 goi om hinh khoa
    pop(65.4, 0.18, pan=-0.2)
    arp(67.6, [659, 784, 988, 1319], 0.13, 0.11)       # y tuong nay ra
    pop(73.8, 0.16, pan=0.2)                           # 9 dat khoa vao long xe
    lullaby(75.0, 0.10, notes_n=14)
    charge_beep(79.6, 3, 0.09)
    snore(81.2, 1, 0.12)
    lullaby(83.6, 0.12, notes_n=16)                    # 10 Tu hat ru
    sparkle(88.4, 0.10)
    charge_beep(90.6, 3, 0.09)
    snore(91.6, 1, 0.12)
    sparkle(93.6, 0.11)                                # 11 mo ve dich
    charge_beep(95.6, 5, 0.10)
    full_chime(100.6, 0.13)
    snore(101.6, 1, 0.11)
    full_chime(103.6, 0.14)                            # 12 pin day
    lullaby(105.6, 0.10, notes_n=12)
    snore(110.6, 1, 0.11)
    lullaby(113.6, 0.09, notes_n=12)                   # 13 chuc ngu ngon
    snore(118.6, 2, 0.11, gap=1.7)
    arp(122.6, [523, 659, 784, 1047], 0.14, 0.11)      # 14 troi sang
    bird(124.4, 0.06, pan=-0.3)
    snore(126.6, 2, 0.13, gap=1.8)
    snore(131.6, 4, 0.17, gap=1.9)                     # 15 ngay kho kho
    sparkle(136.6, 0.09)
    tap(140.8, 3, 0.15)                                # 16 go nhe yen xe
    pop(143.4, 0.14, pan=0.3)
    snore(145.6, 2, 0.12, gap=1.8)
    mirror_shake(151.4, 0.11)                          # 17 lac guong ngu tiep
    snore(153.6, 2, 0.14, gap=1.8)
    cheer(158.8, 7, 0.11)                              # 18 ca doan cuoi cho xe
    snore(160.6, 2, 0.12, gap=1.9)
    arp(163.6, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    st = Stage(_bg("sanh"))
    twinkles(st, 1.6, n=10, seed=35, y0=300, y1=720)
    bed_back(st, 478, 1130, 420)
    ev(st, 496, 1064, s=1.06, t=1.6, eye=0.08, battery=1.0, hug=True,
       sleep_bob=1.0)
    bed_front(st, 478, 1130, 420, 1.6)
    dream_bubble(st, 508, 648, 1.6, kind="road", scale=0.80)
    zzz(st, 630, 830, 1.6, n=3)
    notes(st, 300, 880, 1.6, n=4)
    st.tu(172, 1112, 500, expr="ngac", pose="cheer", blink=0, look=0.8)
    st.sparkles(172, 560, 1.6, n=8, rad=96)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("TRẠM SẠC", (255, 214, 64)),
                                    ("BẰNG LỜI RU!", (255, 255, 255)),
                                    ("XE NGỦ MƠ ĐẦY PIN", (140, 240, 200)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE35", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "ÔM KHÓA NGỦ SAY, PIN ĐẦY!"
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
    src = os.path.join(ROOT, "seo", "XE35.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE35"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE35.mp4", "srt": "XE35.srt",
                    "thumbnail": "XE35.jpg", "seo_json": "XE35-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE35.json",
                    "engine": "engine/render_xe35.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108,
             117.5, 126.5, 135.5, 144.5, 153.5, 162.5]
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
