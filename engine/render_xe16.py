"""Render tron tap XE16 "San may bi may san" (162s, 19 canh, kich-ban/XE16.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE12).
Tu/Na/Bap, may nhiep anh giơ may duoi, may tro ly cam bang hat sang, dan may
che mat troi, xep hai hang chup tap the cho nang lot, anh chi thay mu.
Camera zoom/pan that, phu de dot + SRT. Am thanh: nhac + SFX synth (numpy).
GIONG THOAI: HOLD cho TTS tieng Viet (khong dung beep/formant gia thoai).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt>
"""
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
from chars import draw_person, draw_cake_box
from render_xe01 import clamp, lerp, ease, seg, track, arc_pos

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE16.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Mây nhiếp ảnh": (170, 225, 255), "Mây trợ lý": (255, 170, 215)}


def D(v):
    return v * S


def rr(d, box, radius=0, **kw):
    """rounded_rectangle an toan: lam tron toa do + kep radius
    (PIL loi x1<x0 voi toa do float o hop nho)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    if x1 < x0:
        x0, x1 = x1, x0
    if y1 < y0:
        y0, y1 = y1, y0
    r = max(0, min(int(round(radius)), (x1 - x0) // 2, (y1 - y0) // 2))
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, **kw)

def mixc(a, b, k):
    return tuple(int(lerp(a[i], b[i], k)) for i in range(3))


# ---------------------------------------------------------------- cache sprite
_cache = {}


def cached(key, fn):
    if key not in _cache:
        if len(_cache) > 700:
            _cache.clear()
        _cache[key] = fn()
    return _cache[key]


def r2(v, step=0.02):
    return round(v / step) * step


def tu_sprite(h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, scarf=0.0):
    key = ("tu", int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(scarf, 0.25))
    return cached(key, lambda: draw_tu(int(h * S), expr=expr, cap="on", wheel_angle=0.6,
                                       hand_l=hand_l, hand_r=hand_r, blink=blink,
                                       look_dx=look, leg_swing=leg,
                                       squash=squash, scarf_wave=scarf))


def person_sprite(kind, h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, wig=0.0):
    key = (kind, int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(wig, 0.25))
    return cached(key, lambda: draw_person(kind, int(h * S), expr=expr, hand_l=hand_l,
                                           hand_r=hand_r, blink=blink, look_dx=look,
                                           leg_swing=leg, squash=squash, hair_wiggle=wig))


def scooter_sprite(length, wheel, flip):
    key = ("sc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip)
    return cached(key, lambda: draw_scooter(max(30, int(length * S)),
                                            wheel_angle=wheel, flip=flip))


def cap_sprite(width):
    key = ("cap", int(width))
    return cached(key, lambda: draw_cap(int(width * S), scooter=True, wheel_angle=0.6))


def cakebox_sprite(wdt):
    key = ("cakebox", int(wdt))
    return cached(key, lambda: draw_cake_box(int(wdt * S)))


# ---------------------------------------------------------------- flash
FLASH_TIMES = []
for _t in np.arange(0.5, 3.0, 0.55):
    FLASH_TIMES.append((float(_t), 0.75))
for _t in np.arange(3.6, 11.0, 0.62):
    FLASH_TIMES.append((float(_t), 0.8))
for _t in (12.2, 14.0, 15.8, 17.6):
    FLASH_TIMES.append((_t, 0.65))
for _t in (21.5, 24.5, 27.0):
    FLASH_TIMES.append((_t, 0.4))
_rng = np.random.default_rng(16)
for _t in sorted(_rng.uniform(37.6, 45.6, 16)):
    FLASH_TIMES.append((float(_t), 0.85))
FLASH_TIMES += [(106.6, 1.6), (131.5, 1.0), (156.5, 0.8), (159.5, 0.6)]


def flash_k(t):
    k = 0.0
    for ft, amp in FLASH_TIMES:
        dt = t - ft
        if 0 <= dt < 0.22:
            k = max(k, amp * (1 - dt / 0.22))
    return k


# ---------------------------------------------------------------- trang thai troi
def sky_state(t):
    """dark 0..1 (dan may che mat troi), sun (x,y), ray 0..1 (nang lot khe)."""
    dark = seg(t, 38.5, 45.0) * (1 - seg(t, 80.0, 88.5))
    sun_x = track(t, [(0, 512), (73, 470), (91, 362), (162, 362)])
    sun_y = track(t, [(0, 478), (37, 452), (82, 448), (100, 408), (162, 372)])
    ray = seg(t, 84.0, 90.0) * (1 - seg(t, 109.0, 116.0))
    return dark, sun_x, sun_y, ray


def _pine(d, x, y, h, col=(30, 92, 66, 255)):
    rr(d, [D(x - h * 0.045), D(y - h * 0.22), D(x + h * 0.045), D(y)],
                        radius=D(4), fill=(110, 74, 48, 255))
    for i, (ww, yy) in enumerate([(0.62, 0.16), (0.48, 0.42), (0.33, 0.66)]):
        top = y - h * (yy + 0.38)
        d.polygon([(D(x - h * ww / 2), D(y - h * yy)), (D(x), D(top)),
                   (D(x + h * ww / 2), D(y - h * yy))],
                  fill=tuple(min(255, c + i * 14) for c in col[:3]) + (255,),
                  outline=(22, 70, 50, 255), width=max(1, int(2.4 * S)))


def draw_bg(t):
    dark, sun_x, sun_y, ray = sky_state(t)
    img = Image.new("RGB", (W, H), (70, 80, 160))
    d = ImageDraw.Draw(img, "RGBA")

    def poly(pts, fill, outline=None, ow=3):
        p = [(D(u), D(v)) for u, v in pts]
        d.polygon(p, fill=fill)
        if outline:
            d.line(p + [p[0]], fill=outline, width=max(1, int(ow * S)), joint="curve")

    def el(x0, y0, x1, y1, fill, outline=None, ow=3):
        d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                  width=max(1, int(ow * S)) if outline else 1)

    # troi binh minh: tim dam -> hong -> cam (toi dan khi may che)
    top_c = mixc((58, 66, 150), (26, 30, 66), dark)
    mid_c = mixc((238, 120, 150), (92, 74, 110), dark)
    low_c = mixc((255, 176, 92), (120, 92, 96), dark)
    for i in range(44):
        tt = i / 43
        col = mixc(top_c, mid_c, tt * 2) if tt < 0.5 else mixc(mid_c, low_c, tt * 2 - 1)
        d.rectangle([0, D(760 * tt), W, D(760 * (tt + 1 / 44)) + 2], fill=col)
    # sao mo luc sang som / khi troi toi
    star_a = int(120 + 110 * dark)
    rng = np.random.default_rng(4)
    for _ in range(46):
        x, y = rng.uniform(6, 714), rng.uniform(16, 330)
        r = rng.uniform(1.6, 3.4)
        el(x - r, y - r, x + r, y + r, (255, 250, 225, star_a))
    # mat troi + quang
    glow = mixc((255, 214, 110), (150, 130, 130), dark)
    for rr, aa in ((150, 46), (108, 66), (76, 92)):
        el(sun_x - rr, sun_y - rr, sun_x + rr, sun_y + rr, glow + (aa,))
    sun_c = mixc((255, 226, 110), (196, 172, 160), dark)
    el(sun_x - 56, sun_y - 56, sun_x + 56, sun_y + 56, sun_c, OUTLINE, 3)
    el(sun_x - 40, sun_y - 42, sun_x + 34, sun_y + 30,
       mixc((255, 244, 180), (210, 190, 175), dark))
    # tia nang lot khe giua hai hang may
    if ray > 0.02:
        a = int(165 * ray)
        poly([(sun_x - 44, sun_y + 30), (sun_x + 44, sun_y + 30),
              (sun_x + 150, 1160), (sun_x - 150, 1160)], (255, 232, 150, a))
        poly([(sun_x - 20, sun_y + 30), (sun_x + 20, sun_y + 30),
              (sun_x + 74, 1160), (sun_x - 74, 1160)], (255, 246, 195, int(150 * ray)))
        el(sun_x - 170, 1086, sun_x + 170, 1186, (255, 238, 170, int(105 * ray)))
    # day nui xa tim + tuyet
    far = mixc((104, 96, 170), (52, 52, 96), dark)
    poly([(-40, 790), (110, 430), (260, 790)], far)
    poly([(72, 522), (110, 430), (150, 522), (128, 500), (110, 524), (92, 498)],
         mixc((255, 240, 240), (190, 190, 215), dark))
    poly([(452, 790), (612, 408), (770, 790)], mixc((92, 86, 160), (46, 46, 90), dark))
    poly([(568, 506), (612, 408), (658, 506), (632, 482), (612, 508), (590, 480)],
         mixc((255, 240, 240), (190, 190, 215), dark))
    poly([(150, 800), (360, 540), (580, 800)], mixc((76, 110, 150), (40, 54, 88), dark))
    # bien may duoi dinh (troi nhu song), phoi hong binh minh
    sea = mixc((255, 226, 224), (150, 140, 168), dark)
    sea_sh = mixc((244, 196, 210), (128, 120, 150), dark)
    for row, (yy, sc, sp) in enumerate([(742, 1.0, 7), (798, 1.25, 11), (856, 1.5, 16)]):
        off = (t * sp + row * 90) % 240
        for i in range(-2, 6):
            cx = i * 240 - off + 60
            for dx, dy, r in [(-70, 10, 52), (0, -14, 66), (70, 10, 54), (0, 16, 58)]:
                el(cx + (dx - r) * sc, yy + (dy - r * 0.55) * sc,
                   cx + (dx + r) * sc, yy + (dy + r * 0.55) * sc,
                   sea if row < 2 else sea_sh)
    # dinh nui da: san phang cho nhan vat dung
    rock = mixc((122, 108, 128), (66, 60, 84), dark)
    rock_hi = mixc((158, 142, 158), (86, 80, 104), dark)
    poly([(-30, 1280), (-30, 1010), (90, 928), (300, 888), (520, 888),
          (660, 940), (750, 1030), (750, 1280)], rock)
    poly([(-30, 1060), (90, 962), (300, 922), (520, 922), (660, 972),
          (750, 1056), (750, 1120), (-30, 1120)], rock_hi)
    # mat san co + duong mon
    grass = mixc((92, 178, 96), (48, 96, 64), dark)
    poly([(30, 1280), (70, 1030), (210, 958), (520, 958), (650, 1024),
          (700, 1280)], grass)
    poly([(252, 1280), (322, 1004), (408, 1004), (486, 1280)],
         mixc((222, 192, 140), (140, 122, 100), dark))
    # vet da + hoa co
    rng2 = np.random.default_rng(16)
    for _ in range(26):
        x, y = rng2.uniform(20, 700), rng2.uniform(1010, 1250)
        el(x - 14, y - 6, x + 14, y + 6, rock_hi + (160,))
    for _ in range(34):
        x, y = rng2.uniform(16, 704), rng2.uniform(990, 1256)
        col = [(255, 214, 64), (255, 150, 180), (255, 255, 255)][int(rng2.integers(0, 3))]
        el(x - 5, y - 5, x + 5, y + 5, mixc(col, (90, 90, 110), dark))
    # thong hai ben dinh
    pine_c = mixc((30, 92, 66), (18, 52, 44), dark)
    _pine(d, 52, 1046, 250, pine_c + (255,))
    _pine(d, 116, 1010, 168, pine_c + (255,))
    _pine(d, 676, 1052, 262, pine_c + (255,))
    _pine(d, 612, 1006, 156, pine_c + (255,))
    return img.convert("RGBA")


# ---------------------------------------------------------------- Stage
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=50):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(40, 44, 60, alpha))

    def paste(self, sprite, anchors, gx, gy):
        self.img.alpha_composite(sprite, (int(D(gx) - anchors["ground"][0]),
                                          int(D(gy) - anchors["ground"][1])))

    def tu(self, gx, gy, h=420, expr="cuoi", hand_l=(-0.30, 0.345), hand_r=(0.30, 0.345),
           blink=0.0, look=0.0, leg=0.0, squash=1.0, scarf=0.0):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, hand_l, hand_r, blink, look, leg, squash, scarf)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hand_l": (gx + hand_l[0] * h, gy - hand_l[1] * h),
                "hand_r": (gx + hand_r[0] * h, gy - hand_r[1] * h)}

    def person(self, kind, gx, gy, h=400, expr="cuoi", hand_l=None, hand_r=None,
               blink=0.0, look=0.0, leg=0.0, squash=1.0, wig=0.0):
        self.shadow(gx, gy, h * 0.60)
        hl = hand_l if hand_l is not None else (-0.30, 0.345)
        hr = hand_r if hand_r is not None else (0.30, 0.345)
        img, a = person_sprite(kind, h, expr, hl, hr, blink, look, leg, squash, wig)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hand_l": (gx + hl[0] * h, gy - hl[1] * h),
                "hand_r": (gx + hr[0] * h, gy - hr[1] * h)}

    def scooter(self, pos, length=300, flip=False, tilt=0.0, wheel=0.0):
        self.shadow(pos[0], pos[1], length * 0.92, alpha=54)
        img, a = scooter_sprite(length, wheel, flip)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    # ---------- may anh ----------
    def camera(self, cx, cy, wdt=120, flip=1, flash=0.0, tilt=0.0):
        d = self.d
        hgt = wdt * 0.72
        # than may
        rr(d, [D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(14),
                            fill=(44, 50, 66, 255), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        rr(d, [D(cx - wdt * 0.30), D(cy - hgt / 2 - wdt * 0.13),
                             D(cx + wdt * 0.06), D(cy - hgt / 2 + wdt * 0.04)],
                            radius=D(wdt * 0.045), fill=(64, 72, 92, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        # ong kinh
        lx = cx + flip * wdt * 0.10
        for rad_, col in ((0.30, (30, 34, 48, 255)), (0.23, (86, 160, 210, 255)),
                        (0.15, (150, 220, 250, 255)), (0.07, (255, 255, 255, 255))):
            d.ellipse([D(lx - wdt * rad_), D(cy - wdt * rad_), D(lx + wdt * rad_),
                       D(cy + wdt * rad_)], fill=col, outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
        # den flash + nut bam + den do
        fx = cx - flip * wdt * 0.34
        rr(d, [D(fx - wdt * 0.11), D(cy - hgt * 0.34),
                             D(fx + wdt * 0.11), D(cy - hgt * 0.06)],
                            radius=D(wdt * 0.04), fill=(255, 246, 200, 255), outline=OUTLINE,
                            width=max(1, int(2.6 * S)))
        d.ellipse([D(cx + flip * wdt * 0.30), D(cy - hgt / 2 - 12),
                   D(cx + flip * wdt * 0.30 + 18), D(cy - hgt / 2 + 6)],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(2.4 * S)))
        if flash > 0.03:
            self.flash_star(fx, cy - hgt * 0.2, 46 + 90 * flash, flash)
        return (fx, cy - hgt * 0.2)

    def flash_star(self, cx, cy, rad, k=1.0):
        d = self.d
        a = int(235 * clamp(k))
        for i in range(8):
            ang = i * math.pi / 4 + 0.3
            ln = rad * (1.0 if i % 2 == 0 else 0.62)
            d.line([(D(cx), D(cy)), (D(cx + math.cos(ang) * ln),
                                     D(cy + math.sin(ang) * ln))],
                   fill=(255, 244, 180, a), width=max(2, int(6 * S)))
        r = rad * 0.34
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  fill=(255, 252, 230, a))

    # ---------- nhan vat may ----------
    def cloud(self, cx, cy, wdt=230, expr="cuoi", prop=None, flip=1, tint=(255, 255, 255),
              band=None, bow=False, look=0.0, blink=0.0, flash=0.0, arm_wave=0.0,
              mouth=0.0):
        """May trang co mat/tay. prop: camera|reflector|megaphone|photo|point|wave|none.
        Tra dict tam + diem cam do."""
        d = self.d
        puffs = [(-0.34, 0.10, 0.30), (-0.14, -0.16, 0.37), (0.15, -0.20, 0.41),
                 (0.36, 0.06, 0.31), (0.0, 0.14, 0.44)]
        # bong duoi may
        d.ellipse([D(cx - wdt * 0.42), D(cy + wdt * 0.34), D(cx + wdt * 0.42),
                   D(cy + wdt * 0.50)], fill=(50, 56, 90, 46))
        # tay sau (trai man hinh)
        def arm(x0, y0, x1, y1):
            d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=OUTLINE,
                   width=max(2, int(wdt * 0.13 * S)), joint="curve")
            d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=tint + (255,),
                   width=max(2, int(wdt * 0.09 * S)), joint="curve")
            r = wdt * 0.075
            d.ellipse([D(x1 - r), D(y1 - r), D(x1 + r), D(y1 + r)],
                      fill=tint + (255,), outline=OUTLINE, width=max(1, int(2.6 * S)))

        hands = {}
        if prop == "camera":
            hands["l"] = (cx - wdt * 0.16, cy + wdt * 0.30)
            hands["r"] = (cx + wdt * 0.30, cy + wdt * 0.28)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        elif prop == "reflector":
            hands["l"] = (cx - wdt * 0.30, cy + wdt * 0.34)
            hands["r"] = (cx + wdt * 0.56, cy + wdt * 0.16 + arm_wave * 12)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        elif prop == "point":
            hands["l"] = (cx - wdt * 0.48, cy + wdt * 0.22)
            hands["r"] = (cx + flip * wdt * 0.62, cy - wdt * 0.06 + arm_wave * 10)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        elif prop == "wave":
            hands["l"] = (cx - wdt * 0.50, cy + wdt * 0.20)
            hands["r"] = (cx + wdt * 0.52, cy - wdt * 0.34 + arm_wave * 16)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        elif prop in ("megaphone", "photo"):
            hands["l"] = (cx - wdt * 0.28, cy + wdt * 0.32)
            hands["r"] = (cx + wdt * 0.34, cy + wdt * 0.30)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        else:
            hands["l"] = (cx - wdt * 0.52, cy + wdt * 0.24 + arm_wave * 8)
            hands["r"] = (cx + wdt * 0.52, cy + wdt * 0.24 - arm_wave * 8)
            arm(cx - wdt * 0.34, cy + wdt * 0.14, *hands["l"])
        # than may: vien truoc, trang sau
        ow = max(3.0, wdt * 0.022)
        for dx, dy, r in puffs:
            d.ellipse([D(cx + (dx - r) * wdt - ow), D(cy + (dy - r * 0.74) * wdt - ow),
                       D(cx + (dx + r) * wdt + ow), D(cy + (dy + r * 0.74) * wdt + ow)],
                      fill=OUTLINE)
        for dx, dy, r in puffs:
            d.ellipse([D(cx + (dx - r) * wdt), D(cy + (dy - r * 0.74) * wdt),
                       D(cx + (dx + r) * wdt), D(cy + (dy + r * 0.74) * wdt)],
                      fill=tint + (255,))
        # bong hong duoi than + vet sang tren
        d.ellipse([D(cx - wdt * 0.36), D(cy + wdt * 0.20), D(cx + wdt * 0.36),
                   D(cy + wdt * 0.44)], fill=(246, 214, 226, 120))
        d.ellipse([D(cx - wdt * 0.30), D(cy + wdt * 0.24), D(cx + wdt * 0.30),
                   D(cy + wdt * 0.42)], fill=tint + (255,))
        d.arc([D(cx - wdt * 0.22), D(cy - wdt * 0.42), D(cx + wdt * 0.16),
               D(cy - wdt * 0.08)], start=190, end=320,
              fill=(255, 255, 255, 235), width=max(2, int(wdt * 0.035 * S)))
        # bang do / mu nhiep anh
        if band:
            rr(d, [D(cx - wdt * 0.34), D(cy - wdt * 0.40),
                                 D(cx + wdt * 0.34), D(cy - wdt * 0.26)],
                                radius=D(wdt * 0.035), fill=band + (255,),
                                outline=OUTLINE, width=max(1, int(2.8 * S)))
            d.ellipse([D(cx - wdt * 0.07), D(cy - wdt * 0.385),
                       D(cx + wdt * 0.07), D(cy - wdt * 0.255)],
                      fill=(255, 214, 64, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
            f = ImageFont.truetype(FONT_B, int(wdt * 0.085 * S))
            d.text((D(cx), D(cy - wdt * 0.322)), "★", font=f,
                   fill=(180, 90, 20, 255), anchor="mm")
        if bow:
            bx, by = cx + wdt * 0.26, cy - wdt * 0.40
            d.polygon([(D(bx), D(by)), (D(bx + wdt * 0.20), D(by - wdt * 0.12)),
                       (D(bx + wdt * 0.20), D(by + wdt * 0.10))],
                      fill=(255, 110, 160, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
            d.polygon([(D(bx), D(by)), (D(bx - wdt * 0.18), D(by - wdt * 0.13)),
                       (D(bx - wdt * 0.16), D(by + wdt * 0.11))],
                      fill=(255, 140, 185, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
            r = wdt * 0.055
            d.ellipse([D(bx - r), D(by - r), D(bx + r), D(by + r)],
                      fill=(232, 64, 120, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
        # mat
        ey = cy - wdt * 0.04
        for sgn in (-1, 1):
            ex = cx + sgn * wdt * 0.15
            bw = wdt * 0.085
            if expr == "ngac":
                pts = [(ex - bw, ey - wdt * 0.15), (ex, ey - wdt * 0.19),
                       (ex + bw, ey - wdt * 0.15)]
            elif expr == "lo":
                pts = [(ex - sgn * bw, ey - wdt * 0.16), (ex + sgn * bw, ey - wdt * 0.11)]
            else:
                pts = [(ex - bw, ey - wdt * 0.13), (ex, ey - wdt * 0.16),
                       (ex + bw, ey - wdt * 0.13)]
            d.line([(D(u), D(v)) for u, v in pts], fill=(40, 44, 60, 255),
                   width=max(2, int(wdt * 0.028 * S)), joint="curve")
            er = wdt * (0.062 if expr == "ngac" else 0.052)
            if expr == "tit" or blink > 0.5:
                d.arc([D(ex - er), D(ey - er * 0.8), D(ex + er), D(ey + er * 0.9)],
                      start=200, end=340, fill=OUTLINE,
                      width=max(2, int(wdt * 0.024 * S)))
            else:
                d.ellipse([D(ex - er * 0.82), D(ey - er), D(ex + er * 0.82), D(ey + er)],
                          fill=(255, 255, 255, 255), outline=OUTLINE,
                          width=max(1, int(2.2 * S)))
                px, py = ex + look * wdt * 0.022, ey
                pr = er * 0.5
                d.ellipse([D(px - pr), D(py - pr), D(px + pr), D(py + pr)],
                          fill=(30, 32, 42, 255))
                d.ellipse([D(px - pr * 0.3), D(py + pr * 0.2),
                           D(px + pr * 0.3), D(py + pr * 0.8)], fill=(255, 255, 255, 255))
            bx = cx + sgn * wdt * 0.27
            d.ellipse([D(bx - wdt * 0.06), D(cy + wdt * 0.06),
                       D(bx + wdt * 0.06), D(cy + wdt * 0.14)],
                      fill=(255, 170, 190, 190))
        my = cy + wdt * 0.13
        if mouth > 0.25 or expr == "ngac":
            r = wdt * (0.045 + 0.035 * mouth)
            d.ellipse([D(cx - r), D(my - r * 0.8), D(cx + r), D(my + r * 1.1)],
                      fill=(150, 60, 70, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
            d.ellipse([D(cx - r * 0.55), D(my + r * 0.35), D(cx + r * 0.55),
                       D(my + r * 1.0)], fill=(255, 140, 150, 255))
        elif expr == "lo":
            pts = [(cx - wdt * 0.07 + i * wdt * 0.023,
                    my + (wdt * 0.014 if i % 2 else -wdt * 0.014)) for i in range(7)]
            d.line([(D(u), D(v)) for u, v in pts], fill=OUTLINE,
                   width=max(2, int(wdt * 0.024 * S)), joint="curve")
        else:
            d.arc([D(cx - wdt * 0.10), D(my - wdt * 0.07), D(cx + wdt * 0.10),
                   D(my + wdt * 0.09)], start=15, end=165, fill=OUTLINE,
                  width=max(2, int(wdt * 0.028 * S)))
        # tay truoc + dao cu
        arm(cx + wdt * 0.34, cy + wdt * 0.14, *hands["r"])
        info = {"cx": cx, "cy": cy, "w": wdt, "hand_l": hands["l"], "hand_r": hands["r"]}
        if prop == "camera":
            info["flash_pt"] = self.camera(cx + flip * wdt * 0.10, cy + wdt * 0.34,
                                           wdt * 0.62, flip=flip, flash=flash)
        elif prop == "reflector":
            rx, ry = cx - wdt * 0.52, cy + wdt * 0.30
            rr(d, [D(rx - wdt * 0.30), D(ry - wdt * 0.34),
                                 D(rx + wdt * 0.30), D(ry + wdt * 0.34)],
                                radius=D(16), fill=(255, 238, 196, 255),
                                outline=OUTLINE, width=max(1, int(3.4 * S)))
            d.polygon([(D(rx - wdt * 0.30), D(ry + wdt * 0.34)),
                       (D(rx + wdt * 0.05), D(ry - wdt * 0.34)),
                       (D(rx + wdt * 0.30), D(ry - wdt * 0.34)),
                       (D(rx - wdt * 0.02), D(ry + wdt * 0.34))],
                      fill=(255, 255, 255, 200))
            rr(d, [D(rx - wdt * 0.30), D(ry - wdt * 0.34),
                                 D(rx + wdt * 0.30), D(ry + wdt * 0.34)],
                                radius=D(16), outline=(170, 185, 205, 255),
                                width=max(1, int(3 * S)))
            f = ImageFont.truetype(FONT_B, int(wdt * 0.11 * S))
            d.text((D(rx), D(ry)), "HẮT\nSÁNG", font=f, fill=(190, 130, 40, 255),
                   anchor="mm", align="center")
            info["reflector"] = (rx, ry)
        elif prop == "megaphone":
            mx, myy = cx + flip * wdt * 0.44, cy + wdt * 0.26
            d.polygon([(D(mx - flip * wdt * 0.10), D(myy - wdt * 0.09)),
                       (D(mx + flip * wdt * 0.34), D(myy - wdt * 0.30)),
                       (D(mx + flip * wdt * 0.34), D(myy + wdt * 0.30)),
                       (D(mx - flip * wdt * 0.10), D(myy + wdt * 0.09))],
                      fill=(232, 64, 64, 255), outline=OUTLINE,
                      width=max(1, int(3.4 * S)))
            d.ellipse([D(mx + flip * wdt * 0.34 - wdt * 0.07), D(myy - wdt * 0.30),
                       D(mx + flip * wdt * 0.34 + wdt * 0.07), D(myy + wdt * 0.30)],
                      fill=(255, 240, 220, 255), outline=OUTLINE,
                      width=max(1, int(3.2 * S)))
            rr(d, [D(mx - flip * wdt * 0.20), D(myy - wdt * 0.08),
                                 D(mx - flip * wdt * 0.02), D(myy + wdt * 0.08)],
                                radius=D(wdt * 0.04), fill=(255, 214, 64, 255), outline=OUTLINE,
                                width=max(1, int(2.8 * S)))
            info["megaphone"] = (mx + flip * wdt * 0.40, myy)
        return info

    def herd_cloud(self, cx, cy, wdt, i, t, flash=0.0, wave=False):
        tints = [(255, 255, 255), (255, 244, 238), (240, 248, 255), (255, 250, 230)]
        bands = [(255, 150, 70), (110, 200, 230), (255, 110, 160), (140, 220, 150),
                 (186, 150, 255)]
        bob = math.sin(t * 2.6 + i * 1.7) * 9
        expr = "tit" if i % 3 == 0 else "cuoi"
        return self.cloud(cx, cy + bob, wdt, expr=expr,
                          prop="wave" if wave else "camera",
                          flip=1 if cx < 360 else -1, tint=tints[i % 4],
                          band=bands[i % 5], look=0.6 if cx < 360 else -0.6,
                          blink=1.0 if ((t + i * 0.7) % 3.4) > 3.27 else 0.0,
                          flash=flash, arm_wave=math.sin(t * 9 + i * 2.0))

    # ---------- dao cu khac ----------
    def sign_summit(self, px, gy):
        d = self.d
        rr(d, [D(px - 11), D(gy - 190), D(px + 11), D(gy)],
                            radius=D(6), fill=(146, 102, 62, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        rr(d, [D(px - 96), D(gy - 262), D(px + 96), D(gy - 182)],
                            radius=D(14), fill=(255, 205, 66, 255), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        f = ImageFont.truetype(FONT_B, int(40 * S))
        d.text((D(px), D(gy - 240)), "SĂN MÂY", font=f, fill=(60, 40, 16, 255),
               anchor="mm")
        f2 = ImageFont.truetype(FONT_B, int(25 * S))
        d.text((D(px), D(gy - 202)), "ĐỈNH NÚI ↑", font=f2, fill=(120, 76, 24, 255),
               anchor="mm")

    def rock(self, cx, gy, wdt=300, hgt=120):
        d = self.d
        self.shadow(cx, gy, wdt * 0.95, alpha=56)
        d.polygon([(D(cx - wdt / 2), D(gy)), (D(cx - wdt * 0.34), D(gy - hgt * 0.82)),
                   (D(cx - wdt * 0.10), D(gy - hgt)), (D(cx + wdt * 0.28), D(gy - hgt * 0.94)),
                   (D(cx + wdt / 2), D(gy - hgt * 0.30)), (D(cx + wdt * 0.40), D(gy))],
                  fill=(138, 124, 146, 255), outline=OUTLINE,
                  width=max(1, int(3.6 * S)))
        d.polygon([(D(cx - wdt * 0.34), D(gy - hgt * 0.82)),
                   (D(cx - wdt * 0.10), D(gy - hgt)), (D(cx + wdt * 0.28), D(gy - hgt * 0.94)),
                   (D(cx + wdt * 0.10), D(gy - hgt * 0.55)),
                   (D(cx - wdt * 0.16), D(gy - hgt * 0.52))],
                  fill=(172, 158, 178, 255))
        d.line([(D(cx - wdt * 0.2), D(gy - hgt * 0.4)), (D(cx + wdt * 0.05), D(gy - 14))],
               fill=(104, 92, 116, 255), width=max(1, int(3.4 * S)))

    def cake_box(self, cx, cy, wdt=150, angle=0.0):
        img = cakebox_sprite(wdt)
        if angle:
            img = img.rotate(angle, expand=True, resample=Image.BICUBIC)
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))

    def bubble(self, cx, cy, text, t, col=(255, 255, 255), tail=(0, 60),
               fsize=38, pop=1.0):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(fsize * S * (0.7 + 0.3 * pop)))
        tw = d.textlength(text, font=f) / S
        wdt, hgt = tw + 52, fsize * 1.72
        x0, y0 = cx - wdt / 2, cy - hgt / 2
        d.polygon([(D(cx + tail[0] - 16), D(cy + hgt / 2 - 6)),
                   (D(cx + tail[0] + tail[1] * 0.4), D(cy + hgt / 2 + abs(tail[1]))),
                   (D(cx + tail[0] + 18), D(cy + hgt / 2 - 6))],
                  fill=col + (255,), outline=OUTLINE, width=max(1, int(3 * S)))
        rr(d, [D(x0), D(y0), D(x0 + wdt), D(y0 + hgt)], radius=D(26),
                            fill=col + (255,), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        d.text((D(cx), D(cy + 2)), text, font=f, fill=(30, 34, 48, 255), anchor="mm")
        return (cx, cy)

    def sparkles(self, cx, cy, t, n=7, rad=70, col=(255, 214, 64)):
        for i in range(n):
            ang = i * 2 * math.pi / n + t * 1.7
            rr = rad * (0.75 + 0.3 * math.sin(t * 5 + i * 2.0))
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.72
            sz = 9 + 6 * (0.5 + 0.5 * math.sin(t * 7 + i * 1.7))
            self.d.polygon([(D(x), D(y - sz)), (D(x + sz * 0.32), D(y - sz * 0.32)),
                            (D(x + sz), D(y)), (D(x + sz * 0.32), D(y + sz * 0.32)),
                            (D(x), D(y + sz)), (D(x - sz * 0.32), D(y + sz * 0.32)),
                            (D(x - sz), D(y)), (D(x - sz * 0.32), D(y - sz * 0.32))],
                           fill=col + (225,))

    def question(self, x, y, t, size=56, col=(232, 64, 64)):
        bob = math.sin(t * 6) * 6
        f = ImageFont.truetype(FONT_B, int(size * S))
        self.d.text((D(x), D(y + bob)), "?", font=f, fill=col + (255,),
                    stroke_width=3, stroke_fill=(255, 255, 255, 255), anchor="mm")

    def sound_waves(self, cx, cy, t, col=(232, 64, 64), n=3, r0=40):
        for i in range(n):
            k = ((t * 1.3 + i / n) % 1.0)
            r = r0 + k * 74
            a = int(235 * (1 - k))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=-52, end=52, fill=col + (a,),
                       width=max(2, int(7 * S)))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=128, end=232, fill=col + (a,),
                       width=max(2, int(7 * S)))

    def speed_lines(self, x, y, t, flip=False):
        dirn = -1 if flip else 1
        for i, dy in enumerate((-64, -34, -4)):
            ln = 58 + 32 * math.sin(t * 19 + i * 2.1)
            self.d.line([(D(x), D(y + dy)), (D(x - dirn * ln), D(y + dy))],
                        fill=(255, 255, 255, 175), width=max(2, int(6 * S)))

    def photo_card(self, cx, cy, wdt=430, tilt=0.0, reveal=1.0):
        """Tam anh tap the chup tu tren xuong: chi thay 10 cai mu + mu xe cua Tu."""
        d = self.d
        hgt = wdt * 1.18
        # bong + khung trang
        rr(d, [D(cx - wdt / 2 + 10), D(cy - hgt / 2 + 14),
                             D(cx + wdt / 2 + 10), D(cy + hgt / 2 + 14)],
                            radius=D(20), fill=(40, 44, 70, 110))
        rr(d, [D(cx - wdt / 2), D(cy - hgt / 2),
                             D(cx + wdt / 2), D(cy + hgt / 2)],
                            radius=D(20), fill=(255, 255, 255, 255), outline=OUTLINE,
                            width=max(1, int(4 * S)))
        ix0, iy0 = cx - wdt / 2 + 26, cy - hgt / 2 + 26
        ix1, iy1 = cx + wdt / 2 - 26, cy + hgt / 2 - 78
        rr(d, [D(ix0), D(iy0), D(ix1), D(iy1)], radius=D(14),
                            fill=(150, 205, 235, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        # san dinh nui nhin tu tren + hai hang may trang hai ben
        d.ellipse([D(ix0 + 30), D(iy0 + 40), D(ix1 - 30), D(iy1 - 30)],
                  fill=(120, 196, 110, 255))
        d.ellipse([D(cx - wdt * 0.21), D(iy0 + hgt * 0.20), D(cx + wdt * 0.21),
                   D(iy1 - hgt * 0.20)], fill=(222, 192, 140, 255))
        for sgn in (-1, 1):
            for j in range(4):
                hx = cx + sgn * (wdt * 0.335)
                hy = iy0 + 78 + j * (iy1 - iy0 - 140) / 3
                for dx, dy, r in [(-26, 6, 30), (0, -10, 38), (26, 6, 30), (0, 12, 34)]:
                    d.ellipse([D(hx + dx - r), D(hy + dy - r * 0.7),
                               D(hx + dx + r), D(hy + dy + r * 0.7)],
                              fill=(255, 255, 255, 245))
        # 10 cai mu (9 mu thuong + mu xe cua Tu o giua)
        hat_cols = [(232, 64, 64), (255, 150, 70), (186, 150, 255), (110, 200, 230),
                    (255, 110, 160), (140, 220, 150), (255, 214, 64), (90, 140, 230),
                    (240, 240, 240)]
        spots = [(-0.20, 0.16), (0.0, 0.12), (0.20, 0.16), (-0.21, 0.40), (0.21, 0.40),
                 (-0.20, 0.64), (0.0, 0.70), (0.20, 0.64), (0.0, 0.88)]
        hr = wdt * 0.092
        for (fx, fy), col in zip(spots, hat_cols):
            hx, hy = cx + fx * wdt, iy0 + fy * (iy1 - iy0)
            d.ellipse([D(hx - hr * 1.3), D(hy - hr * 0.55 + 8), D(hx + hr * 1.3),
                       D(hy + hr * 1.15 + 8)], fill=(60, 90, 60, 90))
            d.ellipse([D(hx - hr * 1.25), D(hy - hr * 0.62), D(hx + hr * 1.25),
                       D(hy + hr * 1.05)], fill=col + (255,), outline=OUTLINE,
                      width=max(1, int(2.8 * S)))          # luoi trai nhin tu tren
            d.ellipse([D(hx - hr), D(hy - hr), D(hx + hr), D(hy + hr)],
                      fill=col + (255,), outline=OUTLINE, width=max(1, int(3 * S)))
            d.arc([D(hx - hr * 0.7), D(hy - hr * 0.7), D(hx + hr * 0.7),
                   D(hy + hr * 0.7)], start=180, end=340,
                  fill=(255, 255, 255, 200), width=max(1, int(3 * S)))
            d.ellipse([D(hx - 7), D(hy - 7), D(hx + 7), D(hy + 7)],
                      fill=(255, 255, 255, 255), outline=OUTLINE,
                      width=max(1, int(2 * S)))
        # mu cua Tu o trung tam: xanh ngoc + xe tay ga tren dinh
        cap_img, cap_a = cap_sprite(wdt * 0.37)
        self.img.alpha_composite(cap_img, (int(D(cx) - cap_a["anchor"][0]),
                                           int(D(cy - hgt * 0.04) - cap_a["anchor"][1])))
        self.d = ImageDraw.Draw(self.img, "RGBA")
        d = self.d
        f = ImageFont.truetype(FONT_B, int(min(30, wdt * 0.072) * S))
        cap = "ẢNH TẬP THỂ • BÌNH MINH" if wdt >= 320 else "ẢNH TẬP THỂ"
        d.text((D(cx), D(cy + hgt / 2 - 40)), cap,
               font=f, fill=(70, 80, 110, 255), anchor="mm")
        if reveal < 1.0:  # anh dang hien dan (rua anh) - composite dung alpha
            ov = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
            od = ImageDraw.Draw(ov)
            rr(od, [D(cx - wdt / 2), D(cy - hgt / 2),
                                  D(cx + wdt / 2), D(cy + hgt / 2)],
                                 radius=D(20), fill=(245, 248, 255, int(235 * (1 - reveal))))
            self.img.alpha_composite(ov)
            self.d = ImageDraw.Draw(self.img, "RGBA")


def blink(t, phase=0.0):
    return 1.0 if ((t + phase) % 3.1) > 2.97 else 0.0


def talk_bob(t, active):
    return math.sin(t * 11) * 3.0 if active else math.sin(t * 2.4) * 2.0


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# vi tri dan may: roi rac -> chen che mat troi -> hai hang -> bay xa
HERD_SCATTER = [(96, 300), (196, 214), (330, 168), (470, 206), (612, 292),
                (70, 470), (652, 466), (150, 612), (576, 618), (360, 250)]
HERD_CROWD = [(150, 420), (262, 356), (380, 330), (498, 362), (596, 442),
              (104, 566), (222, 520), (500, 522), (620, 580), (360, 452)]
HERD_ROWS = [(104, 330), (118, 500), (128, 668), (150, 828), (148, 232),
             (616, 330), (602, 500), (592, 668), (570, 828), (572, 232)]
HERD_FAR = [(88, 226), (196, 168), (330, 140), (470, 162), (612, 222),
            (52, 356), (668, 352), (150, 300), (576, 306), (360, 196)]


def herd_pos(t, i):
    if t < 28:
        base = HERD_SCATTER[i]
        drift = (math.sin(t * 0.7 + i * 2.1) * 16, math.cos(t * 0.9 + i * 1.6) * 10)
        return base[0] + drift[0], base[1] + drift[1]
    if t < 64:
        k = seg(t, 37.5, 44.5)
        a, b = HERD_SCATTER[i], HERD_CROWD[i]
        jx = math.sin(t * 6.5 + i * 2.4) * 7 * k
        return lerp(a[0], b[0], k) + jx, lerp(a[1], b[1], k) + math.cos(t * 5.5 + i) * 6 * k
    if t < 127:
        k = seg(t, 82.5, 90.5)
        a, b = HERD_CROWD[i], HERD_ROWS[i]
        return (lerp(a[0], b[0], k) + math.sin(t * 2.2 + i * 1.9) * 5,
                lerp(a[1], b[1], k) + math.cos(t * 2.0 + i) * 5)
    k = seg(t, 145.0, 153.0)
    a, b = HERD_ROWS[i], HERD_FAR[i]
    return (lerp(a[0], b[0], k) + math.sin(t * 1.6 + i * 2.0) * 8,
            lerp(a[1], b[1], k) + math.cos(t * 1.8 + i) * 6)


def draw_herd(st, t, n=10, wdt=148, wave=False, skip=()):
    fk = flash_k(t)
    for i in range(n):
        if i in skip:
            continue
        x, y = herd_pos(t, i)
        fl = fk if (37 <= t <= 46 and i % 3 == int(t * 2) % 3) else 0.0
        st.herd_cloud(x, y, wdt - (i % 3) * 14, i, t, flash=fl, wave=wave)


def draw_frame(t):
    sc = scene_at(t)
    n = sc["scene"]
    t0, t1 = sc["start"], sc["end"]
    u = clamp((t - t0) / (t1 - t0))
    speaker = sc["speaker"]
    dark, sun_x, sun_y, ray = sky_state(t)
    st = Stage(draw_bg(t))
    d = st.d
    fk = flash_k(t)
    cam = (360, 700, 1.0)
    GY = 1136

    def tu_at(gx, gy=GY, h=432, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 3.6))
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú") * 0.4, h, **kw)

    def na_at(gx, gy=GY, h=408, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na") * 0.4, h, **kw)

    def bap_at(gx, gy=GY, h=388, **kw):
        kw.setdefault("blink", blink(t, 2.0))
        kw.setdefault("wig", math.sin(t * 5))
        return st.person("bap", gx, gy + talk_bob(t, speaker == "Bắp") * 0.4, h, **kw)

    def gesture(amp=0.05, base=(0.36, 0.62)):
        return (base[0] + math.sin(t * 7.5) * amp,
                base[1] + math.cos(t * 7.5) * 0.04)

    def wave_hand(base=(0.40, 0.90)):
        return (base[0] + math.sin(t * 11) * 0.05, base[1] + math.cos(t * 11) * 0.02)

    def photo_cloud(cx, cy, wdt=252, expr="cuoi", prop="camera", flip=-1, **kw):
        kw.setdefault("blink", blink(t, 0.6))
        kw.setdefault("mouth", abs(math.sin(t * 10)) if speaker == "Mây nhiếp ảnh" else 0.0)
        return st.cloud(cx + math.sin(t * 2.3) * 8, cy + math.sin(t * 3.1) * 11,
                        wdt, expr=expr, prop=prop, flip=flip,
                        band=(232, 64, 64), look=-0.7 if flip < 0 else 0.7,
                        flash=fk, **kw)

    def assist_cloud(cx, cy, wdt=168, expr="cuoi", prop="reflector", flip=-1, **kw):
        kw.setdefault("blink", blink(t, 1.7))
        kw.setdefault("mouth", abs(math.sin(t * 11)) if speaker == "Mây trợ lý" else 0.0)
        return st.cloud(cx + math.sin(t * 2.9 + 1) * 7, cy + math.sin(t * 3.8) * 9,
                        wdt, expr=expr, prop=prop, flip=flip, bow=True,
                        tint=(255, 248, 250), look=-0.7 if flip < 0 else 0.7,
                        flash=fk, **kw)

    if n == 1:
        # may giơ may duoi theo Tu dang chay tren dinh nui binh minh
        st.sign_summit(172, 1088)
        st.scooter((612, 1118), 238, wheel=0.4)
        run = math.sin(t * 13)
        tx = lerp(430, 292, seg(t, 0, 3, "io"))
        tu_at(tx, GY, 448, expr="ngac", leg=run * 0.9, look=0.9,
              hand_l=(-0.40, 0.62 + run * 0.10), hand_r=(0.42, 0.78 - run * 0.10),
              squash=1 + abs(math.sin(t * 13)) * 0.03)
        st.speed_lines(tx - 96, 920, t)
        cx = lerp(640, 540, seg(t, 0, 3, "io"))
        photo_cloud(cx, 516 + math.sin(t * 5) * 14, 258, expr="tit", flip=-1)
        st.speed_lines(cx + 120, 520, t, flip=True)
        st.bubble(512, 330, "TÁCH! TÁCH!", t, col=(255, 240, 190), tail=(30, 66),
                  fsize=38, pop=seg(t, 0.5, 0.9, "back"))
        st.question(tx + 66, 600, t)
        cam = (lerp(404, 372, u), 716, lerp(1.02, 1.08, u))

    elif n == 2:
        # may luon vong quanh Tu, chup lia lia moi goc; Tu che mat ne flash
        st.scooter((622, 1124), 226, wheel=0.4)
        ang = (t - t0) / (t1 - t0) * math.pi * 1.7 - 0.6
        cx = 360 + math.cos(ang) * 264
        cy = 498 + math.sin(ang) * 112
        flip = -1 if cx > 360 else 1
        back = math.sin(ang) < -0.55
        if back:
            photo_cloud(cx, cy, 218, expr="tit", flip=flip)
        cover = 0.5 + 0.5 * math.sin(t * 4.6)
        tu_at(360, GY, 452, expr="lo", look=0.9 if cx > 360 else -0.9,
              hand_l=(-0.16 - cover * 0.10, 0.86), hand_r=(0.18 + cover * 0.08, 0.88),
              leg=math.sin(t * 7) * 0.25)
        if not back:
            photo_cloud(cx, cy, 234, expr="tit", flip=flip)
        st.bubble(360, 252, "ĐỨNG YÊN NÀO!", t, col=(210, 238, 255), tail=(0, 60),
                  fsize=40, pop=seg(t, t0 + 0.6, t0 + 1.1, "back"))
        cam = (360, 700, lerp(1.0, 1.12, u))

    elif n == 3:
        # dau may anh: Tu giơ may cua minh, hai ben chia may vao nhau
        st.scooter((596, 1128), 252, wheel=0.4)
        info = tu_at(238, GY, 452, expr="cuoi", look=0.9,
                     hand_l=(0.06, 0.80), hand_r=(0.34, 0.84),
                     leg=math.sin(t * 3) * 0.08)
        st.camera(info["hand_r"][0] + 26, info["hand_r"][1] - 16, 128, flip=1,
                  flash=fk if int(t * 1.4) % 2 == 0 else 0.0)
        photo_cloud(540, 548, 262, expr="ngac", flip=-1)
        # tia ngam doi dau
        for yy in (700, 736):
            d.line([(D(392), D(yy)), (D(452), D(yy - 66))],
                   fill=(255, 120, 120, 170), width=max(2, int(4.5 * S)))
        st.bubble(360, 300, "AI SĂN AI ĐÂY?!", t, col=(255, 226, 150), tail=(0, 58),
                  fsize=38, pop=seg(t, t0 + 1.0, t0 + 1.5, "back"))
        cam = (372, 706, lerp(1.10, 1.18, u))

    elif n == 4:
        # Na giai thich luat; pan quanh dinh: may nao cung cam may anh
        draw_herd(st, t, n=8, wdt=132)
        st.sign_summit(146, 1096)
        tu_at(520, GY, 420, expr="ngac", look=-0.7,
              hand_l=(-0.34, 0.70), hand_r=(0.30, 0.40))
        na_at(300, GY, 430, expr="cuoi", look=0.5,
              hand_l=(-0.44, 0.84 + math.sin(t * 5) * 0.04),
              hand_r=gesture(base=(0.40, 0.72)))
        photo_cloud(596, 430, 196, expr="cuoi", flip=-1)
        cam = (lerp(330, 400, u), 706, 1.0)

    elif n == 5:
        # may tro ly cam bang hat sang, chi thang vao Tu, goi ca dan
        tu_at(168, GY, 414, expr="ngac", look=0.9,
              hand_l=(-0.32, 0.44), hand_r=(0.40, 0.80))
        photo_cloud(612, 408, 214, expr="cuoi", flip=-1)
        ax = lerp(300, 428, seg(t, t0, t0 + 2.2, "out"))
        assist_cloud(ax, 560, 196, expr="ngac", prop="reflector", flip=-1,
                     arm_wave=math.sin(t * 12))
        # mui ten chi vao ao vang
        d.line([(D(ax - 128), D(560)), (D(262), D(742))],
               fill=(232, 64, 64, 220), width=max(2, int(7 * S)))
        d.polygon([(D(262), D(742)), (D(292), D(716)), (D(244), D(706))],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))
        st.bubble(376, 300, "ÁO VÀNG KÌA!", t, col=(255, 214, 232), tail=(30, 74),
                  fsize=36, pop=seg(t, t0 + 1.4, t0 + 1.9, "back"))
        # dan may o xa bat dau keo toi
        for i in range(6):
            x, y = herd_pos(t, i)
            k = seg(t, t0 + 4.5, t1)
            st.herd_cloud(lerp(x, 360 + (x - 360) * 0.72, k),
                          lerp(y, y + 90, k), 126, i, t)
        cam = (372, 700, lerp(1.02, 1.08, u))

    elif n == 6:
        # ca dan chen nhau chup, phu kin dinh nui, mat troi bien mat, troi toi sam
        draw_herd(st, t, n=10, wdt=176)
        photo_cloud(360, 430, 246, expr="tit", flip=-1)
        assist_cloud(566, 612, 150, expr="ngac", prop="point", flip=-1,
                     arm_wave=math.sin(t * 13))
        na_at(520, GY, 398, expr="lo", look=-0.6,
              hand_l=(-0.38, 0.72), hand_r=(0.34, 0.86))
        tu_at(252, GY, 448, expr="ngac", look=0.8,
              hand_l=(-0.44, 0.92), hand_r=(0.46, 0.94),
              leg=math.sin(t * 6) * 0.2)
        st.bubble(360, 196, "CHE HẾT MẶT TRỜI RỒI!", t, col=(255, 226, 150),
                  tail=(0, 52), fsize=36, pop=seg(t, t0 + 3.4, t0 + 3.9, "back"))
        cam = (360, 690, lerp(1.0, 0.98, u) + 0.04)

    elif n == 7:
        # Bap mo mam trong toi tim hop banh, va xe, banh lan long loc
        draw_herd(st, t, n=8, wdt=158)
        st.scooter((560, 1128), 262, wheel=0.4, tilt=math.sin(t * 9) * 1.6
                   if 58.6 < t < 59.6 else 0.0)
        bx = lerp(196, 372, seg(t, t0, t0 + 3.6, "io"))
        bap_at(bx, GY, 404, expr="lo", look=0.7, leg=math.sin(t * 8) * 0.55,
               hand_l=(-0.46, 0.58 + math.sin(t * 9) * 0.10),
               hand_r=(0.48, 0.56 + math.cos(t * 9) * 0.10))
        # hop banh roi lan
        ck = seg(t, t0 + 3.8, t0 + 6.4, "out")
        cake_x = lerp(436, 252, ck)
        cake_y = 1096 - abs(math.sin(ck * math.pi * 3)) * 44 * (1 - ck)
        st.cake_box(cake_x, cake_y, 132, angle=ck * 300)
        tu_at(132, GY, 404, expr="lo", look=0.8,
              hand_l=(-0.30, 0.42), hand_r=(0.42, 0.66))
        st.question(bx + 74, 676, t, size=50)
        cam = (lerp(330, 392, u), 716, 1.10)

    elif n == 8:
        # Na leo len tang da, vay tay goi ca dan, ra hieu xep hang
        draw_herd(st, t, n=10, wdt=158)
        st.rock(300, GY + 6, 330, 138)
        na_at(300, GY - 132, 432, expr="cuoi", look=0.4,
              hand_l=(-0.46, 0.92 + math.sin(t * 10) * 0.05),
              hand_r=wave_hand())
        tu_at(528, GY, 404, expr="ngac", look=-0.8,
              hand_l=(-0.36, 0.66), hand_r=(0.32, 0.42))
        bap_at(634, GY, 348, expr="lo", look=-0.7,
               hand_l=(-0.34, 0.52), hand_r=(0.34, 0.52))
        st.cake_box(634, 1092, 100)
        st.bubble(318, 330, "XẾP HÀNG NÀO!", t, col=(220, 210, 255), tail=(-14, 120),
                  fsize=42, pop=seg(t, t0 + 1.2, t0 + 1.7, "back"))
        cam = (364, 690, lerp(1.0, 1.05, u))

    elif n == 9:
        # Tu dung giua lam mau; dan may xon xao, may nhiep anh gat gu
        draw_herd(st, t, n=10, wdt=156)
        nod = math.sin(t * 5.2) * 12
        photo_cloud(548, 500 + nod, 232, expr="cuoi", flip=-1)
        assist_cloud(158, 540, 146, expr="cuoi", prop="wave", flip=1,
                     arm_wave=math.sin(t * 10))
        tu_at(352, GY, 456, expr="tit", look=0.3,
              hand_l=(-0.48, 0.96), hand_r=wave_hand(),
              squash=1 + abs(math.sin(t * 6)) * 0.035)
        na_at(560, GY, 392, expr="cuoi", look=-0.7,
              hand_l=(-0.36, 0.70), hand_r=(0.34, 0.62))
        st.bubble(352, 356, "CHỤP TẬP THỂ!", t, col=(255, 226, 110), tail=(0, 150),
                  fsize=44, pop=seg(t, t0 + 1.4, t0 + 1.9, "back"))
        cam = (360, 700, lerp(1.04, 1.12, u))

    elif n == 10:
        # may nhiep anh cam loa chi huy, tro ly bay qua bay lai sap xep
        draw_herd(st, t, n=10, wdt=154)
        info = photo_cloud(300, 500, 258, expr="cuoi", prop="megaphone", flip=1)
        mx, my = info.get("megaphone", (470, 560))
        st.sound_waves(mx + 30, my, t, col=(232, 64, 64), r0=34)
        ax = 360 + math.sin((t - t0) * 1.55) * 228
        ay = 646 + math.cos((t - t0) * 3.1) * 44
        assist_cloud(ax, ay, 152, expr="cuoi", prop="point",
                     flip=1 if math.cos((t - t0) * 1.55) > 0 else -1,
                     arm_wave=math.sin(t * 13))
        tu_at(196, GY, 402, expr="cuoi", look=0.7,
              hand_l=(-0.32, 0.44), hand_r=(0.40, 0.70))
        na_at(520, GY, 398, expr="cuoi", look=-0.5,
              hand_l=(-0.44, 0.86), hand_r=(0.44, 0.86))
        cam = (360, 696, 1.08)

    elif n == 11:
        # dan may xep hai hang, khe giua mo ra, tia nang dau tien lot xuong
        draw_herd(st, t, n=10, wdt=158)
        photo_cloud(362, 208, 162, expr="tit", flip=-1)
        na_at(178, GY, 408, expr="cuoi", look=0.6,
              hand_l=(-0.48, 0.88), hand_r=(0.48, 0.88))
        tu_at(368, GY, 432, expr="ngac", look=-0.3,
              hand_l=(-0.40, 0.84), hand_r=(0.44, 0.90))
        bap_at(560, GY, 372, expr="ngac", look=-0.6,
               hand_l=(-0.40, 0.72), hand_r=(0.40, 0.72))
        st.cake_box(560, 1088, 108)
        if ray > 0.25:
            st.sparkles(362, 1010, t, n=8, rad=96, col=(255, 232, 150))
        cam = (360, 686, lerp(0.98, 1.06, u))

    elif n == 12:
        # nang chieu dung hop banh; Bap om banh cuoi tit, Tu Na ngam mat troi moc
        draw_herd(st, t, n=10, wdt=150)
        tu_at(144, GY, 408, expr="tit", look=0.6,
              hand_l=(-0.34, 0.60), hand_r=(0.42, 0.88))
        na_at(576, GY, 398, expr="tit", look=-0.6,
              hand_l=(-0.42, 0.88), hand_r=(0.34, 0.60))
        b = bap_at(360, GY, 430, expr="tit", look=0.0,
                   hand_l=(-0.30, 0.52), hand_r=(0.30, 0.52),
                   squash=1 + abs(math.sin(t * 7)) * 0.04)
        st.cake_box(360, b["hand_r"][1] + 18, 176, angle=math.sin(t * 7) * 5)
        st.sparkles(360, 860, t, n=9, rad=118, col=(255, 214, 64))
        st.bubble(360, 420, "NẮNG VỀ RỒI!", t, col=(255, 240, 170), tail=(0, 120),
                  fsize=42, pop=seg(t, t0 + 0.8, t0 + 1.3, "back"))
        cam = (360, 706, lerp(1.04, 1.09, u))

    elif n == 13:
        # chup tap the: ca nhom tao dang giua hai hang may, flash sang ruc
        draw_herd(st, t, n=10, wdt=158)
        na_at(196, GY, 420, expr="tit", look=0.3,
              hand_l=(-0.46, 0.94), hand_r=(0.30, 0.70))
        tu_at(362, GY, 458, expr="tit", look=0.0,
              hand_l=(-0.48, 0.98), hand_r=wave_hand(),
              squash=1 + abs(math.sin(t * 8)) * 0.04)
        b = bap_at(540, GY, 396, expr="tit", look=-0.3,
                   hand_l=(-0.30, 0.54), hand_r=(0.42, 0.92))
        st.cake_box(486, b["hand_l"][1] + 10, 118)
        assist_cloud(150, 560, 140, expr="tit", prop="wave", flip=1,
                     arm_wave=math.sin(t * 12))
        photo_cloud(360, 348, 240, expr="tit", flip=-1)
        cnt = "3 • 2 • 1 • CHỤP!" if t < 106.6 else "CHỤP RỒI!"
        st.bubble(360, 196, cnt, t, col=(255, 255, 255), tail=(0, 56),
                  fsize=44, pop=seg(t, t0 + 2.6, t0 + 3.1, "back"))
        cam = (360, 690, lerp(1.0, 1.08, u))

    elif n == 14:
        # tro ly mang tam anh in ra tu trong may, trao cho Tu bang hai tay be xiu
        draw_herd(st, t, n=10, wdt=142)
        k = seg(t, t0, t0 + 4.2, "io")
        ax, ay = lerp(540, 478, k), lerp(430, 556, k)
        assist_cloud(ax, ay, 176, expr="tit", prop="photo", flip=-1)
        tu_at(218, GY, 442, expr="ngac", look=0.8,
              hand_l=(0.10, 0.66), hand_r=(0.48, 0.72))
        na_at(592, GY, 386, expr="cuoi", look=-0.7,
              hand_l=(-0.36, 0.68), hand_r=(0.32, 0.50))
        reveal = seg(t, t0 + 1.0, t0 + 5.5)
        st.photo_card(lerp(540, 420, k), lerp(620, 828, k), 244, reveal=reveal)
        photo_cloud(150, 420, 188, expr="cuoi", flip=1)
        cam = (372, 706, lerp(1.06, 1.14, u))

    elif n == 15:
        # can tam anh: chi thay 10 cai mu va xe tren mu Tu, khong thay mat ai
        na_at(126, GY, 388, expr="ngac", look=0.8,
              hand_l=(-0.30, 0.50), hand_r=(0.44, 0.78))
        bap_at(598, GY, 368, expr="ngac", look=-0.8,
               hand_l=(-0.44, 0.78), hand_r=(0.30, 0.50))
        tu_at(360, GY + 26, 400, expr="ngac", look=0.0,
              hand_l=(-0.52, 0.92), hand_r=(0.52, 0.92))
        bob = math.sin(t * 3.2) * 7
        st.photo_card(360, 640 + bob, 452)
        st.question(612, 330, t, size=62)
        st.question(112, 386, t + 0.4, size=48)
        st.bubble(360, 252, "CHỈ THẤY MŨ?!", t, col=(255, 226, 150), tail=(0, 54),
                  fsize=46, pop=seg(t, t0 + 1.6, t0 + 2.1, "back"))
        cam = (360, 700, lerp(1.03, 1.09, u))

    elif n == 16:
        # Bap om hop banh tao dang, tro ly chup rieng mot tam that keu
        b = bap_at(300, GY, 446, expr="tit", look=0.6,
                   hand_l=(-0.32, 0.54), hand_r=(0.46, 0.94),
                   squash=1 + abs(math.sin(t * 6.5)) * 0.04)
        st.cake_box(252, b["hand_l"][1] + 8, 172, angle=math.sin(t * 6.5) * 6)
        st.sparkles(300, 760, t, n=7, rad=104)
        assist_cloud(566, 560, 196, expr="tit", prop="camera", flip=-1)
        tu_at(584, GY, 380, expr="cuoi", look=-0.8,
              hand_l=(-0.34, 0.62), hand_r=(0.30, 0.44))
        na_at(124, GY, 380, expr="cuoi", look=0.7,
              hand_l=(-0.32, 0.50), hand_r=(0.42, 0.80))
        if t > 131.5:
            st.bubble(566, 356, "TÁCH!", t, col=(255, 214, 232), tail=(0, 58),
                      fsize=42, pop=seg(t, 131.5, 132.0, "back"))
        cam = (366, 706, lerp(1.03, 1.08, u))

    elif n == 17:
        # mat troi vua nhu; dan may o xa vay tay, khong ai bay toi chen nua
        draw_herd(st, t, n=10, wdt=132, wave=True)
        tu_at(252, GY, 444, expr="cuoi", look=0.7,
              hand_l=(-0.34, 0.52), hand_r=(0.50, 0.96))
        na_at(452, GY, 410, expr="cuoi", look=0.4,
              hand_l=(-0.34, 0.56), hand_r=(0.42, 0.86))
        b = bap_at(604, GY, 380, expr="tit", look=0.2,
                   hand_l=(-0.30, 0.54), hand_r=(0.30, 0.54))
        st.cake_box(604, b["hand_r"][1] + 6, 128)
        st.sparkles(sun_x, sun_y, t, n=8, rad=104, col=(255, 232, 150))
        cam = (360, 692, lerp(1.02, 0.98, u) + 0.02)

    elif n == 18:
        # Na doi lai mu cho Tu; xe tren mu keu bip, dan may vay tay bay di theo nang
        draw_herd(st, t, n=10, wdt=126, wave=True)
        tu_at(300, GY, 448, expr="tit", look=0.6,
              hand_l=(-0.34, 0.50), hand_r=(0.38, 0.66))
        na_at(496, GY, 424, expr="tit", look=-0.8,
              hand_l=(-0.52, 1.02 + math.sin(t * 6) * 0.03), hand_r=(0.34, 0.56))
        b = bap_at(632, GY, 362, expr="tit", look=-0.6,
                   hand_l=(-0.30, 0.54), hand_r=(0.30, 0.54))
        st.cake_box(632, b["hand_r"][1] + 6, 112)
        if 148.2 < t < 151.5:
            st.sound_waves(300, GY - 448 - 118, t, col=(13, 172, 160), r0=30)
            st.bubble(212, 452, "BIP!", t, col=(200, 245, 238), tail=(40, 58),
                      fsize=42, pop=seg(t, 148.2, 148.7, "back"))
        cam = (384, 706, lerp(1.10, 1.04, u))

    else:  # 19
        # may nhiep anh bay xa van ngoai lai chup them; ca nhom vay tay cuoi
        draw_herd(st, t, n=8, wdt=118, wave=True)
        k = seg(t, t0, t1, "io")
        photo_cloud(lerp(520, 632, k), lerp(470, 300, k), lerp(232, 168, k),
                    expr="tit", flip=-1)
        assist_cloud(lerp(150, 92, k), lerp(540, 420, k), 132, expr="tit",
                     prop="wave", flip=1, arm_wave=math.sin(t * 12))
        tu_at(238, GY, 446, expr="tit", look=0.7,
              hand_l=(-0.36, 0.56), hand_r=wave_hand())
        na_at(424, GY, 414, expr="tit", look=0.5,
              hand_l=(-0.34, 0.56), hand_r=wave_hand((0.40, 0.92)))
        b = bap_at(578, GY, 384, expr="tit", look=0.4,
                   hand_l=(-0.30, 0.54), hand_r=(0.44, 0.90))
        st.cake_box(530, b["hand_l"][1] + 8, 116)
        st.bubble(452, 196, "MAI LẠI LÊN NHÉ!", t, col=(210, 238, 255), tail=(60, 52),
                  fsize=38, pop=seg(t, t0 + 1.0, t0 + 1.5, "back"))
        cam = (360, 694, lerp(1.06, 0.98, u) + 0.02)

    img = apply_camera(st.img, cam)
    # lop toi khi dan may che mat troi (phu de ve sau, khong bi toi)
    if dark > 0.02:
        ov = Image.new("RGBA", (W, H), (18, 22, 52, int(96 * dark)))
        img.alpha_composite(ov)
    # flash trang toan khung (nhanh, khong dong bang)
    if fk > 0.03:
        ov = Image.new("RGBA", (W, H), (255, 252, 240, int(120 * clamp(fk))))
        img.alpha_composite(ov)
    img = draw_overlays(img, t, sc)
    return img.convert("RGB")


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
        txt = "XE16 • Săn mây bị mây săn — bản chờ giọng TTS"
        tw = d.textlength(txt, font=f)
        rr(d, [(W - tw) / 2 - 12, 14, (W + tw) / 2 + 12, 46],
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
        rr(d, [16, y0, W - 16, y1], radius=18, fill=(16, 20, 34, 208),
                            outline=(255, 255, 255, 70), width=2)
        col = SPEAKER_COLOR.get(speaker, (255, 255, 255))
        name = speaker.upper()
        nw = d.textlength(name, font=f_name) + 22
        rr(d, [30, y0 + 10, 30 + nw, y0 + 38], radius=14, fill=col + (255,))
        d.text((41, y0 + 14), name, font=f_name, fill=(24, 28, 40, 255))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f_txt)
            d.text(((W - tw) / 2, y0 + 44 + i * 27), ln, font=f_txt,
                   fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 160))
    if t > 158.4:
        k = clamp((t - 158.4) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE16"
        tw = d.textlength(txt, font=f)
        rr(d, [(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Mai đội mũ đẹp, mây chỉ chụp mũ thôi!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- am thanh synth
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(16)

    def add(sig, t0, gain=1.0):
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
                k = max(1, int(lerp(sweep[0], sweep[1], i / length)))
                lo = max(0, i - k)
                out[i] = (csum[i + 1] - csum[lo]) / (i + 1 - lo) * math.sqrt(k)
            sig = out
        elif lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def honk(t0, gain=0.22, count=2):
        for i in range(count):
            add(tone(740, 720, 0.15, gain, "square"), t0 + i * 0.21)
            add(tone(925, 905, 0.15, gain * 0.55, "square"), t0 + i * 0.21)

    def boing(t0, gain=0.32, up=True):
        add(tone(160, 540, 0.34, gain, "sine", decay=0.16) if up
            else tone(430, 130, 0.30, gain, "sine", decay=0.13), t0)

    def thump(t0, gain=0.36, freq=82):
        add(tone(freq, freq * 0.55, 0.16, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.32, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.16, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.15, kind="pluck"):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, kind, decay=0.20), t0 + i * gap)

    def shutter(t0, gain=0.30):
        """Tieng may anh: click len co + flash xe + click xuong."""
        add(noise(0.035, gain, lp=2, decay=0.012), t0)
        add(tone(2400, 1800, 0.05, gain * 0.5, "square", decay=0.02), t0)
        add(noise(0.09, gain * 0.55, sweep=(3, 26)), t0 + 0.03)   # flash xe dien
        add(noise(0.03, gain * 0.8, lp=2, decay=0.01), t0 + 0.11)

    def wind(t0, dur, gain=0.10):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.0
        tt = np.arange(length) / SR
        sig *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * tt + t0)
        add(sig * env(length, 0.4) * gain, t0)

    def whoosh(t0, dur=1.2, gain=0.20):
        add(noise(dur, gain, sweep=(70, 8)), t0)

    def murmur(t0, dur=1.6, gain=0.10):
        """Dan may xi xao: puffs khi loc tram, khong gia giong nguoi."""
        for i in range(7):
            add(noise(0.22, gain, lp=60, decay=0.10), t0 + i * dur / 7
                + float(rng.uniform(0, 0.08)))

    def megaphone_beep(t0):
        add(tone(1180, 1180, 0.12, 0.14, "square", decay=0.06), t0)
        add(noise(0.3, 0.06, lp=4, decay=0.15), t0 + 0.14)

    def paper(t0, dur=0.8, gain=0.14):
        add(noise(dur, gain, sweep=(6, 30)), t0)

    def cheer(t0):
        arp(t0, [523, 659, 784, 1046], 0.11, 0.15)
        for i in range(5):
            ting(t0 + 0.1 + i * 0.13, 0.09, 1568 + i * 160)

    # ---------- nhac nen theo doan (C-G-Am-F, doi tempo/tam trang)
    # mood: 0 nhe, 1 vui, 2 don (ruot duoi), 3 cang/toi, 4 xiec
    sections = [(0, 19, 132, 0.95, 2), (19, 37, 118, 0.88, 1),
                (37, 55, 100, 0.78, 3), (55, 82, 116, 0.88, 1),
                (82, 100, 104, 0.82, 0), (100, 118, 128, 0.98, 1),
                (118, 136, 108, 0.80, 4), (136, 162, 112, 0.88, 0)]
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
              (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    roots = [130.8, 98.0, 110.0, 87.3]
    penta = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    mel_rng = np.random.default_rng(7)
    for (ts, te, bpm, gain, mood) in sections:
        beat = 60.0 / bpm
        bar = beat * 4
        tcur, bar_i = ts, 0
        while tcur < te - 0.2:
            ci = bar_i % 4
            for f in chords[ci]:
                add(tone(f, f, min(bar, te - tcur), 0.055 * gain, "sine"), tcur)
            for b in range(4):
                tb = tcur + b * beat
                if tb >= te:
                    break
                add(tone(roots[ci] * (2 if b == 3 and mood >= 2 else 1), roots[ci],
                         beat * 0.9, 0.20 * gain, "pluck", decay=beat * 0.6), tb)
                if mood != 3:
                    thump(tb, 0.30 * gain if b in (0, 2) else 0.16 * gain, 68)
                    add(noise(0.05, 0.10 * gain, lp=2, decay=0.02), tb + beat / 2)
                else:
                    thump(tb, 0.34 * gain, 55)
            if mood != 3:
                steps_n = 8 if mood >= 2 else 4
                for s_i in range(steps_n):
                    tm = tcur + s_i * bar / steps_n
                    if tm >= te or mel_rng.random() < 0.30:
                        continue
                    f = penta[int(mel_rng.integers(0, len(penta)))]
                    if mood == 4:
                        f *= 1.189 if s_i % 2 else 1.0
                    add(tone(f, f, bar / steps_n * 0.95, 0.105 * gain, "pluck",
                             decay=0.22), tm)
            else:
                add(tone(392, 466, bar * 0.95, 0.09 * gain, "saw"), tcur)
            tcur += bar
            bar_i += 1

    # ---------- SFX theo canh
    wind(0.2, 18.0, 0.085)                       # gio nui binh minh
    for ft, amp in FLASH_TIMES:                  # flash tach tach dung moc hinh
        shutter(ft, 0.20 + 0.16 * amp)
    boing(2.7, 0.24)
    whoosh(3.4, 1.4, 0.16)                       # 2 may luon vong
    whoosh(7.2, 1.4, 0.14)
    add(tone(900, 1500, 0.16, 0.12, "sine", decay=0.07), 12.0)   # 3 len co may Tu
    arp(16.5, [659, 784, 988], 0.13, 0.11)
    wind(19.2, 8.0, 0.07)                        # 4 pan dinh nui
    ting(24.0, 0.10, 1318)
    boing(29.6, 0.26)                            # 5 tro ly nhay ra chi
    murmur(33.5, 3.0, 0.09)
    whoosh(37.4, 2.6, 0.24)                      # 6 dan may keo toi che mat troi
    murmur(38.5, 5.5, 0.13)
    thump(44.6, 0.34, 60)
    wind(46.2, 8.0, 0.06)                        # 7 toi, Bap mo banh
    thump(58.7, 0.34, 72)                        # va xe
    for i in range(4):                           # banh lan long loc
        thump(59.4 + i * 0.55, 0.20 - i * 0.03, 110)
    arp(63.2, [784, 659, 523], 0.16, 0.10)
    murmur(65.5, 4.0, 0.10)                      # 8 dan may xi xao nghe Na
    arp(68.5, [523, 659, 784], 0.14, 0.13)
    murmur(74.5, 4.5, 0.11)                      # 9 xon xao ban tan
    arp(76.8, [659, 784, 988, 784], 0.14, 0.13)
    megaphone_beep(73.4)                         # 10 loa may chi huy
    megaphone_beep(78.6)
    whoosh(82.6, 3.2, 0.18)                      # 11 may xep hai hang
    murmur(83.5, 3.5, 0.09)
    arp(88.6, [523, 659, 784, 1046], 0.16, 0.15)  # tia nang lot
    ting(90.2, 0.14, 1760)
    arp(92.0, [784, 988, 1175], 0.15, 0.14)      # 12 nang ve, thay banh
    cheer(95.5)
    for i, f in enumerate((1046, 988, 880)):     # 13 dem 3-2-1
        add(tone(f, f, 0.22, 0.16, "square", decay=0.12), 103.6 + i * 0.95)
    cheer(106.8)                                 # flash lon + reo
    paper(110.0, 1.2, 0.15)                      # 14 anh in ra, giay sot soat
    arp(113.5, [659, 784, 988], 0.15, 0.12)
    boing(120.2, 0.28, up=False)                 # 15 ngo ngac chi thay mu
    arp(122.0, [880, 784, 659, 587], 0.20, 0.11)
    ting(125.5, 0.11, 1318)
    arp(128.5, [659, 784, 988], 0.14, 0.12)      # 16 Bap tao dang
    wind(136.2, 8.0, 0.07)                       # 17 nang nhu, gio nhe
    arp(140.5, [523, 659, 784], 0.18, 0.12)
    honk(148.3, 0.24, count=2)                   # 18 coi bip xe tren mu
    whoosh(149.5, 3.0, 0.12)                     # dan may bay di theo nang
    arp(152.0, [659, 784, 988, 1046], 0.16, 0.13)
    wind(154.2, 7.0, 0.07)                       # 19 may bay xa
    arp(157.6, [784, 988, 1175, 784], 0.15, 0.13)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.6, 0.13, "pluck", decay=1.1), 159.2)

    fade = int(0.25 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    mix *= 0.94 / max(1e-6, np.abs(mix).max())
    stereo = np.stack([mix, mix * 0.985], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------- SRT / thumbnail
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
    st = Stage(draw_bg(12.0))
    st.scooter((600, 1146), 244, wheel=0.4)
    st.tu(216, 1196, 528, expr="ngac", hand_l=(-0.36, 0.52),
          hand_r=(0.44, 0.90), look=0.9, blink=0.0, scarf=0.4)
    st.person("na", 470, 1196, 424, expr="ngac", hand_l=(-0.40, 0.80),
              hand_r=(0.34, 0.62), look=0.8)
    st.cloud(532, 566, 292, expr="tit", prop="camera", flip=-1,
             band=(232, 64, 64), look=-0.7, flash=0.9)
    st.cloud(176, 548, 152, expr="tit", prop="reflector", flip=1, bow=True,
             tint=(255, 248, 250), look=0.7)
    st.sparkles(392, 560, 1.3, n=8, rad=104)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    rr(d, [36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 112)
    for i, (txt, col) in enumerate((("SĂN MÂY", (255, 214, 64)),
                                    ("BỊ MÂY", (255, 255, 255)),
                                    ("SĂN!", (140, 225, 255)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 62 + i * 120), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    rr(d, [36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE16", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Mây giơ máy đuổi theo Tú!"
    tw = d.textlength(txt, font=f3)
    rr(d, [1080 - tw - 76, 1718, 1044, 1806], radius=30,
                        fill=(13, 148, 138, 238), outline=(255, 255, 255, 255), width=4)
    d.text((1080 - tw - 40, 1736), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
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
            [1.6, 7, 15, 24, 32, 42, 52, 60, 69, 78, 87, 96, 104, 114, 123,
             132, 141, 150, 158]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
