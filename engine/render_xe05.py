"""Render tron tap XE05 "Xe be bang hat do" (173s, 18 canh, kich-ban/XE05.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE02).
Gag cot loi: xe tren mu Tu nho bang hat do vi khoe to; che "be ti" thi xe lon
gap doi tung nhip, xuyen mai leu, to nhu xe that; khoe vua du thi nho lai dung
co mu, dap xuong; cuoi tap Ba khen Tu "to roi" -> luat chay nguoc, Tu nho lai
trong quan. Rig tach Tu / mu (khong xe) / xe scale rieng theo luat.
Am thanh: NHAC-005 + NHAC-055 (assets/nhac xe05, loop crossfade) +
SFX-017..020 + NCH-023 ke thua xe05 + SFX synth bip theo co xe/pop lon-nho/
thi tham/vai leu rach/sap leu/dap mu/truot nho lai.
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
from tu import draw_tu, draw_cap, draw_scooter, OUTLINE
import chars
from chars import draw_person, draw_magnifier
from render_xe01 import clamp, lerp, ease, seg, track

# Ba hang xom: ao hong dam, toc bac bui, kinh, tui xach (ve bui/kinh/tui de len sau)
chars.DESIGNS["ba"] = dict(top=(196, 84, 128, 255), top_sh=(164, 62, 104, 255),
                           pants=(88, 70, 96, 255), shoe=(70, 44, 40, 255),
                           hair="grey", chubby=1.10, skin=(255, 206, 170, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE05.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
TEAL = (13, 178, 160, 255)
YEL = (255, 198, 26, 255)

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bà hàng xóm": (255, 130, 180)}

# Luat co xe: (thoi diem, he so so voi co chuan tren mu). Che be ti -> x2 tung
# nhip; khoe vua -> nho dan; dap dung co 1.0 o canh 15.
SCALE_EVENTS = [
    (0.0, 0.10), (36.0, 0.20), (45.0, 0.36), (47.5, 0.62), (50.0, 1.05),
    (52.0, 1.45), (55.5, 1.85), (58.5, 2.25), (61.5, 2.60), (65.0, 2.95),
    (68.0, 3.10), (94.0, 2.55), (97.0, 2.30), (105.0, 2.00), (109.0, 1.72),
    (115.0, 1.45), (119.0, 1.25), (124.0, 1.12), (135.0, 1.00),
]


def scooter_k(t):
    k = SCALE_EVENTS[0][1]
    for (t0, k1), (t_prev, k0) in zip(SCALE_EVENTS[1:], SCALE_EVENTS):
        if t < t0:
            break
        if t < t0 + 0.5:
            return lerp(k0, k1, ease((t - t0) / 0.5, "back"))
        k = k1
    return k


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
    "cheer":   ((-0.48, 0.92), (0.48, 0.92)),
    "eat":     ((-0.30, 0.42), (0.20, 0.72)),
    "hug":     ((-0.34, 0.62), (0.34, 0.62)),
    "plead":   ((-0.14, 0.66), (0.14, 0.66)),
    "cover_mouth": ((-0.30, 0.40), (0.10, 0.78)),
    "stop":    ((-0.30, 0.40), (0.46, 0.86)),
    "measure": ((-0.52, 0.80), (0.52, 0.80)),
    "wipe":    ((-0.30, 0.40), (0.22, 1.04)),
    "run":     ((-0.44, 0.58), (0.44, 0.50)),
}


def tu_sprite(h, expr, pose, blink=0, look=0.0, leg=0.0, squash=1.0):
    """Tu + mu KHONG xe (xe ve rieng, scale theo luat). Tra (img, anchors)."""
    hb = int(round(h / 10.0) * 10)
    hl, hr = POSES[pose]
    key = ("tu05", hb, expr, pose, blink, r2(look, 0.25), r2(leg, 0.1),
           r2(squash, 0.02))

    def make():
        img, a = draw_tu(int(hb * S), expr=expr, cap="off", hand_l=hl,
                         hand_r=hr, blink=float(blink), look_dx=look,
                         leg_swing=leg, squash=squash, tuft_peek=True)
        cap_w = 0.52 * hb * S * 1.05
        cap_img, cap_info = draw_cap(cap_w, scooter=False)
        cap_img = cap_img.rotate(6, resample=Image.BICUBIC, expand=True)
        cx, cy = a["cap_anchor"]
        img.alpha_composite(cap_img, (int(cx - cap_img.width / 2),
                                      int(cy - cap_img.height * 0.72)))
        a = dict(a)
        a["scooter_base"] = (cx, int(cy - 0.161 * hb * S))
        return img, a
    return cached(key, make)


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
def _bg(kind="san"):
    key = ("bg05", kind)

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

        # troi + mat troi
        for i in range(16):
            c = (int(lerp(120, 196, i / 15)), int(lerp(200, 236, i / 15)), 252)
            d.rectangle([0, int(H * 0.62 * i / 16), W, int(H * 0.62 * (i + 1) / 16) + 1],
                        fill=c)
        d.ellipse([X(596), X(56), X(692), X(152)], fill=(255, 224, 92, 255),
                  outline=(255, 176, 0, 255), width=4)
        # nha ben trai (tuong vang kem, mai ngoi, cua so)
        rr(-30, 300, 238, 880, 10, (255, 240, 205, 255), OUTLINE, 4)
        d.polygon([(X(-46), X(318)), (X(104), X(196)), (X(254), X(318))],
                  fill=(214, 92, 72, 255), outline=OUTLINE)
        for i in range(5):
            d.line([(X(-30 + i * 8), X(306 - i * 22)), (X(238 - i * 8), X(306 - i * 22))],
                   fill=(184, 70, 54, 255), width=3)
        rr(36, 400, 168, 560, 12, (170, 225, 245, 255), OUTLINE, 4)
        d.line([(X(102), X(400)), (X(102), X(560))], fill=OUTLINE, width=3)
        d.line([(X(36), X(480)), (X(168), X(480))], fill=OUTLINE, width=3)
        rr(28, 560, 176, 592, 8, (13, 148, 138, 255), OUTLINE, 3)
        for fx in (52, 92, 132):
            d.ellipse([X(fx - 13), X(536), X(fx + 13), X(562)],
                      fill=(255, 110, 160, 255), outline=OUTLINE, width=2)
            d.ellipse([X(fx - 5), X(544), X(fx + 5), X(554)],
                      fill=(255, 224, 92, 255))
        rr(52, 640, 180, 880, 10, (150, 102, 64, 255), OUTLINE, 4)
        d.ellipse([X(150), X(748), X(166), X(764)], fill=(255, 214, 64, 255),
                  outline=OUTLINE, width=2)
        # hang rao + cay ben phai
        for i in range(7):
            x = 486 + i * 38
            rr(x, 560, x + 26, 884, 8, (240, 248, 244, 255), OUTLINE, 3)
        rr(478, 620, 740, 650, 6, (13, 148, 138, 255), OUTLINE, 3)
        rr(478, 780, 740, 810, 6, (13, 148, 138, 255), OUTLINE, 3)
        d.rectangle([X(622), X(520), X(656), X(884)], fill=(150, 102, 64, 255),
                    outline=OUTLINE, width=3)
        for (cx, cy, r, col) in ((640, 420, 118, (84, 184, 96, 255)),
                                 (566, 486, 84, (104, 200, 110, 255)),
                                 (706, 500, 78, (72, 168, 88, 255))):
            d.ellipse([X(cx - r), X(cy - r), X(cx + r), X(cy + r)], fill=col,
                      outline=OUTLINE, width=4)
        for (fx, fy) in ((596, 396), (664, 452), (622, 512), (700, 420)):
            d.ellipse([X(fx - 12), X(fy - 12), X(fx + 12), X(fy + 12)],
                      fill=(255, 120, 90, 255), outline=OUTLINE, width=2)
        if kind == "cong":
            # cong san giua: tru + vom + 2 canh cua xanh mo
            rr(150, 330, 196, 884, 10, (255, 240, 205, 255), OUTLINE, 4)
            rr(524, 330, 570, 884, 10, (255, 240, 205, 255), OUTLINE, 4)
            d.pieslice([X(150), X(210), X(570), X(470)], start=180, end=360,
                       fill=(255, 240, 205, 255), outline=OUTLINE, width=4)
            d.pieslice([X(196), X(256), X(524), X(470)], start=180, end=360,
                       fill=(150, 215, 250, 255), outline=OUTLINE, width=3)
            for sgn, x0 in ((-1, 196), (1, 524)):
                for i in range(4):
                    x = x0 + sgn * i * 26
                    rr(min(x, x + sgn * 20), 520, max(x, x + sgn * 20), 884, 6,
                       (13, 178, 160, 255), OUTLINE, 3)
            rr(236, 238, 484, 306, 16, (13, 148, 138, 255), OUTLINE, 4)
            f = ImageFont.truetype(FONT_B, int(40 * S))
            txt = "SÂN NHÀ TÚ"
            tw = d.textlength(txt, font=f)
            d.text(((W - tw) / 2, X(252)), txt, font=f, fill=(255, 255, 255, 255))
        # san gach + co + chau hoa
        d.rectangle([0, X(880), W, H], fill=(238, 214, 170, 255))
        for i in range(9):
            d.line([(X(i * 90 - 40), X(880)), (X(i * 90 - 110), H)],
                   fill=(214, 188, 140, 255), width=3)
        for yy in (950, 1040, 1150):
            d.line([(0, X(yy)), (W, X(yy))], fill=(214, 188, 140, 255), width=3)
        d.rectangle([0, X(862), W, X(884)], fill=(120, 204, 110, 255))
        for gx in range(20, 720, 46):
            d.line([(X(gx), X(884)), (X(gx - 6), X(852))],
                   fill=(84, 184, 96, 255), width=3)
            d.line([(X(gx + 10), X(884)), (X(gx + 16), X(856))],
                   fill=(104, 200, 110, 255), width=3)
        for px in (66, 640):
            d.polygon([(X(px - 40), X(980)), (X(px + 40), X(980)),
                       (X(px + 30), X(1064)), (X(px - 30), X(1064))],
                      fill=(214, 110, 72, 255), outline=OUTLINE)
            for (fx, fy, col) in ((-22, 948, (255, 110, 160, 255)),
                                  (0, 928, (255, 198, 26, 255)),
                                  (22, 948, (186, 150, 255, 255))):
                d.ellipse([X(px + fx - 16), X(fy - 16), X(px + fx + 16), X(fy + 16)],
                          fill=col, outline=OUTLINE, width=2)
        return img.convert("RGBA")
    return cached(("bg05", kind), make)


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
           leg=0.0, squash=1.0):
        """Ve Tu+mu; tra toa do design cua diem dau xe tren mu."""
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)
        dx = (a["scooter_base"][0] - a["ground"][0]) / S
        dy = (a["scooter_base"][1] - a["ground"][1]) / S
        return (gx + dx, gy + dy)

    def person(self, kind, gx, gy, h=400, expr="cuoi", pose="grip", blink=0,
               look=0.0, leg=0.0, squash=1.0):
        self.shadow(gx, gy, h * 0.60)
        img, a = person_sprite(kind, h, expr, pose, blink, look, leg, squash)
        self.paste(img, a, gx, gy)
        return a

    def ba(self, gx, gy, h=400, expr="cuoi", pose="wave_a", blink=0, look=0.0,
           leg=0.0):
        self.person("ba", gx, gy, h, expr, pose, blink, look, leg)
        # bui toc bac + kinh + tui xach
        hy = gy - h * 0.985
        self.el(gx - h * 0.085, hy - h * 0.115, gx + h * 0.085, hy + h * 0.02,
                (176, 178, 190, 255), OUTLINE, 3)
        ey = gy - h * 0.815
        for sgn in (-1, 1):
            ex = gx + sgn * h * 0.105
            self.el(ex - h * 0.078, ey - h * 0.078, ex + h * 0.078,
                    ey + h * 0.078, (190, 235, 245, 55), OUTLINE, 3)
        self.line([(gx - h * 0.028, ey), (gx + h * 0.028, ey)], OUTLINE, 4)
        bx, by = gx - h * 0.34, gy - h * 0.34
        self.arc(bx - 34, by - 74, bx + 34, by - 6, 180, 360, (120, 78, 52, 255), 7)
        self.rr(bx - 48, by - 40, bx + 48, by + 52, 14, (232, 150, 60, 255),
                OUTLINE, 3)
        self.rr(bx - 48, by - 40, bx + 48, by - 12, 12, (196, 110, 40, 255),
                OUTLINE, 3)

    def scooter(self, cx, base_y, length, t=0.0, tilt=0.0, glow=0.0):
        img, anchor = scooter_sprite(length, wheel=t * 2.2)
        if tilt:
            img = img.rotate(tilt, resample=Image.BICUBIC, expand=True)
            anchor = (img.width // 2, int(img.height * 0.97))
        if glow > 0:
            r = length * 0.58 + 14 + 7 * math.sin(t * 6)
            ov = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            od.ellipse([D(cx - r), D(base_y - length * 0.45 - r * 0.72),
                        D(cx + r), D(base_y - length * 0.45 + r * 0.72)],
                       fill=(255, 224, 92, int(58 * glow)),
                       outline=(255, 198, 26, int(190 * glow)),
                       width=max(2, int(4 * S)))
            self.img.alpha_composite(ov)
            self.d = ImageDraw.Draw(self.img, "RGBA")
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

    def hearts(self, cx, cy, t, n=4):
        for i in range(n):
            k = (t * 0.9 + i / n) % 1.0
            x = cx + math.sin(i * 5.1 + k * 4) * 56
            y = cy - k * 110
            s = 13 * (1 - k * 0.35)
            col = (255, 110, 160, int(235 * (1 - k * 0.6)))
            self.el(x - s, y - s * 0.7, x, y + s * 0.3, col)
            self.el(x, y - s * 0.7, x + s, y + s * 0.3, col)
            self.poly([(x - s * 0.92, y), (x + s * 0.92, y), (x, y + s * 1.25)],
                      col, outline=None)

    def sound_waves(self, cx, cy, t, col=(13, 148, 138), n=3, big=1.0):
        for i in range(n):
            k = (t * 1.8 + i / n) % 1.0
            r = (26 + k * 74) * big
            self.arc(cx - r, cy - r, cx + r, cy + r, -52, 52,
                     col + (int(230 * (1 - k)),), 7)
            self.arc(cx - r, cy - r, cx + r, cy + r, 128, 232,
                     col + (int(230 * (1 - k)),), 7)

    def magnifier(self, cx, cy, w=150, tilt=-14):
        img = cached(("mag", int(w)), lambda: draw_magnifier(int(w * S)))
        if tilt:
            img = img.rotate(tilt, resample=Image.BICUBIC, expand=True)
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height * 0.38)))

    def pea(self, cx, cy, r=17):
        self.el(cx - r, cy - r, cx + r, cy + r, (96, 200, 90, 255), OUTLINE, 3)
        self.el(cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.15,
                (190, 240, 170, 255))
        self.line([(cx, cy - r), (cx + 8, cy - r - 13)], (62, 150, 70, 255), 5)

    def tent(self, gy, t, tear=0.0, collapse=0.0):
        """Leu vai A-frame sau nhan vat; tear 0..1 rach dinh, collapse sap."""
        apex_y = lerp(330, 640, collapse)
        sag = collapse * 90
        # mat leu hai ben soc trang/xanh
        for i in range(6):
            x0 = lerp(56, 360, i / 6)
            x1 = lerp(56, 360, (i + 1) / 6)
            col = (255, 246, 224, 255) if i % 2 == 0 else (120, 214, 200, 255)
            self.poly([(x0, gy), (x1, gy), (360, apex_y + sag * math.sin(i))], col)
            x0 = lerp(664, 360, i / 6)
            x1 = lerp(664, 360, (i + 1) / 6)
            col = (255, 246, 224, 255) if i % 2 else (96, 198, 186, 255)
            self.poly([(x0, gy), (x1, gy), (360, apex_y + sag * math.cos(i))], col)
        # cua leu toi
        self.poly([(252, gy), (468, gy), (360, apex_y + 190 + sag)],
                  (52, 64, 84, 255))
        self.line([(252, gy), (360, apex_y + 190 + sag)], (255, 198, 26, 255), 6)
        self.line([(468, gy), (360, apex_y + 190 + sag)], (255, 198, 26, 255), 6)
        # coc + day + co dinh
        for sgn in (-1, 1):
            self.line([(360 + sgn * 304, gy), (360 + sgn * 356, gy - 6)],
                      (150, 102, 64, 255), 7)
        if collapse < 0.5:
            wave = math.sin(t * 6) * 7
            self.line([(360, apex_y), (360, apex_y - 62)], (120, 78, 52, 255), 6)
            self.poly([(360, apex_y - 62), (424, apex_y - 46 + wave),
                       (360, apex_y - 28)], (255, 110, 160, 255))
        if tear > 0:
            # vet rach zigzag o dinh + hai flap bay
            pts = []
            for i in range(9):
                pts.append((300 + i * 15, apex_y + 26 + (26 if i % 2 else -8)
                            + tear * 30 * abs(i - 4) / 4))
            self.line(pts, (40, 44, 60, 255), 7)
            flap = tear * (34 + 10 * math.sin(t * 7))
            self.poly([(312, apex_y + 18), (360, apex_y - 6),
                       (330 - flap, apex_y - 66 - flap)], (255, 246, 224, 255))
            self.poly([(408, apex_y + 18), (360, apex_y - 6),
                       (392 + flap, apex_y - 60 - flap)], (120, 214, 200, 255))

    def board(self, cx, cy, t):
        self.line([(cx - 150, cy + 96), (cx - 186, cy + 210)], (120, 78, 52, 255), 10)
        self.line([(cx + 150, cy + 96), (cx + 186, cy + 210)], (120, 78, 52, 255), 10)
        self.rr(cx - 252, cy - 104, cx + 252, cy + 104, 20, (36, 84, 78, 255),
                (150, 102, 64, 255), 10)
        self.text(cx, cy - 62, "LUẬT XE TRÊN MŨ", 38, (255, 224, 92, 255))
        self.text(cx, cy - 6, "KHOE TO  →  NHỎ ½", 40, (255, 255, 255, 255))
        self.text(cx, cy + 52, "CHÊ NHỎ  →  TO ×2", 40, (160, 240, 220, 255))
        if int(t * 2) % 2 == 0:
            self.sparkles(cx + 218, cy - 84, t, n=4, rad=36)

    def cake(self, cx, cy, s=1.0):
        self.rr(cx - 46 * s, cy - 8 * s, cx + 46 * s, cy + 34 * s, 10 * s,
                (255, 182, 213, 255), OUTLINE, 3)
        self.rr(cx - 38 * s, cy - 38 * s, cx + 38 * s, cy - 6 * s, 10 * s,
                (255, 246, 224, 255), OUTLINE, 3)
        self.el(cx - 11 * s, cy - 58 * s, cx + 11 * s, cy - 36 * s,
                (232, 64, 64, 255), OUTLINE, 2)

    def ruler(self, cx, cy, wdt, t):
        self.rr(cx - wdt / 2, cy - 22, cx + wdt / 2, cy + 22, 8,
                (160, 240, 220, 255), OUTLINE, 3)
        n = max(4, int(wdt // 44))
        for i in range(n + 1):
            x = cx - wdt / 2 + i * wdt / n
            self.line([(x, cy - 22), (x, cy - 2 if i % 2 else cy + 8)],
                      OUTLINE, 3)
        bob = math.sin(t * 5) * 5
        for sgn in (-1, 1):
            x = cx + sgn * (wdt / 2 + 26)
            self.poly([(x, cy + bob), (x - sgn * 30, cy - 17 + bob),
                       (x - sgn * 30, cy + 17 + bob)], (232, 64, 64, 255))


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 700, 1.05), (360 + (14 if i % 2 else -14), 692, 1.12))
       for i in range(1, 19)}
CAM[1] = ((360, 660, 1.18), (356, 652, 1.26))
CAM[2] = ((370, 680, 1.10), (362, 672, 1.16))
CAM[8] = ((360, 660, 1.02), (360, 640, 0.98))
CAM[9] = ((360, 680, 1.06), (360, 660, 1.20))
CAM[17] = ((360, 700, 1.04), (360, 690, 1.16))
CAM[18] = ((360, 700, 1.10), (360, 694, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    kind = "cong" if sc["bg"] == "Cổng sân nhà" else "san"
    st = Stage(_bg(kind))
    st.clouds(t)
    gy = 1050
    k = scooter_k(t)
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    base = None       # diem dau xe tren mu Tu
    tu_h = 430
    hover = 0.0
    tilt = math.sin(t * 3.1) * (2 + min(k, 3) * 1.6)

    if sn == 1:
        base = st.tu(300, gy + bob, 470, expr="ngac", pose="point_up",
                     blink=blink_at(t), look=-0.6)
        st.person("na", 570, gy, 430, expr="ngac", pose="point_l",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.magnifier(440, base[1] - 40, 196, tilt=-18 + math.sin(t * 3) * 5)
        st.rings(base[0], base[1] - 8, t, col=(255, 198, 26), n=2, r0=24)
        st.badge(360, 392, "XE TRÊN MŨ ĐÂU RỒI?!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
        st.bubble(150, 500, "bíp… bíp…", 28, tail=(base[0] - 10, base[1] - 16))
    elif sn == 2:
        base = st.tu(252, gy, 446, expr="ngac", pose="wide",
                     blink=blink_at(t), look=1.0)
        st.person("na", 540, gy, 430, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.2), look=-1.0)
        # vong kinh lup phong to: xe hat do vay guong chao
        cx, cy, r = 476, 426, 128
        st.line([(cx + 66, cy + 104), (548, gy - 300)], (120, 78, 52, 255), 16)
        st.el(cx - r, cy - r, cx + r, cy + r, (214, 242, 250, 255), OUTLINE, 7)
        st.scooter(cx, cy + 88, 176, t, tilt=math.sin(t * 5) * 5)
        st.arc(cx - r + 26, cy - r + 26, cx + r - 60, cy + r - 60, 120, 215,
               (255, 255, 255, 220), 9)
        st.pea(cx - 84, cy + 78, 19)
        st.text(cx - 84, cy + 112, "hạt đỗ", 25, (36, 120, 60, 255))
        st.bubble(cx + 66, cy - 104, "bíp!", 32, tail=(cx + 40, cy - 60))
        st.badge(252, 404, "BÉ BẰNG HẠT ĐỖ!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:
        base = st.tu(238, gy + bob, 436, expr="lo", pose="scratch",
                     blink=blink_at(t), look=1.0)
        # bong bong hoi tuong: khoe -> xe nho dan tung nac
        bx, by = 478, 486
        for (dx, dy, r) in ((-96, 118, 20), (-58, 88, 30), (-6, 58, 44)):
            st.el(bx + dx - r, by + dy - r, bx + dx + r, by + dy + r,
                  (255, 255, 255, 235), OUTLINE, 3)
        st.el(bx - 196, by - 196, bx + 196, by + 150, (255, 252, 240, 248),
              OUTLINE, 4)
        st.text(bx, by - 148, "SÁNG NAY…", 34, (150, 110, 230, 255))
        sizes = (150, 106, 68, 40)
        for i, ln in enumerate(sizes):
            on = lt > 1.2 + i * 1.9
            x = bx - 138 + i * 92
            st.scooter(x, by + 58, ln, t + i, tilt=0)
            if on:
                st.bubble(x, by - 96, "TO!", 26)
            if i < 3:
                st.text(x + 46, by + 6, "›", 46, (232, 64, 64, 255))
        st.text(bx, by + 102, "khoe 1 lần → nhỏ ½", 30, (232, 64, 64, 255))
        st.badge(360, 296, "KHOE VỚI CẢ XÓM…", 40, (150, 110, 230, 255))
    elif sn == 4:
        st.board(392, 428, t)
        base = st.tu(196, gy, 426, expr="ngac", pose="point_up",
                     blink=blink_at(t), look=0.8)
        st.person("na", 540, gy, 430, expr="cuoi", pose="point_l",
                  blink=blink_at(t, 0.2), look=-0.8)
        st.rings(base[0], base[1] - 8, t, col=(13, 178, 160), n=2, r0=22)
        st.bubble(138, 566, "bíp!", 28, tail=(base[0] - 6, base[1] - 14))
        st.badge(360, 300, "LUẬT RÕ RỒI!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.0)) * 0.5)
    elif sn == 5:
        lean = math.sin(t * 2.6) * 5
        base = st.tu(360 + lean, gy + bob * 0.6, 462, expr="cuoi",
                     pose="cover_mouth", blink=blink_at(t), look=0.0)
        pop = 1 if 35.8 < t < 37.2 else 0
        st.bubble(168, 512, "bé tí…", 36, tail=(300, 700),
                  fill=(224, 246, 255, 255))
        if pop:
            st.rings(base[0], base[1] - 16, t, col=(255, 198, 26), n=3, r0=30)
            st.bubble(548, 512, "TO GẤP ĐÔI!", 34, tail=(base[0] + 30, base[1] - 30),
                      fill=(255, 240, 205, 255))
        st.sparkles(base[0], base[1] - 30, t, n=6, rad=78)
        st.badge(360, 396, "CHÊ NHỎ THÌ TO LẠI?", 42, (232, 130, 30, 255))
    elif sn == 6:
        base = st.tu(300, gy + bob, 452, expr="cuoi", pose="cover_mouth",
                     blink=blink_at(t), look=0.6)
        st.person("na", 556, gy, 430, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=-1.0)
        for i, tt in enumerate((45.0, 47.5, 50.0, 52.0)):
            if tt - 0.9 < t < tt + 0.7:
                st.bubble(150, 520, "bé tí!" * (1 if i < 2 else 1), 34,
                          tail=(252, 712), fill=(224, 246, 255, 255))
                st.rings(base[0], base[1] - 24, t, col=(255, 198, 26), n=3, r0=36)
        st.sweat(556, gy - 430 * 1.02, t, n=3)
        st.badge(360, 392, "NHẸ THÔI, QUÁ TAY ĐẤY!", 40, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 7:
        st.tent(gy, t)
        wob = math.sin(t * 5.2) * 13
        base = st.tu(318 + wob, gy, 446, expr="ngac", pose="cheer",
                     blink=blink_at(t), look=0.4,
                     squash=1.0 - 0.025 * abs(math.sin(t * 5.2)))
        bx = lerp(760, 566, seg(lt, 0.2, 2.2))
        st.person("bap", bx, gy, 420, expr="ngac", pose="eat",
                  blink=blink_at(t, 0.3), look=-1.0,
                  leg=math.sin(t * 9) * 0.8 if lt < 2.2 else 0.0)
        st.cake(bx + 58, gy - 300, 0.9)
        st.sweat(318 + wob, gy - 446 * 0.98, t, n=4)
        st.badge(360, 252, "TO HƠN CẢ MŨ RỒI!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 8:
        st.tent(gy, t, tear=seg(lt, 0.6, 2.4))
        wob = math.sin(t * 6.0) * 16
        base = st.tu(360 + wob, gy, 452, expr="ngac", pose="cheer",
                     blink=blink_at(t), look=0.0,
                     squash=1.0 - 0.03 * abs(math.sin(t * 6.0)))
        if lt > 1.8:
            st.bubble(150, 560, "bé tí…", 32, tail=(300, 720),
                      fill=(224, 246, 255, 255))
        st.sweat(360 + wob, gy - 452 * 0.98, t, n=5)
        st.badge(360, 150, "XE XUYÊN MÁI LỀU!", 46, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 9:
        st.tent(gy, t, tear=1.0)
        base = st.tu(282, gy, 440, expr="lo", pose="cover_mouth",
                     blink=blink_at(t), look=1.0)
        st.person("na", 552, gy, 436, expr="ngac", pose="stop",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.sound_waves(base[0] + 60, base[1] - 120, t, col=(232, 64, 64),
                       big=1.5)
        st.badge(360, 150, "DỪNG CHÊ NGAY!", 48, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 10:
        st.tent(gy, t, tear=1.0)
        base = st.tu(258, gy, 436, expr="lo", pose="wide",
                     blink=blink_at(t), look=1.0)
        st.person("bap", 540, gy, 424, expr="lo", pose="scratch",
                  blink=blink_at(t, 0.3), look=-1.0)
        st.cake(596, gy - 236, 0.8)
        st.sound_waves(base[0] + 40, base[1] - 150, t, col=(232, 130, 30),
                       big=1.7)
        st.bubble(540, 560, "bíp trầm…", 30, tail=(base[0] + 120, base[1] - 190))
        st.badge(360, 150, "KHOE SAO CHO VỪA?", 44, (150, 110, 230, 255))
    elif sn == 11:
        col = seg(lt, 1.6, 4.2)
        st.tent(gy, t, tear=1.0, collapse=col)
        base = st.tu(360, gy + bob * 0.5, 452, expr="lo", pose="plead",
                     blink=blink_at(t), look=0.0)
        if col > 0.55:
            # mai leu sup che mot phan khung tren
            drape = (col - 0.55) / 0.45
            pts = [(0, 0), (720, 0), (720, 70 + 70 * drape)]
            for i in range(8, -1, -1):
                pts.append((i * 90, 92 + 84 * drape
                            + 34 * math.sin(i * 1.7 + t * 2.2) * drape))
            pts.append((0, 70 + 70 * drape))
            st.poly(pts, (255, 246, 224, 242))
            st.line(pts[2:], (13, 148, 138, 255), 7)
        st.bubble(168, 540, "cũng được…", 32, tail=(300, 716),
                  fill=(255, 240, 205, 255))
        st.badge(360, 392 if col < 0.55 else 262, "KHOE DÈ DẶT…", 42,
                 (13, 148, 138, 255))
    elif sn == 12:
        st.tent(gy, t, tear=1.0, collapse=1.0)
        base = st.tu(272, gy, 440, expr="lo", pose="plead",
                     blink=blink_at(t), look=1.0)
        st.person("na", 548, gy, 432, expr="cuoi", pose="measure",
                  blink=blink_at(t, 0.2), look=-1.0)
        st.ruler(base[0] + 30, base[1] - 196, 128 * k * 0.92, t)
        st.bubble(168, 540, "xinh xắn…", 30, tail=(240, 716),
                  fill=(255, 240, 205, 255))
        st.badge(360, 252, "CANH ĐÚNG CỠ MŨ!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.0)) * 0.5)
    elif sn == 13:
        base = st.tu(360, gy + bob * 0.6, 456, expr="cuoi", pose="wave_a"
                     if int(t * 1.6) % 2 == 0 else "point_up",
                     blink=blink_at(t), look=0.0)
        st.sparkles(base[0], base[1] - 90, t, n=9, rad=150)
        st.rings(base[0], base[1] - 80, t, col=(13, 178, 160), n=3, r0=70)
        st.bubble(156, 540, "chạy êm…", 32, tail=(292, 716),
                  fill=(255, 240, 205, 255))
        st.badge(360, 302, "NHỎ DẦN… VỪA XINH!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 14:
        hover = 46 + math.sin(t * 3.4) * 13
        base = st.tu(292, gy, 448, expr="lo", pose="hold",
                     blink=blink_at(t), look=0.4,
                     squash=1.0 + 0.012 * math.sin(t * 7))
        st.person("bap", 552, gy, 424, expr="ngac", pose="cheer",
                  blink=blink_at(t, 0.3), look=-1.0,
                  squash=1.0 - 0.03 * abs(math.sin(t * 5.6)))
        st.cake(552, gy - 452, 0.8)
        st.sparkles(base[0], base[1] - 110, t, n=7, rad=120)
        st.badge(360, 312, "SẮP VỪA RỒI!", 46, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 15:
        land = seg(lt, 0.8, 2.2)
        hover = (1 - land) * (44 + math.sin(t * 3.4) * 10)
        base = st.tu(300, gy, 450, expr="tit" if lt > 2.4 else "lo",
                     pose="wipe" if lt > 2.6 else "hold",
                     blink=0 if lt > 2.4 else blink_at(t), look=0.6)
        st.person("na", 550, gy, 432, expr="tit", pose="cheer",
                  blink=0, look=-1.0, squash=1.0 - 0.03 * abs(math.sin(t * 5)))
        if land > 0.9:
            st.hearts(base[0] + 70, base[1] - 90, t, n=4)
            st.bubble(150, 512, "bíp! ♥", 34, tail=(base[0] - 24, base[1] - 60))
            st.rings(base[0], base[1] - 60, t, col=(255, 110, 160), n=2, r0=56)
        st.badge(360, 396, "ĐÁP GỌN LÊN MŨ!", 46, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 16:
        base = st.tu(360, gy + bob * 0.5, 464, expr="cuoi", pose="point_up",
                     blink=blink_at(t), look=0.0)
        st.sparkles(base[0], base[1] - 70, t, n=8, rad=118)
        st.hearts(base[0] - 110, base[1] - 40, t, n=3)
        st.badge(360, 392, "KHÔNG KHOE, KHÔNG CHÊ", 42, (13, 148, 138, 255))
    elif sn == 17:
        base = st.tu(272, gy, 442, expr="cuoi" if lt < 6.4 else "ngac",
                     pose="wave_a" if lt < 6.4 else "wide",
                     blink=blink_at(t), look=1.0)
        bx = lerp(770, 552, seg(lt, 0.3, 4.6))
        st.ba(bx, gy, 424, expr="cuoi", pose=wave_pose,
              blink=blink_at(t, 0.4), look=-1.0,
              leg=math.sin(t * 8.4) * 0.8 if lt < 4.6 else 0.0)
        if lt > 6.2:
            st.bubble(500, 470, "to rồi nhỉ!", 36, tail=(bx - 30, gy - 330),
                      fill=(255, 226, 238, 255))
            st.rings(272, gy - 300, t, col=(255, 110, 160), n=3, r0=90)
            st.sweat(272, gy - 442 * 0.98, t, n=4)
        st.badge(360, 392, "BÀ KHEN TÚ…", 44, (196, 84, 128, 255),
                 pop=abs(math.sin(t * 3.0)) * 0.5)
    else:  # 18: Tu nho lai trong quan, Na + Bap cuoi
        shrink = seg(lt, 0.8, 4.4)
        tu_h = lerp(442, 168, shrink)
        # than nho lai, chan lot trong quan khong lo, dau+mu tho tren cap quan
        base = st.tu(360, gy - lerp(0, 212, shrink), tu_h, expr="ngac",
                     pose="wide", blink=blink_at(t), look=0.0)
        if shrink > 0.25:
            # quan xam than khong lo trum kin nguoi, chi mu + chom toc tho ra
            pw = lerp(120, 262, shrink)
            ph = lerp(90, 252, shrink)
            st.poly([(360 - pw / 2, gy), (360 - pw * 0.34, gy - ph),
                     (360 + pw * 0.34, gy - ph), (360 + pw / 2, gy)],
                    (74, 78, 92, 255))
            st.rr(360 - pw * 0.36, gy - ph - 34, 360 + pw * 0.36, gy - ph + 16,
                  14, (56, 60, 74, 255), OUTLINE, 4)
            for sgn in (-1, 1):
                st.rr(360 + sgn * pw * 0.30 - 44, gy - ph * 0.52,
                      360 + sgn * pw * 0.30 + 44, gy - ph * 0.52 + 76, 12,
                      (56, 60, 74, 255), OUTLINE, 3)
                st.line([(360 + sgn * pw * 0.30 - 44, gy - ph * 0.52 + 24),
                         (360 + sgn * pw * 0.30 + 44, gy - ph * 0.52 + 24)],
                        (255, 214, 64, 255), 4)
            st.text(360, gy - ph * 0.24, "quần của Tú", 28,
                    (220, 226, 240, 255))
        st.person("na", 126, gy, 428, expr="tit", pose="point",
                  blink=0, look=1.0, squash=1.0 - 0.04 * abs(math.sin(t * 6.4)))
        st.person("bap", 596, gy, 422, expr="tit", pose="cheer",
                  blink=0, look=-1.0, squash=1.0 - 0.04 * abs(math.sin(t * 6.4 + 1)))
        st.cake(596, gy - 448, 0.8)
        if shrink > 0.6:
            st.bubble(360, gy - 486, "ơ… mình bé tí?!", 34,
                      tail=(360, gy - 392), fill=(224, 246, 255, 255))
        st.badge(360, 392, "LUẬT LẠI CHẠY RỒI TÚ ƠI!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)

    # xe tren mu (scale theo luat) ve sau nhan vat
    if base is not None:
        length = 0.284 * (tu_h if sn == 18 else 446) * k
        if sn in (1, 2, 3, 4):
            length = max(length, 15)
        lift = max(0.0, (k - 1.2)) * 12 + hover
        glow = 1.0 if k < 0.5 or sn in (5, 6, 13, 15, 16) else 0.35
        st.scooter(base[0] + (18 if k > 1.6 else 0), base[1] - lift,
                   length, t, tilt=tilt, glow=glow)
        if k < 0.5 and sn != 2:
            st.pea(base[0] + 64, base[1] - 6, 16)

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    return (lerp(x0, x1, kk), lerp(y0, y1, kk), 1 + (z - 1) * 0.34)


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
    txt = "XE05 • XE BÉ BẰNG HẠT ĐỖ"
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
    rng = np.random.default_rng(5)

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

    def bip(t0, k, gain=0.20, count=2):
        """Coi bip: xe cang nho tieng cang cao/yeu, xe to tieng tram."""
        base = clamp(1750 / math.sqrt(max(k, 0.08)), 340, 2400)
        for i in range(count):
            add(tone(base, base * 0.96, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(base * 1.25, base * 1.2, 0.14, gain * 0.5, "square"),
                t0 + i * 0.20)

    def pop_scale(t0, k_from, k_to):
        """Pop phong to (tram dan) / thu nho (cao dan) theo luat co xe."""
        f0 = clamp(900 / math.sqrt(max(k_from, 0.08)), 220, 1600)
        f1 = clamp(900 / math.sqrt(max(k_to, 0.08)), 220, 1600)
        add(tone(f0, f1, 0.42, 0.30, "sine", decay=0.30), t0)
        add(noise(0.12, 0.10, lp=14, decay=0.06), t0)
        bip(t0 + 0.45, k_to, gain=0.16, count=1)

    def whisper(t0, dur=0.7):
        # hoi thi tham mem (khong gia giong thoai)
        add(noise(dur, 0.10, sweep=(3, 6), decay=dur * 0.8), t0, pan=-0.2)
        add(noise(dur * 0.7, 0.07, sweep=(5, 3), decay=dur * 0.6), t0 + 0.12,
            pan=0.15)

    def rip(t0, dur=1.1, gain=0.26):
        add(noise(dur, gain, sweep=(2, 14), decay=dur * 0.7), t0)
        for i in range(6):
            add(noise(0.09, gain * 0.8, lp=3, decay=0.04), t0 + i * dur / 6)

    def whoosh(t0, dur=1.2, gain=0.15):
        add(noise(dur, gain, sweep=(90, 8)), t0)
        add(noise(dur, gain * 0.8, sweep=(8, 90)), t0 + dur * 0.5)

    def ting(t0, gain=0.15, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def steps(t0, dur, rate=4.2, gain=0.13):
        i = 0
        while i / rate < dur:
            add(noise(0.09, gain, sweep=(40, 90), decay=0.05),
                t0 + i / rate, pan=0.2 if i % 2 else -0.2)
            i += 1

    # nhac nen ke thua xe05: NHAC-005 am ap san nha + NHAC-055 vui nhon,
    # luan phien loop crossfade 2s, gain vua phai duoi SFX
    music = []
    for pat in ("assets/nhac/NHAC-005*xe05.wav", "assets/nhac/NHAC-055*xe05.wav"):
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
            add(clip, tcur, gain=0.62)
            tcur += len(clip) / SR - 2.0
            idx += 1
    # SFX ke thua xe05 + nhac chuyen
    for pat, t0, g in (("assets/sfx/SFX-017*xe05.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-018*xe05.wav", 23.3, 0.9),
                       ("assets/sfx/SFX-019*xe05.wav", 63.3, 0.9),
                       ("assets/sfx/SFX-020*xe05.wav", 163.3, 0.9),
                       ("assets/nhac-chuyen/NCH-023*xe05.wav", 93.0, 0.45)):
        p = _asset(pat)
        if p:
            add(_read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    bip(1.2, 0.10, gain=0.10, count=3)                    # 1 bip rat khe
    bip(5.0, 0.10, gain=0.14, count=2)                    # 2 xe vay guong
    ting(6.4, freq=1976)
    for i in range(4):                                    # 3 khoe -> bip nho dan
        bip(14.4 + i * 1.9, 1.0 / (2 ** i), gain=0.16 - i * 0.025, count=1)
        whisper(13.8 + i * 1.9, 0.5)
    arp(24.2, [659, 784, 988, 1319])                      # 4 luat ro roi
    bip(28.0, 0.10, gain=0.13, count=2)
    whisper(35.0, 0.8)                                    # 5 be ti lan 1
    for (t0, k1), (_, k0) in zip(SCALE_EVENTS[1:], SCALE_EVENTS):
        if 36.0 <= t0 <= 68.0:                            # 5-8 lon tung nhip
            if t0 >= 45.0:
                whisper(t0 - 0.85, 0.7)
            pop_scale(t0, k0, k1)
    steps(53.4, 2.0)                                      # 7 Bap chay vao
    arp(54.2, [523, 659, 784], gain=0.11)
    rip(63.8, 1.3, 0.28)                                  # 8 xuyen mai leu
    bip(70.0, 3.10, gain=0.22, count=2)                   # 9 coi tram xe lon
    add(tone(196, 147, 0.5, 0.22, "pluck", decay=0.35), 74.0)
    bip(86.0, 3.10, gain=0.20, count=2)                   # 10 san chat kin
    whisper(94.6, 0.6)                                    # 11 khoe de dat
    pop_scale(94.0, 3.10, 2.55)
    whoosh(95.2, 1.6, 0.18)                               # mai leu sup
    rip(95.6, 0.9, 0.16)
    for t0, k0, k1 in ((97.0, 2.55, 2.30), (105.0, 2.30, 2.00),
                       (109.0, 2.00, 1.72), (115.0, 1.72, 1.45),
                       (119.0, 1.45, 1.25), (124.0, 1.25, 1.12)):
        whisper(t0 - 0.7, 0.55)                           # khoe nhe tung cau
        pop_scale(t0, k0, k1)
    ting(127.0, freq=1568)                                # 14 sap vua
    ting(130.5, freq=1760)
    pop_scale(135.0, 1.12, 1.00)                          # 15 dap xuong mu
    add(tone(147, 98, 0.35, 0.24, "sine", decay=0.18), 135.5)   # thud nhe
    arp(136.2, [784, 988, 1175, 1568], gain=0.14)
    bip(137.4, 1.00, gain=0.17, count=2)
    arp(144.0, [659, 784, 988], gain=0.12)                # 16 binh yen
    bip(148.0, 1.00, gain=0.15, count=1)
    steps(153.6, 4.0)                                     # 17 Ba di qua cong
    ting(159.4, freq=1319)
    add(tone(880, 220, 1.5, 0.20, "sine", decay=1.1), 163.9)    # 18 Tu nho lai
    whoosh(163.9, 1.4, 0.14)
    pop_scale(166.5, 1.0, 0.4)
    arp(168.2, [523, 659, 784, 1047], gap=0.15, gain=0.15)      # chot hai
    bip(170.2, 0.4, gain=0.14, count=2)

    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix * (0.89 / peak)
    # fade cuoi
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
    st = Stage(_bg("san"))
    st.clouds(1.6)
    base = st.tu(330, 1062, 500, expr="ngac", pose="wide", blink=0, look=0.0)
    st.scooter(base[0], base[1] - 10, 30, 1.6, tilt=4, glow=1.0)
    st.pea(base[0] + 92, base[1] - 12, 24)
    st.el(560 - 118, base[1] - 208, 560 + 118, base[1] + 28,
          (214, 242, 250, 255), OUTLINE, 6)
    st.magnifier(560, base[1] - 90, 250, tilt=-16)
    # xe phong to trong kinh lup
    st.scooter(560, base[1] - 30, 170, 1.6, tilt=-4)
    st.person("na", 138, 1062, 400, expr="ngac", pose="point", blink=0, look=1.0)
    st.rings(base[0], base[1] - 16, 1.6, col=(255, 198, 26), n=2, r0=34)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, (txt, col) in enumerate((("XE BÉ BẰNG", (255, 214, 64)),
                                    ("HẠT ĐỖ!", (255, 255, 255)),
                                    ("KHOE TO LÀ NHỎ LẠI?", (255, 150, 190)))):
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 50 + i * 132), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
        f1 = ImageFont.truetype(FONT_B, 118)
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 130, 30, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE05", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "CHÊ NHỎ THÌ XE TO GẤP ĐÔI!"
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
    src = os.path.join(ROOT, "seo", "XE05.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE05"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE05.mp4", "srt": "XE05.srt",
                    "thumbnail": "XE05.jpg", "seo_json": "XE05-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE05.json",
                    "engine": "engine/render_xe05.py"}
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
