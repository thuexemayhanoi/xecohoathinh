"""Render tron tap XE48 "Buu thiep gui ca nguoi" (168s, 18 canh,
kich-ban/XE48.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE40).
Gag: ai ngoi tren xe lot vao anh co dan tem se duoc gui kem -> Tu det
lep trong buu thiep bi gui ve nha, xe ket goc tem, dan tem hanh ly xe
bat ra, me dong dau HOAN HANG vi chua mua qua.
Am thanh: NHAC-048 loop + SFX synth (dong dau, bip xe ket, chuong cua,
giay soat, thung thu, pop bat ra) + SFX ke thua xe48 (189..192).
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
from render_xe01 import clamp, lerp, ease, seg
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

chars.DESIGNS["buuta"] = dict(top=(38, 110, 190, 255),
                              top_sh=(26, 84, 152, 255),
                              pants=(44, 58, 92, 255), shoe=(40, 40, 48, 255),
                              hair="tuft_small", chubby=1.0,
                              skin=(255, 201, 163, 255))
chars.DESIGNS["me"] = dict(top=(214, 74, 140, 255),
                           top_sh=(182, 52, 114, 255),
                           pants=(96, 62, 120, 255), shoe=(255, 255, 255, 255),
                           hair="ponytail", chubby=1.02,
                           skin=(255, 210, 178, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE48.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Mẹ của Tú": (255, 150, 190),
                 "Nhân viên bưu điện": (130, 200, 255)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
SKY_T, SKY_B = (92, 184, 240), (206, 242, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _sky(d, top=SKY_T, bot=SKY_B, y1=1280):
    for y in range(0, int(y1 * S), 4):
        k = y / (y1 * S)
        col = tuple(int(lerp(top[i], bot[i], k)) for i in range(3))
        d.rectangle([0, y, W, y + 4], fill=col + (255,))


def _tree(st, x, gy, h=300):
    st.rr(x - 13, gy - h * 0.42, x + 13, gy, 8, (128, 84, 50, 255), OUTLINE, 3)
    for (dx, dy, r) in [(0, -h * 0.78, h * 0.30), (-h * 0.20, -h * 0.58, h * 0.22),
                        (h * 0.20, -h * 0.58, h * 0.22)]:
        st.el(x + dx - r, gy + dy - r, x + dx + r, gy + dy + r,
              (58, 176, 92, 255), OUTLINE, 3)
    for i in range(5):
        fx = x + math.sin(i * 2.4) * h * 0.18
        fy = gy - h * (0.55 + 0.09 * i)
        st.el(fx - 9, fy - 9, fx + 9, fy + 9, RED, OUTLINE, 2)


def _parcel(st, x, y, w=92, h=64, col=(222, 184, 130, 255)):
    st.rr(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 8, col, OUTLINE, 3)
    st.line([(x, y - h / 2), (x, y + h / 2)], (178, 138, 88, 255), 7)
    st.line([(x - w / 2, y), (x + w / 2, y)], (178, 138, 88, 255), 7)
    st.rr(x + w * 0.16, y - h * 0.36, x + w * 0.40, y - h * 0.08, 4,
          (255, 255, 255, 255), OUTLINE, 2)


def _bg(kind="buudien"):
    def make():
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        st = Stage(img)
        d = st.d
        if kind == "buudien":
            _sky(d, (255, 224, 178), (255, 246, 226))
            # tuong + san
            st.rr(-10, 240, 730, 1040, 0, (255, 238, 206, 255))
            st.rr(-10, 1040, 730, 1290, 0, (214, 168, 120, 255))
            for i in range(7):
                st.line([(i * 118 - 40, 1290), (i * 92 + 60, 1040)],
                        (188, 142, 96, 255), 5)
            # bien buu dien
            st.rr(70, 96, 650, 216, 26, (198, 44, 44, 255), OUTLINE, 5)
            st.text(360, 146, "BƯU ĐIỆN", 64, (255, 255, 255, 255), stroke=3)
            st.text(360, 196, "✉  GỬI THƯ • BƯU THIẾP • HÀNH LÝ  ✉", 25,
                    (255, 232, 170, 255))
            # ke buu pham hai ben
            for sx in (86, 634):
                st.rr(sx - 74, 300, sx + 74, 760, 12, (146, 96, 62, 255),
                      OUTLINE, 4)
                for r in range(3):
                    y = 372 + r * 148
                    st.line([(sx - 74, y + 52), (sx + 74, y + 52)], OUTLINE, 5)
                    _parcel(st, sx - 34, y + 18, 58, 52)
                    _parcel(st, sx + 36, y + 22, 52, 44,
                            (240, 206, 158, 255))
            # dong ho + poster tem
            st.el(308, 252, 412, 356, CREAM, OUTLINE, 5)
            st.line([(360, 304), (360, 268)], INK, 8)
            st.line([(360, 304), (388, 318)], RED, 8)
            st.el(352, 296, 368, 312, RED, OUTLINE, 2)
            st.rr(196, 268, 292, 392, 10, (255, 255, 255, 255), OUTLINE, 3)
            st.rr(208, 282, 280, 348, 6, (120, 210, 245, 255), OUTLINE, 2)
            st.poly([(208, 348), (244, 306), (280, 348)], (58, 176, 92, 255))
            st.text(244, 370, "TEM MỚI!", 22, RED)
            st.rr(428, 268, 524, 392, 10, (255, 255, 255, 255), OUTLINE, 3)
            st.text(476, 302, "GỬI NHANH", 24, TEAL)
            st.text(476, 340, "✈ ✉", 40, ORANGE)
            # quay giao dich
            st.rr(96, 900, 624, 1062, 14, (120, 76, 46, 255), OUTLINE, 4)
            st.rr(80, 868, 640, 916, 14, (168, 112, 70, 255), OUTLINE, 4)
            for i in range(5):
                st.rr(132 + i * 104, 946, 196 + i * 104, 1018, 10,
                      (146, 96, 62, 255), OUTLINE, 3)
            _parcel(st, 168, 836, 96, 62)
            _parcel(st, 560, 840, 84, 56, (240, 206, 158, 255))
        elif kind == "street":
            _sky(d)
            st.el(566, 52, 668, 154, (255, 226, 92, 255), OUTLINE, 4)
            # nha pho
            for (x, wdt, col, roof) in [(30, 170, (255, 214, 170), RED),
                                        (216, 180, (186, 226, 255), TEAL),
                                        (412, 170, (255, 198, 214), ORANGE),
                                        (592, 150, (206, 240, 196), RED)]:
                st.rr(x, 470, x + wdt, 920, 10, col + (255,), OUTLINE, 4)
                st.poly([(x - 14, 486), (x + wdt / 2, 372), (x + wdt + 14, 486)],
                        roof, OUTLINE)
                for wy in (540, 660):
                    for wx in (x + 26, x + wdt - 76):
                        st.rr(wx, wy, wx + 50, wy + 66, 8,
                              (255, 246, 200, 255), OUTLINE, 3)
                st.rr(x + wdt / 2 - 34, 796, x + wdt / 2 + 34, 920, 10,
                      (128, 84, 50, 255), OUTLINE, 3)
            _tree(st, 206, 940, 280)
            _tree(st, 596, 940, 320)
            st.rr(-10, 920, 730, 1020, 0, (168, 196, 160, 255))   # via he
            st.rr(-10, 1020, 730, 1290, 0, (96, 104, 124, 255))   # duong
            for i in range(5):
                st.rr(30 + i * 148, 1142, 112 + i * 148, 1166, 8,
                      (255, 240, 180, 255))
        elif kind == "khethu":
            _sky(d, (255, 232, 196), (255, 248, 230))
            # mat tien nha Tu
            st.rr(36, 300, 684, 1060, 16, (255, 226, 186, 255), OUTLINE, 4)
            st.poly([(0, 330), (360, 176), (720, 330), (640, 330),
                     (360, 240), (80, 330)], (198, 74, 58, 255), OUTLINE)
            st.rr(238, 238, 482, 316, 20, TEAL, OUTLINE, 4)
            st.text(360, 278, "NHÀ TÚ", 44, (255, 255, 255, 255), stroke=2)
            for wx in (86, 500):
                st.rr(wx, 400, wx + 134, 560, 12, (186, 232, 255, 255),
                      OUTLINE, 4)
                st.line([(wx + 67, 400), (wx + 67, 560)], OUTLINE, 4)
                st.line([(wx, 480), (wx + 134, 480)], OUTLINE, 4)
                st.rr(wx - 8, 560, wx + 142, 592, 8, (146, 96, 62, 255),
                      OUTLINE, 3)
                for i in range(4):
                    st.el(wx + 14 + i * 34, 540, wx + 38 + i * 34, 566,
                          (255, 110, 160, 255), OUTLINE, 2)
            # cua chinh + khe thu
            st.rr(262, 470, 458, 1060, 16, (13, 148, 138, 255), OUTLINE, 5)
            st.rr(288, 500, 432, 700, 12, (10, 116, 108, 255), OUTLINE, 3)
            st.rr(288, 880, 432, 1030, 12, (10, 116, 108, 255), OUTLINE, 3)
            st.el(420, 786, 446, 812, GOLD, OUTLINE, 3)
            st.rr(292, 726, 428, 786, 12, GOLD, OUTLINE, 4)       # khe thu
            st.rr(306, 744, 414, 768, 8, (70, 50, 30, 255), OUTLINE, 3)
            st.text(360, 716, "KHE THƯ", 24, (120, 70, 30, 255))
            st.rr(-10, 1060, 730, 1290, 0, (150, 204, 140, 255))
            for i in range(22):
                gx_ = 16 + (i * 71) % 690
                st.line([(gx_, 1120 + (i * 43) % 130),
                         (gx_ + 8, 1092 + (i * 43) % 130)],
                        (86, 176, 96, 255), 5)
            _tree(st, 52, 1070, 330)
            _tree(st, 672, 1070, 360)
        else:  # san nha Tu
            _sky(d)
            st.el(52, 48, 154, 150, (255, 226, 92, 255), OUTLINE, 4)
            st.rr(96, 330, 624, 880, 16, (255, 226, 186, 255), OUTLINE, 4)
            st.poly([(56, 362), (360, 206), (664, 362), (586, 362),
                     (360, 272), (134, 362)], (198, 74, 58, 255), OUTLINE)
            st.rr(252, 268, 468, 338, 20, TEAL, OUTLINE, 4)
            st.text(360, 304, "NHÀ TÚ", 42, (255, 255, 255, 255), stroke=2)
            for wx in (140, 462):
                st.rr(wx, 430, wx + 118, 570, 12, (186, 232, 255, 255),
                      OUTLINE, 4)
                st.line([(wx + 59, 430), (wx + 59, 570)], OUTLINE, 4)
                st.line([(wx, 500), (wx + 118, 500)], OUTLINE, 4)
            st.rr(296, 560, 424, 880, 14, (13, 148, 138, 255), OUTLINE, 4)
            st.rr(312, 592, 408, 716, 10, (10, 116, 108, 255), OUTLINE, 3)
            st.el(396, 736, 420, 760, GOLD, OUTLINE, 3)
            st.rr(306, 756, 414, 800, 10, GOLD, OUTLINE, 3)
            st.rr(-10, 880, 730, 1290, 0, (150, 204, 140, 255))
            st.poly([(286, 1290), (332, 880), (388, 880), (434, 1290)],
                    (232, 214, 178, 255), OUTLINE)
            for i in range(26):
                gx_ = 14 + (i * 67) % 692
                gy_ = 940 + (i * 53) % 300
                if 270 < gx_ < 450:
                    continue
                st.line([(gx_, gy_), (gx_ + 8, gy_ - 28)],
                        (86, 176, 96, 255), 5)
                if i % 4 == 0:
                    st.el(gx_ - 8, gy_ - 42, gx_ + 10, gy_ - 24,
                          (255, 110, 160, 255), OUTLINE, 2)
            _tree(st, 64, 920, 380)
            _tree(st, 656, 920, 410)
            # hang rao
            for i in range(9):
                x = 18 + i * 82
                if 250 < x < 470:
                    continue
                st.rr(x, 838, x + 26, 946, 8, (255, 252, 244, 255), OUTLINE, 3)
                st.poly([(x, 842), (x + 13, 812), (x + 26, 842)],
                        (255, 252, 244, 255), OUTLINE)
        return st.img

    return cached(("bg48", kind), make)


# ---------------------------------------------------------------- dao cu
def stamp(st, cx, cy, w=86, label="TEM", col=(255, 150, 60, 255), t=0.0,
          glow=False):
    h = w * 1.18
    if glow:
        st.sparkles(cx, cy, t, n=8, rad=w * 0.85)
    # rang tem: cham trang quanh mep
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 6,
          (255, 255, 255, 255), OUTLINE, 3)
    ins = min(9.0, w * 0.18)
    st.rr(cx - w / 2 + ins, cy - h / 2 + ins, cx + w / 2 - ins,
          cy + h / 2 - ins, 5, col, OUTLINE, 2)
    # hinh xe vang nho tren tem
    st.el(cx - w * 0.30, cy - h * 0.06, cx - w * 0.08, cy + h * 0.16,
          (40, 40, 48, 255))
    st.el(cx + w * 0.10, cy - h * 0.06, cx + w * 0.32, cy + h * 0.16,
          (40, 40, 48, 255))
    st.poly([(cx - w * 0.34, cy - h * 0.02), (cx - w * 0.10, cy - h * 0.30),
             (cx + w * 0.20, cy - h * 0.30), (cx + w * 0.36, cy - h * 0.02)],
            GOLD, OUTLINE)
    if label:
        st.text(cx, cy + h * 0.34, label, int(w * 0.30),
                (255, 255, 255, 255), stroke=2)


def mini_tu_flat(st, cx, cy, s=1.0, t=0.0, wave=True, shake=0.0):
    """Tu det lep trong anh: ao vang, khan xanh ngoc, quan xam, mu + xe vang."""
    dx = math.sin(t * 9) * 7 * shake
    cx += dx
    w, h = 118 * s, 168 * s          # det: rong hon, thap hon
    # chan quan xam + giay
    st.rr(cx - w * 0.34, cy + h * 0.18, cx - w * 0.04, cy + h * 0.46, 10,
          (96, 100, 112, 255), OUTLINE, 3)
    st.rr(cx + w * 0.04, cy + h * 0.18, cx + w * 0.34, cy + h * 0.46, 10,
          (96, 100, 112, 255), OUTLINE, 3)
    st.rr(cx - w * 0.40, cy + h * 0.42, cx - w * 0.02, cy + h * 0.52, 8,
          TEAL, OUTLINE, 3)
    st.rr(cx + w * 0.02, cy + h * 0.42, cx + w * 0.40, cy + h * 0.52, 8,
          TEAL, OUTLINE, 3)
    # tay vay
    if wave:
        a = -0.7 + math.sin(t * 7) * 0.45
        hx, hy = cx + w * 0.52 + math.cos(a) * 44 * s, \
            cy - h * 0.16 + math.sin(a) * 44 * s
        st.line([(cx + w * 0.40, cy - h * 0.10), (hx, hy)],
                (255, 198, 26, 255), int(26 * s))
        st.el(hx - 15 * s, hy - 15 * s, hx + 15 * s, hy + 15 * s,
              (255, 206, 170, 255), OUTLINE, 3)
    st.line([(cx - w * 0.40, cy - h * 0.10), (cx - w * 0.58, cy + h * 0.16)],
            (255, 198, 26, 255), int(26 * s))
    st.el(cx - w * 0.58 - 14 * s, cy + h * 0.16 - 14 * s,
          cx - w * 0.58 + 14 * s, cy + h * 0.16 + 14 * s,
          (255, 206, 170, 255), OUTLINE, 3)
    # than ao vang + ao trong trang + khan xanh ngoc
    st.rr(cx - w / 2, cy - h * 0.22, cx + w / 2, cy + h * 0.24, 18,
          GOLD, OUTLINE, 4)
    st.poly([(cx - w * 0.18, cy - h * 0.22), (cx + w * 0.18, cy - h * 0.22),
             (cx, cy + h * 0.20)], (255, 255, 255, 255), OUTLINE)
    st.poly([(cx - w * 0.30, cy - h * 0.24), (cx + w * 0.30, cy - h * 0.24),
             (cx + w * 0.10, cy + h * 0.02), (cx - w * 0.06, cy + h * 0.10)],
            TEAL, OUTLINE)
    # mat det: elip rong, mat chop
    fy = cy - h * 0.42
    st.el(cx - w * 0.46, fy - h * 0.20, cx + w * 0.46, fy + h * 0.20,
          (255, 214, 182, 255), OUTLINE, 4)
    blink = blink_at(t, 0.2)
    for sgn in (-1, 1):
        ex = cx + sgn * w * 0.19
        if blink:
            st.arc(ex - 13 * s, fy - 10 * s, ex + 13 * s, fy + 8 * s,
                   200, 340, OUTLINE, 5)
        else:
            st.el(ex - 13 * s, fy - 16 * s, ex + 13 * s, fy + 14 * s,
                  (255, 255, 255, 255), OUTLINE, 3)
            st.el(ex - 6 * s, fy - 7 * s, ex + 6 * s, fy + 7 * s,
                  (30, 32, 42, 255))
        st.el(cx + sgn * w * 0.34 - 11 * s, fy + 8 * s,
              cx + sgn * w * 0.34 + 11 * s, fy + 22 * s, (255, 160, 170, 160))
    st.arc(cx - 20 * s, fy + 2 * s, cx + 20 * s, fy + 30 * s, 15, 165,
           OUTLINE, 5)
    # mu xanh ngoc chi vang + xe vang tren dinh
    my = fy - h * 0.20
    st.poly([(cx - w * 0.48, my + 6 * s), (cx - w * 0.34, my - 34 * s),
             (cx + w * 0.34, my - 34 * s), (cx + w * 0.48, my + 6 * s)],
            TEAL, OUTLINE)
    st.line([(cx - w * 0.48, my + 6 * s), (cx + w * 0.48, my + 6 * s)], GOLD, 7)
    st.scooter(cx, my - 30 * s, length=104 * s, wheel=t * 2.2, shadow=False)


def postcard(st, cx, cy, w=420, t=0.0, mode="tu", shake=0.0, red_stamp=0.0,
             luggage_stamp=False, tilt=0.0):
    """Buu thiep: anh du lich + tem goc phai. mode: tu|tu_xe|xe|empty"""
    h = w * 0.68
    bob = math.sin(t * 2.6 + cx) * 4
    cy += bob
    dx = math.sin(t * 22) * 5 * shake
    cx += dx
    st.rr(cx - w / 2 + 10, cy - h / 2 + 12, cx + w / 2 + 10, cy + h / 2 + 12,
          16, (30, 34, 48, 80))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 16,
          (255, 252, 244, 255), OUTLINE, 5)
    # anh du lich ben trong
    ix0, iy0, ix1, iy1 = cx - w / 2 + 22, cy - h / 2 + 22, \
        cx + w / 2 - 22, cy + h / 2 - 46
    st.rr(ix0, iy0, ix1, iy1, 10, (150, 220, 250, 255), OUTLINE, 3)
    st.el(ix1 - 92, iy0 + 14, ix1 - 30, iy0 + 76, (255, 226, 92, 255),
          OUTLINE, 3)
    st.poly([(ix0, iy1 - 66), (ix0 + w * 0.30, iy0 + 74),
             (ix0 + w * 0.52, iy1 - 66)], (92, 196, 120, 255), OUTLINE)
    st.poly([(ix0 + w * 0.38, iy1 - 66), (ix0 + w * 0.66, iy0 + 96),
             (ix1, iy1 - 66)], (62, 176, 92, 255), OUTLINE)
    st.rr(ix0, iy1 - 66, ix1, iy1, 8, (255, 232, 170, 255), OUTLINE, 3)
    for i in range(3):  # song bien
        wy = iy1 - 48 + i * 15
        pts = [(ix0 + 24 + j * 34, wy + math.sin(j * 1.8 + t * 5) * 4)
               for j in range(int((w - 90) / 34))]
        st.line(pts, (64, 170, 220, 255), 5)
    if mode == "tu":
        mini_tu_flat(st, cx - w * 0.10, cy + h * 0.02, s=w / 420 * 1.05,
                     t=t, shake=shake)
    elif mode == "tu_xe":
        st.scooter(cx - w * 0.08, iy1 - 18, length=w * 0.52, wheel=t * 3.0)
        mini_tu_flat(st, cx - w * 0.10, cy - h * 0.10, s=w / 420 * 0.92,
                     t=t, shake=shake)
    elif mode == "xe":
        # xe vang ket o goc tem (tren phai), rung rung
        st.scooter(cx + w * 0.20, iy0 + h * 0.40, length=w * 0.40,
                   wheel=t * 6.0, tilt=math.sin(t * 18) * 7 * max(shake, 0.4),
                   shadow=False)
        st.rings(cx + w * 0.20, iy0 + h * 0.18, t, col=RED, n=2, r0=18)
    st.text(cx - w * 0.16, cy + h / 2 - 24, "DU LỊCH VUI VẺ!", int(w * 0.062),
            (150, 96, 50, 255))
    # tem goc tren phai (de len anh)
    stamp(st, cx + w / 2 - w * 0.115, cy - h / 2 + h * 0.20, w=w * 0.20,
          label="TEM", t=t, glow=(mode == "xe"))
    if luggage_stamp:
        stamp(st, cx - w / 2 + w * 0.13, cy + h / 2 - h * 0.22, w=w * 0.22,
              label="HÀNH LÝ", col=TEAL, t=t, glow=True)
    if red_stamp > 0:
        k = clamp(red_stamp)
        rw, rh = w * 0.56 * (0.6 + 0.4 * k), h * 0.30 * (0.6 + 0.4 * k)
        st.rr(cx - rw / 2, cy - rh / 2, cx + rw / 2, cy + rh / 2, 14,
              (255, 255, 255, 60), RED, 7)
        st.text(cx - w * 0.04, cy, "HOÀN HÀNG", int(w * 0.098 * (0.6 + 0.4 * k)), RED)
    return (cx, cy, w, h)


def mailbox(st, cx, gy, t=0.0, lid=0.0, shake=0.0):
    dx = math.sin(t * 24) * 4 * shake
    cx += dx
    st.shadow(cx, gy, 330)
    st.rr(cx - 26, gy - 210, cx + 26, gy, 10, (90, 96, 112, 255), OUTLINE, 4)
    st.rr(cx - 165, gy - 560, cx + 165, gy - 200, 34, RED, OUTLINE, 5)
    st.rr(cx - 165, gy - 560, cx + 165, gy - 468, 34, (196, 44, 44, 255),
          OUTLINE, 4)
    # khe bo thu + nap mo
    st.rr(cx - 118, gy - 512, cx + 118, gy - 462, 14, (70, 30, 30, 255),
          OUTLINE, 4)
    flap_y = gy - 512 - lid * 58
    st.rr(cx - 124, flap_y - 26, cx + 124, flap_y + 8, 12, GOLD, OUTLINE, 4)
    st.text(cx, gy - 392, "THÙNG THƯ", 46, (255, 255, 255, 255), stroke=3)
    st.text(cx, gy - 330, "✉", 64, (255, 232, 170, 255))
    st.rr(cx - 118, gy - 292, cx + 118, gy - 238, 12,
          (255, 252, 244, 255), OUTLINE, 3)
    st.text(cx, gy - 265, "BƯU THIẾP VÀO ĐÂY", 21, RED)


def backpack(st, cx, gy, t=0.0, open_k=0.0, clothes=0.0, s=1.0):
    w, h = 190 * s, 230 * s
    bob = math.sin(t * 4.2 + cx) * 3
    gy += bob
    st.shadow(cx, gy + 4, w * 1.05)
    st.arc(cx - 42 * s, gy - h - 44 * s, cx + 42 * s, gy - h + 30 * s,
           180, 360, OUTLINE, 10)
    st.rr(cx - w / 2, gy - h, cx + w / 2, gy, 42, (64, 150, 230, 255),
          OUTLINE, 5)
    st.rr(cx - w / 2, gy - h, cx + w / 2, gy - h + 74 * s - open_k * 46 * s,
          36, (44, 118, 196, 255), OUTLINE, 4)
    if open_k > 0.1:  # mieng ba lo mo, quan ao lo ra
        st.el(cx - w * 0.36, gy - h - 16 * s, cx + w * 0.36, gy - h + 44 * s,
              (30, 60, 100, 255), OUTLINE, 4)
        cols = [(255, 150, 60, 255), (255, 110, 160, 255), TEAL]
        for i in range(3):
            k = clamp(clothes * 1.4 - i * 0.25)
            if k <= 0:
                continue
            px = cx + (i - 1) * 52 * s
            py = gy - h - k * (98 + i * 26) * s + math.sin(t * 6 + i) * 5
            st.rr(px - 46 * s, py - 36 * s, px + 46 * s, py + 40 * s, 16,
                  cols[i], OUTLINE, 3)
    st.rr(cx - w * 0.30, gy - h * 0.52, cx + w * 0.30, gy - h * 0.14, 24,
          (255, 198, 26, 255), OUTLINE, 4)
    st.star(cx, gy - h * 0.33, 26 * s, (255, 255, 255, 255))
    for sgn in (-1, 1):
        st.rr(cx + sgn * w / 2 - (16 if sgn < 0 else -2) * s, gy - h * 0.62,
              cx + sgn * w / 2 + (2 if sgn < 0 else 16) * s, gy - h * 0.30,
              12, (44, 118, 196, 255), OUTLINE, 3)


def hand_stamp(st, cx, cy, t=0.0, press=0.0, s=1.0):
    """Con dau: tay cam go + de do, press 0..1 dap xuong."""
    cy += press * 66 * s
    st.rr(cx - 74 * s, cy, cx + 74 * s, cy + 34 * s, 10, RED, OUTLINE, 4)
    st.rr(cx - 58 * s, cy - 30 * s, cx + 58 * s, cy + 4 * s, 8,
          (146, 96, 62, 255), OUTLINE, 3)
    st.poly([(cx - 22 * s, cy - 28 * s), (cx + 22 * s, cy - 28 * s),
             (cx + 30 * s, cy - 104 * s), (cx - 30 * s, cy - 104 * s)],
            (196, 140, 88, 255), OUTLINE)
    st.el(cx - 44 * s, cy - 168 * s, cx + 44 * s, cy - 96 * s,
          (222, 168, 110, 255), OUTLINE, 4)
    st.star(cx, cy - 132 * s, 18 * s, RED)


def envelope(st, cx, cy, w=150, t=0.0, tilt=0.0):
    h = w * 0.62
    bob = math.sin(t * 5 + cx) * 5
    cy += bob
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10,
          (255, 252, 244, 255), OUTLINE, 4)
    st.poly([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
             (cx, cy + h * 0.16)], (255, 236, 200, 255), OUTLINE)
    stamp(st, cx + w * 0.34, cy - h * 0.24, w=w * 0.24, label="", t=t)
    st.heart(cx - w * 0.28, cy + h * 0.18, 20, RED)


def mailbag(st, cx, cy, t=0.0, s=1.0):
    bob = math.sin(t * 6) * 6
    cy += bob
    st.arc(cx - 56 * s, cy - 118 * s, cx + 56 * s, cy - 30 * s, 180, 360,
           OUTLINE, 10)
    st.poly([(cx - 104 * s, cy - 62 * s), (cx + 104 * s, cy - 62 * s),
             (cx + 84 * s, cy + 104 * s), (cx - 84 * s, cy + 104 * s)],
            (196, 44, 44, 255), OUTLINE)
    st.rr(cx - 104 * s, cy - 86 * s, cx + 104 * s, cy - 40 * s, 14,
          (150, 34, 34, 255), OUTLINE, 4)
    envelope(st, cx - 30 * s, cy - 96 * s, w=104 * s, t=t)
    st.text(cx, cy + 30 * s, "THƯ", 44 * s, (255, 255, 255, 255), stroke=2)


def gift(st, cx, cy, s=1.0, t=0.0, cross=False):
    bob = math.sin(t * 4.6) * 4
    cy += bob
    st.rr(cx - 62 * s, cy - 30 * s, cx + 62 * s, cy + 66 * s, 12,
          (255, 110, 160, 255), OUTLINE, 4)
    st.rr(cx - 72 * s, cy - 62 * s, cx + 72 * s, cy - 26 * s, 12,
          (232, 64, 120, 255), OUTLINE, 4)
    st.rr(cx - 13 * s, cy - 62 * s, cx + 13 * s, cy + 66 * s, 6, GOLD,
          OUTLINE, 3)
    for sgn in (-1, 1):
        st.el(cx + sgn * 44 * s - 26 * s, cy - 104 * s,
              cx + sgn * 44 * s + 26 * s, cy - 58 * s, GOLD, OUTLINE, 3)
    if cross:
        st.line([(cx - 84 * s, cy - 92 * s), (cx + 84 * s, cy + 82 * s)],
                RED, int(15 * s))
        st.line([(cx + 84 * s, cy - 92 * s), (cx - 84 * s, cy + 82 * s)],
                RED, int(15 * s))


def dust(st, cx, cy, t, n=6):
    for i in range(n):
        ph = (t * 0.9 + i / n) % 1.0
        x = cx + math.sin(i * 2.7) * 66 * ph
        y = cy - ph * 92
        r = 12 + ph * 24
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              (240, 236, 226, int(190 * (1 - ph))))


def bubbles(st, t, n=9, seed=48):
    rng = np.random.default_rng(seed)
    for i in range(n):
        bx = rng.uniform(50, 670)
        ph = (t * 0.16 + i / n) % 1.0
        by = 1010 - ph * 720
        r = 13 + (i % 4) * 6
        st.el(bx - r, by - r, bx + r, by + r, (190, 235, 255, 90),
              (255, 255, 255, 190), 3)
        st.text(bx, by, "✉", int(r * 1.1), (120, 190, 240, 220))


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 650, 1.05), (372, 640, 1.08))
CAM[6] = ((330, 680, 1.01), (392, 672, 1.04))
CAM[9] = ((360, 640, 1.03), (360, 624, 1.07))
CAM[17] = ((360, 680, 1.02), (360, 668, 1.05))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1062
    leg = math.sin(t * 7.5) * 0.9
    wave = talk(t, "wave_a", "wave_b")

    if sn == 1:
        st = Stage(_bg("buudien"))
        bubbles(st, t, n=7)
        postcard(st, 360, 660, w=500, t=t, mode="tu")
        st.sparkles(360, 470, t, n=9, rad=210)
        hand_stamp(st, 588, 402, t, press=abs(math.sin(t * 3.4)), s=0.9)
        st.badge(360, 336, "MẶT MÌNH DẸT LÉP?!", 42, RED,
                 pop=seg(lt, 0.3, 0.7))
    elif sn == 2:
        st = Stage(_bg("buudien"))
        postcard(st, 398, 536, w=356, t=t, mode="tu_xe")
        st.person("buuta", 146, gy, 396, expr="cuoi",
                  pose=talk(t, "point", "wide"), blink=blink_at(t),
                  look=0.8)
        st.tu(612, gy, 372, expr="ngac", pose="point_l",
              blink=blink_at(t, 0.4), look=-0.8)
        st.rings(398, 398, t, col=GOLD, n=3, r0=24)
        if lt > 4.5:
            st.badge(360, 332, "DÁN TEM = GỬI KÈM NGƯỜI!", 37, RED,
                     pop=seg(lt, 4.5, 4.9))
    elif sn == 3:
        st = Stage(_bg("buudien"))
        postcard(st, 452, 540, w=376, t=t, mode="tu_xe")
        st.person("na", 154, gy, 404, expr="lo",
                  pose=talk(t, "hold", "point"), blink=blink_at(t), look=0.7)
        backpack(st, 634, gy, t, s=0.84)
        bubbles(st, t, n=6)
        if lt > 4.0:
            st.badge(360, 332, "CHỤP TRÊN XE + DÁN TEM!", 38, TEAL,
                     pop=seg(lt, 4.0, 4.4))
    elif sn == 4:
        st = Stage(_bg("buudien"))
        # buu thiep truot vao khe thung thu theo chu ky
        ph = (lt % 5.0) / 5.0
        drop_k = seg(ph, 0.08, 0.52)
        card_y = lerp(438, 592, drop_k)
        lid = 1.0 - seg(ph, 0.52, 0.68)
        mailbox(st, 360, gy, t, lid=lid, shake=seg(ph, 0.55, 0.62) *
                (1 - seg(ph, 0.72, 0.9)))
        if ph < 0.60:
            postcard(st, 360, card_y, w=360, t=t, mode="tu",
                     shake=seg(ph, 0.35, 0.55))
        else:
            st.rings(360, 560, t, col=RED, n=3, r0=26)
            st.text(360, 452, "ỐI!", 54, RED, stroke=3)
        backpack(st, 128, gy, t, s=0.9)
        envelope(st, 606, 880, w=132, t=t)
        if lt > 3.2:
            st.badge(360, 306, "MÌNH CŨNG BỊ GỬI VỀ NHÀ!", 37, RED,
                     pop=seg(lt, 3.2, 3.6))
    elif sn == 5:
        st = Stage(_bg("buudien"))
        mailbox(st, 514, gy, t, lid=0.85)
        postcard(st, 514, 470, w=296, t=t, mode="tu", shake=1.0)
        st.person("bap", 164, gy, 404, expr="ngac",
                  pose=talk(t, "hug", "point"), blink=blink_at(t), look=0.8)
        st.badge(360, 312, "GỬI NGƯỜI: DẸT QUÁ!", 40, ORANGE,
                 pop=seg(lt, 1.2, 1.6))
    elif sn == 6:
        st = Stage(_bg("street"))
        st.clouds(t)
        # tui thu bay qua pho, buu thiep lo ra
        fly_x = lerp(168, 528, (lt % 5.0) / 5.0)
        fly_y = 430 + math.sin(t * 3.2) * 34
        for i in range(4):
            envelope(st, fly_x - 120 - i * 74, fly_y + 44 + i * 30,
                     w=104 - i * 12, t=t + i)
        postcard(st, fly_x + 36, fly_y - 66, w=250, t=t, mode="tu")
        mailbag(st, fly_x, fly_y + 66, t, s=0.95)
        # Na chay ve nha cho khe thu
        run_x = 360 + math.sin(t * 1.15) * 168
        st.person("na", run_x, gy - abs(math.sin(t * 8.4)) * 22, 404,
                  expr="cuoi", pose=talk(t, "push", "wide"),
                  blink=blink_at(t), look=0.6, leg=leg,
                  squash=1 - 0.04 * math.sin(t * 8.4))
        dust(st, run_x - 70, gy - 6, t, n=5)
        st.badge(360, 268, "BƯU THIẾP ĐANG VỀ NHÀ!", 38, TEAL,
                 pop=seg(lt, 0.8, 1.2))
    elif sn == 7:
        st = Stage(_bg("khethu"))
        postcard(st, 360, 626, w=326, t=t, mode="empty",
                 shake=1 - seg(lt, 2.6, 4.2))
        # Tu keo ra khoi buu thiep: nho -> nguyen ven
        k = seg(lt, 2.4, 5.2)
        tu_h = lerp(200, 416, k)
        tu_x = lerp(360, 212, k)
        tu_y = lerp(836, gy, k) - math.sin(k * math.pi) * 66
        st.tu(tu_x, tu_y, tu_h, expr="ngac" if k < 0.85 else "cuoi",
              pose="cheer" if k > 0.7 else "plead",
              blink=blink_at(t, 0.3), look=0.7,
              squash=1 - 0.16 * math.sin(k * math.pi))
        st.person("na", 556, gy, 408, expr="cuoi",
                  pose=talk(t, "push", "hold"), blink=blink_at(t), look=-0.8,
                  leg=math.sin(t * 6) * 0.35)
        if k > 0.55:
            st.sparkles(tu_x, tu_y - tu_h * 0.62, t, n=8, rad=120)
        if lt > 5.4:
            st.badge(360, 368, "TÚ BẬT RA NGUYÊN VẸN!", 38, GREEN,
                     pop=seg(lt, 5.4, 5.8))
    elif sn == 8:
        st = Stage(_bg("khethu"))
        postcard(st, 366, 548, w=396, t=t, mode="xe", shake=1.0)
        st.tu(140, gy, 392, expr="lo", pose=talk(t, "point", "plead"),
              blink=blink_at(t), look=0.8)
        st.person("na", 590, gy, 392, expr="lo",
                  pose=talk(t, "point_l", "scratch"), blink=blink_at(t, 0.5),
                  look=-0.8)
        st.text(536, 430 + math.sin(t * 9) * 6, "BÍP BÍP!", 34, RED, stroke=3)
        st.badge(330, 356, "XE KẸT Ở GÓC TEM!", 42, RED,
                 pop=seg(lt, 1.0, 1.4))
    elif sn == 9:
        st = Stage(_bg("khethu"))
        postcard(st, 360, 486, w=372, t=t, mode="xe", shake=0.85)
        st.person("bap", 128, gy, 364, expr="lo", pose="hold",
                  blink=blink_at(t), look=0.7)
        st.person("na", 360, gy, 380, expr="lo",
                  pose=talk(t, "scratch", "plead"), blink=blink_at(t, 0.4),
                  look=0.2)
        st.tu(592, gy, 364, expr="lo", pose="plead",
              blink=blink_at(t, 0.7), look=-0.7)
        if lt > 4.2:
            st.badge(360, 344, "ĐỪNG KÉO MẠNH!", 40, ORANGE,
                     pop=seg(lt, 4.2, 4.6))
    elif sn == 10:
        st = Stage(_bg("khethu"))
        stuck = 1 - seg(lt, 3.4, 7.6)
        postcard(st, 366, 548, w=396, t=t, mode="xe", shake=stuck,
                 luggage_stamp=lt > 3.0)
        if lt <= 3.2:  # tem hanh ly bay toi dan
            k = seg(lt, 0.6, 3.0)
            sx = lerp(612, 238, k)
            sy = lerp(380, 632, k) - math.sin(k * math.pi) * 90
            stamp(st, sx, sy, w=104, label="HÀNH LÝ", col=TEAL, t=t, glow=True)
        else:
            st.sparkles(238, 632, t, n=8, rad=92)
            # xe nhich dan ra khoi goc tem
            ex = lerp(480, 548, seg(lt, 3.4, 7.6))
            st.scooter(ex, 532, length=188, wheel=t * 5.0,
                       tilt=math.sin(t * 10) * 5 * stuck, shadow=False)
        st.tu(140, gy, 392, expr="cuoi", pose=talk(t, "point_up", "point"),
              blink=blink_at(t), look=0.8)
        st.person("na", 592, gy, 392, expr="cuoi",
                  pose=talk(t, "hold", "cheer"), blink=blink_at(t, 0.5),
                  look=-0.7)
        if lt > 5.6:
            st.badge(360, 356, "TEM HÀNH LÝ: XE NHÍCH RA!", 37, TEAL,
                     pop=seg(lt, 5.6, 6.0))
    elif sn == 11:
        st = Stage(_bg("khethu"))
        postcard(st, 252, 502, w=326, t=t, mode="empty")
        k = seg(lt, 0.8, 3.4)
        # xe vang bat khoi buu thiep, dap xuong san
        xe_x = lerp(360, 552, k)
        xe_y = lerp(540, gy, k) - math.sin(k * math.pi) * 190
        st.scooter(xe_x, xe_y, length=lerp(176, 272, k), wheel=t * 7.0,
                   tilt=math.sin(k * math.pi) * -14)
        k2 = seg(lt, 2.2, 4.8)
        bp_x = lerp(330, 342, k2)
        bp_y = lerp(760, gy, k2) - math.sin(k2 * math.pi) * 150
        backpack(st, bp_x, bp_y, t, s=0.88)
        st.tu(142, gy, 408, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=0.8,
              squash=1 - 0.05 * abs(math.sin(t * 6)))
        if k > 0.9:
            st.rings(552, gy - 128, t, col=GOLD, n=3, r0=26)
            st.text(552, gy - 238 + math.sin(t * 8) * 5, "BÍP!", 44, RED,
                     stroke=3)
            dust(st, 552, gy - 4, t, n=6)
        st.badge(360, 356, "XE + BA LÔ BẬT RA!", 42, GREEN,
                 pop=seg(lt, 4.6, 5.0))
    elif sn == 12:
        st = Stage(_bg("khethu"))
        postcard(st, 360, 492, w=320, t=t, mode="empty")
        st.person("bap", 178, gy, 396, expr="cuoi", pose="hug",
                  blink=blink_at(t), look=0.6)
        backpack(st, 336, gy, t, s=0.90)
        st.tu(536, gy, 404, expr="cuoi", pose=wave,
              blink=blink_at(t, 0.4), look=-0.5,
              squash=1 - 0.04 * math.sin(t * 7))
        dust(st, 636, gy - 240, t, n=7)      # phu i bui buu thiep
        st.scooter(626, gy, length=186, wheel=0.6)
        st.badge(360, 344, "GỬI NGƯỜI KÈM HÀNH LÝ!", 38, ORANGE,
                 pop=seg(lt, 1.4, 1.8))
    elif sn == 13:
        st = Stage(_bg("san"))
        st.clouds(t)
        postcard(st, 596, 512, w=236, t=t, mode="empty")
        st.scooter(96, gy, length=184, wheel=0.6)
        st.person("me", 150, gy, 404, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.8)
        st.tu(356, gy, 404, expr="lo", pose="plead",
              blink=blink_at(t, 0.4), look=-0.7)
        st.person("na", 566, gy, 384, expr="lo", pose="hold",
                  blink=blink_at(t, 0.6), look=-0.6)
        if lt > 4.0:
            st.badge(360, 366, "QUÀ DU LỊCH CỦA MẸ ĐÂU?", 37, RED,
                     pop=seg(lt, 4.0, 4.4))
    elif sn == 14:
        st = Stage(_bg("san"))
        st.clouds(t)
        st.scooter(126, gy, length=212, wheel=0.6)
        st.tu(296, gy, 408, expr="lo", pose=talk(t, "hold", "scratch"),
              blink=blink_at(t), look=0.7)
        backpack(st, 516, gy, t, open_k=seg(lt, 0.8, 2.2),
                 clothes=seg(lt, 1.6, 4.2), s=1.05)
        if lt > 4.6:
            st.badge(360, 366, "BA LÔ TOÀN QUẦN ÁO!", 40, ORANGE,
                     pop=seg(lt, 4.6, 5.0))
    elif sn == 15:
        st = Stage(_bg("san"))
        st.clouds(t)
        # bong bong nho lai: khach san + qua bi gach
        bx, by = 360, 478
        for (dx, dy, r) in [(-150, 26, 74), (0, -18, 96), (150, 26, 74),
                            (-76, 52, 66), (76, 52, 66)]:
            st.el(bx + dx - r, by + dy - r * 0.78, bx + dx + r,
                  by + dy + r * 0.78, (255, 255, 255, 242), OUTLINE, 3)
        st.rr(bx - 182, by - 66, bx - 44, by + 62, 10, (186, 226, 255, 255),
              OUTLINE, 3)
        st.poly([(bx - 194, by - 60), (bx - 113, by - 122), (bx - 32, by - 60)],
                RED, OUTLINE)
        st.text(bx - 113, by - 28, "KHÁCH SẠN", 23, INK)
        for wy in (by + 2, by + 34):
            for wx in (bx - 164, bx - 126, bx - 88):
                st.rr(wx, wy, wx + 26, wy + 24, 5, (255, 246, 200, 255),
                      OUTLINE, 2)
        gift(st, bx + 118, by + 6, s=0.92, t=t, cross=True)
        for i in range(3):
            st.el(300 + i * 34 - 13, 640 + i * 40 - 13, 300 + i * 34 + 13,
                  640 + i * 40 + 13, (255, 255, 255, 235), OUTLINE, 3)
        st.person("na", 164, gy, 404, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.8)
        st.tu(556, gy, 404, expr="ngac", pose="scratch",
              blink=blink_at(t, 0.4), look=-0.6)
        st.badge(360, 310, "QUÊN MUA QUÀ RỒI!", 42, RED,
                 pop=seg(lt, 2.2, 2.6))
    elif sn == 16:
        st = Stage(_bg("san"))
        st.clouds(t)
        postcard(st, 360, 612, w=408, t=t, mode="empty",
                 red_stamp=seg(lt, 5.2, 6.2))
        press = abs(math.sin(t * 2.6)) if lt > 3.4 else seg(lt, 2.4, 3.4) * 0.4
        hand_stamp(st, 360, 452, t, press=press, s=1.12)
        st.person("me", 134, gy, 388, expr="cuoi", pose="push",
                  blink=blink_at(t), look=0.8)
        st.tu(360, gy, 356, expr="ngac", pose="plead",
              blink=blink_at(t, 0.4), look=0.0)
        st.person("bap", 590, gy, 388, expr="ngac",
                  pose=talk(t, "point_l", "hug"), blink=blink_at(t, 0.6),
                  look=-0.8)
        if lt > 6.4:
            st.badge(360, 348, "MẸ ĐÓNG DẤU GÌ THẾ?!", 38, RED,
                     pop=seg(lt, 6.4, 6.8))
    elif sn == 17:
        st = Stage(_bg("san"))
        st.clouds(t)
        postcard(st, 348, 580, w=388, t=t, mode="empty",
                 red_stamp=seg(lt, 0.8, 2.0), shake=seg(lt, 0.8, 1.2) *
                 (1 - seg(lt, 2.2, 3.2)))
        press = seg(lt, 0.2, 0.9) * (1 - seg(lt, 1.6, 2.8))
        hand_stamp(st, 348, 402, t, press=press, s=1.12)
        st.person("me", 124, gy, 400, expr="cuoi",
                  pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.8)
        # Tu om chat xe, lui lai
        back = seg(lt, 2.0, 4.4)
        tu_x = lerp(512, 562, back)
        st.scooter(tu_x + 10, gy, length=238, wheel=t * 1.4)
        st.tu(tu_x - 58, gy, 400, expr="ngac", pose="hug",
              blink=blink_at(t, 0.4), look=-0.8,
              squash=1 - 0.05 * math.sin(t * 9) * back)
        st.badge(392, 330, "HOÀN HÀNG: GỬI TRẢ LẠI!", 38, RED,
                 pop=seg(lt, 3.6, 4.0))
    else:  # 18
        st = Stage(_bg("san"))
        st.clouds(t)
        postcard(st, 360, 472, w=336, t=t, mode="empty", red_stamp=1.0)
        st.person("me", 102, gy, 356, expr="tit", pose="cheer",
                  blink=blink_at(t), look=0.6,
                  squash=1 - 0.04 * abs(math.sin(t * 5.6)))
        st.person("na", 264, gy, 368, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=0.4,
                  squash=1 - 0.04 * abs(math.sin(t * 5.6 + 1)))
        st.tu(436, gy, 384, expr="tit", pose="cheer",
              blink=blink_at(t, 0.5), look=0.2,
              squash=1 - 0.05 * abs(math.sin(t * 5.6 + 2)))
        st.person("bap", 606, gy, 356, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.7), look=-0.5,
                  squash=1 - 0.04 * abs(math.sin(t * 5.6 + 3)))
        st.scooter(360, gy + 6, length=232, wheel=t * 3.0)
        st.rings(360, gy - 118, t, col=GOLD, n=3, r0=24)
        st.sparkles(360, 640, t, n=10, rad=250)
        if lt > 4.4:
            st.badge(360, 330, "MUA QUÀ TRƯỚC, CHỤP SAU!", 37, GREEN,
                     pop=seg(lt, 4.4, 4.8))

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
    txt = "XE48 • BƯU THIẾP GỬI CẢ NGƯỜI"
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
    rng = np.random.default_rng(48)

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

    def stamp_thump(t0, gain=0.30, pan=0.0):
        """Dong dau: thump tram + tieng go."""
        add(tone(150, 62, 0.30, gain, "sine", decay=0.13), t0, pan=pan)
        add(noise(0.09, gain * 0.55, lp=10, decay=0.045), t0, pan=pan)
        add(tone(720, 480, 0.10, gain * 0.32, "pluck", decay=0.06), t0,
            pan=pan)

    def bip(t0, count=2, pan=0.2, gain=0.10, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def doorbell(t0, gain=0.13):
        add(tone(1319, 1319, 0.34, gain, "sine", decay=0.24), t0, pan=-0.2)
        add(tone(1047, 1047, 0.44, gain, "sine", decay=0.32), t0 + 0.36,
            pan=-0.2)

    def paper(t0, dur=1.4, gain=0.11):
        add(noise(dur, gain, sweep=(6, 22), decay=dur * 0.8), t0)

    def pop(t0, gain=0.20, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.13, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def clang(t0, gain=0.16):
        """Nap thung thu kim loai."""
        for f in (1244, 1865, 2637):
            add(tone(f, f * 0.97, 0.42, gain * 0.5, "sine", decay=0.20), t0)
        add(noise(0.07, gain * 0.7, lp=5, decay=0.04), t0)

    def arp(t0, notes, gap=0.14, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.22), t0 + i * gap)

    def sparkle(t0, count=6, gain=0.08):
        notes = [1568, 2093, 2637, 2093, 3136, 2637]
        for i in range(count):
            add(tone(notes[i % len(notes)], notes[i % len(notes)], 0.4,
                     gain, "sine", decay=0.26), t0 + i * 0.3,
                pan=-0.5 + (i % 3) * 0.5)

    def cheer(t0, count=5, gain=0.09):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def engine(t0, dur=3.0, gain=0.07):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 84 + 24 * np.sin(2 * np.pi * 1.7 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph)
        add(sig * env(length, 0.3) * gain, t0)
        add(noise(dur, gain * 0.5, lp=30), t0)

    def steps(t0, dur=4.0, gain=0.09):
        for i in range(int(dur / 0.34)):
            add(noise(0.07, gain, lp=18, decay=0.04), t0 + i * 0.34,
                pan=-0.4 + (i % 2) * 0.8)

    # ---------- nhac nen ke thua NHAC-048 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-048*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        pos = 0
        while pos < n:
            seg_len = min(len(loop), n - pos)
            mix[pos:pos + seg_len] += loop[:seg_len] * 0.94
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

    asset_at("assets/sfx/SFX-189*.wav", 0.3, 0.9)      # mo man buu thiep
    asset_at("assets/sfx/SFX-190*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-191*.wav", 63.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-192*.wav", 159.4, 0.9)    # chot hai

    # ---------- SFX synth theo canh
    stamp_thump(0.5, 0.30)                             # 1 dong dau
    sparkle(1.2, 5, 0.07)
    pop(2.3, 0.15)
    paper(3.6, 1.6, 0.10)                              # 2 luat dan tem
    stamp_thump(6.2, 0.26)
    bip(8.4, 2)
    arp(10.6, [523, 659, 784], 0.14, 0.10)
    paper(13.5, 1.8, 0.11)                             # 3 Na cam buu thiep
    doorbell(16.2, 0.11)
    bip(19.4, 2, pan=-0.2)
    stamp_thump(21.2, 0.24)
    for k in range(2):                                 # 4 bo vao thung thu
        paper(23.6 + k * 5.0, 1.5, 0.12)
        clang(26.4 + k * 5.0, 0.15)
        stamp_thump(27.6 + k * 5.0, 0.22)
    bip(31.6, 2)
    clang(33.5, 0.13)                                  # 5 Bap nhin khe
    bip(35.4, 3)
    paper(38.2, 1.4, 0.10)
    cheer(40.6, 4, 0.07)
    whoosh(43.4, 1.6, 0.12, down=False)                # 6 buu thiep bay
    steps(44.2, 6.0, 0.08)
    doorbell(48.4, 0.12)
    whoosh(50.6, 1.2, 0.10, down=False)
    paper(53.5, 1.6, 0.12)                             # 7 keo Tu ra
    pop(56.8, 0.22)
    sparkle(57.4, 7, 0.08)
    cheer(60.2, 5, 0.09)
    bip(63.8, 4, gain=0.11)                            # 8 xe ket bip bip
    paper(66.4, 1.2, 0.10)
    bip(68.6, 4, gain=0.11)
    stamp_thump(71.2, 0.20)
    doorbell(73.5, 0.11)                               # 9 dung keo manh
    paper(75.6, 1.6, 0.11)
    bip(78.8, 3)
    arp(80.8, [659, 784, 988], 0.14, 0.09)
    stamp_thump(84.6, 0.28)                            # 10 dan tem hanh ly
    sparkle(85.6, 7, 0.085)
    engine(87.6, 3.4, 0.06)
    bip(91.2, 2)
    pop(93.8, 0.24)                                    # 11 xe bat ra
    whoosh(94.2, 1.0, 0.13, down=False)
    pop(96.4, 0.18, pan=0.3)
    bip(98.6, 3, gain=0.11)
    cheer(100.4, 5, 0.09)
    paper(103.5, 1.4, 0.10)                            # 12 phu i bui
    doorbell(106.2, 0.11)
    arp(108.6, [587, 740, 880], 0.15, 0.10)
    bip(111.2, 2)
    stamp_thump(113.6, 0.22)                           # 13 me ra san
    paper(116.2, 1.3, 0.10)
    arp(119.4, [523, 659, 784], 0.15, 0.09)
    paper(123.5, 1.8, 0.12)                            # 14 luc ba lo
    pop(126.2, 0.16)
    pop(128.0, 0.14, pan=0.3)
    bip(130.2, 2, gain=0.08)
    doorbell(132.5, 0.11)                              # 15 quen mua qua
    arp(135.2, [784, 659, 523], 0.17, 0.09)
    paper(138.2, 1.2, 0.10)
    stamp_thump(142.4, 0.30)                           # 16 me dong dau
    stamp_thump(145.2, 0.30)
    stamp_thump(147.8, 0.26)
    bip(149.2, 2)
    stamp_thump(151.0, 0.34)                           # 17 HOAN HANG
    clang(152.2, 0.12)
    bip(154.4, 3, gain=0.10)
    engine(156.2, 2.4, 0.055)
    doorbell(159.6, 0.12)                              # 18 ca nha cuoi
    cheer(161.2, 6, 0.09)
    bip(163.6, 3, gain=0.10)
    arp(165.0, [659, 784, 988, 1175, 1319], 0.13, 0.11)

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
    st = Stage(_bg("buudien"))
    bubbles(st, 1.6, n=8)
    postcard(st, 360, 652, w=548, t=1.6, mode="tu_xe")
    hand_stamp(st, 612, 486, 1.6, press=0.35, s=0.82)
    st.tu(148, 1184, 436, expr="ngac", pose="point", blink=0, look=0.8)
    st.person("na", 594, 1184, 404, expr="cuoi", pose="cheer", blink=0,
              look=-0.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BƯU THIẾP", (255, 214, 64)),
                                    ("GỬI CẢ NGƯỜI", (255, 255, 255)),
                                    ("DẸT LÉP?!", (255, 150, 120)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE48", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "DÁN TEM LÀ BỊ GỬI VỀ NHÀ!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(198, 44, 44, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE48.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE48"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE48.mp4", "srt": "XE48.srt",
                    "thumbnail": "XE48.jpg", "seo_json": "XE48-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE48.json",
                    "engine": "engine/render_xe48.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118,
             127.5, 136.5, 145.5, 154.5, 163.5]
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
