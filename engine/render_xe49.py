"""Render tron tap XE49 "Tour tham quan ben trong dong co" (157s, 18 canh).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE43).
Gag: thang may mini tren bugi -> doan thu nho vao trong dong co (piston nhu
thang may khong lo, ho dau lap lanh) -> Bap truot dau lac xuong day may toi
-> Tu soi den mu tim thang do dau, leo vach chia len mat may -> chup anh ky
niem canh piston -> thang may bugi lon tro lai -> bac tho may lau sach que
tham dau, anh ky niem tren que bi lau mat -> hen lan sau chup may that.
Banh rang quay, piston len xuong, dau song sanh/bong bong, tia sang bugi
dong moi canh. Phu de dot + SRT.
Am thanh: NHAC-049 loop + nen dong co tram + dau soi bong bong + SFX synth
(thang may ding, thu nho whoosh/pop, piston thump, truot dau, leo vach tick,
may anh tach, lau que xit, coi xe bip cuoi) + SFX ke thua xe49
(SFX-193..196) + sting NCH-015 luc len toi noi.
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

# Huong dan vien: dong phuc xanh ngoc, khan vang, toc den (overlay mu + co)
chars.DESIGNS["huongdan"] = dict(top=(13, 148, 138, 255),
                                 top_sh=(10, 116, 108, 255),
                                 pants=(40, 70, 110, 255),
                                 shoe=(255, 255, 255, 255), hair="tuft_small",
                                 chubby=0.98, skin=(255, 210, 175, 255))
# Bac tho may: ao xanh duong, toc bac (overlay mu luoi trai + khan lau)
chars.DESIGNS["bactho"] = dict(top=(52, 110, 180, 255),
                               top_sh=(40, 88, 148, 255),
                               pants=(58, 62, 76, 255), shoe=(70, 50, 38, 255),
                               hair="grey", chubby=1.08,
                               skin=(248, 192, 152, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE49.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Hướng dẫn viên": (110, 235, 220),
                 "Bác thợ máy": (140, 200, 255)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
CREAM = (255, 240, 205, 255)
STEEL = (205, 216, 228, 255)
STEEL_D = (120, 136, 156, 255)
OIL = (255, 176, 32, 255)
OIL_D = (214, 128, 16, 255)
OIL_L = (255, 222, 110, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="xuong"):
    key = ("bg49", kind)

    def make():
        if kind == "xuong":
            img = Image.new("RGB", (W, H), (214, 240, 248))
        elif kind == "dongco":
            img = Image.new("RGB", (W, H), (24, 74, 92))
        else:
            img = Image.new("RGB", (W, H), (16, 34, 58))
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
                   stroke_fill=(16, 34, 44, 255))

        def line(pts, fill, w=4):
            d.line([(X(x), X(y)) for x, y in pts], fill=fill,
                   width=max(1, int(w * S)), joint="curve")

        def poly(pts, fill, outline=OUTLINE):
            d.polygon([(X(x), X(y)) for x, y in pts], fill=fill,
                      outline=outline)

        if kind == "xuong":
            top, bot = (168, 226, 248), (238, 252, 246)
            for i in range(64):
                y0 = i * 760 / 64
                c = tuple(int(lerp(top[j], bot[j], i / 63)) for j in range(3))
                d.rectangle([0, X(y0), W, X(y0 + 760 / 64 + 1)], fill=c + (255,))
            # cua so lon + nang
            rr(36, 250, 300, 560, 22, (190, 238, 255, 255), TEAL, 6)
            line([(168, 250), (168, 560)], TEAL, 6)
            line([(36, 405), (300, 405)], TEAL, 6)
            el(70, 282, 150, 362, (255, 226, 100, 255), OUTLINE, 3)
            el(196, 300, 292, 344, (255, 255, 255, 235))
            el(222, 278, 300, 322, (255, 255, 255, 235))
            # ke dung cu + lop xe du phong ben phai
            rr(452, 268, 692, 300, 8, (150, 98, 58, 255), OUTLINE, 3)
            for i, cx in enumerate((496, 556, 616)):
                rr(cx - 20, 214, cx + 20, 270, 8,
                   [(232, 64, 64, 255), GOLD, TEAL][i], OUTLINE, 3)
                txt(cx, 242, ["DẦU", "BUGI", "TOUR"][i], 17)
            for (cx, cy, r) in [(612, 430, 62), (612, 560, 52)]:
                el(cx - r, cy - r, cx + r, cy + r, (44, 48, 60, 255), OUTLINE, 4)
                el(cx - r * 0.52, cy - r * 0.52, cx + r * 0.52, cy + r * 0.52,
                   STEEL, OUTLINE, 3)
                el(cx - 12, cy - 12, cx + 12, cy + 12, STEEL_D, OUTLINE, 2)
            # bang hieu xuong (duoi badge ten tap o overlay)
            rr(116, 118, 604, 196, 18, TEAL, OUTLINE, 4)
            rr(128, 128, 592, 186, 12, (255, 252, 238, 255), None)
            txt(360, 157, "XƯỞNG DU LỊCH ĐỘNG CƠ", 29, (10, 90, 84, 255))
            # san xuong + vach ke
            d.rectangle([0, X(760), W, H], fill=(196, 214, 222, 255))
            el(-160, 720, 480, 940, (214, 230, 236, 255))
            el(300, 730, 900, 960, (204, 224, 232, 255))
            for i in range(7):
                line([(30 + i * 110, 1280), (210 + i * 86, 790)],
                     (168, 192, 204, 255), 5)
            line([(0, 930), (720, 930)], (168, 192, 204, 255), 5)
            line([(0, 1100), (720, 1100)], (178, 200, 212, 255), 5)
            # tham do vang giua san
            poly([(210, 1280), (300, 980), (430, 980), (530, 1280)],
                 (255, 214, 90, 160), None)
        else:
            dark = kind == "daymay"
            top = (14, 40, 66) if dark else (22, 92, 116)
            bot = (10, 26, 48) if dark else (16, 62, 86)
            for i in range(64):
                y0 = i * 1280 / 64
                c = tuple(int(lerp(top[j], bot[j], i / 63)) for j in range(3))
                d.rectangle([0, X(y0), W, X(y0 + 1280 / 64 + 1)],
                            fill=c + (255,))
            # vach kim loai + dinh tan hai ben (hang dong co)
            for sx in (0, 720):
                for i in range(9):
                    y = 240 + i * 112
                    x = 34 if sx == 0 else 686
                    el(x - 13, y - 13, x + 13, y + 13,
                       (70, 110, 132, 255) if not dark else (44, 72, 96, 255),
                       OUTLINE, 2)
                    el(x - 5, y - 5, x + 3, y + 3, STEEL)
            for i in range(5):  # duong ong ngang tren
                y = 232 + i * 6
                line([(0, y), (720, y)], (52, 96, 118, 160), 3)
            # ong dan hai ben
            rr(-30, 300, 66, 980, 30, (44, 96, 120, 255), OUTLINE, 4)
            rr(654, 300, 750, 980, 30, (44, 96, 120, 255), OUTLINE, 4)
            for y in (420, 620, 820):
                rr(-34, y, 70, y + 34, 8, STEEL_D, OUTLINE, 3)
                rr(650, y, 754, y + 34, 8, STEEL_D, OUTLINE, 3)
            # nen hang: khoi kim loai mo
            el(-180, 560, 360, 900, (30, 84, 106, 120) if not dark
               else (20, 48, 74, 120))
            el(380, 540, 920, 920, (26, 76, 98, 120) if not dark
               else (18, 44, 68, 120))
            # mat dat kim loai + ho dau tinh o day (song dong ve sau)
            d.rectangle([0, X(1000), W, H],
                        fill=(38, 70, 88, 255) if not dark else (24, 44, 64, 255))
            el(-140, 960, 500, 1120, OIL_D if not dark else (140, 88, 20, 255))
            el(260, 970, 880, 1140, OIL if not dark else (168, 106, 22, 255))
            d.rectangle([0, X(1064), W, H],
                        fill=(196, 118, 18, 255) if not dark
                        else (120, 76, 18, 255))
            for i in range(12):
                x = (i * 97 + 26) % 700
                y = 1010 + (i * 41) % 90
                line([(x, y), (x + 54, y)], (255, 236, 160, 170), 6)
            # bien khu vuc
            rr(196, 128, 524, 192, 16, (16, 52, 72, 255), GOLD, 4)
            txt(360, 160, "ĐÁY ĐỘNG CƠ" if dark else "BÊN TRONG ĐỘNG CƠ",
                29, (255, 236, 170, 255))
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dong nen
def gear(st, cx, cy, r, t, direction=1, col=(96, 140, 162, 255),
         hub=(255, 198, 26, 255)):
    a0 = t * 0.9 * direction
    for i in range(10):
        a = a0 + i / 10 * 2 * math.pi
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        st.el(x - r * 0.20, y - r * 0.20, x + r * 0.20, y + r * 0.20, col,
              OUTLINE, 2)
    st.el(cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86, col,
          OUTLINE, 3)
    st.el(cx - r * 0.52, cy - r * 0.52, cx + r * 0.52, cy + r * 0.52,
          (30, 76, 98, 255), OUTLINE, 2)
    for i in range(4):
        a = a0 * 1.0 + i / 4 * 2 * math.pi
        st.line([(cx, cy), (cx + math.cos(a) * r * 0.5,
                            cy + math.sin(a) * r * 0.5)], col, 9)
    st.el(cx - r * 0.20, cy - r * 0.20, cx + r * 0.20, cy + r * 0.20, hub,
          OUTLINE, 2)


def oil_waves(st, t, y0=1024, n=9, alpha=210):
    for i in range(n):
        x = ((i * 127 + t * (38 + i * 6)) % 820) - 60
        y = y0 + (i * 31) % 78 + math.sin(t * 2.6 + i * 1.9) * 4
        st.line([(x, y), (x + 62, y)], (255, 240, 175, alpha), 6)
        st.el(x + 70, y - 4, x + 82, y + 4, (255, 252, 220, alpha))


def oil_bubbles(st, t, n=10, seed=0, y_base=1060):
    for i in range(n):
        ph = (t * 0.32 + i / n + seed * 0.17) % 1.0
        x = 70 + ((i * 151 + seed * 83) % 580) + math.sin(t * 2 + i * 2.3) * 12
        y = y_base - ph * 190
        r = 7 + (i % 3) * 4 + ph * 6
        st.el(x - r, y - r, x + r, y + r, (255, 226, 130, int(150 * (1 - ph))),
              (255, 240, 180, int(190 * (1 - ph))), 2)


def spark_rays(st, cx, cy, t, rad=92, n=8):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 0.8
        r0 = rad * (0.62 + 0.10 * math.sin(t * 6 + i))
        st.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                 (cx + math.cos(a) * rad, cy + math.sin(a) * rad)], GOLD, 6)


# ---------------------------------------------------------------- dao cu
def guide(st, gx, gy, h=430, expr="cuoi", pose="wave_a", blink=0, look=0.0,
          leg=0.0, flag=True):
    """Huong dan vien: mu xanh ngoc + huy hieu + co tour (overlay)."""
    if flag:
        fx = gx + h * 0.34
        fy = gy - h * 0.98
        st.line([(gx + h * 0.26, gy - h * 0.52), (fx, fy)], (120, 80, 44, 255), 7)
        wave = math.sin(gy * 0.01 + gx) * 4
        st.poly([(fx, fy), (fx + h * 0.30, fy + h * 0.055 + wave),
                 (fx, fy + h * 0.13)], RED)
        st.text(fx + h * 0.10, fy + h * 0.065, "TOUR", int(h * 0.052))
    st.person("huongdan", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    st.el(gx + h * 0.06, gy - h * 0.545, gx + h * 0.155, gy - h * 0.46,
          GOLD, OUTLINE, 2)
    st.text(gx + h * 0.107, gy - h * 0.50, "HDV", int(h * 0.042), INK)
    st.rr(gx - h * 0.20, gy - h * 0.355, gx + h * 0.20, gy - h * 0.315, 6,
          (255, 214, 64, 255), OUTLINE, 2)
    # mu: vom + luoi trai, khong che mat (mat o gy-0.815h)
    st.el(gx - h * 0.235, gy - h * 1.075, gx + h * 0.235, gy - h * 0.905,
          TEAL, OUTLINE, 3)
    st.rr(gx - h * 0.235, gy - h * 0.965, gx + h * 0.235, gy - h * 0.918, 8,
          (255, 214, 64, 255), OUTLINE, 2)
    st.el(gx - 13, gy - h * 1.075, gx + 13, gy - h * 1.01, GOLD, OUTLINE, 2)


def mechanic(st, gx, gy, h=440, expr="cuoi", pose="hold", blink=0, look=0.0,
             leg=0.0):
    """Bac tho may: mu luoi trai xanh duong + huy hieu co le (overlay)."""
    st.person("bactho", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    st.el(gx + h * 0.06, gy - h * 0.545, gx + h * 0.155, gy - h * 0.46,
          (255, 255, 255, 255), OUTLINE, 2)
    st.text(gx + h * 0.107, gy - h * 0.50, "THỢ", int(h * 0.048), INK)
    st.el(gx - h * 0.235, gy - h * 1.07, gx + h * 0.235, gy - h * 0.905,
          (40, 88, 148, 255), OUTLINE, 3)
    st.rr(gx - h * 0.235, gy - h * 0.962, gx + h * 0.235, gy - h * 0.915, 8,
          (28, 62, 108, 255), OUTLINE, 2)


def spark_plug(st, cx, cy, s=1.0, tilt=0.0, glow=True):
    """Bugi: su trang, ren kim loai, dau dien cuc. s=1 -> cao ~140."""
    if glow:
        st.el(cx - 66 * s, cy - 78 * s, cx + 66 * s, cy + 78 * s,
              (255, 230, 130, 70))
    dx = math.sin(tilt) * 30 * s
    st.poly([(cx - 18 * s + dx, cy - 56 * s), (cx + 18 * s + dx, cy - 56 * s),
             (cx + 14 * s, cy - 6 * s), (cx - 14 * s, cy - 6 * s)],
            (250, 250, 246, 255))
    for i in range(3):
        y = cy - (48 - i * 13) * s
        st.line([(cx - 17 * s + dx * (1 - i * 0.25), y),
                 (cx + 17 * s + dx * (1 - i * 0.25), y)], (190, 205, 220, 255), 5)
    st.el(cx - 10 * s + dx, cy - 72 * s, cx + 10 * s + dx, cy - 52 * s,
          STEEL, OUTLINE, 3)
    st.poly([(cx - 28 * s, cy - 8 * s), (cx + 28 * s, cy - 8 * s),
             (cx + 22 * s, cy + 16 * s), (cx - 22 * s, cy + 16 * s)], STEEL)
    for i in range(4):
        y = cy + (22 + i * 11) * s
        st.rr(cx - 16 * s, y, cx + 16 * s, y + 8 * s, 3,
              (170, 182, 196, 255), OUTLINE, 2)
    st.line([(cx, cy + 64 * s), (cx, cy + 80 * s)], OUTLINE, 6)
    st.line([(cx - 15 * s, cy + 80 * s), (cx + 2 * s, cy + 80 * s),
             (cx + 2 * s, cy + 66 * s)], OUTLINE, 6)
    st.star(cx + 38 * s, cy - 44 * s, 14 * s, GOLD)


def elevator_plug(st, cx, base_y, w=250, door=1.0, t=0.0, label=True):
    """Thang may mini tren bugi khong lo: cabin kinh + cua truot + bugi duoi.
    base_y = day bugi (ren cam vao dong co). Tra ve (tam cua, dinh cabin)."""
    cab_h = w * 1.28
    cab_top = base_y - w * 0.78 - cab_h
    cab_bot = base_y - w * 0.78
    # anh sang + tia bugi
    st.el(cx - w * 0.78, cab_top - 30, cx + w * 0.78, base_y + 26,
          (255, 232, 140, 58))
    spark_rays(st, cx, cab_top + cab_h * 0.34, t, rad=w * 0.72)
    # than bugi duoi cabin: luc giac + ren
    st.poly([(cx - w * 0.34, cab_bot), (cx + w * 0.34, cab_bot),
             (cx + w * 0.27, base_y - w * 0.34), (cx - w * 0.27, base_y - w * 0.34)],
            STEEL)
    st.poly([(cx - w * 0.34, cab_bot), (cx - w * 0.08, cab_bot),
             (cx - w * 0.10, base_y - w * 0.34), (cx - w * 0.27, base_y - w * 0.34)],
            (235, 242, 248, 255), None)
    for i in range(3):
        y = base_y - w * 0.30 + i * w * 0.11
        st.rr(cx - w * 0.20, y, cx + w * 0.20, y + w * 0.075, 6,
              (160, 174, 190, 255), OUTLINE, 3)
    # cabin
    st.shadow(cx, base_y + 16, w * 1.25, alpha=52)
    st.rr(cx - w / 2, cab_top, cx + w / 2, cab_bot, 26,
          (255, 214, 64, 255), OUTLINE, 4)
    st.rr(cx - w / 2 + 14, cab_top + 14, cx + w / 2 - 14, cab_bot - 14, 20,
          (190, 238, 252, 255), OUTLINE, 3)
    # trong cabin: nen sang + den tran
    st.el(cx - 34, cab_top + 22, cx + 34, cab_top + 58, (255, 244, 180, 255),
          OUTLINE, 2)
    # cua truot hai canh (door 0 dong -> 1 mo)
    dw = w / 2 - 20
    off = door * dw * 0.86
    for sgn in (-1, 1):
        x0 = cx + (0 if sgn > 0 else -dw) + sgn * off
        st.rr(x0, cab_top + 20, x0 + dw, cab_bot - 20, 14,
              (13, 148, 138, 235), OUTLINE, 3)
        st.rr(x0 + 12, cab_top + 44, x0 + dw - 12, cab_top + cab_h * 0.52, 10,
              (170, 232, 248, 220), OUTLINE, 2)
    # mui + bien
    st.poly([(cx - w * 0.58, cab_top + 6), (cx, cab_top - w * 0.30),
             (cx + w * 0.58, cab_top + 6)], RED)
    st.el(cx - 15, cab_top - w * 0.36, cx + 15, cab_top - w * 0.36 + 30,
          GOLD, OUTLINE, 3)
    if label:
        st.rr(cx - w * 0.46, cab_bot - 2, cx + w * 0.46, cab_bot + 46, 16,
              (255, 252, 240, 248), RED, 3)
        st.text(cx, cab_bot + 22, "THANG MÁY BUGI", 25, RED)
    return cx, cab_top


def piston(st, cx, top_y, w=210, t=0.0, phase=0.0, travel=64):
    """Piston len xuong nhu thang may khong lo. top_y = dinh xy lanh."""
    bob = (math.sin(t * 1.9 + phase) * 0.5 + 0.5) * travel
    cyl_h = 300
    # xy lanh trong suot
    st.rr(cx - w / 2, top_y, cx + w / 2, top_y + cyl_h, 22,
          (170, 224, 248, 120), STEEL, 4)
    for i in range(4):
        y = top_y + 44 + i * 68
        st.line([(cx - w / 2 + 10, y), (cx + w / 2 - 10, y)],
                (220, 244, 252, 130), 4)
    # dau piston + vong xec mang
    py = top_y + 36 + bob
    st.rr(cx - w / 2 + 12, py, cx + w / 2 - 12, py + 86, 14,
          (196, 208, 222, 255), OUTLINE, 3)
    for i in range(3):
        st.rr(cx - w / 2 + 12, py + 14 + i * 24, cx + w / 2 - 12,
              py + 26 + i * 24, 5, STEEL_D, OUTLINE, 2)
    st.el(cx - 30, py + 30, cx + 30, py + 62, GOLD, OUTLINE, 2)
    # tay bien xuong truc khuyu quay
    crank_y = top_y + cyl_h + 96
    a = t * 1.9 + phase
    kx, ky = cx + math.cos(a) * 52, crank_y + math.sin(a) * 52
    st.line([(cx, py + 86), (kx, ky)], STEEL_D, 17)
    st.line([(cx, py + 86), (kx, ky)], STEEL, 8)
    gear(st, cx, crank_y, 74, t * 1.05 + phase, direction=1,
         col=(120, 156, 178, 255))
    st.el(kx - 14, ky - 14, kx + 14, ky + 14, RED, OUTLINE, 3)
    return py


def dipstick(st, cx, top_y, bot_y, t=0.0, glow=False, oil_to=0.72,
             labels=True):
    """Que tham / thang do dau: vong tay nam tren, vach chia sang, dau bam duoi."""
    if glow:
        st.el(cx - 92, top_y - 40, cx + 92, bot_y + 30, (255, 232, 140, 66))
    st.shadow(cx, bot_y + 14, 150, alpha=48)
    # vong tay nam
    st.el(cx - 40, top_y - 78, cx + 40, top_y + 2, None, GOLD, 13)
    st.el(cx - 40, top_y - 78, cx + 40, top_y + 2, None, OUTLINE, 3)
    st.rr(cx - 17, top_y - 8, cx + 17, top_y + 40, 8, RED, OUTLINE, 3)
    # than que
    st.rr(cx - 15, top_y + 34, cx + 15, bot_y, 8, (232, 238, 246, 255),
          OUTLINE, 3)
    oil_y = lerp(top_y + 34, bot_y, oil_to)
    st.rr(cx - 15, oil_y, cx + 15, bot_y, 8, OIL, OUTLINE, 2)
    # vach chia nhu bac thang
    n = 9
    for i in range(n + 1):
        y = lerp(top_y + 70, bot_y - 26, i / n)
        big = i % 3 == 0
        wdt = 58 if big else 38
        col = (255, 236, 150, 255) if glow else INK
        st.line([(cx - wdt, y), (cx + wdt, y)], col, 8 if big else 6)
        if labels and big:
            st.text(cx + wdt + 30, y, str(n - i), 24,
                    (255, 240, 190, 255) if glow else INK, stroke=1)
    if labels:
        st.rr(cx - 64, oil_y - 54, cx + 64, oil_y - 14, 14,
              (255, 252, 240, 245), RED, 3)
        st.text(cx, oil_y - 34, "MỨC DẦU", 23, RED)
    # giot dau roi
    for i in range(3):
        ph = (t * 0.8 + i / 3) % 1.0
        dy = lerp(bot_y - 8, bot_y + 66, ph)
        st.el(cx - 8, dy - 11, cx + 8, dy + 11,
              (255, 190, 60, int(235 * (1 - ph * 0.5))))
    return oil_y


def camera_prop(st, cx, cy, s=1.0, flash=0.0):
    st.shadow(cx, cy + 62 * s, 190 * s, alpha=46)
    st.rr(cx - 92 * s, cy - 56 * s, cx + 92 * s, cy + 56 * s, 20 * s,
          (44, 52, 72, 255), OUTLINE, 4)
    st.rr(cx - 92 * s, cy - 56 * s, cx + 92 * s, cy - 28 * s, 14 * s,
          (255, 150, 60, 255), OUTLINE, 3)
    st.el(cx - 46 * s, cy - 46 * s, cx + 46 * s, cy + 46 * s,
          (120, 200, 240, 255), OUTLINE, 4)
    st.el(cx - 28 * s, cy - 28 * s, cx + 28 * s, cy + 28 * s,
          (30, 70, 120, 255), OUTLINE, 3)
    st.el(cx - 16 * s, cy - 20 * s, cx + 2 * s, cy - 2 * s,
          (210, 245, 255, 255))
    st.rr(cx + 48 * s, cy - 44 * s, cx + 80 * s, cy - 18 * s, 7 * s,
          (255, 244, 180, 255), OUTLINE, 2)
    st.el(cx - 76 * s, cy - 44 * s, cx - 54 * s, cy - 22 * s, RED, OUTLINE, 2)
    if flash > 0.05:
        st.star(cx + 64 * s, cy - 31 * s, 42 * s * flash, (255, 250, 200, 235))
        st.el(cx - 98 * s, cy - 84 * s, cx + 98 * s, cy + 84 * s,
              (255, 252, 220, int(30 * flash)))


def photo_print(st, cx, cy, w=230, t=0.0, fade=0.0, tilt=0.0):
    """Anh ky niem: khung trang, trong anh la piston + bugi + 3 bong nho."""
    h = w * 0.78
    a = int(255 * (1 - fade * 0.75))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
          (255, 255, 252, a), OUTLINE, 3)
    st.rr(cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 40,
          8, (26, 92, 116, a), OUTLINE, 2)
    # piston + bugi trong anh
    st.rr(cx - w * 0.36, cy - h * 0.30, cx - w * 0.10, cy + h * 0.16, 8,
          (196, 208, 222, a), OUTLINE, 2)
    spark_plug(st, cx + w * 0.30, cy - h * 0.05, s=w / 330, glow=False)
    st.el(cx - w * 0.42, cy + h * 0.10, cx + w * 0.42, cy + h * 0.30,
          (255, 176, 32, a))
    for i, col in enumerate(((255, 198, 26), (186, 150, 255), (255, 150, 70))):
        px = cx - w * 0.20 + i * w * 0.20
        py = cy + h * 0.13
        st.el(px - 15, py - 44, px + 15, py - 14, (255, 210, 175, a), OUTLINE, 2)
        st.rr(px - 17, py - 16, px + 17, py + 22, 8, col + (a,), OUTLINE, 2)
    st.text(cx, cy + h / 2 - 20, "KỶ NIỆM ĐỘNG CƠ", int(w * 0.095),
            (40, 60, 90, a))


def cloth_oil(st, cx, cy, w=240, t=0.0, stain=1.0):
    """Khan lau day vet dau den + bong anh mo."""
    wave = math.sin(t * 3.2) * 8
    st.poly([(cx - w / 2, cy - w * 0.30 + wave), (cx + w / 2, cy - w * 0.38),
             (cx + w * 0.42, cy + w * 0.34), (cx - w * 0.40, cy + w * 0.40 - wave)],
            (240, 244, 248, 255))
    for i in range(6):
        x = cx - w * 0.32 + (i * 53) % int(w * 0.64)
        y = cy - w * 0.16 + (i * 37) % int(w * 0.42)
        r = (26 + (i % 3) * 13) * stain
        st.el(x - r, y - r * 0.55, x + r, y + r * 0.55,
              (52, 44, 36, int(215 * stain)))
    st.line([(cx - w / 2, cy - w * 0.30 + wave), (cx + w / 2, cy - w * 0.38),
             (cx + w * 0.42, cy + w * 0.34), (cx - w * 0.40, cy + w * 0.40 - wave),
             (cx - w / 2, cy - w * 0.30 + wave)], OUTLINE, 4)


def shrink_rings(st, cx, cy, t, col=(120, 235, 255, 255)):
    for i in range(3):
        k = ((t * 1.1 + i / 3) % 1.0)
        r = 150 - k * 92
        a = int(220 * (1 - k * 0.55))
        st.arc(cx - r, cy - r * 1.25, cx + r, cy + r * 1.25, -70, 70,
               col[:3] + (a,), 7)
        st.arc(cx - r, cy - r * 1.25, cx + r, cy + r * 1.25, 110, 250,
               col[:3] + (a,), 7)


def speed_lines(st, cx, cy, t, direction=1, n=6):
    for i in range(n):
        y = cy - 90 + i * 36
        x = cx - direction * (120 + ((t * 420 + i * 97) % 190))
        st.line([(x, y), (x + direction * 76, y)], (255, 255, 255, 200), 7)


def bread(st, cx, cy, s=1.0):
    st.el(cx - 62 * s, cy - 40 * s, cx + 62 * s, cy + 34 * s,
          (244, 180, 92, 255), OUTLINE, 3)
    st.rr(cx - 52 * s, cy + 8 * s, cx + 52 * s, cy + 46 * s, 12 * s,
          (232, 156, 70, 255), OUTLINE, 3)
    for i in range(3):
        x = cx - 32 * s + i * 32 * s
        st.line([(x - 12 * s, cy - 26 * s), (x + 8 * s, cy - 6 * s)],
                (196, 120, 52, 255), 6)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 674, 1.03), (368, 666, 1.06))
CAM[5] = ((352, 692, 1.01), (368, 688, 1.04))
CAM[9] = ((360, 696, 1.02), (360, 700, 1.08))
CAM[12] = ((360, 690, 1.02), (360, 694, 1.08))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    kind = "xuong" if sn <= 2 or sn >= 13 else ("daymay" if 7 <= sn <= 9
                                                 else "dongco")
    st = Stage(_bg(kind))
    if kind != "xuong":
        gear(st, 118, 372, 66, t, direction=1)
        gear(st, 606, 348, 56, t, direction=-1)
        oil_waves(st, t)
        oil_bubbles(st, t, n=8, seed=sn)

    if sn == 1:
        # Cua thang may mini mo tren bugi, huong dan vien vay trong cabin
        st.scooter(196, gy + 54, length=300, wheel=0.6)
        door = seg(lt, 0.25, 1.15, "io")
        elevator_plug(st, 478, 1032, w=262, door=door, t=t, label=False)
        guide(st, 478, 856, 252, expr="cuoi", pose=talk(t, "wave_a", "wave_b"),
              blink=blink_at(t, 0.5), look=-0.7, flag=False)
        st.tu(150, gy - abs(math.sin(t * 7)) * 10, 438, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.95,
              leg=leg * 0.6)
        st.rr(360, 884, 596, 930, 16, (255, 252, 240, 248), RED, 3)
        st.text(478, 907, "THANG MÁY BUGI", 23, RED)
        st.sparkles(478, 620, t, n=7, rad=118)
        st.bubble(330, 540, "THANG MÁY TRÊN BUGI?!", 31, tail=(430, 620))
        st.badge(360, 462, "CỬA THANG MÁY MỞ KÌA!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Huong dan vien chi mu Tu, Tu thu nho dan buoc vao thang may
        elevator_plug(st, 540, 1032, w=238, door=1.0, t=t)
        guide(st, 156, gy, 436, expr="cuoi",
              pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.5),
              look=0.9)
        k = ease(clamp((lt - 1.2) / 6.4), "io")
        tu_x = lerp(352, 470, k)
        tu_h = lerp(438, 252, k)
        shrink_rings(st, tu_x, gy - tu_h * 0.52, t)
        st.tu(tu_x, gy - abs(math.sin(t * 6.4)) * 7, tu_h, expr="ngac",
              pose=talk(t, "point_up", "wide"), blink=blink_at(t), look=0.8,
              leg=leg)
        st.rr(238, 540, 566, 596, 24, (255, 252, 240, 248), TEAL, 3)
        st.text(402, 568, "MŨ XE VÀNG = VÉ VÀO XE", 24, (10, 90, 84, 255))
        st.badge(360, 462, "ĐỘI MŨ XE VÀNG, THU NHỎ VÀO XE!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Trong dong co rong nhu hang, piston len xuong nhu thang may
        piston(st, 572, 470, w=188, t=t, phase=0.4)
        elevator_plug(st, 128, 1018, w=150, door=1.0, t=t, label=False)
        st.person("na", 222, gy, 428, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(392, gy - abs(math.sin(t * 6)) * 8, 430, expr="ngac",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.8,
              leg=leg * 0.6)
        camera_prop(st, 306, 886 + bob, s=0.58,
                    flash=max(0.0, 1 - abs((lt % 3.0) - 1.4) * 3.2))
        st.sparkles(540, 560, t, n=6, rad=112)
        st.badge(360, 462, "THU NHỎ VÀO TRONG ĐỘNG CƠ!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Loi mon trong dong co, ho dau lap lanh, bugi sang nhu den
        piston(st, 128, 500, w=150, t=t, phase=1.6, travel=48)
        spark_plug(st, 604, 592, s=1.45, tilt=math.sin(t * 2.2) * 0.08)
        spark_rays(st, 604, 570, t, rad=96)
        walk_x = 300 + math.sin(t * 0.85) * 58
        st.tu(walk_x, gy - abs(math.sin(t * 7.5)) * 9, 440, expr="tit",
              pose=talk(t, "wide", "cheer"), blink=blink_at(t), look=0.8,
              leg=leg)
        st.person("na", 118, gy - 30, 312, expr="tit", pose="wave_a",
                  blink=blink_at(t, 0.3), look=0.8)
        st.person("bap", 628, gy - 26, 308, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=-0.8)
        st.sparkles(360, 980, t, n=8, rad=190, col=(255, 236, 150, 255))
        st.badge(360, 462, "DẦU LẤP LÁNH NHƯ HỒ NƯỚC!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap truot tren vet dau lao ngang khung, Tu duoi theo
        piston(st, 612, 486, w=148, t=t, phase=2.4, travel=46)
        # vet dau truot bong loang
        st.poly([(40, 1010), (680, 962), (700, 1036), (60, 1086)],
                (255, 190, 52, 215), None)
        for i in range(7):
            x = 90 + i * 92
            st.line([(x, 1018 - i * 6), (x + 58, 1012 - i * 6)],
                    (255, 246, 190, 230), 7)
        k = ((lt + 1.7) % 4.4) / 4.4
        slide_x = lerp(216, 604, ease(k, "io"))
        slide_y = gy - 6 - math.sin(k * math.pi) * 26
        speed_lines(st, slide_x, slide_y - 190, t, direction=1)
        st.person("bap", slide_x, slide_y, 424, expr="tit",
                  pose=talk(t, "wide", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9, leg=leg * 0.4)
        chase_x = max(112, slide_x - 264)
        st.tu(chase_x, gy - abs(math.sin(t * 8.2)) * 11, 432, expr="ngac",
              pose="push", blink=blink_at(t), look=0.95, leg=leg)
        oil_bubbles(st, t, n=6, seed=5, y_base=1030)
        st.badge(360, 462, "TRƯỢT DẦU NHƯ TRƯỢT BĂNG!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Truot theo doc dau xuong day may, huong dan vien phia tren canh bao
        st.poly([(30, 700), (690, 1010), (690, 1100), (30, 820)],
                (255, 178, 40, 225), None)
        for i in range(8):
            x = 70 + i * 80
            y = 742 + i * 38
            st.line([(x, y), (x + 54, y + 24)], (255, 246, 190, 225), 7)
        guide(st, 112, 792, 290, expr="lo", pose=talk(t, "wave_a", "point"),
              blink=blink_at(t, 0.5), look=0.9)
        k = ease(clamp(lt / 7.6), "io")
        bx = lerp(384, 592, k)
        by = lerp(872, 1032, k)
        speed_lines(st, bx, by - 200, t, direction=1, n=5)
        st.person("bap", bx, by, 404, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=0.9, leg=leg * 0.4)
        tx = lerp(178, 340, k)
        ty = lerp(812, 986, k)
        st.tu(tx, ty, 408, expr="lo", pose=talk(t, "wide", "plead"),
              blink=blink_at(t), look=0.9, leg=leg * 0.5)
        st.bubble(432, 548, "CẨN THẬN! ĐÁY MÁY ĐẤY!", 30, tail=(150, 650))
        st.badge(360, 462, "TRƯỢT XUỐNG ĐÁY MÁY RỒI!", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Day may toi om, dau ngap mat ca, doan bam vao nhau
        st.el(360 - 300, 520, 360 + 300, 1120, (120, 190, 230, 34))
        st.person("na", 196, gy, 428, expr="lo",
                  pose=talk(t, "hug", "plead"), blink=blink_at(t, 0.3),
                  look=0.8)
        st.tu(392, gy - 6, 434, expr="lo", pose=talk(t, "hug", "wide"),
              blink=blink_at(t), look=-0.6, leg=leg * 0.25)
        st.person("bap", 596, gy - 52, 330, expr="lo", pose="hug",
                  blink=blink_at(t, 0.6), look=-0.8)
        # dau ngap mat ca + bong bong cham
        st.rr(60, 1002, 660, 1076, 30, (214, 140, 28, 190), None)
        oil_waves(st, t, y0=1012, n=7, alpha=170)
        # mat sang mo trong toi (hai dom sang xa)
        for i, ex in enumerate((108, 150)):
            blink_eye = 0.25 + 0.75 * abs(math.sin(t * 1.4 + i))
            st.el(ex - 9, 596, ex + 9, 596 + 12 * blink_eye,
                  (255, 240, 170, 210))
        st.bubble(360, 548, "TỐI QUÁ, LẠC RỒI...", 32, tail=(300, 640))
        st.badge(360, 462, "ĐÁY MÁY TỐI OM, MẤT LỐI LÊN!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Tu soi den mu, thang do dau hien ra nhu thang dai vach sang
        dipstick(st, 512, 560, 1040, t=t, glow=True)
        # tia den tu mu Tu toi thang do
        flick = 0.82 + 0.18 * math.sin(t * 9)
        st.poly([(238, 640), (512, 560), (512, 1020), (268, 820)],
                (255, 240, 160, int(46 * flick)), None)
        st.tu(196, gy - abs(math.sin(t * 5.4)) * 6, 440, expr="ngac",
              pose=talk(t, "point_up", "point"), blink=blink_at(t), look=0.95,
              leg=leg * 0.5)
        st.sparkles(512, 760, t, n=8, rad=118)
        st.person("na", 318, gy - 30, 322, expr="ngac", pose="point",
                  blink=blink_at(t, 0.3), look=0.9)
        st.rr(448, 861, 576, 901, 14, (255, 252, 240, 248), RED, 3)
        st.text(512, 881, "MỨC DẦU", 23, RED)
        st.badge(360, 462, "THANG ĐO DẦU LÀ LỐI LÊN!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Leo tung vach chia tren que tham dau, dau dinh giay
        dipstick(st, 386, 516, 1052, t=t, glow=True, labels=False)
        climb = math.sin(t * 2.6) * 14
        st.person("bap", 232, 902 + climb, 372, expr="tit",
                  pose=talk(t, "point_up", "cheer"), blink=blink_at(t, 0.6),
                  look=0.9, leg=leg)
        st.tu(544, 792 - climb, 396, expr="tit",
              pose=talk(t, "cheer", "point_up"), blink=blink_at(t), look=-0.7,
              leg=-leg)
        st.person("na", 150, gy - 18, 330, expr="cuoi", pose="wave_a",
                  blink=blink_at(t, 0.3), look=0.9)
        # giot dau dinh giay roi
        for i, (dx, dy) in enumerate(((232, 918), (544, 808))):
            ph = (t * 1.1 + i * 0.5) % 1.0
            st.el(dx - 9, dy + ph * 72 - 12, dx + 9, dy + ph * 72 + 12,
                  (255, 190, 60, int(230 * (1 - ph * 0.4))))
        st.badge(360, 462, "MỖI VẠCH LÀ MỘT BẬC THANG!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Len mat may, bugi sang ruc, huong dan vien cho o thang may
        elevator_plug(st, 580, 1032, w=212, door=1.0, t=t, label=False)
        guide(st, 580, 876, 230, expr="tit", pose=talk(t, "wave_a", "cheer"),
              blink=blink_at(t, 0.5), look=-0.8, flag=False)
        dipstick(st, 452, 620, 1046, t=t, glow=False, labels=False)
        st.person("na", 140, gy - abs(math.sin(t * 6.8)) * 9, 430, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.95, leg=leg * 0.6)
        st.tu(324, gy - abs(math.sin(t * 6.2)) * 8, 432, expr="tit",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.85,
              leg=leg * 0.6)
        st.rr(486, 890, 674, 934, 15, (255, 252, 240, 248), RED, 3)
        st.text(580, 912, "THANG MÁY BUGI", 23, RED)
        st.sparkles(580, 600, t, n=8, rad=116)
        st.badge(360, 462, "LÊN TỚI NƠI, BUGI SÁNG KÌA!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Huong dan vien vo tay, doan tao dang chup anh canh bugi
        spark_plug(st, 622, 606, s=1.4, tilt=math.sin(t * 2) * 0.07)
        spark_rays(st, 622, 584, t, rad=92)
        guide(st, 140, gy, 432, expr="tit",
              pose=talk(t, "cheer", "wave_a"), blink=blink_at(t, 0.5),
              look=0.9)
        st.tu(368, gy - abs(math.sin(t * 6.6)) * 9, 436, expr="tit",
              pose=talk(t, "cheer", "wide"), blink=blink_at(t), look=0.5,
              leg=leg * 0.5)
        st.person("na", 516, gy - 58, 330, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.6)
        camera_prop(st, 368, 896 + bob, s=0.78,
                    flash=max(0.0, 1 - abs((lt % 2.8) - 1.2) * 3.4))
        st.badge(360, 462, "ĐOÀN GIỎI LẮM, TỰ LÊN ĐƯỢC!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # May anh tach tach, anh ky niem hien ra canh piston
        piston(st, 132, 512, w=146, t=t, phase=0.9, travel=44)
        st.tu(300, gy - abs(math.sin(t * 6)) * 8, 434, expr="tit",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.8,
              leg=leg * 0.5)
        st.person("na", 548, gy - 44, 336, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.5)
        st.person("bap", 644, gy - 150, 262, expr="tit", pose="wide",
                  blink=blink_at(t, 0.6), look=-0.7)
        pop = seg(lt, 1.0, 1.9, "back")
        if pop > 0.03:
            photo_print(st, 416, 620 + bob - (1 - pop) * 60, w=236 * pop, t=t)
        camera_prop(st, 190, 916 + bob, s=0.92,
                    flash=max(0.0, 1 - abs((lt % 2.4) - 0.9) * 3.6))
        st.sparkles(416, 620, t, n=7, rad=136)
        st.badge(360, 462, "ẢNH KỶ NIỆM QUÝ NHẤT CHUYẾN ĐI!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Vao thang may bugi, lon dan tro lai; Bap nho banh mi
        elevator_plug(st, 542, 1032, w=232, door=seg(lt, 5.6, 7.4, "io")
                      if lt > 5.6 else 1.0, t=t, label=False)
        k = ease(clamp((lt - 0.8) / 6.8), "io")
        bap_h = lerp(268, 430, k)
        tu_h = lerp(282, 438, k)
        shrink_rings(st, 330, gy - 210, t, col=(255, 220, 120, 255))
        st.person("bap", 168, gy - abs(math.sin(t * 6.4)) * 8, bap_h,
                  expr="tit", pose=talk(t, "eat", "cheer"),
                  blink=blink_at(t, 0.6), look=0.7, leg=leg * 0.5)
        st.tu(338, gy - abs(math.sin(t * 6)) * 8, tu_h, expr="tit",
              pose=talk(t, "cheer", "wave_a"), blink=blink_at(t), look=0.6,
              leg=leg * 0.5)
        # bong nghi banh mi cua Bap
        st.el(96, 512, 268, 626, (255, 255, 255, 242), OUTLINE, 3)
        st.el(232, 612, 262, 642, (255, 255, 255, 242), OUTLINE, 2)
        bread(st, 182, 566, s=0.92)
        st.heart(182, 514 - abs(math.sin(t * 3.6)) * 10, 17)
        st.rr(446, 896, 638, 940, 15, (255, 252, 240, 248), RED, 3)
        st.text(542, 918, "THANG MÁY BUGI", 23, RED)
        st.badge(360, 462, "LỚN TRỞ LẠI, RA NGOÀI THÔI!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Canh xe that, bac tho dang kiem tra dau bang que tham
        st.scooter(462, gy + 52, length=340, wheel=0.6)
        dipstick(st, 580, 600, 952, t=t, glow=False, labels=False)
        mechanic(st, 640, gy - 92, 330, expr="cuoi", pose="hold",
                 blink=blink_at(t, 0.5), look=-0.8)
        st.person("na", 122, gy, 432, expr="tit",
                  pose=talk(t, "point", "cheer"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(292, gy - abs(math.sin(t * 6)) * 7, 434, expr="tit",
              pose=talk(t, "cheer", "wide"), blink=blink_at(t), look=0.7,
              leg=leg * 0.5)
        st.sparkles(430, 800, t, n=6, rad=150)
        st.badge(360, 462, "RA NGOÀI RỒI, XE NGUYÊN VẸN!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Bac tho rut que tham, lau bang khan; doan giat minh
        st.scooter(250, gy + 58, length=320, wheel=0.6)
        mechanic(st, 540, gy, 442, expr="cuoi",
                 pose=talk(t, "hold", "point"), blink=blink_at(t, 0.5),
                 look=-0.8)
        # que tham + khan lau dong qua lai truoc mat bac
        wipe = math.sin(t * 4.6) * 34
        dipstick(st, 408, 612, 930, t=t, glow=False, labels=False)
        cloth_oil(st, 452 + wipe, 742, w=190, t=t, stain=0.55)
        st.tu(132, gy - abs(math.sin(t * 7)) * 8, 430, expr="ngac",
              pose=talk(t, "wide", "point"), blink=blink_at(t), look=0.95,
              leg=leg * 0.6)
        st.person("na", 238, gy - 150, 282, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.3), look=0.9)
        st.badge(360, 462, "BÁC LAU QUE THĂM DẦU...", 38, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Tu chay toi, que da lau sach, khan day vet dau den
        st.scooter(150, gy + 62, length=250, wheel=0.6)
        mechanic(st, 586, gy, 440, expr="ngac", pose="wide",
                 blink=blink_at(t, 0.5), look=-0.9)
        dipstick(st, 508, 596, 928, t=t, glow=False, oil_to=0.96,
                 labels=False)
        cloth_oil(st, 424, 760 + bob, w=208, t=t, stain=1.0)
        run_x = lerp(120, 268, ease(clamp(lt / 5.2), "io"))
        speed_lines(st, run_x, gy - 220, t, direction=1, n=5)
        st.tu(run_x, gy - abs(math.sin(t * 8.6)) * 12, 438, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.95,
              leg=leg)
        st.bubble(300, 540, "BÁC ƠI KHOAN!", 36, tail=(262, 640))
        st.badge(360, 462, "ẢNH KỶ NIỆM Ở TRÊN QUE ĐÓ!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Ca doan nhin khan lau dau, anh chi con trong tri nho
        mechanic(st, 616, gy - 84, 332, expr="lo", pose="plead",
                 blink=blink_at(t, 0.5), look=-0.8)
        cloth_oil(st, 540, 846 + bob, w=240, t=t, stain=1.0)
        fade = clamp(lt / 6.5)
        photo_print(st, 502, 612 - fade * 36, w=232, t=t, fade=fade)
        st.person("bap", 148, gy, 432, expr="lo",
                  pose=talk(t, "plead", "hug"), blink=blink_at(t, 0.6),
                  look=0.85)
        st.tu(322, gy - 40, 386, expr="lo", pose="hug",
              blink=blink_at(t), look=0.8)
        st.badge(360, 462, "ẢNH BỊ LAU SẠCH MẤT RỒI...", 37, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Cuoi tiec nuoi, Tu hua chup may that, xe keu bip
        st.scooter(592, gy + 54, length=252, wheel=t * 1.4)
        if (lt % 2.2) < 0.9:
            st.rings(592, 820, t, col=(255, 198, 26, 255), n=3, r0=58)
            st.text(592, 706, "BÍP!", 34, RED, stroke=2)
        st.tu(238, gy - abs(math.sin(t * 6.4)) * 9, 440, expr="tit",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.85,
              leg=leg * 0.6)
        st.person("na", 432, gy, 430, expr="tit",
                  pose=talk(t, "cheer", "wave_a"), blink=blink_at(t, 0.3),
                  look=-0.5)
        st.person("bap", 102, gy - 140, 292, expr="tit", pose="eat",
                  blink=blink_at(t, 0.6), look=0.8)
        camera_prop(st, 356, 928 + bob, s=0.76,
                    flash=max(0.0, 1 - abs((lt % 3.0) - 1.5) * 3.2))
        st.heart(360, 612 - abs(math.sin(t * 3.4)) * 18, 26)
        st.badge(360, 462, "LẦN SAU CHỤP BẰNG MÁY THẬT!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.2:
            st.badge(360, 542, "XE CỘ HOẠT HÌNH • XE49", 34, RED,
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
    txt = "XE49 • TOUR BÊN TRONG ĐỘNG CƠ"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(10, 44, 56, 225), outline=(255, 214, 64, 255),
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
                        fill=(10, 30, 40, 228), outline=(255, 255, 255, 90),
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
    rng = np.random.default_rng(49)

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

    def bubble(t0, count=6, gain=0.12, pan=0.0):
        """Dau soi bong bong tram (khong phai beep thoai)."""
        for i in range(count):
            f = 140 + (i % 4) * 42
            add(tone(f, f * 1.9, 0.16, gain, "sine", decay=0.09),
                t0 + i * 0.36, pan=pan)
            add(noise(0.10, gain * 0.4, lp=18, decay=0.06), t0 + i * 0.36,
                pan=pan)

    def ding(t0, gain=0.13, pan=0.0):
        """Thang may ding hai not."""
        add(tone(1319, 1319, 0.42, gain, "pluck", decay=0.30), t0, pan=pan)
        add(tone(1760, 1760, 0.5, gain * 0.9, "pluck", decay=0.36),
            t0 + 0.22, pan=pan)

    def pop(t0, gain=0.19, pan=0.0):
        add(tone(560, 180, 0.15, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.08, gain * 0.35, lp=14, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.10, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.36, gain, "pluck", decay=0.22), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.10):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.38, gain, "pluck", decay=0.24), t0 + i * gap)

    def cheer(t0, count=6, gain=0.10):
        for i in range(count):
            add(tone(659 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def whoosh(t0, dur=1.6, gain=0.15, pan=0.0, down=False):
        add(noise(dur, gain, sweep=(5, 28) if down else (28, 5),
                  decay=dur * 0.7), t0, pan=pan)

    def shrink_sfx(t0, gain=0.13, grow=False):
        f0, f1 = (320, 1250) if grow else (1250, 320)
        add(tone(f0, f1, 1.1, gain, "sine", decay=0.8), t0)
        arp(t0 + 0.15, [988, 784, 659] if not grow else [659, 784, 988],
            0.16, 0.08)

    def piston_thump(t0, count=4, gain=0.13, pan=0.3):
        for i in range(count):
            add(tone(96, 58, 0.30, gain, "square", decay=0.20),
                t0 + i * 1.65, pan=pan)
            add(noise(0.12, gain * 0.5, lp=16, decay=0.07), t0 + i * 1.65,
                pan=pan)

    def slide(t0, dur=2.6, gain=0.14, pan=0.0):
        add(noise(dur, gain, sweep=(22, 7), decay=dur * 0.75), t0, pan=pan)
        add(tone(880, 1560, dur * 0.8, gain * 0.35, "sine", decay=dur * 0.6),
            t0 + 0.15, pan=pan)

    def splash(t0, gain=0.15, pan=0.0):
        add(noise(0.9, gain, sweep=(6, 24), decay=0.6), t0, pan=pan)
        for i in range(5):
            add(tone(430 + i * 70, 250, 0.14, gain * 0.5, "sine", decay=0.08),
                t0 + 0.12 + i * 0.18, pan=pan - 0.3 + i * 0.15)

    def shutter(t0, gain=0.15, pan=0.0):
        for i, dt in enumerate((0.0, 0.14)):
            add(noise(0.05, gain, lp=4, decay=0.03), t0 + dt, pan=pan)
            add(tone(2100, 1500, 0.06, gain * 0.5, "pluck", decay=0.04),
                t0 + dt, pan=pan)

    def climb_ticks(t0, count=8, gain=0.10):
        for i in range(count):
            add(tone(740 + i * 90, 740 + i * 90, 0.16, gain, "pluck",
                     decay=0.11), t0 + i * 0.82, pan=-0.3 + (i % 3) * 0.3)
            add(noise(0.07, gain * 0.5, lp=12, decay=0.05), t0 + i * 0.82)

    def wipe(t0, count=5, gain=0.11, pan=0.3):
        for i in range(count):
            add(noise(0.42, gain, sweep=(9, 20) if i % 2 else (20, 9),
                      decay=0.3), t0 + i * 0.62, pan=pan)

    def horn(t0, gain=0.13, pan=0.35):
        """Coi xe bip (tieng xe, khong phai gia thoai)."""
        add(tone(880, 880, 0.22, gain, "square"), t0, pan=pan)
        add(tone(880, 880, 0.30, gain, "square"), t0 + 0.34, pan=pan)

    def engine(t0, dur=3.0, gain=0.11, pan=0.0):
        for i, (f0, f1) in enumerate([(78, 132), (104, 168), (122, 188),
                                      (138, 100)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4, pan=pan)
            add(noise(dur / 4, gain * 0.35, lp=20), t0 + i * dur / 4, pan=pan)

    # ---------- nhac nen ke thua NHAC-049 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-049*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (22, 0.94), (40, 0.97), (58, 0.92),
                     (76, 1.0), (94, 0.97), (112, 0.96), (130, 0.95),
                     (148, 1.0), (157, 0.9)]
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
            tcur += 2.0
            bi += 1

    # ---------- nen dong co tram + dau soi (manh trong dong co 13-103s)
    tt = np.arange(n) / SR
    hum_keys = [(0, 0.35), (13, 1.0), (49, 0.8), (76, 1.0), (103, 0.45),
                (157, 0.35)]
    h_env = np.array([track(float(x), hum_keys) for x in tt[::441]])
    h_env = np.interp(tt, tt[::441], h_env)
    pulse = 0.72 + 0.28 * np.sin(2 * np.pi * 1.9 * tt) ** 2
    hum = (np.sin(2 * np.pi * 55 * tt) * 0.030
           + np.sin(2 * np.pi * 82.5 * tt) * 0.018) * h_env * pulse
    mix[:, 0] += hum
    mix[:, 1] += hum * 0.92
    swell = 0.74 + 0.26 * np.sin(2 * np.pi * tt / 5.3) ** 2
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(30) / 30, mode="same") * math.sqrt(30)
        mix[:, ch] += lp * 0.030 * h_env * swell

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-193*.wav", 0.3, 0.9)      # mo man thang may bugi
    asset_at("assets/sfx/SFX-194*.wav", 3.4, 0.85)     # luat thu nho
    asset_at("assets/sfx/SFX-195*.wav", 40.4, 0.85)    # rac roi truot xuong day
    asset_at("assets/nhac-chuyen/NCH-015*.wav", 76.4, 0.55)  # sting len toi noi
    asset_at("assets/sfx/SFX-196*.wav", 148.4, 0.9)    # chot anh bi lau

    # ---------- SFX synth theo canh
    ding(0.5, 0.14, pan=0.3)                           # 1 cua thang may mo
    pop(1.3, 0.17, pan=0.3)
    ting(2.0, 0.11, 1760)
    shrink_sfx(4.6, 0.13)                              # 2 thu nho vao xe
    ding(8.6, 0.12, pan=0.35)
    whoosh(10.4, 1.8, 0.13, down=True)
    piston_thump(13.5, 5, 0.13, pan=0.35)              # 3 piston khong lo
    bubble(14.4, 7, 0.11)
    shutter(16.8, 0.14, pan=-0.2)
    arp(19.4, [659, 784, 988], 0.14, 0.09)
    bubble(22.5, 8, 0.12)                              # 4 ho dau lap lanh
    ting(25.4, 0.11, 2093)
    piston_thump(26.4, 3, 0.10, pan=-0.4)
    arp(28.4, [880, 1109, 1319], 0.13, 0.10)
    slide(31.5, 3.2, 0.15, pan=-0.2)                   # 5 Bap truot dau
    splash(34.6, 0.14)
    slide(35.8, 2.8, 0.13, pan=0.25)
    cheer(38.2, 5, 0.10)
    slide(40.5, 4.2, 0.15, pan=0.2)                    # 6 truot xuong day may
    whoosh(43.4, 2.4, 0.14, down=True)
    splash(46.8, 0.16)
    bubble(49.5, 6, 0.10)                              # 7 day may toi
    piston_thump(51.4, 3, 0.08, pan=-0.3)
    arp(55.4, [392, 330, 262], 0.2, 0.09)
    ting(58.5, 0.12, 1568, pan=0.35)                   # 8 den mu tim thang do
    arp(59.4, [659, 880, 1175], 0.15, 0.10)
    bubble(62.4, 6, 0.11, pan=0.3)
    climb_ticks(67.5, 9, 0.10)                         # 9 leo vach chia
    bubble(70.4, 5, 0.10)
    ding(76.5, 0.14, pan=0.35)                         # 10 len mat may
    cheer(78.4, 6, 0.11)
    piston_thump(81.4, 3, 0.10, pan=0.3)
    cheer(85.5, 6, 0.11)                               # 11 vo tay chup anh
    shutter(88.2, 0.15)
    shutter(90.8, 0.14, pan=0.2)
    arp(91.8, [784, 988, 1175], 0.13, 0.10)
    shutter(94.6, 0.16, pan=-0.3)                      # 12 anh ky niem
    pop(96.4, 0.17)
    shutter(98.6, 0.15, pan=-0.3)
    arp(100.4, [659, 784, 988, 1319], 0.13, 0.10)
    ding(103.5, 0.13, pan=0.3)                         # 13 thang may ra ngoai
    shrink_sfx(105.4, 0.13, grow=True)
    pop(109.4, 0.16)
    engine(112.5, 3.2, 0.11, pan=0.3)                  # 14 xe nguyen ven
    ting(116.4, 0.11, 1760, pan=0.3)
    arp(118.4, [659, 784, 988], 0.14, 0.09)
    wipe(121.5, 6, 0.12, pan=0.35)                     # 15 bac lau que tham
    ting(125.4, 0.09, 1319, pan=0.3)
    whoosh(130.5, 1.6, 0.14, pan=-0.3)                 # 16 Tu chay toi
    wipe(132.4, 4, 0.11, pan=0.3)
    pop(136.4, 0.15)
    arp(139.5, [659, 523, 392], 0.22, 0.09)            # 17 anh bi lau mat
    bubble(142.4, 4, 0.08)
    ting(145.4, 0.09, 1047)
    horn(148.6, 0.13, pan=0.35)                        # 18 xe keu bip
    shutter(151.4, 0.14)
    cheer(152.4, 6, 0.11)
    arp(154.6, [659, 784, 988, 1175, 1319], 0.12, 0.12)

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
    st = Stage(_bg("dongco"))
    gear(st, 118, 372, 66, 1.6, direction=1)
    gear(st, 606, 348, 56, 1.6, direction=-1)
    oil_waves(st, 1.6)
    oil_bubbles(st, 1.6, n=8, seed=49)
    piston(st, 596, 560, w=168, t=1.6, phase=0.4, travel=52)
    elevator_plug(st, 478, 1052, w=292, door=1.0, t=1.6, label=False)
    guide(st, 478, 884, 262, expr="tit", pose="wave_a", blink=0, look=-0.7,
          flag=False)
    st.tu(138, 1110, 492, expr="ngac", pose="cheer", blink=0, look=0.8)
    st.rr(350, 896, 606, 944, 16, (255, 252, 240, 248), RED, 3)
    st.text(478, 920, "THANG MÁY BUGI", 24, RED)
    st.sparkles(478, 700, 1.6, n=8, rad=150)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(10, 44, 56, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("TOUR BÊN TRONG", (255, 214, 64)),
                                    ("ĐỘNG CƠ", (255, 255, 255)),
                                    ("THU NHỎ!", (140, 255, 220)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(10, 44, 56))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE49", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "THANG MÁY TRÊN BUGI?!"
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
    src = os.path.join(ROOT, "seo", "XE49.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE49"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE49.mp4", "srt": "XE49.srt",
                    "thumbnail": "XE49.jpg", "seo_json": "XE49-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE49.json",
                    "engine": "engine/render_xe49.py"}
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
    sheet = Image.new("RGB", (cols * pw, rows * (ph + 34)), (16, 44, 56))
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
