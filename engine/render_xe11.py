"""Render tron tap XE11 "Con deo bi tuot khoa keo" (161s, 18 canh, kich-ban/XE11.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE09).
Gag cot loi: deo May la ao khoac cua nui, moi khuc cua la mot rang khoa; nui
nong keo phanh ao, duong deo tach doi chia doan phuot hai suon; doan dung moc
keo xe keo khoa ghep tung rang, cuoi cung lo tram xang ti hon ket trong tui ao.
Am thanh: NHAC-011 (assets/nhac xe11, loop crossfade) + SFX-041..044 ke thua
xe11 + SFX synth khoa keo xoet/rang khoa tach/gio deo/coi doan/bip xe tren
mu/bung Bap reo/day keo cot ket/po xe doan/nui rung.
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

# Bac truong doan: toc bac, ria, ao xanh reu + ao ghi kem (kind "tho")
chars.DESIGNS["tho"] = dict(top=(38, 128, 92, 255), top_sh=(26, 102, 72, 255),
                            pants=(74, 66, 84, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.12, skin=(248, 190, 150, 255))
# Thanh vien doan phuot phu
chars.DESIGNS["khach"] = dict(top=(232, 130, 30, 255), top_sh=(196, 104, 20, 255),
                              pants=(70, 84, 110, 255), shoe=(80, 56, 40, 255),
                              hair="tuft_big", chubby=1.05, skin=(255, 201, 163, 255))
chars.DESIGNS["khach2"] = dict(top=(64, 130, 220, 255), top_sh=(44, 102, 184, 255),
                               pants=(96, 72, 52, 255), shoe=(240, 240, 240, 255),
                               hair="tuft_small", chubby=0.98, skin=(255, 210, 175, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE11.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (120, 230, 170)}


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
    "pull":    ((-0.52, 0.58), (-0.38, 0.66)),
    "run":     ((-0.44, 0.58), (0.44, 0.50)),
    "crank":   ((-0.30, 0.42), (0.48, 0.72)),
    "sit":     ((-0.34, 0.52), (0.40, 0.58)),
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0, wheel=0.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    wk = round((wheel % 6.283) / 0.9) * 0.9
    key = ("tu11", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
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
def _bg():
    """Troi + dinh nui xa + duong deo tien canh (hai suon ao nui ve dong)."""
    def make():
        img = Image.new("RGB", (W, H), (140, 210, 250))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        for i in range(20):
            c = (int(lerp(104, 206, i / 19)), int(lerp(190, 242, i / 19)), 252)
            d.rectangle([0, int(H * 0.78 * i / 20), W,
                         int(H * 0.78 * (i + 1) / 20) + 1], fill=c)
        # mat troi + tia
        d.ellipse([X(578), X(40), X(682), X(144)], fill=(255, 224, 92, 255),
                  outline=(255, 176, 0, 255), width=4)
        for i in range(8):
            a = i * math.pi / 4 + 0.4
            d.line([(X(630 + math.cos(a) * 62), X(92 + math.sin(a) * 62)),
                    (X(630 + math.cos(a) * 82), X(92 + math.sin(a) * 82))],
                   fill=(255, 196, 40, 255), width=5)
        # dinh nui xa hai ben + tuyet
        for (pts, col) in (
                ([(-40, 700), (90, 380), (210, 560), (300, 430), (360, 700)],
                 (126, 168, 205, 255)),
                ([(360, 700), (450, 410), (560, 570), (660, 370), (760, 700)],
                 (110, 156, 196, 255))):
            d.polygon([(X(x), X(y)) for x, y in pts], fill=col, outline=OUTLINE)
        for (px, py) in ((90, 380), (660, 370)):
            d.polygon([(X(px - 34), X(py + 52)), (X(px), X(py)),
                       (X(px + 34), X(py + 52)), (X(px + 12), X(py + 38)),
                       (X(px), X(py + 54)), (X(px - 14), X(py + 36))],
                      fill=(255, 252, 240, 255), outline=OUTLINE)
        # thung lung may sau khe khoa
        d.rectangle([0, X(640), W, X(1010)], fill=(226, 244, 252, 255))
        # le duong co + mat duong tien canh
        d.rectangle([0, X(968), W, H], fill=(96, 190, 96, 255))
        d.rectangle([0, X(968), W, X(992)], fill=(126, 214, 110, 255))
        d.rectangle([0, X(1088), W, H], fill=(84, 92, 110, 255))
        d.rectangle([0, X(1088), W, X(1106)], fill=(255, 252, 240, 255))
        for i in range(6):
            x = 16 + i * 124
            d.rounded_rectangle([X(x), X(1164), X(x + 72), X(1186)],
                                radius=X(9), fill=(255, 224, 92, 255))
        # co + hoa le duong
        for i in range(26):
            x = (i * 173) % 720
            y = 1004 + (i * 37) % 66
            d.line([(X(x), X(y)), (X(x - 5), X(y - 20))],
                   fill=(52, 150, 70, 255), width=3)
            d.line([(X(x), X(y)), (X(x + 6), X(y - 22))],
                   fill=(52, 150, 70, 255), width=3)
            if i % 3 == 0:
                d.ellipse([X(x - 6), X(y - 30), X(x + 6), X(y - 18)],
                          fill=(255, 150, 180, 255), outline=OUTLINE)
        return img.convert("RGBA")
    return cached(("bg11",), make)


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

    def bac(self, gx, gy, h=420, expr="cuoi", pose="grip", blink=0, look=0.0,
            leg=0.0, squash=1.0):
        """Bac truong doan = tho + mu bao hiem do."""
        self.person("tho", gx, gy, h, expr=expr, pose=pose, blink=blink,
                    look=look, leg=leg, squash=squash)
        top = gy - h * squash
        hw = h * 0.27
        self.d.pieslice([D(gx - hw), D(top - h * 0.055), D(gx + hw),
                         D(top + h * 0.20)], start=180, end=360,
                        fill=(232, 64, 64, 255), outline=OUTLINE,
                        width=max(1, int(3 * S)))
        self.rr(gx - hw - 8, top + h * 0.055, gx + hw + 8, top + h * 0.105,
                12, (196, 44, 44, 255), OUTLINE, 3)
        self.line([(gx - hw * 0.55, top + h * 0.10), (gx - hw * 0.35,
                   top + h * 0.30)], (90, 60, 40, 255), 6)
        self.el(gx - 16, top - h * 0.035, gx + 16, top + h * 0.035,
                (255, 214, 64, 255), OUTLINE, 2)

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

    def speed_lines(self, cx, cy, t, n=6, col=(255, 255, 255, 200)):
        for i in range(n):
            k = (t * 2.2 + i / n) % 1.0
            x = cx - k * 260
            y = cy + (i - (n - 1) / 2) * 44
            self.line([(x, y), (x + 74, y)], col, 7)

    def wind_lines(self, t, n=5, y0=520, col=(255, 255, 255, 190)):
        for i in range(n):
            k = (t * 0.55 + i / n) % 1.0
            x = lerp(-140, 760, k)
            y = y0 + (i - (n - 1) / 2) * 74 + math.sin(t * 3 + i * 2) * 12
            self.line([(x, y), (x + 96, y - 8), (x + 150, y + 4)], col, 7)

    # ---- dao cu cot loi XE11: nui ao khoac + khoa keo ----
    def mountain_zip(self, t, gap=0.9, shake=0.0, heat=0.0, face=None,
                     glow_row=-1, sign="ĐÈO MÂY"):
        """Hai suon nui = hai vat ao; gap 0 khoa dong kin, 1 tach het.
        Rang khoa doc khe giua; moc keo truot theo gap. Tra (slider_x, slider_y)."""
        sh = math.sin(t * 26) * 5 * shake
        off = gap * 118
        cx = 360 + sh
        # vat ao trai / phai (suon nui)
        left = [(-30, 1000), (-30, 620), (70, 430), (190, 330), (cx - 26 - off, 372),
                (cx - 14 - off, 1000)]
        right = [(750, 1000), (750, 600), (652, 420), (532, 322),
                 (cx + 26 + off, 372), (cx + 14 + off, 1000)]
        self.poly(left, (74, 176, 104, 255))
        self.poly(right, (58, 158, 96, 255))
        # bong vai ao + nep vai
        self.poly([(-30, 1000), (-30, 620), (70, 430), (150, 520), (120, 1000)],
                  (58, 150, 88, 200), outline=None)
        self.poly([(750, 1000), (750, 600), (652, 420), (580, 520), (610, 1000)],
                  (44, 134, 82, 200), outline=None)
        # co ao (tam giac gap o dinh khe)
        self.poly([(cx - 120 - off, 386), (cx - 18 - off, 330), (cx - 6 - off, 452),
                   (cx - 96 - off, 470)], (38, 128, 92, 255))
        self.poly([(cx + 120 + off, 386), (cx + 18 + off, 330), (cx + 6 + off, 452),
                   (cx + 96 + off, 470)], (30, 112, 80, 255))
        # duong deo chu chi tren tung suon (khuc cua)
        for sgn, base in ((-1, 196), (1, 524)):
            pts = []
            for i in range(7):
                y = 470 + i * 82
                x = base + sgn * (54 if i % 2 else -54) + (sh if sgn < 0 else sh)
                x += -off * 0.55 if sgn < 0 else off * 0.55
                pts.append((x, y))
            self.line(pts, (84, 92, 110, 255), 34)
            self.line(pts, (255, 252, 240, 255), 5)
            for (x, y) in pts[1:-1:2]:  # bien cua + cay thong
                self.poly([(x - 20, y - 44), (x, y - 92), (x + 20, y - 44)],
                          (26, 120, 74, 255))
                self.line([(x, y - 44), (x, y - 26)], (120, 78, 52, 255), 7)
        # tui ao hai ben (duong chi dut)
        for sgn in (-1, 1):
            px = cx + sgn * (196 + off * 0.7)
            self.rr(px - 62, 806, px + 62, 922, 16, (64, 164, 98, 255),
                    (255, 240, 205, 255), 4)
            self.line([(px - 62, 846), (px + 62, 846)], (255, 240, 205, 255), 4)
        # mat nui (nong / cuoi / lo)
        if face:
            fx, fy = 566 + off * 0.55, 462
            for sgn in (-1, 1):
                if face == "cuoi":
                    self.arc(fx + sgn * 44 - 24, fy - 30, fx + sgn * 44 + 24,
                             fy + 16, 200, 340, OUTLINE, 8)
                elif face == "nong":
                    self.line([(fx + sgn * 20, fy - 34), (fx + sgn * 68, fy - 14)],
                              OUTLINE, 8)
                    self.el(fx + sgn * 44 - 13, fy - 12, fx + sgn * 44 + 13,
                            fy + 14, (30, 32, 42, 255), outline=None)
                else:
                    self.el(fx + sgn * 44 - 13, fy - 14, fx + sgn * 44 + 13,
                            fy + 12, (30, 32, 42, 255), outline=None)
                    self.el(fx + sgn * 44 - 4, fy - 10, fx + sgn * 44 + 5,
                            fy - 1, (255, 255, 255, 255), outline=None)
            if face == "cuoi":
                self.arc(fx - 42, fy + 6, fx + 42, fy + 74, 15, 165, OUTLINE, 9)
            elif face == "nong":
                self.el(fx - 24, fy + 26, fx + 24, fy + 66, (140, 52, 48, 255),
                        OUTLINE, 3)
                self.el(fx - 14, fy + 44, fx + 14, fy + 64, (255, 120, 130, 255),
                        outline=None)
                for sgn in (-1, 1):
                    self.el(fx + sgn * 84 - 26, fy + 12, fx + sgn * 84 + 26,
                            fy + 44, (255, 110, 90, 190), outline=None)
            else:
                self.el(fx - 16, fy + 28, fx + 16, fy + 58, (140, 52, 48, 255),
                        OUTLINE, 3)
        if heat > 0:  # song nong boc len tu dinh nui
            for i in range(5):
                x = 180 + i * 92 + math.sin(t * 5 + i * 1.7) * 10
                pts = [(x + math.sin(k * 1.6 + t * 7 + i) * 13, 392 - k * 26)
                       for k in range(5)]
                self.line(pts, (255, 120, 70, int(210 * heat)), 7)
        # may thung lung trong khe (khi tach)
        if gap > 0.12:
            for i in range(4):
                k = (t * 0.14 + i / 4) % 1.0
                x = cx + math.sin(k * 9 + i * 2.4) * (30 + gap * 46)
                y = lerp(980, 560, k)
                sc = 0.7 + 0.6 * k
                for (dx, dy, r) in ((-44, 6, 30), (0, -10, 40), (46, 6, 32)):
                    self.el(x + (dx - r) * sc, y + (dy - r * 0.6) * sc,
                            x + (dx + r) * sc, y + (dy + r * 0.6) * sc,
                            (255, 255, 255, int(120 + 110 * gap)))
        # bang ten deo
        self.line([(96, 1000), (96, 884)], (120, 78, 52, 255), 12)
        self.rr(16, 812, 196, 890, 14, (16, 20, 34, 255), (255, 214, 64, 255), 4)
        self.text(106, 852, sign, 30, (255, 224, 92, 255))
        # rang khoa: 11 hang; hang duoi moc keo da ghep, tren con tach
        slider_y = lerp(352, 918, gap)
        rows = [392 + i * 50 for i in range(11)]
        for i, y in enumerate(rows):
            closed = y > slider_y + 18
            goff = 6 if closed else 16 + gap * 104
            glow = (i == glow_row) or (closed and abs(y - slider_y) < 78)
            for sgn in (-1, 1):
                x0 = cx + sgn * goff
                x1 = cx + sgn * (goff + 44)
                col = (255, 214, 64, 255) if glow else (205, 216, 228, 255)
                self.poly([(x0, y - 15), (x1, y - 19), (x1, y + 19), (x0, y + 15)],
                          col)
                self.line([(x0 + sgn * 8, y), (x1 - sgn * 8, y)],
                          (140, 152, 170, 255), 4)
            if glow:
                self.sparkles(cx, y, t, n=4, rad=64)
        # moc keo (slider) + tay keo
        sx, sy = cx, slider_y
        self.rr(sx - 34, sy - 52, sx + 34, sy + 40, 16, (232, 64, 64, 255),
                OUTLINE, 4)
        self.rr(sx - 24, sy - 38, sx + 24, sy + 8, 10, (255, 120, 110, 255),
                outline=None)
        self.el(sx - 15, sy - 22, sx + 15, sy + 8, (255, 252, 240, 255),
                OUTLINE, 3)
        swing = math.sin(t * 3.2) * 7
        self.line([(sx, sy + 40), (sx + swing, sy + 96)], (150, 160, 175, 255), 13)
        self.el(sx + swing - 27, sy + 88, sx + swing + 27, sy + 142,
                (205, 216, 228, 255), OUTLINE, 4)
        self.el(sx + swing - 13, sy + 102, sx + swing + 13, sy + 128,
                (255, 252, 240, 255), OUTLINE, 3)
        return sx + swing, sy + 115

    def rope(self, x0, y0, x1, y1, t, taut=0.5):
        sag = lerp(86, 14, taut)
        pts = []
        for i in range(13):
            k = i / 12
            x, y = lerp(x0, x1, k), lerp(y0, y1, k) + math.sin(k * math.pi) * sag
            y += math.sin(t * 9 + k * 7) * 3 * taut
            pts.append((x, y))
        self.line(pts, (150, 102, 64, 255), 11)
        self.line(pts, (196, 142, 92, 255), 5)
        # moc keo xe o dau day
        self.arc(x1 - 24, y1 - 24, x1 + 24, y1 + 24, 40, 320, OUTLINE, 10)
        self.arc(x1 - 24, y1 - 24, x1 + 24, y1 + 24, 40, 320,
                 (205, 216, 228, 255), 5)

    def mini_team(self, cx, base_y, t, n=3, wave=False, flip=1):
        """Doan xe nho dung tren suon / le duong."""
        for i in range(n):
            x = cx + flip * (i - (n - 1) / 2) * 118
            y = base_y + (i % 2) * 16
            self.scooter(x + flip * 26, y, 128, t + i * 0.7)
            pose = ("wave_a" if int(t * 2.4 + i) % 2 == 0 else "wave_b") \
                if wave else "grip"
            kind = "khach" if i % 2 == 0 else "khach2"
            self.person(kind, x, y - 44, 196, expr="cuoi" if wave else "lo",
                        pose=pose, blink=blink_at(t, i * 0.17),
                        look=flip * 0.8)

    def quan_an(self, cx, base_y, t, s=1.0):
        w, h = 196 * s, 168 * s
        self.shadow(cx, base_y, w * 1.05)
        self.rr(cx - w / 2, base_y - h, cx + w / 2, base_y, 12,
                (255, 226, 196, 255), OUTLINE, 4)
        self.poly([(cx - w / 2 - 18 * s, base_y - h + 16 * s), (cx, base_y - h - 66 * s),
                   (cx + w / 2 + 18 * s, base_y - h + 16 * s)],
                  (232, 130, 30, 255))
        self.rr(cx - 78 * s, base_y - h + 26 * s, cx + 78 * s, base_y - h + 78 * s,
                12, (16, 20, 34, 255), (255, 176, 92, 255), 4)
        self.text(cx, base_y - h + 53 * s, "QUÁN ĂN", 27 * s, (255, 214, 140, 255))
        # bat mi boc khoi
        by = base_y - 58 * s
        self.arc(cx - 46 * s, by - 40 * s, cx + 46 * s, by + 34 * s, 0, 180,
                 (64, 130, 220, 255), 16 * s)
        self.line([(cx - 46 * s, by - 4 * s), (cx + 46 * s, by - 4 * s)],
                  (255, 240, 205, 255), 10 * s)
        for i in range(3):
            x = cx + (i - 1) * 30 * s + math.sin(t * 4 + i * 2) * 6
            pts = [(x + math.sin(k * 1.8 + t * 6 + i) * 7, by - 22 * s - k * 15 * s)
                   for k in range(4)]
            self.line(pts, (255, 255, 255, 220), 6 * s)

    def smell(self, x0, y0, x1, y1, t, n=4):
        for i in range(n):
            k = (t * 0.42 + i / n) % 1.0
            x = lerp(x0, x1, k) + math.sin(k * 11 + i * 2) * 22
            y = lerp(y0, y1, k) - math.sin(k * math.pi) * 66
            s = 12 + 15 * k
            self.el(x - s, y - s * 0.62, x + s, y + s * 0.62,
                    (255, 214, 140, int(215 * (1 - k * 0.55))), outline=None)

    def tram_xang_tui(self, cx, cy, t, s=1.0):
        """Tram xang ti hon ket trong tui ao nui."""
        self.rr(cx - 92 * s, cy - 30 * s, cx + 92 * s, cy + 104 * s, 18,
                (64, 164, 98, 255), (255, 240, 205, 255), 5)
        self.line([(cx - 92 * s, cy + 16 * s), (cx + 92 * s, cy + 16 * s)],
                  (255, 240, 205, 255), 5)
        bob = math.sin(t * 4.4) * 4
        # mai tram + cot + cot bom
        self.rr(cx - 76 * s, cy - 118 * s + bob, cx + 76 * s, cy - 82 * s + bob,
                12, (232, 64, 64, 255), OUTLINE, 4)
        self.text(cx, cy - 99 * s + bob, "XĂNG", 32 * s, (255, 255, 255, 255))
        for sgn in (-1, 1):
            self.line([(cx + sgn * 58 * s, cy - 82 * s + bob),
                       (cx + sgn * 58 * s, cy + 8 * s)], (150, 160, 175, 255),
                      9 * s)
        self.rr(cx - 30 * s, cy - 66 * s + bob, cx + 30 * s, cy + 22 * s, 10,
                (255, 252, 240, 255), OUTLINE, 4)
        self.rr(cx - 19 * s, cy - 54 * s + bob, cx + 19 * s, cy - 22 * s + bob,
                6, (140, 220, 255, 255), OUTLINE, 3)
        self.el(cx - 11 * s, cy - 8 * s + bob, cx + 11 * s, cy + 14 * s + bob,
                (255, 198, 26, 255), OUTLINE, 3)
        self.line([(cx + 30 * s, cy - 40 * s + bob), (cx + 52 * s, cy - 16 * s),
                   (cx + 46 * s, cy + 18 * s)], (40, 44, 58, 255), 8 * s)
        self.sparkles(cx, cy - 70 * s, t, n=5, rad=104 * s)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.14), (356, 672, 1.22))
CAM[4] = ((360, 700, 1.00), (360, 696, 1.03))
CAM[8] = ((360, 690, 1.04), (372, 684, 1.12))
CAM[14] = ((360, 700, 1.05), (360, 692, 1.13))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    st = Stage(_bg())
    st.clouds(t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    sign = "ĐÈO MÂY" if sn <= 6 else ("SƯỜN ĐÔNG" if sn <= 12 else "SƯỜN TÂY")

    if sn == 1:
        gap = lerp(0.18, 0.78, seg(lt, 0.15, 2.6))
        st.mountain_zip(t, gap=gap, shake=seg(lt, 0.2, 1.2) * (1 - seg(lt, 2.2, 3.0)),
                        glow_row=5, sign=sign)
        st.wind_lines(t, n=3, y0=600)
        st.tu(168, gy + bob, 448, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.scooter(528, gy, 268, t)
        st.badge(360, 252, "ĐƯỜNG ĐÈO TÁCH ĐÔI?!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:
        row = int(lt * 1.4) % 11
        st.mountain_zip(t, gap=0.82, glow_row=row, sign=sign)
        st.mini_team(560, gy, t, n=2)
        st.person("na", 132, gy, 424, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(322, gy, 420, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.7, t=t)
        st.bubble(360, 470, "1 khúc cua = 1 răng khóa!", 32,
                  tail=(300, 560), fill=(240, 230, 255, 255))
        st.badge(350, 252, "MỖI KHÚC CUA = 1 RĂNG KHÓA!", 40,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:
        gap = lerp(0.82, 0.97, seg(lt, 1.0, 7.0))
        st.mountain_zip(t, gap=gap, shake=0.55, heat=1.0, face="nong", sign=sign)
        st.wind_lines(t, n=5, y0=560)
        st.bac(168, gy, 430, expr="cuoi", pose="point_up",
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(420, gy, 414, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.8, t=t)
        st.scooter(618, gy, 218, t)
        st.sweat(548, 404, t, n=5)
        st.badge(350, 252, "NÚI NÓNG — KÉO PHANH ÁO RA!", 42,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:
        st.mountain_zip(t, gap=0.97, sign=sign)
        st.mini_team(150, gy - 6, t, n=2, wave=True, flip=1)
        st.mini_team(574, gy - 6, t + 1.3, n=2, wave=True, flip=-1)
        st.tu(360, gy + bob, 430, expr="lo", pose="wide",
              blink=blink_at(t), look=math.sin(t * 1.8), t=t)
        st.bubble(360, 520, "hai sườn rồi…!", 34, tail=(360, 610),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "ĐOÀN BỊ CHIA SANG HAI SƯỜN!", 42,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:
        st.mountain_zip(t, gap=0.97, sign=sign)
        st.wind_lines(t, n=4, y0=760)
        st.tu(196, gy, 428, expr="lo", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 452, gy, 420, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=0.6,
                  squash=1.0 - 0.02 * abs(math.sin(t * 5.2)))
        # xe tren mu Tu keu bip lo lang
        if int(t * 1.5) % 2 == 0:
            st.sound_waves(196, gy - 548, t, col=(232, 64, 64), n=2, big=0.75)
            st.text(300, gy - 596, "BÍP!", 36, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "CÁCH NHAU CẢ THUNG LŨNG MÂY!", 42,
                 (64, 130, 220, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 6:
        st.mountain_zip(t, gap=0.97, sign=sign)
        st.quan_an(614, gy - 292, t, s=0.82)
        st.person("bap", 196, gy, 426, expr="ngac", pose="eat",
                  blink=blink_at(t, 0.15), look=1.0,
                  squash=1.0 - 0.025 * abs(math.sin(t * 6.4)))
        st.smell(576, gy - 470, 268, gy - 330, t, n=5)
        # bung reo: vong song o bung Bap
        for i in range(3):
            k = (t * 1.7 + i / 3) % 1.0
            r = 26 + k * 62
            st.arc(196 - r, gy - 208 - r * 0.7, 196 + r, gy - 208 + r * 0.7,
                   -40, 40, (232, 130, 30, int(230 * (1 - k))), 7)
        if int(t * 1.4) % 2 == 0:
            st.text(330, gy - 250, "ỌT… ỌT…", 34, (232, 130, 30, 255), stroke=2)
        st.tu(428, gy, 396, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-1.0, t=t)
        st.badge(350, 252, "BÊN KIA CÓ QUÁN ĂN!", 46, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:
        st.mountain_zip(t, gap=0.97, sign=sign)
        # quy dao nhay du kien dut net qua vuc may
        for i in range(9):
            k = i / 8
            x = lerp(300, 640, k)
            y = gy - 340 - math.sin(k * math.pi) * 250
            if i % 2 == 0:
                st.el(x - 9, y - 9, x + 9, y + 9, (232, 64, 64, 255),
                      outline=None)
        st.text(650, gy - 300, "?", 66, (232, 64, 64, 255), stroke=3)
        run_k = (lt % 3.2) / 3.2
        tx = lerp(110, 268, run_k)
        st.scooter(tx + 128, gy - abs(math.sin(t * 7)) * 12, 238, t * 2,
                   tilt=-6 * math.sin(t * 7))
        st.tu(tx, gy - abs(math.sin(t * 9)) * 10, 424, expr="cuoi", pose="push",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 11) * 0.9, t=t)
        st.person("na", 548, gy, 418, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.speed_lines(tx - 20, gy - 330, t, n=5, col=(120, 180, 230, 210))
        st.badge(350, 252, "CHẠY XE NHẢY QUA ĐƯỢC KHÔNG?", 42,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 8:
        sx, sy = st.mountain_zip(t, gap=0.97, glow_row=10, sign=sign)
        st.sparkles(sx, sy - 60, t, n=8, rad=120)
        st.bac(156, gy, 432, expr="cuoi", pose="point",
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(452, gy, 420, expr="ngac", pose="point_up",
              blink=blink_at(t), look=0.5, t=t)
        st.bubble(500, 560, "móc kéo to bằng xe tải!", 32, tail=(420, 760),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "KÉO KHÓA ÁO NÚI LẠI NÀO!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 9:
        gap = lerp(0.97, 0.86, seg(lt, 4.6, 7.6))
        sx, sy = st.mountain_zip(t, gap=gap, glow_row=10 if lt > 4.6 else -1,
                                 sign=sign)
        st.scooter(548, gy, 256, t)
        st.rope(486, gy - 190, sx, sy, t, taut=seg(lt, 1.2, 4.6))
        st.person("na", 196, gy, 422, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0,
                  squash=1.0 - 0.02 * abs(math.sin(t * 6.0)))
        st.tu(360, gy, 398, expr="ngac", pose="point",
              blink=blink_at(t), look=0.8, t=t)
        if lt > 4.6:
            st.text(sx + 128, sy - 196, "TÁCH!", 40, (13, 148, 138, 255), stroke=2)
            st.check_mark(196, gy - 560, ok=True, s=1.25)
        st.badge(350, 252, "MÓC KÉO XE — GHÉP TỪNG RĂNG!", 42,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 10:
        gap = lerp(0.86, 0.64, seg(lt, 0.8, 6.4))
        sx, sy = st.mountain_zip(t, gap=gap, glow_row=9, sign=sign)
        lean = math.sin(t * 4.6) * 8
        st.rope(196, gy - 252 + lean, sx, sy, t, taut=0.92)
        st.tu(150, gy + lean * 0.4, 428, expr="cuoi", pose="pull",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 4.6) * 0.35,
              squash=1.0 - 0.025 * abs(math.sin(t * 4.6)), t=t)
        st.person("na", 318, gy, 408, expr="cuoi", pose="pull",
                  blink=blink_at(t, 0.2), look=1.0,
                  squash=1.0 - 0.025 * abs(math.sin(t * 4.6 + 1)))
        st.scooter(574, gy, 240, t)
        st.mini_team(596, gy - 4, t, n=1)
        if lt > 6.4:
            st.check_mark(sx + 110, sy - 120, ok=True, s=1.4)
            st.sparkles(sx, sy - 40, t, n=8, rad=110)
        st.badge(350, 252, "KÉO NÀO! MỘT KHÚC CUA XONG!", 42,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 11:
        gap = lerp(0.64, 0.44, seg(lt, 0.6, 7.8))
        sx, sy = st.mountain_zip(t, gap=gap, glow_row=7, sign=sign)
        st.quan_an(612, gy - 372, t, s=0.74)
        st.rope(238, gy - 252, sx, sy, t, taut=0.9)
        st.person("bap", 170, gy, 428, expr="cuoi", pose="pull",
                  blink=blink_at(t, 0.15), look=1.0,
                  leg=math.sin(t * 5.2) * 0.4,
                  squash=1.0 - 0.03 * abs(math.sin(t * 5.2)))
        st.smell(574, gy - 540, 250, gy - 350, t, n=4)
        st.tu(352, gy, 410, expr="cuoi", pose="pull",
              blink=blink_at(t), look=0.8,
              squash=1.0 - 0.025 * abs(math.sin(t * 5.2 + 1)), t=t)
        st.bubble(200, gy - 590, "mùi gần hơn rồi!", 32, tail=(210, gy - 470),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "KÉO TIẾP — QUÁN ĂN GẦN RỒI!", 42,
                 (232, 130, 30, 255), pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:
        gap = 0.44 + 0.10 * seg(lt, 2.0, 6.0) + math.sin(t * 7) * 0.012
        sx, sy = st.mountain_zip(t, gap=gap, shake=0.7, heat=1.0, face="nong",
                                 sign=sign)
        st.rope(220, gy - 252, sx, sy, t, taut=1.0)
        st.person("na", 168, gy, 424, expr="lo", pose="pull",
                  blink=blink_at(t, 0.2), look=1.0,
                  squash=1.0 - 0.03 * abs(math.sin(t * 7.4)))
        st.tu(340, gy, 414, expr="lo", pose="pull",
              blink=blink_at(t), look=0.8,
              squash=1.0 - 0.03 * abs(math.sin(t * 7.4 + 1)), t=t)
        st.sweat(254, gy - 520, t, n=5)
        st.bubble(500, 500, "còn 3 răng nữa!", 34, tail=(430, 640),
                  fill=(240, 230, 255, 255))
        if int(t * 1.6) % 2 == 0:
            st.text(sx + 138, sy - 210, "XOẸT…", 36, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "NÚI LẠI NÓNG — KHÓA SẮP TỤT!", 42,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 13:
        gap = lerp(0.54, 0.32, seg(lt, 3.6, 7.8))
        calm = seg(lt, 2.6, 4.6)
        sx, sy = st.mountain_zip(t, gap=gap, shake=0.6 * (1 - calm),
                                 heat=1 - calm,
                                 face="nong" if calm < 0.5 else "lo", sign=sign)
        st.rope(300, gy - 240, sx, sy, t, taut=0.85)
        st.tu(186, gy + bob, 442, expr="ngac", pose="cheer",
              blink=blink_at(t), look=1.0, t=t)
        st.sound_waves(300, gy - 470, t, col=(255, 176, 0), n=3, big=1.15)
        st.bubble(360, 452, "Núi ơi, chịu khó một chút!", 32,
                  tail=(240, 570), fill=(255, 240, 205, 255))
        if lt > 4.6:
            st.check_mark(sx + 104, sy - 110, ok=True, s=1.3)
        st.badge(350, 252, "QUA XONG NÚI CỞI ÁO CŨNG ĐƯỢC!", 40,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 14:
        gap = lerp(0.32, 0.0, seg(lt, 1.2, 6.8))
        sx, sy = st.mountain_zip(t, gap=gap, glow_row=2 if lt < 6.8 else 0,
                                 face="lo" if lt < 6.8 else "cuoi", sign=sign)
        st.rope(250, gy - 252, sx, sy, t, taut=0.95)
        st.bac(108, gy, 396, expr="cuoi", pose="pull",
               blink=blink_at(t, 0.3), look=1.0,
               squash=1.0 - 0.03 * abs(math.sin(t * 5.6)))
        st.tu(262, gy, 398, expr="cuoi", pose="pull",
              blink=blink_at(t), look=0.8,
              squash=1.0 - 0.03 * abs(math.sin(t * 5.6 + 1)), t=t)
        st.person("bap", 428, gy, 388, expr="cuoi", pose="pull",
                  blink=blink_at(t, 0.15), look=0.8,
                  squash=1.0 - 0.03 * abs(math.sin(t * 5.6 + 2)))
        st.person("na", 592, gy, 384, expr="cuoi", pose="cheer" if lt > 6.8 else "pull",
                  blink=blink_at(t, 0.2), look=-0.6)
        if lt > 6.8:
            st.sparkles(360, 520, t, n=10, rad=170)
            st.text(360, 430, "XOẸT — KÍN RỒI!", 42, (13, 148, 138, 255), stroke=2)
        st.badge(350, 252, "RĂNG CUỐI — CẢ ĐOÀN CÙNG KÉO!", 42,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 15:
        st.mountain_zip(t, gap=0.0, face="cuoi", sign=sign)
        st.quan_an(640, gy - 392, t, s=0.70)
        st.mini_team(118, gy - 4, t, n=2, wave=True, flip=1)
        st.person("na", 404, gy, 410, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        run_k = seg(lt, 2.2, 6.4)
        bx = lerp(500, 562, run_k)
        st.person("bap", bx, gy - abs(math.sin(t * 9)) * (10 if lt < 6.4 else 0),
                  408, expr="tit", pose="run" if lt < 6.4 else "eat",
                  blink=0, look=1.0,
                  leg=math.sin(t * 11) * 0.9 if lt < 6.4 else 0.0)
        st.tu(252, gy, 404, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.check_mark(360, 500, ok=True, s=1.5)
        st.badge(350, 252, "GHÉP XONG — HAI SƯỜN NỐI LẠI!", 42,
                 (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 16:
        st.mountain_zip(t, gap=0.0, face="cuoi", sign=sign)
        # vach duong troi cham + doan xe chay qua deo
        for i in range(7):
            x = (i * 128 - t * 150) % 840 - 60
            st.rr(x, 1164, x + 72, 1186, 9, (255, 252, 240, 255))
        for i in range(3):
            x = ((lt * 74 + i * 252) % 920) - 110
            st.scooter(x + 40, gy + 8, 226, t * 1.6 + i)
            kind = ("khach", "khach2", "khach")[i]
            st.person(kind, x, gy - 84, 330, expr="cuoi", pose="grip",
                      blink=blink_at(t, i * 0.2), look=0.8)
        st.tu(150, gy, 430, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.wind_lines(t, n=3, y0=620)
        st.badge(350, 252, "QUA ĐÈO THÔI — ĐI CHẬM NHÉ!", 44,
                 (64, 130, 220, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 17:
        st.mountain_zip(t, gap=0.0, face="cuoi", sign=sign)
        st.mini_team(566, gy - 4, t, n=2, wave=True, flip=-1)
        st.bac(172, gy, 434, expr="tit", pose=wave_pose,
               blink=0, look=0.8, squash=laugh_sq())
        st.tu(392, gy, 420, expr="tit", pose="cheer",
              blink=0, look=0.6, squash=laugh_sq(2), t=t)
        st.sparkles(548, 470, t, n=7, rad=130)
        st.badge(350, 252, "ĐÈO MÂY THÔNG SUỐT RỒI!", 46, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    else:  # 18 tram xang ti hon trong tui ao nui
        st.mountain_zip(t, gap=0.0, face="lo", sign=sign)
        st.tram_xang_tui(556, 796, t, s=1.14)
        # tieng vong tu tui ao
        st.sound_waves(548, 730, t, col=(150, 110, 230), n=3, big=1.0)
        st.bubble(392, 512, "trạm xăng trong túi áo?!", 34,
                  tail=(520, 660), fill=(240, 230, 255, 255))
        st.tu(168, gy, 430, expr="tit", pose="cheer",
              blink=0, look=1.0, squash=laugh_sq(), t=t)
        st.person("na", 356, gy, 414, expr="tit", pose="cover_mouth",
                  blink=0, look=1.0, squash=laugh_sq(2))
        st.badge(350, 252, "TRẠM XĂNG TRONG TÚI ÁO NÚI?!", 44,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 4.0)) * 0.8)

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (3, 12):  # may rung theo nui rung
        cx += math.sin(t * 23) * 3
        cy += math.cos(t * 27) * 2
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
    txt = "XE11 • CON ĐÈO BỊ TUỘT KHÓA KÉO"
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
    rng = np.random.default_rng(11)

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

    def zipper(t0, dur=1.6, gain=0.20, pan=0.0, down=False):
        """Khoa keo xoet: on cao quet + rang khoa click ratchet."""
        add(noise(dur, gain, sweep=(14, 2) if down else (2, 14)), t0, pan=pan)
        steps = int(dur * 13)
        for i in range(steps):
            f = lerp(2900, 1900, i / max(steps - 1, 1)) if down else \
                lerp(1900, 2900, i / max(steps - 1, 1))
            add(tone(f, f * 0.92, 0.045, gain * 0.55, "sine", decay=0.028),
                t0 + i / 13, pan=pan)

    def tooth_click(t0, gain=0.20):
        """Rang khoa ghep: tach kim loai."""
        add(noise(0.07, gain, lp=3, decay=0.04), t0)
        add(tone(2350, 1800, 0.16, gain * 0.8, "sine", decay=0.09), t0)
        add(tone(3520, 3100, 0.10, gain * 0.45, "sine", decay=0.06), t0 + 0.02)

    def wind(t0, dur=6.0, gain=0.13, pan=0.0):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.5
        tt = np.arange(length) / SR
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.16 * tt + pan))
        add(sig * swell * env(length, 0.5) * gain, t0, pan=pan)

    def rumble(t0, dur=3.0, gain=0.20):
        """Nui rung: tram sau rung."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 46 * (1 + 0.22 * np.sin(2 * np.pi * 1.3 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.4 * np.sin(2 * ph)
        sig += np.convolve(rng.standard_normal(length), np.ones(60) / 60,
                           mode="same") * 6.0
        add(sig * env(length, 0.12) * gain, t0)

    def creak(t0, dur=2.2, gain=0.14, base=130.0, pan=0.0):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = base * (1 + 0.35 * np.sin(2 * np.pi * 1.7 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(3 * ph)) * \
            (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 0.85 * tt)))
        add(sig * env(length, 0.05) * gain, t0, pan=pan)

    def horn(t0, gain=0.15, pan=0.0, dur=0.32):
        add(tone(392, 392, dur, gain, "square"), t0, pan=pan)
        add(tone(494, 494, dur, gain * 0.7, "square"), t0, pan=pan)

    def engine(t0, dur=2.6, gain=0.22, rev=False):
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

    def bip(t0, gain=0.15, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def ting(t0, gain=0.14, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def steps(t0, dur, rate=4.6, gain=0.10):
        i = 0
        while i / rate < dur:
            add(noise(0.09, gain, sweep=(40, 90), decay=0.05),
                t0 + i / rate, pan=0.2 if i % 2 else -0.2)
            i += 1

    def stomach(t0, dur=2.4, gain=0.18):
        """Bung Bap reo ot ot."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 88 * (1 + 0.45 * np.sin(2 * np.pi * 2.6 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) * (0.25 + 0.75 * np.abs(np.sin(2 * np.pi * 1.3 * tt)))
        add(sig * env(length, 0.06) * gain, t0, pan=-0.3)

    def shout_echo(t0, gain=0.13):
        """Tieng het / tieng vong trong tui ao: arp vang xa."""
        for i, f in enumerate((659, 784, 988)):
            add(tone(f, f * 0.98, 0.7, gain, "pluck", decay=0.4), t0 + i * 0.16)
            add(tone(f, f * 0.98, 0.7, gain * 0.45, "pluck", decay=0.4),
                t0 + 0.42 + i * 0.16, pan=0.5)

    # nhac nen ke thua xe11: NHAC-011 am ap deo May (loop crossfade)
    music = []
    p = _asset("assets/nhac/NHAC-011*xe11.wav")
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
    # SFX ke thua xe11 (khoa keo ao nui)
    for pat, t0, g in (("assets/sfx/SFX-041*xe11.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-042*xe11.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-043*xe11.wav", 98.3, 0.9),
                       ("assets/sfx/SFX-044*xe11.wav", 152.3, 0.9)):
        p = _asset(pat)
        if p:
            add(_read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    zipper(0.35, 2.3, 0.22, down=True)                    # 1 duong tach doi
    rumble(0.4, 2.4, 0.16)
    arp(3.6, [659, 784, 988])                             # 2 luat rang khoa
    for i in range(5):
        tooth_click(4.4 + i * 1.5, 0.11)
    wind(3.4, 8.5, 0.10)
    rumble(13.4, 7.0, 0.17)                               # 3 nui nong keo ao
    zipper(15.0, 2.6, 0.18, down=True)
    wind(14.0, 8.0, 0.15, pan=0.3)
    horn(20.6, 0.11, pan=0.5, dur=0.28)
    horn(23.6, 0.14, pan=-0.6); horn(24.4, 0.14, pan=0.6)  # 4 doan goi nhau
    horn(26.4, 0.12, pan=-0.6); horn(27.2, 0.12, pan=0.6)
    wind(23.4, 9.0, 0.12)
    wind(33.4, 9.0, 0.15)                                 # 5 vuc may
    bip(36.0, 0.15); bip(39.6, 0.13); bip(42.0, 0.11)
    stomach(43.6, 3.2, 0.20)                              # 6 bung Bap reo
    stomach(48.4, 2.6, 0.16)
    ting(46.8, 0.10, 2093)
    engine(53.5, 7.5, 0.24, rev=True)                     # 7 lay da nhay
    steps(54.0, 6.5, rate=5.6)
    bip(60.4, 0.14)
    arp(62.6, [523, 659, 784])                            # 8 moc keo khong lo
    tooth_click(65.5, 0.15); tooth_click(67.5, 0.13)
    creak(71.6, 3.4, 0.13, base=120)                      # 9 buoc moc keo
    zipper(75.6, 1.7, 0.17)
    tooth_click(77.4, 0.22)
    arp(77.7, [784, 988, 1175], gain=0.11)
    creak(80.6, 6.5, 0.15, base=105)                      # 10 ca doan keo
    zipper(82.0, 4.6, 0.16)
    for i in range(4):
        tooth_click(83.4 + i * 1.35, 0.15)
    horn(87.6, 0.12, pan=0.4, dur=0.3)
    creak(89.6, 7.5, 0.15, base=115)                      # 11 Bap keo phu
    zipper(91.0, 5.6, 0.16)
    for i in range(5):
        tooth_click(92.2 + i * 1.25, 0.14)
    stomach(95.8, 1.8, 0.12)
    rumble(98.4, 7.5, 0.19)                               # 12 nui lai nong
    zipper(100.2, 2.2, 0.19, down=True)
    creak(101.0, 5.5, 0.16, base=95)
    wind(98.6, 8.0, 0.13, pan=-0.3)
    shout_echo(107.6, 0.14)                               # 13 Tu het len nui
    rumble(107.4, 2.6, 0.12)
    zipper(111.2, 3.4, 0.16)
    tooth_click(114.7, 0.20)
    creak(116.6, 6.2, 0.16, base=100)                     # 14 rang cuoi
    zipper(117.6, 4.8, 0.19)
    for i in range(4):
        tooth_click(118.8 + i * 1.2, 0.15)
    tooth_click(123.6, 0.24)
    arp(123.9, [523, 659, 784, 1047], gap=0.11, gain=0.13)
    horn(125.6, 0.13, pan=-0.5); horn(126.4, 0.13, pan=0.5)  # 15 gap nhau
    steps(127.6, 4.6, rate=5.2)                           # Bap chay toi quan
    arp(130.6, [784, 988, 1175], gain=0.11)
    engine(134.5, 8.0, 0.21)                              # 16 doan qua deo cham
    wind(134.6, 8.0, 0.10, pan=0.2)
    bip(140.6, 0.11, count=1)
    arp(143.6, [523, 659, 784, 1047], gain=0.11)          # 17 cam on
    horn(147.6, 0.11, pan=0.5, dur=0.3)
    shout_echo(152.6, 0.13)                               # 18 vong trong tui ao
    ting(156.4, 0.15, 2093)
    arp(157.0, [523, 659, 784, 1047], gap=0.11, gain=0.12)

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
    st = Stage(_bg())
    st.clouds(1.6)
    sx, sy = st.mountain_zip(1.6, gap=0.58, glow_row=6, face="nong",
                             sign="ĐÈO MÂY")
    st.rope(300, 1064 - 300, sx, sy, 1.6, taut=0.85)
    st.tu(196, 1064, 488, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 478, 1064, 414, expr="ngac", pose="point_l",
              blink=0, look=-0.8)
    st.person("bap", 628, 1064, 376, expr="ngac", pose="eat",
              blink=0, look=-1.0)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CON ĐÈO", (255, 214, 64)),
                                    ("TUỘT KHÓA KÉO!", (255, 255, 255)),
                                    ("ÁO NÚI TÁCH ĐÔI?!", (140, 220, 255)))):
        size = 118 if i < 2 else 66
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
    d.text((66, 458), "XE11", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "KÉO KHÓA GHÉP ĐƯỜNG ĐÈO!"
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
    src = os.path.join(ROOT, "seo", "XE11.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE11"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE11.mp4", "srt": "XE11.srt",
                    "thumbnail": "XE11.jpg", "seo_json": "XE11-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE11.json",
                    "engine": "engine/render_xe11.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 67, 76, 85, 94, 103, 112, 121,
             130, 139, 148, 157]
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
