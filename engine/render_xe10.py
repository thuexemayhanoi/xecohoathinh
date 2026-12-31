"""Render tron tap XE10 "Chia khoa chon khach" (172s, 18 canh, kich-ban/XE10.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE07).
Gag: chia khoa tu ruc vao tui ba cu -> chia chi theo nguoi tung cham soc xe
(ba che o cho xe vang moi hom mua) -> ba trao chia cho khach -> mua rao, ba mo
o lon, ca bai xe tu lan lai nup o ba. Camera zoom/pan that, phu de dot+SRT.
Am thanh: NHAC-010 loop + SFX synth (chia leng keng, bip, mua, lau xe, o bung)
+ SFX ke thua xe10 (SFX-037..040) + NCH-008 sting chot.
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
from tu import OUTLINE, draw_scooter
import chars
from render_xe01 import clamp, lerp, ease, seg, track
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

# Ba cu: ao ba ba tim man, toc bac (khung grey, khong ria), chubby nhe
chars.DESIGNS["ba"] = dict(top=(165, 70, 125, 255), top_sh=(132, 50, 98, 255),
                           pants=(74, 52, 84, 255), shoe=(90, 60, 40, 255),
                           hair="grey", chubby=1.06,
                           skin=(250, 205, 175, 255))
# Khach thue xe: ao xanh duong
chars.DESIGNS["khach"] = dict(top=(32, 116, 214, 255), top_sh=(22, 88, 168, 255),
                              pants=(52, 64, 96, 255), shoe=(240, 240, 240, 255),
                              hair="tuft_big", chubby=1.0,
                              skin=(255, 201, 163, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE10.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bà cụ": (255, 140, 190),
                 "Khách thuê xe": (110, 190, 255)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
PLUM = (165, 70, 125, 255)
RAINC = (120, 190, 245, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="bai", dark=0):
    key = ("bg10", kind, dark)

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

        def sky():
            top = (70, 95, 140) if dark else (104, 192, 248)
            bot = (130, 150, 180) if dark else (208, 242, 252)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
            if not dark:
                el(586, 36, 682, 132, (255, 224, 92, 255), OUTLINE, 4)
                el(604, 54, 664, 114, (255, 240, 160, 255))

        def ground(wet=False):
            base = (150, 155, 165) if wet else (198, 190, 175)
            d.rectangle([0, X(940), W, H], fill=base)
            d.rectangle([0, X(940), W, X(966)],
                        fill=(110, 120, 135) if wet else (150, 210, 140))
            for i in range(7):   # vach o do xe
                line([(i * 120 - 60, 966), (i * 120 - 140, 1280)],
                     (240, 240, 235, 220), 6)
            line([(0, 1080), (720, 1080)], (240, 240, 235, 160), 4)

        def sign_board(y0, title, sub):
            rr(70, y0, 650, y0 + 118, 24, TEAL, (255, 255, 255, 255), 5)
            rr(88, y0 + 16, 632, y0 + 102, 16, (255, 252, 244, 255))
            txt(360, y0 + 44, title, 50, (13, 128, 118, 255))
            txt(360, y0 + 86, sub, 24, (90, 70, 40, 255))

        def parked_row(y=940, n=4, scale=150):
            # hang xe do phia sau (bong don gian, mau khac nhau)
            cols = [(255, 205, 66), (110, 190, 255), (255, 140, 160),
                    (140, 220, 170), (200, 170, 255)]
            for i in range(n):
                cx = 95 + i * (560 / max(1, n - 1)) if n > 1 else 360
                col = cols[i % len(cols)] + (255,)
                el(cx - scale * 0.42, y - scale * 0.16,
                   cx - scale * 0.42 + scale * 0.30, y + scale * 0.14,
                   (36, 38, 46, 255), OUTLINE, 3)
                el(cx + scale * 0.16, y - scale * 0.16,
                   cx + scale * 0.16 + scale * 0.30, y + scale * 0.14,
                   (36, 38, 46, 255), OUTLINE, 3)
                rr(cx - scale * 0.46, y - scale * 0.52,
                   cx + scale * 0.30, y - scale * 0.14, 22, col, OUTLINE, 3)
                rr(cx - scale * 0.40, y - scale * 0.66,
                   cx + scale * 0.05, y - scale * 0.48, 14,
                   (44, 48, 62, 255), OUTLINE, 3)
                line([(cx + scale * 0.28, y - scale * 0.50),
                      (cx + scale * 0.38, y - scale * 0.78)], OUTLINE, 5)
                el(cx + scale * 0.30, y - scale * 0.92,
                   cx + scale * 0.48, y - scale * 0.74,
                   (190, 235, 245, 255), OUTLINE, 3)

        if kind == "bai":
            sky()
            rr(30, 300, 690, 940, 12, (255, 240, 205, 255), OUTLINE, 4)
            d.polygon([(X(10), X(306)), (X(360), X(200)), (X(710), X(306))],
                      fill=(176, 84, 62, 255), outline=OUTLINE)
            sign_board(330, "BÃI XE", "CHO THUÊ XE MÁY • XE SẴN SÀNG")
            # bang moc chia khoa ben trai
            rr(52, 520, 196, 720, 12, (170, 116, 76, 255), OUTLINE, 4)
            txt(124, 552, "CHÌA XE", 26)
            for i in range(3):
                for j in range(2):
                    hx, hy = 88 + i * 38, 592 + j * 58
                    el(hx - 8, hy - 8, hx + 8, hy + 8, GOLD, OUTLINE, 2)
                    line([(hx, hy + 6), (hx + 4, hy + 30)], GOLD, 5)
            for x0 in (250, 520):   # cua so
                rr(x0, 520, x0 + 130, 680, 12, (190, 235, 245, 255),
                   OUTLINE, 3)
                line([(x0 + 65, 520), (x0 + 65, 680)], OUTLINE, 3)
            rr(330, 720, 450, 940, 12, (120, 78, 52, 255), OUTLINE, 4)
            el(420, 838, 440, 858, GOLD, OUTLINE, 2)
            parked_row(946, 4, 140)
            ground(wet=bool(dark))
            return img.convert("RGBA")

        if kind == "mai":
            sky()
            rr(30, 430, 690, 940, 12, (250, 232, 205, 255), OUTLINE, 4)
            sign_board(300, "GÓC MÁI CHE", "BÃI XE • CHE MƯA CHE NẮNG")
            # mai hien soc
            for i in range(8):
                x0 = 30 + i * 82
                col = (255, 110, 160, 255) if i % 2 else (255, 252, 244, 255)
                d.polygon([(X(x0), X(438)), (X(x0 + 82), X(438)),
                           (X(x0 + 68), X(510)), (X(x0 + 14), X(510))],
                          fill=col, outline=OUTLINE)
            for px in (70, 636):   # cot mai
                rr(px, 500, px + 18, 940, 6, (120, 78, 52, 255), OUTLINE, 3)
            for x0 in (120, 470):
                rr(x0, 560, x0 + 140, 720, 12, (190, 235, 245, 255),
                   OUTLINE, 3)
                line([(x0 + 70, 560), (x0 + 70, 720)], OUTLINE, 3)
            parked_row(946, 4, 140)
            ground(wet=bool(dark))
            return img.convert("RGBA")

        # quay: quay bai xe + bang chia + cua
        sky()
        rr(30, 320, 690, 940, 12, (255, 240, 205, 255), OUTLINE, 4)
        d.polygon([(X(10), X(326)), (X(360), X(216)), (X(710), X(326))],
                  fill=(13, 148, 138, 255), outline=OUTLINE)
        sign_board(350, "QUẦY BÃI XE", "THUÊ XE • TRẢ XE • HỎI BÀ CỤ")
        rr(52, 540, 210, 760, 12, (170, 116, 76, 255), OUTLINE, 4)
        txt(131, 574, "CHÌA XE", 27)
        for i in range(3):
            for j in range(2):
                hx, hy = 92 + i * 40, 618 + j * 62
                el(hx - 8, hy - 8, hx + 8, hy + 8, GOLD, OUTLINE, 2)
                line([(hx, hy + 6), (hx + 4, hy + 32)], GOLD, 5)
        rr(520, 540, 660, 940, 12, (120, 78, 52, 255), OUTLINE, 4)
        rr(542, 572, 638, 700, 10, (190, 235, 245, 255), OUTLINE, 3)
        el(532, 756, 552, 776, GOLD, OUTLINE, 2)
        # quay le tan
        rr(252, 856, 478, 940, 12, (170, 116, 76, 255), OUTLINE, 4)
        rr(240, 832, 490, 862, 10, (196, 142, 92, 255), OUTLINE, 3)
        txt(365, 902, "QUẦY", 26)
        parked_row(946, 3, 130)
        ground(wet=bool(dark))
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def key_prop(st, x, y, ang=-0.6, s=64, t=0.0, glow=True, eye=True):
    """Chia khoa vang co mat (biet chon khach), rung nhe theo t."""
    ang = ang + math.sin(t * 9) * 0.06
    if glow:
        st.sparkles(x, y, t * 1.3, n=6, rad=s * 1.05)
    dx, dy = math.cos(ang), math.sin(ang)
    st.el(x - s * 0.36, y - s * 0.36, x + s * 0.36, y + s * 0.36,
          (255, 240, 190, 255), GOLD, 10)
    x1, y1 = x + dx * s * 1.3, y + dy * s * 1.3
    st.line([(x + dx * s * 0.3, y + dy * s * 0.3), (x1, y1)], GOLD, 12)
    st.line([(x + dx * s * 0.3, y + dy * s * 0.3), (x1, y1)],
            (255, 230, 140, 255), 5)
    for k in (0.88, 1.14):
        bx, by = x + dx * s * k, y + dy * s * k
        st.line([(bx, by), (bx - dy * s * 0.36, by + dx * s * 0.36)], GOLD, 9)
    if eye:   # mat nhin theo huong chia
        ex, ey = x + dx * s * 0.10, y + dy * s * 0.10 - s * 0.08
        st.el(ex - s * 0.13, ey - s * 0.15, ex + s * 0.13, ey + s * 0.15,
              (255, 255, 255, 255), OUTLINE, 3)
        st.el(ex + dx * s * 0.05 - 5, ey - 5, ex + dx * s * 0.05 + 5, ey + 5,
              (30, 32, 42, 255))


def ba(st, gx, gy, h=430, expr="cuoi", pose="hold", blink=0, look=0.0,
       leg=0.0, cane=True):
    """Ba cu: toc bac bui, kinh lao, tui ao (noi chia ruc), gay chong."""
    if cane:
        cx = gx + h * 0.36
        st.line([(cx, gy - h * 0.50), (cx + 6, gy - 4)],
                (120, 78, 52, 255), 9)
        st.arc(cx - 26, gy - h * 0.58, cx + 22, gy - h * 0.44, 180, 360,
               (120, 78, 52, 255), 8)
    # bui toc bac lech sau dinh dau (ve truoc de khong nhu guong tran)
    st.el(gx + h * 0.10, gy - h - 34, gx + h * 0.10 + 58, gy - h + 24,
          (205, 208, 218, 255), OUTLINE, 3)
    st.person("ba", gx, gy, h, expr=expr, pose=pose, blink=blink, look=look,
              leg=leg)
    # kinh lao
    ey = gy - h * 0.815
    for sgn in (-1, 1):
        ex = gx + sgn * h * 0.105
        st.el(ex - h * 0.072, ey - h * 0.072, ex + h * 0.072, ey + h * 0.072,
              (200, 240, 250, 36), OUTLINE, 4)
    st.line([(gx - h * 0.025, ey), (gx + h * 0.025, ey)], OUTLINE, 4)
    # tui ao truoc bung (ben phai man hinh)
    px, py = gx + h * 0.10, gy - h * 0.44
    st.rr(px - h * 0.11, py - h * 0.02, px + h * 0.11, py + h * 0.14, 12,
          (132, 50, 98, 255), OUTLINE, 3)
    st.line([(px - h * 0.11, py + h * 0.035), (px + h * 0.11, py + h * 0.035)],
            (255, 214, 64, 255), 4)
    return (px, py)   # mieng tui


def money(st, x, y, t=0.0, n=3):
    for i in range(n):
        a = -0.5 + i * 0.5 + math.sin(t * 6 + i) * 0.08
        bx, by = x + math.sin(a) * 46, y - math.cos(a) * 30
        st.rr(bx - 42, by - 24, bx + 42, by + 24, 8,
              (140, 220, 150, 255), OUTLINE, 3)
        st.el(bx - 15, by - 15, bx + 15, by + 15, (255, 240, 190, 255),
              OUTLINE, 2)
        st.text(bx, by, "$", 24, (30, 120, 60, 255))


def cloth_wipe(st, x, y, t=0.0, r=54):
    """Khan lau xe xoay tron + tia bong."""
    a = t * 7
    cx, cy = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.4
    st.el(cx - 40, cy - 30, cx + 40, cy + 30, (120, 210, 240, 255),
          OUTLINE, 3)
    st.arc(x - r, y - r * 0.7, x + r, y + r * 0.7, int(a * 57) % 360,
           int(a * 57) % 360 + 130, (255, 255, 255, 200), 6)
    st.sparkles(x, y, t, n=5, rad=r * 1.25, col=(255, 255, 255, 255))


def cake(st, cx, cy, w=120):
    st.el(cx - w / 2, cy + w * 0.16, cx + w / 2, cy + w * 0.40,
          (255, 255, 255, 255), OUTLINE, 3)
    st.rr(cx - w * 0.38, cy - w * 0.10, cx + w * 0.38, cy + w * 0.24, 12,
          (255, 240, 205, 255), OUTLINE, 3)
    st.rr(cx - w * 0.38, cy - w * 0.10, cx + w * 0.38, cy + w * 0.04, 10,
          (255, 150, 180, 255), outline=None)
    st.el(cx - 15, cy - w * 0.30, cx + 15, cy - w * 0.10, RED, OUTLINE, 2)
    st.line([(cx, cy - w * 0.30), (cx + 12, cy - w * 0.44)], TEAL, 5)


def umbrella_canopy(st, cx, cy, w=460, open_k=1.0, col=PLUM, t=0.0):
    """Tan o vom cong: cy = dinh o. open_k 0..1 bung dan."""
    k = clamp(open_k)
    ww = w * (0.25 + 0.75 * ease(k, "out"))
    hh = w * 0.30 * (0.45 + 0.55 * k)
    cy += math.sin(t * 3) * 4
    top, bot = [], []
    for j in range(37):
        u = -1 + 2 * j / 36
        top.append((cx + u * ww / 2, cy + hh * u * u))
        bot.append((cx + u * ww / 2,
                    cy + hh + 13 * abs(math.sin((u + 1) * 3 * math.pi))))
    st.poly(top + bot[::-1], col)
    # mui trang xen ke + nan o
    for i in range(6):
        u0, u1 = -1 + i / 3, -1 + (i + 1) / 3
        if i % 2 == 1:
            pts = [(cx, cy + 8)]
            for j in range(7):
                u = lerp(u0, u1, j / 6)
                pts.append((cx + u * ww / 2,
                            cy + hh + 13 * abs(math.sin((u + 1) * 3 * math.pi))))
            st.poly(pts, (255, 240, 245, 235), outline=None)
        x1 = cx + u1 * ww / 2
        st.line([(cx, cy + 8), (x1, cy + hh)], OUTLINE, 3)
    st.line([(cx, cy - 26), (cx, cy + 8)], OUTLINE, 7)
    st.el(cx - 10, cy - 38, cx + 10, cy - 18, GOLD, OUTLINE, 2)
    return cy + hh + 13


def umbrella_shaft(st, cx, top_y, bot_y):
    st.line([(cx, top_y), (cx, bot_y)], (90, 60, 40, 255), 9)
    st.arc(cx - 30, bot_y - 6, cx + 6, bot_y + 44, 0, 200,
           (90, 60, 40, 255), 8)


def rain(st, t, n=70, alpha=170, speed=620, seed=10):
    for i in range(n):
        x = ((i * 97 + seed * 131) % 780) - 30
        y = ((i * 173 + t * speed) % 1280)
        st.line([(x, y), (x - 14, y + 44)], RAINC[:3] + (alpha,), 4)


def puddles(st, t, n=5):
    for i in range(n):
        cx = 90 + i * 140 + (i % 2) * 30
        cy = 1075 + (i % 3) * 55
        st.el(cx - 62, cy - 13, cx + 62, cy + 13, (120, 190, 240, 190),
              (255, 255, 255, 160), 2)
        r = 8 + ((t * 2 + i * 0.37) % 1.0) * 26
        st.arc(cx - r, cy - r * 0.3, cx + r, cy + r * 0.3, 0, 360,
               (255, 255, 255, 200), 3)


def dark_clouds(st, t, n=4, grow=1.0):
    for i in range(n):
        cx = ((i * 210 + t * 16) % 860) - 70
        cy = 78 + (i % 2) * 52
        sc = (0.85 + (i % 3) * 0.18) * grow
        for (dx, dy, r) in [(-52, 10, 38), (0, -14, 50), (54, 10, 40),
                            (0, 16, 44)]:
            st.el(cx + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
                  cx + (dx + r) * sc, cy + (dy + r * 0.62) * sc,
                  (88, 100, 125, 238))


def tinted_scooter(st, gx, gy, length=220, tint=(110, 190, 255), wheel=0.6):
    img, a = cached(("scoot10", int(length), round(wheel % 6.28, 1)),
                    lambda: draw_scooter(int(length * S), wheel_angle=wheel))
    if tint:
        key = ("tint10", int(length), tint, round(wheel % 6.28, 1))

        def make():
            ov = Image.new("RGBA", img.size, tint + (0,))
            alpha = img.split()[3].point(lambda v: int(v * 0.42))
            ov.putalpha(alpha)
            out = img.copy()
            out.alpha_composite(ov)
            return out
        img = cached(key, make)
    st.shadow(gx, gy, length * 0.92)
    st.paste(img, a, gx, gy)


def hearts(st, cx, cy, t, n=4, rad=80):
    for i in range(n):
        k = ((t * 0.55 + i / n) % 1.0)
        x = cx + math.sin(i * 2.4 + t * 2) * rad * 0.6
        y = cy - k * 110
        st.heart(x, y, 15 + 9 * math.sin(k * math.pi),
                 (255, 90, 140, int(255 * (1 - k * 0.75))))


def sweat(st, cx, cy, t, n=5):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 3
        x, y = cx + math.cos(a) * 78, cy + math.sin(a) * 52 - abs(math.sin(t * 5 + i)) * 14
        st.poly([(x, y - 17), (x - 11, y + 8), (x + 11, y + 8)],
                (120, 200, 250, 255))
        st.el(x - 11, y - 2, x + 11, y + 16, (120, 200, 250, 255))


def scent(st, x0, y0, x1, y1, t):
    for i in range(3):
        pts = []
        for j in range(13):
            k = j / 12
            pts.append((lerp(x0, x1, k),
                        lerp(y0, y1, k) + math.sin(k * 9 - t * 6 + i * 2) * 15
                        + (i - 1) * 22))
        st.line(pts, (255, 170, 90, 190), 5)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.02), (360, 682, 1.08)) for i in range(1, 19)}
CAM[1] = ((360, 630, 1.12), (400, 620, 1.20))
CAM[10] = ((360, 660, 1.06), (360, 640, 1.14))
CAM[16] = ((360, 690, 1.04), (360, 670, 1.10))
CAM[18] = ((360, 690, 1.08), (360, 690, 1.01))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("bai"))
    elif sn <= 12:
        st = Stage(_bg("mai"))
    else:
        st = Stage(_bg("quay", dark=1 if sn >= 14 else 0))
    if sn in (1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13):
        st.clouds(t)
    if sn in (2, 5, 8, 11, 14):
        rain(st, t, n=26, alpha=110, speed=520)
    if sn >= 15:
        rain(st, t, n=80, alpha=175)
        puddles(st, t)
    if sn >= 14:
        dark_clouds(st, t, grow=1.0 + 0.15 * seg(lt, 0, 6))

    if sn == 1:
        # Chia nhay khoi moc, bay vao tui ba dang di qua
        bx = lerp(840, 545, seg(lt, 0, 2.0, "out"))
        st.scooter(360, gy + 40, length=325, wheel=0.6)
        pocket = ba(st, bx, gy - (abs(math.sin(t * 8)) * 10 if lt < 2 else 0),
                    405, expr="cuoi", pose="hold", blink=blink_at(t, 0.5),
                    look=-0.6, leg=leg if lt < 2 else 0)
        st.tu(185, gy + bob * 0.4, 425, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.9)
        k = seg(lt, 0.35, 2.3)
        kx = lerp(150, pocket[0], ease(k, "io"))
        ky = lerp(640, pocket[1] - 6, ease(k, "io")) \
            - math.sin(k * math.pi) * 190
        for i in range(4):   # vet sang theo chia
            kk = clamp(k - i * 0.07)
            tx = lerp(150, pocket[0], ease(kk, "io"))
            ty = lerp(640, pocket[1] - 6, ease(kk, "io")) \
                - math.sin(kk * math.pi) * 190
            st.el(tx - 9 + i * 2, ty - 9 + i * 2, tx + 9 - i * 2,
                  ty + 9 - i * 2, (255, 214, 64, 150 - i * 30))
        if k < 0.97:
            key_prop(st, kx, ky, ang=0.5, s=58, t=t)
        else:
            st.sparkles(pocket[0], pocket[1], t, n=7, rad=64)
            st.bubble(pocket[0] + 30, pocket[1] - 120, "LENG KENG!", 28,
                      tail=(pocket[0], pocket[1] - 30))
        st.badge(360, 500, "CHÌA KHÓA TỰ RÚC VÀO TÚI BÀ?!", 34, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        pocket = ba(st, 285, gy, 430, expr="ngac",
                    pose=talk(t, "hold", "point_up"), blink=blink_at(t, 0.5),
                    look=0.7)
        # chia trong tay ba rung rung muon o lai
        key_prop(st, 420, gy - 375 + math.sin(t * 10) * 7, ang=-0.4, s=62, t=t)
        st.rings(420, gy - 375, t, col=GOLD, r0=30)
        st.tu(565, gy, 405, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.9)
        st.badge(360, 500, "CÁI GÌ KÊU LENG KENG VẬY?!", 34, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        st.person("na", 185, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        pocket = ba(st, 600, gy, 385, expr="cuoi", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.8)
        st.scooter(400, gy + 42, length=350, wheel=0.6)
        st.rings(528, gy - 268, t, col=TEAL, r0=24)
        st.bubble(528, gy - 362, "BÍP!", 30, tail=(528, gy - 310))
        key_prop(st, pocket[0], pocket[1] - 26, ang=-1.2, s=44, t=t)
        hearts(st, 500, gy - 380, t, n=3, rad=60)
        st.badge(360, 500, "CHỈ THEO NGƯỜI TỪNG CHĂM XE!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        st.person("khach", 185, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.4),
                  look=0.9)
        money(st, 318, gy - 398 + math.sin(t * 5) * 8, t)
        st.tu(405, gy, 385, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.6)
        pocket = ba(st, 585, gy, 400, expr="cuoi", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.9)
        # chia lac qua lac lai tu choi tien
        shake = math.sin(t * 7) * 0.55
        key_prop(st, pocket[0] - 30, pocket[1] - 90, ang=-1.4 + shake,
                 s=56, t=t)
        st.line([(pocket[0] - 78, pocket[1] - 138),
                 (pocket[0] + 18, pocket[1] - 42)], RED, 10)
        st.line([(pocket[0] + 18, pocket[1] - 138),
                 (pocket[0] - 78, pocket[1] - 42)], RED, 10)
        st.badge(360, 500, "TRẢ GIÁ CAO... CHÌA LẮC ĐẦU!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        st.tu(215, gy + bob * 0.4, 430, expr="lo",
              pose=talk(t, "plead", "point"), blink=blink_at(t), look=0.9)
        hearts(st, 330, gy - 430, t, n=3, rad=55)
        pocket = ba(st, 530, gy, 425, expr="tit", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.7)
        # chia lo ra roi chui sau vao tui hon
        dive = seg(lt, 2.0, 7.5)
        ky = pocket[1] - lerp(58, 8, ease(dive, "io")) \
            + math.sin(t * 8) * 4
        key_prop(st, pocket[0], ky, ang=-1.5, s=52, t=t)
        st.rr(pocket[0] - 52, pocket[1] - 4, pocket[0] + 52,
              pocket[1] + 66, 12, (132, 50, 98, 255), OUTLINE, 3)
        st.badge(360, 500, "DỖ MÃI, CHÌA CÀNG RÚC SÂU!", 34, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        st.person("na", 172, gy, 420, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.person("khach", 508, gy, 415, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.4), look=-0.8)
        pocket = ba(st, 632, gy, 335, expr="tit", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.8)
        st.scooter(370, gy + 44, length=345, wheel=0.6)
        cloth_wipe(st, 492, gy - 262, t, r=50)     # lau guong
        cloth_wipe(st, 320, gy - 178, t + 2, r=44)  # danh bong yen
        key_prop(st, pocket[0], pocket[1] - 22, ang=-1.2, s=40, t=t)
        st.badge(360, 500, "THI CHĂM SÓC XE XEM AI XỨNG!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        st.person("khach", 560, gy, 430, expr="lo", pose="scratch",
                  blink=blink_at(t, 0.4), look=-0.7)
        sweat(st, 560, gy - 410, t)
        pocket = ba(st, 158, gy, 390, expr="cuoi", pose="hold",
                    blink=blink_at(t, 0.5), look=0.8)
        st.scooter(355, gy + 44, length=355, wheel=0.6)
        st.sparkles(360, gy - 195, t, n=9, rad=175,
                    col=(255, 255, 255, 255))
        peek = math.sin(clamp(lt / 9.0) * math.pi)   # lo ra roi ruc lai
        key_prop(st, pocket[0], pocket[1] - 14 - peek * 52, ang=-1.3,
                 s=48, t=t)
        st.badge(360, 500, "SẠCH NHẤT BÃI... VẪN KHÔNG THEO?", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        pocket = ba(st, 555, gy, 425, expr="tit",
                    pose=talk(t, "hold", "point"), blink=blink_at(t, 0.5),
                    look=-0.8)
        sniff = abs(math.sin(t * 6)) * 16
        st.person("bap", 310 + sniff * 0.6, gy - sniff * 0.3, 425,
                  expr="tit", pose="point", blink=blink_at(t, 0.6), look=0.9)
        scent(st, pocket[0] - 60, pocket[1] - 30, 420, gy - 350, t)
        if lt > 4.5:   # ba lay banh chia cho Bap
            cake(st, lerp(480, 432, seg(lt, 4.5, 6.5)), gy - 315, 118)
            hearts(st, 440, gy - 430, t, n=3, rad=55)
        st.tu(122, gy, 350, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9)
        st.badge(360, 500, "HAY CHÌA THÍCH MÙI BÁNH?", 35,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        st.tu(200, gy + bob * 0.4, 430, expr="cuoi",
              pose=talk(t, "point", "hold"), blink=blink_at(t), look=0.9)
        nod = abs(math.sin(t * 4.5)) * 10 if lt > 4 else 0
        pocket = ba(st, 595, gy + nod, 405,
                    expr="cuoi" if lt > 4 else "ngac", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.9)
        if lt <= 4:
            st.text(595, gy - 500 + math.sin(t * 4) * 8, "?", 58, RED,
                    stroke=3)
        else:
            hearts(st, 545, gy - 450, t, n=4, rad=70)
            st.rings(528, gy - 262, t, col=TEAL, r0=22)
        st.scooter(400, gy + 42, length=345, wheel=0.6)
        st.badge(360, 500, "BÀ QUEN XE VÀNG KIA KHÔNG?", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bong bong hoi tuong: ba che o cho xe vang trong mua
        st.rr(96, 505, 624, 875, 42, (235, 246, 255, 242), OUTLINE, 4)
        for (cx, cy, r) in [(170, 905, 26), (230, 945, 18), (560, 905, 22)]:
            st.el(cx - r, cy - r, cx + r, cy + r, (235, 246, 255, 242),
                  OUTLINE, 3)
        rain(st, t, n=34, alpha=150, speed=560, seed=4)
        umbrella_shaft(st, 300, 620, 810)
        ba(st, 258, 848, 305, expr="tit", pose="point_up",
           blink=blink_at(t, 0.5), look=0.8, cane=False)
        st.scooter(478, 852, length=300, wheel=0.6)
        umbrella_canopy(st, 392, 562, w=440, open_k=1.0, t=t)
        st.bubble(540, 640, "BÍP ♪", 30, tail=(525, 700))
        hearts(st, 470, 690, t, n=3, rad=60)
        st.tu(148, gy, 355, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        ba(st, 585, gy, 360, expr="tit", pose="hold",
           blink=blink_at(t, 0.5), look=-0.7)
        st.badge(360, 462, "MỖI HÔM MƯA, BÀ CHE Ô CHO XE", 32, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        st.person("na", 190, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        pocket = ba(st, 458, gy, 425, expr="tit", pose="hold",
                    blink=blink_at(t, 0.5), look=-0.6)
        # chia phat sang am ap trong tui
        glow_r = 66 + math.sin(t * 4) * 12
        st.el(pocket[0] - glow_r, pocket[1] - glow_r * 0.8,
              pocket[0] + glow_r, pocket[1] + glow_r * 0.8,
              (255, 214, 64, 90))
        key_prop(st, pocket[0], pocket[1] - 34, ang=-1.2, s=54, t=t)
        hearts(st, pocket[0], pocket[1] - 90, t, n=4, rad=70)
        st.person("khach", 618, gy, 345, expr="lo", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.8)
        st.badge(360, 500, "CHĂM THẬT LÒNG, KHÔNG PHẢI ĐỂ THI", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        st.tu(188, gy + bob * 0.4, 425, expr="cuoi",
              pose=talk(t, "plead", "point"), blink=blink_at(t), look=0.9)
        pocket = ba(st, 405, gy, 425, expr="tit", pose="point",
                    blink=blink_at(t, 0.5), look=0.8)
        # chia ngoan ngoan nam yen trong tay ba dua ra
        key_prop(st, 538, gy - 315 + math.sin(t * 2.5) * 4, ang=-0.3,
                 s=58, t=t)
        st.person("khach", 618, gy, 385, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.9)
        st.scooter(300, gy + 40, length=250, wheel=0.6)
        st.badge(360, 500, "BÀ TRAO CHÌA GIÚP CHÁU NHÉ!", 34, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        pocket = ba(st, 195, gy, 410, expr="tit", pose="point",
                    blink=blink_at(t, 0.5), look=0.9)
        bow = abs(math.sin(t * 3.5)) * 12
        st.person("khach", 512, gy + bow, 425, expr="tit", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.9)
        k = seg(lt, 0.6, 3.4)
        kx = lerp(330, 472, ease(k, "io"))
        ky = lerp(gy - 290, gy - 260, ease(k, "io")) \
            - math.sin(k * math.pi) * 70
        key_prop(st, kx, ky, ang=-0.3, s=58, t=t)
        st.scooter(355, gy + 40, length=285, wheel=0.6)
        if lt > 3.6:
            st.rings(478, gy - 262, t, col=TEAL, r0=26)
            st.bubble(478, gy - 362, "BÍP ♪", 30, tail=(478, gy - 316))
            hearts(st, 430, gy - 380, t, n=4, rad=80)
        st.tu(642, gy, 300, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 500, "CHÁU SẼ CHĂM XE NHƯ BÀ ĐÃ CHĂM", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        pocket = ba(st, 285, gy, 425, expr="lo",
                    pose=talk(t, "point_up", "hold"), blink=blink_at(t, 0.5),
                    look=0.6)
        st.person("khach", 515, gy, 410, expr="ngac", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.6)
        key_prop(st, 478, gy - 245, ang=-0.4, s=50, t=t)
        st.tu(628, gy, 345, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.5)
        # gio thoi la bay qua bai
        for i in range(7):
            lx = ((i * 160 + t * 260) % 820) - 50
            ly = 620 + (i % 3) * 90 + math.sin(t * 5 + i * 2) * 22
            st.el(lx - 18, ly - 10, lx + 18, ly + 10, (110, 200, 110, 230),
                  OUTLINE, 2)
        st.badge(360, 500, "ĐI CẨN THẬN, TRỜI SẮP MƯA!", 34, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        st.tu(118, gy, 345, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9)
        st.person("na", 245, gy, 415, expr="ngac",
                  pose=talk(t, "wide", "point_up"), blink=blink_at(t, 0.3),
                  look=0.8)
        st.person("khach", 615, gy, 410, expr="lo", pose="push",
                  blink=blink_at(t, 0.4), look=-0.9)
        st.scooter(465, gy + 42, length=330, wheel=0.6)
        # khach voi che xe bang ao mua
        st.poly([(360, gy - 345), (575, gy - 345), (605, gy - 180),
                 (335, gy - 180)], (64, 170, 220, 225))
        st.line([(360, gy - 345), (335, gy - 180)], (40, 130, 190, 255), 6)
        st.line([(575, gy - 345), (605, gy - 180)], (40, 130, 190, 255), 6)
        st.text(468, gy - 262, "ÁO MƯA", 32)
        st.badge(360, 500, "MƯA THẬT RỒI, ƯỚT HẾT MẤT!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Ba mo o lon, ca nhom chay lai nup
        run = seg(lt, 0.4, 3.6)
        umbrella_shaft(st, 400, 560, 880)
        st.tu(lerp(90, 272, ease(run, "out")), gy
              - (abs(math.sin(t * 9)) * 14 if lt < 3.6 else 0), 395,
              expr="ngac" if lt < 3.6 else "tit", pose="point",
              blink=blink_at(t), look=0.8, leg=leg if lt < 3.6 else 0)
        st.person("na", lerp(660, 522, ease(run, "out")), gy
                  - (abs(math.sin(t * 9 + 2)) * 14 if lt < 3.6 else 0), 390,
                  expr="tit", pose="hold", blink=blink_at(t, 0.3), look=-0.6,
                  leg=leg if lt < 3.6 else 0)
        st.person("bap", lerp(-60, 168, ease(run, "out")), gy
                  - (abs(math.sin(t * 9 + 4)) * 16 if lt < 3.6 else 0), 355,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6), look=0.8,
                  leg=leg if lt < 3.6 else 0)
        st.person("khach", lerp(820, 616, ease(run, "out")), gy
                  - (abs(math.sin(t * 9 + 1)) * 14 if lt < 3.6 else 0), 390,
                  expr="tit", pose="hold", blink=blink_at(t, 0.4), look=-0.7,
                  leg=leg if lt < 3.6 else 0)
        pocket = ba(st, 400, gy, 415, expr="tit", pose="point_up",
                    blink=blink_at(t, 0.5), look=0.0, cane=False)
        umbrella_canopy(st, 400, 500, w=620, open_k=seg(lt, 0, 1.6), t=t)
        st.badge(360, 392, "CHẠY LẠI NÚP VỚI BÀ ĐI!", 36, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        umbrella_shaft(st, 360, 540, 870)
        st.tu(238, gy, 390, expr="tit", pose="cheer",
              blink=blink_at(t), look=0.5)
        st.person("na", 482, gy, 380, expr="tit", pose="hold",
                  blink=blink_at(t, 0.3), look=-0.5)
        st.person("bap", 142, gy, 340, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=0.7)
        st.person("khach", 582, gy, 380, expr="tit", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.6)
        pocket = ba(st, 360, gy, 415, expr="tit", pose="point_up",
                    blink=blink_at(t, 0.5), look=0.0, cane=False)
        umbrella_canopy(st, 360, 478, w=660, open_k=1.0, t=t)
        # tung chiec xe tu lan lai gan o (slow-motion nhe)
        tints = [(110, 190, 255), (255, 140, 160), (140, 220, 170), None]
        for i in range(4):
            k = seg(lt, 0.8 + i * 1.1, 7.5 + i * 0.6)
            side = -1 if i % 2 == 0 else 1
            x = lerp(360 + side * 520, 360 + side * (225 + (i // 2) * 55),
                     ease(k, "io"))
            tinted_scooter(st, x, gy + 58 + (i // 2) * 44, length=248,
                           tint=tints[i], wheel=t * 2.2 + i)
        st.badge(360, 380, "Ô BÀ CHE CẢ NGƯỜI LẪN XE!", 35, PLUM,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        umbrella_shaft(st, 360, 530, 860)
        st.tu(240, gy - 30, 380, expr="tit", pose="cheer",
              blink=blink_at(t), look=0.5)
        st.person("na", 478, gy - 30, 370, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.5)
        st.person("bap", 148, gy - 24, 335, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=0.7)
        st.person("khach", 572, gy - 30, 370, expr="tit", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.6)
        pocket = ba(st, 360, gy - 30, 400, expr="tit", pose="point_up",
                    blink=blink_at(t, 0.5), look=0.0, cane=False)
        key_prop(st, 540, gy - 270, ang=-0.4, s=46, t=t)
        umbrella_canopy(st, 360, 466, w=680, open_k=1.0, t=t)
        # hang chuc xe xep vong quanh o, keu bip cam on
        tints = [(110, 190, 255), (255, 140, 160), (140, 220, 170), None,
                 (200, 170, 255), (255, 190, 110)]
        for i in range(6):
            k = seg(lt, 0.2 + i * 0.55, 4.6 + i * 0.55)
            side = -1 if i % 2 == 0 else 1
            row = i // 2
            x = lerp(360 + side * 560, 360 + side * (218 + row * 50),
                     ease(k, "io"))
            tinted_scooter(st, x, gy + 56 + row * 46, length=252 - row * 16,
                           tint=tints[i], wheel=t * 1.6 + i * 1.3)
        for i, (bx, by) in enumerate([(128, 760), (592, 760), (180, 880),
                                      (548, 880)]):
            if lt > 2.4 + i * 0.8:
                st.bubble(bx, by + math.sin(t * 4 + i * 2) * 7, "BÍP ♪",
                          27, tail=(bx, by + 46))
        hearts(st, 360, 640, t, n=5, rad=130)
        st.badge(360, 368, "CẢ BÃI XE NÚP Ô BÀ HẾT RỒI!", 34, RED,
                 pop=seg(lt, 0.3, 1.0, "back"))
        if lt > 5.6:
            st.badge(360, 452, "XE CỘ HOẠT HÌNH • XE10", 34, RED,
                     pop=seg(lt, 5.8, 6.5, "back"))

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
    txt = "XE10 • CHÌA KHÓA CHỌN KHÁCH"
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
    rng = np.random.default_rng(10)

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

    def jingle(t0, count=5, gain=0.13, pan=0.0):
        """Chia khoa leng keng."""
        for i in range(count):
            f = [2637, 3136, 2349, 3520, 2794][i % 5]
            add(tone(f, f, 0.28, gain, "sine", decay=0.11),
                t0 + i * 0.11, pan=pan)

    def bip(t0, count=2, pan=0.0, gain=0.13):
        for i in range(count):
            add(tone(2093, 2093, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def pop(t0, gain=0.30, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def rain_sfx(t0, dur, gain=0.10):
        sig = noise(dur, gain, lp=6)
        # hat mua lap bop nhe
        for i in range(int(dur * 7)):
            add(noise(0.05, gain * 0.55, lp=3, decay=0.03),
                t0 + i / 7 + rng.random() * 0.08,
                pan=float(rng.uniform(-0.7, 0.7)))
        add(sig, t0)

    def wipe(t0, dur=2.6):
        for i in range(7):
            add(noise(0.22, 0.11, sweep=(4, 14), decay=0.14),
                t0 + i * dur / 7, pan=-0.3 + (i % 3) * 0.3)
            add(tone(1400 + i * 160, 1900 + i * 160, 0.18, 0.045, "sine",
                     decay=0.10), t0 + i * dur / 7)

    def sniff(t0, count=3):
        for i in range(count):
            add(noise(0.20, 0.15, sweep=(16, 4), decay=0.13),
                t0 + i * 0.42, pan=-0.2)

    def munch(t0, count=3):
        for i in range(count):
            add(noise(0.10, 0.17, lp=10, decay=0.06), t0 + i * 0.34, pan=-0.3)
            add(tone(240, 130, 0.12, 0.12, "sine", decay=0.06),
                t0 + i * 0.34, pan=-0.3)

    def whoosh(t0, dur=0.7, gain=0.20):
        add(noise(dur, gain, sweep=(18, 3), decay=dur * 0.75), t0)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    def roll(t0, dur=3.0, pan=0.0):
        steps = int(dur / 0.30)
        for i in range(steps):
            add(tone(120, 75, 0.13, 0.15, "sine", decay=0.08),
                t0 + i * 0.30, pan=pan)
            add(noise(0.08, 0.07, lp=12, decay=0.05), t0 + i * 0.30, pan=pan)

    # ---------- nhac nen ke thua NHAC-010 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-010*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.9), (43, 0.95), (63, 1.0), (83, 1.0),
                     (103, 1.05), (123, 0.95), (133, 0.9), (143, 1.0),
                     (163, 1.05), (172, 0.9)]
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

    asset_at("assets/sfx/SFX-037*.wav", 0.3, 0.9)      # mo man o ba cu
    asset_at("assets/sfx/SFX-038*.wav", 13.4, 0.85)    # luat chia chon khach
    asset_at("assets/sfx/SFX-039*.wav", 133.4, 0.85)   # mua rao leo thang
    asset_at("assets/sfx/SFX-040*.wav", 163.4, 0.9)    # chot ca bai nup o
    asset_at("assets/nhac-chuyen/NCH-008*.wav", 160.8, 0.65)

    # ---------- SFX synth theo canh
    jingle(0.45, 6, pan=0.3)                           # 1 chia bay vao tui
    whoosh(0.5, 0.9, 0.14)
    pop(2.45, 0.24, pan=0.4)
    jingle(3.4, 5, pan=-0.2)                           # 2 leng keng trong tui
    pop(6.2, 0.20)
    arp(9.4, [523, 659, 784], 0.14, 0.09)
    bip(14.0, 2, pan=0.4)                              # 3 guong huong ve ba
    jingle(17.4, 4, pan=0.5)
    arp(20.4, [659, 784, 988], 0.13, 0.10)
    for i in range(4):                                 # 4 tien xoe + chia lac
        add(noise(0.16, 0.12, lp=4, decay=0.09), 23.6 + i * 0.5, pan=-0.4)
    jingle(25.2, 7, pan=0.4)
    sad(29.4)
    arp(34.2, [392, 523, 659], 0.16, 0.10)             # 5 do chia
    jingle(37.4, 4, pan=0.3)
    pop(40.6, 0.18, pan=0.4)                           # chia ruc sau
    wipe(43.6, 4.2)                                    # 6 thi lau xe
    ting(48.6, 0.15, 2093, pan=0.3)
    jingle(50.4, 4, pan=0.6)
    wipe(53.6, 2.2)                                    # 7 sach nhat bai
    ting(56.4, 0.16, 2637)
    jingle(58.6, 5, pan=-0.5)                          # chia lo ra ruc lai
    sad(60.8)
    sniff(63.6, 4)                                     # 8 Bap ngui banh
    pop(67.6, 0.22, pan=0.3)
    munch(69.4, 3)
    arp(71.0, [523, 659, 784, 1046], 0.13, 0.11)
    pop(73.6, 0.20, pan=-0.3)                          # 9 hoi ba quen xe
    bip(77.6, 2, pan=0.2)
    arp(79.4, [659, 784, 988], 0.13, 0.11)
    rain_sfx(83.4, 8.6, 0.075)                         # 10 hoi tuong mua
    bip(87.4, 2, pan=0.3)
    arp(90.4, [784, 988, 1175], 0.13, 0.11)
    ting(93.6, 0.16, 2093, pan=0.3)                    # 11 sang am ap
    arp(96.4, [523, 659, 784, 1046], 0.14, 0.11)
    jingle(100.4, 4, pan=0.3)
    jingle(103.6, 4, gain=0.10, pan=0.2)               # 12 ba trao chia
    arp(107.4, [659, 784, 988], 0.13, 0.11)
    ting(111.2, 0.16, 2093)
    whoosh(113.8, 0.8, 0.12)                           # 13 chia sang tay khach
    jingle(114.2, 5, pan=0.2)
    bip(117.4, 2, pan=0.1)
    arp(119.4, [784, 988, 1175, 1319], 0.13, 0.12)
    whoosh(123.6, 2.4, 0.16)                           # 14 gio keo may den
    rain_sfx(126.4, 5.6, 0.05)
    sad(129.4)
    rain_sfx(133.2, 9.6, 0.13)                         # 15 mua rao do xuong
    whoosh(134.0, 0.9, 0.16)                           # ao mua che xe
    bip(138.4, 2, pan=0.3)
    rain_sfx(143.2, 9.6, 0.12)                         # 16 ba mo o lon
    pop(143.6, 0.30)                                   # o bung
    whoosh(143.6, 0.8, 0.18)
    for i in range(5):                                 # ca nhom chay lai
        pop(144.2 + i * 0.36, 0.13, pan=-0.4 + i * 0.2)
    arp(149.4, [659, 784, 988, 1175], 0.13, 0.12)
    rain_sfx(153.2, 9.6, 0.11)                         # 17 xe lan lai gan o
    roll(154.2, 4.2, pan=-0.4)
    roll(156.2, 4.2, pan=0.4)
    bip(159.4, 2, pan=-0.3)
    bip(160.4, 2, pan=0.3)
    rain_sfx(163.2, 8.6, 0.10)                         # 18 ca bai nup o
    roll(163.6, 3.6, pan=-0.5)
    roll(164.4, 3.6, pan=0.5)
    for i, pan in enumerate([-0.6, 0.6, -0.3, 0.3]):   # bip cam on
        bip(165.6 + i * 0.9, 2, pan=pan, gain=0.12)
    arp(168.4, [659, 784, 988, 1175], 0.14, 0.12)
    jingle(170.2, 5, gain=0.11)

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
    st = Stage(_bg("quay", dark=1))
    rain(st, 2.0, n=70, alpha=160)
    puddles(st, 2.0)
    umbrella_shaft(st, 505, 560, 960)
    ba(st, 505, 1106, 455, expr="cuoi", pose="point_up", blink=0, look=0.0,
       cane=False)
    st.tu(195, 1106, 485, expr="ngac", pose="wide", blink=0, look=0.9)
    st.scooter(555, 1116, length=315, wheel=0.6)
    key_prop(st, 360, 862, ang=0.75, s=72, t=1.2)
    umbrella_canopy(st, 505, 492, w=540, open_k=1.0, t=0.0)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CHÌA KHÓA", (255, 214, 64)),
                                    ("CHỌN KHÁCH?!", (255, 255, 255)),
                                    ("RÚC VÀO TÚI BÀ", (255, 150, 190)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE10", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "CẢ BÃI XE NÚP Ô BÀ!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(165, 70, 125, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE10.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE10"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE10.mp4", "srt": "XE10.srt",
                    "thumbnail": "XE10.jpg", "seo_json": "XE10-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE10.json",
                    "engine": "engine/render_xe10.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128,
             138, 148, 158, 167]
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
