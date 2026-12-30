"""Render tron tap XE36 "GPS me an vat" (162s, 18 canh, kich-ban/XE36.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE28).
GPS hau an chon duong theo mui banh/pho/che, doan xe vong quanh pho co,
Na treo tui banh len xe dan doan, GPS cham 1 sao roi 5 sao.
Camera zoom/pan that tung canh, phu de dot + SRT.
Am thanh: nhac nen NHAC-036 (assets/nhac, loop crossfade) + SFX synth (numpy)
+ SFX/NCH ke thua xe36. GIONG THOAI: HOLD cho TTS tieng Viet (mux sau,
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
from tu import draw_tu, draw_scooter, OUTLINE
import chars
from chars import draw_person
from render_xe01 import clamp, lerp, ease, seg, track

# Co ban banh rong: ao xanh ngoc, toc duoi ngua (them non la + tap de khi ve)
chars.DESIGNS["co"] = dict(top=(13, 148, 138, 255), top_sh=(10, 118, 110, 255),
                           pants=(96, 64, 140, 255), shoe=(120, 72, 44, 255),
                           hair="ponytail", chubby=1.12,
                           skin=(255, 206, 170, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE36.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "GPS háu ăn": (110, 225, 235),
                 "Cô bán bánh rong": (255, 150, 190)}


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
    "hungry":  ((-0.36, 0.58), (0.38, 0.58)),
    "hold":    ((-0.26, 0.50), (0.26, 0.50)),
    "cheer":   ((-0.48, 0.92), (0.48, 0.92)),
    "eat":     ((-0.30, 0.42), (0.20, 0.72)),
    "hug":     ((-0.34, 0.62), (0.34, 0.62)),
    "highfive": ((-0.30, 0.42), (0.52, 0.98)),
}


def rider_sprite(kind, h, expr="cuoi", pose="grip", blink=0, look=0.0,
                 wheel=0.6):
    """Nhan vat ngoi xe tay ga (sprite gop). kind: tu|na|bap. h = chieu cao."""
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
    key = ("tu", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02))
    return cached(key, lambda: draw_tu(int(hb * S), expr=expr, cap="on",
                                       wheel_angle=0.6, hand_l=hl, hand_r=hr,
                                       blink=float(blink), look_dx=look,
                                       leg_swing=leg, squash=squash))


def person_sprite(kind, h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0):
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = (kind, hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02))
    return cached(key, lambda: draw_person(kind, int(hb * S), expr=expr,
                                           hand_l=hl, hand_r=hr,
                                           blink=float(blink), look_dx=look,
                                           leg_swing=leg, squash=squash))


def blink_at(t, phase=0.0):
    return 1 if ((t * 0.45 + phase) % 1.0) < 0.055 else 0


# ---------------------------------------------------------------- boi canh pho co
HOUSE_COLS = [(250, 205, 120), (245, 180, 110), (238, 220, 160),
              (240, 190, 140), (250, 215, 140)]
SIGNS = [("BÁNH", (232, 64, 64)), ("PHỞ", (13, 148, 138)),
         ("CHÈ", (150, 110, 230)), ("PHỐ CỔ", (32, 116, 214)),
         ("BÁNH MÌ", (232, 130, 30)), ("CÀ PHÊ", (146, 84, 52))]


def _bg(variant="phoco", scroll=0):
    """Nen 540x960. variant: phoco|exit|diemhen. scroll px thiet ke (cuon nha)."""
    scroll_q = int(scroll // 10 * 10)
    key = ("bg", variant, scroll_q)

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
            col = (int(lerp(120, 205, k)), int(lerp(200, 240, k)),
                   int(lerp(248, 252, k)))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        el(578, 42, 676, 140, (255, 224, 92, 255), OUTLINE, 4)
        el(596, 60, 658, 122, (255, 240, 160, 255))

        horizon = 880 if variant != "diemhen" else 860
        # day nha pho co cuon theo scroll
        hw = 240
        off = -(scroll_q % hw)
        start_idx = scroll_q // hw
        for i in range(-1, 5):
            x0 = off + i * hw
            idx = start_idx + i
            col = HOUSE_COLS[idx % len(HOUSE_COLS)]
            top = 300 + (idx % 3) * 36
            if variant == "diemhen" and i in (1, 2):
                top = 430
            rr(x0 + 6, top, x0 + hw - 6, horizon, 10, col + (255,), OUTLINE, 4)
            # mai ngoi
            d.polygon([(X(x0 - 8), X(top + 6)), (X(x0 + hw / 2), X(top - 74)),
                       (X(x0 + hw + 8), X(top + 6))],
                      fill=(176, 84, 62, 255), outline=OUTLINE)
            for j in range(5):
                lx = x0 + 18 + j * (hw - 36) / 4
                d.line([(X(lx), X(top + 2)), (X(x0 + hw / 2 + (lx - x0 - hw / 2) * 0.35),
                        X(top - 58))], fill=(140, 62, 46, 255),
                       width=max(1, int(3 * S)))
            # cua so + cua chop xanh
            for (wx, wy) in [(x0 + 34, top + 56), (x0 + hw - 104, top + 56),
                             (x0 + 34, top + 196), (x0 + hw - 104, top + 196)]:
                if wy + 104 > horizon - 120:
                    continue
                rr(wx, wy, wx + 70, wy + 104, 8, (170, 228, 245, 255), OUTLINE, 4)
                rr(wx - 20, wy, wx - 4, wy + 104, 4, (46, 140, 110, 255), OUTLINE, 3)
                rr(wx + 74, wy, wx + 90, wy + 104, 4, (46, 140, 110, 255), OUTLINE, 3)
                d.line([(X(wx + 35), X(wy)), (X(wx + 35), X(wy + 104))],
                       fill=OUTLINE, width=max(1, int(3 * S)))
            # bien hieu quan
            s_txt, s_col = SIGNS[idx % len(SIGNS)]
            rr(x0 + 26, horizon - 176, x0 + hw - 26, horizon - 116, 12,
               s_col + (255,), (255, 255, 255, 255), 4)
            txt(x0 + hw / 2, horizon - 146, s_txt, 40)
            # cua quan
            rr(x0 + 52, horizon - 104, x0 + hw - 52, horizon, 8,
               (120, 78, 52, 255), OUTLINE, 4)
            rr(x0 + 66, horizon - 92, x0 + hw - 66, horizon - 30, 6,
               (255, 238, 200, 255))
        # day den long
        for row, (ly, sag) in enumerate([(196, 46), (262, 38)]):
            pts = []
            for i in range(25):
                x = -20 + i * (760 / 24)
                y = ly + sag * math.sin(math.pi * (i % 8) / 8)
                pts.append((X(x), X(y)))
            d.line(pts, fill=(90, 64, 44, 255), width=max(1, int(3 * S)))
            for i in range(13):
                x = 6 + i * 60 + (30 if row else 0)
                y = ly + sag * math.sin(math.pi * ((x + 20) / (760 / 24) % 8) / 8)
                lc = [(232, 64, 64), (255, 178, 44), (255, 110, 160),
                      (64, 205, 170)][(i + row) % 4]
                el(x - 15, y + 4, x + 15, y + 42, lc + (255,), OUTLINE, 3)
                d.line([(X(x - 10), X(y + 14)), (X(x + 10), X(y + 14))],
                       fill=(255, 255, 255, 160), width=max(1, int(2 * S)))
        # via he + duong
        d.rectangle([0, X(horizon), W, X(horizon + 56)], fill=(196, 188, 176))
        for i in range(9):
            x = -((scroll_q * 1.0) % 90) + i * 90
            d.line([(X(x), X(horizon)), (X(x - 18), X(horizon + 56))],
                   fill=(168, 158, 146), width=max(1, int(3 * S)))
        d.rectangle([0, X(horizon + 56), W, H], fill=(92, 98, 112))
        for i in range(7):
            x = -((scroll_q * 1.6) % 150) + i * 150
            rr(x, horizon + 150, x + 84, horizon + 168, 8, (255, 240, 190, 255))
        if variant == "diemhen":
            d.rectangle([0, X(horizon + 56), W, H], fill=(120, 196, 110))
            for i in range(26):
                gx = (i * 173) % 720
                gy = horizon + 80 + (i * 97) % 300
                d.line([(X(gx), X(gy)), (X(gx - 6), X(gy - 20))],
                       fill=(84, 164, 80), width=max(1, int(3 * S)))
                d.line([(X(gx), X(gy)), (X(gx + 7), X(gy - 17))],
                       fill=(96, 178, 88), width=max(1, int(3 * S)))
            # cay to
            rr(596, 560, 636, 900, 14, (120, 78, 52, 255), OUTLINE, 4)
            for (cx, cy, r) in [(616, 470, 118), (540, 540, 84), (692, 540, 80),
                                (616, 580, 96)]:
                el(cx - r, cy - r * 0.8, cx + r, cy + r * 0.8,
                   (72, 178, 96, 255), OUTLINE, 4)
            for i in range(8):
                fx, fy = 540 + (i * 53) % 160, 430 + (i * 71) % 190
                el(fx - 9, fy - 9, fx + 9, fy + 9, (255, 150, 180, 255), OUTLINE, 2)
            # bang diem hen
            rr(56, 470, 76, 880, 6, (90, 96, 110, 255), OUTLINE, 3)
            rr(6, 392, 226, 478, 16, (13, 148, 138, 255),
               (255, 255, 255, 255), 5)
            txt(116, 435, "ĐIỂM HẸN", 38)
        if variant == "exit":
            # cong ra khoi pho co
            rr(596, 330, 640, horizon, 10, (176, 84, 62, 255), OUTLINE, 4)
            rr(80, 330, 124, horizon, 10, (176, 84, 62, 255), OUTLINE, 4)
            rr(48, 252, 672, 344, 18, (146, 64, 48, 255), OUTLINE, 5)
            d.polygon([(X(28), X(258)), (X(360), X(168)), (X(692), X(258))],
                      fill=(120, 52, 40, 255), outline=OUTLINE)
            rr(120, 268, 600, 330, 12, (255, 240, 205, 255), OUTLINE, 4)
            txt(360, 300, "RA KHỎI PHỐ CỔ", 42, (146, 64, 48, 255))
        return img.convert("RGBA")
    return cached(key, make)


# ---------------------------------------------------------------- stage / prop
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    # ---- primitiv toa do thiet ke 720x1280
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
        return {"gx": gx, "gy": gy, "h": h}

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

    def co_ban_banh(self, gx, gy, h=400, expr="cuoi", pose="wave_a", blink=0,
                    look=0.0, squash=1.0):
        self.person("co", gx, gy, h, expr, pose, blink, look, squash=squash)
        # tap de trang truoc nguc/bung
        tw = h * 0.20
        self.poly([(gx - tw, gy - h * 0.60), (gx + tw, gy - h * 0.60),
                   (gx + tw * 1.25, gy - h * 0.30), (gx - tw * 1.25, gy - h * 0.30)],
                  (255, 252, 244, 255))
        self.line([(gx - tw, gy - h * 0.60), (gx - tw * 0.4, gy - h * 0.72)],
                   (226, 216, 196, 255), 5)
        self.line([(gx + tw, gy - h * 0.60), (gx + tw * 0.4, gy - h * 0.72)],
                   (226, 216, 196, 255), 5)
        self.el(gx - 26, gy - h * 0.52, gx + 26, gy - h * 0.52 + 52,
                (255, 240, 205, 255), OUTLINE, 3)
        self.el(gx - 9, gy - h * 0.52 - 4, gx + 9, gy - h * 0.52 + 14,
                (232, 64, 64, 255), OUTLINE, 2)
        # non la
        hy = gy - h * 1.0
        self.poly([(gx - h * 0.34, hy + 6), (gx, hy - h * 0.17),
                   (gx + h * 0.34, hy + 6)], (238, 210, 140, 255))
        self.line([(gx - h * 0.34, hy + 6), (gx, hy - h * 0.17),
                   (gx + h * 0.34, hy + 6)], (196, 160, 92, 255), 4)
        self.line([(gx - h * 0.20, hy + 2), (gx, hy - h * 0.17),
                   (gx + h * 0.20, hy + 2)], (214, 182, 112, 255), 3)
        self.arc(gx - h * 0.13, hy - 4, gx + h * 0.13, hy + h * 0.16,
                 15, 165, (232, 64, 120, 255), 5)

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

    # ---- mon an / mui thom
    def food(self, cx, cy, s, kind):
        """s = ban kinh. kind: cake|pho|che|banhmi|slice"""
        if kind == "cake":
            self.el(cx - s, cy - s * 0.72, cx + s, cy + s * 0.72,
                    (255, 240, 205, 255), OUTLINE, 4)
            self.arc(cx - s, cy - s * 0.72, cx + s, cy + s * 0.72, 180, 360,
                     (255, 150, 180, 255), int(s * 0.34))
            self.el(cx - s * 0.26, cy - s * 1.02, cx + s * 0.26, cy - s * 0.5,
                    (232, 64, 64, 255), OUTLINE, 3)
            self.line([(cx, cy - s * 0.95), (cx + s * 0.3, cy - s * 1.25)],
                      (72, 160, 80, 255), 4)
        elif kind == "pho":
            self.poly([(cx - s, cy - s * 0.25), (cx + s, cy - s * 0.25),
                       (cx + s * 0.62, cy + s * 0.72), (cx - s * 0.62, cy + s * 0.72)],
                      (255, 255, 255, 255))
            self.el(cx - s, cy - s * 0.55, cx + s, cy + s * 0.05,
                    (250, 214, 150, 255), OUTLINE, 4)
            for dx in (-0.5, 0.0, 0.5):
                self.arc(cx + dx * s - s * 0.22, cy - s * 0.62,
                         cx + dx * s + s * 0.22, cy - s * 0.18, 180, 360,
                         (255, 244, 214, 255), 5)
            self.el(cx - s * 0.2, cy - s * 0.52, cx + s * 0.2, cy - s * 0.22,
                    (120, 200, 110, 255), OUTLINE, 3)
            self.line([(cx + s * 0.3, cy - s * 0.4), (cx + s * 1.05, cy - s * 1.1)],
                      (146, 84, 52, 255), 5)
            self.line([(cx + s * 0.55, cy - s * 0.35), (cx + s * 1.25, cy - s * 0.9)],
                      (146, 84, 52, 255), 5)
        elif kind == "che":
            self.poly([(cx - s * 0.72, cy - s * 0.8), (cx + s * 0.72, cy - s * 0.8),
                       (cx + s * 0.5, cy + s * 0.85), (cx - s * 0.5, cy + s * 0.85)],
                      (190, 235, 245, 200))
            self.poly([(cx - s * 0.64, cy - s * 0.35), (cx + s * 0.64, cy - s * 0.35),
                       (cx + s * 0.5, cy + s * 0.8), (cx - s * 0.5, cy + s * 0.8)],
                      (255, 170, 90, 255), outline=None)
            for (dx, dy, col) in [(-0.3, 0.1, (232, 64, 64)), (0.25, 0.35, (120, 200, 110)),
                                  (0.0, -0.1, (255, 240, 205)), (-0.15, 0.55, (150, 110, 230))]:
                self.el(cx + dx * s - s * 0.17, cy + dy * s - s * 0.17,
                        cx + dx * s + s * 0.17, cy + dy * s + s * 0.17,
                        col + (255,), OUTLINE, 2)
            self.line([(cx + s * 0.25, cy - s * 0.5), (cx + s * 0.75, cy - s * 1.3)],
                      (232, 64, 120, 255), 7)
        elif kind == "banhmi":
            self.rr(cx - s * 1.15, cy - s * 0.5, cx + s * 1.15, cy + s * 0.5,
                    s * 0.5, (240, 190, 110, 255), OUTLINE, 4)
            for dx in (-0.6, -0.2, 0.2, 0.6):
                self.line([(cx + dx * s - s * 0.14, cy - s * 0.34),
                           (cx + dx * s + s * 0.14, cy + s * 0.1)],
                          (200, 140, 70, 255), 5)
            self.line([(cx - s * 1.05, cy + s * 0.12), (cx + s * 1.05, cy + s * 0.12)],
                      (120, 200, 110, 255), 7)
        elif kind == "slice":
            self.poly([(cx - s, cy + s * 0.7), (cx + s, cy + s * 0.7),
                       (cx + s, cy - s * 0.7), (cx - s, cy - s * 0.05)],
                      (255, 240, 205, 255))
            self.line([(cx - s, cy + s * 0.25), (cx + s, cy - s * 0.3)],
                      (255, 150, 180, 255), int(s * 0.24))
            self.el(cx + s * 0.45, cy - s * 1.05, cx + s * 0.95, cy - s * 0.55,
                    (232, 64, 64, 255), OUTLINE, 3)

    def smell(self, x0, y0, x1, y1, t, n=3, col=(255, 150, 180, 255)):
        """Duong mui thom uon luon tu (x0,y0) toi (x1,y1) + trai tim bay."""
        for j in range(n):
            pts = []
            for i in range(21):
                k = i / 20
                x = lerp(x0, x1, k)
                y = lerp(y0, y1, k) - math.sin(k * math.pi) * 46 \
                    + math.sin(k * 9 - t * 5 + j * 2.1) * 13
                pts.append((x, y))
            for i in range(0, 20, 2):
                if (i // 2 + int(t * 3)) % 2 == 0:
                    self.line([pts[i], pts[i + 1]], col[:3] + (190,), 5)
        for j in range(3):
            k = (t * 0.45 + j / 3) % 1.0
            x = lerp(x0, x1, k)
            y = lerp(y0, y1, k) - math.sin(k * math.pi) * 46 - 16
            self.heart(x, y, 13 + 5 * math.sin(t * 6 + j), (255, 110, 160, 235))

    def heart(self, cx, cy, s, col=(255, 90, 140, 255)):
        pts = []
        for i in range(25):
            a = i / 24 * 2 * math.pi
            x = 16 * math.sin(a) ** 3
            y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) \
                - math.cos(4 * a)
            pts.append((cx + x * s / 16, cy - y * s / 16))
        self.poly(pts, col)

    def star(self, cx, cy, s, fill=(255, 198, 26, 255), rot=0.0):
        pts = []
        for i in range(10):
            a = rot - math.pi / 2 + i * math.pi / 5
            r = s if i % 2 == 0 else s * 0.46
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.poly(pts, fill)

    def steam(self, cx, cy, t, n=3, s=1.0):
        for j in range(n):
            pts = []
            for i in range(13):
                k = i / 12
                pts.append((cx + (j - (n - 1) / 2) * 34 * s
                            + math.sin(k * 6 - t * 4 + j * 2) * 10 * s,
                            cy - k * 74 * s))
            self.line(pts, (255, 255, 255, 190), int(6 * s))

    # ---- GPS hau an: thiet bi + man hinh nhieu mat
    def gps(self, cx, cy, w, mode, t, prog=1.0, label=None):
        """w = chieu rong thiet bi. mode: belly|left|right|straight|map|
        circle|happy|hungry|angry|serious|heart|star1|star5|hand|lock"""
        h = w * 1.42
        bob = math.sin(t * 3.2) * w * 0.012
        cy = cy + bob
        self.rr(cx - w / 2 + 8, cy - h / 2 + 12, cx + w / 2 + 8, cy + h / 2 + 12,
                w * 0.14, (30, 34, 48, 80))
        self.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w * 0.14,
                (38, 42, 54, 255), OUTLINE, 5)
        # ang-ten + den tin hieu
        self.line([(cx + w * 0.30, cy - h / 2), (cx + w * 0.44, cy - h / 2 - w * 0.20)],
                  OUTLINE, 6)
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        self.el(cx + w * 0.44 - 11, cy - h / 2 - w * 0.20 - 11,
                cx + w * 0.44 + 11, cy - h / 2 - w * 0.20 + 11,
                (255, int(120 + 90 * pulse), 90, 255), OUTLINE, 3)
        sx0, sy0 = cx - w * 0.42, cy - h * 0.44
        sx1, sy1 = cx + w * 0.42, cy + h * 0.34
        self.rr(sx0, sy0, sx1, sy1, w * 0.09, (196, 238, 248, 255), OUTLINE, 4)
        # nut bam duoi
        self.el(cx - w * 0.07, cy + h * 0.395, cx + w * 0.07, cy + h * 0.395 + w * 0.14,
                (255, 198, 26, 255), OUTLINE, 3)
        scx, scy = cx, (sy0 + sy1) / 2
        sw, sh = sx1 - sx0, sy1 - sy0
        u = w / 300.0  # don vi ti le

        def eyes(dy=-0.16, happy=False, angry=False, hungry=False):
            for sgn in (-1, 1):
                ex = scx + sgn * sw * 0.20
                ey = scy + sh * dy
                if happy:
                    self.arc(ex - 26 * u, ey - 20 * u, ex + 26 * u, ey + 26 * u,
                             200, 340, OUTLINE, int(9 * u))
                else:
                    self.el(ex - 25 * u, ey - 31 * u, ex + 25 * u, ey + 31 * u,
                            (255, 255, 255, 255), OUTLINE, 4)
                    lx = math.sin(t * 2.2) * 7 * u
                    ly = (10 * u if hungry else 0)
                    self.el(ex + lx - 12 * u, ey + ly - 14 * u,
                            ex + lx + 12 * u, ey + ly + 14 * u, (30, 32, 42, 255))
                    self.el(ex + lx - 5 * u, ey + ly - 10 * u,
                            ex + lx + 5 * u, ey + ly, (255, 255, 255, 255))
                if angry:
                    self.line([(ex - sgn * 30 * u, ey - 52 * u),
                               (ex + sgn * 28 * u, ey - 30 * u)], OUTLINE, int(10 * u))
                elif hungry:
                    self.line([(ex - 28 * u, ey - 44 * u), (ex, ey - 56 * u),
                               (ex + 28 * u, ey - 44 * u)], OUTLINE, int(8 * u))
            for sgn in (-1, 1):
                self.el(scx + sgn * sw * 0.34 - 20 * u, scy + sh * 0.02,
                        scx + sgn * sw * 0.34 + 20 * u, scy + sh * 0.02 + 26 * u,
                        (255, 170, 190, 200))

        if mode == "belly":
            puls = 1 + 0.07 * math.sin(t * 7)
            bw, bh = sw * 0.36 * puls, sh * 0.30 * puls
            self.el(scx - bw, scy - bh, scx + bw, scy + bh,
                    (255, 214, 170, 255), OUTLINE, 5)
            self.el(scx - 13 * u, scy - 10 * u, scx + 13 * u, scy + 16 * u,
                    (232, 170, 130, 255), OUTLINE, 3)
            self.arc(scx - bw * 0.62, scy - bh * 0.55, scx + bw * 0.62,
                     scy + bh * 0.35, 200, 340, (232, 170, 130, 255), int(7 * u))
            for i in range(3):
                k = (t * 1.8 + i / 3) % 1.0
                r = (30 + k * 62) * u
                self.arc(scx - r, scy - r, scx + r, scy + r, -50, 50,
                         (232, 64, 64, int(220 * (1 - k))), int(8 * u))
                self.arc(scx - r, scy - r, scx + r, scy + r, 130, 230,
                         (232, 64, 64, int(220 * (1 - k))), int(8 * u))
            self.text(scx, sy0 + sh * 0.10, "ỌC ỌC!", 40 * u, (232, 64, 64, 255),
                      stroke=3)
            self.text(scx, sy1 - sh * 0.09, "ĐÓI QUÁ…", 34 * u, (120, 78, 20, 255))
        elif mode in ("left", "right", "straight"):
            # duong + mui ten uon eo nhu ngui mui
            self.line([(scx, sy1 - 8), (scx, scy + sh * 0.10)], (255, 255, 255, 255),
                      int(34 * u))
            wig = math.sin(t * 5) * 10 * u
            if mode == "straight":
                tip = (scx + wig * 0.4, sy0 + sh * 0.16)
                self.line([(scx, scy + sh * 0.14), (scx + wig, scy - sh * 0.08), tip],
                          (13, 148, 138, 255), int(30 * u))
                self.poly([(tip[0] - 42 * u, tip[1] + 34 * u), (tip[0] + 42 * u, tip[1] + 34 * u),
                           (tip[0], tip[1] - 30 * u)], (13, 148, 138, 255))
            else:
                sgn = -1 if mode == "left" else 1
                tip = (scx + sgn * sw * 0.34, scy - sh * 0.18 + wig)
                self.line([(scx, scy + sh * 0.14), (scx, scy - sh * 0.16),
                           (scx + sgn * sw * 0.20, scy - sh * 0.18 + wig), tip],
                          (13, 148, 138, 255), int(30 * u))
                self.poly([(tip[0] - sgn * 6 * u, tip[1] - 44 * u),
                           (tip[0] - sgn * 6 * u, tip[1] + 44 * u),
                           (tip[0] + sgn * 48 * u, tip[1])], (13, 148, 138, 255))
            self.food(scx - sw * 0.30, sy0 + sh * 0.17, 34 * u, "cake")
            self.food(scx + sw * 0.30, sy0 + sh * 0.17, 34 * u, "pho")
            eyes(dy=0.24)
            self.arc(scx - 34 * u, scy + sh * 0.30, scx + 34 * u,
                     scy + sh * 0.30 + 52 * u, 15, 165, OUTLINE, int(9 * u))
            if label:
                self.text(scx, sy1 - sh * 0.07, label, 32 * u, (13, 110, 102, 255))
        elif mode in ("map", "circle"):
            # ban do: duong trang + icon mon an thay ten duong
            roads = [((sx0 + 14, scy + sh * 0.30), (scx - sw * 0.18, scy + sh * 0.05),
                      (scx + sw * 0.10, scy - sh * 0.12), (sx1 - 14, sy0 + sh * 0.14)),
                     ((sx0 + 20, sy0 + sh * 0.20), (scx - sw * 0.05, scy - sh * 0.02),
                      (sx1 - 20, scy + sh * 0.28)),
                     ((scx - sw * 0.30, sy1 - 12), (scx - sw * 0.05, scy + sh * 0.18),
                      (scx + sw * 0.28, sy1 - 12))]
            for rd in roads:
                self.line(list(rd), (255, 255, 255, 255), int(26 * u))
                self.line(list(rd), (255, 214, 120, 255), int(6 * u))
            if mode == "circle":
                # duong di vong tron ve dan theo prog
                pts = []
                steps = max(2, int(40 * clamp(prog)))
                for i in range(steps + 1):
                    a = -math.pi / 2 + i / 40 * 2 * math.pi * 1.15
                    pts.append((scx + math.cos(a) * sw * 0.33,
                                scy + math.sin(a) * sh * 0.30))
                self.line(pts, (232, 64, 64, 255), int(13 * u))
                ex_, ey_ = pts[-1]
                self.poly([(ex_ - 16 * u, ey_ - 20 * u), (ex_ + 26 * u, ey_),
                           (ex_ - 16 * u, ey_ + 20 * u)], (232, 64, 64, 255))
                self.text(scx, scy - 8 * u, "VÒNG!", 38 * u, (232, 64, 64, 255),
                          stroke=3)
            spots = [("cake", -0.30, -0.24, "BÁNH"), ("pho", 0.30, -0.26, "PHỞ"),
                     ("che", -0.31, 0.22, "CHÈ"), ("banhmi", 0.30, 0.24, "BÁNH MÌ"),
                     ("cake", 0.02, -0.02, "")]
            if mode == "circle":
                spots = spots[:4]
            for i, (kind, dx, dy, lab) in enumerate(spots):
                pop = clamp(prog * 5 - i) if mode == "map" else 1.0
                if pop <= 0:
                    continue
                s_ = 40 * u * (0.4 + 0.6 * ease(pop, "back"))
                fx, fy = scx + dx * sw, scy + dy * sh
                self.el(fx - s_ * 1.25, fy - s_ * 1.25, fx + s_ * 1.25,
                        fy + s_ * 1.25, (255, 255, 255, 235), OUTLINE, 3)
                self.food(fx, fy, s_ * 0.82, kind)
                if lab:
                    self.text(fx, fy + s_ * 1.55, lab, 24 * u, (90, 60, 30, 255))
            if mode == "map":
                self.text(scx, sy0 + sh * 0.08, "BẢN ĐỒ MÓN NGON", 31 * u,
                          (13, 110, 102, 255))
        elif mode in ("happy", "hungry", "angry", "serious", "heart"):
            if mode == "heart":
                eyes(happy=True)
                hs = (62 + 8 * math.sin(t * 6)) * u
                self.heart(scx, scy + sh * 0.22, hs)
                self.heart(scx - sw * 0.32, scy + sh * 0.06, 26 * u,
                           (255, 150, 190, 255))
                self.heart(scx + sw * 0.32, scy + sh * 0.06, 26 * u,
                           (255, 150, 190, 255))
            elif mode == "happy":
                eyes(happy=True)
                self.poly([(scx - 52 * u, scy + sh * 0.10), (scx + 52 * u, scy + sh * 0.10),
                           (scx + 30 * u, scy + sh * 0.30), (scx - 30 * u, scy + sh * 0.30)],
                          (120, 50, 60, 255))
                self.el(scx - 26 * u, scy + sh * 0.20, scx + 26 * u,
                        scy + sh * 0.32, (255, 130, 160, 255))
                self.food(scx - sw * 0.32, scy + sh * 0.26, 30 * u, "cake")
                self.food(scx + sw * 0.32, scy + sh * 0.26, 30 * u, "che")
            elif mode == "hungry":
                eyes(hungry=True)
                self.el(scx - 40 * u, scy + sh * 0.10, scx + 40 * u,
                        scy + sh * 0.10 + 62 * u, (120, 50, 60, 255), OUTLINE, 4)
                # luoi the ra rung rung
                tw_ = math.sin(t * 9) * 6 * u
                self.rr(scx - 22 * u + tw_, scy + sh * 0.10 + 34 * u,
                        scx + 22 * u + tw_, scy + sh * 0.10 + 108 * u, 20 * u,
                        (255, 130, 160, 255), OUTLINE, 4)
                self.line([(scx + tw_, scy + sh * 0.10 + 52 * u),
                           (scx + tw_, scy + sh * 0.10 + 92 * u)],
                          (232, 90, 130, 255), int(5 * u))
                self.text(scx, sy0 + sh * 0.10, "THƠM QUÁ!", 36 * u,
                          (232, 64, 120, 255), stroke=3)
            elif mode == "angry":
                eyes(angry=True)
                pts = [(scx - 44 * u + i * 14.6 * u,
                        scy + sh * 0.24 + (10 * u if i % 2 else -10 * u))
                       for i in range(7)]
                self.line(pts, OUTLINE, int(9 * u))
                # khoi tuc boc len
                for i in range(3):
                    k = (t * 1.4 + i / 3) % 1.0
                    px = scx + (i - 1) * sw * 0.26
                    py = sy0 + sh * 0.16 - k * sh * 0.10
                    r = (12 + k * 16) * u
                    self.el(px - r, py - r * 0.7, px + r, py + r * 0.7,
                            (200, 208, 220, int(200 * (1 - k))))
            elif mode == "serious":
                for sgn in (-1, 1):
                    ex = scx + sgn * sw * 0.20
                    ey = scy - sh * 0.14
                    self.el(ex - 25 * u, ey - 31 * u, ex + 25 * u, ey + 31 * u,
                            (255, 255, 255, 255), OUTLINE, 4)
                    self.el(ex - 12 * u, ey - 14 * u, ex + 12 * u, ey + 14 * u,
                            (30, 32, 42, 255))
                    self.line([(ex - 30 * u, ey - 48 * u), (ex + 30 * u, ey - 48 * u)],
                              OUTLINE, int(10 * u))
                self.line([(scx - 36 * u, scy + sh * 0.20), (scx + 36 * u, scy + sh * 0.20)],
                          OUTLINE, int(9 * u))
                # mui ten thang nghiem tuc
                self.line([(scx, scy + sh * 0.40), (scx, scy + sh * 0.30)],
                          (13, 148, 138, 255), int(24 * u))
                self.poly([(scx - 38 * u, scy + sh * 0.30), (scx + 38 * u, scy + sh * 0.30),
                           (scx, scy + sh * 0.30 - 44 * u)], (13, 148, 138, 255))
                self.text(scx, sy0 + sh * 0.09, "ĐÚNG GIỜ!", 34 * u,
                          (13, 110, 102, 255))
            if label:
                self.text(scx, sy1 - sh * 0.07, label, 32 * u, (90, 60, 30, 255))
        elif mode in ("star1", "star5"):
            n_fill = 1 if mode == "star1" else max(1, min(5, int(prog * 5) + 1))
            if mode == "star1":
                pop = 1 + 0.10 * math.sin(t * 5)
                self.star(scx, scy - sh * 0.10, 96 * u * pop, (255, 198, 26, 255),
                          rot=math.sin(t * 3) * 0.12)
                self.text(scx, scy + sh * 0.22, "1 SAO", 54 * u, (232, 64, 64, 255),
                          stroke=3)
                for i in range(4):
                    self.star(scx + (i - 1.5) * 62 * u, scy + sh * 0.36, 26 * u,
                              (198, 206, 218, 255))
            else:
                for i in range(5):
                    sx = scx + (i - 2) * 66 * u
                    sy = scy - sh * 0.12 + (abs(i - 2) * 16 - 16) * u
                    if i < n_fill:
                        pop = 1 + 0.12 * math.sin(t * 7 + i)
                        self.star(sx, sy, 40 * u * pop, (255, 198, 26, 255))
                    else:
                        self.star(sx, sy, 40 * u, (198, 206, 218, 255))
                eyes(dy=0.14, happy=True)
                self.arc(scx - 36 * u, scy + sh * 0.22, scx + 36 * u,
                         scy + sh * 0.22 + 54 * u, 15, 165, OUTLINE, int(9 * u))
                self.text(scx, sy0 + sh * 0.09, "5 SAO!", 40 * u,
                          (232, 150, 20, 255), stroke=3)
            if label:
                self.text(scx, sy1 - sh * 0.07, label, 30 * u, (90, 60, 30, 255))
        elif mode == "hand":
            eyes(happy=True)
            # ban tay dien tu dap tay
            hx, hy = scx, scy + sh * 0.20
            hs = 62 * u
            self.rr(hx - hs * 0.52, hy - hs * 0.25, hx + hs * 0.52, hy + hs * 0.85,
                    hs * 0.3, (255, 214, 170, 255), OUTLINE, 5)
            for i in range(4):
                fx = hx + (i - 1.5) * hs * 0.30
                fl = hs * (0.62 - abs(i - 1.5) * 0.10)
                self.rr(fx - hs * 0.13, hy - hs * 0.25 - fl, fx + hs * 0.13,
                        hy - hs * 0.05, hs * 0.13, (255, 214, 170, 255), OUTLINE, 4)
            self.rr(hx + hs * 0.42, hy + hs * 0.05, hx + hs * 0.85, hy + hs * 0.45,
                    hs * 0.18, (255, 214, 170, 255), OUTLINE, 4)
            self.text(scx, sy0 + sh * 0.09, "ĐẬP TAY!", 36 * u, (13, 110, 102, 255))
        elif mode == "lock":
            # mui ten khoa muc tieu vao tui banh
            self.food(scx, scy - sh * 0.05, 52 * u, "cake")
            for i in range(2):
                k = (t * 1.6 + i / 2) % 1.0
                r = (70 + k * 46) * u
                self.arc(scx - r, scy - sh * 0.05 - r, scx + r, scy - sh * 0.05 + r,
                         0, 360, (232, 64, 64, int(230 * (1 - k))), int(8 * u))
            for a in (45, 135, 225, 315):
                ar = math.radians(a + t * 40)
                x1 = scx + math.cos(ar) * 96 * u
                y1 = scy - sh * 0.05 + math.sin(ar) * 96 * u
                x2 = scx + math.cos(ar) * 70 * u
                y2 = scy - sh * 0.05 + math.sin(ar) * 70 * u
                self.line([(x1, y1), (x2, y2)], (232, 64, 64, 255), int(9 * u))
            eyes(dy=0.30)
            self.text(scx, sy0 + sh * 0.09, "ĐÃ KHÓA MÙI BÁNH!", 30 * u,
                      (232, 64, 64, 255))
        return (cx, cy, w, h)

    def stall(self, cx, gy, w, t, sign="BÁNH RONG"):
        """Hang banh rong: xe day mai che soc, tu kinh banh, banh xe."""
        h = w * 0.92
        top = gy - h
        self.shadow(cx, gy, w * 1.05)
        # than xe
        self.rr(cx - w / 2, gy - h * 0.52, cx + w / 2, gy - h * 0.10, 14,
                (13, 148, 138, 255), OUTLINE, 5)
        # tu kinh
        self.rr(cx - w * 0.44, gy - h * 0.86, cx + w * 0.44, gy - h * 0.52, 12,
                (210, 242, 248, 235), OUTLINE, 5)
        for row in range(2):
            yy = gy - h * (0.80 - row * 0.15)
            self.line([(cx - w * 0.44, yy + h * 0.055), (cx + w * 0.44, yy + h * 0.055)],
                      (146, 84, 52, 255), 6)
            for i in range(4):
                fx = cx - w * 0.33 + i * w * 0.22
                kind = ["cake", "slice", "cake", "che"][(i + row) % 4]
                self.food(fx, yy, w * 0.062, kind)
        self.line([(cx - w * 0.30, gy - h * 0.84), (cx - w * 0.12, gy - h * 0.56)],
                  (255, 255, 255, 170), 9)
        # cot + mai che soc
        for sgn in (-1, 1):
            self.line([(cx + sgn * w * 0.46, gy - h * 0.52),
                       (cx + sgn * w * 0.46, top + h * 0.10)], OUTLINE, 8)
        sway = math.sin(t * 2.4) * 4
        for i in range(6):
            x0 = cx - w * 0.58 + i * w * 1.16 / 6
            col = (232, 64, 64, 255) if i % 2 == 0 else (255, 252, 244, 255)
            self.poly([(x0, top + h * 0.16), (x0 + w * 1.16 / 6, top + h * 0.16),
                       (x0 + w * 1.16 / 6 + sway, top), (x0 + sway, top)], col)
            self.el(x0 + w * 1.16 / 12 - w * 0.045, top + h * 0.13,
                    x0 + w * 1.16 / 12 + w * 0.045, top + h * 0.13 + w * 0.09,
                    col, OUTLINE, 3)
        # bien hieu
        self.rr(cx - w * 0.40, gy - h * 0.40, cx + w * 0.40, gy - h * 0.18, 14,
                (255, 240, 205, 255), OUTLINE, 5)
        self.text(cx, gy - h * 0.29, sign, w * 0.105, (200, 52, 52, 255))
        # banh xe + chan chong
        for sgn in (-1, 1):
            wx = cx + sgn * w * 0.34
            self.el(wx - w * 0.085, gy - w * 0.17, wx + w * 0.085, gy,
                    (38, 42, 54, 255), OUTLINE, 4)
            self.el(wx - w * 0.035, gy - w * 0.12, wx + w * 0.035, gy - w * 0.05,
                    (205, 216, 228, 255), OUTLINE, 3)
        self.line([(cx - w * 0.52, gy - h * 0.30), (cx - w * 0.66, gy - h * 0.34)],
                  OUTLINE, 8)
        self.steam(cx, top - 6, t, n=3, s=w / 380)
        return top

    def cake_bag(self, cx, cy, s, t, swing=0.0):
        """Tui banh: s = chieu rong. swing goc lac (rad)."""
        dx = math.sin(swing) * s * 0.35
        top_y = cy - s * 0.72
        # quai xach
        self.arc(cx - s * 0.20 + dx * 0.3, top_y - s * 0.34, cx + s * 0.20 + dx * 0.3,
                 top_y + s * 0.18, 180, 360, (146, 84, 52, 255), 7)
        # than tui mo trong thay banh
        self.poly([(cx - s * 0.34 + dx * 0.5, top_y), (cx + s * 0.34 + dx * 0.5, top_y),
                   (cx + s * 0.50 + dx, cy + s * 0.72), (cx - s * 0.50 + dx, cy + s * 0.72)],
                  (255, 236, 210, 235))
        for (fx, fy, kind, fs) in [(-0.20, 0.28, "cake", 0.20), (0.22, 0.34, "slice", 0.19),
                                   (0.0, -0.08, "cake", 0.22), (-0.24, -0.34, "che", 0.16),
                                   (0.26, -0.30, "cake", 0.17)]:
            self.food(cx + fx * s + dx * (0.6 + fy * 0.5), cy + fy * s, s * fs, kind)
        # nep gap + day buoc
        self.rr(cx - s * 0.36 + dx * 0.5, top_y - s * 0.07, cx + s * 0.36 + dx * 0.5,
                top_y + s * 0.09, s * 0.05, (232, 130, 30, 255), OUTLINE, 4)
        self.el(cx - s * 0.09 + dx * 0.5, top_y - s * 0.10, cx + s * 0.09 + dx * 0.5,
                top_y + s * 0.08, (232, 64, 64, 255), OUTLINE, 3)
        self.steam(cx + dx * 0.5, top_y - s * 0.16, t, n=2, s=s / 240)

    def clock(self, cx, cy, r, t, prog=0.0):
        self.el(cx - r, cy - r, cx + r, cy + r, (255, 252, 244, 255), OUTLINE, 6)
        self.el(cx - r * 0.88, cy - r * 0.88, cx + r * 0.88, cy + r * 0.88,
                (255, 240, 205, 255))
        for i in range(12):
            a = i * math.pi / 6
            x1, y1 = cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74
            x2, y2 = cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86
            self.line([(x1, y1), (x2, y2)], OUTLINE, 6 if i % 3 == 0 else 3)
        # kim gio/phut tien dan + kim giay tich tac
        ha = -math.pi / 2 + (0.55 + prog * 0.5) * math.pi
        ma = -math.pi / 2 + (0.1 + prog * 2.2) * math.pi
        sa = -math.pi / 2 + (int(t * 2) % 60) / 60 * 2 * math.pi
        self.line([(cx, cy), (cx + math.cos(ha) * r * 0.48, cy + math.sin(ha) * r * 0.48)],
                  OUTLINE, 11)
        self.line([(cx, cy), (cx + math.cos(ma) * r * 0.70, cy + math.sin(ma) * r * 0.70)],
                  (13, 148, 138, 255), 8)
        self.line([(cx, cy), (cx + math.cos(sa) * r * 0.80, cy + math.sin(sa) * r * 0.80)],
                  (232, 64, 64, 255), 4)
        self.el(cx - 11, cy - 11, cx + 11, cy + 11, (232, 64, 64, 255), OUTLINE, 3)

    def parked_scooter(self, gx, gy, length=380, wheel=0.6):
        img, a = cached(("scooter", int(length), round(wheel % 6.28, 1)),
                        lambda: draw_scooter(int(length * S), wheel_angle=wheel))
        self.shadow(gx, gy, length * 0.9)
        self.paste(img, a, gx, gy)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {
    1: ((360, 660, 1.18), (350, 680, 1.26)),
    2: ((360, 720, 1.05), (330, 720, 1.12)),
    3: ((360, 680, 1.10), (360, 660, 1.18)),
    4: ((360, 700, 1.08), (370, 690, 1.15)),
    5: ((360, 720, 1.0), (360, 700, 1.06)),
    6: ((360, 710, 1.06), (340, 700, 1.13)),
    7: ((360, 680, 1.12), (350, 670, 1.20)),
    8: ((370, 700, 1.10), (390, 690, 1.18)),
    9: ((360, 710, 1.04), (370, 700, 1.12)),
    10: ((360, 680, 1.12), (370, 670, 1.20)),
    11: ((360, 710, 1.04), (360, 700, 1.10)),
    12: ((360, 720, 1.05), (360, 710, 1.12)),
    13: ((360, 700, 1.08), (360, 690, 1.16)),
    14: ((360, 680, 1.10), (360, 670, 1.20)),
    15: ((360, 690, 1.08), (370, 680, 1.16)),
    16: ((360, 690, 1.08), (360, 680, 1.15)),
    17: ((360, 680, 1.10), (360, 670, 1.18)),
    18: ((360, 710, 1.06), (360, 700, 1.0)),
}


def convoy(st, t, cx=360, gy=1046, h=400, exprs=("cuoi", "cuoi", "cuoi"),
           poses=("grip", "grip", "grip"), spread=215, wheel=None, bob=5.0,
           order=("na", "tu", "bap")):
    """Doan 3 xe: Na trai, Tu giua dan dau (to hon), Bap phai."""
    if wheel is None:
        wheel = t * 7.0
    pos = {"na": (cx - spread, gy - 26, h * 0.88),
           "tu": (cx, gy, h),
           "bap": (cx + spread, gy - 26, h * 0.88)}
    em = dict(zip(order, exprs)) if False else None
    expr_map = {"tu": exprs[0], "na": exprs[1], "bap": exprs[2]}
    pose_map = {"tu": poses[0], "na": poses[1], "bap": poses[2]}
    for kind in ("na", "bap", "tu"):
        gx, gy_, hh = pos[kind]
        b = math.sin(t * 6.5 + gx * 0.02) * bob
        st.exhaust(gx - hh * 0.42, gy_ + b, t + gx * 0.01, n=3, big=0.8)
        st.rider(kind, gx, gy_ + b, hh, expr=expr_map[kind],
                 pose=pose_map[kind], blink=blink_at(t, gx * 0.01),
                 look=0.6, wheel=wheel)
    return pos


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]               # thoi gian trong canh
    dur = sc["end"] - sc["start"]
    k = clamp(lt / dur)

    # nen theo canh + cuon khi chay xe
    if sn in (11, 12, 13, 14, 17, 18):
        variant = "diemhen"
    elif sn == 9:
        variant = "exit"
    else:
        variant = "phoco"
    scroll = 0
    if sn == 2:
        scroll = lt * 130
    elif sn == 5:
        scroll = lt * 210
    elif sn == 9:
        scroll = lt * 330
    elif sn == 11:
        scroll = lt * 240
    elif sn == 18:
        scroll = max(0.0, lt - 3.5) * 260
    st = Stage(_bg(variant, scroll))
    st.clouds(t)
    gy = 1046

    if sn == 1:
        # can GPS bung doi + Tu ngac nhin
        st.rider("tu", 512, gy, 430, expr="ngac", pose="point",
                 blink=blink_at(t), look=-1.0, wheel=0.6)
        gx = 262 + math.sin(t * 9) * 4
        st.gps(gx, 620, 330, "belly", t)
        st.smell(430, 700, 330, 600, t, n=2)
        st.badge(360, 300, "BỤNG ĐÓI TRÊN GPS?!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3)))
    elif sn == 2:
        # GPS chi re trai -> hang banh hien ra
        turn = seg(lt, 1.2, 4.2)
        cx = lerp(400, 300, turn)
        stall_x = lerp(980, 545, seg(lt, 3.4, 6.4))
        st.stall(stall_x, 1010, 330, t)
        st.co_ban_banh(stall_x + 105, 1010, 300, expr="cuoi",
                       pose="wave_a" if math.sin(t * 6) > 0 else "wave_b",
                       blink=blink_at(t, 0.4))
        convoy(st, t, cx=cx - 30, gy=gy, h=390, exprs=("ngac", "lo", "cuoi"),
               spread=185)
        st.gps(cx + 128, 742, 118, "left", t, label="30m")
        st.smell(stall_x - 60, 760, cx + 150, 720, t, n=3)
        if lt > 5.2:
            st.badge(250, 330, "HÀNG BÁNH KÌA!", 40, (232, 130, 30, 255),
                     pop=abs(math.sin(t * 4)))
    elif sn == 3:
        # Na soi ban do toan mon an
        st.person("na", 150, gy, 440, expr="ngac", pose="point",
                  blink=blink_at(t), look=1.0)
        st.tu(578, gy, 430, expr="lo", pose="scratch", blink=blink_at(t, 0.3),
              look=-1.0)
        st.gps(362, 612, 348, "map", t, prog=seg(lt, 0.4, 4.6))
        st.badge(360, 282, "BẢN ĐỒ CHỌN ĐƯỜNG THEO MÙI!", 37,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3)) * 0.6)
    elif sn == 4:
        # Bap reo, GPS mat cuoi
        jump = abs(math.sin(t * 5.2)) * 34
        st.person("bap", 252, gy - jump, 450, expr="tit", pose="cheer",
                  blink=0, squash=1.0 - 0.05 * math.sin(t * 10.4))
        st.rider("tu", 96, gy, 340, expr="cuoi", pose="grip",
                 blink=blink_at(t), look=1.0, wheel=0.6)
        st.gps(540, 600, 300, "happy", t)
        st.smell(470, 700, 330, 640, t, n=2)
        for i in range(5):
            fx = 120 + i * 128
            fy = 412 + math.sin(t * 3 + i * 1.6) * 20
            st.food(fx, fy, 40, ["cake", "pho", "che", "banhmi", "cake"][i])
        st.badge(360, 252, "GPS MÊ ĂN GIỐNG BẮP!", 40, (255, 138, 42, 255),
                 pop=abs(math.sin(t * 4)))
    elif sn == 5:
        # doan xe vong quanh pho, bien pho lap lai
        ang = lt / dur * 2 * math.pi * 1.6
        cx = 360 + math.cos(ang) * 120
        cyy = gy + math.sin(ang) * 20
        stall_x = ((1020 - lt * 250) % 1280) - 260
        st.stall(stall_x, 990, 300, t)
        convoy(st, t, cx=cx, gy=cyy, h=380, exprs=("lo", "lo", "cuoi"),
               spread=195)
        st.gps(cx + 122, cyy - 300, 112, "right", t)
        vong = min(4, int(lt / dur * 4) + 1)
        st.badge(360, 318, f"VÒNG {vong} QUANH PHỐ CỔ!", 42,
                 (232, 64, 64, 255), pop=abs(math.sin(t * 3.4)))
        # mui ten vong tron tren troi
        st.arc(272, 392, 448, 548, -160 + (t * 130) % 360, 60 + (t * 130) % 360,
               (232, 64, 64, 235), 11)
    elif sn == 6:
        # co ban banh vay, Bap mua tui banh to an
        st.stall(218, 1022, 350, t)
        st.rider("tu", 112, gy, 330, expr="ngac", pose="grip",
                 blink=blink_at(t), look=1.0, wheel=0.6)
        st.co_ban_banh(458, gy, 430, expr="tit",
                       pose="wave_a" if math.sin(t * 6) > 0 else "wave_b",
                       blink=0, look=-0.8)
        chew = math.sin(t * 8) * 8
        st.person("bap", 640, gy, 410, expr="tit", pose="eat", blink=0,
                  squash=1.0 + 0.02 * math.sin(t * 8))
        st.cake_bag(622, 876, 186, t, swing=math.sin(t * 3) * 0.08)
        st.food(596, 742 + chew, 34, "slice")
        st.badge(360, 300, "ĐI NGANG 4 LẦN RỒI!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)))
    elif sn == 7:
        # GPS chi toan mon, duong vong tron; Tu om dau
        st.tu(140, gy, 440, expr="lo", pose="scratch", blink=blink_at(t),
              look=1.0)
        st.person("na", 592, gy, 430, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.3), look=-1.0)
        st.gps(364, 606, 350, "circle", t, prog=seg(lt, 0.5, 6.5))
        st.bubble(168, 430, "CHÈ RỒI PHỞ?!", 32, tail=(205, 520))
        st.badge(360, 268, "CHỈ ĐƯỜNG TOÀN MÓN ĂN!", 40, (232, 64, 120, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.7)
    elif sn == 8:
        # Na treo tui banh len xe dan doan, GPS khoa mui
        st.rider("tu", 392, gy, 440, expr="cuoi", pose="grip",
                 blink=blink_at(t), look=-0.6, wheel=0.6)
        st.person("na", 168, gy, 440, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.3), look=1.0)
        hang = seg(lt, 1.4, 4.6)
        bag_x = lerp(300, 596, hang)
        bag_y = lerp(760, 806, hang) - math.sin(hang * math.pi) * 130
        swing = math.sin(t * 4.2) * 0.16 * hang
        if hang > 0.02:
            st.line([(bag_x, bag_y - 92), (574, 700)], (146, 84, 52, 255), 6)
        st.cake_bag(bag_x, bag_y, 216, t, swing=swing)
        mode = "lock" if lt > 4.8 else "hungry"
        st.gps(178, 520, 252, mode, t)
        if lt > 4.8:
            st.smell(bag_x - 40, bag_y - 90, 270, 500, t, n=3)
            st.sparkles(bag_x, bag_y - 40, t, n=8, rad=130)
            st.badge(452, 302, "TREO BÁNH Ở XE DẪN ĐOÀN!", 38,
                     (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 9:
        # phong thang ra khoi pho, GPS bam theo banh
        st.speed_lines(t)
        convoy(st, t, cx=330, gy=gy, h=410, exprs=("cuoi", "cuoi", "tit"),
               spread=205, bob=7.0)
        swing = math.sin(t * 5.4) * 0.24
        st.line([(548, 742), (556, 796)], (146, 84, 52, 255), 6)
        st.cake_bag(540 + math.sin(t * 5.4) * 14, 884, 190, t, swing=swing)
        st.gps(452, 716, 122, "straight", t)
        st.smell(540, 800, 480, 700, t, n=2)
        st.badge(360, 392, "ĐI THẲNG RA KHỎI PHỐ!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 4)) * 0.6)
    elif sn == 10:
        # Bap lo GPS an het banh
        st.person("bap", 148, gy, 440, expr="lo", pose="point",
                  blink=blink_at(t), look=1.0)
        swing = math.sin(t * 3.8) * 0.20
        st.line([(352, 452), (352 + math.sin(t * 3.8) * 26, 540)],
                (146, 84, 52, 255), 7)
        st.cake_bag(352 + math.sin(t * 3.8) * 34, 648, 252, t, swing=swing)
        st.gps(574, 620, 282, "hungry", t)
        st.smell(440, 580, 520, 600, t, n=3)
        st.badge(330, 302, "GPS ĂN HẾT BÁNH THÌ SAO?", 38, (255, 138, 42, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    elif sn == 11:
        # dich den hien ra, doan reo
        gate_k = seg(lt, 0.6, 6.0)
        gw = lerp(150, 330, gate_k)
        gx = 360
        gy_top = lerp(560, 430, gate_k)
        for sgn in (-1, 1):
            st.rr(gx + sgn * gw - 20, gy_top, gx + sgn * gw + 20, 940, 12,
                  (13, 148, 138, 255), OUTLINE, 4)
            st.poly([(gx + sgn * gw, gy_top - 96), (gx + sgn * gw, gy_top - 34),
                     (gx + sgn * gw + sgn * 74, gy_top - 65)],
                    (232, 64, 64, 255))
        st.rr(gx - gw - 34, gy_top - 44, gx + gw + 34, gy_top + 30, 18,
              (255, 240, 205, 255), OUTLINE, 5)
        st.text(gx, gy_top - 7, "ĐIỂM HẸN", 52 * gate_k + 18, (13, 110, 102, 255))
        cheer = lt > 6.4
        convoy(st, t, cx=360, gy=gy, h=400,
               exprs=("tit", "tit", "tit") if cheer else ("cuoi", "cuoi", "cuoi"),
               poses=("cheer", "cheer", "cheer") if cheer else ("grip",) * 3,
               spread=205, bob=9.0 if cheer else 5.0)
        st.gps(486, 736, 118, "straight", t, label="TỚI NƠI!")
        if cheer:
            st.sparkles(360, 520, t, n=10, rad=210)
            st.badge(360, 300, "SẮP TỚI NƠI RỒI!", 42, (232, 150, 20, 255),
                     pop=abs(math.sin(t * 4.4)))
    elif sn == 12:
        # toi noi, thao tui banh, Bap om kho bau
        st.parked_scooter(120, gy + 6, 330)
        st.parked_scooter(612, gy + 6, 330)
        st.tu(300, gy, 440, expr="tit", pose="wide", blink=0)
        st.person("na", 540, gy, 420, expr="tit", pose="hold", blink=0,
                  look=-0.8)
        hug_bob = math.sin(t * 4.6) * 7
        st.person("bap", 128, gy + hug_bob * 0.4, 400, expr="tit", pose="hug",
                  blink=0)
        lower = seg(lt, 0.8, 3.6)
        bag_y = lerp(700, 850 + hug_bob, lower)
        bag_x = lerp(430, 150, lower)
        st.cake_bag(bag_x, bag_y, 224, t, swing=math.sin(t * 3) * 0.07)
        st.badge(360, 316, "TỚI NƠI RỒI!", 46, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 4)))
        st.sparkles(360, 560, t, n=8, rad=200)
    elif sn == 13:
        # chia banh, GPS trai tim
        st.person("na", 360, gy, 450, expr="cuoi", pose="hold",
                  blink=blink_at(t))
        st.tu(128, gy, 420, expr="tit", pose="hold", blink=0, look=0.8)
        st.person("bap", 596, gy, 420, expr="tit", pose="hold", blink=0,
                  look=-0.8)
        st.cake_bag(360, 902, 206, t, swing=math.sin(t * 2.6) * 0.05)
        for i, (tx, ty) in enumerate([(150, 760), (574, 760), (360, 700)]):
            fk = (lt * 0.55 + i / 3) % 1.0
            fx = lerp(360, tx, fk)
            fy = lerp(790, ty, fk) - math.sin(fk * math.pi) * 90
            st.food(fx, fy, 36, "slice")
        st.gps(360, 438, 216, "heart", t)
        st.badge(360, 272, "CHIA BÁNH ĂN MỪNG!", 42, (232, 64, 120, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 14:
        # GPS cham 1 sao gian doi
        shake = math.sin(t * 22) * 3 if lt < 4 else 0
        st.gps(360 + shake, 552, 340, "star1", t, label="KHÔNG MỜI TÔI ĂN!")
        laugh = lt > 5.4
        lb = abs(math.sin(t * 6)) * 14 if laugh else 0
        st.tu(122, gy - lb, 410, expr="tit" if laugh else "ngac",
              pose="wide" if laugh else "point", blink=0 if laugh else blink_at(t),
              look=1.0)
        st.person("na", 360, gy - lb * 0.7, 400, expr="tit" if laugh else "ngac",
                  pose="hold", blink=0, look=0.0)
        st.person("bap", 600, gy - lb, 410, expr="tit" if laugh else "ngac",
                  pose="wide" if laugh else "hungry", blink=0, look=-1.0)
        st.badge(360, 272, "GPS CHẤM 1 SAO?!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)))
    elif sn == 15:
        # Bap dap tay voi GPS
        slap = seg(lt, 2.2, 3.0)
        bx = lerp(222, 302, slap)
        st.person("bap", bx, gy, 460, expr="tit", pose="highfive", blink=0,
                  look=1.0)
        st.gps(528, 596, 312, "hand", t)
        if 2.9 < lt < 6.5:
            k = clamp((lt - 2.9) / 0.5)
            st.sparkles(452, 596, t, n=10, rad=70 + 60 * k,
                        col=(255, 198, 26, 255))
            st.badge(436, 398, "BỐP!", 44, (232, 130, 30, 255),
                     pop=1 - k * 0.5)
        st.badge(330, 292, "ĐỘI ĂN VẶT VÔ ĐỊCH!", 42, (255, 138, 42, 255),
                 pop=abs(math.sin(t * 4)) * 0.7)
        st.food(120, 470 + math.sin(t * 3) * 16, 42, "cake")
        st.food(640, 860 + math.sin(t * 3.4) * 14, 40, "che")
    elif sn == 16:
        # Na chi dong ho, GPS nghiem tuc
        st.person("na", 146, gy, 450, expr="cuoi", pose="point",
                  blink=blink_at(t), look=1.0)
        st.clock(372, 540, 138, t, prog=k)
        st.gps(618, 742, 196, "serious", t)
        nod = math.sin(t * 3.4) * 6
        st.tu(492, gy + nod * 0.3, 400, expr="cuoi", pose="hold",
              blink=blink_at(t, 0.3), look=-0.8, squash=1.0 + nod * 0.002)
        st.badge(330, 296, "ĐÚNG GIỜ MỚI LÀ ĐỘI TRƯỞNG!", 37,
                 (150, 110, 230, 255), pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 17:
        # Bap moi GPS mieng banh, doi 5 sao
        st.person("bap", 170, gy, 450, expr="tit", pose="point", blink=0,
                  look=1.0)
        offer = seg(lt, 0.8, 3.2)
        cake_x = lerp(300, 408, offer)
        cake_y = lerp(760, 640, offer) + math.sin(t * 4) * 6
        st.food(cake_x, cake_y, 52, "slice")
        mode = "star5" if lt > 3.4 else "angry"
        st.gps(556, 600, 300, mode, t, prog=seg(lt, 3.4, 7.6),
               label="CẢM ƠN BẮP!" if lt > 3.4 else None)
        if lt > 3.4:
            st.sparkles(556, 540, t, n=10, rad=190)
            st.smell(cake_x + 30, cake_y - 30, 500, 560, t, n=2)
        st.badge(320, 292, "MỜI GPS MỘT MIẾNG NÈ!", 40, (232, 64, 120, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 18:
        # ket: ca doan lan banh, xe tren mu bip
        go = seg(lt, 3.6, 7.6)
        cx = lerp(320, 392, go)
        convoy(st, t, cx=cx, gy=gy, h=410, exprs=("tit", "tit", "tit"),
               poses=("wave_a" if math.sin(t * 6) > 0 else "wave_b",
                      "grip", "cheer"),
               spread=188, bob=6.0)
        st.gps(cx + 128, 720, 122, "happy", t)
        st.cake_bag(cx + 226, 880, 164, t, swing=math.sin(t * 5) * 0.18)
        if lt > 1.0:
            st.rings(cx - 24, 596, t, col=(255, 198, 26, 255), n=2, r0=52)
            st.bubble(cx - 150, 500, "BÍP BÍP!", 36, tail=(cx - 60, 560))
        if lt > 5.2:
            pop = seg(lt, 5.2, 5.9, "back")
            st.badge(360, 360, "GPS MÊ ĂN VẶT", int(54 * pop) + 8,
                     (232, 64, 64, 255))
            st.badge(360, 452, "XE36 • HẸN GẶP LẠI!", 36, (13, 148, 138, 255))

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
    # pill XE36 + ten tap
    f = ImageFont.truetype(FONT_B, 15)
    txt = "XE36 • GPS MÊ ĂN VẶT"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 20, 34, 225), outline=(255, 214, 64, 255),
                        width=2)
    d.text((28, 20), txt, font=f, fill=(255, 240, 205, 255))
    if t < 5.0:
        txt2 = "bản chờ giọng TTS"
        tw2 = d.textlength(txt2, font=f)
        d.rounded_rectangle([W - tw2 - 42, 12, W - 14, 46], radius=17,
                            fill=(232, 64, 64, 230), outline=(255, 255, 255, 255),
                            width=2)
        d.text((W - tw2 - 28, 20), txt2, font=f, fill=(255, 255, 255, 255))
    # phu de dot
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
    d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 40], radius=15, fill=col + (255,))
    d.text((41, y0 + 15), name, font=f_name, fill=(24, 28, 40, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f_txt)
        d.text(((W - tw) / 2, y0 + 48 + i * 27), ln, font=f_txt,
               fill=(255, 255, 255, 255), stroke_width=2,
               stroke_fill=(0, 0, 0, 255))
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
    rng = np.random.default_rng(36)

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

    def stomach(t0, gain=0.30):
        """Bung GPS keu oc oc dien tu."""
        for i in range(3):
            add(tone(110 - i * 14, 62, 0.34, gain, "sine", decay=0.16),
                t0 + i * 0.42)
            add(tone(660 - i * 90, 420, 0.12, gain * 0.35, "square", decay=0.06),
                t0 + i * 0.42 + 0.05)
            add(noise(0.22, 0.10, lp=36, decay=0.10), t0 + i * 0.42)

    def gps_beep(t0, count=2, gain=0.13, freq=1175):
        for i in range(count):
            add(tone(freq, freq, 0.11, gain, "square", decay=0.07), t0 + i * 0.17)

    def rustle(t0, dur=0.9, gain=0.13):
        """Tui banh sot soat."""
        add(noise(dur, gain, sweep=(4, 2)), t0)
        for i in range(5):
            add(noise(0.10, gain * 0.9, lp=3, decay=0.05), t0 + i * dur / 5)

    def brake(t0, dur=0.8):
        add(tone(2400, 1500, dur, 0.09, "sine", decay=dur * 0.6), t0)
        add(noise(dur, 0.11, sweep=(8, 60)), t0)

    def slap(t0):
        add(noise(0.12, 0.34, lp=6, decay=0.05), t0)
        add(tone(300, 120, 0.14, 0.26, "sine", decay=0.06), t0)

    # ---------- nhac nen ke thua NHAC-036 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-036*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.85), (32, 1.0), (51, 1.08), (70, 0.95), (89, 0.85),
                     (108, 0.72), (127, 0.85), (145, 0.95), (162, 0.9)]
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

    # ---------- SFX/NCH ke thua xe36
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-141*.wav", 0.3, 0.9)          # mo man GPS bung doi
    asset_at("assets/sfx/SFX-142*.wav", 13.2, 0.85)        # luat kich hoat ban do mui
    asset_at("assets/sfx/SFX-143*.wav", 51.2, 0.85)        # rac roi leo thang vong tron
    asset_at("assets/sfx/SFX-144*.wav", 145.2, 0.9)        # chot hai 5 sao
    asset_at("assets/nhac-chuyen/NCH-006*.wav", 157.6, 0.6)  # ket tap

    # ---------- SFX synth theo canh
    stomach(0.5)                                           # 1 bung GPS
    gps_beep(2.2, 2)
    engine(3.4, 5.5, 70, 120, 0.22, pan=-0.2)              # 2 re trai
    gps_beep(3.6, 3, freq=1318)
    brake(8.6, 0.7)
    ting(9.4, 0.14, 1568)
    arp(10.0, [659, 784, 988], 0.13, 0.11)
    for i in range(5):                                     # 3 icon mon an pop
        pop(13.8 + i * 0.85, 0.24, pan=-0.5 + i * 0.25)
        ting(13.9 + i * 0.85, 0.09, 1318 + i * 140)
    stomach(24.0, 0.24)                                    # 4 Bap + GPS doi
    arp(22.6, [784, 988, 1175, 1568], 0.13, 0.12)
    for i in range(4):
        pop(26.0 + i * 1.3, 0.20, pan=-0.6 + i * 0.4)
    engine(32.4, 8.2, 66, 96, 0.22)                        # 5 vong quanh pho
    for i in range(4):
        ting(33.4 + i * 2.1, 0.10, 1046, pan=-0.4 + i * 0.27)
        honk(34.2 + i * 2.1, 0.10, count=1, pan=0.4 - i * 0.27, base=700)
    ting(41.6, 0.15, 1760, pan=0.4)                        # 6 chuong hang banh
    rustle(43.0, 1.2, 0.15)
    for i in range(6):                                     # Bap an nhai
        pop(44.4 + i * 0.85, 0.17, pan=-0.5)
    arp(48.6, [659, 784, 988], 0.14, 0.11)
    gps_beep(51.6, 4, freq=1479)                           # 7 GPS chi mon
    stomach(54.5, 0.22)
    arp(57.0, [988, 784, 659, 523], 0.16, 0.10)
    rustle(61.6, 2.6, 0.15)                                # 8 treo tui banh
    gps_beep(65.0, 3, freq=1760)
    ting(65.6, 0.16, 2093)
    ting(66.3, 0.14, 2349)
    arp(66.8, [784, 988, 1175], 0.13, 0.12)
    engine(70.4, 8.0, 78, 168, 0.28, pan=0.2)              # 9 phong thang
    add(noise(6.5, 0.10, sweep=(30, 90)), 71.0)            # gio vu vu
    gps_beep(72.0, 2, freq=1318)
    stomach(80.5)                                          # 10 bung GPS them
    stomach(84.5, 0.26)
    rustle(82.0, 1.4, 0.12)
    engine(89.4, 6.4, 72, 128, 0.24)                       # 11 sap toi noi
    gps_beep(90.0, 3, freq=1568)
    arp(95.8, [659, 784, 988, 1175, 1568], 0.13, 0.13)
    brake(98.4, 0.9)                                       # 12 toi noi
    engine(98.2, 1.8, 84, 50, 0.18)
    rustle(100.0, 1.6, 0.14)
    arp(103.0, [784, 988, 1175], 0.15, 0.12)
    rustle(108.6, 2.0, 0.15)                               # 13 chia banh
    for i in range(4):
        pop(110.0 + i * 1.4, 0.18, pan=-0.6 + i * 0.4)
        ting(110.2 + i * 1.4, 0.09, 1568 + i * 160)
    add(tone(880, 440, 0.7, 0.16, "sine", decay=0.4), 117.4)   # 14 ting buon 1 sao
    ting(117.4, 0.10, 880)
    stomach(120.0, 0.20)
    arp(124.0, [523, 659, 784], 0.15, 0.10)
    slap(129.9)                                            # 15 dap tay
    gps_beep(130.3, 2, freq=1760)
    arp(131.0, [784, 988, 1175, 1568], 0.12, 0.12)
    for i in range(16):                                    # 16 tich tac dong ho
        add(tone(1900, 1900, 0.05, 0.07, "square", decay=0.03),
            136.5 + i * 0.5, pan=0.2 if i % 2 else -0.2)
    gps_beep(142.0, 2, freq=1046)
    rustle(145.8, 1.2, 0.13)                               # 17 moi banh
    for i in range(5):                                     # 5 sao ting ting
        ting(148.6 + i * 0.75, 0.15, 1318 + i * 220, pan=-0.5 + i * 0.25)
    arp(152.6, [784, 988, 1175, 1568], 0.13, 0.12)
    honk(155.2, 0.20, count=2, base=880)                   # 18 xe tren mu bip
    engine(157.8, 3.8, 76, 142, 0.24, pan=0.2)
    arp(158.6, [659, 784, 988, 1175], 0.15, 0.13)
    arp(159.8, [784, 988, 1175, 1568], 0.15, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.2, 0.11, "pluck", decay=1.0), 159.9)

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
    img = draw_frame(1.6, overlay=False).resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 124)
    for i, (txt, col) in enumerate((("GPS MÊ", (255, 214, 64)),
                                    ("ĂN VẶT!", (255, 255, 255)),
                                    ("1 SAO?!", (255, 120, 150)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 52 + i * 124), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE36", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "BẢN ĐỒ CHỌN ĐƯỜNG THEO MÙI BÁNH!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 148, 138, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE36.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE36"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE36.mp4", "srt": "XE36.srt",
                    "thumbnail": "XE36.jpg", "seo_json": "XE36-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE36.json",
                    "engine": "engine/render_xe36.py"}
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
            [1.6, 8, 17, 27, 36, 46, 55, 66, 74, 84, 93, 103, 112, 121,
             131, 140, 150, 159]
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
