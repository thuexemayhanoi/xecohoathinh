"""Render tron tap XE17 "Mua rieng cho tung xe" (167s, 18 canh, kich-ban/XE17.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE13).
Gag: ao mua co ma xe nao thi mua theo xe do -> o mua vuong tren yen xe Tu,
gom het ao mua vao mot cop thanh bao rieng, chia lai thanh nhieu o mua nho,
mang chong ao mua toi vuon rau kho tuoi song rau, ong chu xin thue xe theo vu.
Camera zoom/pan that, phu de dot + SRT.
Am thanh: NHAC-017 loop + SFX synth (mua rao theo cuong do tung canh, sam nho,
nuoc chay, bip xe tren mu, may xe, chim, cau vong arp) + SFX ke thua xe17
(SFX-065..068).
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

# Bac truong doan + dan phuot + ong chu vuon (tho = ria mep bac + tap de)
chars.DESIGNS["truong"] = dict(top=(214, 64, 64, 255), top_sh=(172, 44, 44, 255),
                               pants=(52, 64, 96, 255), shoe=(240, 240, 240, 255),
                               hair="tuft_small", chubby=1.02,
                               skin=(255, 201, 163, 255))
chars.DESIGNS["dan1"] = dict(top=(64, 160, 150, 255), top_sh=(46, 128, 120, 255),
                             pants=(70, 66, 78, 255), shoe=(240, 240, 240, 255),
                             hair="tuft_big", chubby=0.95,
                             skin=(255, 206, 170, 255))
chars.DESIGNS["dan2"] = dict(top=(240, 190, 60, 255), top_sh=(210, 158, 36, 255),
                             pants=(84, 110, 70, 255), shoe=(255, 255, 255, 255),
                             hair="ponytail", chubby=0.94,
                             skin=(255, 214, 182, 255))
chars.DESIGNS["tho"] = dict(top=(96, 150, 74, 255), top_sh=(72, 120, 54, 255),
                            pants=(96, 78, 58, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.06,
                            skin=(248, 196, 156, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE17.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (255, 120, 120),
                 "Ông chủ vườn": (140, 230, 170)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
RAIN = (90, 170, 245)
CLOUD_D = (92, 104, 128, 255)
GRASS = (96, 196, 96, 255)
GRASS_D = (62, 158, 76, 255)
ASPH = (96, 102, 116, 255)
WOOD = (186, 138, 88, 255)
WOOD_D = (140, 98, 60, 255)
COAT_COLS = [(66, 150, 235, 255), (240, 110, 150, 255), (70, 200, 170, 255),
             (255, 170, 60, 255), (160, 120, 240, 255), (240, 90, 80, 255)]


def D(v):
    return v * S


def mixc(a, b, k):
    return tuple(int(lerp(a[i], b[i], k)) for i in range(3)) + (255,)


# ---------------------------------------------------------------- boi canh
def _bg(kind="tram"):
    key = ("bg17", kind)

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

        def sky(sun=True):
            top, bot = (92, 178, 244), (214, 244, 252)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 58), W, X((i + 1) * 58)], fill=col)
            if sun:
                for i in range(8):
                    a = i * math.pi / 4
                    line([(632 + math.cos(a) * 62, 86 + math.sin(a) * 62),
                          (632 + math.cos(a) * 84, 86 + math.sin(a) * 84)],
                         (255, 214, 64, 255), 7)
                el(580, 34, 684, 138, (255, 224, 92, 255), OUTLINE, 4)
                el(600, 54, 664, 118, (255, 242, 166, 255))

        def mountains():
            poly([(-40, 560), (150, 310), (330, 560)], (104, 168, 140, 255))
            poly([(210, 580), (430, 265), (650, 580)], (82, 150, 124, 255))
            poly([(470, 560), (640, 340), (790, 560)], (116, 178, 148, 255))
            for (tx, ty, ts_) in [(110, 480, 44), (560, 490, 42),
                                  (650, 525, 34), (60, 545, 34)]:
                poly([(tx - ts_ * 0.5, ty), (tx, ty - ts_ * 1.5),
                      (tx + ts_ * 0.5, ty)], (44, 128, 84, 255))
                rr(tx - 5, ty - 4, tx + 5, ty + 20, 3, WOOD_D)

        def road(y0=1006):
            d.rectangle([0, X(y0 - 90), W, H], fill=(150, 205, 120))
            poly([(-20, y0), (740, y0 - 26), (740, 1160), (-20, 1186)],
                 ASPH, outline=None)
            for i in range(6):
                x = i * 140 - 30
                line([(x, y0 + 72 - i * 5), (x + 72, y0 + 70 - i * 5)],
                     (255, 240, 180, 230), 7)
            for j in range(12):
                gx = 24 + j * 62
                line([(gx, 1252), (gx - 7, 1224)], GRASS_D, 5)
                line([(gx + 14, 1252), (gx + 21, 1228)], GRASS_D, 5)

        def awning(cx, cy, wdt=330, s=1.0):
            for px in (-wdt * 0.44, wdt * 0.44):
                rr(cx + px - 8 * s, cy, cx + px + 8 * s, cy + 250 * s, 5,
                   WOOD_D, OUTLINE, 3)
            for i in range(6):
                x0 = cx - wdt * 0.56 + i * wdt * 1.12 / 6
                x1 = cx - wdt * 0.56 + (i + 1) * wdt * 1.12 / 6
                poly([(x0, cy + 18 * s), (x0 + wdt * 0.06, cy - 44 * s),
                      (x1 + wdt * 0.06, cy - 44 * s), (x1, cy + 18 * s)],
                     RED if i % 2 == 0 else (255, 246, 226, 255))

        if kind == "tram":
            sky(); mountains()
            awning(150, 640, 300, 0.95)
            rr(56, 838, 244, 876, 8, WOOD, OUTLINE, 3)          # ghe dai
            rr(70, 876, 88, 918, 4, WOOD_D)
            rr(212, 876, 230, 918, 4, WOOD_D)
            rr(430, 452, 692, 518, 16, TEAL, (255, 255, 255, 255), 4)
            txt(561, 485, "TRẠM NGHỈ ĐÈO", 36)
            rr(552, 518, 570, 660, 5, WOOD_D, OUTLINE, 3)
            # voi tuoi + chau cay
            rr(648, 900, 672, 1010, 6, (90, 160, 200, 255), OUTLINE, 3)
            line([(660, 910), (618, 884)], (90, 160, 200, 255), 12)
            el(606, 868, 632, 894, GOLD, OUTLINE, 3)
            road()
            return img.convert("RGBA")

        if kind == "duong":
            sky(); mountains()
            # hang rao + vuon kho ben phai (nen sau)
            for i in range(7):
                fx = 420 + i * 48
                rr(fx, 700, fx + 14, 830, 4, WOOD, OUTLINE, 2)
            line([(414, 736), (730, 736)], WOOD_D, 8)
            line([(414, 790), (730, 790)], WOOD_D, 8)
            poly([(400, 830), (740, 830), (740, 1010), (400, 1010)],
                 (205, 170, 118, 255), outline=None)
            rr(44, 452, 316, 518, 16, (62, 150, 84, 255),
               (255, 255, 255, 255), 4)
            txt(180, 485, "ĐƯỜNG QUA VƯỜN RAU", 31)
            rr(172, 518, 190, 660, 5, WOOD_D, OUTLINE, 3)
            road()
            return img.convert("RGBA")

        # vuon: nha nho + mai hien + dat vuon (luong rau ve dong theo wet)
        sky(); mountains()
        awning(132, 612, 280, 0.9)
        rr(30, 700, 234, 900, 10, (255, 240, 205, 255), OUTLINE, 3)
        poly([(14, 700), (132, 622), (250, 700)], (176, 84, 62, 255))
        rr(102, 786, 162, 900, 6, (120, 78, 52, 255), OUTLINE, 3)
        rr(48, 726, 92, 770, 5, (190, 235, 245, 255), OUTLINE, 3)
        rr(172, 726, 216, 770, 5, (190, 235, 245, 255), OUTLINE, 3)
        rr(452, 452, 694, 518, 16, (62, 150, 84, 255),
           (255, 255, 255, 255), 4)
        txt(573, 485, "VƯỜN RAU", 38)
        rr(565, 518, 583, 650, 5, WOOD_D, OUTLINE, 3)
        d.rectangle([0, X(916), W, H], fill=(150, 205, 120))
        poly([(-20, 1010), (740, 986), (740, 1180), (-20, 1204)],
             (196, 168, 120, 255), outline=None)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- gag mua
def rain_square(st, cx, top, wdt, bottom, t, k=1.0, cloud=True, dark=0.0):
    """O mua vuong: cot mua trong suot vien dut net + may vuong + hat roi + tia nuoc."""
    if k <= 0.02:
        return
    x0, x1 = cx - wdt / 2, cx + wdt / 2
    ov = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([D(x0), D(top), D(x1), D(bottom)], radius=D(10),
                         fill=RAIN + (int(64 * k),))
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")
    # vien dut net doc 2 ben (chung minh mua chi trong o)
    dash = 26
    y = top
    while y < bottom - 6:
        for xx in (x0, x1):
            st.line([(xx, y), (xx, min(y + dash * 0.55, bottom))],
                    (70, 150, 235, int(220 * k)), 5)
        y += dash
    # hat mua roi trong o (chuyen dong that theo t)
    n = int(16 + 30 * k)
    span = max(40.0, bottom - top)
    for i in range(n):
        fx = x0 + 8 + ((i * 67) % max(10, int(wdt - 16)))
        fy = top + ((i * 113 + t * (520 + (i % 5) * 90)) % span)
        st.line([(fx, fy), (fx - 5, fy + 30)],
                (120, 195, 250, int(235 * k)), 5)
    # tia nuoc + vung nuoc o day
    st.el(x0 + 6, bottom - 13, x1 - 6, bottom + 13,
          (120, 195, 250, int(150 * k)))
    for i in range(int(5 + 7 * k)):
        fx = x0 + 14 + ((i * 53) % max(10, int(wdt - 28)))
        ph = (t * 3.2 + i * 0.37) % 1.0
        st.el(fx - 4, bottom - ph * 26 - 6, fx + 4, bottom - ph * 26 + 4,
              (150, 215, 255, int(230 * k * (1 - ph))))
    if cloud:
        cy = top - 34
        col = mixc((245, 250, 255), (88, 100, 124), dark)
        cw = wdt * (0.62 + 0.25 * dark)
        st.rr(cx - cw / 2, cy - 30, cx + cw / 2, cy + 26, 26, col, OUTLINE, 3)
        for (dx, dy, r) in [(-0.30, -18, 34), (0.0, -34, 44), (0.30, -18, 34)]:
            st.el(cx + dx * cw - r, cy + dy - r * 0.7,
                  cx + dx * cw + r, cy + dy + r * 0.7, col)
        st.line([(cx - cw / 2 + 8, cy + 24), (cx + cw / 2 - 8, cy + 24)],
                 col, 10)


def lightning(st, cx, cy, s=1.0, t=0.0):
    if (t * 1.7) % 1.0 > 0.55:
        return
    pts = [(cx + 16 * s, cy - 58 * s), (cx - 22 * s, cy + 6 * s),
           (cx + 2 * s, cy + 6 * s), (cx - 18 * s, cy + 62 * s),
           (cx + 30 * s, cy - 12 * s), (cx + 4 * s, cy - 12 * s)]
    st.poly(pts, (255, 232, 90, 255))


def rainbow(st, cx, cy, r=150, k=1.0):
    if k <= 0.05:
        return
    cols = [(240, 90, 80), (255, 170, 60), (255, 230, 90),
            (110, 210, 120), (90, 170, 245)]
    for i, col in enumerate(cols):
        rr_ = r - i * 15
        st.arc(cx - rr_, cy - rr_, cx + rr_, cy + rr_, 180, 360,
               col + (int(215 * k),), 14)


def coat(st, cx, cy, s=110, col=None, code="XE17", ang=0.0):
    """Ao mua gap gon co nhan ma xe."""
    col = col or COAT_COLS[0]
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    body = [P(-s * 0.5, -s * 0.30), P(s * 0.5, -s * 0.30),
            P(s * 0.44, s * 0.34), P(-s * 0.44, s * 0.34)]
    st.poly(body, col)
    hood = [P(-s * 0.26, -s * 0.30), P(0, -s * 0.58), P(s * 0.26, -s * 0.30)]
    st.poly(hood, mixc(col[:3], (255, 255, 255), 0.25))
    st.line([P(-s * 0.5, -s * 0.02), P(s * 0.5, -s * 0.02)],
            (255, 255, 255, 220), 6)
    lx, ly = P(0, s * 0.16)
    st.rr(lx - s * 0.34, ly - s * 0.15, lx + s * 0.34, ly + s * 0.15, 8,
          (255, 255, 255, 255), OUTLINE, 3)
    st.text(lx, ly, code, int(s * 0.24), INK)


def coat_stack(st, cx, cy, n=4, s=120, t=0.0):
    for i in range(n):
        coat(st, cx + math.sin(t * 3 + i * 1.7) * 3, cy - i * s * 0.42,
             s=s, col=COAT_COLS[i % len(COAT_COLS)],
             code=f"XE{17 + i}", ang=(i % 2 - 0.5) * 0.10)


def trunk_open(st, gx, gy, length=340, coats=1, t=0.0):
    """Cop xe mo: yen bat len, ao mua ben trong. gx,gy = tam xe/mat dat."""
    sx = gx - length * 0.20
    sy = gy - length * 0.60
    st.rr(sx - length * 0.20, sy - 6, sx + length * 0.20, sy + 44, 12,
          (52, 56, 68, 255), OUTLINE, 3)
    for i in range(coats):
        coat(st, sx + (i - (coats - 1) / 2) * 34, sy - 16 - i * 8, s=92,
             col=COAT_COLS[i % len(COAT_COLS)], code=f"XE{17 + i}",
             ang=(i % 2 - 0.5) * 0.16)
    # yen mo bat nguoc
    st.line([(sx - length * 0.20, sy), (sx - length * 0.34, sy - 92)],
            (34, 36, 44, 255), 30)
    st.line([(sx - length * 0.20, sy), (sx - length * 0.34, sy - 92)],
            (74, 78, 92, 255), 12)


def plate(st, gx, gy, length=340, code="XE17"):
    px, py = gx - length * 0.44, gy - length * 0.34
    st.rr(px - 52, py - 26, px + 52, py + 26, 8, (255, 255, 255, 255),
          OUTLINE, 3)
    st.text(px, py, code, 34, INK)


def seat_rain(st, gx, gy, length, t, k=1.0, wmul=1.0, dark=0.0, top=None):
    """O mua dung tren yen xe (yen o gx-0.20L, cao 0.665L)."""
    cx = gx - length * 0.20
    seat_y = gy - length * 0.665
    rain_square(st, cx, top if top is not None else seat_y - 252,
                length * 0.46 * wmul, seat_y + 8, t, k=k, dark=dark) 
    return cx, seat_y


def garden(st, x, y, wdt=430, rows=3, wet=0.0, t=0.0):
    """Luong rau: kho nut ne heo -> am xanh ngẩng la theo wet 0..1."""
    soil = mixc((208, 172, 120), (118, 84, 54), wet)
    for i in range(rows):
        yy = y + i * 62
        inset = i * 22
        st.poly([(x + inset, yy), (x + wdt - inset, yy),
                 (x + wdt - inset - 20, yy + 56), (x + inset + 20, yy + 56)],
                soil)
        if wet < 0.55:   # vet nut chan chim
            for j in range(5):
                cx = x + inset + 50 + j * (wdt - 2 * inset - 90) / 4
                st.line([(cx, yy + 14), (cx + 22, yy + 30), (cx + 8, yy + 46)],
                        (150, 116, 76, int(230 * (1 - wet * 1.6))), 4)
        if wet > 0.25:   # mat nuoc am
            st.line([(x + inset + 12, yy + 12), (x + wdt - inset - 12, yy + 12)],
                    (140, 205, 250, int(190 * wet)), 6)
        for j in range(6):
            gx = x + inset + 44 + j * (wdt - 2 * inset - 80) / 5
            droop = (1 - wet) * 26
            hgt = 26 + wet * 34 + math.sin(t * 3 + j + i) * 3 * wet
            leaf = mixc((168, 176, 96), (62, 190, 84), wet)
            st.line([(gx, yy + 44), (gx, yy + 44 - hgt)], GRASS_D, 5)
            for sgn in (-1, 1):
                lx = gx + sgn * (16 + wet * 12)
                ly = yy + 44 - hgt + droop
                st.el(min(gx, lx) - 8, ly - 12, max(gx, lx) + 8, ly + 10,
                      leaf, OUTLINE, 2)
            st.el(gx - 13, yy + 32 - hgt, gx + 13, yy + 52 - hgt, leaf,
                  OUTLINE, 2)


def ong_chu(st, gx, gy, h=410, expr="cuoi", pose="hold", blink=0, look=0.0,
            leg=0.0):
    """Ong chu vuon: non la, ria bac, ao xanh la + tap de."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    hy = gy - h * 1.005
    st.poly([(gx - h * 0.34, hy + 6), (gx, hy - h * 0.17),
             (gx + h * 0.34, hy + 6)], (238, 204, 130, 255))
    st.line([(gx - h * 0.30, hy + 2), (gx + h * 0.30, hy + 2)],
            (206, 168, 96, 255), 5)
    st.line([(gx, hy - h * 0.16), (gx - h * 0.20, hy + 4)],
            (206, 168, 96, 255), 4)
    st.line([(gx, hy - h * 0.16), (gx + h * 0.20, hy + 4)],
            (206, 168, 96, 255), 4)


def truong_doan(st, gx, gy, h=420, expr="cuoi", pose="point", blink=0,
                look=0.0):
    st.person("truong", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look)
    hy = gy - h * 0.985
    dome = [(gx + math.cos(a) * h * 0.27, hy + 4 - math.sin(a) * h * 0.20)
            for a in [math.pi * i / 12 for i in range(13)]]
    st.poly(dome, (255, 198, 26, 255))
    st.line([(gx - h * 0.29, hy + 6), (gx + h * 0.29, hy + 6)], GOLD, 13)
    st.line([(gx, hy - h * 0.20), (gx, hy + 2)], (238, 166, 10, 255), 9)


def basket(st, cx, cy, s=150, t=0.0):
    """Gio rau tuoi."""
    for i, dx in enumerate((-0.30, -0.10, 0.12, 0.32)):
        lx, ly = cx + dx * s, cy - s * (0.34 + (i % 2) * 0.10)
        st.el(lx - s * 0.17, ly - s * 0.16, lx + s * 0.17, ly + s * 0.16,
              GRASS if i % 2 == 0 else (62, 190, 84, 255), OUTLINE, 3)
        st.line([(lx, ly + s * 0.12), (lx, ly - s * 0.12)], GRASS_D, 4)
    st.el(cx - s * 0.16, cy - s * 0.52, cx + s * 0.16, cy - s * 0.24,
          (240, 90, 70, 255), OUTLINE, 3)   # ca chua
    st.poly([(cx - s * 0.52, cy - s * 0.10), (cx + s * 0.52, cy - s * 0.10),
             (cx + s * 0.40, cy + s * 0.44), (cx - s * 0.40, cy + s * 0.44)],
            (196, 148, 92, 255))
    for k in (-0.24, 0.0, 0.24):
        st.line([(cx - s * 0.48, cy + k * s + s * 0.14),
                 (cx + s * 0.48, cy + k * s + s * 0.14)], WOOD_D, 5)
    st.arc(cx - s * 0.44, cy - s * 0.62, cx + s * 0.44, cy + s * 0.10,
           180, 360, WOOD_D, 10)


def calendar_prop(st, cx, cy, w=210, prog=1.0, t=0.0):
    hgt = w * 1.12
    st.rr(cx - w / 2, cy - hgt / 2, cx + w / 2, cy + hgt / 2, 16,
          (255, 252, 244, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - hgt / 2, cx + w / 2, cy - hgt / 2 + 52, 16,
          RED, OUTLINE, 3)
    st.text(cx, cy - hgt / 2 + 27, "LỊCH THUÊ XE", 30)
    for r in range(3):
        for c_ in range(5):
            x = cx - w / 2 + 26 + c_ * (w - 40) / 5
            y = cy - hgt / 2 + 74 + r * 52
            done = (r * 5 + c_) < prog * 15
            st.rr(x, y, x + 30, y + 38, 6,
                  (255, 240, 205, 255) if done else (238, 242, 248, 255),
                  OUTLINE, 2)
            if done:
                st.line([(x + 6, y + 20), (x + 13, y + 29), (x + 25, y + 9)],
                        TEAL, 6)
    st.text(cx, cy + hgt / 2 - 26, "MÙA KHÔ • MANG MƯA", 25, TEAL)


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


def wet_drips(st, cx, cy, t, n=6, spread=90):
    for i in range(n):
        k = ((t * 1.4 + i / n) % 1.0)
        x = cx + (i - n / 2) * spread / n
        y = cy + k * 90
        st.poly([(x, y - 13), (x - 8, y + 6), (x + 8, y + 6)],
                (120, 200, 250, int(235 * (1 - k))))
        st.el(x - 8, y - 2, x + 8, y + 12, (120, 200, 250, int(235 * (1 - k))))


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.02), (372, 662, 1.05))
CAM[9] = ((360, 705, 1.01), (360, 712, 1.04))
CAM[13] = ((360, 690, 1.02), (360, 682, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("tram"))
    elif sn <= 12:
        st = Stage(_bg("duong"))
    else:
        st = Stage(_bg("vuon"))
    st.clouds(t)

    if sn == 1:
        # Mua roi dung mot o bang yen xe, xung quanh nang chang chang
        st.scooter(430, gy + 44, length=360)
        plate(st, 430, gy + 44, 360)
        seat_rain(st, 430, gy + 44, 360, t, k=seg(lt, 0.1, 0.8))
        st.sparkles(150, 700, t, n=6, rad=70)
        st.tu(168, gy, 430, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9)
        st.badge(360, 500, "MƯA ĐÚNG MỘT Ô YÊN XE?!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Na soi ao mua trong cop: ma trung bien so
        st.scooter(512, gy + 44, length=320)
        trunk_open(st, 512, gy + 44, 320, coats=1, t=t)
        plate(st, 512, gy + 44, 320)
        seat_rain(st, 512, gy + 44, 320, t, k=0.85)
        coat(st, 332, gy - 352 + bob, s=150, col=COAT_COLS[0], code="XE17",
             ang=math.sin(t * 2.4) * 0.06)
        st.line([(252, gy - 352), (196, gy - 420)], GOLD, 7)
        st.sparkles(332, gy - 352, t, n=6, rad=104)
        st.person("na", 168, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(628, gy - 60, 320, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 492, "ÁO MÃ XE NÀO, MƯA THEO XE ĐÓ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Dat xe di vong quanh tram, o mua bam theo yen
        walk = (lt % 5.0) / 5.0
        sx = lerp(240, 540, walk) if walk < 0.5 else lerp(540, 240, walk * 2 - 1)
        sy = gy + 44 - abs(math.sin(lt * 2.2)) * 16
        rainbow(st, 560, 760, r=170, k=0.8)
        st.scooter(sx, sy, length=340, wheel=t * 2.4)
        seat_rain(st, sx, sy, 340, t, k=1.0)
        for i in range(4):   # vet vung nuoc sau xe
            px = sx - 190 - i * 56
            if px > 40:
                st.el(px - 30, gy + 58, px + 30, gy + 78,
                      (120, 195, 250, 130 - i * 26))
        st.tu(sx - 218, gy - abs(math.sin(t * 8)) * 10, 415, expr="ngac",
              pose="push", blink=blink_at(t), look=0.9, leg=leg)
        st.badge(360, 500, "CHƯA MẶC ÁO, MƯA ĐÃ TÌM TỚI XE!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Ca doan kho rao nang, moi xe Tu co mua rieng
        st.scooter(540, gy + 52, length=275)
        seat_rain(st, 540, gy + 52, 275, t, k=1.0)
        truong_doan(st, 150, gy, 415, expr="ngac",
                    pose=talk(t, "point", "wide"), blink=blink_at(t, 0.4),
                    look=0.9)
        st.person("dan1", 300, gy - 84, 320, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.2), look=0.8)
        st.person("dan2", 428, gy - 110, 295, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.6), look=0.8)
        st.sparkles(210, 640, t, n=6, rad=80)
        st.tu(648, gy, 340, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 492, "CẢ ĐOÀN KHÔ, MỖI XE TÚ CÓ MƯA!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Na gom het ao mua vao cop Tu, may den keo toi tren dau Tu
        k = seg(lt, 0.4, 8.0)
        n_coat = 1 + int(k * 4.99)
        st.scooter(452, gy + 44, length=350)
        trunk_open(st, 452, gy + 44, 350, coats=min(n_coat, 4), t=t)
        seat_rain(st, 452, gy + 44, 350, t, k=0.5 + k * 0.9,
                  wmul=1.0 + k * 1.15, dark=k, top=lerp(590, 528, k))
        lightning(st, 452 - 150, 600, 0.8, t)
        # ao mua bay tu tay Na vao cop
        for i in range(3):
            ph = (lt * 0.45 + i / 3) % 1.0
            ax = lerp(238, 382, ph)
            ay = lerp(gy - 320, gy - 250, ph) - math.sin(ph * math.pi) * 90
            coat(st, ax, ay, s=104, col=COAT_COLS[(i + 1) % 6],
                 code=f"XE{18 + i}", ang=math.sin(t * 4 + i) * 0.18)
        st.person("na", 164, gy, 420, expr="cuoi",
                  pose=talk(t, "hold", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(640, gy, 350, expr="lo", pose="wide",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 478, "GOM HẾT ÁO VÀO MỘT CỐP XEM SAO!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Bao rieng trut quanh Tu, ao vang uot sung, xe tren mu doi la
        shake = math.sin(t * 26) * 5
        st.scooter(520, gy + 48, length=315)
        rain_square(st, 360, 508, 430, gy + 30, t, k=1.25, dark=1.0)
        lightning(st, 196, 590, 1.0, t)
        lightning(st, 548, 610, 0.8, t + 0.4)
        st.tu(330 + shake, gy, 440, expr="lo",
              pose=talk(t, "wide", "plead"), blink=blink_at(t), look=0.6)
        wet_drips(st, 330 + shake, gy - 300, t, n=7, spread=150)
        # la che mua tren mu (xe tren mu doi la)
        lx, ly = 330 + shake, gy - 440 - 118 + bob
        st.poly([(lx - 108, ly + 22), (lx - 30, ly - 52), (lx + 96, ly - 30),
                 (lx + 118, ly + 26), (lx + 10, ly + 8)], GRASS)
        st.line([(lx - 96, ly + 16), (lx + 104, ly - 8)], GRASS_D, 6)
        st.person("na", 632, gy, 360, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.3), look=-0.9)
        st.badge(360, 402, "MỘT MÌNH HỨNG CẢ TRẬN BÃO!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Bap tho tay vao o mua rua mat, Tu run cam cap
        garden(st, 400, 852, wdt=330, rows=2, wet=0.05, t=t)
        st.scooter(300, gy + 48, length=320)
        seat_rain(st, 300, gy + 48, 320, t, k=1.15, wmul=1.5, dark=0.7)
        shake = math.sin(t * 24) * 4
        st.tu(150 + shake, gy, 415, expr="lo", pose="hug",
              blink=blink_at(t), look=0.9)
        for i in range(3):   # duong run lanh
            st.line([(96, gy - 340 + i * 56), (78, gy - 312 + i * 56),
                     (96, gy - 284 + i * 56)], (120, 195, 250, 255), 6)
        st.person("bap", 540, gy, 430, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
                  look=-0.9)
        sweat(st, 468, gy - 380, t, n=4)   # nuoc rua mat vung ra
        hearts(st, 560, gy - 500, t, n=3, rad=56)
        st.badge(360, 492, "BÃO RIÊNG MÁT THẬT, CHO ĐỨNG KÉ!", 34,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Na chia ao ve tung xe: bao tach thanh nhieu o mua nho
        garden(st, 380, 852, wdt=350, rows=2, wet=0.08, t=t)
        bikes = [(196, gy + 66, 265), (420, gy + 30, 240), (612, gy + 74, 255)]
        for i, (bx, by, bl) in enumerate(bikes):
            st.scooter(bx, by, length=bl, wheel=0.6 + i)
            kk = seg(lt, 0.8 + i * 1.8, 2.4 + i * 1.8)
            seat_rain(st, bx, by, bl, t, k=kk)
            coat(st, bx - bl * 0.20, by - bl * 0.60 - 66, s=86,
                 col=COAT_COLS[i], code=f"XE{17 + i}")
        st.person("na", 118, gy, 405, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(624, gy - 96, 300, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 492, "CHIA LẠI ÁO: BÃO TÁCH MƯA NHỎ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Doan xe chay, moi xe mot o mua vuong bam theo
        garden(st, 430, 852, wdt=300, rows=2, wet=0.06, t=t)
        for i, (bx, by, bl) in enumerate([(520, gy + 58, 300),
                                          (300, gy - 6, 240),
                                          (128, gy + 78, 215)]):
            mx = bx + math.sin(t * 2.6 + i * 2.1) * 16
            exhaust(st, mx - bl * 0.52, by - 16, t + i, n=4, power=0.7)
            st.scooter(mx, by, length=bl, wheel=t * 6 + i)
            seat_rain(st, mx, by, bl, t, k=1.0)
        for i in range(4):   # duong toc do
            sy = 780 + i * 66
            sx0 = ((i * 210 + t * 540) % 820) - 60
            st.line([(sx0, sy), (sx0 + 88, sy)], (255, 255, 255, 190), 7)
        st.tu(512, gy - 118, 330, expr="tit", pose="grip",
              blink=blink_at(t), look=0.8)
        st.person("dan1", 122, gy - 130, 285, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.2), look=0.9)
        st.badge(360, 492, "MỖI XE MỘT Ô MƯA RIÊNG!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Ven duong vuon kho nut ne, ong chu nhin doan xe day mua
        garden(st, 330, 830, wdt=400, rows=3, wet=0.0, t=t)
        st.scooter(196, gy + 56, length=290, wheel=t * 3)
        seat_rain(st, 196, gy + 56, 290, t, k=1.0)
        ong_chu(st, 622, gy - 40, 360, expr="lo", pose="plead",
                blink=blink_at(t, 0.5), look=-0.9)
        st.person("bap", 330, gy, 420, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(120, gy - 120, 300, expr="ngac", pose="grip",
              blink=blink_at(t), look=0.9)
        # mat troi gay + hoi nong tren vuon
        for i in range(3):
            pts = [(430 + i * 90 + math.sin(k * 6 - t * 5) * 10,
                    800 - k * 70) for k in [j / 8 for j in range(9)]]
            st.line(pts, (255, 170, 90, 180), 6)
        st.badge(360, 492, "CÂY VEN ĐƯỜNG KHÁT KHÔ HẾT!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Ong chu chi luong rau heo, dat nut chan chim
        garden(st, 250, 848, wdt=470, rows=3, wet=0.0, t=t)
        ong_chu(st, 210, gy, 430, expr="lo",
                pose=talk(t, "point", "plead"), blink=blink_at(t, 0.5),
                look=0.9)
        st.scooter(592, gy + 60, length=265)
        seat_rain(st, 592, gy + 60, 265, t, k=0.9)
        st.tu(620, gy - 110, 310, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.8)
        sweat(st, 210, gy - 440, t, n=4)
        st.badge(360, 492, "VƯỜN BÁC KHÔ CẢ THÁNG RỒI!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Na chat chong ao len xe Tu, o mua lon dan huong ve vuon
        garden(st, 400, 852, wdt=330, rows=2, wet=0.04, t=t)
        k = seg(lt, 0.4, 8.0)
        st.scooter(360, gy + 48, length=350, wheel=t * 1.5)
        n_coat = 2 + int(k * 3.99)
        seat_rain(st, 360, gy + 48, 350, t, k=0.6 + k * 0.7,
                  wmul=1.1 + k * 1.0, dark=k * 0.8, top=lerp(560, 500, k))
        coat_stack(st, 360 - 70, gy - 196, n=n_coat, s=128, t=t)
        # mui ten mua huong ve vuon rau
        ax = lerp(470, 600, (lt % 2.0) / 2.0)
        st.line([(452, 640), (ax, 700)], (90, 170, 245, 255), 13)
        st.poly([(ax + 34, 706), (ax - 8, 676), (ax - 2, 724)],
                (90, 170, 245, 255))
        st.person("na", 140, gy, 420, expr="cuoi",
                  pose=talk(t, "hold", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(632, gy - 60, 330, expr="ngac", pose="grip",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 400, "MANG CHỒNG ÁO TỚI VƯỜN RAU!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Tu chay xe vao vuon, mua trut xuong luong, rau ngẩng la
        k = seg(lt, 0.5, 8.0)
        garden(st, 210, 858, wdt=500, rows=3, wet=k, t=t)
        sx = lerp(180, 470, ease(k, "io"))
        st.scooter(sx, gy + 52, length=340, wheel=t * 5)
        rain_square(st, sx - 40, 512, 400, gy + 40, t, k=1.15, dark=0.75)
        coat_stack(st, sx - 70, gy - 192, n=5, s=122, t=t)
        exhaust(st, sx - 200, gy + 30, t, n=5, power=0.8)
        st.tu(sx + 112, gy - 96, 340, expr="tit", pose="grip",
              blink=blink_at(t), look=0.7)
        st.sparkles(560, 830, t, n=7, rad=90, col=(140, 230, 170, 255))
        st.badge(360, 392, "MANG MƯA TỚI VƯỜN ĐANG KHÔ!", 35,
                 (62, 170, 96, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Ong chu nhay cang, rau xanh muot, cau vong nho
        garden(st, 230, 858, wdt=480, rows=3, wet=1.0, t=t)
        rainbow(st, 480, 820, r=210, k=seg(lt, 0.4, 2.0))
        rain_square(st, 500, 552, 330, gy + 30, t, k=0.8, dark=0.4)
        coat_stack(st, 500, gy - 150, n=4, s=118, t=t)
        jump = abs(math.sin(t * 5.4)) * 42
        ong_chu(st, 196, gy - jump, 425, expr="tit", pose="cheer",
                blink=blink_at(t, 0.5), look=0.8)
        hearts(st, 220, gy - 520, t, n=4, rad=70)
        st.tu(636, gy, 340, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 452, "MƯA TỚI RỒI! RAU SỐNG LẠI RỒI!", 34,
                 (62, 170, 96, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Doan nghi duoi mai hien, mua tuoi vuon deu deu tu chong ao
        garden(st, 300, 858, wdt=420, rows=3, wet=1.0, t=t)
        rain_square(st, 520, 566, 340, gy + 34, t, k=0.85, dark=0.45)
        coat_stack(st, 568, gy - 140, n=4, s=116, t=t)
        st.person("na", 150, gy, 405, expr="tit",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(300, gy, 400, expr="tit", pose="hold",
              blink=blink_at(t), look=0.8)
        st.person("bap", 438, gy, 365, expr="tit", pose="eat",
                  blink=blink_at(t, 0.6), look=0.6)
        st.badge(360, 472, "ĐỂ ÁO Ở VƯỜN, MƯA TƯỚI ĐỦ RỒI LẤY LẠI", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # May tan, Tu cat ao vao cop, yen kho, nang len
        garden(st, 300, 858, wdt=420, rows=3, wet=1.0, t=t)
        k = seg(lt, 0.4, 6.0)
        st.scooter(452, gy + 48, length=350)
        seat_rain(st, 452, gy + 48, 350, t, k=(1 - k) * 0.9,
                  wmul=1.4 - k * 0.6, dark=(1 - k) * 0.5,
                  top=lerp(566, 512, k))
        trunk_open(st, 452, gy + 48, 350, coats=2, t=t)
        if lt < 6.5:
            ph = seg(lt, 1.0, 5.5)
            ax = lerp(238, 382, ph)
            ay = lerp(gy - 330, gy - 252, ph) - math.sin(ph * math.pi) * 80
            coat(st, ax, ay, s=118, col=COAT_COLS[0], code="XE17",
                 ang=math.sin(t * 3) * 0.12)
        st.sparkles(382, gy - 250, t, n=7, rad=86)
        check_mark(st, 592, gy - 330, 36)
        st.tu(176, gy, 430, expr="tit",
              pose=talk(t, "hold", "cheer"), blink=blink_at(t), look=0.9)
        st.badge(360, 492, "HẾT MƯA, ÁO KHÔ, XE CŨNG KHÔ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Ong chu tang gio rau tuoi, Bap om gio cuoi tit mat
        garden(st, 300, 858, wdt=420, rows=3, wet=1.0, t=t)
        rainbow(st, 540, 800, r=180, k=0.65)
        ong_chu(st, 168, gy, 420, expr="tit",
                pose=talk(t, "hold", "cheer"), blink=blink_at(t, 0.5),
                look=0.9)
        st.person("bap", 430, gy, 430, expr="tit", pose="hug",
                  blink=blink_at(t, 0.6), look=-0.6)
        basket(st, 430, gy - 186 + bob, s=172, t=t)
        hearts(st, 430, gy - 520, t, n=5, rad=84)
        st.tu(632, gy, 340, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.7)
        st.badge(360, 472, "CẢM ƠN CÁC CHÁU MANG MƯA TỚI!", 34,
                 (62, 170, 96, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        # Chot: ong chu xin thue xe theo vu, Tu ghi lich, giot mua cuoi roi yen
        garden(st, 320, 858, wdt=400, rows=3, wet=1.0, t=t)
        st.scooter(560, gy + 62, length=280)
        # giot mua cuoi roi dung yen xe (lap lai cham)
        ph = ((lt - 3.0) % 3.0) / 3.0 if lt > 3.0 else -1
        if ph >= 0:
            dy = lerp(560, gy - 118, ph * ph)
            dx = 560 - 56
            st.poly([(dx, dy - 26), (dx - 15, dy + 10), (dx + 15, dy + 10)],
                    (120, 200, 250, 255))
            st.el(dx - 15, dy - 2, dx + 15, dy + 22, (120, 200, 250, 255))
            if ph > 0.92:
                st.rings(dx, gy - 104, t, col=(120, 200, 250, 255), r0=16)
        calendar_prop(st, 384, gy - 386, w=225,
                      prog=seg(lt, 0.6, 6.5), t=t)
        st.tu(140, gy, 425, expr="tit",
              pose=talk(t, "point", "hold"), blink=blink_at(t), look=0.9)
        if lt > 4.6:
            st.rings(140, gy - 540, t, col=TEAL, r0=22)
            st.bubble(238, gy - 606, "BÍP ♪", 32, tail=(164, gy - 540))
        st.person("na", 524, gy - 150, 300, expr="tit", pose="point",
                  blink=blink_at(t, 0.3), look=-0.7)
        ong_chu(st, 640, gy, 350, expr="tit", pose="cheer",
                blink=blink_at(t, 0.5), look=-0.7)
        hearts(st, 360, 640, t, n=4, rad=110)
        st.badge(360, 472, "THUÊ XE THEO VỤ MANG MƯA VỀ VƯỜN!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.6:
            st.badge(360, 552, "XE CỘ HOẠT HÌNH • XE17", 34, RED,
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
    txt = "XE17 • MƯA RIÊNG CHO TỪNG XE"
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
# cuong do mua theo canh 1..18 (nen mua lien tuc, bao canh 6, tan canh 16-18)
RAIN_KEYS = [(0, 0.55), (3, 0.45), (13, 0.55), (23, 0.45), (33, 0.85),
             (43, 1.15), (53, 0.9), (63, 0.65), (73, 0.65), (83, 0.55),
             (93, 0.35), (103, 0.75), (113, 1.0), (122, 0.8), (131, 0.65),
             (140, 0.25), (146, 0.05), (158, 0.0), (167, 0.0)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(17)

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

    def thunder(t0, gain=0.30, dur=1.6):
        """Sam nho: tram rung + vo tieng."""
        add(noise(dur, gain, lp=70, decay=dur * 0.55), t0)
        add(tone(64, 42, dur, gain * 0.8, "sine", decay=dur * 0.5), t0)
        add(noise(0.22, gain * 0.7, lp=14, decay=0.10), t0)

    def splash(t0, count=6, gain=0.10):
        for i in range(count):
            f = 900 + rng.random() * 1400
            add(tone(f, f * 0.55, 0.09, gain, "sine", decay=0.045),
                t0 + i * 0.16 + rng.random() * 0.08,
                pan=float(rng.uniform(-0.6, 0.6)))

    def stream(t0, dur=4.0, gain=0.055):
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

    def engine(t0, dur=3.4, gain=0.18):
        for i, (f0, f1) in enumerate([(85, 165), (120, 210), (150, 240),
                                      (170, 120)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.35, lp=22), t0 + i * dur / 4)

    def rustle(t0, dur=0.9, gain=0.13):
        """Ao mua san soat khi gom/chia."""
        add(noise(dur, gain, lp=5, decay=dur * 0.7), t0)
        add(noise(dur * 0.6, gain * 0.7, lp=3, decay=dur * 0.4), t0 + 0.2)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    def shiver(t0, count=8):
        for i in range(count):
            add(tone(1400 + (i % 2) * 300, 1100, 0.07, 0.05, "square",
                     decay=0.04), t0 + i * 0.14, pan=-0.3)

    # ---------- nhac nen ke thua NHAC-017 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-017*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (43, 1.0), (63, 0.95),
                     (83, 0.92), (103, 0.98), (113, 1.02), (131, 1.0),
                     (149, 1.05), (167, 0.9)]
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

    # ---------- nen mua lien tuc theo cuong do tung canh (stereo)
    tt = np.arange(n) / SR
    rain_env = np.array([track(float(x), RAIN_KEYS) for x in tt[::441]])
    rain_env = np.interp(tt, tt[::441], rain_env)
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(6) / 6, mode="same") * math.sqrt(6)
        hp = raw - np.convolve(raw, np.ones(60) / 60, mode="same")
        mix[:, ch] += (lp * 0.055 + hp * 0.030) * rain_env

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-065*.wav", 0.3, 0.9)      # mo man ao mua ma xe
    asset_at("assets/sfx/SFX-066*.wav", 3.4, 0.85)     # luat mua theo xe
    asset_at("assets/sfx/SFX-067*.wav", 43.4, 0.85)    # rac roi bao rieng
    asset_at("assets/sfx/SFX-068*.wav", 158.4, 0.9)    # chot thue xe theo vu

    # ---------- SFX synth theo canh
    birds(0.2, 3, 0.05)
    splash(0.5, 7, 0.11)                               # 1 mua tren yen
    pop(1.2, 0.20)
    ting(3.6, 0.14, 1568, pan=0.3)                     # 2 ma trung bien so
    rustle(5.0, 1.0, 0.14)
    arp(7.4, [523, 659, 784], 0.14, 0.10)
    thunder(10.4, 0.20, 1.2)
    stream(13.4, 5.0, 0.05)                            # 3 dat xe vong tram
    splash(15.0, 8, 0.10)
    whoosh(18.4, 1.0, 0.12)
    arp(20.4, [659, 784, 988], 0.13, 0.10)
    birds(23.4, 4, 0.06)                               # 4 ca doan nang kho
    splash(25.4, 6, 0.10)
    pop(29.4, 0.20)
    cheer(30.4, 4, 0.08)
    rustle(33.6, 1.4, 0.16)                            # 5 gom ao mua
    thunder(36.4, 0.26, 1.5)
    rustle(38.4, 1.2, 0.15)
    thunder(41.2, 0.30, 1.7)
    thunder(43.6, 0.38, 2.0)                           # 6 bao rieng
    splash(45.0, 12, 0.13)
    shiver(47.0, 10)
    thunder(49.4, 0.34, 1.8)
    splash(51.4, 10, 0.12)
    splash(53.6, 8, 0.11)                              # 7 Bap rua mat ke
    shiver(55.4, 8)
    arp(58.4, [659, 784, 988, 1175], 0.13, 0.10)
    cheer(60.4, 4, 0.09)
    rustle(63.6, 1.4, 0.15)                            # 8 chia lai ao
    splash(65.4, 8, 0.10)
    ting(68.4, 0.15, 2093)
    arp(70.4, [523, 659, 784, 1046], 0.13, 0.11)
    engine(73.4, 4.2, 0.18)                            # 9 doan xe chay
    whoosh(75.4, 1.2, 0.14)
    splash(77.4, 8, 0.10)
    engine(79.4, 3.0, 0.15)
    birds(83.4, 3, 0.05)                               # 10 vuon kho khat
    sad(85.4)
    splash(88.4, 6, 0.09)
    sad(93.4)                                          # 11 ong chu ke kho
    splash(96.4, 6, 0.09)
    thunder(99.4, 0.18, 1.1)
    rustle(103.6, 1.4, 0.16)                           # 12 chat chong ao
    thunder(106.4, 0.24, 1.4)
    arp(109.4, [392, 523, 659], 0.15, 0.10)
    engine(113.4, 4.4, 0.19)                           # 13 mang mua vao vuon
    splash(115.4, 12, 0.12)
    stream(117.4, 4.0, 0.06)
    arp(120.2, [784, 988, 1175, 1319], 0.13, 0.12)
    cheer(122.4, 7, 0.12)                              # 14 rau song lai
    arp(124.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)
    splash(126.4, 8, 0.10)
    birds(128.4, 5, 0.07)
    stream(131.4, 6.0, 0.055)                          # 15 tuoi deu duoi hien
    splash(133.4, 8, 0.09)
    arp(136.4, [523, 659, 784], 0.14, 0.10)
    birds(140.4, 5, 0.08)                              # 16 may tan nang len
    rustle(142.4, 1.0, 0.13)
    ting(145.4, 0.16, 2093)
    arp(147.2, [659, 784, 988, 1175], 0.13, 0.11)
    cheer(149.4, 6, 0.11)                              # 17 tang gio rau
    arp(152.4, [784, 988, 1175, 1319], 0.13, 0.11)
    hearts_sfx = [1046, 1319, 1568]
    arp(155.2, hearts_sfx, 0.14, 0.10)
    bip(161.4, 2, pan=-0.2)                            # 18 xe tren mu bip
    splash(163.4, 3, 0.12)                             # giot mua cuoi
    arp(164.6, [659, 784, 988, 1175, 1319], 0.12, 0.12)
    birds(165.2, 4, 0.07)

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
    st = Stage(_bg("tram"))
    st.scooter(452, 1106, length=380)
    plate(st, 452, 1106, 380)
    seat_rain(st, 452, 1106, 380, 1.6, k=1.15, wmul=1.15, dark=0.22,
              top=560)
    lightning(st, 300, 620, 0.9, 0.2)
    rainbow(st, 620, 830, r=150, k=0.8)
    st.person("na", 648, 1106, 360, expr="cuoi", pose="point",
              blink=0, look=-0.8)
    coat(st, 548, 1018, s=132, col=COAT_COLS[0], code="XE17", ang=-0.08)
    st.tu(182, 1106, 490, expr="ngac", pose="point", blink=0, look=0.9)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("MƯA RIÊNG", (255, 214, 64)),
                                    ("CHO TỪNG XE?!", (255, 255, 255)),
                                    ("MỘT Ô TRÊN YÊN XE", (140, 220, 255)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE17", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "ÁO MƯA MÃ NÀO, MƯA THEO XE ĐÓ!"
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
    src = os.path.join(ROOT, "seo", "XE17.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE17"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE17.mp4", "srt": "XE17.srt",
                    "thumbnail": "XE17.jpg", "seo_json": "XE17-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE17.json",
                    "engine": "engine/render_xe17.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 117.5, 126.5,
             135.5, 144.5, 153.5, 162.5]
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
