"""Render tron tap XE09 "Thue xe theo met" (165s, 18 canh, kich-ban/XE09.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE08).
Gag cot loi: tiem thue xe theo met - mua bao nhieu met duong nhan bay nhieu
met yen; khach di xuyen tinh lam yen dai qua san ra duong chan ca pho, Na
cuon yen vao tang quay nha dan theo quang duong; khach ke tiep di nua met
sang quan banh thi ngoi ghe con truot nua met.
Am thanh: NHAC-009 + NHAC-059 (assets/nhac xe09, loop crossfade) +
SFX-033..036 ke thua xe09 + SFX synth thuoc day keo xoet/yen cot ket/coi xe/
tang quay ratchet/po xe/boing yen co gian/ghe truot.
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

# Chu tiem: ao xanh ngoc, toc bac, ria + tap de (kind "tho")
chars.DESIGNS["tho"] = dict(top=(20, 150, 140, 255), top_sh=(14, 118, 110, 255),
                            pants=(74, 66, 84, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.12, skin=(248, 190, 150, 255))
# Khach di xa: ao cam, chom toc to
chars.DESIGNS["khach"] = dict(top=(232, 130, 30, 255), top_sh=(196, 104, 20, 255),
                              pants=(70, 84, 110, 255), shoe=(80, 56, 40, 255),
                              hair="tuft_big", chubby=1.05, skin=(255, 201, 163, 255))
# Khach ke tiep: ao xanh duong, chom nho
chars.DESIGNS["khach2"] = dict(top=(64, 130, 220, 255), top_sh=(44, 102, 184, 255),
                               pants=(96, 72, 52, 255), shoe=(240, 240, 240, 255),
                               hair="tuft_small", chubby=0.98, skin=(255, 210, 175, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE09.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ tiệm": (110, 230, 210),
                 "Khách đi xa": (255, 170, 90), "Khách kế tiếp": (140, 200, 255)}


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
    "give":    ((-0.30, 0.40), (0.52, 0.56)),
    "push":    ((0.34, 0.54), (0.50, 0.60)),
    "run":     ((-0.44, 0.58), (0.44, 0.50)),
    "crank":   ((-0.30, 0.42), (0.48, 0.72)),
    "sit":     ((-0.34, 0.52), (0.40, 0.58)),
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0, wheel=0.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    wk = round((wheel % 6.283) / 0.9) * 0.9
    key = ("tu09", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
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
def _bg(kind="tiem"):
    """tiem: mat tien tiem xe + san co vach met; duong: pho truoc tiem;
    san: san tiem + quan banh ben phai."""
    def make():
        img = Image.new("RGB", (W, H), (140, 210, 250))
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

        # troi + mat troi
        for i in range(16):
            c = (int(lerp(110, 196, i / 15)), int(lerp(196, 238, i / 15)), 252)
            d.rectangle([0, int(H * 0.66 * i / 16), W,
                         int(H * 0.66 * (i + 1) / 16) + 1], fill=c)
        d.ellipse([X(596), X(52), X(692), X(148)], fill=(255, 224, 92, 255),
                  outline=(255, 176, 0, 255), width=4)

        if kind in ("tiem", "san"):
            bx1 = 664 if kind == "tiem" else 470
            # toa nha tiem
            rr(40, 286, bx1, 884, 14, (255, 240, 205, 255), OUTLINE, 4)
            d.polygon([(X(16), X(310)), (X((40 + bx1) / 2), X(178)),
                       (X(bx1 + 24), X(310))], fill=(13, 148, 138, 255),
                      outline=OUTLINE)
            for i in range(4):
                d.line([(X(60 + i * 34), X(296 - i * 24)),
                        (X(bx1 - 20 - i * 34), X(296 - i * 24))],
                       fill=(10, 118, 110, 255), width=3)
            # bien hieu
            rr(96, 330, bx1 - 56, 430, 18, (16, 20, 34, 255),
               (255, 214, 64, 255), 5)
            txt((40 + bx1) / 2, 362, "TIỆM THUÊ XE", 40, (255, 224, 92, 255))
            txt((40 + bx1) / 2, 402, "THUÊ THEO MÉT!", 34, (140, 240, 220, 255))
            # mai hien soc
            for i in range(9):
                x0 = 56 + i * (bx1 - 96) / 9
                d.polygon([(X(x0), X(448)), (X(x0 + (bx1 - 96) / 9), X(448)),
                           (X(x0 + (bx1 - 96) / 9 - 8), X(496)), (X(x0 + 8), X(496))],
                          fill=(232, 64, 64, 255) if i % 2 else (255, 252, 240, 255),
                          outline=OUTLINE)
            # cua kinh + xe mau trong tiem
            rr(72, 516, bx1 - 150, 800, 12, (170, 225, 245, 255), OUTLINE, 4)
            d.line([(X((72 + bx1 - 150) / 2), X(516)),
                    (X((72 + bx1 - 150) / 2), X(800))], fill=OUTLINE, width=4)
            for sx in (150, 300):
                if sx < bx1 - 190:
                    d.ellipse([X(sx - 42), X(724), X(sx + 6), X(772)],
                              fill=(40, 44, 58, 255), outline=OUTLINE, width=3)
                    d.ellipse([X(sx + 66), X(724), X(sx + 114), X(772)],
                              fill=(40, 44, 58, 255), outline=OUTLINE, width=3)
                    rr(sx - 30, 662, sx + 104, 714, 20, (255, 198, 26, 255),
                       OUTLINE, 3)
                    rr(sx + 6, 634, sx + 96, 668, 14, (40, 44, 58, 255),
                       OUTLINE, 3)
            # cua ra vao
            rr(bx1 - 128, 540, bx1 - 28, 884, 12, (150, 102, 64, 255), OUTLINE, 4)
            rr(bx1 - 112, 566, bx1 - 44, 700, 10, (170, 225, 245, 255), OUTLINE, 3)
            d.ellipse([X(bx1 - 58), X(722), X(bx1 - 42), X(738)],
                      fill=(255, 214, 64, 255), outline=OUTLINE, width=2)
            if kind == "san":
                # quan banh ben phai, sat tiem (nua met!)
                rr(500, 470, 712, 884, 12, (255, 226, 196, 255), OUTLINE, 4)
                d.polygon([(X(484), X(492)), (X(606), X(396)), (X(728), X(492))],
                          fill=(232, 130, 30, 255), outline=OUTLINE)
                rr(522, 512, 690, 576, 14, (16, 20, 34, 255),
                   (255, 176, 92, 255), 4)
                txt(606, 544, "QUÁN BÁNH", 34, (255, 214, 140, 255))
                rr(516, 640, 696, 800, 10, (170, 225, 245, 255), OUTLINE, 4)
                for (px, py) in ((556, 706), (606, 690), (656, 706), (581, 756),
                                 (631, 756)):
                    d.ellipse([X(px - 26), X(py - 18), X(px + 26), X(py + 18)],
                              fill=(240, 176, 92, 255), outline=OUTLINE, width=3)
                    d.line([(X(px - 12), X(py - 8)), (X(px + 12), X(py + 6))],
                           fill=(196, 128, 60, 255), width=3)
                rr(500, 800, 712, 884, 8, (196, 128, 60, 255), OUTLINE, 3)
            # san be tong + vach met tren san
            d.rectangle([0, X(884), W, H], fill=(206, 214, 220, 255))
            d.rectangle([0, X(884), W, X(908)], fill=(120, 204, 110, 255))
            for i in range(8):
                x = 30 + i * 92
                d.line([(X(x), X(1010)), (X(x), X(1086))],
                       fill=(232, 64, 64, 255), width=5)
                txt(x, 1114, f"{i}m", 26, (180, 60, 60, 255))
            d.line([(0, X(1048)), (W, X(1048))], fill=(255, 198, 26, 255), width=6)
            for yy in range(1170, 1280, 52):
                d.line([(0, X(yy)), (W, X(yy))], fill=(180, 190, 198, 255), width=3)
        else:  # duong truoc tiem
            # day nha hai ben
            for (x0, x1, col, roof) in ((0, 168, (255, 226, 196), (214, 92, 72)),
                                        (168, 360, (214, 236, 250), (13, 148, 138)),
                                        (360, 540, (255, 240, 205), (232, 130, 30)),
                                        (540, 720, (226, 250, 220), (150, 110, 230))):
                rr(x0 + 6, 330, x1 - 6, 820, 10, col + (255,), OUTLINE, 4)
                d.polygon([(X(x0), X(348)), (X((x0 + x1) / 2), X(250)),
                           (X(x1), X(348))], fill=roof + (255,), outline=OUTLINE)
                for wx in (x0 + 34, x0 + 104):
                    if wx + 52 < x1:
                        rr(wx, 420, wx + 52, 500, 8, (170, 225, 245, 255),
                           OUTLINE, 3)
                        rr(wx, 560, wx + 52, 640, 8, (170, 225, 245, 255),
                           OUTLINE, 3)
            rr(196, 664, 332, 734, 12, (16, 20, 34, 255), (255, 214, 64, 255), 4)
            txt(264, 699, "THUÊ THEO MÉT", 27, (255, 224, 92, 255))
            # cay xanh
            for px in (86, 636):
                d.rectangle([X(px - 10), X(700), X(px + 10), X(830)],
                            fill=(120, 78, 52, 255), outline=OUTLINE)
                for (dx, dy, r) in ((-38, -36, 46), (38, -36, 46), (0, -84, 56)):
                    d.ellipse([X(px + dx - r), X(700 + dy - r),
                               X(px + dx + r), X(700 + dy + r)],
                              fill=(74, 184, 110, 255), outline=OUTLINE, width=3)
            # via he + mat duong
            d.rectangle([0, X(820), W, X(896)], fill=(196, 206, 214, 255))
            d.rectangle([0, X(896), W, H], fill=(84, 92, 110, 255))
            d.rectangle([0, X(896), W, X(914)], fill=(255, 252, 240, 255))
            for i in range(6):
                x = 20 + i * 124
                rr(x, 1064, x + 70, 1084, 8, (255, 224, 92, 255))
            for i in range(8):
                x = 30 + i * 92
                d.line([(X(x), X(1160)), (X(x), X(1224))],
                       fill=(255, 150, 150, 255), width=4)
                txt(x, 1250, f"{i}m", 24, (255, 190, 190, 255))
        return img.convert("RGBA")
    return cached(("bg09", kind), make)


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

    def person_lying(self, kind, cx, cy, h=400, expr="tit", angle=82.0):
        """Nhan vat nam dai (Bap lan tren yen): xoay sprite quanh tam."""
        img, a = person_sprite(kind, h, expr, "hug", blink=0)
        rot = img.rotate(angle, resample=Image.BICUBIC, expand=True)
        self.img.alpha_composite(rot, (int(D(cx) - rot.width / 2),
                                       int(D(cy) - rot.height / 2)))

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
        for i, (cy, sp, sc) in enumerate(((110, 14, 1.0), (196, 9, 0.75),
                                          (76, 18, 0.6))):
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

    def check_mark(self, cx, cy, ok=True, s=1.0):
        if ok:
            self.line([(cx - 26 * s, cy), (cx - 6 * s, cy + 22 * s),
                       (cx + 30 * s, cy - 26 * s)], (60, 190, 90, 255), 13)
        else:
            self.line([(cx - 22 * s, cy - 22 * s), (cx + 22 * s, cy + 22 * s)],
                      (232, 64, 64, 255), 12)
            self.line([(cx - 22 * s, cy + 22 * s), (cx + 22 * s, cy - 22 * s)],
                      (232, 64, 64, 255), 12)

    # ---- dao cu cot loi XE09 ----
    def long_seat(self, x0, x1, y, t, thick=44, wave=10, ticks=True,
                  glow=False):
        """Yen xe dai co gian tu x0 den x1 o cao y, song nhap nho theo t."""
        if x1 < x0:
            x0, x1 = x1, x0
        n = max(8, int((x1 - x0) / 26))
        top, bot = [], []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            yy = y + math.sin(i * 0.9 - t * 6.0) * wave
            top.append((x, yy - thick / 2))
            bot.append((x, yy + thick / 2))
        if glow:  # vet sang met duong duoi yen
            for i in range(n):
                if i % 2 == 0:
                    self.line([bot[i], bot[i + 1]], (255, 214, 64, 190),
                              thick * 0.55)
        self.poly(top + bot[::-1], (40, 44, 58, 255), OUTLINE)
        self.line([(x, yy + 7) for x, yy in top], (96, 104, 124, 255), 5)
        # duong chi vang doc yen
        self.line([(x, yy + thick * 0.30) for x, yy in top],
                  (255, 198, 26, 255), 4)
        if ticks:  # vach met + so tren yen
            step = 92
            m = 1
            x = x0 + step
            while x < x1 - 18:
                yy = y + math.sin((x - x0) / 26 * 0.9 - t * 6.0) * wave
                self.line([(x, yy - thick / 2), (x, yy - thick / 2 + 16)],
                          (255, 252, 240, 255), 4)
                self.text(x, yy + 2, f"{m}m", 21, (255, 240, 205, 255))
                m += 1
                x += step
        # dau yen bo tron sang
        for ex in (x0, x1):
            yy = y + math.sin((ex - x0) / 26 * 0.9 - t * 6.0) * wave
            self.el(ex - thick * 0.32, yy - thick / 2, ex + thick * 0.32,
                    yy + thick / 2, (64, 72, 92, 255), OUTLINE, 3)

    def tape(self, cx, cy, x1, y1, t, label=None):
        """Cuon thuoc day vang o (cx,cy), day thuoc keo toi (x1,y1)."""
        # day thuoc
        self.line([(cx, cy), (x1, y1)], (255, 224, 92, 255), 15)
        self.line([(cx, cy), (x1, y1)], OUTLINE, 3)
        dist = math.hypot(x1 - cx, y1 - cy)
        steps = int(dist // 46)
        for i in range(1, steps + 1):
            k = i * 46 / max(dist, 1)
            px, py = lerp(cx, x1, k), lerp(cy, y1, k)
            self.line([(px, py - 9), (px, py + 9)], (180, 60, 60, 255), 4)
        # moc keo o dau
        self.rr(x1 - 8, y1 - 20, x1 + 14, y1 + 20, 6, (180, 190, 205, 255),
                OUTLINE, 3)
        # hop cuon
        wob = math.sin(t * 8) * 3
        self.rr(cx - 46, cy - 46 + wob, cx + 46, cy + 46 + wob, 20,
                (255, 198, 26, 255), OUTLINE, 4)
        self.el(cx - 26, cy - 26 + wob, cx + 26, cy + 26 + wob,
                (232, 64, 64, 255), OUTLINE, 3)
        self.el(cx - 10, cy - 10 + wob, cx + 10, cy + 10 + wob,
                (255, 252, 240, 255), OUTLINE, 2)
        if label:
            self.bubble((cx + x1) / 2, min(cy, y1) - 74, label, 32,
                        fill=(255, 240, 205, 255))

    def meter_fly(self, cx, cy, t, n=5, base=1):
        """So met bay len (fx)."""
        for i in range(n):
            k = (t * 0.5 + i / n) % 1.0
            x = cx + (i - (n - 1) / 2) * 86 + math.sin(k * 6 + i * 2) * 14
            y = cy - k * 150
            size = 30 + 16 * k
            self.text(x, y, f"{base + i}m", size,
                      (232, 64, 64, int(255 * (1 - k * 0.7))), stroke=2)

    def reel(self, cx, cy, r, t, rot=0.0, label="TANG QUAY", crank=True):
        """Tang quay lon cuon yen: dia hai ben + yen cuon giua + tay quay."""
        self.shadow(cx, cy + r + 8, r * 1.9)
        # yen cuon thanh vong tron den
        for k in (1.0, 0.80, 0.60):
            self.el(cx - r * k, cy - r * k, cx + r * k, cy + r * k,
                    (40, 44, 58, 255) if k > 0.7 else (64, 72, 92, 255),
                    OUTLINE, 4)
        self.arc(cx - r * 0.90, cy - r * 0.90, cx + r * 0.90, cy + r * 0.90,
                 rot * 57 % 360, rot * 57 % 360 + 130, (255, 198, 26, 255), 7)
        self.arc(cx - r * 0.70, cy - r * 0.70, cx + r * 0.70, cy + r * 0.70,
                 rot * 57 % 360 + 180, rot * 57 % 360 + 300,
                 (255, 240, 205, 255), 6)
        # dia ben + truc
        self.el(cx - r * 0.34, cy - r * 0.34, cx + r * 0.34, cy + r * 0.34,
                (13, 148, 138, 255), OUTLINE, 4)
        for i in range(6):
            a = rot + i * math.pi / 3
            self.line([(cx, cy), (cx + math.cos(a) * r * 0.32,
                                  cy + math.sin(a) * r * 0.32)],
                      (255, 252, 240, 255), 6)
        self.el(cx - 18, cy - 18, cx + 18, cy + 18, (255, 214, 64, 255),
                OUTLINE, 3)
        if crank:
            a = rot * 1.0 + 0.6
            hx, hy = cx + math.cos(a) * r * 1.08, cy + math.sin(a) * r * 1.08
            self.line([(cx + math.cos(a) * r * 0.3, cy + math.sin(a) * r * 0.3),
                       (hx, hy)], (150, 102, 64, 255), 12)
            self.el(hx - 20, hy - 20, hx + 20, hy + 20, (232, 64, 64, 255),
                    OUTLINE, 3)
        if label:
            self.rr(cx - 86, cy + r * 0.42, cx + 86, cy + r * 0.42 + 48, 14,
                    (255, 252, 240, 255), OUTLINE, 3)
            self.text(cx, cy + r * 0.42 + 25, label, 28, (36, 44, 66, 255))

    def stool(self, cx, base_y, s=1.0, tilt=0.0):
        """Ghe con nhua."""
        w, h = 118 * s, 96 * s
        bob = tilt
        self.shadow(cx, base_y, w * 1.05)
        for sgn in (-1, 1):
            self.line([(cx + sgn * w * 0.36, base_y - h + 16),
                       (cx + sgn * w * 0.46, base_y)], (44, 102, 184, 255), 13)
        self.rr(cx - w / 2, base_y - h, cx + w / 2, base_y - h + 30, 13,
                (64, 130, 220, 255), OUTLINE, 4)
        self.rr(cx - w / 2 + 12, base_y - h + 6, cx + w / 2 - 12,
                base_y - h + 20, 7, (140, 200, 255, 255), outline=None)

    def price_board(self, cx, cy, t, small=False):
        sc = 0.72 if small else 1.0
        self.line([(cx - 120 * sc, cy + 86 * sc), (cx - 152 * sc, cy + 196 * sc)],
                  (120, 78, 52, 255), 10)
        self.line([(cx + 120 * sc, cy + 86 * sc), (cx + 152 * sc, cy + 196 * sc)],
                  (120, 78, 52, 255), 10)
        self.rr(cx - 232 * sc, cy - 104 * sc, cx + 232 * sc, cy + 104 * sc, 20,
                (36, 84, 78, 255), (150, 102, 64, 255), 10)
        self.text(cx, cy - 64 * sc, "BẢNG GIÁ THEO MÉT", 32 * sc,
                  (255, 224, 92, 255))
        self.text(cx, cy - 8 * sc, "1 MÉT ĐƯỜNG = 1 MÉT YÊN", 28 * sc,
                  (255, 255, 255, 255))
        self.text(cx, cy + 48 * sc, "ĐI XA YÊN DÀI — ĐI GẦN YÊN NGẮN", 23 * sc,
                  (160, 240, 220, 255))
        if int(t * 2) % 2 == 0:
            self.sparkles(cx + 200 * sc, cy - 84 * sc, t, n=4, rad=36)

    def notebook(self, cx, cy, s=1.0):
        self.rr(cx - 52 * s, cy - 66 * s, cx + 52 * s, cy + 66 * s, 10,
                (255, 252, 240, 255), OUTLINE, 3)
        self.line([(cx, cy - 66 * s), (cx, cy + 66 * s)], OUTLINE, 3)
        for i in range(4):
            yy = cy - 40 * s + i * 26 * s
            self.line([(cx - 40 * s, yy), (cx - 12 * s, yy)],
                      (150, 160, 180, 255), 4)
            self.line([(cx + 12 * s, yy), (cx + 40 * s, yy)],
                      (232, 64, 64, 255) if i == 1 else (150, 160, 180, 255), 4)

    def money(self, cx, cy, t, n=3):
        for i in range(n):
            k = (t * 0.9 + i / n) % 1.0
            x = cx + (i - 1) * 44 + math.sin(k * 7 + i) * 10
            y = cy - k * 66
            self.rr(x - 34, y - 20, x + 34, y + 20, 7, (120, 220, 150, 255),
                    OUTLINE, 3)
            self.text(x, y + 1, "₫", 28, (20, 110, 60, 255))

    def bread(self, cx, cy, s=1.0):
        self.rr(cx - 52 * s, cy - 26 * s, cx + 52 * s, cy + 34 * s, 26 * s,
                (240, 176, 92, 255), OUTLINE, 3)
        self.rr(cx - 52 * s, cy - 40 * s, cx + 52 * s, cy - 8 * s, 24 * s,
                (248, 196, 112, 255), OUTLINE, 3)
        for dx in (-28, 0, 28):
            self.line([(cx + dx * s - 10 * s, cy - 30 * s),
                       (cx + dx * s + 10 * s, cy - 16 * s)],
                      (196, 128, 60, 255), 5 * s)

    def speed_lines(self, cx, cy, t, n=6, col=(255, 255, 255, 200)):
        for i in range(n):
            k = (t * 2.2 + i / n) % 1.0
            x = cx - k * 260
            y = cy + (i - (n - 1) / 2) * 44
            self.line([(x, y), (x + 74, y)], col, 7)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.14), (356, 672, 1.22))
CAM[5] = ((360, 700, 1.00), (370, 694, 1.06))
CAM[6] = ((360, 700, 1.00), (360, 694, 1.04))
CAM[9] = ((360, 700, 1.04), (360, 692, 1.12))
CAM[17] = ((380, 700, 1.04), (392, 694, 1.12))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    kind = "tiem" if sn <= 6 else ("duong" if sn <= 12 else "san")
    st = Stage(_bg(kind))
    st.clouds(t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))

    if sn == 1:
        # Chu tiem keo thuoc day do xe tu dau toi duoi, ghi so
        st.tu(104, gy + bob, 408, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("tho", 252, gy, 420, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.3), look=1.0)
        st.scooter(528, gy, 318, t)
        ext = seg(lt, 0.2, 2.2)
        x1 = lerp(430, 664, ext)
        st.tape(356, gy - 360, x1, gy - 268, t,
                label="1,8m!" if ext > 0.85 else None)
        st.notebook(226, gy - 188, 0.85)
        st.badge(360, 272, "ĐO XE BẰNG THƯỚC DÂY?!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 2:
        st.price_board(392, 512, t)
        st.person("tho", 158, gy, 424, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.3), look=0.8)
        st.tu(586, gy, 412, expr="ngac", pose="wide",
              blink=blink_at(t), look=-1.0, t=t)
        # yen mau dai thuot tren san, co gian nhe
        ln = 560 + math.sin(t * 2.6) * 36
        st.long_seat(360 - ln / 2, 360 + ln / 2, gy - 64, t, thick=46,
                     wave=7, glow=True)
        st.meter_fly(360, gy - 170, t, n=4, base=1)
        st.badge(330, 262, "MUA MÉT ĐƯỜNG = MÉT YÊN!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:
        # Na keo thu yen mau, yen co gian nhu day thun
        stretch = 0.5 + 0.5 * math.sin(t * 2.2)
        x1 = lerp(430, 676, stretch)
        st.scooter(330, gy, 240, t)
        st.person("na", 150, gy, 416, expr="ngac", pose="push",
                  blink=blink_at(t, 0.2), look=1.0,
                  squash=1.0 - 0.02 * abs(math.sin(t * 4.4)))
        st.tu(596, gy, 404, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-1.0, t=t)
        st.long_seat(196, x1, gy - 272, t, thick=52, wave=12, glow=True)
        st.meter_fly(400, gy - 470, t, n=4, base=2)
        if stretch > 0.82:
            st.bubble(x1 - 60, gy - 470, "dài nữa nè!", 32,
                      tail=(x1 - 20, gy - 340), fill=(240, 230, 255, 255))
        st.badge(340, 262, "YÊN CO GIÃN NHƯ DÂY THUN!", 40, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 4:
        # Khach di xa dat tien, chu bam may, yen bat dau dai ra khong ngung
        st.person("khach", 118, gy, 414, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.1), look=1.0)
        st.money(238, gy - 330, t, n=3)
        st.person("tho", 312, gy, 406, expr="ngac", pose="hold",
                  blink=blink_at(t, 0.3), look=-0.6)
        # may tinh tien
        st.rr(372, gy - 360, 470, gy - 268, 14, (64, 72, 92, 255), OUTLINE, 4)
        meters = int(lt * lt * 14)
        st.text(421, gy - 314, f"{meters}m", 36, (140, 255, 180, 255))
        st.scooter(548, gy, 256, t)
        st.tu(664, gy, 372, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=-1.0, t=t)
        grow = seg(lt, 2.0, 9.6)
        x1 = lerp(596, 748, grow)
        st.long_seat(440, x1, gy - 190, t, thick=46, wave=9, glow=True)
        st.meter_fly(460, gy - 560, t, n=4, base=10)
        st.badge(340, 262, "XUYÊN TỈNH — XA NHẤT CÓ THỂ!", 40,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:
        # Yen dai qua cong tiem, Tu chay theo dau yen khong kip
        run_k = (lt % 3.4) / 3.4
        tx = lerp(96, 500, run_k)
        st.person("tho", 640, gy, 392, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.3), look=-1.0)
        st.tu(tx, gy + abs(math.sin(t * 9)) * -10, 424, expr="ngac",
              pose="run", blink=blink_at(t), look=1.0,
              leg=math.sin(t * 11) * 0.95, t=t)
        st.long_seat(-30, 750, gy - 196, t, thick=54, wave=13, glow=True)
        st.speed_lines(tx - 30, gy - 340, t, n=5,
                       col=(120, 180, 230, 210))
        st.sweat(tx, gy - 470, t, n=4)
        st.meter_fly(330, gy - 520, t, n=5, base=50)
        st.badge(340, 262, "YÊN DÀI RA TẬN ĐƯỜNG RỒI!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 6:
        # Dau xe o pho nay, duoi yen o lang ben
        st.scooter(612, gy, 240, t)
        # lang ben thu nho ben trai
        for i, hx in enumerate((66, 150)):
            st.rr(hx - 38, gy - 470, hx + 38, gy - 392, 8,
                  (255, 226, 196, 255), OUTLINE, 3)
            st.poly([(hx - 46, gy - 462), (hx, gy - 516), (hx + 46, gy - 462)],
                    (214, 92, 72, 255))
        st.bubble(108, gy - 574, "LÀNG BÊN", 30, fill=(255, 240, 205, 255))
        st.bubble(612, gy - 430, "PHỐ NÀY", 30, fill=(220, 245, 255, 255))
        st.person("na", 196, gy, 412, expr="ngac", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(420, gy, 416, expr="lo", pose="scratch",
              blink=blink_at(t), look=-1.0, t=t)
        st.long_seat(-20, 640, gy - 252, t, thick=52, wave=11, glow=True)
        st.meter_fly(360, gy - 610, t, n=4, base=200)
        st.badge(360, 256, "ĐẦU XE PHỐ NÀY — ĐUÔI Ở LÀNG BÊN!", 36,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 7:
        # Khach dung giua yen dai nhu cay cau, ngac nhin hai dau
        for px in (110, 610):  # cot chong yen nhu cau
            st.line([(px, gy - 240), (px - 26, gy)], (120, 78, 52, 255), 12)
            st.line([(px, gy - 240), (px + 26, gy)], (120, 78, 52, 255), 12)
        st.tu(128, gy, 416, expr="ngac", pose="point_up",
              blink=blink_at(t), look=1.0, t=t)
        st.long_seat(-20, 740, gy - 268, t, thick=54, wave=8, glow=True)
        look = math.sin(t * 1.9)
        st.person("khach", 392, gy - 296 + math.sin(t * 6) * 4, 412,
                  expr="lo", pose="wide", blink=blink_at(t, 0.1), look=look)
        st.text(540, gy - 700, "?", 64, (232, 64, 64, 255), stroke=3)
        st.bubble(560, gy - 580, "đầu yên ← → cuối yên", 30,
                  tail=(450, gy - 660), fill=(255, 240, 205, 255))
        st.badge(340, 252, "NGỒI ĐẦU YÊN HAY CUỐI YÊN?", 40,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 8:
        # Tu bam dau yen, xe chay, yen le the phia sau nhu doan tau
        # vach duong chay nguoc
        for i in range(7):
            x = (i * 128 - t * 320) % 840 - 60
            st.rr(x, 1168, x + 72, 1188, 8, (255, 252, 240, 255))
        st.scooter(552, gy, 292, t * 2.2)
        st.long_seat(-40, 470, gy - 224, t, thick=54, wave=14, glow=True)
        st.person("khach", 438, gy - 128, 384, expr="ngac", pose="sit",
                  blink=blink_at(t, 0.1), look=1.0,
                  squash=1.0 - 0.02 * abs(math.sin(t * 7)))
        st.tu(650, gy - 84, 404, expr="cuoi", pose="push",
              blink=blink_at(t), look=0.6, leg=math.sin(t * 8) * 0.4, t=t)
        st.speed_lines(280, gy - 460, t, n=6, col=(120, 180, 230, 200))
        st.meter_fly(220, gy - 540, t, n=4, base=300)
        st.badge(340, 252, "XE KÉO CHÚ ĐI — YÊN NHƯ ĐOÀN TÀU!", 38,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 9:
        # Bap nam dai tren yen, lan mot vong van chua het yen
        roll_k = (lt % 4.6) / 4.6
        bx = lerp(268, 486, roll_k)
        st.tu(646, gy, 412, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-1.0, t=t)
        st.long_seat(-20, 740, gy - 252, t, thick=58, wave=9, glow=True)
        st.person_lying("bap", bx, gy - 336, 416, expr="tit",
                        angle=82 + math.sin(t * 3.2) * 7)
        st.bubble(bx, gy - 570, "nằm ngủ luôn…", 32,
                  tail=(bx, gy - 440), fill=(255, 240, 205, 255))
        st.meter_fly(240, gy - 540, t, n=3, base=400)
        st.badge(340, 252, "LĂN MỘT VÒNG CHƯA HẾT YÊN!", 42,
                 (232, 150, 60, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 10:
        # Yen chan ngang pho, hang xe phia sau bam coi
        for i, (sx, kind) in enumerate(((96, "khach2"), (272, "na"),
                                        (448, "khach"))):
            st.scooter(sx + 44, gy, 210, t + i)
            st.person(kind, sx, gy - 84, 322, expr="lo", pose="push",
                      blink=blink_at(t, 0.1 * i), look=1.0,
                      squash=1.0 - 0.02 * abs(math.sin(t * 8 + i * 2)))
            if int(t * 1.6 + i) % 2 == 0:
                st.sound_waves(sx + 118, gy - 300, t + i * 0.3,
                               col=(232, 64, 64), n=2, big=0.8)
                st.text(sx + 118, gy - 500, "BÍP!", 34,
                        (232, 64, 64, 255), stroke=2)
        st.long_seat(-20, 740, gy - 292, t, thick=54, wave=7, glow=True)
        st.tu(650, gy, 412, expr="lo", pose="stop",
              blink=blink_at(t), look=-1.0, t=t)
        st.sweat(650, gy - 440, t, n=5)
        st.badge(340, 252, "YÊN CHẮN HẾT ĐƯỜNG RỒI!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 11:
        # Chu tiem mang tang quay lon ra san, Na gat dau
        push = seg(lt, 0.4, 4.4)
        rx = lerp(660, 500, push)
        st.reel(rx, gy - 216, 118, t, rot=-push * 5.0)
        st.long_seat(-20, rx - 90, gy - 262, t, thick=48, wave=9, glow=True)
        st.person("tho", rx + 156, gy, 412, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.3), look=-1.0,
                  leg=math.sin(t * 7) * 0.6 if lt < 4.4 else 0.0)
        nod = abs(math.sin(t * 4.6)) * 10 if lt > 4.6 else 0
        st.person("na", 168, gy + nod, 412, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        if lt > 4.6:
            st.check_mark(196, gy - 540, ok=True, s=1.3)
            st.bubble(196, gy - 640, "cuộn như thước dây!", 32,
                      tail=(220, gy - 470), fill=(240, 230, 255, 255))
        st.tu(336, gy, 396, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        st.badge(340, 252, "CUỘN YÊN NHƯ CUỘN THƯỚC DÂY!", 40,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 12:
        # Na quay tang, yen cuon gon thanh vong tron sau xe
        wind = seg(lt, 0.6, 8.2)
        x0 = lerp(-20, 300, wind)
        st.scooter(612, gy, 240, t)
        st.reel(478, gy - 206, 116, t, rot=t * 4.6)
        st.long_seat(x0, 412, gy - 252, t, thick=52, wave=10, glow=True)
        st.person("na", 322, gy, 412, expr="cuoi", pose="crank",
                  blink=blink_at(t, 0.2), look=0.8,
                  squash=1.0 - 0.02 * abs(math.sin(t * 9.2)))
        st.tu(128, gy, 414, expr="cuoi" if wind > 0.6 else "ngac",
              pose="cheer" if wind > 0.6 else "point",
              blink=blink_at(t), look=1.0, t=t)
        remain = int(lerp(500, 12, wind))
        st.bubble(250, gy - 540, f"còn {remain}m…", 34,
                  tail=(330, gy - 330), fill=(240, 230, 255, 255))
        st.sparkles(478, gy - 390, t, n=6, rad=110)
        st.badge(340, 252, "QUAY TANG — CUỘN YÊN LẠI!", 44, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:
        # Khach ngoi xe, yen nha vua du, xe chay em qua pho
        for i in range(7):
            x = (i * 128 - t * 240) % 840 - 60
            st.rr(x, 1150, x + 72, 1168, 8, (255, 214, 64, 200))
        st.reel(238, gy - 186, 94, t, rot=t * 2.4, label=None)
        st.scooter(556, gy, 286, t * 2)
        st.long_seat(300, 486, gy - 226, t, thick=48, wave=8, glow=True)
        st.person("khach", 478, gy - 122, 388, expr="tit", pose="sit",
                  blink=0, look=0.8)
        st.tu(104, gy, 416, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.check_mark(548, gy - 500, ok=True, s=1.4)
        st.badge(350, 252, "XE GỌN NHƯ THƯỜNG RỒI!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 14:
        # Khach vay tay, tang quay nha yen deu deu
        for i in range(7):
            x = (i * 128 - t * 200) % 840 - 60
            st.rr(x, 1150, x + 72, 1168, 8, (255, 214, 64, 200))
        st.reel(150, gy - 186, 94, t, rot=-t * 2.0, label="NHẢ YÊN")
        st.scooter(556, gy, 286, t * 2)
        st.long_seat(216, 486, gy - 226, t, thick=48, wave=8, glow=True)
        st.person("khach", 478, gy - 122, 392, expr="tit", pose=wave_pose,
                  blink=0, look=-0.6)
        st.tu(316, gy, 392, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.meter_fly(250, gy - 520, t, n=4, base=20)
        st.badge(350, 252, "ĐI XA MÀ KHÔNG CHIẾM ĐƯỜNG!", 42,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 15:
        # Chu ghi so, Tu dan nhan tang quay len tung xe
        st.person("tho", 118, gy, 420, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.3), look=0.8)
        st.notebook(162, gy - 200, 0.95)
        st.tu(282, gy, 412, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        for i, sx in enumerate((472, 648)):
            st.scooter(sx, gy, 208, t + i)
            st.reel(sx - 92, gy - 142, 70, t, rot=t * 0.8 + i * 2,
                    label=None, crank=False)
            if lt > 1.6 + i * 2.4:
                st.rr(sx - 164, gy - 92, sx - 20, gy - 50, 12,
                      (255, 252, 240, 255), OUTLINE, 3)
                st.text(sx - 92, gy - 70, "KÈM TANG QUAY", 23, (36, 44, 66, 255))
                if lt < 2.6 + i * 2.4:
                    st.sparkles(sx - 92, gy - 110, t, n=5, rad=70)
        st.badge(350, 252, "THUÊ THEO MÉT KÈM TANG QUAY!", 40,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 16:
        # Khach ke tiep buoc vao, nhin bang gia, suy nghi
        st.price_board(238, 520, t, small=True)
        walk = seg(lt, 0.3, 4.2)
        kx = lerp(706, 584, walk)
        st.person("khach2", kx, gy, 416, expr="lo", pose="grip",
                  blink=blink_at(t, 0.15), look=-1.0,
                  leg=math.sin(t * 8.4) * 0.8 if lt < 4.2 else 0.0)
        if lt > 4.4:
            st.bubble(kx - 30, gy - 590, "đi bao nhiêu mét ta…?", 32,
                      tail=(kx - 20, gy - 470), fill=(220, 245, 255, 255))
        st.person("na", 128, gy, 410, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(360, gy, 406, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.badge(350, 252, "KHÁCH KẾ TIẾP TỚI RỒI!", 44, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 17:
        # Khach ke tiep chi quan banh cach tiem nua met
        st.tu(108, gy, 414, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.person("khach2", 292, gy, 422, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.15), look=1.0)
        st.person("na", 478, gy, 384, expr="ngac", pose="cover_mouth",
                  blink=blink_at(t, 0.2), look=0.8)
        st.tape(392, gy - 446, 548, gy - 446, t, label="0,5m!")
        st.bread(632, gy - 436 + math.sin(t * 3) * 8, 1.15)
        st.badge(350, 252, "NỬA MÉT THÔI — SANG QUÁN BÁNH!", 40,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    else:  # 18 ghe con truot nua met toi quan banh, ca nhom cuoi
        slide = seg(lt, 2.2, 5.6)
        kx = lerp(424, 536, slide)
        st.person("khach2", kx, gy - 96, 388, expr="tit", pose="sit",
                  blink=0, look=1.0, squash=laugh_sq(1))
        st.stool(kx, gy, 1.15)
        if 2.2 < lt < 5.6:
            st.speed_lines(kx - 60, gy - 60, t, n=3,
                           col=(140, 200, 255, 220))
            st.text(kx, gy - 620, "0,5m…", 38, (232, 64, 64, 255), stroke=2)
        if lt > 5.6:
            st.bread(618, gy - 300 + math.sin(t * 3) * 8, 1.2)
            st.check_mark(618, gy - 470, ok=True, s=1.3)
        st.person("tho", 112, gy, 418, expr="tit", pose="give",
                  blink=0, look=1.0, squash=laugh_sq())
        st.tu(246, gy, 408, expr="tit", pose="cheer",
              blink=0, look=1.0, squash=laugh_sq(2), t=t)
        st.person("na", 664, gy, 392, expr="tit", pose="cover_mouth",
                  blink=0, look=-1.0, squash=laugh_sq(3))
        st.badge(350, 252, "NỬA MÉT THÌ NGỒI GHẾ CON!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] == 10:  # may rung nhe theo tieng coi xe
        cx += math.sin(t * 27) * 3
        cy += math.cos(t * 31) * 2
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
    txt = "XE09 • THUÊ XE THEO MÉT"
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
    rng = np.random.default_rng(9)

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

    def tape_zip(t0, dur=1.4, gain=0.20, pan=0.0):
        """Thuoc day keo xoet: on cao quet len + click vach met."""
        add(noise(dur, gain, sweep=(2, 14)), t0, pan=pan)
        for i in range(int(dur * 7)):
            add(tone(2600, 2400, 0.05, gain * 0.5, "sine", decay=0.03),
                t0 + i / 7, pan=pan)

    def creak(t0, dur=2.2, gain=0.16, base=140.0, pan=0.0):
        """Yen xe keu cot ket: song rang cua tram rung."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = base * (1 + 0.35 * np.sin(2 * np.pi * 1.7 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(3 * ph)) * \
            (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 0.85 * tt)))
        add(sig * env(length, 0.05) * gain, t0, pan=pan)

    def boing(t0, gain=0.22):
        length = int(0.7 * SR)
        tt = np.arange(length) / SR
        f = 320 * np.exp(-3.2 * tt) * (1 + 0.5 * np.sin(2 * np.pi * 9 * tt)
                                       * np.exp(-4 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(np.sin(ph) * env(length, 0.005, decay=0.30) * gain, t0)

    def horn(t0, gain=0.16, pan=0.0, dur=0.34):
        add(tone(392, 392, dur, gain, "square"), t0, pan=pan)
        add(tone(494, 494, dur, gain * 0.7, "square"), t0, pan=pan)

    def ratchet(t0, dur=3.0, gain=0.15, rate=11.0):
        """Tang quay: click click theo vong quay."""
        i = 0
        while i / rate < dur:
            add(noise(0.045, gain, lp=3, decay=0.025), t0 + i / rate,
                pan=-0.3 + 0.6 * ((i % 5) / 4))
            add(tone(1500, 1100, 0.05, gain * 0.6, "sine", decay=0.03),
                t0 + i / rate)
            i += 1

    def engine(t0, dur=2.6, gain=0.24, rev=False):
        length = int(dur * SR)
        rate = np.linspace(16, 30, length) if rev else np.full(length, 19.0)
        pulse = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > 0.25).astype(float)
        f = np.linspace(62, 96, length) if rev else np.full(length, 66.0)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sign(np.sin(ph)) * 0.7 + 0.3 * np.sin(2 * ph)) * \
            (0.35 + 0.65 * pulse)
        sig += np.convolve(rng.standard_normal(length), np.ones(24) / 24,
                           mode="same") * 4.5 * pulse
        add(sig * env(length, 0.04) * gain, t0)

    def bip(t0, gain=0.16, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def ting(t0, gain=0.15, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def steps(t0, dur, rate=4.6, gain=0.11):
        i = 0
        while i / rate < dur:
            add(noise(0.09, gain, sweep=(40, 90), decay=0.05),
                t0 + i / rate, pan=0.2 if i % 2 else -0.2)
            i += 1

    def cash(t0):
        ting(t0, 0.16, 2093)
        add(noise(0.22, 0.10, sweep=(4, 20), decay=0.14), t0 + 0.08)
        ting(t0 + 0.30, 0.12, 2637)

    # nhac nen ke thua xe09: NHAC-009 go roi tiem xe thuoc day + NHAC-059 am ap
    music = []
    for pat in ("assets/nhac/NHAC-009*xe09.wav", "assets/nhac/NHAC-059*xe09.wav"):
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
    # SFX ke thua xe09 (cuon thuoc day khong lo)
    for pat, t0, g in (("assets/sfx/SFX-033*xe09.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-034*xe09.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-035*xe09.wav", 83.3, 0.9),
                       ("assets/sfx/SFX-036*xe09.wav", 156.3, 0.9)):
        p = _asset(pat)
        if p:
            add(_read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    tape_zip(0.4, 1.8, 0.22)                              # 1 do xe
    ting(2.4, freq=1976)
    arp(3.6, [659, 784, 988])                             # 2 bang gia
    creak(5.0, 6.0, 0.13, base=120)
    boing(13.6); creak(14.2, 7.0, 0.15, base=150)         # 3 yen co gian
    boing(17.8, 0.18); boing(20.6, 0.16)
    cash(23.6)                                            # 4 dat tien
    for i in range(6):                                    # may dem met tang dan
        bip(25.4 + i * 1.15, gain=0.10 + i * 0.015, count=1)
    creak(26.0, 6.4, 0.17, base=105)
    tape_zip(30.5, 1.6, 0.16, pan=0.4)
    steps(33.4, 9.0, rate=5.4)                            # 5 Tu chay theo yen
    creak(33.6, 8.6, 0.15, base=95)
    horn(40.5, 0.10, pan=0.5, dur=0.25)
    arp(43.6, [523, 659, 784])                            # 6 dau pho duoi lang
    creak(44.5, 7.5, 0.12, base=88)
    horn(49.5, 0.09, pan=-0.6, dur=0.22)
    creak(53.6, 8.4, 0.14, base=130)                      # 7 yen nhu cau
    boing(57.2, 0.15); boing(60.4, 0.15)
    engine(63.5, 8.8, 0.26, rev=True)                     # 8 xe keo yen tau
    creak(64.0, 8.0, 0.13, base=100)
    boing(73.6, 0.20)                                     # 9 Bap lan tren yen
    creak(74.2, 8.0, 0.14, base=160)
    boing(78.2, 0.17); boing(81.4, 0.17)
    for i in range(9):                                    # 10 hang xe bam coi
        horn(83.8 + i * 1.02, 0.15, pan=-0.6 + (i % 3) * 0.6,
             dur=0.30 if i % 3 else 0.5)
    creak(84.0, 8.0, 0.11, base=90)
    steps(93.6, 4.0, rate=3.8, gain=0.13)                 # 11 mang tang quay
    ratchet(94.0, 3.6, 0.12, rate=7.0)
    arp(98.6, [659, 784, 988, 1319])
    ratchet(102.6, 7.8, 0.17, rate=12.0)                  # 12 quay tang cuon yen
    creak(103.0, 7.4, 0.12, base=140)
    ting(110.2, freq=2093)
    engine(111.5, 8.0, 0.22)                              # 13 xe chay em
    ratchet(112.0, 6.5, 0.09, rate=8.0)
    arp(116.5, [784, 988, 1175], gain=0.11)
    engine(120.5, 8.0, 0.20)                              # 14 nha yen deu deu
    ratchet(121.0, 6.5, 0.09, rate=8.0)
    bip(124.5, gain=0.14)
    for i in range(3):                                    # 15 dan nhan tang quay
        add(noise(0.14, 0.10, sweep=(3, 10), decay=0.08), 130.6 + i * 2.4)
        ting(130.9 + i * 2.4, 0.12, 1760)
    steps(138.5, 3.8, rate=4.4)                           # 16 khach ke tiep vao
    arp(143.5, [523, 659, 784], gain=0.10)
    tape_zip(147.6, 1.2, 0.18)                            # 17 do nua met
    ting(149.2, freq=2349)
    add(tone(880, 660, 0.5, 0.10, "pluck", decay=0.3), 152.0)
    add(noise(0.5, 0.12, sweep=(6, 24), decay=0.3), 156.6)  # 18 dua ghe con
    add(noise(3.2, 0.13, sweep=(10, 46)), 158.2)          # ghe truot nua met
    creak(158.4, 3.0, 0.10, base=210)
    ting(161.8, 0.17, 2093); arp(162.1, [523, 659, 784, 1047], gap=0.11,
                                 gain=0.12)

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
    st = Stage(_bg("tiem"))
    st.tu(204, 1064, 488, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("tho", 478, 1064, 426, expr="cuoi", pose="grip",
              blink=0, look=-0.6)
    st.reel(622, 1064 - 150, 92, 1.6, rot=1.2, label=None)
    st.long_seat(36, 700, 1064 - 108, 1.6, thick=56, wave=10, glow=True)
    st.tape(348, 1064 - 540, 656, 1064 - 478, 1.6, label="500m?!")
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("THUÊ XE", (255, 214, 64)),
                                    ("THEO MÉT!", (255, 255, 255)),
                                    ("MUA MÉT ĐƯỜNG = MÉT YÊN?",
                                     (140, 220, 255)))):
        size = 118 if i < 2 else 60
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
    d.text((66, 458), "XE09", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "YÊN DÀI CHẮN CẢ PHỐ!"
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
    src = os.path.join(ROOT, "seo", "XE09.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE09"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE09.mp4", "srt": "XE09.srt",
                    "thumbnail": "XE09.jpg", "seo_json": "XE09-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE09.json",
                    "engine": "engine/render_xe09.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 97, 106, 115, 124,
             133, 142, 151, 160]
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
