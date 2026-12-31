"""Render tron tap XE23 "Bai do xe duoi day bien" (173s, 18 canh, kich-ban/XE23.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE18).
Gag: bai bien xep xe theo so chan nguoi gui; ve vo so ghi 8 chan vi luc gui
Tu+Na+Bap+bac dung canh nhau (4 nguoi = 8 chan); goi du nhom moi lay duoc xe,
tien giu xe gap bon, ca nhom di ngang nhu cua duoc tru tien, chot di ngang quen.
Am thanh: NHAC-023 + SFX-089..092 ke thua xe23 + SFX synth bong bong nuoc/
cang cua tach/song ngam/vo so leng keng/di ngang. GIONG THOAI: HOLD cho TTS.
Ke thua Stage/sprites tu render_xe14 (tu.py/chars.py).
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
import render_xe14 as B
from render_xe14 import Stage, blink_at, FONT_B, FONT_R, W, H, FPS, S, D
from tu import OUTLINE
from render_xe01 import clamp, lerp, ease, seg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE23.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (120, 230, 170),
                 "Chú cua giữ xe": (255, 120, 90)}
TEAL = (13, 178, 160, 255)
CORAL_COLS = [(255, 120, 140, 255), (255, 150, 80, 255), (186, 120, 255, 255),
              (255, 105, 105, 255), (255, 190, 90, 255)]


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _coral_d(d, x, y, s, col):
    """San ho nhanh trong bg (toa do design, dung D())."""
    for (dx, hgt, lean) in ((-26, 74, -18), (0, 104, 4), (26, 66, 20),
                            (-12, 52, -30), (14, 88, 26)):
        pts = [(D(x + dx * s), D(y)), (D(x + (dx + lean * 0.4) * s),
               D(y - hgt * 0.55 * s)), (D(x + (dx + lean) * s), D(y - hgt * s))]
        d.line(pts, fill=col, width=max(3, int(15 * s * S)), joint="curve")
        d.ellipse([D(x + (dx + lean) * s - 11 * s), D(y - hgt * s - 11 * s),
                   D(x + (dx + lean) * s + 11 * s), D(y - hgt * s + 11 * s)],
                  fill=col, outline=OUTLINE)


def _bg(variant="reef"):
    """reef/parking/zone8/surface: duoi bien | beach: bai bien tren bo."""
    def make():
        img = Image.new("RGB", (W, H), (10, 110, 150))
        d = ImageDraw.Draw(img, "RGBA")
        if variant == "beach":
            for i in range(16):  # troi
                c = (int(lerp(96, 196, i / 15)), int(lerp(190, 240, i / 15)), 252)
                d.rectangle([0, int(D(380) * i / 16), W,
                             int(D(380) * (i + 1) / 16) + 1], fill=c)
            d.ellipse([D(566), D(36), D(670), D(140)], fill=(255, 224, 92, 255),
                      outline=(255, 176, 0, 255), width=4)
            for i in range(8):
                a = i * math.pi / 4 + 0.4
                d.line([(D(618 + math.cos(a) * 60), D(88 + math.sin(a) * 60)),
                        (D(618 + math.cos(a) * 80), D(88 + math.sin(a) * 80))],
                       fill=(255, 196, 40, 255), width=5)
            # bien + song trang
            d.rectangle([0, D(380), W, D(800)], fill=(32, 170, 205, 255))
            d.rectangle([0, D(380), W, D(440)], fill=(86, 205, 230, 255))
            for row, yy in enumerate((452, 540, 636, 726)):
                for i in range(7):
                    x = i * 112 + (row % 2) * 52
                    d.arc([D(x), D(yy), D(x + 88), D(yy + 34)], start=180,
                          end=360, fill=(255, 255, 255, 210), width=5)
            # cat + mep nuoc
            d.polygon([(0, D(792)), (D(240), D(748)), (D(500), D(786)),
                       (W, D(752)), (W, H), (0, H)], fill=(246, 222, 164, 255))
            d.polygon([(0, D(792)), (D(240), D(748)), (D(500), D(786)),
                       (W, D(752)), (W, D(800)), (D(500), D(834)),
                       (D(240), D(796)), (0, D(842))],
                      fill=(255, 250, 230, 255))
            for i in range(30):  # hat cat + vo so nho
                x = (i * 173) % 720
                y = 900 + (i * 67) % 340
                d.ellipse([D(x), D(y), D(x + 10), D(y + 5)],
                          fill=(226, 196, 130, 255))
                if i % 6 == 0:
                    d.pieslice([D(x + 22), D(y - 16), D(x + 58), D(y + 20)],
                               start=180, end=360, fill=(255, 205, 220, 255),
                               outline=OUTLINE)
            # du + cay dua hai ben
            for (px, py, s) in ((66, 880, 1.0), (664, 860, 0.9)):
                d.line([(D(px), D(py)), (D(px + 26 * s), D(py - 190 * s))],
                       fill=(140, 96, 56, 255), width=int(16 * s))
                for j in range(6):
                    a = math.pi * (0.08 + j * 0.17)
                    ex = px + 26 * s + math.cos(a) * 104 * s
                    ey = py - 190 * s - math.sin(a) * 62 * s + 34 * s
                    d.line([(D(px + 26 * s), D(py - 190 * s)),
                            (D((px + 26 * s + ex) / 2), D(ey - 30 * s)),
                            (D(ex), D(ey))], fill=(46, 166, 92, 255),
                           width=int(11 * s), joint="curve")
            return img.convert("RGBA")
        # ---- duoi bien
        top = (8, 92, 140) if variant != "surface" else (30, 150, 190)
        bot = (16, 150, 175) if variant != "surface" else (70, 200, 215)
        for i in range(24):
            c = tuple(int(lerp(top[j], bot[j], i / 23)) for j in range(3))
            d.rectangle([0, int(H * i / 24), W, int(H * (i + 1) / 24) + 1],
                        fill=c)
        # tia sang xien tu mat nuoc
        for i in range(6):
            x = -80 + i * 150
            d.polygon([(D(x), 0), (D(x + 62), 0), (D(x + 250), D(980)),
                       (D(x + 150), D(980))], fill=(190, 245, 255, 34))
        if variant == "surface":
            for i in range(8):  # mat nuoc song sanh tren cung
                x = i * 96 - 20
                d.arc([D(x), D(-26), D(x + 110), D(66)], start=0, end=180,
                      fill=(255, 255, 255, 230), width=7)
            d.ellipse([D(560), D(-70), D(700), D(60)],
                      fill=(255, 240, 160, 120))
        # da / nui san ho xa
        d.polygon([(D(-30), D(1010)), (D(90), D(760)), (D(220), D(920)),
                   (D(330), D(800)), (D(470), D(960)), (D(590), D(780)),
                   (D(750), D(980)), (D(750), D(1080)), (D(-30), D(1080))],
                  fill=(18, 116, 140, 255), outline=OUTLINE)
        d.polygon([(D(-30), D(1060)), (D(150), D(900)), (D(330), D(1020)),
                   (D(520), D(910)), (D(750), D(1040)), (D(750), D(1120)),
                   (D(-30), D(1120))], fill=(22, 138, 152, 255),
                  outline=OUTLINE)
        # cat day bien
        d.polygon([(0, D(1046)), (D(200), D(1018)), (D(460), D(1044)),
                   (W, D(1022)), (W, H), (0, H)], fill=(238, 218, 168, 255))
        d.polygon([(0, D(1046)), (D(200), D(1018)), (D(460), D(1044)),
                   (W, D(1022)), (W, D(1064)), (D(460), D(1086)),
                   (D(200), D(1060)), (0, D(1088))],
                  fill=(248, 234, 192, 255))
        if variant in ("parking", "zone8"):
            # vach o do xe tren cat
            for i in range(5):
                x = 36 + i * 144
                d.line([(D(x), D(1096)), (D(x - 26), H)],
                       fill=(255, 255, 255, 200), width=6)
            d.line([(0, D(1096)), (W, D(1096))], fill=(255, 255, 255, 200),
                   width=6)
        for i in range(26):  # hat cat + sao bien
            x = (i * 173) % 720
            y = 1080 + (i * 53) % 180
            d.ellipse([D(x), D(y), D(x + 12), D(y + 6)],
                      fill=(220, 196, 140, 255))
            if i % 7 == 0:
                cx, cy = x + 30, y - 8
                pts = []
                for j in range(10):
                    a = -math.pi / 2 + j * math.pi / 5
                    r = 20 if j % 2 == 0 else 9
                    pts.append((D(cx + math.cos(a) * r), D(cy + math.sin(a) * r)))
                d.polygon(pts, fill=(255, 170, 80, 255), outline=OUTLINE)
        # san ho + rong hai ben
        _coral_d(d, 58, 1064, 1.15, CORAL_COLS[0])
        _coral_d(d, 668, 1072, 1.05, CORAL_COLS[2])
        _coral_d(d, 140, 1096, 0.8, CORAL_COLS[1])
        _coral_d(d, 596, 1100, 0.75, CORAL_COLS[3])
        for (px, s) in ((104, 1.0), (628, 0.9), (36, 0.7), (700, 0.75)):
            for j in range(3):
                pts = [(D(px + j * 16 - 16), D(1086 - k * 52 * s))
                       for k in range(5)]
                pts = [(x + D(math.sin(k * 1.4 + px) * 14 * s), y)
                       for k, (x, y) in enumerate(pts)]
                d.line(pts, fill=(34, 180, 120, 255), width=int(11 * s),
                       joint="curve")
        return img.convert("RGBA")
    return B.cached((f"bg23{variant}",), make)


# ---------------------------------------------------------------- dao cu XE23
def bubbles(st, t, n=16, y0=400, y1=1120, x0=30, x1=690, speed=0.16):
    for i in range(n):
        k = (t * speed + (i * 0.618) % 1.0) % 1.0
        x = lerp(x0, x1, (i * 0.37) % 1.0) + math.sin(t * 2.6 + i * 1.9) * 14
        y = lerp(y1, y0, k)
        r = 6 + (i % 4) * 4 + k * 6
        st.el(x - r, y - r, x + r, y + r, (190, 240, 255, 52),
              (255, 255, 255, 200), 2)
        st.el(x - r * 0.45, y - r * 0.55, x - r * 0.05, y - r * 0.15,
              (255, 255, 255, 220), outline=None)


def fish(st, cx, cy, s, col, t, direction=1):
    wag = math.sin(t * 9 + cx * 0.05) * 8 * s
    st.poly([(cx - direction * 30 * s, cy),
             (cx - direction * 58 * s, cy - 22 * s + wag),
             (cx - direction * 58 * s, cy + 22 * s + wag)], col, OUTLINE)
    st.el(cx - 38 * s, cy - 21 * s, cx + 42 * s, cy + 21 * s, col, OUTLINE, 3)
    st.poly([(cx - 6 * s, cy - 18 * s), (cx + 10 * s, cy - 36 * s),
             (cx + 20 * s, cy - 16 * s)], col, OUTLINE)
    ex = cx + direction * 24 * s
    st.el(ex - 6 * s, cy - 9 * s, ex + 6 * s, cy + 3 * s,
          (255, 255, 255, 255), OUTLINE, 2)
    st.el(ex - 2.5 * s, cy - 6 * s, ex + 2.5 * s, cy - 1 * s,
          (24, 28, 40, 255), outline=None)
    st.arc(cx + direction * 8 * s - 12 * s, cy - 14 * s,
           cx + direction * 8 * s + 12 * s, cy + 14 * s,
           100 if direction > 0 else -80, 260 if direction > 0 else 80,
           OUTLINE, 3)


def fish_school(st, t, n=6, y0=430, burst=None):
    cols = [(255, 190, 70, 255), (255, 130, 160, 255), (110, 210, 255, 255),
            (150, 235, 170, 255)]
    for i in range(n):
        k = (t * 0.055 + i * 0.16) % 1.25 - 0.12
        x = lerp(-80, 800, k)
        y = y0 + (i % 3) * 64 + math.sin(t * 3 + i * 1.7) * 16
        if burst is not None:  # ca tan loan quanh diem va cham
            bx, by, bk = burst
            a = i * 2.4 + 0.6
            x = bx + math.cos(a) * (70 + bk * 190) + math.sin(t * 7 + i) * 16
            y = by + math.sin(a) * (46 + bk * 110) - bk * 60
            fish(st, x, y, 0.85, cols[i % 4], t + i,
                 direction=1 if math.cos(a) >= 0 else -1)
        else:
            fish(st, x, y, 0.8 + (i % 3) * 0.14, cols[i % 4], t + i)


def dome(st, gx, gy, h):
    """Bong bong lan trong suot quanh dau (khong che mat/mu).
    Ve tren overlay roi alpha_composite (ImageDraw khong blend alpha)."""
    cy = gy - h * 0.79
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    d.ellipse([D(gx - h * 0.34), D(cy - h * 0.27), D(gx + h * 0.34),
               D(cy + h * 0.27)], fill=(185, 238, 255, 30),
              outline=(255, 255, 255, 220), width=3)
    d.arc([D(gx - h * 0.27), D(cy - h * 0.22), D(gx + h * 0.10),
           D(cy + h * 0.05)], start=150, end=265,
          fill=(255, 255, 255, 240), width=4)
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")


def scooter_icon(st, cx, base_y, s, col, t=0.0, flip=1):
    """Xe may don gian mau khac cho doan xe dau (Tu dung sprite vang)."""
    bob = math.sin(t * 2.4 + cx) * 2
    by = base_y + bob
    st.shadow(cx, base_y + 4, 150 * s, 40)
    for dx in (-46, 48):
        st.el(cx + (dx - 24) * s, by - 48 * s, cx + (dx + 24) * s, by,
              (36, 40, 54, 255), OUTLINE, 3)
        st.el(cx + (dx - 10) * s, by - 34 * s, cx + (dx + 10) * s, by - 14 * s,
              (210, 220, 232, 255), OUTLINE, 2)
    st.poly([(cx - 58 * s, by - 34 * s), (cx - 30 * s, by - 78 * s),
             (cx + 26 * s, by - 80 * s), (cx + 58 * s, by - 44 * s),
             (cx + 40 * s, by - 30 * s), (cx - 34 * s, by - 28 * s)], col,
            OUTLINE)
    st.rr(cx - 44 * s, by - 96 * s, cx + 22 * s, by - 76 * s, 10 * s,
          (36, 40, 54, 255), OUTLINE, 3)  # yen den
    hx = cx + flip * 52 * s
    st.line([(cx + flip * 38 * s, by - 66 * s), (hx, by - 112 * s)],
            OUTLINE, max(4, int(9 * s)))
    st.line([(hx - 20 * s, by - 116 * s), (hx + 20 * s, by - 116 * s)],
            OUTLINE, max(4, int(8 * s)))
    for sgn in (-1, 1):  # 2 guong
        mx = hx + sgn * 26 * s
        st.line([(hx + sgn * 12 * s, by - 114 * s), (mx, by - 140 * s)],
                OUTLINE, 4)
        st.el(mx - 13 * s, by - 158 * s, mx + 13 * s, by - 132 * s,
              (190, 235, 255, 255), OUTLINE, 3)
    st.el(cx + flip * 44 * s - 12 * s, by - 96 * s,
          cx + flip * 44 * s + 12 * s, by - 72 * s,
          (255, 240, 170, 255), OUTLINE, 3)


def shell_ticket(st, cx, cy, s, t, num="8", glow=0.0):
    """Ve giu xe vo so: quat so + so chan ghi tren ve."""
    if glow > 0:
        for rr_ in (88, 104):
            r = (rr_ + 8 * math.sin(t * 6)) * s
            st.arc(cx - r, cy - r * 0.92, cx + r, cy + r * 0.92, 0, 360,
                   (255, 230, 130, 255), 4)
    sway = math.sin(t * 3.2) * 0.06
    pts = []
    for i in range(13):
        a = math.pi + i * math.pi / 12 + sway
        pts.append((cx + math.cos(a) * 74 * s, cy + 34 * s + math.sin(a) * 78 * s))
    st.poly(pts + [(cx + 20 * s, cy + 52 * s), (cx - 20 * s, cy + 52 * s)],
            (255, 214, 196, 255), OUTLINE)
    for i in range(7):
        a = math.pi + (i + 0.5) * math.pi / 7 + sway
        st.line([(cx, cy + 40 * s),
                 (cx + math.cos(a) * 70 * s, cy + 34 * s + math.sin(a) * 74 * s)],
                (240, 150, 140, 255), max(3, int(6 * s)))
    st.el(cx - 34 * s, cy - 38 * s, cx + 34 * s, cy + 30 * s,
          (255, 250, 235, 255), (232, 64, 64, 255), 4)
    st.text(cx, cy - 2 * s, num, int(52 * s), (232, 64, 64, 255), stroke=2)
    st.text(cx, cy + 66 * s, "CHÂN", int(24 * s), (150, 70, 60, 255), stroke=1)


def crab(st, cx, base_y, s, t, expr="cuoi", claw_l=0.5, claw_r=0.5,
         hold=None, point_r=False, hat=True, squash=1.0):
    """Chu cua giu xe: than cam do, 2 cang kep tach tach, 6 chan bo,
    mu giu xe xanh ngoc. hold=(x,y) diem cang trai kep giu do vat."""
    bob = math.sin(t * 3.4 + cx * 0.02) * 5 * s
    cy = base_y - 92 * s * squash + bob
    st.shadow(cx, base_y + 6, 300 * s, 46)
    # chan bo 3 moi ben, buoc ngang
    for sgn in (-1, 1):
        for i in range(3):
            step = math.sin(t * 7 + i * 2.1 + (0 if sgn < 0 else 1.0)) * 10 * s
            hx = cx + sgn * (66 + i * 14) * s
            kx = cx + sgn * (128 + i * 22) * s
            fx = cx + sgn * (150 + i * 30) * s + step
            st.line([(hx, cy + 34 * s), (kx, cy + 66 * s), (fx, base_y)],
                    (214, 84, 52, 255), max(5, int(15 * s)))
            st.line([(hx, cy + 34 * s), (kx, cy + 66 * s), (fx, base_y)],
                    (240, 120, 72, 255), max(3, int(8 * s)))
    # cang
    def claw(sgn, open_k, target=None):
        if target is not None:
            px, py = target
            ax, ay = cx + sgn * 78 * s, cy + 6 * s
            st.line([(ax, ay), ((ax + px) / 2, min(ay, py) - 26 * s), (px, py)],
                    (214, 84, 52, 255), max(6, int(20 * s)))
        elif point_r and sgn > 0:
            px, py = cx + 196 * s, cy - 58 * s + math.sin(t * 5) * 8 * s
            st.line([(cx + 78 * s, cy + 6 * s), (cx + 140 * s, cy - 34 * s),
                     (px, py)], (214, 84, 52, 255), max(6, int(20 * s)))
        else:
            lift = math.sin(t * 4.4 + (0 if sgn < 0 else 1.6)) * 12 * s
            px, py = cx + sgn * 168 * s, cy - 66 * s + lift
            st.line([(cx + sgn * 78 * s, cy + 6 * s),
                     (cx + sgn * 132 * s, cy - 22 * s), (px, py)],
                    (214, 84, 52, 255), max(6, int(20 * s)))
        # kep: 2 nua mo/dong theo open_k
        a0 = -0.5 * sgn
        for part in (-1, 1):
            a = a0 + part * (0.18 + 0.5 * open_k) + (0 if sgn > 0 else math.pi)
            ex = px + math.cos(a) * 62 * s
            ey = py + math.sin(a) * 62 * s - 14 * s
            mx = px + math.cos(a) * 30 * s - math.sin(a) * part * 20 * s
            my = py + math.sin(a) * 30 * s + math.cos(a) * part * 20 * s - 8 * s
            st.poly([(px, py), (mx, my), (ex, ey)], (240, 96, 60, 255), OUTLINE)
        st.el(px - 30 * s, py - 30 * s, px + 30 * s, py + 30 * s,
              (248, 120, 76, 255), OUTLINE, 3)
        return (px, py)
    claw(-1, claw_l, hold)
    claw(1, claw_r)
    # than
    st.el(cx - 108 * s, cy - 74 * s * squash, cx + 108 * s, cy + 62 * s,
          (248, 120, 76, 255), OUTLINE, 4)
    st.el(cx - 108 * s, cy - 74 * s * squash, cx + 30 * s, cy + 20 * s,
          (255, 150, 100, 255), outline=None)
    for i in range(5):  # dom tren mai
        dx = (i - 2) * 38 * s
        st.el(cx + dx - 12 * s, cy - 58 * s + abs(i - 2) * 8 * s,
              cx + dx + 12 * s, cy - 36 * s + abs(i - 2) * 8 * s,
              (232, 84, 52, 255), outline=None)
    st.el(cx - 62 * s, cy + 6 * s, cx + 62 * s, cy + 58 * s,
          (255, 224, 196, 255), outline=None)  # bung kem
    if hat:  # mu giu xe xanh ngoc nho giua hai mat + huy hieu P
        hy = cy - 78 * s * squash
        st.rr(cx - 52 * s, hy - 36 * s, cx + 52 * s, hy + 6 * s, 16 * s,
              TEAL, OUTLINE, 3)
        st.rr(cx - 62 * s, hy, cx + 62 * s, hy + 18 * s, 9 * s,
              (10, 140, 128, 255), OUTLINE, 3)
        st.el(cx - 16 * s, hy - 32 * s, cx + 16 * s, hy, (255, 214, 64, 255),
              OUTLINE, 2)
        st.text(cx, hy - 15 * s, "P", int(25 * s), (120, 70, 0, 255))
    # mat tren cuong (ve sau mu de khong bi che)
    for sgn in (-1, 1):
        ex = cx + sgn * 42 * s
        ey = cy - 108 * s * squash + math.sin(t * 5 + sgn) * 4 * s
        st.line([(cx + sgn * 30 * s, cy - 62 * s), (ex, ey + 16 * s)],
                (214, 84, 52, 255), max(4, int(11 * s)))
        r = (27 if expr == "ngac" else 23) * s
        st.el(ex - r, ey - r, ex + r, ey + r, (255, 255, 255, 255), OUTLINE, 3)
        pr = r * (0.36 if expr == "ngac" else 0.46)
        st.el(ex - pr, ey - pr, ex + pr, ey + pr, (24, 28, 40, 255),
              outline=None)
        st.el(ex - pr * 0.4, ey - pr * 0.7, ex + pr * 0.3, ey,
              (255, 255, 255, 255), outline=None)
    # ma + mieng
    for sgn in (-1, 1):
        st.el(cx + sgn * 66 * s - 18 * s, cy - 6 * s,
              cx + sgn * 66 * s + 18 * s, cy + 16 * s,
              (255, 150, 150, 200), outline=None)
    if expr == "ngac":
        st.el(cx - 17 * s, cy - 8 * s, cx + 17 * s, cy + 26 * s,
              (120, 40, 40, 255), OUTLINE, 3)
    elif expr == "tit":
        st.arc(cx - 34 * s, cy - 22 * s, cx + 34 * s, cy + 26 * s, 15, 165,
               OUTLINE, max(3, int(7 * s)))
    else:
        st.arc(cx - 30 * s, cy - 26 * s, cx + 30 * s, cy + 24 * s, 20, 160,
               OUTLINE, max(3, int(7 * s)))
    return (cx, cy)


def octopus(st, cx, base_y, s, t, col=(186, 120, 255, 255), expr="cuoi"):
    bob = math.sin(t * 3.0 + cx * 0.03) * 7 * s
    cy = base_y - 120 * s + bob
    st.shadow(cx, base_y + 6, 230 * s, 40)
    for i in range(8):  # 8 xuc tu uon song
        dx = (i - 3.5) * 30 * s
        pts = []
        for j in range(6):
            k = j / 5
            pts.append((cx + dx * (1 + k * 0.55)
                        + math.sin(t * 5.2 + i * 1.3 + k * 4.4) * 15 * s * k,
                        cy + 52 * s + k * (base_y - cy - 52 * s)))
        st.line(pts, col, max(5, int(19 * s)))
        ex, ey = pts[-1]
        st.el(ex - 11 * s, ey - 11 * s, ex + 11 * s, ey + 11 * s, col, OUTLINE, 2)
    st.el(cx - 88 * s, cy - 104 * s, cx + 88 * s, cy + 66 * s, col, OUTLINE, 4)
    st.el(cx - 88 * s, cy - 104 * s, cx + 16 * s, cy - 6 * s,
          (255, 255, 255, 70), outline=None)
    for i in range(6):
        dx = (i - 2.5) * 30 * s
        st.el(cx + dx - 9 * s, cy - 84 * s + abs(i - 2.5) * 7 * s,
              cx + dx + 9 * s, cy - 66 * s + abs(i - 2.5) * 7 * s,
              (255, 255, 255, 130), outline=None)
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 36 * s, cy - 26 * s
        st.el(ex - 20 * s, ey - 24 * s, ex + 20 * s, ey + 24 * s,
              (255, 255, 255, 255), OUTLINE, 3)
        st.el(ex - 9 * s, ey - 10 * s, ex + 9 * s, ey + 10 * s,
              (24, 28, 40, 255), outline=None)
        st.el(cx + sgn * 58 * s - 15 * s, cy + 8 * s,
              cx + sgn * 58 * s + 15 * s, cy + 28 * s,
              (255, 160, 200, 190), outline=None)
    if expr == "ngac":
        st.el(cx - 14 * s, cy + 12 * s, cx + 14 * s, cy + 42 * s,
              (110, 50, 130, 255), OUTLINE, 3)
    else:
        st.arc(cx - 26 * s, cy - 2 * s, cx + 26 * s, cy + 42 * s, 20, 160,
               OUTLINE, max(3, int(7 * s)))
    return (cx, cy)


def zone_sign(st, cx, cy, num, col, t, glow=0.0, s=1.0):
    """Bien khu theo so chan: cot + bang + hinh ban chan."""
    if glow > 0:
        for rr_ in (112, 128):
            r = (rr_ + 7 * math.sin(t * 6)) * s
            st.arc(cx - r, cy - r * 0.72, cx + r, cy + r * 0.72, 0, 360,
                   (255, 235, 140, 255), 4)
    st.rr(cx - 9 * s, cy + 40 * s, cx + 9 * s, cy + 190 * s, 6 * s,
          (120, 80, 48, 255), OUTLINE, 3)
    st.rr(cx - 96 * s, cy - 66 * s, cx + 96 * s, cy + 52 * s, 20 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - 96 * s, cy - 66 * s, cx + 96 * s, cy - 24 * s, 20 * s,
          col, outline=None)
    st.text(cx, cy - 44 * s, f"KHU {num} CHÂN", int(33 * s),
            (255, 255, 255, 255), stroke=2)
    # ban chan nho x num (toi da 8, 2 hang)
    n = int(num)
    for i in range(n):
        row, col_i = divmod(i, 4)
        fx = cx + (col_i - (min(n, 4) - 1) / 2) * 40 * s
        fy = cy + (2 + row * 34) * s
        st.el(fx - 11 * s, fy - 15 * s, fx + 11 * s, fy + 13 * s,
              (90, 70, 60, 255), outline=None)
        for j in range(3):
            st.el(fx + (j - 1) * 11 * s - 5 * s, fy - 24 * s,
                  fx + (j - 1) * 11 * s + 5 * s, fy - 14 * s,
                  (90, 70, 60, 255), outline=None)


def coral_gate(st, cx, base_y, open_k, t):
    """Rao san ho mo khi du 8 chan (2 canh truot sang hai ben)."""
    for sgn in (-1, 1):
        gx = cx + sgn * (30 + open_k * 150)
        for i in range(4):
            x = gx + sgn * i * 34
            hgt = 150 - i * 16
            sway = math.sin(t * 3 + i + sgn) * 5
            st.line([(x, base_y), (x + sway, base_y - hgt * 0.6),
                     (x + sway * 1.6, base_y - hgt)],
                    CORAL_COLS[i % 4], 17)
            st.el(x + sway * 1.6 - 13, base_y - hgt - 13,
                  x + sway * 1.6 + 13, base_y - hgt + 13,
                  CORAL_COLS[i % 4], OUTLINE, 2)
        st.line([(gx - sgn * 8, base_y - 62), (gx + sgn * 118, base_y - 62)],
                (150, 100, 60, 255), 11)


def price_board(st, cx, cy, t, crossed=0.0, s=1.0):
    """Bang gia giu xe theo so chan; crossed 0..1 gach dong 8 chan."""
    st.rr(cx - 10 * s, cy + 96 * s, cx + 10 * s, cy + 240 * s, 6 * s,
          (120, 80, 48, 255), OUTLINE, 3)
    st.rr(cx - 168 * s, cy - 118 * s, cx + 168 * s, cy + 108 * s, 24 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - 168 * s, cy - 118 * s, cx + 168 * s, cy - 64 * s, 24 * s,
          (232, 64, 64, 255), outline=None)
    st.text(cx, cy - 90 * s, "GIÁ GIỮ XE", int(40 * s), (255, 255, 255, 255),
            stroke=2)
    st.text(cx, cy - 28 * s, "2 CHÂN = 1 VỎ SÒ", int(30 * s),
            (24, 28, 40, 255))
    st.text(cx, cy + 26 * s, "8 CHÂN = 4 VỎ SÒ!", int(33 * s),
            (232, 64, 64, 255), stroke=1)
    if crossed > 0.05:
        x1 = lerp(cx - 148 * s, cx + 148 * s, clamp(crossed))
        st.line([(cx - 148 * s, cy + 44 * s), (x1, cy + 8 * s)],
                (232, 64, 64, 255), max(5, int(11 * s)))
        if crossed > 0.55:
            st.badge(cx, cy + 82 * s, "GIẢM MỘT NỬA!", int(34 * s),
                     (13, 148, 138, 255), pop=abs(math.sin(t * 4)) * 0.6)


def shell_coins(st, pts, t, s=1.0):
    for i, (x, y) in enumerate(pts):
        yy = y + math.sin(t * 4.4 + i * 1.8) * 9
        st.el(x - 26 * s, yy - 22 * s, x + 26 * s, yy + 22 * s,
              (255, 224, 170, 255), OUTLINE, 3)
        for j in range(-2, 3):
            st.line([(x, yy + 16 * s), (x + j * 11 * s, yy - 18 * s)],
                    (240, 170, 110, 255), 4)


def count_badge(st, cx, cy, txt, col, pop=0.5, size=44):
    st.badge(cx, cy, txt, size, col, pop=pop)


def sideways_arrows(st, cx, cy, t, wdt=170):
    """Mui ten hai chieu nhap nhay chi di ngang."""
    off = math.sin(t * 4.6) * 18
    for sgn in (-1, 1):
        x = cx + sgn * wdt + off * sgn
        st.line([(cx + sgn * 40, cy), (x, cy)], (255, 214, 64, 235), 10)
        st.poly([(x + sgn * 34, cy), (x, cy - 20), (x, cy + 20)],
                (255, 214, 64, 255), OUTLINE)


def notebook(st, cx, cy, t, s=1.0):
    st.rr(cx - 74 * s, cy - 92 * s, cx + 74 * s, cy + 92 * s, 14 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.line([(cx, cy - 92 * s), (cx, cy + 92 * s)], (200, 190, 170, 255), 4)
    for i in range(5):
        yy = cy + (-58 + i * 30) * s
        st.line([(cx - 58 * s, yy), (cx - 14 * s, yy)],
                (120, 170, 220, 255), 5)
        st.line([(cx + 14 * s, yy), (cx + 58 * s, yy)],
                (120, 170, 220, 255), 5)
    # but chi dang viet + hinh cua nho
    px = cx + 30 * s + math.sin(t * 6.5) * 16 * s
    py = cy - 34 * s + math.cos(t * 6.5) * 10 * s
    st.line([(px, py), (px + 44 * s, py - 58 * s)], (255, 170, 40, 255),
            max(5, int(13 * s)))
    st.poly([(px - 8 * s, py + 10 * s), (px + 8 * s, py - 4 * s),
             (px - 2 * s, py - 12 * s)], (60, 50, 44, 255), outline=None)
    st.el(cx - 52 * s, cy + 34 * s, cx - 14 * s, cy + 66 * s,
          (248, 120, 76, 255), OUTLINE, 2)
    for sgn in (-1, 1):
        st.el(cx - 33 * s + sgn * 24 * s - 11 * s, cy + 20 * s,
              cx - 33 * s + sgn * 24 * s + 11 * s, cy + 42 * s,
              (248, 120, 76, 255), OUTLINE, 2)


def thought_bubble(st, cx, cy, rx, ry):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    d.ellipse([D(cx - rx), D(cy - ry), D(cx + rx), D(cy + ry)],
              fill=(240, 250, 255, 105), outline=(255, 255, 255, 240), width=4)
    for (dx, dy, r) in ((-rx * 0.72, ry * 0.86, 26), (-rx * 0.95, ry * 1.12, 16)):
        d.ellipse([D(cx + dx - r), D(cy + dy - r), D(cx + dx + r),
                   D(cy + dy + r)], fill=(240, 250, 255, 130),
                  outline=(255, 255, 255, 240), width=3)
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.12), (356, 672, 1.20))
CAM[7] = ((360, 700, 1.04), (364, 696, 1.10))
CAM[10] = ((360, 700, 1.00), (360, 694, 1.05))
CAM[16] = ((360, 690, 1.05), (360, 660, 1.02))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (1, 14):
        cx += math.sin(t * 21) * 3
        cy += math.cos(t * 25) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    if sn <= 6:
        variant = "reef"
    elif sn <= 12:
        variant = "parking"
    elif sn <= 15:
        variant = "zone8"
    elif sn == 16:
        variant = "surface"
    else:
        variant = "beach"
    st = Stage(_bg(variant))
    gy = 1070
    bob = math.sin(t * 4.2) * 7
    swim_leg = math.sin(t * 6.0) * 0.8
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    claw_open = 0.5 + 0.5 * math.sin(t * 9.0)  # cang kep tach tach
    if variant != "beach":
        fish_school(st, t, n=6, y0=440)
        bubbles(st, t, n=12, y0=430, speed=0.13)

    if sn == 1:  # hook: cua kep ve vo so dua Tu
        k = seg(lt, 0.2, 2.6)
        scooter_icon(st, 104, gy + 30, 1.55, (110, 190, 240, 255), t)
        scooter_icon(st, 640, gy + 34, 1.45, (255, 150, 170, 255), t)
        st.tu(216, gy + bob, 452, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, leg=swim_leg, t=t)
        dome(st, 216, gy + bob, 452)
        tx, ty = lerp(520, 438, k), lerp(690, 712, k) + math.sin(t * 5) * 8
        crab(st, 548, gy + 18, 1.02, t, expr="cuoi",
             claw_l=claw_open, claw_r=1 - claw_open, hold=(tx + 52, ty + 30))
        shell_ticket(st, tx, ty, 1.05, t, "8", glow=0.9)
        st.sparkles(tx, ty - 30, t, n=6, rad=104)
        st.badge(350, 252, "VÉ GIỮ XE BẰNG VỎ SÒ?!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na chi 3 khu 2/4/8 chan
        for i, (num, col) in enumerate((("2", (64, 170, 90, 255)),
                                        ("4", (64, 130, 220, 255)),
                                        ("8", (232, 100, 60, 255)))):
            glow = 1.0 if int(lt / 2.6) % 3 == i else 0.0
            zone_sign(st, 128 + i * 232, 432, num, col, t, glow=glow, s=0.92)
        scooter_icon(st, 642, gy + 34, 1.4, (170, 140, 255, 255), t)
        st.person("na", 176, gy + bob * 0.6, 424, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0, leg=swim_leg)
        dome(st, 176, gy + bob * 0.6, 424)
        st.tu(420, gy - bob * 0.5, 436, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.7, leg=-swim_leg, t=t)
        dome(st, 420, gy - bob * 0.5, 436)
        st.bubble(306, 548, "xếp xe theo số chân đó!", 30, tail=(240, 640),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "XẾP XE THEO SỐ CHÂN!", 46, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:  # Tu boi toi khu 2 chan, khong thay xe
        k = seg(lt, 0.4, 5.2)
        zone_sign(st, 548, 440, "2", (64, 170, 90, 255), t, glow=0.8, s=1.0)
        scooter_icon(st, 512, gy + 32, 1.6, (110, 190, 240, 255), t)
        scooter_icon(st, 656, gy + 38, 1.3, (255, 190, 90, 255), t)
        # o trong dut net cho xe Tu
        ex, ey = 402, gy + 30
        for i in range(10):
            x = ex - 84 + i * 18
            st.line([(x, ey), (x + 10, ey)], (255, 255, 255, 220), 6)
            st.line([(x, ey - 118), (x + 10, ey - 118)],
                    (255, 255, 255, 160), 5)
        st.text(ex, ey - 176, "?", 66, (255, 214, 64, 255), stroke=3)
        tx = lerp(150, 300, ease(k, "io"))
        ty = gy + math.sin(t * 4.6) * 12 - k * 16
        st.tu(tx, ty, 440, expr="lo" if k > 0.6 else "cuoi", pose="point",
              blink=blink_at(t), look=1.0, leg=swim_leg, t=t)
        dome(st, tx, ty, 440)
        if k > 0.55:
            st.text(tx + 96, ty - 492, "?", 64, (255, 214, 64, 255), stroke=3)
        st.badge(350, 252, "KHU 2 CHÂN KHÔNG CÓ XE?!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:  # cua chi ve 8 chan, Tu dem chan minh
        shell_ticket(st, 248, 500, 1.2, t, "8", glow=0.9)
        crab(st, 196, gy + 22, 1.06, t, expr="cuoi",
             claw_l=claw_open, claw_r=1 - claw_open, point_r=True)
        st.tu(528, gy + bob * 0.5, 446, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.8, leg=swim_leg, t=t)
        dome(st, 528, gy + bob * 0.5, 446)
        for i, dx in enumerate((-52, 52)):  # vong dem 2 chan cua Tu
            pulse = 1 + 0.14 * math.sin(t * 6 + i * 3)
            st.el(528 + dx - 40 * pulse, gy - 34, 528 + dx + 40 * pulse,
                  gy + 26, (255, 235, 140, 90), (255, 214, 64, 255), 4)
            st.text(528 + dx, gy + 62, str(i + 1), 36,
                    (255, 214, 64, 255), stroke=2)
        st.bubble(528, 448, "2 chân thôi mà?", 32, tail=(528, 600),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "VÉ GHI 8 CHÂN CƠ!", 48, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # Bap boi vong quanh khu 8 chan bach tuoc
        zone_sign(st, 600, 430, "8", (232, 100, 60, 255), t, glow=0.7, s=0.95)
        octopus(st, 556, gy + 26, 1.02, t)
        scooter_icon(st, 392, gy + 38, 1.35, (150, 235, 170, 255), t)
        crab(st, 664, gy + 40, 0.62, t, expr="cuoi", claw_l=claw_open,
             claw_r=1 - claw_open)
        ang = t * 1.15
        bx = 252 + math.cos(ang) * 108
        by = gy - 66 + math.sin(ang * 2) * 44
        st.person("bap", bx, by, 414, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.15), look=1.0, leg=swim_leg,
                  squash=laugh_sq())
        dome(st, bx, by, 414)
        st.tu(128, gy + bob * 0.5, 404, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.9, leg=-swim_leg, t=t)
        dome(st, 128, gy + bob * 0.5, 404)
        st.badge(350, 252, "KHU 8 CHÂN CỦA BẠCH TUỘC!", 42, (186, 90, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 6:  # Na nho lai: ai dung canh luc gui?
        thought_bubble(st, 472, 512, 238, 208)
        for i, (kind, fx) in enumerate((("na", 330), ("bap", 424),
                                        ("tho", 618))):
            st.person(kind, fx, 688, 214, expr="cuoi", pose="grip",
                      blink=blink_at(t, i * 0.2), look=0.4)
        st.tu(522, 688, 222, expr="cuoi", pose="grip", blink=blink_at(t),
              look=0.4, t=t)
        st.text(472, 356, "? ? ?", 50, (255, 214, 64, 255), stroke=3)
        st.person("na", 142, gy + bob * 0.6, 424, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0, leg=swim_leg)
        dome(st, 142, gy + bob * 0.6, 424)
        st.tu(330, gy - bob * 0.5, 422, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.9, leg=-swim_leg, t=t)
        dome(st, 330, gy - bob * 0.5, 422)
        crab(st, 612, gy + 36, 0.78, t, expr="cuoi", claw_l=claw_open,
             claw_r=1 - claw_open)
        st.badge(350, 252, "AI ĐỨNG CẠNH LÚC GỬI XE?", 42, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 7:  # hoi tuong: 4 nguoi dung canh xe, cua dem chan
        k = seg(lt, 1.0, 7.6)
        thought_bubble(st, 360, 692, 332, 372)
        st.scooter(598, 968, 196, t=t)
        folks = [("tu", 108), ("na", 234), ("bap", 360), ("bac", 478)]
        for i, (kind, fx) in enumerate(folks):
            if kind == "tu":
                st.tu(fx, 952 + math.sin(t * 4 + i) * 5, 330, expr="cuoi",
                      pose="grip", blink=blink_at(t), look=0.6,
                      leg=math.sin(t * 5 + i) * 0.4, t=t)
            elif kind == "bac":
                st.bac(fx, 952, 330, expr="cuoi", pose="grip",
                       blink=blink_at(t, 0.3), look=0.4)
            else:
                st.person(kind, fx, 952 + math.sin(t * 4 + i) * 5, 330,
                          expr="cuoi", pose="grip",
                          blink=blink_at(t, i * 0.2), look=0.5,
                          leg=math.sin(t * 5 + i) * 0.4)
            if k > i / 4.0:  # so chan cong don 2-4-6-8
                pop = clamp((k - i / 4.0) * 5)
                count_badge(st, fx, 560 - pop * 16, str((i + 1) * 2),
                            (232, 100, 60, 255), pop=0.4 + 0.4 * pop, size=42)
        crab(st, 636, 1004, 0.66, t, expr="cuoi", claw_l=claw_open,
             claw_r=1 - claw_open, point_r=False)
        shell_ticket(st, 632, 738, 0.68, t, "8", glow=0.6)
        st.badge(350, 252, "4 NGƯỜI = 8 CHÂN!", 50, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 8:  # cua chi xe Tu giua khu 8 chan
        zone_sign(st, 128, 436, "8", (232, 100, 60, 255), t, glow=0.8, s=0.95)
        octopus(st, 634, gy + 30, 0.86, t, col=(255, 150, 170, 255))
        st.scooter(512, gy + 34, 268, t=t)
        st.sparkles(512, gy - 170, t, n=7, rad=130)
        crab(st, 212, gy + 24, 1.04, t, expr="tit", claw_l=claw_open,
             claw_r=1 - claw_open, point_r=True)
        st.tu(330, gy - 176 + bob * 0.6, 384, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9, leg=swim_leg, t=t)
        dome(st, 330, gy - 176 + bob * 0.6, 384)
        st.bubble(404, 452, "xe mình đây này!", 32, tail=(360, 540),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "XE TÚ Ở KHU 8 CHÂN!", 46, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # Na goi Bap + bac boi toi
        k = seg(lt, 0.6, 6.4)
        coral_gate(st, 612, gy + 38, 0.0, t)
        st.scooter(612, gy + 30, 224, t=t)
        st.person("na", 268, gy + bob * 0.6, 416, expr="cuoi", pose="cheer",
                  blink=blink_at(t, 0.2), look=1.0, leg=swim_leg)
        dome(st, 268, gy + bob * 0.6, 416)
        st.sound_waves(348, gy - 320, t, col=(186, 150, 255), n=3, big=1.0)
        st.tu(428, gy - bob * 0.5, 416, expr="cuoi", pose="wave_a"
              if int(t * 2.4) % 2 == 0 else "wave_b",
              blink=blink_at(t), look=1.0, leg=-swim_leg, t=t)
        dome(st, 428, gy - bob * 0.5, 416)
        bx = lerp(840, 584, ease(k, "io"))
        st.person("bap", bx, gy - 120 + math.sin(t * 5) * 14, 372,
                  expr="cuoi", pose="wide", blink=blink_at(t, 0.15),
                  look=-0.8, leg=swim_leg)
        dome(st, bx, gy - 120, 372)
        ax = lerp(-120, 118, ease(seg(lt, 2.0, 8.0), "io"))
        st.bac(ax, gy - 150 + math.sin(t * 4.4) * 12, 378, expr="cuoi",
               pose="wide", blink=blink_at(t, 0.3), look=0.9, leg=-swim_leg)
        dome(st, ax, gy - 150, 378)
        st.badge(350, 252, "GỌI ĐỦ 4 NGƯỜI MỚI LẤY XE!", 40, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 10:  # cua dem 2-4-6-8, mo rao san ho
        k = seg(lt, 0.8, 7.8)
        coral_gate(st, 360, gy + 44, seg(lt, 6.4, 9.2), t)
        folks = [("tu", 110), ("na", 254), ("bap", 398), ("bac", 542)]
        for i, (kind, fx) in enumerate(folks):
            fy = gy - 44 + math.sin(t * 4.4 + i * 1.4) * 7
            if kind == "tu":
                st.tu(fx, fy, 362, expr="cuoi", pose="cheer",
                      blink=blink_at(t), look=0.7, leg=swim_leg, t=t)
            elif kind == "bac":
                st.bac(fx, fy, 362, expr="cuoi", pose="cheer",
                       blink=blink_at(t, 0.3), look=0.5, leg=-swim_leg)
            else:
                st.person(kind, fx, fy, 362, expr="cuoi", pose="cheer",
                          blink=blink_at(t, i * 0.2), look=0.6,
                          leg=swim_leg if i % 2 else -swim_leg)
            dome(st, fx, fy, 362)
            if k > i / 4.0:
                pop = clamp((k - i / 4.0) * 5)
                count_badge(st, fx, 512 - pop * 14, str((i + 1) * 2),
                            (232, 100, 60, 255), pop=0.4 + 0.5 * pop, size=46)
        crab(st, 640, gy + 42, 0.78, t, expr="tit", claw_l=claw_open,
             claw_r=1 - claw_open)
        if lt > 6.4:
            st.bubble(360, 420, "đủ 8 chân rồi!", 34, tail=(600, 760),
                      fill=(255, 230, 215, 255))
        st.badge(350, 252, "ĐẾM CHÂN: 2… 4… 6… 8!", 44, (232, 100, 60, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 11:  # Tu dat xe ra, cua kiem ve
        k = seg(lt, 0.6, 8.2)
        coral_gate(st, 470, gy + 42, 1.0, t)
        sx = lerp(540, 348, ease(k, "io"))
        st.scooter(sx, gy + 34, 318, t=t)
        st.tu(sx - 176, gy + bob * 0.5, 430, expr="tit", pose="push",
              blink=blink_at(t), look=0.9, leg=swim_leg, t=t)
        dome(st, sx - 176, gy + bob * 0.5, 430)
        crab(st, 636, gy + 30, 0.92, t, expr="cuoi", claw_l=claw_open,
             claw_r=1 - claw_open, hold=(566, 700))
        shell_ticket(st, 540, 668, 0.86, t, "8", glow=0.5)
        st.sparkles(sx, gy - 190, t, n=6, rad=110)
        st.badge(350, 252, "LẤY ĐƯỢC XE RỒI!", 50, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # bang gia gap bon, bong bong tien vo so
        price_board(st, 474, 552, t, s=0.98)
        crab(st, 640, gy + 34, 0.82, t, expr="cuoi", claw_l=claw_open,
             claw_r=1 - claw_open, point_r=False)
        st.tu(168, gy + bob * 0.5, 446, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=1.0, leg=swim_leg, t=t)
        dome(st, 168, gy + bob * 0.5, 446)
        pts = [(300 + i * 44, 880 - (i % 3) * 66
                - seg(lt, 1.0, 8.0) * 120) for i in range(4)]
        shell_coins(st, pts, t, s=1.0)
        st.text(376, 828, "×4 ?!", 58, (232, 64, 64, 255), stroke=3)
        st.badge(350, 252, "TIỀN GIỮ XE GẤP BỐN?!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:  # ca nhom di ngang nhu cua, cua tron mat
        step = math.sin(t * 2.3) * 27
        sideways_arrows(st, 300, 520, t, wdt=200)
        st.person("na", 148 + step, gy + bob * 0.4, 414, expr="cuoi",
                  pose="wide", blink=blink_at(t, 0.2), look=1.0,
                  leg=math.sin(t * 7) * 0.9)
        dome(st, 148 + step, gy, 414)
        st.tu(302 + step, gy - bob * 0.4, 432, expr="cuoi", pose="wide",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 7 + 1) * 0.9, t=t)
        dome(st, 302 + step, gy, 432)
        st.person("bap", 462 + step, gy + bob * 0.4, 406, expr="tit",
                  pose="wide", blink=0, look=0.8,
                  leg=math.sin(t * 7 + 2) * 0.9, squash=laugh_sq())
        dome(st, 462 + step, gy, 406)
        crab(st, 640, gy + 36, 0.72, t, expr="ngac", claw_l=claw_open,
             claw_r=1 - claw_open)
        st.bubble(330, 420, "đi ngang như cua nè!", 32, tail=(240, 560),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "ĐI NGANG NHƯ CUA THÌ SAO?", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 14:  # Bap di ngang va san ho, ca tan loan
        k = seg(lt, 0.4, 4.6)
        recoil = seg(lt, 4.6, 6.2)
        bx = lerp(240, 478, ease(k, "io")) - recoil * 66 \
            + math.sin(t * 7) * 8 * (1 - k)
        by = gy + math.sin(t * 5) * 8
        # cum san ho lon ben phai
        for (dx, hgt, col) in ((-40, 210, CORAL_COLS[0]), (0, 268, CORAL_COLS[1]),
                               (44, 190, CORAL_COLS[3])):
            sway = math.sin(t * 6 + dx) * (4 + recoil * 10)
            st.line([(612 + dx, gy + 40), (612 + dx + sway, gy + 40 - hgt * 0.6),
                     (612 + dx + sway * 1.7, gy + 40 - hgt)], col, 24)
            st.el(612 + dx + sway * 1.7 - 19, gy + 40 - hgt - 19,
                  612 + dx + sway * 1.7 + 19, gy + 40 - hgt + 19, col,
                  OUTLINE, 3)
        if recoil > 0.05:
            fish_school(st, t, n=7, burst=(600, gy - 250, recoil))
            st.text(492, gy - 486, "RẦM!", 52, (232, 64, 64, 255), stroke=3)
        st.person("bap", bx, by, 424, expr="ngac" if recoil > 0.1 else "tit",
                  pose="wide", blink=blink_at(t, 0.15), look=1.0,
                  leg=math.sin(t * 7.4) * 0.9,
                  squash=1.0 - 0.05 * recoil)
        dome(st, bx, by, 424)
        step = math.sin(t * 2.3) * 34
        st.tu(150 + step, gy + bob * 0.4, 420, expr="tit", pose="cover_mouth",
              blink=0, look=1.0, leg=math.sin(t * 7) * 0.8,
              squash=laugh_sq(), t=t)
        dome(st, 150 + step, gy, 420)
        sideways_arrows(st, 300, 540, t, wdt=180)
        st.badge(350, 252, "ĐI NGANG MỎI MÀ VUI!", 46, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 15:  # cua gach bang gia, tra lai mot nua vo so
        k = seg(lt, 1.2, 5.4)
        price_board(st, 492, 548, t, crossed=k, s=0.94)
        crab(st, 644, gy + 36, 0.8, t, expr="tit", claw_l=claw_open,
             claw_r=1 - claw_open)
        st.tu(178, gy + bob * 0.5, 444, expr="tit", pose="cheer",
              blink=0, look=1.0, leg=swim_leg, squash=laugh_sq(), t=t)
        dome(st, 178, gy + bob * 0.5, 444)
        fly = seg(lt, 4.2, 8.4)
        pts = []
        for i in range(3):
            x = lerp(560 - i * 30, 300 + i * 36, ease(fly, "io"))
            y = lerp(820 - i * 44, 800 - i * 58, ease(fly, "io")) \
                - math.sin(fly * math.pi) * 90
            pts.append((x, y))
        shell_coins(st, pts, t, s=1.05)
        st.sparkles(330, 700, t, n=7, rad=120)
        st.badge(350, 252, "CUA TRỪ TIỀN GIỮ XE!", 46, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # doan boi len mat nuoc, cua vay cang
        k = seg(lt, 0.4, 8.8)
        rise = ease(k, "io")
        crab(st, 612, gy + 44, 0.82, t, expr="tit", claw_l=claw_open,
             claw_r=1 - claw_open)
        st.scooter(104, lerp(gy + 30, gy - 210, rise), 206, t=t)
        st.person("na", 542, lerp(gy, gy - 260, rise) + bob * 0.6, 378,
                  expr="cuoi", pose="wave_a" if int(t * 2.4) % 2 else "wave_b",
                  blink=blink_at(t, 0.2), look=-0.6, leg=swim_leg)
        dome(st, 542, lerp(gy, gy - 260, rise), 378)
        st.person("bap", 216, lerp(gy, gy - 320, rise) - bob * 0.5, 366,
                  expr="tit", pose="wide", blink=0, look=0.8, leg=-swim_leg,
                  squash=laugh_sq())
        dome(st, 216, lerp(gy, gy - 320, rise), 366)
        ty = lerp(gy, gy - 330, rise) + bob * 0.6
        st.tu(392, ty, 442, expr="tit", pose="wave_a"
              if int(t * 2.4) % 2 == 0 else "wave_b",
              blink=0, look=0.8, leg=swim_leg, squash=laugh_sq(2), t=t)
        dome(st, 392, ty, 442)
        bubbles(st, t, n=14, y0=380, y1=1080, speed=0.24)
        st.sparkles(360, 470, t, n=8, rad=190)
        st.badge(350, 252, "LẦN SAU GỬI XE MỘT MÌNH!", 42, (64, 170, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:  # tren bo: Na ghi so, Bap van di ngang tren cat
        st.scooter(664, gy + 40, 188, t=t)
        step = math.sin(t * 2.3) * 27
        st.person("bap", 528 + step, gy + 6, 414, expr="tit", pose="wide",
                  blink=0, look=-0.7, leg=math.sin(t * 7) * 0.9,
                  squash=laugh_sq())
        sideways_arrows(st, 528, gy - 500, t, wdt=122)
        # dau chan di ngang tren cat
        for i in range(6):
            fx = 420 + i * 44
            fy = gy + 58 + (i % 2) * 30
            st.el(fx - 13, fy - 8, fx + 13, fy + 8, (222, 192, 132, 255),
                  outline=None)
        st.person("na", 322, gy, 428, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=0.5)
        notebook(st, 322, gy - 190, t, s=0.94)
        st.tu(132, gy + bob * 0.3, 400, expr="cuoi", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.bubble(340, 492, "ghi vào sổ hành trình!", 30, tail=(326, 592),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "ĐỨNG CẠNH AI, TÍNH CHÂN NGƯỜI ĐÓ!", 38,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3.4)) * 0.6)
    else:  # 18 chot: ca nhom di ngang doc bai bien, cua vay tu duoi nuoc
        step = math.sin(t * 2.3) * 25
        crab(st, 128, 806, 0.78, t, expr="tit", claw_l=claw_open,
             claw_r=1 - claw_open)
        for i in range(5):  # song quanh cua
            x = 30 + i * 52 + math.sin(t * 4 + i) * 8
            st.arc(x, 782, x + 64, 818, 180, 360, (255, 255, 255, 220), 6)
        st.scooter(652, gy + 42, 204, t=t)
        folks = [("na", 150), ("tu", 326), ("bap", 498)]
        for i, (kind, fx) in enumerate(folks):
            fy = gy + math.sin(t * 5.4 + i * 1.6) * 7
            leg = math.sin(t * 7.2 + i * 1.3) * 0.95
            if kind == "tu":
                st.tu(fx + step, fy, 434, expr="tit", pose="wide", blink=0,
                      look=0.8, leg=leg, squash=laugh_sq(), t=t)
            else:
                st.person(kind, fx + step, fy, 420, expr="tit", pose="wide",
                          blink=0, look=0.8 if kind == "na" else -0.6,
                          leg=leg, squash=laugh_sq(i))
        sideways_arrows(st, 330, 536, t, wdt=220)
        st.sparkles(360, 640, t, n=8, rad=180)
        st.badge(350, 252, "ĐI NGANG QUEN RỒI!", 50, (232, 100, 60, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)

    if variant != "beach":  # bong bong tien canh chi hai mep, tranh che chu/mat
        bubbles(st, t, n=5, y0=480, x0=24, x1=110, speed=0.20)
        bubbles(st, t + 3.7, n=5, y0=480, x0=610, x1=696, speed=0.18)
    img = B.apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def wrap_text(d, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_overlays(img, t, sc):
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(FONT_B, 15)
    txt = "XE23 • BÃI ĐỖ XE DƯỚI ĐÁY BIỂN"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 20, 34, 225), outline=(255, 214, 64, 255), width=2)
    d.text((28, 20), txt, font=f, fill=(255, 240, 205, 255))
    if t < 5.0:
        txt2 = "bản chờ giọng TTS"
        tw2 = d.textlength(txt2, font=f)
        d.rounded_rectangle([W - tw2 - 42, 12, W - 14, 46], radius=17,
                            fill=(232, 64, 64, 230), outline=(255, 255, 255, 255),
                            width=2)
        d.text((W - tw2 - 28, 20), txt2, font=f, fill=(255, 255, 255, 255))
    f_name = ImageFont.truetype(FONT_B, 17)
    f_txt = ImageFont.truetype(FONT_B, 21)
    lines = wrap_text(d, sc["text"], f_txt, W - 72)[:3]
    box_h = 46 + len(lines) * 27
    y0 = H - box_h - 16
    d.rounded_rectangle([16, y0, W - 16, H - 16], radius=18,
                        fill=(13, 17, 28, 228), outline=(255, 255, 255, 90), width=2)
    name = sc["speaker"].upper()
    nw = d.textlength(name, font=f_name) + 22
    col = SPEAKER_COLOR.get(sc["speaker"], (255, 255, 255))
    d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 40], radius=15, fill=col + (255,))
    d.text((41, y0 + 15), name, font=f_name, fill=(24, 28, 40, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f_txt)
        d.text(((W - tw) / 2, y0 + 48 + i * 27), ln, font=f_txt,
               fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    return img


# ---------------------------------------------------------------- am thanh
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(23)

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

    def noise(dur, gain=0.25, lp=40, decay=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def bubbles_sfx(t0, dur=6.0, gain=0.10):
        """Bong bong nuoc: blip cao do tang dan, rai rac."""
        i = 0
        while i * 0.34 < dur:
            f0 = 520 + (i * 173) % 620
            add(tone(f0, f0 * 1.7, 0.13, gain * (0.6 + 0.4 * math.sin(i * 2.3)),
                     "sine", decay=0.07), t0 + i * 0.34,
                pan=0.35 if i % 2 else -0.35)
            i += 1

    def claw_clicks(t0, dur=4.0, gain=0.13, pan=0.25):
        """Cang cua keu tach tach."""
        i = 0
        while i * 0.42 < dur:
            for j in range(2):
                add(noise(0.045, gain, lp=4, decay=0.025),
                    t0 + i * 0.42 + j * 0.11, pan=pan)
                add(tone(1900, 1400, 0.05, gain * 0.5, "square", decay=0.03),
                    t0 + i * 0.42 + j * 0.11, pan=pan)
            i += 1

    def water_whoosh(t0, dur=7.0, gain=0.11, pan=0.0):
        """Song ngam / boi qua nuoc."""
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.5
        tt = np.arange(length) / SR
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.18 * tt + pan))
        add(sig * swell * env(length, 0.5) * gain, t0, pan=pan)

    def splash(t0, dur=2.6, gain=0.15):
        i = 0
        while i * 0.18 < dur:
            add(noise(0.22, gain * (1 - i * 0.18 / dur * 0.6), lp=14,
                      decay=0.14), t0 + i * 0.18,
                pan=0.3 if i % 2 else -0.3)
            i += 1
        bubbles_sfx(t0 + 0.3, dur - 0.4, 0.09)

    def shell_clink(t0, count=4, gain=0.12):
        for i in range(count):
            f = 1568 + (i % 3) * 262
            add(tone(f, f, 0.4, gain, "sine", decay=0.18), t0 + i * 0.24,
                pan=-0.2 + i * 0.13)
            add(tone(f * 1.5, f * 1.5, 0.28, gain * 0.5, "sine", decay=0.12),
                t0 + i * 0.24)

    def side_steps(t0, dur=6.0, gain=0.11):
        """Buoc di ngang: squeak + dap nuoc/cat nhe, nhip lech."""
        i = 0
        while i * 0.46 < dur:
            add(tone(760, 980, 0.12, gain * 0.7, "sine", decay=0.08),
                t0 + i * 0.46, pan=-0.3 if i % 2 else 0.3)
            add(noise(0.10, gain, lp=22, decay=0.07), t0 + i * 0.46 + 0.05,
                pan=0.3 if i % 2 else -0.3)
            i += 1

    def ting(t0, gain=0.13, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.18):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.14):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    def bip(t0, gain=0.13, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)

    # nhac nen ke thua xe23: NHAC-023 am ap ran san ho (loop)
    p = B._asset("assets/nhac/NHAC-023*xe23.wav")
    if p:
        clip0 = B._read_wav(p)
        tcur = 0.0
        while tcur < DUR:
            clip = clip0.copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.60)
            tcur += len(clip) / SR - 2.0
    # SFX ke thua xe23
    for pat, t0, g in (("assets/sfx/SFX-089*xe23.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-090*xe23.wav", 23.3, 0.85),
                       ("assets/sfx/SFX-091*xe23.wav", 103.3, 0.9),
                       ("assets/sfx/SFX-092*xe23.wav", 163.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,83,
    # 93,103,113,123,133,143,153,163)
    bubbles_sfx(0.3, 2.6, 0.12); claw_clicks(0.5, 2.2, 0.14)      # 1 ve vo so
    pop(1.6, 0.16)
    water_whoosh(3.4, 8.6, 0.10); bubbles_sfx(3.6, 8.0, 0.08)     # 2 ba khu
    for i in range(3):
        ting(4.2 + i * 2.6, 0.11, 1175 + i * 262)
    water_whoosh(13.4, 8.6, 0.13, pan=0.2); bubbles_sfx(14.0, 7.0, 0.09)
    boing(20.6, 0.12)                                             # 3 khong thay xe
    claw_clicks(23.5, 6.0, 0.14); pop(24.4, 0.17)                 # 4 ve 8 chan
    ting(26.0, 0.12, 1760); bubbles_sfx(27.0, 5.0, 0.08)
    water_whoosh(33.4, 8.6, 0.12); bubbles_sfx(34.0, 8.0, 0.10)   # 5 bach tuoc
    claw_clicks(38.0, 3.4, 0.10, pan=0.4); boing(40.6, 0.11)
    arp(43.6, [523, 659, 784], gain=0.10)                         # 6 nho lai
    bubbles_sfx(44.0, 8.0, 0.08); water_whoosh(45.0, 7.0, 0.08)
    arp(53.6, [392, 523, 659, 784], gap=0.16, gain=0.11)          # 7 hoi tuong
    for i in range(4):
        ting(55.4 + i * 1.7, 0.11, 1047 + i * 196)
    claw_clicks(60.0, 2.6, 0.11)
    water_whoosh(63.4, 8.6, 0.11); claw_clicks(64.0, 5.0, 0.13)   # 8 chi xe
    ting(68.6, 0.12, 2093); bubbles_sfx(69.0, 3.6, 0.09)
    water_whoosh(73.4, 8.6, 0.14); bubbles_sfx(74.0, 8.0, 0.11)   # 9 goi nhom
    bip(76.6, 0.10, count=2)
    for i in range(4):                                            # 10 dem chan
        ting(84.2 + i * 1.7, 0.13, 1047 + i * 262)
        claw_clicks(84.0 + i * 1.7, 0.9, 0.12)
    arp(90.8, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    water_whoosh(93.4, 8.6, 0.12); claw_clicks(94.0, 4.0, 0.12)   # 11 dat xe ra
    shell_clink(97.6, 3, 0.11); bip(100.6, 0.11, count=2)
    shell_clink(104.6, 5, 0.13); boing(108.6, 0.13)               # 12 gia gap bon
    bubbles_sfx(105.0, 7.0, 0.08); claw_clicks(110.0, 2.6, 0.11)
    side_steps(113.6, 8.4, 0.12); bubbles_sfx(114.0, 7.0, 0.07)   # 13 di ngang
    pop(115.0, 0.15); claw_clicks(119.0, 3.0, 0.10)
    side_steps(123.6, 8.4, 0.12); boing(128.2, 0.15)              # 14 va san ho
    splash(128.4, 2.2, 0.13); bubbles_sfx(129.0, 3.4, 0.11)
    arp(133.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)        # 15 tru tien
    shell_clink(137.6, 4, 0.13); claw_clicks(134.0, 3.4, 0.11)
    splash(143.4, 4.6, 0.14); water_whoosh(144.0, 8.0, 0.10)      # 16 len mat nuoc
    bubbles_sfx(144.0, 7.0, 0.10); arp(149.6, [659, 784, 988], gain=0.11)
    water_whoosh(153.4, 8.6, 0.07)                                # 17 ghi so tren bo
    side_steps(154.6, 7.4, 0.09); ting(157.6, 0.10, 1760)
    side_steps(163.6, 8.4, 0.12); claw_clicks(164.6, 3.4, 0.11)   # 18 chot di ngang
    arp(167.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    bip(170.6, 0.11, count=2)

    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix * (0.89 / peak)
    rel = int(0.6 * SR)
    mix[-rel:] *= np.linspace(1, 0, rel)[:, None]
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return path


# ---------------------------------------------------------------- SRT / thumb / SEO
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
    st = Stage(_bg("reef"))
    fish_school(st, 1.6, n=6, y0=560)
    bubbles(st, 1.6, n=14, y0=520, speed=0.18)
    zone_sign(st, 600, 560, "8", (232, 100, 60, 255), 1.6, glow=0.8, s=0.82)
    octopus(st, 656, 1084, 0.66, 1.6)
    st.tu(218, 1070, 500, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    dome(st, 218, 1070, 500)
    crab(st, 500, 1086, 1.08, 1.6, expr="cuoi", claw_l=0.7, claw_r=0.3,
         hold=(414, 760))
    shell_ticket(st, 386, 724, 1.12, 1.6, "8", glow=0.9)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BÃI ĐỖ XE", (255, 214, 64)),
                                    ("DƯỚI ĐÁY BIỂN!", (255, 255, 255)),
                                    ("VÉ GHI 8 CHÂN?!", (140, 220, 255)))):
        size = 128 if i < 2 else 76
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 56 + i * 138 if i < 2 else 348
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 100, 60, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE23", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "XẾP XE THEO SỐ CHÂN NGƯỜI GỬI!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 120, 140, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE23.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE23"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE23.mp4", "srt": "XE23.srt",
                    "thumbnail": "XE23.jpg", "seo_json": "XE23-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE23.json",
                    "engine": "engine/render_xe23.py"}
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
        times = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else \
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128,
             138, 148, 158, 168]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
    elif what == "seo":
        print(write_seo(sys.argv[2]))
