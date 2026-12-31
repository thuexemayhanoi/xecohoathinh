"""Render tron tap XE32 "Khach sao Hoa tra bang trong luc" (164s, 18 canh,
kich-ban/XE32.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE26).
Gag: tien sao Hoa chua trong luc, cang nhieu cang nang: mot dong xu lam
quay lun, Tu om tui tien dinh san, Na chia nho lam chan giay, khach rut
bot trong luc thi Tu bay len tran, tra gop xong can bang ha xuong.
Am thanh: NHAC-032 loop + SFX synth (xu keng, quay rac, thud nang, giay
dinh san, quat gio, boing nhay, hum bay, bip xe tren mu) + SFX ke thua
xe32 (SFX-125..128).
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

# Khach sao Hoa: da xanh la, ao phi hanh gia bac-tim (mu kinh ve overlay)
chars.DESIGNS["saohua"] = dict(top=(150, 160, 205, 255),
                               top_sh=(112, 120, 175, 255),
                               pants=(84, 70, 140, 255),
                               shoe=(240, 240, 248, 255),
                               hair="grey", chubby=0.98,
                               skin=(128, 224, 148, 255))
# Chu tiem: ao xanh duong, ria bac, tap de (khung "tho" cua chars.py)
chars.DESIGNS["tho"] = dict(top=(36, 110, 190, 255), top_sh=(26, 86, 152, 255),
                            pants=(52, 64, 84, 255), shoe=(30, 34, 44, 255),
                            hair="grey", chubby=1.08,
                            skin=(248, 190, 150, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE32.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Khách sao Hỏa": (140, 235, 160),
                 "Chủ tiệm": (110, 200, 255)}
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
MARS = (232, 110, 70, 255)
SKY_T, SKY_B = (86, 178, 242), (214, 242, 252)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="tiem"):
    key = ("bg32", kind)

    def make():
        img = Image.new("RGB", (W, H), SKY_B)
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

        def mars(cx, cy, r):
            el(cx - r, cy - r, cx + r, cy + r, MARS, OUTLINE, 3)
            el(cx - r * 0.45, cy - r * 0.35, cx - r * 0.05, cy + r * 0.05,
               (198, 82, 52, 255))
            el(cx + r * 0.18, cy + r * 0.28, cx + r * 0.58, cy + r * 0.62,
               (198, 82, 52, 255))
            el(cx - r * 0.28, cy - r * 0.88, cx + r * 0.30, cy - r * 0.58,
               (255, 240, 220, 255))

        def floor_tiles(y0=884):
            d.rectangle([0, X(y0), W, H], fill=(206, 214, 224))
            d.rectangle([0, X(y0), W, X(y0 + 22)], fill=(176, 188, 202))
            for i in range(7):
                line([(i * 120 - 40, y0 + 22), (i * 120 - 90, 1280)],
                     (178, 190, 204, 255), 4)
            for yy in (y0 + 92, y0 + 196, y0 + 300):
                line([(0, yy), (720, yy)], (178, 190, 204, 255), 4)

        def shelf(x0, y0):
            rr(x0, y0, x0 + 196, y0 + 16, 6, (150, 104, 66, 255), OUTLINE, 3)
            for i, col in enumerate((RED, TEAL, GOLD)):
                hx = x0 + 36 + i * 64
                dome = [(hx + math.cos(a) * 27, y0 - 2 - math.sin(a) * 30)
                        for a in [math.pi * j / 10 for j in range(11)]]
                poly(dome, col)
                line([(hx - 30, y0 - 2), (hx + 30, y0 - 2)], OUTLINE, 5)

        if kind in ("tiem", "quay"):
            # tuong trong tiem + san gach
            d.rectangle([0, 0, W, X(884)], fill=(255, 238, 205))
            d.rectangle([0, X(700), W, X(884)], fill=(255, 226, 178))
            floor_tiles()
            # bien tiem
            rr(120, 150, 600, 252, 22, TEAL, (255, 255, 255, 255), 4)
            txt(360, 188, "TIỆM THUÊ XE", 46)
            txt(360, 232, "NHẬN CẢ KHÁCH SAO HỎA ★", 27, GOLD_L)
            # cua so thay sao Hoa
            rr(508, 300, 700, 540, 14, (24, 30, 64, 255), OUTLINE, 4)
            for i in range(14):
                sx = 524 + (i * 53) % 160
                sy = 318 + (i * 71) % 200
                el(sx - 3, sy - 3, sx + 3, sy + 3, (255, 255, 255, 255))
            mars(616, 408, 52)
            line([(604, 300), (604, 540)], OUTLINE, 5)
            # ke mu bao hiem + bang gia
            shelf(18, 430)
            shelf(18, 560)
            rr(30, 610, 196, 760, 12, (255, 255, 255, 255), OUTLINE, 3)
            txt(113, 644, "THUÊ XE", 28, TEAL)
            txt(113, 688, "THEO NGÀY", 25, INK)
            txt(113, 728, "THEO TUẦN", 25, RED)
            if kind == "quay":
                rr(500, 580, 700, 760, 12, CREAM, OUTLINE, 3)
                txt(600, 618, "GIẤY TỜ", 27, TEAL)
                txt(600, 662, "HÓA ĐƠN", 27, INK)
                txt(600, 706, "CHẶN GIẤY?", 24, PURPLE)
            return img.convert("RGBA")

        # san tiem xe (ngoai troi)
        for i in range(9):
            k = i / 8
            col = tuple(int(lerp(SKY_T[j], SKY_B[j], k)) for j in range(3))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        mars(616, 128, 58)
        for i in range(8):  # tia nang
            a = i * math.pi / 4
            line([(96 + math.cos(a) * 56, 104 + math.sin(a) * 56),
                  (96 + math.cos(a) * 80, 104 + math.sin(a) * 80)],
                 (255, 214, 64, 255), 7)
        el(44, 52, 148, 156, (255, 224, 92, 255), OUTLINE, 4)
        # mat tien tiem + mai hien
        rr(36, 330, 684, 884, 12, (255, 236, 200, 255), OUTLINE, 3)
        poly([(0, 356), (720, 356), (664, 452), (56, 452)], RED)
        for i in range(8):
            if i % 2 == 0:
                poly([(56 + i * 76, 452), (132 + i * 76, 452),
                      (122 + i * 76, 404), (66 + i * 76, 404)],
                     (255, 246, 226, 255))
        rr(110, 236, 610, 330, 20, TEAL, (255, 255, 255, 255), 4)
        txt(360, 272, "TIỆM THUÊ XE", 44)
        txt(360, 312, "XE SAO HỎA ĐỖ NGOÀI SÂN ★", 25, GOLD_L)
        # cua + cua so
        rr(76, 560, 252, 884, 10, (120, 130, 145, 255), OUTLINE, 3)
        for i in range(5):
            line([(84, 616 + i * 56), (244, 616 + i * 56)],
                 (92, 102, 118, 255), 6)
        rr(470, 560, 648, 730, 10, (170, 226, 248, 255), OUTLINE, 3)
        mars(600, 624, 30)
        txt(532, 690, "MỞ CỬA", 26, TEAL)
        # san be tong
        d.rectangle([0, X(884), W, H], fill=(196, 204, 214))
        d.rectangle([0, X(884), W, X(910)], fill=(168, 178, 192))
        for i in range(6):
            rr(24 + i * 122, 1170, 92 + i * 122, 1188, 6,
               (255, 240, 180, 255))
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- nhan vat phu
def alien(st, gx, gy, h=410, expr="cuoi", pose="point", blink=0, look=0.0,
          leg=0.0, squash=1.0, nod=0.0, t=0.0):
    """Khach sao Hoa: da xanh, mu kinh trong, râu sao, den nguc."""
    st.person("saohua", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg, squash=squash)
    cy = gy - h * 0.82 + nod
    # mat thu ba tren tran
    st.el(gx - 13, gy - h * 0.955 + nod, gx + 13, gy - h * 0.895 + nod,
          (255, 255, 255, 255), OUTLINE, 3)
    st.el(gx - 6, gy - h * 0.94 + nod, gx + 6, gy - h * 0.91 + nod,
          (30, 32, 42, 255))
    # mu kinh trong that (ve lop alpha rieng, khong duc che mat)
    rx, ry = h * 0.315, h * 0.275
    layer = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.ellipse([D(gx - rx), D(cy - ry), D(gx + rx), D(cy + ry)],
               fill=(190, 235, 250, 52), outline=(205, 216, 228, 255),
               width=max(2, int(8 * S)))
    ld.arc([D(gx - rx * 0.72), D(cy - ry * 0.85), D(gx + rx * 0.25),
            D(cy + ry * 0.1)], start=150, end=265,
           fill=(255, 255, 255, 220), width=max(2, int(8 * S)))
    st.img.alpha_composite(layer)
    st.d = ImageDraw.Draw(st.img, "RGBA")
    st.el(gx - rx, cy - ry, gx + rx, cy + ry, None, OUTLINE, 3)
    st.rr(gx - rx * 0.72, cy + ry * 0.92, gx + rx * 0.72, cy + ry * 1.10, 10,
          PURPLE, OUTLINE, 3)
    # râu + bong den nhap nhay
    ax = gx + math.sin(t * 3.2) * 8
    st.line([(gx, cy - ry), (ax, cy - ry - 52)], OUTLINE, 6)
    blink_col = RED if int(t * 2.4) % 2 == 0 else GOLD
    st.el(ax - 14, cy - ry - 80, ax + 14, cy - ry - 52, blink_col, OUTLINE, 3)
    st.star(ax, cy - ry - 66, 9, (255, 255, 255, 255))
    # den nguc + dai lung
    ly = gy - h * 0.50
    st.el(gx - 20, ly - 20, gx + 20, ly + 20, GOLD, OUTLINE, 3)
    st.star(gx, ly, 12, (255, 255, 255, 255))
    st.line([(gx - h * 0.20, gy - h * 0.345), (gx + h * 0.20, gy - h * 0.345)],
            PURPLE, 12)


def owner(st, gx, gy, h=410, expr="cuoi", pose="point", blink=0, look=0.0,
          leg=0.0):
    st.person("tho", gx, gy, h, expr=expr, pose=pose, blink=blink, look=look,
              leg=leg)
    ey = gy - h * 0.815
    for sgn in (-1, 1):
        ex = gx + sgn * h * 0.105
        st.el(ex - h * 0.082, ey - h * 0.082, ex + h * 0.082, ey + h * 0.082,
              None, INK, 5)
    st.line([(gx - h * 0.025, ey), (gx + h * 0.025, ey)], INK, 5)
    st.text(gx, gy - h * 0.515, "CHỦ TIỆM", int(h * 0.052), TEAL)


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


# ---------------------------------------------------------------- dao cu
def grav_arrows(st, cx, cy, t, n=3, spread=120, col=PURPLE, up=False):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * spread / max(1, n - 1) if n > 1 else cx
        k = (t * 0.9 + i * 0.33) % 1.0
        y = cy + (-k * 56 if up else k * 56)
        a = int(235 * (1 - k * 0.55))
        sgn = -1 if up else 1
        st.line([(x, y - 26 * sgn), (x, y + 14 * sgn)], col[:3] + (a,), 9)
        st.poly([(x - 15, y + 8 * sgn), (x + 15, y + 8 * sgn),
                 (x, y + 34 * sgn)], col[:3] + (a,))


def coin(st, cx, cy, r=54, t=0.0, label=True, glow=True):
    if glow:
        st.sparkles(cx, cy, t, n=7, rad=r + 34, col=GOLD)
        st.rings(cx, cy, t, col=PURPLE, n=2, r0=int(r * 0.7))
    st.el(cx - r, cy - r, cx + r, cy + r, GOLD, OUTLINE, 4)
    st.el(cx - r * 0.80, cy - r * 0.80, cx + r * 0.80, cy + r * 0.80,
          GOLD_L, (196, 140, 20, 255), 3)
    # hanh tinh + vong tren mat xu
    pr = r * 0.42
    st.el(cx - pr, cy - pr - r * 0.10, cx + pr, cy + pr - r * 0.10,
          MARS, OUTLINE, 3)
    st.arc(cx - r * 0.62, cy - r * 0.34, cx + r * 0.62, cy + r * 0.22,
           15, 165, PURPLE, 7)
    if label and r >= 40:
        st.text(cx, cy + r * 0.58, "SAO HỎA", int(r * 0.34), (146, 92, 10, 255))


def small_coins(st, cx, cy, t, n=6, spread=250, r=24):
    for i in range(n):
        x = cx - spread / 2 + spread * (i / max(1, n - 1))
        bob = math.sin(t * 4 + i * 1.4) * 3
        coin(st, x, cy + bob, r=r, t=t + i, label=False, glow=False)
    st.sparkles(cx, cy - 26, t, n=6, rad=spread * 0.55, col=GOLD_L)


def money_bag(st, cx, cy, s=96, t=0.0, bulge=1.0, arrows=True):
    """Tui tien sao Hoa phong cang, cy = tam tui."""
    w = s * bulge
    st.shadow(cx, cy + s * 0.92, w * 1.7)
    pts = [(cx - w * 0.28, cy - s * 0.72), (cx + w * 0.28, cy - s * 0.72),
           (cx + w * 0.86, cy - s * 0.05), (cx + w * 0.72, cy + s * 0.78),
           (cx - w * 0.72, cy + s * 0.78), (cx - w * 0.86, cy - s * 0.05)]
    st.poly(pts, (168, 130, 220, 255))
    st.el(cx - w * 0.86, cy - s * 0.30, cx + w * 0.86, cy + s * 0.84,
          (168, 130, 220, 255), OUTLINE, 4)
    st.el(cx - w * 0.60, cy - s * 0.12, cx + w * 0.05, cy + s * 0.55,
          (196, 168, 238, 255))
    # co tui + day buoc
    st.poly([(cx - w * 0.30, cy - s * 0.62), (cx - w * 0.52, cy - s * 1.02),
             (cx - w * 0.08, cy - s * 0.86), (cx, cy - s * 1.10),
             (cx + w * 0.12, cy - s * 0.84), (cx + w * 0.52, cy - s * 1.0),
             (cx + w * 0.30, cy - s * 0.62)], (140, 104, 196, 255))
    st.rr(cx - w * 0.34, cy - s * 0.70, cx + w * 0.34, cy - s * 0.50, 9,
          GOLD, OUTLINE, 3)
    coin(st, cx, cy + s * 0.22, r=int(s * 0.40), t=t, label=False, glow=False)
    if arrows:
        grav_arrows(st, cx, cy - s * 1.28, t, n=3, spread=int(w * 1.1))


def counter(st, cx, gy, w=360, sag=0.0, label="QUẦY THUÊ XE"):
    """Quay thu ngan, mat quay vong xuong theo sag (px)."""
    top = gy - 218
    st.shadow(cx, gy + 34, w * 1.05)
    st.rr(cx - w / 2 + 14, top + 26, cx + w / 2 - 14, gy + 30, 14,
          (150, 104, 66, 255), OUTLINE, 4)
    st.rr(cx - w / 2 + 44, top + 62, cx + w / 2 - 44, gy - 6, 12,
          (196, 148, 92, 255), OUTLINE, 3)
    st.text(cx, (top + gy) / 2 + 26, label, 30, CREAM)
    # mat quay vong
    pts = [(cx - w / 2 - 16, top), (cx - w / 4, top + sag * 0.55),
           (cx, top + sag), (cx + w / 4, top + sag * 0.55),
           (cx + w / 2 + 16, top), (cx + w / 2 + 16, top + 34),
           (cx, top + 34 + sag), (cx - w / 2 - 16, top + 34)]
    st.poly(pts, TEAL)
    st.line([(cx - w / 2 - 16, top), (cx, top + sag), (cx + w / 2 + 16, top)],
            GOLD_L, 6)
    return top + sag


def papers(st, cx, cy, w=210, t=0.0, flutter=0.0, label="GIẤY TỜ"):
    for i in range(4):
        off = i * 9
        fl = math.sin(t * 9 + i) * flutter * (i + 1)
        st.rr(cx - w / 2 + off, cy - 34 - off + fl, cx + w / 2 + off,
              cy + 30 - off + fl, 8, (255, 252, 244, 255), OUTLINE, 3)
    st.text(cx + 18, cy - 34, label, 24, INK)
    for i in range(2):
        st.line([(cx - w / 2 + 44, cy - 4 + i * 20),
                 (cx + w / 2 - 6, cy - 4 + i * 20)], GREY, 5)


def cracks(st, cx, gy, k=1.0, spread=210):
    if k <= 0.03:
        return
    for sgn in (-1, 1):
        pts = [(cx, gy + 8)]
        for i in range(1, 5):
            pts.append((cx + sgn * spread * k * i / 4,
                        gy + 8 + (18 if i % 2 else -4) + i * 9))
        st.line(pts, (70, 78, 94, 255), 6)
        pts2 = [(cx + sgn * spread * 0.45 * k, gy + 22),
                (cx + sgn * spread * 0.62 * k, gy + 58),
                (cx + sgn * spread * 0.55 * k, gy + 92)]
        st.line(pts2, (70, 78, 94, 255), 5)


def glue_shoes(st, gx, gy, t, stretch=0.0):
    for sgn in (-1, 1):
        x = gx + sgn * 52
        st.el(x - 58, gy - 16, x + 58, gy + 22, (150, 90, 230, 200))
        st.el(x - 40, gy - 30 - stretch, x + 40, gy + 10,
              (186, 150, 255, 190))
        for i in range(3):
            bx = x - 30 + i * 30
            by = gy - 24 - stretch * (0.5 + 0.5 * math.sin(t * 6 + i))
            st.el(bx - 9, by - 9, bx + 9, by + 9, (220, 200, 255, 220))


def fan(st, cx, cy, t):
    st.line([(cx, cy + 70), (cx, cy + 250)], OUTLINE, 12)
    st.rr(cx - 58, cy + 244, cx + 58, cy + 272, 10, GREY, OUTLINE, 3)
    st.el(cx - 92, cy - 92, cx + 92, cy + 92, (220, 240, 250, 120),
          OUTLINE, 5)
    for i in range(3):
        a = t * 14 + i * 2 * math.pi / 3
        x, y = cx + math.cos(a) * 58, cy + math.sin(a) * 58
        st.el(x - 34, y - 22, x + 34, y + 22, TEAL, OUTLINE, 3)
    st.el(cx - 20, cy - 20, cx + 20, cy + 20, GOLD, OUTLINE, 3)
    # gio thoi sang trai
    for i in range(4):
        y = cy - 66 + i * 44
        k = (t * 1.5 + i * 0.27) % 1.0
        x0 = cx - 110 - k * 190
        st.line([(x0, y), (x0 - 86, y + math.sin(t * 8 + i) * 8)],
                (120, 200, 250, int(220 * (1 - k))), 8)


def saucer_bike(st, gx, gy, t, s=1.0):
    """Xe khach sao Hoa: dia bay co banh, lo lung nhap nhay den."""
    bob = math.sin(t * 2.6) * 8
    cy = gy - 92 * s + bob
    st.shadow(gx, gy + 16, 320 * s, alpha=40)
    for sgn in (-1, 1):  # banh xe
        wx = gx + sgn * 104 * s
        st.el(wx - 34 * s, gy - 68 * s, wx + 34 * s, gy,
              (52, 56, 68, 255), OUTLINE, 3)
        st.el(wx - 15 * s, gy - 49 * s, wx + 15 * s, gy - 19 * s,
              GOLD, OUTLINE, 2)
    st.el(gx - 176 * s, cy - 44 * s, gx + 176 * s, cy + 52 * s,
          (176, 190, 214, 255), OUTLINE, 4)
    st.el(gx - 176 * s, cy - 10 * s, gx + 176 * s, cy + 52 * s,
          (140, 104, 196, 255), OUTLINE, 3)
    for i in range(5):
        lx = gx - 128 * s + i * 64 * s
        col = GOLD if int(t * 3 + i) % 2 == 0 else RED
        st.el(lx - 13 * s, cy + 8 * s, lx + 13 * s, cy + 34 * s, col,
              OUTLINE, 2)
    # vom kinh + ghe
    dome = [(gx + math.cos(a) * 92 * s, cy - 30 * s - math.sin(a) * 84 * s)
            for a in [math.pi * j / 12 for j in range(13)]]
    st.poly(dome, (170, 226, 248, 190))
    st.rr(gx - 52 * s, cy - 78 * s, gx + 52 * s, cy - 28 * s, 12,
          (84, 70, 140, 255), OUTLINE, 3)
    st.text(gx, cy - 53 * s, "SAO HỎA", int(24 * s), GOLD_L)
    st.line([(gx, cy - 114 * s), (gx + math.sin(t * 3) * 8, cy - 152 * s)],
            OUTLINE, 5)
    st.el(gx - 12 * s, cy - 176 * s, gx + 12 * s, cy - 152 * s, RED,
          OUTLINE, 2)


def mars_house(st, cx, cy, t):
    """Khung tranh sao Hoa: gio lon, tien trong luc chan nha."""
    w, h = 300, 228
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 18,
          (250, 170, 120, 255), OUTLINE, 5)
    st.rr(cx - w / 2, cy + h * 0.22, cx + w / 2, cy + h / 2, 18,
          (214, 110, 70, 255))
    st.el(cx + 78, cy - 78, cx + 126, cy - 30, MARS, OUTLINE, 3)
    # nha
    st.rr(cx - 78, cy - 6, cx + 78, cy + 78, 10, CREAM, OUTLINE, 4)
    st.poly([(cx - 96, cy - 4), (cx, cy - 74), (cx + 96, cy - 4)], RED)
    st.rr(cx - 24, cy + 26, cx + 24, cy + 78, 8, (150, 104, 66, 255),
          OUTLINE, 3)
    st.rr(cx - 64, cy + 16, cx - 36, cy + 44, 6, (170, 226, 248, 255),
          OUTLINE, 2)
    st.rr(cx + 36, cy + 16, cx + 64, cy + 44, 6, (170, 226, 248, 255),
          OUTLINE, 2)
    # gio + xu chan 2 goc nha
    for i in range(3):
        y = cy - 64 + i * 40
        k = (t * 1.3 + i * 0.3) % 1.0
        x0 = cx - 140 + k * 60
        st.line([(x0, y), (x0 + 74, y + math.sin(t * 7 + i) * 7)],
                (255, 255, 255, 225), 8)
    coin(st, cx - 96, cy + 76, r=27, t=t, label=False, glow=False)
    coin(st, cx + 96, cy + 76, r=27, t=t + 1, label=False, glow=False)
    st.text(cx, cy + h / 2 - 20, "SAO HỎA", 24, (255, 255, 255, 255))


def rule_board(st, cx, cy, t, prog=1.0):
    st.rr(cx - 146, cy - 132, cx + 146, cy + 132, 16, CREAM, OUTLINE, 5)
    st.rr(cx - 146, cy - 132, cx + 146, cy - 72, 16, RED, OUTLINE, 3)
    st.text(cx, cy - 102, "NỘI QUY MỚI", 34)
    lines = [("TIỀN SAO HỎA ✓", TEAL), ("CHIA NHỎ NGAY ✓", GREEN),
             ("LÀM CHẶN GIẤY ✓", PURPLE)]
    for i, (s, col) in enumerate(lines):
        if prog * 3 > i:
            st.text(cx, cy - 28 + i * 56, s, 24, col)
    check_mark(st, cx + 112, cy + 96, 26)


def lamp(st, cx, cy, t):
    sway = math.sin(t * 2.2) * 10
    st.line([(cx, 452), (cx + sway, cy - 44)], OUTLINE, 6)
    st.poly([(cx + sway - 58, cy + 22), (cx + sway, cy - 52),
             (cx + sway + 58, cy + 22)], TEAL)
    glow = 0.75 + 0.25 * math.sin(t * 6)
    st.el(cx + sway - 30, cy + 8, cx + sway + 30, cy + 62,
          (255, 240, 170, int(255 * glow)), GOLD, 4)
    st.sparkles(cx + sway, cy + 34, t, n=6, rad=76, col=GOLD_L)
    return cx + sway, cy + 34


def orbs_flow(st, x0, y0, x1, y1, t, n=7, col=PURPLE):
    for i in range(n):
        k = (t * 0.55 + i / n) % 1.0
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) - math.sin(k * math.pi) * 110
        r = 13 + 7 * math.sin(k * math.pi)
        st.el(x - r, y - r, x + r, y + r, col[:3] + (int(235 * (1 - k * 0.4)),),
              OUTLINE, 2)
        st.star(x, y, r * 0.55, GOLD_L)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 665, 1.04), (372, 655, 1.07))
CAM[6] = ((360, 700, 1.02), (360, 706, 1.05))
CAM[9] = ((360, 680, 1.02), (360, 675, 1.05))
CAM[17] = ((360, 650, 1.02), (360, 630, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("tiem"))
    elif sn <= 12:
        st = Stage(_bg("quay"))
    else:
        st = Stage(_bg("san"))
        st.clouds(t)

    if sn == 1:
        # Xu roi xuong quay, quay lun dan, san rac
        k = seg(lt, 0.25, 1.5)
        sag = 46 * seg(lt, 1.2, 2.7)
        counter(st, 360, gy, 360, sag=sag)
        cracks(st, 360, gy + 34, seg(lt, 1.4, 2.8))
        cy_coin = lerp(560, gy - 218 + sag - 82, k * k)
        alien(st, 578, gy, 400, expr="cuoi", pose="point_l",
              blink=blink_at(t, 0.4), look=-0.9, t=t)
        st.tu(158, gy, 420, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        coin(st, 362, cy_coin, r=54, t=t)
        grav_arrows(st, 362, cy_coin - 125, t, n=3, spread=130)
        st.bubble(262, 540, "RẮC RẮC!", 33, tail=(338, gy - 280))
        st.badge(360, 470, "MỘT ĐỒNG XU LÀM QUẦY LÚN!", 34, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Khach chi tui tien phong cang tren quay
        counter(st, 360, gy, 360, sag=34)
        cracks(st, 360, gy + 34, 0.8)
        alien(st, 152, gy, 412, expr="cuoi",
              pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.4),
              look=0.9, t=t)
        st.tu(566, gy, 414, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        money_bag(st, 360, gy - 322, s=92, t=t,
                  bulge=1.0 + 0.10 * math.sin(t * 3.4))
        st.bubble(540, 560, "NẶNG THẾ?!", 32, tail=(520, gy - 400))
        st.badge(360, 470, "TIỀN SAO HỎA CHỨA TRỌNG LỰC!", 33, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na + Tu cung nhac dong xu, khong noi
        counter(st, 360, gy, 360, sag=38)
        cracks(st, 360, gy + 34, 0.9)
        shake = math.sin(t * 16) * 3
        coin(st, 360 + shake, gy - 218 + 38 - 50 - abs(math.sin(t * 5)) * 7,
             r=56, t=t)
        grav_arrows(st, 360, gy - 430, t, n=3, spread=150)
        st.person("na", 150 + shake, gy, 404, expr="lo", pose="hold",
                  blink=blink_at(t, 0.3), look=0.9, squash=0.97)
        sweat(st, 150, gy - 392, t, n=4)
        st.tu(570 - shake, gy, 414, expr="lo", pose="hold",
              blink=blink_at(t), look=-0.9, squash=0.97)
        sweat(st, 570, gy - 402, t, n=4)
        st.bubble(360, 556, "KHÔNG NHÚC NHÍCH!", 31, tail=(360, gy - 330))
        st.badge(360, 470, "HAI NGƯỜI NHẤC KHÔNG NỔI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Tu om tui tien, lun xuong san, giay dinh chat
        sink = 30 * seg(lt, 0.4, 6.0)
        saucer_bike(st, 566, gy + 40, t, s=0.72)
        cracks(st, 320, gy + 36, seg(lt, 0.6, 5.0))
        st.tu(320, gy + sink, 420, expr="lo", pose="hug", blink=blink_at(t),
              look=0.6, squash=1 - 0.07 * seg(lt, 0.4, 6.0))
        money_bag(st, 320, gy - 205 + sink, s=88, t=t, arrows=False)
        glue_shoes(st, 320, gy + sink, t, stretch=12 + 8 * math.sin(t * 5))
        sweat(st, 320, gy - 400 + sink, t, n=5)
        st.badge(340, 470, "NẶNG QUÁ, CẤT ĐÂU BÂY GIỜ?!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Khach boa them xu, Tu nga ngoi dinh san, chu tiem canh bao
        k = seg(lt, 0.6, 2.4)
        owner(st, 138, gy, 392, expr="lo",
              pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.5),
              look=0.9)
        fall = seg(lt, 2.2, 3.4)
        st.tu(342, gy + 26 * fall, 404, expr="ngac",
              pose="wide" if fall > 0.4 else "hug", blink=blink_at(t),
              look=0.8, squash=1 - 0.13 * fall)
        money_bag(st, 342, gy - 178 + 26 * fall, s=82, t=t, arrows=False)
        glue_shoes(st, 342, gy + 26 * fall, t, stretch=16)
        cracks(st, 342, gy + 38, 0.7 + 0.3 * fall)
        alien(st, 586, gy, 398, expr="cuoi", pose="point_l",
              blink=blink_at(t, 0.4), look=-0.9, t=t)
        if k < 1:
            cx = lerp(500, 342, k)
            cy = lerp(gy - 330, gy - 270, k) - math.sin(k * math.pi) * 90
            coin(st, cx, cy, r=40, t=t)
        st.bubble(470, 552, "BOA THÊM NÀY!", 31, tail=(540, gy - 400))
        st.badge(350, 468, "BOA THÊM LÀ DÍNH LUÔN XUỐNG ĐẤT!", 30, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Bap + Na keo Tu nhu keo cu cai
        pull = math.sin(t * 3.6) * 16
        st.person("na", 128 - pull, gy, 384, expr="lo", pose="push",
                  blink=blink_at(t, 0.3), look=0.9, leg=leg * 0.5)
        st.person("bap", 592 + pull, gy, 380, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.6), look=-0.9, leg=-leg * 0.5)
        st.line([(222 - pull, gy - 235), (306, gy - 255)], ORANGE, 9)
        st.line([(498 + pull, gy - 235), (414, gy - 255)], ORANGE, 9)
        st.tu(360, gy + 18, 400, expr="lo", pose="wide", blink=blink_at(t),
              look=0.4, squash=0.93)
        money_bag(st, 360, gy - 165, s=76, t=t, arrows=False)
        glue_shoes(st, 360, gy + 18, t, stretch=22 + pull * 0.5)
        cracks(st, 360, gy + 40, 1.0)
        sweat(st, 128, gy - 372, t, n=3)
        sweat(st, 592, gy - 368, t, n=3)
        st.bubble(360, 552, "MỘT... HAI... KÉO!", 32, tail=(300, gy - 330))
        st.badge(360, 470, "KÉO TÚ NHƯ KÉO CỦ CẢI!", 35, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Na chia xu lon thanh xu nho chan giay
        k = seg(lt, 1.0, 6.5)
        counter(st, 360, gy, 380, sag=30 * (1 - k))
        papers(st, 360, gy - 238 + 30 * (1 - k), w=250, t=t)
        if k < 0.98:
            coin(st, 360, gy - 330 + 30 * (1 - k), r=int(56 * (1 - k * 0.55)),
                 t=t)
        n_small = int(1 + k * 5.99)
        small_coins(st, 360, gy - 268 + 30 * (1 - k), t, n=n_small,
                    spread=230 * k + 10, r=23)
        st.person("na", 148, gy, 406, expr="cuoi",
              pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
              look=0.9)
        st.tu(572, gy, 412, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        st.badge(360, 470, "CHIA NHỎ LÀM CHẶN GIẤY!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Quat thoi manh, giay van nam im nho xu nho
        counter(st, 382, gy, 370, sag=6)
        papers(st, 382, gy - 232, w=260, t=t, flutter=0.6)
        small_coins(st, 382, gy - 264, t, n=6, spread=240, r=25)
        fan(st, 616, gy - 330, t)
        st.tu(168, gy, 418, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        check_mark(st, 382, gy - 356, 36)
        st.bubble(300, 556, "GIẤY KHÔNG BAY!", 32, tail=(230, gy - 400))
        st.badge(350, 470, "GIÓ BÃO CŨNG KHÔNG BAY!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Khach ke: o sao Hoa tien chan ca nha cua
        counter(st, 362, gy + 6, 330, sag=8)
        mars_house(st, 362, 632, t)
        alien(st, 132, gy, 402, expr="cuoi",
              pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.4),
              look=0.9, t=t)
        st.tu(592, gy, 406, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        small_coins(st, 362, gy - 238, t, n=5, spread=200, r=22)
        st.badge(360, 462, "Ở SAO HỎA, TIỀN CHẶN CẢ NHÀ!", 33, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bap dat xu len chong hoa don
        k = seg(lt, 0.8, 3.2)
        counter(st, 386, gy, 370, sag=10)
        st.person("bap", 152, gy, 400, expr="tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.6),
              look=0.9)
        st.tu(584, gy, 412, expr="tit", pose="point_l", blink=blink_at(t),
              look=-0.8)
        papers(st, 386, gy - 272, w=270, t=t, label="HÓA ĐƠN")
        papers(st, 386, gy - 330, w=230, t=t, label="HÓA ĐƠN")
        cx = lerp(268, 386, k)
        cy = lerp(gy - 330, gy - 408, k) - math.sin(k * math.pi) * 60
        coin(st, cx, cy, r=45, t=t)
        if k > 0.95:
            check_mark(st, 520, gy - 380, 34)
        st.badge(360, 470, "MỘT ĐỒNG CHẶN CẢ CHỒNG HÓA ĐƠN!", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Tu nhay thu, het dinh san
        jump = abs(math.sin(t * 3.4)) * 96
        counter(st, 268, gy, 330, sag=4)
        papers(st, 268, gy - 232, w=240, t=t)
        small_coins(st, 268, gy - 262, t, n=6, spread=220, r=23)
        st.tu(428, gy - jump, 414, expr="tit", pose="cheer",
              blink=blink_at(t), look=0.5, leg=leg)
        grav_arrows(st, 428, gy - jump - 500, t, n=3, spread=130,
                    col=GREEN, up=True)
        st.person("na", 128, gy - abs(math.sin(t * 5.2)) * 10, 398,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.3), look=-0.8)
        st.bubble(188, 545, "BAY ĐƯỢC RỒI!", 31, tail=(392, gy - jump - 380))
        st.badge(360, 470, "TÚ HẾT DÍNH SÀN RỒI!", 36, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Chu tiem ghi noi quy moi
        prog = seg(lt, 0.8, 6.5)
        owner(st, 128, gy, 392, expr="cuoi",
              pose=talk(t, "point", "hold"), blink=blink_at(t, 0.5), look=0.9)
        st.tu(596, gy, 398, expr="tit", pose=talk(t, "point_l", "cheer"),
              blink=blink_at(t), look=-0.8)
        rule_board(st, 362, 646, t, prog=prog)
        counter(st, 368, gy + 8, 340, sag=4)
        small_coins(st, 368, gy - 232, t, n=5, spread=200, r=22)
        st.badge(360, 462, "NỘI QUY: CHIA NHỎ NGAY!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # San tiem: khach dat them tui tien, Na voi chia nho
        k = seg(lt, 0.6, 3.0)
        split = seg(lt, 3.4, 8.0)
        st.person("na", 128, gy, 394, expr="lo",
              pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
              look=0.9)
        st.tu(352, gy, 404, expr="ngac", pose="scratch", blink=blink_at(t),
              look=0.7)
        alien(st, 578, gy, 400, expr="cuoi", pose="point_l",
              blink=blink_at(t, 0.4), look=-0.9, t=t)
        counter(st, 360, gy + 40, 330, sag=30 * k * (1 - split * 0.7))
        bag_y = lerp(gy - 330, gy - 240, k * k)
        if split < 0.6:
            money_bag(st, 360, bag_y, s=int(80 * (1 - split * 0.5)), t=t, arrows=False)
        small_coins(st, 360, gy - 218, t, n=int(1 + split * 5.99),
                    spread=220 * split + 10, r=22)
        cracks(st, 360, gy + 74, k * (1 - split * 0.6))
        st.badge(360, 500, "THUÊ THÊM MỘT TUẦN!", 36, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Tu xep xu chan giay thanh hang, tiem gon gang
        saucer_bike(st, 584, gy + 42, t, s=0.70)
        counter(st, 362, gy, 380, sag=2)
        papers(st, 362, gy - 234, w=280, t=t)
        n_row = int(1 + seg(lt, 0.6, 6.0) * 6.99)
        small_coins(st, 362, gy - 266, t, n=n_row, spread=270, r=24)
        st.tu(138, gy + bob * 0.4, 410, expr="tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.9)
        check_mark(st, 362, gy - 360, 36)
        st.sparkles(362, gy - 300, t, n=8, rad=170, col=GOLD_L)
        st.badge(350, 500, "QUẦY VỮNG, GIẤY YÊN, CHÁU CŨNG YÊN!", 29, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Bap thu om tui tien, khong nhac noi, ngoi bet tho
        k = seg(lt, 0.8, 4.0)
        saucer_bike(st, 120, gy + 44, t, s=0.62)
        cracks(st, 404, gy + 34, 0.9)
        st.person("bap", 240, gy + 22 * k, 398, expr="lo", pose="hold",
                  blink=blink_at(t, 0.6), look=0.9, squash=1 - 0.12 * k)
        sweat(st, 252, gy - 380 + 22 * k, t, n=5)
        if k > 0.5:  # hoi tho phut phut
            for i in range(3):
                kk = (t * 1.1 + i / 3) % 1.0
                st.el(320 + kk * 50 - 12, gy - 330 - kk * 30 - 10,
                      320 + kk * 50 + 12, gy - 330 - kk * 30 + 10,
                      (255, 255, 255, int(210 * (1 - kk))))
        st.tu(584, gy - abs(math.sin(t * 5.2)) * 8, 412, expr="tit",
              pose="point_l", blink=blink_at(t), look=-0.9)
        money_bag(st, 404, gy - 142, s=96, t=t, arrows=False)
        st.bubble(470, 556, "NẶNG HƠN CẢ BẮP!", 31, tail=(330, gy - 360))
        st.badge(360, 500, "TRỘM CŨNG KHÔNG MANG ĐI ĐƯỢC!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Khach rut bot trong luc, Tu nhe dan nhac chan khoi san
        k = seg(lt, 1.0, 8.0)
        rise = 120 * k + math.sin(t * 2.6) * 8 * k
        st.person("na", 122, gy, 392, expr="ngac",
              pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
              look=0.9)
        st.tu(338, gy - rise, 410, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.7, leg=leg * 0.7)
        alien(st, 578, gy, 402, expr="cuoi", pose="point_l",
              blink=blink_at(t, 0.4), look=-0.9, t=t)
        orbs_flow(st, 378, gy - rise - 165, 492, gy - 235, t)
        grav_arrows(st, 338, gy - rise - 500, t, n=3, spread=130,
                    col=GREEN, up=True)
        glue_shoes(st, 338, gy, t, stretch=26 * (1 - k))
        st.badge(360, 500, "RÚT BỚT TRỌNG LỰC... NHẸ DẦN!", 32, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Tu bay lo lung len mai hien, bam den, xe tren mu bip lo
        k = seg(lt, 0.4, 5.5)
        fy = lerp(gy - 100, gy - 248, k) + math.sin(t * 2.0) * 10
        saucer_bike(st, 158, gy + 42, t, s=0.66)
        lx, ly = lamp(st, 552, 596, t)
        st.tu(300, fy, 408, expr="ngac", pose="cheer", blink=blink_at(t),
              look=0.8, leg=leg)
        st.line([(388, fy - 364), (lx - 20, ly + 6)], ORANGE, 8)
        orbs_flow(st, 212, fy - 90, 212, fy - 280, t, n=5, col=GREEN)
        st.bubble(528, 760, "BÍP BÍP! ♪", 31, tail=(392, fy - 460))
        st.bubble(178, 760, "Ơ, BAY RỒI!", 31, tail=(256, fy - 392))
        st.badge(360, 962, "Ơ, MÌNH NHẸ QUÁ, BAY LÊN RỒI!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Tra lai dung phan trong luc, Tu ha xuong nhe nhang, ca tiem cuoi
        k = seg(lt, 0.6, 6.0)
        fy = lerp(gy - 240, gy, k) + (math.sin(t * 3.0) * 6 if k < 1 else
                                       -abs(math.sin(t * 5.2)) * 7)
        st.person("na", 122, gy - abs(math.sin(t * 5.2)) * 9, 390,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.3), look=0.9)
        st.tu(344, fy, 410, expr="tit",
              pose="cheer" if k < 1 else talk(t, "cheer", "point"),
              blink=blink_at(t), look=0.7, leg=leg if k < 1 else 0.0)
        alien(st, 582, gy, 400, expr="tit", pose="plead",
              blink=blink_at(t, 0.4), look=-0.9, nod=math.sin(t * 4.4) * 7,
              t=t)
        orbs_flow(st, 500, gy - 235, 392, fy - 175, t)
        counter(st, 352, gy + 44, 330, sag=2)
        small_coins(st, 352, gy - 200, t, n=6, spread=220, r=22)
        for i in range(12):  # sao vang mung ket tap
            kk = (t * 0.5 + i / 12) % 1.0
            x = 60 + (i * 57) % 600
            y = 520 + kk * 300
            st.star(x, y, 12, [GOLD, TEAL, RED, PURPLE][i % 4], rot=t + i)
        st.bubble(360, 560, "HA HA HA!", 34, tail=(320, fy - 400))
        st.badge(360, 478, "TRỌNG LỰC CÂN BẰNG RỒI!", 35, GREEN,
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
    txt = "XE32 • KHÁCH SAO HỎA TRẢ BẰNG TRỌNG LỰC"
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
    rng = np.random.default_rng(32)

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

    def keng(t0, gain=0.15, base=2093, pan=0.0, count=1):
        """Dong xu keu keng: hai tan so kim loai vang."""
        for i in range(count):
            add(tone(base, base * 0.99, 0.55, gain, "sine", decay=0.30),
                t0 + i * 0.22, pan=pan)
            add(tone(base * 1.51, base * 1.49, 0.4, gain * 0.6, "sine",
                     decay=0.2), t0 + i * 0.22, pan=pan)
            add(noise(0.05, gain * 0.35, lp=4, decay=0.03), t0 + i * 0.22,
                pan=pan)

    def crack(t0, count=4, gain=0.20, pan=0.0):
        """San/quay keu rac: xung nhieu ngan, tram dan."""
        for i in range(count):
            add(noise(0.09, gain, lp=14, decay=0.05), t0 + i * 0.28, pan=pan)
            add(tone(180 - i * 22, 90, 0.16, gain * 0.7, "sine", decay=0.08),
                t0 + i * 0.28, pan=pan)

    def thud(t0, gain=0.30, pan=0.0):
        add(tone(96, 46, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(noise(0.22, gain * 0.5, lp=30, decay=0.14), t0, pan=pan)

    def squeak(t0, count=3, gain=0.10, pan=-0.2):
        """Giay dinh san keu kin kit."""
        for i in range(count):
            add(tone(880 + i * 120, 1320 + i * 120, 0.14, gain, "sine",
                     decay=0.09), t0 + i * 0.34, pan=pan)

    def strain(t0, dur=2.2, gain=0.12):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 130 + 40 * np.sin(2 * np.pi * 2.2 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.4 * np.sin(2 * ph)) * env(length, 0.1) * gain
        add(sig, t0)

    def pop(t0, gain=0.24, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.17, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def fan_noise(t0, dur=5.0, gain=0.10):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = noise(dur, gain, lp=8)
        sig = sig * (0.8 + 0.2 * np.sin(2 * np.pi * 11 * tt))
        add(sig, t0, pan=0.3)
        add(tone(118, 118, dur, gain * 0.5, "sine"), t0, pan=0.3)

    def boing(t0, gain=0.20, pan=0.0):
        length = int(0.55 * SR)
        tt = np.arange(length) / SR
        f = 160 + 340 * np.exp(-tt * 5) * np.abs(np.sin(2 * np.pi * 3 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(np.sin(ph) * env(length, 0.01, 0.34) * gain, t0, pan=pan)

    def float_hum(t0, dur=4.0, gain=0.11, up=True):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(220, 520, length) if up else np.linspace(520, 220, length)
        f = f + 26 * np.sin(2 * np.pi * 3.4 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.35 * np.sin(2 * ph)) * env(length, 0.25) * gain
        add(sig, t0)

    def bip(t0, count=2, pan=0.2, gain=0.11, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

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

    def paper(t0, gain=0.13, pan=0.2):
        add(noise(0.5, gain, lp=4, sweep=(4, 12), decay=0.4), t0, pan=pan)
        add(noise(0.35, gain * 0.8, lp=4, sweep=(12, 4), decay=0.3),
            t0 + 0.45, pan=pan)

    def puff(t0, count=4, gain=0.13):
        for i in range(count):
            add(noise(0.24, gain, lp=16, decay=0.16), t0 + i * 0.5, pan=-0.2)

    # ---------- nhac nen ke thua NHAC-032 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-032*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (43, 0.98), (63, 0.94),
                     (83, 1.0), (101, 0.96), (119, 0.98), (137, 0.95),
                     (155, 1.0), (164, 0.9)]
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

    asset_at("assets/sfx/SFX-125*.wav", 0.3, 0.9)      # mo man dong xu trong luc
    asset_at("assets/sfx/SFX-126*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-127*.wav", 43.4, 0.85)    # rac roi dinh san
    asset_at("assets/sfx/SFX-128*.wav", 155.4, 0.9)    # chot hai can bang

    # ---------- SFX synth theo canh
    whoosh(0.4, 0.9, 0.15)                             # 1 xu roi, quay lun
    keng(1.5, 0.17, pan=0.15)
    thud(1.55, 0.32)
    crack(1.8, 4, 0.20)
    pop(2.6, 0.16)
    keng(4.2, 0.15, count=3)                           # 2 tien chua trong luc
    thud(6.4, 0.24)
    arp(8.4, [523, 659, 784], 0.14, 0.10)
    crack(10.6, 3, 0.15)
    strain(14.2, 3.2, 0.13)                            # 3 nhac khong noi
    squeak(16.0, 4, 0.10)
    thud(19.6, 0.28)
    sad(20.4)
    strain(24.2, 2.6, 0.12)                            # 4 om tui lun san
    crack(26.4, 4, 0.18)
    squeak(28.6, 4, 0.11)
    thud(30.8, 0.26)
    keng(34.2, 0.15, count=2, pan=0.3)                 # 5 boa them, nga ngoi
    whoosh(34.8, 0.7, 0.13)
    thud(36.4, 0.30)
    crack(37.2, 3, 0.17)
    sad(39.4)
    strain(44.4, 3.4, 0.13)                            # 6 keo cu cai
    squeak(46.2, 5, 0.11)
    pop(49.6, 0.20)
    sad(50.4)
    pop(54.2, 0.20)                                    # 7 chia nho xu
    keng(55.2, 0.13, base=2637, count=4)
    paper(57.6, 0.13)
    arp(59.6, [659, 784, 988, 1319], 0.13, 0.11)
    fan_noise(64.2, 6.5, 0.10)                         # 8 quat thoi giay yen
    paper(66.4, 0.10)
    keng(69.4, 0.12, base=2637, count=2)
    cheer(71.2, 4, 0.09)
    whoosh(74.2, 1.6, 0.16)                            # 9 gio sao Hoa
    whoosh(77.2, 1.6, 0.14)
    keng(80.4, 0.12, count=2)
    paper(84.2, 0.13)                                  # 10 chan hoa don
    keng(86.2, 0.15, count=2)
    thud(86.6, 0.18)
    cheer(88.6, 5, 0.10)
    boing(93.2, 0.20)                                  # 11 nhay het dinh san
    boing(95.4, 0.17)
    cheer(97.2, 6, 0.11)
    keng(99.2, 0.12, base=2637, count=3)
    paper(102.2, 0.12)                                 # 12 ghi noi quy
    arp(104.2, [587, 740, 880, 1175], 0.14, 0.11)
    keng(107.4, 0.13, count=2)
    thud(111.2, 0.28)                                  # 13 dat them tui tien
    crack(112.0, 3, 0.16)
    keng(114.4, 0.13, base=2637, count=4)
    pop(116.8, 0.18)
    keng(120.2, 0.12, base=2637, count=5)              # 14 xep xu thanh hang
    paper(122.8, 0.11)
    cheer(125.2, 5, 0.10)
    strain(129.2, 3.0, 0.13)                           # 15 Bap om khong noi
    thud(132.4, 0.30)
    puff(133.4, 4, 0.13)
    sad(135.6)
    float_hum(138.4, 5.5, 0.11, up=True)               # 16 rut bot trong luc
    squeak(140.2, 3, 0.09)
    arp(143.4, [659, 784, 988, 1319], 0.14, 0.10)
    float_hum(147.2, 5.0, 0.11, up=True)               # 17 bay len mai hien
    bip(150.2, 3, pan=0.25)
    whoosh(152.2, 1.2, 0.12, down=False)
    float_hum(156.2, 4.5, 0.10, up=False)              # 18 ha xuong can bang
    keng(160.2, 0.14, count=3)
    cheer(161.2, 7, 0.11)
    arp(162.4, [659, 784, 988, 1175, 1319], 0.12, 0.11)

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
    st = Stage(_bg("tiem"))
    counter(st, 392, 1110, 400, sag=44)
    cracks(st, 392, 1144, 1.0)
    grav_arrows(st, 414, 700, 1.6, n=3, spread=170)
    alien(st, 600, 1110, 436, expr="cuoi", pose="point_l", blink=0,
          look=-0.9, t=1.6)
    coin(st, 414, 838, r=70, t=1.6)
    st.tu(176, 1140, 500, expr="ngac", pose="hug", blink=0, look=0.8,
          squash=0.94)
    money_bag(st, 176, 906, s=88, t=1.6, arrows=False)
    glue_shoes(st, 176, 1140, 1.6, stretch=18)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("KHÁCH SAO HỎA", (255, 214, 64)),
                                    ("TRẢ BẰNG", (255, 255, 255)),
                                    ("TRỌNG LỰC?!", (140, 235, 160)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE32", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MỘT ĐỒNG XU LÀM QUẦY LÚN XUỐNG SÀN!"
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
    src = os.path.join(ROOT, "seo", "XE32.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE32"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE32.mp4", "srt": "XE32.srt",
                    "thumbnail": "XE32.jpg", "seo_json": "XE32-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE32.json",
                    "engine": "engine/render_xe32.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 87.5, 96.5, 105.5, 114.5,
             123.5, 132.5, 141.5, 150.5, 159.5]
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
