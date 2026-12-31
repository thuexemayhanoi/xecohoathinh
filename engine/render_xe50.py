"""Render tron tap XE50 "Ve nha bang nut tim xe" (164s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale lanczos 1080x1920 @30fps khi ghep.
Gag: bam chia 2 lan goi thu dang chua xe -> xe trong nha nen nha chay toi
quang truong bang 4 chan -> bam nua ca ngo keo den -> me dat xe ra san,
xe tu chay toi -> ve nha, me doi mu xe vang, Tu lo bam 2 lan, me bay.
Am thanh: NHAC-050 loop + nen chim/gio + SFX synth (bip chia khoa theo
kich ban, nha chay ram ram, ngo ruc rich, dien thoai, no may/bip xe,
may anh, me bay whoosh) + SFX ke thua xe50 (SFX-197..200) + NCH-008.
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai; bip
chia khoa/xe la tieng dong theo kich ban, khong phai gia thoai).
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
from tu import OUTLINE, draw_cap
import chars
from render_xe01 import clamp, lerp, ease, seg, track
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

# Me cua Tu: ao hong, tap de, toc bui (ve them bun/apron khi dung)
chars.DESIGNS["me"] = dict(top=(232, 90, 120, 255), top_sh=(198, 64, 96, 255),
                           pants=(38, 110, 118, 255), shoe=(120, 70, 50, 255),
                           hair="ponytail", chubby=1.06,
                           skin=(255, 208, 172, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE50.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Mẹ của Tú": (255, 150, 190)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
TEAL_L = (15, 181, 168, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
CREAM = (255, 244, 214, 255)
PINK = (244, 130, 160, 255)
GREEN = (74, 200, 110, 255)
PURPLE = (150, 110, 230, 255)
ORANGE = (255, 138, 42, 255)
SKIN = (255, 201, 163, 255)
BROWN = (140, 92, 56, 255)
ROOF = (214, 72, 60, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="plaza"):
    key = ("bg50", kind)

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

        def grad(top, bot, y1=880):
            for i in range(14):
                k = i / 13
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * y1 / 14), W, X((i + 1) * y1 / 14)],
                            fill=col)

        def sun(cx, cy, r=52):
            for i in range(8):
                a = i * math.pi / 4
                line([(cx + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8)),
                      (cx + math.cos(a) * (r + 30), cy + math.sin(a) * (r + 30))],
                     (255, 214, 64, 255), 8)
            el(cx - r, cy - r, cx + r, cy + r, (255, 226, 110, 255), OUTLINE, 4)
            el(cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55,
               (255, 244, 180, 255))

        def tree(cx, gy, h=300):
            line([(cx, gy), (cx, gy - h * 0.45)], BROWN, 16)
            for (dx, dy, r) in [(0, -h * 0.78, h * 0.30), (-h * 0.22, -h * 0.60, h * 0.22),
                                (h * 0.22, -h * 0.60, h * 0.22)]:
                el(cx + dx - r, gy + dy - r, cx + dx + r, gy + dy + r,
                   (64, 170, 92, 255), OUTLINE, 3)
            for i in range(6):
                el(cx - h * 0.2 + (i * 37) % int(h * 0.4), gy - h * 0.85 + (i * 29) % int(h * 0.3),
                   cx - h * 0.2 + (i * 37) % int(h * 0.4) + 12,
                   gy - h * 0.85 + (i * 29) % int(h * 0.3) + 12, (255, 150, 180, 255))

        def window(x, y, w=56, h=72, col=(170, 225, 250, 255)):
            rr(x, y, x + w, y + h, 8, col, OUTLINE, 3)
            line([(x + w / 2, y), (x + w / 2, y + h)], OUTLINE, 3)
            line([(x, y + h / 2), (x + w, y + h / 2)], OUTLINE, 3)

        if kind == "plaza":
            grad((110, 195, 245), (210, 242, 250), 860)
            sun(108, 128)
            # nha pho xa
            for i, (x, wdt, hgt, col) in enumerate([
                    (150, 110, 300, (250, 214, 170, 255)),
                    (268, 96, 380, (190, 220, 245, 255)),
                    (372, 116, 320, (250, 190, 200, 255)),
                    (496, 92, 270, (200, 240, 205, 255))]):
                rr(x, 860 - hgt, x + wdt, 860, 10, col, OUTLINE, 3)
                poly([(x - 8, 860 - hgt), (x + wdt / 2, 860 - hgt - 52),
                      (x + wdt + 8, 860 - hgt)], ROOF)
                for r in range(3):
                    for c in range(2):
                        window(x + 14 + c * (wdt / 2), 860 - hgt + 34 + r * 84,
                               wdt / 2 - 24, 54)
            # thap dong ho phai
            rr(606, 330, 686, 860, 12, (245, 226, 190, 255), OUTLINE, 4)
            poly([(596, 336), (646, 238), (696, 336)], TEAL)
            el(618, 368, 674, 424, (255, 255, 255, 255), OUTLINE, 4)
            line([(646, 396), (646, 378)], INK, 5)
            line([(646, 396), (660, 404)], INK, 5)
            window(624, 470, 44, 62)
            window(624, 580, 44, 62)
            # co tam giac giang ngang tren
            line([(0, 196), (360, 252), (720, 196)], (90, 100, 130, 200), 4)
            cols = [RED, GOLD, TEAL_L, PINK, PURPLE, ORANGE]
            for i in range(12):
                x = 26 + i * 58
                y = 202 + 44 * math.sin(math.pi * x / 720)
                poly([(x, y), (x + 34, y + 4), (x + 17, y + 40)], cols[i % 6],
                     outline=None)
            # bien quang truong trai tren (tranh badge giua y462)
            rr(14, 268, 322, 338, 16, (16, 20, 44, 255), (255, 214, 64, 255), 5)
            txt(168, 303, "QUẢNG TRƯỜNG", 32, (255, 240, 205, 255))
            # san gach quang truong
            d.rectangle([0, X(860), W, H], fill=(226, 205, 178))
            el(-140, 900, 860, 1300, (240, 220, 192, 255))
            for i in range(5):
                line([(0, 920 + i * 84), (720, 920 + i * 84)],
                     (196, 170, 140, 170), 4)
            for i in range(7):
                line([(i * 120 - 60, 1280), (i * 96 + 60, 860)],
                     (196, 170, 140, 140), 4)
            el(150, 930, 570, 1160, (255, 214, 64, 46))
            # dai phun nuoc trai sau
            el(8, 800, 196, 884, (120, 200, 240, 255), OUTLINE, 4)
            el(34, 816, 170, 868, (180, 232, 252, 255))
            line([(102, 820), (102, 742)], (90, 160, 200, 255), 12)
            for sgn in (-1, 0, 1):
                pts = [(102 + sgn * k * 26, 742 - 44 * math.sin(k * math.pi / 2)
                        + k * k * 62) for k in (0, .33, .66, 1.0)]
                line(pts, (170, 228, 252, 230), 6)
            tree(668, 1010, 330)
            # den duong trai
            line([(44, 1040), (44, 700)], (52, 72, 96, 255), 10)
            el(20, 646, 68, 700, (255, 240, 180, 255), OUTLINE, 3)
            return img.convert("RGBA")

        if kind == "alley":
            grad((120, 200, 245), (215, 244, 250), 760)
            sun(620, 116, 44)
            # cong ngo xa giua
            rr(228, 300, 492, 760, 14, (250, 230, 198, 255), OUTLINE, 4)
            poly([(208, 308), (360, 208), (512, 308)], ROOF)
            rr(238, 322, 482, 392, 14, (16, 20, 44, 255), (255, 214, 64, 255), 5)
            txt(360, 357, "NGÕ NHÀ TÚ", 38, (255, 240, 205, 255))
            rr(292, 520, 428, 760, 10, (96, 70, 52, 255), OUTLINE, 4)
            line([(360, 520), (360, 760)], (70, 50, 38, 255), 6)
            window(256, 428, 52, 66)
            window(412, 428, 52, 66)
            # nha hai ben ngo (phoi canh)
            for side in (-1, 1):
                for i in range(3):
                    x0 = 0 if side < 0 else 720
                    wdt = 190 - i * 34
                    top = 300 + i * 96
                    bot = 900 - i * 30
                    xa = x0 if side < 0 else x0 - wdt
                    col = [(250, 205, 170, 255), (195, 228, 245, 255),
                           (250, 195, 210, 255)][i]
                    rr(xa, top, xa + wdt, bot, 8, col, OUTLINE, 3)
                    poly([(xa - 6, top), (xa + wdt / 2, top - 44),
                          (xa + wdt + 6, top)], ROOF if i % 2 == 0 else TEAL)
                    wx = xa + (wdt - 58) / 2
                    window(wx, top + 56, 58, 74)
                    window(wx, top + 168, 58, 74)
                    # mai hien
                    rr(xa + 8, top + 150, xa + wdt - 8, top + 176, 8,
                       [RED, TEAL_L, ORANGE][i], OUTLINE, 3)
            # day den long ngang ngo
            line([(60, 300), (360, 356), (660, 300)], (90, 80, 70, 220), 4)
            for i in range(9):
                x = 92 + i * 66
                y = 310 + 40 * math.sin(math.pi * x / 720)
                el(x - 13, y, x + 13, y + 34,
                   [RED, GOLD, PINK, TEAL_L][i % 4], OUTLINE, 2)
            # duong ngo
            d.rectangle([0, X(840), W, H], fill=(205, 190, 172))
            poly([(190, 1280), (292, 840), (428, 840), (530, 1280)],
                 (232, 218, 196, 255), outline=None)
            for i in range(5):
                line([(0, 920 + i * 82), (720, 920 + i * 82)],
                     (178, 162, 144, 150), 4)
            # chau cay hai ben
            for cx in (86, 634):
                poly([(cx - 38, 1010), (cx + 38, 1010), (cx + 28, 1080),
                      (cx - 28, 1080)], (196, 96, 64, 255))
                for (dx, dy, r) in [(0, -64, 42), (-34, -34, 30), (34, -34, 30)]:
                    el(cx + dx - r, 1010 + dy - r, cx + dx + r, 1010 + dy + r,
                       (64, 170, 92, 255), OUTLINE, 3)
            return img.convert("RGBA")

        # ---- yard: san nha Tu
        grad((112, 198, 246), (212, 243, 250), 860)
        sun(104, 124)
        # nha chinh trai-giua
        rr(56, 430, 470, 880, 14, (255, 238, 205, 255), OUTLINE, 4)
        poly([(30, 442), (263, 292), (496, 442)], ROOF)
        rr(392, 330, 440, 430, 8, (196, 120, 96, 255), OUTLINE, 3)
        rr(120, 356, 406, 424, 14, (16, 20, 44, 255), (255, 214, 64, 255), 5)
        txt(263, 390, "SÂN NHÀ TÚ", 38, (255, 240, 205, 255))
        window(96, 486, 84, 104)
        window(336, 486, 84, 104)
        for wx in (96, 336):
            rr(wx - 10, 606, wx + 94, 638, 8, PINK, OUTLINE, 3)
            for i in range(4):
                el(wx + 4 + i * 22, 610, wx + 20 + i * 22, 626, RED)
        rr(216, 620, 316, 880, 10, (150, 96, 60, 255), OUTLINE, 4)
        el(292, 752, 308, 768, GOLD, OUTLINE, 2)
        rr(200, 600, 332, 628, 8, TEAL, OUTLINE, 3)
        # hang rao + cong phai
        for i in range(6):
            x = 492 + i * 38
            rr(x, 700, x + 20, 880, 6, (245, 240, 228, 255), OUTLINE, 3)
            poly([(x, 702), (x + 10, 678), (x + 20, 702)],
                 (245, 240, 228, 255))
        line([(486, 748), (716, 748)], BROWN, 8)
        line([(486, 822), (716, 822)], BROWN, 8)
        tree(640, 1010, 380)
        # san co + loi gach
        d.rectangle([0, X(880), W, H], fill=(110, 196, 108))
        el(-120, 930, 840, 1330, (128, 210, 120, 255))
        poly([(216, 1280), (246, 880), (306, 880), (380, 1280)],
             (232, 214, 188, 255), outline=None)
        for i in range(4):
            line([(238 + i * 8, 960 + i * 86), (330 + i * 14, 960 + i * 86)],
                 (196, 176, 150, 200), 5)
        for i in range(22):
            x = 30 + (i * 149) % 660
            y = 940 + (i * 83) % 290
            col = [(255, 150, 180, 255), (255, 240, 150, 255),
                   (255, 255, 255, 255)][i % 3]
            el(x - 6, y - 6, x + 6, y + 6, col)
        # chau hoa truoc nha
        for cx in (120, 420):
            poly([(cx - 34, 1020), (cx + 34, 1020), (cx + 25, 1084),
                  (cx - 25, 1084)], (196, 96, 64, 255))
            for (dx, dy) in [(-18, -26), (0, -44), (18, -26)]:
                el(cx + dx - 15, 1020 + dy - 15, cx + dx + 15, 1020 + dy + 15,
                   PINK, OUTLINE, 2)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def twinkles(st, t, n=8, seed=0, y0=260, y1=700):
    for i in range(n):
        x = 50 + (i * 173 + seed * 61) % 620
        y = y0 + (i * 97 + seed * 37) % max(40, y1 - y0)
        s = 7 + 5 * (0.5 + 0.5 * math.sin(t * 4 + i * 1.9))
        st.star(x, y, s, (255, 238, 170, 220))


def dust(st, cx, gy, t, n=5, spread=120, seed=0):
    for i in range(n):
        k = (t * 1.7 + i / n + seed * 0.13) % 1.0
        x = cx + (i - n / 2) * spread / n - k * 46
        y = gy - 8 - k * 34
        r = 12 + k * 26
        st.el(x - r, y - r * 0.62, x + r, y + r * 0.62,
              (232, 220, 198, int(170 * (1 - k))))


def motion_lines(st, cx, cy, t, sgn=-1, n=4, col=(255, 255, 255, 210)):
    for i in range(n):
        y = cy - 60 + i * 42
        off = (t * 260 + i * 53) % 90
        x0 = cx + sgn * (70 + off)
        st.line([(x0, y), (x0 + sgn * 74, y)], col, 7)


def signal_trail(st, p0, p1, t, col=(255, 214, 64, 255)):
    for i in range(9):
        k = (i / 9 + t * 0.55) % 1.0
        x = lerp(p0[0], p1[0], k)
        y = lerp(p0[1], p1[1], k) - math.sin(k * math.pi) * 90
        r = 6 + 7 * math.sin(k * math.pi)
        st.el(x - r, y - r, x + r, y + r, col[:3] + (int(90 + 150 * k),),
              OUTLINE, 2)


def key_fob(st, cx, cy, s=1.0, t=0.0, glow=0.0, press=0.0):
    """Chia khoa tim xe: vong, than den-xanh ngoc, nut do TÌM XE."""
    if glow > 0:
        st.rings(cx, cy - 10 * s, t, col=(255, 198, 26, 255), n=3,
                 r0=int(44 * s))
        st.sparkles(cx, cy - 16 * s, t, n=6, rad=64 * s)
    st.arc(cx - 26 * s, cy - 96 * s, cx + 26 * s, cy - 44 * s, 0, 360,
           (190, 200, 214, 255), max(3, int(7 * s)))
    st.rr(cx - 42 * s, cy - 58 * s, cx + 42 * s, cy + 62 * s, 24 * s,
          (30, 42, 58, 255), OUTLINE, 4)
    st.rr(cx - 42 * s, cy - 58 * s, cx + 42 * s, cy - 18 * s, 20 * s,
          TEAL, outline=None)
    pr = (20 - 5 * press) * s
    st.el(cx - pr, cy - 34 * s - pr, cx + pr, cy - 34 * s + pr, RED,
          (255, 255, 255, 255), 4)
    st.el(cx - 13 * s, cy + 8 * s, cx + 13 * s, cy + 34 * s, TEAL_L,
          (255, 255, 255, 255), 3)
    st.text(cx, cy + 50 * s, "TÌM XE", max(13, int(19 * s)),
            (255, 240, 205, 255))
    return (cx, cy - 58 * s)


def running_house(st, cx, gy, w=440, t=0.0, run=1.0, door_open=0.0,
                  scooter_inside=False, shake=0.0, sign="NHÀ TÚ"):
    """Can nha chay bang 4 chan mong nha, cua mo thay xe trong phong khach."""
    leg_h = w * 0.17
    bob = abs(math.sin(t * 8.6)) * 9 * run + math.sin(t * 31) * 3 * shake
    by = gy - leg_h - bob          # day than nha
    bh = w * 0.60                  # chieu cao than
    top = by - bh
    shx = math.sin(t * 27) * 5 * shake
    cx += shx
    st.shadow(cx, gy + 4, w * 1.02)
    if run > 0.25:
        dust(st, cx - w * 0.34, gy, t, n=6, spread=w * 0.7, seed=int(cx) % 7)
    # 4 chan (2 sau mo hon, 2 truoc ro)
    for i, fx in enumerate((-0.38, -0.14, 0.14, 0.38)):
        ph = t * 8.6 + (0 if i % 2 == 0 else math.pi) + (0.5 if i > 1 else 0)
        lift = max(0.0, math.sin(ph)) * 30 * run
        swing = math.cos(ph) * 26 * run
        hip = (cx + fx * w, by - 6)
        foot = (cx + fx * w + swing, gy - lift)
        knee = ((hip[0] + foot[0]) / 2 + (14 if fx > 0 else -14),
                (hip[1] + foot[1]) / 2)
        col = (38, 110, 118, 255) if i % 2 == 0 else (52, 140, 148, 255)
        st.line([hip, knee, foot], col, max(10, int(w * 0.045)))
        st.rr(foot[0] - w * 0.055, foot[1] - w * 0.035,
              foot[0] + w * 0.085, foot[1] + 4, w * 0.03, RED, OUTLINE, 3)
        st.rr(foot[0] - w * 0.055, foot[1] - 4, foot[0] + w * 0.085,
              foot[1] + 4, 4, (255, 255, 255, 255), outline=None)
    # than nha
    st.rr(cx - w / 2, top, cx + w / 2, by, 16, (255, 238, 205, 255),
          OUTLINE, 5)
    st.rr(cx - w / 2, by - bh * 0.16, cx + w / 2, by, 12,
          (250, 214, 170, 255), outline=None)
    # mai + ong khoi + khoi
    st.poly([(cx - w * 0.58, top + 8), (cx, top - w * 0.34),
             (cx + w * 0.58, top + 8)], ROOF)
    st.line([(cx - w * 0.58, top + 8), (cx, top - w * 0.34),
             (cx + w * 0.58, top + 8)], (170, 48, 42, 255), 7)
    chx = cx + w * 0.30
    st.rr(chx - w * 0.05, top - w * 0.30, chx + w * 0.05, top - w * 0.12,
          6, (196, 120, 96, 255), OUTLINE, 3)
    for i in range(3):
        k = (t * 0.55 + i / 3) % 1.0
        r = 13 + k * 24
        st.el(chx - r + k * 34, top - w * 0.30 - k * 66 - r,
              chx + r + k * 34, top - w * 0.30 - k * 66 + r,
              (255, 255, 255, int(200 * (1 - k))))
    if sign:
        st.rr(cx - w * 0.20, top + bh * 0.05, cx + w * 0.20,
              top + bh * 0.05 + w * 0.115, 12, (16, 20, 44, 255),
              (255, 214, 64, 255), 4)
        st.text(cx, top + bh * 0.05 + w * 0.058, sign,
                max(18, int(w * 0.075)), (255, 240, 205, 255))
    # cua so hai ben (mat nha)
    for sgn in (-1, 1):
        wx = cx + sgn * w * 0.33
        wy = top + bh * 0.34
        st.rr(wx - w * 0.105, wy, wx + w * 0.105, wy + bh * 0.30, 10,
              (170, 225, 250, 255), OUTLINE, 4)
        st.line([(wx, wy), (wx, wy + bh * 0.30)], OUTLINE, 3)
        st.line([(wx - w * 0.105, wy + bh * 0.15),
                 (wx + w * 0.105, wy + bh * 0.15)], OUTLINE, 3)
        st.rr(wx - w * 0.12, wy + bh * 0.30, wx + w * 0.12,
              wy + bh * 0.30 + 16, 6, PINK, OUTLINE, 3)
        for i in range(3):
            fx = wx - w * 0.07 + i * w * 0.07
            st.el(fx - 8, wy + bh * 0.30 + 1, fx + 8, wy + bh * 0.30 + 15,
                  RED)
    # cua chinh giua
    dw, dh = w * 0.30, bh * 0.58
    dx0, dy1 = cx - dw / 2, by
    dy0 = by - dh
    st.rr(dx0 - 10, dy0 - 26, dx0 + dw + 10, dy0 + 4, 10, TEAL, OUTLINE, 3)
    if door_open > 0.05:
        st.rr(dx0, dy0, dx0 + dw, dy1, 8, (70, 52, 44, 255), OUTLINE, 4)
        st.el(dx0 + 8, dy0 + 10, dx0 + dw - 8, dy0 + dh * 0.5,
              (255, 226, 150, 120))
        if scooter_inside:
            st.scooter(cx, dy1 - 4, length=w * 0.36, wheel=t * 0.8,
                       shadow=False)
        # canh cua mo xoay ra trai
        ow = dw * 0.92 * door_open
        st.poly([(dx0, dy0), (dx0 - ow, dy0 + 22), (dx0 - ow, dy1 - 8),
                 (dx0, dy1)], (150, 96, 60, 255))
        st.el(dx0 - ow + 12, (dy0 + dy1) / 2 - 8, dx0 - ow + 28,
              (dy0 + dy1) / 2 + 8, GOLD, OUTLINE, 2)
    else:
        st.rr(dx0, dy0, dx0 + dw, dy1, 8, (150, 96, 60, 255), OUTLINE, 4)
        st.line([(cx, dy0), (cx, dy1)], (110, 70, 44, 255), 5)
        st.el(cx + dw * 0.30, (dy0 + dy1) / 2 - 9, cx + dw * 0.30 + 18,
              (dy0 + dy1) / 2 + 9, GOLD, OUTLINE, 2)
        st.el(cx - dw * 0.30 - 18, (dy0 + dy1) / 2 - 9, cx - dw * 0.30,
              (dy0 + dy1) / 2 + 9, GOLD, OUTLINE, 2)
    return (cx, top - w * 0.34)


def neighbor_head(st, cx, cy, r, t, phase=0.0, wave=True, col=SKIN,
                  hair=(60, 44, 36, 255)):
    st.el(cx - r, cy - r, cx + r, cy + r, col, OUTLINE, 3)
    st.arc(cx - r, cy - r * 1.05, cx + r, cy + r * 0.5, 180, 360, hair,
           max(5, int(r * 0.5)))
    for sgn in (-1, 1):
        st.el(cx + sgn * r * 0.38 - 3, cy - 4, cx + sgn * r * 0.38 + 3,
              cy + 4, (30, 32, 42, 255))
    st.arc(cx - r * 0.4, cy, cx + r * 0.4, cy + r * 0.62, 15, 165,
           OUTLINE, 4)
    if wave:
        a = -0.9 + math.sin(t * 7 + phase) * 0.45
        hx, hy = cx + r + 26 * math.cos(a), cy - 6 + 30 * math.sin(a)
        st.line([(cx + r * 0.8, cy + r * 0.5), (hx, hy)], col, 9)
        st.el(hx - 9, hy - 9, hx + 9, hy + 9, col, OUTLINE, 2)


def alley_cluster(st, cx, gy, w=520, t=0.0, shake=0.0, slide=0.0,
                  neighbors=True, sign=True):
    """Ca ngo tren be truot: 3 nha + cong ngo, hang xom tho dau cua so."""
    shx = math.sin(t * 24) * 6 * shake
    cx += shx
    bob = abs(math.sin(t * 7.5)) * 5 * slide
    base = gy - 34 - bob
    st.shadow(cx, gy + 4, w * 1.04)
    if slide > 0.2:
        dust(st, cx - w * 0.3, gy, t, n=6, spread=w * 0.8, seed=3)
        motion_lines(st, cx - w * 0.52, base - 130, t, sgn=-1, n=3)
    houses = [(-0.34, 0.30, 250, (250, 205, 170, 255), ROOF),
              (0.0, 0.36, 320, (255, 238, 205, 255), TEAL),
              (0.34, 0.30, 262, (195, 228, 245, 255), ROOF)]
    for hi, (fx, fw, hh, col, roof) in enumerate(houses):
        hx = cx + fx * w
        hw = fw * w
        top = base - hh
        st.rr(hx - hw / 2, top, hx + hw / 2, base, 10, col, OUTLINE, 4)
        st.poly([(hx - hw * 0.60, top + 6), (hx, top - hw * 0.42),
                 (hx + hw * 0.60, top + 6)], roof)
        # cua so + hang xom
        for wi, sgn in enumerate((-1, 1)):
            wx = hx + sgn * hw * 0.24
            wy = top + hh * 0.20
            st.rr(wx - 30, wy, wx + 30, wy + 76, 8, (170, 225, 250, 255),
                  OUTLINE, 3)
            if neighbors and (hi + wi) % 2 == 0:
                neighbor_head(st, wx, wy + 40, 25, t,
                              phase=hi * 1.7 + wi * 2.3,
                              hair=[(60, 44, 36, 255), (150, 152, 164, 255),
                                    (110, 66, 40, 255)][hi])
            else:
                st.line([(wx, wy), (wx, wy + 76)], OUTLINE, 3)
                st.line([(wx - 30, wy + 38), (wx + 30, wy + 38)], OUTLINE, 3)
        # cua nha
        st.rr(hx - 26, base - 104, hx + 26, base, 8, (150, 96, 60, 255),
              OUTLINE, 3)
        st.el(hx + 12, base - 58, hx + 24, base - 46, GOLD, OUTLINE, 2)
    # bien cong ngo giua tren (tat khi nen ngo da co bien)
    if sign:
        st.rr(cx - 104, base - 392, cx + 104, base - 336, 14,
              (16, 20, 44, 255), (255, 214, 64, 255), 4)
        st.text(cx, base - 364, "NGÕ NHÀ TÚ", 32, (255, 240, 205, 255))
    # be truot + banh nho duoi be
    st.rr(cx - w / 2 - 14, base, cx + w / 2 + 14, base + 30, 12,
          (150, 120, 92, 255), OUTLINE, 4)
    for fx in (-0.40, -0.14, 0.14, 0.40):
        wx = cx + fx * w
        st.el(wx - 17, gy - 30, wx + 17, gy + 4, (52, 58, 72, 255),
              OUTLINE, 3)
        a = t * 6 * slide
        st.line([(wx - 12 * math.cos(a), gy - 13 - 12 * math.sin(a)),
                 (wx + 12 * math.cos(a), gy - 13 + 12 * math.sin(a))],
                (220, 228, 238, 255), 5)
    return (cx, base - 392)


def cake_plate(st, cx, cy, s=1.0, t=0.0):
    st.el(cx - 58 * s, cy + 16 * s, cx + 58 * s, cy + 34 * s,
          (235, 242, 250, 255), OUTLINE, 3)
    st.rr(cx - 44 * s, cy - 26 * s, cx + 44 * s, cy + 20 * s, 10 * s,
          (255, 240, 205, 255), OUTLINE, 3)
    st.rr(cx - 44 * s, cy - 26 * s, cx + 44 * s, cy - 6 * s, 10 * s,
          (255, 150, 180, 255), outline=None)
    for i in range(3):
        fx = cx - 26 * s + i * 26 * s
        st.el(fx - 10 * s, cy - 44 * s, fx + 10 * s, cy - 24 * s, RED,
              OUTLINE, 2)
    st.sparkles(cx, cy - 34 * s, t, n=5, rad=52 * s)


def phone_prop(st, cx, cy, s=1.0, t=0.0, ring=True):
    if ring:
        st.rings(cx, cy, t, col=(120, 230, 170, 255), n=2, r0=int(34 * s))
    st.rr(cx - 24 * s, cy - 44 * s, cx + 24 * s, cy + 44 * s, 10 * s,
          (30, 42, 58, 255), OUTLINE, 3)
    st.rr(cx - 17 * s, cy - 34 * s, cx + 17 * s, cy + 28 * s, 6 * s,
          (180, 240, 220, 255), outline=None)
    st.el(cx - 13 * s, cy - 26 * s, cx + 13 * s, cy, SKIN, OUTLINE, 2)
    st.arc(cx - 14 * s, cy - 28 * s, cx + 14 * s, cy + 2 * s, 180, 360,
           (90, 60, 50, 255), max(4, int(9 * s)))
    st.text(cx, cy + 18 * s, "MẸ", max(12, int(17 * s)), INK)


def notebook(st, cx, cy, s=1.0, t=0.0):
    st.rr(cx - 52 * s, cy - 64 * s, cx + 52 * s, cy + 64 * s, 10 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - 52 * s, cy - 64 * s, cx - 34 * s, cy + 64 * s, 8 * s,
          PURPLE, outline=None)
    st.text(cx + 8 * s, cy - 42 * s, "LUẬT XE", max(13, int(19 * s)), INK)
    for i in range(4):
        y = cy - 14 * s + i * 24 * s
        wdt = (62 - (i % 2) * 18) * s * seg(t % 9, 0.6 + i * 0.5,
                                            1.6 + i * 0.5)
        if wdt > 4:
            st.line([(cx - 24 * s, y), (cx - 24 * s + wdt, y)],
                    (90, 110, 150, 255), max(3, int(5 * s)))
    # but chi dang viet
    px = cx + 30 * s + math.sin(t * 6) * 8 * s
    py = cy + 30 * s + math.cos(t * 6) * 5 * s
    st.poly([(px, py), (px + 34 * s, py - 44 * s), (px + 48 * s, py - 32 * s),
             (px + 14 * s, py + 10 * s)], GOLD)
    st.poly([(px, py), (px + 12 * s, py - 2 * s), (px + 6 * s, py + 8 * s)],
            INK, outline=None)


def camera_prop(st, cx, cy, s=1.0, flash=0.0):
    st.rr(cx - 52 * s, cy - 34 * s, cx + 52 * s, cy + 38 * s, 12 * s,
          (52, 64, 84, 255), OUTLINE, 4)
    st.rr(cx - 20 * s, cy - 52 * s, cx + 20 * s, cy - 32 * s, 8 * s,
          (52, 64, 84, 255), OUTLINE, 3)
    st.el(cx - 26 * s, cy - 24 * s, cx + 26 * s, cy + 28 * s,
          (170, 225, 250, 255), OUTLINE, 4)
    st.el(cx - 13 * s, cy - 11 * s, cx + 13 * s, cy + 15 * s,
          (40, 70, 110, 255))
    st.el(cx + 30 * s, cy - 26 * s, cx + 44 * s, cy - 12 * s,
          (255, 240, 180, 255), OUTLINE, 2)
    if flash > 0.05:
        st.star(cx + 66 * s, cy - 40 * s, 44 * s * flash,
                (255, 250, 200, int(240 * flash)))


def stop_sign(st, cx, cy, s=1.0, t=0.0):
    pop = 1 + 0.06 * math.sin(t * 6)
    pts = []
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        pts.append((cx + 52 * s * pop * math.cos(a),
                    cy + 52 * s * pop * math.sin(a)))
    st.poly(pts, RED)
    st.text(cx, cy, "DỪNG", max(16, int(26 * s)), (255, 255, 255, 255))


def cap_scooter_on(st, cx, cy, h, t=0.0, shake=0.0):
    """Mu xanh ngoc + xe vang tren dinh doi len dau (cy = vanh duoi mu)."""
    cap_w = 0.546 * h
    img, info = cached(("cap50", int(cap_w), int(t * 2) % 4),
                       lambda: draw_cap(int(cap_w * S), scooter=True,
                                        wheel_angle=t * 1.2))
    jx = math.sin(t * 26) * 4 * shake
    st.img.alpha_composite(img, (int(D(cx + jx) - info["anchor"][0]),
                                 int(D(cy) - info["anchor"][1])))


def mom(st, gx, gy, h=420, expr="cuoi", pose="grip", blink=0, look=0.0,
        leg=0.0, cap=False, t=0.0, cap_shake=0.0, shadow=True):
    if shadow:
        st.shadow(gx, gy, h * 0.60)
    img, a = __import__("render_xe03").person_sprite(
        "me", h, expr, pose, blink, look, leg)
    st.paste(img, a, gx, gy)
    # tap de hoa truoc bung
    st.rr(gx - h * 0.13, gy - h * 0.52, gx + h * 0.13, gy - h * 0.30,
          h * 0.04, (255, 244, 214, 255), OUTLINE, 3)
    st.el(gx - h * 0.045, gy - h * 0.46, gx + h * 0.045, gy - h * 0.37,
          PINK, OUTLINE, 2)
    if cap:
        cap_scooter_on(st, gx, gy - h * 0.905, h, t, cap_shake)
    else:
        # bui toc sau dau
        st.el(gx - h * 0.30, gy - h * 1.02, gx - h * 0.13, gy - h * 0.86,
              (90, 60, 50, 255), OUTLINE, 3)
        st.el(gx - h * 0.245, gy - h * 0.985, gx - h * 0.185, gy - h * 0.925,
              GOLD, OUTLINE, 2)


def confetti(st, t, n=26, seed=50):
    cols = [RED, GOLD, TEAL_L, PINK, PURPLE, ORANGE]
    for i in range(n):
        x = 40 + (i * 173 + seed * 31) % 640
        y = 300 + ((i * 211 + int(t * 130)) % 640)
        st.rr(x - 8, y - 4, x + 8, y + 4, 3, cols[i % 6], outline=None)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((348, 690, 1.02), (368, 682, 1.05))
CAM[3] = ((360, 690, 1.04), (360, 686, 1.01))
CAM[7] = ((360, 690, 1.00), (360, 684, 1.04))
CAM[10] = ((372, 690, 1.01), (348, 686, 1.03))
CAM[13] = ((374, 690, 1.01), (346, 686, 1.03))
CAM[17] = ((360, 686, 1.03), (360, 660, 1.05))
CAM[18] = ((360, 684, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1048
    leg = math.sin(t * 7.5) * 0.9
    bob = abs(math.sin(t * 5.2)) * 7

    if sn <= 6:
        kind = "plaza"
    elif sn <= 12:
        kind = "alley"
    else:
        kind = "yard"
    st = Stage(_bg(kind))
    st.clouds(t)
    twinkles(st, t, n=6, seed=sn, y0=270, y1=620)

    if sn == 1:
        # Tu bam chia, ca can nha chay toi quang truong
        hx = lerp(640, 478, seg(lt, 0.1, 2.7))
        running_house(st, hx, gy - 6, w=400, t=t, run=1.0,
                      door_open=seg(lt, 1.6, 2.6), scooter_inside=True)
        motion_lines(st, hx - 230, 760, t, sgn=-1, n=3)
        st.tu(196, gy - bob, 438, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9)
        kp = key_fob(st, 322, 812, s=1.0, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 9))
        signal_trail(st, kp, (hx - 120, 700), t)
        st.bubble(252, 556, "Ơ? NHÀ CHẠY TỚI KÌA!", 30, tail=(220, 660))
        st.badge(360, 462, "BẤM CHÌA, CẢ NHÀ CHẠY TỚI?!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na giai thich luat: bam 2 lan goi thu chua xe
        running_house(st, 386, gy - 168, w=356, t=t, run=0.55,
                      door_open=1.0, scooter_inside=True)
        st.person("na", 148, gy - bob * 0.6, 398, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(584, gy - bob, 392, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.9)
        kp = key_fob(st, 452, 836, s=0.92, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 7))
        signal_trail(st, kp, (402, 660), t)
        st.badge(360, 462, "BẤM 2 LẦN = GỌI THỨ CHỨA XE!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Nha dung truoc mat, cua mo xe dau trong phong khach keu bip
        running_house(st, 420, gy - 4, w=470, t=t, run=0.12,
                      door_open=seg(lt, 0.4, 1.6), scooter_inside=True)
        st.rings(420, 880, t, col=(255, 198, 26, 255), n=2, r0=56)
        st.text(566, 748, "BÍP!", 34, RED, stroke=2)
        st.tu(148, gy - bob, 420, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9)
        key_fob(st, 262, 838, s=0.82, t=t, glow=0.6)
        st.badge(360, 462, "NHÀ CHẠY THAY XE LUÔN À?!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Bap chay vao nha lay banh trong bep
        running_house(st, 330, gy - 110, w=430, t=t, run=0.10,
                      door_open=1.0, scooter_inside=False)
        bx = lerp(330, 548, seg(lt, 1.0, 5.5)) + math.sin(t * 3) * 4
        st.tu(138, gy - bob, 404, expr="cuoi", pose=talk(t, "cheer", "wide"),
              blink=blink_at(t), look=0.8)
        st.person("bap", bx, gy - abs(math.sin(t * 8)) * 12, 386,
                  expr="tit", pose=talk(t, "eat", "hold"),
                  blink=blink_at(t, 0.5), look=-0.4, leg=leg)
        cake_plate(st, bx + 66, gy - 252, s=0.92, t=t)
        st.badge(360, 462, "NHÀ TỰ TỚI ĐÓN, TIỆN NHẤT!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Na canh bao: bam nua ca ngo keo den
        running_house(st, 300, gy - 150, w=350, t=t, run=0.35,
                      door_open=0.6, scooter_inside=True, shake=0.4)
        alley_cluster(st, 438, gy - 176, w=306, t=t, shake=0.8, slide=0.25,
                      neighbors=True)
        st.person("na", 142, gy - bob * 0.6, 410, expr="lo",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(560, gy - bob, 404, expr="lo", pose="hold",
              blink=blink_at(t), look=-0.7)
        key_fob(st, 462, 830, s=0.9, t=t, glow=0.7,
                press=0.3 + 0.3 * math.sin(t * 6))
        st.badge(360, 462, "BẤM NỮA LÀ CẢ NGÕ KÉO ĐẾN!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Tu bam them: nha quay dau chay ve, ca ngo rung chuyen
        hx = lerp(360, 586, seg(lt, 1.2, 7.5))
        running_house(st, hx, gy - 96, w=380, t=t, run=1.0,
                      door_open=0.4, scooter_inside=True)
        motion_lines(st, hx - 220, 730, t, sgn=-1, n=3)
        alley_cluster(st, 168, gy - 190, w=282, t=t, shake=1.0, slide=0.5,
                      neighbors=True)
        st.tu(238, gy - bob, 426, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9)
        kp = key_fob(st, 356, 820, s=0.95, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 9))
        signal_trail(st, kp, (hx - 80, 680), t)
        st.badge(360, 462, "NHÀ VỀ... CẢ NGÕ RUNG RỒI!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Ca ngo truot ve quang truong, hang xom tho dau cua so
        k = seg(lt, 0.4, 8.5)
        alley_cluster(st, 360, lerp(gy - 170, gy - 60, k),
                      w=lerp(430, 520, k), t=t, shake=0.7, slide=1.0,
                      neighbors=True, sign=False)
        st.tu(126, gy - bob, 398, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.8)
        st.person("bap", 598, gy - bob, 392, expr="ngac",
                  pose=talk(t, "point_l", "wide"), blink=blink_at(t, 0.5),
                  look=-0.8)
        st.badge(360, 462, "CẢ NGÕ KÉO ĐẾN RỒI KÌA!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Na giu tay Tu, goi dien cho me dat xe ra san
        alley_cluster(st, 360, gy - 190, w=440, t=t, shake=0.35, slide=0.1,
                      neighbors=True, sign=False)
        st.person("na", 216, gy - bob * 0.6, 424, expr="lo",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        phone_prop(st, 88, 772, s=0.82, t=t, ring=True)
        st.bubble(238, 572, "MẸ ƠI, DẮT XE RA SÂN!", 27, tail=(196, 668))
        st.tu(552, gy - bob, 418, expr="lo", pose="plead",
              blink=blink_at(t), look=-0.9)
        key_fob(st, 392, 826, s=0.88, t=t, glow=0.0)
        stop_sign(st, 368, 688, s=0.88, t=t)
        st.badge(360, 462, "DỪNG BẤM CHÌA! GỌI MẸ ĐÃ", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Me dat xe ra san, nha va ngo dung lai tho phao
        running_house(st, 232, gy - 150, w=340, t=t, run=0.0,
                      door_open=1.0, scooter_inside=False)
        alley_cluster(st, 560, gy - 196, w=300, t=t, shake=0.08, slide=0.0,
                      neighbors=True, sign=False)
        sx = lerp(300, 470, seg(lt, 0.8, 6.5))
        st.scooter(sx, gy + 2, length=300, wheel=t * 2.2)
        mom(st, sx - 196, gy - abs(math.sin(t * 7)) * 8, h=414,
            expr="cuoi", pose=talk(t, "push", "grip"), blink=blink_at(t, 0.2),
            look=0.8, leg=leg, t=t)
        st.tu(642, gy - bob, 330, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=-0.8)
        st.sparkles(sx, gy - 170, t, n=7, rad=86)
        st.badge(360, 462, "XE RA SÂN RỒI, BẤM ĐI CON!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Tu bam 2 lan, xe tu chay tu san toi
        alley_cluster(st, 520, gy - 210, w=320, t=t, shake=0.0, slide=0.0,
                      neighbors=True, sign=False)
        sx = lerp(700, 452, seg(lt, 1.4, 6.8))
        if sx > 470:
            motion_lines(st, sx - 170, 900, t, sgn=-1, n=4)
            dust(st, sx - 110, gy, t, n=5, spread=110, seed=5)
        st.scooter(sx, gy + 2, length=330, wheel=t * 5.0)
        st.rings(sx + 90, gy - 190, t, col=(255, 198, 26, 255), n=2, r0=40)
        st.text(sx + 30, gy - 306, "BÍP BÍP!", 32, RED, stroke=2)
        st.tu(178, gy - bob, 434, expr="cuoi", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        kp = key_fob(st, 302, 814, s=1.0, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 9))
        signal_trail(st, kp, (sx - 60, gy - 170), t)
        st.badge(360, 462, "XE TỰ CHẠY TỚI LUÔN!", 39, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Xe dung truoc mat, nha ngo yen binh, hang xom vay tay
        alley_cluster(st, 360, gy - 216, w=460, t=t, shake=0.0, slide=0.0,
                      neighbors=True, sign=False)
        st.scooter(400, gy + 4, length=340, wheel=0.6)
        st.sparkles(400, gy - 190, t, n=8, rad=104)
        st.tu(150, gy - bob, 416, expr="tit", pose=talk(t, "cheer", "wave_a"),
              blink=blink_at(t), look=0.8)
        st.person("bap", 606, gy - bob, 396, expr="cuoi",
                  pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t, 0.5),
                  look=-0.7)
        st.badge(360, 462, "NHÀ VÀ NGÕ Ở YÊN CHỖ CŨ!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Na ghi so luat, Tu cat chia vao tui
        alley_cluster(st, 368, gy - 250, w=380, t=t, shake=0.0, slide=0.0,
                      neighbors=False, sign=False)
        st.scooter(368, gy - 120, length=300, wheel=0.6)
        st.person("na", 164, gy - bob * 0.6, 420, expr="cuoi",
                  pose=talk(t, "hold", "point"), blink=blink_at(t, 0.3),
                  look=0.7)
        notebook(st, 256, 836, s=1.08, t=lt)
        st.tu(556, gy - bob, 420, expr="cuoi", pose=talk(t, "hold", "grip"),
              blink=blink_at(t), look=-0.8)
        ky = lerp(806, 934, seg(lt, 2.0, 6.0))
        key_fob(st, 470, ky, s=0.78, t=t, glow=0.0)
        st.rr(512, 918, 588, 978, 12, (70, 72, 84, 255), OUTLINE, 3)
        st.text(550, 948, "TÚI", 24, (255, 240, 205, 255))
        st.badge(360, 462, "LUẬT: XE PHẢI Ở NGOÀI SÂN!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Tu no may, Na Bap len xe, chay ve ngo nha
        motion_lines(st, 120, 820, t, sgn=-1, n=5)
        motion_lines(st, 640, 700, t, sgn=1, n=3)
        dust(st, 210, gy, t, n=6, spread=150, seed=8)
        st.scooter(360, gy + 6, length=470, wheel=t * 6.0)
        ride_bob = abs(math.sin(t * 9)) * 6
        st.person("bap", 566, gy - 104 - ride_bob, 322, expr="tit",
                  pose="hug", blink=blink_at(t, 0.5), look=-0.5)
        cake_plate(st, 640, gy - 286, s=0.68, t=t)
        st.person("na", 448, gy - 132 - ride_bob, 362, expr="cuoi",
                  pose="hug", blink=blink_at(t, 0.3), look=-0.6)
        st.tu(282, gy - 128 - ride_bob, 412, expr="cuoi",
              pose=talk(t, "grip", "point"), blink=blink_at(t), look=0.7)
        st.text(126, 762, "BRỪM!", 32, RED, stroke=2)
        st.badge(360, 462, "TỰ LÁI XE VỀ NHÀ THÔI!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Me doi thu mu xe vang, xe con tren mu keu bip
        st.scooter(586, gy + 2, length=272, wheel=0.6)
        mom(st, 372, gy - bob * 0.7, h=448, expr="tit",
            pose=talk(t, "cheer", "wide"), blink=blink_at(t, 0.2),
            look=-0.5, cap=True, t=t, cap_shake=0.35)
        st.rings(372, gy - 520, t, col=(255, 198, 26, 255), n=2, r0=52)
        st.text(600, gy - 528, "BÍP BÍP!", 30, RED, stroke=2)
        st.tu(150, gy - bob, 414, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9, cap="bare")
        st.badge(360, 462, "MẸ ĐỘI THỬ MŨ XE VÀNG!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Me tao dang mu xe, ca nha cuoi, Tu gio chia khoe
        confetti(st, t, n=18, seed=15)
        mom(st, 366, gy - abs(math.sin(t * 6)) * 10, h=452, expr="tit",
            pose=talk(t, "wave_a", "cheer"), blink=blink_at(t, 0.2),
            look=0.4, cap=True, t=t, cap_shake=0.3)
        st.sparkles(366, gy - 540, t, n=8, rad=100)
        st.tu(142, gy - bob, 406, expr="tit", pose=talk(t, "point_up", "cheer"),
              blink=blink_at(t), look=0.8, cap="bare")
        key_fob(st, 216, 622, s=0.78, t=t, glow=0.5)
        st.person("bap", 592, gy - bob, 398, expr="tit",
                  pose=talk(t, "cheer", "eat"), blink=blink_at(t, 0.5),
                  look=-0.8)
        cake_plate(st, 646, gy - 258, s=0.78, t=t)
        st.badge(360, 462, "MẸ NGẦU HƠN CẢ TÚ LUÔN!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Na canh bao, tay Tu da cham nut bam 2 lan
        mom(st, 398, gy - 214, h=372, expr="cuoi", pose="wave_a",
            blink=blink_at(t, 0.2), look=0.3, cap=True, t=t, cap_shake=0.8)
        st.person("na", 148, gy - bob * 0.6, 424, expr="lo",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(574, gy - bob, 420, expr="ngac", pose="hold",
              blink=blink_at(t), look=-0.8, cap="bare")
        kp = key_fob(st, 452, 820, s=1.02, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 10))
        signal_trail(st, kp, (398, gy - 560), t)
        stop_sign(st, 330, 626, s=0.82, t=t)
        st.badge(360, 462, "ĐỪNG BẤM! XE TRÊN MŨ MẸ!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Lo bam 2 lan: mu rung, me nhac bong khoi mat dat bay ve phia Tu
        k = seg(lt, 1.0, 7.0, "io")
        mx = lerp(452, 372, k)
        my = lerp(gy, gy - 162, k) + math.sin(t * 4.5) * 10 * k
        motion_lines(st, mx, my - 260, t, sgn=1, n=3)
        dust(st, 452, gy, t, n=6, spread=160, seed=17)
        mom(st, mx, my, h=424, expr="ngac", pose=talk(t, "wide", "cheer"),
            blink=blink_at(t, 0.2), look=-0.7, leg=leg, cap=True, t=t,
            cap_shake=1.0, shadow=False)
        st.shadow(mx, gy + 6, 230 - 90 * k, alpha=int(52 - 26 * k))
        st.rings(mx, my - 494, t, col=(255, 198, 26, 255), n=3, r0=52)
        st.tu(150, gy - bob, 430, expr="ngac", pose=talk(t, "point_up", "wide"),
              blink=blink_at(t), look=0.9, cap="bare")
        kp = key_fob(st, 262, 806, s=0.95, t=t, glow=1.0,
                     press=0.5 + 0.5 * math.sin(t * 10))
        signal_trail(st, kp, (mx, my - 484), t)
        st.badge(360, 462, "THỨ CHỨA XE LÀ MŨ TRÊN ĐẦU MẸ!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Me bay vong quanh san cuoi lon, Tu Na duoi do, Bap chup anh
        confetti(st, t, n=30, seed=18)
        ang = lt * 0.85
        mx = 360 + math.sin(ang) * 185
        my = 846 + math.cos(ang * 1.3) * 22 - seg(lt, 0, 1.5) * 14
        for i in range(7):
            a2 = ang - i * 0.16
            x2 = 360 + math.sin(a2) * 185
            y2 = 846 + math.cos(a2 * 1.3) * 22 - 14 - 430
            st.star(x2, y2 + 430, 13 - i, (255, 214, 64, 220 - i * 26))
        mom(st, mx, my, h=336, expr="tit", pose=talk(t, "cheer", "wide"),
            blink=blink_at(t, 0.2), look=0.6 if math.cos(ang) > 0 else -0.6,
            leg=leg, cap=True, t=t, cap_shake=0.7, shadow=False)
        st.shadow(mx, gy + 6, 190, alpha=30)
        st.rings(mx, my - 392, t, col=(255, 198, 26, 255), n=2, r0=46)
        run_x = 238 + math.sin(t * 2.2) * 44
        st.tu(run_x, gy - abs(math.sin(t * 9)) * 12, 356, expr="ngac",
              pose=talk(t, "point_up", "cheer"), blink=blink_at(t),
              look=0.7, leg=leg, cap="bare")
        st.person("na", 428 + math.cos(t * 2.2) * 36,
                  gy - abs(math.cos(t * 9)) * 12, 348, expr="lo",
                  pose=talk(t, "point_up", "wide"), blink=blink_at(t, 0.3),
                  look=-0.5, leg=-leg)
        st.person("bap", 608, gy - bob, 350, expr="tit", pose="hold",
                  blink=blink_at(t, 0.5), look=-0.8)
        flash = max(0.0, 1 - abs((lt % 2.6) - 0.4) * 4)
        camera_prop(st, 540, 866, s=0.88, flash=flash)
        if flash > 0.4:
            st.text(540, 782, "TÁCH!", 32, RED, stroke=2)
        st.badge(360, 462, "MẸ BAY TỚI LUÔN RỒI!", 40, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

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
    txt = "XE50 • VỀ NHÀ BẰNG NÚT TÌM XE"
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
AMB_KEYS = [(0, 0.6), (43, 0.75), (63, 0.9), (83, 0.6), (110, 0.55),
            (137, 0.7), (164, 0.5)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(50)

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

    def key_bip(t0, count=2, gain=0.13, pan=0.1):
        """Bip chia khoa tim xe theo kich ban (khong phai gia thoai)."""
        for i in range(count):
            add(tone(1568, 1568, 0.14, gain, "square", decay=0.11),
                t0 + i * 0.34, pan=pan)
            add(tone(3136, 3136, 0.14, gain * 0.35, "sine", decay=0.10),
                t0 + i * 0.34, pan=pan)

    def horn_bip(t0, count=2, gain=0.12, pan=0.3):
        for i in range(count):
            add(tone(740, 740, 0.20, gain, "square", decay=0.16),
                t0 + i * 0.42, pan=pan)
            add(tone(1480, 1480, 0.20, gain * 0.4, "sine", decay=0.14),
                t0 + i * 0.42, pan=pan)

    def thud(t0, gain=0.20, pan=0.0):
        add(tone(115, 52, 0.38, gain, "sine", decay=0.26), t0, pan=pan)
        add(noise(0.22, gain * 0.5, lp=30, decay=0.16), t0, pan=pan)

    def house_steps(t0, dur=3.0, gain=0.17, pan=0.25):
        """Nha chay ram ram: 4 chan mong nha dap dat."""
        tt = 0.0
        i = 0
        while tt < dur:
            thud(t0 + tt, gain * (0.85 + 0.3 * (i % 2)), pan=pan)
            add(noise(0.16, gain * 0.35, lp=18, decay=0.10), t0 + tt,
                pan=pan)
            tt += 0.36
            i += 1
        add(noise(dur, gain * 0.30, lp=60), t0, pan=pan)

    def rumble(t0, dur=2.6, gain=0.15):
        add(noise(dur, gain, lp=90), t0)
        add(tone(58, 46, dur, gain * 0.9, "sine"), t0)
        for i in range(int(dur / 0.7)):
            thud(t0 + i * 0.7, gain * 0.8, pan=-0.3 + (i % 3) * 0.3)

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

    def bird(t0, gain=0.042, pan=-0.4):
        for i in range(3):
            f = 2400 + (i % 2) * 420
            add(tone(f, f * 1.25, 0.13, gain, "sine", decay=0.08),
                t0 + i * 0.2, pan=pan)

    def slide_whoosh(t0, dur=1.8, gain=0.14, pan=0.0):
        add(noise(dur, gain, sweep=(30, 6), decay=dur * 0.8), t0, pan=pan)

    def engine(t0, dur=3.4, gain=0.19, pan=0.2):
        tt = 0.0
        gap = 0.16
        while tt < dur:
            f = 82 + 42 * min(1.0, tt / 1.2)
            add(tone(f, f * 0.92, 0.13, gain, "saw", decay=0.09),
                t0 + tt, pan=pan)
            add(noise(0.08, gain * 0.35, lp=24, decay=0.05), t0 + tt,
                pan=pan)
            tt += gap
            gap = max(0.085, gap * 0.94)
        add(tone(150, 168, dur, gain * 0.35, "saw"), t0 + 0.4, pan=pan)

    def phone_ring(t0, gain=0.10, pan=-0.35):
        for i in range(6):
            add(tone(1245, 1245, 0.11, gain, "box", decay=0.09),
                t0 + i * 0.19, pan=pan)
            add(tone(1568, 1568, 0.11, gain * 0.8, "box", decay=0.09),
                t0 + i * 0.19 + 0.095, pan=pan)

    def shutter(t0, gain=0.16, pan=0.4):
        add(noise(0.06, gain, lp=4, decay=0.04), t0, pan=pan)
        add(noise(0.06, gain * 0.8, lp=4, decay=0.04), t0 + 0.13, pan=pan)
        add(tone(2093, 2093, 0.12, gain * 0.5, "box", decay=0.09),
            t0 + 0.2, pan=pan)

    def door_creak(t0, gain=0.11, pan=0.2):
        add(tone(240, 380, 0.8, gain, "saw", decay=0.6), t0, pan=pan)
        add(noise(0.8, gain * 0.5, sweep=(20, 8), decay=0.6), t0, pan=pan)

    # ---------- nhac nen ke thua NHAC-050 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-050*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (53, 0.90), (73, 0.94),
                     (92, 0.96), (110, 0.94), (128, 1.0), (146, 0.98),
                     (164, 0.92)]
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

    # ---------- nen quang truong/ngo/san: gio nhe + chim
    tt = np.arange(n) / SR
    a_env = np.array([track(float(x), AMB_KEYS) for x in tt[::441]])
    a_env = np.interp(tt, tt[::441], a_env)
    swell = 0.72 + 0.28 * np.sin(2 * np.pi * tt / 5.7) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        csum = np.concatenate([[0], np.cumsum(raw)])
        idx = np.arange(n)
        lo = np.maximum(0, idx - 56)
        lp = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * math.sqrt(56)
        mix[:, ch] += lp * 0.036 * a_env * swell
    for bt in list(range(2, 160, 7)):
        bird(bt + (bt % 3) * 0.7, gain=0.036, pan=-0.5 + (bt % 4) * 0.33)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-197*.wav", 0.3, 0.9)      # mo man chia bam tim xe
    asset_at("assets/sfx/SFX-198*.wav", 3.4, 0.85)     # luat goi thu chua xe
    asset_at("assets/sfx/SFX-199*.wav", 53.4, 0.85)    # rac roi ca ngo keo den
    asset_at("assets/sfx/SFX-200*.wav", 155.4, 0.9)    # chot me bay toi luon
    asset_at("assets/nhac-chuyen/NCH-008*.wav", 145.6, 0.55)  # sting chia khoa

    # ---------- SFX synth theo canh
    key_bip(0.45, 2, 0.13, pan=-0.2)                   # 1 bam chia
    house_steps(0.8, 2.1, 0.18, pan=0.3)               # nha chay toi
    pop(2.4, 0.16, pan=0.3)
    key_bip(3.7, 2, 0.12)                              # 2 luat bam 2 lan
    house_steps(5.0, 3.2, 0.11, pan=0.25)
    sparkle(9.2, 0.10)
    door_creak(13.8, 0.12)                             # 3 cua nha mo
    horn_bip(15.6, 1, 0.11)                            # xe trong nha bip
    pop(17.4, 0.16)
    arp(20.6, [659, 784, 988, 1319], 0.13, 0.09)
    pop(24.2, 0.15, pan=0.3)                           # 4 Bap lay banh
    sparkle(26.8, 0.10)
    cheer(29.6, 5, 0.09)
    rumble(33.8, 2.4, 0.11)                            # 5 ngo ruc rich xa
    key_bip(36.4, 1, 0.10)
    pop(39.6, 0.14, pan=-0.3)
    key_bip(43.6, 2, 0.13)                             # 6 bam them
    house_steps(44.6, 4.2, 0.15, pan=0.3)              # nha chay ve
    rumble(48.6, 3.4, 0.14)                            # ca ngo rung
    rumble(53.8, 5.5, 0.16)                            # 7 ca ngo truot den
    slide_whoosh(55.4, 3.2, 0.12)
    pop(60.6, 0.17)
    phone_ring(63.8, 0.10)                             # 8 goi me
    pop(66.4, 0.15, pan=-0.3)
    sparkle(69.6, 0.09)
    slide_whoosh(73.8, 2.0, 0.11, pan=-0.2)            # 9 me dat xe ra san
    pop(76.6, 0.16, pan=0.25)
    horn_bip(79.4, 1, 0.10)
    sparkle(81.2, 0.10)
    key_bip(83.6, 2, 0.13)                             # 10 bam 2 lan
    engine(85.2, 4.4, 0.17, pan=0.3)                   # xe tu chay toi
    horn_bip(89.8, 2, 0.11)
    cheer(92.6, 6, 0.09)                               # 11 dung luat
    sparkle(95.6, 0.10)
    arp(98.6, [784, 988, 1175, 1319], 0.12, 0.09)
    pop(101.8, 0.13, pan=-0.3)                         # 12 ghi so / cat chia
    sparkle(104.6, 0.09)
    pop(107.4, 0.15, pan=0.3)
    engine(110.6, 5.2, 0.19, pan=0.15)                 # 13 no may ve nha
    slide_whoosh(113.4, 3.0, 0.11)
    horn_bip(117.2, 1, 0.10)
    pop(119.8, 0.16, pan=0.2)                          # 14 me doi mu
    horn_bip(121.6, 2, 0.11)                           # xe tren mu bip
    sparkle(124.6, 0.10)
    cheer(128.6, 7, 0.10)                              # 15 me tao dang
    sparkle(131.6, 0.10)
    arp(134.6, [784, 988, 1175, 1319], 0.12, 0.09)
    key_bip(137.8, 1, 0.11)                            # 16 tay cham nut
    rumble(140.4, 1.8, 0.10)
    pop(143.6, 0.15, pan=-0.3)
    key_bip(146.4, 2, 0.14)                            # 17 lo bam 2 lan
    slide_whoosh(147.6, 3.6, 0.15)                     # me nhac bong bay
    sparkle(150.6, 0.11)
    pop(153.4, 0.16)
    slide_whoosh(155.8, 3.4, 0.13, pan=-0.2)            # 18 me bay vong san
    shutter(156.4, 0.15)                               # Bap chup anh
    shutter(159.0, 0.15)
    cheer(160.2, 7, 0.10)
    arp(161.8, [659, 784, 988, 1175, 1319], 0.11, 0.10)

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
    st = Stage(_bg("plaza"))
    st.clouds(1.6)
    running_house(st, 512, 1156, w=436, t=1.6, run=1.0, door_open=1.0,
                  scooter_inside=True)
    motion_lines(st, 226, 920, 1.6, sgn=-1, n=3)
    mom(st, 548, 706, h=284, expr="tit", pose="cheer", blink=0, look=-0.6,
        leg=0.6, cap=True, t=1.6, cap_shake=0.5, shadow=False)
    st.tu(186, 1152, 500, expr="ngac", pose="point", blink=0, look=0.9)
    kp = key_fob(st, 322, 924, s=1.05, t=1.6, glow=1.0, press=0.6)
    signal_trail(st, kp, (430, 800), 1.6)
    st.sparkles(186, 640, 1.6, n=8, rad=96)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("VỀ NHÀ BẰNG", (255, 214, 64)),
                                    ("NÚT TÌM XE!", (255, 255, 255)),
                                    ("NHÀ CHẠY TỚI ĐÓN", (140, 240, 200)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE50", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "BẤM 2 LẦN, NHÀ TỚI LUÔN!"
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
    src = os.path.join(ROOT, "seo", "XE50.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE50"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE50.mp4", "srt": "XE50.srt",
                    "thumbnail": "XE50.jpg", "seo_json": "XE50-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE50.json",
                    "engine": "engine/render_xe50.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 87.5, 96.5, 105.5,
             114.5, 123.5, 132.5, 141.5, 150.5, 159.5]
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
