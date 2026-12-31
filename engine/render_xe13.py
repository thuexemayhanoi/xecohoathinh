"""Render tron tap XE13 "Doc troi ve san nha" (157s, 18 canh, kich-ban/XE13.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE10).
Gag: chan chong neo mat duong vao xe -> ca con doc cuon nhu tham keo theo xe,
quan nuoc + ruong bac thang xep hang troi theo -> Na ke tam van rieng duoi
chan chong, doc neo vao van roi duoi ra tro ve cho cu, quan/ngo nguyen ven.
Camera zoom/pan that, phu de dot + SRT.
Am thanh: NHAC-013 loop + SFX synth (chan chong tach, dat cuon ri rao, suoi xa,
may xe rev, noi ngo, tam van thoc, tham duoi) + SFX ke thua xe13
(SFX-049..052) + NCH-017 sting.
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

# Ba chu quan: toc bac bui, kinh lao, ao do cam + tap de (ve overlay)
chars.DESIGNS["bachu"] = dict(top=(214, 96, 58, 255), top_sh=(178, 72, 42, 255),
                              pants=(84, 62, 52, 255), shoe=(90, 60, 40, 255),
                              hair="grey", chubby=1.08,
                              skin=(250, 205, 175, 255))
chars.DESIGNS["danban"] = dict(top=(64, 160, 150, 255), top_sh=(46, 128, 120, 255),
                               pants=(70, 66, 78, 255), shoe=(240, 240, 240, 255),
                               hair="tuft_big", chubby=0.98,
                               skin=(255, 201, 163, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE13.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bà chủ quán": (255, 140, 190)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
EARTH = (146, 104, 66, 255)
EARTH_D = (112, 78, 48, 255)
GRASS = (96, 196, 96, 255)
GRASS_D = (62, 158, 76, 255)
ASPH = (96, 102, 116, 255)
WOOD = (186, 138, 88, 255)
WOOD_D = (140, 98, 60, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="ban"):
    key = ("bg13", kind)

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
            top, bot = (92, 178, 244), (214, 244, 252)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 58), W, X((i + 1) * 58)], fill=col)
            el(578, 34, 682, 138, (255, 224, 92, 255), OUTLINE, 4)
            el(598, 54, 662, 118, (255, 242, 166, 255))

        def mountains():
            poly([(-40, 560), (150, 300), (330, 560)], (104, 168, 140, 255))
            poly([(210, 580), (430, 250), (650, 580)], (82, 150, 124, 255))
            poly([(470, 560), (640, 330), (790, 560)], (116, 178, 148, 255))
            poly([(392, 312), (430, 250), (470, 312), (446, 292), (430, 316),
                  (414, 292)], (255, 255, 255, 255), outline=None)
            for (tx, ty, ts_) in [(110, 470, 44), (250, 500, 36),
                                  (560, 480, 42), (650, 520, 34),
                                  (60, 540, 34)]:
                poly([(tx - ts_ * 0.5, ty), (tx, ty - ts_ * 1.5),
                      (tx + ts_ * 0.5, ty)], (44, 128, 84, 255))
                rr(tx - 5, ty - 4, tx + 5, ty + 20, 3, WOOD_D)

        def terraces_bg(y0=560, rows=4):
            cols = [(140, 220, 120, 255), (250, 214, 110, 255),
                    (110, 205, 150, 255), (170, 230, 130, 255)]
            for i in range(rows):
                y = y0 + i * 62
                inset = i * 26
                poly([(inset - 30, y), (750 - inset, y),
                      (720 - inset, y + 58), (inset, y + 58)], cols[i % 4])
                line([(inset - 20, y + 8), (740 - inset, y + 8)],
                     (190, 235, 245, 190), 5)
                for j in range(9):
                    gx = 40 + j * 80 + (i % 2) * 34
                    line([(gx, y + 44), (gx - 6, y + 26)], GRASS_D, 4)
                    line([(gx + 10, y + 44), (gx + 16, y + 28)], GRASS_D, 4)

        def house(cx, cy, s=1.0, roof=(176, 84, 62, 255)):
            wdt, hgt = 150 * s, 96 * s
            for px in (-wdt * 0.36, wdt * 0.36):
                rr(cx + px - 6 * s, cy, cx + px + 6 * s, cy + 52 * s, 3, WOOD_D)
            rr(cx - wdt / 2, cy - hgt, cx + wdt / 2, cy, 8,
               (255, 240, 205, 255), OUTLINE, 3)
            poly([(cx - wdt * 0.62, cy - hgt), (cx, cy - hgt - 58 * s),
                  (cx + wdt * 0.62, cy - hgt)], roof)
            rr(cx - 22 * s, cy - 62 * s, cx + 22 * s, cy, 5,
               (120, 78, 52, 255), OUTLINE, 3)
            rr(cx - wdt * 0.42, cy - 74 * s, cx - wdt * 0.42 + 34 * s,
               cy - 40 * s, 5, (190, 235, 245, 255), OUTLINE, 3)
            rr(cx + wdt * 0.42 - 34 * s, cy - 74 * s, cx + wdt * 0.42,
               cy - 40 * s, 5, (190, 235, 245, 255), OUTLINE, 3)

        def ground_slope():
            # mat doc dat + duong nhua cheo xuong san phang noi dung
            poly([(-20, 880), (740, 760), (740, 1300), (-20, 1300)],
                 (172, 146, 104, 255), outline=None)
            poly([(-20, 950), (740, 845), (740, 1040), (-20, 1130)],
                 ASPH, outline=None)
            for i in range(6):
                x = i * 140 - 40
                line([(x, 1018 - i * 17), (x + 70, 1008 - i * 17)],
                     (255, 240, 180, 230), 7)
            d.rectangle([0, X(1130), W, H], fill=(150, 205, 120))
            for j in range(12):
                gx = 24 + j * 62
                line([(gx, 1226), (gx - 7, 1198)], GRASS_D, 5)
                line([(gx + 14, 1226), (gx + 21, 1202)], GRASS_D, 5)

        if kind == "ban":
            sky(); mountains(); terraces_bg(545, 4)
            house(128, 585, 0.92)
            house(596, 560, 0.80, roof=TEAL)
            rr(268, 468, 452, 528, 16, TEAL, (255, 255, 255, 255), 4)
            txt(360, 498, "BẢN TRÊN NÚI", 34)
            ground_slope()
            return img.convert("RGBA")

        if kind == "doc":
            sky(); mountains(); terraces_bg(520, 5)
            house(104, 560, 0.78)
            rr(486, 452, 686, 512, 16, (214, 96, 58, 255),
               (255, 255, 255, 255), 4)
            txt(586, 482, "DỐC VỀ BẢN", 32)
            ground_slope()
            # cot moc duong
            rr(636, 872, 664, 1010, 6, (255, 252, 244, 255), OUTLINE, 3)
            rr(636, 872, 664, 922, 6, RED, outline=None)
            txt(650, 962, "13", 26, INK)
            return img.convert("RGBA")

        # san: san quan nuoc, doc nam yen phia sau
        sky(); mountains(); terraces_bg(540, 3)
        house(108, 578, 0.82)
        house(622, 556, 0.72, roof=TEAL)
        poly([(-20, 860), (740, 790), (740, 1300), (-20, 1300)],
             (196, 168, 120, 255), outline=None)
        d.rectangle([0, X(1010), W, H], fill=(168, 150, 112))
        for i in range(5):   # vien gach san
            line([(0, 1060 + i * 52), (720, 1060 + i * 52)],
                 (140, 122, 88, 200), 4)
        for i in range(7):
            line([(i * 120, 1010), (i * 120 - 60, 1280)],
                 (140, 122, 88, 160), 4)
        # chau hoa + den long san quan
        for fx in (66, 654):
            poly([(fx - 34, 1052), (fx + 34, 1052), (fx + 24, 1112),
                  (fx - 24, 1112)], (196, 84, 62, 255))
            for k in range(5):
                a = k / 4 * math.pi
                el(fx + math.cos(a) * 34 - 13, 1018 - math.sin(a) * 26,
                   fx + math.cos(a) * 34 + 13, 1044 - math.sin(a) * 26,
                   [(255, 110, 160, 255), GOLD, (255, 150, 90, 255)][k % 3],
                   OUTLINE, 2)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def ba_chu(st, gx, gy, h=410, expr="cuoi", pose="hold", blink=0, look=0.0,
           leg=0.0):
    """Ba chu quan: bui toc bac, kinh lao, tap de hoa."""
    st.el(gx + h * 0.10, gy - h - 32, gx + h * 0.10 + 56, gy - h + 24,
          (208, 210, 220, 255), OUTLINE, 3)
    st.person("bachu", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    # tap de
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


def road_carpet(st, x0, y0, x1, y1, t, amp=26, thick=54, roll_r=0):
    """Tham mat duong cuon song tu (x0,y0) den (x1,y1); roll_r>0 them cuon tron."""
    pts_top, pts_bot = [], []
    n = 26
    for i in range(n + 1):
        k = i / n
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) + math.sin(k * 9 - t * 7) * amp * math.sin(k * math.pi)
        pts_top.append((x, y))
        pts_bot.append((x, y + thick))
    st.poly(pts_top + pts_bot[::-1], EARTH)
    st.line(pts_top, GRASS, 16)
    st.line([(x, y + 9) for x, y in pts_top], ASPH, 20)
    for i in range(2, n - 1, 3):   # vach ke duong chay theo tham
        x, y = pts_top[i]
        st.line([(x - 16, y + 12), (x + 16, y + 12)], (255, 240, 180, 255), 6)
    for i in range(1, n, 4):       # co tren mep tham
        x, y = pts_top[i]
        st.line([(x, y - 4), (x - 7, y - 24)], GRASS_D, 5)
        st.line([(x + 9, y - 4), (x + 16, y - 22)], GRASS_D, 5)
    if roll_r > 8:
        cx, cy = x1, y1 + thick * 0.4
        for r, col in [(roll_r, EARTH_D), (roll_r * 0.80, ASPH),
                       (roll_r * 0.60, EARTH), (roll_r * 0.42, GRASS),
                       (roll_r * 0.24, (255, 240, 205, 255))]:
            st.el(cx - r, cy - r, cx + r, cy + r, col, OUTLINE, 3)
        a0 = t * 5.5
        for i in range(3):
            a = a0 + i * 2.1
            st.line([(cx, cy), (cx + math.cos(a) * roll_r * 0.92,
                                 cy + math.sin(a) * roll_r * 0.92)],
                    EARTH_D, 7)
        st.el(cx - 13, cy - 13, cx + 13, cy + 13, GOLD, OUTLINE, 3)
    return pts_top


def anchor_glow(st, x, y, targets, t, col=(255, 214, 64)):
    """Vet sang neo duong: tia dut net rung nhu day thun tu chan chong ra doc."""
    for (tx, ty) in targets:
        pts = []
        for i in range(17):
            k = i / 16
            wob = math.sin(k * 12 - t * 11) * 13 * math.sin(k * math.pi)
            pts.append((lerp(x, tx, k), lerp(y, ty, k) + wob))
        for i in range(0, 16, 2):
            st.line([pts[i], pts[i + 1]], col + (235,), 8)
            st.line([pts[i], pts[i + 1]], (255, 250, 220, 255), 3)
        st.sparkles(tx, ty, t, n=5, rad=42, col=col + (255,))
    st.rings(x, y, t, col=col + (255,), r0=20)
    st.el(x - 15, y - 15, x + 15, y + 15, col + (255,), OUTLINE, 3)


def kickstand(st, gx, gy, length=340, wheel=0.6, stand_down=True,
              plank=False, tilt=0.0, shake=0.0):
    """Xe vang + chan chong noi bat; tra ve diem cham chan chong (x,y)."""
    jx = math.sin(shake * 40) * shake * 8
    st.scooter(gx + jx, gy, length=length, wheel=wheel, tilt=tilt)
    sx = gx + jx - length * 0.10
    if plank:
        plank_prop(st, sx, gy + 8, w=length * 0.52)
    if stand_down:
        foot = (sx - 26, gy - (16 if plank else 2))
        st.line([(sx + 18, gy - length * 0.20), foot], (52, 56, 68, 255), 15)
        st.line([(sx + 18, gy - length * 0.20), foot], GOLD, 7)
        st.el(foot[0] - 20, foot[1] - 9, foot[0] + 20, foot[1] + 9,
              (52, 56, 68, 255), OUTLINE, 3)
        return foot
    foot = (sx - 6, gy - length * 0.22)
    st.line([(sx + 18, gy - length * 0.20), foot], (52, 56, 68, 255), 13)
    st.line([(sx + 18, gy - length * 0.20), foot], GOLD, 6)
    return foot


def plank_prop(st, cx, cy, w=190, ang=0.0, label=False):
    """Tam van go ke chan chong."""
    hgt = w * 0.16
    ca, sa = math.cos(ang), math.sin(ang)
    corners = []
    for (dx, dy) in [(-w / 2, -hgt / 2), (w / 2, -hgt / 2),
                     (w / 2, hgt / 2), (-w / 2, hgt / 2)]:
        corners.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    st.poly(corners, WOOD)
    for k in (-0.28, 0.0, 0.28):
        p0 = (cx + (-w / 2 + 12) * ca - k * hgt * sa,
              cy + (-w / 2 + 12) * sa + k * hgt * ca)
        p1 = (cx + (w / 2 - 12) * ca - k * hgt * sa,
              cy + (w / 2 - 12) * sa + k * hgt * ca)
        st.line([p0, p1], WOOD_D, 4)
    for sgn in (-1, 1):
        nx = cx + sgn * w * 0.42 * ca
        ny = cy + sgn * w * 0.42 * sa
        st.el(nx - 6, ny - 6, nx + 6, ny + 6, (90, 96, 110, 255), OUTLINE, 2)
    if label:
        st.badge(cx, cy - hgt - 34, "VÁN KÊ CHÂN CHỐNG", 27, TEAL, pop=0.4)


def corn_pot(st, cx, cy, s=120, tilt=0.0, t=0.0, full=True, steam=True):
    """Noi ngo luoc: noi den, ngo vang nhoi len, hoi bay."""
    ca, sa = math.cos(tilt), math.sin(tilt)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    if steam and full:
        for i in range(3):
            pts = []
            for j in range(9):
                k = j / 8
                pts.append((cx + (i - 1) * s * 0.26
                            + math.sin(k * 7 - t * 5 + i * 2) * 12,
                            cy - s * 0.52 - k * s * 0.55))
            st.line(pts, (255, 255, 255, 190), 7)
    body = [P(-s * 0.52, -s * 0.34), P(s * 0.52, -s * 0.34),
            P(s * 0.42, s * 0.38), P(-s * 0.42, s * 0.38)]
    st.poly(body, (74, 80, 94, 255))
    st.line([P(-s * 0.52, -s * 0.34), P(s * 0.52, -s * 0.34)],
            (150, 160, 175, 255), 10)
    for sgn in (-1, 1):
        hx, hy = P(sgn * s * 0.56, -s * 0.18)
        st.arc(hx - 20, hy - 20, hx + 20, hy + 20, 0, 360, OUTLINE, 6)
    if full:
        for i, dx in enumerate((-0.30, -0.10, 0.12, 0.32)):
            corn_cob(st, *P(dx * s, -s * (0.46 + (i % 2) * 0.10)),
                     s * 0.42, ang=tilt + (i - 1.5) * 0.22)
    else:
        st.text(cx, cy - s * 0.12, "HẾT", int(s * 0.30), (255, 240, 205, 255),
                stroke=2)


def corn_cob(st, cx, cy, s=64, ang=0.4):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    st.poly([P(-s * 0.20, s * 0.34), P(0, s * 0.62), P(s * 0.20, s * 0.34),
             P(0, s * 0.10)], GRASS_D)
    body = [P(-s * 0.24, -s * 0.42), P(s * 0.24, -s * 0.42),
            P(s * 0.20, s * 0.36), P(-s * 0.20, s * 0.36)]
    st.poly(body, (255, 205, 66, 255))
    for r in range(4):
        for c_ in range(3):
            kx, ky = P((c_ - 1) * s * 0.14, -s * 0.30 + r * s * 0.17)
            st.el(kx - s * 0.055, ky - s * 0.055, kx + s * 0.055,
                  ky + s * 0.055, (255, 226, 120, 255), outline=None)
    st.poly([P(-s * 0.24, s * 0.10), P(-s * 0.46, s * 0.52),
             P(-s * 0.08, s * 0.40)], GRASS)
    st.poly([P(s * 0.24, s * 0.10), P(s * 0.46, s * 0.52),
             P(s * 0.08, s * 0.40)], GRASS)


def stall(st, cx, gy, s=1.0, t=0.0, pot_tilt=0.0, full=True, sign=True):
    """Quan nuoc ven doc: cot, mai la, quay, noi ngo, ghe. gy = chan quay."""
    wdt, hgt = 330 * s, 300 * s
    for px in (-wdt * 0.44, wdt * 0.44):
        st.rr(cx + px - 9 * s, gy - hgt, cx + px + 9 * s, gy, 5, WOOD_D,
              OUTLINE, 3)
    # mai la xoe
    roof = [(cx - wdt * 0.62, gy - hgt + 26 * s), (cx, gy - hgt - 78 * s),
            (cx + wdt * 0.62, gy - hgt + 26 * s)]
    st.poly(roof, (214, 96, 58, 255))
    for i in range(7):
        k = i / 6
        x = lerp(cx - wdt * 0.56, cx + wdt * 0.56, k)
        st.line([(cx, gy - hgt - 70 * s), (x, gy - hgt + 22 * s)],
                (178, 72, 42, 255), 5)
    if sign:
        st.rr(cx - 118 * s, gy - hgt + 34 * s, cx + 118 * s,
              gy - hgt + 92 * s, 14, TEAL, (255, 255, 255, 255), 4)
        st.text(cx, gy - hgt + 63 * s, "QUÁN NƯỚC • NGÔ LUỘC", int(27 * s))
    # quay + mat quay
    st.rr(cx - wdt / 2, gy - 118 * s, cx + wdt / 2, gy, 10, WOOD,
          OUTLINE, 4)
    st.rr(cx - wdt / 2 - 14 * s, gy - 140 * s, cx + wdt / 2 + 14 * s,
          gy - 112 * s, 10, WOOD_D, OUTLINE, 3)
    for i in range(4):
        x = cx - wdt * 0.36 + i * wdt * 0.24
        st.line([(x, gy - 104 * s), (x, gy - 14 * s)], WOOD_D, 5)
    corn_pot(st, cx - wdt * 0.24, gy - 168 * s, 118 * s, tilt=pot_tilt,
             t=t, full=full)
    # am tra + coc
    st.el(cx + wdt * 0.16, gy - 178 * s, cx + wdt * 0.16 + 62 * s,
          gy - 122 * s, (120, 190, 220, 255), OUTLINE, 3)
    st.line([(cx + wdt * 0.16 + 56 * s, gy - 162 * s),
             (cx + wdt * 0.16 + 88 * s, gy - 176 * s)], OUTLINE, 7)
    for i in range(3):
        x = cx + wdt * 0.34 + i * 30 * s
        st.rr(x, gy - 152 * s, x + 22 * s, gy - 126 * s, 5,
              (255, 240, 205, 255), OUTLINE, 2)
    # ghe nhua truoc quay
    for gx in (cx - wdt * 0.30, cx + wdt * 0.28):
        st.rr(gx - 34 * s, gy - 44 * s, gx + 34 * s, gy - 22 * s, 8,
              (64, 170, 220, 255), OUTLINE, 3)
        st.line([(gx - 24 * s, gy - 22 * s), (gx - 28 * s, gy)],
                (40, 130, 190, 255), 8)
        st.line([(gx + 24 * s, gy - 22 * s), (gx + 28 * s, gy)],
                (40, 130, 190, 255), 8)
    return (cx - wdt * 0.24, gy - 168 * s)


def terraces(st, x, y, w=430, rows=4, shift=0.0, t=0.0):
    """Ruong bac thang xep bac, dich theo shift (tung bac nhich theo xe)."""
    cols = [(140, 220, 120, 255), (250, 214, 110, 255),
            (110, 205, 150, 255), (170, 230, 130, 255)]
    for i in range(rows):
        yy = y + i * 54
        off = shift * (1 - i * 0.16) + math.sin(t * 3 + i) * 2
        inset = i * 30
        st.poly([(x + inset + off, yy), (x + w - inset + off, yy),
                 (x + w - inset - 24 + off, yy + 50),
                 (x + inset + 24 + off, yy + 50)], cols[i % 4])
        st.line([(x + inset + 8 + off, yy + 9), (x + w - inset - 8 + off,
                 yy + 9)], (190, 235, 245, 210), 5)
        for j in range(6):
            gx = x + inset + 44 + j * (w - 2 * inset - 70) / 5 + off
            st.line([(gx, yy + 40), (gx - 6, yy + 22)], GRASS_D, 4)
            st.line([(gx + 10, yy + 40), (gx + 16, yy + 24)], GRASS_D, 4)


def dust(st, cx, cy, t, n=6, spread=120):
    for i in range(n):
        k = ((t * 0.9 + i / n) % 1.0)
        x = cx + (i - n / 2) * spread / n + math.sin(t * 4 + i * 2) * 10
        y = cy - k * 56
        r = 12 + k * 22
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              (206, 182, 140, int(150 * (1 - k))))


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


def scent(st, x0, y0, x1, y1, t):
    for i in range(3):
        pts = []
        for j in range(13):
            k = j / 12
            pts.append((lerp(x0, x1, k),
                        lerp(y0, y1, k) + math.sin(k * 9 - t * 6 + i * 2) * 15
                        + (i - 1) * 22))
        st.line(pts, (255, 170, 90, 190), 5)


def exhaust(st, x, y, t, n=6, power=1.0):
    for i in range(n):
        k = ((t * 2.2 * power + i / n) % 1.0)
        px = x - k * 150 * power
        py = y - k * 46 + math.sin(t * 9 + i * 2) * 8
        r = 10 + k * 30
        st.el(px - r, py - r * 0.75, px + r, py + r * 0.75,
              (210, 218, 228, int(185 * (1 - k))), OUTLINE, 2)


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


CAM = {i: ((360, 690, 1.00), (360, 684, 1.05)) for i in range(1, 19)}
CAM[1] = ((360, 660, 1.04), (385, 650, 1.10))
CAM[9] = ((360, 715, 1.03), (360, 725, 1.09))
CAM[12] = ((360, 680, 1.04), (360, 665, 1.10))
CAM[18] = ((360, 690, 1.05), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("ban"))
    elif sn <= 12:
        st = Stage(_bg("doc"))
    else:
        st = Stage(_bg("san"))
    st.clouds(t)

    if sn == 1:
        # Dung xe -> ca con doc cuon nhu tham keo ve chan chong
        k = seg(lt, 0.25, 2.6)
        foot = kickstand(st, 380, gy + 44, length=340)
        road_carpet(st, 730, 832, lerp(706, 578, ease(k, "out")), 978, t,
                    amp=30, thick=60, roll_r=lerp(16, 104, ease(k, "out")))
        anchor_glow(st, foot[0], foot[1], [(560, 930), (676, 866)], t)
        dust(st, 540, gy + 40, t, n=5)
        st.tu(172, gy, 425, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9)
        st.badge(360, 500, "CẢ CON DỐC CUỘN VỀ BÁNH XE?!", 34, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na giai thich luat: vet sang neo tu chan chong ra khap doc
        foot = kickstand(st, 408, gy + 44, length=335)
        road_carpet(st, 730, 840, 578, 980, t, amp=20, thick=56, roll_r=96)
        anchor_glow(st, foot[0], foot[1],
                    [(600, 920), (690, 852), (520, 800), (636, 724)], t)
        st.person("na", 178, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(600, gy - 86, 315, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 500, "CHÂN CHỐNG NEO CẢ CON DỐC!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Nhac chan chong len, doc van dinh theo banh cuon them vong
        push = math.sin(clamp(lt / 9.0) * math.pi)
        sx = 400 + push * 56
        foot = kickstand(st, sx, gy + 44, length=350, stand_down=False,
                         wheel=t * 1.4)
        road_carpet(st, 736, 826, sx + 196, 976, t, amp=34, thick=60,
                    roll_r=100 + push * 24)
        anchor_glow(st, sx - 40, gy + 30, [(sx + 140, 940), (690, 850)], t)
        dust(st, sx + 150, gy + 46, t, n=7, spread=170)
        st.tu(178 + push * 40, gy, 425, expr="lo",
              pose=talk(t, "push", "wide"), blink=blink_at(t), look=0.9,
              leg=leg)
        sweat(st, 178 + push * 40, gy - 420, t)
        st.badge(360, 500, "NHẤC CHỐNG RỒI... DỐC VẪN DÍNH!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Quan nuoc tren doc truot dan ve phia Tu, ba bam cot quan
        k = seg(lt, 0.3, 8.2)
        qx = lerp(748, 548, ease(k, "io"))
        qy = lerp(896, 1002, ease(k, "io"))
        road_carpet(st, 730, 848, 486, 990, t, amp=26, thick=54, roll_r=78)
        stall(st, qx, qy, s=0.88, t=t, pot_tilt=math.sin(t * 6) * 0.10)
        ba_chu(st, qx - 212, qy + 8, 355, expr="ngac",
               pose=talk(t, "wide", "point"), blink=blink_at(t, 0.5),
               look=-0.9)
        foot = kickstand(st, 288, gy + 50, length=295)
        anchor_glow(st, foot[0], foot[1], [(qx - 120, qy - 60)], t)
        st.tu(142, gy, 385, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9)
        st.badge(360, 492, "QUÁN CỦA BÀ TRƯỢT XUỐNG DỐC!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Dat xe ve ban keo theo ca ruong bac thang nhich tung bac
        walk = (lt % 4.5) / 4.5
        wx = lerp(520, 300, walk)
        terraces(st, 300, 612, w=420, rows=4, shift=-walk * 130, t=t)
        road_carpet(st, 716, 856, wx + 150, 986, t, amp=22, thick=52,
                    roll_r=66)
        foot = kickstand(st, wx + 66, gy + 44, length=320, wheel=t * 2.0)
        anchor_glow(st, foot[0], foot[1], [(560, 760), (650, 880)], t)
        st.tu(wx - 96, gy - abs(math.sin(t * 8)) * 10, 415, expr="lo",
              pose="push", blink=blink_at(t), look=0.8, leg=leg)
        st.person("na", 168, gy, 415, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.badge(360, 500, "KÉO THEO CẢ RUỘNG BẬC THANG!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Ruong + quan + doc xep hang sau xe nhu doan tau
        terraces(st, 392, 596, w=330, rows=3, shift=math.sin(t * 2.4) * 8,
                 t=t)
        stall(st, 592, 936, s=0.64, t=t, pot_tilt=math.sin(t * 5) * 0.08)
        foot = kickstand(st, 348, gy + 46, length=325)
        road_carpet(st, 730, 880, 540, 988, t, amp=28, thick=56, roll_r=92)
        anchor_glow(st, foot[0], foot[1], [(520, 930), (610, 820)], t)
        for i, (ax, ay) in enumerate([(486, 872), (548, 812), (606, 756)]):
            st.line([(ax - 26, ay + 18), (ax + 8, ay - 8)], RED, 10)
            st.line([(ax + 8, ay - 8), (ax - 4, ay + 22)], RED, 10)
        st.tu(166, gy + bob * 0.4, 420, expr="lo",
              pose=talk(t, "wide", "plead"), blink=blink_at(t), look=0.9)
        sweat(st, 166, gy - 415, t, n=6)
        st.badge(360, 492, "MÌNH KHÔNG MANG NỔI CẢ BẢN ĐÂU!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Bap me ngo: noi ngo trong quan truot toi gan, mat sang len
        k = seg(lt, 0.3, 7.5)
        qx = lerp(700, 520, ease(k, "io"))
        pot = stall(st, qx, 1002, s=0.92, t=t,
                    pot_tilt=math.sin(t * 5) * 0.07)
        road_carpet(st, 716, 886, 430, 1000, t, amp=20, thick=50, roll_r=60)
        kickstand(st, 318, gy + 52, length=290)
        st.person("bap", 232, gy, 425, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9)
        scent(st, pot[0] - 40, pot[1] - 40, 300, gy - 360, t)
        hearts(st, 250, gy - 470, t, n=4, rad=64)
        st.tu(112, gy, 305, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9)
        st.badge(360, 492, "KÉO QUÁN VỀ GẦN MUA NGÔ!", 34,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Ngo sap do: Bap do noi, Tu giu xe, Na giu cot quan, ba keu
        pot = stall(st, 528, 1004, s=0.90, t=t,
                    pot_tilt=0.34 * math.sin(clamp(lt / 9.0) * math.pi))
        for i in range(3):   # ngo sap roi khoi noi
            kx = pot[0] - 56 - i * 32
            ky = pot[1] - 26 + abs(math.sin(t * 4 + i * 1.7)) * 42 + i * 24
            corn_cob(st, kx, ky, 54, ang=-0.9 + i * 0.4)
        road_carpet(st, 730, 892, 392, 1002, t, amp=22, thick=48, roll_r=56)
        kickstand(st, 224, gy + 56, length=255)
        st.tu(122, gy, 360, expr="lo", pose="push",
              blink=blink_at(t), look=0.9, leg=leg * 0.5)
        st.person("na", 300, gy, 380, expr="lo", pose="push",
                  blink=blink_at(t, 0.3), look=0.8)
        st.person("bap", 452, gy, 405, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=0.6)
        ba_chu(st, 622, gy, 370, expr="ngac",
               pose=talk(t, "wide", "point"), blink=blink_at(t, 0.5),
               look=-0.8)
        sweat(st, 452, gy - 412, t, n=4)
        st.badge(360, 478, "NGÔ SẮP ĐỔ, GIỮ QUÁN LẠI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Na soi chan chong: vet sang rung nhu day thun (can dao cu)
        road_carpet(st, 716, 872, 560, 1006, t, amp=18, thick=54, roll_r=70)
        foot = kickstand(st, 430, gy + 58, length=420)
        anchor_glow(st, foot[0], foot[1],
                    [(600, 940), (676, 856), (540, 820)], t)
        # kinh lup soi chan chong
        mx, my = foot[0] - 118, foot[1] - 96 + math.sin(t * 3) * 8
        st.line([(mx + 40, my + 40), (mx + 92, my + 104)],
                (120, 78, 52, 255), 20)
        st.el(mx - 62, my - 62, mx + 62, my + 62, None,
              OUTLINE, 9)
        st.arc(mx - 42, my - 42, mx + 22, my + 22, 120, 240,
               (255, 255, 255, 220), 9)
        st.person("na", 168, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(606, gy, 350, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 500, "TÁCH ĐƯỜNG KHỎI CHÂN CHỐNG!", 34,
                 TEAL, pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # No may chay nhanh? Doc cuon nhanh hon, ca ban rung, Na lac dau
        shake = seg(lt, 0.6, 2.2) * (1 - seg(lt, 7.6, 8.8))
        jx = math.sin(t * 34) * 7 * shake
        terraces(st, 330 + jx, 606, w=390, rows=3, shift=jx * 2, t=t)
        stall(st, 600 + jx, 950, s=0.62, t=t,
              pot_tilt=math.sin(t * 14) * 0.16 * shake)
        road_carpet(st, 716, 866, 500, 992, t * 2.2, amp=40, thick=58,
                    roll_r=88)
        kickstand(st, 368 + jx, gy + 46, length=345, stand_down=False,
                   wheel=t * 9, shake=shake)
        exhaust(st, 222 + jx, gy - 8, t, n=7, power=0.4 + shake)
        for i in range(5):   # duong toc do
            sy = 760 + i * 62
            sx0 = ((i * 190 + t * 620) % 820) - 60
            st.line([(sx0, sy), (sx0 + 96, sy)], (255, 255, 255, 200), 7)
        st.tu(176 + jx, gy, 410, expr="ngac",
              pose=talk(t, "grip", "point"), blink=blink_at(t), look=0.9)
        na_x = 592 + math.sin(t * 7) * 12   # Na lac dau
        st.person("na", na_x, gy - 40, 360, expr="lo", pose="wide",
                  blink=blink_at(t, 0.3), look=-0.9)
        st.badge(360, 492, "CHẠY NHANH... DỐC CUỘN NHANH HƠN!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na mang tam van ke duoi chan chong, vet sang chuyen sang van
        k = seg(lt, 0.4, 4.2)
        road_carpet(st, 716, 858, 548, 990, t, amp=16, thick=54, roll_r=72)
        foot = kickstand(st, 428, gy + 46, length=350, plank=(lt > 4.0))
        if lt <= 4.0:
            px = lerp(150, foot[0] + 26, ease(k, "io"))
            py = lerp(gy - 210, gy + 54, ease(k, "io")) \
                - math.sin(k * math.pi) * 60
            plank_prop(st, px, py, w=210, ang=lerp(-0.5, 0.0, ease(k, "io")),
                       label=(lt > 1.2))
            anchor_glow(st, foot[0], foot[1], [(620, 920), (690, 850)], t)
        else:
            anchor_glow(st, foot[0] + 26, gy + 40,
                        [(foot[0] + 26, gy - 30)], t, col=(110, 230, 160))
            st.sparkles(foot[0] + 26, gy + 26, t, n=8, rad=96,
                        col=(110, 230, 160, 255))
            check_mark(st, foot[0] + 128, gy - 96, 36)
        st.person("na", 172, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(600, gy - 44, 350, expr="ngac", pose="hold",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 500, "KÊ VÁN RIÊNG: DỐC NEO VÀO VÁN!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Nhac chan chong: doc duoi ra truot ve cho cu nhu tham trai lai
        k = seg(lt, 0.8, 7.8)
        roll = lerp(84, 10, ease(k, "io"))
        x1 = lerp(520, 700, ease(k, "io"))
        road_carpet(st, 716, 852, x1, lerp(986, 906, ease(k, "io")), t,
                    amp=lerp(30, 4, ease(k, "io")), thick=54, roll_r=roll)
        foot = kickstand(st, 392, gy + 46, length=350, plank=True,
                         stand_down=(lt < 1.2))
        if lt < 2.4:
            anchor_glow(st, foot[0] + 26, gy + 40,
                        [(foot[0] + 26, gy - 30)], t, col=(110, 230, 160))
        dust(st, 600, 940, t, n=5, spread=180)
        st.sparkles(560, 880, t, n=7, rad=110)
        st.tu(164, gy, 425, expr="ngac" if lt < 4 else "tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.9)
        st.badge(360, 500, "DỐC DUỖI RA, TRƯỢT VỀ CHỖ CŨ!", 34,
                 (62, 170, 96, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Quan ve dung cho, ngo nguyen, ruong xep lai tung bac ngay ngan
        k = seg(lt, 0.3, 5.5)
        terraces(st, 356, 600, w=364, rows=4,
                 shift=lerp(-64, 0, ease(k, "io")), t=t)
        stall(st, 478, 936, s=0.72, t=t)
        check_mark(st, 648, 716, 38)
        hearts(st, 548, 682, t, n=4, rad=84)
        ba_chu(st, 252, gy, 405, expr="tit",
               pose=talk(t, "cheer", "point"), blink=blink_at(t, 0.5),
               look=0.8)
        kickstand(st, 116, gy + 56, length=225, plank=True)
        st.tu(618, gy, 325, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 492, "QUÁN VỀ ĐÚNG CHỖ, NGÔ CÒN NGUYÊN!", 33,
                 (62, 170, 96, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Doc ve cho cu, xe tu do: Tu dat xe vai buoc, duong nam yen
        walk = (lt % 4.5) / 4.5
        wx = lerp(340, 492, walk)
        st.line([(40, 1006), (700, 986)], ASPH, 34)
        for i in range(6):
            st.line([(70 + i * 118, 1000 - i * 3), (128 + i * 118,
                     998 - i * 3)], (255, 240, 180, 255), 7)
        kickstand(st, wx + 92, gy + 44, length=325, stand_down=False,
                   wheel=t * 2.0)
        check_mark(st, wx + 92, gy - 330, 34)
        st.person("na", 160, gy, 410, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(wx - 92, gy - abs(math.sin(t * 8)) * 10, 420, expr="tit",
              pose="push", blink=blink_at(t), look=0.8, leg=leg)
        st.sparkles(600, 860, t, n=6, rad=80)
        st.badge(360, 500, "DỐC VỀ CHỖ CŨ, XE TỰ DO RỒI!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Bai hoc: ke van truoc moi chong chan; cat van len xe, xe mu bip
        k = seg(lt, 2.2, 6.0)
        foot = kickstand(st, 430, gy + 46, length=350, plank=True)
        if lt > 2.2:
            px = lerp(foot[0] + 26, 352, ease(k, "io"))
            py = lerp(gy + 54, gy - 168, ease(k, "io")) \
                - math.sin(k * math.pi) * 70
            plank_prop(st, px, py, w=200, ang=lerp(0, -0.16, ease(k, "io")))
        st.tu(176, gy, 430, expr="cuoi",
              pose=talk(t, "point_up", "point"), blink=blink_at(t), look=0.9)
        if lt > 5.6:
            st.rings(176, gy - 520, t, col=TEAL, r0=22)
            st.bubble(300, gy - 566, "BÍP ♪", 32, tail=(205, gy - 512))
            check_mark(st, 596, 760, 40)
        st.badge(360, 492, "KÊ VÁN TRƯỚC, RỒI MỚI CHỐNG CHÂN!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Bap an ngo, ba cuoi, dan ban quay quan truoc quan
        stall(st, 566, 952, s=0.72, t=t)
        st.person("danban", 648, gy - 96, 300, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.2), look=-0.6)
        st.person("tho", 84, gy - 70, 315, expr="tit", pose="hold",
                  blink=blink_at(t, 0.4), look=0.7)
        ba_chu(st, 430, gy, 395, expr="tit", pose="hold",
               blink=blink_at(t, 0.5), look=-0.7)
        munch = abs(math.sin(t * 6)) * 9
        st.person("bap", 238, gy + munch * 0.4, 425, expr="tit",
                  pose=talk(t, "eat", "cheer"), blink=blink_at(t, 0.6),
                  look=0.6)
        corn_cob(st, 318, gy - 318 + munch, 78, ang=0.55)
        hearts(st, 280, gy - 470, t, n=4, rad=66)
        st.tu(618, gy, 335, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.6)
        st.badge(360, 484, "NGÔ NGON, QUÁN GẦN THẬT TIỆN!", 33,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Ba nhin noi het ngo, mat lap lanh y tuong: keo them lan nua?
        stall(st, 580, 958, s=0.78, t=t, full=False)
        st.rr(498, 592, 706, 650, 16, RED, (255, 255, 255, 255), 4)
        st.text(602, 621, "ĐÃ BÁN HẾT NGÔ!", 31)
        ba_chu(st, 318, gy, 420, expr="cuoi",
               pose=talk(t, "point_up", "plead"), blink=blink_at(t, 0.5),
               look=0.8)
        # bong den y tuong tren dau ba
        bx, by = 318, gy - 535 + math.sin(t * 4) * 8
        st.el(bx - 34, by - 42, bx + 34, by + 30, (255, 236, 150, 255),
              GOLD, 5)
        st.rr(bx - 13, by + 28, bx + 13, by + 48, 5, (120, 128, 140, 255),
              OUTLINE, 3)
        st.sparkles(bx, by, t, n=7, rad=66)
        st.tu(136, gy, 370, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9)
        st.text(136, gy - 492 + math.sin(t * 4) * 8, "?", 58, RED, stroke=3)
        st.badge(360, 492, "CHÁU KÉO THÊM LẦN NỮA ĐƯỢC KHÔNG?", 33,
                 (214, 96, 58, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        # Chot hai: Tu om van lac dau cuoi, ca ban cuoi, doc nam yen duoi nang
        stall(st, 604, 994, s=0.68, t=t)
        st.line([(30, 1014), (710, 996)], ASPH, 30)
        for i in range(6):
            st.line([(60 + i * 118, 1008 - i * 3), (118 + i * 118,
                     1006 - i * 3)], (255, 240, 180, 255), 7)
        kickstand(st, 482, gy + 54, length=265, plank=True)
        tu_x = 292 + math.sin(t * 6) * 9   # lac dau cuoi
        st.tu(tu_x, gy - abs(math.sin(t * 5)) * 8, 425, expr="tit",
              pose="hug", blink=blink_at(t), look=0.5)
        plank_prop(st, tu_x + 6, gy - 238, w=196, ang=-0.22)
        st.person("na", 124, gy, 375, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.8)
        st.person("bap", 644, gy, 330, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=-0.6)
        ba_chu(st, 576, gy - 138, 292, expr="tit", pose="cheer",
               blink=blink_at(t, 0.5), look=-0.6)
        hearts(st, 360, 660, t, n=5, rad=130)
        st.sparkles(120, 700, t, n=6, rad=70)
        st.badge(360, 492, "BÀ XIN KÉO NỮA VÌ BÁN HẾT NGÔ RỒI!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.4:
            st.badge(360, 574, "XE CỘ HOẠT HÌNH • XE13", 34, RED,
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
    txt = "XE13 • DỐC TRÔI VỀ SÂN NHÀ"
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
    rng = np.random.default_rng(13)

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

    def clack(t0, gain=0.30, pan=0.0):
        """Chan chong keu tach: kim loai + thoc dat."""
        add(tone(2400, 1800, 0.10, gain * 0.7, "sine", decay=0.045), t0, pan=pan)
        add(noise(0.07, gain * 0.8, lp=10, decay=0.035), t0, pan=pan)
        add(tone(320, 140, 0.13, gain, "sine", decay=0.06), t0 + 0.02, pan=pan)

    def rumble(t0, dur=3.2, gain=0.16):
        """Dat cuon ri rao: tram rung + soi lan."""
        add(noise(dur, gain, lp=90), t0)
        add(tone(58, 44, dur, gain * 0.9, "sine"), t0)
        for i in range(int(dur * 5)):
            add(noise(0.10, gain * 0.55, lp=26, decay=0.06),
                t0 + i / 5 + rng.random() * 0.10,
                pan=float(rng.uniform(-0.7, 0.7)))

    def stream(t0, dur=4.0, gain=0.055):
        """Tieng suoi xa tren nui."""
        add(noise(dur, gain, lp=7), t0)
        for i in range(int(dur * 3)):
            add(tone(1500 + rng.random() * 900, 2100, 0.16, gain * 0.5,
                     "sine", decay=0.09), t0 + i / 3 + rng.random() * 0.2,
                pan=float(rng.uniform(-0.6, 0.6)))

    def birds(t0, count=4, gain=0.07):
        for i in range(count):
            f = 2600 + (i % 3) * 420
            add(tone(f, f * 1.35, 0.14, gain, "sine", decay=0.09),
                t0 + i * 0.34, pan=-0.4 + (i % 3) * 0.4)
            add(tone(f * 1.2, f * 0.95, 0.12, gain * 0.8, "sine",
                     decay=0.08), t0 + i * 0.34 + 0.16,
                pan=-0.4 + (i % 3) * 0.4)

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

    def whoosh(t0, dur=0.7, gain=0.20):
        add(noise(dur, gain, sweep=(18, 3), decay=dur * 0.75), t0)

    def unroll(t0, dur=3.6, gain=0.15):
        """Tham doc duoi ra: whoosh dai + dat mem lai dan."""
        add(noise(dur, gain, sweep=(6, 34)), t0)
        add(tone(90, 52, dur, gain * 0.7, "sine"), t0)
        for i in range(6):
            add(noise(0.16, gain * 0.5, lp=30, decay=0.09),
                t0 + i * dur / 6, pan=-0.4 + (i % 3) * 0.4)

    def engine(t0, dur=3.4, gain=0.20):
        """No may rev: tram square len xuong + khoi."""
        for i, (f0, f1) in enumerate([(85, 165), (120, 210), (150, 240),
                                      (170, 120)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.35, lp=22), t0 + i * dur / 4)

    def thock(t0, gain=0.32, pan=0.0):
        """Tam van go cham dat."""
        add(tone(210, 95, 0.18, gain, "sine", decay=0.09), t0, pan=pan)
        add(noise(0.10, gain * 0.6, lp=16, decay=0.05), t0, pan=pan)

    def corn_pop(t0, count=5, gain=0.13):
        for i in range(count):
            add(tone(900 + (i % 3) * 260, 500, 0.09, gain, "sine",
                     decay=0.05), t0 + i * 0.17,
                pan=-0.3 + (i % 3) * 0.3)

    def munch(t0, count=4):
        for i in range(count):
            add(noise(0.10, 0.16, lp=10, decay=0.06), t0 + i * 0.36, pan=-0.3)
            add(tone(260, 140, 0.12, 0.11, "sine", decay=0.06),
                t0 + i * 0.36, pan=-0.3)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    # ---------- nhac nen ke thua NHAC-013 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-013*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (22, 0.92), (40, 0.98), (58, 1.0),
                     (76, 0.98), (94, 1.0), (112, 0.95), (130, 1.0),
                     (148, 1.05), (157, 0.9)]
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

    asset_at("assets/sfx/SFX-049*.wav", 0.3, 0.9)      # mo man tam van/chan chong
    asset_at("assets/sfx/SFX-050*.wav", 3.4, 0.85)     # luat neo mat duong
    asset_at("assets/sfx/SFX-051*.wav", 58.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-052*.wav", 148.4, 0.9)    # chot hai ban het ngo
    asset_at("assets/nhac-chuyen/NCH-017*.wav", 103.2, 0.6)  # sting doc ve cho

    # ---------- SFX synth theo canh
    birds(0.2, 3, 0.05)
    clack(0.45, 0.34, pan=0.2)                         # 1 dung xe tach
    rumble(0.7, 2.2, 0.17)                             # doc cuon ve banh
    whoosh(0.8, 1.0, 0.13)
    pop(2.5, 0.20)
    ting(3.6, 0.14, 1568, pan=0.3)                     # 2 vet sang neo
    arp(6.4, [523, 659, 784], 0.14, 0.10)
    rumble(8.4, 2.6, 0.11)
    ting(11.4, 0.13, 2093)
    stream(13.4, 5.0, 0.05)                            # 3 suoi xa
    clack(14.0, 0.30, pan=0.3)                         # nhac chan chong
    rumble(15.0, 3.6, 0.16)                            # doc cuon them vong
    sad(19.4)
    clack(22.5, 0.28, pan=0.4)                         # 4 quan truot xuong
    rumble(23.2, 4.2, 0.15)
    corn_pop(27.4, 5)
    pop(30.2, 0.20)
    rumble(31.5, 4.6, 0.14)                            # 5 ruong nhich tung bac
    for i in range(6):
        thock(32.0 + i * 1.05, 0.16, pan=-0.3 + (i % 3) * 0.3)
    arp(38.2, [392, 523, 659], 0.15, 0.10)
    stream(40.4, 4.6, 0.05)                            # 6 xep hang sau xe
    rumble(42.2, 3.4, 0.13)
    sad(46.4)
    clack(49.4, 0.26, pan=0.4)                         # 7 Bap thay noi ngo
    corn_pop(51.4, 6)
    arp(54.2, [659, 784, 988, 1175], 0.13, 0.11)
    rumble(58.6, 3.8, 0.15)                            # 8 ngo sap do
    corn_pop(61.4, 7)
    pop(64.6, 0.24)
    cheer(66.2, 4, 0.09)
    stream(67.4, 4.8, 0.05)                            # 9 soi chan chong
    ting(69.4, 0.15, 2637, pan=0.2)
    for i in range(4):                                 # vet sang rung day thun
        add(tone(1180 + i * 140, 1560 + i * 140, 0.24, 0.07, "sine",
                 decay=0.15), 71.4 + i * 0.8, pan=0.3)
    arp(74.6, [523, 659, 784], 0.14, 0.10)
    clack(76.5, 0.30)                                  # 10 no may
    engine(77.2, 4.6, 0.20)
    rumble(78.2, 4.4, 0.18)                            # ca ban rung
    whoosh(82.6, 1.2, 0.15)
    sad(84.0)
    thock(85.6, 0.30, pan=-0.3)                        # 11 Na mang van toi
    whoosh(86.4, 1.0, 0.12)
    thock(89.2, 0.36)                                  # ke van duoi chan chong
    ting(90.2, 0.17, 2093)
    arp(91.4, [659, 784, 988, 1175], 0.13, 0.12)
    stream(94.4, 4.6, 0.05)                            # 12 nhac chong, doc duoi
    clack(95.2, 0.30, pan=0.2)
    unroll(96.0, 5.2, 0.16)
    arp(100.6, [784, 988, 1175, 1319], 0.13, 0.12)
    clack(103.5, 0.26, pan=0.4)                        # 13 quan ve dung cho
    thock(105.4, 0.20, pan=0.4)
    cheer(107.4, 6, 0.11)
    corn_pop(110.2, 4)
    rumble(112.5, 2.2, 0.08)                           # 14 dat xe, duong yen
    birds(115.4, 4, 0.07)
    arp(118.2, [523, 659, 784, 1046], 0.13, 0.11)
    stream(121.4, 4.6, 0.05)                           # 15 bai hoc ke van
    thock(123.4, 0.28)
    bip(126.8, 2, pan=-0.2)                            # xe tren mu bip dong y
    arp(128.4, [659, 784, 988, 1175], 0.13, 0.12)
    clack(130.5, 0.24, pan=0.4)                        # 16 Bap an ngo
    munch(132.2, 5)
    corn_pop(135.2, 4)
    cheer(137.2, 5, 0.10)
    rumble(139.5, 2.4, 0.09)                           # 17 ba xin keo them
    ting(142.4, 0.16, 2637, pan=-0.2)                  # bong den y tuong
    arp(144.4, [784, 988, 1175], 0.14, 0.11)
    pop(147.0, 0.20)
    stream(148.4, 5.0, 0.055)                          # 18 chot hai, doc nam yen
    birds(150.4, 5, 0.08)
    cheer(152.2, 7, 0.12)
    bip(154.6, 2, pan=0.2)
    arp(155.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    st = Stage(_bg("doc"))
    stall(st, 572, 966, s=0.72, t=1.6, pot_tilt=0.10)
    foot = kickstand(st, 452, 1106, length=345, plank=True)
    ba_chu(st, 632, 1106, 330, expr="ngac", pose="wide", blink=0, look=-0.8)
    st.tu(208, 1106, 490, expr="ngac", pose="point", blink=0, look=0.9)
    road_carpet(st, 736, 856, 596, 1002, 1.6, amp=28, thick=58, roll_r=90)
    anchor_glow(st, foot[0], foot[1], [(560, 956), (664, 870)], 1.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("DỐC TRÔI", (255, 214, 64)),
                                    ("VỀ SÂN NHÀ?!", (255, 255, 255)),
                                    ("KÉO CẢ QUÁN NGÔ", (140, 230, 170)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE13", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "CHÂN CHỐNG NEO CẢ CON DỐC!"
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
    src = os.path.join(ROOT, "seo", "XE13.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE13"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE13.mp4", "srt": "XE13.srt",
                    "thumbnail": "XE13.jpg", "seo_json": "XE13-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE13.json",
                    "engine": "engine/render_xe13.py"}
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
            [1.6, 8, 17.5, 26.5, 35.5, 44.5, 53.5, 62.5, 71.5, 80.5, 89.5,
             98.5, 107.5, 116.5, 125.5, 134.5, 143.5, 152.5]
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
