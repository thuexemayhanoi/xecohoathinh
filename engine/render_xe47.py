"""Render tron tap XE47 "Ho chieu cho banh truoc" (160s, 18 canh, kich-ban/XE47.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE36).
Cua khau ti hon: banh truoc qua vach bien, banh sau bi thanh chan giu; anh van lop
khong trung (lop moi), Na lan banh qua khay muc in van lop chup lai, dong dau qua
bien, can bo chi xe tren mu Tu hoi giay to, hop banh duoc dong dau da kiem tra.
Camera zoom/pan that tung canh, phu de dot + SRT.
Am thanh: nhac nen NHAC-047 (assets/nhac, loop crossfade) + SFX synth (numpy)
+ SFX/NCH ke thua xe47. GIONG THOAI: HOLD cho TTS tieng Viet (mux sau,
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
from tu import draw_tu, draw_scooter, paste_rotated, OUTLINE
import chars
from chars import draw_person, draw_cake_box, draw_scissors, draw_magnifier
from render_xe01 import clamp, lerp, ease, seg, track

# Can bo cua khau ti hon: dong phuc xanh navy (mu/kinh/huy hieu ve de len sau)
chars.DESIGNS["canbo"] = dict(top=(38, 62, 120, 255), top_sh=(28, 46, 92, 255),
                              pants=(34, 44, 78, 255), shoe=(30, 30, 38, 255),
                              hair="grey", chubby=1.08,
                              skin=(255, 206, 170, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE47.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Cán bộ cửa khẩu": (110, 200, 235)}


def D(v):
    return v * S


# ---------------------------------------------------------------- cache sprite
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
}


def rider_sprite(kind, h, expr="cuoi", pose="grip", blink=0, look=0.0, wheel=0.6):
    hb = int(round(h / 10.0) * 10)
    key = ("rider", kind, hb, expr, pose, blink, r2(look, 0.25),
           round(wheel % (2 * math.pi), 1))

    def make():
        hd = int(hb * S)
        hl, hr = POSES[pose]
        if kind == "tu":
            p_img, pa = draw_tu(hd, expr=expr, cap="on", wheel_angle=0.6,
                                hand_l=hl, hand_r=hr, blink=float(blink),
                                look_dx=look)
        else:
            p_img, pa = draw_person(kind, hd, expr=expr, hand_l=hl, hand_r=hr,
                                    blink=float(blink), look_dx=look)
        length = int(hb * 1.02 * S)
        sc_img, sa = draw_scooter(length, wheel_angle=wheel)
        cw = int(length * 1.42)
        chh = int(hd * 1.66)
        img = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        ground = (cw // 2, chh - 4)
        img.alpha_composite(p_img, (int(ground[0] - length * 0.06 - pa["ground"][0]),
                                    int(ground[1] - hb * 0.17 * S - pa["ground"][1])))
        img.alpha_composite(sc_img, (int(ground[0] - sa[0]),
                                     int(ground[1] - sa[1])))
        return img, ground
    return cached(key, make)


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


# ---------------------------------------------------------------- boi canh cua khau
def _bg(scroll=0):
    """Nen 540x960 cua khau ti hon. scroll px thiet ke (cay/nha ti hon cuon)."""
    scroll_q = int(scroll // 10 * 10)
    key = ("bg47", scroll_q)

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

        # troi + mat troi
        for i in range(10):
            k = i / 9
            col = (int(lerp(118, 208, k)), int(lerp(198, 242, k)),
                   int(lerp(248, 252, k)))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        el(578, 40, 678, 140, (255, 224, 92, 255), OUTLINE, 4)
        el(596, 58, 660, 122, (255, 240, 160, 255))
        # doi xa hai ben: ben nay vang am, ben kia xanh mint (khac nuoc)
        d.polygon([(X(-20), X(640)), (X(150), X(470)), (X(330), X(600)),
                   (X(452), X(520)), (X(452), X(940)), (X(-20), X(940))],
                  fill=(250, 214, 140, 255))
        d.polygon([(X(452), X(520)), (X(580), X(450)), (X(740), X(590)),
                   (X(740), X(940)), (X(452), X(940))],
                  fill=(150, 226, 186, 255))
        # nha ti hon + cay cuon theo scroll
        for i in range(-1, 6):
            x0 = -((scroll_q) % 180) + i * 180
            idx = scroll_q // 180 + i
            if idx % 2 == 0:  # nha ti hon
                top = 700 + (idx % 3) * 26
                col = [(250, 205, 120), (170, 228, 200), (245, 190, 190)][idx % 3]
                rr(x0 + 18, top, x0 + 118, 940, 8, col + (255,), OUTLINE, 3)
                d.polygon([(X(x0 + 6), X(top + 4)), (X(x0 + 68), X(top - 56)),
                           (X(x0 + 130), X(top + 4))],
                          fill=(176, 84, 62, 255), outline=OUTLINE)
                rr(x0 + 48, top + 62, x0 + 88, 940, 6, (120, 78, 52, 255), OUTLINE, 3)
                rr(x0 + 28, top + 22, x0 + 58, top + 52, 5, (190, 235, 245, 255), OUTLINE, 3)
                rr(x0 + 80, top + 22, x0 + 110, top + 52, 5, (190, 235, 245, 255), OUTLINE, 3)
            else:  # cay ti hon
                rr(x0 + 62, 800, x0 + 82, 940, 7, (120, 78, 52, 255), OUTLINE, 3)
                for (cx, cy, r) in [(72, 730, 62), (34, 778, 42), (112, 778, 42)]:
                    el(x0 + cx - r, cy - r * 0.8, x0 + cx + r, cy + r * 0.8,
                       (72, 178, 96, 255), OUTLINE, 3)
                for j in range(4):
                    fx, fy = x0 + 30 + (j * 37) % 90, 700 + (j * 29) % 80
                    el(fx - 7, fy - 7, fx + 7, fy + 7, (255, 150, 180, 255), OUTLINE, 2)
        # cong cua khau: 2 tru + bien
        for px in (86, 634):
            rr(px - 26, 356, px + 26, 940, 12, (240, 236, 224, 255), OUTLINE, 4)
            rr(px - 34, 880, px + 34, 940, 8, (38, 62, 120, 255), OUTLINE, 3)
            el(px - 20, 322, px + 20, 362, (255, 198, 26, 255), OUTLINE, 3)
        rr(56, 258, 664, 356, 20, (38, 62, 120, 255), (255, 255, 255, 255), 5)
        rr(74, 274, 646, 340, 14, (255, 240, 205, 255))
        txt(360, 308, "CỬA KHẨU TÍ HON", 46, (38, 62, 120, 255))
        # bot kiem tra nho hai ben cong
        for bx, lab in [(150, "KIỂM TRA"), (570, "HỘ CHIẾU")]:
            rr(bx - 78, 762, bx + 78, 940, 10, (255, 252, 244, 255), OUTLINE, 4)
            d.polygon([(X(bx - 92), X(766)), (X(bx), X(700)), (X(bx + 92), X(766))],
                      fill=(232, 64, 64, 255), outline=OUTLINE)
            rr(bx - 52, 792, bx + 52, 866, 8, (190, 235, 245, 255), OUTLINE, 3)
            d.line([(X(bx), X(792)), (X(bx), X(866))], fill=OUTLINE,
                   width=max(1, int(3 * S)))
            rr(bx - 66, 880, bx + 66, 922, 8, (13, 148, 138, 255), OUTLINE, 3)
            txt(bx, 902, lab, 27)
        # duong + via he
        d.rectangle([0, X(940), W, X(986)], fill=(210, 200, 182))
        d.rectangle([0, X(986), W, H], fill=(96, 102, 116))
        d.rectangle([X(452), X(986), W, H], fill=(84, 118, 108))  # ben kia khac mau
        for i in range(7):
            x = -((scroll_q * 1.6) % 150) + i * 150
            rr(x, 1106, x + 84, 1124, 8, (255, 240, 190, 255))
        for i in range(16):  # hoa co ven duong
            fx = (i * 173 + 40) % 720
            fy = 952 + (i * 37) % 26
            el(fx - 6, fy - 6, fx + 6, fy + 6,
               [(255, 150, 180), (255, 214, 64), (255, 255, 255)][i % 3] + (255,))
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

    def rider(self, kind, gx, gy, h, expr="cuoi", pose="grip", blink=0,
              look=0.0, wheel=0.6, shadow=True):
        if shadow:
            self.shadow(gx, gy, h * 1.05)
        img, a = rider_sprite(kind, h, expr, pose, blink, look, wheel)
        self.paste(img, a, gx, gy)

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

    def canbo(self, gx, gy, h=280, expr="cuoi", pose="point", blink=0,
              look=0.0, squash=1.0, podium=False, glass_push=0.0, shake=0.0):
        """Can bo ti hon: dong phuc navy + mu kepi + kinh + huy hieu, dung tren buc."""
        if podium:
            self.rr(gx - h * 0.42, gy - 54, gx + h * 0.42, gy, 10,
                    (146, 84, 52, 255), OUTLINE, 4)
            self.rr(gx - h * 0.42, gy - 54, gx + h * 0.42, gy - 34, 8,
                    (232, 64, 64, 255), OUTLINE, 3)
            gy = gy - 54
        self.shadow(gx, gy + (54 if podium else 0), h * 0.6)
        gx = gx + shake
        self.person("canbo", gx, gy, h, expr, pose, blink, look, squash=squash)
        # ao so mi trang + ca vat do + cau vai vang + huy hieu
        top = gy - h * 0.605
        self.poly([(gx - h * 0.075, top), (gx + h * 0.075, top),
                   (gx, gy - h * 0.40)], (255, 255, 255, 255), outline=None)
        self.poly([(gx - h * 0.028, top + h * 0.02), (gx + h * 0.028, top + h * 0.02),
                   (gx + h * 0.02, gy - h * 0.42), (gx, gy - h * 0.385),
                   (gx - h * 0.02, gy - h * 0.42)], (232, 64, 64, 255), outline=None)
        for sgn in (-1, 1):
            self.rr(gx + sgn * h * 0.20 - h * 0.055, top - h * 0.015,
                    gx + sgn * h * 0.20 + h * 0.055, top + h * 0.03, 6,
                    (255, 198, 26, 255), OUTLINE, 2)
        self.star(gx + h * 0.13, gy - h * 0.50, h * 0.045, (255, 214, 64, 255))
        # kinh day len xuong
        ey = gy - h * 0.815 + glass_push * h * 0.02
        for sgn in (-1, 1):
            ex = gx + sgn * h * 0.105
            self.el(ex - h * 0.082, ey - h * 0.082, ex + h * 0.082, ey + h * 0.082,
                    (190, 235, 245, 60), OUTLINE, 3)
        self.line([(gx - h * 0.025, ey), (gx + h * 0.025, ey)], OUTLINE, 4)
        # ria mep nho
        self.arc(gx - h * 0.07, gy - h * 0.745, gx + h * 0.07, gy - h * 0.665,
                 25, 155, (70, 66, 78, 255), max(3, int(h * 0.022)))
        # mu kepi navy vien vang + huy hieu sao
        hy = gy - h * 0.985
        self.rr(gx - h * 0.27, hy - h * 0.10, gx + h * 0.27, hy + h * 0.045,
                h * 0.06, (38, 62, 120, 255), OUTLINE, 4)
        self.rr(gx - h * 0.27, hy + h * 0.005, gx + h * 0.27, hy + h * 0.045,
                6, (255, 198, 26, 255), outline=None)
        self.el(gx - h * 0.30, hy + h * 0.03, gx + h * 0.30, hy + h * 0.105,
                (24, 36, 72, 255), OUTLINE, 3)
        self.star(gx, hy - h * 0.045, h * 0.052, (255, 214, 64, 255))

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

    def exhaust(self, gx, gy, t, n=4, big=1.0):
        for i in range(n):
            k = ((t * 2.2 + i / n) % 1.0)
            x = gx - 30 - k * 90 * big
            y = gy - 26 - k * 44
            r = (10 + k * 26) * big
            self.el(x - r, y - r * 0.75, x + r, y + r * 0.75,
                    (235, 240, 245, int(170 * (1 - k))))

    def speed_lines(self, t, n=9, alpha=150):
        for i in range(n):
            y = 360 + (i * 83) % 560
            x = 760 - ((t * 620 + i * 197) % 900)
            ln = 90 + (i * 37) % 90
            self.line([(x, y), (x + ln, y)], (255, 255, 255, alpha), 6)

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

    # ---- vach bien + thanh chan + co
    def border_line(self, x, t, y0=430, y1=1130, labels=True):
        glow = 0.5 + 0.5 * math.sin(t * 5)
        self.line([(x, y0), (x, y1)], (255, 230, 145, 255), 17)
        for i in range(14):
            yy = y0 + i * (y1 - y0) / 14
            if (i + int(t * 3)) % 2 == 0:
                self.line([(x, yy), (x, yy + (y1 - y0) / 14 * 0.72)],
                          (255, 240, 160, 255), 9)
        if labels:
            self.badge(x - 92, y0 + 6, "BÊN NÀY", 25, (232, 130, 30, 255))
            self.badge(x + 92, y0 + 6, "BÊN KIA", 25, (13, 148, 138, 255))

    def barrier(self, px, gy, lift=0.0, length=330, flip=1):
        """Thanh chan soc do trang: lift 0=ha ngang chan, 1=nang dung."""
        self.rr(px - 30, gy - 150, px + 30, gy, 10, (240, 236, 224, 255), OUTLINE, 4)
        self.rr(px - 30, gy - 150, px + 30, gy - 104, 8, (232, 64, 64, 255), OUTLINE, 3)
        self.el(px - 15, gy - 138, px + 15, gy - 108, (255, 214, 64, 255), OUTLINE, 3)
        ang = lerp(0.10, 1.42, ease(clamp(lift), "io"))  # rad tren phuong ngang
        tip = (px + flip * math.cos(ang) * length, gy - 128 - math.sin(ang) * length)
        base = (px, gy - 128)
        # ve tung doan soc doc theo thanh
        for i in range(7):
            k0, k1 = i / 7, (i + 1) / 7
            p0 = (lerp(base[0], tip[0], k0), lerp(base[1], tip[1], k0))
            p1 = (lerp(base[0], tip[0], k1), lerp(base[1], tip[1], k1))
            col = (232, 64, 64, 255) if i % 2 == 0 else (255, 252, 244, 255)
            self.line([p0, p1], OUTLINE, 30)
            self.line([p0, p1], col, 22)
        self.el(px - 17, gy - 145, px + 17, gy - 111, (38, 42, 54, 255), OUTLINE, 3)
        return tip

    def flag(self, x, y, t, col, flip=1, s=1.0):
        self.line([(x, y), (x, y - 120 * s)], OUTLINE, 6)
        wav = math.sin(t * 6 + x * 0.05) * 9 * s
        self.poly([(x, y - 120 * s), (x + flip * 84 * s, y - 104 * s + wav),
                   (x, y - 78 * s)], col)
        self.star(x + flip * 30 * s, y - 102 * s + wav * 0.4, 13 * s,
                  (255, 255, 255, 255))

    # ---- banh xe nhan vat + van lop
    def tread_marks(self, cx, cy, r, style="new", angle=0.0, col=(240, 244, 248, 255)):
        """Ranh lop quanh banh: new=sau ro chu V, old=mon bong gan nhu tron."""
        n = 12
        for i in range(n):
            a = angle + i * 2 * math.pi / n
            if style == "old":
                if i % 3 == 2:
                    continue
                x1, y1 = cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86
                x2, y2 = cx + math.cos(a) * r * 0.97, cy + math.sin(a) * r * 0.97
                self.line([(x1, y1), (x2, y2)], (150, 158, 172, 255), max(3, int(r * 0.045)))
            else:
                # chu V sau: hai net cheo gap o giua
                mx, my = cx + math.cos(a) * r * 0.845, cy + math.sin(a) * r * 0.845
                for da in (-0.30, 0.30):
                    x2 = cx + math.cos(a + da) * r * 0.965
                    y2 = cy + math.sin(a + da) * r * 0.965
                    self.line([(mx, my), (x2, y2)], col, max(3, int(r * 0.052)))

    def wheel_big(self, cx, cy, r, style="new", angle=0.0, expr="cuoi",
                  ink=False, label=None):
        self.shadow(cx, cy + r, r * 1.7)
        tire = (24, 26, 34, 255) if ink else (36, 38, 46, 255)
        self.el(cx - r, cy - r, cx + r, cy + r, tire, OUTLINE, 5)
        self.el(cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72,
                (52, 56, 68, 255), outline=None)
        self.tread_marks(cx, cy, r, style, angle,
                         (30, 30, 40, 255) if ink else (240, 244, 248, 255))
        if style == "old":  # bong loang anh sang lop cu
            self.arc(cx - r * 0.88, cy - r * 0.88, cx + r * 0.88, cy + r * 0.88,
                     190, 300, (255, 255, 255, 190), max(5, int(r * 0.09)))
        self.el(cx - r * 0.46, cy - r * 0.46, cx + r * 0.46, cy + r * 0.46,
                (255, 240, 205, 255), OUTLINE, 4)
        for i in range(3):  # nan hoa quay
            a = angle + i * math.pi / 3
            self.line([(cx - math.cos(a) * r * 0.42, cy - math.sin(a) * r * 0.42),
                       (cx + math.cos(a) * r * 0.42, cy + math.sin(a) * r * 0.42)],
                      (190, 198, 212, 255), max(4, int(r * 0.07)))
        # mat banh xe
        for sgn in (-1, 1):
            ex, ey = cx + sgn * r * 0.17, cy - r * 0.10
            if expr == "tit":
                self.arc(ex - r * 0.09, ey - r * 0.07, ex + r * 0.09, ey + r * 0.09,
                         200, 340, OUTLINE, max(3, int(r * 0.045)))
            else:
                self.el(ex - r * 0.085, ey - r * 0.105, ex + r * 0.085, ey + r * 0.105,
                        (255, 255, 255, 255), OUTLINE, 3)
                self.el(ex - r * 0.04, ey - r * 0.045, ex + r * 0.04, ey + r * 0.045,
                        (30, 32, 42, 255))
                self.el(ex - r * 0.015, ey - r * 0.04, ex + r * 0.025, ey,
                        (255, 255, 255, 255))
            brow_y = ey - r * (0.24 if expr == "ngac" else 0.19)
            self.line([(ex - r * 0.10, brow_y), (ex, brow_y - r * 0.035),
                       (ex + r * 0.10, brow_y)], OUTLINE, max(3, int(r * 0.045)))
        for sgn in (-1, 1):
            self.el(cx + sgn * r * 0.30 - r * 0.08, cy + r * 0.06,
                    cx + sgn * r * 0.30 + r * 0.08, cy + r * 0.16,
                    (255, 150, 140, 170))
        if expr == "ngac":
            self.el(cx - r * 0.09, cy + r * 0.10, cx + r * 0.09, cy + r * 0.30,
                    (140, 52, 48, 255), OUTLINE, 3)
        elif expr == "lo":
            pts = [(cx - r * 0.14 + i * r * 0.047,
                    cy + r * 0.22 + (r * 0.03 if i % 2 else -r * 0.03))
                   for i in range(7)]
            self.line(pts, OUTLINE, max(3, int(r * 0.045)))
        else:
            self.arc(cx - r * 0.16, cy + r * 0.02, cx + r * 0.16, cy + r * 0.30,
                     15, 165, OUTLINE, max(3, int(r * 0.05)))
        self.el(cx - r * 0.07, cy - r * 0.07, cx + r * 0.07, cy + r * 0.07,
                (255, 198, 26, 255), OUTLINE, 3)
        if label:
            self.badge(cx, cy - r - 34, label, 27,
                       (13, 148, 138, 255) if "TRƯỚC" in label else (232, 64, 64, 255))

    def tread_photo(self, cx, cy, w, style="new", prog=1.0):
        """Anh chan dung van lop trong khung: banh + ranh ro tung duong."""
        h = w * 1.06
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
                (255, 255, 255, 255), OUTLINE, 4)
        self.rr(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 34,
                8, (210, 238, 248, 255), outline=None)
        r = w * 0.34
        wy = cy - h * 0.04
        self.el(cx - r, wy - r, cx + r, wy + r, (36, 38, 46, 255), OUTLINE, 4)
        self.tread_marks(cx, wy, r, style, 0.4)
        self.el(cx - r * 0.42, wy - r * 0.42, cx + r * 0.42, wy + r * 0.42,
                (255, 240, 205, 255), OUTLINE, 3)
        self.el(cx - r * 0.12, wy - r * 0.12, cx + r * 0.12, wy + r * 0.12,
                (255, 198, 26, 255), OUTLINE, 3)
        if style == "old":
            self.arc(cx - r * 0.9, wy - r * 0.9, cx + r * 0.9, wy + r * 0.9,
                     190, 305, (255, 255, 255, 210), max(4, int(w * 0.035)))
        self.text(cx, cy + h / 2 - 17, "ẢNH VÂN LỐP", max(15, int(w * 0.085)),
                  (90, 60, 30, 255))

    def passport(self, cx, cy, w, style="new", stamp=0.0, stamp_txt="ĐÃ QUA",
                 label="HỘ CHIẾU BÁNH XE", tilt=0.0, photo_prog=1.0):
        """Ho chieu mo: trang trai anh van lop, trang phai dong ke + dau do."""
        h = w * 0.78
        # bia xanh navy lo ra quanh trang
        self.rr(cx - w / 2 - 14, cy - h / 2 - 12, cx + w / 2 + 14, cy + h / 2 + 14,
                22, (28, 46, 92, 255), OUTLINE, 5)
        self.rr(cx - w / 2, cy - h / 2, cx, cy + h / 2, 14,
                (255, 252, 240, 255), OUTLINE, 3)
        self.rr(cx, cy - h / 2, cx + w / 2, cy + h / 2, 14,
                (255, 246, 224, 255), OUTLINE, 3)
        self.line([(cx, cy - h / 2), (cx, cy + h / 2)], (200, 188, 164, 255), 5)
        self.text(cx, cy - h / 2 - 34, label, max(20, int(w * 0.072)),
                  (255, 240, 205, 255), stroke=3)
        if photo_prog > 0.03:
            pw = w * 0.36 * (0.6 + 0.4 * ease(clamp(photo_prog), "back"))
            self.tread_photo(cx - w * 0.25, cy - h * 0.06, pw, style)
        # dong thong tin trang phai
        for i in range(4):
            yy = cy - h * 0.34 + i * h * 0.17
            self.line([(cx + w * 0.07, yy), (cx + w * (0.40 - (i % 2) * 0.10), yy)],
                      (150, 160, 175, 255), 6)
        self.star(cx + w * 0.25, cy - h * 0.40, w * 0.045, (255, 198, 26, 255))
        if stamp > 0.02:
            sc = 1.6 - 0.6 * ease(clamp(stamp), "back")
            r = w * 0.20 * sc
            sx, sy = cx + w * 0.25, cy + h * 0.22
            self.el(sx - r, sy - r * 0.72, sx + r, sy + r * 0.72,
                    (252, 212, 212, 255), (232, 64, 64, 255), 6)
            self.el(sx - r * 0.86, sy - r * 0.58, sx + r * 0.86, sy + r * 0.58,
                    None, (232, 64, 64, 255), 3)
            self.text(sx, sy, stamp_txt, max(16, int(w * 0.062 * sc)),
                      (232, 64, 64, 255))

    def stamp_tool(self, cx, cy, s=1.0, press=0.0):
        """Con dau: tay cam go + de do, press 0..1 dap xuong."""
        dy = press * 46 * s
        self.rr(cx - 62 * s, cy + dy, cx + 62 * s, cy + 34 * s + dy, 10 * s,
                (38, 42, 54, 255), OUTLINE, 4)
        self.rr(cx - 62 * s, cy + 26 * s + dy, cx + 62 * s, cy + 40 * s + dy, 6 * s,
                (232, 64, 64, 255), outline=None)
        self.rr(cx - 20 * s, cy - 58 * s + dy, cx + 20 * s, cy + 4 * s + dy, 10 * s,
                (146, 84, 52, 255), OUTLINE, 4)
        self.el(cx - 34 * s, cy - 104 * s + dy, cx + 34 * s, cy - 44 * s + dy,
                (196, 142, 92, 255), OUTLINE, 4)
        self.star(cx, cy - 74 * s + dy, 16 * s, (232, 64, 64, 255))

    def ink_tray(self, cx, cy, w, t, glow=0.0, label=True):
        h = w * 0.30
        if glow > 0:
            self.el(cx - w * 0.62, cy - h * 0.95, cx + w * 0.62, cy + h * 0.95,
                    (255, 238, 175, 255))
        self.shadow(cx, cy + h * 0.42, w * 1.05)
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.42,
                (38, 62, 120, 255), OUTLINE, 5)
        self.el(cx - w * 0.44, cy - h * 0.40, cx + w * 0.44, cy + h * 0.34,
                (18, 20, 30, 255), OUTLINE, 3)
        for i in range(3):  # gon muc
            k = (t * 0.9 + i / 3) % 1.0
            rw = w * (0.10 + 0.30 * k)
            self.arc(cx - rw, cy - h * 0.30 * (0.4 + k), cx + rw,
                     cy + h * 0.26 * (0.4 + k), 15, 165,
                     (140, 180, 235, int(200 * (1 - k))), 4)
        self.arc(cx - w * 0.36, cy - h * 0.36, cx - w * 0.05, cy + h * 0.10,
                 190, 300, (255, 255, 255, 200), 6)
        if label:
            self.badge(cx, cy + h / 2 + 30, "KHAY MỰC ĐÓNG DẤU", 24, (38, 62, 120, 255))

    def tread_print(self, cx, cy, w, prog=1.0, rows=7):
        """To giay trang in van lop den ro tung ranh, hien dan theo prog."""
        h = w * 1.18
        self.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
                10, (30, 34, 48, 70))
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 10,
                (255, 255, 255, 255), OUTLINE, 4)
        shown = prog * rows
        for i in range(rows):
            if i >= shown:
                break
            k = clamp(shown - i)
            yy = cy - h * 0.40 + i * (h * 0.80 / max(1, rows - 1))
            ww = w * 0.30 * k
            # vet chu V cua van lop
            self.line([(cx - ww, yy - h * 0.045), (cx, yy + h * 0.02),
                       (cx + ww, yy - h * 0.045)], (24, 26, 34, 255),
                      max(5, int(w * 0.055)))
            self.line([(cx - ww * 0.72, yy + h * 0.035), (cx, yy + h * 0.085),
                       (cx + ww * 0.72, yy + h * 0.035)], (24, 26, 34, 200),
                      max(4, int(w * 0.04)))

    def desk(self, cx, gy, w=430):
        self.shadow(cx, gy, w * 1.02)
        self.rr(cx - w / 2, gy - 128, cx + w / 2, gy - 84, 12,
                (170, 116, 76, 255), OUTLINE, 4)
        for sgn in (-1, 1):
            self.rr(cx + sgn * w * 0.40 - 16, gy - 88, cx + sgn * w * 0.40 + 16, gy,
                    7, (146, 84, 52, 255), OUTLINE, 3)
        self.rr(cx - w / 2 + 18, gy - 84, cx + w / 2 - 18, gy - 40, 8,
                (196, 142, 92, 255), outline=None)

    def scooter(self, gx, gy, length=470, wheel=0.6, tilt=0.0, shadow=True):
        img, a = cached(("scooter47", int(length), round(wheel % 6.28, 1)),
                        lambda: draw_scooter(int(length * S), wheel_angle=wheel))
        if shadow:
            self.shadow(gx, gy, length * 0.92)
        if abs(tilt) < 0.2:
            self.paste(img, a, gx, gy)
        else:
            paste_rotated(self.img, img, a, (D(gx), D(gy)), tilt)
        # vi tri 2 banh (thiet ke): rear/front cach tam ~0.33*length
        return (gx - length * 0.33, gy), (gx + length * 0.33, gy)

    def cake_box(self, cx, cy, w=190, stamp=0.0):
        img = cached(("cakebox", int(w)), lambda: draw_cake_box(int(w * S)))
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))
        if stamp > 0.02:
            sc = 1.6 - 0.6 * ease(clamp(stamp), "back")
            r = w * 0.34 * sc
            self.el(cx - r, cy - r * 0.52, cx + r, cy + r * 0.52,
                    (252, 212, 212, 255), (232, 64, 64, 255), 5)
            self.text(cx, cy, "ĐÃ KIỂM TRA", max(14, int(w * 0.086 * sc)),
                      (232, 64, 64, 255))

    def cake_slice(self, cx, cy, s, bite=0.0):
        self.poly([(cx - s, cy + s * 0.7), (cx + s, cy + s * 0.7),
                   (cx + s, cy - s * 0.7), (cx - s, cy - s * 0.05)],
                  (255, 240, 205, 255))
        self.line([(cx - s, cy + s * 0.25), (cx + s, cy - s * 0.3)],
                  (255, 150, 180, 255), int(s * 0.24))
        if bite < 0.5:
            self.el(cx + s * 0.45, cy - s * 1.05, cx + s * 0.95, cy - s * 0.55,
                    (232, 64, 64, 255), OUTLINE, 3)
        else:  # vet can
            self.el(cx + s * 0.55, cy - s * 0.95, cx + s * 1.25, cy - s * 0.25,
                    (255, 252, 244, 255), outline=None)

    def magnifier(self, cx, cy, w=170):
        img = cached(("mag", int(w)), lambda: draw_magnifier(int(w * S)))
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height * 0.68)))

    def scissors(self, cx, cy, w=120, open_k=0.5):
        img = draw_scissors(int(w * S), open_k=open_k)
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))

    def lightbulb(self, cx, cy, t, s=1.0):
        pulse = 1 + 0.08 * math.sin(t * 7)
        self.el(cx - 44 * s * pulse, cy - 52 * s * pulse, cx + 44 * s * pulse,
                cy + 36 * s * pulse, (255, 240, 170, 255), OUTLINE, 4)
        self.rr(cx - 18 * s, cy + 30 * s, cx + 18 * s, cy + 58 * s, 7 * s,
                (150, 160, 175, 255), OUTLINE, 3)
        self.line([(cx - 14 * s, cy + 6 * s), (cx, cy - 22 * s), (cx + 14 * s, cy + 6 * s)],
                  (232, 150, 20, 255), 5)
        for i in range(8):
            a = i * math.pi / 4 + t * 1.2
            x1, y1 = cx + math.cos(a) * 58 * s, cy - 8 * s + math.sin(a) * 58 * s
            x2, y2 = cx + math.cos(a) * 78 * s, cy - 8 * s + math.sin(a) * 78 * s
            self.line([(x1, y1), (x2, y2)], (255, 198, 26, 255), 6)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {
    1: ((360, 690, 1.10), (380, 700, 1.18)),
    2: ((360, 700, 1.05), (350, 700, 1.12)),
    3: ((360, 690, 1.08), (370, 700, 1.15)),
    4: ((360, 690, 1.06), (360, 680, 1.13)),
    5: ((370, 700, 1.06), (390, 690, 1.14)),
    6: ((360, 700, 1.06), (350, 690, 1.13)),
    7: ((370, 700, 1.08), (380, 690, 1.16)),
    8: ((360, 700, 1.06), (370, 690, 1.13)),
    9: ((340, 700, 1.05), (430, 710, 1.13)),
    10: ((330, 710, 1.05), (410, 710, 1.12)),
    11: ((360, 690, 1.06), (370, 680, 1.13)),
    12: ((350, 700, 1.06), (390, 700, 1.12)),
    13: ((360, 700, 1.08), (370, 690, 1.15)),
    14: ((360, 680, 1.08), (360, 640, 1.18)),
    15: ((360, 700, 1.06), (350, 690, 1.13)),
    16: ((360, 700, 1.06), (360, 690, 1.14)),
    17: ((360, 690, 1.08), (360, 670, 1.15)),
    18: ((360, 700, 1.06), (370, 690, 1.0)),
}


def convoy(st, t, cx=360, gy=1046, h=400, exprs=("cuoi", "cuoi", "cuoi"),
           poses=("grip", "grip", "grip"), spread=205, bob=5.0):
    pos = {"na": (cx - spread, gy - 24, h * 0.88),
           "tu": (cx, gy, h),
           "bap": (cx + spread, gy - 24, h * 0.88)}
    expr_map = {"tu": exprs[0], "na": exprs[1], "bap": exprs[2]}
    pose_map = {"tu": poses[0], "na": poses[1], "bap": poses[2]}
    for kind in ("na", "bap", "tu"):
        gx, gy_, hh = pos[kind]
        b = math.sin(t * 6.5 + gx * 0.02) * bob
        st.exhaust(gx - hh * 0.42, gy_ + b, t + gx * 0.01, n=3, big=0.8)
        st.rider(kind, gx, gy_ + b, hh, expr=expr_map[kind],
                 pose=pose_map[kind], blink=blink_at(t, gx * 0.01),
                 look=0.6, wheel=t * 7.0)
    return pos


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    dur = sc["end"] - sc["start"]
    k = clamp(lt / dur)

    scroll = 0
    if sn == 13:
        scroll = lt * 300
    elif sn == 18:
        scroll = max(0.0, lt - 2.0) * 280
    st = Stage(_bg(scroll))
    st.clouds(t)
    gy = 1046
    BX = 452  # vach bien

    if sn == 1:
        # banh truoc qua vach, banh sau bi thanh chan giu, xe chong chenh
        st.flag(86, 430, t, (232, 64, 64, 255), flip=1)
        st.flag(634, 430, t, (13, 148, 138, 255), flip=-1)
        st.tu(148, gy - 6, 402, expr="ngac", pose="point", blink=blink_at(t), look=1.0)
        vib = math.sin(t * 26) * 2.2
        rear, front = st.scooter(368 + vib, gy + 8, 462, wheel=0.6 + vib * 0.01,
                                 tilt=3.5 + math.sin(t * 7) * 0.8)
        st.border_line(BX, t, labels=False)
        st.barrier(452, gy + 10, lift=0.0, length=262, flip=-1)
        st.badge(222, 762, "BÁNH SAU ✗ GIỮ", 25, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4)) * 0.5)
        st.badge(540, 762, "BÁNH TRƯỚC ✓ QUA", 24, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 4 + 1)) * 0.5)
        st.canbo(612, gy + 8, 244, expr="cuoi", pose="point_l",
                 blink=blink_at(t, 0.3), look=-1.0, podium=True,
                 glass_push=math.sin(t * 3))
        st.badge(360, 414, "BÁNH TRƯỚC QUA, BÁNH SAU KẸT?!", 38,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
        st.rings(520, 930, t, col=(13, 200, 180, 255), n=2, r0=44)
    elif sn == 2:
        # can bo tren buc gio ho chieu, day kinh nghiem tuc
        st.person("na", 142, gy, 408, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(612, gy, 406, expr="ngac", pose="scratch", blink=blink_at(t), look=-1.0)
        st.canbo(318, gy, 338, expr="cuoi", pose="point", blink=blink_at(t, 0.4),
                 look=0.6, podium=True, glass_push=math.sin(t * 2.6))
        bob = math.sin(t * 3.4) * 8
        st.passport(482, 606 + bob, 264, style="new", stamp=seg(lt, 4.6, 5.4),
                    stamp_txt="ĐÃ QUA", label="HỘ CHIẾU BÁNH XE")
        if 4.4 < lt < 6.4:
            st.stamp_tool(546, 516 + bob, 0.85, press=seg(lt, 4.4, 5.0) if lt < 5.4
                          else 1 - seg(lt, 5.4, 6.2))
        st.badge(360, 414, "MỖI BÁNH MỘT HỘ CHIẾU!", 40, (38, 62, 120, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
        st.bubble(286, 502, "ẢNH TRÙNG TỪNG RÃNH LỐP!", 26, tail=(316, 562))
    elif sn == 3:
        # Tu nan ni, hai banh hai ben vach, banh sau rung muon lan theo
        st.canbo(614, gy, 250, expr="lo", pose="wide", blink=blink_at(t, 0.3),
                 look=-1.0, podium=True, shake=math.sin(t * 5) * 5)
        vib = math.sin(t * 22) * 3.5
        rear, front = st.scooter(366 + vib, gy + 8, 460, wheel=0.6 + math.sin(t * 9) * 0.12,
                                 tilt=3.0)
        st.border_line(BX, t, labels=False)
        st.barrier(452, gy + 10, lift=0.0, length=258, flip=-1)
        plead_bob = abs(math.sin(t * 5)) * 12
        st.tu(146, gy - plead_bob, 410, expr="lo", pose="plead",
              blink=blink_at(t), look=1.0, squash=1.0 - 0.03 * math.sin(t * 10))
        st.badge(218, 758, "BÁNH SAU RUNG…", 24, (232, 130, 30, 255))
        st.badge(540, 758, "BÁNH TRƯỚC CHỜ…", 24, (13, 148, 138, 255))
        st.badge(360, 414, "CHO BÁNH SAU QUA NỐT ĐI MÀ!", 38, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
        st.heart(146, 560 + math.sin(t * 4) * 8, 20)
    elif sn == 4:
        # Na mo ho chieu banh truoc: anh ranh lop ro, dau ngay ngan
        st.tu(596, gy, 406, expr="ngac", pose="point_l", blink=blink_at(t), look=-1.0)
        st.person("na", 140, gy, 422, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        bob = math.sin(t * 2.8) * 7
        st.passport(384, 662 + bob, 396, style="new", stamp=1.0,
                    stamp_txt="ĐÃ QUA ✓", label="HỘ CHIẾU BÁNH TRƯỚC")
        # tick tung ranh lop tren anh
        for i in range(4):
            if lt > 1.2 + i * 1.1:
                tx = 384 - 98 + (i - 1.5) * 50
                ty = 662 + bob - 108 + (i % 2) * 34
                st.badge(tx, ty, "✓", 30, (13, 178, 120, 255),
                         pop=abs(math.sin(t * 5 + i)) * 0.6)
        st.wheel_big(566, 934, 68, style="new", angle=t * 1.6, expr="tit",
                     label="BÁNH TRƯỚC")
        st.badge(360, 414, "ẢNH TRÙNG TỪNG RÃNH LỐP ✓", 38, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 5:
        # can bo soi kinh lup banh sau, Tu luc anh lop cu bong loang
        st.canbo(148, gy, 312, expr="ngac", pose="point", blink=blink_at(t, 0.3),
                 look=1.0, podium=True, glass_push=math.sin(t * 3))
        st.tu(600, gy, 410, expr="lo", pose="scratch", blink=blink_at(t), look=-1.0)
        wob = math.sin(t * 6) * 4
        st.wheel_big(386, 806 + wob * 0.3, 150, style="new", angle=0.6, expr="lo")
        st.badge(386, 990, "BÁNH SAU", 27, (232, 64, 64, 255))
        mag_x = 386 + math.sin(t * 1.7) * 100
        mag_y = 726 + math.cos(t * 2.3) * 56
        st.magnifier(mag_x, mag_y, 210)
        st.sparkles(mag_x, mag_y - 40, t, n=6, rad=104)
        pop = seg(lt, 3.4, 4.4, "back")
        if pop > 0.02:
            st.tread_photo(598, 622 - 30 * pop, 156 * pop + 20, style="old")
            st.badge(598, 512, "ẢNH LỐP CŨ!", 27, (232, 130, 30, 255),
                     pop=abs(math.sin(t * 4)) * 0.6)
        st.badge(360, 414, "ĐƯA ẢNH BÁNH SAU RA KIỂM TRA!", 36, (38, 62, 120, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 6:
        # Tu chia anh, can bo nhin anh roi nhin banh that, lac dau
        st.canbo(152, gy, 320, expr="lo", pose="point", blink=blink_at(t, 0.3),
                 look=1.0, podium=True, shake=math.sin(t * 4.6) * 7 if lt > 3 else 0)
        st.tu(592, gy, 418, expr="tit", pose="point_l", blink=0, look=-1.0)
        bob = math.sin(t * 3.6) * 9
        st.tread_photo(424, 612 + bob, 204, style="old")
        st.badge(430, 414, "ĐẸP TRAI NHẤT BÃI XE!", 34, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
        st.wheel_big(262, 922, 106, style="new", angle=0.6, expr="cuoi")
        st.badge(262, 782, "BÁNH SAU THẬT", 26, (232, 64, 64, 255))
        # mui ten so sanh anh cu vs banh that
        st.line([(340, 712), (300, 806)], (232, 64, 64, 255), 8)
        st.poly([(300, 806), (278, 778), (322, 770)], (232, 64, 64, 255))
        if lt > 4.2:
            st.badge(520, 830, "KHÔNG TRÙNG?!", 34, (232, 64, 64, 255),
                     pop=abs(math.sin(t * 5)) * 0.8)
            st.bubble(152, 528, "HỪM…", 34, tail=(160, 586))
    elif sn == 7:
        # ranh lop moi sau hoam, banh sau xau ho, Tu om dau
        st.person("na", 604, gy, 404, expr="lo", pose="hold",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.canbo(144, gy, 310, expr="cuoi", pose="point", blink=blink_at(t, 0.3),
                 look=1.0, podium=True, glass_push=math.sin(t * 2.8))
        shy = math.sin(t * 3.2) * 6
        st.wheel_big(382, 800 + shy, 164, style="new", angle=0.6, expr="lo")
                # vong khoanh ranh sau + nhan
        for i in range(3):
            a = -0.9 + i * 0.85
            x, y = 382 + math.cos(a) * 152, 800 + shy + math.sin(a) * 152
            st.el(x - 34, y - 34, x + 34, y + 34, None, (232, 64, 64, 255), 6)
        st.tu(592, gy, 404, expr="lo", pose="scratch", blink=blink_at(t), look=-1.0)
        st.tread_photo(148, 556, 142, style="old")
        st.line([(196, 616), (268, 700)], (232, 64, 64, 255), 7)
        st.badge(372, 600, "LỐP MỚI — RÃNH SÂU HOẮM", 27, (232, 64, 64, 255))
        st.badge(360, 414, "THAY LỐP MỚI, ẢNH CŨ KHÔNG TRÙNG!", 36,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
        # mo hoi xau ho cua banh sau
        for i in range(3):
            k = (t * 1.3 + i / 3) % 1.0
            sx = 382 + (i - 1) * 88
            sy = 636 + shy + k * 52
            st.el(sx - 9, sy - 13, sx + 9, sy + 13, (140, 210, 250, int(230 * (1 - k))),
                  OUTLINE, 2)
    elif sn == 8:
        # Bap chia banh qua khe chan cho banh truoc ben kia vach
        st.tu(606, gy, 398, expr="lo", pose="hold", blink=blink_at(t), look=-1.0)
        st.person("bap", 176, gy, 430, expr="tit", pose="hug", blink=0, look=1.0,
                  squash=1.0 + 0.02 * math.sin(t * 6))
        st.cake_box(176, 832 + math.sin(t * 3) * 6, 206)
        st.border_line(BX, t, labels=False)
        st.barrier(452, gy + 10, lift=0.0, length=262, flip=-1)
        st.wheel_big(572, 910, 110, style="new", angle=t * 1.2, expr="tit")
        st.badge(552, 768, "BÁNH TRƯỚC", 26, (13, 148, 138, 255))
        # mieng banh bay qua khe chan
        for i in range(2):
            fk = (lt * 0.32 + i * 0.5) % 1.0
            fx = lerp(276, 512, fk)
            fy = lerp(790, 856, fk) - math.sin(fk * math.pi) * 92
            st.cake_slice(fx, fy, 38)
            st.heart(fx, fy - 62, 15 + 4 * math.sin(t * 6 + i))
        st.badge(360, 414, "QUÊN CHỤP ẢNH MỚI, KẸT Ở BIÊN GIỚI!", 35,
                 (255, 138, 42, 255), pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 9:
        # Na nay y tuong: khay muc dong dau phat sang
        st.tu(146, gy, 410, expr="ngac", pose="scratch", blink=blink_at(t), look=1.0)
        st.person("na", 326, gy, 430, expr="tit", pose="point", blink=0, look=1.0)
        st.desk(548, gy, 286)
        glow = seg(lt, 2.2, 4.0)
        st.ink_tray(548, 896, 244, t, glow=glow)
        st.stamp_tool(624, 812, 0.72, press=0.0)
        if lt > 2.4:
            st.lightbulb(326, 508 + math.sin(t * 4) * 8, t, 1.05)
            st.sparkles(548, 850, t, n=8, rad=132)
            st.badge(360, 414, "CHỤP LẠI ẢNH MỚI NGAY TẠI ĐÂY!", 37,
                     (150, 110, 230, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
        else:
            st.badge(360, 414, "ẢNH KHÔNG TRÙNG THÌ…", 38, (150, 110, 230, 255))
    elif sn == 10:
        # lan banh sau qua khay muc roi len giay trang, van lop in ro
        roll = seg(lt, 1.0, 7.6)
        sx = lerp(292, 486, roll)
        st.person("na", 612, gy, 408, expr="tit", pose="point_l", blink=0, look=-1.0)
        # giay trang + vet in dan sau banh sau
        st.ink_tray(252, 962, 282, t, glow=0.6, label=False)
        # vet muc uot noi khay muc toi giay
        ink_k = seg(lt, 2.6, 7.6)
        for i in range(9):
            if i / 9 > ink_k:
                break
            tx = lerp(330, 540, i / 9)
            st.line([(tx - 16, 1006), (tx, 1026), (tx + 16, 1006)],
                    (24, 26, 34, 220), 9)
        rear, front = st.scooter(sx, gy - 58, 404, wheel=roll * 9.0, tilt=0.0)
        # banh sau dinh muc den bong
        st.el(rear[0] - 56, gy - 58 - 56, rear[0] + 56, gy - 58 + 56,
              (18, 20, 30, 120))
        st.arc(rear[0] - 50, gy - 58 - 50, rear[0] + 50, gy - 58 + 50,
               180, 320, (160, 200, 245, 220), 7)
        for i in range(5):  # muc ban
            k = (t * 2.4 + i / 5) % 1.0
            dx = rear[0] - 30 - k * 86
            dy = gy - 96 - math.sin(k * math.pi) * 62
            st.el(dx - 7, dy - 7, dx + 7, dy + 7, (24, 26, 34, int(230 * (1 - k))))
        st.tread_print(572, 958, 172, prog=seg(lt, 3.8, 7.2), rows=6)
        walk = math.sin(t * 7) * 0.9 if 1.0 < lt < 7.6 else 0.0
        st.tu(sx - 228, gy, 420, expr="tit", pose="push", blink=0, look=1.0, leg=walk)
        st.badge(360, 414, "LĂN QUA MỰC, IN VÂN LỐP!", 40, (38, 62, 120, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
        if lt > 6.8:
            st.badge(548, 788, "RÕ TỪNG RÃNH ✓", 29, (13, 178, 120, 255),
                     pop=abs(math.sin(t * 5)) * 0.7)
    elif sn == 11:
        # Na cat vet in dan vao ho chieu banh sau trao can bo
        st.canbo(616, gy, 292, expr="ngac", pose="hold", blink=blink_at(t, 0.3),
                 look=-1.0, podium=True, glass_push=math.sin(t * 3))
        st.person("na", 146, gy, 428, expr="tit", pose="point", blink=0, look=1.0)
        cut = seg(lt, 0.6, 3.2)
        st.tread_print(264, 652, 186, prog=1.0, rows=7)
        snip = 0.5 + 0.5 * math.sin(t * 10) if lt < 3.4 else 0.15
        st.scissors(264 + (cut - 0.5) * 56, 536 + cut * 200, 112, open_k=snip)
        slide = seg(lt, 3.6, 6.2)
        px = lerp(372, 448, slide)
        st.passport(px, 700, 348, style="new", stamp=0.0,
                    label="HỘ CHIẾU BÁNH SAU", photo_prog=slide)
        if 3.4 < lt < 6.4:
            fx = lerp(308, px - 86, slide)
            fy = lerp(652, 678, slide) - math.sin(slide * math.pi) * 70
            st.tread_print(fx, fy, 118, prog=1.0, rows=6)
        st.badge(360, 414, "ẢNH MỚI TRÙNG TỪNG RÃNH MỘT!", 38, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
        if lt > 6.6:
            st.sparkles(448, 672, t, n=8, rad=170)
    elif sn == 12:
        # dong dau cop, thanh chan nang, banh sau lan qua vach doan tu
        st.person("bap", 118, gy, 386, expr="tit", pose="cheer", blink=0,
                  squash=1.0 + 0.03 * math.sin(t * 8))
        st.person("na", 212, gy, 400, expr="tit", pose="cheer", blink=0)
        stamp_k = seg(lt, 0.8, 1.8)
        st.passport(300, 556, 300, style="new", stamp=stamp_k,
                    stamp_txt="TRÙNG KHỚP ✓", label="HỘ CHIẾU BÁNH SAU")
        if lt < 3.2:
            press = seg(lt, 0.6, 1.4) if lt < 1.8 else 1 - seg(lt, 1.8, 2.8)
            st.stamp_tool(388, 522, 0.92, press=press)
            if 1.35 < lt < 2.2:
                st.badge(388, 414, "CỘP!", 44, (232, 64, 64, 255),
                         pop=1 - (lt - 1.35))
                st.rings(388, 602, t, col=(232, 64, 64, 255), n=2, r0=40)
        st.canbo(608, gy, 286, expr="tit", pose="point_l", blink=0, look=-1.0,
                 podium=True, glass_push=math.sin(t * 3))
        cross = seg(lt, 3.4, 8.2)
        sx = lerp(336, 500, cross)
        rear, front = st.scooter(sx, gy + 8, 428, wheel=cross * 7.0,
                                 tilt=lerp(2.5, 0.0, cross))
        st.border_line(BX, t, labels=False)
        st.barrier(452, gy + 10, lift=seg(lt, 2.6, 4.4), length=268, flip=-1)
        st.tu(152, gy - abs(math.sin(t * 6)) * 16, 404, expr="tit", pose="cheer",
              blink=0, look=1.0)
        if lt > 7.6:
            st.sparkles(500, 820, t, n=10, rad=190)
            st.badge(430, 414, "BÁNH SAU ĐƯỢC QUA BIÊN GIỚI ✓", 36,
                     (13, 178, 120, 255), pop=abs(math.sin(t * 4)) * 0.7)
        else:
            st.badge(430, 414, "TRÙNG KHỚP HOÀN TOÀN!", 38, (13, 148, 138, 255),
                     pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 13:
        # Tu nhay len xe ro ga, ca doan qua cua khau co vay chao
        st.speed_lines(t)
        jump = abs(math.sin(t * 5.4)) * 18
        convoy(st, t, cx=356, gy=gy - jump * 0.3, h=388,
               exprs=("tit", "tit", "tit"), poses=("cheer", "grip", "cheer"),
               spread=188, bob=7.0)
        for i, fx in enumerate([70, 180, 540, 650]):
            st.flag(fx, 1000, t + i, [(232, 64, 64, 255), (255, 198, 26, 255),
                                      (13, 148, 138, 255), (150, 110, 230, 255)][i],
                    flip=1 if fx < 360 else -1, s=0.92)
        st.exhaust(180, gy, t, n=5, big=1.15)
        st.badge(360, 414, "XE MÌNH CHÍNH THỨC XUẤT NGOẠI!", 37, (13, 178, 120, 255),
                 pop=abs(math.sin(t * 4)) * 0.7)
        st.sparkles(360, 560, t, n=9, rad=210)
    elif sn == 14:
        # can bo chi len mu: xe tren mu + mu nhin nhau im thin thit
        st.canbo(146, gy, 318, expr="ngac", pose="point_up", blink=blink_at(t, 0.3),
                 look=1.0, podium=True, glass_push=math.sin(t * 4))
        freeze = 1.0 if lt > 1.2 else 0.0
        st.tu(428, gy, 472, expr="ngac", pose="wide", blink=blink_at(t), look=-1.0,
              squash=1.0 - 0.012 * freeze * math.sin(t * 2))
        # vong nhan xe tren mu (dinh mu Tu ~ gy-528-90)
        cap_y = gy - 472 - 88
        st.rings(428, cap_y, t, col=(232, 64, 64, 255), n=3, r0=54)
        st.el(428 - 112, cap_y - 68, 428 + 112, cap_y + 68, None,
              (232, 64, 64, 255), 6)
        for i, qx in enumerate([272, 584]):
            qy = cap_y + 6 + math.sin(t * 4 + i * 2) * 10
            st.bubble(qx, qy, "?", 40)
        st.line([(246, 700), (364, cap_y + 40)], (232, 64, 64, 255), 7)
        st.poly([(364, cap_y + 40), (330, cap_y + 34), (348, cap_y + 66)],
                (232, 64, 64, 255))
        st.badge(360, 414, "KHOAN ĐÃ — HAI CHÁU TRÊN MŨ?!", 37, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
        if lt > 4.6:
            st.bubble(428, 586, "…", 40, tail=(428, 636))
    elif sn == 15:
        # Bap gio hop banh hoi, can bo day kinh suy nghi nghiem tuc
        st.person("bap", 198, gy, 436, expr="ngac", pose="hug",
                  blink=blink_at(t), look=1.0)
        lift = seg(lt, 0.6, 2.4, "back")
        st.cake_box(338, lerp(844, 756, lift) + math.sin(t * 3.4) * 7, 232)
        st.canbo(568, gy, 326, expr="lo", pose="eat", blink=blink_at(t, 0.3),
                 look=-1.0, podium=True, glass_push=math.sin(t * 2.2) * 1.4)
        # bong suy nghi: ho chieu + dau ?
        for i, (bx, by, br) in enumerate([(486, 624, 15), (464, 584, 22), (440, 540, 30)]):
            st.el(bx - br, by - br, bx + br, by + br, (255, 255, 255, 235), OUTLINE, 3)
        st.passport(330, 546, 168, style="new", stamp=0.0, label="")
        st.bubble(498, 472, "HỘP BÁNH CẦN HỘ CHIẾU?", 24, tail=(462, 514))
        st.badge(330, 414, "BÁNH QUA BIÊN CÓ CẦN GIẤY TỜ?", 31, (255, 138, 42, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 16:
        # can bo an mieng banh, dong dau da kiem tra len hop
        st.person("bap", 178, gy, 430, expr="tit", pose="point", blink=0, look=1.0)
        st.canbo(564, gy, 330, expr="tit", pose="eat", blink=0, look=-1.0,
                 podium=True, squash=1.0 + 0.025 * math.sin(t * 8))
        stamp_k = seg(lt, 4.6, 5.6)
        st.cake_box(318, 806 + math.sin(t * 3) * 6, 252, stamp=stamp_k)
        offer = seg(lt, 0.6, 2.6)
        bite = seg(lt, 2.8, 3.4)
        cx_ = lerp(332, 494, offer)
        cy_ = lerp(700, 742, offer) + math.sin(t * 5) * 5
        st.cake_slice(cx_, cy_, 52, bite=bite)
        if lt > 3.2:
            for i in range(4):
                st.heart(560 + (i - 1.5) * 54, 560 - (t * 26 + i * 34) % 110,
                         16 + 4 * math.sin(t * 6 + i))
        if 4.4 < lt < 6.6:
            press = seg(lt, 4.4, 5.2) if lt < 5.6 else 1 - seg(lt, 5.6, 6.4)
            st.stamp_tool(318, 712, 0.92, press=press)
            if 5.15 < lt < 6.0:
                st.badge(318, 602, "CỘP!", 42, (232, 64, 64, 255), pop=1 - (lt - 5.15))
        st.badge(360, 414, "THƠM THẾ NÀY, KIỂM TRA MỘT MIẾNG!", 36,
                 (232, 64, 120, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:
        # Tu gai dau cuoi tru, xe tren mu bip xin xo, Na che mieng cuoi
        st.person("na", 604, gy, 414, expr="tit", pose="eat", blink=0, look=-1.0,
                  squash=1.0 + 0.03 * math.sin(t * 7))
        st.canbo(140, gy, 300, expr="cuoi", pose="wide", blink=blink_at(t, 0.3),
                 look=1.0, podium=True, glass_push=math.sin(t * 3))
        bob = abs(math.sin(t * 4.6)) * 10
        st.tu(386, gy - bob * 0.4, 462, expr="tit", pose="scratch", blink=0,
              look=-0.6, squash=1.0 - 0.02 * math.sin(t * 9.2))
        cap_y = gy - 462 - 86
        if lt > 2.2:
            st.rings(386, cap_y, t, col=(255, 198, 26, 255), n=2, r0=50)
            st.bubble(562, cap_y + 6, "BÍP…", 34, tail=(458, cap_y + 2))
        st.heart(604, 572 + math.sin(t * 4) * 8, 18)
        st.badge(360, 414, "ĐI THEO CHÁU TỪ NHỎ Ạ…", 38, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 18:
        # ket: doan xe lan banh trong nang, can bo vay, xe tren mu bip chao
        go = seg(lt, 1.6, 6.4)
        cx = lerp(366, 428, go)
        st.canbo(102, gy, 282, expr="tit",
                 pose="wave_a" if math.sin(t * 6) > 0 else "wave_b",
                 blink=0, look=1.0, podium=True)
        convoy(st, t, cx=cx, gy=gy, h=388, exprs=("tit", "tit", "tit"),
               poses=("wave_a" if math.sin(t * 6) > 0 else "wave_b", "grip", "cheer"),
               spread=166, bob=6.0)
        if lt > 1.0:
            st.rings(cx - 8, 560, t, col=(255, 198, 26, 255), n=2, r0=50)
            st.bubble(cx + 146, 566, "BÍP BÍP!", 33, tail=(cx + 50, 584))
        for i, fx in enumerate([206, 614]):
            st.flag(fx, 1004, t + i * 2, (232, 64, 64, 255) if i == 0 else (13, 148, 138, 255),
                    flip=1 if i == 0 else -1, s=0.9)
        st.sparkles(430, 620, t, n=9, rad=200)
        if lt > 4.8:
            pop = seg(lt, 4.8, 5.5, "back")
            st.badge(360, 414, "HỘ CHIẾU CHO BÁNH TRƯỚC", int(42 * pop) + 8,
                     (232, 64, 64, 255))
            st.badge(360, 492, "XE47 • HẸN GẶP LẠI!", 35, (13, 148, 138, 255))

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
    txt = "XE47 • HỘ CHIẾU CHO BÁNH TRƯỚC"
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
    rng = np.random.default_rng(47)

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

    def stamp_thump(t0, gain=0.42, pan=0.0):
        """Dong dau cop: tram + dap giay."""
        add(tone(180, 62, 0.30, gain, "sine", decay=0.11), t0, pan=pan)
        add(noise(0.14, gain * 0.55, lp=14, decay=0.06), t0, pan=pan)
        add(tone(920, 700, 0.08, gain * 0.22, "square", decay=0.04), t0 + 0.02, pan=pan)

    def rustle(t0, dur=0.9, gain=0.13):
        """Giay ho chieu / tui banh sot soat."""
        add(noise(dur, gain, sweep=(4, 2)), t0)
        for i in range(5):
            add(noise(0.10, gain * 0.9, lp=3, decay=0.05), t0 + i * dur / 5)

    def brake(t0, dur=0.8):
        add(tone(2400, 1500, dur, 0.09, "sine", decay=dur * 0.6), t0)
        add(noise(dur, 0.11, sweep=(8, 60)), t0)

    def creak(t0, dur=1.4, gain=0.13):
        """Thanh chan nang / banh rung cot ket."""
        for i in range(6):
            add(tone(240 + i * 46, 330 + i * 46, 0.20, gain, "square", decay=0.12),
                t0 + i * dur / 6)
        add(noise(dur, gain * 0.5, sweep=(30, 12)), t0)

    def squelch(t0, dur=2.6, gain=0.20):
        """Banh lan qua muc lep nhep."""
        for i in range(9):
            add(tone(320 - (i % 3) * 70, 110, 0.24, gain, "sine", decay=0.10),
                t0 + i * dur / 9, pan=-0.3 + i * 0.07)
            add(noise(0.20, gain * 0.55, sweep=(50, 16), decay=0.12),
                t0 + i * dur / 9)

    def snip(t0, gain=0.20, pan=0.0):
        add(noise(0.06, gain, lp=2, decay=0.03), t0, pan=pan)
        add(tone(2100, 1500, 0.07, gain * 0.5, "square", decay=0.04), t0, pan=pan)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30), t0 + i * 0.36)

    # ---------- nhac nen ke thua NHAC-047 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-047*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.9), (30, 0.85), (49, 0.78), (68, 0.9), (87, 1.0),
                     (106, 1.08), (115, 0.72), (134, 0.85), (152, 0.95), (160, 0.9)]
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

    # ---------- SFX/NCH ke thua xe47
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-185*.wav", 0.3, 0.9)           # mo man ho chieu van lop
    asset_at("assets/sfx/SFX-186*.wav", 3.4, 0.85)          # luat moi banh mot ho chieu
    asset_at("assets/sfx/SFX-187*.wav", 49.4, 0.85)         # rac roi anh khong trung
    asset_at("assets/sfx/SFX-188*.wav", 115.4, 0.9)         # chot hai xe tren mu
    asset_at("assets/nhac-chuyen/NCH-029*.wav", 153.8, 0.6)  # sting xe tren mu / ket

    # ---------- SFX synth theo canh
    brake(0.35, 0.9)                                       # 1 phanh ket
    honk(1.25, 0.16, count=2, base=760)
    creak(1.9, 0.9, 0.10)
    stamp_thump(7.6, 0.36, pan=0.3)                        # 2 dong dau thu
    rustle(4.2, 1.4, 0.12)
    arp(9.2, [659, 784, 988], 0.13, 0.10)
    creak(12.0, 3.2, 0.11)                                 # 3 banh rung cot ket
    honk(16.4, 0.11, count=1, base=880)
    sad(17.6)
    rustle(21.0, 2.2, 0.14)                                # 4 mo ho chieu
    for i in range(4):
        ting(22.4 + i * 1.1, 0.12, 1568 + i * 180, pan=-0.3 + i * 0.2)
    arp(27.6, [784, 988, 1175], 0.13, 0.11)
    for i in range(5):                                     # 5 kinh lup lach cach
        snip(31.2 + i * 1.15, 0.13, pan=0.2)
        ting(31.3 + i * 1.15, 0.07, 1900, pan=0.2)
    pop(34.6, 0.26, pan=0.5)                               # anh lop cu lo ra
    rustle(35.2, 1.2, 0.12)
    arp(40.0, [523, 659, 784], 0.16, 0.09)                 # 6 hoi hop
    for i in range(3):
        add(tone(440 - i * 40, 400 - i * 40, 0.30, 0.10, "sine", decay=0.18),
            44.6 + i * 0.5, pan=-0.4)
    sad(50.4)                                              # 7 khong trung
    add(tone(300, 170, 0.8, 0.16, "sine", decay=0.5), 53.8)  # Tu tho dai
    rustle(59.0, 2.4, 0.15)                                # 8 tui banh sot soat
    for i in range(4):
        pop(61.4 + i * 1.35, 0.16, pan=-0.4 + i * 0.27)
        ting(61.6 + i * 1.35, 0.08, 1760)
    ting(70.6, 0.18, 2093)                                 # 9 nay y tuong ting
    arp(71.0, [784, 988, 1175, 1568], 0.12, 0.13)
    ting(74.8, 0.14, 2349)
    squelch(78.2, 3.4, 0.21)                               # 10 lan qua muc
    creak(78.4, 4.6, 0.08)
    rustle(82.6, 2.2, 0.13)                                # lan len giay
    arp(85.2, [659, 784, 988, 1175], 0.13, 0.12)
    for i in range(7):                                     # 11 keo cat giay
        snip(88.0 + i * 0.42, 0.18, pan=-0.3)
    rustle(91.2, 1.6, 0.13)                                # dan giay
    pop(93.4, 0.24, pan=0.3)
    arp(94.2, [784, 988, 1175], 0.13, 0.11)
    stamp_thump(97.5, 0.46)                                # 12 dong dau cop
    ting(97.8, 0.14, 1760)
    creak(98.8, 1.8, 0.14)                                 # thanh chan nang
    engine(99.8, 4.6, 68, 118, 0.24, pan=0.2)               # banh sau qua vach
    arp(103.2, [659, 784, 988, 1175, 1568], 0.12, 0.13)
    engine(106.6, 6.4, 76, 164, 0.28, pan=0.2)              # 13 ro ga xuat ngoai
    honk(108.2, 0.16, count=2, base=880)
    add(noise(5.0, 0.09, sweep=(30, 90)), 108.6)            # gio
    arp(111.8, [784, 988, 1175, 1568], 0.13, 0.12)
    add(tone(880, 440, 0.7, 0.15, "sine", decay=0.4), 116.4)  # 14 nhac khung lai
    honk(119.8, 0.07, count=1, base=1320)                   # bip nho im thin thit
    arp(122.4, [523, 523, 523], 0.42, 0.08)                 # im lang hai
    rustle(126.0, 1.6, 0.14)                               # 15 hop banh
    arp(128.2, [659, 740, 659, 740], 0.34, 0.10)            # suy nghi hai
    for i in range(4):
        ting(131.2 + i * 0.6, 0.08, 1568)
    for i in range(5):                                     # 16 nhai banh
        pop(136.6 + i * 0.72, 0.17, pan=0.4)
    stamp_thump(139.3, 0.44, pan=-0.2)                      # dong dau hop banh
    ting(139.7, 0.14, 2093)
    arp(141.2, [784, 988, 1175, 1568], 0.13, 0.12)
    honk(145.6, 0.10, count=1, base=1175)                   # 17 bip xin xo
    honk(148.4, 0.08, count=1, base=1175)
    arp(150.2, [659, 784, 988], 0.15, 0.10)
    honk(153.2, 0.20, count=2, base=880)                    # 18 bip chao
    engine(154.4, 4.4, 76, 142, 0.24, pan=0.2)
    arp(156.2, [659, 784, 988, 1175], 0.15, 0.13)
    arp(157.4, [784, 988, 1175, 1568], 0.15, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.2, 0.11, "pluck", decay=1.0), 157.7)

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
    st = Stage(_bg(0))
    st.clouds(1.6)
    st.flag(86, 560, 1.6, (232, 64, 64, 255), flip=1)
    st.flag(634, 560, 1.6, (13, 148, 138, 255), flip=-1)
    st.tu(168, 1052, 430, expr="ngac", pose="point", blink=0, look=1.0)
    st.scooter(392, 1060, 452, wheel=0.6, tilt=3.0)
    st.border_line(452, 1.6, y0=560, labels=False)
    st.barrier(452, 1062, lift=0.0, length=252, flip=-1)
    st.canbo(612, 1060, 262, expr="cuoi", pose="point_l", blink=0,
             look=-1.0, podium=True)
    st.badge(238, 806, "BÁNH SAU ✗ GIỮ", 26, (232, 64, 64, 255))
    st.badge(540, 806, "BÁNH TRƯỚC ✓ QUA", 24, (13, 148, 138, 255))
    st.passport(360, 636, 250, style="new", stamp=1.0, stamp_txt="ĐÃ QUA",
                label="HỘ CHIẾU BÁNH XE")
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("HỘ CHIẾU", (255, 214, 64)),
                                    ("BÁNH TRƯỚC", (255, 255, 255)),
                                    ("BÁNH SAU KẸT?!", (255, 120, 150)))):
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
        f1 = ImageFont.truetype(FONT_B, 118)
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE47", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "ẢNH PHẢI TRÙNG TỪNG RÃNH LỐP!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(38, 62, 120, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE47.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE47"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE47.mp4", "srt": "XE47.srt",
                    "thumbnail": "XE47.jpg", "seo_json": "XE47-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE47.json",
                    "engine": "engine/render_xe47.py"}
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
            [1.6, 7, 15, 25, 35, 44, 54, 63, 73, 82, 92, 101, 111, 120,
             130, 139, 149, 158]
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
