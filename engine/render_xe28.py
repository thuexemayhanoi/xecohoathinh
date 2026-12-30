"""Render tron tap XE28 "Tac duong vi chinh minh" (163s, 18 canh, kich-ban/XE28.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE12).
20 -> 21 -> 40 ban sao Tu cung nga tu, Na doi lich hen (gach quan ca phe ->
hen ngay nga tu), ban sao tan dan, mot Tu cuoi dung nham nga tu.
Camera zoom/pan that tung canh, phu de dot + SRT.
Am thanh: nhac nen NHAC-028 (assets/nhac, loop crossfade) + SFX synth (numpy)
+ SFX/NCH ke thua xe28. GIONG THOAI: HOLD cho TTS tieng Viet (mux sau,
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
from chars import draw_person, draw_cake_box
from render_xe01 import clamp, lerp, ease, seg, track

# Nguoi hen Tu: toc duoi ngua, ao hong sen, khong kinh (kinh chi cua Na)
chars.DESIGNS["hen"] = dict(top=(244, 114, 182, 255), top_sh=(219, 84, 152, 255),
                            pants=(96, 64, 140, 255), shoe=(255, 255, 255, 255),
                            hair="ponytail", chubby=0.95, skin=(255, 210, 178, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE28.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Người hẹn Tú": (255, 150, 200), "Tú bản sao": (255, 224, 110)}


def D(v):
    return v * S


# ---------------------------------------------------------------- cache sprite
_cache = {}


def cached(key, fn):
    if key not in _cache:
        if len(_cache) > 900:
            _cache.clear()
        _cache[key] = fn()
    return _cache[key]


def r2(v, step=0.02):
    return round(v / step) * step


POSES = {  # (hand_l, hand_r) theo he toa do nhan vat
    "grip":    ((-0.30, 0.42), (0.40, 0.52)),
    "license": ((-0.30, 0.42), (0.48, 1.00)),
    "phone":   ((-0.30, 0.42), (0.31, 0.83)),
    "wave_a":  ((-0.30, 0.42), (0.44, 0.95)),
    "wave_b":  ((-0.30, 0.42), (0.54, 0.88)),
    "scratch": ((-0.30, 0.40), (0.16, 1.00)),
    "wide":    ((-0.50, 0.74), (0.50, 0.74)),
    "point":   ((-0.30, 0.40), (0.54, 0.64)),
    "hungry":  ((-0.36, 0.58), (0.38, 0.58)),
    "count":   ((-0.34, 0.52), (0.50, 0.80)),
    "hold":    ((-0.26, 0.50), (0.26, 0.50)),
    "rub":     ((-0.16, 0.82), (0.16, 0.82)),
    "pat":     ((-0.30, 0.40), (0.48, 0.58)),
    "cheer":   ((-0.48, 0.92), (0.48, 0.92)),
}


def _prop_on_sprite(img, kind, hx, hy, h):
    """Ve dao cu tai tay (hx,hy px trong sprite), h = chieu cao nhan vat px."""
    d = ImageDraw.Draw(img, "RGBA")
    if kind == "license":
        wdt, hgt = h * 0.46, h * 0.32
        x0, y0 = hx - wdt * 0.20, hy - hgt * 1.15
        d.rounded_rectangle([x0, y0, x0 + wdt, y0 + hgt], radius=h * 0.03,
                            fill=(255, 255, 255, 255), outline=OUTLINE,
                            width=max(1, int(h * 0.012)))
        d.rectangle([x0, y0, x0 + wdt, y0 + hgt * 0.34], fill=(32, 116, 214, 255))
        d.ellipse([x0 + wdt * 0.08, y0 + hgt * 0.44, x0 + wdt * 0.38,
                   y0 + hgt * 0.88], fill=(255, 214, 150, 255), outline=OUTLINE,
                  width=max(1, int(h * 0.008)))
        for i in range(3):
            yy = y0 + hgt * (0.50 + i * 0.16)
            d.line([(x0 + wdt * 0.46, yy), (x0 + wdt * 0.92, yy)],
                   fill=(90, 100, 120, 255), width=max(1, int(h * 0.014)))
    elif kind == "phone":
        wdt, hgt = h * 0.13, h * 0.24
        x0, y0 = hx - wdt / 2, hy - hgt * 0.72
        d.rounded_rectangle([x0, y0, x0 + wdt, y0 + hgt], radius=h * 0.025,
                            fill=(38, 42, 54, 255), outline=OUTLINE,
                            width=max(1, int(h * 0.01)))
        d.rounded_rectangle([x0 + wdt * 0.14, y0 + hgt * 0.10,
                             x0 + wdt * 0.86, y0 + hgt * 0.82],
                            radius=h * 0.015, fill=(170, 230, 245, 255))
        d.ellipse([hx - h * 0.018, y0 + hgt * 0.88, hx + h * 0.018,
                   y0 + hgt * 0.88 + h * 0.036], fill=(255, 255, 255, 255))


def rider_sprite(h, expr="cuoi", pose="grip", blink=0, look=0.0, wheel=0.6,
                 alpha=1.0):
    """Tu ngoi xe tay ga (sprite gop san de dan hang loat ban sao).
    h = chieu cao Tu (px thiet ke). Tra (img, anchor ground)."""
    hb = int(round(h / 10.0) * 10)
    key = ("rider", hb, expr, pose, blink, r2(look, 0.25),
           round(wheel % (2 * math.pi), 1), round(alpha, 2))

    def make():
        hd = int(hb * S)
        hl, hr = POSES[pose]
        tu_img, ta = draw_tu(hd, expr=expr, cap="on", wheel_angle=0.6,
                             hand_l=hl, hand_r=hr, blink=float(blink),
                             look_dx=look)
        length = int(hb * 1.02 * S)
        sc_img, sa = draw_scooter(length, wheel_angle=wheel)
        cw = int(length * 1.42)
        chh = int(hd * 1.66)
        img = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        ground = (cw // 2, chh - 4)
        # Tu truoc, xe de len chan
        img.alpha_composite(tu_img, (int(ground[0] - length * 0.06 - ta["ground"][0]),
                                     int(ground[1] - ta["ground"][1])))
        img.alpha_composite(sc_img, (int(ground[0] - sa[0]),
                                     int(ground[1] - sa[1])))
        hx = ground[0] - length * 0.06 + hr[0] * hd
        hy = ground[1] - hr[1] * hd
        if pose == "license":
            _prop_on_sprite(img, "license", hx, hy, hd)
        elif pose == "phone":
            _prop_on_sprite(img, "phone", hx, hy, hd)
        if alpha < 0.999:
            a = img.getchannel("A").point(lambda v: int(v * alpha))
            img.putalpha(a)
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


# ---------------------------------------------------------------- boi canh nga tu
def _bg_base(light="red", variant="main"):
    """Nen nga tu 540x960. light: red|yellow|green. variant: main|kia."""
    key = ("bg", light, variant)

    def make():
        img = Image.new("RGB", (W, H), (135, 206, 250))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
            d.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(r),
                                fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=None, ow=3):
            d.ellipse([X(x0), X(y0), X(x1), X(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def poly(pts, fill, outline=None, ow=3):
            p = [(X(u), X(v)) for u, v in pts]
            d.polygon(p, fill=fill)
            if outline:
                d.line(p + [p[0]], fill=outline, width=max(1, int(ow * S)),
                       joint="curve")

        def line(pts, fill, wdt=4):
            d.line([(X(u), X(v)) for u, v in pts], fill=fill,
                   width=max(1, int(wdt * S)), joint="curve")

        def text(cx, cy, txt, size, fill, anchor="mm", stroke=0):
            f = ImageFont.truetype(FONT_B, int(size * S))
            d.text((X(cx), X(cy)), txt, font=f, fill=fill, anchor=anchor,
                   stroke_width=int(stroke * S) if stroke else 0,
                   stroke_fill=(20, 26, 40))

        # troi + mat troi
        for i in range(48):
            tt = i / 47
            col = (int(108 + 74 * tt), int(194 + 42 * tt), int(248 - 20 * tt))
            d.rectangle([0, X(560 * tt), W, X(560 * (tt + 1 / 48)) + 2], fill=col)
        el(616, 36, 692, 112, (255, 224, 92), OUTLINE, 3)
        for a in range(8):
            ang = a * math.pi / 4
            line([(654 + math.cos(ang) * 46, 74 + math.sin(ang) * 46),
                  (654 + math.cos(ang) * 60, 74 + math.sin(ang) * 60)],
                 (255, 196, 40), 6)

        # nha xa o giua
        for (x0, y0, x1, y1, col) in [(268, 300, 356, 520, (196, 214, 236)),
                                      (362, 262, 452, 520, (214, 226, 244))]:
            rr(x0, y0, x1, y1, 8, col, OUTLINE, 3)
            for wy in range(int(y0) + 26, int(y1) - 30, 44):
                for wx in range(int(x0) + 14, int(x1) - 24, 34):
                    rr(wx, wy, wx + 20, wy + 26, 4, (150, 196, 228), OUTLINE, 2)

        # quan ca phe trai (diem hen cu)
        rr(8, 330, 252, 640, 14, (255, 243, 214), OUTLINE, 4)
        poly([(-6, 340), (130, 262), (266, 340)], (232, 92, 76), OUTLINE, 4)
        rr(30, 356, 230, 424, 12, (146, 84, 52), OUTLINE, 4)
        text(130, 382, "QUÁN CÀ PHÊ", 34, (255, 240, 205))
        text(130, 410, "☕ ĐIỂM HẸN ☕", 20, (255, 214, 150))
        for i in range(6):  # mai hien soc
            col = (255, 198, 26) if i % 2 == 0 else (255, 255, 255)
            poly([(28 + i * 36, 436), (64 + i * 36, 436), (70 + i * 36, 474),
                  (22 + i * 36, 474)], col, OUTLINE, 2)
        rr(44, 486, 150, 640, 10, (178, 228, 240), OUTLINE, 3)
        line([(56, 624), (118, 502)], (255, 255, 255, 150), 9)
        rr(166, 486, 222, 640, 10, (120, 78, 52), OUTLINE, 3)
        el(202, 556, 218, 572, (255, 205, 66), OUTLINE, 2)
        # ban du cafe via he
        el(66, 648, 150, 668, (0, 0, 0, 40))
        rr(58, 606, 158, 626, 8, (255, 255, 255), OUTLINE, 3)
        rr(100, 626, 116, 660, 4, (90, 98, 112), OUTLINE, 2)
        rr(86, 584, 116, 608, 5, (255, 255, 255), OUTLINE, 3)
        line([(116, 590), (130, 596), (116, 602)], OUTLINE, 3)

        # nha phai + cua hang
        rr(472, 318, 716, 640, 14, (255, 226, 196), OUTLINE, 4)
        poly([(458, 328), (594, 252), (730, 328)], (64, 170, 190), OUTLINE, 4)
        rr(496, 344, 692, 404, 12, (13, 148, 138), OUTLINE, 4)
        text(594, 375, "TIỆM XE TÚ", 32, (255, 255, 255))
        for wy in (428, 500):
            for wx in (500, 576, 640):
                rr(wx, wy, wx + 52, wy + 54, 8, (178, 228, 240), OUTLINE, 3)
                line([(wx + 6, wy + 46), (wx + 34, wy + 8)],
                     (255, 255, 255, 140), 6)
        rr(560, 566, 632, 640, 10, (120, 78, 52), OUTLINE, 3)

        # via he + duong ngang + duong doc (chu thap)
        poly([(0, 640), (720, 640), (720, 1280), (0, 1280)], (226, 214, 196))
        # duong doc phoi canh
        poly([(252, 640), (468, 640), (700, 1280), (20, 1280)], (92, 98, 112))
        # duong ngang
        poly([(0, 700), (720, 700), (720, 940), (0, 940)], (98, 104, 118))
        poly([(252, 640), (468, 640), (560, 940), (160, 940)], (98, 104, 118))
        # via he 4 goc
        for pts in [[(0, 640), (252, 640), (160, 940), (0, 940)],
                    [(468, 640), (720, 640), (720, 940), (560, 940)],
                    [(0, 940), (160, 940), (20, 1280), (0, 1280)],
                    [(560, 940), (720, 940), (720, 1280), (700, 1280)]]:
            poly(pts, (232, 220, 200), OUTLINE, 3)
        # gach via he
        for y in (760, 850, 1040, 1160):
            line([(0, y), (720, y)], (206, 192, 168), 3)
        # vach ke duong: tim vang duong ngang + doc
        for x in range(16, 720, 76):
            if 250 < x < 440:
                continue
            rr(x, 812, x + 44, 828, 4, (255, 214, 64))
        for i, y in enumerate((980, 1060, 1150)):
            rr(352, y, 368, y + 52, 4, (255, 214, 64))
        # vach di bo (zebra) duoi + tren
        for i in range(6):
            x = 196 + i * 56
            poly([(x, 952), (x + 34, 952), (x + 22, 1010), (x - 12, 1010)],
                 (245, 248, 250))
            poly([(x + 40, 652), (x + 66, 652), (x + 62, 692), (x + 36, 692)],
                 (245, 248, 250))
        # vach dung
        rr(180, 928, 540, 944, 4, (255, 255, 255))

        # cay hai ben
        for (cx, cy, sc) in [(36, 560, 0.9), (688, 540, 1.0)]:
            rr(cx - 9 * sc, cy + 40 * sc, cx + 9 * sc, cy + 130 * sc, 6,
               (120, 78, 52), OUTLINE, 3)
            for (dx, dy, r) in [(-38, 0, 42), (0, -34, 52), (38, 0, 42),
                                (0, 14, 46)]:
                el(cx + (dx - r) * sc, cy + (dy - r) * sc,
                   cx + (dx + r) * sc, cy + (dy + r) * sc,
                   (84, 184, 96), OUTLINE, 3)
            el(cx - 30 * sc, cy - 52 * sc, cx + 6 * sc, cy - 24 * sc,
               (120, 214, 130))

        # bien nga tu + dong ho hen (trai tren)
        rr(64, 150, 78, 470, 6, (90, 98, 112), OUTLINE, 3)
        rr(14, 92, 252, 168, 16, (13, 148, 138), OUTLINE, 4)
        label = "NGÃ TƯ NÀY" if variant == "main" else "NGÃ TƯ BÊN KIA?"
        text(133, 130, label, 34 if variant == "main" else 27, (255, 255, 255))
        el(176, 182, 262, 268, (255, 255, 255), OUTLINE, 4)
        el(188, 194, 250, 256, (255, 248, 230), OUTLINE, 2)
        line([(219, 225), (219, 202)], OUTLINE, 5)
        line([(219, 225), (238, 234)], (232, 64, 64), 5)
        el(213, 219, 225, 231, (232, 64, 64), OUTLINE, 2)

        # den giao thong phai (lon, doc ro)
        rr(646, 470, 662, 760, 6, (58, 63, 74), OUTLINE, 3)
        rr(600, 196, 708, 486, 26, (38, 42, 54), OUTLINE, 4)
        rr(612, 208, 696, 474, 20, (52, 58, 72))
        cols = {"red": (232, 64, 64), "yellow": (255, 198, 26),
                "green": (64, 205, 110)}
        for i, name in enumerate(("red", "yellow", "green")):
            cy = 256 + i * 92
            on = (light == name)
            el(622, cy - 34, 686, cy + 34,
               cols[name] if on else (70, 76, 90), OUTLINE, 3)
            if on:
                el(636, cy - 26, 662, cy - 2, (255, 255, 255, 190))
                el(606, cy - 48, 702, cy + 48, cols[name] + (60,))
        return img.convert("RGBA")
    return cached(key, make)


# ---------------------------------------------------------------- stage / prop
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=52):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(30, 34, 48, alpha))

    def paste(self, sprite, anchor, gx, gy):
        if isinstance(anchor, dict):
            anchor = anchor["ground"]
        self.img.alpha_composite(sprite, (int(D(gx) - anchor[0]),
                                          int(D(gy) - anchor[1])))

    def rider(self, gx, gy, h, expr="cuoi", pose="grip", blink=0, look=0.0,
              wheel=0.6, alpha=1.0, shadow=True):
        if shadow:
            self.shadow(gx, gy, h * 1.05, alpha=int(52 * alpha))
        img, a = rider_sprite(h, expr, pose, blink, look, wheel, alpha)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head": (gx - h * 0.06, gy - h)}

    def tu(self, gx, gy, h=420, expr="cuoi", pose="grip", blink=0, look=0.0,
           leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h)}

    def person(self, kind, gx, gy, h=400, expr="cuoi", pose="grip", blink=0,
               look=0.0, leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.60)
        img, a = person_sprite(kind, h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h)}

    # ---------- chu / bong bong / hieu ung ----------
    def text(self, cx, cy, txt, size, fill=(255, 255, 255, 255), anchor="mm",
             stroke=0, bold=True):
        f = ImageFont.truetype(FONT_B if bold else FONT_R, int(size * S))
        self.d.text((D(cx), D(cy)), txt, font=f, fill=fill, anchor=anchor,
                    stroke_width=int(stroke * S) if stroke else 0,
                    stroke_fill=(20, 26, 40, 255))
        return self.d.textlength(txt, font=f) / S

    def badge(self, cx, cy, txt, size=40, fill=(232, 64, 64, 255),
              tcol=(255, 255, 255, 255), pop=0.0):
        sc = 1.0 + 0.25 * pop
        f = ImageFont.truetype(FONT_B, int(size * sc * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 44 * sc, size * 1.55 * sc
        self.d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                                  D(cx + wdt / 2), D(cy + hgt / 2)],
                                 radius=D(hgt / 2), fill=fill,
                                 outline=(255, 255, 255, 255),
                                 width=max(2, int(4 * S)))
        self.d.text((D(cx), D(cy)), txt, font=f, fill=tcol, anchor="mm")

    def bubble(self, cx, cy, txt, size=34, fill=(255, 255, 255, 245),
               tcol=(30, 34, 48, 255), tail=None):
        f = ImageFont.truetype(FONT_B, int(size * S))
        tw = self.d.textlength(txt, font=f) / S
        wdt, hgt = tw + 52, size * 1.9
        if tail:
            self.d.polygon([(D(cx - 16), D(cy + hgt / 2 - 4)),
                            (D(cx + 22), D(cy + hgt / 2 - 4)),
                            (D(tail[0]), D(tail[1]))], fill=fill,
                           outline=OUTLINE)
        self.d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                                  D(cx + wdt / 2), D(cy + hgt / 2)],
                                 radius=D(26), fill=fill, outline=OUTLINE,
                                 width=max(2, int(4 * S)))
        self.d.text((D(cx), D(cy)), txt, font=f, fill=tcol, anchor="mm")
        return wdt

    def puff(self, cx, cy, r, alpha=200):
        for (dx, dy, rr_) in [(-0.55, 0.15, 0.55), (0, -0.25, 0.72),
                              (0.55, 0.12, 0.58), (0, 0.3, 0.62)]:
            self.d.ellipse([D(cx + (dx - rr_) * r), D(cy + (dy - rr_) * r),
                            D(cx + (dx + rr_) * r), D(cy + (dy + rr_) * r)],
                           fill=(255, 255, 255, alpha),
                           outline=(190, 205, 220, alpha),
                           width=max(1, int(3 * S)))

    def sparkles(self, cx, cy, t, n=8, rad=90, col=(255, 214, 64, 255)):
        for i in range(n):
            a = i * 2 * math.pi / n + t * 1.4
            rr_ = rad * (0.75 + 0.25 * math.sin(t * 5 + i * 1.7))
            x, y = cx + math.cos(a) * rr_, cy + math.sin(a) * rr_ * 0.8
            s_ = 11 + 5 * math.sin(t * 6 + i * 2.1)
            self.d.polygon([(D(x), D(y - s_)), (D(x + s_ * 0.32), D(y - s_ * 0.32)),
                            (D(x + s_), D(y)), (D(x + s_ * 0.32), D(y + s_ * 0.32)),
                            (D(x), D(y + s_)), (D(x - s_ * 0.32), D(y + s_ * 0.32)),
                            (D(x - s_), D(y)), (D(x - s_ * 0.32), D(y - s_ * 0.32))],
                           fill=col, outline=OUTLINE)

    def rings(self, cx, cy, t, col=(255, 198, 26, 255), n=3, r0=26):
        for i in range(n):
            k = ((t * 1.6 + i / n) % 1.0)
            r = r0 + k * 64
            a = int(230 * (1 - k))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=-55, end=55, fill=col[:3] + (a,),
                       width=max(2, int(6 * S)))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=125, end=235, fill=col[:3] + (a,),
                       width=max(2, int(6 * S)))

    def exhaust(self, gx, gy, t, n=4, big=1.0):
        for i in range(n):
            k = ((t * 2.2 + i / n) % 1.0)
            x = gx - 30 - k * 90 * big
            y = gy - 26 - k * 44
            r = (10 + k * 26) * big
            self.d.ellipse([D(x - r), D(y - r * 0.75), D(x + r), D(y + r * 0.75)],
                           fill=(235, 240, 245, int(170 * (1 - k))))

    def phone_big(self, cx, cy, t, caller=True):
        """Dien thoai lon tien canh: man hinh nguoi hen + quan ca phe."""
        wdt, hgt = 196, 356
        bob = math.sin(t * 7) * 3
        cy += bob
        self.d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                                  D(cx + wdt / 2), D(cy + hgt / 2)],
                                 radius=D(30), fill=(38, 42, 54, 255),
                                 outline=OUTLINE, width=max(2, int(5 * S)))
        self.d.rounded_rectangle([D(cx - wdt / 2 + 14), D(cy - hgt / 2 + 16),
                                  D(cx + wdt / 2 - 14), D(cy + hgt / 2 - 34)],
                                 radius=D(20), fill=(196, 238, 248, 255))
        if caller:
            # mat nguoi hen trong man hinh
            self.d.ellipse([D(cx - 52), D(cy - 138), D(cx + 52), D(cy - 34)],
                           fill=(255, 210, 178, 255), outline=OUTLINE,
                           width=max(2, int(4 * S)))
            self.d.pieslice([D(cx - 56), D(cy - 152), D(cx + 56), D(cy - 52)],
                            start=180, end=360, fill=(28, 30, 40, 255))
            for sgn in (-1, 1):
                self.d.ellipse([D(cx + sgn * 24 - 8), D(cy - 96),
                                D(cx + sgn * 24 + 8), D(cy - 76)],
                               fill=(30, 32, 42, 255))
            self.d.arc([D(cx - 22), D(cy - 82), D(cx + 22), D(cy - 48)],
                       start=20, end=160, fill=OUTLINE, width=max(2, int(4 * S)))
            self.text(cx, cy + 2, "NGƯỜI HẸN", 27, (30, 34, 48, 255))
            self.text(cx, cy + 44, "QUÁN CÀ PHÊ", 23, (146, 84, 52, 255))
            self.text(cx, cy + 86, "ĐANG GỌI…", 24, (13, 148, 138, 255))
        self.d.ellipse([D(cx - 13), D(cy + hgt / 2 - 28), D(cx + 13),
                        D(cy + hgt / 2 - 2)], fill=(255, 255, 255, 255),
                       outline=OUTLINE, width=max(1, int(3 * S)))
        self.rings(cx, cy - 60, t, col=(64, 205, 110, 255), n=2, r0=120)

    def calendar(self, cx, cy, wdt=430, cross=0.0, write=0.0, lesson=0.0, t=0.0):
        """Lich hen cua Na: gach QUAN CA PHE (cross 0..1), viet NGA TU NAY
        (write 0..1), dong bai hoc (lesson 0..1)."""
        hgt = wdt * 1.08
        x0, y0 = cx - wdt / 2, cy - hgt / 2
        self.d.rounded_rectangle([D(x0 + 10), D(y0 + 14), D(x0 + wdt + 10),
                                  D(y0 + hgt + 14)], radius=D(26),
                                 fill=(30, 34, 48, 70))
        self.d.rounded_rectangle([D(x0), D(y0), D(x0 + wdt), D(y0 + hgt)],
                                 radius=D(26), fill=(255, 252, 244, 255),
                                 outline=OUTLINE, width=max(2, int(5 * S)))
        self.d.rounded_rectangle([D(x0), D(y0), D(x0 + wdt), D(y0 + hgt * 0.17)],
                                 radius=D(26), fill=(232, 64, 64, 255))
        self.d.rectangle([D(x0), D(y0 + hgt * 0.10), D(x0 + wdt),
                          D(y0 + hgt * 0.17)], fill=(232, 64, 64, 255))
        for i in range(6):
            xx = x0 + wdt * (0.12 + i * 0.152)
            self.d.ellipse([D(xx - 11), D(y0 - 12), D(xx + 11), D(y0 + 20)],
                           fill=(205, 216, 228, 255), outline=OUTLINE,
                           width=max(1, int(3 * S)))
        self.text(cx, y0 + hgt * 0.085, "LỊCH HẸN CỦA NA", wdt * 0.085,
                  (255, 255, 255, 255))
        # dong hen cu
        ly = y0 + hgt * 0.30
        self.text(x0 + wdt * 0.09, ly, "HẸN TÚ Ở:", wdt * 0.072,
                  (90, 100, 120, 255), anchor="lm")
        self.text(cx, ly + hgt * 0.115, "☕ QUÁN CÀ PHÊ", wdt * 0.105,
                  (146, 84, 52, 255))
        if cross > 0:
            k = clamp(cross)
            x1 = x0 + wdt * 0.10 + (wdt * 0.80) * min(1.0, k * 1.6)
            self.d.line([(D(x0 + wdt * 0.10), D(ly + hgt * 0.075)),
                         (D(x1), D(ly + hgt * 0.155))],
                        fill=(232, 64, 64, 255), width=max(3, int(11 * S)))
            if k > 0.55:
                k2 = clamp((k - 0.55) / 0.45)
                x2 = x0 + wdt * 0.10 + (wdt * 0.80) * k2
                self.d.line([(D(x0 + wdt * 0.10), D(ly + hgt * 0.155)),
                             (D(x2), D(ly + hgt * 0.075))],
                            fill=(232, 64, 64, 255), width=max(3, int(11 * S)))
        # dong hen moi
        ny = y0 + hgt * 0.60
        if write > 0:
            txt = "★ NGÃ TƯ NÀY!"
            nch = max(1, int(len(txt) * clamp(write)))
            self.text(cx, ny, txt[:nch], wdt * 0.115, (13, 148, 138, 255))
            self.d.line([(D(x0 + wdt * 0.14), D(ny + hgt * 0.075)),
                         (D(x0 + wdt * (0.14 + 0.72 * clamp(write))),
                          D(ny + hgt * 0.075))],
                        fill=(13, 148, 138, 255), width=max(2, int(6 * S)))
        # bai hoc
        if lesson > 0:
            k = clamp(lesson)
            self.d.rounded_rectangle(
                [D(x0 + wdt * 0.07), D(y0 + hgt * 0.72),
                 D(x0 + wdt * 0.93), D(y0 + hgt * 0.95)],
                radius=D(18), fill=(255, 240, 190, int(255 * k)),
                outline=(255, 198, 26, int(255 * k)), width=max(2, int(4 * S)))
            self.text(cx, y0 + hgt * 0.795, "ĐI SỚM MÃI = TẮC ĐƯỜNG",
                      wdt * 0.066, (120, 78, 20, int(255 * k)))
            self.text(cx, y0 + hgt * 0.885, "VÌ CHÍNH MÌNH!",
                      wdt * 0.080, (232, 64, 64, int(255 * k)))
        else:
            for i in range(3):
                yy = y0 + hgt * (0.74 + i * 0.085)
                self.d.line([(D(x0 + wdt * 0.10), D(yy)),
                             (D(x0 + wdt * (0.90 - i * 0.14)), D(yy))],
                            fill=(205, 214, 228, 255), width=max(2, int(7 * S)))
        return (x0, y0, wdt, hgt)

    def pen(self, x, y, ang=0.6):
        dx, dy = math.sin(ang), -math.cos(ang)
        tip = (x, y)
        tail = (x + dx * 120, y + dy * 120)
        self.d.line([(D(tip[0]), D(tip[1])), (D(tail[0]), D(tail[1]))],
                    fill=(32, 116, 214, 255), width=max(3, int(17 * S)))
        self.d.line([(D(tip[0]), D(tip[1])),
                     (D(tip[0] + dx * 30), D(tip[1] + dy * 30))],
                    fill=(255, 214, 64, 255), width=max(3, int(13 * S)))
        self.d.ellipse([D(tail[0] - 13), D(tail[1] - 13), D(tail[0] + 13),
                        D(tail[1] + 13)], fill=(232, 64, 64, 255),
                       outline=OUTLINE, width=max(1, int(3 * S)))

    def cake(self, cx, cy, wdt=190):
        img = cached(("cake", int(wdt)), lambda: draw_cake_box(int(wdt * S)))
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))

    def cake_slice(self, cx, cy, s_=1.0):
        wdt, hgt = 74 * s_, 52 * s_
        self.d.polygon([(D(cx - wdt / 2), D(cy + hgt / 2)),
                        (D(cx + wdt / 2), D(cy + hgt / 2)),
                        (D(cx + wdt / 2), D(cy - hgt / 2)),
                        (D(cx - wdt / 2), D(cy - hgt * 0.05))],
                       fill=(255, 240, 205, 255), outline=OUTLINE)
        self.d.line([(D(cx - wdt / 2), D(cy + hgt * 0.12)),
                     (D(cx + wdt / 2), D(cy - hgt * 0.18))],
                    fill=(255, 150, 180, 255), width=max(2, int(9 * S * s_)))
        self.d.ellipse([D(cx + wdt * 0.22), D(cy - hgt * 0.78),
                        D(cx + wdt * 0.48), D(cy - hgt * 0.40)],
                       fill=(232, 64, 64, 255), outline=OUTLINE,
                       width=max(1, int(3 * S)))

    def clouds(self, t):
        for (cx, cy, sc, sp) in [(130, 70, 0.9, 9), (400, 48, 0.7, 13),
                                 (580, 120, 0.6, 7)]:
            x = ((cx + t * sp) % 860) - 70
            for (dx, dy, r) in [(-48, 8, 32), (0, -12, 42), (48, 8, 34),
                                (0, 14, 38)]:
                self.d.ellipse([D(x + (dx - r) * sc), D(cy + (dy - r * 0.62) * sc),
                                D(x + (dx + r) * sc), D(cy + (dy + r * 0.62) * sc)],
                               fill=(255, 255, 255, 232))


# ---------------------------------------------------------------- hang ban sao
ROWS20 = [(668, 148), (762, 182), (884, 226), (1032, 282)]     # (gy, h) x5 cot
ROWS40 = [(640, 122), (716, 146), (812, 176), (928, 214), (1064, 262)]  # x8 cot


def clone_positions(n, rows):
    """Vi tri (gx, gy, h, idx) cho n ban sao xep hang phoi canh."""
    cols = 5 if len(rows) == 4 else 8
    pos = []
    idx = 0
    for ri, (gy, h) in enumerate(rows):
        spread = 560 if cols == 5 else 610
        for ci in range(cols):
            if idx >= n:
                return pos
            gx = 360 + (ci - (cols - 1) / 2) * (spread / max(1, cols - 1))
            gx += 26 if ri % 2 else -14
            pos.append((gx, gy, h, idx))
            idx += 1
    return pos


def draw_clones(st, t, n=20, rows=ROWS20, expr="ngac", pose="grip",
                pose_fn=None, expr_fn=None, bob_amp=4.0, bob_freq=2.4,
                sync=False, alpha=1.0, skip=(), extra=None, wheel=0.6,
                shake=0.0, look=0.0):
    """Ve n ban sao Tu tren xe. pose_fn/expr_fn(idx)->ten. extra(idx,gx,gy,h)."""
    for (gx, gy, h, idx) in clone_positions(n, rows):
        if idx in skip:
            continue
        ph = 0.0 if sync else idx * 0.83
        bob = math.sin(t * bob_freq + ph) * bob_amp * (h / 240.0)
        jx = math.sin(t * 31 + idx * 2.4) * shake
        p = pose_fn(idx) if pose_fn else pose
        if p == "wave":
            p = "wave_a" if math.sin(t * 6 + idx) > 0 else "wave_b"
        e = expr_fn(idx) if expr_fn else expr
        lk = look(idx) if callable(look) else look
        st.rider(gx + jx, gy + bob, h, expr=e, pose=p,
                 blink=blink_at(t, idx * 0.37), look=lk, wheel=wheel,
                 alpha=alpha)
        if extra:
            extra(idx, gx + jx, gy + bob, h)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# camera tung canh: (cx, cy, zoom) dau -> cuoi canh
CAM = {
    1: ((360, 700, 1.22), (360, 730, 1.0)),
    2: ((300, 760, 1.12), (340, 740, 1.05)),
    3: ((360, 820, 1.18), (300, 800, 1.24)),
    4: ((430, 780, 1.10), (400, 760, 1.16)),
    5: ((380, 840, 1.14), (420, 820, 1.20)),
    6: ((360, 760, 1.06), (360, 720, 1.0)),
    7: ((330, 860, 1.16), (310, 840, 1.22)),
    8: ((360, 800, 1.10), (360, 760, 1.0)),
    9: ((360, 740, 1.0), (360, 730, 1.05)),
    10: ((320, 800, 1.12), (350, 780, 1.06)),
    11: ((430, 820, 1.08), (400, 800, 1.14)),
    12: ((360, 780, 1.04), (360, 800, 1.12)),
    13: ((360, 860, 1.12), (360, 840, 1.18)),
    14: ((360, 740, 1.0), (360, 730, 1.05)),
    15: ((340, 840, 1.12), (300, 840, 1.18)),
    16: ((330, 860, 1.16), (330, 840, 1.10)),
    17: ((360, 720, 1.06), (400, 780, 1.16)),
    18: ((380, 800, 1.14), (360, 760, 1.0)),
}


def light_at(t, sn):
    if sn == 6:
        cyc = (t - 42) % 3.4
        return "green" if cyc < 1.5 else ("yellow" if cyc < 2.0 else "red")
    if sn in (10, 11):
        return "yellow"
    if sn in (12, 13, 14, 16):
        return "green"
    if sn == 18:
        return "green" if t > 157.5 else "red"
    return "red"


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]              # thoi gian trong canh
    dur = sc["end"] - sc["start"]
    k = clamp(lt / dur)
    variant = "kia" if sn == 17 else "main"
    st = Stage(_bg_base(light_at(t, sn), variant))
    st.clouds(t)

    if sn == 1:
        # 20 Tu cung chia bang lai, coi bip chong nhau
        draw_clones(st, t, 20, expr="ngac", pose="license", bob_amp=5,
                    look=lambda i: 0.7 if i % 2 else -0.7)
        for i in (2, 7, 12, 17):
            gx, gy, h, _ = clone_positions(20, ROWS20)[i]
            st.rings(gx + h * 0.42, gy - h * 0.55, t + i * 0.3, n=2, r0=18)
        pop = ease(seg(t, 0.7, 1.3, "back"))
        if pop > 0:
            st.badge(360, 300, "×20 TÚ?!", 54, pop=pop - 1 if pop > 1 else 0)
        st.bubble(360, 452, "CÙNG MỘT BẰNG LÁI!", 32, tail=(360, 560))

    elif sn == 2:
        # Na dem, ban sao 21 xuat hien cuoi hang vay tay
        appear = seg(t, 8.0, 8.7, "back")
        draw_clones(st, t, 20, expr="lo", pose="grip",
                    look=lambda i: -0.6)
        if appear > 0:
            gx, gy, h = 648, 1032, 282
            st.puff(gx, gy - h * 0.55, 120 * (1.4 - appear), alpha=190)
            st.rider(gx, gy - (1 - appear) * 60, h * (0.7 + 0.3 * appear),
                     expr="cuoi", pose="wave_a" if math.sin(t * 7) > 0 else "wave_b",
                     blink=blink_at(t, 0.2))
            st.sparkles(gx, gy - h * 0.8, t, n=7, rad=110)
        na_bob = abs(math.sin(t * 3.2)) * 8
        st.person("na", 138, 1140 - na_bob, 430, expr="lo", pose="count",
                  blink=blink_at(t, 0.1), look=0.8)
        cnt = 20 if t < 8.2 else 21
        st.badge(360, 292, f"ĐẾM: {cnt} TÚ", 46,
                 fill=(150, 110, 230, 255),
                 pop=0.3 if 8.2 < t < 9.2 else 0)
        # vach dem tren tay Na
        for i in range(5):
            x = 196 + i * 26
            st.d.line([(D(x), D(560)), (D(x + 8), D(610))],
                      fill=(255, 255, 255, 255), width=max(2, int(7 * S)))
        st.d.line([(D(188), D(600)), (D(312), D(566))],
                  fill=(232, 64, 64, 255), width=max(2, int(7 * S)))

    elif sn == 3:
        # ca hang gat dau dong loat, Tu goc gai dau
        nod = math.sin(t * 4.4) * 13
        draw_clones(st, t, 20, expr="lo", pose="grip", bob_amp=0,
                    extra=lambda i, gx, gy, h: None)
        # ve lai hang truoc voi nhip gat ro hon (de len)
        for (gx, gy, h, idx) in clone_positions(20, ROWS20)[15:]:
            st.rider(gx, gy + nod * (h / 282), h, expr="lo", pose="grip",
                     blink=blink_at(t, idx * 0.37))
        st.rider(360, 1160 + nod * 0.4, 340, expr="lo", pose="scratch",
                 blink=blink_at(t, 0.3), look=0.5)
        st.bubble(360, 430, "ĐI SỚM HƠN = TỚI SỚM HƠN?", 30, tail=(360, 700))
        for i in range(3):
            st.text(150 + i * 210, 540 + math.sin(t * 4.4 + i) * 10, "♪",
                    44, (13, 148, 138, 255), stroke=2)

    elif sn == 4:
        # ca doan cung nhac dien thoai, dien thoai lon tien canh
        draw_clones(st, t, 20, expr="ngac",
                    pose_fn=lambda i: "phone" if lt > 0.4 + (i % 5) * 0.35
                    else "grip", bob_amp=4)
        st.phone_big(516, 800, t)
        st.rider(190, 1140, 320, expr="ngac", pose="phone",
                 blink=blink_at(t, 0.4), look=0.8)
        st.badge(250, 300, "×20 CUỘC GỌI!", 40, fill=(32, 116, 214, 255))

    elif sn == 5:
        # mot ban sao ro ga vuot len -> ban sao moi chan truoc mat
        draw_clones(st, t, 20, expr="lo", pose="grip", skip=(17,))
        rush = seg(t, 34.5, 37.5, "io")
        gx = lerp(500, 600, rush)
        gy = lerp(1032, 980, rush)
        shake = 3.0 if rush < 1 else 0.0
        st.exhaust(gx - 120, gy, t, big=1.2)
        st.rider(gx + math.sin(t * 30) * shake, gy, 282, expr="lo",
                 pose="grip", wheel=t * 9, blink=blink_at(t, 0.5), look=0.8)
        block = seg(t, 37.8, 38.5, "back")
        if block > 0:
            bx, by = 648, 900
            st.puff(bx, by - 130, 110 * (1.5 - block), alpha=200)
            st.rider(bx, by - (1 - block) * 50, 240 * (0.7 + 0.3 * block),
                     expr="ngac", pose="wide", blink=blink_at(t, 0.6))
            st.badge(360, 300, "BỤP! THÊM MỘT TÚ!", 42)
            st.rings(gx + 130, gy - 150, t, n=2, r0=20)
        else:
            st.bubble(420, 430, "AI ĐI TRƯỚC TỚI TRƯỚC!", 30, tail=(520, 720))

    elif sn == 6:
        # hang xe keo dai quanh nga tu, den xanh do khong ai nhuc nhich
        # hang chu S: vi tri doc theo duong ngang roi re xuong
        queue = []
        for i in range(8):
            queue.append((70 + i * 84, 800 + (i % 2) * 26, 168))
        for i in range(6):
            queue.append((640 - i * 30, 900 + i * 34, 196 + i * 10))
        for i in range(6):
            queue.append((120 + i * 96, 1086, 252))
        inch = math.sin(t * 1.8) * 7 if light_at(t, sn) == "green" else 0
        for i, (gx, gy, h) in enumerate(queue):
            st.rider(gx + inch * (1 if i % 3 else 0.4), gy +
                     math.sin(t * 2.6 + i) * 3, h,
                     expr="lo" if i % 3 else "ngac", pose="grip",
                     blink=blink_at(t, i * 0.37),
                     look=0.6 if i % 2 else -0.6)
        st.person("na", 120, 1160, 400, expr="lo", pose="point",
                  blink=blink_at(t, 0.1), look=0.8)
        st.badge(330, 300, "HÀNG XE DÀI THÊM…", 42, fill=(150, 110, 230, 255))
        if light_at(t, sn) == "green":
            st.bubble(500, 520, "ĐÈN XANH MÀ KHÔNG ĐI ĐƯỢC!", 27, tail=(560, 700))

    elif sn == 7:
        # Bap dem banh vs dem Tu
        draw_clones(st, t, 20, expr="ngac", pose="grip", bob_amp=4)
        bap_bob = math.sin(t * 3.0) * 6
        st.person("bap", 240, 1150 + bap_bob, 420, expr="ngac", pose="hold",
                  blink=blink_at(t, 0.2), look=0.7)
        st.cake(240, 1150 - 420 * 0.44 + bap_bob, 185)
        # bong suy nghi: 4 banh vs 20 Tu
        cx, cy = 418, 462
        st.d.ellipse([D(cx - 152), D(cy - 112), D(cx + 152), D(cy + 112)],
                     fill=(255, 255, 255, 242), outline=OUTLINE,
                     width=max(2, int(4 * S)))
        for (bx, by, r) in [(392, 620, 26), (360, 668, 18), (336, 706, 12)]:
            st.d.ellipse([D(bx - r), D(by - r), D(bx + r), D(by + r)],
                         fill=(255, 255, 255, 242), outline=OUTLINE,
                         width=max(1, int(3 * S)))
        st.text(cx, cy - 78, "CHIA SAO CHO ĐỦ?", 26, (232, 64, 64, 255))
        for i in range(4):
            st.cake_slice(cx - 108 + i * 72, cy - 6, 0.85)
        st.text(cx, cy + 52, "4 BÁNH  ≠  20 TÚ!", 31, (30, 34, 48, 255))
        # bung keu
        st.rings(240, 1150 - 420 * 0.38, t, col=(255, 150, 70, 255), n=2, r0=52)

    elif sn == 8:
        # dem 1-2-3 cung di -> nhan doi 40
        if t < 67.0:
            draw_clones(st, t, 20, expr="lo", pose="grip", shake=2.6,
                        bob_amp=3, bob_freq=7)
            for (gx, gy, h, idx) in clone_positions(20, ROWS20)[::4]:
                st.exhaust(gx - h * 0.5, gy, t + idx * 0.2, n=3, big=0.8)
            num = 1 if t < 63.6 else (2 if t < 65.4 else 3)
            pop = 1 + 0.35 * max(0.0, 1 - ((t - 61) % 1.8) * 2.2)
            st.badge(360, 330, f"{num}!", int(84 * pop), fill=(232, 64, 64, 255))
            st.bubble(360, 480, "CÙNG ĐI MỘT LƯỢT NÀO!", 30, tail=(360, 620))
        else:
            popk = seg(t, 67.0, 68.0, "back")
            draw_clones(st, t, 40, rows=ROWS40, expr="ngac", pose="grip",
                        bob_amp=4, shake=1.2)
            if popk < 1.2:
                for (gx, gy, h, idx) in clone_positions(40, ROWS40)[::3]:
                    st.puff(gx, gy - h * 0.6, 74 * (1.5 - popk), alpha=170)
            st.badge(360, 296, "×40 TÚ!!!", 58,
                     pop=0.3 if t < 68.6 else 0)
            st.bubble(360, 432, "CHẬT CỨNG CẢ NGÃ TƯ!", 30, tail=(360, 560))

    elif sn == 9:
        # Na gach lich hen: quan ca phe -> nga tu nay
        draw_clones(st, t, 40, rows=ROWS40, expr="lo", pose="grip",
                    bob_amp=3, alpha=0.55)
        cross = seg(t, 73.0, 75.2)
        write = seg(t, 75.6, 78.6)
        st.calendar(360, 690, 430, cross=cross, write=write, t=t)
        # but chay theo net gach / net viet
        if 73.0 < t < 75.2:
            kk = clamp((t - 73.0) / 2.2)
            px = 360 - 188 + 376 * (kk * 1.6 if kk < 0.55 else
                                    (kk - 0.55) / 0.45)
            py = 700 - 470 * 1.08 * 0.20 + (26 if kk < 0.55 else -26) * \
                math.sin(kk * math.pi)
            st.pen(px, py + 40)
        elif 75.6 < t < 78.8:
            kk = clamp((t - 75.6) / 3.0)
            st.pen(360 - 170 + 340 * kk, 700 + 66 + math.sin(t * 9) * 6)
        st.person("na", 112, 1160, 410, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.1), look=0.8)
        st.badge(360, 268, "ĐỔI CÁCH HẸN!", 44, fill=(150, 110, 230, 255))

    elif sn == 10:
        # Na goi dien doi lich, ca doan tat may tho phao
        relax = seg(t, 83.5, 85.5)
        draw_clones(st, t, 40, rows=ROWS40,
                    expr="tit" if relax > 0.5 else "lo", pose="grip",
                    bob_amp=lerp(5, 2, relax), bob_freq=lerp(5, 2.2, relax))
        if relax < 0.8:
            for (gx, gy, h, idx) in clone_positions(40, ROWS40)[::5]:
                st.exhaust(gx - h * 0.5, gy, t + idx, n=2, big=0.6)
        st.person("na", 170, 1150, 440, expr="cuoi", pose="phone",
                  blink=blink_at(t, 0.1), look=0.6)
        # dien thoai tai Na + bong bong diem hen moi
        st.d.rounded_rectangle([D(252), D(1150 - 440 * 0.92), D(292),
                                D(1150 - 440 * 0.68)], radius=D(9),
                               fill=(38, 42, 54, 255), outline=OUTLINE,
                               width=max(1, int(3 * S)))
        st.d.rounded_rectangle([D(258), D(1150 - 440 * 0.90), D(286),
                                D(1150 - 440 * 0.74)], radius=D(6),
                               fill=(170, 230, 245, 255))
        st.bubble(436, 430, "★ HẸN NGAY NGÃ TƯ NÀY NHÉ!", 28, tail=(250, 720))
        if relax > 0.3:
            st.badge(440, 300, "TẮT MÁY… THỞ PHÀO", 33,
                     fill=(13, 148, 138, 255))

    elif sn == 11:
        # nguoi hen chay toi, dung sung dui mat
        draw_clones(st, t, 40, rows=ROWS40, expr="ngac", pose="grip",
                    bob_amp=3, alpha=0.85)
        run = seg(t, 90.4, 94.2, "io")
        hx = lerp(760, 540, run)
        hy = lerp(1010, 1150, run)
        hh = lerp(300, 430, run)
        if run < 1:
            leg = math.sin(t * 11) * 0.9
            bob = abs(math.sin(t * 11)) * 16
            st.person("hen", hx, hy - bob, hh, expr="ngac", pose="wide",
                      blink=0, look=-0.8, leg=leg)
            for i in range(3):
                st.d.line([(D(hx + 90 + i * 34), D(hy - hh * (0.35 + i * 0.16))),
                           (D(hx + 150 + i * 34), D(hy - hh * (0.35 + i * 0.16)))],
                          fill=(255, 255, 255, 190), width=max(2, int(7 * S)))
        else:
            rub = math.sin(t * 10) * 0.5 + 0.5
            pose = "rub" if t < 97.4 else "wide"
            st.person("hen", hx, hy, hh, expr="ngac", pose=pose,
                      blink=1 if pose == "rub" else blink_at(t, 0.3), look=-0.6,
                      squash=1 - 0.03 * rub if pose == "rub" else 1.0)
            st.bubble(470, 430, "SAO NHIỀU TÚ VẬY?!", 32, tail=(540, 700))
        st.person("na", 120, 1160, 410, expr="cuoi", pose="wave_a"
                  if math.sin(t * 6) > 0 else "wave_b",
                  blink=blink_at(t, 0.1), look=0.8)

    elif sn == 12:
        # ban sao tan dan con mot Tu goc
        vanish = seg(t, 100.0, 107.0)
        remain = int(round(40 * (1 - vanish)))
        pos = clone_positions(40, ROWS40)
        for (gx, gy, h, idx) in pos:
            if idx < remain:
                st.rider(gx, gy + math.sin(t * 2.4 + idx) * 3, h,
                         expr="cuoi", pose="wave_a" if idx % 3 == 0 and
                         math.sin(t * 6 + idx) > 0 else "grip",
                         blink=blink_at(t, idx * 0.37))
            elif idx < remain + 4:
                st.puff(gx, gy - h * 0.55, 66, alpha=185)
                st.sparkles(gx, gy - h * 0.7, t + idx, n=5, rad=62)
        st.person("na", 92, 1160, 400, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.1), look=0.7)
        st.person("hen", 632, 1160, 410, expr="cuoi", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.7)
        st.rider(360, 1180, 360, expr="cuoi", pose="wide",
                 blink=blink_at(t, 0.2))
        cnt = max(1, remain)
        st.badge(360, 300, f"CÒN {cnt} TÚ" if cnt > 1 else "MỘT TÚ DUY NHẤT!",
                 44, fill=(13, 148, 138, 255))
        if t > 105.5:
            st.bubble(360, 440, "HẸN NGAY TẠI ĐÂY LUÔN!", 30, tail=(360, 760))

    elif sn == 13:
        # Bap chia banh deu cho moi nguoi
        st.rider(128, 1080, 290, expr="tit", pose="grip",
                 blink=blink_at(t, 0.2))
        st.person("na", 532, 1100, 390, expr="tit", pose="hold",
                  blink=blink_at(t, 0.1), look=-0.6)
        st.person("hen", 646, 1160, 405, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.3), look=-0.8)
        bap_bob = abs(math.sin(t * 4.2)) * 10
        st.person("bap", 330, 1160 - bap_bob, 450, expr="tit", pose="hold",
                  blink=blink_at(t, 0.2))
        open_k = seg(t, 110.0, 111.2, "back")
        st.cake(330, 1160 - 450 * 0.44 - bap_bob, 195)
        if open_k > 0:
            # nap hop bay len + banh bay toi tung nguoi
            lid_y = 1160 - 450 * 0.44 - 78 - open_k * 150
            lid_x = 330 - open_k * 170
            st.d.rounded_rectangle([D(lid_x - 104), D(lid_y - 24), D(lid_x + 104),
                                    D(lid_y + 26)], radius=D(16),
                                   fill=(255, 130, 180, 255), outline=OUTLINE,
                                   width=max(2, int(4 * S)))
            st.sparkles(330, lid_y - 40, t, n=8, rad=130)
            targets = [(128, 900), (532, 920), (646, 980), (330, 810)]
            for i, (tx, ty) in enumerate(targets):
                kk = seg(t, 111.4 + i * 0.8, 112.6 + i * 0.8, "io")
                if kk > 0:
                    x = lerp(330, tx, kk)
                    y = lerp(880, ty, kk) - math.sin(kk * math.pi) * 90
                    st.cake_slice(x, y, 0.9)
        st.badge(360, 300, "BÁNH CHIA ĐỦ RỒI!", 44, fill=(255, 138, 42, 255))

    elif sn == 14:
        # Na ghi bai hoc vao lich, Tu gat dau, xe tren mu bip
        st.calendar(332, 680, 410, cross=1.0, write=1.0,
                    lesson=seg(t, 120.0, 121.6), t=t)
        if 120.0 < t < 123.5:
            kk = clamp((t - 120.0) / 3.2)
            st.pen(332 - 140 + 280 * kk, 680 + 140 + math.sin(t * 8) * 7)
        nod = math.sin(t * 3.6) * 9
        st.rider(600, 1140 + nod, 310, expr="cuoi", pose="grip",
                 blink=blink_at(t, 0.2), look=-0.7)
        if t > 124.5:
            st.rings(592, 1140 - 320 * 1.28, t, n=2, r0=24)
            st.bubble(560, 430, "BÍP! ĐỒNG Ý!", 30, tail=(592, 700))
        st.person("na", 84, 1160, 390, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.1), look=0.7)

    elif sn == 15:
        # Bap om banh lui xa; ban sao (tuong tuong, mo) nhin banh nuot nuoc mieng
        draw_clones(st, t, 20, expr="ngac", pose="hungry", bob_amp=4,
                    alpha=0.45, look=lambda i: -0.8)
        st.text(360, 300, "( TƯỞNG TƯỢNG… )", 34, (255, 255, 255, 255),
                stroke=3)
        retreat = seg(t, 129.0, 134.5, "io")
        bx = lerp(330, 140, retreat)
        st.person("bap", bx, 1150, 440, expr="lo", pose="hold",
                  blink=blink_at(t, 0.2), look=0.9,
                  leg=math.sin(t * 6) * 0.5 * (1 - retreat))
        st.cake(bx, 1150 - 440 * 0.44, 190)
        # giot nuoc mieng / tim banh tu cac ban sao mo
        for i, (gx, gy, h, idx) in enumerate(clone_positions(20, ROWS20)[::4]):
            yy = gy - h * 0.95 - ((t * 40 + i * 37) % 70)
            st.text(gx + 40, yy, "★", 34, (255, 255, 255, 220))
        st.bubble(300, 470, "ĐỪNG NHÌN BÁNH CỦA MÌNH!", 28, tail=(220, 760))

    elif sn == 16:
        # Na vo vai Bap, banh con nguyen
        draw_clones(st, t, 20, expr="cuoi", pose="grip", bob_amp=3,
                    alpha=lerp(0.4, 0.0, seg(t, 137.5, 140.0)))
        st.person("bap", 430, 1150, 450, expr="tit", pose="hold",
                  blink=blink_at(t, 0.2), look=-0.6)
        st.cake(430, 1150 - 450 * 0.44, 195)
        pat = math.sin(t * 5.2) * 8
        st.person("na", 180, 1150, 440, expr="cuoi", pose="pat",
                  blink=blink_at(t, 0.1), look=0.8, squash=1 + pat * 0.001)
        st.sparkles(430, 760, t, n=7, rad=150, col=(255, 150, 180, 255))
        st.bubble(360, 440, "BÁNH VẪN CÒN NGUYÊN!", 32, tail=(400, 720))
        st.badge(360, 310, "YÊN TÂM NHÉ BẮP", 38, fill=(255, 138, 42, 255))

    elif sn == 17:
        # mot Tu cuoi phong toi tu xa, thang gap, hoang mang
        ride = seg(t, 146.6, 150.6, "io")
        gx = lerp(360, 428, ride)
        gy = lerp(680, 1090, ride)
        hh = lerp(150, 330, ride)
        wheel = t * (14 if ride < 1 else 0.6)
        if ride < 1:
            st.exhaust(gx - hh * 0.55, gy, t, big=hh / 240)
            for i in range(3):
                st.d.line([(D(gx - hh * 0.8 - i * 40), D(gy - hh * (0.3 + i * 0.18))),
                           (D(gx - hh * 0.45 - i * 40), D(gy - hh * (0.3 + i * 0.18)))],
                          fill=(255, 255, 255, 180), width=max(2, int(7 * S)))
        else:
            # vet phanh + khoi
            st.d.line([(D(gx - 190), D(gy + 8)), (D(gx - 40), D(gy + 8))],
                      fill=(40, 42, 54, 200), width=max(3, int(10 * S)))
            st.puff(gx - 150, gy - 30, 58, alpha=170)
        look = math.sin(t * 2.6) * 0.9 if ride >= 1 else 0.4
        st.rider(gx, gy, hh, expr="ngac" if ride >= 1 else "lo", pose="grip",
                 blink=blink_at(t, 0.5), look=look, wheel=wheel)
        # Tu goc + Na chi tay
        st.rider(150, 1140, 310, expr="ngac", pose="point",
                 blink=blink_at(t, 0.2), look=0.9)
        st.person("na", 652, 1160, 385, expr="ngac", pose="point",
                  blink=blink_at(t, 0.1), look=-0.8)
        if ride >= 1:
            st.bubble(428, 470, "ỦA? MỌI NGƯỜI ĐÂU?", 30, tail=(428, 720))
            st.text(428, 600, "?", 64, (232, 64, 64, 255), stroke=3)

    else:  # 18
        # Tu ban sao gai dau cuoi tru roi tan, ca nhom cuoi, den xanh, duong thong
        gone = seg(t, 158.6, 159.6, "back")
        if gone < 1:
            st.rider(520, 1120 - gone * 40, 330 * (1 - 0.25 * gone),
                     expr="tit", pose="scratch", blink=blink_at(t, 0.5),
                     alpha=1 - gone * 0.85)
            if gone > 0:
                st.puff(520, 880, 110 * (0.6 + gone), alpha=200)
                st.sparkles(520, 860, t, n=8, rad=120)
        laugh = abs(math.sin(t * 6.0)) * 12
        st.person("na", 96, 1160 - laugh, 400, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.1), look=0.7)
        st.person("bap", 640, 1160 - abs(math.sin(t * 6 + 1)) * 12, 400,
                  expr="tit", pose="hold", blink=blink_at(t, 0.2), look=-0.7)
        st.cake(640, 1160 - 400 * 0.44, 165)
        st.person("hen", 528, 1180 - laugh * 0.7, 385, expr="tit",
                  pose="cheer", blink=blink_at(t, 0.3), look=-0.5)
        # Tu goc lai xe roi di khi den xanh (ve sau cung, tien canh)
        go = seg(t, 159.8, 162.6, "io")
        tx = lerp(250, 400, go)
        ty = lerp(1170, 1090, go)
        if go > 0:
            st.exhaust(tx - 150, ty, t, big=1.0)
        st.rider(tx, ty - laugh * (1 - go), 335, expr="tit",
                 pose="wave_a" if go > 0 and math.sin(t * 7) > 0 else
                 ("wave_b" if go > 0 else "wide"),
                 blink=blink_at(t, 0.2), wheel=t * 10 if go > 0 else 0.6)
        if t > 157.5:
            st.badge(330, 372, "ĐÈN XANH! ĐƯỜNG THÔNG!", 38,
                     fill=(64, 205, 110, 255))
        for i in range(4):
            st.text(140 + i * 150, 470 + math.sin(t * 6 + i * 1.3) * 14,
                    "HA HA!", 30, (255, 255, 255, 255), stroke=3)

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    a, b = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    return (lerp(a[0], b[0], kk), lerp(a[1], b[1], kk), lerp(a[2], b[2], kk))


def apply_camera(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    crop = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((W, H), Image.LANCZOS)


def wrap_text(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_overlays(img, t, sc):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE28 • Tắc đường vì chính mình — bản chờ giọng TTS"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 12, 14, (W + tw) / 2 + 12, 46],
                            radius=16, fill=(20, 26, 40, 185))
        d.text(((W - tw) / 2, 21), txt, font=f, fill=(255, 240, 205, 255))
    if sc["start"] + 0.25 <= t <= sc["end"] - 0.30:
        speaker, text = sc["speaker"], sc["text"]
        f_name = ImageFont.truetype(FONT_B, 17)
        f_txt = ImageFont.truetype(FONT_B, 21)
        lines = wrap_text(d, text, f_txt, W - 92)
        pill_h = 34 + len(lines) * 27 + 12
        y1 = H - 18
        y0 = y1 - pill_h
        d.rounded_rectangle([16, y0, W - 16, y1], radius=18,
                            fill=(16, 20, 34, 208),
                            outline=(255, 255, 255, 70), width=2)
        col = SPEAKER_COLOR.get(speaker, (255, 255, 255))
        name = speaker.upper()
        nw = d.textlength(name, font=f_name) + 22
        d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 38], radius=14,
                            fill=col + (255,))
        d.text((41, y0 + 14), name, font=f_name, fill=(24, 28, 40, 255))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f_txt)
            d.text(((W - tw) / 2, y0 + 44 + i * 27), ln, font=f_txt,
                   fill=(255, 255, 255, 255), stroke_width=1,
                   stroke_fill=(0, 0, 0, 160))
    if t > 159.6:
        kk = clamp((t - 159.6) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE28"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * kk)),
                            outline=(255, 255, 255, int(220 * kk)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f,
               fill=(255, 255, 255, int(255 * kk)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Hẹn ngay tại ngã tư — đừng tắc vì chính mình!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2,
               fill=(255, 255, 255, int(255 * kk)), stroke_width=2,
               stroke_fill=(20, 40, 60, int(220 * kk)))
    return img


# ---------------------------------------------------------------- am thanh
SR = 44100


def _read_wav(path):
    """Doc wav -> (stereo float64 o SR, chuan hoa RMS 0.18)."""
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
    rng = np.random.default_rng(28)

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
        if kind == "saw":
            sig = (2 * (ph / (2 * np.pi) % 1) - 1) * 0.55 + 0.45 * np.sin(ph)
        elif kind == "square":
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

    def engine(t0, dur, f0, f1, gain=0.26, pan=0.0):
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

    def honk(t0, gain=0.20, count=2, pan=0.0, base=740):
        for i in range(count):
            add(tone(base, base - 20, 0.15, gain, "square"), t0 + i * 0.21,
                pan=pan)
            add(tone(base * 1.25, base * 1.22, 0.15, gain * 0.55, "square"),
                t0 + i * 0.21, pan=pan)

    def pop(t0, gain=0.34, pan=0.0):
        """Tieng 'bup' ban sao xuat hien / tan bien."""
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)
        add(tone(1180, 1760, 0.12, gain * 0.35, "sine", decay=0.06), t0 + 0.02,
            pan=pan)

    def boing(t0, gain=0.30, up=True):
        add(tone(160, 540, 0.34, gain, "sine", decay=0.16) if up
            else tone(430, 130, 0.30, gain, "sine", decay=0.13), t0)

    def thump(t0, gain=0.34, freq=82):
        add(tone(freq, freq * 0.55, 0.16, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.32, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.14):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def ring_phone(t0, dur=1.6, gain=0.13, pan=0.3):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        gate = ((tt % 0.8) < 0.45).astype(np.float64)
        gate = np.convolve(gate, np.ones(220) / 220, mode="same")
        sig = (np.sin(2 * np.pi * 1046 * tt) + np.sin(2 * np.pi * 1318 * tt))
        add(sig * gate * env(length, 0.02) * gain, t0, pan=pan)

    def brake(t0, dur=0.8, pan=0.0):
        add(tone(2400, 1500, dur, 0.10, "sine", decay=dur * 0.6), t0, pan=pan)
        add(noise(dur, 0.12, sweep=(8, 60)), t0, pan=pan)

    def stomach(t0):
        for i in range(3):
            add(tone(96 - i * 12, 58, 0.34, 0.28, "sine", decay=0.16),
                t0 + i * 0.42)
            add(noise(0.22, 0.10, lp=36, decay=0.10), t0 + i * 0.42)

    def scratch_pen(t0, dur=2.0):
        add(noise(dur, 0.10, sweep=(6, 3)), t0)
        for i in range(6):
            add(noise(0.12, 0.13, lp=4, decay=0.06), t0 + i * dur / 6)

    def sigh(t0, gain=0.16):
        add(noise(0.9, gain, sweep=(30, 90)), t0)

    # ---------- nhac nen ke thua NHAC-028 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-028*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:  # crossfade dau-cuoi de loop muot
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        # gain theo doan: cang o canh 5-8, nhe o 9-16, vui o ket
        gain_keys = [(0, 0.85), (33, 1.0), (61, 1.1), (71, 0.72), (99, 0.8),
                     (118, 0.7), (146, 0.85), (155, 1.0), (163, 0.9)]
        pos = 0
        while pos < n:
            seg_len = min(len(loop), n - pos)
            t_mid = (pos + seg_len / 2) / SR
            g = track(t_mid, gain_keys)
            mix[pos:pos + seg_len] += loop[:seg_len] * g
            pos += seg_len
    else:  # du phong: nhac synth vong hop am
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

    # ---------- SFX/NCH ke thua xe28
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-109*.wav", 0.3, 0.9)          # mo man bang lai
    asset_at("assets/nhac-chuyen/NCH-012*.wav", 71.2, 0.55)  # doi lich hen
    asset_at("assets/nhac-chuyen/NCH-010*.wav", 66.8, 0.55)  # ban sao xuat hien
    asset_at("assets/sfx/SFX-112*.wav", 158.4, 0.9)        # chot hai

    # ---------- SFX synth theo canh
    for i, t0 in enumerate((0.5, 1.1, 1.8, 2.4)):          # 1 coi chong nhau
        honk(t0, 0.15, count=2, pan=-0.5 + i * 0.33, base=700 + i * 45)
    pop(8.0, 0.36, pan=0.6)                                # 2 ban sao 21
    arp(8.3, [659, 784, 988], 0.12, 0.11)
    for i in range(5):                                     # dem vach
        ting(4.0 + i * 0.8, 0.07, 1318 + i * 120, pan=-0.4)
    for i in range(4):                                     # 3 nhac dong thanh
        thump(14.0 + i * 2.2, 0.20, 74)
        arp(14.0 + i * 2.2, [523, 659, 784], 0.16, 0.09)
    ring_phone(23.4, 3.2, 0.13, pan=0.5)                   # 4 chuong chong nhau
    ring_phone(24.1, 3.2, 0.10, pan=-0.5)
    ring_phone(25.0, 2.4, 0.09, pan=0.0)
    engine(34.2, 3.4, 70, 150, 0.30, pan=0.3)              # 5 ro ga vuot
    pop(37.8, 0.40, pan=0.7)
    brake(38.3, 0.7, pan=0.4)
    honk(39.2, 0.20, count=2, pan=0.4)
    for i, t0 in enumerate((43.0, 46.2, 49.4)):            # 6 tac duong
        honk(t0, 0.13, count=1, pan=-0.4 + i * 0.4)
        engine(t0 + 0.8, 1.6, 62, 78, 0.16, pan=-0.3 + i * 0.3)
    stomach(53.2)                                          # 7 bung Bap
    stomach(57.0)
    arp(55.0, [784, 659, 523], 0.18, 0.10)
    for i, t0 in enumerate((61.6, 63.6, 65.6)):            # 8 dem 1-2-3
        thump(t0, 0.34, 68)
        ting(t0, 0.12, 1046 + i * 220)
    engine(61.8, 5.0, 66, 130, 0.26)
    pop(67.0, 0.44)
    for i in range(6):
        pop(67.15 + i * 0.22, 0.24, pan=-0.7 + i * 0.28)
    honk(68.6, 0.18, count=3)
    scratch_pen(73.0, 2.2)                                 # 9 but gach lich
    scratch_pen(75.6, 3.0)
    arp(78.8, [523, 659, 784], 0.14, 0.12)
    ring_phone(80.5, 1.8, 0.11, pan=-0.4)                  # 10 Na goi dien
    engine(81.0, 3.0, 84, 52, 0.20)                        # may tat dan
    sigh(84.6, 0.15)
    sigh(86.4, 0.12)
    arp(87.0, [659, 784, 988], 0.15, 0.11)
    for i in range(6):                                     # 11 buoc chay toi
        thump(90.6 + i * 0.55, 0.16, 92)
    boing(94.4, 0.26)
    arp(95.0, [988, 784, 659], 0.16, 0.10)
    for i in range(12):                                    # 12 ban sao tan
        pop(100.2 + i * 0.58, 0.22, pan=-0.7 + (i % 5) * 0.35)
    arp(106.5, [523, 659, 784, 1046], 0.15, 0.13)
    pop(110.2, 0.26)                                       # 13 mo hop banh
    for i in range(4):
        ting(111.8 + i * 0.8, 0.12, 1568 + i * 180, pan=-0.5 + i * 0.33)
    arp(114.5, [784, 988, 1175], 0.14, 0.11)
    scratch_pen(120.0, 3.2)                                # 14 ghi bai hoc
    honk(125.2, 0.24, count=1, pan=0.5, base=880)          # xe tren mu bip
    arp(125.6, [659, 784], 0.16, 0.11)
    stomach(130.0)                                         # 15 Bap om banh
    for i in range(3):                                     # nuot nuoc mieng
        add(tone(700, 300, 0.18, 0.14, "sine", decay=0.09), 131.5 + i * 1.4,
            pan=-0.3 + i * 0.3)
    sigh(138.2, 0.14)                                      # 16 tho phao
    arp(139.0, [523, 659, 784], 0.17, 0.11)
    engine(146.6, 4.0, 80, 165, 0.30, pan=0.3)             # 17 Tu cuoi phong toi
    brake(150.4, 1.0, pan=0.4)
    boing(151.6, 0.24, up=False)
    pop(158.6, 0.36, pan=0.5)                              # 18 ban sao tan
    arp(159.0, [659, 784, 988, 1175], 0.15, 0.14)          # nhac ket / cuoi
    arp(160.2, [784, 988, 1175, 1568], 0.15, 0.13)
    engine(159.9, 2.8, 78, 140, 0.24, pan=0.2)
    honk(161.4, 0.20, count=2, base=880)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.4, 0.12, "pluck", decay=1.0), 160.6)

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
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("TẮC ĐƯỜNG", (255, 214, 64)),
                                    ("VÌ CHÍNH", (255, 255, 255)),
                                    ("MÌNH!", (255, 120, 150)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 52 + i * 124), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE28", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "20 TÚ CÙNG MỘT NGÃ TƯ?!"
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(13, 148, 138, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE28.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE28"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE28.mp4", "srt": "XE28.srt",
                    "thumbnail": "XE28.jpg", "seo_json": "XE28-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE28.json",
                    "engine": "engine/render_xe28.py"}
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
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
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
            [1.6, 9.5, 18, 28, 39, 47, 56, 68.5, 77, 86, 96, 104, 113, 125,
             133, 141, 152, 160.5]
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
