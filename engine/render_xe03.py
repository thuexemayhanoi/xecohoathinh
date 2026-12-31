"""Render tron tap XE03 "Cai mu doi nghi phep" (159s, 18 canh, kich-ban/XE03.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE47).
Gag: xe ti hon nam vong tren vanh mu treo bien xin nghi phep -> luat moi chuyen
di xe duoc chon mot diem nghi -> mo bien/nui/ho -> may in nha phieu phong doi
-> dia chi tiem rua xe -> phong doi = hai suat tam bot -> Tu tam bot, Bap xin
phong ba suat. Camera zoom/pan that tung canh, phu de dot + SRT.
Am thanh: nhac nen NHAC-003 (assets/nhac, loop crossfade) + SFX synth (numpy)
+ SFX ke thua xe03. GIONG THOAI: HOLD cho TTS tieng Viet (mux sau,
khong dung beep/formant gia thoai).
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
from tu import draw_tu, draw_cap, draw_scooter, paste_rotated, OUTLINE
import chars
from chars import draw_person, draw_magnifier
from render_xe01 import clamp, lerp, ease, seg, track

# Chu tiem rua xe: ao xanh duong + tap de (dung khung "tho" co ria mep/tap de)
chars.DESIGNS["tho"] = dict(top=(32, 150, 180, 255), top_sh=(22, 118, 146, 255),
                            pants=(52, 64, 84, 255), shoe=(30, 34, 44, 255),
                            hair="grey", chubby=1.08,
                            skin=(248, 190, 150, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE03.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ tiệm rửa xe": (110, 220, 235)}


def D(v):
    return v * S


# ---------------------------------------------------------------- cache sprite
_cache = {}


def cached(key, fn):
    if key not in _cache:
        if len(_cache) > 1400:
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
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0, cap="on"):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = ("tu", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02), cap)
    if cap == "on":
        fn = lambda: draw_tu(int(hb * S), expr=expr, cap="on", wheel_angle=0.6,
                             hand_l=hl, hand_r=hr, blink=float(blink),
                             look_dx=look, leg_swing=leg, squash=squash)
    elif cap == "bare":      # khong mu, chom toc dung day du
        fn = lambda: draw_tu(int(hb * S), expr=expr, cap="off", hair_scale=1.0,
                             hand_l=hl, hand_r=hr, blink=float(blink),
                             look_dx=look, leg_swing=leg, squash=squash)
    else:                    # "flat": dau tran de doi mu rieng (xe ngu vong / tam bot)
        fn = lambda: draw_tu(int(hb * S), expr=expr, cap="off", hair_scale=0.0,
                             hand_l=hl, hand_r=hr, blink=float(blink),
                             look_dx=look, leg_swing=leg, squash=squash)
    return cached(key, fn)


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


def talk(t, a, b):
    """Doi tu the tay theo nhip noi."""
    return a if int(t / 0.55) % 2 == 0 else b


# ---------------------------------------------------------------- boi canh
def _bg(kind="shop", scroll=0):
    scroll_q = int(scroll // 10 * 10)
    key = ("bg03", kind, scroll_q)

    def make():
        img = Image.new("RGB", (W, H), (170, 225, 250))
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

        def line(pts, fill, w=4):
            d.line([(X(x), X(y)) for x, y in pts], fill=fill,
                   width=max(1, int(w * S)), joint="curve")

        if kind == "street":
            for i in range(10):
                k = i / 9
                col = (int(lerp(110, 205, k)), int(lerp(195, 240, k)),
                       int(lerp(248, 252, k)))
                d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
            el(586, 36, 682, 132, (255, 224, 92, 255), OUTLINE, 4)
            el(604, 54, 664, 114, (255, 240, 160, 255))
            # nha pho + cay cuon theo scroll
            for i in range(-1, 6):
                x0 = -((scroll_q) % 190) + i * 190
                idx = scroll_q // 190 + i
                if idx % 2 == 0:
                    top = 430 + (idx % 3) * 40
                    col = [(250, 205, 120), (170, 228, 200), (245, 190, 190),
                           (190, 215, 250)][idx % 4]
                    rr(x0 + 14, top, x0 + 150, 940, 10, col + (255,), OUTLINE, 3)
                    d.polygon([(X(x0 + 2), X(top + 6)), (X(x0 + 82), X(top - 64)),
                               (X(x0 + 162), X(top + 6))],
                              fill=(176, 84, 62, 255), outline=OUTLINE)
                    rr(x0 + 56, top + 150, x0 + 108, 940, 8, (120, 78, 52, 255), OUTLINE, 3)
                    for wy in (top + 40, top + 110):
                        rr(x0 + 30, wy, x0 + 66, wy + 46, 6, (190, 235, 245, 255), OUTLINE, 3)
                        rr(x0 + 98, wy, x0 + 134, wy + 46, 6, (190, 235, 245, 255), OUTLINE, 3)
                    rr(x0 + 24, top + 196, x0 + 140, top + 238, 8,
                       (13, 148, 138, 255), OUTLINE, 3)
                    txt(x0 + 82, top + 217, ["TIỆM XE", "CÀ PHÊ", "BÁNH MÌ", "TẠP HOÁ"][idx % 4], 24)
                else:
                    rr(x0 + 76, 760, x0 + 98, 940, 8, (120, 78, 52, 255), OUTLINE, 3)
                    for (cx, cy, r) in [(87, 660, 78), (40, 716, 52), (134, 716, 52)]:
                        el(x0 + cx - r, cy - r * 0.8, x0 + cx + r, cy + r * 0.8,
                           (72, 178, 96, 255), OUTLINE, 3)
                    for j in range(5):
                        fx, fy = x0 + 34 + (j * 37) % 110, 630 + (j * 31) % 100
                        el(fx - 8, fy - 8, fx + 8, fy + 8, (255, 150, 180, 255), OUTLINE, 2)
            d.rectangle([0, X(940), W, X(992)], fill=(216, 204, 186))
            d.rectangle([0, X(992), W, H], fill=(96, 102, 116))
            for i in range(7):
                x = -((scroll_q * 1.7) % 160) + i * 160
                rr(x, 1112, x + 90, 1132, 9, (255, 240, 190, 255))
            return img.convert("RGBA")

        # ---- trong nha: shop / wash
        if kind == "wash":
            wall, wall2, sign, sign_txt, sub = ((196, 236, 248), (150, 214, 238),
                                                (13, 118, 168), "TIỆM RỬA XE",
                                                "TẮM BỌT • SẠCH BÓNG")
        else:
            wall, wall2, sign, sign_txt, sub = ((255, 240, 205), (250, 220, 165),
                                                (232, 130, 30), "TIỆM XE",
                                                "XE MÁY • GIAO XE KHẮP PHỐ")
        d.rectangle([0, 0, W, X(940)], fill=wall)
        for i in range(6):     # gach tuong
            d.rectangle([0, X(300 + i * 108), W, X(304 + i * 108)], fill=wall2)
        for i in range(5):
            d.rectangle([X(i * 180), X(300), X(i * 180 + 4), X(940)], fill=wall2)
        # bien lon
        rr(70, 150, 650, 268, 24, sign + (255,), (255, 255, 255, 255), 5)
        rr(88, 166, 632, 252, 16, (255, 252, 244, 255))
        txt(360, 200, sign_txt, 56, sign + (255,))
        txt(360, 240, sub, 25, (90, 70, 40, 255))
        # den treo
        for lx in (130, 360, 590):
            line([(lx, 0), (lx, 74)], OUTLINE, 5)
            d.polygon([(X(lx - 42), X(116)), (X(lx + 42), X(116)), (X(lx + 18), X(70)),
                       (X(lx - 18), X(70))], fill=(255, 198, 26, 255), outline=OUTLINE)
            el(lx - 17, 108, lx + 17, 134, (255, 244, 190, 255), OUTLINE, 3)
        if kind == "wash":
            # voi nuoc cuon tren tuong + bong bot trang tri
            for hx, col in [(104, (232, 64, 64, 255)), (616, (13, 148, 138, 255))]:
                for r in (52, 38, 24):
                    el(hx - r, 470 - r, hx + r, 470 + r, None, col, 9)
                line([(hx, 522), (hx, 610)], col, 10)
                rr(hx - 13, 606, hx + 13, 650, 7, (150, 160, 175, 255), OUTLINE, 3)
            for i in range(16):
                bx, by = 60 + (i * 137) % 600, 330 + (i * 83) % 300
                br = 12 + (i * 29) % 26
                el(bx - br, by - br, bx + br, by + br, (255, 255, 255, 120),
                   (140, 205, 235, 200), 3)
                el(bx - br * 0.45, by - br * 0.55, bx - br * 0.05, by - br * 0.15,
                   (255, 255, 255, 230))
            rr(238, 300, 482, 362, 16, (255, 110, 160, 255), (255, 255, 255, 255), 4)
            txt(360, 331, "PHÒNG TẮM BỌT", 32)
        else:
            # cua so trai + ke mu bao hiem phai + lich tuong
            rr(36, 330, 216, 560, 14, (190, 235, 245, 255), OUTLINE, 4)
            line([(126, 330), (126, 560)], OUTLINE, 4)
            line([(36, 445), (216, 445)], OUTLINE, 4)
            el(150, 356, 196, 402, (255, 224, 92, 255), OUTLINE, 3)
            d.polygon([(X(36), X(560)), (X(96), X(470)), (X(160), X(560))],
                      fill=(120, 200, 130, 255))
            rr(508, 330, 688, 372, 10, (170, 116, 76, 255), OUTLINE, 3)
            rr(508, 470, 688, 512, 10, (170, 116, 76, 255), OUTLINE, 3)
            for i, col in enumerate([(232, 64, 64), (32, 116, 214), (255, 198, 26),
                                     (13, 172, 160), (255, 110, 160), (150, 110, 230)]):
                hx = 548 + (i % 3) * 56
                hy = 372 if i < 3 else 512
                d.pieslice([X(hx - 26), X(hy - 48), X(hx + 26), X(hy + 6)],
                           start=180, end=360, fill=col + (255,), outline=OUTLINE, width=3)
                rr(hx - 28, hy - 8, hx + 28, hy + 2, 4, col + (255,), OUTLINE, 2)
            rr(292, 322, 428, 452, 10, (255, 255, 255, 255), OUTLINE, 3)
            rr(292, 322, 428, 362, 10, (232, 64, 64, 255), OUTLINE, 3)
            txt(360, 342, "LỊCH", 26)
            for r_ in range(3):
                for c_ in range(5):
                    rr(306 + c_ * 23, 376 + r_ * 24, 322 + c_ * 23, 392 + r_ * 24, 3,
                       (235, 240, 246, 255))
        # san
        d.rectangle([0, X(940), W, H], fill=(206, 196, 178) if kind == "shop"
                    else (150, 200, 220))
        for i in range(7):
            line([(i * 120 - 60, 940), (i * 120 - 140, 1280)],
                 (178, 166, 148, 255) if kind == "shop" else (120, 176, 200, 255), 4)
        for i in range(4):
            d.rectangle([0, X(1000 + i * 80), W, X(1004 + i * 80)],
                        fill=(178, 166, 148) if kind == "shop" else (120, 176, 200))
        if kind == "wash":     # rao thoat nuoc + vet nuoc
            el(250, 1150, 470, 1210, (110, 170, 198, 255))
            for i in range(5):
                line([(300 + i * 30, 1162), (300 + i * 30, 1198)], (70, 120, 150, 255), 6)
        return img.convert("RGBA")
    return cached(key, make)


# ---------------------------------------------------------------- stage / prop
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
        f = ImageFont.truetype(FONT_B if bold else FONT_R, max(8, int(size * S)))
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

    def tu(self, gx, gy, h=440, expr="cuoi", pose="grip", blink=0, look=0.0,
           leg=0.0, squash=1.0, cap="on"):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, pose, blink, look, leg, squash, cap)
        self.paste(img, a, gx, gy)

    def person(self, kind, gx, gy, h=420, expr="cuoi", pose="grip", blink=0,
               look=0.0, leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.60)
        img, a = person_sprite(kind, h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)

    def badge(self, cx, cy, txt, size=40, fill=(232, 64, 64, 255),
              tcol=(255, 255, 255, 255), pop=0.0):
        sc = 1.0 + 0.25 * pop
        while size > 22:
            f = ImageFont.truetype(FONT_B, int(size * sc * S))
            if self.d.textlength(txt, font=f) / S <= 600:
                break
            size -= 2
        f = ImageFont.truetype(FONT_B, int(size * sc * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 48 * sc, size * 1.55 * sc
        self.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy + hgt / 2,
                hgt / 2, fill, (255, 255, 255, 255), 4)
        self.d.text((D(cx), D(cy)), txt, font=f, fill=tcol, anchor="mm")

    def bubble(self, cx, cy, txt, size=34, fill=(255, 255, 255, 245),
               tcol=(30, 34, 48, 255), tail=None):
        f = ImageFont.truetype(FONT_B, int(size * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 52, size * 1.9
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

    # ---- xe ti hon + mu + vong
    def scooter(self, gx, gy, length=300, wheel=0.6, tilt=0.0, shadow=True):
        img, a = cached(("scooter03", int(length), round(wheel % 6.28, 1)),
                        lambda: draw_scooter(int(length * S), wheel_angle=wheel))
        if shadow:
            self.shadow(gx, gy, length * 0.92)
        if abs(tilt) < 0.2:
            self.paste(img, a, gx, gy)
        else:
            paste_rotated(self.img, img, a, (D(gx), D(gy)), tilt)
        return img, a

    def cap_only(self, cx, cy, h):
        """Mu xanh ngoc chi vang (khong xe), cy = tam vanh duoi mu, h = chieu cao Tu."""
        cap_w = 0.546 * h
        img, info = cached(("cap03", int(cap_w)),
                           lambda: draw_cap(int(cap_w * S), scooter=False))
        self.img.alpha_composite(img, (int(D(cx) - info["anchor"][0]),
                                       int(D(cy) - info["anchor"][1])))

    def hammock_scooter(self, cx, cy, h, t, sign=True, shake=0.0):
        """Xe ti hon nam vong: cy = diem treo vong, h = chieu cao Tu (ti le)."""
        rock = math.sin(t * 2.3) * 4.5 + shake * math.sin(t * 26) * 7
        hw = 0.34 * h
        sag = 0.085 * h
        # day vong hai dau neo vao vanh mu
        pts = []
        for i in range(17):
            k = i / 16
            x = cx - hw + 2 * hw * k
            y = cy + math.sin(math.pi * k) * sag + math.sin(t * 2.3 + k * 2) * 3
            pts.append((x, y))
        self.line([(cx - hw, cy), (cx - hw - 14, cy - 26)], OUTLINE, 5)
        self.line([(cx + hw, cy), (cx + hw + 14, cy - 26)], OUTLINE, 5)
        # vai vong soc mau
        for off, col in [(16, (255, 110, 160, 255)), (8, (255, 240, 205, 255)),
                         (0, (13, 172, 160, 255))]:
            self.line([(x, y + off) for x, y in pts], col, 9)
        # xe nam trong vong, guong cup (ve xe nghieng + mat ngu Zzz)
        self.scooter(cx, cy + sag + 6, length=0.40 * h, wheel=0.6,
                     tilt=rock - 4, shadow=False)
        # mep vong truoc de len banh xe cho ro xe nam trong vong
        self.line([(x, y + 20) for x, y in pts], (255, 110, 160, 255), 10)
        self.line([(x, y + 29) for x, y in pts], (13, 172, 160, 255), 7)
        # Zzz bay len
        for i in range(3):
            k = ((t * 0.55 + i / 3) % 1.0)
            zx = cx + 0.16 * h + k * 46
            zy = cy - 0.16 * h - k * 78
            self.text(zx, zy, "Z", int(20 + k * 30), (90, 130, 220, int(255 * (1 - k * 0.7))),
                      stroke=2)
        if sign:
            sx = cx + hw + 6 + math.sin(t * 2.3) * 6
            sy = cy + 52
            self.line([(cx + hw, cy + 4), (sx, sy - 26)], OUTLINE, 4)
            self.rr(sx - 74, sy - 28, sx + 74, sy + 28, 10, (255, 252, 240, 255), OUTLINE, 3)
            self.text(sx, sy - 12, "XIN NGHỈ PHÉP", 21, (232, 64, 64, 255))
            self.text(sx, sy + 13, "1 NGÀY", 20, (90, 70, 40, 255))

    def tu_sleep(self, gx, gy, h, t, expr="ngac", pose="point_up", blink=0,
                 look=0.0, leg=0.0, sign=True, shake=0.0):
        """Tu doi mu, xe ti hon nam vong ngu tren dinh mu."""
        self.tu(gx, gy, h, expr, pose, blink, look, leg, cap="flat")
        self.cap_only(gx, gy - 0.955 * h, h)
        self.hammock_scooter(gx, gy - 1.10 * h, h, t, sign=sign, shake=shake)

    def tu_noscoot(self, gx, gy, h, expr="cuoi", pose="grip", blink=0, look=0.0,
                   leg=0.0, squash=1.0):
        """Tu doi mu nhung xe ti hon dang o cho khac (chau bot)."""
        self.tu(gx, gy, h, expr, pose, blink, look, leg, squash, cap="flat")
        self.cap_only(gx, gy - 0.955 * h, h)

    # ---- dao cu chuyen
    def calendar(self, cx, cy, w, ticks=10, prog=1.0, label="10 CHUYẾN LIỀN"):
        h = w * 1.02
        self.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
                12, (30, 34, 48, 70))
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
                (255, 255, 255, 255), OUTLINE, 4)
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.20, 12,
                (232, 64, 64, 255), OUTLINE, 3)
        self.text(cx, cy - h / 2 + h * 0.10, "LỊCH CHẠY XE", int(w * 0.105))
        for sgn in (-1, 1):
            self.el(cx + sgn * w * 0.32 - 10, cy - h / 2 - 16,
                    cx + sgn * w * 0.32 + 10, cy - h / 2 + 12, None, OUTLINE, 5)
        shown = prog * ticks
        for i in range(10):
            col, row = i % 5, i // 5
            x0 = cx - w * 0.42 + col * w * 0.175
            y0 = cy - h * 0.20 + row * h * 0.27
            self.rr(x0, y0, x0 + w * 0.145, y0 + h * 0.22, 6, (240, 246, 252, 255),
                    (190, 200, 214, 255), 2)
            self.text(x0 + w * 0.072, y0 + h * 0.055, str(i + 1), int(w * 0.07),
                      (120, 130, 150, 255))
            if i < shown:
                k = clamp(shown - i)
                mx, my = x0 + w * 0.072, y0 + h * 0.14
                self.line([(mx - w * 0.045, my), (mx - w * 0.012, my + h * 0.045 * k),
                           (mx + w * 0.055 * k, my - h * 0.06 * k)],
                          (13, 172, 130, 255), max(4, int(w * 0.028)))
        if label:
            self.badge(cx, cy + h / 2 + 30, label, 26, (232, 64, 64, 255))

    def ticket(self, cx, cy, w, lines, header="PHIẾU ĐẶT PHÒNG", stamp=None,
               tilt=0.0):
        h = w * 0.92
        self.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
                12, (30, 34, 48, 70))
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
                (255, 252, 240, 255), OUTLINE, 4)
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.20, 12,
                (13, 148, 138, 255), OUTLINE, 3)
        self.text(cx, cy - h / 2 + h * 0.10, header, int(w * 0.095))
        for i, (txt, col, sz) in enumerate(lines):
            self.text(cx, cy - h * 0.16 + i * h * 0.17, txt, int(w * sz), col)
        # duong dut + lo duc hai ben
        yy = cy + h * 0.34
        for i in range(9):
            x = cx - w * 0.42 + i * w * 0.105
            self.line([(x, yy), (x + w * 0.055, yy)], (170, 180, 195, 255), 4)
        for sgn in (-1, 1):
            self.el(cx + sgn * w / 2 - 13, yy - 13, cx + sgn * w / 2 + 13, yy + 13,
                    (255, 240, 205, 255), OUTLINE, 3)
        self.text(cx, cy + h * 0.435, "★ ★ ★", int(w * 0.07), (255, 170, 30, 255))
        if stamp:
            r = w * 0.30
            self.el(cx - r, cy + h * 0.02 - r * 0.55, cx + r, cy + h * 0.02 + r * 0.55,
                    (252, 220, 220, 235), (232, 64, 64, 255), 5)
            self.text(cx, cy + h * 0.02, stamp, int(w * 0.10), (232, 64, 64, 255))

    def picture(self, cx, cy, w, kind, cross=0.0, label=True):
        """Tranh diem nghi: sea / mountain / lake."""
        h = w * 0.92
        self.rr(cx - w / 2 + 6, cy - h / 2 + 8, cx + w / 2 + 6, cy + h / 2 + 8,
                10, (30, 34, 48, 70))
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10,
                (255, 255, 255, 255), OUTLINE, 4)
        x0, y0, x1, y1 = cx - w * 0.42, cy - h * 0.42, cx + w * 0.42, cy + h * 0.30
        self.rr(x0, y0, x1, y1, 8, (170, 225, 250, 255))
        self.el(x1 - w * 0.20, y0 + 8, x1 - w * 0.05, y0 + 8 + w * 0.15,
                (255, 224, 92, 255), OUTLINE, 3)
        if kind == "sea":
            for r_ in range(3):
                yy = y0 + (y1 - y0) * (0.45 + r_ * 0.18)
                pts = [(x0 + (x1 - x0) * i / 12,
                        yy + math.sin(i * 1.6 + r_) * 6) for i in range(13)]
                self.line(pts, (32, 140, 200, 255), 7)
            self.poly([(cx - w * 0.10, y0 + (y1 - y0) * 0.42),
                       (cx + w * 0.12, y0 + (y1 - y0) * 0.42),
                       (cx + w * 0.05, y0 + (y1 - y0) * 0.58),
                       (cx - w * 0.04, y0 + (y1 - y0) * 0.58)], (146, 84, 52, 255))
            self.poly([(cx, y0 + (y1 - y0) * 0.10), (cx, y0 + (y1 - y0) * 0.42),
                       (cx + w * 0.14, y0 + (y1 - y0) * 0.42)], (255, 255, 255, 255))
            name = "BIỂN"
        elif kind == "mountain":
            self.poly([(x0 + 6, y1), (cx - w * 0.12, y0 + (y1 - y0) * 0.22),
                       (cx + w * 0.10, y1)], (110, 170, 120, 255))
            self.poly([(cx - w * 0.08, y1), (cx + w * 0.16, y0 + (y1 - y0) * 0.12),
                       (x1 - 4, y1)], (84, 148, 104, 255))
            self.poly([(cx + w * 0.16, y0 + (y1 - y0) * 0.12),
                       (cx + w * 0.09, y0 + (y1 - y0) * 0.30),
                       (cx + w * 0.23, y0 + (y1 - y0) * 0.30)], (255, 255, 255, 255))
            name = "NÚI"
        else:
            self.el(x0 + 8, y0 + (y1 - y0) * 0.52, x1 - 8, y1 - 6, (90, 190, 225, 255))
            for i in range(3):
                yy = y0 + (y1 - y0) * (0.66 + i * 0.12)
                self.arc(cx - w * 0.20, yy - 14, cx + w * 0.20, yy + 14,
                         15, 165, (255, 255, 255, 220), 5)
            self.line([(x0 + w * 0.14, y0 + (y1 - y0) * 0.55),
                       (x0 + w * 0.14, y0 + (y1 - y0) * 0.30)], (120, 78, 52, 255), 9)
            self.el(x0 + w * 0.02, y0 + (y1 - y0) * 0.06, x0 + w * 0.28,
                    y0 + (y1 - y0) * 0.42, (72, 178, 96, 255), OUTLINE, 3)
            name = "HỒ"
        if label:
            self.text(cx, cy + h * 0.40, name, int(w * 0.14), (40, 60, 90, 255))
        if cross > 0.02:
            k = ease(clamp(cross), "out")
            ax, ay = cx - w * 0.40, cy - h * 0.40
            bx, by = cx + w * 0.40, cy + h * 0.42
            self.line([(ax, ay), (lerp(ax, bx, k), lerp(ay, by, k))],
                      (232, 64, 64, 255), 13)
            if cross > 0.5:
                k2 = ease(clamp((cross - 0.5) * 2), "out")
                self.line([(bx, ay), (lerp(bx, ax, k2), lerp(ay, by, k2))],
                          (232, 64, 64, 255), 13)

    def printer(self, cx, gy, w, prog, t):
        """May in nha phieu: prog 0..1 phieu dai dan ra tren."""
        h = w * 0.52
        self.shadow(cx, gy, w * 1.05)
        if prog > 0.02:
            ph = w * 0.78 * ease(clamp(prog), "out")
            self.rr(cx - w * 0.34, gy - h - ph, cx + w * 0.34, gy - h + 16, 8,
                    (255, 252, 240, 255), OUTLINE, 3)
            self.text(cx, gy - h - ph + 30, "PHIẾU ĐẶT PHÒNG", int(w * 0.085),
                      (13, 148, 138, 255))
            if prog > 0.45:
                self.text(cx, gy - h - ph + 66, "PHÒNG ĐÔI", int(w * 0.13),
                          (232, 64, 64, 255))
            if prog > 0.75:
                self.text(cx, gy - h - ph + 100, "2 SUẤT", int(w * 0.11),
                          (40, 60, 90, 255))
        self.rr(cx - w / 2, gy - h, cx + w / 2, gy, 16, (70, 84, 110, 255), OUTLINE, 4)
        self.rr(cx - w / 2 + 14, gy - h + 14, cx + w / 2 - 14, gy - h + 52, 10,
                (38, 46, 64, 255))
        blink = (int(t * 3) % 2 == 0)
        self.el(cx + w * 0.34, gy - h + 62, cx + w * 0.34 + 22, gy - h + 84,
                (90, 230, 140, 255) if blink else (40, 140, 90, 255), OUTLINE, 3)
        self.rr(cx - w * 0.36, gy - 58, cx + w * 0.10, gy - 30, 8,
                (255, 198, 26, 255), OUTLINE, 3)
        self.text(cx - w * 0.13, gy - 44, "IN PHIẾU", int(w * 0.085), (40, 34, 20, 255))

    def chair(self, cx, gy, w=210):
        self.shadow(cx, gy, w * 1.1)
        self.rr(cx - w / 2, gy - 300, cx - w / 2 + 26, gy - 120, 10,
                (170, 116, 76, 255), OUTLINE, 3)
        self.rr(cx + w / 2 - 26, gy - 300, cx + w / 2, gy - 120, 10,
                (170, 116, 76, 255), OUTLINE, 3)
        self.rr(cx - w / 2, gy - 300, cx + w / 2, gy - 252, 12,
                (196, 142, 92, 255), OUTLINE, 3)
        self.rr(cx - w / 2 - 12, gy - 148, cx + w / 2 + 12, gy - 104, 12,
                (232, 130, 30, 255), OUTLINE, 4)
        for sgn in (-1, 1):
            self.rr(cx + sgn * w * 0.40 - 13, gy - 108, cx + sgn * w * 0.40 + 13, gy,
                    7, (146, 84, 52, 255), OUTLINE, 3)

    def pillow(self, cx, cy, w=190, tilt=0.0):
        h = w * 0.62
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.42,
                (190, 225, 250, 255), OUTLINE, 4)
        self.rr(cx - w / 2 + 16, cy - h / 2 + 14, cx + w / 2 - 16, cy + h / 2 - 14,
                h * 0.34, (225, 242, 252, 255), outline=None)
        self.star(cx, cy, w * 0.13, (255, 198, 26, 255))
        for sgn in (-1, 1):
            self.el(cx + sgn * w * 0.40 - 12, cy - 12, cx + sgn * w * 0.40 + 12,
                    cy + 12, (150, 200, 235, 255), OUTLINE, 3)

    def bubbles(self, cx, cy, t, n=14, spread=120, rise=170, seed=0):
        for i in range(n):
            k = ((t * 0.42 + i / n + seed) % 1.0)
            bx = cx + math.sin(i * 2.7 + seed * 9) * spread + math.sin(t * 3 + i) * 9
            by = cy - k * rise
            br = 9 + (i * 37) % 22
            a = int(235 * (1 - k * 0.55))
            self.el(bx - br, by - br, bx + br, by + br, (255, 255, 255, int(a * 0.55)),
                    (150, 215, 245, a), 3)
            self.el(bx - br * 0.45, by - br * 0.55, bx - br * 0.05, by - br * 0.15,
                    (255, 255, 255, a))

    def foam_pile(self, cx, gy, w, hgt, t, seed=0):
        """Dong bot trang phinh len: nhieu bong tron chong nhau."""
        rows = max(2, int(hgt / 52))
        for r_ in range(rows):
            k = r_ / max(1, rows - 1)
            ww = w * (1 - k * 0.42)
            n = max(3, int(ww / 56))
            yy = gy - r_ * 50
            for i in range(n):
                bx = cx - ww / 2 + ww * (i + 0.5) / n + math.sin(seed + r_ * 3 + i * 2.1) * 10
                br = 34 + ((i * 29 + r_ * 17 + seed) % 22) + math.sin(t * 4 + i + r_) * 3
                self.el(bx - br, yy - br, bx + br, yy + br * 0.82,
                        (255, 255, 255, 255), (170, 220, 242, 255), 3)
                self.el(bx - br * 0.45, yy - br * 0.6, bx - br * 0.05, yy - br * 0.2,
                        (235, 250, 255, 255))

    def tub(self, cx, gy, w, t, foam_h=90):
        """Chau tam bot: than chau + bot tran mieng."""
        h = w * 0.42
        self.shadow(cx, gy, w * 1.08)
        self.poly([(cx - w / 2, gy - h), (cx + w / 2, gy - h),
                   (cx + w * 0.40, gy), (cx - w * 0.40, gy)], (64, 170, 220, 255))
        self.rr(cx - w / 2 - 14, gy - h - 26, cx + w / 2 + 14, gy - h + 22, 20,
                (32, 140, 200, 255), OUTLINE, 4)
        self.foam_pile(cx, gy - h - 6, w * 0.96, foam_h, t, seed=3)
        self.text(cx, gy - h * 0.42, "TẮM BỌT", int(w * 0.11), (255, 255, 255, 255),
                  stroke=3)
        self.bubbles(cx, gy - h - foam_h, t, n=10, spread=w * 0.42, rise=150, seed=1)

    def spray(self, x0, y0, x1, y1, t, col=(255, 255, 255, 255), n=26, spread=54):
        """Tia bot tu voi phun toi dich, hat bot chay doc tia."""
        self.line([(x0, y0), (x1, y1)], (200, 238, 252, 200), 16)
        for i in range(n):
            k = ((t * 1.9 + i / n) % 1.0)
            bx = lerp(x0, x1, k) + math.sin(i * 4.3) * spread * k
            by = lerp(y0, y1, k) + math.cos(i * 3.1) * spread * 0.7 * k
            br = 7 + k * 20 + (i % 4) * 3
            self.el(bx - br, by - br, bx + br, by + br, col, (170, 220, 242, 255), 2)
        # dau voi
        self.rr(x0 - 16, y0 - 16, x0 + 16, y0 + 16, 8, (150, 160, 175, 255), OUTLINE, 3)
        self.el(x0 - 9, y0 - 9, x0 + 9, y0 + 9, (70, 84, 110, 255))

    def dream(self, cx, cy, t, prog=1.0):
        """Bong bong mo chua bien/nui/ho hien dan."""
        sc = ease(clamp(prog), "back")
        if sc <= 0.05:
            return
        for i, (dx, dy, r) in enumerate([(0, 120, 16), (-26, 88, 24), (10, 52, 34)]):
            self.el(cx + dx - r * sc, cy + dy - r * sc, cx + dx + r * sc,
                    cy + dy + r * sc, (255, 255, 255, 240), OUTLINE, 3)
        w, h = 470 * sc, 240 * sc
        for (dx, dy, r) in [(-w * 0.34, 10, h * 0.42), (0, -h * 0.18, h * 0.55),
                            (w * 0.34, 10, h * 0.42), (-w * 0.18, h * 0.22, h * 0.40),
                            (w * 0.18, h * 0.22, h * 0.40), (0, h * 0.10, h * 0.52)]:
            self.el(cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r,
                    (255, 255, 255, 246), OUTLINE, 3)
        self.el(cx - w * 0.44, cy - h * 0.42, cx + w * 0.44, cy + h * 0.42,
                (255, 255, 255, 246))
        kinds = ["sea", "mountain", "lake"]
        for i, kind in enumerate(kinds):
            k = clamp(prog * 3 - i * 0.7)
            if k <= 0.05:
                continue
            bob = math.sin(t * 3 + i * 2.1) * 6
            self.picture(cx + (i - 1) * w * 0.30, cy + bob, max(24, 138 * sc * ease(k, "back")),
                         kind, label=True)

    def magnifier(self, cx, cy, w=170):
        img = cached(("mag03", int(w)), lambda: draw_magnifier(int(w * S)))
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height * 0.68)))


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {
    1: ((360, 640, 1.16), (360, 600, 1.24)),
    2: ((360, 690, 1.05), (350, 670, 1.12)),
    3: ((360, 700, 1.05), (380, 700, 1.11)),
    4: ((360, 690, 1.05), (360, 680, 1.12)),
    5: ((360, 700, 1.05), (380, 690, 1.12)),
    6: ((360, 660, 1.05), (360, 630, 1.13)),
    7: ((360, 690, 1.06), (360, 680, 1.13)),
    8: ((330, 700, 1.05), (400, 700, 1.12)),
    9: ((360, 680, 1.08), (370, 660, 1.16)),
    10: ((360, 700, 1.05), (380, 700, 1.11)),
    11: ((360, 680, 1.06), (360, 670, 1.13)),
    12: ((340, 700, 1.05), (420, 690, 1.12)),
    13: ((360, 700, 1.05), (370, 690, 1.11)),
    14: ((360, 690, 1.06), (360, 680, 1.13)),
    15: ((360, 710, 1.05), (360, 700, 1.12)),
    16: ((360, 700, 1.05), (370, 690, 1.12)),
    17: ((360, 700, 1.06), (360, 690, 1.13)),
    18: ((360, 700, 1.06), (360, 690, 1.02)),
}


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    dur = sc["end"] - sc["start"]
    k = clamp(lt / dur)
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("shop"))
    elif sn <= 12:
        st = Stage(_bg("street", scroll=lt * 26 if sn == 12 else 0))
        st.clouds(t)
    elif sn == 13:
        st = Stage(_bg("street", scroll=lt * 300))
        st.clouds(t)
    else:
        st = Stage(_bg("wash"))

    if sn == 1:
        # Can mat Tu: xe nam vong ngu tren vanh mu, Zzz bay
        st.tu_sleep(330, gy + 26, 540, t, expr="ngac",
                    pose=talk(t, "point_up", "scratch"), blink=blink_at(t),
                    look=0.8)
        st.badge(360, 356, "XE TRÊN MŨ ĐANG NGỦ VÕNG?!", 34,
                 (232, 64, 64, 255), pop=seg(lt, 0.1, 0.7, "back"))
        st.sparkles(560, 470, t, n=6, rad=56)

    elif sn == 2:
        st.person("na", 176, gy, 440, expr="cuoi", pose=talk(t, "point", "wave_a"),
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu_sleep(508, gy, 470, t, expr="ngac", pose="scratch",
                    blink=blink_at(t), look=-0.6)
        # bien phong to giua khung, dua qua dua lai
        sx = 322 + math.sin(t * 2.3) * 10
        st.line([(508, gy - 470 * 1.06), (sx + 90, 470)], OUTLINE, 4)
        st.rr(sx - 168, 402, sx + 168, 522, 16, (255, 252, 240, 255), OUTLINE, 4)
        st.text(sx, 438, "XIN NGHỈ PHÉP", 44, (232, 64, 64, 255))
        st.text(sx, 486, "MỘT NGÀY", 38, (40, 60, 90, 255))
        if lt > 5.5:   # xe ngap: bong bong moai
            st.bubble(508, gy - 470 * 1.34, "ngáp…", 30, tail=(508, gy - 470 * 1.16))

    elif sn == 3:
        st.tu_sleep(196, gy, 470, t, expr="lo", pose=talk(t, "point", "wide"),
                    blink=blink_at(t), look=0.9)
        # hang xe cho giao
        for i, (x, ln) in enumerate([(352, 196), (502, 196), (642, 180)]):
            yy = gy - (14 if i == 1 else 0)
            st.scooter(x, yy, length=ln, wheel=0.6 + i)
            st.badge(x, yy - ln * 0.66, f"GIAO {i + 1}", 21,
                     (13, 148, 138, 255))
        st.badge(360, 392, "HÔM NAY GIAO XE KHẮP PHỐ!", 32, (232, 130, 30, 255),
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        st.person("na", 168, gy, 450, expr="cuoi", pose=talk(t, "point", "point_up"),
                  blink=blink_at(t, 0.3), look=0.9)
        st.calendar(382, 640, 290, ticks=10, prog=seg(lt, 0.6, 5.2),
                    label="10 CHUYẾN • 0 NGHỈ")
        st.tu_sleep(622, gy, 385, t, expr="lo", pose="scratch",
                    blink=blink_at(t), look=-0.8, sign=False)
        st.badge(360, 372, "MỖI CHUYẾN: 1 ĐIỂM NGHỈ", 32, (13, 148, 138, 255),
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Tu dat mu len ghe cho xe nghi ngay san tiem -> xe lac guong tu choi
        st.tu(176, gy, 470, expr="cuoi", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=0.9, cap="bare")
        st.chair(420, gy, 260)
        shake = seg(lt, 2.2, 3.0)
        st.cap_only(420, gy - 286, 580)
        st.hammock_scooter(420, gy - 286 - 0.15 * 580, 580, t, sign=True,
                           shake=shake)
        if shake > 0.3:
            st.badge(420, 430, "KHÔNG! ✗", 36, (232, 64, 64, 255),
                     pop=seg(lt, 2.4, 3.1, "back"))
            st.rings(420, gy - 380, t, col=(232, 64, 64, 255), r0=40)
        # tranh du lich tren tuong phia sau
        st.picture(614, 560, 150, "sea")

    elif sn == 6:
        st.person("na", 168, gy, 450, expr="cuoi", pose=talk(t, "point_up", "point"),
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu_sleep(520, gy, 450, t, expr="ngac", pose="scratch",
                    blink=blink_at(t), look=-0.5, sign=False)
        st.dream(400, 500, t, prog=seg(lt, 0.5, 2.6))
        st.badge(360, 300, "ĐIỂM NGHỈ THẬT SỰ!", 34, (150, 110, 230, 255),
                 pop=seg(lt, 0.3, 1.0, "back"))

    elif sn == 7:
        # Tu gach ca ba tranh bien/nui/ho -> xe tinh day
        awake = seg(lt, 5.6, 6.4)
        for i, kind in enumerate(["sea", "mountain", "lake"]):
            x = 140 + i * 220
            cross = seg(lt, 0.8 + i * 1.3, 2.0 + i * 1.3)
            st.picture(x, 468 + math.sin(t * 2.6 + i * 2) * 6, 196, kind,
                       cross=cross)
        if awake < 0.5:
            st.tu_sleep(360, gy, 460, t, expr="lo", pose=talk(t, "point", "wide"),
                        blink=blink_at(t), sign=False)
        else:
            st.tu(360, gy + bob * 0.4, 460, expr="ngac", pose="cheer",
                  blink=blink_at(t))
            st.rings(360, gy - 460 * 1.22, t, r0=34)
            st.badge(360, 716, "BÍP! XE TỈNH RỒI!", 34, (13, 148, 138, 255),
                     pop=seg(lt, 5.8, 6.5, "back"))
            st.sparkles(360, gy - 460 * 1.22, t, n=8, rad=110)

    elif sn == 8:
        st.printer(148, gy, 262, prog=seg(lt, 0.8, 4.6), t=t)
        st.person("na", 458, gy, 425, expr="ngac", pose=talk(t, "point_l", "wave_a"),
                  blink=blink_at(t, 0.3), look=-0.9)
        st.tu(624, gy, 425, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        if lt > 4.2:
            st.rings(624, gy - 425 * 1.22, t, r0=30)
            st.badge(430, 408, "XE TỰ ĐẶT PHÒNG RỒI!", 32, (232, 64, 64, 255),
                     pop=seg(lt, 4.4, 5.1, "back"))

    elif sn == 9:
        st.tu(238, gy, 500, expr="ngac", pose="hold", blink=blink_at(t), look=0.4)
        tk_y = 700 + math.sin(t * 3.2) * 7
        st.ticket(540, tk_y, 290,
                  [("PHÒNG ĐÔI", (232, 64, 64, 255), 0.16),
                   ("2 SUẤT", (40, 60, 90, 255), 0.12),
                   ("NHẬN PHÒNG: HÔM NAY", (90, 70, 40, 255), 0.075)])
        # mui ten Tu <-> xe tren mu + dau hoi
        st.line([(392, 620), (452, 640)], (232, 64, 64, 255), 7)
        st.poly([(452, 640), (428, 626), (432, 654)], (232, 64, 64, 255))
        st.line([(452, 560), (392, 540)], (13, 148, 138, 255), 7)
        st.poly([(392, 540), (416, 526), (412, 554)], (13, 148, 138, 255))
        for i, (qx, qy) in enumerate([(150, 470), (560, 420), (640, 560)]):
            st.text(qx, qy + math.sin(t * 4 + i * 2) * 10, "?", 64,
                    (232, 64, 64, 255), stroke=4)
        st.rings(238, gy - 500 * 1.22, t, r0=32)

    elif sn == 10:
        st.tu(210, gy, 470, expr="ngac", pose="hold", blink=blink_at(t), look=0.9)
        st.ticket(210, 760, 220,
                  [("PHÒNG ĐÔI", (232, 64, 64, 255), 0.15),
                   ("2 SUẤT", (40, 60, 90, 255), 0.12)])
        # Bap om goi chay vao tu phai
        run = seg(lt, 0.2, 2.2, "out")
        bx = lerp(820, 520, run)
        bb = abs(math.sin(t * 9)) * 16 if lt < 2.4 else math.sin(t * 5) * 5
        st.person("bap", bx, gy - bb, 440, expr="cuoi",
                  pose="hug" if lt < 2.4 else talk(t, "plead", "cheer"),
                  blink=blink_at(t, 0.6), look=-0.9,
                  leg=leg if lt < 2.4 else 0.0)
        st.pillow(bx - 6, gy - bb - 440 * 0.52, 200)
        if lt > 3.0:
            st.badge(392, 412, "CHỈ CÓ 2 SUẤT THÔI!", 32, (232, 130, 30, 255),
                     pop=seg(lt, 3.2, 3.9, "back"))
            st.rings(210, gy - 470 * 1.22, t, col=(232, 64, 64, 255), r0=30)

    elif sn == 11:
        st.person("na", 160, gy, 450, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu(586, gy, 450, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.9)
        # phieu phong to giua khung + kinh lup soi dia chi
        st.ticket(372, 640, 340,
                  [("PHÒNG ĐÔI • 2 SUẤT", (232, 64, 64, 255), 0.105),
                   ("ĐỊA CHỈ:", (90, 70, 40, 255), 0.085),
                   ("TIỆM RỬA XE CUỐI PHỐ", (13, 118, 168, 255), 0.095),
                   ("NHẬN PHÒNG: NGAY BÂY GIỜ", (232, 64, 64, 255), 0.08)],
                  header="PHIẾU ĐẶT PHÒNG")
        mx = 522 + math.sin(t * 2.2) * 34
        st.magnifier(mx, 768 + math.cos(t * 2.2) * 20, 170)
        st.badge(360, 392, "KHÔNG PHẢI KHÁCH SẠN?!", 34, (150, 110, 230, 255),
                 pop=seg(lt, 0.4, 1.1, "back"))

    elif sn == 12:
        # Tu doi mu len, xe chi duong, vong gap gon
        walk = seg(lt, 2.6, 8.6)
        tx = lerp(230, 430, walk)
        st.tu(tx, gy + (bob if lt > 2.6 else 0), 470, expr="ngac",
              pose=talk(t, "point", "grip"), blink=blink_at(t), look=0.9,
              leg=leg if lt > 2.6 else 0.0)
        # mui ten chi duong + ghim tiem rua xe
        ax = tx + 190
        st.line([(ax - 60, 560), (ax + 60, 560)], (13, 172, 130, 255), 12)
        st.poly([(ax + 108, 560), (ax + 52, 528), (ax + 52, 592)], (13, 172, 130, 255))
        st.el(596, 420, 676, 500, (232, 64, 64, 255), OUTLINE, 4)
        st.poly([(612, 492), (660, 492), (636, 552)], (232, 64, 64, 255))
        st.text(636, 460, "RỬA", 30)
        st.text(636, 488, "XE", 26)
        st.rings(tx, gy - 470 * 1.22, t, r0=32)
        # vong gap gon duoi chan + bien nghi phep roi
        st.rr(tx - 150, gy - 34, tx - 60, gy - 6, 12, (255, 110, 160, 255), OUTLINE, 3)
        st.text(tx - 105, gy - 20, "võng gấp", 20, (255, 255, 255, 255))
        st.badge(360, 372, "XE CHỈ ĐƯỜNG ĐI RỬA XE!", 32, (13, 148, 138, 255),
                 pop=seg(lt, 0.4, 1.1, "back"))

    elif sn == 13:
        # Doan di qua pho, xe hat bip bip, Tu om phieu
        st.person("na", 190, gy - 18 + bob, 430, expr="cuoi",
                  pose=talk(t, "point", "grip"), blink=blink_at(t, 0.3),
                  look=0.8, leg=leg)
        st.tu(440, gy + bob * 0.7, 470, expr="ngac", pose="hold",
              blink=blink_at(t), look=0.6, leg=-leg)
        st.ticket(440, 780, 190,
                  [("PHÒNG ĐÔI", (232, 64, 64, 255), 0.14),
                   ("2 SUẤT", (40, 60, 90, 255), 0.11)])
        st.rings(440, gy - 470 * 1.22, t, r0=32)
        # not nhac bip bip + bong bot bay truoc
        for i in range(4):
            kk = ((t * 0.7 + i / 4) % 1.0)
            st.text(440 + 60 + kk * 130, gy - 560 - kk * 120, "♪",
                    int(30 + kk * 26), (13, 148, 138, int(255 * (1 - kk))), stroke=2)
        st.bubbles(620, 900, t, n=9, spread=70, rise=260, seed=2)
        if lt > 5.6:
            st.badge(520, 430, "TIỆM RỬA XE KIA RỒI!", 30, (13, 118, 168, 255),
                     pop=seg(lt, 5.8, 6.5, "back"))

    elif sn == 14:
        # Chu tiem mo cua, hai voi bot: mot cho xe lon, mot mini cho xe tren mu
        st.person("tho", 180, gy, 470, expr="cuoi", pose=talk(t, "point", "wide"),
                  blink=blink_at(t, 0.45), look=0.9)
        st.el(112, gy - 470 * 1.10, 248, gy - 470 * 0.94, (13, 118, 168, 255), OUTLINE, 3)
        st.rr(104, gy - 470 * 0.99, 262, gy - 470 * 0.94, 8,
              (10, 92, 134, 255), OUTLINE, 3)          # mu luoi trai chu tiem
        st.tu(540, gy, 470, expr="ngac", pose="wide", blink=blink_at(t), look=-0.8)
        spray_k = seg(lt, 2.4, 3.2)
        if spray_k > 0.05:
            st.spray(392, 726, 500, gy - 120, t)                    # voi lon
            st.spray(392, 690, 540, gy - 470 * 1.16, t, n=18, spread=34)  # voi mini
            st.foam_pile(520, gy - 10, 300, 90 * spray_k, t, seed=5)
        st.badge(360, 392, "2 SUẤT TẮM BỌT ĐẶT TRƯỚC!", 32, (13, 118, 168, 255),
                 pop=seg(lt, 0.3, 1.0, "back"))

    elif sn == 15:
        # Xe ti hon lao vao chau bot mini, lan vong vong sung suong
        st.tu_noscoot(196, gy, 480, expr="tit", pose=talk(t, "cheer", "point"),
                      blink=blink_at(t), look=0.9)
        st.tub(500, gy + 6, 360, t, foam_h=110)
        roll = math.sin(t * 3.4) * 15
        st.scooter(500 + math.sin(t * 1.7) * 40, gy - 178, length=230,
                   wheel=t * 6, tilt=roll, shadow=False)
        st.bubbles(500, gy - 260, t, n=16, spread=150, rise=220, seed=3)
        st.heart(640, 520 + math.sin(t * 3) * 12, 34)
        st.heart(392, 470 + math.cos(t * 3.4) * 12, 26, (255, 150, 180, 255))
        st.badge(360, 392, "PHÒNG ĐÔI = 2 SUẤT TẮM BỌT!", 32, (232, 64, 64, 255),
                 pop=seg(lt, 0.3, 1.0, "back"))

    elif sn == 16:
        # Voi bot thu hai quay sang Tu, bot phu kin ao vang con chom toc
        st.person("na", 160, gy, 450, expr="tit", pose=talk(t, "point", "cheer"),
                  blink=blink_at(t, 0.3), look=0.9)
        foam_k = seg(lt, 1.2, 4.8)
        st.tu_noscoot(480, gy, 480, expr="ngac" if foam_k < 0.7 else "tit",
                      pose="wide", blink=blink_at(t), look=-0.6)
        st.spray(300, 640, 470, gy - 480 * 0.62, t, n=30, spread=70)
        if foam_k > 0.05:
            st.foam_pile(480, gy - 6, 340, 480 * 0.99 * foam_k, t, seed=7)
        if foam_k > 0.75:
            # chom toc dung tho ra tren dong bot
            ty = gy - 480 * 0.99 - 44
            for dx, th in [(-34, 52), (0, 74), (34, 56)]:
                st.poly([(480 + dx - 22, ty + 30), (480 + dx * 1.3, ty + 30 - th),
                         (480 + dx + 22, ty + 30)], (28, 30, 40, 255))
            st.badge(480, 400, "CHỈ CÒN CHỎM TÓC!", 32, (232, 130, 30, 255),
                     pop=seg(lt, 5.0, 5.7, "back"))
        st.bubbles(480, 760, t, n=12, spread=170, rise=240, seed=4)

    elif sn == 17:
        # Tu cuoi trong dong bot, xe sach bong bip, bien nghi phep roi xuong
        st.tu_noscoot(300, gy, 480, expr="tit", pose=talk(t, "cheer", "wide"),
                      blink=blink_at(t))
        st.foam_pile(300, gy - 6, 370, 372, t, seed=9)
        # xe sach bong trong chau mini ben phai
        st.tub(580, gy + 6, 250, t, foam_h=70)
        st.scooter(580, gy - 150, length=190, wheel=0.6,
                   tilt=math.sin(t * 4) * 6, shadow=False)
        st.sparkles(580, gy - 210, t, n=8, rad=96)
        st.rings(580, gy - 200, t, r0=28)
        # bien xin nghi phep roi xoay xuong san
        fall = seg(lt, 2.6, 4.4, "in")
        sx, sy = lerp(430, 452, fall), lerp(520, gy - 40, fall)
        st.rr(sx - 92, sy - 30, sx + 92, sy + 30, 10, (255, 252, 240, 255), OUTLINE, 3)
        st.text(sx, sy - 12, "XIN NGHỈ PHÉP", 24, (200, 190, 180, 255))
        st.text(sx, sy + 14, "hết hạn ✓", 22, (13, 172, 130, 255))
        st.badge(360, 392, "NGHỈ PHÉP KIỂU NÀY MÁT THẬT!", 31, (13, 148, 138, 255),
                 pop=seg(lt, 0.3, 1.0, "back"))
        st.bubbles(360, 820, t, n=14, spread=260, rise=280, seed=5)

    elif sn == 18:
        # Bap nhay vao chau bot, ca ba cuoi, xe treo bien mai lam viec tiep
        st.person("na", 150, gy, 405, expr="tit", pose=talk(t, "cheer", "wave_a"),
                  blink=blink_at(t, 0.3), look=0.8)
        st.tu_noscoot(345, gy, 470, expr="tit", pose="cheer", blink=blink_at(t))
        st.foam_pile(345, gy - 6, 290, 180, t, seed=11)
        jump = seg(lt, 0.6, 1.8)
        bx = lerp(830, 572, jump)
        by = gy - math.sin(math.pi * clamp(jump)) * 190
        st.person("bap", bx, by, 430, expr="tit",
                  pose="cheer" if jump < 1 else talk(t, "cheer", "plead"),
                  blink=blink_at(t, 0.6), look=-0.7, squash=0.94 if jump >= 1 else 1.0)
        st.tub(572, gy + 8, 292, t, foam_h=84)
        if jump >= 1:
            st.bubbles(572, gy - 190, t, n=18, spread=150, rise=260, seed=6)
            st.foam_pile(572, gy - 150, 250, 62, t, seed=13)
        # xe sach bong tren mu Tu + bien mai lam viec tiep
        st.scooter(345, gy - 470 * 1.10, length=0.40 * 470, wheel=t * 2,
                   tilt=math.sin(t * 3) * 4, shadow=False)
        st.badge(512, gy - 470 * 1.13, "MAI LÀM VIỆC TIẾP ✓", 25,
                 (13, 172, 130, 255))
        st.sparkles(345, gy - 470 * 1.18, t, n=8, rad=110)
        if lt > 6.2:
            st.badge(360, 372, "XE CỘ HOẠT HÌNH • XE03", 34, (232, 64, 64, 255),
                     pop=seg(lt, 6.4, 7.1, "back"))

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
    txt = "XE03 • CÁI MŨ ĐÒI NGHỈ PHÉP"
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
    rng = np.random.default_rng(3)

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

    def engine(t0, dur, f0, f1, gain=0.24, pan=0.0):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
               + 0.16 * np.sin(4 * ph))
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += np.convolve(rng.standard_normal(length),
                           np.ones(24) / 24, mode="same") * 0.32
        add(sig * env(length, 0.03) * gain, t0, pan=pan)

    def putt(t0, dur=2.4, gain=0.16, pan=0.0):
        """May no lup bup khi xe ngu / chay cham."""
        steps = int(dur / 0.24)
        for i in range(steps):
            add(tone(120, 70, 0.16, gain, "sine", decay=0.07), t0 + i * 0.24, pan=pan)
            add(noise(0.07, gain * 0.5, lp=20, decay=0.04), t0 + i * 0.24, pan=pan)

    def honk(t0, gain=0.18, count=2, pan=0.0, base=880):
        for i in range(count):
            add(tone(base, base - 20, 0.15, gain, "square"), t0 + i * 0.21, pan=pan)
            add(tone(base * 1.25, base * 1.22, 0.15, gain * 0.55, "square"),
                t0 + i * 0.21, pan=pan)

    def pop(t0, gain=0.30, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def bubbles_sfx(t0, dur=2.6, gain=0.16, count=11):
        for i in range(count):
            tt = t0 + dur * (i + rng.random() * 0.6) / count
            add(tone(700 + rng.random() * 900, 300, 0.12, gain, "sine", decay=0.05),
                tt, pan=-0.5 + rng.random())

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16),
            t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def yawn(t0, gain=0.15, pan=0.0):
        add(tone(420, 240, 0.85, gain, "sine", decay=0.55), t0, pan=pan)
        add(tone(240, 360, 0.5, gain * 0.7, "sine", decay=0.35), t0 + 0.8, pan=pan)
        add(noise(1.1, gain * 0.35, sweep=(40, 90)), t0, pan=pan)

    def snore(t0, dur=2.6, gain=0.13):
        for i in range(int(dur / 0.85)):
            add(tone(150, 95, 0.42, gain, "sine", decay=0.28), t0 + i * 0.85)
            add(noise(0.4, gain * 0.6, sweep=(60, 30)), t0 + i * 0.85)

    def rustle(t0, dur=0.9, gain=0.13):
        add(noise(dur, gain, sweep=(4, 2)), t0)
        for i in range(5):
            add(noise(0.10, gain * 0.9, lp=3, decay=0.05), t0 + i * dur / 5)

    def printer_sfx(t0, dur=3.6):
        for i in range(14):
            add(noise(0.12, 0.16, lp=6, decay=0.07), t0 + i * dur / 14,
                pan=-0.4 + (i % 3) * 0.25)
            add(tone(1800, 1400, 0.06, 0.06, "square", decay=0.03), t0 + i * dur / 14)
        add(tone(880, 880, 0.22, 0.14, "square", decay=0.14), t0 + dur + 0.1)
        add(tone(1320, 1320, 0.3, 0.14, "square", decay=0.2), t0 + dur + 0.36)

    def spray_sfx(t0, dur=3.0, gain=0.20, pan=0.0):
        add(noise(dur, gain, sweep=(3, 9)), t0, pan=pan)
        bubbles_sfx(t0 + 0.3, dur - 0.4, gain * 0.75, count=int(dur * 5))

    def splash(t0, gain=0.34):
        add(noise(0.7, gain, sweep=(30, 6), decay=0.4), t0)
        add(tone(300, 90, 0.5, gain * 0.8, "sine", decay=0.25), t0)
        bubbles_sfx(t0 + 0.15, 1.6, 0.17, count=12)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30), t0 + i * 0.36)

    def cross_sfx(t0):
        add(noise(0.28, 0.18, lp=3, decay=0.16), t0)
        add(tone(300, 180, 0.3, 0.13, "square", decay=0.18), t0 + 0.05)

    # ---------- nhac nen ke thua NHAC-003 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-003*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.9), (23, 0.85), (42, 0.8), (60, 0.95), (78, 1.0),
                     (96, 0.92), (114, 1.05), (132, 0.9), (150, 1.0), (159, 0.9)]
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

    # ---------- SFX ke thua xe03
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-009*.wav", 0.3, 0.9)           # mo man vong ti hon
    asset_at("assets/sfx/SFX-010*.wav", 23.4, 0.85)         # luat diem nghi
    asset_at("assets/sfx/SFX-011*.wav", 60.4, 0.85)         # rac roi tu dat phong
    asset_at("assets/sfx/SFX-012*.wav", 150.4, 0.9)         # chot hai phong ba suat

    # ---------- SFX synth theo canh
    snore(0.4, 2.4, 0.13)                                  # 1 xe ngu vong
    putt(0.5, 2.2, 0.11)
    pop(2.2, 0.22, pan=0.4)
    yawn(4.2, 0.15, pan=0.4)                               # 2 ngap + bien nghi phep
    rustle(6.0, 1.4, 0.12)
    snore(8.6, 2.6, 0.10)
    arp(11.2, [523, 659, 784], 0.14, 0.09)
    putt(13.6, 3.0, 0.13)                                  # 3 may no lup bup
    honk(17.4, 0.12, count=2, base=760)
    sad(19.4)
    for i in range(10):                                    # 4 dem 10 dau tich
        ting(24.2 + i * 0.42, 0.10, 1200 + i * 90, pan=-0.4 + i * 0.08)
    arp(29.4, [659, 784, 988], 0.13, 0.10)
    pop(34.2, 0.24, pan=0.2)                               # 5 dat mu len ghe
    for i in range(3):                                     # xe lac guong tu choi
        honk(35.4 + i * 0.85, 0.10, count=1, base=1320, pan=0.2)
    add(tone(300, 170, 0.8, 0.15, "sine", decay=0.5), 39.2)
    for i, f in enumerate([784, 988, 1175]):               # 6 mo bien/nui/ho
        ting(43.2 + i * 0.9, 0.12, f + 500, pan=-0.3 + i * 0.3)
        bubbles_sfx(43.4 + i * 0.9, 0.8, 0.10, count=4)
    arp(47.6, [523, 659, 784, 1046], 0.16, 0.10)
    for i in range(3):                                     # 7 gach ba tranh
        cross_sfx(51.9 + i * 1.3)
    honk(56.8, 0.18, count=3, base=880)                    # xe tinh day bip bip
    engine(57.6, 2.0, 70, 130, 0.20)
    printer_sfx(60.9, 3.6)                                 # 8 may in phieu
    honk(65.2, 0.16, count=2, base=1175, pan=0.4)
    rustle(66.4, 1.6, 0.13)
    rustle(69.6, 1.8, 0.14)                                # 9 doc phieu phong doi
    for i in range(3):
        pop(72.2 + i * 1.1, 0.18, pan=-0.3 + i * 0.3)
    honk(75.8, 0.13, count=2, base=1175)
    engine(78.4, 1.6, 80, 140, 0.16, pan=0.5)               # 10 Bap chay toi
    for i in range(5):
        pop(78.6 + i * 0.34, 0.13, pan=0.5)
    arp(82.4, [659, 784, 988], 0.13, 0.11)
    honk(85.4, 0.11, count=1, base=1320, pan=-0.4)
    rustle(87.6, 2.0, 0.13)                                # 11 soi dia chi
    ting(90.4, 0.16, 2093)
    arp(91.0, [784, 988, 1175], 0.13, 0.11)
    putt(96.6, 2.6, 0.13)                                  # 12 xe chi duong
    honk(99.6, 0.15, count=2, base=880)
    engine(101.2, 3.4, 72, 150, 0.22, pan=0.2)
    engine(105.6, 6.4, 76, 150, 0.20, pan=0.1)             # 13 di qua pho
    for i in range(4):                                     # hat bip bip
        honk(107.2 + i * 1.5, 0.10, count=2, base=1175 + (i % 2) * 220, pan=0.2)
    bubbles_sfx(111.6, 2.2, 0.12, count=9)
    pop(114.5, 0.26, pan=-0.4)                             # 14 chu tiem mo cua
    arp(115.2, [659, 784, 988, 1175], 0.13, 0.12)
    spray_sfx(116.6, 5.2, 0.19)                            # hai voi bot
    splash(123.6, 0.32)                                    # 15 xe lao vao chau bot
    bubbles_sfx(124.4, 6.4, 0.17, count=30)
    for i in range(4):
        honk(126.2 + i * 1.4, 0.09, count=1, base=1320, pan=0.3)
    arp(130.2, [784, 988, 1175, 1568], 0.13, 0.12)
    spray_sfx(133.4, 5.6, 0.22, pan=0.2)                   # 16 voi bot quay sang Tu
    splash(138.6, 0.26)
    bubbles_sfx(139.2, 1.6, 0.15, count=10)
    bubbles_sfx(141.6, 5.4, 0.15, count=24)                # 17 cuoi trong bot
    honk(144.2, 0.14, count=2, base=1175, pan=0.4)
    rustle(145.8, 1.2, 0.12)                               # bien roi
    pop(147.0, 0.20)
    arp(147.6, [659, 784, 988, 1175], 0.14, 0.12)
    splash(151.9, 0.38)                                    # 18 Bap nhay vao chau
    bubbles_sfx(152.6, 4.6, 0.17, count=26)
    honk(154.6, 0.15, count=2, base=880)
    arp(155.6, [659, 784, 988, 1175], 0.15, 0.13)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.2, 0.11, "pluck", decay=1.0), 156.8)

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
    st = Stage(_bg("shop"))
    st.tu_sleep(252, 1066, 500, 1.6, expr="ngac", pose="point_up", blink=0,
                look=0.8)
    st.person("bap", 612, 1066, 400, expr="tit", pose="hug", blink=0, look=-0.8)
    st.tub(500, 1078, 310, 1.6, foam_h=92)
    st.scooter(500, 1078 - 172, length=205, wheel=0.6, tilt=12, shadow=False)
    st.bubbles(500, 980, 1.6, n=12, spread=170, rise=240, seed=2)
    st.badge(238, 452, "XIN NGHỈ PHÉP 1 NGÀY!", 29, (232, 64, 64, 255))
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("CÁI MŨ", (255, 214, 64)),
                                    ("ĐÒI NGHỈ PHÉP", (255, 255, 255)),
                                    ("XE NGỦ VÕNG?!", (255, 120, 150)))):
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
        f1 = ImageFont.truetype(FONT_B, 118)
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE03", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "PHÒNG ĐÔI = 2 SUẤT TẮM BỌT?!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 118, 168, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE03.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE03"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE03.mp4", "srt": "XE03.srt",
                    "thumbnail": "XE03.jpg", "seo_json": "XE03-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE03.json",
                    "engine": "engine/render_xe03.py"}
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
            [1.6, 8, 18, 28, 38, 47, 56, 65, 74, 83, 92, 101, 110, 119,
             128, 137, 146, 155]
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
