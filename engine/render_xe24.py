"""Render tron tap XE24 "Chiec phao muon lam banh xe" (162s, 18 canh,
kich-ban/XE24.json). Ve 540x960 @15fps khung duy nhat, scale 1080x1920
@30fps khi ghep (nhu XE19).
Gag: phao vit gan truc banh xe tren mu -> xe lon di lach bach nhu vit,
thich nuoc, gan chan vit boi keo be do boi vao bo, thao phao xe di thang,
chot hai: xe ngoi xuong cat de ra qua bong ban trang.
Am thanh: NHAC-024 loop + song bien nen + SFX synth (phao chit chit,
lach bach, song vo, te nuoc, boi dap chan vit, bong ban nay) + SFX ke
thua xe24 (SFX-093..096).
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

# Chi cuu ho bai tam: ao do, quan trang, mu do chu thap trang
chars.DESIGNS["cuuho"] = dict(top=(232, 64, 64, 255), top_sh=(196, 44, 52, 255),
                              pants=(250, 250, 246, 255), shoe=(232, 64, 64, 255),
                              hair="ponytail", chubby=1.0,
                              skin=(255, 206, 166, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE24.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chị cứu hộ bãi tắm": (255, 120, 120)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
DUCK = (255, 214, 48, 255)
DUCK_SH = (240, 178, 24, 255)
BEAK = (255, 138, 42, 255)
SEA = (32, 160, 205, 255)
SEA_D = (20, 120, 180, 255)
FOAM = (245, 253, 255, 255)
SAND = (250, 226, 168, 255)
SAND_D = (238, 204, 132, 255)
WOOD = (186, 138, 88, 255)
WOOD_D = (140, 98, 60, 255)
PINK = (240, 110, 170, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="bai"):
    key = ("bg24", kind)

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

        def sky():
            top, bot = (70, 165, 240), (205, 242, 252)
            for i in range(9):
                k = i / 8
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 52), W, X((i + 1) * 52)], fill=col)
            for i in range(8):                       # mat troi
                a = i * math.pi / 4
                line([(96 + math.cos(a) * 58, 92 + math.sin(a) * 58),
                      (96 + math.cos(a) * 80, 92 + math.sin(a) * 80)],
                     (255, 214, 64, 255), 7)
            el(44, 40, 148, 144, (255, 224, 92, 255), OUTLINE, 4)
            el(64, 60, 128, 124, (255, 242, 166, 255))
            # dao xa + thuyen buom
            poly([(520, 468), (600, 420), (690, 468)], (96, 176, 130, 255))
            poly([(212, 452), (212, 392), (258, 452)], (255, 255, 255, 255))
            poly([(206, 452), (206, 406), (172, 452)], (255, 240, 205, 255))
            poly([(158, 452), (272, 452), (248, 478), (182, 478)],
                 (176, 84, 62, 255))

        def sea(y0, y1):
            for i in range(8):
                k = i / 7
                col = tuple(int(lerp(SEA_D[j], (96, 205, 235)[j], k))
                            for j in range(3))
                d.rectangle([0, X(y0 + (y1 - y0) * i / 8), W,
                             X(y0 + (y1 - y0) * (i + 1) / 8)], fill=col)
            for i in range(9):                       # gon song trang
                wx = 30 + (i * 83) % 660
                wy = y0 + 26 + (i * 47) % max(40, int(y1 - y0 - 60))
                line([(wx, wy), (wx + 34, wy - 8), (wx + 68, wy)],
                     (255, 255, 255, 190), 6)

        def sand(y0):
            d.rectangle([0, X(y0), W, H], fill=SAND[:3])
            for i in range(10):
                sx = 24 + (i * 97) % 660
                sy = y0 + 40 + (i * 61) % 300
                el(sx, sy, sx + 46, sy + 12, SAND_D)
            for (sx, sy) in [(70, 1150), (640, 1120), (560, 1210)]:
                el(sx - 16, sy - 10, sx + 16, sy + 12, PINK, OUTLINE, 2)
                line([(sx - 12, sy + 2), (sx + 12, sy + 2)],
                     (255, 255, 255, 255), 4)

        def umbrella(cx, cy, s=1.0, c1=RED):
            line([(cx, cy), (cx + 26 * s, cy + 250 * s)], WOOD_D, 9)
            for i in range(6):
                a0 = math.pi + i * math.pi / 6
                a1 = math.pi + (i + 1) * math.pi / 6
                poly([(cx, cy),
                      (cx + math.cos(a0) * 150 * s, cy + math.sin(a0) * 92 * s),
                      (cx + math.cos(a1) * 150 * s, cy + math.sin(a1) * 92 * s)],
                     c1 if i % 2 == 0 else (255, 246, 226, 255))

        def palm(cx, cy, s=1.0):
            pts = [(cx + math.sin(k * 1.2) * 26 * s, cy - k * 230 * s)
                   for k in [i / 8 for i in range(9)]]
            line(pts, (150, 104, 66, 255), 17)
            tx, ty = pts[-1]
            for i in range(6):
                a = math.pi * (0.08 + i * 0.17)
                ex, ey = tx + math.cos(a) * 128 * s, ty - math.sin(a) * 74 * s + 40 * s
                line([(tx, ty), ((tx + ex) / 2, ty - 56 * s), (ex, ey)],
                     (52, 170, 92, 255), 13)
            el(tx - 20 * s, ty - 4, tx + 4, ty + 22 * s, (120, 84, 48, 255),
               OUTLINE, 2)
            el(tx + 2, ty - 2, tx + 26 * s, ty + 22 * s, (120, 84, 48, 255),
               OUTLINE, 2)

        def sign(cx, cy, s, col=TEAL):
            rr(cx - 128, cy - 34, cx + 128, cy + 34, 16, col,
               (255, 255, 255, 255), 4)
            txt(cx, cy, s, 36)
            rr(cx - 9, cy + 34, cx + 9, cy + 150, 5, WOOD_D, OUTLINE, 3)

        if kind == "bai":
            sky(); sea(462, 800); sand(800)
            umbrella(118, 690, 0.92)
            palm(668, 880, 1.0)
            sign(560, 556, "BÃI TẮM")
            # ghe cuu ho cao ben trai
            for px in (36, 150):
                line([(px, 980), (px + 26, 790)], WOOD_D, 11)
                line([(px + 52, 980), (px + 26, 790)], WOOD_D, 11)
            rr(28, 756, 190, 792, 8, WOOD, OUTLINE, 3)
            rr(44, 676, 174, 756, 8, (255, 240, 205, 255), OUTLINE, 3)
            poly([(28, 676), (109, 612), (190, 676)], RED)
            txt(109, 716, "CỨU HỘ", 30, RED)
            return img.convert("RGBA")

        if kind == "mep":
            sky(); sea(462, 1010); sand(1010)
            umbrella(96, 640, 0.8, c1=TEAL)
            palm(672, 900, 0.95)
            sign(566, 548, "MÉP NƯỚC")
            return img.convert("RGBA")

        # cat: bai cat kho, bien xa phia tren
        sky(); sea(462, 700); sand(700)
        umbrella(112, 640, 0.95, c1=(255, 150, 60, 255))
        umbrella(626, 620, 0.8, c1=PINK)
        palm(664, 880, 1.05)
        sign(360, 540, "BÃI CÁT")
        # xo + xeng do choi
        poly([(58, 1086), (122, 1086), (112, 1156), (68, 1156)], TEAL)
        line([(58, 1086), (90, 1050), (122, 1086)], WOOD_D, 6)
        line([(150, 1150), (196, 1096)], WOOD_D, 9)
        poly([(196, 1096), (232, 1078), (240, 1114), (206, 1128)], RED)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- gag vit
def duck_float(st, cx, cy, s=110, ang=0.0, proud=0.0):
    """Phao vit vang: vong phao + dau vit mo cam + canh + duoi."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    # duoi cong len sau
    st.poly([P(-s * 0.52, -s * 0.06), P(-s * 0.86, -s * 0.42),
             P(-s * 0.60, s * 0.16)], DUCK_SH)
    # vong phao (ellipse outline day, lo giua trong)
    st.d.ellipse([D(cx - s * 0.62), D(cy - s * 0.34),
                  D(cx + s * 0.62), D(cy + s * 0.40)],
                 outline=DUCK, width=max(2, int(s * 0.34 * S)))
    st.d.ellipse([D(cx - s * 0.62), D(cy - s * 0.34),
                  D(cx + s * 0.62), D(cy + s * 0.40)],
                 outline=OUTLINE, width=max(1, int(3 * S)))
    st.d.ellipse([D(cx - s * 0.34), D(cy - s * 0.14),
                  D(cx + s * 0.34), D(cy + s * 0.20)],
                 outline=DUCK_SH, width=max(1, int(3 * S)))
    # soc trang tren vong
    for dx in (-0.42, 0.42):
        x, y = P(dx * s, s * 0.30)
        st.line([(x - s * 0.10, y - s * 0.12), (x + s * 0.06, y + s * 0.12)],
                (255, 255, 255, 255), max(4, int(s * 0.10)))
    # canh
    st.poly([P(-s * 0.30, -s * 0.10), P(s * 0.06, -s * 0.30),
             P(s * 0.20, s * 0.02), P(-s * 0.16, s * 0.10)], DUCK_SH)
    # co + dau
    hx, hy = P(s * 0.44, -s * (0.52 + 0.10 * proud))
    st.line([P(s * 0.34, -s * 0.10), (hx, hy + s * 0.16)], DUCK,
            max(6, int(s * 0.30)))
    st.el(hx - s * 0.27, hy - s * 0.27, hx + s * 0.27, hy + s * 0.27,
          DUCK, OUTLINE, 3)
    st.poly([(hx - s * 0.06, hy - s * 0.30), (hx + s * 0.10, hy - s * 0.46),
             (hx + s * 0.16, hy - s * 0.26)], DUCK_SH)   # chom long
    # mo cam
    st.poly([(hx + s * 0.16, hy - s * 0.06), (hx + s * 0.52, hy + s * 0.02),
             (hx + s * 0.16, hy + s * 0.16)], BEAK)
    st.line([(hx + s * 0.18, hy + s * 0.05), (hx + s * 0.48, hy + s * 0.03)],
            (214, 102, 24, 255), 4)
    # mat + ma hong
    st.el(hx + s * 0.02, hy - s * 0.16, hx + s * 0.20, hy + s * 0.02,
          (255, 255, 255, 255), OUTLINE, 2)
    st.el(hx + s * 0.07, hy - s * 0.11, hx + s * 0.17, hy - s * 0.01,
          (30, 32, 42, 255))
    st.el(hx - s * 0.22, hy + s * 0.06, hx - s * 0.04, hy + s * 0.18,
          (255, 150, 160, 220))
    return (hx, hy)


def flipper(st, cx, cy, ang=0.0, s=64):
    """Chan vit cam co mang, gan truc banh xe."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    pts = [P(0, 0), P(s * 0.55, -s * 0.34), P(s * 0.72, -s * 0.10),
           P(s * 0.98, -s * 0.16), P(s * 0.92, s * 0.14),
           P(s * 0.60, s * 0.20), P(s * 0.52, s * 0.40), P(s * 0.16, s * 0.22)]
    st.poly(pts, BEAK)
    st.line([P(s * 0.08, s * 0.02), P(s * 0.86, -s * 0.04)],
            (214, 102, 24, 255), 4)
    st.el(cx - 11, cy - 11, cx + 11, cy + 11, (90, 100, 120, 255), OUTLINE, 3)


def feathers(st, cx, cy, t, n=6, rad=110):
    for i in range(n):
        ph = ((t * 0.5 + i / n) % 1.0)
        x = cx + math.sin(i * 2.4 + t * 1.6) * rad
        y = cy - ph * 170 + math.sin(t * 3 + i * 2) * 12
        a = t * 2.4 + i * 1.7
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca)
               for dx, dy in [(-24, 0), (-6, -11), (24, 0), (-6, 11)]]
        st.poly(pts, (255, 240, 170, int(235 * (1 - ph * 0.6))))


def bubbles(st, cx, cy, t, n=8, rad=90, rise=150):
    for i in range(n):
        ph = ((t * 0.6 + i / n) % 1.0)
        x = cx + math.sin(i * 2.7 + t * 2.2) * rad
        y = cy - ph * rise
        r = 7 + ph * 15
        st.el(x - r, y - r, x + r, y + r, (200, 240, 255, int(120 * (1 - ph))),
              (255, 255, 255, int(220 * (1 - ph))), 3)
        st.el(x - r * 0.4, y - r * 0.5, x - r * 0.05, y - r * 0.15,
              (255, 255, 255, int(200 * (1 - ph))))


def splash(st, cx, cy, t, n=12, power=1.0):
    for i in range(n):
        ph = ((t * 1.5 + i / n) % 1.0)
        a = math.pi * (0.12 + 0.76 * (i % 6) / 5)
        dist = ph * 130 * power
        x = cx + math.cos(a) * dist * (1 if i < 6 else -1) * 0.9
        y = cy - math.sin(a) * dist * 0.75 + ph * ph * 70
        r = (13 - ph * 7) * power
        st.el(x - r, y - r, x + r, y + r,
              (170, 228, 252, int(235 * (1 - ph))), OUTLINE, 2)


def foam_line(st, y, t, amp=10, alpha=235):
    pts = [(x, y + math.sin(x * 0.018 + t * 2.6) * amp)
           for x in range(-20, 761, 40)]
    st.line(pts, (255, 255, 255, alpha), 13)
    pts2 = [(x, y + 26 + math.sin(x * 0.02 - t * 2.1) * amp * 0.8)
            for x in range(-20, 761, 40)]
    st.line(pts2, (255, 255, 255, int(alpha * 0.65)), 9)


def raft(st, cx, cy, w=330, t=0.0, tilt=0.0):
    """Be do boi: ong phao soc, san be, bong bien + thung lanh."""
    bob = math.sin(t * 2.2) * 7
    cy = cy + bob
    ca, sa = math.cos(tilt), math.sin(tilt)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    st.poly([P(-w / 2, -34), P(w / 2, -34), P(w / 2 - 26, 44),
             P(-w / 2 + 26, 44)], (120, 205, 240, 255))
    cols = [PINK, (255, 246, 226, 255), TEAL, (255, 246, 226, 255), PINK]
    for i, col in enumerate(cols):
        x0 = -w / 2 + i * w / 5
        st.poly([P(x0, -52), P(x0 + w / 5, -52), P(x0 + w / 5 - 8, 6),
                 P(x0 + 8, 6)], col)
    st.poly([P(-w / 2 + 34, -30), P(w / 2 - 34, -30), P(w / 2 - 52, 30),
             P(-w / 2 + 52, 30)], (255, 240, 205, 255))
    # bong bien
    bx, by = P(-w * 0.26, -78)
    st.el(bx - 44, by - 44, bx + 44, by + 44, (255, 255, 255, 255), OUTLINE, 3)
    st.arc(bx - 44, by - 44, bx + 44, by + 44, 200, 340, RED, 26)
    st.arc(bx - 44, by - 44, bx + 44, by + 44, 20, 160, TEAL, 26)
    st.el(bx - 13, by - 13, bx + 13, by + 13, GOLD, OUTLINE, 2)
    # thung lanh + khan tam
    tx, ty = P(w * 0.24, -62)
    st.rr(tx - 52, ty - 34, tx + 52, ty + 30, 10, (96, 180, 235, 255),
          OUTLINE, 3)
    st.rr(tx - 58, ty - 52, tx + 58, ty - 30, 9, (255, 255, 255, 255),
          OUTLINE, 3)
    st.poly([P(-w * 0.05, -34), P(w * 0.10, -34), P(w * 0.08, 26),
             P(-w * 0.03, 26)], (255, 170, 80, 255))
    return cy


def plate(st, gx, gy, length=340, code="XE24"):
    px, py = gx - length * 0.44, gy - length * 0.34
    st.rr(px - 52, py - 26, px + 52, py + 26, 8, (255, 255, 255, 255),
          OUTLINE, 3)
    st.text(px, py, code, 34, INK)


def cuu_ho(st, gx, gy, h=425, expr="cuoi", pose="hold", blink=0, look=0.0,
           buoy=False):
    """Chi cuu ho: mu do chu thap trang, coi, phao cuu sinh."""
    st.person("cuuho", gx, gy, h, expr=expr, pose=pose, blink=blink, look=look)
    hy = gy - h * 0.985
    dome = [(gx + math.cos(a) * h * 0.26, hy + 4 - math.sin(a) * h * 0.20)
            for a in [math.pi * i / 12 for i in range(13)]]
    st.poly(dome, RED)
    st.line([(gx - h * 0.28, hy + 6), (gx + h * 0.28, hy + 6)],
            (196, 44, 52, 255), 13)
    st.rr(gx - 9, hy - h * 0.155, gx + 9, hy - h * 0.055, 4,
          (255, 255, 255, 255))
    st.rr(gx - 26, hy - h * 0.125, gx + 26, hy - h * 0.085, 4,
          (255, 255, 255, 255))
    # coi treo co
    st.line([(gx - h * 0.10, gy - h * 0.60), (gx, gy - h * 0.47)],
            (60, 66, 82, 255), 5)
    st.line([(gx + h * 0.10, gy - h * 0.60), (gx, gy - h * 0.47)],
            (60, 66, 82, 255), 5)
    st.el(gx - 15, gy - h * 0.50, gx + 15, gy - h * 0.43, GOLD, OUTLINE, 2)
    if buoy:
        bx, by = gx - h * 0.36, gy - h * 0.42
        st.d.ellipse([D(bx - 62), D(by - 62), D(bx + 62), D(by + 62)],
                     outline=(255, 255, 255, 255), width=int(34 * S))
        for a0 in (20, 110, 200, 290):
            st.arc(bx - 62, by - 62, bx + 62, by + 62, a0, a0 + 44, RED, 34)
        st.d.ellipse([D(bx - 62), D(by - 62), D(bx + 62), D(by + 62)],
                     outline=OUTLINE, width=max(1, int(3 * S)))


def basket_duck(st, gx, gy, length=340, t=0.0, sad=False):
    """Gio truoc xe + phao vit nam trong gio."""
    bx, by = gx + length * 0.40, gy - length * 0.52
    duck_float(st, bx, by - 34 + math.sin(t * 3) * 3, s=92,
               ang=math.sin(t * 2) * 0.06, proud=0 if sad else 0.6)
    st.poly([(bx - 66, by - 18), (bx + 66, by - 18), (bx + 50, by + 58),
             (bx - 50, by + 58)], (196, 148, 92, 255))
    for i in range(4):
        st.line([(bx - 62 + i * 8, by + i * 18), (bx + 62 - i * 8, by + i * 18)],
                (150, 104, 60, 255), 5)
    for i in range(5):
        st.line([(bx - 48 + i * 24, by - 16), (bx - 38 + i * 19, by + 56)],
                (150, 104, 60, 255), 5)
    st.rr(bx - 72, by - 30, bx + 72, by - 12, 8, (170, 120, 72, 255),
          OUTLINE, 3)


def waddle_scooter(st, gx, gy, length, t, feet=False, swim=False):
    """Xe lach bach: lac trai phai, nhay bob, chan vit dap."""
    tilt = math.sin(t * 6.4) * 5.5
    bob = abs(math.sin(t * 6.4)) * 12
    st.scooter(gx, gy - bob, length=length, wheel=t * 2.2, tilt=tilt)
    plate(st, gx, gy - bob, length)
    if feet:
        for i, dx in enumerate((-0.36, 0.36)):
            fx = gx + dx * length
            fy = gy - bob - length * 0.10
            flipper(st, fx, fy, ang=math.sin(t * 6.4 + i * math.pi) * 0.85,
                    s=length * 0.24)
    if swim:
        splash(st, gx - length * 0.42, gy - 6, t, n=10, power=0.9)
        splash(st, gx + length * 0.40, gy - 6, t + 0.3, n=8, power=0.7)
    return tilt


def diagram(st, cx, cy, t):
    """Bang so do Na ve: truc + phao vit -> xe hoc theo vit."""
    st.rr(cx - 222, cy - 168, cx + 222, cy + 168, 18,
          (255, 252, 244, 255), OUTLINE, 4)
    st.text(cx + 34, cy - 132, "TRỤC + PHAO = XE HỌC VỊT", 27, INK)
    # banh xe + truc
    st.el(cx - 196, cy - 66, cx - 76, cy + 54, (52, 56, 68, 255), OUTLINE, 3)
    st.el(cx - 172, cy - 42, cx - 100, cy + 30, (200, 212, 228, 255),
          OUTLINE, 3)
    for i in range(4):
        a = t * 2.4 + i * math.pi / 2
        st.line([(cx - 136, cy - 6),
                 (cx - 136 + math.cos(a) * 52, cy - 6 + math.sin(a) * 52)],
                (90, 100, 120, 255), 8)
    st.el(cx - 152, cy - 22, cx - 120, cy + 10, GOLD, OUTLINE, 3)
    duck_float(st, cx - 136, cy - 66, s=72, ang=math.sin(t * 3) * 0.08)
    st.line([(cx - 52, cy - 6), (cx + 6, cy - 6)], RED, 11)
    st.poly([(cx + 6, cy - 26), (cx + 44, cy - 6), (cx + 6, cy + 14)], RED)
    st.scooter(cx + 140, cy + 62, length=190, wheel=t * 2,
               tilt=math.sin(t * 6.4) * 6, shadow=False)
    flipper(st, cx + 140 - 68, cy + 44, ang=math.sin(t * 6.4) * 0.8, s=52)
    flipper(st, cx + 140 + 68, cy + 44,
            ang=math.sin(t * 6.4 + math.pi) * 0.8, s=52)
    st.text(cx - 136, cy + 96, "gắn trục", 27, INK)
    st.text(cx + 140, cy + 118, "lạch bạch", 27, RED)


def sweat(st, cx, cy, t, n=5):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 3
        x, y = cx + math.cos(a) * 80, cy + math.sin(a) * 52 \
            - abs(math.sin(t * 5 + i)) * 14
        st.poly([(x, y - 17), (x - 11, y + 8), (x + 11, y + 8)],
                (120, 200, 250, 255))
        st.el(x - 11, y - 2, x + 11, y + 16, (120, 200, 250, 255))


def hearts(st, cx, cy, t, n=4, rad=80):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 1.8
        x = cx + math.cos(a) * rad
        y = cy + math.sin(a) * rad * 0.62 - abs(math.sin(t * 4 + i)) * 12
        st.heart(x, y, 20 + 5 * math.sin(t * 5 + i * 2))


def check_mark(st, cx, cy, s=34, col=(62, 190, 96, 255)):
    st.el(cx - s, cy - s, cx + s, cy + s, (255, 255, 255, 245), col, 6)
    st.line([(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.42),
             (cx + s * 0.55, cy - s * 0.45)], col, 11)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 660, 1.03), (372, 652, 1.06))
CAM[9] = ((360, 700, 1.02), (360, 706, 1.05))
CAM[17] = ((360, 695, 1.03), (360, 688, 1.06))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def cap_duck(st, gx, gy, h, t, proud=0.6):
    """Phao vit nho gan tren truc banh xe con tren mu Tu."""
    dx, dy = gx + h * 0.20, gy - h * 1.13 + math.sin(t * 6.4) * 4
    st.rings(dx, dy, t, col=GOLD, r0=16)
    duck_float(st, dx, dy, s=h * 0.185, ang=math.sin(t * 6.4) * 0.10,
               proud=proud)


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
        st = Stage(_bg("mep"))
    else:
        st = Stage(_bg("cat"))
    st.clouds(t)
    if sn <= 6:
        foam_line(st, 806, t)
    elif sn <= 12:
        foam_line(st, 1016, t)
    else:
        foam_line(st, 706, t, amp=8)

    if sn == 1:
        # Phao vit nhay len mu Tu gan vao truc banh xe con
        st.scooter(500, gy + 44, length=330)
        plate(st, 500, gy + 44, 330)
        st.tu(240, gy, 460, expr="ngac", pose=talk(t, "point_up", "wide"),
              blink=blink_at(t), look=0.7)
        k = seg(lt, 0.15, 1.5)
        dx = lerp(620, 240 + 92, k)
        dy = lerp(560, gy - 460 * 1.13, k) - math.sin(k * math.pi) * 150
        if k < 1:
            st.line([(dx - 70, dy + 30), (dx - 24, dy + 14)], GOLD, 7)
            duck_float(st, dx, dy, s=104, ang=-0.25 * (1 - k))
        else:
            cap_duck(st, 240, gy, 460, t)
            st.bubble(478, 424, "CHÍT CHÍT!", 33, tail=(350, gy - 540))
            st.sparkles(332, gy - 520, t, n=7, rad=86)
        st.badge(360, 492, "PHAO VỊT NHẢY LÊN MŨ TÚ?!", 35, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na chi phao quay theo truc, xe con lach bach
        st.person("na", 150, gy, 425, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(452, gy, 445, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.5)
        cap_duck(st, 452, gy, 445, t)
        st.bubble(592, 540, "CHÍT ♪", 31, tail=(556, gy - 500))
        bubbles(st, 452, gy - 560, t, n=6, rad=100, rise=110)
        st.badge(360, 452, "GẮN VÀO TRỤC LÀ TRUYỀN CÁCH ĐI!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Xe lon lach bach tren cat, guong lac nhu dau vit
        feathers(st, 420, gy - 300, t, n=6, rad=180)
        waddle_scooter(st, 420, gy + 44, 380, t, feet=True)
        st.tu(150, gy, 425, expr="ngac", pose=talk(t, "wide", "point"),
              blink=blink_at(t), look=0.9)
        cap_duck(st, 150, gy, 425, t)
        st.bubble(560, 600, "LẠCH BẠCH!", 32, tail=(520, gy - 260))
        st.badge(360, 492, "XE LỚN CŨNG ĐI KIỂU VỊT RỒI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Bap di bo con nhanh hon xe Tu
        walk = (lt % 8.0) / 8.0
        bx = lerp(120, 600, walk)
        st.person("bap", bx, gy - abs(math.sin(t * 8)) * 9, 420, expr="tit",
                  pose="push", blink=blink_at(t, 0.6), look=0.9, leg=leg)
        sx = lerp(240, 420, walk)
        waddle_scooter(st, sx, gy + 58, 300, t, feet=True)
        st.tu(sx - 210, gy + 10, 360, expr="lo", pose="push",
              blink=blink_at(t), look=0.9, leg=leg)
        cap_duck(st, sx - 210, gy + 10, 360, t, proud=1.0)
        sweat(st, sx - 210, gy - 380, t, n=4)
        st.badge(360, 492, "BẮP ĐI BỘ CÒN NHANH HƠN XE!", 34,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Xe huong thang ra bien, chi cuu ho canh bao
        k = seg(lt, 0.4, 8.6)
        sx = lerp(340, 430, k)
        waddle_scooter(st, sx, gy + 30 - k * 60, 340, t, feet=True)
        st.tu(sx - 240, gy - k * 50, 400, expr="lo", pose="grip",
              blink=blink_at(t), look=0.9, leg=leg)
        cap_duck(st, sx - 240, gy - k * 50, 400, t, proud=1.0)
        cuu_ho(st, 636, gy, 430, expr="lo",
               pose=talk(t, "point", "wide"), blink=blink_at(t, 0.5),
               look=-0.9, buoy=True)
        splash(st, 560, 830, t, n=8, power=0.8)
        st.badge(360, 492, "XE THẤY NƯỚC LÀ ĐÒI XUỐNG TẮM!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Xe lach bach toi mep nuoc, song vo vao banh
        k = seg(lt, 0.3, 7.5)
        sx = lerp(330, 470, k)
        sy = lerp(gy + 44, gy - 40, k)
        waddle_scooter(st, sx, sy, 360, t, feet=True, swim=k > 0.55)
        st.tu(150, gy, 435, expr="lo", pose=talk(t, "plead", "wide"),
              blink=blink_at(t), look=0.9)
        cap_duck(st, 150, gy, 435, t, proud=1.0)
        foam_line(st, 830, t, amp=12)
        if k > 0.55:
            st.bubble(566, 560, "CHÍT CHÍT ♪", 32, tail=(540, sy - 280))
        st.badge(360, 492, "XE ƠI, MÌNH KHÔNG PHẢI VỊT!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Na ve so do truc + phao
        st.person("na", 92, gy, 385, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(652, gy, 315, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        cap_duck(st, 652, gy, 315, t)
        diagram(st, 368, 742, t)
        st.badge(360, 452, "PHAO TRUYỀN CÁCH ĐI CỦA VỊT!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Be do boi troi ra xa tren song
        k = seg(lt, 0.4, 8.2)
        rx = lerp(500, 565, k)
        ry = lerp(742, 678, k)
        raft(st, rx, ry, w=272, t=t, tilt=math.sin(t * 1.8) * 0.045)
        splash(st, rx - 150, ry + 40, t, n=8, power=0.8)
        bubbles(st, rx, ry - 60, t, n=6, rad=130, rise=90)
        st.person("bap", 148, gy, 385, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(332, gy, 375, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.8)
        cap_duck(st, 332, gy, 375, t)
        st.badge(360, 492, "BÈ ĐỒ BƠI TRÔI RA XA RỒI!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Tu gan chan vit vao banh, xe xuong nuoc boi
        k = seg(lt, 0.5, 4.0)
        sx = lerp(360, 440, k)
        sy = lerp(gy + 44, gy - 30, k)
        waddle_scooter(st, sx, sy, 360, t, feet=True, swim=k > 0.4)
        if k < 0.95:
            st.sparkles(sx - 130, sy - 40, t, n=6, rad=70)
            st.sparkles(sx + 130, sy - 40, t + 0.4, n=6, rad=70)
        st.tu(148, gy, 435, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        cap_duck(st, 148, gy, 435, t, proud=1.0)
        foam_line(st, 1016, t)
        st.badge(360, 492, "GẮN CHÂN VỊT, CHO XE XUỐNG NƯỚC!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Xe boi vong ra sau be, day be vao bo
        st.person("na", 108, gy, 365, expr="cuoi",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.9)
        raft(st, 448, 826, w=308, t=t, tilt=math.sin(t * 1.8) * 0.04)
        k = seg(lt, 0.4, 8.4)
        sx = lerp(238, 292, k)
        sy = lerp(896, 966, k)
        waddle_scooter(st, sx, sy, 262, t, feet=True, swim=True)
        bubbles(st, sx + 110, sy - 70, t, n=7, rad=64, rise=100)
        duck_float(st, 448, 706 + math.sin(t * 2.2) * 7, s=100,
                   ang=math.sin(t * 3) * 0.07, proud=1.0)
        st.bubble(448, 598, "CHÍT! ĐẨY VÀO BỜ!", 30, tail=(448, 666))
        st.tu(638, gy, 312, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        cap_duck(st, 638, gy, 312, t, proud=1.0)
        st.badge(360, 492, "XE VỊT ĐẨY BÈ VÀO BỜ!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Be vao bo, xe boi vao nuoc chay rong rong
        raft(st, 488, 928, w=312, t=t, tilt=math.sin(t * 1.8) * 0.03)
        k = seg(lt, 0.4, 7.6)
        sx = lerp(270, 345, k)
        sy = lerp(880, gy + 30, k)
        waddle_scooter(st, sx, sy, 320, t, feet=True, swim=k < 0.8)
        for i in range(6):                            # nuoc chay rong rong
            dx = sx - 120 + i * 48
            ph = ((t * 1.8 + i / 6) % 1.0)
            st.el(dx - 8, sy - 60 + ph * 66, dx + 8, sy - 34 + ph * 66,
                  (140, 215, 250, int(230 * (1 - ph))), OUTLINE, 2)
        cuu_ho(st, 652, gy, 400, expr="tit",
               pose=talk(t, "cheer", "wave_a"), blink=blink_at(t, 0.5),
               look=-0.8, buoy=False)
        st.tu(128, gy, 410, expr="tit", pose="cheer",
              blink=blink_at(t), look=0.8)
        cap_duck(st, 128, gy, 410, t, proud=1.0)
        hearts(st, 505, 806, t, n=4, rad=84)
        st.badge(360, 492, "BÈ VÀO BỜ RỒI, XE VỊT DŨNG CẢM!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Bap vo yen xe uot, xe keu chit thay coi
        waddle_scooter(st, 400, gy + 44, 360, t, feet=True)
        for i in range(5):
            dx = 290 + i * 54
            ph = ((t * 1.5 + i / 5) % 1.0)
            st.el(dx - 7, gy - 40 + ph * 56, dx + 7, gy - 18 + ph * 56,
                  (140, 215, 250, int(220 * (1 - ph))), OUTLINE, 2)
        st.person("bap", 602, gy, 420, expr="tit",
                  pose=talk(t, "hold", "cheer"), blink=blink_at(t, 0.6),
                  look=-0.8)
        hearts(st, 602, gy - 510, t, n=4, rad=66)
        st.tu(146, gy, 420, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.8)
        cap_duck(st, 146, gy, 420, t, proud=1.0)
        st.rings(520, gy - 300, t, col=GOLD, r0=22)
        st.bubble(520, 600, "CHÍT CHÍT!", 32, tail=(524, gy - 300))
        st.badge(360, 492, "XE BƠI GIỎI QUÁ ĐI!", 37,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Na thao phao khoi truc, xe dung thang lai
        k = seg(lt, 1.2, 4.6)
        st.scooter(470, gy + 44, length=350,
                   tilt=math.sin(t * 6.4) * 5.5 * (1 - k))
        plate(st, 470, gy + 44, 350)
        if k > 0.7:
            check_mark(st, 600, gy - 330, 36)
        st.tu(306, gy, 435, expr="ngac" if k < 0.7 else "tit",
              pose="scratch" if k < 0.7 else "cheer",
              blink=blink_at(t), look=-0.4)
        if k < 1:
            dx = lerp(306 + 87, 196, k)
            dy = lerp(gy - 435 * 1.13, gy - 372, k) - math.sin(k * math.pi) * 60
            duck_float(st, dx, dy, s=96, ang=math.sin(t * 3) * 0.08)
            if k > 0.05:
                st.sparkles(356, gy - 500, t, n=6, rad=70)
        else:
            duck_float(st, 196, gy - 372 + bob, s=96)
        st.person("na", 100, gy, 410, expr="cuoi",
                  pose=talk(t, "point_up", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.badge(360, 452, "THÁO PHAO KHỎI TRỤC NÀO!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Tu chay thu mot vong, xe em, phao trong gio keu buon
        walk = (lt % 9.0) / 9.0
        sx = lerp(300, 500, walk) if walk < 0.5 else lerp(500, 300, walk * 2 - 1)
        st.scooter(sx, gy + 44, length=350, wheel=t * 3.2)
        plate(st, sx, gy + 44, 350)
        basket_duck(st, sx, gy + 44, 350, t, sad=True)
        st.tu(sx - 238, gy - abs(math.sin(t * 8)) * 9, 415, expr="tit",
              pose="push", blink=blink_at(t), look=0.9, leg=leg)
        check_mark(st, sx + 60, gy - 360, 34)
        st.bubble(sx + 150, 640, "chít…", 30, tail=(sx + 140, gy - 220))
        st.badge(360, 492, "XE ĐI THẲNG RỒI, HẾT LẠCH BẠCH!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Chi cuu ho buoc phao vao gio xe tang ky niem
        st.scooter(420, gy + 44, length=360)
        plate(st, 420, gy + 44, 360)
        basket_duck(st, 420, gy + 44, 360, t, sad=False)
        st.sparkles(564, gy - 220, t, n=7, rad=80)
        cuu_ho(st, 150, gy, 430, expr="cuoi",
               pose=talk(t, "hold", "wave_a"), blink=blink_at(t, 0.5),
               look=0.9, buoy=False)
        st.tu(642, gy, 400, expr="tit", pose=talk(t, "plead", "cheer"),
              blink=blink_at(t), look=-0.7)
        hearts(st, 564, gy - 360, t, n=4, rad=76)
        st.badge(360, 492, "PHAO VỊT TẶNG CHÁU LÀM KỶ NIỆM!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Xe ha thap yen xuong cat, rung nhu ga mai ap trung
        k = seg(lt, 0.5, 3.4)
        shake = math.sin(t * 20) * 3 * k
        sy = gy + 44 + k * 34
        st.el(240, gy + 62, 620, gy + 118, SAND_D, OUTLINE, 3)   # u cat
        st.scooter(430 + shake, sy, length=360, tilt=shake * 0.5)
        plate(st, 430 + shake, sy, 360)
        basket_duck(st, 430 + shake, sy, 360, t, sad=False)
        if k > 0.6:
            st.rings(430, gy - 250, t, col=(255, 170, 60, 255), r0=30)
            feathers(st, 430, gy - 200, t, n=5, rad=170)
        st.tu(146, gy, 425, expr="ngac", pose=talk(t, "point", "scratch"),
              blink=blink_at(t), look=0.9)
        st.person("bap", 622, gy, 385, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.badge(360, 492, "SAO XE NGỒI XUỐNG CÁT THẾ KIA?!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Xe nhom day, duoi yen lan ra qua bong ban trang
        k = seg(lt, 1.0, 3.2)
        sy = lerp(gy + 78, gy + 44, k) - math.sin(k * math.pi) * 26
        st.el(240, gy + 62, 620, gy + 118, SAND_D, OUTLINE, 3)
        st.scooter(430, sy, length=360, tilt=math.sin(t * 6) * 2 * (1 - k))
        plate(st, 430, sy, 360)
        basket_duck(st, 430, sy, 360, t, sad=False)
        if lt > 2.6:
            bk = seg(lt, 2.6, 7.6)
            bx = lerp(468, 648, bk)
            by = gy + 66 - abs(math.sin(bk * math.pi * 3)) * 56 * (1 - bk * 0.5)
            st.el(bx - 40, by - 40, bx + 40, by + 40,
                  (255, 255, 255, 255), OUTLINE, 3)
            st.arc(bx - 40, by - 40, bx + 40, by + 40, 210, 330,
                   (255, 150, 60, 255), 9)
            st.el(bx - 24, by - 26, bx - 6, by - 12, (255, 255, 255, 255))
            st.sparkles(bx, by, t, n=6, rad=66)
        st.tu(146, gy, 435, expr="ngac", pose=talk(t, "wide", "point"),
              blink=blink_at(t), look=0.9)
        st.badge(360, 492, "XE NHỔM DẬY… CÓ GÌ LĂN RA KÌA!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        # Ca nhom nhin bong ban lan, phao chuc mung, Tu om dau cuoi
        st.scooter(380, gy + 44, length=340)
        plate(st, 380, gy + 44, 340)
        basket_duck(st, 380, gy + 44, 340, t, sad=False)
        bk = (lt % 4.5) / 4.5
        bx = lerp(505, 592, bk) if bk < 0.5 else lerp(592, 505, bk * 2 - 1)
        by = gy + 72 - abs(math.sin(t * 4.4)) * 30
        st.el(bx - 42, by - 42, bx + 42, by + 42, (255, 255, 255, 255),
              OUTLINE, 3)
        st.arc(bx - 42, by - 42, bx + 42, by + 42, 210, 330,
               (255, 150, 60, 255), 9)
        st.tu(150, gy, 435, expr="tit", pose=talk(t, "scratch", "cheer"),
              blink=blink_at(t), look=0.8)
        st.person("na", 650, gy - 110, 320, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.7)
        st.bubble(498, 592, "CHÍT CHÍT ♪", 31, tail=(516, gy - 220))
        hearts(st, 420, 640, t, n=4, rad=90)
        feathers(st, 420, gy - 300, t, n=5, rad=150)
        st.badge(360, 492, "XE ĐẺ MỘT QUẢ BÓNG BÀN LUÔN RỒI!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.4:
            st.badge(360, 572, "XE CỘ HOẠT HÌNH • XE24", 34, RED,
                     pop=seg(lt, 5.6, 6.3, "back"))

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
    txt = "XE24 • CHIẾC PHAO MUỐN LÀM BÁNH XE"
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
# cuong do song bien nen theo canh (bai tam -> mep nuoc -> bai cat)
SEA_KEYS = [(0, 0.55), (13, 0.5), (33, 0.75), (43, 0.95), (53, 0.8),
            (63, 0.9), (72, 1.0), (81, 1.0), (90, 0.9), (99, 0.8),
            (108, 0.55), (126, 0.45), (144, 0.4), (162, 0.5)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(24)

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

    def quack(t0, count=2, gain=0.15, pan=0.0, base=1150):
        """Phao vit keu chit chit: xung vuong ha tan nhanh, rung."""
        for i in range(count):
            length = int(0.16 * SR)
            tt = np.arange(length) / SR
            f = base * (1 - 0.45 * tt / 0.16) * (1 + 0.18 * np.sin(2 * np.pi * 55 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR
            sig = (np.sign(np.sin(ph)) * 0.55 + 0.45 * np.sin(ph)) \
                * env(length, 0.006, 0.075) * gain
            add(sig, t0 + i * 0.24, pan=pan)

    def splash_sfx(t0, gain=0.20, pan=0.0):
        add(noise(0.55, gain, lp=7, decay=0.32), t0, pan=pan)
        for i in range(6):
            f = 900 + rng.random() * 1100
            add(tone(f, f * 0.55, 0.11, gain * 0.45, "sine", decay=0.05),
                t0 + 0.06 + i * 0.09, pan=float(rng.uniform(-0.5, 0.5)))

    def wave_crash(t0, dur=2.6, gain=0.16):
        add(noise(dur, gain, sweep=(36, 5), decay=dur * 0.75), t0)
        add(noise(dur * 0.6, gain * 0.6, lp=4, decay=dur * 0.4), t0 + 0.5)

    def waddle(t0, count=6, gain=0.10, pan=0.0):
        """Tieng lach bach: nhip bop xen ke trai phai."""
        for i in range(count):
            add(tone(300, 140, 0.13, gain, "sine", decay=0.06),
                t0 + i * 0.30, pan=-0.45 if i % 2 == 0 else 0.45)
            add(noise(0.08, gain * 0.5, lp=26, decay=0.04), t0 + i * 0.30,
                pan=-0.45 if i % 2 == 0 else 0.45)

    def paddle(t0, count=8, gain=0.11):
        for i in range(count):
            add(noise(0.20, gain, lp=9, decay=0.12), t0 + i * 0.42,
                pan=-0.4 if i % 2 == 0 else 0.4)
            add(tone(700, 380, 0.12, gain * 0.5, "sine", decay=0.06),
                t0 + i * 0.42 + 0.05)

    def birds(t0, count=4, gain=0.06):
        for i in range(count):
            f = 2800 + (i % 3) * 380
            add(tone(f, f * 1.3, 0.14, gain, "sine", decay=0.09),
                t0 + i * 0.36, pan=-0.4 + (i % 3) * 0.4)
            add(tone(f * 1.18, f * 0.92, 0.12, gain * 0.8, "sine",
                     decay=0.08), t0 + i * 0.36 + 0.17,
                pan=-0.4 + (i % 3) * 0.4)

    def bip(t0, count=2, pan=0.0, gain=0.11, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def whistle(t0, count=2, gain=0.10):
        for i in range(count):
            length = int(0.34 * SR)
            tt = np.arange(length) / SR
            f = 2350 * (1 + 0.05 * np.sin(2 * np.pi * 38 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR
            add(np.sin(ph) * env(length, 0.01, 0.30) * gain, t0 + i * 0.46,
                pan=0.5)

    def pop(t0, gain=0.28, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.14, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def ball_bounce(t0, count=5, gain=0.16):
        """Bong ban nay toc toc nho dan."""
        tt = t0
        for i in range(count):
            add(tone(1500, 900, 0.07, gain * (1 - i * 0.13), "sine",
                     decay=0.035), tt, pan=-0.2 + i * 0.12)
            tt += 0.52 - i * 0.07

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def whoosh(t0, dur=0.7, gain=0.18):
        add(noise(dur, gain, sweep=(18, 3), decay=dur * 0.75), t0)

    def engine(t0, dur=3.4, gain=0.16):
        for i, (f0, f1) in enumerate([(85, 165), (120, 210), (150, 240),
                                      (170, 120)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.35, lp=22), t0 + i * dur / 4)

    def cheer(t0, count=6, gain=0.10):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.12, "pluck", decay=0.30),
                t0 + i * 0.36)

    # ---------- nhac nen ke thua NHAC-024 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-024*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (53, 0.98), (72, 1.0),
                     (90, 0.96), (108, 0.98), (126, 0.95), (144, 1.0),
                     (162, 0.9)]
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

    # ---------- nen song bien lien tuc (stereo, dap theo nhip ~7s)
    tt = np.arange(n) / SR
    sea_env = np.array([track(float(x), SEA_KEYS) for x in tt[::441]])
    sea_env = np.interp(tt, tt[::441], sea_env)
    swell = 0.62 + 0.38 * np.sin(2 * np.pi * tt / 7.3)
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(20) / 20, mode="same") * math.sqrt(20)
        hp = raw - np.convolve(raw, np.ones(70) / 70, mode="same")
        mix[:, ch] += (lp * 0.055 + hp * 0.020) * sea_env * swell

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-093*.wav", 0.3, 0.9)      # mo man phao gan truc
    asset_at("assets/sfx/SFX-094*.wav", 3.4, 0.85)     # luat truyen cach di
    asset_at("assets/sfx/SFX-095*.wav", 43.4, 0.85)    # rac roi xe doi xuong nuoc
    asset_at("assets/sfx/SFX-096*.wav", 153.4, 0.9)    # chot bong ban

    # ---------- SFX synth theo canh
    birds(0.2, 3, 0.05)
    whoosh(0.3, 0.8, 0.16)                             # 1 phao nhay len mu
    pop(1.5, 0.24)
    quack(1.7, 3, 0.16, pan=-0.2)
    ting(2.5, 0.12, 1760, pan=0.3)
    quack(3.8, 2, 0.13, pan=0.3)                       # 2 Na giai thich luat
    waddle(5.4, 6, 0.09)
    arp(7.6, [523, 659, 784], 0.14, 0.10)
    quack(9.6, 2, 0.12, pan=0.3)
    waddle(13.6, 10, 0.11)                             # 3 xe lon lach bach
    quack(15.2, 3, 0.15, pan=0.4)
    whoosh(18.4, 1.2, 0.12)
    quack(20.4, 2, 0.13)
    waddle(23.6, 10, 0.10)                             # 4 Bap nhanh hon xe
    sad(26.4)
    quack(29.4, 3, 0.15, pan=0.2)
    whistle(33.6, 2, 0.10)                             # 5 chi cuu ho canh bao
    waddle(35.2, 8, 0.11)
    wave_crash(38.4, 2.8, 0.17)
    quack(40.4, 2, 0.14, pan=0.3)
    waddle(43.8, 8, 0.11)                             # 6 toi mep nuoc
    wave_crash(46.4, 3.0, 0.19)
    splash_sfx(49.4, 0.20, pan=0.3)
    quack(50.6, 3, 0.16, pan=0.3)
    pop(53.6, 0.16)                                    # 7 so do cua Na
    arp(55.4, [523, 659, 784, 1046], 0.15, 0.11)
    waddle(58.4, 5, 0.08)
    quack(60.4, 2, 0.12)
    wave_crash(63.6, 3.2, 0.18)                        # 8 be troi xa
    splash_sfx(66.4, 0.16)
    sad(68.4)
    quack(70.4, 2, 0.12, pan=-0.2)
    pop(72.6, 0.20)                                    # 9 gan chan vit
    ting(73.4, 0.14, 2093)
    splash_sfx(75.4, 0.24)
    paddle(77.2, 7, 0.12)
    quack(79.4, 3, 0.15)
    paddle(81.6, 10, 0.13)                             # 10 day be vao bo
    quack(83.4, 3, 0.16)
    splash_sfx(85.4, 0.18)
    cheer(87.4, 5, 0.10)
    paddle(90.6, 7, 0.12)                              # 11 be vao bo
    splash_sfx(93.4, 0.20)
    cheer(95.4, 7, 0.11)
    quack(97.4, 3, 0.15)
    waddle(99.6, 6, 0.10)                              # 12 xe keu chit thay coi
    quack(101.4, 3, 0.17, pan=0.3)
    arp(103.4, [659, 784, 988], 0.13, 0.10)
    hearts_arp = [1046, 1319, 1568]
    arp(105.4, hearts_arp, 0.14, 0.09)
    pop(109.4, 0.22)                                   # 13 thao phao khoi truc
    whoosh(110.2, 0.9, 0.14)
    ting(112.4, 0.15, 2093)
    arp(114.4, [659, 784, 988, 1175], 0.13, 0.11)
    engine(117.6, 3.6, 0.16)                           # 14 chay thu vong cat
    quack(121.4, 2, 0.11, pan=0.4, base=880)
    sad(122.6)
    cheer(124.6, 4, 0.09)
    whistle(126.6, 1, 0.08)                            # 15 tang phao ky niem
    arp(128.4, [784, 988, 1175], 0.13, 0.11)
    quack(130.6, 3, 0.15, pan=0.3)
    hearts_arp2 = [1046, 1319, 1568]
    arp(132.6, hearts_arp2, 0.14, 0.09)
    waddle(135.6, 4, 0.09)                             # 16 xe ngoi xuong cat
    pop(137.6, 0.20)
    for i in range(6):                                 # rung nhu ap trung
        add(tone(180, 120, 0.16, 0.10, "sine", decay=0.09), 138.6 + i * 0.55)
    quack(141.6, 2, 0.12, pan=0.3)
    whoosh(144.6, 1.0, 0.15)                           # 17 xe nhom day
    pop(146.4, 0.26)
    ball_bounce(147.2, 6, 0.17)
    quack(150.4, 3, 0.15, pan=0.3)
    ball_bounce(153.8, 6, 0.16)                        # 18 bong ban lan tren cat
    cheer(156.4, 7, 0.11)
    quack(158.2, 3, 0.16)
    arp(159.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)
    bip(161.0, 2, pan=-0.2)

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
    st = Stage(_bg("bai"))
    foam_line(st, 806, 1.6)
    raft(st, 552, 838, w=290, t=1.6, tilt=0.03)
    waddle_scooter(st, 430, 1106, 380, 1.05, feet=True, swim=True)
    duck_float(st, 596, 946, s=128, ang=-0.05, proud=1.0)
    st.tu(168, 1106, 490, expr="ngac", pose="point", blink=0, look=0.9)
    cap_duck(st, 168, 1106, 490, 1.05, proud=1.0)
    feathers(st, 430, 860, 1.6, n=5, rad=160)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CHIẾC PHAO", (255, 214, 64)),
                                    ("MUỐN LÀM BÁNH XE?!", (255, 255, 255)),
                                    ("XE ĐI LẠCH BẠCH NHƯ VỊT", (140, 220, 255)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE24", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "GẮN PHAO VÀO TRỤC, XE HỌC THEO VỊT!"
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
    src = os.path.join(ROOT, "seo", "XE24.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE24"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE24.mp4", "srt": "XE24.srt",
                    "thumbnail": "XE24.jpg", "seo_json": "XE24-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE24.json",
                    "engine": "engine/render_xe24.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 67.5, 76.5, 85.5, 94.5, 103.5,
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
