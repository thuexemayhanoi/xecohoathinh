"""Render tron tap XE08 "Coc mot tieng ngay" (158s, 18 canh, kich-ban/XE08.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE05).
Gag cot loi: nha nghi kiem tiem thue xe dem bat gui tieng ngay lam coc vao lo
thuy tinh rung rung tren ke; tra xe nhan nham lo cua khach phong cuoi, phai
phat thu tung lo (tho moc ngay keo cua, Bap ngay mui banh nuong); lo cuoi cua
chu tiem hoa ra tieng po xe cat nham, Bap muon lam dong ho bao thuc.
Am thanh: NHAC-008 + NHAC-058 (assets/nhac xe08, loop crossfade) +
SFX-029..032 + NCH-002 ke thua xe08 + SFX synth ngay kho kho theo tung lo/
nap lo tach/po xe no/kinh rung/keo cua/chia khoa/bip xe tren mu.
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
from tu import draw_tu, draw_scooter, OUTLINE
import chars
from chars import draw_person
from render_xe01 import clamp, lerp, ease, seg

# Chu tiem: ao xanh ngoc, toc bac, ria (kind "tho" co ria + tap de san)
chars.DESIGNS["tho"] = dict(top=(20, 150, 140, 255), top_sh=(14, 118, 110, 255),
                            pants=(74, 66, 84, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.12, skin=(248, 190, 150, 255))
# Khach / anh tho moc
chars.DESIGNS["khach"] = dict(top=(232, 130, 30, 255), top_sh=(196, 104, 20, 255),
                              pants=(70, 84, 110, 255), shoe=(80, 56, 40, 255),
                              hair="tuft_big", chubby=1.05, skin=(255, 201, 163, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE08.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ tiệm": (110, 230, 210)}


def D(v):
    return v * S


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
    "hug":     ((-0.34, 0.62), (0.34, 0.62)),
    "cheer":   ((-0.48, 0.92), (0.48, 0.92)),
    "eat":     ((-0.30, 0.42), (0.20, 0.72)),
    "plead":   ((-0.14, 0.66), (0.14, 0.66)),
    "cover_mouth": ((-0.30, 0.40), (0.10, 0.78)),
    "cover_ears": ((-0.25, 0.84), (0.25, 0.84)),
    "stop":    ((-0.30, 0.40), (0.46, 0.86)),
    "funnel":  ((-0.30, 0.42), (0.46, 0.78)),
    "give":    ((-0.30, 0.40), (0.52, 0.56)),
    "push":    ((0.34, 0.54), (0.50, 0.60)),
    "run":     ((-0.44, 0.58), (0.44, 0.50)),
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0, wheel=0.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    wk = round((wheel % 6.283) / 0.9) * 0.9
    key = ("tu08", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02), wk)
    return cached(key, lambda: draw_tu(int(hb * S), expr=expr, cap="on",
                                       hand_l=hl, hand_r=hr,
                                       blink=float(blink), look_dx=look,
                                       leg_swing=leg, squash=squash,
                                       wheel_angle=wk, tuft_peek=True))


def person_sprite(kind, h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = (kind, hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02))
    return cached(key, lambda: draw_person(kind, int(hb * S), expr=expr,
                                           hand_l=hl, hand_r=hr,
                                           blink=float(blink), look_dx=look,
                                           leg_swing=leg, squash=squash))


def scooter_sprite(length_design, wheel=0.0):
    lp = max(8, int(round(length_design * S / 4.0) * 4))
    wk = round((wheel % 6.283) / 0.8) * 0.8
    return cached(("scoot", lp, wk), lambda: draw_scooter(lp, wheel_angle=wk))


def blink_at(t, phase=0.0):
    return 1 if ((t * 0.45 + phase) % 1.0) < 0.055 else 0


# ---------------------------------------------------------------- boi canh
def _bg(kind="dem"):
    """dem/sang: trong nha nghi (ke lo + quay); quay: can quay gui ngay;
    san: san nha nghi buoi sang."""
    def make():
        img = Image.new("RGB", (W, H), (30, 38, 78))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
            rad = max(0.0, min(X(r), (x1 - x0) * S / 2 - 1, (y1 - y0) * S / 2 - 1))
            d.rounded_rectangle([int(X(x0)), int(X(y0)), int(X(x1)), int(X(y1))],
                                radius=rad, fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def txt(cx, cy, s, size, fill):
            f = ImageFont.truetype(FONT_B, int(size * S))
            d.text((X(cx), X(cy)), s, font=f, fill=fill, anchor="mm")

        if kind in ("dem", "sang", "quay"):
            night = kind == "dem"
            wall_top = (38, 48, 96) if night else (255, 226, 178)
            wall_bot = (58, 66, 122) if night else (255, 240, 205)
            for i in range(18):
                c = tuple(int(lerp(wall_top[j], wall_bot[j], i / 17))
                          for j in range(3))
                d.rectangle([0, int(H * 0.80 * i / 18), W,
                             int(H * 0.80 * (i + 1) / 18) + 1], fill=c)
            # san go
            d.rectangle([0, X(1024), W, H], fill=(150, 102, 64, 255))
            for yy in range(1052, 1280, 46):
                d.line([(0, X(yy)), (W, X(yy))], fill=(124, 82, 50, 255), width=3)
            for xx in range(30, 720, 120):
                d.line([(X(xx), X(1024)), (X(xx - 26), H)],
                       fill=(134, 90, 56, 255), width=3)
            # cua so: trang + sao (dem) / mat troi (sang)
            rr(36, 150, 236, 420, 18, (24, 34, 84, 255) if night
               else (170, 225, 250, 255), OUTLINE, 5)
            if night:
                d.ellipse([X(150), X(186), X(214), X(250)],
                          fill=(255, 240, 180, 255), outline=OUTLINE, width=3)
                d.ellipse([X(132), X(178), X(196), X(242)],
                          fill=(24, 34, 84, 255))
                for (sx, sy) in ((70, 200), (104, 262), (66, 330), (196, 330),
                                 (150, 376), (92, 388)):
                    d.ellipse([X(sx - 5), X(sy - 5), X(sx + 5), X(sy + 5)],
                              fill=(255, 246, 190, 255))
            else:
                d.ellipse([X(140), X(182), X(218), X(260)],
                          fill=(255, 224, 92, 255), outline=(255, 176, 0, 255),
                          width=4)
                for (cx, cy) in ((92, 330), (178, 366)):
                    d.ellipse([X(cx - 44), X(cy - 20), X(cx + 44), X(cy + 20)],
                              fill=(255, 255, 255, 235))
            d.line([(X(136), X(150)), (X(136), X(420))], fill=OUTLINE, width=4)
            d.line([(X(36), X(285)), (X(236), X(285))], fill=OUTLINE, width=4)
            rr(24, 420, 248, 448, 8, (13, 148, 138, 255), OUTLINE, 3)
            # bien hieu
            rr(268, 118, 700, 196, 20, (16, 20, 34, 255),
               (255, 214, 64, 255), 5)
            txt(484, 146, "NHÀ NGHỈ • THUÊ XE ĐÊM", 31, (255, 224, 92, 255))
            txt(484, 178, "QUẦY GỬI TIẾNG NGÁY" if kind == "quay"
                else "CỌC = 1 TIẾNG NGÁY", 25, (160, 240, 220, 255))
            # ke lo tren tuong phai
            for sy in (470, 612):
                rr(392, sy, 706, sy + 22, 8, (150, 102, 64, 255), OUTLINE, 3)
                rr(404, sy + 22, 424, sy + 52, 6, (120, 78, 52, 255), OUTLINE, 2)
                rr(672, sy + 22, 692, sy + 52, 6, (120, 78, 52, 255), OUTLINE, 2)
            # den treo am
            d.line([(X(360), 0), (X(360), X(64))], fill=OUTLINE, width=4)
            d.polygon([(X(306), X(112)), (X(414), X(112)), (X(386), X(60)),
                       (X(334), X(60))], fill=(232, 130, 30, 255),
                      outline=OUTLINE)
            d.ellipse([X(338), X(100), X(382), X(140)],
                      fill=(255, 236, 150, 255), outline=OUTLINE, width=3)
            if night:
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                od = ImageDraw.Draw(ov)
                od.ellipse([X(120), X(40), X(600), X(520)],
                           fill=(255, 214, 110, 46))
                img.paste(Image.alpha_composite(img.convert("RGBA"), ov)
                          .convert("RGB"), (0, 0))
                d = ImageDraw.Draw(img, "RGBA")
            # quay le tan
            rr(-16, 880, 736, 1064, 16, (13, 148, 138, 255), OUTLINE, 4)
            rr(-16, 856, 736, 902, 14, (255, 240, 205, 255), OUTLINE, 4)
            for px in (90, 250, 470, 630):
                rr(px - 58, 928, px + 58, 1028, 12, (10, 122, 114, 255),
                   OUTLINE, 3)
            txt(360, 978, "GỬI NGÁY — NHẬN CHÌA", 30, (255, 240, 205, 255))
            # so gui do + den pin tren quay
            rr(560, 806, 668, 858, 8, (255, 252, 240, 255), OUTLINE, 3)
            d.line([(X(614), X(806)), (X(614), X(858))], fill=OUTLINE, width=3)
            for i in range(3):
                d.line([(X(574), X(822 + i * 12)), (X(602), X(822 + i * 12))],
                       fill=(150, 160, 180, 255), width=3)
                d.line([(X(626), X(822 + i * 12)), (X(654), X(822 + i * 12))],
                       fill=(150, 160, 180, 255), width=3)
        else:  # san nha nghi sang
            for i in range(16):
                c = (int(lerp(120, 196, i / 15)), int(lerp(200, 236, i / 15)),
                     252)
                d.rectangle([0, int(H * 0.62 * i / 16), W,
                             int(H * 0.62 * (i + 1) / 16) + 1], fill=c)
            d.ellipse([X(596), X(56), X(692), X(152)], fill=(255, 224, 92, 255),
                      outline=(255, 176, 0, 255), width=4)
            # toa nha nghi sau
            rr(56, 300, 664, 880, 14, (255, 240, 205, 255), OUTLINE, 4)
            d.polygon([(X(30), X(322)), (X(360), X(196)), (X(690), X(322))],
                      fill=(214, 92, 72, 255), outline=OUTLINE)
            for i in range(4):
                d.line([(X(70 + i * 30), X(308 - i * 26)),
                        (X(650 - i * 30), X(308 - i * 26))],
                       fill=(184, 70, 54, 255), width=3)
            rr(150, 330, 570, 404, 18, (16, 20, 34, 255),
               (255, 214, 64, 255), 5)
            txt(360, 367, "NHÀ NGHỈ • THUÊ XE", 38, (255, 224, 92, 255))
            for wx in (110, 300, 490):
                rr(wx, 440, wx + 120, 580, 12, (170, 225, 245, 255), OUTLINE, 4)
                d.line([(X(wx + 60), X(440)), (X(wx + 60), X(580))],
                       fill=OUTLINE, width=3)
                d.line([(X(wx), X(510)), (X(wx + 120), X(510))],
                       fill=OUTLINE, width=3)
                rr(wx - 8, 580, wx + 128, 608, 8, (13, 148, 138, 255),
                       OUTLINE, 3)
                for fx in (wx + 24, wx + 60, wx + 96):
                    d.ellipse([X(fx - 12), X(556), X(fx + 12), X(580)],
                              fill=(255, 110, 160, 255), outline=OUTLINE, width=2)
            rr(296, 640, 424, 880, 12, (150, 102, 64, 255), OUTLINE, 4)
            d.ellipse([X(392), X(752), X(408), X(768)],
                      fill=(255, 214, 64, 255), outline=OUTLINE, width=2)
            # san + duong
            d.rectangle([0, X(880), W, H], fill=(196, 206, 214, 255))
            for yy in range(928, 1280, 58):
                d.line([(0, X(yy)), (W, X(yy))], fill=(168, 180, 190, 255),
                       width=3)
            d.rectangle([0, X(880), W, X(906)], fill=(120, 204, 110, 255))
            for px in (66, 640):
                d.polygon([(X(px - 40), X(980)), (X(px + 40), X(980)),
                           (X(px + 30), X(1064)), (X(px - 30), X(1064))],
                          fill=(214, 110, 72, 255), outline=OUTLINE)
                for (fx, fy, col) in ((-22, 948, (255, 110, 160, 255)),
                                      (0, 928, (255, 198, 26, 255)),
                                      (22, 948, (186, 150, 255, 255))):
                    d.ellipse([X(px + fx - 16), X(fy - 16), X(px + fx + 16),
                               X(fy + 16)], fill=col, outline=OUTLINE, width=2)
        return img.convert("RGBA")
    return cached(("bg08", kind), make)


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

    def text_w(self, txt, size):
        f = ImageFont.truetype(FONT_B, int(size * S))
        return self.d.textlength(txt, font=f) / S

    def shadow(self, gx, gy, wdt, alpha=52):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(30, 34, 48, alpha))

    def paste(self, sprite, anchor, gx, gy):
        if isinstance(anchor, dict):
            anchor = anchor["ground"]
        self.img.alpha_composite(sprite, (int(D(gx) - anchor[0]),
                                          int(D(gy) - anchor[1])))

    def tu(self, gx, gy, h=430, expr="cuoi", pose="grip", blink=0, look=0.0,
           leg=0.0, squash=1.0, t=0.0):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, pose, blink, look, leg, squash, wheel=t * 2.2)
        self.paste(img, a, gx, gy)
        return a

    def person(self, kind, gx, gy, h=400, expr="cuoi", pose="grip", blink=0,
               look=0.0, leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.60)
        img, a = person_sprite(kind, h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)
        return a

    def scooter(self, cx, base_y, length, t=0.0, tilt=0.0):
        img, anchor = scooter_sprite(length, wheel=t * 3.0)
        if tilt:
            img = img.rotate(tilt, resample=Image.BICUBIC, expand=True)
            anchor = (img.width // 2, int(img.height * 0.97))
        self.shadow(cx, base_y, length * 0.9, 44)
        self.img.alpha_composite(img, (int(D(cx) - anchor[0]),
                                       int(D(base_y) - anchor[1])))

    def badge(self, cx, cy, txt, size=40, fill=(232, 64, 64, 255),
              tcol=(255, 255, 255, 255), pop=0.0):
        sc = 1.0 + 0.22 * pop
        while size > 22 and self.text_w(txt, size * sc) > 600:
            size -= 2
        tw = self.text_w(txt, size * sc)
        cx = clamp(cx, tw / 2 + 46, 720 - tw / 2 - 46)
        hh = size * sc * 0.78
        self.rr(cx - tw / 2 - 30, cy - hh, cx + tw / 2 + 30, cy + hh, hh,
                fill, (255, 255, 255, 255), 4)
        self.text(cx, cy + 2, txt, size * sc, tcol)

    def bubble(self, cx, cy, txt, size=30, tail=None, fill=(255, 255, 255, 255),
               tcol=(24, 28, 40, 255)):
        while size > 20 and self.text_w(txt, size) > 430:
            size -= 2
        tw = self.text_w(txt, size)
        cx = clamp(cx, tw / 2 + 44, 720 - tw / 2 - 44)
        hh = size * 0.82
        if tail:
            self.poly([(cx - 16, cy + hh - 6), (cx + 22, cy + hh - 6), tail],
                      fill)
        self.rr(cx - tw / 2 - 26, cy - hh, cx + tw / 2 + 26, cy + hh, hh,
                fill, OUTLINE, 3)
        self.text(cx, cy + 2, txt, size, tcol)

    def clouds(self, t):
        for i, (cy, sp, sc) in enumerate(((120, 14, 1.0), (210, 9, 0.75),
                                          (86, 18, 0.6))):
            cx = ((i * 300 + t * sp) % 900) - 90
            for (dx, dy, r) in ((-52, 8, 34), (0, -12, 46), (54, 8, 36)):
                self.el(cx + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
                        cx + (dx + r) * sc, cy + (dy + r * 0.62) * sc,
                        (255, 255, 255, 235))

    def sparkles(self, cx, cy, t, n=7, rad=90, col=(255, 214, 64, 255)):
        for i in range(n):
            a = i * 2.399 + t * 1.7
            rr_ = rad * (0.45 + 0.55 * ((i * 37 % 10) / 10))
            x, y = cx + math.cos(a) * rr_, cy + math.sin(a) * rr_ * 0.72
            s = 7 + 6 * abs(math.sin(t * 4 + i * 1.3))
            self.poly([(x, y - s), (x + s * 0.32, y - s * 0.32), (x + s, y),
                       (x + s * 0.32, y + s * 0.32), (x, y + s),
                       (x - s * 0.32, y + s * 0.32), (x - s, y),
                       (x - s * 0.32, y - s * 0.32)], col, outline=None)

    def rings(self, cx, cy, t, col=(255, 198, 26), n=3, r0=40, speed=1.4):
        for i in range(n):
            k = (t * speed + i / n) % 1.0
            r = r0 + k * 95
            self.arc(cx - r, cy - r * 0.78, cx + r, cy + r * 0.78, 0, 360,
                     col + (int(215 * (1 - k)),), 6)

    def sweat(self, cx, cy, t, n=4):
        for i in range(n):
            k = (t * 1.6 + i / n) % 1.0
            x = cx + (i - (n - 1) / 2) * 52 + math.sin(i * 7) * 12
            y = cy - k * 54
            s = 10 * (1 - k * 0.4)
            self.poly([(x, y - s * 1.5), (x + s * 0.8, y + s * 0.6),
                       (x - s * 0.8, y + s * 0.6)], (110, 200, 245, 230),
                      outline=None)

    def sound_waves(self, cx, cy, t, col=(13, 178, 160), n=3, big=1.0):
        for i in range(n):
            k = (t * 1.8 + i / n) % 1.0
            r = (26 + k * 80) * big
            self.arc(cx - r, cy - r, cx + r, cy + r, -52, 52,
                     col + (int(235 * (1 - k)),), 7)
            self.arc(cx - r, cy - r, cx + r, cy + r, 128, 232,
                     col + (int(235 * (1 - k)),), 7)

    def zzz(self, cx, cy, t, n=3, col=(150, 200, 255), big=1.0, drift=26):
        for i in range(n):
            k = (t * 0.55 + i / n) % 1.0
            x = cx + math.sin(k * 5 + i * 2) * drift * 0.4 + k * drift
            y = cy - k * 120 * big
            size = (26 + 30 * k) * big
            self.text(x, y, "Z", size, col + (int(255 * (1 - k * 0.75)),),
                      stroke=2)

    # ---- dao cu cot loi: lo tieng ngay ----
    def jar(self, cx, base_y, w=110, t=0.0, shake=3.0, label=None,
            content="zzz", lid=0.0, glow=0.0):
        """Lo thuy tinh dung tren base_y. content: zzz|po|saw|bread|empty.
        lid 0 dong kin, 1 mo bat nap. Tra (cx, top_y)."""
        h = w * 1.32
        dx = math.sin(t * 26) * shake + math.sin(t * 41) * shake * 0.4
        cx = cx + dx
        top = base_y - h
        if glow > 0:
            r = w * 0.95 + 8 * math.sin(t * 6)
            ov = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.ellipse([D(cx - r), D(base_y - h / 2 - r * 0.8),
                        D(cx + r), D(base_y - h / 2 + r * 0.8)],
                       fill=(140, 210, 255, int(52 * glow)),
                       outline=(140, 210, 255, int(180 * glow)),
                       width=max(2, int(4 * S)))
            self.img.alpha_composite(ov)
            self.d = ImageDraw.Draw(self.img, "RGBA")
        # than lo
        self.rr(cx - w / 2, top + h * 0.16, cx + w / 2, base_y, w * 0.22,
                (196, 236, 250, 215), OUTLINE, 4)
        # song am trong lo
        pulse = 0.5 + 0.5 * math.sin(t * 7)
        if content == "zzz":
            for i in range(3):
                yy = top + h * (0.38 + i * 0.20)
                amp = w * (0.16 + 0.10 * pulse) * (1 - i * 0.18)
                pts = [(cx - w * 0.34 + j * w * 0.68 / 8,
                        yy + math.sin(j * 1.7 + t * 9 + i) * amp * 0.4)
                       for j in range(9)]
                self.line(pts, (70, 140, 230, 235), 5)
            self.text(cx, top + h * 0.30, "Z z", w * 0.30,
                      (40, 90, 200, 255), stroke=1)
        elif content == "po":
            for i in range(4):
                k = (t * 1.4 + i / 4) % 1.0
                px = cx + math.sin(i * 4.7 + k * 3) * w * 0.24
                py = base_y - h * 0.18 - k * h * 0.55
                pr = w * (0.13 + 0.16 * k)
                self.el(px - pr, py - pr * 0.8, px + pr, py + pr * 0.8,
                        (150, 158, 172, int(215 * (1 - k * 0.5))), OUTLINE, 2)
            self.text(cx, top + h * 0.34, "PÔ!", w * 0.30,
                      (232, 64, 64, 255), stroke=1)
        elif content == "saw":
            for i in range(3):
                yy = top + h * (0.40 + i * 0.18)
                pts = [(cx - w * 0.34 + j * w * 0.085,
                        yy + (w * 0.07 if j % 2 else -w * 0.07))
                       for j in range(9)]
                self.line(pts, (232, 130, 30, 240), 5)
        elif content == "bread":
            self.bread(cx, base_y - h * 0.42, w / 130)
            for i in range(3):
                k = (t * 0.9 + i / 3) % 1.0
                x = cx + (i - 1) * w * 0.22 + math.sin(k * 6 + i) * 8
                y = top + h * 0.42 - k * h * 0.22
                self.arc(x - 12, y - 16, x + 12, y + 16, 200, 340,
                         (232, 150, 60, int(230 * (1 - k))), 5)
        # anh sang thuy tinh
        self.line([(cx - w * 0.32, top + h * 0.30),
                   (cx - w * 0.32, base_y - h * 0.18)],
                  (255, 255, 255, 200), 7)
        # co lo + nap
        self.rr(cx - w * 0.36, top + h * 0.08, cx + w * 0.36, top + h * 0.20,
                8, (170, 224, 244, 230), OUTLINE, 3)
        if lid < 0.5:
            ly = top + lid * -26
            self.rr(cx - w * 0.42, ly, cx + w * 0.42, ly + h * 0.11, 10,
                    (232, 64, 64, 255), OUTLINE, 3)
            self.el(cx - w * 0.10, ly - h * 0.055, cx + w * 0.10,
                    ly + h * 0.03, (255, 198, 26, 255), OUTLINE, 2)
        else:
            # nap bat sang ben, xoay theo lid
            nx = cx + w * 0.62 + lid * 26
            ny = top - 30 - math.sin(min(lid, 1) * math.pi) * 44
            self.rr(nx - w * 0.40, ny, nx + w * 0.40, ny + h * 0.10, 10,
                    (232, 64, 64, 255), OUTLINE, 3)
            self.el(nx - w * 0.09, ny - h * 0.05, nx + w * 0.09,
                    ny + h * 0.03, (255, 198, 26, 255), OUTLINE, 2)
        if label:
            self.rr(cx - w * 0.40, base_y - h * 0.34, cx + w * 0.40,
                    base_y - h * 0.13, 8, (255, 252, 240, 255), OUTLINE, 2)
            size = w * 0.20
            while size > 12 and self.text_w(label, size) > w * 0.74:
                size -= 2
            self.text(cx, base_y - h * 0.235, label, size, (36, 44, 66, 255))
        return (cx, top)

    def shelf_jars(self, t, labels=None, shake=2.5, highlight=-1):
        """8 lo tren 2 ke tuong phai (toa do khop _bg)."""
        pos = [(446, 470), (532, 470), (618, 470), (446, 612), (532, 612),
               (618, 612)]
        for i, (x, sy) in enumerate(pos):
            lab = labels[i] if labels and i < len(labels) else None
            self.jar(x, sy, 72, t + i * 0.7, shake=shake, label=lab,
                     glow=1.0 if i == highlight else 0.0)

    def funnel(self, cx, cy, w=150, tilt=0.0, t=0.0):
        """Pheu hung tieng ngay: mieng rong huong trai, ong vao lo ben phai."""
        wob = math.sin(t * 9) * 4
        self.poly([(cx - w / 2, cy - w * 0.42 + wob), (cx - w / 2, cy + w * 0.42 + wob),
                   (cx + w * 0.18, cy + w * 0.10), (cx + w * 0.52, cy + w * 0.10),
                   (cx + w * 0.52, cy - w * 0.10), (cx + w * 0.18, cy - w * 0.10)],
                  (255, 198, 26, 255), OUTLINE)
        self.el(cx - w / 2 - 12, cy - w * 0.42 + wob, cx - w / 2 + 12,
                cy + w * 0.42 + wob, (232, 150, 20, 255), OUTLINE, 3)
        self.line([(cx - w * 0.30, cy - w * 0.26 + wob),
                   (cx + w * 0.10, cy - w * 0.05)], (255, 240, 180, 255), 6)

    def key_prop(self, x, y, ang=0.6, s=70, t=0.0):
        bob = math.sin(t * 5) * 5
        y = y + bob
        self.el(x - s * 0.30, y - s * 0.30, x + s * 0.30, y + s * 0.30,
                (255, 214, 64, 255), OUTLINE, 4)
        self.el(x - s * 0.14, y - s * 0.14, x + s * 0.14, y + s * 0.14,
                (255, 252, 240, 255), OUTLINE, 3)
        ex = x + math.cos(ang) * s * 0.95
        ey = y + math.sin(ang) * s * 0.95
        self.line([(x + math.cos(ang) * s * 0.24, y + math.sin(ang) * s * 0.24),
                   (ex, ey)], (255, 214, 64, 255), 11)
        for k in (0.72, 0.95):
            px = x + math.cos(ang) * s * k
            py = y + math.sin(ang) * s * k
            self.line([(px, py), (px - math.sin(ang) * s * 0.26,
                                  py + math.cos(ang) * s * 0.26)],
                      (255, 214, 64, 255), 9)
        self.sparkles(x, y - 30, t, n=4, rad=52)

    def rule_board(self, cx, cy, t):
        self.line([(cx - 140, cy + 92), (cx - 176, cy + 206)],
                  (120, 78, 52, 255), 10)
        self.line([(cx + 140, cy + 92), (cx + 176, cy + 206)],
                  (120, 78, 52, 255), 10)
        self.rr(cx - 246, cy - 106, cx + 246, cy + 106, 20, (36, 84, 78, 255),
                (150, 102, 64, 255), 10)
        self.text(cx, cy - 66, "NỘI QUY THUÊ XE ĐÊM", 36, (255, 224, 92, 255))
        self.text(cx, cy - 10, "CỌC: 1 TIẾNG NGÁY", 42, (255, 255, 255, 255))
        self.text(cx, cy + 48, "KHÔNG CHẠY XUYÊN ĐÊM!", 34,
                  (160, 240, 220, 255))
        if int(t * 2) % 2 == 0:
            self.sparkles(cx + 212, cy - 86, t, n=4, rad=36)

    def bread(self, cx, cy, s=1.0):
        self.rr(cx - 52 * s, cy - 26 * s, cx + 52 * s, cy + 34 * s, 26 * s,
                (240, 176, 92, 255), OUTLINE, 3)
        self.rr(cx - 52 * s, cy - 40 * s, cx + 52 * s, cy - 8 * s, 24 * s,
                (248, 196, 112, 255), OUTLINE, 3)
        for dx in (-28, 0, 28):
            self.line([(cx + dx * s - 10 * s, cy - 30 * s),
                       (cx + dx * s + 10 * s, cy - 16 * s)],
                      (196, 128, 60, 255), 5 * s)

    def saw(self, cx, cy, t, s=1.0):
        slide = math.sin(t * 7) * 26 * s
        cx = cx + slide
        pts = [(cx - 110 * s, cy - 34 * s), (cx + 90 * s, cy - 20 * s),
               (cx + 90 * s, cy + 16 * s)]
        for i in range(10, -1, -1):
            x = cx - 110 * s + i * 20 * s
            pts.append((x, cy + (26 if i % 2 else 14) * s))
        self.poly(pts, (205, 216, 228, 255), OUTLINE)
        self.rr(cx + 88 * s, cy - 40 * s, cx + 148 * s, cy + 34 * s, 14 * s,
                (150, 102, 64, 255), OUTLINE, 3)
        self.el(cx + 104 * s, cy - 22 * s, cx + 132 * s, cy + 16 * s,
                (255, 240, 205, 255), OUTLINE, 2)

    def exhaust(self, cx, cy, t, n=6, big=1.0, drift=90):
        for i in range(n):
            k = (t * 1.5 + i / n) % 1.0
            px = cx + k * drift
            py = cy - k * 70 * big + math.sin(k * 7 + i) * 14
            pr = (18 + 44 * k) * big
            self.el(px - pr, py - pr * 0.78, px + pr, py + pr * 0.78,
                    (158, 166, 180, int(225 * (1 - k * 0.55))), OUTLINE, 2)

    def alarm_clock(self, cx, cy, t, s=1.0, crossed=False):
        shake = math.sin(t * 30) * 3 if not crossed else 0
        cx = cx + shake
        for sgn in (-1, 1):
            self.el(cx + sgn * 44 * s - 22 * s, cy - 78 * s,
                    cx + sgn * 44 * s + 22 * s, cy - 38 * s,
                    (255, 214, 64, 255), OUTLINE, 3)
            self.line([(cx + sgn * 34 * s, cy + 52 * s),
                       (cx + sgn * 50 * s, cy + 82 * s)], OUTLINE, 7)
        self.el(cx - 62 * s, cy - 62 * s, cx + 62 * s, cy + 62 * s,
                (232, 64, 64, 255), OUTLINE, 4)
        self.el(cx - 48 * s, cy - 48 * s, cx + 48 * s, cy + 48 * s,
                (255, 252, 240, 255), OUTLINE, 3)
        ang = -1.2 + (math.sin(t * 2) * 0.2)
        self.line([(cx, cy), (cx + math.cos(ang) * 34 * s,
                               cy + math.sin(ang) * 34 * s)], OUTLINE, 7)
        self.line([(cx, cy), (cx + 8 * s, cy - 40 * s)], OUTLINE, 5)
        if crossed:
            self.line([(cx - 72 * s, cy - 72 * s), (cx + 72 * s, cy + 72 * s)],
                      (232, 64, 64, 255), 12)
            self.line([(cx - 72 * s, cy + 72 * s), (cx + 72 * s, cy - 72 * s)],
                      (232, 64, 64, 255), 12)

    def check_mark(self, cx, cy, ok=True, s=1.0):
        if ok:
            self.line([(cx - 26 * s, cy), (cx - 6 * s, cy + 22 * s),
                       (cx + 30 * s, cy - 26 * s)], (60, 190, 90, 255), 13)
        else:
            self.line([(cx - 22 * s, cy - 22 * s), (cx + 22 * s, cy + 22 * s)],
                      (232, 64, 64, 255), 12)
            self.line([(cx - 22 * s, cy + 22 * s), (cx + 22 * s, cy - 22 * s)],
                      (232, 64, 64, 255), 12)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 660, 1.16), (356, 652, 1.24))
CAM[4] = ((360, 690, 1.02), (360, 682, 1.10))
CAM[7] = ((360, 680, 1.08), (360, 672, 1.16))
CAM[9] = ((360, 700, 1.00), (360, 694, 1.08))
CAM[13] = ((360, 700, 1.06), (360, 692, 1.14))
CAM[18] = ((360, 700, 1.08), (360, 694, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    if sn <= 5:
        kind = "dem"
    elif sn == 6:
        kind = "sang"
    elif sn <= 12:
        kind = "quay"
    else:
        kind = "san"
    st = Stage(_bg(kind))
    if kind == "san":
        st.clouds(t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))

    if sn == 1:
        # khach ngu gat gu ben trai, chu tiem hung ngay vao lo, Tu ngac
        st.person("khach", 102, gy, 356, expr="tit", pose="hold",
                  blink=0, look=0.0, squash=1.0 - 0.02 * abs(math.sin(t * 2.2)))
        st.zzz(120, gy - 360, t, n=3, big=0.85)
        st.tu(282, gy + bob, 442, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("tho", 548, gy, 434, expr="cuoi", pose="funnel",
                  blink=blink_at(t, 0.3), look=-1.0)
        st.funnel(462, gy - 352, 156, t=t)
        st.sound_waves(330, gy - 352, t, col=(140, 200, 255), n=3, big=0.9)
        st.jar(648, gy - 218, 112, t, shake=4.5, glow=0.8)
        st.badge(360, 300, "KÉO TIẾNG NGÁY VÀO LỌ?!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 2:
        st.shelf_jars(t, labels=["P.1", "P.2", "P.3", "P.4", "P.5", "P.6"])
        st.zzz(532, 330, t, n=3, big=0.85)
        st.person("tho", 300, gy, 452, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.3), look=0.8)
        st.jar(408, gy - 300, 104, t, shake=3.5, label="MỚI")
        st.tu(140, gy, 436, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.key_prop(596, gy - 240, ang=0.7, s=66, t=t)
        st.badge(300, 300, "THUÊ XE ĐÊM = CỌC NGÁY!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:
        st.rule_board(420, 430, t)
        st.person("na", 548, gy, 432, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.2), look=-1.0)
        yawn = 0.5 + 0.5 * math.sin(t * 2.6)
        st.tu(196, gy + bob * 0.5, 444, expr="tit" if yawn > 0.55 else "ngac",
              pose="cover_mouth", blink=0, look=1.0, t=t)
        st.zzz(250, gy - 430, t, n=3, big=0.9)
        if yawn > 0.55:
            st.bubble(150, 540, "ngáp… khò…", 32, tail=(220, gy - 330),
                      fill=(224, 240, 255, 255))
        st.badge(300, 252, "KHÔNG CHẠY XUYÊN ĐÊM!", 42, (150, 110, 230, 255))
    elif sn == 4:
        # Tu ngay that to vao pheu, lo rung manh nhat
        st.shelf_jars(t, shake=2.0)
        st.person("tho", 622, gy, 414, expr="ngac", pose="hold",
                  blink=blink_at(t, 0.3), look=-1.0)
        st.tu(216, gy, 452, expr="tit", pose="hug", blink=0, look=1.0,
              squash=1.0 - 0.03 * abs(math.sin(t * 5.0)), t=t)
        st.funnel(408, gy - 352, 172, t=t)
        st.sound_waves(300, gy - 348, t, col=(255, 198, 26), n=3, big=1.25)
        st.jar(540, gy - 258, 142, t, shake=8.0, label="TÚ", glow=1.0)
        st.zzz(540, gy - 492, t, n=3, big=1.1)
        st.bubble(160, 500, "KHÒ KHÒ KHÒ!", 38, tail=(262, gy - 350),
                  fill=(224, 240, 255, 255))
        st.badge(330, 292, "TÚ GỬI TIẾNG NGÁY!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:
        st.shelf_jars(t, labels=[None, None, None, None, "TÚ", None],
                      highlight=4)
        st.person("tho", 212, gy, 446, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.3), look=1.0)
        walk = seg(lt, 1.2, 7.6)
        tx = lerp(410, 478, walk)
        st.scooter(tx + 112, gy, 262, t + walk * 4)
        st.tu(tx, gy, 444, expr="tit", pose="push", blink=0, look=1.0,
              leg=math.sin(t * 8.6) * 0.8 if 1.2 < lt < 7.6 else 0.0, t=t)
        st.zzz(tx - 20, gy - 440, t, n=2, big=0.8)
        if lt < 3.4:
            st.key_prop(356, gy - 300, ang=0.5, s=72, t=t)
        st.badge(320, 300, "NHẬN XE ĐI, SÁNG MAI TRẢ!", 40, (13, 148, 138, 255))
    elif sn == 6:
        st.shelf_jars(t, shake=2.0)
        walk = seg(lt, 0.2, 3.6)
        tx = lerp(620, 492, walk)
        st.scooter(tx + 108, gy, 252, t)
        st.tu(tx, gy, 444, expr="cuoi", pose="push",
              blink=blink_at(t), look=-1.0,
              leg=math.sin(t * 8.6) * 0.8 if lt < 3.6 else 0.0, t=t)
        st.person("na", 122, gy, 422, expr="cuoi", pose=wave_pose,
                  blink=blink_at(t, 0.2), look=1.0)
        st.person("tho", 292, gy, 434, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.3), look=1.0)
        if lt > 3.4:
            st.jar(404, gy - 262, 112, t, shake=6.0, glow=0.9)
            st.zzz(404, gy - 452, t, n=2, big=0.9)
        st.badge(330, 292, "SÁNG RỒI, TRẢ XE THÔI!", 42, (232, 150, 30, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 7:
        # mo lo nham: ngay am am rung cua kinh, Na bit tai
        shake_glass = math.sin(t * 34) * 3
        st.rr(36 + shake_glass, 150, 236 + shake_glass, 420, 18,
              (170, 225, 250, 120), (232, 64, 64, 255), 4)
        for i in range(4):
            st.line([(56 + i * 48, 180), (76 + i * 48, 250), (52 + i * 48, 330)],
                    (255, 255, 255, 220), 4)
        st.tu(248, gy, 450, expr="ngac", pose="hold",
              blink=blink_at(t), look=0.6,
              squash=1.0 - 0.02 * abs(math.sin(t * 9)), t=t)
        lid = seg(lt, 0.8, 1.6)
        st.jar(436, gy - 268, 150, t, shake=9.0, lid=lid, glow=1.0)
        st.sound_waves(436, gy - 430, t, col=(232, 64, 64), n=3, big=1.9)
        st.zzz(436, gy - 500, t, n=3, big=1.25, col=(120, 180, 255))
        st.person("na", 612, gy, 422, expr="ngac", pose="cover_ears",
                  blink=0, look=-1.0, squash=laugh_sq(1))
        st.bubble(436, 430, "KHÒÒÒ — ẦM ẦM!", 38, tail=(436, gy - 470),
                  fill=(255, 226, 226, 255))
        st.badge(330, 300, "RUNG CẢ CỬA KÍNH!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 8:
        st.shelf_jars(t, shake=6.5)
        st.zzz(446, 330, t, n=2, big=0.8)
        st.zzz(618, 470, t + 0.4, n=2, big=0.8)
        st.person("tho", 330, gy, 458, expr="ngac", pose="scratch",
                  blink=blink_at(t, 0.3), look=0.8)
        st.sweat(330, gy - 452, t, n=5)
        st.tu(140, gy, 436, expr="lo", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.jar(540, gy - 250, 132, t, shake=7.0, glow=0.7)
        st.bubble(540, 500, "khò khò khò…", 32, tail=(540, gy - 430),
                  fill=(224, 240, 255, 255))
        st.badge(320, 292, "ĐƯA NHẦM LỌ RỒI!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 9:
        # xep hang khach nghe thu tung lo
        st.person("na", 142, gy, 426, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.jar(352, gy - 300, 118, t, shake=5.0, lid=seg(lt, 0.6, 1.4),
               glow=0.8)
        st.sound_waves(352, gy - 452, t, col=(150, 110, 230), n=3, big=1.1)
        guests = [(462, "khach", "lo"), (566, "bap", "ngac"), (660, "tho", "cuoi")]
        for i, (gx, kind, expr) in enumerate(guests):
            nod = math.sin(t * 5 + i * 2.1) * (6 if i == 2 and lt > 5 else 2)
            st.person(kind, gx, gy + nod, 372 - i * 16, expr=expr,
                      pose="hold" if i < 2 else "wave_a",
                      blink=blink_at(t, 0.1 * i), look=-1.0)
            if lt > 2.2 + i * 1.8:
                st.check_mark(gx, gy - 452 + i * 18, ok=(i == 2), s=1.1)
        st.tu(252, gy, 414, expr="ngac", pose="point_up",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(360, 292, "PHÁT THỬ TỪNG LỌ!", 44, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 10:
        st.tu(176, gy, 446, expr="cuoi", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.jar(386, gy - 270, 142, t, shake=5.0, content="saw",
               lid=seg(lt, 0.6, 1.4), glow=0.8)
        st.sound_waves(386, gy - 446, t, col=(232, 130, 30), n=3, big=1.3)
        st.person("khach", 584, gy, 446, expr="tit", pose="hug",
                  blink=0, look=-1.0, squash=laugh_sq())
        st.saw(584, gy - 252, t, s=0.92)
        if lt > 4.2:
            st.check_mark(584, gy - 540, ok=True, s=1.3)
            st.bubble(584, 420, "đúng tiếng của tôi!", 30, tail=(584, gy - 440))
        st.badge(330, 292, "NGÁY NHƯ KÉO CƯA!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 11:
        st.person("bap", 330, gy, 452, expr="tit", pose="hug", blink=0,
                  look=0.4, squash=1.0 - 0.04 * abs(math.sin(t * 3.4)))
        st.jar(330, gy - 186, 132, t, shake=4.0, content="bread", glow=0.9)
        st.bread(168, 566 + math.sin(t * 3) * 10, 1.1)
        st.bread(522, 548 + math.cos(t * 2.6) * 10, 0.95)
        st.tu(140, gy, 428, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("tho", 576, gy, 434, expr="cuoi", pose="wave_a",
                  blink=blink_at(t, 0.3), look=-1.0)
        if lt > 4.0:
            st.check_mark(330, gy - 560, ok=True, s=1.3)
        st.badge(360, 300, "NGÁY MÙI BÁNH NƯỚNG!", 42, (232, 150, 60, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 12:
        # hai lo cuoi rung giong het nhau
        for i, jx in enumerate((272, 452)):
            st.jar(jx, gy - 368, 148, t + i * 0.35, shake=6.0, glow=0.9)
            st.zzz(jx, gy - 600, t + i * 0.5, n=2, big=0.9)
            st.text(jx, gy - 612, "?", 58, (232, 64, 64, 255), stroke=3)
        st.tu(140, gy, 436, expr="lo", pose="scratch",
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 596, gy, 430, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.person("tho", 362, gy, 384, expr="lo", pose="plead",
                  blink=blink_at(t, 0.3), look=0.0)
        st.badge(360, 292, "CÒN HAI LỌ CUỐI!", 46, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 13:
        st.tu(330, gy + bob * 0.6, 462, expr="tit" if lt > 3 else "ngac",
              pose="hold", blink=0 if lt > 3 else blink_at(t), look=0.6, t=t)
        lid = seg(lt, 1.0, 1.8)
        st.jar(496, gy - 276, 150, t, shake=5.0, lid=lid, label="TÚ", glow=1.0)
        if lid > 0.4:
            st.zzz(496, gy - 500, t, n=3, big=1.15)
            st.sound_waves(496, gy - 450, t, col=(70, 160, 230), n=3, big=1.2)
            st.sparkles(330, gy - 520, t, n=8, rad=120)
            st.bubble(196, 500, "khò… đúng của mình!", 32, tail=(300, gy - 360),
                      fill=(224, 240, 255, 255))
        st.badge(360, 258, "NGHE QUEN QUEN… ĐÚNG RỒI!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 14:
        st.person("tho", 272, gy, 448, expr="ngac" if lt > 2.4 else "cuoi",
                  pose="hold", blink=blink_at(t, 0.3), look=0.6,
                  squash=1.0 - 0.02 * abs(math.sin(t * 9)) if lt > 2.4 else 1.0)
        lid = seg(lt, 1.6, 2.4)
        st.jar(500, gy - 272, 148, t, shake=7.0 if lt > 2.4 else 3.0,
               content="po" if lt > 2.4 else "zzz", lid=lid, glow=1.0)
        if lt > 2.4:
            st.exhaust(566, gy - 500, t, n=7, big=1.25, drift=150)
            st.sound_waves(500, gy - 460, t, col=(232, 64, 64), n=3, big=1.7)
            st.bubble(500, 420, "PÔ PÔ PÔ — ẦM ẦM!", 38, tail=(500, gy - 480),
                      fill=(255, 226, 226, 255))
        st.tu(136, gy, 434, expr="ngac", pose="cover_ears",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(330, 258, "LỌ CUỐI… TIẾNG GÌ THẾ?!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 15:
        st.person("na", 150, gy, 432, expr="tit", pose="point", blink=0,
                  look=1.0, squash=laugh_sq())
        st.tu(360, gy, 452, expr="tit", pose="cheer", blink=0, look=0.4,
              squash=laugh_sq(1), t=t)
        st.bubble(360, gy - 600, "bíp bíp! ♪", 34, tail=(360, gy - 530),
                  fill=(255, 240, 205, 255))
        st.person("tho", 580, gy, 440, expr="tit", pose="scratch", blink=0,
                  look=-1.0, squash=laugh_sq(2))
        st.jar(652, gy - 236, 106, t, shake=4.0, content="po", lid=1.0)
        st.exhaust(656, gy - 428, t, n=5, big=0.9, drift=90)
        st.badge(360, 258, "CẤT NHẦM TIẾNG PÔ VÀO LỌ NGÁY!", 38,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:
        # hoi tuong: xe dem keu kho kho suot duong
        bx, by = 428, 556
        for (dx, dy, r) in ((-150, 150, 22), (-104, 112, 34), (-40, 74, 48)):
            st.el(bx + dx - r, by + dy - r, bx + dx + r, by + dy + r,
                  (255, 255, 255, 240), OUTLINE, 3)
        st.el(bx - 238, by - 230, bx + 238, by + 168, (30, 40, 92, 255),
              OUTLINE, 5)
        st.el(bx + 150, by - 206, bx + 216, by - 140, (255, 240, 180, 255),
              OUTLINE, 3)
        st.el(bx + 132, by - 214, bx + 198, by - 148, (30, 40, 92, 255))
        for (sx, sy) in ((-190, -170), (-90, -200), (30, -160), (-150, -80)):
            st.el(bx + sx - 6, by + sy - 6, bx + sx + 6, by + sy + 6,
                  (255, 246, 190, 255))
        st.text(bx, by - 196, "ĐÊM QUA…", 36, (255, 224, 92, 255))
        road_y = by + 128
        st.line([(bx - 240, road_y), (bx + 240, road_y)], (255, 255, 255, 255), 6)
        for i in range(6):
            x = bx - 220 + ((i * 86 - t * 130) % 470)
            st.line([(x, road_y + 26), (x + 44, road_y + 26)],
                    (255, 224, 92, 255), 7)
        ride_x = bx - 30 + math.sin(t * 3.2) * 12
        st.scooter(ride_x + 36, road_y, 238, t * 2)
        st.tu(ride_x - 22, road_y - 104, 246, expr="tit", pose="push",
              blink=0, look=1.0, t=t)
        st.zzz(ride_x - 150, road_y - 60, t, n=3, big=1.0)
        st.bubble(bx - 150, by + 96, "khò khò…", 30, tail=(ride_x - 120, road_y - 40),
                  fill=(224, 240, 255, 255))
        st.tu(170, gy, 440, expr="cuoi", pose="point_up",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(360, 252, "XE KÊU KHÒ KHÒ SUỐT ĐƯỜNG!", 40, (70, 110, 220, 255))
    elif sn == 17:
        # chu tiem dan nhan tung lo, Tu ngap sang khoai
        labels = ["TÚ", "NA", "BẮP", "P.1", "P.2", "CHỦ"]
        shown = int(clamp(lt / 1.15, 0, 6))
        for i, (jx, jy) in enumerate(((150, 584), (262, 584), (374, 584),
                                      (486, 584), (206, 736), (318, 736))):
            st.jar(jx, jy, 100, t + i * 0.6, shake=2.6,
                   label=labels[i] if i < shown else None,
                   glow=0.8 if i == shown - 1 else 0.0)
            if i == shown - 1 and lt % 1.15 < 0.5:
                st.sparkles(jx, jy - 70, t, n=5, rad=70)
        st.person("tho", 566, gy, 442, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.3), look=-1.0)
        stretch = seg(lt, 5.2, 6.4)
        st.tu(150, gy - stretch * 16, 440, expr="tit", pose="cheer",
              blink=0, look=0.6, squash=1.0 + 0.03 * stretch, t=t)
        if lt > 5.4:
            st.bubble(220, 820, "ngáp… sảng khoái!", 32, tail=(190, gy - 360),
                      fill=(224, 246, 255, 255))
            st.zzz(250, gy - 470, t, n=2, big=0.9)
        st.badge(360, 258, "TỪ NAY DÁN NHÃN TỪNG LỌ!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    else:  # 18 Bap muon lo po lam bao thuc
        st.person("bap", 330, gy, 470, expr="tit", pose="hug", blink=0,
                  look=0.4, squash=laugh_sq())
        lid = seg(lt, 7.0, 7.8)
        st.jar(330, gy - 184, 136, t, shake=6.0, content="po", lid=lid,
               label="PÔ", glow=1.0)
        if lid > 0.3:
            st.exhaust(420, gy - 500, t, n=7, big=1.3, drift=170)
            st.sound_waves(330, gy - 470, t, col=(232, 64, 64), n=3, big=1.8)
            st.bubble(330, 410, "PÔ PÔ PÔ!", 42, tail=(330, gy - 490),
                      fill=(255, 226, 226, 255))
        st.alarm_clock(606, 478 + math.sin(t * 3) * 8, t, s=0.9, crossed=True)
        st.tu(140, gy, 432, expr="ngac", pose="cover_ears",
              blink=blink_at(t), look=1.0, t=t)
        st.person("tho", 580, gy, 438, expr="tit", pose="cover_ears", blink=0,
                  look=-1.0, squash=laugh_sq(2))
        st.badge(360, 258, "KHỎI CẦN ĐỒNG HỒ BÁO THỨC!", 40,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 4.0)) * 0.8)

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] == 7:  # may rung nhe theo tieng ngay am am
        cx += math.sin(t * 27) * 4
        cy += math.cos(t * 31) * 3
    return (cx, cy, 1 + (z - 1) * 0.34)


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
    txt = "XE08 • CỌC MỘT TIẾNG NGÁY"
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
    rng = np.random.default_rng(8)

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

    def snore(t0, dur=2.4, gain=0.30, base=95.0, pan=0.0):
        """Tieng ngay kho kho: xung tram + hoi, nhip ~0.85s/lan."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        cyc = (tt % 0.85) / 0.85
        amp = np.sin(np.pi * np.minimum(cyc * 1.6, 1.0)) ** 2
        f = base * (1.25 - 0.45 * cyc)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * amp
        breath = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                             mode="same") * 9.0 * amp
        add((sig * 0.8 + breath * 0.35) * env(length, 0.05) * gain, t0, pan=pan)

    def lid_pop(t0, gain=0.22):
        add(tone(620, 1500, 0.16, gain, "sine", decay=0.09), t0)
        add(noise(0.07, gain * 0.6, lp=6, decay=0.04), t0)

    def glass_rattle(t0, dur=1.6, gain=0.10):
        for i in range(14):
            add(tone(2400 + rng.random() * 1600, 2200, 0.12, gain,
                     "sine", decay=0.06), t0 + i * dur / 14,
                pan=-0.4 + 0.8 * rng.random())

    def engine(t0, dur=2.6, gain=0.26, rev=False):
        """Tieng po xe putt-putt."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        rate = np.linspace(16, 30, length) if rev else np.full(length, 19.0)
        pulse = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > 0.25).astype(float)
        f = np.linspace(62, 96, length) if rev else np.full(length, 66.0)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sign(np.sin(ph)) * 0.7 + 0.3 * np.sin(2 * ph)) * (0.35 + 0.65 * pulse)
        sig += np.convolve(rng.standard_normal(length), np.ones(24) / 24,
                           mode="same") * 4.5 * pulse
        add(sig * env(length, 0.04) * gain, t0)

    def saw_rasp(t0, dur=2.2, gain=0.16):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        amp = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 0.72 * tt))
        sig = rng.standard_normal(length)
        sig = np.convolve(sig, np.ones(5) / 5, mode="same") * 2.2
        add(sig * amp * env(length, 0.05) * gain, t0, pan=0.25)

    def bip(t0, gain=0.17, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def ting(t0, gain=0.15, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def steps(t0, dur, rate=4.2, gain=0.12):
        i = 0
        while i / rate < dur:
            add(noise(0.09, gain, sweep=(40, 90), decay=0.05),
                t0 + i / rate, pan=0.2 if i % 2 else -0.2)
            i += 1

    def birds(t0, dur=3.0):
        for i in range(7):
            f0 = 2600 + rng.random() * 900
            add(tone(f0, f0 * 1.3, 0.16, 0.055, "sine", decay=0.10),
                t0 + rng.random() * dur, pan=-0.5 + rng.random())

    def yawn(t0):
        add(tone(420, 190, 0.9, 0.10, "sine"), t0)
        add(noise(0.9, 0.06, sweep=(8, 30)), t0)

    # nhac nen ke thua xe08: NHAC-008 hanh trinh nha nghi + NHAC-058 cao trao
    music = []
    for pat in ("assets/nhac/NHAC-008*xe08.wav", "assets/nhac/NHAC-058*xe08.wav"):
        p = _asset(pat)
        if p:
            music.append(_read_wav(p))
    if music:
        tcur, idx = 0.0, 0
        while tcur < DUR:
            clip = music[idx % len(music)].copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.60)
            tcur += len(clip) / SR - 2.0
            idx += 1
    # SFX ke thua xe08 + nhac chuyen lo thuy tinh
    for pat, t0, g in (("assets/sfx/SFX-029*xe08.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-030*xe08.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-031*xe08.wav", 59.3, 0.9),
                       ("assets/sfx/SFX-032*xe08.wav", 149.3, 0.9),
                       ("assets/nhac-chuyen/NCH-002*.wav", 50.0, 0.42)):
        p = _asset(pat)
        if p:
            add(_read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    snore(0.5, 2.3, 0.34, base=82, pan=0.3)               # 1 hung ngay khach
    lid_pop(2.55)
    for i in range(4):                                    # 2 ke lo kho kho
        snore(4.2 + i * 2.1, 1.7, 0.16, base=78 + i * 9, pan=-0.4 + i * 0.25)
    ting(6.0, freq=1976)
    arp(13.6, [659, 784, 988])                            # 3 noi quy
    yawn(16.5); snore(18.5, 2.6, 0.20, base=105, pan=-0.3)
    snore(23.8, 5.2, 0.42, base=112)                      # 4 Tu ngay that to
    glass_rattle(25.0, 3.4, 0.07)
    lid_pop(30.6, 0.28); arp(30.9, [784, 988, 1319], gain=0.12)
    ting(33.0, freq=2093)                                 # 5 trao chia khoa
    ting(33.35, freq=2637, gain=0.10)
    steps(34.5, 4.6); engine(36.5, 3.6, 0.20)
    snore(38.5, 2.2, 0.15, base=108, pan=0.35)
    birds(41.4, 4.0)                                      # 6 sang, tra xe
    steps(41.6, 3.0); engine(42.0, 2.4, 0.16)
    lid_pop(45.2); snore(45.6, 3.2, 0.30, base=88, pan=0.2)
    lid_pop(50.9, 0.30)                                   # 7 mo lo nham
    snore(51.3, 6.4, 0.48, base=72)
    glass_rattle(51.5, 5.6, 0.13)
    add(tone(147, 98, 0.7, 0.24, "pluck", decay=0.45), 52.0)
    for i in range(5):                                    # 8 ca ke cung ngay
        snore(59.8 + i * 1.35, 2.6, 0.22, base=74 + i * 11,
              pan=-0.6 + i * 0.3)
    lid_pop(68.8)                                         # 9 phat thu tung lo
    for i, base in enumerate((96, 84, 118)):
        snore(69.6 + i * 2.4, 1.9, 0.24, base=base, pan=-0.3 + i * 0.3)
        lid_pop(71.6 + i * 2.4, 0.16)
    arp(76.2, [523, 659, 784], gain=0.11)
    lid_pop(77.8)                                         # 10 lo keo cua
    saw_rasp(78.4, 4.6, 0.17); snore(78.6, 4.2, 0.20, base=92, pan=0.3)
    lid_pop(84.6); ting(85.0, freq=1760)
    lid_pop(86.8)                                         # 11 lo banh nuong
    snore(87.4, 4.4, 0.26, base=124, pan=-0.1)
    arp(89.0, [1047, 1319, 1568], gain=0.10); ting(92.6, freq=2093)
    snore(95.6, 3.6, 0.24, base=104, pan=-0.35)           # 12 hai lo cuoi
    snore(95.9, 3.6, 0.24, base=106, pan=0.35)
    add(tone(330, 330, 0.4, 0.12, "pluck", decay=0.25), 100.5)
    lid_pop(105.2, 0.28)                                  # 13 dung lo cua Tu
    snore(105.7, 5.0, 0.36, base=112)
    arp(108.5, [784, 988, 1175, 1568], gain=0.13); bip(111.5, gain=0.15)
    lid_pop(114.8, 0.32)                                  # 14 lo po no am am
    engine(115.3, 5.4, 0.40, rev=True)
    glass_rattle(115.6, 3.6, 0.10)
    arp(122.6, [523, 659, 784, 1047], gain=0.13)          # 15 ca san cuoi
    bip(124.5, gain=0.18); engine(126.5, 2.6, 0.20)
    engine(131.6, 6.4, 0.24)                              # 16 hoi tuong xe dem
    snore(132.2, 6.0, 0.30, base=108, pan=-0.25)
    for i in range(6):                                    # 17 dan nhan tung lo
        add(noise(0.14, 0.10, sweep=(3, 10), decay=0.08), 140.6 + i * 1.15)
        lid_pop(140.85 + i * 1.15, 0.14)
    yawn(146.4); arp(147.4, [659, 784, 988], gain=0.11)
    snore(150.0, 3.4, 0.18, base=124, pan=-0.2)           # 18 Bap om lo po
    lid_pop(156.1, 0.34)
    engine(156.4, 1.5, 0.42, rev=True)                    # chot hai: po no
    arp(156.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)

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
    st = Stage(_bg("dem"))
    st.shelf_jars(1.6, labels=["P.1", "P.2", "P.3", "P.4", "TÚ", "P.6"],
                  highlight=4)
    st.person("tho", 596, 1064, 434, expr="cuoi", pose="wave_a",
              blink=0, look=-1.0)
    st.tu(238, 1064, 492, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.jar(438, 1064 - 210, 146, 1.6, shake=5.0, label="NGÁY", glow=1.0)
    st.zzz(386, 1064 - 440, 1.6, n=3, big=1.1)
    st.sound_waves(330, 1064 - 330, 1.6, col=(140, 200, 255), n=3, big=0.95)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("CỌC MỘT", (255, 214, 64)),
                                    ("TIẾNG NGÁY!", (255, 255, 255)),
                                    ("THUÊ XE ĐÊM PHẢI GỬI NGÁY?",
                                     (140, 220, 255)))):
        size = 118 if i < 2 else 62
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 56 + i * 132 if i < 2 else 356
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 130, 30, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE08", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "TRẢ XE… NHẬN NHẦM LỌ PÔ!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 120, 110, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE08.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE08"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE08.mp4", "srt": "XE08.srt",
                    "thumbnail": "XE08.jpg", "seo_json": "XE08-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE08.json",
                    "engine": "engine/render_xe08.py"}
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
            [1.6, 8, 18, 27, 36, 45, 54, 63, 72, 81, 90, 99, 108, 117,
             126, 135, 144, 155]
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
