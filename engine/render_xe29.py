"""Render tron tap XE29 "Tour ngam khung long bang guong hau" (161s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE22).
Gag: guong hau hien qua khu rung co -> luoi khong lo liem guong -> khung long
con cham mat kinh chui ra bam xe vang tuong la me -> du dan con tro lai qua
guong bang xe vang mini tren mu keu bip bip -> me khung long tho dau xin dia
chi mua mu. Guong rung/ripples, dan con chay/xep hang, me tien trong guong,
la duong xi bay tung canh. Phu de dot + SRT.
Am thanh: NHAC-029 loop + nen rung (chim hot, la xao) + SFX synth (liem guong,
khung long con chit chit, buoc chan khong lo, guong rung/chime, pop chui qua,
bip bip xe tren mu, gap guong, tim dap) + SFX ke thua xe29 (SFX-113..116).
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai; bip bip
la coi xe mini theo kich ban, khong phai gia thoai).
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE29.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
LEAF = (46, 160, 84, 255)
LEAF_D = (28, 116, 62, 255)
LEAF_L = (110, 205, 120, 255)
MOSS = (86, 150, 76, 255)
DIRT = (176, 132, 84, 255)
DIRT_D = (140, 100, 60, 255)
BABY = (196, 214, 84, 255)      # vang xanh: cung mau xe vang
BABY_D = (140, 176, 60, 255)
BELLY = (250, 240, 180, 255)
MOM = (92, 170, 110, 255)
MOM_D = (62, 130, 84, 255)
PINK = (244, 130, 160, 255)
GLASS = (168, 232, 240, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="rung"):
    key = ("bg29", kind)

    def make():
        img = Image.new("RGB", (W, H), (190, 238, 220))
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

        def fern(cx, cy, s=1.0, flip=1, col=LEAF):
            for i in range(7):
                a = math.radians(-160 + i * 26) if flip > 0 else \
                    math.radians(-20 - i * 26)
                L = 150 * s * (0.75 + 0.25 * math.sin(i * 2.2))
                ex, ey = cx + math.cos(a) * L, cy + math.sin(a) * L * 0.72
                mx, my = (cx + ex) / 2, (cy + ey) / 2 - 26 * s
                line([(cx, cy), (mx, my), (ex, ey)], col, int(9 * s))
                for j in range(1, 6):
                    k = j / 6
                    px = lerp(cx, ex, k)
                    py = lerp(cy, ey, k) - math.sin(k * math.pi) * 20 * s
                    ll = 34 * s * (1 - k * 0.55)
                    line([(px, py), (px - ll * 0.6, py - ll * 0.7)],
                         LEAF_L if j % 2 else col, int(6 * s))
                    line([(px, py), (px + ll * 0.6, py - ll * 0.7)],
                         LEAF_L if j % 2 else col, int(6 * s))

        def tree(cx, base, hgt, col=(110, 78, 50, 255)):
            poly([(cx - 26, base), (cx - 12, base - hgt), (cx + 16, base - hgt),
                  (cx + 30, base)], col)
            for i in range(4):
                y = base - hgt * (0.35 + i * 0.18)
                line([(cx - 18 + i * 3, y), (cx + 20 - i * 3, y - 8)],
                     (84, 58, 36, 255), 5)
            for (dx, dy, r) in [(-70, -hgt - 30, 78), (0, -hgt - 80, 96),
                                (72, -hgt - 26, 80), (-30, -hgt - 6, 70),
                                (40, -hgt - 4, 66)]:
                el(cx + dx - r, base + dy - r * 0.72, cx + dx + r,
                   base + dy + r * 0.72, LEAF_D if dx else LEAF)

        # troi am rung co
        top, bot = (126, 206, 196), (226, 248, 208)
        for i in range(10):
            k = i / 9
            col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        for i in range(8):
            a = i * math.pi / 4
            line([(96 + math.cos(a) * 56, 92 + math.sin(a) * 56),
                  (96 + math.cos(a) * 76, 92 + math.sin(a) * 76)],
                 (255, 214, 64, 255), 7)
        el(48, 44, 144, 140, (255, 224, 92, 255), OUTLINE, 4)
        el(66, 62, 126, 122, (255, 242, 166, 255))
        # nui lua xa + khoi
        poly([(470, 470), (590, 250), (720, 470)], (120, 140, 150, 255))
        poly([(548, 320), (590, 250), (634, 322), (606, 306), (588, 330),
              (570, 306)], (250, 250, 252, 255), outline=None)
        for i in range(3):
            el(566 + i * 16, 196 - i * 34, 622 + i * 16, 238 - i * 34,
               (255, 255, 255, 190))
        # doi rung xa
        poly([(-40, 560), (140, 430), (330, 560)], (86, 168, 110, 255),
             outline=None)
        poly([(360, 560), (540, 448), (760, 560)], (70, 152, 100, 255),
             outline=None)

        if kind == "rung":
            tree(64, 820, 430)
            tree(664, 840, 460)
            sign_txt, sign_col = "RỪNG CỔ", LEAF_D
        elif kind == "duong":
            tree(58, 800, 400)
            tree(670, 820, 430)
            sign_txt, sign_col = "ĐƯỜNG MÒN", (160, 104, 44, 255)
        else:
            tree(60, 820, 420)
            tree(668, 840, 450)
            sign_txt, sign_col = "CỔNG GƯƠNG", TEAL
        # mat dat + duong mon
        d.rectangle([0, X(830), W, H], fill=(104, 176, 92))
        for i in range(6):
            el(i * 140 - 50, 800 + (i % 2) * 26, i * 140 + 110,
               890 + (i % 2) * 26, MOSS)
        poly([(210, 1280), (300, 850), (430, 850), (560, 1280)], DIRT,
             outline=None)
        for i in range(5):
            y = 900 + i * 78
            wdt = 60 + i * 26
            el(365 - wdt / 2, y, 365 + wdt / 2, y + 26, DIRT_D)
        for (rx, ry, rw) in [(86, 980, 74), (618, 1010, 88), (140, 1120, 60),
                             (580, 1160, 70)]:
            el(rx - rw / 2, ry - rw * 0.3, rx + rw / 2, ry + rw * 0.3,
               (150, 158, 150, 255), OUTLINE, 3)
            el(rx - rw * 0.3, ry - rw * 0.22, rx + rw * 0.05, ry,
               (190, 198, 188, 255))
        # bien go
        rr(428, 300, 612, 362, 14, sign_col, (255, 255, 255, 255), 4)
        txt(520, 331, sign_txt, 34)
        rr(510, 362, 530, 560, 5, (110, 78, 50, 255), OUTLINE, 3)
        # duong xi khong lo hai ben + co
        fern(70, 1010, 1.15, 1)
        fern(656, 1030, 1.2, -1)
        fern(150, 1140, 0.8, 1, LEAF_D)
        fern(580, 1150, 0.85, -1, LEAF_D)
        for i in range(14):
            gx = 30 + (i * 53) % 670
            gy_ = 1080 + (i * 37) % 170
            line([(gx, gy_), (gx - 8, gy_ - 30)], LEAF_D, 5)
            line([(gx, gy_), (gx + 9, gy_ - 34)], LEAF, 5)
        # la treo tren cung
        for i in range(6):
            x = 40 + i * 128
            line([(x, -6), (x + 26, 74)], LEAF_D, 7)
            el(x - 8, 56, x + 62, 104, LEAF if i % 2 else LEAF_L, OUTLINE, 2)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def falling_leaves(st, t, n=7, seed=0):
    for i in range(n):
        ph = ((t * 0.11 + i / n + seed * 0.07) % 1.0)
        x = 60 + ((i * 173 + seed * 61) % 600) + math.sin(t * 2 + i * 2.4) * 34
        y = 180 + ph * 760
        a = t * 3 + i * 1.7
        dx, dy = math.cos(a) * 17, math.sin(a) * 8
        st.poly([(x - dx, y - dy), (x, y - 11), (x + dx, y + dy), (x, y + 11)],
                LEAF_L if i % 2 else LEAF)
        st.line([(x - dx, y - dy), (x + dx, y + dy)], LEAF_D, 3)


def time_bubbles(st, cx, cy, t, n=7, seed=0):
    for i in range(n):
        ph = ((t * 0.35 + i / n + seed * 0.11) % 1.0)
        x = cx + math.sin(ph * 6 + i * 2.3) * 90
        y = cy - ph * 240
        r = 10 + ph * 20
        st.el(x - r, y - r, x + r, y + r, (190, 245, 230, 105),
              (255, 255, 255, int(220 * (1 - ph * 0.5))), 3)
        st.el(x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15,
              (255, 255, 255, 170))


def baby(st, cx, gy, s=1.0, t=0.0, flip=1, col=BABY, col_d=BABY_D,
         run=0.0, look_up=0.0, alpha=255, wave=False):
    """Khung long con vang xanh: than, bung, gai lung, duoi vay, chan buoc."""
    bob = abs(math.sin(t * 7 + cx * 0.05)) * 9 * run + math.sin(t * 3.2 + cx) * 3
    gy = gy - bob
    body_y = gy - 74 * s
    step = math.sin(t * 9 + cx * 0.08) * 16 * run
    c = col[:3] + (alpha,)
    cd = col_d[:3] + (alpha,)
    # duoi
    wag = math.sin(t * 5.5 + cx * 0.06) * 16
    st.poly([(cx - flip * 52 * s, body_y + 6 * s),
             (cx - flip * 128 * s, body_y + 34 * s + wag),
             (cx - flip * 58 * s, body_y + 44 * s)], c)
    # chan
    for (dx, ph) in [(-34, step), (30, -step)]:
        st.line([(cx + dx * s, body_y + 34 * s),
                 (cx + (dx + ph * 0.6) * s, gy - 8 * s)], cd, int(17 * s))
        st.el(cx + (dx + ph * 0.6 - 15) * s, gy - 16 * s,
              cx + (dx + ph * 0.6 + 19) * s, gy + 2 * s, cd)
    # than + bung
    st.el(cx - 66 * s, body_y - 52 * s, cx + 66 * s, body_y + 56 * s, c,
          OUTLINE[:3] + (alpha,), 4)
    st.el(cx - 34 * s, body_y - 16 * s, cx + 40 * s, body_y + 50 * s,
          BELLY[:3] + (alpha,))
    for i in range(3):
        st.arc(cx - 26 * s, body_y + (2 + i * 15) * s, cx + 32 * s,
               body_y + (22 + i * 15) * s, 15, 165, (214, 196, 130, alpha), 4)
    # gai lung
    for i in range(4):
        gx = cx + (-48 + i * 30) * s
        gy2 = body_y - (44 - abs(i - 1.5) * 9) * s
        st.poly([(gx - 13 * s, gy2 + 8 * s), (gx, gy2 - 24 * s),
                 (gx + 13 * s, gy2 + 8 * s)], TEAL[:3] + (alpha,))
    # dau
    hx = cx + flip * 58 * s
    hy = body_y - 58 * s - look_up * 10 * s
    st.el(hx - 46 * s, hy - 44 * s, hx + 46 * s, hy + 44 * s, c,
          OUTLINE[:3] + (alpha,), 4)
    st.el(hx + flip * 18 * s - 30 * s, hy + 2 * s, hx + flip * 18 * s + 34 * s,
          hy + 36 * s, BELLY[:3] + (alpha,))
    for i in range(3):  # chom gai tren dau
        gx = hx + (-24 + i * 24) * s
        st.poly([(gx - 10 * s, hy - 38 * s), (gx, hy - 62 * s),
                 (gx + 10 * s, hy - 38 * s)], TEAL[:3] + (alpha,))
    # mat tron xoe
    ex = hx + flip * 14 * s
    ey = hy - 10 * s - look_up * 5 * s
    blink = 1 if ((t * 0.5 + cx * 0.01) % 1.0) < 0.05 else 0
    if blink:
        st.line([(ex - 13 * s, ey), (ex + 13 * s, ey)], OUTLINE, 5)
    else:
        st.el(ex - 15 * s, ey - 17 * s, ex + 15 * s, ey + 17 * s,
              (255, 255, 255, alpha), OUTLINE[:3] + (alpha,), 3)
        st.el(ex - 7 * s + flip * 3 * s, ey - 9 * s, ex + 8 * s + flip * 3 * s,
              ey + 10 * s, (30, 34, 48, alpha))
        st.el(ex - 3 * s + flip * 3 * s, ey - 7 * s, ex + 3 * s + flip * 3 * s,
              ey - 1 * s, (255, 255, 255, alpha))
    # mui + mieng + ma hong
    st.el(hx + flip * 40 * s - 5 * s, hy + 8 * s, hx + flip * 40 * s + 5 * s,
          hy + 18 * s, cd)
    st.arc(hx + flip * 8 * s - 20 * s, hy + 8 * s, hx + flip * 8 * s + 24 * s,
           hy + 34 * s, 15, 150, OUTLINE[:3] + (alpha,), 4)
    st.el(hx - flip * 34 * s - 12 * s, hy + 8 * s, hx - flip * 34 * s + 12 * s,
          hy + 24 * s, (255, 160, 170, int(alpha * 0.75)))
    # tay nho
    if wave:
        wa = math.sin(t * 8) * 14
        st.line([(cx + flip * 44 * s, body_y - 6 * s),
                 (cx + flip * 78 * s, body_y - 52 * s + wa)], cd, int(13 * s))
        st.el(cx + flip * 78 * s - 10 * s, body_y - 62 * s + wa,
              cx + flip * 78 * s + 10 * s, body_y - 42 * s + wa, c)
    else:
        st.line([(cx + flip * 44 * s, body_y - 2 * s),
                 (cx + flip * 70 * s, body_y + 26 * s + math.sin(t * 6) * 6)],
                cd, int(13 * s))


def mom_silhouette(st, cx, cy, s, t, alpha=235):
    """Bong me khung long co dai trong guong."""
    sway = math.sin(t * 1.6) * 10 * s
    c = (38, 104, 66, alpha)
    st.poly([(cx - 90 * s, cy + 190 * s), (cx - 40 * s, cy + 20 * s),
             (cx + 30 * s + sway, cy - 90 * s), (cx + 78 * s, cy + 30 * s),
             (cx + 110 * s, cy + 190 * s)], c, outline=None)
    hx, hy = cx + 44 * s + sway, cy - 118 * s
    st.el(hx - 62 * s, hy - 48 * s, hx + 72 * s, hy + 48 * s, c, outline=None)
    st.el(hx + 34 * s, hy + 2 * s, hx + 104 * s, hy + 40 * s, c, outline=None)
    for i in range(4):
        gx = hx - 44 * s + i * 30 * s
        st.poly([(gx - 12 * s, hy - 40 * s), (gx, hy - 76 * s),
                 (gx + 12 * s, hy - 40 * s)], c, outline=None)
    st.el(cx - 34 * s, cy + 40 * s, cx + 44 * s, cy + 190 * s,
          (190, 226, 170, alpha))
    st.el(hx + 10 * s, hy - 30 * s, hx + 44 * s, hy + 6 * s,
          (255, 240, 180, alpha))
    st.el(hx + 24 * s, hy - 15 * s, hx + 34 * s, hy - 3 * s, (30, 34, 48, alpha))


def mirror(st, cx, cy, w=300, h=380, t=0.0, content="past", shake=0.0,
           fold=0.0, glow=0.0):
    """Guong hau cong qua khu: vanh, mat kinh, noi dung trong guong."""
    cx = cx + math.sin(t * 26) * 7 * shake
    cy = cy + math.cos(t * 31) * 5 * shake
    if fold > 0.5:  # guong da gap: mat sau
        st.line([(cx - 30, cy + h * 0.42), (cx - 90, cy + h * 0.78)],
                (70, 80, 96, 255), 16)
        st.el(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2,
              (52, 64, 84, 255), OUTLINE, 6)
        st.el(cx - w * 0.36, cy - h * 0.36, cx + w * 0.36, cy + h * 0.36,
              (72, 88, 112, 255), (255, 214, 64, 255), 5)
        st.text(cx, cy - 16, "GƯƠNG", 34, (255, 240, 205, 255))
        st.text(cx, cy + 26, "ĐÃ GẬP", 34, (255, 240, 205, 255))
        return (cx, cy)
    if glow > 0:
        for i in range(3):
            r = 1.06 + i * 0.09 + math.sin(t * 4) * 0.02
            st.el(cx - w / 2 * r, cy - h / 2 * r, cx + w / 2 * r,
                  cy + h / 2 * r, None,
                  (255, 230, 130, int(150 * glow * (1 - i * 0.3))), 7)
    # can guong
    st.line([(cx - w * 0.18, cy + h * 0.44), (cx - w * 0.34, cy + h * 0.80)],
            (70, 80, 96, 255), 17)
    st.el(cx - w * 0.34 - 17, cy + h * 0.80 - 17, cx - w * 0.34 + 17,
          cy + h * 0.80 + 17, (52, 64, 84, 255), OUTLINE, 4)
    # vanh + mat kinh qua khu
    st.el(cx - w / 2 - 13, cy - h / 2 - 13, cx + w / 2 + 13, cy + h / 2 + 13,
          (52, 64, 84, 255), OUTLINE, 5)
    st.el(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2,
          (150, 226, 205, 255))
    # rung co trong guong (cat theo elip xap xi bang ve gon trong)
    iw, ih = w * 0.86, h * 0.86
    st.el(cx - iw / 2, cy + ih * 0.08, cx + iw / 2, cy + ih / 2,
          (86, 176, 104, 255))
    for (fx, fs) in [(-0.34, 0.8), (0.30, 0.9), (-0.05, 0.62)]:
        bx = cx + fx * w
        by = cy + ih * 0.30
        for i in range(5):
            a = math.radians(-150 + i * 30)
            st.line([(bx, by), (bx + math.cos(a) * 74 * fs * w / 300,
                                by + math.sin(a) * 58 * fs * h / 380)],
                    LEAF_D, 7)
    if content == "past":
        # dan khung long di lai phia sau
        for i in range(2):
            px = cx - w * 0.28 + ((t * 26 + i * w * 0.42) % (w * 0.62))
            baby(st, px, cy + ih * 0.40, s=0.78 * w / 300, t=t + i * 2,
                 flip=1, run=0.7)
        mom_silhouette(st, cx - w * 0.24, cy - h * 0.06, 0.72 * w / 300, t,
                       alpha=185)
    elif content == "babies":
        for i, (dx, dy, ss) in enumerate([(-0.22, 0.02, 1.02), (0.20, -0.04, 1.12),
                                          (-0.02, 0.26, 0.95)]):
            baby(st, cx + dx * w, cy + dy * h + 60 * ss, s=ss * w / 300,
                 t=t + i * 1.7, flip=1 if i != 1 else -1, run=0.25)
    elif content == "nose":
        baby(st, cx - w * 0.02, cy + h * 0.38, s=1.30 * w / 300, t=t, flip=1,
             run=0.15)
        # mui cham mat kinh: vong rung
        for i in range(3):
            ph = ((t * 1.8 + i / 3) % 1.0)
            r = 18 + ph * 74
            st.el(cx + w * 0.30 - r, cy - h * 0.02 - r * 0.8,
                  cx + w * 0.30 + r, cy - h * 0.02 + r * 0.8, None,
                  (255, 255, 255, int(230 * (1 - ph))), 5)
    elif content == "mom_far":
        mom_silhouette(st, cx - w * 0.06, cy + h * 0.02, 0.95 * w / 300, t)
    elif content == "mom_near":
        mom_silhouette(st, cx - w * 0.10, cy + h * 0.10, 1.45 * w / 300, t)
        for i in range(3):
            ph = ((t * 1.4 + i / 3) % 1.0)
            r = 30 + ph * 110
            st.el(cx - r, cy - r * 0.8, cx + r, cy + r * 0.8, None,
                  (255, 255, 255, int(200 * (1 - ph))), 5)
    elif content == "queue":
        for i in range(3):
            px = cx - w * 0.30 + i * w * 0.28
            baby(st, px, cy + ih * 0.42, s=0.82 * w / 300, t=t + i,
                 flip=1, run=0.6, wave=(i == 2))
    # vet sang quet + vien trong
    sweep = ((t * 0.30) % 1.4) - 0.2
    sx = cx - w / 2 + sweep * w
    st.line([(sx, cy - h * 0.34), (sx - w * 0.20, cy + h * 0.34)],
            (255, 255, 255, 120), 22)
    st.el(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, None,
          (255, 214, 64, 255), 6)
    return (cx, cy)


def tongue(st, x0, y0, x1, y1, t, k=1.0):
    """Luoi khong lo tho tu guong liem sach mat kinh."""
    ext = clamp(k)
    ex, ey = lerp(x0, x1, ext), lerp(y0, y1, ext) + math.sin(t * 9) * 10
    pts = []
    for i in range(13):
        kk = i / 12
        pts.append((lerp(x0, ex, kk),
                    lerp(y0, ey, kk) + math.sin(kk * math.pi) * -46 +
                    math.sin(t * 9 + kk * 5) * 8 * kk))
    st.line(pts, PINK, 44)
    st.line(pts, (250, 170, 190, 255), 26)
    st.el(ex - 30, ey - 24, ex + 34, ey + 24, PINK, OUTLINE, 3)
    st.line([(ex - 8, ey - 4), (ex + 22, ey - 2)], (214, 96, 130, 255), 5)
    for i in range(5):  # bot sang sach bong
        a = t * 5 + i * 1.3
        st.star(ex + math.cos(a) * 52, ey + math.sin(a) * 40, 13,
                (255, 240, 150, 255))


def plate(st, gx, gy, length=340):
    st.rr(gx - length * 0.30, gy - length * 0.16, gx - length * 0.10,
          gy - length * 0.02, 8, (255, 252, 240, 255), OUTLINE, 3)
    st.text(gx - length * 0.20, gy - length * 0.09, "XE29",
            int(length * 0.085), (40, 60, 90, 255))


def notebook(st, cx, cy, w=170, ang=0.0):
    st.rr(cx - w / 2, cy - w * 0.62, cx + w / 2, cy + w * 0.62, 12,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - w * 0.62, cx + w / 2, cy - w * 0.34, 12, TEAL,
          OUTLINE, 3)
    st.text(cx, cy - w * 0.48, "SỔ TAY", int(w * 0.16))
    for i, s in enumerate(["ĐỪNG CHẠM", "MẶT KÍNH", "GƯƠNG XƯA!"]):
        st.text(cx, cy - w * 0.12 + i * w * 0.24, s, int(w * 0.135),
                RED if i == 2 else INK)


def leaf_board(st, cx, cy, w=320, t=0.0):
    """La duong xi lam bang viet dia chi mua mu."""
    sway = math.sin(t * 2.4) * 4
    st.poly([(cx - w / 2, cy), (cx - w * 0.28, cy - w * 0.34 + sway),
             (cx + w * 0.30, cy - w * 0.36), (cx + w / 2, cy - w * 0.05),
             (cx + w * 0.26, cy + w * 0.32), (cx - w * 0.30, cy + w * 0.34)],
            (120, 214, 130, 255))
    st.line([(cx - w / 2, cy), (cx + w / 2, cy - w * 0.05)], LEAF_D, 6)
    st.text(cx, cy - w * 0.16, "MŨ XE VÀNG", int(w * 0.115), (20, 80, 44, 255))
    st.text(cx, cy + w * 0.02, "HỎI TÚ NHÉ!", int(w * 0.125), RED)
    st.text(cx, cy + w * 0.18, "★ XE29 ★", int(w * 0.085),
            (20, 80, 44, 255))


def mom_head_out(st, cx, cy, s=1.0, t=0.0, point_to=None):
    """Me khung long tho dau + co qua guong, tay chi mu xe vang."""
    bob = math.sin(t * 2.2) * 8
    cy = cy + bob
    # co
    st.poly([(cx - 86 * s, cy + 210 * s), (cx - 58 * s, cy + 30 * s),
             (cx + 66 * s, cy + 20 * s), (cx + 96 * s, cy + 210 * s)], MOM)
    st.el(cx - 40 * s, cy + 60 * s, cx + 44 * s, cy + 210 * s, BELLY)
    # dau
    st.el(cx - 104 * s, cy - 96 * s, cx + 104 * s, cy + 76 * s, MOM, OUTLINE, 5)
    st.el(cx + 30 * s, cy - 6 * s, cx + 138 * s, cy + 62 * s, MOM, OUTLINE, 4)
    st.el(cx + 52 * s, cy + 16 * s, cx + 132 * s, cy + 58 * s, BELLY)
    for i in range(4):
        gx = cx + (-72 + i * 46) * s
        st.poly([(gx - 17 * s, cy - 84 * s), (gx, cy - 136 * s),
                 (gx + 17 * s, cy - 84 * s)], TEAL)
    # mat cuoi + mieng + ma
    blink = 1 if ((t * 0.45) % 1.0) < 0.05 else 0
    if blink:
        st.line([(cx + 6 * s, cy - 34 * s), (cx + 48 * s, cy - 34 * s)],
                OUTLINE, 6)
    else:
        st.el(cx + 4 * s, cy - 58 * s, cx + 52 * s, cy - 8 * s,
              (255, 255, 255, 255), OUTLINE, 4)
        st.el(cx + 20 * s, cy - 46 * s, cx + 42 * s, cy - 18 * s,
              (30, 34, 48, 255))
        st.el(cx + 26 * s, cy - 43 * s, cx + 34 * s, cy - 34 * s,
              (255, 255, 255, 255))
    st.el(cx + 104 * s, cy + 10 * s, cx + 120 * s, cy + 26 * s, MOM_D)
    st.arc(cx + 40 * s, cy + 4 * s, cx + 124 * s, cy + 62 * s, 12, 140,
           OUTLINE, 6)
    st.el(cx - 78 * s, cy + 2 * s, cx - 34 * s, cy + 34 * s,
          (255, 160, 170, 190))
    # tay chi
    if point_to:
        px, py = point_to
        mx, my = (cx + 70 * s + px) / 2, (cy + 120 * s + py) / 2 + 40
        st.line([(cx + 66 * s, cy + 116 * s), (mx, my), (px, py)], MOM_D,
                int(30 * s))
        st.el(px - 20 * s, py - 20 * s, px + 20 * s, py + 20 * s, MOM,
              OUTLINE, 3)
        for i in range(3):
            st.line([(px, py), (px + (18 + i * 6) * s, py - (14 - i * 12) * s)],
                    MOM_D, int(9 * s))


def dust(st, cx, gy, t, n=6, power=1.0):
    for i in range(n):
        ph = ((t * 1.3 + i / n) % 1.0)
        x = cx + (i - n / 2) * 44 + math.sin(i * 3.1) * 18
        y = gy - ph * 54 * power
        r = (14 + ph * 30) * power
        st.el(x - r, y - r * 0.6, x + r, y + r * 0.6,
              (216, 196, 160, int(170 * (1 - ph))))


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.03), (372, 662, 1.06))
CAM[9] = ((360, 690, 1.01), (366, 682, 1.06))
CAM[12] = ((360, 680, 1.02), (354, 674, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9
    shake_g = 0.0
    if sn in (8, 9):
        shake_g = math.sin(t * 13) * (3 if sn == 8 else 5)
    if sn == 17:
        shake_g = math.sin(t * 9) * 2.5

    kind = "rung" if sn <= 6 else ("duong" if sn <= 12 else "cong")
    st = Stage(_bg(kind))
    st.clouds(t)
    falling_leaves(st, t, n=6, seed=sn)

    if sn == 1:
        # Luoi khong lo tu guong liem sach bui, Tu giat minh
        st.scooter(500, gy + 46, length=330, wheel=0.6)
        plate(st, 500, gy + 46, 330)
        mirror(st, 508, 648, w=270, h=340, t=t, content="past", shake=0.25)
        k = seg(lt, 0.25, 1.1) * (1 - seg(lt, 2.2, 2.95) * 0.75)
        tongue(st, 470, 700, 596, 560, t, k=max(0.12, k))
        st.tu(178, gy - abs(math.sin(t * 6)) * 10, 460, expr="ngac",
              pose=talk(t, "point_up", "wide"), blink=blink_at(t), look=0.8)
        st.bubble(300, 560, "LƯỠI AI VẬY?!", 33, tail=(220, gy - 500))
        st.badge(360, 462, "LƯỠI KHỔNG LỒ LIẾM GƯƠNG!", 34, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na giai thich: guong hien rung co thoi khung long
        mirror(st, 468, 626, w=330, h=410, t=t, content="past", glow=0.5)
        time_bubbles(st, 468, 560, t, n=7)
        st.person("na", 150, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(606, gy - 60, 320, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 462, "GƯƠNG HIỆN QUÁ KHỨ!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Tour ngam khung long qua guong: xe chay cham, dan di trong guong
        mv = math.sin(t * 2.2) * 16
        st.scooter(452 + mv, gy + 46, length=360, wheel=t * 2.4)
        plate(st, 452 + mv, gy + 46, 360)
        mirror(st, 500 + mv, 620, w=310, h=390, t=t, content="past",
               glow=0.35)
        for i in range(4):  # vet toc do / la bay nguoc
            x = 660 - ((t * 190 + i * 170) % 680)
            st.line([(x, 880 + i * 42), (x + 64, 880 + i * 42)],
                    (255, 255, 255, 190), 7)
        st.tu(168, gy - abs(math.sin(t * 7.5)) * 8, 450, expr="tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.8,
              leg=leg * 0.7)
        st.bubble(300, 560, "TOUR KHỦNG LONG!", 32, tail=(220, gy - 500))
        st.badge(360, 462, "NGẮM QUA GƯƠNG HẬU NHƯ PHIM!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Dan con trong guong tien sat mat kinh, mat tron xoe
        mirror(st, 452, 632, w=350, h=430, t=t, content="babies", glow=0.45)
        time_bubbles(st, 452, 540, t, n=5, seed=2)
        st.person("bap", 158, gy, 430, expr="tit",
                  pose=talk(t, "cheer", "hold"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(618, gy - 70, 310, expr="tit", pose="wave_a",
              blink=blink_at(t), look=-0.8)
        st.bubble(196, 560, "DỄ THƯƠNG QUÁ!", 32, tail=(170, gy - 470))
        st.badge(360, 462, "KHỦNG LONG CON NHÌN MÌNH KÌA!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Na canh bao, mui con cham mat kinh, guong rung
        mirror(st, 496, 630, w=320, h=400, t=t, content="nose", shake=0.8)
        st.person("na", 152, gy, 430, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(614, gy - 66, 315, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8)
        st.bubble(268, 556, "ĐỪNG CHẠM KÍNH!", 33, tail=(190, gy - 480))
        st.badge(360, 462, "CHẠM MẶT KÍNH LÀ BƯỚC QUA!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Dan con chui qua guong chay theo xe vang
        st.scooter(560, gy + 48, length=320, wheel=t * 3.0)
        plate(st, 560, gy + 48, 320)
        mirror(st, 300, 600, w=280, h=350, t=t, content="queue", shake=0.4,
               glow=0.6)
        for i in range(3):
            k = clamp((lt - 0.5 - i * 1.1) / 4.6)
            bx = lerp(330, 500 - i * 92, ease(k, "io"))
            baby(st, bx, gy + 8 - i * 6, s=1.02 - i * 0.08, t=t + i * 1.6,
                 flip=1, run=1.0)
            if k < 0.25:
                st.sparkles(320, 700, t, n=6, rad=80)
        st.tu(168, gy - abs(math.sin(t * 8)) * 12, 440, expr="ngac",
              pose=talk(t, "wide", "point"), blink=blink_at(t), look=0.9,
              leg=leg)
        st.badge(360, 462, "CHÚNG CHUI RA NGOÀI RỒI!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Dan con vay xe vang, co dau vao yen xe tuong la me
        st.scooter(430, gy + 40, length=380, wheel=0.6)
        plate(st, 430, gy + 40, 380)
        mirror(st, 150, 596, w=210, h=270, t=t, content="past")
        for i, (bx, by, ss, fl) in enumerate([(292, gy + 12, 1.12, 1),
                                              (566, gy + 16, 1.16, -1),
                                              (430, gy + 30, 0.98, 1)]):
            baby(st, bx + math.sin(t * 3 + i * 2) * 8, by, s=ss, t=t + i * 1.4,
                 flip=fl, run=0.15)
            st.heart(bx, by - 210 - abs(math.sin(t * 3.4 + i)) * 22, 20)
        st.tu(156, gy - 40, 340, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        st.person("bap", 612, gy - 36, 335, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.badge(360, 462, "TƯỞNG XE VÀNG LÀ MẸ!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Mat dat rung, buoc chan khong lo vong tu trong guong
        mirror(st, 486, 624, w=330, h=410, t=t, content="mom_far", shake=0.55)
        dust(st, 486, gy + 30, t, n=7, power=1.0)
        st.person("na", 150 + shake_g, gy, 430, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(614 + shake_g, gy - 66, 315, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8)
        for i in range(3):  # vet rung mat dat
            y = gy + 34 + i * 30
            pts = [(60 + j * 60, y + math.sin(t * 12 + j * 1.8 + i) * 5)
                   for j in range(11)]
            st.line(pts, (90, 130, 70, 200), 6)
        st.badge(360, 462, "MẸ CHÚNG SẮP TÌM TỚI!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Bong me khong lo tien sat mat kinh
        k = seg(lt, 0.4, 8.2)
        mirror(st, 430, 626, w=lerp(320, 380, k), h=lerp(400, 460, k), t=t,
               content="mom_near", shake=0.35 + k * 0.5)
        dust(st, 430, gy + 34, t, n=8, power=1.2)
        st.tu(166 + shake_g, gy, 440, expr="lo",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.9)
        st.person("na", 616 + shake_g, gy - 74, 315, expr="lo", pose="wide",
                  blink=blink_at(t, 0.3), look=-0.8)
        st.bubble(250, 540, "NHANH LÊN NA!", 33, tail=(190, gy - 500))
        st.badge(360, 462, "MẸ SẮP BƯỚC QUA GƯƠNG!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Con leo yen xe bam chat, Tu dat xe di dau chung theo do
        mv = math.sin(t * 1.7) * 42
        st.scooter(448 + mv, gy + 44, length=370, wheel=t * 2.0)
        plate(st, 448 + mv, gy + 44, 370)
        baby(st, 400 + mv, gy - 104 + bob, s=0.94, t=t, flip=1, run=0.1)
        baby(st, 522 + mv, gy - 100 - bob, s=0.86, t=t + 1.5, flip=-1,
             run=0.1)
        baby(st, 292 + mv * 0.7, gy + 14, s=1.0, t=t + 3, flip=1, run=0.9)
        mirror(st, 640, 570, w=190, h=240, t=t, content="mom_far", shake=0.3)
        st.tu(168 + mv * 0.5, gy - abs(math.sin(t * 7.5)) * 8, 445,
              expr="lo", pose="push", blink=blink_at(t), look=0.9, leg=leg)
        st.person("bap", 614, gy - 60, 310, expr="ngac", pose="point_l",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.badge(360, 462, "BÁM CHẶT YÊN XE KHÔNG RỜI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na chi xe vang mini tren mu: nho, vang, giong me hon
        mirror(st, 580, 616, w=240, h=300, t=t, content="past", glow=0.3)
        st.tu(386, gy, 470, expr="ngac", pose=talk(t, "scratch", "point_up"),
              blink=blink_at(t), look=-0.6)
        st.sparkles(386, gy - 560, t, n=9, rad=104)
        st.rings(386, gy - 556, t, col=(255, 198, 26, 255), n=3, r0=54)
        st.person("na", 146, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        for i in range(2):
            baby(st, 520 + i * 96, gy + 16, s=0.88, t=t + i * 1.8, flip=-1,
                 run=0.15, look_up=1.0)
        st.bubble(210, 540, "XE TRÊN MŨ KÌA!", 32, tail=(190, gy - 480))
        st.badge(360, 462, "DỤ BẰNG XE MINI TRÊN MŨ!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Tu dat mu sat guong, xe con bip bip, dan con quay dau
        mirror(st, 540, 620, w=290, h=360, t=t, content="past", glow=0.55)
        st.tu(252, gy, 480, expr="tit", pose=talk(t, "point_up", "cheer"),
              blink=blink_at(t), look=0.8)
        st.rings(252, gy - 572, t, col=(255, 198, 26, 255), n=3, r0=48)
        if int(t / 0.55) % 2 == 0:
            st.bubble(170, 548, "BÍP BÍP!", 34, tail=(240, gy - 560))
        for i in range(3):
            baby(st, 160 + i * 132, gy + 18, s=0.96 - i * 0.06, t=t + i * 1.5,
                 flip=1, run=0.25, look_up=1.0)
        st.badge(360, 462, "XE CON ƠI, GIÚP MÌNH NHÉ!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Dan con xep hang theo tieng bip tien ve guong sang
        mirror(st, 566, 622, w=270, h=340, t=t, content="queue", glow=0.85)
        time_bubbles(st, 566, 530, t, n=6, seed=4)
        for i in range(3):
            k = clamp((lt - 0.4 - i * 1.3) / 6.4)
            bx = lerp(190, 452, ease(k, "io")) - i * 18
            baby(st, bx, gy + 12 + i * 8, s=1.02 - i * 0.07, t=t + i * 1.6,
                 flip=1, run=0.95, look_up=0.6)
        st.person("bap", 146, gy - 40, 350, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=0.9)
        st.tu(618, gy - 80, 300, expr="tit", pose="point_l",
              blink=blink_at(t), look=-0.8)
        st.badge(330, 462, "XẾP HÀNG VỀ PHÍA GƯƠNG!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Tung con buoc qua guong, vay duoi chao
        mirror(st, 500, 624, w=320, h=400, t=t, content="queue", glow=0.8)
        for i in range(3):
            k = clamp((lt - 0.6 - i * 2.4) / 3.2)
            bx = lerp(250, 486, ease(k, "io"))
            alpha = int(255 * (1 - clamp((k - 0.78) / 0.22) * 0.92))
            if alpha > 12:
                baby(st, bx, gy + 8 - k * 120, s=lerp(1.05, 0.72, k),
                     t=t + i * 1.6, flip=1, run=0.9, alpha=alpha,
                     wave=(k > 0.55))
            if 0.7 < k < 1.0:
                st.sparkles(486, 690, t, n=7, rad=86)
        st.person("na", 152, gy, 425, expr="tit",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(616, gy - 70, 310, expr="tit", pose="wave_a",
              blink=blink_at(t), look=-0.8)
        st.bubble(238, 546, "VỀ NHÀ AN TOÀN!", 32, tail=(180, gy - 480))
        st.badge(360, 462, "TỪNG CON MỘT BƯỚC QUA GƯƠNG!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Con cuoi qua, Tu gap guong, rung co bien mat
        k = seg(lt, 1.2, 3.4)
        if k < 0.55:
            mirror(st, 500, 624, w=320, h=400, t=t, content="queue",
                   glow=0.8 * (1 - k * 1.6))
            kk = clamp(lt / 2.6)
            baby(st, lerp(330, 486, ease(kk, "io")), gy + 8 - kk * 120,
                 s=lerp(0.9, 0.6, kk), t=t, flip=1, run=0.9, wave=True,
                 alpha=int(255 * (1 - clamp((kk - 0.8) / 0.2) * 0.92)))
        else:
            mirror(st, 500, 624, w=300, h=380, t=t, content="past", fold=1)
            st.sparkles(500, 620, t, n=8, rad=150)
        st.scooter(500, gy + 48, length=330, wheel=0.6)
        plate(st, 500, gy + 48, 330)
        st.tu(182, gy - abs(math.sin(t * 6)) * (10 if k > 0.55 else 0), 455,
              expr="tit", pose=talk(t, "point", "cheer"), blink=blink_at(t),
              look=0.9)
        st.badge(360, 462, "ĐÓNG GƯƠNG LẠI THÔI!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Bap om nguc tim dap, Na ghi so tay
        mirror(st, 612, 576, w=180, h=228, t=t, content="past", fold=1)
        st.person("bap", 430, gy, 440, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.6), look=-0.5)
        th = 1 + abs(math.sin(t * 5.2)) * 0.35
        st.heart(486, gy - 268, int(30 * th), (232, 64, 64, 255))
        for i in range(3):
            ph = ((t * 1.6 + i / 3) % 1.0)
            r = 30 + ph * 66
            st.arc(486 - r, gy - 268 - r, 486 + r, gy - 268 + r, -60, 60,
                   (232, 64, 64, int(210 * (1 - ph))), 6)
            st.arc(486 - r, gy - 268 - r, 486 + r, gy - 268 + r, 120, 240,
                   (232, 64, 64, int(210 * (1 - ph))), 6)
        st.person("na", 146, gy, 425, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.3), look=0.7)
        notebook(st, 238, gy - 232 + bob, w=160)
        st.tu(612, gy - 70, 310, expr="tit", pose="wave_a",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 462, "TIM VẪN ĐẬP THÌNH THỊCH!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Guong rung, dau khong lo hien dan (slow-mo cang)
        k = seg(lt, 0.6, 8.4)
        mirror(st, 452, 622, w=lerp(300, 360, k), h=lerp(380, 450, k), t=t * 0.7,
               content="mom_near", shake=0.3 + k * 0.45)
        time_bubbles(st, 452, 520, t * 0.7, n=6, seed=6)
        st.tu(168 + shake_g, gy, 445, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9)
        st.person("na", 616 + shake_g, gy - 74, 315, expr="ngac",
                  pose="point_l", blink=blink_at(t, 0.3), look=-0.8)
        st.bubble(258, 540, "GƯƠNG RUNG KÌA!", 33, tail=(196, gy - 500))
        st.badge(360, 462, "CÓ GÌ ĐANG TỚI BÊN KIA…", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Me tho dau qua guong chi mu, Tu viet dia chi len la
        mirror(st, 498, 622, w=340, h=420, t=t, content="past", glow=0.5)
        mom_head_out(st, 500, 592, s=1.12, t=t, point_to=(258, 540))
        st.tu(168, gy, 450, expr="tit", pose=talk(t, "point_up", "cheer"),
              blink=blink_at(t), look=0.8)
        st.sparkles(168, gy - 556, t, n=7, rad=92)
        leaf_board(st, 404, gy - 112 + bob, w=308, t=t)
        baby(st, 596, gy + 18, s=0.86, t=t + 2, flip=-1, run=0.2, wave=True)
        st.bubble(588, 502, "MŨ ĐẸP QUÁ!", 30, tail=(556, 566))
        st.badge(330, 462, "XIN ĐỊA CHỈ MUA MŨ LUÔN!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.2:
            st.badge(360, 542, "XE CỘ HOẠT HÌNH • XE29", 34, RED,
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
    txt = "XE29 • TOUR NGẮM KHỦNG LONG"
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
FOREST_KEYS = [(0, 0.8), (23, 0.85), (43, 0.95), (62, 1.0), (80, 0.9),
               (98, 0.85), (116, 0.8), (134, 0.7), (143, 0.85), (161, 0.75)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(29)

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

    def lick(t0, gain=0.20, pan=0.3):
        """Luoi liem guong: wet sweep tram -> cao + pop sach bong."""
        add(noise(0.7, gain * 0.8, sweep=(26, 5), decay=0.5), t0, pan=pan)
        add(tone(320, 880, 0.55, gain * 0.7, "sine", decay=0.4), t0 + 0.08,
            pan=pan)
        add(tone(1250, 1900, 0.16, gain * 0.55, "pluck", decay=0.1),
            t0 + 0.62, pan=pan)

    def chirp(t0, count=5, gain=0.13, pan=0.0, base=1750):
        """Khung long con keu chit chit."""
        for i in range(count):
            f = base + (i % 3) * 260
            add(tone(f, f * 1.35, 0.11, gain, "sine", decay=0.07),
                t0 + i * 0.21, pan=pan + (i % 3 - 1) * 0.25)

    def stomp(t0, count=3, gain=0.30, gap=1.15):
        """Buoc chan khong lo: boom tram + rung dat."""
        for i in range(count):
            add(tone(72, 44, 0.55, gain, "sine", decay=0.34), t0 + i * gap)
            add(noise(0.4, gain * 0.45, lp=60, decay=0.28), t0 + i * gap)

    def mirror_chime(t0, gain=0.13, up=True):
        notes = [659, 880, 1175, 1568] if up else [1568, 1175, 880, 659]
        for i, f in enumerate(notes):
            add(tone(f, f, 0.42, gain, "pluck", decay=0.26), t0 + i * 0.13)

    def ripple(t0, gain=0.12):
        for i in range(4):
            add(tone(980 + i * 180, 700 + i * 120, 0.3, gain * (1 - i * 0.15),
                     "sine", decay=0.2), t0 + i * 0.34)

    def pop(t0, gain=0.24, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def bip(t0, count=4, gain=0.14):
        """Coi bip bip xe vang mini tren mu (theo kich ban)."""
        for i in range(count):
            add(tone(1320, 1320, 0.13, gain, "square", decay=0.09),
                t0 + i * 0.55)

    def engine(t0, dur=3.0, gain=0.12):
        for i, (f0, f1) in enumerate([(85, 140), (110, 180), (130, 200),
                                      (145, 105)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.3, lp=22), t0 + i * dur / 4)

    def run_steps(t0, count=10, gain=0.10, pan=0.0):
        for i in range(count):
            add(noise(0.09, gain, lp=26, decay=0.06), t0 + i * 0.24,
                pan=pan + (i % 3 - 1) * 0.3)
            add(tone(190, 120, 0.09, gain * 0.7, "sine", decay=0.05),
                t0 + i * 0.24, pan=pan)

    def heart(t0, count=6, gain=0.20):
        for i in range(count):
            add(tone(64, 48, 0.22, gain, "sine", decay=0.14), t0 + i * 0.72)
            add(tone(58, 44, 0.18, gain * 0.75, "sine", decay=0.12),
                t0 + i * 0.72 + 0.24)

    def mom_rumble(t0, dur=2.6, gain=0.20):
        add(tone(92, 128, dur, gain, "sine", decay=dur * 0.8), t0)
        add(tone(138, 184, dur * 0.8, gain * 0.55, "sine", decay=dur * 0.6),
            t0 + 0.2)
        add(noise(dur, gain * 0.35, lp=70, decay=dur * 0.7), t0)

    def clack(t0, gain=0.22):
        add(noise(0.08, gain, lp=8, decay=0.04), t0)
        add(tone(340, 170, 0.14, gain * 0.8, "sine", decay=0.07), t0)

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

    # ---------- nhac nen ke thua NHAC-029 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-029*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.94), (53, 0.98), (71, 0.92),
                     (89, 0.95), (107, 1.0), (125, 0.98), (143, 1.0),
                     (161, 0.9)]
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

    # ---------- nen rung lien tuc: la xao nhe + chim hot rai rac
    tt = np.arange(n) / SR
    f_env = np.array([track(float(x), FOREST_KEYS) for x in tt[::441]])
    f_env = np.interp(tt, tt[::441], f_env)
    swell = 0.7 + 0.3 * np.sin(2 * np.pi * tt / 5.1) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(34) / 34, mode="same") * math.sqrt(34)
        hp = raw - np.convolve(raw, np.ones(90) / 90, mode="same")
        mix[:, ch] += (lp * 0.055 + hp * 0.016) * f_env * swell
    for bt in range(2, 158, 7):
        bird(bt + (bt % 3) * 0.7, gain=0.045, pan=-0.5 + (bt % 4) * 0.33)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-113*.wav", 0.3, 0.9)      # mo man luoi liem guong
    asset_at("assets/sfx/SFX-114*.wav", 33.4, 0.85)    # luat cham mat kinh
    asset_at("assets/sfx/SFX-115*.wav", 43.4, 0.85)    # rac roi dan con chui ra
    asset_at("assets/sfx/SFX-116*.wav", 152.4, 0.9)    # chot me xin dia chi mu

    # ---------- SFX synth theo canh
    lick(0.5, 0.22, pan=0.3)                           # 1 luoi liem guong
    pop(1.5, 0.18, pan=-0.3)
    mirror_chime(3.5, 0.13)                            # 2 guong hien qua khu
    chirp(5.4, 5, 0.10, pan=0.3)
    stomp(8.4, 2, 0.20, gap=1.4)
    engine(13.5, 3.2, 0.11)                            # 3 tour chay cham
    chirp(16.4, 6, 0.11, pan=0.2)
    stomp(19.4, 2, 0.22, gap=1.4)
    chirp(23.5, 7, 0.13, pan=0.3)                      # 4 dan con sat kinh
    ripple(27.4, 0.11)
    ripple(33.6, 0.14)                                 # 5 mui cham mat kinh
    chirp(36.4, 5, 0.12, pan=0.3)
    pop(40.4, 0.20, pan=0.3)
    pop(43.7, 0.24)                                    # 6 chui qua guong
    pop(44.8, 0.22, pan=-0.2)
    pop(45.9, 0.22, pan=0.2)
    run_steps(46.4, 12, 0.11)
    chirp(47.4, 8, 0.13)
    chirp(53.6, 7, 0.12)                               # 7 co dau vao yen xe
    lick(56.4, 0.14, pan=0.2)
    arp(59.4, [659, 784, 988], 0.14, 0.10)
    stomp(62.6, 4, 0.30, gap=1.25)                     # 8 buoc chan khong lo
    mom_rumble(66.4, 2.4, 0.16)
    chirp(68.4, 4, 0.09)
    stomp(71.5, 4, 0.34, gap=1.15)                     # 9 me tien sat kinh
    ripple(74.4, 0.13)
    mom_rumble(76.4, 2.8, 0.20)
    chirp(80.6, 6, 0.12)                               # 10 bam yen xe
    engine(83.4, 2.8, 0.10)
    run_steps(85.4, 8, 0.09)
    arp(89.6, [523, 659, 784, 988], 0.13, 0.11)        # 11 y tuong xe tren mu
    bip(92.4, 3, 0.11)
    chirp(95.4, 4, 0.10)
    bip(98.6, 8, 0.15)                                 # 12 xe con bip bip
    chirp(101.4, 6, 0.12)
    bip(104.6, 3, 0.12)
    run_steps(107.6, 14, 0.11)                         # 13 xep hang ve guong
    bip(109.4, 5, 0.12)
    chirp(112.4, 7, 0.12)
    mirror_chime(114.4, 0.12)
    pop(117.4, 0.20, pan=0.3)                          # 14 tung con qua guong
    pop(119.8, 0.20, pan=0.3)
    pop(122.2, 0.20, pan=0.3)
    chirp(118.4, 5, 0.10, pan=0.3)
    cheer(123.4, 5, 0.10)
    pop(126.4, 0.22, pan=0.3)                          # 15 con cuoi + gap guong
    clack(128.6, 0.24)
    mirror_chime(129.2, 0.11, up=False)
    cheer(131.4, 6, 0.11)
    heart(134.6, 8, 0.20)                              # 16 tim dap thinh thich
    arp(139.4, [659, 784, 988], 0.15, 0.09)
    ripple(143.6, 0.13)                                # 17 guong rung lai
    stomp(146.4, 3, 0.28, gap=1.3)
    mom_rumble(148.4, 3.0, 0.20)
    pop(152.7, 0.24, pan=0.2)                          # 18 me tho dau ra
    mom_rumble(153.4, 2.2, 0.16)
    chirp(155.4, 5, 0.11)
    cheer(156.4, 7, 0.12)
    arp(158.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    st = Stage(_bg("rung"))
    st.clouds(1.6)
    falling_leaves(st, 1.6, n=6, seed=29)
    mirror(st, 472, 820, w=330, h=410, t=1.6, content="babies", glow=0.6)
    tongue(st, 430, 880, 560, 740, 1.6, k=0.9)
    baby(st, 540, 1120, s=1.0, t=1.6, flip=-1, run=0.4, wave=True)
    baby(st, 386, 1140, s=0.85, t=3.1, flip=1, run=0.4)
    st.tu(176, 1106, 490, expr="ngac", pose="point_up", blink=0, look=0.8)
    st.sparkles(176, 540, 1.6, n=8, rad=96)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("TOUR NGẮM", (255, 214, 64)),
                                    ("KHỦNG LONG", (255, 255, 255)),
                                    ("BẰNG GƯƠNG HẬU!", (140, 240, 200)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE29", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "LƯỠI KHỔNG LỒ LIẾM GƯƠNG!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(28, 116, 62, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE29.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE29"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE29.mp4", "srt": "XE29.srt",
                    "thumbnail": "XE29.jpg", "seo_json": "XE29-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE29.json",
                    "engine": "engine/render_xe29.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 66.5, 75.5, 84.5, 93.5, 102.5,
             111.5, 120.5, 129.5, 138.5, 147.5, 156.5]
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
