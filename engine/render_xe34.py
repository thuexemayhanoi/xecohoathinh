"""Render tron tap XE34 "Bao hiem thien thach" (160s, 18 canh,
kich-ban/XE34.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE32).
Gag: thien thach roi trung xe thi xe thanh hanh tinh me: vien da be xiu
bam den pha doi den, dan da keo den quay quanh den nhu ve tinh, xe nang
lun san, tat den van quay, Na gan den pha len qua cau trung bay lam nha
moi, ky chuyen nhuong hanh tinh me, dan da tu cam bien "cam do ve tinh".
Am thanh: NHAC-034 loop + SFX synth (da lach cach, twinkle quy dao, tach
den pha, giay hop dong, dong dau, may xe bay, cheer) + SFX ke thua xe34
(SFX-133..136).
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

# Nhan vien bao hiem vu tru: vest xanh navy, ca vat + the ten ve overlay
chars.DESIGNS["baohiem"] = dict(top=(38, 74, 138, 255),
                                top_sh=(28, 56, 108, 255),
                                pants=(44, 50, 72, 255),
                                shoe=(30, 34, 44, 255),
                                hair="tuft_small", chubby=1.0,
                                skin=(255, 206, 170, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE34.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70),
                 "Nhân viên bảo hiểm vũ trụ": (110, 220, 210)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREY = (120, 130, 145, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
PURPLE = (150, 90, 230, 255)
NAVY = (22, 30, 66, 255)
ROCK = (158, 144, 130, 255)
ROCK_SH = (118, 104, 92, 255)


def D(v):
    return v * S


def blend_el(st, x0, y0, x1, y1, fill):
    """Ellipse alpha that (ImageDraw thuong khong blend tren RGBA)."""
    layer = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer, "RGBA").ellipse([D(x0), D(y0), D(x1), D(y1)],
                                           fill=fill)
    st.img.alpha_composite(layer)
    st.d = ImageDraw.Draw(st.img, "RGBA")


def blend_poly(st, pts, fill):
    layer = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer, "RGBA").polygon([(D(x), D(y)) for x, y in pts],
                                           fill=fill)
    st.img.alpha_composite(layer)
    st.d = ImageDraw.Draw(st.img, "RGBA")


# ---------------------------------------------------------------- boi canh
def _bg(kind="gara"):
    key = ("bg34", kind)

    def make():
        img = Image.new("RGB", (W, H), (16, 22, 52))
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

        def stars(n=70, ymax=880, seed=7):
            for i in range(n):
                sx = (i * 173 + seed * 41) % 720
                sy = (i * 211 + seed * 67) % ymax
                r = 2 + (i % 3)
                el(sx - r, sy - r, sx + r, sy + r,
                   (255, 255, 255, 150 + (i % 4) * 26))

        def earth(cx, cy, r):
            el(cx - r, cy - r, cx + r, cy + r, (64, 150, 235, 255),
               OUTLINE, 3)
            for (dx, dy, rw, rh) in ((-0.42, -0.30, 0.55, 0.38),
                                     (0.22, 0.05, 0.48, 0.55),
                                     (-0.25, 0.42, 0.42, 0.30)):
                el(cx + (dx - rw / 2) * r, cy + (dy - rh / 2) * r,
                   cx + (dx + rw / 2) * r, cy + (dy + rh / 2) * r,
                   (74, 196, 110, 255))
            el(cx - r * 0.72, cy - r * 0.88, cx - r * 0.05, cy - r * 0.52,
               (255, 255, 255, 190))
            el(cx + r * 0.10, cy + r * 0.55, cx + r * 0.78, cy + r * 0.88,
               (255, 255, 255, 170))

        def floor(y0=884, col=(52, 64, 96), line_col=(86, 102, 140, 255)):
            d.rectangle([0, X(y0), W, H], fill=col)
            d.rectangle([0, X(y0), W, X(y0 + 20)], fill=(74, 90, 126))
            for i in range(7):
                line([(i * 120 - 40, y0 + 20), (i * 120 - 90, 1280)],
                     line_col, 4)
            for yy in (y0 + 92, y0 + 196, y0 + 300):
                line([(0, yy), (720, yy)], line_col, 4)
            # vong quy dao ve tren san
            d.ellipse([X(110), X(y0 + 66), X(610), X(y0 + 226)],
                      outline=(255, 214, 64, 120), width=max(2, int(5 * S)))

        def sign(main, sub, col=TEAL):
            rr(105, 138, 615, 252, 22, col, (255, 255, 255, 255), 4)
            txt(360, 182, main, 47)
            txt(360, 230, sub, 26, GOLD_L)

        if kind == "gara":
            for i in range(9):  # tuong tram vu tru
                k = i / 8
                col = tuple(int(lerp((26, 36, 82)[j], (52, 66, 118)[j], k))
                            for j in range(3))
                d.rectangle([0, X(i * 100), W, X((i + 1) * 100)], fill=col)
            stars(46, 860, 3)
            floor()
            sign("GARA QUỸ ĐẠO", "BẢO HIỂM THIÊN THẠCH ★")
            # cua so tron nhin Trai Dat
            el(492, 292, 692, 492, (14, 20, 52, 255), (170, 190, 220, 255), 7)
            earth(612, 408, 56)
            line([(592, 292), (592, 492)], (170, 190, 220, 255), 5)
            line([(492, 392), (692, 392)], (170, 190, 220, 255), 5)
            # ke dung cu + mu bao hiem
            for sy in (420, 548):
                rr(16, sy, 212, sy + 16, 6, (96, 112, 150, 255), OUTLINE, 3)
                for i, col in enumerate((RED, TEAL, GOLD)):
                    hx = 52 + i * 64
                    dome = [(hx + math.cos(a) * 27, sy - 2 - math.sin(a) * 30)
                            for a in [math.pi * j / 10 for j in range(11)]]
                    poly(dome, col)
                    line([(hx - 30, sy - 2), (hx + 30, sy - 2)], OUTLINE, 5)
            rr(28, 596, 200, 752, 12, (240, 246, 252, 255), OUTLINE, 3)
            txt(114, 632, "ĐIỀU KHOẢN", 25, TEAL)
            txt(114, 674, "HÀNH TINH", 27, INK)
            txt(114, 716, "MẸ ★", 27, RED)
            # den tram
            for lx in (90, 360, 630):
                el(lx - 26, 272, lx + 26, 298, (255, 240, 170, 255), GOLD, 3)
            return img.convert("RGBA")

        if kind == "san":
            for i in range(10):  # bau troi vu tru
                k = i / 9
                col = tuple(int(lerp((12, 18, 52)[j], (58, 84, 150)[j], k))
                            for j in range(3))
                d.rectangle([0, X(i * 92), W, X((i + 1) * 92)], fill=col)
            stars(90, 880, 11)
            earth(598, 392, 86)
            # mai vom tram + cong
            poly([(0, 884), (0, 560), (140, 470), (580, 470), (720, 560),
                   (720, 884), (648, 884), (648, 600), (72, 600),
                   (72, 884)], (44, 58, 102, 255))
            rr(105, 138, 615, 252, 22, (38, 74, 138, 255),
               (255, 255, 255, 255), 4)
            txt(360, 182, "SÂN GARA VŨ TRỤ", 44)
            txt(360, 230, "CẤM ĐỖ VỆ TINH LUNG TUNG ★", 25, GOLD_L)
            for lx in (120, 600):  # cot den san
                line([(lx, 884), (lx, 640)], (150, 168, 200, 255), 10)
                el(lx - 30, 600, lx + 30, 648, (255, 240, 170, 255), GOLD, 3)
            floor()
            return img.convert("RGBA")

        # khu trung bay hanh tinh
        for i in range(9):
            k = i / 8
            col = tuple(int(lerp((34, 26, 78)[j], (74, 56, 128)[j], k))
                        for j in range(3))
            d.rectangle([0, X(i * 100), W, X((i + 1) * 100)], fill=col)
        stars(52, 860, 19)
        floor(col=(62, 52, 104), line_col=(104, 90, 152, 255))
        sign("TRƯNG BÀY HÀNH TINH", "VỆ TINH ĐÁ THẬT 100% ★",
             col=(104, 64, 178, 255))
        # den chieu san khau
        for lx in (86, 634):
            poly([(lx, 300), (lx + (150 if lx < 360 else -150), 884),
                  (lx + (330 if lx < 360 else -330), 884)],
                 (255, 244, 190, 44), outline=None)
            el(lx - 28, 272, lx + 28, 306, (255, 240, 170, 255), GOLD, 3)
        # be trung bay hai ben
        for px, col in ((92, (232, 110, 70, 255)), (628, TEAL)):
            rr(px - 52, 800, px + 52, 884, 10, (96, 84, 140, 255), OUTLINE, 3)
            el(px - 46, 706, px + 46, 798, col, OUTLINE, 3)
            el(px - 26, 726, px + 2, 752, (255, 255, 255, 120))
        return img.convert("RGBA")

    return cached(key, make)


def twinkles(st, t, n=22):
    for i in range(n):
        x = (i * 197 + 53) % 700 + 10
        y = 280 + (i * 149) % 300
        a = 0.5 + 0.5 * math.sin(t * 3.4 + i * 1.9)
        if a > 0.72:
            st.star(x, y, 7 + 5 * a, (255, 240, 190, int(255 * a)), rot=t + i)


# ---------------------------------------------------------------- nhan vat phu
def agent(st, gx, gy, h=405, expr="cuoi", pose="point", blink=0, look=0.0,
          leg=0.0, nod=0.0):
    """Nhan vien bao hiem vu tru: vest navy, ca vat do, kinh, the ten."""
    st.person("baohiem", gx, gy + nod, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    ey = gy + nod - h * 0.815
    for sgn in (-1, 1):
        ex = gx + sgn * h * 0.105
        st.el(ex - h * 0.082, ey - h * 0.082, ex + h * 0.082, ey + h * 0.082,
              None, INK, 5)
    st.line([(gx - h * 0.025, ey), (gx + h * 0.025, ey)], INK, 5)
    # so mi trang + ca vat
    ty = gy + nod - h * 0.585
    st.poly([(gx - 26, ty), (gx + 26, ty), (gx, ty + 62)],
            (248, 250, 252, 255))
    st.poly([(gx - 11, ty + 8), (gx + 11, ty + 8), (gx + 7, ty + 78),
             (gx, ty + 94), (gx - 7, ty + 78)], RED)
    st.rr(gx - 52, gy + nod - h * 0.425, gx + 52, gy + nod - h * 0.425 + 34,
          9, GOLD, OUTLINE, 3)
    st.text(gx, gy + nod - h * 0.425 + 17, "BẢO HIỂM", 21, INK)


def sweat(st, cx, cy, t, n=5):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 3
        x, y = cx + math.cos(a) * 80, cy + math.sin(a) * 52 \
            - abs(math.sin(t * 5 + i)) * 14
        st.poly([(x, y - 17), (x - 11, y + 8), (x + 11, y + 8)],
                (120, 200, 250, 255))
        st.el(x - 11, y - 2, x + 11, y + 16, (120, 200, 250, 255))


def check_mark(st, cx, cy, s=34, col=GREEN):
    st.el(cx - s, cy - s, cx + s, cy + s, (255, 255, 255, 245), col, 6)
    st.line([(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.42),
             (cx + s * 0.55, cy - s * 0.45)], col, 11)


def cracks(st, cx, gy, k=1.0, spread=210):
    if k <= 0.03:
        return
    for sgn in (-1, 1):
        pts = [(cx, gy + 8)]
        for i in range(1, 5):
            pts.append((cx + sgn * spread * k * i / 4,
                        gy + 8 + (18 if i % 2 else -4) + i * 9))
        st.line(pts, (24, 30, 52, 255), 6)


# ---------------------------------------------------------------- dao cu
def scooter_front(st, cx, gy, s=1.0, lamp=True, beam=True, t=0.0,
                  plate="TÚ ★"):
    """Xe tay ga vang kem nhin thang mat truoc, den pha tron o giua.
    gy = mat dat (day banh). Tra (hx, hy) tam den pha."""
    hx, hy = cx, gy - 318 * s
    if lamp and beam:  # vet sang den pha do xuong san
        blend_poly(st, [(hx - 34 * s, hy + 20 * s), (hx + 34 * s, hy + 20 * s),
                        (hx + 150 * s, gy + 26 * s),
                        (hx - 150 * s, gy + 26 * s)], (255, 240, 170, 46))
        blend_el(st, hx - 150 * s, gy - 6 * s, hx + 150 * s, gy + 34 * s,
                 (255, 240, 170, 62))
    st.shadow(cx, gy + 12 * s, 330 * s)
    # banh truoc + chan bun
    st.el(cx - 52 * s, gy - 150 * s, cx + 52 * s, gy,
          (52, 56, 68, 255), OUTLINE, 4)
    st.el(cx - 26 * s, gy - 102 * s, cx + 26 * s, gy - 50 * s,
          (170, 180, 196, 255), OUTLINE, 3)
    st.arc(cx - 66 * s, gy - 196 * s, cx + 66 * s, gy - 64 * s, 180, 360,
           GOLD, int(26 * s))
    # yem xe (shield) vang kem
    shield = [(cx - 96 * s, gy - 120 * s), (cx - 104 * s, gy - 300 * s),
              (cx - 62 * s, gy - 392 * s), (cx + 62 * s, gy - 392 * s),
              (cx + 104 * s, gy - 300 * s), (cx + 96 * s, gy - 120 * s),
              (cx + 44 * s, gy - 96 * s), (cx - 44 * s, gy - 96 * s)]
    st.poly(shield, GOLD)
    st.poly([(cx - 62 * s, gy - 150 * s), (cx - 68 * s, gy - 292 * s),
             (cx - 40 * s, gy - 356 * s), (cx + 40 * s, gy - 356 * s),
             (cx + 68 * s, gy - 292 * s), (cx + 62 * s, gy - 150 * s),
             (cx, gy - 126 * s)], CREAM)
    # ghi dong + 2 guong
    st.line([(cx - 128 * s, gy - 404 * s), (cx + 128 * s, gy - 404 * s)],
            OUTLINE, int(13 * s))
    for sgn in (-1, 1):
        mx = cx + sgn * 138 * s
        st.line([(cx + sgn * 96 * s, gy - 404 * s), (mx, gy - 462 * s)],
                OUTLINE, int(8 * s))
        st.el(mx - 30 * s, gy - 502 * s, mx + 30 * s, gy - 448 * s,
              (170, 226, 248, 255), OUTLINE, 4)
        st.el(mx - 18 * s, gy - 492 * s, mx + 2 * s, gy - 468 * s,
              (255, 255, 255, 200))
        # den xi nhan
        st.el(cx + sgn * 88 * s - 17 * s, hy - 6 * s,
              cx + sgn * 88 * s + 17 * s, hy + 28 * s, ORANGE, OUTLINE, 3)
    # den pha tron
    if lamp:
        glow = 0.78 + 0.22 * math.sin(t * 6)
        blend_el(st, hx - 62 * s, hy - 62 * s, hx + 62 * s, hy + 62 * s,
                 (255, 240, 170, int(105 * glow)))
        st.el(hx - 42 * s, hy - 42 * s, hx + 42 * s, hy + 42 * s,
              (255, 248, 200, 255), OUTLINE, 5)
        st.el(hx - 24 * s, hy - 24 * s, hx + 24 * s, hy + 24 * s,
              GOLD_L, GOLD, 3)
        st.star(hx, hy, 15 * s, (255, 255, 255, 255), rot=t * 2)
    else:
        st.el(hx - 42 * s, hy - 42 * s, hx + 42 * s, hy + 42 * s,
              (96, 104, 120, 255), OUTLINE, 5)
        st.el(hx - 24 * s, hy - 24 * s, hx + 24 * s, hy + 24 * s,
              (70, 78, 94, 255), GREY, 3)
    # bien so + san de chan
    st.rr(cx - 52 * s, gy - 196 * s, cx + 52 * s, gy - 152 * s, 10,
          (248, 250, 252, 255), OUTLINE, 3)
    st.text(cx, gy - 174 * s, plate, int((30 if len(plate) <= 5 else 21) * s), TEAL)
    st.rr(cx - 118 * s, gy - 118 * s, cx + 118 * s, gy - 88 * s, 12,
          TEAL, OUTLINE, 3)
    return hx, hy


def rock(st, cx, cy, r=30, t=0.0, seed=0, face=True, glow=0.0, wob=0.0):
    """Vien thien thach nho co mat, quay cham."""
    if glow > 0.05:
        blend_el(st, cx - r * 1.45, cy - r * 1.45, cx + r * 1.45,
                 cy + r * 1.45, (255, 232, 140, int(78 * glow)))
    rot = t * 0.7 + seed * 1.37 + math.sin(t * 9 + seed) * wob
    pts = []
    for i in range(9):
        a = rot + i * 2 * math.pi / 9
        rr_ = r * (0.82 + 0.20 * ((i * 37 + seed * 13) % 5) / 4)
        pts.append((cx + math.cos(a) * rr_, cy + math.sin(a) * rr_ * 0.92))
    st.poly(pts, ROCK)
    st.el(cx - r * 0.55, cy - r * 0.62, cx + r * 0.10, cy - r * 0.05,
          (188, 172, 154, 255))
    for (dx, dy, cr) in ((-0.42, 0.30, 0.20), (0.48, -0.34, 0.16),
                         (0.30, 0.48, 0.13)):
        st.el(cx + (dx - cr) * r, cy + (dy - cr) * r,
              cx + (dx + cr) * r, cy + (dy + cr) * r, ROCK_SH)
    if face and r >= 17:
        for sgn in (-1, 1):
            ex = cx + sgn * r * 0.30
            st.el(ex - r * 0.17, cy - r * 0.30, ex + r * 0.17,
                  cy + r * 0.06, (255, 255, 255, 255), OUTLINE, 2)
            st.el(ex - r * 0.08, cy - r * 0.20, ex + r * 0.08,
                  cy - r * 0.04, (30, 32, 42, 255))
        st.arc(cx - r * 0.24, cy + r * 0.02, cx + r * 0.24, cy + r * 0.40,
               15, 165, OUTLINE, 4)
        for sgn in (-1, 1):  # tay be xiu vay
            wav = math.sin(t * 7 + seed + sgn) * r * 0.16
            st.line([(cx + sgn * r * 0.85, cy + r * 0.25),
                     (cx + sgn * r * 1.28, cy - r * 0.12 + wav)], ROCK_SH, 6)
            st.el(cx + sgn * r * 1.28 - 6, cy - r * 0.12 + wav - 6,
                  cx + sgn * r * 1.28 + 6, cy - r * 0.12 + wav + 6, ROCK,
                  OUTLINE, 2)


def orbit_pos(cx, cy, rx, ry, t, i, n, speed=1.8, phase=0.0):
    a = phase + t * speed + i * 2 * math.pi / max(1, n)
    return cx + math.cos(a) * rx, cy + math.sin(a) * ry, math.sin(a)


def orbit_path(st, cx, cy, rx, ry, col=(255, 214, 64, 150)):
    for k in range(28):
        if k % 2 == 0:
            a0 = k * 2 * math.pi / 28
            a1 = (k + 1) * 2 * math.pi / 28
            st.line([(cx + math.cos(a0) * rx, cy + math.sin(a0) * ry),
                     (cx + math.cos(a1) * rx, cy + math.sin(a1) * ry)],
                    col, 5)


def orbit_rocks(st, cx, cy, t, n=9, rx=175, ry=68, speed=1.9, rbase=24,
                layer="all", glow=0.0, wob=0.0, phase=0.0):
    """Dan da quay quanh (cx,cy) nhu ve tinh; layer back/front theo chieu sau."""
    items = []
    for i in range(n):
        x, y, depth = orbit_pos(cx, cy, rx, ry, t, i, n, speed, phase)
        items.append((depth, i, x, y))
    for depth, i, x, y in sorted(items):
        if layer == "back" and depth >= 0:
            continue
        if layer == "front" and depth < 0:
            continue
        r = rbase * (0.78 + 0.34 * (depth + 1) / 2) * (0.88 + 0.10 * (i % 3))
        rock(st, x, y, r=r, t=t, seed=i + 1, glow=glow, wob=wob)


def globe(st, cx, cy, r=120, t=0.0, lamp=True, stand_gy=1046):
    """Qua cau trung bay hanh tinh tren be, den pha gan tren dinh.
    Tra (lx, ly) tam den tren qua cau."""
    # be do
    st.shadow(cx, stand_gy + 10, r * 1.9)
    st.poly([(cx - r * 0.30, cy + r * 0.86), (cx + r * 0.30, cy + r * 0.86),
             (cx + r * 0.62, stand_gy), (cx - r * 0.62, stand_gy)],
            (96, 84, 140, 255))
    st.rr(cx - r * 0.78, stand_gy - 26, cx + r * 0.78, stand_gy + 8, 10,
          (74, 62, 118, 255), OUTLINE, 3)
    st.text(cx, stand_gy - 9, "HÀNH TINH MẸ", 23, GOLD_L)
    # qua cau
    st.el(cx - r, cy - r, cx + r, cy + r, (64, 150, 235, 255), OUTLINE, 5)
    for (dx, dy, rw, rh) in ((-0.44, -0.34, 0.62, 0.42), (0.30, -0.02, 0.52, 0.62),
                             (-0.28, 0.46, 0.48, 0.34), (0.52, -0.58, 0.34, 0.26)):
        st.el(cx + (dx - rw / 2) * r, cy + (dy - rh / 2) * r,
              cx + (dx + rw / 2) * r, cy + (dy + rh / 2) * r,
              (74, 196, 110, 255))
    st.el(cx - r * 0.74, cy - r * 0.90, cx - r * 0.08, cy - r * 0.54,
          (255, 255, 255, 170))
    st.arc(cx - r * 1.22, cy - r * 0.34, cx + r * 1.22, cy + r * 0.52,
           12, 168, GOLD, 9)  # vong hanh tinh mat truoc
    # den pha gan tren dinh qua cau
    lx, ly = cx, cy - r - 16
    st.line([(cx, cy - r + 6), (lx, ly + 18)], OUTLINE, 9)
    if lamp:
        glow = 0.78 + 0.22 * math.sin(t * 6)
        blend_el(st, lx - 52, ly - 52, lx + 52, ly + 52,
                 (255, 240, 170, int(105 * glow)))
        st.el(lx - 34, ly - 34, lx + 34, ly + 34, (255, 248, 200, 255),
              OUTLINE, 5)
        st.el(lx - 19, ly - 19, lx + 19, ly + 19, GOLD_L, GOLD, 3)
        st.star(lx, ly, 12, (255, 255, 255, 255), rot=t * 2)
    else:
        st.el(lx - 34, ly - 34, lx + 34, ly + 34, (96, 104, 120, 255),
              OUTLINE, 5)
    return lx, ly


def contract(st, cx, cy, w=300, t=0.0, sign=0.0, stamp=0.0):
    """Hop dong bao hiem: dieu khoan hanh tinh me, chu ky, con dau."""
    h = w * 1.26
    st.rr(cx - w / 2 + 10, cy - h / 2 + 12, cx + w / 2 + 10, cy + h / 2 + 12,
          14, (30, 36, 60, 120))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 14, CREAM,
          OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 86, 14, RED,
          OUTLINE, 3)
    st.text(cx, cy - h / 2 + 30, "HỢP ĐỒNG", 36)
    st.text(cx, cy - h / 2 + 66, "BẢO HIỂM THIÊN THẠCH", 20, GOLD_L)
    for i in range(4):
        y = cy - h / 2 + 122 + i * 34
        st.line([(cx - w / 2 + 30, y), (cx + w / 2 - 30 - (i % 2) * 46, y)],
                GREY, 6)
    # dieu khoan in dam
    by = cy + 6
    st.rr(cx - w / 2 + 22, by - 40, cx + w / 2 - 22, by + 44, 12,
          (255, 232, 140, 255), RED, 4)
    st.text(cx, by - 16, "THIÊN THẠCH TRÚNG XE", 19, INK)
    st.text(cx, by + 18, "= HÀNH TINH MẸ!", 24, RED)
    # chu ky chay dan
    if sign > 0.02:
        pts = []
        for i in range(25):
            k = i / 24 * sign
            pts.append((cx - 104 + k * 150,
                        cy + h / 2 - 62 + math.sin(k * 19) * 17
                        - k * 22))
        st.line(pts, (38, 74, 180, 255), 6)
    st.line([(cx - 112, cy + h / 2 - 34), (cx + 58, cy + h / 2 - 34)],
            GREY, 4)
    st.text(cx - 27, cy + h / 2 - 14, "KÝ TÊN: TÚ", 21, INK)
    if stamp > 0.02:
        s_ = 52 * (0.6 + 0.4 * ease(stamp, "back"))
        sx, sy = cx + w / 2 - 62, cy + h / 2 - 76
        st.el(sx - s_, sy - s_, sx + s_, sy + s_, (232, 64, 64, 235),
              (255, 255, 255, 255), 4)
        st.text(sx, sy - 13, "ĐÃ KÝ", 24)
        st.star(sx, sy + 20, 13, (255, 255, 255, 255))


def no_park_sign(st, cx, cy, scale=1.0, clear=True):
    """Bien cam do ve tinh cam tren qua cau."""
    w, h = 252 * scale, 108 * scale
    st.line([(cx, cy - h / 2), (cx, cy - h / 2 - 34 * scale)], OUTLINE,
            int(8 * scale))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 16 * scale,
          (248, 250, 252, 255), RED, int(6 * scale))
    ix = cx - w / 2 + 52 * scale
    st.el(ix - 34 * scale, cy - 34 * scale, ix + 34 * scale,
          cy + 34 * scale, (255, 255, 255, 255), RED, int(9 * scale))
    st.text(ix, cy, "P", int(44 * scale), INK)
    st.line([(ix - 24 * scale, cy + 24 * scale),
             (ix + 24 * scale, cy - 24 * scale)], RED, int(9 * scale))
    if clear:
        st.text(cx + 44 * scale, cy - 22 * scale, "CẤM ĐỖ", int(36 * scale),
                RED)
        st.text(cx + 44 * scale, cy + 24 * scale, "VỆ TINH", int(36 * scale),
                INK)
    else:
        st.text(cx + 44 * scale, cy, "? ? ?", int(40 * scale), GREY)


def dashed_arrow(st, x0, y0, x1, y1, t, lift=120):
    for i in range(16):
        k = i / 15
        if (i + int(t * 6)) % 2 == 0:
            x = lerp(x0, x1, k)
            y = lerp(y0, y1, k) - math.sin(k * math.pi) * lift
            st.el(x - 11, y - 11, x + 11, y + 11, GOLD)
    st.poly([(x1, y1 - 6), (x1 - 30, y1 - 34), (x1 + 6, y1 - 40)], GOLD)


def wind_swirl(st, cx, cy, t, r=210):
    for i in range(3):
        a0 = t * 3.6 + i * 2.1
        pts = []
        for j in range(13):
            a = a0 + j * 0.16
            rr_ = r * (0.55 + 0.45 * j / 12)
            pts.append((cx + math.cos(a) * rr_, cy + math.sin(a) * rr_ * 0.42))
        st.line(pts, (170, 226, 248, 190), 8)


def qmarks(st, cx, cy, t, n=3):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 74
        y = cy + math.sin(t * 4 + i * 1.6) * 12
        st.text(x, y, "?", 52, GOLD_L, stroke=3)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((368, 672, 1.05), (378, 662, 1.08))
CAM[5] = ((392, 682, 1.02), (360, 688, 1.04))
CAM[7] = ((360, 706, 1.02), (360, 712, 1.05))
CAM[11] = ((372, 688, 1.01), (384, 684, 1.04))
CAM[17] = ((360, 700, 1.02), (360, 742, 1.10))
CAM[18] = ((360, 700, 1.04), (360, 692, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("gara"))
    elif sn <= 12:
        st = Stage(_bg("san"))
    else:
        st = Stage(_bg("trungbay"))
    twinkles(st, t)

    if sn == 1:
        # Vien da be xiu bam den pha, giơ bien doi den
        hx, hy = scooter_front(st, 436, 1086, s=0.96, t=t)
        orbit_path(st, hx, hy, 118, 46)
        rx, ry, _ = orbit_pos(hx, hy, 118, 46, t, 0, 1, speed=1.7)
        st.tu(162, gy, 420, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        rock(st, rx, ry, r=30, t=t, seed=1, glow=0.5)
        # bien doi den be xiu tren tay da
        sx, sy = rx + 34, ry - 62 + math.sin(t * 7) * 5
        st.line([(rx + 16, ry - 14), (sx, sy + 24)], OUTLINE, 5)
        st.rr(sx - 52, sy - 28, sx + 52, sy + 28, 12, (255, 255, 255, 255),
              RED, 4)
        st.text(sx, sy, "ĐỀN!", 34, RED)
        st.bubble(238, 556, "ĐÁ ĐÒI ĐỀN?!", 33, tail=(210, gy - 400))
        st.badge(360, 468, "VIÊN ĐÁ BÉ XÍU ĐEO BÁM XE!", 33, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Nhan vien mo hop dong, chi dieu khoan hanh tinh me
        scooter_front(st, 360, 1106, s=0.60, t=t)
        orbit_rocks(st, 360, 915, t, n=1, rx=104, ry=36, speed=1.9, rbase=24,
                    layer="all", glow=0.4)
        agent(st, 132, gy, 408, expr="cuoi", pose=talk(t, "point", "point_up"),
              blink=blink_at(t, 0.4), look=0.9)
        st.tu(592, gy, 412, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        contract(st, 360, 692, w=292, t=t)
        st.sparkles(360, 700, t, n=6, rad=190, col=GOLD_L)
        st.badge(360, 468, "XE THÀNH HÀNH TINH MẸ!", 35, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Da quay quanh den pha nhu ve tinh
        hx, hy = scooter_front(st, 360, 1086, s=0.98, t=t)
        orbit_path(st, hx, hy, 172, 66)
        orbit_rocks(st, hx, hy, t, n=1, rx=172, ry=66, speed=1.8, rbase=32,
                    layer="back", glow=0.5)
        st.person("na", 132, gy, 406, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(594, gy, 412, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        orbit_rocks(st, hx, hy, t, n=1, rx=172, ry=66, speed=1.8, rbase=32,
                    layer="front", glow=0.5)
        st.bubble(240, 556, "QUAY MÃI LUÔN!", 32, tail=(300, hy - 90))
        st.badge(360, 468, "ĐÁ COI XE LÀ HÀNH TINH MẸ!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Tu thay da quay quanh den de thuong
        hx, hy = scooter_front(st, 428, 1086, s=0.98, t=t)
        orbit_path(st, hx, hy, 150, 58)
        orbit_rocks(st, hx, hy, t, n=1, rx=150, ry=58, speed=1.8, rbase=32,
                    layer="back", glow=0.6)
        st.tu(164, gy + bob * 0.4, 418, expr="tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.9)
        orbit_rocks(st, hx, hy, t, n=1, rx=150, ry=58, speed=1.8, rbase=32,
                    layer="front", glow=0.6)
        st.heart(300, 620 + math.sin(t * 3.4) * 10, 26)
        st.heart(540, 596 + math.sin(t * 3.4 + 1.4) * 10, 20)
        st.bubble(232, 556, "DỄ THƯƠNG GHÊ!", 32, tail=(216, gy - 400))
        st.badge(360, 468, "MỘT VIÊN ĐÁ NHỎ THÔI MÀ!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Dan da bay tu xa toi, xep hang quanh xe
        hx, hy = scooter_front(st, 360, 1086, s=0.98, t=t)
        orbit_path(st, hx, hy, 182, 70)
        k = seg(lt, 0.5, 6.2)
        orbit_rocks(st, hx, hy, t, n=1, rx=150, ry=58, speed=1.8, rbase=26,
                    layer="back", glow=0.5)
        st.tu(132, gy, 414, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        st.person("bap", 594, gy, 400, expr="ngac", pose="point_l",
                  blink=blink_at(t, 0.6), look=-0.9)
        for i in range(9):  # dan da bay toi theo duong cong
            ox, oy, _ = orbit_pos(hx, hy, 182, 70, t, i, 9, speed=1.9)
            sx = 664 - (i % 3) * 60
            sy = 336 + (i // 3) * 54
            x = lerp(sx, ox, k)
            y = lerp(sy, oy, k) - math.sin(k * math.pi) * 46
            if k < 0.98:
                st.line([(x + 44, y - 30), (x + 12, y - 8)],
                        (255, 214, 64, 190), 6)
            rock(st, x, y, r=24 + (i % 3) * 3, t=t, seed=i + 2, glow=0.35)
        st.bubble(506, 556, "CẢ ĐÀN BAY TỚI!", 31, tail=(548, gy - 392))
        st.badge(340, 468, "ĐÁ CON GỌI HỌ HÀNG ĐẾN!", 34, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Ca dan quay quanh den, gara thanh he hanh tinh
        hx, hy = scooter_front(st, 360, 1086, s=0.98, t=t)
        orbit_path(st, hx, hy, 188, 74)
        orbit_rocks(st, hx, hy, t, n=11, rx=168, ry=70, speed=2.1, rbase=24,
                    layer="back", glow=0.45)
        st.tu(130, gy, 412, expr="lo", pose="scratch", blink=blink_at(t),
              look=0.8)
        agent(st, 594, gy, 406, expr="cuoi", pose=talk(t, "point_l", "point_up"),
              blink=blink_at(t, 0.4), look=-0.9)
        orbit_rocks(st, hx, hy, t, n=11, rx=168, ry=70, speed=2.1, rbase=24,
                    layer="front", glow=0.45)
        st.sparkles(360, 640, t, n=9, rad=230, col=GOLD_L)
        st.badge(360, 468, "GARA THÀNH HỆ HÀNH TINH!", 34, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Da dong, xe nang lun san, gio xoay
        sink = 30 * seg(lt, 0.4, 6.0)
        cracks(st, 360, gy + 42, seg(lt, 0.6, 5.0), spread=230)
        hx, hy = scooter_front(st, 360, 1086 + sink, s=0.98, t=t)
        orbit_path(st, hx, hy, 192, 74)
        orbit_rocks(st, hx, hy, t, n=12, rx=170, ry=70, speed=3.0, rbase=24,
                    layer="back", glow=0.4)
        st.tu(130, gy + sink * 0.5, 410, expr="lo", pose="hug",
              blink=blink_at(t), look=0.8, squash=1 - 0.05 * seg(lt, 0.4, 6.0))
        st.person("na", 594, gy, 404, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.3), look=-0.9)
        orbit_rocks(st, hx, hy, t, n=12, rx=170, ry=70, speed=3.0, rbase=24,
                    layer="front", glow=0.4)
        wind_swirl(st, 360, hy + 120, t, r=225)
        sweat(st, 144, gy - 396, t, n=4)
        st.badge(360, 468, "XE NẶNG, KHÔNG BAY ĐƯỢC!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Tu giai thich, dan da lac lu tu choi
        hx, hy = scooter_front(st, 436, 1086, s=0.98, t=t)
        orbit_path(st, hx, hy, 168, 66)
        orbit_rocks(st, hx, hy, t, n=11, rx=156, ry=62, speed=2.0, rbase=24,
                    layer="back", glow=0.4, wob=0.35)
        st.tu(162, gy, 418, expr="lo", pose=talk(t, "plead", "wide"),
              blink=blink_at(t), look=0.9)
        orbit_rocks(st, hx, hy, t, n=11, rx=156, ry=62, speed=2.0, rbase=24,
                    layer="front", glow=0.4, wob=0.35)
        st.bubble(436, 556, "KHÔNG ĐI ĐÂU!", 33, tail=(436, hy - 96))
        st.badge(330, 468, "XE MÁY THÔI, KHÔNG PHẢI HÀNH TINH!", 29, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Tat den pha, dan da van quay quanh vi tri den
        hx, hy = scooter_front(st, 360, 1086, s=0.98, lamp=False, t=t)
        orbit_path(st, hx, hy, 182, 70, col=(170, 190, 220, 140))
        orbit_rocks(st, hx, hy, t, n=11, rx=164, ry=66, speed=1.9, rbase=24,
                    layer="back", glow=0.25)
        st.tu(132, gy, 414, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        st.person("bap", 594, gy, 400, expr="ngac", pose="scratch",
                  blink=blink_at(t, 0.6), look=-0.8)
        orbit_rocks(st, hx, hy, t, n=11, rx=164, ry=66, speed=1.9, rbase=24,
                    layer="front", glow=0.25)
        if lt < 1.6:  # tia tach den
            st.sparkles(hx, hy, t, n=7, rad=66, col=GOLD_L)
        qmarks(st, 360, 612, t, n=3)
        st.badge(360, 468, "TẮT ĐÈN VẪN QUAY QUANH!", 34, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Na chi qua cau trung bay lam nha moi
        lx, ly = globe(st, 360, 800, r=130, t=t, lamp=False)
        scooter_front(st, 360, 1112, s=0.56, t=t)
        for i in range(15):  # mui ten dut net vong ben phai len dinh qua cau
            k = i / 14
            if (i + int(t * 6)) % 2 == 0:
                x = 360 + math.sin(k * math.pi) * 232
                y = lerp(934, ly + 30, k)
                st.el(x - 11, y - 11, x + 11, y + 11, GOLD)
        st.poly([(360, ly + 6), (330, ly + 40), (372, ly + 44)], GOLD)
        st.person("na", 132, gy, 406, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(594, gy, 412, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        st.sparkles(360, 788, t, n=8, rad=168, col=GOLD_L)
        st.bubble(212, 556, "NHÀ MỚI NÀY!", 32, tail=(292, 700))
        st.badge(360, 468, "GẮN ĐÈN LÊN QUẢ CẦU!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Tu thao den gan len qua cau, dan da chuyen nha
        k = seg(lt, 1.0, 4.6)
        hx, hy = scooter_front(st, 292, 1086, s=0.80, lamp=(k < 0.25), t=t)
        lx, ly = globe(st, 512, 802, r=104, t=t, lamp=(k > 0.92))
        # den pha bay theo duong cong sang qua cau
        fx = lerp(hx, lx, k)
        fy = lerp(hy, ly, k) - math.sin(k * math.pi) * 130
        if 0.02 < k < 0.98:
            blend_el(st, fx - 52, fy - 52, fx + 52, fy + 52, (255, 240, 170, 100))
            st.el(fx - 34, fy - 34, fx + 34, fy + 34, (255, 248, 200, 255),
                  OUTLINE, 5)
            st.star(fx, fy, 13, GOLD, rot=t * 3)
        ocx, ocy = lerp(hx, lx, k), lerp(hy, ly, k)
        orbit_path(st, ocx, ocy, 152, 60)
        orbit_rocks(st, ocx, ocy, t, n=11, rx=152, ry=60, speed=2.0,
                    rbase=26, layer="back", glow=0.45)
        st.tu(136, gy, 412, expr="cuoi", pose=talk(t, "hold", "point"),
              blink=blink_at(t), look=0.9)
        orbit_rocks(st, ocx, ocy, t, n=11, rx=152, ry=60, speed=2.0,
                    rbase=26, layer="front", glow=0.45)
        st.badge(350, 468, "ĐÀN ĐÁ CHUYỂN NHÀ MỚI!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Ky chuyen nhuong hanh tinh me
        lx, ly = globe(st, 360, 640, r=74, t=t, lamp=True, stand_gy=1010)
        orbit_rocks(st, lx, ly, t, n=9, rx=128, ry=48, speed=2.0, rbase=21,
                    layer="all", glow=0.4)
        agent(st, 132, gy, 406, expr="cuoi", pose=talk(t, "point", "hold"),
              blink=blink_at(t, 0.4), look=0.9)
        st.tu(594, gy, 412, expr="tit", pose=talk(t, "point_l", "cheer"),
              blink=blink_at(t), look=-0.8)
        contract(st, 360, 756, w=278, t=t, sign=seg(lt, 1.2, 5.2),
                 stamp=seg(lt, 5.4, 6.2))
        st.badge(360, 462, "CHUYỂN NHƯỢNG HÀNH TINH MẸ!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Qua cau co ve tinh da, khach tham quan tram tro
        lx, ly = globe(st, 360, 792, r=122, t=t, lamp=True)
        orbit_path(st, 360, 792, 190, 82)
        orbit_rocks(st, 360, 792, t, n=11, rx=190, ry=82, speed=1.9, rbase=24,
                    layer="back", glow=0.55)
        st.person("bap", 130, gy - abs(math.sin(t * 5.2)) * 9, 400,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6), look=0.9)
        st.tu(594, gy - abs(math.sin(t * 5.2 + 1)) * 9, 412, expr="tit",
              pose="cheer", blink=blink_at(t), look=-0.8)
        orbit_rocks(st, 360, 792, t, n=11, rx=190, ry=82, speed=1.9, rbase=24,
                    layer="front", glow=0.55)
        st.sparkles(360, 760, t, n=10, rad=225, col=GOLD_L)
        st.bubble(360, 556, "ĐẸP NHƯ HÀNH TINH THẬT!", 30, tail=(360, 660))
        st.badge(360, 468, "QUẢ CẦU CÓ VỆ TINH ĐÁ!", 34, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Gan den du phong, xe nhe bay len
        rise = 78 * seg(lt, 1.2, 6.0) + math.sin(t * 2.6) * 7 * seg(lt, 1.2, 6.0)
        for i in range(7):  # sao xa duoi xe
            kk = (t * 0.9 + i / 7) % 1.0
            st.star(360 + math.sin(i * 2.4) * 90, 1096 - rise + kk * 66,
                    13 * (1 - kk * 0.5), GOLD_L, rot=t + i)
        hx, hy = scooter_front(st, 360, 1086 - rise, s=0.98, t=t,
                               plate="XE NHẸ")
        st.tu(132, gy, 414, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        st.person("na", 594, gy, 404, expr="tit", pose="point_l",
                  blink=blink_at(t, 0.3), look=-0.9)
        check_mark(st, 360, 612, 36)
        st.badge(360, 468, "XE NHẸ RỒI, BAY VỀ TRẠM!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Tam biet dan da, da nhap nhay sang
        lx, ly = globe(st, 448, 792, r=118, t=t, lamp=True)
        orbit_path(st, 448, 792, 182, 80)
        blink_glow = 0.35 + 0.65 * abs(math.sin(t * 3.2))
        orbit_rocks(st, 448, 792, t, n=11, rx=182, ry=80, speed=1.8, rbase=24,
                    layer="back", glow=blink_glow)
        st.tu(158, gy + bob * 0.4, 418, expr="tit",
              pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t), look=0.9)
        orbit_rocks(st, 448, 792, t, n=11, rx=182, ry=80, speed=1.8, rbase=24,
                    layer="front", glow=blink_glow)
        st.heart(300, 636 + math.sin(t * 3.4) * 10, 24)
        st.bubble(240, 556, "TẠM BIỆT ĐÀN ĐÁ!", 32, tail=(220, gy - 400))
        st.badge(360, 468, "Ở NHÀ MỚI NGOAN NHÉ!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Nhan vien vay tay, nhac mua goi hanh tinh me
        scooter_front(st, 356, 1086, s=0.94, t=t)
        orbit_rocks(st, 356, 787, t, n=3, rx=150, ry=56, speed=1.8, rbase=22,
                    layer="all", glow=0.3)
        st.tu(132, gy + abs(math.sin(t * 4.4)) * -6, 412, expr="tit",
              pose="plead", blink=blink_at(t), look=0.9)
        agent(st, 594, gy, 406, expr="cuoi", pose=talk(t, "wave_a", "wave_b"),
              blink=blink_at(t, 0.4), look=-0.9)
        st.bubble(492, 556, "HẸN GẶP LẠI!", 32, tail=(548, gy - 392))
        st.badge(350, 468, "NHỚ MUA GÓI HÀNH TINH MẸ!", 33, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Bien nho hien ra tren qua cau, chu nho doc khong ro
        lx, ly = globe(st, 360, 792, r=124, t=t, lamp=True)
        orbit_path(st, 360, 792, 192, 82)
        orbit_rocks(st, 360, 792, t, n=11, rx=192, ry=82, speed=1.5, rbase=24,
                    layer="back", glow=0.45)
        st.person("bap", 130, gy, 400, expr="ngac", pose="point",
                  blink=blink_at(t, 0.6), look=0.9)
        st.tu(594, gy, 412, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        orbit_rocks(st, 360, 792, t, n=11, rx=192, ry=82, speed=1.5, rbase=24,
                    layer="front", glow=0.45)
        pop = seg(lt, 1.0, 2.2, "back")
        if pop > 0.03:
            no_park_sign(st, 360, 884, scale=0.62 * pop, clear=False)
        qmarks(st, 360, 586, t, n=3)
        st.badge(360, 468, "QUẢ CẦU MỌC BIỂN GÌ THẾ?", 34, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Bien cam do ve tinh, dan da xep hang ngay ngan
        lx, ly = globe(st, 360, 786, r=122, t=t, lamp=True)
        orbit_path(st, 360, 786, 194, 84)
        orbit_rocks(st, 360, 786, t, n=12, rx=194, ry=84, speed=1.15, rbase=23,
                    layer="back", glow=0.5)
        st.person("na", 130, gy - abs(math.sin(t * 5.2)) * 9, 404,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.3), look=0.9)
        st.tu(594, gy - abs(math.sin(t * 5.2 + 1)) * 9, 412, expr="tit",
              pose="cheer", blink=blink_at(t), look=-0.8)
        orbit_rocks(st, 360, 786, t, n=12, rx=194, ry=84, speed=1.15, rbase=23,
                    layer="front", glow=0.5)
        no_park_sign(st, 360, 892, scale=1.0, clear=True)
        check_mark(st, 586, 612, 34)
        for i in range(12):  # sao vang mung ket tap
            kk = (t * 0.5 + i / 12) % 1.0
            x = 60 + (i * 57) % 600
            y = 520 + kk * 300
            st.star(x, y, 12, [GOLD, TEAL, RED, PURPLE][i % 4], rot=t + i)
        st.bubble(238, 556, "HA HA HA!", 34, tail=(220, gy - 392))
        st.badge(360, 468, "ĐÀN ĐÁ GIỮ TRẬT TỰ RỒI!", 34, GREEN,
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
    txt = "XE34 • BẢO HIỂM THIÊN THẠCH"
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
    rng = np.random.default_rng(34)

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

    def clack(t0, count=4, gain=0.16, pan=0.0, gap=0.24):
        """Da keu lach cach: xung ngan + tieng go da tram."""
        for i in range(count):
            add(noise(0.05, gain, lp=6, decay=0.03), t0 + i * gap, pan=pan)
            add(tone(640 + (i % 3) * 180, 420, 0.10, gain * 0.8, "sine",
                     decay=0.05), t0 + i * gap, pan=pan)

    def twinkle(t0, count=6, gain=0.10):
        for i in range(count):
            f = [1568, 2093, 2637, 3136][i % 4]
            add(tone(f, f, 0.30, gain, "sine", decay=0.18), t0 + i * 0.21,
                pan=-0.5 + (i % 4) * 0.33)

    def click(t0, gain=0.22, pan=0.0):
        add(noise(0.04, gain, lp=4, decay=0.025), t0, pan=pan)
        add(tone(1250, 900, 0.08, gain * 0.7, "square", decay=0.05), t0,
            pan=pan)

    def thud(t0, gain=0.30, pan=0.0):
        add(tone(96, 46, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(noise(0.22, gain * 0.5, lp=30, decay=0.14), t0, pan=pan)

    def crack(t0, count=4, gain=0.18, pan=0.0):
        for i in range(count):
            add(noise(0.09, gain, lp=14, decay=0.05), t0 + i * 0.28, pan=pan)
            add(tone(170 - i * 20, 88, 0.16, gain * 0.7, "sine", decay=0.08),
                t0 + i * 0.28, pan=pan)

    def pop(t0, gain=0.22, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.16, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def paper(t0, gain=0.13, pan=0.2):
        add(noise(0.5, gain, lp=4, sweep=(4, 12), decay=0.4), t0, pan=pan)
        add(noise(0.35, gain * 0.8, lp=4, sweep=(12, 4), decay=0.3),
            t0 + 0.45, pan=pan)

    def stamp(t0, gain=0.30):
        thud(t0, gain)
        add(noise(0.12, gain * 0.6, lp=10, decay=0.08), t0)
        add(tone(880, 880, 0.4, 0.12, "sine", decay=0.25), t0 + 0.12)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def cheer(t0, count=6, gain=0.10):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.12, "pluck", decay=0.30),
                t0 + i * 0.36)

    def orbit_hum(t0, dur=4.5, gain=0.085):
        """Tieng vo ve quy dao: sine uon luon theo vong quay."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 520 + 210 * np.sin(2 * np.pi * 0.55 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * env(length, 0.3) * gain
        pan = 0.65 * np.sin(2 * np.pi * 0.55 * tt)
        add(np.stack([sig * (1 - np.maximum(0, pan)),
                      sig * (1 + np.minimum(0, pan))], axis=1), t0)

    def engine(t0, dur=4.5, gain=0.15):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(74, 138, length) + 9 * np.sin(2 * np.pi * 7 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sign(np.sin(ph)) * 0.55 + 0.45 * np.sin(ph)) \
            * env(length, 0.15) * gain
        add(sig, t0)
        add(noise(dur, gain * 0.35, lp=22), t0)

    def boing(t0, gain=0.18, pan=0.0):
        length = int(0.55 * SR)
        tt = np.arange(length) / SR
        f = 160 + 340 * np.exp(-tt * 5) * np.abs(np.sin(2 * np.pi * 3 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(np.sin(ph) * env(length, 0.01, 0.34) * gain, t0, pan=pan)

    # ---------- nhac nen ke thua NHAC-034 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-034*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (43, 0.98), (61, 0.94),
                     (79, 1.0), (97, 0.96), (115, 0.98), (133, 0.95),
                     (151, 1.0), (160, 0.9)]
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

    asset_at("assets/sfx/SFX-133*.wav", 0.3, 0.9)      # mo man da doi den
    asset_at("assets/sfx/SFX-134*.wav", 3.4, 0.85)     # luat hanh tinh me
    asset_at("assets/sfx/SFX-135*.wav", 52.4, 0.85)    # rac roi xe nang lun
    asset_at("assets/sfx/SFX-136*.wav", 151.4, 0.9)    # chot hai cam do ve tinh

    # ---------- SFX synth theo canh
    clack(0.5, 5, 0.16, pan=0.25)                      # 1 da lach cach doi den
    twinkle(1.6, 4, 0.09)
    pop(2.4, 0.15)
    paper(3.6, 0.13)                                   # 2 mo hop dong
    arp(6.4, [523, 659, 784], 0.14, 0.10)
    clack(9.2, 4, 0.13)
    twinkle(11.2, 5, 0.09)
    orbit_hum(13.4, 5.5)                               # 3 da quay quanh den
    clack(15.2, 5, 0.14, gap=0.34)
    twinkle(19.4, 6, 0.10)
    orbit_hum(23.4, 5.5)                               # 4 de thuong
    arp(26.2, [659, 784, 988, 1319], 0.13, 0.11)
    twinkle(29.6, 6, 0.10)
    whoosh(33.4, 1.8, 0.17)                            # 5 dan da bay toi
    whoosh(35.6, 1.6, 0.15)
    clack(37.8, 8, 0.15, gap=0.30)
    twinkle(40.6, 6, 0.10)
    orbit_hum(43.4, 6.5, 0.10)                         # 6 he hanh tinh
    clack(45.2, 8, 0.15, gap=0.32)
    twinkle(48.8, 7, 0.10)
    crack(52.8, 4, 0.19)                               # 7 xe nang lun san
    thud(54.2, 0.30)
    whoosh(55.4, 2.2, 0.15)
    clack(57.4, 8, 0.15, gap=0.26)
    sad(59.4)
    clack(61.6, 6, 0.15, gap=0.30)                     # 8 da tu choi
    sad(64.6)
    clack(66.8, 5, 0.14, gap=0.30)
    click(70.5, 0.24)                                  # 9 tat den pha
    orbit_hum(71.2, 5.0, 0.08)
    clack(73.2, 6, 0.14, gap=0.32)
    pop(76.8, 0.16)
    arp(79.6, [587, 740, 880, 1175], 0.14, 0.11)       # 10 nha moi qua cau
    twinkle(82.4, 7, 0.10)
    clack(85.2, 5, 0.13, gap=0.32)
    click(88.6, 0.20)                                  # 11 thao den gan qua cau
    whoosh(89.4, 1.6, 0.15, down=False)
    orbit_hum(90.6, 5.5, 0.09)
    clack(92.6, 7, 0.14, gap=0.30)
    twinkle(95.4, 6, 0.10)
    paper(97.6, 0.13)                                  # 12 ky chuyen nhuong
    clack(100.2, 5, 0.12, gap=0.34)
    stamp(102.8, 0.30)
    cheer(103.8, 5, 0.10)
    twinkle(106.6, 8, 0.11)                            # 13 qua cau ve tinh da
    orbit_hum(107.4, 5.5, 0.09)
    cheer(111.4, 6, 0.10)
    click(115.5, 0.22)                                 # 14 den du phong, bay len
    engine(116.0, 6.0, 0.15)
    whoosh(119.4, 1.8, 0.14, down=False)
    twinkle(121.6, 6, 0.10)
    twinkle(124.6, 8, 0.11)                            # 15 tam biet nhap nhay
    orbit_hum(125.4, 5.5, 0.08)
    arp(129.6, [784, 659, 587, 523], 0.16, 0.10)
    clack(133.6, 5, 0.13, gap=0.34)                    # 16 hen gap lai
    arp(136.4, [523, 659, 784, 1047], 0.14, 0.11)
    twinkle(139.6, 6, 0.10)
    pop(143.2, 0.20)                                   # 17 bien moc len
    boing(143.6, 0.16)
    clack(145.4, 6, 0.13, gap=0.34)
    twinkle(148.6, 5, 0.09)
    pop(151.6, 0.20)                                   # 18 cam do ve tinh
    stamp(152.4, 0.24)
    cheer(153.6, 7, 0.11)
    arp(155.6, [659, 784, 988, 1175, 1319], 0.12, 0.11)
    twinkle(157.4, 6, 0.10)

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
    st = Stage(_bg("gara"))
    twinkles(st, 1.6)
    hx, hy = scooter_front(st, 452, 1128, s=1.02, t=1.6)
    orbit_path(st, hx, hy, 182, 72)
    orbit_rocks(st, hx, hy, 1.6, n=11, rx=182, ry=72, speed=1.9, rbase=26,
                layer="back", glow=0.55)
    st.tu(156, 1146, 472, expr="ngac", pose="point", blink=0, look=0.9)
    orbit_rocks(st, hx, hy, 1.6, n=11, rx=182, ry=72, speed=1.9, rbase=26,
                layer="front", glow=0.55)
    rock(st, hx + 118, hy - 96, r=40, t=1.6, seed=1, glow=0.6)
    st.rr(508, hy - 196, 664, hy - 140, 14, (255, 255, 255, 255), RED, 4)
    st.text(586, hy - 168, "ĐỀN!", 40, RED)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BẢO HIỂM", (255, 214, 64)),
                                    ("THIÊN THẠCH", (255, 255, 255)),
                                    ("XE = HÀNH TINH MẸ?!", (110, 220, 210)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 70 + i * 118), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE34", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "ĐÀN ĐÁ QUAY QUANH ĐÈN PHA NHƯ VỆ TINH!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(150, 90, 230, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE34.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE34"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE34.mp4", "srt": "XE34.srt",
                    "thumbnail": "XE34.jpg", "seo_json": "XE34-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE34.json",
                    "engine": "engine/render_xe34.py"}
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
            [1.8, 8, 18, 28, 37.5, 47.5, 57, 65.5, 74.5, 83.5, 92.5, 101.5,
             110.5, 119.5, 128.5, 137.5, 146.5, 155.5]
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
