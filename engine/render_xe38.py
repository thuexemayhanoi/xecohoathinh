"""Render tron tap XE38 "Banh mi dai bang chuyen di" (170s, 18 canh,
kich-ban/XE38.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE32).
Gag: o banh trong cop no them mot gang moi nga re -> dai qua ba pho,
quan quanh dai phun nuoc -> khong cat duoc (cat la no gap doi) -> mo
tiec doc duong, khach be tung khuc banh ngan dan -> di thang ve lo,
mang pa te cho khach cuoi hang.
Am thanh: NHAC-038 loop + SFX synth (banh no phinh, be banh gion,
chuong lo, bip xe tren mu, nhai, reo) + SFX ke thua xe38 (149..152).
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

# Chu lo banh: ao kem + tap de + ria bac (khung "tho" cua chars.py)
chars.DESIGNS["tho"] = dict(top=(252, 244, 224, 255),
                            top_sh=(232, 214, 182, 255),
                            pants=(110, 78, 52, 255), shoe=(60, 44, 32, 255),
                            hair="grey", chubby=1.12,
                            skin=(248, 190, 150, 255))
# Khach doc duong: 3 mau ao khac nhau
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
chars.DESIGNS["khach4"] = dict(top=(150, 90, 230, 255),
                               top_sh=(122, 66, 196, 255),
                               pants=(84, 70, 120, 255),
                               shoe=(255, 214, 64, 255), hair="tuft_big",
                               chubby=0.98, skin=(246, 196, 160, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE38.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ lò bánh": (255, 214, 150)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
CRUST = (232, 164, 76, 255)
CRUST_D = (196, 122, 44, 255)
CRUST_L = (250, 205, 130, 255)
BREAD_IN = (255, 240, 205, 255)
SKY_T, SKY_B = (92, 184, 246), (222, 244, 252)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _sky(d, top=SKY_T, bot=SKY_B, y1=1280):
    for y in range(0, int(y1 * S), 4):
        k = y / (y1 * S)
        col = tuple(int(lerp(top[i], bot[i], k)) for i in range(3))
        d.rectangle([0, y, W, y + 4], fill=col + (255,))


def _bg(kind="lo", scroll=0):
    scroll_q = int(scroll // 12 * 12)
    key = ("bg38", kind, scroll_q)

    def make():
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        st = Stage(img)
        d = st.d
        _sky(d)
        # mat troi + tia
        st.el(596, 66, 676, 146, (255, 224, 92, 255), OUTLINE, 3)
        st.el(614, 84, 658, 128, (255, 240, 150, 255))
        if kind == "lo":
            # mat tien lo banh: tuong kem, mai hien soc do-trang
            st.rr(28, 250, 692, 1052, 18, (255, 238, 204, 255), OUTLINE, 4)
            for i in range(9):
                x0 = 28 + i * 74
                st.poly([(x0, 250), (x0 + 74, 250), (x0 + 62, 322),
                         (x0 + 12, 322)],
                        (232, 84, 84, 255) if i % 2 == 0 else CREAM, OUTLINE)
            st.rr(120, 150, 600, 244, 24, (150, 82, 40, 255), OUTLINE, 4)
            st.text(360, 198, "LÒ BÁNH MÌ", 58, (255, 240, 205, 255),
                    stroke=3)
            # cua so lo nuong: vom gach + lua hong
            st.rr(64, 420, 300, 760, 90, (176, 96, 62, 255), OUTLINE, 4)
            st.rr(92, 452, 272, 736, 70, (92, 44, 30, 255), OUTLINE, 3)
            for (fx, fh, fc) in [(140, 120, (255, 140, 50, 255)),
                                 (182, 168, (255, 176, 64, 255)),
                                 (224, 128, (255, 120, 44, 255))]:
                st.poly([(fx - 30, 724), (fx, 724 - fh), (fx + 30, 724)], fc)
                st.poly([(fx - 15, 724), (fx, 724 - fh * 0.62),
                         (fx + 15, 724)], (255, 224, 120, 255))
            st.rr(92, 700, 272, 736, 10, (70, 36, 26, 255))
            for i in range(3):  # o banh trong lo
                bx = 128 + i * 58
                st.el(bx - 24, 668, bx + 24, 700, CRUST, OUTLINE, 3)
                st.line([(bx - 10, 680), (bx + 2, 690)], CRUST_L, 5)
            # ke banh ben phai
            st.rr(420, 400, 660, 760, 14, (196, 138, 84, 255), OUTLINE, 4)
            for r in range(3):
                sy = 478 + r * 104
                st.rr(434, sy, 646, sy + 16, 6, (150, 98, 56, 255), OUTLINE, 3)
                for i in range(4):
                    bx = 472 + i * 48
                    st.el(bx - 21, sy - 34, bx + 21, sy - 2, CRUST, OUTLINE, 3)
                    st.line([(bx - 8, sy - 24), (bx + 4, sy - 14)], CRUST_L, 4)
            st.rr(420, 740, 660, 760, 8, (150, 98, 56, 255))
            # via he + duong
            st.rr(-10, 1052, 730, 1130, 0, (206, 200, 188, 255))
            st.rr(-10, 1130, 730, 1290, 0, (96, 104, 122, 255))
            for i in range(6):
                st.rr(30 + i * 122, 1196, 92 + i * 122, 1212, 6,
                      (255, 240, 180, 255))
        elif kind == "pho":
            # day nha pho cuon ngang (scroll)
            cols = [(255, 214, 170), (186, 226, 250), (255, 196, 196),
                    (206, 240, 206), (255, 232, 170), (220, 206, 250)]
            off = -(scroll_q % 240)
            for i in range(5):
                x0 = off + i * 240 - 60
                c = cols[(i + scroll_q // 240) % len(cols)]
                st.rr(x0, 300, x0 + 216, 1052, 10, c + (255,), OUTLINE, 4)
                st.poly([(x0 - 8, 300), (x0 + 224, 300), (x0 + 196, 244),
                         (x0 + 20, 244)], (170, 92, 66, 255), OUTLINE)
                for r in range(2):
                    for cc in range(2):
                        wx, wy = x0 + 34 + cc * 96, 356 + r * 150
                        st.rr(wx, wy, wx + 62, wy + 92, 8,
                              (170, 224, 248, 255), OUTLINE, 3)
                        st.line([(wx + 31, wy), (wx + 31, wy + 92)], OUTLINE, 3)
                st.rr(x0 + 24, 800, x0 + 192, 1052, 8, (120, 84, 60, 255),
                      OUTLINE, 3)
                st.rr(x0 + 24, 800, x0 + 192, 848, 8, (232, 84, 84, 255),
                      OUTLINE, 3)
            # cay via he
            for tx in (66, 654):
                st.rr(tx - 9, 880, tx + 9, 1052, 6, (120, 84, 52, 255),
                      OUTLINE, 3)
                for (dx, dy, r) in [(0, -70, 62), (-44, -26, 46),
                                    (44, -26, 46), (0, -16, 52)]:
                    st.el(tx + dx - r, 880 + dy - r, tx + dx + r,
                          880 + dy + r, (84, 190, 104, 255), OUTLINE, 3)
            st.rr(-10, 1052, 730, 1124, 0, (206, 200, 188, 255))
            st.rr(-10, 1124, 730, 1290, 0, (96, 104, 122, 255))
            for i in range(7):  # vach ke duong cuon
                x0 = ((i * 122 - scroll_q) % 854) - 70
                st.rr(x0, 1194, x0 + 62, 1210, 6, (255, 240, 180, 255))
        else:  # quang truong + dai phun nuoc
            cols = [(255, 224, 186), (196, 228, 252), (255, 206, 206),
                    (214, 242, 214)]
            for i in range(4):
                x0 = -30 + i * 198
                st.rr(x0, 330, x0 + 176, 900, 10,
                      cols[i % 4] + (255,), OUTLINE, 4)
                st.poly([(x0 - 6, 330), (x0 + 182, 330), (x0 + 152, 282),
                         (x0 + 24, 282)], (150, 96, 74, 255), OUTLINE)
                for r in range(2):
                    for cc in range(2):
                        wx, wy = x0 + 28 + cc * 80, 392 + r * 140
                        st.rr(wx, wy, wx + 52, wy + 80, 8,
                              (170, 224, 248, 255), OUTLINE, 3)
            # san quang truong lat gach
            st.rr(-10, 900, 730, 1290, 0, (232, 214, 188, 255))
            for i in range(7):
                st.line([(i * 122 - 60, 900), (i * 170 - 160, 1290)],
                        (206, 184, 156, 255), 4)
            for gy_ in (972, 1064, 1176):
                st.line([(-10, gy_), (730, gy_)], (206, 184, 156, 255), 4)
            # den duong hai ben
            for lx in (58, 662):
                st.line([(lx, 1052), (lx, 760)], (52, 64, 84, 255), 9)
                st.el(lx - 24, 706, lx + 24, 758, (255, 240, 170, 255),
                      OUTLINE, 3)
                st.poly([(lx - 30, 712), (lx, 676), (lx + 30, 712)],
                        TEAL, OUTLINE)
        return st.img

    return cached(key, make)


def fountain(st, cx, cy, t, s=1.0):
    """Dai phun nuoc: be tron + cot nuoc phun tia dong."""
    st.el(cx - 210 * s, cy - 34 * s, cx + 210 * s, cy + 44 * s,
          (150, 216, 246, 255), OUTLINE, 4)
    st.el(cx - 178 * s, cy - 24 * s, cx + 178 * s, cy + 30 * s,
          (196, 238, 252, 255))
    for i in range(10):  # song nuoc
        a = i / 10 * 2 * math.pi + t * 0.9
        x = cx + math.cos(a) * 140 * s
        y = cy + math.sin(a) * 20 * s
        st.arc(x - 26 * s, y - 8 * s, x + 26 * s, y + 10 * s, 15, 165,
               (255, 255, 255, 200), 4)
    st.rr(cx - 26 * s, cy - 150 * s, cx + 26 * s, cy - 6 * s, 10,
          (176, 188, 204, 255), OUTLINE, 3)
    st.el(cx - 74 * s, cy - 176 * s, cx + 74 * s, cy - 132 * s,
          (150, 216, 246, 255), OUTLINE, 3)
    st.el(cx - 20 * s, cy - 228 * s, cx + 20 * s, cy - 188 * s,
          GOLD, OUTLINE, 3)
    for i in range(12):  # tia nuoc roi
        ph = (t * 0.85 + i / 12) % 1.0
        side = 1 if i % 2 == 0 else -1
        x = cx + side * (30 + ph * 128) * s
        y = cy - (206 - ph * ph * 196) * s
        st.el(x - 6, y - 9, x + 6, y + 9, (170, 228, 252, 230))
    for i in range(8):
        ph = (t * 1.1 + i / 8) % 1.0
        x = cx + (i - 3.5) * 22 * s
        y = cy - (150 - ph * 128) * s
        st.el(x - 5, y - 8, x + 5, y + 8, (170, 228, 252, 210))


# ---------------------------------------------------------------- dao cu
def baguette(st, pts, r=34, t=0.0, glow=True, slashes=True):
    """O banh dai theo duong gap khuc pts [(x,y)...], ban kinh r.
    Ve vien toi + vo vang + vet khia sang + hao quang phat sang."""
    if len(pts) < 2:
        return
    if glow:
        for wdt, alpha in [(r * 2 + 30, 46), (r * 2 + 14, 70)]:
            st.line(pts, (255, 214, 92, alpha), wdt)
    st.line(pts, OUTLINE, r * 2 + 7)
    st.line(pts, CRUST, r * 2)
    # bong duoi + sang tren (offset theo phap tuyen trung binh doc)
    st.line([(x, y + r * 0.42) for x, y in pts], CRUST_D, r * 0.9)
    st.line([(x, y - r * 0.40) for x, y in pts], CRUST_L, r * 0.85)
    for (x, y) in (pts[0], pts[-1]):  # dau tron
        st.el(x - r, y - r, x + r, y + r, CRUST, OUTLINE, 4)
        st.el(x - r * 0.62, y - r * 0.72, x + r * 0.5, y - r * 0.1, CRUST_L)
    if slashes:
        # vet khia cheo doc theo duong, cach ~86px
        acc, nxt = 0.0, 46.0
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            seglen = math.hypot(x1 - x0, y1 - y0)
            if seglen < 1:
                continue
            ux, uy = (x1 - x0) / seglen, (y1 - y0) / seglen
            while nxt <= acc + seglen:
                k = (nxt - acc) / seglen
                cx, cy = lerp(x0, x1, k), lerp(y0, y1, k)
                px, py = -uy, ux
                st.line([(cx - ux * r * 0.55 - px * r * 0.34,
                          cy - uy * r * 0.55 - py * r * 0.34),
                         (cx + ux * r * 0.55 + px * r * 0.34,
                          cy + uy * r * 0.55 + py * r * 0.34)],
                        BREAD_IN, max(5, r * 0.30))
                nxt += 88
            acc += seglen
    if glow:
        st.sparkles(pts[len(pts) // 2][0], pts[len(pts) // 2][1] - r - 16,
                    t, n=6, rad=64)


def bread_piece(st, cx, cy, s=64, t=0.0, pate=False):
    """Khuc banh be ra: mat cat trang + vo vang."""
    bob = math.sin(t * 4.2 + cx) * 3
    cy += bob
    st.el(cx - s, cy - s * 0.52, cx + s, cy + s * 0.52, CRUST, OUTLINE, 4)
    st.el(cx - s * 0.78, cy - s * 0.38, cx + s * 0.78, cy + s * 0.38,
          BREAD_IN)
    if pate:
        st.el(cx - s * 0.62, cy - s * 0.30, cx + s * 0.62, cy + s * 0.30,
              (196, 130, 92, 255))
        st.el(cx - s * 0.4, cy - s * 0.2, cx + s * 0.2, cy + s * 0.05,
              (222, 164, 120, 255))
    st.line([(cx - s * 0.4, cy - s * 0.44), (cx - s * 0.1, cy - s * 0.2)],
            CRUST_L, 6)
    st.line([(cx + s * 0.08, cy - s * 0.46), (cx + s * 0.38, cy - s * 0.22)],
            CRUST_L, 6)


def steam(st, cx, cy, t, n=3, spread=56):
    """Hoi banh thom bay len uon luon."""
    for i in range(n):
        ph = (t * 0.55 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * spread + math.sin(t * 3 + i * 2) * 9
        y = cy - ph * 92
        r = 10 + ph * 17
        st.arc(x - r, y - r * 0.7, x + r, y + r * 0.7, 200, 340,
               (255, 255, 255, int(215 * (1 - ph))), 6)


def crumbs(st, cx, cy, t, n=9, spread=120, fall=120):
    for i in range(n):
        ph = (t * 0.8 + i * 0.37) % 1.0
        x = cx + math.sin(i * 12.9) * spread
        y = cy + ph * fall
        r = 4 + (i % 3) * 2.4
        st.el(x - r, y - r, x + r, y + r, CRUST,
              None, 1)


def pate_box(st, cx, cy, s=52, t=0.0):
    bob = math.sin(t * 5 + cx) * 2.5
    cy += bob
    st.rr(cx - s, cy - s * 0.62, cx + s, cy + s * 0.62, 12,
          (232, 120, 70, 255), OUTLINE, 4)
    st.rr(cx - s, cy - s * 0.62, cx + s, cy - s * 0.30, 10,
          (196, 84, 48, 255), OUTLINE, 3)
    st.rr(cx - s * 0.72, cy - s * 0.12, cx + s * 0.72, cy + s * 0.44, 8,
          CREAM, OUTLINE, 3)
    st.text(cx, cy + s * 0.16, "PA TÊ", int(s * 0.52), (150, 70, 36, 255))


def knife(st, cx, cy, ang=0.0, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(x, y):
        return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)

    st.poly([P(-16, 0), P(64, -13), P(104, 0), P(64, 13), P(-16, 9)],
            (216, 228, 240, 255), OUTLINE)
    st.line([P(-12, 2), P(88, 1)], (160, 176, 196, 255), 4)
    st.rr(cx + (-72 * ca) * s - 34 * s, cy + (-72 * sa) * s - 13 * s,
          cx + (-72 * ca) * s + 34 * s, cy + (-72 * sa) * s + 13 * s, 12,
          (120, 78, 46, 255), OUTLINE, 3)


def warn_board(st, cx, cy, t, prog=1.0):
    st.rr(cx - 252, cy - 92, cx + 252, cy + 92, 20, (255, 244, 214, 255),
          OUTLINE, 4)
    st.rr(cx - 252, cy - 92, cx + 252, cy - 34, 20, RED, OUTLINE, 3)
    st.text(cx, cy - 63, "CẢNH BÁO LÒ BÁNH", 34, (255, 255, 255, 255))
    st.text(cx, cy - 10, "BÁNH NỞ THÊM MỘT GANG", 33, INK)
    st.text(cx, cy + 28, "MỖI KHI QUA NGÃ RẼ!", 33, (196, 60, 40, 255))
    for i in range(3):  # 3 mui ten re sang dan
        ax = cx - 92 + i * 92
        on = prog * 3 > i + 0.4
        col = RED if on else (196, 188, 168, 255)
        st.line([(ax - 26, cy + 88), (ax + 8, cy + 88), (ax + 8, cy + 76)],
                col, 9)
        st.poly([(ax - 4, cy + 80), (ax + 22, cy + 80), (ax + 8, cy + 64)],
                col, None)


def map_board(st, cx, cy, t, turns=3):
    st.rr(cx - 196, cy - 138, cx + 196, cy + 138, 18, (240, 248, 230, 255),
          OUTLINE, 4)
    st.text(cx, cy - 106, "BẢN ĐỒ ĐƯỜNG ĐI", 30, INK)
    route = [(cx - 150, cy + 88), (cx - 150, cy - 30), (cx - 30, cy - 30),
             (cx - 30, cy + 60), (cx + 84, cy + 60), (cx + 84, cy - 44),
             (cx + 152, cy - 44)]
    st.line(route, (206, 214, 196, 255), 26)
    st.line(route, (255, 255, 255, 255), 17)
    # doan da di (vang) theo so nga re
    upto = [route[0]]
    for i in range(1, min(len(route), 2 + turns * 2)):
        upto.append(route[i])
    if len(upto) > 1:
        st.line(upto, GOLD, 11)
    st.el(cx - 168, cy + 70, cx - 132, cy + 106, GREEN, OUTLINE, 3)
    st.text(cx - 150, cy + 88, "LÒ", 19, (255, 255, 255, 255))
    for i, (px, py) in enumerate([route[1], route[3], route[5]]):
        on = turns > i
        pulse = 1 + 0.16 * math.sin(t * 6) if on else 1
        r = 21 * pulse
        st.el(px - r, py - r, px + r, py + r,
              RED if on else (196, 200, 196, 255), OUTLINE, 3)
        st.text(px, py, str(i + 1), 24, (255, 255, 255, 255))
    st.star(cx + 152, cy - 44, 22, GOLD)


def turn_arrows(st, cx, cy, t, n=3):
    for i in range(n):
        ax = cx + (i - (n - 1) / 2) * 120
        bob = math.sin(t * 4 + i * 1.4) * 6
        st.line([(ax - 34, cy + 26 + bob), (ax + 14, cy + 26 + bob),
                 (ax + 14, cy - 18 + bob)], TEAL, 13)
        st.poly([(ax - 4, cy - 26 + bob), (ax + 34, cy - 26 + bob),
                 (ax + 14, cy - 56 + bob)], TEAL, OUTLINE)


def queue_people(st, xs, gy, t, kinds=("khach", "khach2", "khach3", "khach4"),
                 h=308, eat=False):
    for i, x in enumerate(xs):
        bob = abs(math.sin(t * 3.4 + i * 1.3)) * 7
        pose = "eat" if eat else ("wave_a" if int(t * 1.6 + i) % 2 else "wave_b")
        st.person(kinds[i % len(kinds)], x, gy - bob, h,
                  expr="tit" if eat else "cuoi", pose=pose,
                  blink=blink_at(t, i * 0.31), look=0.4)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 665, 1.04), (374, 652, 1.07))
CAM[4] = ((360, 700, 1.00), (360, 694, 1.03))
CAM[6] = ((360, 690, 1.02), (360, 696, 1.05))
CAM[9] = ((360, 680, 1.02), (360, 672, 1.05))
CAM[12] = ((340, 690, 1.01), (386, 686, 1.04))
CAM[17] = ((360, 690, 1.02), (360, 694, 1.00))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1050
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9
    wave = talk(t, "wave_a", "wave_b")

    if sn <= 6:
        st = Stage(_bg("lo"))
    elif sn <= 12:
        scroll = (t - 103) * 130 if sn == 12 else 0
        st = Stage(_bg("pho", scroll))
        st.clouds(t)
    else:
        scroll = (t - 133) * 110 if sn == 15 else 0
        st = Stage(_bg("quang", scroll))
        st.clouds(t)

    if sn == 1:
        # Banh tho ra khoi cop, dai dan qua ba pho, nguoi duong ne
        k = seg(lt, 0.15, 2.2, "out")
        st.scooter(452, gy, 372, wheel=0.6)
        ex = lerp(430, 756, k)
        ey = lerp(806, 512, k)
        baguette(st, [(352, 838), (520, 700), (ex, ey)], 36, t)
        steam(st, 560, 618, t)
        st.person("khach", 556, gy, 316, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.3), look=-0.7,
                  squash=1 - 0.10 * seg(lt, 0.8, 1.6))
        st.person("khach2", 668, gy, 300, expr="ngac", pose="plead",
                  blink=blink_at(t, 0.6), look=-0.7,
                  squash=1 - 0.08 * seg(lt, 1.1, 1.9))
        st.tu(164, gy, 428, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9)
        if lt > 0.7:
            st.badge(360, 392, "DÀI QUA BA PHỐ?!", 46, RED,
                     pop=seg(lt, 0.7, 1.1))
    elif sn == 2:
        baguette(st, [(-30, 612), (300, 588), (750, 612)], 33, t)
        warn_board(st, 360, 408, t, prog=seg(lt, 1.0, 7.5))
        st.tu(170, gy, 420, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.7)
        st.person("tho", 552, gy, 424, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.4), look=-0.8)
        steam(st, 360, 540, t, n=4, spread=120)
    elif sn == 3:
        turns = 1 + int(clamp(lt / 3.2, 0, 2.99))
        grow = seg(lt, 0.6, 8.6)
        baguette(st, [(-30, 640), (lerp(180, 752, grow), 612)], 33, t)
        map_board(st, 372, 442, t, turns=turns)
        st.person("na", 158, gy, 414, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tu(576, gy, 420, expr="ngac", pose="hug",
              blink=blink_at(t), look=-0.8)
        if lt > 1.2:
            st.badge(360, 274, f"NGÃ RẼ {turns} = BÁNH DÀI THÊM!", 36,
                     TEAL, pop=seg(lt, 1.2, 1.6))
    elif sn == 4:
        # Banh quan vong quanh dai phun nuoc o quang truong (bg lo -> ve
        # dai phun nuoc truoc mat tien, banh vong quanh)
        fountain(st, 360, 836, t, s=1.0)
        ring = []
        turns_k = seg(lt, 0.4, 7.5)
        steps = 44
        for i in range(int(steps * turns_k) + 2):
            a = i / steps * 2 * math.pi * 1.0 - math.pi / 2
            ring.append((360 + math.cos(a) * 302, 742 + math.sin(a) * 128))
        if len(ring) > 2:
            baguette(st, ring, 30, t)
        tx = lerp(196, 452, seg(lt, 0.5, 8.5))
        st.scooter(tx + 196, gy + 6, 330, wheel=t * 3.2)
        st.tu(tx, gy, 416, expr="lo", pose="push", blink=blink_at(t),
              look=0.8, leg=leg * 0.7)
        if lt > 1.0:
            st.badge(360, 372, "BÁNH QUẤN QUANH QUẢNG TRƯỜNG!", 37, RED,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 5:
        baguette(st, [(756, 560), (520, 606), (336, 648)], 38, t)
        steam(st, 380, 566, t, n=4, spread=64)
        st.heart(300, 540 + math.sin(t * 3.4) * 8, 26)
        st.heart(392, 500 + math.sin(t * 3.4 + 1.6) * 8, 20,
                 (255, 140, 175, 255))
        queue_people(st, [428, 522], gy, t, h=296)
        st.person("bap", 186, gy, 436, expr="tit", pose="hug",
                  blink=blink_at(t, 0.5), look=0.7,
                  squash=1 + 0.02 * math.sin(t * 5.2))
        st.tu(650, gy, 396, expr="cuoi", pose="grip",
              blink=blink_at(t), look=-0.7)
        if lt > 1.4:
            st.badge(300, 392, "THƠM QUÁ ĐI!", 44, ORANGE,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 6:
        wob = 1 + 0.05 * math.sin(t * 9) * seg(lt, 2.0, 4.0)
        baguette(st, [(-30, 624), (360, 600), (750, 624)], 34 * wob, t)
        st.tu(182, gy, 420, expr="ngac", pose="point",
              blink=blink_at(t), look=0.8)
        knife(st, 356, 722, ang=-0.35 + 0.08 * math.sin(t * 6), s=0.95)
        if lt > 2.2:  # dau X cam cat
            pop = seg(lt, 2.2, 2.7)
            r = 58 * pop
            st.el(356 - r, 692 - r, 356 + r, 692 + r, (255, 255, 255, 60),
                  RED, 11)
            st.line([(356 - r * 0.7, 692 - r * 0.7),
                     (356 + r * 0.7, 692 + r * 0.7)], RED, 13)
        st.person("tho", 558, gy, 428, expr="lo", pose="wide",
                  blink=blink_at(t, 0.4), look=-0.8)
        if lt > 2.6:
            st.badge(360, 400, "CẮT LÀ NỞ GẤP ĐÔI!", 46, RED,
                     pop=seg(lt, 2.6, 3.0))
    elif sn == 7:
        baguette(st, [(-30, 596), (360, 572), (750, 596)], 34, t)
        queue_people(st, [254, 350, 446, 542], gy, t, h=300)
        st.person("na", 142, gy, 424, expr="cuoi", pose=wave,
                  blink=blink_at(t, 0.2), look=0.7)
        st.tu(652, gy, 392, expr="cuoi", pose=wave,
              blink=blink_at(t), look=-0.6)
        if lt > 0.8:
            st.badge(360, 402, "TIỆC BÁNH DỌC ĐƯỜNG!", 46, GREEN,
                     pop=seg(lt, 0.8, 1.2))
        steam(st, 420, 512, t, n=4, spread=110)
    elif sn == 8:
        shrink = seg(lt, 0.8, 8.8)
        ex = lerp(752, 430, shrink)
        baguette(st, [(-30, 606), (240, 584), (ex, 606)], 34, t)
        st.tu(158, gy, 428, expr="cuoi", pose=wave,
              blink=blink_at(t), look=0.8)
        queue_people(st, [392, 500, 608], gy, t, h=322, eat=True)
        for i, x in enumerate([392, 500, 608]):
            bread_piece(st, x + 58, 892 + math.sin(t * 4 + i * 2) * 6,
                        46, t + i)
        crumbs(st, 500, 660, t, n=10, spread=150)
        if lt > 1.2:
            st.badge(360, 404, "MỖI NGƯỜI BẺ MỘT KHÚC!", 43, ORANGE,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 9:
        baguette(st, [(-30, 640), (220, 622)], 30, t)
        bread_piece(st, 360, 498, 92, t)
        steam(st, 360, 408, t, n=4, spread=70)
        st.sparkles(360, 498, t, n=8, rad=128)
        st.person("na", 158, gy, 408, expr="tit", pose="eat",
                  blink=blink_at(t, 0.2), look=0.6)
        st.person("bap", 360, gy, 440, expr="cuoi", pose="wide",
                  blink=blink_at(t, 0.5), look=0.0)
        st.tu(578, gy, 414, expr="tit", pose="eat",
              blink=blink_at(t), look=-0.6)
        bread_piece(st, 214, 894, 42, t + 1)
        bread_piece(st, 512, 894, 42, t + 2)
        if lt > 1.0:
            st.badge(360, 372, "KHÚC TO NHẤT CHO ĐOÀN!", 42, ORANGE,
                     pop=seg(lt, 1.0, 1.4))
    elif sn == 10:
        baguette(st, [(-30, 600), (360, 576), (750, 600)], 32, t)
        queue_people(st, [292, 416, 540], gy, t, h=296, eat=True)
        for i, x in enumerate([292, 416, 540]):  # den flash chup anh
            if (t * 0.9 + i * 0.37) % 1.0 < 0.14:
                st.star(x + 62, 806, 30, (255, 255, 220, 255))
                st.rr(x + 38, 818, x + 86, 854, 7, (52, 64, 84, 255),
                      OUTLINE, 3)
        st.person("tho", 150, gy, 428, expr="tit", pose=wave,
                  blink=blink_at(t, 0.4), look=0.6)
        st.tu(652, gy, 396, expr="cuoi", pose=wave,
              blink=blink_at(t), look=-0.6)
        if lt > 1.0:
            st.badge(360, 400, "LÒ BÁNH NỔI TIẾNG LUÔN!", 43, GOLD,
                     tcol=(90, 58, 8, 255), pop=seg(lt, 1.0, 1.4))
    elif sn == 11:
        shrink = seg(lt, 0.6, 8.6)
        ex = lerp(560, 268, shrink)
        baguette(st, [(-30, 618), (ex, 600)], 31, t)
        tx = lerp(430, 300, seg(lt, 0.6, 8.6))
        st.scooter(tx + 152, gy + 6, 318, wheel=-t * 2.6)
        st.tu(tx, gy, 414, expr="cuoi", pose="push", blink=blink_at(t),
              look=-0.6, leg=leg * 0.7)
        st.person("na", 644, gy, 406, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.2), look=-0.8)
        crumbs(st, 300, 676, t, n=7, spread=110)
        if lt > 1.4:
            st.badge(330, 408, "BÁNH NGẮN LẠI RỒI!", 44, GREEN,
                     pop=seg(lt, 1.4, 1.8))
    elif sn == 12:
        # Di thang: bg pho cuon, mui ten thang, banh ngan trong cop
        st.tu(316, gy, 420, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.8, squash=1 + 0.012 * math.sin(t * 9))
        st.scooter(392, gy + 4, 396, wheel=t * 6.0)
        baguette(st, [(238, 842), (196, 742)], 27, t, slashes=False)
        steam(st, 196, 686, t, n=2, spread=34)
        for i in range(3):  # mui ten di thang cuon sang phai
            ax = 150 + ((t * 210 + i * 190) % 560)
            st.line([(ax - 52, 452), (ax + 26, 452)], GREEN, 15)
            st.poly([(ax + 18, 424), (ax + 66, 452), (ax + 18, 480)],
                    GREEN, OUTLINE)
        if lt > 0.8:
            st.badge(360, 356, "ĐI THẲNG — KHÔNG RẼ!", 44, TEAL,
                     pop=seg(lt, 0.8, 1.2))
    elif sn == 13:
        fountain(st, 268, 900, t, s=0.78)
        baguette(st, [(-30, 612), (420, 592), (640, 612)], 30, t)
        st.person("bap", 152, gy, 428, expr="ngac", pose="point",
                  blink=blink_at(t, 0.5), look=0.9)
        st.tu(404, gy, 412, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.8)
        st.person("khach3", 638, gy, 330, expr="cuoi", pose=wave,
                  blink=blink_at(t, 0.7), look=-0.8)
        st.rr(578, 392, 714, 452, 12, TEAL, OUTLINE, 3)
        st.text(646, 422, "ĐẦU PHỐ", 32, (255, 255, 255, 255))
        st.line([(646, 452), (646, 560)], (52, 64, 84, 255), 8)
        if lt > 1.2:
            st.badge(276, 404, "KHÁCH CUỐI HÀNG!", 40, ORANGE,
                     pop=seg(lt, 1.2, 1.6))
    elif sn == 14:
        baguette(st, [(-30, 626), (452, 604)], 29, t)
        rx = lerp(146, 290, seg(lt, 0.4, 6.5))
        st.person("tho", rx, gy - abs(math.sin(t * 8)) * 12, 424,
                  expr="lo", pose="push", blink=blink_at(t, 0.4),
                  look=0.8, leg=leg)
        pate_box(st, rx + 104, 884, 52, t)
        st.scooter(596, gy + 4, 330, wheel=0.6)
        st.tu(500, gy, 412, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-0.8)
        if lt > 1.6:
            st.badge(360, 404, "BÁNH KHÔNG PA TÊ THÌ KHÔ!", 42, RED,
                     pop=seg(lt, 1.6, 2.0))
    elif sn == 15:
        # Chay thang mang pa te toi dau pho (bg quang cuon)
        st.tu(292, gy, 420, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.9, squash=1 + 0.012 * math.sin(t * 9))
        st.scooter(372, gy + 4, 396, wheel=t * 6.4)
        baguette(st, [(216, 846), (178, 752)], 26, t, slashes=False)
        pate_box(st, 484, 780, 44, t)
        st.person("na", 648, gy, 396, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.2), look=-0.8)
        for i in range(3):
            ax = 120 + ((t * 230 + i * 190) % 540)
            st.line([(ax - 50, 446), (ax + 24, 446)], GREEN, 15)
            st.poly([(ax + 16, 418), (ax + 62, 446), (ax + 16, 474)],
                    GREEN, OUTLINE)
        if lt > 0.8:
            st.badge(330, 350, "PA TÊ TỚI ĐẦU PHỐ!", 44, TEAL,
                     pop=seg(lt, 0.8, 1.2))
    elif sn == 16:
        fountain(st, 360, 912, t, s=0.72)
        bread_piece(st, 432, 650, 82, t, pate=True)
        steam(st, 432, 568, t, n=3, spread=56)
        st.heart(432, 504 + math.sin(t * 3.6) * 8, 24)
        st.tu(176, gy, 428, expr="cuoi", pose="point",
              blink=blink_at(t), look=0.8)
        pate_box(st, 300, 806, 48, t)
        st.person("khach3", 584, gy, 402, expr="tit", pose="eat",
                  blink=blink_at(t, 0.7), look=-0.7)
        if lt > 0.8:
            st.badge(360, 404, "BÁNH KẸP PA TÊ ĐÂY!", 45, ORANGE,
                     pop=seg(lt, 0.8, 1.2))
    elif sn == 17:
        fountain(st, 360, 918, t, s=0.70)
        st.scooter(624, gy + 4, 300, wheel=0.6)
        crumbs(st, 360, 1006, t, n=8, spread=200, fall=26)
        st.tu(150, gy, 410, expr="tit", pose="hug",
              blink=blink_at(t), look=0.5)
        st.person("bap", 360, gy, 442, expr="tit", pose="hug",
                  blink=blink_at(t, 0.5), look=0.0,
                  squash=0.96 + 0.015 * math.sin(t * 3.2))
        st.person("na", 548, gy, 404, expr="tit", pose="hug",
                  blink=blink_at(t, 0.2), look=-0.5)
        steam(st, 360, 560, t, n=3, spread=90)
        if lt > 1.0:
            st.badge(360, 442, "CỐP TRỐNG • BỤNG AI CŨNG NO!", 40, GREEN,
                     pop=seg(lt, 1.0, 1.4))
    else:  # 18
        fountain(st, 360, 918, t, s=0.70)
        st.scooter(300, gy + 4, 348, wheel=0.6)
        # mau banh nho roi ra khoi cop, nay len
        fk = seg(lt, 4.6, 6.2)
        fy = lerp(812, 1018, fk * fk) - (math.sin(clamp((lt - 6.2) / 0.9) *
                                              math.pi) * 42 if lt > 6.2 else 0)
        bread_piece(st, 122, fy, 40, t)
        nod = 1 - 0.03 * max(0.0, math.sin(t * 4.4)) * seg(lt, 1.0, 2.0)
        st.tu(196, gy, 424, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.8, squash=nod)
        st.person("tho", 556, gy, 428, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.4), look=-0.7)
        if lt > 5.2:  # not bip xe tren mu
            for i in range(2):
                nx, ny = 268 + i * 44, 452 - i * 30 + math.sin(t * 6 + i) * 5
                st.el(nx - 11, ny - 8, nx + 11, ny + 8, TEAL, OUTLINE, 2)
                st.line([(nx + 10, ny), (nx + 10, ny - 34)], TEAL, 5)
        if lt > 1.2:
            st.badge(360, 404, "ĐI THẲNG VỀ NHÀ NHÉ!", 45, TEAL,
                     pop=seg(lt, 1.2, 1.6))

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
    txt = "XE38 • BÁNH MÌ DÀI BẰNG CHUYẾN ĐI"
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
    rng = np.random.default_rng(38)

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

    def swell(t0, dur=2.0, gain=0.15):
        """Banh no phinh: hoi + tone truot len, rung nhe."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 140 + 260 * (tt / dur) + 18 * np.sin(2 * np.pi * 5 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(np.sin(ph) * env(length, 0.25) * gain, t0)
        add(noise(dur, gain * 0.55, sweep=(26, 7), decay=dur * 0.8), t0)

    def crunch(t0, count=5, gain=0.17, pan=0.0):
        """Be banh gion: xung nhieu ngan sac."""
        for i in range(count):
            add(noise(0.07, gain, lp=3, decay=0.035), t0 + i * 0.24, pan=pan)
            add(noise(0.05, gain * 0.6, lp=9, decay=0.03),
                t0 + i * 0.24 + 0.05, pan=pan)

    def bell(t0, count=2, gain=0.13, pan=0.15):
        """Chuong lo banh: kim loai vang."""
        for i in range(count):
            add(tone(1568, 1560, 0.7, gain, "sine", decay=0.42),
                t0 + i * 0.42, pan=pan)
            add(tone(2349, 2340, 0.5, gain * 0.55, "sine", decay=0.3),
                t0 + i * 0.42, pan=pan)

    def pop(t0, gain=0.22, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def whoosh(t0, dur=0.9, gain=0.15, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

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

    def munch(t0, count=4, gain=0.13, pan=0.0):
        for i in range(count):
            add(noise(0.11, gain, lp=22, decay=0.07), t0 + i * 0.42, pan=pan)
            add(tone(220, 130, 0.12, gain * 0.7, "sine", decay=0.07),
                t0 + i * 0.42, pan=pan)

    def engine(t0, dur=6.0, gain=0.09):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 82 + 26 * np.sin(2 * np.pi * 1.6 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph))
        add(sig * env(length, 0.3) * gain, t0)
        add(noise(dur, gain * 0.5, lp=30), t0)

    def sniff(t0, count=3, gain=0.11):
        for i in range(count):
            add(noise(0.28, gain, sweep=(30, 8), decay=0.2), t0 + i * 0.55,
                pan=-0.25)

    # ---------- nhac nen ke thua NHAC-038 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-038*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (43, 0.98), (63, 0.96),
                     (83, 1.0), (103, 0.94), (123, 0.98), (143, 1.0),
                     (161, 0.95), (170, 0.9)]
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

    asset_at("assets/sfx/SFX-149*.wav", 0.3, 0.9)      # mo man o banh dai
    asset_at("assets/sfx/SFX-150*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-151*.wav", 43.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-152*.wav", 161.4, 0.9)    # chot hai

    # ---------- SFX synth theo canh (sfx trong JSON xoay 3 loai)
    swell(0.3, 2.2, 0.16)                              # 1 banh dai ra
    whoosh(0.5, 1.1, 0.13)
    pop(2.3, 0.18)
    bell(3.6, 2, 0.11)                                 # 2 canh bao lo
    swell(6.4, 1.8, 0.11)
    arp(10.4, [523, 659, 784], 0.14, 0.10)
    bell(13.5, 2, 0.12)                                # 3 dem nga re
    swell(15.6, 1.6, 0.12)
    pop(18.6, 0.16)
    swell(20.4, 1.6, 0.12)
    pop(22.4, 0.17)
    swell(23.5, 3.2, 0.15)                             # 4 quan quanh dai
    engine(24.2, 6.0, 0.07)
    whoosh(29.4, 1.2, 0.12)
    sniff(33.5, 4, 0.12)                               # 5 Bap ngui banh
    munch(36.4, 3, 0.11, pan=-0.3)
    cheer(39.4, 4, 0.09)
    bell(43.5, 2, 0.12)                                # 6 cam cat
    swell(45.6, 2.4, 0.13)
    pop(49.8, 0.20)
    arp(51.2, [392, 370, 349], 0.3, 0.10)
    swell(53.5, 2.0, 0.13)                             # 7 rao tiec banh
    cheer(56.4, 6, 0.10)
    bell(59.6, 2, 0.11)
    crunch(63.5, 7, 0.16)                              # 8 khach be banh
    crunch(66.6, 6, 0.15, pan=0.3)
    cheer(69.6, 5, 0.10)
    bell(73.5, 2, 0.11)                                # 9 khuc to nhat
    crunch(75.6, 5, 0.16, pan=-0.2)
    munch(78.4, 4, 0.12)
    cheer(81.0, 5, 0.10)
    swell(83.5, 2.0, 0.12)                             # 10 lo noi tieng
    bip(86.4, 2, gain=0.07, base=2637)                 # flash chup anh
    bip(88.8, 2, gain=0.07, base=2637)
    cheer(90.4, 6, 0.11)
    crunch(93.5, 6, 0.15)                              # 11 banh ngan dan
    engine(95.4, 5.0, 0.06)
    arp(100.4, [659, 784, 988], 0.14, 0.10)
    bell(103.5, 2, 0.11)                               # 12 di thang
    engine(104.2, 7.5, 0.09)
    whoosh(108.4, 1.4, 0.11, down=False)
    swell(113.5, 1.8, 0.12)                            # 13 khach cuoi hang
    cheer(116.6, 4, 0.09)
    arp(119.6, [587, 740, 880], 0.14, 0.10)
    crunch(123.5, 5, 0.14)                             # 14 chu lo chay theo
    whoosh(125.6, 1.0, 0.12)
    pop(129.6, 0.17)
    bell(133.5, 2, 0.11)                               # 15 mang pa te
    engine(134.2, 7.5, 0.09)
    whoosh(138.6, 1.4, 0.11, down=False)
    swell(143.5, 1.8, 0.12)                            # 16 pa te toi roi
    pop(146.4, 0.18)
    munch(148.2, 4, 0.13, pan=0.3)
    cheer(150.4, 5, 0.10)
    crunch(152.5, 5, 0.14)                             # 17 tiec ket thuc
    munch(155.4, 3, 0.11)
    arp(158.2, [523, 659, 784, 1047], 0.15, 0.11)
    bell(161.6, 2, 0.12)                               # 18 loi khuyen + bip
    bip(166.4, 2, pan=0.25)
    pop(167.8, 0.19)
    arp(168.2, [659, 784, 988, 1175, 1319], 0.12, 0.11)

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
    st = Stage(_bg("lo"))
    baguette(st, [(-30, 700), (360, 640), (750, 700)], 44, 1.6)
    steam(st, 420, 560, 1.6, n=4, spread=110)
    st.scooter(452, 1150, 400, wheel=0.6)
    st.tu(196, 1160, 540, expr="ngac", pose="point", blink=0, look=0.9)
    st.person("bap", 612, 1150, 452, expr="tit", pose="hug", blink=0,
              look=-0.6)
    bread_piece(st, 360, 920, 78, 1.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BÁNH MÌ DÀI", (255, 214, 64)),
                                    ("BẰNG", (255, 255, 255)),
                                    ("CHUYẾN ĐI?!", (255, 176, 92)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE38", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MỖI NGÃ RẼ, BÁNH DÀI THÊM MỘT GANG!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(196, 122, 44, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE38.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE38"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE38.mp4", "srt": "XE38.srt",
                    "thumbnail": "XE38.jpg", "seo_json": "XE38-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE38.json",
                    "engine": "engine/render_xe38.py"}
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
             138, 147.5, 156.5, 165.5]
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
