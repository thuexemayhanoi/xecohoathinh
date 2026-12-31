"""Render tron tap XE14 "Doan phuot mat khuc cua" (164s, 18 canh, kich-ban/XE14.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE11).
Gag: may anh hut mat duong cong lot vao ong kinh -> deo thang do, bep/chuong ga/
gian phoi nam giua duong, banh xe thanh vuong keu cop cop; xoa anh nguoc thu tu
tra tung duong cong, chot bat mi thang nhu dua.
Am thanh: NHAC-014 + SFX-053..056 + NCH-010 ke thua xe14 + SFX synth may anh/
hut cong/phanh/ga/banh vuong/xoa anh/gio deo/po xe. GIONG THOAI: HOLD cho TTS.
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
chars.DESIGNS["khach"]["hair"] = "tuft_small"
chars.DESIGNS["khach2"] = dict(top=(64, 130, 220, 255), top_sh=(44, 102, 184, 255),
                               pants=(96, 72, 52, 255), shoe=(240, 240, 240, 255),
                               hair="tuft_small", chubby=0.98, skin=(255, 210, 175, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE14.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (120, 230, 170),
                 "Du khách chụp ảnh": (120, 220, 255)}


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
    key = ("tu14", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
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
    return cached(("bg14",), make)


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


# ---------------------------------------------------------------- dao cu XE14
def road_pts(curve, n=41):
    pts = []
    for i in range(n):
        k = i / (n - 1)
        x = lerp(-70, 790, k)
        y = lerp(838, 468, k) + curve * math.sin(k * math.pi * 2.15 - 0.5) * 118
        pts.append((x, y))
    return pts


def draw_road(st, t, curve, sign="ĐÈO SƯƠNG"):
    """Duong deo chu S (curve=1) thang do (curve=0) + coc tieu + bien deo."""
    pts = road_pts(curve)
    st.line(pts, (255, 252, 240, 255), 104)
    st.line(pts, (84, 92, 110, 255), 92)
    # vach giua dut net troi theo thoi gian
    for i in range(28):
        k = ((i / 28) + t * 0.018) % 1.0
        x = lerp(-70, 790, k)
        y = lerp(838, 468, k) + curve * math.sin(k * math.pi * 2.15 - 0.5) * 118
        st.el(x - 13, y - 6, x + 13, y + 6, (255, 224, 92, 255), outline=None)
    # coc tieu do trang hai ben duong
    for i in range(7):
        k = 0.06 + i * 0.145
        x = lerp(-70, 790, k)
        y = lerp(838, 468, k) + curve * math.sin(k * math.pi * 2.15 - 0.5) * 118
        for sgn in (-1, 1):
            px, py = x + sgn * 18, y + sgn * 62
            st.rr(px - 7, py - 34, px + 7, py + 8, 5, (255, 252, 240, 255), OUTLINE, 2)
            st.rr(px - 7, py - 34, px + 7, py - 18, 5, (232, 64, 64, 255), OUTLINE, 2)
    # thong ven duong
    for (px, py, s) in ((52, 560, 1.0), (668, 800, 1.15), (96, 920, 0.85), (640, 380, 0.8)):
        sway = math.sin(t * 1.6 + px) * 4
        st.rr(px - 7 * s, py - 40 * s, px + 7 * s, py, 5, (120, 80, 48, 255), OUTLINE, 2)
        for j in range(3):
            wdt = (58 - j * 13) * s
            yy = py - 34 * s - j * 40 * s
            st.poly([(px - wdt + sway * j * 0.4, yy), (px + wdt + sway * j * 0.4, yy),
                     (px + sway * (j + 1) * 0.4, yy - 58 * s)],
                    (44, 150, 84, 255) if j % 2 == 0 else (58, 172, 96, 255))
    # bien deo
    st.rr(40, 428, 56, 548, 6, (120, 80, 48, 255), OUTLINE, 2)
    st.rr(10, 356, 214, 428, 16, (13, 120, 110, 255), (255, 255, 255, 255), 4)
    st.text(112, 392, sign, 24, (255, 255, 255, 255))


def fog(st, t, n=5, y0=520):
    for i in range(n):
        k = ((t * 0.045 + i / n) % 1.3) - 0.15
        cx = lerp(-160, 880, k)
        cy = y0 + (i % 3) * 120 + math.sin(t * 0.9 + i * 2.1) * 16
        for (dx, dy, rx, ry) in ((-52, 8, 64, 21), (0, -6, 86, 28), (58, 9, 68, 22)):
            st.el(cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry,
                  (255, 255, 255, 58), outline=None)


def kitchen(st, cx, base_y, t, s=1.0, sign="BẾP VEN ĐÈO"):
    """Can bep / quan ven deo: tuong vang, mai do, noi canh boc hoi."""
    w, h = 250 * s, 190 * s
    st.shadow(cx, base_y, w * 1.05, 46)
    st.rr(cx - w / 2, base_y - h, cx + w / 2, base_y, 14 * s, (255, 236, 190, 255), OUTLINE, 4)
    st.poly([(cx - w / 2 - 26 * s, base_y - h), (cx + w / 2 + 26 * s, base_y - h),
             (cx + w * 0.30, base_y - h - 84 * s), (cx - w * 0.30, base_y - h - 84 * s)],
            (214, 72, 58, 255))
    st.rr(cx - w * 0.30, base_y - h - 96 * s, cx + w * 0.30, base_y - h - 78 * s,
          8 * s, (170, 48, 40, 255), OUTLINE, 3)
    # cua + cua so
    st.rr(cx - 34 * s, base_y - 118 * s, cx + 34 * s, base_y, 10 * s, (150, 96, 56, 255), OUTLINE, 3)
    st.el(cx + 16 * s, base_y - 62 * s, cx + 28 * s, base_y - 50 * s, (255, 214, 64, 255), OUTLINE, 2)
    for sgn in (-1, 1):
        wx = cx + sgn * w * 0.33
        st.rr(wx - 34 * s, base_y - h + 34 * s, wx + 34 * s, base_y - h + 96 * s,
              8 * s, (170, 226, 248, 255), OUTLINE, 3)
        st.line([(wx, base_y - h + 34 * s), (wx, base_y - h + 96 * s)], OUTLINE, 3)
    # bien + noi canh truoc bep
    st.rr(cx - 104 * s, base_y - h - 40 * s, cx + 104 * s, base_y - h + 4 * s,
          12 * s, (255, 252, 240, 255), OUTLINE, 3)
    st.text(cx, base_y - h - 17 * s, sign, 25 * s, (196, 60, 44, 255))
    pot_x, pot_y = cx + w * 0.42, base_y - 6 * s
    st.el(pot_x - 42 * s, pot_y - 52 * s, pot_x + 42 * s, pot_y - 6 * s,
          (96, 104, 120, 255), OUTLINE, 3)
    st.el(pot_x - 42 * s, pot_y - 62 * s, pot_x + 42 * s, pot_y - 40 * s,
          (255, 176, 84, 255), OUTLINE, 3)
    for i in range(3):
        k = (t * 0.9 + i / 3) % 1.0
        sx = pot_x + (i - 1) * 24 * s + math.sin(t * 3 + i * 2) * 8 * s
        sy = pot_y - 70 * s - k * 74 * s
        r = (13 + k * 12) * s
        st.el(sx - r, sy - r * 0.7, sx + r, sy + r * 0.7,
              (255, 255, 255, int(190 * (1 - k))), outline=None)


def coop(st, cx, base_y, t, s=1.0):
    """Chuong ga + ga nhay choc thoc."""
    st.shadow(cx, base_y, 210 * s, 44)
    st.rr(cx - 105 * s, base_y - 120 * s, cx + 105 * s, base_y, 10 * s,
          (196, 140, 84, 255), OUTLINE, 3)
    st.poly([(cx - 122 * s, base_y - 120 * s), (cx + 122 * s, base_y - 120 * s),
             (cx, base_y - 196 * s)], (150, 96, 56, 255))
    for i in range(5):
        x = cx - 84 * s + i * 42 * s
        st.line([(x, base_y - 118 * s), (x, base_y - 4 * s)], (120, 80, 48, 255), 5)
    st.rr(cx - 105 * s, base_y - 66 * s, cx + 105 * s, base_y - 50 * s, 6 * s,
          (150, 96, 56, 255), OUTLINE, 2)
    for i, (dx, col) in enumerate(((-58, (255, 252, 240, 255)), (6, (255, 176, 84, 255)),
                                   (64, (255, 252, 240, 255)))):
        hop = abs(math.sin(t * 5.2 + i * 1.7)) * 14 * s
        gx, gy = cx + dx * s, base_y - 8 * s - hop
        st.el(gx - 30 * s, gy - 44 * s, gx + 30 * s, gy, col, OUTLINE, 3)
        st.el(gx + 18 * s, gy - 66 * s, gx + 46 * s, gy - 38 * s, col, OUTLINE, 3)
        st.poly([(gx + 44 * s, gy - 56 * s), (gx + 62 * s, gy - 48 * s),
                 (gx + 44 * s, gy - 42 * s)], (255, 150, 40, 255))
        st.el(gx + 24 * s, gy - 78 * s, gx + 42 * s, gy - 60 * s, (232, 64, 64, 255), OUTLINE, 2)
        st.el(gx + 30 * s, gy - 56 * s, gx + 38 * s, gy - 48 * s, (24, 28, 40, 255), outline=None)


def clothesline(st, cx, base_y, t, s=1.0):
    for sgn in (-1, 1):
        st.rr(cx + sgn * 130 * s - 6 * s, base_y - 190 * s, cx + sgn * 130 * s + 6 * s,
              base_y, 5 * s, (120, 80, 48, 255), OUTLINE, 2)
    pts = [(cx - 130 * s + i * 26 * s,
            base_y - 186 * s + math.sin(i / 10 * math.pi) * 20 * s) for i in range(11)]
    st.line(pts, (70, 76, 92, 255), 4)
    cols = [(232, 100, 130, 255), (80, 170, 230, 255), (255, 214, 64, 255), (120, 210, 130, 255)]
    for i, col in enumerate(cols):
        x = cx - 96 * s + i * 58 * s
        y = base_y - 178 * s + math.sin((i + 1.5) / 10 * math.pi) * 20 * s
        sway = math.sin(t * 2.6 + i * 1.4) * 7 * s
        st.poly([(x - 24 * s, y), (x + 24 * s, y), (x + 20 * s + sway, y + 64 * s),
                 (x - 20 * s + sway, y + 64 * s)], col)
        st.poly([(x - 24 * s, y), (x - 40 * s, y + 26 * s), (x - 22 * s, y + 34 * s)], col)
        st.poly([(x + 24 * s, y), (x + 40 * s, y + 26 * s), (x + 22 * s, y + 34 * s)], col)


def camera_prop(st, cx, cy, t, s=1.0, flash=0.0, lens_glow=0.0):
    """May anh: than den, ong kinh, den flash. flash 0..1 sang bung."""
    w, h = 168 * s, 118 * s
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 22 * s, (44, 50, 66, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 26 * s, 12 * s, (232, 100, 130, 255), OUTLINE, 3)
    st.rr(cx - 30 * s, cy - h / 2 - 20 * s, cx + 30 * s, cy - h / 2 + 4 * s, 8 * s,
          (70, 78, 96, 255), OUTLINE, 3)
    # ong kinh tron dung tam
    r = 52 * s
    st.el(cx - r, cy - r + 8 * s, cx + r, cy + r + 8 * s, (24, 28, 40, 255),
          (200, 210, 226, 255), 5)
    r2 = 30 * s
    glow = int(120 + 135 * lens_glow)
    st.el(cx - r2, cy - r2 + 8 * s, cx + r2, cy + r2 + 8 * s,
          (60, 160, 220, 255), OUTLINE, 3)
    st.el(cx - 20 * s, cy - 12 * s, cx + 2 * s, cy + 10 * s, (190, 235, 255, glow), outline=None)
    st.el(cx + 8 * s, cy + 14 * s, cx + 22 * s, cy + 28 * s, (255, 255, 255, 220), outline=None)
    # nut bam + den flash
    st.el(cx + w / 2 - 34 * s, cy - h / 2 - 12 * s, cx + w / 2 - 12 * s, cy - h / 2 + 8 * s,
          (232, 64, 64, 255), OUTLINE, 2)
    st.rr(cx - w / 2 + 12 * s, cy - h / 2 + 34 * s, cx - w / 2 + 44 * s, cy - h / 2 + 58 * s,
          6 * s, (255, 240, 180, 255), OUTLINE, 2)
    if flash > 0.02:
        fx, fy = cx - w / 2 + 28 * s, cy - h / 2 + 46 * s
        R = (60 + 190 * flash) * s
        pts = []
        for i in range(16):
            a = i * math.pi / 8
            rr_ = R if i % 2 == 0 else R * 0.38
            pts.append((fx + math.cos(a) * rr_, fy + math.sin(a) * rr_))
        st.poly(pts, (255, 246, 190, int(235 * flash)), outline=None)
        st.el(fx - 30 * s, fy - 30 * s, fx + 30 * s, fy + 30 * s,
              (255, 255, 255, int(255 * flash)), outline=None)


def photo_card(st, cx, cy, t, s=1.0, kind="curve", tilt=0.0, deleted=0.0):
    """Anh in: trong anh duong cong (kind=curve) hoac bat mi thang (kind=noodle)."""
    w, h = 210 * s, 258 * s
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def P(x, y):
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    st.poly([P(-w/2, -h/2), P(w/2, -h/2), P(w/2, h/2), P(-w/2, h/2)],
            (255, 252, 240, 255))
    iw, ih = w - 26 * s, h - 64 * s
    st.poly([P(-iw/2, -h/2 + 13*s), P(iw/2, -h/2 + 13*s),
             P(iw/2, -h/2 + 13*s + ih), P(-iw/2, -h/2 + 13*s + ih)],
            (150, 214, 250, 255), outline=None)
    if kind == "curve":
        # nui + duong cong trong anh
        st.poly([P(-iw/2, -h/2 + 13*s + ih), P(-iw*0.18, -h/2 + 60*s),
                 P(iw*0.10, -h/2 + 13*s + ih)], (110, 170, 120, 255), outline=None)
        st.poly([P(iw*0.02, -h/2 + 13*s + ih), P(iw*0.34, -h/2 + 48*s),
                 P(iw/2, -h/2 + 13*s + ih)], (92, 156, 106, 255), outline=None)
        pts = []
        for i in range(21):
            k = i / 20
            x = lerp(-iw/2, iw/2, k)
            y = lerp(-h/2 + 13*s + ih - 16*s, -h/2 + 96*s, k) + math.sin(k * math.pi * 2.0) * 30 * s
            pts.append(P(x, y))
        st.line(pts, (255, 252, 240, 255), int(30 * s))
        st.line(pts, (84, 92, 110, 255), int(24 * s))
        for i in range(6):
            k = 0.08 + i * 0.16
            x = lerp(-iw/2, iw/2, k)
            y = lerp(-h/2 + 13*s + ih - 16*s, -h/2 + 96*s, k) + math.sin(k * math.pi * 2.0) * 30 * s
            px, py = P(x, y)
            st.el(px - 7*s, py - 4*s, px + 7*s, py + 4*s, (255, 224, 92, 255), outline=None)
    else:
        noodle_bowl(st, cx, cy + 44 * s, t, s=0.92 * s, straight=True)
    if deleted > 0.02:
        st.line([P(-w/2 + 14*s, -h/2 + 14*s), P(w/2 - 14*s, h/2 - 14*s)],
                (232, 64, 64, int(255 * deleted)), int(15 * s))
        st.line([P(w/2 - 14*s, -h/2 + 14*s), P(-w/2 + 14*s, h/2 - 14*s)],
                (232, 64, 64, int(255 * deleted)), int(15 * s))


def noodle_bowl(st, cx, base_y, t, s=1.0, straight=True):
    """Bat mi: mi thang dung nhu dua (straight) hoac cong mem."""
    w = 230 * s
    st.shadow(cx, base_y, w * 0.95, 44)
    # soi mi dung thang tu bat len
    for i in range(7):
        x = cx - 72 * s + i * 24 * s
        top = base_y - 196 * s - (26 * s if i % 2 else 0)
        if straight:
            st.line([(x, base_y - 62 * s), (x, top)], (255, 214, 110, 255), int(11 * s))
        else:
            pts = [(x + math.sin((base_y - 62*s - y) / (34*s) + i) * 16 * s, y)
                   for y in range(int(base_y - 62*s), int(top), -14)]
            st.line(pts, (255, 214, 110, 255), int(11 * s))
    # dua gap mi
    st.line([(cx + 66*s, base_y - 232*s), (cx + 16*s, base_y - 96*s)], (150, 96, 56, 255), int(10*s))
    st.line([(cx + 96*s, base_y - 220*s), (cx + 34*s, base_y - 92*s)], (120, 76, 44, 255), int(10*s))
    # bat
    st.poly([(cx - w/2, base_y - 78*s), (cx + w/2, base_y - 78*s),
             (cx + w*0.30, base_y - 6*s), (cx - w*0.30, base_y - 6*s)],
            (64, 130, 220, 255))
    st.el(cx - w/2, base_y - 100*s, cx + w/2, base_y - 56*s, (255, 176, 84, 255), OUTLINE, 3)
    st.rr(cx - 52*s, base_y - 14*s, cx + 52*s, base_y, 7*s, (44, 102, 184, 255), OUTLINE, 3)
    for i in range(3):  # hanh la
        x = cx - 60*s + i * 56*s
        st.el(x - 13*s, base_y - 88*s, x + 13*s, base_y - 68*s, (90, 200, 110, 255), OUTLINE, 2)
    for i in range(3):  # hoi
        k = (t * 0.8 + i / 3) % 1.0
        sx = cx - 70*s + i * 66*s + math.sin(t*3 + i*2) * 7*s
        sy = base_y - 226*s - k * 60*s
        r = (12 + k * 11) * s
        st.el(sx - r, sy - r*0.7, sx + r, sy + r*0.7,
              (255, 255, 255, int(170 * (1-k))), outline=None)


def curve_ribbon(st, x0, y0, x1, y1, t, reverse=False, col=(255, 214, 64)):
    """Vet sang hinh duong cong bay giua duong va ong kinh (hut / tra)."""
    pts = []
    for i in range(25):
        k = i / 24
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) + math.sin(k * math.pi * 2.2 - t * 6) * 44 * math.sin(k * math.pi)
        pts.append((x, y))
    for i in range(24):
        ph = ((i / 24) + (t * 0.55 if not reverse else -t * 0.55)) % 1.0
        a = int(235 * (1 - abs(ph - 0.5) * 1.4))
        if a > 30:
            st.line([pts[i], pts[i + 1]], col + (a,), 13)
    st.sparkles(x1, y1, t, n=6, rad=64, col=col + (255,))


def square_scooter(st, cx, base_y, t, s=1.0, square=1.0, moving=1.0):
    """Xe tay ga banh vuong (square=1) tron lai (0), nay theo canh banh."""
    bounce = abs(math.sin(t * 6.4)) * 20 * s * square * moving
    cy = base_y - bounce
    st.shadow(cx, base_y, 300 * s, 46)
    # than xe vang kem
    st.rr(cx - 128*s, cy - 142*s, cx + 96*s, cy - 78*s, 34*s, (255, 224, 130, 255), OUTLINE, 4)
    st.rr(cx - 60*s, cy - 170*s, cx + 66*s, cy - 132*s, 18*s, (44, 50, 66, 255), OUTLINE, 3)  # yen den
    st.poly([(cx + 84*s, cy - 150*s), (cx + 140*s, cy - 74*s), (cx + 96*s, cy - 62*s),
             (cx + 58*s, cy - 128*s)], (255, 205, 92, 255))
    st.line([(cx + 92*s, cy - 148*s), (cx + 122*s, cy - 196*s)], OUTLINE, 9)
    st.line([(cx + 104*s, cy - 182*s), (cx + 142*s, cy - 188*s)], OUTLINE, 9)
    for sgn in (-1, 1):  # guong
        mx = cx + 122*s + sgn * 26*s
        st.line([(cx + 118*s, cy - 190*s), (mx, cy - 224*s)], OUTLINE, 6)
        st.el(mx - 17*s, cy - 248*s, mx + 17*s, cy - 214*s, (190, 235, 255, 255), OUTLINE, 3)
    st.el(cx + 116*s, cy - 140*s, cx + 148*s, cy - 108*s, (255, 246, 190, 255), OUTLINE, 3)
    for wx in (cx - 102*s, cx + 108*s):
        wy = cy - 44*s
        r = 46 * s
        if square > 0.5:
            ang = t * 3.4 * moving + (0.6 if wx > cx else 0.0)
            pts = [(wx + math.cos(ang + i * math.pi/2 + math.pi/4) * r * 1.06,
                    wy + math.sin(ang + i * math.pi/2 + math.pi/4) * r * 1.06) for i in range(4)]
            st.poly(pts, (44, 50, 66, 255))
            pts2 = [(wx + math.cos(ang + i * math.pi/2 + math.pi/4) * r * 0.55,
                     wy + math.sin(ang + i * math.pi/2 + math.pi/4) * r * 0.55) for i in range(4)]
            st.poly(pts2, (200, 210, 226, 255))
        else:
            st.el(wx - r, wy - r, wx + r, wy + r, (44, 50, 66, 255), OUTLINE, 3)
            st.el(wx - r*0.5, wy - r*0.5, wx + r*0.5, wy + r*0.5,
                  (200, 210, 226, 255), OUTLINE, 3)
        st.el(wx - 10*s, wy - 10*s, wx + 10*s, wy + 10*s, (255, 214, 64, 255), OUTLINE, 2)
    return bounce


def tourist(st, gx, gy, h, expr, pose, t, phase=0.0, look=0.0, squash=1.0):
    """Du khach chup anh: ao cam (khach) + mu nan vang."""
    st.person("khach", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, phase), look=look, squash=squash)
    top = gy - h * squash
    st.el(gx - h*0.34, top - h*0.015, gx + h*0.34, top + h*0.075,
          (255, 220, 130, 255), OUTLINE, 3)
    st.el(gx - h*0.19, top - h*0.115, gx + h*0.19, top + h*0.03,
          (255, 232, 160, 255), OUTLINE, 3)
    st.arc(gx - h*0.19, top - h*0.115, gx + h*0.19, top + h*0.03, 180, 360,
           (232, 100, 130, 255), 10)


def mini_rider(st, cx, base_y, t, kind="khach2", s=1.0, lean=0.0, square=0.0):
    bounce = abs(math.sin(t * 6.4 + cx)) * 14 * s * square
    if square > 0.5:
        square_scooter(st, cx, base_y, t + cx * 0.01, s=0.72*s, square=1.0)
    else:
        st.scooter(cx + 26*s, base_y - bounce, 210*s, t, tilt=lean)
    st.person(kind, cx - 16*s, base_y - 58*s - bounce, 242*s, expr="cuoi",
              pose="grip", blink=blink_at(t, cx * 0.01), look=0.8)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.14), (356, 672, 1.22))
CAM[4] = ((360, 700, 1.00), (360, 696, 1.03))
CAM[9] = ((360, 690, 1.04), (372, 684, 1.14))
CAM[15] = ((360, 700, 1.05), (360, 692, 1.10))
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
    sign = "ĐÈO SƯƠNG" if sn <= 12 else "QUÁN VEN ĐÈO"

    if sn == 1:  # cua thang do, bep nam giua duong
        k = seg(lt, 0.7, 2.4)
        curve = lerp(1.0, 0.0, k)
        draw_road(st, t, curve, sign)
        kx = lerp(580, 430, k)
        ky = lerp(596, 724, k)
        kitchen(st, kx, ky, t, s=lerp(0.78, 0.94, k))
        fog(st, t, n=4, y0=470)
        if lt < 1.5:
            curve_ribbon(st, 430, 640, 540, 700, t)
        tourist(st, 552, gy, 396, "cuoi", "hold", t, phase=0.4, look=-0.8)
        camera_prop(st, 552, gy - 252, t, s=0.78,
                    flash=max(0.0, 1 - abs(lt - 0.7) * 3.2), lens_glow=k)
        st.tu(196, gy + bob, 438, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(360, 252, "ĐƯỜNG CONG THẲNG ĐƠ?!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na nhin du khach, anh con cong
        draw_road(st, t, 0.0, sign)
        kitchen(st, 452, 724, t, s=0.94)
        fog(st, t, n=4, y0=500)
        tourist(st, 552, gy, 400, "ngac", "hold", t, phase=0.4, look=-0.6)
        camera_prop(st, 552, gy - 258, t, s=0.80, lens_glow=0.7)
        photo_card(st, 516, 448, t, s=0.72, kind="curve", tilt=-6)
        curve_ribbon(st, 452, 660, 540, gy - 270, t)
        st.person("na", 176, gy, 414, expr="ngac", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(352, gy, 408, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(300, 500, "chụp xong là mất cong!", 32, tail=(240, 600),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "TIẾNG MÁY ẢNH — MẤT CONG!", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:  # du khach xem anh: trong anh cong, ngoai thang
        draw_road(st, t, 0.0, sign)
        kitchen(st, 500, 716, t, s=0.88)
        fog(st, t, n=5, y0=480)
        photo_card(st, 238, 560, t, s=1.02, kind="curve", tilt=-5)
        st.bubble(238, 372, "trong ảnh vẫn cong!", 32, fill=(210, 240, 255, 255))
        tourist(st, 540, gy, 414, "lo", "hold", t, phase=0.4, look=-1.0,
                squash=1.0 - 0.02 * abs(math.sin(t * 5.0)))
        camera_prop(st, 540, gy - 264, t, s=0.82)
        st.tu(196, gy, 404, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        st.badge(350, 252, "ẢNH CONG — ĐƯỜNG THẬT THẲNG!", 42, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:  # luat: may anh lay duong cong lot vao ong kinh
        draw_road(st, t, 0.0, sign)
        kitchen(st, 470, 720, t, s=0.90)
        fog(st, t, n=3, y0=520)
        camera_prop(st, 452, 478, t, s=1.22, lens_glow=0.5 + 0.5 * math.sin(t * 4),
                    flash=max(0.0, 1 - abs((lt % 3.4) - 0.4) * 3.0))
        curve_ribbon(st, 300, 700, 446, 492, t)
        curve_ribbon(st, 640, 760, 466, 500, t + 1.3, col=(120, 220, 255))
        st.person("na", 176, gy, 418, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(360, gy, 404, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.bubble(238, 612, "cong lọt vào ống kính!", 30, tail=(220, 660),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "MÁY ẢNH LẤY MẤT ĐƯỜNG CONG!", 40, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # Tu ngan, du khach khac bam may khuc tiep
        k = seg(lt, 5.2, 7.2)
        draw_road(st, t, lerp(0.22, 0.0, k), sign)
        kitchen(st, 452, 724, t, s=0.94)
        fog(st, t, n=4, y0=500)
        if lt > 4.6:
            curve_ribbon(st, 600, 560, 556, gy - 280, t)
        tourist(st, 556, gy, 398, "cuoi", "hold", t, phase=0.4, look=-0.7)
        camera_prop(st, 556, gy - 256, t, s=0.80,
                    flash=max(0.0, 1 - abs(lt - 5.2) * 3.0), lens_glow=k)
        run_k = seg(lt, 0.4, 4.2)
        tx = lerp(96, 300, run_k)
        st.tu(tx, gy - abs(math.sin(t * 9)) * (10 if lt < 4.2 else 0), 432,
              expr="lo", pose="stop" if lt >= 4.2 else "run",
              blink=blink_at(t), look=1.0,
              leg=math.sin(t * 11) * 0.9 if lt < 4.2 else 0.0, t=t)
        if lt < 4.2:
            st.speed_lines(tx - 30, gy - 320, t, n=5, col=(120, 180, 230, 210))
        else:
            st.text(418, 452, "TÁCH!", 44, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "ĐỪNG CHỤP NỮA — CẦN CUA!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 6:  # duong thang nhu duong bang, doan chay thang
        draw_road(st, t, 0.0, sign)
        kitchen(st, 560, 700, t, s=0.82)
        fog(st, t, n=5, y0=470)
        for i in range(3):
            x = ((lt * 86 + i * 262) % 980) - 130
            y = lerp(806, 560, clamp((x + 70) / 860))
            mini_rider(st, x, y + 30, t + i, kind=("khach2", "khach", "khach2")[i], s=0.68)
        st.bac(186, gy, 422, expr="lo", pose="point",
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(392, gy, 406, expr="lo", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(478, 462, "thẳng như đường băng!", 30, tail=(420, 560),
                  fill=(210, 240, 255, 255))
        st.badge(350, 252, "KHÚC NỮA LẠI THẲNG RỒI!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 7:  # Bap phong thang, phanh gap truoc noi canh
        draw_road(st, t, 0.0, sign)
        kitchen(st, 548, 720, t, s=0.94)
        fog(st, t, n=3, y0=520)
        bk = seg(lt, 0.6, 5.4)
        bx = lerp(66, 330, bk)
        brake = seg(lt, 5.0, 6.2)
        st.scooter(bx + 104, gy - 6, 262, t * 2, tilt=-7 * brake + math.sin(t * 8) * (1 - brake) * 2)
        st.person("bap", bx + 66, gy - 88 - abs(math.sin(t * 9)) * 8 * (1 - brake), 372,
                  expr="ngac" if lt > 5.0 else "cuoi", pose="grip",
                  blink=blink_at(t, 0.15), look=1.0,
                  squash=1.0 - 0.03 * brake)
        if lt < 5.0:
            st.speed_lines(bx - 40, gy - 300, t, n=6, col=(120, 180, 230, 220))
        else:
            for i in range(4):  # vet phanh
                st.line([(bx + 60 - i * 34, gy - 2), (bx + 96 - i * 34, gy - 2)],
                        (40, 44, 58, 220), 9)
            st.text(462, 428, "KÉT…!", 46, (232, 64, 64, 255), stroke=2)
            st.sweat(bx + 96, gy - 520, t, n=5)
        st.tu(584, gy, 388, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=-1.0, t=t)
        st.badge(350, 252, "ĐƯỜNG THẲNG — PHÓNG NHANH?!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 8:  # bep, chuong ga, gian phoi giua duong
        draw_road(st, t, 0.0, sign)
        pan = math.sin(lt / 10 * math.pi * 2) * 26
        kitchen(st, 196 + pan, 622, t, s=0.78)
        coop(st, 452 + pan, 646, t, s=0.90)
        clothesline(st, 612 + pan * 0.6, 592, t, s=0.80)
        fog(st, t, n=4, y0=460)
        st.person("na", 176, gy, 414, expr="lo", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(372, gy, 408, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.7, t=t)
        st.bubble(430, 438, "nhà dân giữa đường!", 32, tail=(420, 540),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "XE KHÔNG CÒN CHỖ TRÁNH!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # chup them: banh xe thanh vuong
        k = seg(lt, 3.4, 5.2)
        draw_road(st, t, 0.0, sign)
        kitchen(st, 540, 706, t, s=0.84)
        fog(st, t, n=4, y0=500)
        if 3.0 < lt < 5.4:
            curve_ribbon(st, 330, 800, 546, gy - 286, t, col=(120, 220, 255))
        bounce = square_scooter(st, 300, gy - 4, t, s=1.06, square=k)
        st.tu(272, gy - 128 - bounce, 360, expr="ngac" if lt > 3.4 else "cuoi",
              pose="grip", blink=blink_at(t), look=1.0, t=t)
        tourist(st, 556, gy, 404, "cuoi", "hold", t, phase=0.4, look=-0.8)
        camera_prop(st, 556, gy - 260, t, s=0.82,
                    flash=max(0.0, 1 - abs(lt - 3.4) * 3.0), lens_glow=k)
        if lt > 5.2:
            st.text(300, gy - 600, "BÁNH VUÔNG?!", 44, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "CHỤP THÊM TẤM NỮA…", 40, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 10:  # doan banh vuong nay cop cop
        draw_road(st, t, 0.0, sign)
        kitchen(st, 586, 692, t, s=0.78)
        fog(st, t, n=3, y0=520)
        for i in range(3):
            x = 150 + i * 210 + math.sin(t * 2.2 + i) * 8
            mini_rider(st, x, gy - 238, t + i * 0.7,
                       kind=("khach2", "khach", "khach2")[i], s=0.84, square=1.0)
        st.tu(360, gy - abs(math.sin(t * 6.4)) * 14, 428, expr="ngac",
              pose="point", blink=blink_at(t), look=1.0, t=t)
        if int(t * 2.0) % 2 == 0:
            st.text(150, gy - 540, "CỘP!", 42, (232, 130, 30, 255), stroke=2)
            st.text(570, gy - 540, "CỘP!", 42, (232, 130, 30, 255), stroke=2)
        st.badge(350, 252, "BÁNH VUÔNG — KÊU CỘP CỘP!", 42, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 11:  # gom may anh, mo thu vien nguoc
        draw_road(st, t, 0.0, sign)
        kitchen(st, 556, 700, t, s=0.82)
        fog(st, t, n=3, y0=520)
        square_scooter(st, 566, gy - 150, t, s=0.66, square=1.0, moving=0.4)
        # dai anh nguoc thu tu + mui ten
        for i in range(3):
            photo_card(st, 196 + i * 150, 520 - i * 14, t, s=0.62, kind="curve",
                       tilt=-7 + i * 6)
            st.text(196 + i * 150, 372 - i * 14, str(3 - i), 40,
                    (232, 64, 64, 255), stroke=2)
        st.line([(520, 430), (440, 430)], (13, 148, 138, 255), 10)
        st.poly([(440, 430), (478, 408), (478, 452)], (13, 148, 138, 255))
        st.text(500, 386, "ngược!", 34, (13, 148, 138, 255), stroke=2)
        st.rr(262, gy - 150, 512, gy - 8, 14, (196, 140, 84, 255), OUTLINE, 3)
        st.line([(262, gy - 104), (512, gy - 104)], (150, 96, 56, 255), 7)
        camera_prop(st, 330, gy - 196, t, s=0.70)
        camera_prop(st, 452, gy - 184, t, s=0.62)
        st.person("na", 172, gy, 414, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(360, gy, 428, expr="lo", pose="point_up",
              blink=blink_at(t), look=0.6, t=t)
        st.badge(350, 252, "TRẢ LẠI HẾT ĐƯỜNG CONG!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # xoa anh cuoi: banh tron lai
        k = seg(lt, 3.2, 5.4)
        draw_road(st, t, 0.0, sign)
        kitchen(st, 566, 700, t, s=0.80)
        fog(st, t, n=3, y0=520)
        photo_card(st, 240, 540, t, s=0.94, kind="curve", tilt=-5, deleted=k)
        if k > 0.6:
            st.sparkles(486, gy - 330, t, n=9, rad=120)
            st.check_mark(486, gy - 500, ok=True, s=1.4)
            st.text(486, gy - 580, "TRÒN LẠI!", 42, (13, 148, 138, 255), stroke=2)
        square_scooter(st, 486, gy - 196, t, s=0.88, square=1.0 - k, moving=0.7)
        st.person("na", 168, gy, 406, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        st.bac(318, gy, 408, expr="cuoi", pose="point",
               blink=blink_at(t, 0.3), look=0.8)
        st.tu(584, gy, 380, expr="ngac", pose="cheer",
              blink=blink_at(t), look=-0.8, t=t)
        st.badge(350, 252, "XÓA NGƯỢC — TRẢ TỪNG CONG!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:  # xoa tiep, khuc cua hien lai
        curve = lerp(0.0, 0.72, seg(lt, 0.8, 8.0))
        draw_road(st, t, curve, sign)
        kitchen(st, lerp(500, 584, seg(lt, 0.8, 8.0)), lerp(716, 640, seg(lt, 0.8, 8.0)),
                t, s=0.86, sign="QUÁN VEN ĐÈO")
        fog(st, t, n=4, y0=480)
        for i in range(2):
            kk = seg(lt, 1.2 + i * 2.6, 2.4 + i * 2.6)
            photo_card(st, 196 + i * 168, 520, t, s=0.68, kind="curve",
                       tilt=-6 + i * 9, deleted=kk)
            if 0.1 < kk < 0.95:
                curve_ribbon(st, 196 + i * 168, 560, 430, 700, t + i, reverse=True)
        st.tu(192, gy + bob, 424, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 420, gy, 412, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=0.8)
        camera_prop(st, 420, gy - 258, t, s=0.78, lens_glow=0.4)
        st.badge(350, 252, "XÓA TIẾP — TRẢ KHÚC CUA!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # du khach tiec anh, Na an ui
        draw_road(st, t, 0.78, sign)
        kitchen(st, 584, 632, t, s=0.84, sign="QUÁN VEN ĐÈO")
        fog(st, t, n=4, y0=500)
        photo_card(st, 360, 500, t, s=0.80, kind="curve", tilt=4,
                   deleted=seg(lt, 5.6, 7.0) * 0.85)
        tourist(st, 552, gy, 410, "lo", "hug", t, phase=0.4, look=-0.9,
                squash=1.0 - 0.02 * abs(math.sin(t * 4.6)))
        camera_prop(st, 552, gy - 244, t, s=0.76)
        st.sweat(552, gy - 510, t, n=3)
        st.person("na", 176, gy, 414, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(360, gy, 408, expr="cuoi", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(262, 408, "cảnh thật đẹp hơn ảnh!", 27, tail=(260, 470),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "TIẾC ẢNH ĐẸP QUÁ…", 40, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 15:  # anh cuoi: bep truot ve ven duong, cua cong hoan hao
        k = seg(lt, 2.6, 7.2)
        curve = lerp(0.78, 1.0, k)
        draw_road(st, t, curve, sign)
        kitchen(st, lerp(452, 600, k), lerp(724, 612, k), t, s=lerp(0.94, 0.84, k),
                sign="QUÁN VEN ĐÈO")
        fog(st, t, n=4, y0=480)
        photo_card(st, 218, 540, t, s=0.88, kind="curve", tilt=-6, deleted=k)
        if 0.05 < k < 0.95:
            curve_ribbon(st, 240, 580, 470, 680, t, reverse=True)
        if k > 0.85:
            st.check_mark(470, 470, ok=True, s=1.5)
            st.sparkles(470, 600, t, n=9, rad=150)
        st.person("na", 172, gy, 416, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(368, gy, 414, expr="ngac", pose="cheer",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(350, 252, "BẾP VỀ CHỖ CŨ — CUA CONG LẠI!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # doan om cua muot, vay chao bep
        draw_road(st, t, 1.0, sign)
        kitchen(st, 600, 612, t, s=0.84, sign="QUÁN VEN ĐÈO")
        fog(st, t, n=5, y0=460)
        for i in range(3):
            kk = ((lt * 0.085 + i * 0.30) % 1.15) - 0.07
            x = lerp(-70, 790, clamp(kk))
            y = lerp(838, 468, clamp(kk)) + math.sin(clamp(kk) * math.pi * 2.15 - 0.5) * 118
            lean = -14 * math.cos(clamp(kk) * math.pi * 2.15 - 0.5)
            mini_rider(st, x, y + 58, t + i, kind=("khach2", "khach", "khach2")[i],
                       s=0.80, lean=lean)
        st.tu(188, gy, 426, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.wind_lines(t, n=3, y0=620)
        st.badge(350, 252, "ĐÈO CONG LẠI — QUA CUA THÔI!", 42, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.8)
    elif sn == 17:  # Bap giu tam anh bat mi
        draw_road(st, t, 1.0, sign)
        kitchen(st, 592, 620, t, s=0.82, sign="QUÁN VEN ĐÈO")
        fog(st, t, n=3, y0=520)
        photo_card(st, 448, 478, t, s=0.86, kind="noodle", tilt=5)
        st.person("bap", 552, gy, 414, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.15), look=-0.7,
                  squash=1.0 - 0.025 * abs(math.sin(t * 6.0)))
        camera_prop(st, 552, gy - 256, t, s=0.78, lens_glow=0.5)
        st.person("na", 172, gy, 412, expr="ngac", pose="scratch",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(352, gy, 402, expr="ngac", pose="point",
              blink=blink_at(t), look=0.9, t=t)
        st.bubble(252, 660, "ảnh bát mì của Bắp?", 30, tail=(280, 730),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "GIỮ LẠI MỘT TẤM ĐƯỢC KHÔNG?", 42, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    else:  # 18 mi thang nhu dua, ca nhom cuoi o quan ven deo
        draw_road(st, t, 1.0, sign)
        kitchen(st, 584, 618, t, s=0.84, sign="QUÁN VEN ĐÈO")
        fog(st, t, n=3, y0=540)
        st.rr(330, gy - 382, 560, gy - 356, 10, (150, 96, 56, 255), OUTLINE, 3)
        st.rr(356, gy - 356, 374, gy - 120, 6, (120, 76, 44, 255), OUTLINE, 2)
        st.rr(516, gy - 356, 534, gy - 120, 6, (120, 76, 44, 255), OUTLINE, 2)
        noodle_bowl(st, 445, gy - 382, t, s=1.0, straight=True)
        st.text(445, gy - 660, "MÌ THẲNG NHƯ ĐŨA!", 38, (232, 130, 30, 255), stroke=2)
        st.person("na", 166, gy, 414, expr="tit", pose="cover_mouth",
                  blink=0, look=1.0, squash=laugh_sq())
        st.tu(292, gy, 418, expr="tit", pose="cheer",
              blink=0, look=0.8, squash=laugh_sq(2), t=t)
        st.person("bap", 584, gy, 406, expr="tit", pose="eat",
                  blink=0, look=-0.8, squash=laugh_sq(4))
        st.sparkles(445, 540, t, n=8, rad=140)
        st.badge(350, 252, "KHÔNG AI MẤT ĐƯỜNG CONG CẢ!", 42, (150, 110, 230, 255),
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
    if sc["scene"] in (7, 10):  # may rung theo phanh / banh vuong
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
    txt = "XE14 • ĐOÀN PHƯỢT MẤT KHÚC CUA"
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

    def shutter(t0, gain=0.24, pan=0.3):
        """May anh tach tach: hai click kim loai + flash zap."""
        for dt in (0.0, 0.14):
            add(noise(0.05, gain, lp=3, decay=0.03), t0 + dt, pan=pan)
            add(tone(3100, 2400, 0.09, gain * 0.7, "sine", decay=0.05), t0 + dt, pan=pan)
        add(tone(5200, 2600, 0.22, gain * 0.35, "sine", decay=0.12), t0 + 0.02, pan=pan)

    def suck(t0, dur=1.6, gain=0.18, reverse=False):
        """Duong cong bi hut vao ong kinh / tra lai: whoosh + glide."""
        add(noise(dur, gain, sweep=(60, 4) if not reverse else (4, 60)), t0)
        f0, f1 = (880, 220) if not reverse else (220, 880)
        add(tone(f0, f1, dur, gain * 0.8, "sine", decay=dur * 0.7), t0)

    def clop(t0, dur=6.0, gain=0.22):
        """Banh vuong keu cop cop: thud tram theo nhip."""
        i = 0
        while i * 0.49 < dur:
            add(tone(118, 72, 0.16, gain, "sine", decay=0.09), t0 + i * 0.49,
                pan=0.25 if i % 2 else -0.25)
            add(noise(0.07, gain * 0.7, sweep=(30, 80), decay=0.04), t0 + i * 0.49)
            i += 1

    def brake(t0, dur=1.4, gain=0.16):
        add(tone(2400, 900, dur, gain, "sine", decay=dur * 0.6), t0)
        add(noise(dur, gain * 0.6, sweep=(8, 30)), t0)

    def cluck(t0, gain=0.14, count=5):
        for i in range(count):
            f = 720 + (i % 3) * 140
            add(tone(f, f * 0.62, 0.13, gain, "square", decay=0.08),
                t0 + i * 0.34, pan=0.2 if i % 2 else -0.2)

    def delete_pop(t0, gain=0.18):
        add(tone(660, 330, 0.16, gain, "sine", decay=0.10), t0)
        add(noise(0.06, gain * 0.8, lp=4, decay=0.04), t0 + 0.05)

    # nhac nen ke thua xe14: NHAC-014 hanh trinh phuot nhe deo Suong (loop)
    music = []
    p = _asset("assets/nhac/NHAC-014*xe14.wav")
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
    # SFX ke thua xe14 + sting may anh lay duong cong
    for pat, t0, g in (("assets/sfx/SFX-053*xe14.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-054*xe14.wav", 23.3, 0.85),
                       ("assets/sfx/SFX-055*xe14.wav", 73.3, 0.9),
                       ("assets/sfx/SFX-056*xe14.wav", 155.3, 0.9),
                       ("assets/nhac-chuyen/NCH-010*.wav", 24.6, 0.55)):
        p = _asset(pat)
        if p:
            add(_read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    shutter(0.65, 0.26)                                   # 1 chup, cua thang
    suck(0.8, 1.7, 0.20)
    wind(0.4, 2.4, 0.10)
    shutter(3.6, 0.18); suck(4.2, 2.2, 0.15)              # 2 luat dan hien
    wind(3.4, 9.0, 0.11)
    arp(6.0, [659, 784, 988], gain=0.10)
    wind(13.4, 9.0, 0.14)                                 # 3 gio deo
    ting(16.4, 0.10, 2093); ting(20.4, 0.09, 1760)
    shutter(23.6, 0.22); suck(24.0, 2.6, 0.19)            # 4 luat may anh
    shutter(28.4, 0.16); suck(28.8, 2.0, 0.14)
    steps(33.6, 3.6, rate=5.4)                            # 5 Tu chay ngan
    shutter(38.1, 0.26); suck(38.4, 2.2, 0.20)
    bip(41.6, 0.12)
    engine(43.6, 8.6, 0.20)                               # 6 doan thang bang
    wind(43.6, 9.0, 0.12)
    horn(49.6, 0.12, pan=0.4, dur=0.3)
    engine(53.5, 5.2, 0.26, rev=True)                     # 7 Bap phong
    brake(58.2, 1.5, 0.17)
    stomach(60.4, 2.2, 0.14)
    cluck(63.8, 0.15, count=7)                            # 8 chuong ga
    wind(63.6, 9.0, 0.11)
    ting(68.4, 0.10, 1568)
    shutter(76.3, 0.27); suck(76.6, 2.4, 0.21)            # 9 banh vuong
    clop(78.6, 4.0, 0.20)
    clop(83.4, 8.2, 0.24)                                 # 10 cop cop ca doan
    engine(83.6, 8.0, 0.13)
    arp(88.6, [523, 659, 784], gain=0.10)
    shutter(92.6, 0.14); shutter(94.6, 0.14)              # 11 gom may anh
    arp(97.6, [784, 659, 523], gain=0.11)
    delete_pop(104.1, 0.20); suck(104.4, 2.0, 0.15, reverse=True)  # 12 banh tron
    arp(106.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    horn(108.4, 0.12, pan=-0.4, dur=0.3)
    delete_pop(111.1, 0.18); suck(111.4, 2.2, 0.15, reverse=True)  # 13 tra cua
    delete_pop(113.7, 0.18); suck(114.0, 2.2, 0.15, reverse=True)
    arp(116.6, [659, 784, 988], gain=0.11)
    wind(119.4, 8.0, 0.10)                                # 14 tiec anh
    ting(124.4, 0.09, 1760)
    delete_pop(130.5, 0.20); suck(130.8, 2.8, 0.17, reverse=True)  # 15 anh cuoi
    arp(134.2, [523, 659, 784, 1047], gap=0.11, gain=0.13)
    engine(137.5, 8.2, 0.21)                              # 16 om cua
    wind(137.6, 8.0, 0.12)
    horn(142.6, 0.12, pan=0.4, dur=0.3); horn(143.4, 0.12, pan=-0.4, dur=0.3)
    shutter(149.6, 0.15)                                  # 17 anh bat mi
    ting(152.4, 0.11, 2093)
    arp(155.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)  # 18 chot mi thang
    stomach(158.4, 2.4, 0.13)
    ting(161.4, 0.14, 2093)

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
    draw_road(st, 1.6, 0.0)
    kitchen(st, 452, 724, 1.6, s=0.94)
    fog(st, 1.6, n=4, y0=500)
    curve_ribbon(st, 430, 650, 566, 800, 1.6)
    st.tu(196, 1064, 478, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 452, 1064, 414, expr="ngac", pose="point_l", blink=0, look=-0.8)
    tourist(st, 584, 1064, 388, "cuoi", "hold", 1.6, phase=0.4, look=-0.8)
    camera_prop(st, 584, 1064 - 244, 1.6, s=0.80, flash=0.38, lens_glow=1.0)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ĐOÀN PHƯỢT", (255, 214, 64)),
                                    ("MẤT KHÚC CUA!", (255, 255, 255)),
                                    ("BẾP NẰM GIỮA ĐƯỜNG?!", (140, 220, 255)))):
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
    d.text((66, 458), "XE14", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MÁY ẢNH LẤY MẤT ĐƯỜNG CONG!"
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
    src = os.path.join(ROOT, "seo", "XE14.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE14"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE14.mp4", "srt": "XE14.srt",
                    "thumbnail": "XE14.jpg", "seo_json": "XE14-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE14.json",
                    "engine": "engine/render_xe14.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 87, 96, 105, 114, 123,
             132, 141, 150, 159]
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
