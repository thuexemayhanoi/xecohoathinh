"""Render tron tap XE46 "Khach san gap vua cop xe" (172s, 18 canh,
kich-ban/XE46.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE40).
Gag: do luu niem thu nho mang theo ca noi ban no: khan -> khach san
mini bat ra giua san nha tro, tui Bap -> thap ngam canh chen cua,
cop xe -> quan ca phe + cho mini; goi lai theo hoa don tra san;
cuoi tap chu nha tro tang nam cham hinh Trai Dat, ca doan chay.
Am thanh: NHAC-046 loop + SFX synth (bat ra rum, co lai, goi khan,
may anh, quet san, khoa cop, leng keng, buoc chay) + SFX ke thua
xe46 (181..184). GIONG THOAI: HOLD cho TTS (khong beep gia thoai).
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

# Chu nha tro: toc bac, ao xanh reu (khung "tho" cua chars.py)
chars.DESIGNS["tho"] = dict(top=(58, 142, 92, 255),
                            top_sh=(40, 112, 70, 255),
                            pants=(96, 74, 54, 255), shoe=(60, 44, 32, 255),
                            hair="grey", chubby=1.08,
                            skin=(248, 190, 150, 255))
chars.DESIGNS["khach2"] = dict(top=(255, 110, 160, 255),
                               top_sh=(232, 84, 136, 255),
                               pants=(70, 90, 160, 255),
                               shoe=(255, 255, 255, 255), hair="ponytail",
                               chubby=0.95, skin=(255, 214, 182, 255))
chars.DESIGNS["khach3"] = dict(top=(64, 150, 230, 255),
                               top_sh=(44, 118, 196, 255),
                               pants=(52, 64, 84, 255),
                               shoe=(240, 240, 240, 255), hair="tuft_small",
                               chubby=1.05, skin=(255, 201, 163, 255))
chars.DESIGNS["letan"] = dict(top=(214, 48, 64, 255),
                              top_sh=(176, 34, 50, 255),
                              pants=(48, 48, 66, 255),
                              shoe=(40, 36, 40, 255), hair="ponytail",
                              chubby=0.88, skin=(255, 214, 182, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE46.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ nhà trọ": (140, 230, 170)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
PINK = (255, 130, 170, 255)
SKY_T, SKY_B = (92, 184, 240), (206, 240, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _sky(d):
    for y in range(0, int(1280 * S), 4):
        k = y / (1280 * S)
        col = tuple(int(lerp(SKY_T[i], SKY_B[i], k)) for i in range(3))
        d.rectangle([0, y, W, y + 4], fill=col + (255,))


def _tree(st, x, gy, h=330):
    st.rr(x - 13, gy - h * 0.42, x + 13, gy, 8, (116, 78, 46, 255),
          OUTLINE, 3)
    for (dx, dy, r) in [(0, -h * 0.78, h * 0.30), (-h * 0.20, -h * 0.58,
                        h * 0.23), (h * 0.20, -h * 0.58, h * 0.23)]:
        st.el(x + dx - r, gy + dy - r * 0.82, x + dx + r,
              gy + dy + r * 0.82, (52, 168, 84, 255), OUTLINE, 3)
    for i in range(5):
        fx, fy = x - h * 0.2 + (i * 47) % int(h * 0.42), \
            gy - h * 0.86 + (i * 61) % int(h * 0.36)
        st.el(fx - 8, fy - 8, fx + 8, fy + 8, (255, 120, 110, 255),
              OUTLINE, 2)


def _bg(kind="san"):
    key = ("bg46", kind)

    def make():
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        st = Stage(img)
        d = st.d
        if kind == "phong":
            st.rr(-10, -10, 730, 1050, 0, (255, 226, 188, 255))
            for i in range(7):  # giay dan tuong soc nhe
                st.rr(30 + i * 104, 0, 62 + i * 104, 1050, 0,
                      (255, 214, 164, 255))
            # cua so lon nhin ra san
            st.rr(196, 300, 524, 660, 18, (170, 226, 252, 255), OUTLINE, 5)
            st.el(438, 336, 500, 398, (255, 224, 92, 255), OUTLINE, 3)
            st.poly([(196, 660), (320, 520), (430, 660)], (110, 200, 130, 255))
            st.poly([(340, 660), (470, 540), (524, 660)], (84, 178, 110, 255))
            st.line([(360, 300), (360, 660)], OUTLINE, 5)
            st.line([(196, 480), (524, 480)], OUTLINE, 5)
            for sx in (176, 516):  # rem
                st.poly([(sx, 282), (sx + 56, 282), (sx + 40, 690),
                         (sx + 8, 690)], (232, 92, 110, 255), OUTLINE)
            # tranh treo + dong ho
            st.rr(52, 356, 168, 486, 12, (255, 252, 240, 255), OUTLINE, 4)
            st.poly([(64, 470), (110, 398), (156, 470)], (92, 184, 240, 255))
            st.el(128, 378, 152, 402, GOLD, OUTLINE, 2)
            st.el(566, 356, 662, 452, CREAM, OUTLINE, 4)
            st.line([(614, 404), (614, 372)], INK, 6)
            st.line([(614, 404), (640, 418)], RED, 6)
            # ban nho + binh hoa
            st.rr(64, 880, 240, 912, 10, (146, 96, 62, 255), OUTLINE, 3)
            st.line([(92, 912), (92, 1050)], (116, 74, 46, 255), 11)
            st.line([(212, 912), (212, 1050)], (116, 74, 46, 255), 11)
            st.poly([(132, 880), (172, 880), (162, 820), (142, 820)],
                    TEAL, OUTLINE)
            for i, col in enumerate((PINK, GOLD, RED)):
                st.el(124 + i * 26, 776 - (i % 2) * 16, 150 + i * 26,
                      802 - (i % 2) * 16, col, OUTLINE, 2)
            # san go + tham
            st.rr(-10, 1050, 730, 1290, 0, (186, 132, 84, 255))
            for i in range(6):
                st.line([(0, 1092 + i * 40), (720, 1092 + i * 40)],
                        (156, 106, 64, 255), 5)
            st.el(150, 1066, 570, 1166, (232, 120, 130, 255), OUTLINE, 3)
            st.el(206, 1086, 514, 1148, (255, 190, 170, 255))
            return st.img
        _sky(d)
        st.el(584, 52, 686, 154, (255, 224, 92, 255), OUTLINE, 4)
        for i in range(8):
            a = i / 8 * 2 * math.pi
            st.line([(635 + math.cos(a) * 62, 103 + math.sin(a) * 62),
                     (635 + math.cos(a) * 80, 103 + math.sin(a) * 80)],
                    GOLD, 7)
        if kind == "cong":
            _tree(st, 58, 1050, 430)
            _tree(st, 668, 1050, 470)
            # hang rao + cong
            for x in range(16, 720, 56):
                if 250 < x < 470:
                    continue
                st.rr(x, 760, x + 22, 1050, 8, (250, 248, 240, 255),
                      OUTLINE, 3)
            st.line([(0, 830), (258, 830)], OUTLINE, 6)
            st.line([(462, 830), (720, 830)], OUTLINE, 6)
            st.line([(0, 960), (258, 960)], OUTLINE, 6)
            st.line([(462, 960), (720, 960)], OUTLINE, 6)
            for px in (232, 452):  # tru cong
                st.rr(px, 640, px + 44, 1050, 10, (232, 120, 84, 255),
                      OUTLINE, 4)
                st.el(px - 6, 596, px + 50, 652, GOLD, OUTLINE, 3)
            st.rr(214, 520, 506, 596, 24, TEAL, OUTLINE, 4)
            st.text(360, 559, "NHÀ TRỌ", 46, (255, 255, 255, 255), stroke=2)
            st.rr(-10, 1050, 730, 1290, 0, (168, 174, 182, 255))
            st.poly([(268, 1050), (452, 1050), (560, 1290), (160, 1290)],
                    (196, 200, 206, 255))
            for i in range(4):
                st.rr(344, 1080 + i * 54, 376, 1110 + i * 54, 6,
                      (255, 240, 180, 255))
            return st.img
        # san nha tro: mat tien nha tro phia sau
        st.rr(24, 452, 696, 1050, 14, (255, 238, 206, 255), OUTLINE, 4)
        st.poly([(-6, 470), (360, 330), (726, 470), (650, 470),
                 (360, 392), (70, 470)], (198, 84, 60, 255), OUTLINE)
        for i in range(9):  # ngoi mai
            st.line([(70 + i * 72, 452), (112 + i * 72, 404)],
                    (168, 64, 46, 255), 5)
        st.rr(238, 486, 482, 556, 20, TEAL, OUTLINE, 4)
        st.text(360, 522, "NHÀ TRỌ", 44, (255, 255, 255, 255), stroke=2)
        for wx in (64, 500):  # cua so
            st.rr(wx, 596, wx + 156, 756, 12, (170, 226, 252, 255),
                  OUTLINE, 4)
            st.line([(wx + 78, 596), (wx + 78, 756)], OUTLINE, 4)
            st.line([(wx, 676), (wx + 156, 676)], OUTLINE, 4)
            st.rr(wx - 8, 756, wx + 164, 786, 8, (232, 120, 130, 255),
                  OUTLINE, 3)
            for i in range(4):
                st.el(wx + 16 + i * 38, 758, wx + 40 + i * 38, 782,
                      (255, 110, 150, 255) if i % 2 else GOLD, OUTLINE, 2)
        for dx in (92, 536):  # cua phong hai ben
            st.rr(dx, 800, dx + 118, 1050, 12, (146, 96, 62, 255),
                  OUTLINE, 4)
            st.rr(dx + 16, 824, dx + 102, 920, 8, (170, 226, 252, 255),
                  OUTLINE, 3)
            st.el(dx + 92, 946, dx + 110, 964, GOLD, OUTLINE, 2)
        st.rr(306, 806, 414, 1050, 12, (116, 74, 46, 255), OUTLINE, 4)
        st.el(386, 934, 404, 952, GOLD, OUTLINE, 2)
        _tree(st, 36, 1050, 360)
        _tree(st, 690, 1050, 390)
        # san gach
        st.rr(-10, 1050, 730, 1290, 0, (222, 196, 160, 255))
        for i in range(5):
            st.line([(0, 1096 + i * 46), (720, 1096 + i * 46)],
                    (196, 168, 128, 255), 5)
        for i in range(7):
            st.line([(i * 116, 1050), (i * 116 - 30, 1290)],
                    (196, 168, 128, 255), 5)
        return st.img

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def mini_hotel(st, cx, gy, w=300, h=520, t=0.0, door_open=0.0,
               sign=True):
    """Khach san thu nho: mai do, bien KHACH SAN, cua so sang, cua mo."""
    st.shadow(cx, gy, w * 1.12)
    x0, x1, y1 = cx - w / 2, cx + w / 2, gy
    y0 = gy - h
    st.rr(x0, y0 + h * 0.16, x1, y1, 14, (255, 244, 214, 255), OUTLINE, 4)
    st.rr(x0, y0 + h * 0.16, x0 + w * 0.16, y1, 10, (255, 222, 170, 255))
    st.poly([(x0 - w * 0.07, y0 + h * 0.20), (cx, y0 - h * 0.02),
             (x1 + w * 0.07, y0 + h * 0.20), (x1 - w * 0.06, y0 + h * 0.20),
             (cx, y0 + h * 0.07), (x0 + w * 0.06, y0 + h * 0.20)],
            (214, 64, 64, 255), OUTLINE)
    st.line([(cx, y0 - h * 0.02), (cx, y0 - h * 0.13)], OUTLINE, 5)
    fw = math.sin(t * 6) * w * 0.02
    st.poly([(cx, y0 - h * 0.13), (cx + w * 0.20 + fw, y0 - h * 0.09),
             (cx, y0 - h * 0.05)], GOLD, OUTLINE)
    if sign:
        st.rr(cx - w * 0.42, y0 + h * 0.20, cx + w * 0.42,
              y0 + h * 0.20 + max(34, h * 0.11), 16, RED, OUTLINE, 3)
        st.text(cx, y0 + h * 0.255 + max(0, h * 0.11 - 34) / 2, "KHÁCH SẠN",
                max(24, int(w * 0.145)), (255, 255, 255, 255))
        for i in range(3):
            st.star(cx - w * 0.24 + i * w * 0.24, y0 + h * 0.365,
                    max(10, w * 0.045), GOLD)
    rows = 2 if h > 300 else 1
    for r in range(rows):
        wy = y0 + h * (0.42 + r * 0.20)
        for c in range(3):
            wx = cx - w * 0.36 + c * w * 0.27
            lit = (r * 3 + c + int(t * 0.7)) % 3 != 0
            st.rr(wx, wy, wx + w * 0.19, wy + h * 0.13, 8,
                  (255, 220, 130, 255) if lit else (170, 226, 252, 255),
                  OUTLINE, 3)
            st.line([(wx + w * 0.095, wy), (wx + w * 0.095, wy + h * 0.13)],
                    OUTLINE, 3)
    # cua chinh + mai hien
    dw, dh = w * 0.34, h * 0.24
    st.poly([(cx - dw * 0.72, y1 - dh - h * 0.045),
             (cx + dw * 0.72, y1 - dh - h * 0.045),
             (cx + dw * 0.56, y1 - dh + h * 0.01),
             (cx - dw * 0.56, y1 - dh + h * 0.01)], TEAL, OUTLINE)
    st.rr(cx - dw / 2, y1 - dh, cx + dw / 2, y1, 10, (92, 58, 40, 255),
          OUTLINE, 4)
    if door_open > 0.03:
        ow = dw / 2 * door_open
        st.rr(cx - dw / 2, y1 - dh, cx - dw / 2 + ow, y1, 8,
              (255, 236, 180, 255))
        st.rr(cx + dw / 2 - ow, y1 - dh, cx + dw / 2, y1, 8,
              (255, 236, 180, 255))
        st.line([(cx, y1 - dh), (cx, y1)], OUTLINE, 4)
    else:
        st.line([(cx, y1 - dh), (cx, y1)], OUTLINE, 4)
        st.el(cx - 16, y1 - dh * 0.52, cx - 2, y1 - dh * 0.52 + 14, GOLD,
              OUTLINE, 2)
        st.el(cx + 2, y1 - dh * 0.52, cx + 16, y1 - dh * 0.52 + 14, GOLD,
              OUTLINE, 2)
    return (cx, y0)


def tower(st, cx, gy, h=640, t=0.0):
    """Thap ngam canh thu nho: than thon, cabin kinh, thang may chay."""
    st.shadow(cx, gy, h * 0.34)
    bw = h * 0.16
    st.poly([(cx - bw, gy), (cx - bw * 0.34, gy - h * 0.72),
             (cx + bw * 0.34, gy - h * 0.72), (cx + bw, gy)],
            (240, 240, 246, 255), OUTLINE)
    st.poly([(cx, gy), (cx, gy - h * 0.72), (cx + bw * 0.34, gy - h * 0.72),
             (cx + bw, gy)], (206, 214, 228, 255))
    for i in range(4):  # vong do trang
        yy = gy - h * (0.14 + i * 0.15)
        ww = bw * (1 - 0.13 * i)
        st.rr(cx - ww, yy - h * 0.028, cx + ww, yy + h * 0.028, 8,
              RED if i % 2 == 0 else TEAL, OUTLINE, 2)
    ey = gy - h * (0.12 + 0.52 * (0.5 + 0.5 * math.sin(t * 1.5)))
    st.rr(cx - bw * 0.30, ey - h * 0.045, cx + bw * 0.30, ey + h * 0.045,
          8, GOLD, OUTLINE, 3)
    # cabin ngam canh
    cy = gy - h * 0.82
    st.el(cx - h * 0.20, cy - h * 0.085, cx + h * 0.20, cy + h * 0.085,
          (150, 216, 250, 255), OUTLINE, 4)
    for i in range(-2, 3):
        st.line([(cx + i * h * 0.075, cy - h * 0.078),
                 (cx + i * h * 0.075, cy + h * 0.078)], OUTLINE, 3)
    st.rr(cx - h * 0.22, cy + h * 0.07, cx + h * 0.22, cy + h * 0.115, 10,
          RED, OUTLINE, 3)
    st.poly([(cx - h * 0.13, cy - h * 0.08), (cx, cy - h * 0.17),
             (cx + h * 0.13, cy - h * 0.08)], RED, OUTLINE)
    st.line([(cx, cy - h * 0.17), (cx, cy - h * 0.24)], OUTLINE, 5)
    blink = 0.5 + 0.5 * math.sin(t * 7)
    st.el(cx - 11, cy - h * 0.24 - 11, cx + 11, cy - h * 0.24 + 11,
          (255, 80, 80, int(120 + 135 * blink)), OUTLINE, 2)
    st.rr(cx - bw * 0.52, gy - h * 0.13, cx + bw * 0.52, gy, 10,
          (92, 58, 40, 255), OUTLINE, 3)
    return cy


def cafe_mini(st, cx, gy, w=230, h=300, t=0.0):
    st.shadow(cx, gy, w * 1.1)
    x0, x1, y0 = cx - w / 2, cx + w / 2, gy - h
    st.rr(x0, y0 + h * 0.24, x1, gy, 12, (255, 240, 220, 255), OUTLINE, 4)
    for i in range(6):  # mai hien soc
        st.poly([(x0 - 8 + i * (w + 16) / 6, y0 + h * 0.30),
                 (x0 - 8 + (i + 1) * (w + 16) / 6, y0 + h * 0.30),
                 (x0 + 6 + (i + 1) * (w - 12) / 6, y0 + h * 0.13),
                 (x0 + 6 + i * (w - 12) / 6, y0 + h * 0.13)],
                RED if i % 2 == 0 else CREAM, OUTLINE)
    st.rr(cx - w * 0.40, y0 - h * 0.02, cx + w * 0.40, y0 + h * 0.12, 14,
          (110, 64, 34, 255), OUTLINE, 3)
    st.text(cx, y0 + h * 0.05, "CÀ PHÊ", max(22, int(w * 0.15)),
            (255, 236, 190, 255))
    st.rr(cx - w * 0.36, gy - h * 0.52, cx + w * 0.36, gy - h * 0.16, 10,
          (196, 236, 250, 255), OUTLINE, 3)
    # coc ca phe trong cua kinh + hoi
    st.rr(cx - 30, gy - h * 0.40, cx + 30, gy - h * 0.24, 10,
          (255, 252, 244, 255), OUTLINE, 3)
    st.el(cx - 26, gy - h * 0.44, cx + 26, gy - h * 0.34, (110, 64, 34, 255),
          OUTLINE, 2)
    for i in range(2):
        ph = (t * 0.6 + i / 2) % 1.0
        st.arc(cx - 26 + i * 34, gy - h * 0.52 - ph * 34,
               cx + 6 + i * 34, gy - h * 0.40 - ph * 34, 200, 340,
               (255, 255, 255, int(200 * (1 - ph))), 5)


def market_mini(st, cx, gy, w=260, h=290, t=0.0):
    st.shadow(cx, gy, w * 1.12)
    x0, x1 = cx - w / 2, cx + w / 2
    for px in (x0 + 14, x1 - 14):
        st.line([(px, gy - h * 0.78), (px, gy)], (116, 74, 46, 255), 11)
    for i in range(6):  # mai cho soc xanh
        st.poly([(x0 - 10 + i * (w + 20) / 6, gy - h * 0.74),
                 (x0 - 10 + (i + 1) * (w + 20) / 6, gy - h * 0.74),
                 (cx + (i - 2.5) * w / 7.2, gy - h),
                 (cx + (i - 3.5) * w / 7.2, gy - h)],
                TEAL if i % 2 == 0 else CREAM, OUTLINE)
    st.rr(cx - w * 0.34, gy - h * 0.72, cx + w * 0.34, gy - h * 0.58, 14,
          GOLD, OUTLINE, 3)
    st.text(cx, gy - h * 0.65, "CHỢ MINI", max(22, int(w * 0.125)), INK)
    st.rr(x0 + 8, gy - h * 0.38, x1 - 8, gy - h * 0.10, 10,
          (170, 116, 72, 255), OUTLINE, 4)
    cols = [(255, 120, 90, 255), (255, 190, 60, 255), (120, 220, 120, 255),
            (255, 110, 160, 255)]
    for i in range(8):  # rau qua tren sap, nhay nhe
        fx = x0 + 34 + i * (w - 68) / 7
        bob = abs(math.sin(t * 4 + i * 1.3)) * 5
        st.el(fx - 17, gy - h * 0.50 - bob, fx + 17, gy - h * 0.38 - bob,
              cols[i % 4], OUTLINE, 2)
    for i in range(3):
        st.rr(x0 + 22 + i * w * 0.30, gy - h * 0.10,
              x0 + 22 + i * w * 0.30 + w * 0.24, gy, 8,
              (196, 140, 84, 255), OUTLINE, 3)


def scarf(st, cx, cy, w=300, t=0.0, fold=0.0):
    """Khan luu niem song song, theu khach san; fold 0->1 gap lai."""
    ww = w * (1 - 0.55 * fold)
    hh = w * 0.42 * (1 + 0.25 * fold)
    pts_t, pts_b = [], []
    for i in range(13):
        k = i / 12
        x = cx - ww / 2 + k * ww
        wave = math.sin(t * 4.5 + k * 7) * 10 * (1 - fold)
        pts_t.append((x, cy - hh / 2 + wave))
        pts_b.append((x, cy + hh / 2 + wave * 0.7))
    st.poly(pts_t + pts_b[::-1], (255, 236, 190, 255), OUTLINE)
    for i in range(1, 4):  # nep gap
        x = cx - ww / 2 + i * ww / 4
        st.line([(x, cy - hh / 2 + 8), (x, cy + hh / 2 - 8)],
                (232, 190, 120, 255), 5)
    # hinh theu khach san giua khan
    hw, hh2 = ww * 0.34, hh * 0.62
    st.rr(cx - hw / 2, cy - hh2 / 2 + hh2 * 0.18, cx + hw / 2,
          cy + hh2 / 2, 8, (255, 250, 236, 255), RED, 4)
    st.poly([(cx - hw * 0.58, cy - hh2 * 0.30), (cx, cy - hh2 * 0.62),
             (cx + hw * 0.58, cy - hh2 * 0.30)], RED, OUTLINE)
    for i in range(3):
        st.rr(cx - hw * 0.36 + i * hw * 0.27, cy - hh2 * 0.12,
              cx - hw * 0.36 + i * hw * 0.27 + hw * 0.18, cy + hh2 * 0.12,
              5, (255, 220, 130, 255), OUTLINE, 2)
    st.rr(cx - hw * 0.13, cy + hh2 * 0.18, cx + hw * 0.13, cy + hh2 / 2,
          6, (92, 58, 40, 255), OUTLINE, 2)
    for sx in (-1, 1):  # tua rua hai dau
        for i in range(4):
            y = cy - hh / 2 + 14 + i * (hh - 28) / 3
            st.line([(cx + sx * ww / 2, y),
                     (cx + sx * (ww / 2 + 24),
                      y + math.sin(t * 5 + i) * 6)], GOLD, 6)


def earth_magnet(st, cx, cy, r=110, t=0.0):
    """Nam cham hinh Trai Dat: qua cau xanh + luc dia + tia sang."""
    pulse = 1 + 0.03 * math.sin(t * 4.2)
    r *= pulse
    st.el(cx - r * 1.18, cy - r * 1.18, cx + r * 1.18, cy + r * 1.18,
          (150, 216, 250, 70))
    st.el(cx - r, cy - r, cx + r, cy + r, (64, 164, 240, 255), OUTLINE, 5)
    for (dx, dy, rx, ry) in [(-0.42, -0.38, 0.40, 0.30), (0.30, -0.52, 0.34,
                              0.24), (0.42, 0.10, 0.36, 0.34),
                             (-0.18, 0.42, 0.30, 0.28), (-0.62, 0.16, 0.22,
                              0.20)]:
        st.el(cx + (dx - rx) * r, cy + (dy - ry) * r, cx + (dx + rx) * r,
              cy + (dy + ry) * r, (74, 196, 110, 255))
    st.el(cx - r * 0.62, cy - r * 0.78, cx - r * 0.18, cy - r * 0.40,
          (255, 255, 255, 150))
    st.arc(cx - r, cy - r, cx + r, cy + r, 18, 162, (255, 255, 255, 170), 6)
    # nam cham chu U nho duoi qua cau
    st.arc(cx - r * 0.34, cy + r * 0.72, cx + r * 0.34, cy + r * 1.34,
           0, 180, RED, int(r * 0.30))
    st.rr(cx - r * 0.48, cy + r * 1.02, cx - r * 0.20, cy + r * 1.30, 6,
          CREAM, OUTLINE, 3)
    st.rr(cx + r * 0.20, cy + r * 1.02, cx + r * 0.48, cy + r * 1.30, 6,
          CREAM, OUTLINE, 3)
    st.sparkles(cx, cy, t, n=8, rad=r * 1.32)


def invoice(st, cx, cy, t=0.0, w=170):
    bob = math.sin(t * 3.6) * 6
    cy += bob
    h = w * 1.28
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10,
          (255, 252, 244, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.20, 10,
          TEAL, OUTLINE, 3)
    st.text(cx, cy - h / 2 + h * 0.10, "HÓA ĐƠN", int(w * 0.20),
            (255, 255, 255, 255))
    items = ["KHĂN", "THÁP", "CÀ PHÊ", "CHỢ"]
    for i, it in enumerate(items):
        y = cy - h * 0.16 + i * h * 0.17
        st.rr(cx - w * 0.40, y - 13, cx - w * 0.40 + 26, y + 13, 6,
              (255, 255, 255, 255), OUTLINE, 3)
        st.line([(cx - w * 0.40 + 4, y), (cx - w * 0.40 + 11, y + 9),
                 (cx - w * 0.40 + 23, y - 10)], GREEN, 6)
        st.text(cx - w * 0.40 + 38, y, it, int(w * 0.145), INK, anchor="lm")


def souvenir_bag(st, cx, gy, w=190, t=0.0, open_k=0.0):
    h = w * 0.92
    st.shadow(cx, gy, w * 1.05)
    st.poly([(cx - w / 2, gy), (cx - w * 0.40, gy - h),
             (cx + w * 0.40, gy - h), (cx + w / 2, gy)],
            (255, 150, 90, 255), OUTLINE)
    st.rr(cx - w * 0.40, gy - h, cx + w * 0.40, gy - h + 26, 10,
          (232, 116, 60, 255), OUTLINE, 3)
    if open_k > 0.05:
        st.el(cx - w * 0.34 * open_k, gy - h - 16, cx + w * 0.34 * open_k,
              gy - h + 22, (92, 52, 34, 255), OUTLINE, 3)
    st.arc(cx - w * 0.24, gy - h - 52, cx + w * 0.24, gy - h + 30,
           180, 360, OUTLINE, 9)
    st.star(cx, gy - h * 0.52, w * 0.17, GOLD_L)
    st.text(cx, gy - h * 0.24, "LƯU NIỆM", int(w * 0.145), (255, 255, 255, 255))


def trunk_box(st, cx, cy, t=0.0, open_k=1.0, w=150):
    """Cop xe sau yen: hop mo nap, khan lo ra."""
    st.rr(cx - w / 2, cy - w * 0.34, cx + w / 2, cy + w * 0.34, 20,
          (52, 64, 84, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - w * 0.34, cx + w / 2, cy - w * 0.10, 16,
          TEAL, OUTLINE, 3)
    if open_k > 0.1:
        lid_y = cy - w * 0.34 - w * 0.42 * open_k
        st.rr(cx - w / 2, lid_y, cx + w / 2, lid_y + w * 0.24, 18,
              (52, 64, 84, 255), OUTLINE, 4)
        st.rr(cx - w / 2, lid_y, cx + w / 2, lid_y + w * 0.10, 14,
              TEAL, OUTLINE, 3)
        scarf(st, cx, cy - w * 0.30, w * 0.92, t)
    else:
        st.rr(cx - 26, cy - 8, cx + 26, cy + 40, 10, GOLD, OUTLINE, 3)
        st.arc(cx - 18, cy - 34, cx + 18, cy + 8, 180, 360, OUTLINE, 8)
        st.el(cx - 7, cy + 8, cx + 7, cy + 24, INK)


def laundry(st, x0, x1, y, t):
    pts = [(x0 + i * (x1 - x0) / 12,
            y + math.sin(i / 12 * math.pi) * 22) for i in range(13)]
    st.line(pts, OUTLINE, 4)
    cols = [(255, 120, 150, 255), (120, 210, 255, 255), GOLD,
            (150, 240, 170, 255), (255, 170, 90, 255)]
    for i in range(5):
        k = (i + 0.5) / 5
        x = x0 + k * (x1 - x0)
        yy = y + math.sin(k * math.pi) * 22
        sway = math.sin(t * 4.4 + i * 1.6) * 12
        st.poly([(x - 34, yy), (x + 34, yy), (x + 30 + sway, yy + 84),
                 (x - 30 + sway, yy + 84)], cols[i], OUTLINE)
        st.line([(x - 34, yy + 26), (x + 34, yy + 26)], OUTLINE, 3)


def phone_cam(st, cx, cy, t, flash=True):
    st.rr(cx - 30, cy - 52, cx + 30, cy + 52, 12, (40, 46, 62, 255),
          OUTLINE, 3)
    st.rr(cx - 22, cy - 42, cx + 22, cy + 34, 8, (170, 226, 252, 255))
    st.el(cx - 7, cy + 38, cx + 7, cy + 50, (200, 208, 220, 255))
    if flash and (t * 0.9 % 1.0) < 0.14:
        st.star(cx, cy - 78, 34, (255, 252, 210, 255))
        st.el(cx - 46, cy - 124, cx + 46, cy - 32, (255, 252, 210, 90))


def broom(st, cx, gy, t):
    sway = math.sin(t * 3.4) * 46
    hx, hy = cx + sway, gy - 6
    st.line([(cx - sway * 0.4, gy - 330), (hx, hy - 74)],
            (150, 104, 60, 255), 13)
    for i in range(-3, 4):
        st.line([(hx, hy - 74), (hx + i * 17, hy)], GOLD, 8)
    for i in range(4):  # bui quet
        ph = (t * 0.8 + i / 4) % 1.0
        st.el(hx + 30 + ph * 90, gy - 26 - ph * 30,
              hx + 62 + ph * 90, gy - 2 - ph * 30,
              (220, 204, 170, int(170 * (1 - ph))))


def notes(st, cx, cy, t, n=3, col=GOLD):
    for i in range(n):
        nx = cx + i * 44
        ny = cy - i * 34 + math.sin(t * 6 + i * 1.7) * 6
        st.el(nx - 12, ny - 9, nx + 12, ny + 9, col, OUTLINE, 2)
        st.line([(nx + 11, ny), (nx + 11, ny - 38)], col, 6)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.03), (372, 660, 1.06))
CAM[8] = ((330, 690, 1.01), (392, 686, 1.03))
CAM[17] = ((360, 690, 1.04), (360, 686, 1.01))
CAM[18] = ((360, 690, 1.02), (386, 686, 1.04))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1050
    leg = math.sin(t * 7.5) * 0.9
    wave = talk(t, "wave_a", "wave_b")

    if sn in (13, 16, 17):
        st = Stage(_bg("phong"))
    elif sn == 14:
        st = Stage(_bg("cong"))
    else:
        st = Stage(_bg("san"))
        st.clouds(t)

    if sn == 1:
        # Rut khan khoi cop, khach san mini bat ra giua san
        pop = ease(seg(lt, 0.35, 1.5), "out")
        st.scooter(306, gy, 300, wheel=0.6)
        trunk_box(st, 208, 836, t, open_k=1.0, w=140)
        mini_hotel(st, 502, gy, w=250 + 60 * pop, h=330 + 210 * pop, t=t,
                   door_open=seg(lt, 1.2, 2.0))
        st.sparkles(502, 620, t, n=9, rad=170)
        st.rings(502, 800, t, col=GOLD, n=2, r0=40)
        st.tu(128, gy, 404, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9)
        if lt > 0.7:
            st.badge(360, 258, "KHÁCH SẠN BẬT RA GIỮA SÂN!", 38, RED,
                     pop=seg(lt, 0.7, 1.1))
    elif sn == 2:
        mini_hotel(st, 502, gy, w=272, h=470, t=t, door_open=0.5)
        scarf(st, 300, 408, 300, t)
        st.person("na", 132, gy, 410, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(642, gy, 372, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.7)
        if lt > 1.0:
            st.badge(360, 252, "ĐỒ LƯU NIỆM MANG THEO NƠI BÁN!", 36, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 3:
        mini_hotel(st, 452, gy, w=340, h=560, t=t,
                   door_open=seg(lt, 0.4, 1.4))
        # le tan ti hon vay tay trong sanh cua
        st.person("letan", 452, gy - 6, 196, expr="cuoi", pose=wave,
                  blink=blink_at(t, 0.6), look=-0.5)
        invoice(st, 622, 452, t, w=104)
        st.tu(150, gy, 428, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9)
        st.heart(452, 560 + math.sin(t * 3.6) * 8, 22)
        if lt > 1.2:
            st.badge(330, 252, "LỄ TÂN TÍ HON CHÀO KÌA!", 40, RED,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 4:
        mini_hotel(st, 404, gy, w=306, h=520, t=t)
        laundry(st, 238, 580, 486, t)  # quan ao phoi tren mai khach san
        st.person("tho", 138, gy, 424, expr="lo", pose="point",
                  blink=blink_at(t, 0.4), look=0.8)
        st.tu(648, gy, 364, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.7)
        if lt > 1.0:
            st.badge(360, 258, "CHIẾM HẾT CHỖ PHƠI ĐỒ!", 40, ORANGE,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 5:
        mini_hotel(st, 132, gy, w=196, h=330, t=t, sign=False)
        pop = ease(seg(lt, 0.8, 2.4), "out")
        tower(st, 420, gy, h=300 + 380 * pop, t=t)
        st.sparkles(420, 520, t, n=8, rad=140)
        st.person("bap", 118, gy, 406, expr="ngac", pose="point",
                  blink=blink_at(t, 0.5), look=0.8)
        souvenir_bag(st, 252, gy, 168, t, open_k=seg(lt, 0.2, 1.0))
        st.tu(632, gy, 400, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.7)
        if lt > 1.6:
            st.badge(360, 252, "THÁP NGẮM CẢNH BẬT RA!", 40, TEAL,
                     pop=seg(lt, 1.6, 2.0))
    elif sn == 6:
        # Thap chen giua hai phong, cua khong mo duoc, chui cua so
        tower(st, 360, gy, h=760, t=t)
        for dx in (92, 536):  # dau X chan cua phong
            st.line([(dx + 8, 812), (dx + 110, 1038)], RED, 13)
            st.line([(dx + 110, 812), (dx + 8, 1038)], RED, 13)
        # Tu chui qua cua so ben phai (nua nguoi tren be cua so)
        climb = math.sin(t * 3.2) * 8
        st.tu(578, 762 + climb, 322, expr="lo", pose="point",
              blink=blink_at(t), look=-0.7, leg=leg * 0.6)
        st.rr(500, 748, 656, 786, 10, (146, 96, 62, 255), OUTLINE, 4)
        st.rr(500, 560, 524, 786, 8, (146, 96, 62, 255), OUTLINE, 3)
        st.rr(632, 560, 656, 786, 8, (146, 96, 62, 255), OUTLINE, 3)
        st.person("na", 140, gy, 414, expr="lo", pose="point_up",
                  blink=blink_at(t, 0.2), look=0.7)
        if lt > 1.0:
            st.badge(360, 238, "CỬA PHÒNG MỞ KHÔNG ĐƯỢC!", 38, RED,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 7:
        pop = ease(seg(lt, 0.6, 2.6), "out")
        mini_hotel(st, 360, gy, w=216, h=350, t=t, sign=False)
        cafe_mini(st, 128, gy, w=180 + 44 * pop, h=240 + 80 * pop, t=t)
        market_mini(st, 596, gy, w=196 + 44 * pop, h=240 + 80 * pop, t=t)
        st.scooter(360, gy + 6, 300, wheel=0.6)
        trunk_box(st, 262, 850, t, open_k=1.0, w=132)
        st.sparkles(360, 560, t, n=9, rad=210)
        st.tu(360, gy, 372, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.4)
        if lt > 1.4:
            st.badge(360, 258, "CỐP XE THÀNH CẢ THÀNH PHỐ!", 38, RED,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 8:
        mini_hotel(st, 150, gy, w=224, h=460, t=t)
        tower(st, 382, gy, h=700, t=t)
        market_mini(st, 592, gy, w=216, h=260, t=t)
        cafe_mini(st, 262, gy, w=168, h=216, t=t)
        # khach nha tro chup anh
        st.person("khach2", 88, gy, 322, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.3), look=0.8)
        phone_cam(st, 188, 700, t)
        st.person("khach3", 648, gy, 326, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.7), look=-0.8)
        phone_cam(st, 556, 694, t + 0.5)
        st.person("tho", 292, gy, 348, expr="cuoi", pose="wide",
                  blink=blink_at(t, 0.4), look=0.3)
        st.tu(472, gy, 348, expr="cuoi", pose="hug",
              blink=blink_at(t), look=-0.4)
        if lt > 1.0:
            st.badge(360, 240, "KHU DU LỊCH THU NHỎ!", 42, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 9:
        fold = seg(lt, 1.0, 7.5)
        mini_hotel(st, 498, gy, w=290 - 66 * fold, h=500 - 130 * fold,
                   t=t, door_open=1 - fold)
        scarf(st, 330, 470, 330, t, fold=fold)
        invoice(st, 168, 492, t, w=142)
        st.person("na", 140, gy, 414, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(640, gy, 392, expr="cuoi", pose="point",
              blink=blink_at(t), look=-0.7)
        if lt > 1.0:
            st.badge(360, 258, "GÓI LẠI TỪNG MÓN THEO HÓA ĐƠN!", 36, TEAL,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 10:
        shrink = seg(lt, 0.6, 7.8)
        hw = lerp(330, 64, shrink)
        hh = lerp(540, 104, shrink)
        hy = lerp(gy, 812, shrink)
        scarf(st, 470, 852, 320, t, fold=0.35 + 0.4 * shrink)
        mini_hotel(st, 470, hy, w=hw, h=hh, t=t, sign=shrink < 0.55)
        # vong xoay thu nho
        for i in range(6):
            a = t * 3.4 + i * math.pi / 3
            rr_ = lerp(210, 70, shrink)
            st.star(470 + math.cos(a) * rr_, 720 + math.sin(a) * rr_ * 0.55,
                    16, GOLD_L)
        st.tu(150, gy, 430, expr="cuoi", pose="point",
              blink=blink_at(t), look=0.9)
        if lt > 1.2:
            st.badge(360, 258, "KHÁCH SẠN CO LẠI RỒI NÀY!", 40, GREEN,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 11:
        shrink = seg(lt, 0.8, 7.6)
        th = lerp(660, 120, shrink)
        ty = lerp(gy, 836, shrink)
        souvenir_bag(st, 470, gy, 210, t, open_k=1.0)
        tower(st, 470, ty, h=th, t=t)
        for dx in (92, 536):  # cua phong mo lai duoc
            st.rr(dx + 8, 806, dx + 62, 1044, 10, (255, 236, 180, 255),
                  OUTLINE, 3)
        st.person("bap", 150, gy, 424, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.5), look=0.8)
        st.tu(640, gy, 392, expr="cuoi", pose="hug",
              blink=blink_at(t), look=-0.7)
        if lt > 1.2:
            st.badge(360, 258, "GÓI THÁP VÀO TÚI LUÔN NHÉ!", 40, TEAL,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 12:
        shrink = seg(lt, 0.8, 8.0)
        cafe_mini(st, 520, lerp(gy, 892, shrink), w=lerp(196, 88, shrink),
                  h=lerp(280, 120, shrink), t=t)
        market_mini(st, 628, lerp(gy, 908, shrink), w=lerp(176, 82, shrink),
                    h=lerp(240, 108, shrink), t=t)
        souvenir_bag(st, 596, gy, 168, t, open_k=1.0)
        st.person("tho", 292, gy, 416, expr="cuoi", pose="grip",
                  blink=blink_at(t, 0.4), look=0.6,
                  squash=1 + 0.02 * math.sin(t * 3.4))
        broom(st, 414, gy, t)
        st.tu(112, gy, 372, expr="cuoi", pose="point",
              blink=blink_at(t), look=0.8)
        if lt > 1.0:
            st.badge(340, 258, "SÂN TRỐNG RỒI, CẢM ƠN CÁC CHÁU!", 36, GREEN,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 13:
        st.scooter(400, gy, 360, wheel=0.6)
        trunk_box(st, 282, 818, t, open_k=0.0, w=154)
        if lt > 2.0:  # tia khoa cop
            st.sparkles(282, 818, t, n=6, rad=96)
            st.rings(282, 818, t, col=TEAL, n=2, r0=30)
        st.person("na", 138, gy, 416, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        nod = abs(math.sin(t * 3.0)) * 10
        st.tu(622, gy, 404, expr="cuoi", pose="hug",
              blink=blink_at(t), look=-0.7, squash=1 - nod / 900)
        if lt > 1.0:
            st.badge(360, 252, "ĐỪNG RÚT Ở SÂN NHÀ NGƯỜI TA!", 37, RED,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 14:
        # Doan dat xe ra cong, chu nha tro vay tay
        walk = seg(lt, 0.4, 9.2)
        sx = lerp(296, 452, walk)
        st.scooter(sx + 90, gy, 300, wheel=t * 2.6)
        trunk_box(st, sx - 8, 848, t, open_k=0.0, w=128)
        st.tu(sx - 60, gy, 382, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.7, leg=leg)
        st.person("na", sx - 188, gy, 362, expr="cuoi", pose="grip",
                  blink=blink_at(t, 0.2), look=0.7, leg=-leg)
        st.person("bap", sx + 226, gy, 366, expr="cuoi", pose="grip",
                  blink=blink_at(t, 0.5), look=-0.5, leg=leg)
        st.person("tho", 80, gy, 372, expr="cuoi", pose=wave,
                  blink=blink_at(t, 0.4), look=0.8)
        if lt > 1.2:
            st.badge(360, 252, "VỀ NHÀ MỚI MỞ LƯU NIỆM!", 42, TEAL,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 15:
        st.scooter(390, gy, 380, wheel=0.6)
        pat = abs(math.sin(t * 4.6))
        trunk_box(st, 262, 812 - pat * 8, t, open_k=0.0, w=160)
        # tieng leng keng + icon mini nhay trong cop
        notes(st, 252, 612, t, n=3, col=GOLD)
        mini_hotel(st, 188, 692 - pat * 16, w=104, h=158, t=t, sign=False)
        tower(st, 362, 690 - (1 - pat) * 16, h=178, t=t)
        st.person("bap", 140, gy, 430, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.5), look=0.8,
                  squash=1 + 0.02 * math.sin(t * 4.6))
        st.tu(622, gy, 404, expr="cuoi", pose="hug",
              blink=blink_at(t), look=-0.7)
        if lt > 1.0:
            st.badge(360, 252, "CẢ THÀNH PHỐ TRONG CỐP XE!", 40, ORANGE,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 16:
        # Chu nha tro dua nam cham Trai Dat, ca doan giat minh
        give = seg(lt, 0.6, 2.6)
        ex = lerp(280, 368, give)
        earth_magnet(st, ex, 502 + math.sin(t * 3.4) * 8, 100, t)
        st.person("tho", 138, gy, 428, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.4), look=0.8)
        st.person("bap", 662, gy, 318, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.5), look=-0.8)
        st.person("na", 452, gy, 362, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.2), look=-0.6)
        st.tu(572, gy, 398, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.8)
        if lt > 1.4:
            st.badge(360, 258, "NAM CHÂM HÌNH TRÁI ĐẤT?!", 42, RED,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 17:
        earth_magnet(st, 250, 560, 122, t)
        st.person("tho", 120, gy, 404, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.4), look=0.7)
        retreat = seg(lt, 0.4, 3.0) * 36
        st.person("na", 414 + retreat, gy, 396, expr="lo", pose=wave,
                  blink=blink_at(t, 0.2), look=-0.8, leg=leg * 0.5)
        st.tu(540 + retreat * 0.6, gy, 392, expr="lo", pose=wave,
              blink=blink_at(t), look=-0.8)
        st.scooter(640, gy, 220, wheel=0.6)
        st.person("bap", 646, gy, 318, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.5), look=-0.8)
        if lt > 1.0:
            st.badge(360, 252, "MANG THEO CẢ TRÁI ĐẤT ĐẤY!", 40, RED,
                     pop=seg(lt, 1.0, 1.4))
    else:  # 18: ca doan bo chay, chu nha tro cuoi am
        earth_magnet(st, 168, 620, 96, t)
        st.rr(84, 760, 252, 792, 10, (146, 96, 62, 255), OUTLINE, 3)
        st.line([(110, 792), (110, 1050)], (116, 74, 46, 255), 11)
        st.line([(226, 792), (226, 1050)], (116, 74, 46, 255), 11)
        st.person("tho", 196, gy, 400, expr="cuoi", pose="wide",
                  blink=blink_at(t, 0.4), look=0.7,
                  squash=1 + 0.03 * math.sin(t * 6.4))
        run = seg(lt, 0.3, 8.4)
        base_x = lerp(520, 640, run)
        for i, (kind, dx, hh) in enumerate((("na", -145, 386),
                                            ("bap", -285, 386))):
            bob = abs(math.sin(t * 8.6 + i * 1.4)) * 22
            st.person(kind, base_x + dx, gy - bob, hh, expr="ngac",
                      pose="grip", blink=blink_at(t, 0.2 + i * 0.3),
                      look=0.8, leg=math.sin(t * 8.6 + i * 1.4) * 1.0)
        bob = abs(math.sin(t * 8.6)) * 24
        st.tu(base_x, gy - bob, 416, expr="ngac", pose=wave,
              blink=blink_at(t), look=0.8, leg=math.sin(t * 8.6) * 1.0)
        for i in range(4):  # vet chay
            yy = 760 + i * 72
            xx = base_x - 300 - (t * 260 + i * 90) % 190
            st.line([(xx, yy), (xx + 74, yy)], (255, 255, 255, 210), 8)
        if lt > 0.9:
            st.badge(360, 252, "QUÀ LỚN QUÁ, CHẠY TRƯỚC ĐÂY!", 39, RED,
                     pop=seg(lt, 0.9, 1.3))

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
    txt = "XE46 • KHÁCH SẠN GẤP VỪA CỐP XE"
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
    rng = np.random.default_rng(46)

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

    def pop_big(t0, gain=0.22, pan=0.0):
        """Do luu niem bat ra: rum tram + vut len + chuong."""
        add(tone(90, 55, 0.7, gain * 1.2, "sine", decay=0.4), t0, pan=pan)
        add(noise(0.55, gain * 0.7, sweep=(26, 4), decay=0.4), t0, pan=pan)
        add(tone(300, 900, 0.4, gain * 0.55, "sine", decay=0.3), t0 + 0.08,
            pan=pan)
        for i, f in enumerate((1319, 1760, 2093)):
            add(tone(f, f, 0.4, gain * 0.4, "sine", decay=0.26),
                t0 + 0.30 + i * 0.12, pan=pan)

    def shrink_sfx(t0, dur=2.6, gain=0.15):
        """Co lai chui vao khan/tui: truot xuong + xoay."""
        add(tone(1200, 240, dur, gain, "sine", decay=dur * 0.75), t0)
        add(noise(dur * 0.8, gain * 0.55, sweep=(4, 22), decay=dur * 0.6),
            t0)
        for i in range(5):
            add(tone(1568 - i * 180, 1568 - i * 180, 0.3, gain * 0.5,
                     "sine", decay=0.2), t0 + 0.3 + i * dur / 6,
                pan=-0.4 + i * 0.2)

    def fold(t0, dur=2.2, gain=0.12):
        """Gap khan / goi do: vai soat + nep gap."""
        for i in range(int(dur / 0.5)):
            add(noise(0.34, gain, sweep=(18, 7), decay=0.26),
                t0 + i * 0.5, pan=-0.25 + (i % 3) * 0.25)
            add(tone(700, 420, 0.12, gain * 0.5, "sine", decay=0.08),
                t0 + i * 0.5 + 0.3)

    def creak(t0, dur=1.6, gain=0.11):
        """Thap ngam canh keu cot ket."""
        for i in range(int(dur / 0.42)):
            f = 240 + (i % 3) * 90
            add(tone(f, f * 1.5, 0.30, gain, "square", decay=0.22),
                t0 + i * 0.42, pan=0.2)
            add(noise(0.14, gain * 0.4, lp=8, decay=0.09), t0 + i * 0.42)

    def shutter(t0, count=3, gain=0.14):
        for i in range(count):
            add(noise(0.05, gain, lp=3, decay=0.03), t0 + i * 0.85,
                pan=-0.4 + i * 0.4)
            add(noise(0.05, gain * 0.8, lp=3, decay=0.03),
                t0 + i * 0.85 + 0.12, pan=-0.4 + i * 0.4)
            add(tone(2093, 2093, 0.14, gain * 0.45, "sine", decay=0.1),
                t0 + i * 0.85 + 0.2)

    def sweep_sfx(t0, dur=3.4, gain=0.11):
        for i in range(int(dur / 0.85)):
            add(noise(0.62, gain, sweep=(34, 12), decay=0.5),
                t0 + i * 0.85, pan=-0.3 + (i % 2) * 0.6)

    def lock_click(t0, gain=0.18):
        add(noise(0.06, gain, lp=4, decay=0.04), t0)
        add(tone(320, 160, 0.18, gain, "square", decay=0.1), t0 + 0.05)
        add(tone(1568, 1568, 0.35, gain * 0.5, "sine", decay=0.22),
            t0 + 0.16)

    def lengkeng(t0, dur=3.0, gain=0.11):
        notes_ = [2093, 2637, 3136, 2637, 2093, 1760]
        for i in range(int(dur / 0.34)):
            f = notes_[i % len(notes_)]
            add(tone(f, f, 0.32, gain, "sine", decay=0.2), t0 + i * 0.34,
                pan=-0.4 + (i % 3) * 0.4)
        for i in range(int(dur / 0.62)):  # vo cop
            add(tone(180, 110, 0.16, gain * 0.9, "sine", decay=0.09),
                t0 + i * 0.62)

    def steps(t0, dur=3.0, gain=0.12, fast=False):
        gap = 0.22 if fast else 0.42
        for i in range(int(dur / gap)):
            add(tone(150, 90, 0.13, gain, "sine", decay=0.08),
                t0 + i * gap, pan=-0.35 + (i % 2) * 0.7)
            add(noise(0.08, gain * 0.5, lp=14, decay=0.05), t0 + i * gap)

    def hum_earth(t0, dur=3.4, gain=0.10):
        """Nam cham Trai Dat rung + tia dien."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = (np.sin(2 * np.pi * 98 * tt) + 0.5 * np.sin(2 * np.pi * 147 * tt)) \
            * (0.7 + 0.3 * np.sin(2 * np.pi * 5.5 * tt))
        add(sig * env(length, 0.25) * gain, t0)
        for i in range(int(dur / 0.7)):
            add(tone(2637, 3136, 0.3, gain * 0.55, "sine", decay=0.2),
                t0 + 0.3 + i * 0.7, pan=-0.4 + (i % 3) * 0.4)

    def arp(t0, notes_, gap=0.14, gain=0.11):
        for i, f in enumerate(notes_):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.22), t0 + i * gap)

    def pop(t0, gain=0.18, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.13, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def cheer(t0, count=5, gain=0.09):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def door_bell(t0, gain=0.12):
        for i, f in enumerate((1568, 2093)):
            add(tone(f, f, 0.5, gain, "sine", decay=0.34), t0 + i * 0.28)

    # ---------- nhac nen ke thua NHAC-046 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-046*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (43, 0.98), (63, 0.96),
                     (83, 1.0), (103, 0.90), (123, 0.92), (143, 0.95),
                     (163, 0.98), (172, 0.9)]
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

    asset_at("assets/sfx/SFX-181*.wav", 0.3, 0.9)      # mo man nam cham
    asset_at("assets/sfx/SFX-182*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-183*.wav", 53.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-184*.wav", 163.4, 0.9)    # chot hai

    # ---------- SFX synth theo canh
    pop_big(0.45, 0.24, pan=0.25)                      # 1 khach san bat ra
    fold(0.2, 0.8, 0.10)
    arp(2.0, [784, 988, 1319], 0.13, 0.10)
    fold(3.6, 2.4, 0.11)                               # 2 luat luu niem
    creak(6.6, 2.0, 0.09)
    arp(10.4, [659, 784, 988], 0.14, 0.10)
    door_bell(13.6, 0.13)                              # 3 le tan ti hon
    whoosh(15.6, 1.0, 0.10, down=False)
    cheer(18.4, 4, 0.08)
    arp(20.6, [784, 1047, 1319], 0.13, 0.10)
    whoosh(23.5, 1.6, 0.11)                            # 4 quan ao phoi bay
    fold(25.6, 2.6, 0.10)
    creak(29.4, 1.6, 0.08)
    pop(32.0, 0.14)
    fold(33.4, 1.4, 0.12)                              # 5 mo tui, thap bat ra
    pop_big(34.4, 0.23, pan=0.15)
    creak(36.8, 2.6, 0.11)
    arp(40.6, [659, 880, 1175], 0.13, 0.10)
    creak(43.5, 3.2, 0.12)                             # 6 thap chen cua
    whoosh(47.4, 1.1, 0.11)
    pop(49.6, 0.16, pan=0.3)
    pop(51.2, 0.14, pan=-0.3)
    pop_big(53.8, 0.20, pan=-0.3)                      # 7 ca phe + cho bat ra
    pop_big(55.4, 0.20, pan=0.3)
    lengkeng(57.6, 2.6, 0.08)
    cheer(61.0, 4, 0.08)
    shutter(63.6, 4, 0.13)                             # 8 khach chup anh
    shutter(67.6, 3, 0.11)
    cheer(70.8, 5, 0.08)
    fold(73.5, 3.4, 0.12)                              # 9 goi khan theo hoa don
    arp(77.6, [587, 740, 880], 0.14, 0.10)
    fold(79.6, 2.2, 0.10)
    shrink_sfx(83.8, 4.6, 0.15)                        # 10 khach san co lai
    pop(89.2, 0.20)
    arp(90.0, [784, 988, 1319, 1568], 0.13, 0.10)
    shrink_sfx(93.8, 4.4, 0.14)                        # 11 goi thap vao tui
    creak(94.2, 2.0, 0.08)
    pop(99.0, 0.19)
    door_bell(100.2, 0.10)
    sweep_sfx(103.6, 4.6, 0.11)                        # 12 quet san
    shrink_sfx(104.4, 3.2, 0.10)
    arp(109.8, [659, 784, 988], 0.14, 0.10)
    lock_click(113.8, 0.19)                            # 13 khoa cop
    lock_click(116.4, 0.15)
    arp(119.6, [523, 659, 784], 0.15, 0.10)
    steps(123.6, 6.4, 0.10)                            # 14 dat xe ra cong
    whoosh(128.6, 1.2, 0.09, down=False)
    cheer(131.0, 4, 0.08)
    lengkeng(133.6, 4.6, 0.11)                         # 15 vo cop leng keng
    arp(139.6, [784, 988, 1175], 0.13, 0.10)
    hum_earth(143.6, 4.6, 0.10)                        # 16 nam cham Trai Dat
    pop(148.6, 0.16)
    arp(150.4, [1047, 1319, 1568], 0.12, 0.09)
    hum_earth(153.5, 5.2, 0.11)                        # 17 ca Trai Dat day
    steps(156.4, 3.4, 0.09)
    whoosh(160.6, 1.1, 0.11)
    steps(163.6, 6.8, 0.13, fast=True)                 # 18 bo chay
    hum_earth(164.0, 3.6, 0.08)
    cheer(168.8, 5, 0.09)
    arp(169.8, [659, 784, 988, 1175, 1319], 0.13, 0.11)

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
    st = Stage(_bg("san"))
    st.clouds(1.6)
    mini_hotel(st, 492, 1148, w=302, h=512, t=1.6, door_open=0.8)
    st.person("letan", 492, 1142, 176, expr="cuoi", pose="wave_a",
              blink=0, look=-0.5)
    scarf(st, 318, 612, 286, 1.6)
    st.scooter(386, 1162, 272, wheel=0.6)
    trunk_box(st, 300, 966, 1.6, open_k=1.0, w=128)
    earth_magnet(st, 630, 592, 68, 1.6)
    st.tu(168, 1168, 452, expr="ngac", pose="point", blink=0, look=0.9)
    st.person("bap", 626, 1162, 324, expr="ngac", pose="hug", blink=0,
              look=-0.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("KHÁCH SẠN", (255, 214, 64)),
                                    ("GẤP VỪA", (255, 255, 255)),
                                    ("CỐP XE?!", (255, 176, 92)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE46", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "RÚT KHĂN LÀ CẢ KHÁCH SẠN BẬT RA!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(214, 64, 64, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE46.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE46"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE46.mp4", "srt": "XE46.srt",
                    "thumbnail": "XE46.jpg", "seo_json": "XE46-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE46.json",
                    "engine": "engine/render_xe46.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128,
             138, 148, 158, 167.5]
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
