"""Render tron tap XE02 "Xi nhan moc tren tai" (170s, 18 canh, kich-ban/XE02.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE47).
Gag cot loi: den xi nhan vang moc tren tai Tu, nhay theo huong y dinh
(trai = ve nha, phai = quan banh, hai tai loan khi y dinh chia hai,
dong bo mot nhip khi mang banh ve nha, tat khi den san, nhay yeu cuoi tap
vi con no tien banh). Xe tren mu nhay cung nhip.
Am thanh: NHAC-002 + NHAC-052 (assets/nhac xe02, loop crossfade) +
SFX-005..008 ke thua xe02 + SFX synth xi nhan tach tach/còi/bung reo/buoc chan.
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong dung beep gia thoai).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt> | seo <out.json>
"""
import glob
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu import draw_tu, draw_scooter, paste_rotated, OUTLINE
import chars
from chars import draw_person, draw_cake_box
from render_xe01 import clamp, lerp, ease, seg, track

# Co ban banh: ao hong, toc bac bui (ve bui + tap de de len sau)
chars.DESIGNS["co"] = dict(top=(232, 96, 140, 255), top_sh=(196, 66, 112, 255),
                           pants=(96, 64, 110, 255), shoe=(70, 44, 40, 255),
                           hair="grey", chubby=1.12, skin=(255, 206, 170, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE02.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
AMBER = (255, 176, 0, 255)
AMBER_HI = (255, 224, 92, 255)

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Cô bán bánh": (255, 130, 180)}


def D(v):
    return v * S


_cache = {}


def cached(key, fn):
    if key not in _cache:
        if len(_cache) > 1200:
            _cache.clear()
        _cache[key] = fn()
    return _cache[key]


def r2(v, step=0.02):
    return round(v / step) * step


POSES = {
    "grip":    ((-0.30, 0.42), (0.40, 0.52)),
    "wave_a":  ((-0.30, 0.42), (0.44, 0.95)),
    "wave_b":  ((-0.30, 0.42), (0.54, 0.88)),
    "scratch": ((-0.30, 0.40), (0.16, 1.00)),
    "wide":    ((-0.50, 0.74), (0.50, 0.74)),
    "point":   ((-0.30, 0.40), (0.54, 0.64)),
    "point_l": ((-0.54, 0.64), (0.30, 0.40)),
    "point_up": ((-0.30, 0.40), (0.42, 1.02)),
    "hold":    ((-0.26, 0.50), (0.26, 0.50)),
    "cheer":   ((-0.48, 0.92), (0.48, 0.92)),
    "eat":     ((-0.30, 0.42), (0.20, 0.72)),
    "hug":     ((-0.34, 0.62), (0.34, 0.62)),
    "plead":   ((-0.14, 0.66), (0.14, 0.66)),
    "push":    ((-0.34, 0.44), (0.48, 0.58)),
    "cover_ear": ((-0.30, 0.40), (0.34, 0.86)),
    "run":     ((-0.44, 0.58), (0.44, 0.50)),
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = ("tu", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1), r2(squash, 0.02))
    return cached(key, lambda: draw_tu(int(hb * S), expr=expr, cap="on",
                                       wheel_angle=0.6, hand_l=hl, hand_r=hr,
                                       blink=float(blink), look_dx=look,
                                       leg_swing=leg, squash=squash))


def person_sprite(kind, h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = (kind, hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1), r2(squash, 0.02))
    return cached(key, lambda: draw_person(kind, int(hb * S), expr=expr,
                                           hand_l=hl, hand_r=hr,
                                           blink=float(blink), look_dx=look,
                                           leg_swing=leg, squash=squash))


def blink_at(t, phase=0.0):
    return 1 if ((t * 0.45 + phase) % 1.0) < 0.055 else 0


# ---------------------------------------------------------------- boi canh
def _bg(kind="ngo", scroll=0):
    scroll_q = int(scroll // 10 * 10)
    key = ("bg02", kind, scroll_q)

    def make():
        img = Image.new("RGB", (W, H), (150, 215, 250))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
            rad = max(0.0, min(X(r), (x1 - x0) * S / 2 - 1, (y1 - y0) * S / 2 - 1))
            d.rounded_rectangle([int(X(x0)), int(X(y0)), int(X(x1)), int(X(y1))],
                                radius=rad, fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=None, ow=3):
            d.ellipse([X(x0), X(y0), X(x1), X(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def txt(cx, cy, s, size, fill=(255, 255, 255, 255)):
            f = ImageFont.truetype(FONT_B, int(size * S))
            d.text((X(cx), X(cy)), s, font=f, fill=fill, anchor="mm",
                   stroke_width=max(1, int(2 * S)), stroke_fill=(20, 26, 40, 255))

        for i in range(10):
            k = i / 9
            col = (int(lerp(112, 210, k)), int(lerp(196, 244, k)),
                   int(lerp(248, 252, k)))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        el(578, 36, 678, 136, (255, 224, 92, 255), OUTLINE, 4)
        el(596, 54, 660, 118, (255, 240, 160, 255))

        if kind == "san":
            # nha Tu: tuong vang, mai ngoi, cong xanh, cay, hang rao
            rr(70, 520, 470, 940, 14, (252, 222, 158, 255), OUTLINE, 4)
            d.polygon([(X(36), X(536)), (X(270), X(392)), (X(504), X(536))],
                      fill=(196, 84, 62, 255), outline=OUTLINE)
            for i in range(6):
                d.line([(X(90 + i * 62), X(512 - i * 2)), (X(150 + i * 52), X(448))],
                       fill=(160, 60, 46, 255), width=max(1, int(5 * S)))
            rr(196, 700, 344, 940, 10, (13, 148, 138, 255), OUTLINE, 4)
            rr(216, 724, 324, 820, 8, (190, 235, 245, 255), OUTLINE, 3)
            el(316, 852, 340, 876, (255, 214, 64, 255), OUTLINE, 3)
            rr(104, 600, 186, 688, 8, (190, 235, 245, 255), OUTLINE, 3)
            rr(356, 600, 438, 688, 8, (190, 235, 245, 255), OUTLINE, 3)
            rr(168, 548, 372, 598, 12, (13, 148, 138, 255), (255, 255, 255, 255), 4)
            txt(270, 574, "NHÀ TÚ", 34)
            # cay + chau hoa
            rr(556, 720, 588, 940, 8, (120, 78, 52, 255), OUTLINE, 3)
            for (cx, cy, r) in [(572, 640, 86), (510, 692, 56), (634, 692, 56)]:
                el(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82,
                   (64, 172, 92, 255), OUTLINE, 3)
            for j in range(6):
                fx, fy = 500 + (j * 47) % 150, 590 + (j * 37) % 110
                el(fx - 8, fy - 8, fx + 8, fy + 8, (255, 150, 180, 255), OUTLINE, 2)
            for i in range(5):
                x0 = 24 + i * 138
                rr(x0, 872, x0 + 96, 940, 8, (196, 110, 76, 255), OUTLINE, 3)
                el(x0 + 28, 838, x0 + 68, 880, (72, 178, 96, 255), OUTLINE, 3)
                el(x0 + 40, 828, x0 + 58, 848, (255, 214, 64, 255), OUTLINE, 2)
        else:
            # ngo nho: tuong nha hai ben, mai + cua so, day den, chau cay
            for side in (0, 1):
                x0 = -30 if side == 0 else 520
                x1 = 200 if side == 0 else 750
                col = (250, 214, 152) if side == 0 else (248, 196, 178)
                rr(x0, 470, x1, 940, 12, col + (255,), OUTLINE, 4)
                roof = [(x0 - 14, 486), ((x0 + x1) / 2, 386), (x1 + 14, 486)]
                d.polygon([(X(a), X(b)) for a, b in roof],
                          fill=(176, 84, 62, 255), outline=OUTLINE)
                for r in range(3):
                    for cidx in range(2):
                        wx = x0 + 34 + cidx * 92
                        wy = 540 + r * 128
                        if side == 1 and r == 2:
                            continue
                        rr(wx, wy, wx + 62, wy + 80, 8, (190, 235, 245, 255),
                           OUTLINE, 3)
                        d.line([(X(wx + 31), X(wy)), (X(wx + 31), X(wy + 80))],
                               fill=OUTLINE, width=max(1, int(3 * S)))
                        rr(wx - 4, wy + 80, wx + 66, wy + 96, 5,
                           (196, 110, 76, 255), OUTLINE, 2)
                        for j in range(3):
                            fx = wx + 8 + j * 22
                            el(fx, wy + 70, fx + 16, wy + 88,
                               [(255, 110, 160), (255, 214, 64), (255, 255, 255)][j]
                               + (255,), OUTLINE, 2)
            # nha xa cuoi ngo + cay
            rr(252, 600, 468, 940, 12, (206, 232, 200, 255), OUTLINE, 3)
            d.polygon([(X(232), X(612)), (X(360), X(512)), (X(488), X(612))],
                      fill=(150, 90, 70, 255), outline=OUTLINE)
            rr(322, 780, 398, 940, 8, (120, 78, 52, 255), OUTLINE, 3)
            rr(282, 660, 340, 726, 7, (190, 235, 245, 255), OUTLINE, 3)
            rr(382, 660, 440, 726, 7, (190, 235, 245, 255), OUTLINE, 3)
            # day den giang ngang ngo
            for row, yy in enumerate((452, 516)):
                pts = []
                for i in range(25):
                    u = i / 24
                    pts.append((X(30 + u * 660), X(yy + math.sin(u * math.pi) * 34)))
                d.line(pts, fill=(38, 42, 54, 255), width=max(1, int(3 * S)))
                for i in range(9):
                    u = (i + 0.5) / 9
                    lx = 30 + u * 660
                    ly = yy + math.sin(u * math.pi) * 34 + 16
                    col = [(255, 110, 160), (255, 214, 64), (80, 220, 200),
                           (150, 170, 255)][(i + row) % 4]
                    el(lx - 11, ly - 13, lx + 11, ly + 13, col + (255,), OUTLINE, 2)
            if kind == "ngaba":
                # cot bien chi duong hai huong o giua
                rr(348, 640, 372, 940, 7, (120, 78, 52, 255), OUTLINE, 3)
                rr(196, 646, 352, 700, 10, (13, 148, 138, 255), OUTLINE, 3)
                d.polygon([(X(196), X(646)), (X(160), X(673)), (X(196), X(700))],
                          fill=(13, 148, 138, 255), outline=OUTLINE)
                txt(282, 674, "NHÀ", 30)
                rr(368, 712, 524, 766, 10, (232, 130, 30, 255), OUTLINE, 3)
                d.polygon([(X(524), X(712)), (X(560), X(739)), (X(524), X(766))],
                          fill=(232, 130, 30, 255), outline=OUTLINE)
                txt(438, 740, "QUÁN BÁNH", 27)

        # mat dat: via he + duong lat gach cuon theo scroll
        d.rectangle([0, X(940), W, X(986)], fill=(216, 204, 184))
        d.rectangle([0, X(986), W, H], fill=(112, 108, 122))
        for i in range(8):
            x = -((scroll_q) % 120) + i * 120
            rr(x + 8, 1010, x + 104, 1062, 10, (128, 124, 140, 255))
            rr(x - 44, 1090, x + 52, 1146, 10, (128, 124, 140, 255))
            rr(x + 8, 1170, x + 104, 1226, 10, (128, 124, 140, 255))
        for i in range(14):
            fx = (i * 173 + 40) % 720
            fy = 952 + (i * 37) % 26
            el(fx - 6, fy - 6, fx + 6, fy + 6,
               [(255, 150, 180), (255, 214, 64), (255, 255, 255)][i % 3] + (255,))
        return img.convert("RGBA")
    return cached(key, make)


# ---------------------------------------------------------------- stage
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def rr(self, x0, y0, x1, y1, r, fill, outline=None, ow=3):
        rad = max(0.0, min(D(r), (x1 - x0) * S / 2 - 1, (y1 - y0) * S / 2 - 1))
        self.d.rounded_rectangle([int(D(x0)), int(D(y0)), int(D(x1)), int(D(y1))],
                                 radius=rad, fill=fill, outline=outline,
                                 width=max(1, int(ow * S)) if outline else 1)

    def el(self, x0, y0, x1, y1, fill, outline=None, ow=3):
        self.d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                       width=max(1, int(ow * S)) if outline else 1)

    def line(self, pts, fill, w=4):
        self.d.line([(D(x), D(y)) for x, y in pts], fill=fill,
                    width=max(1, int(w * S)), joint="curve")

    def poly(self, pts, fill, outline=OUTLINE):
        self.d.polygon([(D(x), D(y)) for x, y in pts], fill=fill, outline=outline)

    def arc(self, x0, y0, x1, y1, a0, a1, fill, w=5):
        self.d.arc([D(x0), D(y0), D(x1), D(y1)], start=a0, end=a1, fill=fill,
                   width=max(1, int(w * S)))

    def text(self, cx, cy, txt, size, fill=(255, 255, 255, 255), anchor="mm",
             stroke=0, bold=True):
        f = ImageFont.truetype(FONT_B if bold else FONT_R, int(size * S))
        self.d.text((D(cx), D(cy)), txt, font=f, fill=fill, anchor=anchor,
                    stroke_width=int(stroke * S) if stroke else 0,
                    stroke_fill=(20, 26, 40, 255))
        return self.d.textlength(txt, font=f) / S

    def shadow(self, gx, gy, wdt, alpha=52):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(30, 34, 48, alpha))

    def paste(self, sprite, anchor, gx, gy):
        if isinstance(anchor, dict):
            anchor = anchor["ground"]
        self.img.alpha_composite(sprite, (int(D(gx) - anchor[0]),
                                          int(D(gy) - anchor[1])))

    def tu(self, gx, gy, h=420, expr="cuoi", pose="grip", blink=0, look=0.0,
           leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)

    def person(self, kind, gx, gy, h=400, expr="cuoi", pose="grip", blink=0,
               look=0.0, leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.60)
        img, a = person_sprite(kind, h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)

    def co(self, gx, gy, h=400, expr="cuoi", pose="grip", blink=0, look=0.0,
           squash=1.0):
        """Co ban banh: bui toc bac + kinh + tap de trang."""
        self.person("co", gx, gy, h, expr, pose, blink, look, squash=squash)
        top = gy - h * 0.605
        self.poly([(gx - h * 0.16, top + h * 0.02), (gx + h * 0.16, top + h * 0.02),
                   (gx + h * 0.20, gy - h * 0.33), (gx - h * 0.20, gy - h * 0.33)],
                  (255, 252, 244, 255))
        self.rr(gx - h * 0.10, gy - h * 0.45, gx + h * 0.10, gy - h * 0.36,
                8, (255, 214, 226, 255), OUTLINE, 2)
        self.cake_slice(gx, gy - h * 0.50, h * 0.055)
        ey = gy - h * 0.815
        for sgn in (-1, 1):
            ex = gx + sgn * h * 0.105
            self.el(ex - h * 0.080, ey - h * 0.080, ex + h * 0.080, ey + h * 0.080,
                    (190, 235, 245, 55), OUTLINE, 3)
        self.line([(gx - h * 0.028, ey), (gx + h * 0.028, ey)], OUTLINE, 4)
        hy = gy - h * 0.985
        self.el(gx - h * 0.085, hy - h * 0.115, gx + h * 0.085, hy + h * 0.02,
                (170, 172, 184, 255), OUTLINE, 3)
        self.star(gx + h * 0.10, hy - h * 0.07, h * 0.035, (255, 110, 160, 255))

    def badge(self, cx, cy, txt, size=40, fill=(232, 64, 64, 255),
              tcol=(255, 255, 255, 255), pop=0.0):
        sc = 1.0 + 0.25 * pop
        while size > 24:
            f = ImageFont.truetype(FONT_B, int(size * sc * S))
            if self.d.textlength(txt, font=f) / S <= 556:
                break
            size -= 2
        f = ImageFont.truetype(FONT_B, int(size * sc * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 48 * sc, size * 1.55 * sc
        cx = clamp(cx, wdt / 2 + 14, 720 - wdt / 2 - 14)
        self.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy + hgt / 2,
                hgt / 2, fill, (255, 255, 255, 255), 4)
        self.d.text((D(cx), D(cy)), txt, font=f, fill=tcol, anchor="mm")

    def bubble(self, cx, cy, txt, size=34, fill=(255, 255, 255, 245),
               tcol=(30, 34, 48, 255), tail=None):
        f = ImageFont.truetype(FONT_B, int(size * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 52, size * 1.9
        cx = clamp(cx, wdt / 2 + 12, 720 - wdt / 2 - 12)
        if tail:
            self.poly([(cx - 16, cy + hgt / 2 - 4), (cx + 22, cy + hgt / 2 - 4),
                       tail], fill)
        self.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy + hgt / 2, 26,
                fill, OUTLINE, 4)
        self.d.text((D(cx), D(cy)), txt, font=f, fill=tcol, anchor="mm")
        return wdt

    def sparkles(self, cx, cy, t, n=8, rad=90, col=(255, 214, 64, 255)):
        for i in range(n):
            a = i * 2 * math.pi / n + t * 1.4
            rr_ = rad * (0.75 + 0.25 * math.sin(t * 5 + i * 1.7))
            x, y = cx + math.cos(a) * rr_, cy + math.sin(a) * rr_ * 0.8
            s_ = 11 + 5 * math.sin(t * 6 + i * 2.1)
            self.poly([(x, y - s_), (x + s_ * 0.32, y - s_ * 0.32), (x + s_, y),
                       (x + s_ * 0.32, y + s_ * 0.32), (x, y + s_),
                       (x - s_ * 0.32, y + s_ * 0.32), (x - s_, y),
                       (x - s_ * 0.32, y - s_ * 0.32)], col)

    def rings(self, cx, cy, t, col=(255, 198, 26, 255), n=3, r0=26):
        for i in range(n):
            k = ((t * 1.6 + i / n) % 1.0)
            r = r0 + k * 64
            a = int(230 * (1 - k))
            self.arc(cx - r, cy - r, cx + r, cy + r, -55, 55, col[:3] + (a,), 6)
            self.arc(cx - r, cy - r, cx + r, cy + r, 125, 235, col[:3] + (a,), 6)

    def speed_lines(self, t, n=9, alpha=150, flip=1):
        for i in range(n):
            y = 360 + (i * 83) % 560
            x = 760 - ((t * 620 + i * 197) % 900)
            if flip < 0:
                x = 720 - x
            ln = 90 + (i * 37) % 90
            self.line([(x, y), (x + flip * ln, y)], (255, 255, 255, alpha), 6)

    def clouds(self, t):
        for (cx, cy, sc, sp) in [(130, 84, 0.9, 9), (420, 56, 0.7, 13),
                                 (600, 132, 0.6, 7)]:
            x = ((cx + t * sp) % 860) - 70
            for (dx, dy, r) in [(-48, 8, 32), (0, -12, 42), (48, 8, 34),
                                (0, 14, 38)]:
                self.el(x + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
                        x + (dx + r) * sc, cy + (dy + r * 0.62) * sc,
                        (255, 255, 255, 232))

    def star(self, cx, cy, s, fill=(255, 198, 26, 255), rot=0.0):
        pts = []
        for i in range(10):
            a = rot - math.pi / 2 + i * math.pi / 5
            r = s if i % 2 == 0 else s * 0.46
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.poly(pts, fill)

    def heart(self, cx, cy, s, col=(255, 90, 140, 255)):
        pts = []
        for i in range(25):
            a = i / 24 * 2 * math.pi
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) \
                - math.cos(4 * a)
            pts.append((cx + x * s / 16, cy - y * s / 16))
        self.poly(pts, col)

    # ---- gag cot loi: den xi nhan tren tai + xe tren mu
    def ear_lamp(self, cx, cy, s, on, direction):
        """Mot den xi nhan: on 0..1 do sang, direction -1 trai / +1 phai."""
        if on > 0.03:
            glow = 46 * s * (0.6 + 0.4 * on)
            self.el(cx - glow, cy - glow, cx + glow, cy + glow,
                    (255, 206, 64, int(105 * on)))
            for i in range(6):
                a = i * math.pi / 3 + 0.4
                x1 = cx + math.cos(a) * 34 * s
                y1 = cy + math.sin(a) * 34 * s
                x2 = cx + math.cos(a) * (52 + 10 * on) * s
                y2 = cy + math.sin(a) * (52 + 10 * on) * s
                self.line([(x1, y1), (x2, y2)], (255, 190, 30, int(235 * on)), 7)
        body = AMBER_HI if on > 0.5 else ((255, 176, 0, 255) if on > 0.03
                                          else (196, 168, 120, 255))
        self.rr(cx - 30 * s, cy - 21 * s, cx + 30 * s, cy + 21 * s, 20 * s,
                body, OUTLINE, 4)
        self.el(cx - 22 * s, cy - 15 * s, cx + 22 * s, cy + 15 * s,
                (255, 246, 200, 255) if on > 0.03 else (226, 214, 196, 255),
                outline=None)
        # mui ten huong trong den
        ax = cx + direction * 4 * s
        self.poly([(ax + direction * 15 * s, cy),
                   (ax - direction * 9 * s, cy - 11 * s),
                   (ax - direction * 9 * s, cy + 11 * s)],
                  (196, 110, 0, 255) if on > 0.03 else (150, 138, 116, 255))

    def ear_lamps(self, gx, gy, h, t, left=0.0, right=0.0, rate=1.4,
                  sync=False, weak=1.0):
        """left/right: 0 tat, 1 nhay. sync=True hai tai cung nhip.
        Ve ca den nho tren xe mu nhay cung nhip."""
        ey = gy - h * 0.795
        ex = h * 0.265
        s = h / 420.0
        ph = (t * rate) % 1.0
        on_l = (1.0 if ph < 0.5 else 0.12) if left else 0.0
        ph_r = ph if sync else (ph + 0.5) % 1.0
        on_r = (1.0 if ph_r < 0.5 else 0.12) if right else 0.0
        if left:
            self.ear_lamp(gx - ex, ey, s, on_l * weak, -1)
        if right:
            self.ear_lamp(gx + ex, ey, s, on_r * weak, 1)
        # den xi nhan cua xe tren mu (dinh mu ~ gy - h*1.16)
        cy = gy - h * 1.10
        for sgn, on in ((-1, on_l), (1, on_r)):
            if (sgn < 0 and left) or (sgn > 0 and right):
                cx = gx + sgn * h * 0.19
                if on > 0.5:
                    self.el(cx - 14 * s, cy - 14 * s, cx + 14 * s, cy + 14 * s,
                            (255, 206, 64, 100))
                self.el(cx - 8 * s, cy - 8 * s, cx + 8 * s, cy + 8 * s,
                        AMBER_HI if on > 0.5 else (196, 168, 120, 255),
                        OUTLINE, 3)
        return on_l, on_r

    def glow_arrow(self, x0, y0, x1, y1, t, col=(255, 176, 0, 255), wdt=17):
        """Mui ten sang chi huong, vet cham chay doc theo."""
        self.line([(x0, y0), (x1, y1)], (255, 240, 190, 200), wdt + 14)
        self.line([(x0, y0), (x1, y1)], col, wdt)
        ang = math.atan2(y1 - y0, x1 - x0)
        for da in (2.65, -2.65):
            self.line([(x1, y1), (x1 + math.cos(ang + da) * 46,
                                  y1 + math.sin(ang + da) * 46)], col, wdt)
        for i in range(4):
            k = (t * 1.5 + i / 4) % 1.0
            px, py = lerp(x0, x1, k), lerp(y0, y1, k)
            self.el(px - 9, py - 9, px + 9, py + 9, (255, 255, 255, 235))

    def cake_bag(self, cx, cy, w=150, open_k=0.0, t=0.0, smell=0.0):
        """Tui banh giay, banh lo ra khi mo, mui thom bay."""
        h = w * 1.05
        if smell > 0:
            for i in range(3):
                sx = cx + (i - 1) * w * 0.26
                pts = []
                for j in range(13):
                    u = j / 12
                    pts.append((sx + math.sin(u * 6 + t * 4 + i * 2) * 13,
                                cy - h * 0.55 - u * 96 * smell))
                self.line(pts, (255, 150, 190, 210), 6)
                self.heart(pts[-1][0], pts[-1][1] - 14, 13)
        self.poly([(cx - w / 2, cy + h / 2), (cx - w * 0.40, cy - h / 2),
                   (cx + w * 0.40, cy - h / 2), (cx + w / 2, cy + h / 2)],
                  (252, 232, 196, 255))
        self.rr(cx - w * 0.42, cy - h / 2 - 8, cx + w * 0.42, cy - h / 2 + 30,
                10, (238, 196, 140, 255), OUTLINE, 3)
        if open_k > 0.05:
            for i, dx in enumerate((-0.24, 0.0, 0.24)):
                bx = cx + dx * w
                by = cy - h / 2 - 16 * open_k
                self.el(bx - w * 0.17, by - w * 0.15, bx + w * 0.17, by + w * 0.13,
                        (255, 214, 140, 255), OUTLINE, 3)
                self.el(bx - 9, by - w * 0.17, bx + 9, by - w * 0.05,
                        (232, 64, 64, 255), OUTLINE, 2)
        self.cake_slice(cx, cy + h * 0.08, w * 0.20)
        self.arc(cx - w * 0.20, cy - h * 0.52, cx + w * 0.20, cy - h * 0.10,
                 180, 360, (146, 84, 52, 255), 7)

    def cake_slice(self, cx, cy, s, bite=0.0):
        self.poly([(cx - s, cy + s * 0.7), (cx + s, cy + s * 0.7),
                   (cx + s, cy - s * 0.7), (cx - s, cy - s * 0.05)],
                  (255, 240, 205, 255))
        self.line([(cx - s, cy + s * 0.25), (cx + s, cy - s * 0.3)],
                  (255, 150, 180, 255), max(3, int(s * 0.24)))
        if bite < 0.5:
            self.el(cx + s * 0.45, cy - s * 1.05, cx + s * 0.95, cy - s * 0.55,
                    (232, 64, 64, 255), OUTLINE, 3)
        else:
            self.el(cx + s * 0.55, cy - s * 0.95, cx + s * 1.25, cy - s * 0.25,
                    (255, 252, 244, 255), outline=None)

    def stall(self, cx, gy, w=300, t=0.0):
        """Quay quan banh: mai che soc hong, quay go, khay banh, bien."""
        top = gy - 430
        self.shadow(cx, gy, w * 1.05)
        self.rr(cx - w / 2, gy - 210, cx + w / 2, gy, 12,
                (170, 116, 76, 255), OUTLINE, 4)
        self.rr(cx - w / 2 - 14, gy - 248, cx + w / 2 + 14, gy - 200, 10,
                (196, 142, 92, 255), OUTLINE, 4)
        for sgn in (-1, 1):
            self.line([(cx + sgn * (w / 2 - 12), gy - 240),
                       (cx + sgn * (w / 2 - 12), top + 56)], OUTLINE, 9)
        # mai che soc
        for i in range(7):
            x0 = cx - w / 2 - 34 + i * (w + 68) / 7
            col = (232, 96, 140, 255) if i % 2 == 0 else (255, 252, 244, 255)
            self.poly([(x0, top + 62), (x0 + (w + 68) / 7, top + 62),
                       (x0 + (w + 68) / 7 - 16, top), (x0 + 16, top)], col)
            self.el(x0 + 6, top + 52, x0 + (w + 68) / 7 - 6, top + 86, col)
        self.rr(cx - 118, top - 64, cx + 118, top - 6, 16,
                (232, 64, 120, 255), (255, 255, 255, 255), 4)
        self.text(cx, top - 35, "QUÁN BÁNH", 36)
        # khay banh tren quay
        for i in range(4):
            bx = cx - w * 0.36 + i * w * 0.24
            by = gy - 262 + math.sin(t * 3 + i * 1.7) * 3
            self.el(bx - 34, by - 26, bx + 34, by + 22, (255, 214, 140, 255),
                    OUTLINE, 3)
            self.el(bx - 10, by - 38, bx + 10, by - 16,
                    [(232, 64, 64), (255, 110, 160), (120, 200, 90),
                     (255, 176, 0)][i] + (255,), OUTLINE, 2)
        self.rr(cx - 92, gy - 140, cx + 92, gy - 84, 10,
                (255, 240, 205, 255), OUTLINE, 3)
        self.text(cx, gy - 112, "BÁNH NÓNG", 28, (160, 84, 30, 255))

    def sign_post(self, cx, gy, left_txt="NHÀ", right_txt="QUÁN BÁNH"):
        self.rr(cx - 12, gy - 300, cx + 12, gy, 7, (120, 78, 52, 255), OUTLINE, 3)
        self.rr(cx - 168, gy - 300, cx - 8, gy - 246, 10,
                (13, 148, 138, 255), OUTLINE, 3)
        self.poly([(cx - 168, gy - 300), (cx - 204, gy - 273), (cx - 168, gy - 246)],
                  (13, 148, 138, 255))
        self.text(cx - 88, gy - 272, left_txt, 29)
        self.rr(cx + 8, gy - 232, cx + 196, gy - 178, 10,
                (232, 130, 30, 255), OUTLINE, 3)
        self.poly([(cx + 196, gy - 232), (cx + 232, gy - 205), (cx + 196, gy - 178)],
                  (232, 130, 30, 255))
        self.text(cx + 102, gy - 204, right_txt, 26)

    def dizzy_stars(self, cx, cy, t, rad=96, n=5):
        for i in range(n):
            a = t * 3.4 + i * 2 * math.pi / n
            x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.42
            self.star(x, y, 17 + 4 * math.sin(t * 7 + i), (255, 214, 64, 255),
                      rot=a)

    def music_notes(self, cx, cy, t, n=4):
        for i in range(n):
            k = (t * 0.55 + i / n) % 1.0
            x = cx + (i - (n - 1) / 2) * 64 + math.sin(t * 4 + i * 2) * 10
            y = cy - k * 110
            a = int(235 * (1 - k * 0.7))
            col = (13, 148, 138, a) if i % 2 == 0 else (232, 96, 140, a)
            self.el(x - 13, y - 10, x + 13, y + 10, col, OUTLINE, 2)
            self.line([(x + 11, y - 4), (x + 11, y - 44)], col, 6)
            self.poly([(x + 11, y - 44), (x + 32, y - 34), (x + 11, y - 24)], col)

    def thought(self, cx, cy, txt, size=30, tail_to=None):
        if tail_to:
            for i, r in enumerate((13, 20, 28)):
                k = (i + 1) / 4
                bx, by = lerp(tail_to[0], cx, k), lerp(tail_to[1], cy, k)
                self.el(bx - r, by - r, bx + r, by + r, (255, 255, 255, 240),
                        OUTLINE, 3)
        self.el(cx - 108, cy - 62, cx + 108, cy + 62, (255, 255, 255, 245),
                OUTLINE, 4)
        self.el(cx - 84, cy - 84, cx + 10, cy - 8, (255, 255, 255, 245))
        self.el(cx - 6, cy - 88, cx + 88, cy - 6, (255, 255, 255, 245))
        self.text(cx, cy + 6, txt, size, (30, 34, 48, 255))


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.06), (360 + (14 if i % 2 else -14), 690, 1.14))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.16), (352, 672, 1.24))
CAM[18] = ((360, 700, 1.08), (360, 692, 1.0))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    scroll = lt * 260 if sn in (3, 11, 15) else 0
    kind = "san" if sc["bg"] == "Sân nhà Tú" else (
        "ngaba" if sc["bg"] == "Ngã ba ngõ" else "ngo")
    st = Stage(_bg(kind, scroll))
    st.clouds(t)
    gy = 1046

    if sn == 1:
        # can mat Tu, tai trai nhay vang deu, xe tren mu nghieng theo
        bob = math.sin(t * 4.2) * 7
        st.tu(360, gy + bob, 512, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-1.0)
        st.ear_lamps(360, gy + bob, 512, t, left=1, rate=1.5)
        st.glow_arrow(196, 618, 92, 618, t)
        st.badge(360, 414, "TAI TRÁI NHÁY VÀNG?!", 42, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
        st.bubble(548, 520, "TÁCH… TÁCH…", 29, tail=(452, 600))
    elif sn == 2:
        st.tu(486, gy, 438, expr="ngac", pose="scratch", blink=blink_at(t), look=-1.0)
        st.person("na", 196, gy, 428, expr="ngac", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.ear_lamps(486, gy, 438, t, left=1, rate=1.5)
        st.glow_arrow(330, 640, 238, 640, t)
        st.badge(360, 414, "ĐỊNH RẼ TRÁI À?", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
        st.rings(486, gy - 438 * 1.10, t, col=AMBER, n=2, r0=46)
    elif sn == 3:
        walk = math.sin(t * 8) * 0.95
        gx = lerp(520, 300, seg(lt, 0.4, 8.6))
        st.tu(gx, gy - abs(math.sin(t * 8)) * 12, 438, expr="cuoi", pose="run",
              blink=blink_at(t), look=-1.0, leg=walk)
        st.ear_lamps(gx, gy - abs(math.sin(t * 8)) * 12, 438, t, left=1, rate=1.7)
        st.glow_arrow(300, 560, 120, 560, t)
        st.badge(150, 486, "NHÀ", 34, (13, 148, 138, 255))
        st.badge(360, 414, "CHỈ NGHĨ VỀ NHÀ THÔI MÀ!", 38, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
        st.speed_lines(t, n=6, alpha=110, flip=-1)
    elif sn == 4:
        st.stall(576, gy, 256, t)
        st.tu(268, gy, 444, expr="ngac", pose="scratch", blink=blink_at(t), look=1.0)
        st.person("na", 108, gy, 396, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.ear_lamps(268, gy, 444, t, right=1, rate=1.6)
        st.glow_arrow(408, 632, 500, 632, t)
        st.cake_bag(576, 612 + math.sin(t * 3.4) * 7, 118, open_k=1, t=t, smell=0.8)
        st.badge(330, 414, "VỪA LIẾC QUÁN BÁNH ĐÚNG KHÔNG?", 36,
                 (232, 96, 140, 255), pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 5:
        st.tu(492, gy, 438, expr="ngac", pose="wide", blink=blink_at(t), look=-0.6)
        st.person("na", 192, gy, 436, expr="tit", pose="point",
                  blink=0, look=1.0)
        st.ear_lamps(492, gy, 438, t, left=1, right=1, rate=1.5)
        st.glow_arrow(330, 596, 214, 596, t, col=(13, 178, 160, 255))
        st.glow_arrow(600, 596, 684, 596, t, col=(232, 130, 30, 255))
        st.badge(160, 528, "NHÀ", 30, (13, 148, 138, 255))
        st.badge(620, 528, "BÁNH", 30, (232, 130, 30, 255))
        st.badge(360, 414, "XE BÁO HƯỚNG THEO Ý ĐỊNH!", 40, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
        st.lightbulb_note(192, 520, t) if hasattr(st, "lightbulb_note") else \
            st.sparkles(192, 520, t, n=6, rad=64)
    elif sn == 6:
        st.tu(360, gy, 470, expr="tit", pose="plead", blink=0, look=0.0,
              squash=1.0 - 0.02 * math.sin(t * 6))
        st.ear_lamps(360, gy, 470, t, left=1, right=1, rate=1.9)
        st.thought(168, 540, "NHÀ NHÀ NHÀ!", 29, tail_to=(286, 640))
        st.thought(562, 540, "BÁNH…", 34, tail_to=(440, 640))
        # bung reo
        for i in range(3):
            k = (t * 1.8 + i / 3) % 1.0
            st.arc(360 - 56 - k * 46, gy - 238 - 40 - k * 30,
                   360 + 56 + k * 46, gy - 238 + 40 + k * 30,
                   300, 60, (232, 130, 30, int(220 * (1 - k))), 7)
        st.bubble(548, 760, "ỌT… ỌT…", 30, tail=(438, 812))
        st.badge(360, 414, "NGHĨ VỀ NHÀ! NHÀ! NHÀ!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 7:
        spin = math.sin(t * 3.2)
        gx = 360 + spin * 74
        st.person("bap", 552, gy, 410, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.3), look=-1.0,
                  squash=1.0 + 0.02 * math.sin(t * 6))
        st.cake_bag(648, 866 + math.sin(t * 3) * 6, 126, open_k=0.4, t=t, smell=0.5)
        st.tu(gx, gy - abs(math.sin(t * 6.4)) * 16, 446, expr="lo", pose="wide",
              blink=blink_at(t), look=spin, leg=math.sin(t * 9) * 0.9,
              squash=1.0 - 0.04 * abs(math.cos(t * 3.2)))
        st.ear_lamps(gx, gy - abs(math.sin(t * 6.4)) * 16, 446, t,
                     left=1, right=1, rate=2.4)
        st.dizzy_stars(gx, 566, t, rad=118)
        st.arc(gx - 168, 640, gx + 168, 960, 200, 340, AMBER, 9)
        st.arc(gx - 168, 640, gx + 168, 960, 20, 160, (232, 130, 30, 255), 9)
        st.badge(330, 414, "HAI TAI CHỚP LOẠN NHƯ ĐÈN HỘI!", 37,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 4)) * 0.7)
    elif sn == 8:
        # ba buoc ve nha, hai buoc bi keo ve quan
        cyc = (lt % 3.4) / 3.4
        gx = 360 + math.sin(cyc * 2 * math.pi) * 128
        st.sign_post(360, gy)
        st.tu(gx, gy - abs(math.sin(t * 8)) * 14, 442, expr="lo", pose="run",
              blink=blink_at(t), look=math.cos(cyc * 2 * math.pi), leg=math.sin(t * 9))
        st.ear_lamps(gx, gy - abs(math.sin(t * 8)) * 14, 442, t,
                     left=1, right=1, rate=2.2)
        st.glow_arrow(gx - 150, 636, gx - 238, 636, t, col=(13, 178, 160, 255))
        st.glow_arrow(gx + 150, 636, gx + 238, 636, t, col=(232, 130, 30, 255))
        st.dizzy_stars(gx, 548, t, rad=104)
        st.badge(360, 414, "MỘT BÊN NHÀ, MỘT BÊN BÁNH!", 39, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 9:
        st.stall(556, gy, 288, t)
        st.co(556, gy - 188, 312, expr="ngac", pose="point_l",
              blink=blink_at(t, 0.3), look=-1.0)
        st.tu(238, gy, 452, expr="lo", pose="plead", blink=blink_at(t), look=1.0)
        st.ear_lamps(238, gy, 452, t, left=1, right=1, rate=2.0)
        st.person("na", 88, gy, 368, expr="ngac", pose="hold",
                  blink=blink_at(t, 0.2), look=1.0)
        st.bubble(430, 470, "MUỐN MUA CHỊU NỮA HẢ?", 26, tail=(512, 548))
        st.badge(360, 414, "CẢ NGÕ NHÌN TAI TÚ!", 40, (232, 96, 140, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 10:
        st.tu(452, gy, 452, expr="lo", pose="wide", blink=blink_at(t), look=-0.8,
              squash=1.0 - 0.02 * math.sin(t * 12))
        st.person("na", 208, gy, 440, expr="tit", pose="cover_ear",
                  blink=0, look=1.0)
        # Na bit tai trai Tu (tay Na vươn toi), tai phai nhay gap doi
        st.line([(300, 688), (344, 692)], (255, 214, 182, 255), 26)
        st.el(330, 664, 384, 718, (255, 214, 182, 255), OUTLINE, 3)
        st.ear_lamps(452, gy, 452, t, right=1, rate=3.0)
        st.rings(452, gy - 452 * 1.10, t, col=AMBER, n=3, r0=42)
        st.badge(360, 414, "BỊT MỘT TAI, TAI KIA NHÁY GẤP ĐÔI!", 36,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 4)) * 0.7)
        st.bubble(600, 600, "TÁCH TÁCH TÁCH!", 27, tail=(548, 668))
    elif sn == 11:
        # chay vong tron, vet sang keo vong lai truoc quan
        a = lt * 1.55
        gx = 340 + math.sin(a) * 176
        gy_ = gy - abs(math.sin(t * 9)) * 18 - (1 - math.cos(a)) * 12
        st.stall(600, gy, 216, t)
        st.arc(170, 650, 550, 1040, 0, 360, (255, 214, 120, 170), 10)
        st.tu(gx, gy_, 432, expr="lo", pose="run", blink=blink_at(t),
              look=math.cos(a), leg=math.sin(t * 11) * 1.1)
        st.ear_lamps(gx, gy_, 432, t, left=1, right=1, rate=2.6)
        st.speed_lines(t, n=8, alpha=140, flip=1 if math.cos(a) > 0 else -1)
        st.badge(330, 414, "CHẠY NHANH VỀ NHÀ… LẠI VÒNG VỀ QUÁN!", 35,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 4)) * 0.7)
    elif sn == 12:
        st.person("bap", 512, gy - 26, 424, expr="tit", pose="hold", blink=0,
                  look=-1.0, squash=0.94 + 0.02 * math.sin(t * 5))
        st.cake_bag(520, 884, 158, open_k=seg(lt, 0.8, 2.2), t=t,
                    smell=seg(lt, 1.6, 3.2))
        gx = 238 + math.sin(t * 2.6) * 36
        st.tu(gx, gy - abs(math.sin(t * 5.2)) * 12, 444, expr="lo", pose="wide",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 6) * 0.7)
        st.ear_lamps(gx, gy - abs(math.sin(t * 5.2)) * 12, 444, t,
                     left=1, right=1, rate=2.8)
        st.dizzy_stars(gx, 552, t, rad=100)
        st.badge(360, 414, "MÙI BÁNH BAY RA, TAI NHÁY LOẠN!", 38,
                 (255, 138, 42, 255), pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 13:
        st.tu(452, gy, 448, expr="ngac", pose="hold", blink=blink_at(t), look=-1.0)
        st.person("na", 200, gy, 438, expr="tit", pose="point_up", blink=0, look=1.0)
        hang = seg(lt, 1.2, 4.2, "back")
        bx = lerp(306, 452, hang)
        by = lerp(700, gy - 448 * 1.30, hang) + math.sin(t * 3.6) * 6
        st.cake_bag(bx, by, 132, open_k=0.6, t=t, smell=0.6)
        st.ear_lamps(452, gy, 448, t, left=1, right=1, rate=1.5, sync=True)
        st.glow_arrow(300, 600, 150, 600, t, col=(13, 178, 160, 255))
        st.badge(360, 414, "MANG BÁNH VỀ NHÀ!", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
        if lt > 4.4:
            st.sparkles(452, 500, t, n=8, rad=130)
            st.bubble(238, 500, "HAI HƯỚNG TRÙNG NHAU!", 26, tail=(252, 572))
    elif sn == 14:
        bob = abs(math.sin(t * 5.4)) * 16
        st.tu(360, gy - bob, 466, expr="tit", pose="cheer", blink=0, look=-0.5)
        st.ear_lamps(360, gy - bob, 466, t, left=1, right=1, rate=1.5, sync=True)
        st.cake_bag(360, gy - bob - 466 * 1.32 + math.sin(t * 4) * 5, 126,
                    open_k=0.6, t=t, smell=0.5)
        st.glow_arrow(252, 610, 104, 610, t, col=(13, 178, 160, 255), wdt=20)
        st.badge(360, 414, "VỀ NHÀ ĂN BÁNH!", 44, (13, 178, 120, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
        st.music_notes(560, 640, t, n=3)
    elif sn == 15:
        # doan ba nguoi di thang, xi nhan deu nhu nhac
        trio = [("na", 150, 404, "point"), ("tu", 360, 442, "run"),
                ("bap", 566, 412, "hug")]
        for kind, gx, hh, pose in trio:
            bob = abs(math.sin(t * 7 + gx * 0.02)) * 12
            leg = math.sin(t * 8 + gx * 0.02) * 0.9
            if kind == "tu":
                st.tu(gx, gy - bob, hh, expr="tit", pose=pose, blink=0,
                      look=-0.6, leg=leg)
                st.ear_lamps(gx, gy - bob, hh, t, left=1, right=1, rate=1.5,
                             sync=True)
                st.cake_bag(gx, gy - bob - hh * 1.32, 112, open_k=0.5, t=t)
            else:
                st.person(kind, gx, gy - bob, hh, expr="tit", pose=pose,
                          blink=0, look=-0.6, leg=leg)
        st.music_notes(360, 520, t, n=5)
        st.badge(360, 414, "ĐÈN VÀNG ĐỀU RỒI, ĐI NÀO!", 40, (13, 178, 120, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 16:
        st.tu(330, gy, 452, expr="tit", pose="cheer", blink=0, look=0.6)
        st.person("bap", 566, gy, 420, expr="tit", pose="hold", blink=0, look=-1.0,
                  squash=1.0 + 0.025 * math.sin(t * 7))
        st.cake_bag(458, 884 + math.sin(t * 3.2) * 6, 152,
                    open_k=seg(lt, 2.0, 3.6), t=t, smell=seg(lt, 2.6, 4.2))
        # tai trai tat han: den xam khong sang
        st.ear_lamp(330 - 452 * 0.265, gy - 452 * 0.795, 452 / 420.0, 0.0, -1)
        st.badge(196, 612, "TAI TẮT RỒI ✓", 29, (13, 178, 120, 255))
        st.sparkles(360, 540, t, n=8, rad=150)
        st.badge(360, 414, "TỚI SÂN NHÀ RỒI!", 42, (13, 178, 120, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 17:
        st.tu(360, gy, 466, expr="tit", pose="eat", blink=0, look=0.4,
              squash=1.0 + 0.025 * math.sin(t * 8))
        bite = seg(lt, 2.2, 3.0)
        st.cake_slice(452, 742 + math.sin(t * 8) * 7, 58, bite=bite)
        st.cake_bag(176, 884, 164, open_k=1, t=t, smell=0.9)
        st.ear_lamp(360 - 466 * 0.265, gy - 466 * 0.795, 466 / 420.0, 0.0, -1)
        st.ear_lamp(360 + 466 * 0.265, gy - 466 * 0.795, 466 / 420.0, 0.0, 1)
        if lt > 3.4:
            st.rings(360, gy - 466 * 1.10, t, col=AMBER, n=2, r0=48)
            st.bubble(566, 500, "BÍP!", 36, tail=(452, 516))
        for i in range(4):
            st.heart(250 + i * 74, 560 - (t * 30 + i * 36) % 120,
                     17 + 4 * math.sin(t * 6 + i))
        st.badge(360, 414, "HAI Ý ĐỊNH ĐÃ GẶP NHAU!", 40, (13, 178, 120, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 18:
        st.tu(408, gy, 452, expr="tit", pose="scratch", blink=0, look=1.0,
              squash=1.0 - 0.02 * math.sin(t * 9))
        st.person("na", 170, gy, 430, expr="ngac", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        # tai phai nhay yeu ot huong quan banh
        st.ear_lamps(408, gy, 452, t, right=1, rate=1.1, weak=0.55)
        st.glow_arrow(580, 690, 668, 690, t, col=(232, 160, 60, 255), wdt=12)
        if lt > 2.6:
            st.bubble(452, 486, "CÒN NỢ TIỀN BÁNH HÔM QUA!", 25, tail=(612, 566))
            st.badge(612, 612, "QUÁN BÁNH", 24, (232, 96, 140, 255))
        st.badge(330, 414, "SAO TAI LẠI NHÁY NỮA?!", 40, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
        if lt > 5.6:
            pop = seg(lt, 5.6, 6.3, "back")
            st.badge(360, 500, "XI NHAN MỌC TRÊN TAI", int(40 * pop) + 8,
                     (232, 130, 30, 255))
            st.badge(360, 574, "XE02 • HẸN GẶP LẠI!", 34, (13, 148, 138, 255))

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    k = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, k)
    return (lerp(x0, x1, k), lerp(y0, y1, k), 1 + (z - 1) * 0.32)


def apply_camera(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))) \
              .resize((W, H), Image.LANCZOS)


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
    txt = "XE02 • XI NHAN MỌC TRÊN TAI"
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


def _read_wav(path):
    with wave.open(path, "rb") as wf:
        nch, sw, fr, n = (wf.getnchannels(), wf.getsampwidth(),
                          wf.getframerate(), wf.getnframes())
        raw = wf.readframes(n)
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2**31
    else:
        data = (np.frombuffer(raw, dtype=np.uint8).astype(np.float64) - 128) / 128
    data = data.reshape(-1, nch)
    if nch == 1:
        data = np.repeat(data, 2, axis=1)
    elif nch > 2:
        data = data[:, :2]
    if fr != SR:
        idx = np.linspace(0, len(data) - 1, int(len(data) * SR / fr))
        data = np.stack([np.interp(idx, np.arange(len(data)), data[:, c])
                         for c in range(2)], axis=1)
    rms = float(np.sqrt(np.mean(data ** 2))) or 1.0
    return data * (0.18 / rms)


def _asset(pattern):
    hits = sorted(glob.glob(os.path.join(ROOT, pattern)))
    return hits[0] if hits else None


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(2)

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

    def honk(t0, gain=0.18, count=2, pan=0.0, base=880):
        for i in range(count):
            add(tone(base, base - 20, 0.15, gain, "square"), t0 + i * 0.21, pan=pan)
            add(tone(base * 1.25, base * 1.22, 0.15, gain * 0.55, "square"),
                t0 + i * 0.21, pan=pan)

    def pop(t0, gain=0.30, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16),
            t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def tick(t0, pan=0.0, gain=0.16, hi=True):
        """Tieng xi nhan tach: click ngan + rung kim loai."""
        add(noise(0.045, gain, lp=3, decay=0.02), t0, pan=pan)
        add(tone(2400 if hi else 1900, 1600, 0.06, gain * 0.55, "square",
                 decay=0.03), t0, pan=pan)

    def ticks(t0, t1, rate=1.5, pan_l=-0.45, pan_r=None, gain=0.15):
        """Xi nhan nhay: tach o dau pha sang. pan_r=None chi mot ben."""
        step = 1.0 / rate
        tt = t0
        i = 0
        while tt < t1:
            if pan_r is None or i % 2 == 0:
                tick(tt, pan=pan_l, gain=gain, hi=True)
            if pan_r is not None and i % 2 == 1:
                tick(tt, pan=pan_r, gain=gain, hi=False)
            tt += step / 2 if pan_r is not None else step
            i += 1

    def steps(t0, dur, rate=4.0, gain=0.14, pan=0.0):
        i = 0
        while i / rate < dur:
            add(noise(0.09, gain, sweep=(40, 90), decay=0.05),
                t0 + i / rate, pan=pan + (0.18 if i % 2 else -0.18))
            i += 1

    def belly(t0, dur=1.6):
        for i in range(5):
            add(tone(120 + (i % 2) * 50, 70, 0.34, 0.20, "sine", decay=0.18),
                t0 + i * dur / 5)
            add(noise(0.30, 0.08, sweep=(60, 120), decay=0.16), t0 + i * dur / 5)

    def whoosh(t0, dur=1.2, gain=0.14):
        add(noise(dur, gain, sweep=(90, 8)), t0)
        add(noise(dur, gain * 0.8, sweep=(8, 90)), t0 + dur * 0.5)

    def rustle(t0, dur=0.9, gain=0.13):
        add(noise(dur, gain, sweep=(4, 2)), t0)
        for i in range(5):
            add(noise(0.10, gain * 0.9, lp=3, decay=0.05), t0 + i * dur / 5)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30), t0 + i * 0.36)

    # ---------- nhac nen ke thua xe02: NHAC-002 (hanh trinh) + NHAC-052 (cao trao)
    def loop_music(pattern, t_start, t_end, gain_keys):
        p = _asset(pattern)
        if not p:
            return False
        mus = _read_wav(p)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        pos = int(t_start * SR)
        end = min(n, int(t_end * SR))
        while pos < end:
            seg_len = min(len(loop), end - pos)
            t_mid = (pos + seg_len / 2) / SR
            g = track(t_mid, gain_keys)
            chunk = loop[:seg_len] * g
            if pos + seg_len >= end:  # fade ra 1.5s cuoi doan
                fl = min(seg_len, int(1.5 * SR))
                chunk[-fl:] *= np.linspace(1, 0.25, fl)[:, None]
            mix[pos:pos + seg_len] += chunk
            pos += seg_len
        return True

    ok1 = loop_music("assets/nhac/NHAC-002*.wav", 0, 84,
                     [(0, 0.9), (33, 0.82), (53, 0.95), (84, 0.8)])
    ok2 = loop_music("assets/nhac/NHAC-052*.wav", 82, DUR,
                     [(82, 0.85), (103, 1.05), (123, 0.8), (143, 0.95), (170, 0.85)])
    if not (ok1 or ok2):
        chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
                  (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
        tcur, bi = 0.0, 0
        while tcur < DUR - 0.2:
            for f in chords[bi % 4]:
                add(tone(f, f, 2.0, 0.07, "sine"), tcur)
            tcur += 2.0
            bi += 1

    # ---------- SFX ke thua xe02
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-005*.wav", 0.3, 0.9)    # mo man quan banh dau ngo
    asset_at("assets/sfx/SFX-006*.wav", 33.4, 0.85)  # luat bao huong theo y dinh
    asset_at("assets/sfx/SFX-007*.wav", 83.4, 0.85)  # rac roi y dinh chia hai
    asset_at("assets/sfx/SFX-008*.wav", 161.4, 0.9)  # chot hai no tien banh

    # ---------- SFX synth xi nhan theo canh (khop nhip den hinh)
    ticks(0.2, 2.9, rate=1.5, pan_l=-0.5)                    # 1 tai trai
    honk(1.4, 0.10, count=1, base=1175, pan=-0.3)
    ticks(3.2, 12.8, rate=1.5, pan_l=-0.5)                   # 2 cung nhip xe mu
    honk(5.0, 0.13, count=2, base=880)
    arp(10.4, [659, 784, 988], 0.13, 0.10)
    ticks(13.2, 22.8, rate=1.7, pan_l=-0.5)                  # 3 ve nha
    steps(13.4, 8.6, rate=3.6, gain=0.13, pan=-0.2)
    ticks(23.2, 32.8, rate=1.6, pan_l=0.5)                   # 4 tai phai quan banh
    rustle(25.0, 1.6, 0.12)
    for i in range(3):
        ting(27.2 + i * 0.9, 0.09, 1760, pan=0.4)
    ticks(33.2, 42.8, rate=1.5, pan_l=-0.5, pan_r=0.5)       # 5 hai tai
    ting(34.2, 0.16, 2093)
    arp(35.0, [784, 988, 1175], 0.13, 0.11)
    honk(39.6, 0.11, count=2, base=880)
    ticks(43.2, 52.8, rate=1.9, pan_l=-0.5, pan_r=0.5)       # 6 nha vs banh
    belly(46.4, 2.2)
    belly(50.2, 1.6)
    arp(44.0, [523, 523, 523], 0.4, 0.09)
    ticks(53.2, 62.8, rate=2.4, pan_l=-0.55, pan_r=0.55, gain=0.17)  # 7 quay vong
    whoosh(54.0, 2.6, 0.13)
    whoosh(58.6, 2.6, 0.13)
    rustle(55.2, 1.8, 0.13)
    ticks(63.2, 72.8, rate=2.2, pan_l=-0.55, pan_r=0.55, gain=0.17)  # 8 keo hai huong
    steps(63.4, 8.8, rate=4.2, gain=0.14)
    honk(67.8, 0.12, count=2, base=760)
    sad(70.4)
    ticks(73.2, 82.8, rate=2.0, pan_l=-0.5, pan_r=0.5)       # 9 co ban banh
    rustle(75.0, 2.0, 0.14)
    for i in range(3):
        pop(78.2 + i * 1.1, 0.15, pan=0.3)
    ticks(83.2, 92.8, rate=3.0, pan_l=0.55, gain=0.18)       # 10 bit tai, nhay gap doi
    honk(87.6, 0.10, count=1, base=1320, pan=0.4)
    ticks(93.2, 102.8, rate=2.6, pan_l=-0.55, pan_r=0.55, gain=0.17)  # 11 chay vong
    steps(93.4, 8.8, rate=5.2, gain=0.15)
    whoosh(96.0, 2.2, 0.12)
    whoosh(99.6, 2.2, 0.12)
    ticks(103.2, 112.8, rate=2.8, pan_l=-0.55, pan_r=0.55, gain=0.17)  # 12 mui banh
    rustle(104.0, 2.6, 0.16)
    for i in range(4):
        ting(107.4 + i * 0.8, 0.08, 1760 + i * 120, pan=0.3)
    ticks(113.2, 122.8, rate=1.5, pan_l=-0.45, gain=0.14)    # 13 dong bo (chi tach trai)
    ticks(113.2, 122.8, rate=1.5, pan_l=0.45, gain=0.14)
    ting(117.6, 0.17, 2093)
    arp(118.2, [784, 988, 1175, 1568], 0.12, 0.12)
    rustle(115.0, 1.8, 0.13)
    ticks(123.2, 132.8, rate=1.5, pan_l=-0.45, gain=0.14)    # 14 mot y dinh
    ticks(123.2, 132.8, rate=1.5, pan_l=0.45, gain=0.14)
    honk(126.4, 0.15, count=2, base=880)
    arp(128.6, [659, 784, 988, 1175], 0.13, 0.12)
    ticks(133.2, 142.8, rate=1.5, pan_l=-0.45, gain=0.13)    # 15 deu nhu nhac
    ticks(133.2, 142.8, rate=1.5, pan_l=0.45, gain=0.13)
    steps(133.4, 8.8, rate=3.8, gain=0.12)
    arp(136.0, [523, 659, 784, 1046], 0.30, 0.10)
    arp(139.6, [659, 784, 988, 1175], 0.30, 0.10)
    ting(144.2, 0.16, 1760)                                  # 16 tai tat
    rustle(145.4, 2.4, 0.15)
    arp(148.0, [659, 784, 988], 0.14, 0.11)
    for i in range(5):                                       # 17 nhai banh
        pop(153.6 + i * 0.72, 0.17, pan=0.3)
    honk(156.2, 0.14, count=1, base=1175)
    arp(157.6, [784, 988, 1175, 1568], 0.13, 0.12)
    ticks(162.6, 169.4, rate=1.1, pan_l=0.5, gain=0.10)      # 18 nhay yeu
    arp(164.4, [659, 740, 659], 0.34, 0.10)
    honk(166.8, 0.09, count=1, base=1175, pan=0.4)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.0, 0.10, "pluck", decay=0.9), 167.8)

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
    st = Stage(_bg("ngaba", 0))
    st.clouds(1.6)
    st.tu(336, 1052, 452, expr="ngac", pose="wide", blink=0, look=0.0)
    st.ear_lamps(336, 1052, 452, 1.6, left=1, right=1, rate=1.5)
    st.person("na", 122, 1052, 362, expr="ngac", pose="point", blink=0, look=1.0)
    st.stall(612, 1056, 204, 1.6)
    st.glow_arrow(204, 652, 132, 652, 1.6, col=(13, 178, 160, 255))
    st.glow_arrow(472, 652, 536, 652, 1.6, col=(232, 130, 30, 255))
    st.badge(168, 588, "NHÀ", 30, (13, 148, 138, 255))
    st.badge(548, 588, "BÁNH", 30, (232, 130, 30, 255))
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("XI NHAN MỌC", (255, 214, 64)),
                                    ("TRÊN TAI TÚ!", (255, 255, 255)),
                                    ("RẼ NHÀ HAY QUÁN BÁNH?", (255, 150, 190)))):
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
        f1 = ImageFont.truetype(FONT_B, 118)
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 130, 30, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE02", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "XE TRÊN MŨ BÁO HƯỚNG THEO Ý ĐỊNH!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(150, 84, 0, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE02.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE02"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE02.mp4", "srt": "XE02.srt",
                    "thumbnail": "XE02.jpg", "seo_json": "XE02-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE02.json",
                    "engine": "engine/render_xe02.py"}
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
             138, 147, 157, 166]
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
