"""Render tron tap XE33 "Duong vanh dai sao Tho" (171s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE29).
Gag: doan xe chay vong vanh dai sao Tho qua quan pho lan thu chin -> luat
"an du mot vong hanh moi mo cong" -> Tu chua hanh nen cong dong -> Tu an het
vong hanh, cong sang mo -> mua them quay mang theo -> duong cao toc xoan
sang ruc xuat hien. Sao Tho + vanh dai lap lanh, hoi pho bay, lat hanh xep
vong trong bat, cong portal dong/mo, cao toc xoan oc dong moi canh.
Phu de dot + SRT.
Am thanh: NHAC-033 loop + nen tram vu tru (hum tram, tia sang) + SFX synth
(hup pho, chuong quan leng keng, may xe vu tru, cong chime, an hanh pop,
quay gion crunch, rumbling cao toc xoan) + SFX ke thua xe33 (SFX-129..132).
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

# Ba chu quan pho: toc bac bui, kinh lao, ao do cam + tap de (overlay)
chars.DESIGNS["bachu"] = dict(top=(214, 96, 58, 255), top_sh=(178, 72, 42, 255),
                              pants=(84, 62, 52, 255), shoe=(90, 60, 40, 255),
                              hair="grey", chubby=1.08,
                              skin=(250, 205, 175, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE33.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bà chủ quán phở": (255, 140, 190)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
CREAM = (255, 240, 205, 255)
ONION = (86, 204, 92, 255)
ONION_D = (34, 150, 66, 255)
BROTH = (250, 214, 140, 255)
WOOD = (150, 98, 58, 255)
WOOD_D = (112, 70, 40, 255)
ICE = (196, 224, 238, 255)
ICE_D = (140, 178, 208, 255)
SPACE = (26, 30, 66, 255)
GLOW = (140, 240, 220, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="tram"):
    key = ("bg33", kind)

    def make():
        img = Image.new("RGB", (W, H), (24, 28, 64))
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

        def ring_band(cx, cy, rx, ry, ang, col, wdt, front_only=False):
            pts = []
            n = 48
            for i in range(n + 1):
                a = i / n * 2 * math.pi
                if front_only and not (0.05 < a < math.pi - 0.05):
                    continue
                px = cx + math.cos(a) * rx
                py = cy + math.sin(a) * ry + math.cos(a) * rx * math.tan(ang)
                pts.append((px, py))
            if len(pts) > 1:
                line(pts, col, wdt)

        # troi vu tru sau -> tim -> xanh ngoc o chan troi
        stops = [(18, 22, 58), (44, 36, 96), (66, 62, 138), (52, 110, 140)]
        for i in range(28):
            k = i / 27
            seg_i = min(2, int(k * 3))
            kk = k * 3 - seg_i
            col = tuple(int(lerp(stops[seg_i][j], stops[seg_i + 1][j], kk))
                        for j in range(3))
            d.rectangle([0, X(i * 31), W, X((i + 1) * 31)], fill=col)
        # sao tinh
        for i in range(90):
            sx = (i * 137 + 41) % 720
            sy = (i * 89 + 23) % 800
            r = 2 + (i % 3)
            a = 120 + (i * 37) % 135
            el(sx - r, sy - r, sx + r, sy + r, (255, 248, 220, a))
            if i % 9 == 0:
                line([(sx - 9, sy), (sx + 9, sy)], (255, 248, 220, 160), 2)
                line([(sx, sy - 9), (sx, sy + 9)], (255, 248, 220, 160), 2)
        # tinh van mo
        for (nx, ny, nr, ncol) in [(150, 300, 150, (120, 90, 200, 46)),
                                    (600, 470, 170, (40, 180, 190, 40)),
                                    (360, 130, 190, (90, 120, 220, 36))]:
            el(nx - nr, ny - nr * 0.42, nx + nr, ny + nr * 0.42, ncol)

        # sao Tho + vanh dai
        if kind == "quan":
            scx, scy, sr = 148, 196, 92
        else:
            scx, scy, sr = 566, 208, 118
        ring_band(scx, scy, sr * 1.85, sr * 0.42, -0.16,
                  (238, 214, 160, 235), 20)
        ring_band(scx, scy, sr * 1.62, sr * 0.36, -0.16,
                  (200, 220, 235, 220), 10)
        el(scx - sr, scy - sr * 0.86, scx + sr, scy + sr * 0.86,
           (246, 205, 140, 255), OUTLINE, 4)
        for i, (dy, col) in enumerate([(-0.52, (238, 178, 110, 255)),
                                       (-0.24, (252, 226, 170, 255)),
                                       (0.06, (232, 168, 104, 255)),
                                       (0.36, (248, 214, 152, 255))]):
            el(scx - sr * 0.94, scy + dy * sr - 13, scx + sr * 0.94,
               scy + dy * sr + 13, col)
        el(scx - sr * 0.55, scy - sr * 0.62, scx - sr * 0.05,
           scy - sr * 0.28, (255, 240, 205, 190))
        ring_band(scx, scy, sr * 1.85, sr * 0.42, -0.16,
                  (250, 230, 180, 255), 15, front_only=True)
        ring_band(scx, scy, sr * 1.60, sr * 0.355, -0.16,
                  (170, 230, 240, 255), 7, front_only=True)
        for i in range(10):  # cuc bang tren vanh
            a = i / 10 * 2 * math.pi + 0.4
            px = scx + math.cos(a) * sr * 1.85
            py = scy + math.sin(a) * sr * 0.42 - math.cos(a) * sr * 0.30
            if 10 < px < 710 and 40 < py < 430:
                el(px - 7, py - 5, px + 7, py + 5, (235, 248, 255, 255),
                   OUTLINE, 2)

        # module tram vu tru nho ben trai / phai
        mx = 96 if kind != "quan" else 622
        rr(mx - 62, 356, mx + 62, 452, 26, (210, 224, 238, 255), OUTLINE, 4)
        rr(mx - 62, 356, mx + 62, 388, 16, TEAL, OUTLINE, 3)
        for wx in (-34, 0, 34):
            el(mx + wx - 13, 402, mx + wx + 13, 428, (255, 226, 130, 255),
               OUTLINE, 3)
        line([(mx, 356), (mx, 312)], (200, 216, 228, 255), 5)
        el(mx - 8, 296, mx + 8, 312, RED, OUTLINE, 2)
        rr(mx - 20, 452, mx + 20, 540, 8, (150, 170, 196, 255), OUTLINE, 3)

        # san bang vanh dai (mat dat)
        poly([(-20, 852), (740, 822), (740, 1300), (-20, 1300)],
             (168, 202, 228, 255), outline=None)
        d.rectangle([0, X(1010), W, H], fill=(146, 184, 216))
        for i in range(7):  # vet nut bang + da
            gx = 40 + (i * 113) % 650
            gy_ = 900 + (i * 67) % 330
            line([(gx, gy_), (gx + 52, gy_ + 14), (gx + 96, gy_ + 4)],
                 (230, 246, 255, 170), 4)
            el(gx + 120, gy_ + 40, gx + 168, gy_ + 66, ICE_D, OUTLINE, 2)
        # duong vanh dai uon cong phia sau
        road = [(x, 862 - math.sin(x / 720 * math.pi) * 46)
                for x in range(-20, 761, 40)]
        line(road, (70, 84, 120, 255), 44)
        line(road, (96, 116, 156, 255), 34)
        for i in range(9):
            x = 30 + i * 82
            y = 862 - math.sin(x / 720 * math.pi) * 46
            line([(x, y), (x + 34, y - 3)], (255, 236, 160, 255), 6)
        line([(x, y - 22) for x, y in road], GLOW, 5)
        line([(x, y + 22) for x, y in road], (255, 170, 200, 255), 5)

        # quan pho sau lung (mai che + quay + noi)
        qx = 360
        for px in (qx - 168, qx + 168):
            rr(px - 9, 640, px + 9, 900, 6, WOOD_D, OUTLINE, 3)
        # mai che soc do kem
        for i in range(8):
            x0 = qx - 200 + i * 50
            poly([(x0, 668), (x0 + 26, 596), (x0 + 76, 596), (x0 + 50, 668)],
                 RED if i % 2 == 0 else CREAM)
        poly([(qx - 200, 668), (qx - 174, 596), (qx + 226, 596),
              (qx + 200, 668)], (0, 0, 0, 0))
        line([(qx - 200, 668), (qx + 200, 668)], OUTLINE, 5)
        for i in range(8):  # diem song mai
            x0 = qx - 200 + i * 50
            el(x0 + 4, 656, x0 + 46, 690, RED if i % 2 == 0 else CREAM,
               OUTLINE, 2)
        for px in (qx - 120, qx + 120):
            rr(px - 6, 544, px + 6, 610, 4, WOOD_D, OUTLINE, 2)
        rr(qx - 150, 496, qx + 150, 548, 14, (28, 34, 58, 245),
           (255, 214, 64, 255), 4)
        txt(qx, 522, "PHỞ VÀNH ĐAI", 38, (255, 226, 130, 255))
        # den long hai ben
        for lx in (qx - 196, qx + 196):
            line([(lx, 640), (lx, 676)], OUTLINE, 4)
            el(lx - 24, 676, lx + 24, 732, (255, 170, 60, 255), OUTLINE, 3)
            el(lx - 12, 690, lx + 12, 718, (255, 226, 130, 255))
            txt(lx, 704, "PHỞ", 20, (160, 60, 30, 255))
        # quay go + noi pho + ke bat
        rr(qx - 178, 806, qx + 178, 902, 12, WOOD, OUTLINE, 4)
        for i in range(5):
            line([(qx - 170, 826 + i * 17), (qx + 170, 826 + i * 17)],
                 WOOD_D, 4)
        rr(qx - 190, 786, qx + 190, 812, 10, (196, 140, 84, 255), OUTLINE, 3)
        el(qx - 150, 726, qx - 46, 800, (198, 212, 226, 255), OUTLINE, 4)
        el(qx - 150, 726, qx - 46, 756, BROTH, OUTLINE, 3)
        rr(qx - 106, 712, qx - 90, 730, 5, OUTLINE)
        for i in range(3):  # bat xep tren quay
            bx = qx + 52 + i * 52
            poly([(bx - 24, 786), (bx + 24, 786), (bx + 15, 764),
                  (bx - 15, 764)], (255, 255, 255, 255))
            el(bx - 24, 756, bx + 24, 772, BROTH, OUTLINE, 2)
        # bang gia nho
        rr(qx + 96, 686, qx + 172, 752, 8, (255, 248, 226, 255), OUTLINE, 3)
        txt(qx + 134, 706, "PHỞ", 24, RED)
        txt(qx + 134, 734, "QUẨY", 24, TEAL)
        # bien khu vuc
        if kind == "tram":
            sign, scol = "TRẠM VÀNH ĐAI", TEAL
        elif kind == "quan":
            sign, scol = "QUÁN PHỞ SAO THỔ", RED
        else:
            sign, scol = "CỔNG LỐI RA", (96, 72, 190, 255)
        rr(196, 372, 404, 424, 14, scol, (255, 255, 255, 255), 4)
        txt(300, 398, sign, 29)
        rr(290, 424, 310, 560, 5, (150, 170, 196, 255), OUTLINE, 3)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def twinkles(st, t, n=12, seed=0):
    for i in range(n):
        x = (i * 173 + seed * 61 + 37) % 700 + 10
        y = (i * 97 + seed * 43 + 30) % 560 + 24
        s = 6 + 5 * abs(math.sin(t * 2.6 + i * 1.7))
        st.star(x, y, s, (255, 246, 200, 220), rot=t * 0.6 + i)


def float_rocks(st, t, n=5, seed=0):
    for i in range(n):
        x = ((i * 211 + seed * 37 + t * (14 + i * 4)) % 800) - 40
        y = 500 + (i * 71) % 260 + math.sin(t * 1.4 + i * 2.0) * 12
        r = 13 + (i % 3) * 6
        st.poly([(x - r, y), (x - r * 0.4, y - r * 0.8), (x + r * 0.6, y - r * 0.6),
                 (x + r, y + r * 0.3), (x + r * 0.2, y + r * 0.8),
                 (x - r * 0.7, y + r * 0.6)], ICE, OUTLINE)
        st.el(x - r * 0.4, y - r * 0.5, x + r * 0.2, y, (240, 250, 255, 255))


def steam(st, cx, cy, t, n=3, scale=1.0, col=(255, 255, 255, 190)):
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 34 * scale + math.sin(t * 2.4 + i * 2.1) * 9
        y = cy - ph * 96 * scale
        r = (13 + ph * 22) * scale
        st.el(x - r, y - r * 0.62, x + r, y + r * 0.62,
              col[:3] + (int(col[3] * (1 - ph * 0.75)),))


def ba_chu(st, gx, gy, h=410, expr="cuoi", pose="hold", blink=0, look=0.0,
           leg=0.0):
    """Ba chu quan pho: bui toc bac, kinh lao, tap de hoa."""
    st.el(gx + h * 0.10, gy - h - 32, gx + h * 0.10 + 56, gy - h + 24,
          (208, 210, 220, 255), OUTLINE, 3)
    st.person("bachu", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    st.poly([(gx - h * 0.13, gy - h * 0.56), (gx + h * 0.13, gy - h * 0.56),
             (gx + h * 0.17, gy - h * 0.30), (gx - h * 0.17, gy - h * 0.30)],
            (255, 246, 226, 255))
    st.rr(gx - h * 0.08, gy - h * 0.44, gx + h * 0.08, gy - h * 0.34, 8,
          (250, 226, 190, 255), OUTLINE, 3)
    st.el(gx - 11, gy - h * 0.415, gx + 11, gy - h * 0.375,
          (255, 150, 90, 255), OUTLINE, 2)
    ey = gy - h * 0.815
    for sgn in (-1, 1):
        ex = gx + sgn * h * 0.105
        st.el(ex - h * 0.082, ey - h * 0.082, ex + h * 0.082,
              ey + h * 0.082, None, OUTLINE, 3)
    st.line([(gx - h * 0.025, ey), (gx + h * 0.025, ey)], OUTLINE, 4)


def onion_slice(st, cx, cy, r, glow=False):
    if glow:
        st.el(cx - r * 1.45, cy - r * 1.45, cx + r * 1.45, cy + r * 1.45,
              (140, 255, 160, 55))
    st.el(cx - r, cy - r * 0.78, cx + r, cy + r * 0.78, ONION, OUTLINE)
    st.el(cx - r * 0.62, cy - r * 0.46, cx + r * 0.62, cy + r * 0.46,
          (226, 255, 220, 255), ONION_D)
    st.el(cx - r * 0.26, cy - r * 0.2, cx + r * 0.26, cy + r * 0.2,
          ONION, outline=None)


def pho_bowl(st, cx, cy, w=300, t=0.0, onion=8, eaten=0, glow=False,
             noodles_up=0.0, empty=False, steam_n=3):
    """Bat pho: cy = tam mieng bat. onion = tong lat xep vong, eaten = da an."""
    rx, ry = w / 2, w * 0.16
    st.shadow(cx, cy + w * 0.34, w * 1.02, alpha=60)
    # dia lot
    st.el(cx - rx * 0.78, cy + w * 0.26, cx + rx * 0.78, cy + w * 0.38,
          (210, 232, 246, 255), OUTLINE, 3)
    # than bat
    st.poly([(cx - rx, cy), (cx + rx, cy), (cx + rx * 0.58, cy + w * 0.30),
             (cx - rx * 0.58, cy + w * 0.30)], (255, 255, 255, 255))
    st.poly([(cx - rx * 0.86, cy + w * 0.10), (cx + rx * 0.86, cy + w * 0.10),
             (cx + rx * 0.74, cy + w * 0.20), (cx - rx * 0.74, cy + w * 0.20)],
            (64, 140, 220, 255), outline=None)
    st.text(cx, cy + w * 0.15, "PHỞ", max(18, int(w * 0.09)), (255, 255, 255, 255))
    # mieng bat + nuoc dung
    st.el(cx - rx, cy - ry, cx + rx, cy + ry, (255, 255, 255, 255), OUTLINE, 4)
    st.el(cx - rx * 0.92, cy - ry * 0.86, cx + rx * 0.92, cy + ry * 0.86,
          (240, 240, 240, 255) if empty else BROTH, OUTLINE, 2)
    if not empty:
        # soi pho
        for i in range(5):
            yy = cy - ry * 0.45 + i * ry * 0.22
            pts = [(cx - rx * 0.62 + j * rx * 0.16,
                    yy + math.sin(j * 1.8 + i * 2.0 + t * 1.5) * 4)
                   for j in range(9)]
            st.line(pts, (255, 248, 220, 255), max(3, int(w * 0.016)))
        # mieng thit + rau
        for (dx, dy) in [(-0.42, -0.2), (0.05, 0.28), (0.46, -0.28)]:
            st.el(cx + dx * rx - w * 0.055, cy + dy * ry - w * 0.028,
                  cx + dx * rx + w * 0.055, cy + dy * ry + w * 0.028,
                  (168, 96, 72, 255), OUTLINE, 2)
        for i in range(7):
            hx = cx - rx * 0.6 + i * rx * 0.2
            hy = cy + math.sin(i * 2.4) * ry * 0.4
            st.line([(hx, hy), (hx + 9, hy - 8)], ONION_D, 4)
        # vong hanh: lat xep tron quanh mieng bat
        remain = max(0, onion - eaten)
        for i in range(onion):
            a = i / max(1, onion) * 2 * math.pi - math.pi / 2
            ox = cx + math.cos(a) * rx * 0.68
            oy = cy + math.sin(a) * ry * 0.62
            if i < remain:
                pulse = 1 + (0.16 * math.sin(t * 5 + i) if glow else 0)
                onion_slice(st, ox, oy, w * 0.043 * pulse, glow=glow)
            else:  # cho trong con vet nuoc
                st.el(ox - w * 0.03, oy - w * 0.018, ox + w * 0.03,
                      oy + w * 0.018, (255, 240, 200, 160))
        if glow and remain > 0:
            st.arc(cx - rx * 0.74, cy - ry * 0.78, cx + rx * 0.74,
                   cy + ry * 0.78, 0, 360, (120, 255, 150, 200), 5)
    if noodles_up > 0:
        # dua gap pho keo len, soi pho rung theo t
        tipx = cx + rx * 0.34
        tipy = cy - w * 0.34 * noodles_up
        for dx in (-7, 9):
            st.line([(tipx + dx, tipy), (tipx + dx + w * 0.34,
                                         tipy - w * 0.30)],
                    (120, 78, 52, 255), max(4, int(w * 0.02)))
        for i in range(6):
            sx = tipx - 26 + i * 11
            pts = [(sx + math.sin(t * 6 + i + j * 1.4) * 5,
                    tipy + 4 + j * (w * 0.30 * noodles_up) / 5)
                   for j in range(6)]
            st.line(pts, (255, 248, 220, 255), max(3, int(w * 0.015)))
        onion_slice(st, tipx - 34, tipy + 10, w * 0.045)
    if steam_n:
        steam(st, cx, cy - ry - 8, t, n=steam_n, scale=w / 300)


def quy_pair(st, cx, cy, s=1.0, tilt=0.0):
    """Cap quay gion vang uon."""
    for k, dx in enumerate((-26, 26)):
        ang = tilt + (k - 0.5) * 0.22
        x0 = cx + dx * s - math.sin(ang) * 78 * s
        y0 = cy + 78 * s
        x1 = cx + dx * s + math.sin(ang) * 78 * s
        y1 = cy - 78 * s
        st.line([(x0, y0), (x1, y1)], OUTLINE, int(34 * s))
        st.line([(x0, y0), (x1, y1)], (246, 178, 82, 255), int(26 * s))
        for j in range(1, 5):
            px = lerp(x0, x1, j / 5)
            py = lerp(y0, y1, j / 5)
            st.line([(px - 11 * s, py - 6 * s), (px + 11 * s, py + 6 * s)],
                    (214, 138, 52, 255), max(3, int(6 * s)))
        st.el(x1 - 13 * s, y1 - 13 * s, x1 + 13 * s, y1 + 13 * s,
              (252, 200, 110, 255), OUTLINE, 2)


def quy_bag(st, cx, cy, w=170, t=0.0):
    """Tui quay mang theo: cy = tam tui."""
    bob = math.sin(t * 3.2) * 4
    cy = cy + bob
    quy_pair(st, cx, cy - w * 0.42, s=w / 210, tilt=math.sin(t * 2.2) * 0.06)
    st.poly([(cx - w / 2, cy - w * 0.28), (cx + w / 2, cy - w * 0.28),
             (cx + w * 0.40, cy + w * 0.52), (cx - w * 0.40, cy + w * 0.52)],
            (250, 226, 180, 255))
    st.rr(cx - w / 2, cy - w * 0.36, cx + w / 2, cy - w * 0.20, 8,
          (232, 196, 140, 255), OUTLINE, 3)
    st.el(cx - w * 0.30, cy - w * 0.02, cx + w * 0.30, cy + w * 0.34,
          (255, 255, 255, 255), RED, 3)
    st.text(cx, cy + w * 0.16, "QUẨY", int(w * 0.20), RED)


def ledger(st, cx, cy, w=250, t=0.0):
    """So ghi bien so cua ba chu."""
    bob = math.sin(t * 2.6) * 4
    cy += bob
    st.poly([(cx - w / 2, cy - w * 0.34), (cx, cy - w * 0.26),
             (cx, cy + w * 0.36), (cx - w / 2, cy + w * 0.28)],
            (255, 250, 236, 255))
    st.poly([(cx + w / 2, cy - w * 0.34), (cx, cy - w * 0.26),
             (cx, cy + w * 0.36), (cx + w / 2, cy + w * 0.28)],
            (255, 244, 218, 255))
    st.line([(cx, cy - w * 0.26), (cx, cy + w * 0.36)], OUTLINE, 4)
    st.text(cx - w * 0.25, cy - w * 0.16, "SỔ KHÁCH", int(w * 0.11), RED)
    st.text(cx + w * 0.25, cy - w * 0.16, "VÒNG 9", int(w * 0.11), TEAL)
    for i in range(3):
        yy = cy + w * (0.0 + i * 0.11)
        st.line([(cx - w * 0.42, yy), (cx - w * 0.08, yy + 5)],
                (150, 160, 180, 255), 4)
        st.line([(cx + w * 0.08, yy + 5), (cx + w * 0.42, yy)],
                (150, 160, 180, 255), 4)
    st.text(cx, cy + w * 0.30, "XE VÀNG ×9", int(w * 0.10), INK)


def rule_sign(st, cx, cy, w=330, t=0.0):
    """Bien chi dan vu tru: luat vong hanh."""
    for px in (cx - w * 0.36, cx + w * 0.36):
        st.rr(px - 8, cy + w * 0.30, px + 8, cy + w * 0.78, 6,
              (150, 170, 196, 255), OUTLINE, 3)
    st.rr(cx - w / 2, cy - w * 0.42, cx + w / 2, cy + w * 0.34, 22,
          (24, 32, 66, 248), GLOW, 5)
    st.text(cx, cy - w * 0.28, "ĂN ĐỦ", int(w * 0.15), (255, 226, 130, 255))
    st.text(cx, cy - w * 0.08, "1 VÒNG HÀNH", int(w * 0.145), (255, 255, 255, 255))
    # vong hanh mini giua bien
    for i in range(8):
        a = i / 8 * 2 * math.pi + t * 0.7
        onion_slice(st, cx + math.cos(a) * w * 0.20,
                    cy + w * 0.10 + math.sin(a) * w * 0.055, w * 0.034,
                    glow=True)
    st.text(cx, cy + w * 0.24, "→ MỞ CỔNG RA", int(w * 0.125), GLOW)
    st.sparkles(cx, cy, t, n=6, rad=w * 0.52)


def portal(st, cx, cy, rx=150, ry=210, t=0.0, open_k=0.0):
    """Cong vanh dai: open_k 0 dong kin, 1 mo sang."""
    # vong ngoai xoay
    for i in range(14):
        a = i / 14 * 2 * math.pi + t * (0.5 + open_k * 0.9)
        x = cx + math.cos(a) * rx
        y = cy + math.sin(a) * ry
        col = GLOW if i % 2 == 0 else GOLD
        st.el(x - 13, y - 13, x + 13, y + 13, col, OUTLINE, 2)
    st.arc(cx - rx, cy - ry, cx + rx, cy + ry, 0, 360,
           (120, 220, 230, 255), 12)
    st.arc(cx - rx * 0.86, cy - ry * 0.86, cx + rx * 0.86, cy + ry * 0.86,
           0, 360, (255, 214, 120, 255), 7)
    if open_k > 0.03:
        # loi sang ben trong, tia sang
        for k in range(4):
            rr_ = 1 - k * 0.20
            col = [(255, 246, 200), (190, 245, 230), (140, 230, 250),
                   (255, 255, 255)][k]
            a = int((90 + k * 42) * open_k)
            st.el(cx - rx * 0.80 * rr_, cy - ry * 0.80 * rr_,
                  cx + rx * 0.80 * rr_, cy + ry * 0.80 * rr_, col + (a,))
        for i in range(8):
            a = i / 8 * 2 * math.pi + t * 0.8
            x1 = cx + math.cos(a) * rx * 0.78
            y1 = cy + math.sin(a) * ry * 0.78
            x2 = cx + math.cos(a) * rx * (1.08 + 0.10 * math.sin(t * 4 + i))
            y2 = cy + math.sin(a) * ry * (1.08 + 0.10 * math.sin(t * 4 + i))
            st.line([(x1, y1), (x2, y2)], (255, 240, 180, 190), 7)
        st.sparkles(cx, cy, t, n=9, rad=rx * 0.95)
        # sao Tho nho ben kia cong
        st.el(cx - 44, cy - 66, cx + 44, cy + 10, (246, 205, 140, 235),
              OUTLINE, 3)
        st.arc(cx - 78, cy - 48, cx + 78, cy - 8, 15, 165,
               (250, 230, 180, 255), 9)
    else:
        # dong: man toi + khoa lat hanh + dau X
        st.el(cx - rx * 0.80, cy - ry * 0.80, cx + rx * 0.80,
              cy + ry * 0.80, (30, 36, 80, 225))
        for i in range(5):
            yy = cy - ry * 0.55 + i * ry * 0.27
            pts = [(cx - rx * 0.62 + j * rx * 0.16,
                    yy + math.sin(j * 1.6 + t * 2.2 + i) * 6)
                   for j in range(9)]
            st.line(pts, (96, 130, 200, 170), 6)
        onion_slice(st, cx, cy - ry * 0.14, min(42, rx * 0.34), glow=True)
        st.text(cx, cy + ry * 0.30, "CHƯA MỞ", max(19, int(rx * 0.23)),
                (255, 170, 170, 255))


def spiral_highway(st, cx, cy, t=0.0, prog=1.0):
    """Duong cao toc xoan oc sang ruc."""
    pts = []
    turns = 2.15
    n = 90
    for i in range(n + 1):
        k = i / n
        a = -math.pi / 2 + k * turns * 2 * math.pi
        r = lerp(238, 42, k) * prog
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r * 0.82
                    - k * 60 * prog))
    # hao quang + mat duong
    st.line(pts, (120, 240, 255, 150), 70)
    st.line(pts, OUTLINE, 52)
    st.line(pts, (98, 128, 186, 255), 44)
    # mep sang hai ben (xap xi bang dich tam)
    for sgn, col in ((-1, GLOW), (1, (255, 170, 220, 255))):
        edge = []
        for i, (x, y) in enumerate(pts):
            k = i / n
            a = -math.pi / 2 + k * turns * 2 * math.pi
            edge.append((x + math.cos(a) * 23 * sgn,
                         y + math.sin(a) * 19 * sgn))
        st.line(edge, col, 6)
    # vach ke chay doc duong
    phase = (t * 0.55) % 0.08
    for i in range(0, n - 3, 4):
        k = i / n
        if ((k + phase) % 0.08) < 0.04:
            st.line([pts[i], pts[i + 3]], (255, 240, 170, 255), 8)
    # den duong
    for i in range(0, n, 9):
        x, y = pts[i]
        st.el(x - 8, y - 30, x + 8, y - 14, (255, 226, 130, 255), OUTLINE, 2)
    st.sparkles(cx, cy - 40, t, n=8, rad=250 * prog)


def exhaust(st, cx, cy, t, n=5, flip=-1):
    for i in range(n):
        ph = (t * 1.5 + i / n) % 1.0
        x = cx + flip * ph * 110
        y = cy - ph * 44 + math.sin(t * 5 + i * 2) * 6
        r = 11 + ph * 24
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              (230, 240, 250, int(190 * (1 - ph))))


def speed_lines(st, t, y0=760, n=5, col=(255, 255, 255, 170)):
    for i in range(n):
        x = 720 - ((t * 330 + i * 173) % 820)
        y = y0 + i * 46
        st.line([(x, y), (x + 76, y)], col, 7)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 674, 1.03), (370, 666, 1.06))
CAM[8] = ((360, 692, 1.01), (364, 688, 1.05))
CAM[11] = ((360, 686, 1.02), (356, 682, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9
    shake_g = math.sin(t * 12) * 3 if sn == 17 else 0.0

    kind = "tram" if sn <= 6 else ("quan" if sn <= 12 else "cong")
    st = Stage(_bg(kind))
    twinkles(st, t, n=11, seed=sn)
    float_rocks(st, t, n=4, seed=sn)
    steam(st, 262, 716, t, n=3, scale=0.9)  # hoi noi pho tren quay

    if sn == 1:
        # Doan xe chay vong vanh dai, quan pho hien lan thu chin, ba vay tay
        mv = math.sin(t * 2.6) * 22
        st.scooter(486 + mv, gy + 44, length=330, wheel=t * 3.2)
        exhaust(st, 336 + mv, gy - 6, t, n=5, flip=-1)
        speed_lines(st, t, y0=724, n=4)
        ba_chu(st, 596, gy - 96, 300, expr="tit", pose="wave_a",
               blink=blink_at(t, 0.5), look=-0.8)
        st.tu(188, gy - abs(math.sin(t * 7)) * 10, 452, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.9,
              leg=leg * 0.7)
        # vong lap lai + so 9 lon
        st.arc(286, 500, 434, 620, 30, 330, (255, 214, 64, 255), 10)
        st.poly([(420, 522), (452, 556), (404, 562)], GOLD)
        st.text(360, 560, "×9", 64, (255, 226, 130, 255), stroke=3)
        st.badge(360, 462, "QUÁN PHỞ LẦN THỨ CHÍN?!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Ba chu thuoc bien so, ghi so khong can hoi ten
        ba_chu(st, 160, gy, 438, expr="tit",
               pose=talk(t, "wave_a", "point"), blink=blink_at(t, 0.5),
               look=0.8)
        ledger(st, 398, 700 + bob, w=262, t=t)
        st.tu(606, gy - 58, 318, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.bubble(404, 588, "THUỘC CẢ BIỂN SỐ!", 31, tail=(250, gy - 470))
        st.badge(360, 462, "VÒNG NÀY LÀ VÒNG THỨ CHÍN!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na doc bien chi dan: an du mot vong hanh moi mo cong
        rule_sign(st, 418, 716, w=338, t=t)
        portal(st, 638, 668, rx=62, ry=96, t=t, open_k=0.0)
        st.person("na", 158, gy, 432, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(624, gy - 44, 272, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.7)
        st.badge(330, 462, "LUẬT VÀNH ĐAI SAO THỔ!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Tu an pho ngon lanh, chua lai vong hanh noi tren bat
        pho_bowl(st, 430, 826, w=360, t=t, onion=8, eaten=0, glow=True,
                 noodles_up=0.75 + 0.25 * math.sin(t * 2.4))
        st.tu(178, gy - abs(math.sin(t * 5)) * 6, 452, expr="tit",
              pose=talk(t, "eat", "cheer"), blink=blink_at(t), look=0.9)
        st.bubble(252, 552, "NGON QUÁ!", 33, tail=(212, gy - 492))
        st.badge(360, 462, "ĂN HẾT BÁT NÀY LÀ XONG!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap hup xi xup hai bat sach hanh, cong van chua mo
        pho_bowl(st, 368, 838, w=330, t=t, onion=8, eaten=8,
                 noodles_up=0.65 + 0.3 * math.sin(t * 3.0))
        pho_bowl(st, 540, 884, w=210, t=t + 2, onion=8, eaten=8, empty=True,
                 steam_n=1)
        st.text(540, 796, "BÁT 2 ✓", 30, GLOW, stroke=2)
        portal(st, 498, 618, rx=66, ry=98, t=t, open_k=0.0)
        st.person("bap", 178, gy, 438, expr="tit",
                  pose=talk(t, "eat", "cheer"), blink=blink_at(t, 0.6),
                  look=0.8)
        st.tu(612, gy - 72, 300, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.7)
        st.badge(330, 462, "HAI BÁT RỒI VẪN THÈM!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Ba chi lat hanh trong bat Tu, cong van dong kin
        portal(st, 498, 626, rx=78, ry=116, t=t, open_k=0.0)
        pho_bowl(st, 392, 844, w=340, t=t, onion=8, eaten=0, glow=True)
        ba_chu(st, 162, gy, 436, expr="cuoi",
               pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.5),
               look=0.9)
        st.tu(624, gy - 56, 288, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8)
        st.bubble(300, 556, "HÀNH CÒN NGUYÊN KÌA!", 30, tail=(220, gy - 476))
        st.badge(330, 462, "CHỪA HÀNH, CỔNG CHƯA MỞ!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Tu dinh no may chay tiep, Na giu tay lai chi vao bat pho
        rev = math.sin(t * 16) * 3
        st.scooter(432 + rev, gy + 44, length=350, wheel=t * 1.2)
        exhaust(st, 288 + rev, gy - 4, t, n=6, flip=-1)
        pho_bowl(st, 612, 886, w=168, t=t, onion=8, eaten=0, glow=True,
                 steam_n=2)
        st.person("na", 158, gy, 432, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(406, gy - 128 + rev, 386, expr="ngac", pose="grip",
              blink=blink_at(t), look=0.6)
        st.badge(360, 462, "ĐỊNH CHẠY THÊM VÒNG NỮA?!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Na chi vong hanh tron nho tren mat nuoc pho (can bat lon)
        pho_bowl(st, 428, 820, w=420, t=t, onion=10, eaten=0, glow=True)
        st.rings(428, 820, t, col=(120, 255, 150, 255), n=3, r0=120)
        st.person("na", 156, gy, 432, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(614, gy - 68, 304, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.bubble(268, 552, "CHÌA KHÓA ĐÂY NÀY!", 31, tail=(196, gy - 476))
        st.badge(340, 462, "LÁT HÀNH LÀ CHÌA KHÓA!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Bap dem lat hanh: dung mot vong tron chua an mieng nao
        pho_bowl(st, 392, 796, w=380, t=t, onion=8, eaten=0, glow=True)
        st.person("bap", 158, gy, 434, expr="cuoi",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(628, gy - 56, 288, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8)
        for i in range(8):
            a = i / 8 * 2 * math.pi - math.pi / 2
            nx = 392 + math.cos(a) * 150
            ny = 796 + math.sin(a) * 58 - 42
            st.el(nx - 19, ny - 19, nx + 19, ny + 19, (255, 255, 255, 245),
                  TEAL, 3)
            st.text(nx, ny, str(i + 1), 24, INK)
        st.badge(340, 462, "ĐÚNG MỘT VÒNG HÀNH!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Tu nham mat an tung lat hanh, doan co vu
        eaten = int(clamp(lt / 8.6) * 8.99)
        pho_bowl(st, 360, 928, w=300, t=t, onion=8, eaten=eaten, glow=True,
                 steam_n=2)
        # lat hanh bay tu bat len mieng Tu theo nhip an
        ph = (lt % 1.08) / 1.08
        if eaten < 8:
            fx = lerp(442, 372, ease(ph, "io"))
            fy = lerp(916, gy - 262, ease(ph, "io")) - math.sin(ph * math.pi) * 60
            onion_slice(st, fx, fy, 24, glow=True)
        st.tu(360, gy - 42, 452, expr="tit" if lt > 7.6 else "lo",
              pose=talk(t, "eat", "wide"), blink=1 if lt < 7.6 else blink_at(t),
              look=0.3)
        st.person("na", 150, gy - 16, 330, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=0.8)
        st.person("bap", 574, gy - 16, 330, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.rr(78, 502, 314, 552, 24, (20, 60, 36, 240), ONION, 3)
        st.text(196, 527, f"HÀNH CÒN: {8 - eaten}/8", 29, (190, 255, 200, 255))
        st.badge(360, 462, "KHÔNG THÍCH HÀNH, VẪN ĂN HẾT!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Cong sang mo giua vanh dai, anh sang tran vao quan
        k = seg(lt, 0.4, 3.2, "io")
        portal(st, 452, 726, rx=lerp(96, 158, k), ry=lerp(140, 218, k),
               t=t, open_k=k)
        pho_bowl(st, 452, 956, w=230, t=t, onion=8, eaten=8, steam_n=1)
        ba_chu(st, 164, gy, 436, expr="tit",
               pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.5),
               look=0.9)
        st.tu(614, gy - 66, 308, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.bubble(268, 552, "MỞ RỒI KÌA!", 33, tail=(210, gy - 480))
        st.badge(340, 462, "CỔNG VÀNH ĐAI MỞ RỒI!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Doan dat xe huong ve cong, ba vay khan tien khach
        portal(st, 566, 700, rx=128, ry=188, t=t, open_k=1.0)
        mv = math.sin(t * 2.2) * 14
        st.scooter(452 + mv, gy + 46, length=300, wheel=t * 2.0)
        st.person("na", 158, gy, 432, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.9)
        ba_chu(st, 306, gy - 70, 300, expr="tit", pose="wave_a",
               blink=blink_at(t, 0.5), look=0.7)
        # khan vay tren tay ba
        wx = 306 + 116 + math.sin(t * 6) * 16
        wy = gy - 70 - 284 + math.cos(t * 6) * 10
        st.poly([(wx, wy), (wx + 64, wy - 22), (wx + 74, wy + 30),
                 (wx + 8, wy + 44)], (255, 170, 200, 255))
        st.tu(612, gy - 64, 306, expr="tit", pose="wave_a",
              blink=blink_at(t), look=-0.6)
        st.badge(330, 462, "ĂN ĐỦ HÀNH, LỐI RA TỰ MỞ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Doan xe chay qua cong sang, vanh dai lui lai sau
        portal(st, 500, 712, rx=168, ry=232, t=t, open_k=1.0)
        mv = math.sin(t * 3.0) * 26
        st.scooter(462 + mv, gy + 48, length=356, wheel=t * 4.2)
        exhaust(st, 296 + mv, gy - 2, t, n=6, flip=-1)
        speed_lines(st, t, y0=700, n=5)
        st.tu(448 + mv, gy - 140, 404, expr="tit",
              pose=talk(t, "grip", "cheer"), blink=blink_at(t), look=0.7)
        st.person("na", 164, gy - 44, 330, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=0.8)
        st.badge(340, 462, "RA KHỎI VÀNH ĐAI THÔI!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Bap quay lai quan xin them quay, ba dua tui, Tu cuoi
        portal(st, 618, 660, rx=78, ry=116, t=t, open_k=1.0)
        quy_bag(st, 462, 812 + bob, w=176, t=t)
        ba_chu(st, 332, gy - 36, 344, expr="tit", pose="hold",
               blink=blink_at(t, 0.5), look=0.7)
        st.person("bap", 158, gy, 436, expr="tit",
                  pose=talk(t, "plead", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.heart(462, 646 - abs(math.sin(t * 3.4)) * 20, 24)
        st.tu(606, gy - 62, 312, expr="tit", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.bubble(268, 552, "THÊM QUẨY NỮA!", 32, tail=(198, gy - 482))
        st.badge(330, 462, "PHỞ NGON, GỌI THÊM QUẨY!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Ba goi quay, doan cam on, cong van mo sang
        portal(st, 600, 676, rx=102, ry=150, t=t, open_k=1.0)
        quy_bag(st, 396, 812 + bob, w=210, t=t)
        st.sparkles(396, 740, t, n=7, rad=110)
        ba_chu(st, 164, gy, 436, expr="tit",
               pose=talk(t, "hold", "wave_a"), blink=blink_at(t, 0.5),
               look=0.8)
        st.tu(608, gy - 64, 310, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(330, 462, "QUẨY MANG THEO ĐƯỜNG XA!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Tu cam tui quay, no may, chuan bi qua cong lan nua
        portal(st, 572, 692, rx=122, ry=178, t=t, open_k=1.0)
        rev = math.sin(t * 15) * 3
        st.scooter(400 + rev, gy + 46, length=350, wheel=t * 1.6)
        exhaust(st, 242 + rev, gy - 4, t, n=6, flip=-1)
        st.tu(392 + rev, gy - 132, 398, expr="tit",
              pose=talk(t, "grip", "cheer"), blink=blink_at(t), look=0.7)
        quy_bag(st, 252, 836 + bob, w=168, t=t)
        st.bubble(224, 574, "CÓ QUẨY RỒI!", 32, tail=(310, gy - 470))
        st.badge(340, 462, "VỀ THÔI, LẦN SAU GHÉ TIẾP!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Mat dat rung nhe, vet sang xoan hien sau quan pho
        k = seg(lt, 1.0, 7.6, "io")
        if k > 0.02:
            spiral_highway(st, 404, 716, t=t * 0.7, prog=0.30 + 0.70 * k)
        for i in range(3):  # vet rung mat dat
            y = gy + 30 + i * 28
            pts = [(60 + j * 60, y + math.sin(t * 12 + j * 1.8 + i) * 5)
                   for j in range(11)]
            st.line(pts, (220, 244, 255, 200), 6)
        st.person("na", 156 + shake_g, gy, 432, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(612 + shake_g, gy - 66, 310, expr="ngac", pose="hold",
              blink=blink_at(t), look=-0.8)
        quy_bag(st, 618 + shake_g, 922, w=118, t=t)
        st.bubble(272, 552, "CÓ GÌ XOẮN KÌA!", 32, tail=(200, gy - 478))
        st.badge(340, 462, "VÀNH ĐAI PHẢN ỨNG KÌA!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Duong cao toc xoan oc sang ruc mo ra tu quan pho
        spiral_highway(st, 388, 748, t=t, prog=1.0)
        st.person("bap", 152, gy, 430, expr="ngac",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(606, gy - 62, 314, expr="tit", pose="hold",
              blink=blink_at(t), look=-0.7)
        quy_bag(st, 606, 896 + bob, w=140, t=t)
        st.sparkles(606, gy - 440, t, n=7, rad=86)
        st.badge(340, 462, "ĐƯỜNG CAO TỐC XOẮN!", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.2:
            st.badge(360, 542, "XE CỘ HOẠT HÌNH • XE33", 34, RED,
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
    txt = "XE33 • ĐƯỜNG VÀNH ĐAI SAO THỔ"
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
SPACE_KEYS = [(0, 0.8), (23, 0.85), (43, 0.9), (63, 0.95), (83, 1.0),
              (103, 0.9), (123, 0.85), (143, 0.95), (162, 1.0), (171, 0.85)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(33)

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

    def slurp(t0, count=3, gain=0.16, pan=0.2):
        """Hup pho: wet sweep cao -> tram + chop mieng nhe."""
        for i in range(count):
            add(noise(0.42, gain, sweep=(4, 22), decay=0.30), t0 + i * 0.62,
                pan=pan)
            add(tone(760, 340, 0.34, gain * 0.55, "sine", decay=0.24),
                t0 + i * 0.62 + 0.04, pan=pan)
            add(tone(300, 180, 0.12, gain * 0.7, "sine", decay=0.07),
                t0 + i * 0.62 + 0.46, pan=pan)

    def bell(t0, count=4, gain=0.11, pan=-0.2):
        """Chuong quan leng keng."""
        for i in range(count):
            f = 2093 if i % 2 == 0 else 2637
            add(tone(f, f, 0.5, gain, "pluck", decay=0.30), t0 + i * 0.34,
                pan=pan + (i % 2) * 0.3)

    def engine(t0, dur=3.0, gain=0.11, pan=0.0):
        """May xe vu tru: hum dien + putt tram."""
        for i, (f0, f1) in enumerate([(82, 138), (108, 176), (126, 196),
                                      (142, 104)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4, pan=pan)
            add(tone(f0 * 4, f1 * 4, dur / 4, gain * 0.28, "sine"),
                t0 + i * dur / 4, pan=pan)
            add(noise(dur / 4, gain * 0.3, lp=22), t0 + i * dur / 4, pan=pan)

    def portal_chime(t0, gain=0.13, up=True):
        notes = [523, 659, 784, 1047, 1319] if up else [1319, 1047, 784, 659]
        for i, f in enumerate(notes):
            add(tone(f, f, 0.55, gain, "pluck", decay=0.36), t0 + i * 0.16)

    def pop(t0, gain=0.20, pan=0.0):
        add(tone(620, 190, 0.15, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.08, gain * 0.35, lp=14, decay=0.04), t0, pan=pan)

    def crunch(t0, count=4, gain=0.14, pan=0.2):
        """Quay gion: no gion ngan."""
        for i in range(count):
            add(noise(0.13, gain, lp=5, decay=0.06), t0 + i * 0.38, pan=pan)
            add(noise(0.09, gain * 0.8, lp=8, decay=0.045),
                t0 + i * 0.38 + 0.09, pan=pan)

    def whoosh(t0, dur=1.6, gain=0.16, pan=0.0):
        add(noise(dur, gain, sweep=(30, 5), decay=dur * 0.7), t0, pan=pan)
        add(tone(240, 720, dur * 0.8, gain * 0.4, "sine", decay=dur * 0.6),
            t0, pan=pan)

    def rumble(t0, dur=2.8, gain=0.22):
        add(tone(58, 92, dur, gain, "sine", decay=dur * 0.85), t0)
        add(tone(87, 138, dur * 0.85, gain * 0.55, "sine", decay=dur * 0.7),
            t0 + 0.2)
        add(noise(dur, gain * 0.4, lp=70, decay=dur * 0.75), t0)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.38, gain, "pluck", decay=0.24), t0 + i * gap)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(659 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def ting(t0, gain=0.10, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.34, gain, "pluck", decay=0.20), t0, pan=pan)

    def steam_hiss(t0, dur=1.8, gain=0.07, pan=-0.3):
        add(noise(dur, gain, lp=3, decay=dur * 0.8), t0, pan=pan)

    # ---------- nhac nen ke thua NHAC-033 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-033*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.94), (53, 0.98), (83, 0.95),
                     (103, 1.0), (123, 0.97), (143, 0.98), (162, 1.0),
                     (171, 0.9)]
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

    # ---------- nen tram vu tru: hum tram + khi nhe + tia sang rai rac
    tt = np.arange(n) / SR
    s_env = np.array([track(float(x), SPACE_KEYS) for x in tt[::441]])
    s_env = np.interp(tt, tt[::441], s_env)
    swell = 0.72 + 0.28 * np.sin(2 * np.pi * tt / 6.3) ** 2
    hum = (np.sin(2 * np.pi * 55 * tt) * 0.030
           + np.sin(2 * np.pi * 82.4 * tt) * 0.018) * s_env * swell
    mix[:, 0] += hum
    mix[:, 1] += hum * 0.92
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(48) / 48, mode="same") * math.sqrt(48)
        mix[:, ch] += lp * 0.030 * s_env * swell
    for bt in range(3, 168, 9):
        ting(bt + (bt % 3) * 0.8, gain=0.045, freq=1760 + (bt % 4) * 330,
             pan=-0.5 + (bt % 4) * 0.33)

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-129*.wav", 0.3, 0.9)      # mo man bat pho vong hanh
    asset_at("assets/sfx/SFX-130*.wav", 13.4, 0.85)    # luat kich hoat
    asset_at("assets/sfx/SFX-131*.wav", 43.4, 0.85)    # rac roi chua hanh
    asset_at("assets/sfx/SFX-132*.wav", 162.4, 0.9)    # chot cao toc xoan

    # ---------- SFX synth theo canh
    engine(0.4, 2.4, 0.12, pan=0.2)                    # 1 chay vong thu chin
    bell(1.2, 3, 0.10, pan=0.4)
    pop(2.2, 0.18, pan=-0.3)
    bell(3.5, 5, 0.11, pan=-0.3)                       # 2 chuong quan
    steam_hiss(5.4, 2.2, 0.07)
    arp(8.4, [659, 784, 988], 0.14, 0.09)
    portal_chime(13.5, 0.12, up=False)                 # 3 doc luat, cong dong
    ting(16.4, 0.11, 1319)
    steam_hiss(18.4, 2.0, 0.06)
    slurp(23.5, 5, 0.16, pan=0.25)                     # 4 Tu an pho chua hanh
    bell(27.4, 3, 0.09, pan=-0.4)
    slurp(33.5, 7, 0.18, pan=-0.2)                     # 5 Bap hai bat
    crunch(37.4, 3, 0.11, pan=-0.2)
    pop(40.4, 0.16, pan=0.3)
    ting(43.6, 0.13, 1047, pan=0.3)                    # 6 ba chi hanh
    portal_chime(45.4, 0.10, up=False)
    steam_hiss(48.4, 2.0, 0.06)
    engine(53.5, 3.4, 0.13, pan=0.15)                  # 7 dinh chay them vong
    pop(57.4, 0.20, pan=-0.3)                          # Na giu tay lai
    slurp(59.4, 2, 0.13, pan=0.3)
    arp(63.5, [784, 988, 1319], 0.14, 0.11)            # 8 lat hanh chìa khoa
    ting(66.4, 0.12, 1568)
    ting(69.4, 0.10, 1319)
    for i in range(8):                                 # 9 dem lat hanh
        ting(73.6 + i * 0.85, 0.10, 880 + i * 110, pan=-0.3 + i * 0.08)
    arp(81.4, [659, 784, 988], 0.13, 0.09)
    for i in range(8):                                 # 10 an tung lat hanh
        pop(83.6 + i * 1.08, 0.19, pan=0.1)
        slurp(83.9 + i * 1.08, 1, 0.11, pan=0.1)
    cheer(91.4, 6, 0.11)
    portal_chime(93.5, 0.15, up=True)                  # 11 cong mo
    whoosh(94.2, 2.2, 0.15)
    cheer(97.4, 7, 0.12)
    bell(100.4, 4, 0.10, pan=-0.3)
    engine(103.5, 3.2, 0.11, pan=0.2)                  # 12 dat xe ve cong
    bell(107.4, 4, 0.09, pan=-0.4)
    arp(110.4, [659, 784, 988, 1319], 0.13, 0.10)
    engine(113.5, 4.2, 0.14, pan=0.1)                  # 13 chay qua cong
    whoosh(115.4, 2.6, 0.17)
    portal_chime(118.4, 0.12, up=True)
    cheer(120.4, 5, 0.10)
    bell(123.5, 5, 0.11, pan=-0.2)                     # 14 xin them quay
    crunch(126.4, 4, 0.13, pan=-0.2)
    pop(130.4, 0.18, pan=0.2)
    crunch(133.5, 5, 0.13, pan=0.1)                    # 15 goi quay
    bell(137.4, 3, 0.09, pan=-0.3)
    arp(139.4, [659, 784, 988], 0.14, 0.10)
    engine(143.5, 3.6, 0.13, pan=0.1)                  # 16 co quay, ve thoi
    crunch(147.4, 3, 0.11, pan=-0.2)
    whoosh(150.4, 1.8, 0.13)
    rumble(153.5, 3.4, 0.20)                           # 17 vanh dai phan ung
    portal_chime(156.4, 0.11, up=True)
    ting(159.4, 0.11, 1760)
    rumble(162.5, 3.0, 0.22)                           # 18 cao toc xoan
    whoosh(163.4, 3.2, 0.18)
    portal_chime(165.4, 0.14, up=True)
    cheer(167.4, 7, 0.12)
    arp(168.6, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    twinkles(st, 1.6, n=11, seed=33)
    portal(st, 540, 852, rx=118, ry=168, t=1.6, open_k=1.0)
    pho_bowl(st, 372, 978, w=400, t=1.6, onion=10, eaten=0, glow=True,
             noodles_up=0.85)
    st.tu(172, 1106, 492, expr="ngac", pose="point_up", blink=0, look=0.8)
    st.sparkles(172, 536, 1.6, n=8, rad=96)
    ba_chu(st, 606, 1096, 330, expr="tit", pose="wave_a", blink=0, look=-0.8)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ĐƯỜNG VÀNH ĐAI", (255, 214, 64)),
                                    ("SAO THỔ", (255, 255, 255)),
                                    ("ĂN HẾT VÒNG HÀNH!", (140, 255, 180)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE33", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "QUÁN PHỞ LẦN THỨ CHÍN!"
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
    src = os.path.join(ROOT, "seo", "XE33.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE33"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE33.mp4", "srt": "XE33.srt",
                    "thumbnail": "XE33.jpg", "seo_json": "XE33-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE33.json",
                    "engine": "engine/render_xe33.py"}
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
             118, 128, 138, 148, 157.5, 166.5]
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
