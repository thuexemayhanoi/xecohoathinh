"""Render trọn tập XE01 (168s, 21 cảnh theo kich-ban/XE01.json) — PIL CPU.

Vẽ 540x960 @15fps (khung duy nhất), scale 1080x1920 @30fps khi ghép.
Nhân vật Tú/Na/Bắp/Thợ/Khách + xe nhảy đầu + chổi chỏm xù, camera zoom/pan thật,
phụ đề đốt theo thoại + SRT riêng. Âm thanh: nhạc + SFX synth (numpy).
GIỌNG THOẠI: HOLD chờ TTS (không có TTS Việt local; edge-tts bị proxy chặn SSL).
CLI: stills | segment <t0> <t1> <out.mp4> | audio <out.wav> | thumb <out.jpg> | srt <out.srt>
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
from scene import render_background, draw_customer
from chars import draw_person, draw_broom_tuft, draw_cake_box, draw_scissors, draw_magnifier
from render_xe01 import clamp, lerp, ease, seg, track, arc_pos

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # hệ số vẽ: thiết kế 720x1280 -> 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE01.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Thợ cắt tóc": (110, 205, 240), "Khách tóc dựng": (120, 230, 160)}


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


def tu_sprite(h, expr, hand_l, hand_r, blink, look, hair, leg=0.0, squash=1.0, scarf=0.0):
    key = ("tu", int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(hair, 0.05), r2(leg, 0.05), r2(squash, 0.01), r2(scarf, 0.25))
    return cached(key, lambda: draw_tu(int(h * S), expr=expr, cap="off",
                                       hand_l=hand_l, hand_r=hand_r, blink=blink,
                                       look_dx=look, hair_scale=hair, leg_swing=leg,
                                       squash=squash, scarf_wave=scarf))


def person_sprite(kind, h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, wig=0.0):
    key = (kind, int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(wig, 0.25))
    return cached(key, lambda: draw_person(kind, int(h * S), expr=expr, hand_l=hand_l,
                                           hand_r=hand_r, blink=blink, look_dx=look,
                                           leg_swing=leg, squash=squash, hair_wiggle=wig))


def customer_sprite(h, expr, blink, bob=0.0, wig=0.0):
    key = ("cu", int(h), expr, blink, r2(bob, 0.2), r2(wig, 0.25))
    return cached(key, lambda: draw_customer(int(h * S), expr, blink=blink, bob=bob,
                                             hair_wiggle=wig))


def scooter_sprite(length, wheel, flip, squash=1.0):
    key = ("sc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip, r2(squash, 0.02))
    return cached(key, lambda: draw_scooter(max(30, int(length * S)), wheel_angle=wheel,
                                            flip=flip, squash=squash))


def cap_sprite(width, view="front"):
    key = ("cap", int(width), view)
    return cached(key, lambda: draw_cap(int(width * S), scooter=False, view=view))


# ---------------------------------------------------------------- bối cảnh trong tiệm
def interior_bg():
    img = Image.new("RGB", (W, H), (255, 240, 214))
    d = ImageDraw.Draw(img, "RGBA")

    def box(x0, y0, x1, y1):
        return [D(x0), D(y0), D(x1), D(y1)]

    def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
        d.rounded_rectangle(box(x0, y0, x1, y1), radius=D(r), fill=fill,
                            outline=outline, width=max(1, int(ow * S)) if outline else 1)

    def el(x0, y0, x1, y1, fill, outline=None, ow=3):
        d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
                  width=max(1, int(ow * S)) if outline else 1)

    def line(pts, fill, wdt=4):
        d.line([(D(u), D(v)) for u, v in pts], fill=fill, width=max(1, int(wdt * S)), joint="curve")

    # tường + sọc trang trí
    for i in range(32):
        t = i / 31
        d.rectangle([0, D(880 * t), W, D(880 * (t + 1 / 32)) + 2],
                    fill=(int(255 - 18 * t), int(242 - 26 * t), int(216 - 34 * t)))
    for x in range(0, 720, 90):
        rr(x + 8, 120, x + 82, 880, 10, (255, 226, 190))
    rr(0, 96, 720, 128, 0, (13, 148, 138))
    # biển trong tiệm
    rr(196, 150, 524, 228, 16, (13, 148, 138), OUTLINE, 4)
    f = ImageFont.truetype(FONT_B, int(40 * S))
    txt = "TIỆM CẮT TÓC"
    d.text((D(360) - d.textlength(txt, font=f) / 2, D(166)), txt, font=f,
           fill=(255, 255, 255), stroke_width=2, stroke_fill=(7, 110, 102))
    # 3 gương
    for cx in (130, 360, 590):
        rr(cx - 92, 268, cx + 92, 560, 26, (150, 160, 175), OUTLINE, 4)
        rr(cx - 80, 280, cx + 80, 548, 20, (196, 232, 244))
        line([(cx - 58, 520), (cx + 20, 320)], (255, 255, 255, 170), 12)
        line([(cx - 10, 530), (cx + 58, 360)], (255, 255, 255, 110), 8)
        rr(cx - 70, 576, cx + 70, 596, 8, (170, 116, 76), OUTLINE, 3)
        for i, col in enumerate([(232, 64, 64), (32, 116, 214), (255, 198, 26)]):
            rr(cx - 52 + i * 38, 540, cx - 30 + i * 38, 578, 6, col, OUTLINE, 2)
    # đèn trần
    for cx in (86, 634):
        line([(cx, 128), (cx, 168)], OUTLINE, 4)
        el(cx - 34, 164, cx + 34, 208, (255, 224, 92), OUTLINE, 3)
        el(cx - 60, 150, cx + 60, 230, (255, 240, 160, 60))
    # cột barber
    rr(664, 300, 700, 540, 16, (255, 255, 255), OUTLINE, 4)
    for i in range(7):
        y0 = 316 + i * 32
        d.polygon([(D(668), D(y0 + 16)), (D(696), D(y0)), (D(696), D(y0 + 16)),
                   (D(668), D(y0 + 32))], fill=(232, 64, 64) if i % 2 == 0 else (32, 116, 214))
    rr(664, 300, 700, 540, 16, None, OUTLINE, 4)
    # sàn gỗ
    d.polygon([(0, D(880)), (W, D(880)), (W, H), (0, H)], fill=(214, 164, 116))
    for y in (940, 1030, 1140):
        line([(0, y), (720, y)], (186, 138, 92), 4)
    for x in range(-2, 10):
        line([(360 + (x - 3) * 70, 880), (360 + (x - 3) * 150, 1280)], (186, 138, 92), 4)
    # thảm đỏ giữa
    d.polygon([(D(210), D(960)), (D(510), D(960)), (D(580), D(1280)), (D(140), D(1280))],
              fill=(232, 92, 76))
    d.polygon([(D(240), D(990)), (D(480), D(990)), (D(530), D(1280)), (D(190), D(1280))],
              fill=(245, 120, 96))
    return img.convert("RGBA")


_YARD = None
_INTERIOR = None


def backgrounds():
    global _YARD, _INTERIOR
    if _YARD is None:
        _YARD = render_background(W, H).convert("RGBA")
        _INTERIOR = interior_bg()
    return _YARD, _INTERIOR


# ---------------------------------------------------------------- vẽ phụ trợ
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=52):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(60, 45, 30, alpha))

    def paste(self, sprite, anchors, gx, gy):
        self.img.alpha_composite(sprite, (int(D(gx) - anchors["ground"][0]),
                                          int(D(gy) - anchors["ground"][1])))

    def tu(self, gx, gy, h=410, expr="cuoi", hand_l=(-0.30, 0.345), hand_r=(0.30, 0.345),
           blink=0.0, look=0.0, hair=1.0, leg=0.0, squash=1.0, scarf=0.0, half_hair=False,
           shadow=True):
        if shadow:
            self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, hand_l, hand_r, blink, look, hair, leg, squash, scarf)
        self.paste(img, a, gx, gy)
        if half_hair:  # nửa đầu cắt gọn (bên phải phẳng) — nửa trái xù chỏm
            hw = 0.26 * h
            top = gy - h
            self.d.pieslice([D(gx - 2), D(top - 6), D(gx + hw + 8), D(top + 0.20 * h)],
                            start=270, end=360, fill=(28, 30, 40, 255))
            self.d.rounded_rectangle([D(gx), D(top - 4), D(gx + hw + 4), D(top + 0.052 * h)],
                                     radius=D(14), fill=(28, 30, 40, 255))
            self.d.line([(D(gx + 6), D(top + 0.02 * h)), (D(gx + hw - 8), D(top + 0.02 * h))],
                        fill=(72, 80, 104, 255), width=max(2, int(4 * S)))
        return {"gx": gx, "gy": gy, "h": h,
                "cap_anchor": (gx, gy - 0.955 * h), "head_top": (gx, gy - h),
                "tuft_top": (gx, gy - h - 0.20 * h * hair),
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
                "hair_top": (gx, gy - 1.28 * h) if kind == "khach" else (gx, gy - 1.10 * h),
                "hand_l": (gx + hl[0] * h, gy - hl[1] * h),
                "hand_r": (gx + hr[0] * h, gy - hr[1] * h)}

    def chair(self, gx, gy, h=340):
        d = self.d
        wdt = h * 0.52
        d.ellipse([D(gx - wdt * 0.62), D(gy - 16), D(gx + wdt * 0.62), D(gy + 8)],
                  fill=(0, 0, 0, 46))
        d.rounded_rectangle([D(gx - wdt * 0.55), D(gy - h * 0.86), D(gx + wdt * 0.55),
                             D(gy - h * 0.30)], radius=D(26), fill=(232, 92, 76, 255),
                            outline=OUTLINE, width=3)
        d.rounded_rectangle([D(gx - wdt * 0.55), D(gy - h * 0.86), D(gx + wdt * 0.55),
                             D(gy - h * 0.72)], radius=D(22), fill=(245, 120, 96, 255))
        d.rounded_rectangle([D(gx - 14), D(gy - h * 0.30), D(gx + 14), D(gy - 26)],
                            radius=D(8), fill=(150, 160, 175, 255), outline=OUTLINE, width=3)
        d.ellipse([D(gx - wdt * 0.42), D(gy - 38), D(gx + wdt * 0.42), D(gy - 4)],
                  fill=(90, 98, 112, 255), outline=OUTLINE, width=3)

    def customer(self, gx, gy, h=320, expr="thuong", blink=0.0, bob=0.0, wig=0.0, chair=True):
        if chair:
            self.chair(gx, gy, h)
        img, a = customer_sprite(h, expr, blink, bob, wig)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hair_top": (gx, gy - 1.26 * h)}

    def scooter(self, pos, length=140, flip=False, tilt=0.0, wheel=0.0, squash=1.0,
                shadow_y=None):
        if shadow_y is not None:
            hgt = clamp((shadow_y - pos[1]) / 520)
            swd = length * (0.85 - 0.4 * hgt)
            self.d.ellipse([D(pos[0] - swd / 2), D(shadow_y - 9), D(pos[0] + swd / 2),
                            D(shadow_y + 9)], fill=(60, 45, 30, int(56 - 32 * hgt)))
        img, a = scooter_sprite(length, wheel, flip, squash)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    def cap(self, pos, tilt=-6.0, width=225, view="front"):
        img, info = cap_sprite(width, view)
        return paste_rotated(self.img, img, info["anchor"], (D(pos[0]), D(pos[1])), tilt,
                             [(info["scooter_anchor"][0], info["scooter_anchor"][1])])

    def broom(self, gx, gy, h=360):
        self.shadow(gx, gy, 150)
        img, a = cached(("broom", int(h)), lambda: draw_broom_tuft(int(h * S)))
        self.paste(img, a, gx, gy)
        return (gx, gy - 1.02 * h)   # đỉnh chỏm chổi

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

    def question(self, x, y, t, size=54, col=(232, 64, 64)):
        bob = math.sin(t * 6) * 6
        f = ImageFont.truetype(FONT_B, int(size * S))
        self.d.text((D(x), D(y + bob)), "?", font=f, fill=col + (255,),
                    stroke_width=3, stroke_fill=(255, 255, 255, 255), anchor="mm")

    def stars(self, cx, cy, t, n=5, rad=64):
        for i in range(n):
            ang = t * 3.2 + i * 2 * math.pi / n
            x, y = cx + math.cos(ang) * rad, cy + math.sin(ang) * rad * 0.38
            sz = 13
            self.d.polygon([(D(x), D(y - sz)), (D(x + sz * 0.32), D(y - sz * 0.32)),
                            (D(x + sz), D(y)), (D(x + sz * 0.32), D(y + sz * 0.32)),
                            (D(x), D(y + sz)), (D(x - sz * 0.32), D(y + sz * 0.32)),
                            (D(x - sz), D(y)), (D(x - sz * 0.32), D(y - sz * 0.32))],
                           fill=(255, 198, 26, 240), outline=OUTLINE)

    def speed_lines(self, pos, flip, t, length=150):
        dirn = -1 if flip else 1
        for i, dy in enumerate((-64, -40, -16)):
            ln = 56 + 30 * math.sin(t * 19 + i * 2.1)
            x0 = pos[0] - dirn * length * 0.52
            self.d.line([(D(x0), D(pos[1] + dy)), (D(x0 - dirn * ln), D(pos[1] + dy))],
                        fill=(255, 255, 255, 165), width=4)

    def dashed_arrow(self, p0, p1, t, col=(232, 64, 64)):
        n = 14
        for i in range(n):
            k0 = i / n
            if (i + int(t * 8)) % 2 == 0:
                continue
            x0, y0 = lerp(p0[0], p1[0], k0), lerp(p0[1], p1[1], k0) - 90 * math.sin(math.pi * k0)
            k1 = (i + 0.8) / n
            x1, y1 = lerp(p0[0], p1[0], k1), lerp(p0[1], p1[1], k1) - 90 * math.sin(math.pi * k1)
            self.d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=col + (220,), width=5)
        ang = math.atan2(p1[1] - (p1[1] - 0), p1[0] - p0[0])
        self.d.polygon([(D(p1[0]), D(p1[1])), (D(p1[0] - 26), D(p1[1] - 16)),
                        (D(p1[0] - 22), D(p1[1] + 14))], fill=col + (255,))

    def tire_track(self, pts, t, glow=True):
        for i in range(len(pts) - 1):
            for k in range(9):
                u = k / 9
                x = lerp(pts[i][0], pts[i + 1][0], u)
                y = lerp(pts[i][1], pts[i + 1][1], u)
                if (k + i) % 2:
                    continue
                a = int(120 + 90 * math.sin(t * 4 - k * 0.7)) if glow else 140
                self.d.ellipse([D(x - 13), D(y - 5), D(x + 13), D(y + 5)],
                               fill=(70, 60, 50, a))

    def smoke(self, trail, t):
        for (x, y, age, r) in trail:
            if 0 <= age < 1.1:
                k = age / 1.1
                rr = r * (0.5 + k * 1.1)
                self.d.ellipse([D(x - rr), D(y - rr * 0.75 - 26 * age),
                                D(x + rr), D(y + rr * 0.75 - 26 * age)],
                               fill=(240, 242, 245, int(165 * (1 - k))),
                               outline=(190, 196, 206, int(140 * (1 - k))), width=2)

    def heart_trail(self, pts, t):
        for i, (x, y) in enumerate(pts):
            sz = 11 + 5 * math.sin(t * 8 + i)
            a = int(220 * (1 - i / max(1, len(pts))))
            self.d.polygon([(D(x), D(y + sz)), (D(x - sz), D(y - sz * 0.2)),
                            (D(x - sz * 0.45), D(y - sz)), (D(x), D(y - sz * 0.35)),
                            (D(x + sz * 0.45), D(y - sz)), (D(x + sz), D(y - sz * 0.2))],
                           fill=(255, 110, 150, a))


def blink(t, phase=0.0):
    return 1.0 if ((t + phase) % 3.1) > 2.97 else 0.0


def talk_bob(t, active):
    return math.sin(t * 11) * 3.0 if active else math.sin(t * 2.4) * 2.0


# ---------------------------------------------------------------- 21 cảnh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


def draw_frame(t):
    yard, interior = backgrounds()
    sc = scene_at(t)
    n = sc["scene"]
    t0, t1 = sc["start"], sc["end"]
    u = clamp((t - t0) / (t1 - t0))
    speaker = sc["speaker"]
    inside = n in (7, 8, 9, 10, 11, 12, 13)
    st = Stage(interior if inside else yard)
    cam = (360, 660, 1.0)          # cx, cy (thiết kế), zoom
    wheel = t * 5.0

    # vị trí chuẩn sân
    TU = (252, 1162, 410)
    broom_top = None
    if not inside:
        broom_top = st.broom(152, 1168, 382)     # chổi chỏm xù bên trái sân

    def tu_at(gx, gy, h, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 3.6))
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú") * 0.4, h, **kw)

    def na_at(gx, gy, h=392, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na") * 0.4, h, **kw)

    def tho_at(gx, gy, h=428, **kw):
        kw.setdefault("blink", blink(t, 2.0))
        return st.person("tho", gx, gy + talk_bob(t, speaker == "Thợ cắt tóc") * 0.4, h, **kw)

    def wave_hand(t, base=(0.37, 0.82)):
        return (base[0] + math.sin(t * 11) * 0.05, base[1] + math.cos(t * 11) * 0.02)

    def gesture(t, amp=0.05):
        return (0.34 + math.sin(t * 7.5) * amp, 0.58 + math.cos(t * 7.5) * 0.04)

    if n == 1:
        # Tú nhấc mũ chào, xe đề máy phóng ra cổng, khói dấu hỏi
        lift = seg(t, 0.35, 1.0, "out")
        expr = "cuoi" if t < 1.25 else "ngac"
        hand_r = (lerp(0.30, 0.33, lift), lerp(0.70, 1.08, lift))
        if t < 0.35:
            hand_r = wave_hand(t, (0.36, 0.80))
        info = tu_at(*TU, expr=expr, hand_r=hand_r, hair=0.15 + 0.85 * lift,
                     half_hair=t > 0.8, look=0.6 if t > 1.3 else 0.1,
                     squash=1.0 - 0.03 * abs(math.sin(t * 9)) if t < 0.9 else 1.0)
        cap_pos = (lerp(info["cap_anchor"][0], info["cap_anchor"][0] + 118, lift),
                   lerp(info["cap_anchor"][1], info["cap_anchor"][1] - 66, lift))
        scoot_anchor = st.cap(cap_pos, tilt=lerp(-6, -22, lift), width=210, view="34" if lift > 0.4 else "front")[0]
        # đổi anchor mũ (px vẽ) -> thiết kế
        scoot_anchor = (scoot_anchor[0] / S, scoot_anchor[1] / S)
        if t < 1.3:
            shake = math.sin(t * 60) * 2.2 if t > 1.0 else 0
            st.scooter((scoot_anchor[0] + shake, scoot_anchor[1]), 112, tilt=-14, wheel=wheel if t > 1.0 else 0.5)
        else:
            k = seg(t, 1.3, 2.85, "in")
            pos = arc_pos(t, 1.3, 2.85, scoot_anchor, (628, 742), 150, "in")
            trail = []
            for i in range(9):
                tt = t - i * 0.09
                if tt >= 1.3:
                    p = arc_pos(tt, 1.3, 2.85, scoot_anchor, (628, 742), 150, "in")
                    trail.append((p[0] - 40, p[1] - 26, i * 0.09, 17))
            st.smoke(trail, t)
            st.speed_lines(pos, False, t, 140)
            st.scooter(pos, lerp(112, 142, k), tilt=track(t, [(1.3, 16), (2.1, 2), (2.85, -8)]),
                       wheel=wheel, shadow_y=1080)
            if t > 2.0:
                st.question(560, 560, t, 62)
        cam = (lerp(330, 400, seg(t, 1.3, 2.6)), 700, lerp(1.12, 1.0, seg(t, 1.3, 2.6)))

    elif n == 2:
        # Thợ cầm kéo sững; Tú nửa đầu xù; xe ở cổng ngó lại
        st.scooter((628, 742), 138, flip=True, tilt=math.sin(t * 7) * 3, wheel=0.5, shadow_y=800)
        tho = tho_at(508, 1148, expr="ngac", hand_r=(0.44, 0.88), hand_l=(-0.34, 0.52),
                     look=-0.8)
        sc_img = cached(("scis", round((math.sin(t * 9) * 0.5 + 0.5), 1)),
                        lambda: draw_scissors(int(112 * S), open_k=math.sin(t * 9) * 0.5 + 0.5))
        st.img.alpha_composite(sc_img, (int(D(tho["hand_r"][0]) - sc_img.width / 2),
                                        int(D(tho["hand_r"][1]) - sc_img.height * 0.82)))
        info = tu_at(238, 1162, 410, expr="lo", hair=0.95, half_hair=True,
                     hand_l=(-0.34, 0.42), hand_r=(0.20, 0.72), look=0.5)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=168, view="34")
        if u > 0.55:
            st.question(360, 470, t, 46, (13, 148, 138))
        cam = (370, 720, 1.06)

    elif n == 3:
        # Tú đội lại mũ trống, chỉ vệt bánh phát sáng
        st.tire_track([(300, 1130), (430, 1010), (540, 880), (612, 790)], t)
        st.scooter((628, 742), 138, flip=True, tilt=math.sin(t * 6) * 3, wheel=0.5, shadow_y=800)
        tho_at(548, 1128, 408, expr="lo", hand_r=(0.30, 0.50), look=-0.7)
        put = seg(t, t0 + 0.4, t0 + 1.6, "io")
        info = tu_at(250, 1162, 410, expr="ngac" if u < 0.4 else "lo",
                     hair=lerp(0.95, 0.12, put), half_hair=put < 0.7,
                     hand_r=(lerp(0.33, 0.44, seg(t, t0 + 2.2, t0 + 3.0)), 
                             lerp(1.05, 0.66, seg(t, t0 + 1.8, t0 + 2.6))),
                     hand_l=(-0.30, 0.40), look=0.8)
        cap_pos = (lerp(info["hand_r"][0], info["cap_anchor"][0], put),
                   lerp(info["hand_r"][1] - 130, info["cap_anchor"][1], put))
        if put >= 1.0:
            cap_pos = info["cap_anchor"]
        st.cap(cap_pos, tilt=lerp(30, -6, put), width=218)
        cam = (lerp(320, 380, u), lerp(640, 720, u), lerp(1.28, 1.0, u))

    elif n == 4:
        # Na đến, kính lúp soi vệt bánh, nhìn chỏm tóc Tú
        st.tire_track([(300, 1130), (430, 1010), (540, 880), (612, 790)], t)
        st.scooter((628, 742), 132, flip=True, tilt=math.sin(t * 6) * 3, wheel=0.5, shadow_y=800)
        tho_at(580, 1108, 392, expr="thuong" if False else "cuoi", look=-0.6)
        info = tu_at(226, 1162, 410, expr="lo", hair=0.95, half_hair=True,
                     hand_l=(-0.34, 0.42), look=0.6)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=164, view="34")
        enter = seg(t, t0, t0 + 2.2, "out")
        na_gx = lerp(60, 432, enter)
        crouch = seg(t, t0 + 2.4, t0 + 3.4, "io") * (1 - seg(t, t0 + 5.6, t0 + 6.6, "io"))
        na = na_at(na_gx, 1168, expr="lo" if crouch > 0.4 else "cuoi",
                   hand_r=(0.38, lerp(0.55, 0.30, crouch)), hand_l=(-0.30, 0.40),
                   look=-0.5 if crouch < 0.5 else 0.3,
                   leg=math.sin(t * 10) if enter < 1 else 0.0,
                   squash=1.0 - 0.08 * crouch)
        mag = cached(("mag",), lambda: draw_magnifier(int(100 * S)))
        st.img.alpha_composite(mag, (int(D(na["hand_r"][0]) - mag.width * 0.55),
                                     int(D(na["hand_r"][1]) - mag.height * 0.92)))
        if crouch > 0.6:
            st.sparkles(512, 1064, t, n=5, rad=44, col=(120, 220, 240))
        # chỏm tóc Tú nảy khi Na nhìn lên
        if u > 0.72:
            st.sparkles(info["tuft_top"][0], info["tuft_top"][1] + 18, t, n=6, rad=52)
        cam = (380, 740, 1.05)

    elif n == 5:
        # Cận xe ngoài cổng: gương rung như tai thỏ, ngửi tìm
        info = tu_at(216, 1162, 396, expr="lo", hair=0.95, half_hair=True,
                     hand_l=(-0.34, 0.42), hand_r=gesture(t), look=1.0)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=160, view="34")
        na_at(392, 1168, 384, expr="lo", hand_r=(0.20, 0.72), look=0.9)
        wig = math.sin(t * 13) * 7
        pos = (586 + math.sin(t * 2.2) * 12, 726 + abs(math.sin(t * 9)) * -6)
        st.scooter(pos, 212, flip=True, tilt=wig, wheel=0.5 + math.sin(t * 3) * 0.2,
                   shadow_y=812)
        for i in range(3):
            k = ((t * 0.9 + i / 3) % 1.0)
            st.d.arc([D(pos[0] - 120 - 46 * k), D(pos[1] - 190 - 34 * k),
                      D(pos[0] - 120 + 46 * k), D(pos[1] - 190 + 34 * k)],
                     start=100, end=260, fill=(13, 148, 138, int(190 * (1 - k))), width=5)
        st.question(pos[0] - 60, pos[1] - 250, t, 52, (13, 148, 138))
        cam = (438, 740, 1.16)

    elif n == 6:
        # Na chỉ nửa đầu xù; mũi tên tưởng tượng xe -> tóc; xe quay đầu
        info = tu_at(240, 1162, 410, expr="ngac", hair=0.95, half_hair=True,
                     hand_l=(-0.34, 0.42), hand_r=(0.20, 0.72), look=0.4)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=164, view="34")
        na = na_at(452, 1168, expr="cuoi", hand_l=(-0.44, 0.92), hand_r=(0.30, 0.45),
                   look=-0.8)
        flip = u > 0.45
        bounce = abs(math.sin((t - t0 - 3.2) * 10)) * 16 if u > 0.45 else 0
        pos = (622, 756 - bounce)
        st.scooter(pos, 140, flip=flip, tilt=math.sin(t * 8) * 4, wheel=wheel if u > 0.45 else 0.5,
                   shadow_y=820)
        if u > 0.35:
            st.dashed_arrow((560, 640), (info["tuft_top"][0] + 30, info["tuft_top"][1] - 8), t)
            st.sparkles(info["tuft_top"][0], info["tuft_top"][1] + 14, t, n=6, rad=56)
        cam = (380, 720, 1.06)

    elif n == 7:
        # Trong tiệm: xe nhảy lên đầu khách tóc dựng
        tho_at(150, 1136, 410, expr="cuoi", hand_r=(0.36, 0.70), look=0.8)
        cu = st.customer(452, 1096, 348, expr="ngac" if u > 0.52 else "thuong",
                         blink=blink(t, 0.8), bob=math.sin(t * 3) * 0.5,
                         wig=math.sin(t * 24) if 0.52 < u < 0.75 else 0)
        land = (cu["hair_top"][0] + 6, cu["hair_top"][1] + 34)
        if u < 0.30:
            pos = arc_pos(t, t0, t0 + 2.7, (96, 900), (240, 1010), 90)
            st.scooter(pos, 132, tilt=10, wheel=wheel, shadow_y=1090)
        elif u < 0.55:
            pos = arc_pos(t, t0 + 2.7, t0 + 4.95, (240, 1010), land, 330, "io")
            st.speed_lines(pos, False, t, 140)
            st.scooter(pos, 154, tilt=track(u, [(0.30, 18), (0.44, 0), (0.55, -10)]),
                       wheel=wheel, shadow_y=1090)
        else:
            k = (u - 0.55) / 0.45
            bounce = abs(math.sin(k * 12)) * 12 * math.exp(-k * 3)
            st.scooter((land[0], land[1] - bounce), 154, tilt=math.sin(k * 12) * 6,
                       wheel=0.5, squash=1.0 - 0.08 * math.sin(min(k * 3, 1) * math.pi))
            if u < 0.72:
                st.sparkles(land[0], land[1] - 60, t, n=7, rad=76)
        cam = (380, lerp(760, 700, u), lerp(1.0, 1.14, u))

    elif n == 8:
        # Tú vẫy tay gọi xe; xe phân vân trên đầu khách
        cu = st.customer(500, 1096, 348, expr="ngac", blink=blink(t, 0.8),
                         bob=math.sin(t * 3.4) * 0.5)
        land = (cu["hair_top"][0] + 6, cu["hair_top"][1] + 34)
        tilt = math.sin(t * 5.5) * 11
        st.scooter(land, 154, flip=math.sin(t * 2.6) > 0, tilt=tilt, wheel=0.5)
        st.question(land[0] + 78, land[1] - 128, t, 56)
        info = tu_at(222, 1162, 410, expr="lo", hair=0.95 + 0.08 * math.sin(t * 12),
                     half_hair=True, hand_l=wave_hand(t, (-0.38, 0.84)),
                     hand_r=wave_hand(t + 0.4, (0.38, 0.84)), look=0.9,
                     squash=1.0 - 0.04 * abs(math.sin(t * 8)))
        st.cap((150, 1086), tilt=58, width=155, view="34")
        cam = (370, 720, 1.08)

    elif n == 9:
        # Pan hàng khách chỏm dựng đồng loạt quay đầu
        heads = []
        for i, gx in enumerate((118, 292, 466, 632)):
            expr = "ngac" if 0.35 < u < 0.8 else "thuong"
            cu = st.customer(gx, 1018, 282, expr=expr, blink=blink(t, i * 0.7),
                             bob=math.sin(t * 3 + i) * 0.6,
                             wig=math.sin(t * 16 + i) if u > 0.4 else 0)
            heads.append(cu)
        tho_at(360, 1212, 402, expr="ngac", hand_l=(-0.42, 0.80), hand_r=(0.42, 0.80),
               look=math.sin(t * 2.2))
        cam = (lerp(270, 470, seg(u, 0.1, 0.9)), 700, 1.18)

    elif n == 10:
        # Xe nhảy đầu này sang đầu kia, bip đắc ý
        na_at(88, 1176, 372, expr="lo", hand_r=(0.34, 0.70), look=0.8)
        heads = []
        for i, gx in enumerate((252, 392, 532, 660)):
            cu = st.customer(gx, 1036, 268, expr="ngac", blink=blink(t, i * 0.6),
                             bob=math.sin(t * 3.4 + i * 1.3) * 0.7,
                             wig=math.sin(t * 22) if abs(u - (0.12 + i * 0.24)) < 0.1 else 0)
            heads.append((cu["hair_top"][0] + 4, cu["hair_top"][1] + 14))
        hop = clamp(u * 3.999)
        i0 = min(int(hop), 2)
        frac = hop - i0
        if frac < 0.62:
            pos = arc_pos(frac, 0, 0.62, heads[i0], heads[i0 + 1], 190, "io")
            flying = True
        else:
            pos = heads[i0 + 1]
            flying = False
        # vệt zigzag
        pts = []
        for j in range(3):
            pts.append(heads[j])
            pts.append(((heads[j][0] + heads[j + 1][0]) / 2,
                        min(heads[j][1], heads[j + 1][1]) - 190))
        pts.append(heads[3])
        for a, b in zip(pts, pts[1:]):
            st.d.line([(D(a[0]), D(a[1] - 40)), (D(b[0]), D(b[1] - 40))],
                      fill=(255, 214, 64, 70), width=4)
        if flying:
            st.speed_lines(pos, False, t, 128)
        bounce = abs(math.sin(t * 14)) * 8 if not flying else 0
        st.scooter((pos[0], pos[1] - bounce), 140, tilt=math.sin(t * 9) * 8,
                   wheel=wheel if flying else 0.5)
        if not flying:
            st.sparkles(pos[0], pos[1] - 58, t, n=5, rad=58)
        cam = (lerp(330, 470, u), 710, 1.12)

    elif n == 11:
        # Tú nhảy đuổi, khách né, Tú ôm chổi sao quay
        for i, gx in enumerate((150, 330, 640)):
            duck = math.sin(clamp(u * 1.4) * math.pi) * (26 if i < 2 else -10)
            st.customer(gx - duck, 1046, 272, expr="ngac", blink=blink(t, i),
                        bob=math.sin(t * 5 + i) * 0.8)
        broom_top_in = st.broom(566, 1176, 336)
        run = seg(u, 0.05, 0.55, "io")
        tu_gx = lerp(120, 478, run)
        jump = math.sin(clamp((u - 0.18) / 0.34) * math.pi) * 120 if 0.18 < u < 0.52 else 0
        hug = seg(u, 0.58, 0.72, "out")
        expr = "lo" if u < 0.58 else "tit"
        hand_l = (lerp(-0.40, 0.16, hug), lerp(0.66, 0.62, hug))
        hand_r = (lerp(0.40, 0.30, hug), lerp(0.66, 0.50, hug))
        info = tu_at(tu_gx, 1176 - jump, 404, expr=expr, hair=0.95, half_hair=True,
                     hand_l=hand_l, hand_r=hand_r, look=0.8,
                     leg=math.sin(t * 13) if u < 0.55 else 0.0,
                     squash=1.0 - 0.05 * hug)
        if u > 0.60:
            st.stars(info["head_top"][0], info["head_top"][1] - 52, t)
        # xe nhảy sang phải
        if u < 0.45:
            pos = (330, 700 + math.sin(t * 8) * 8)
        else:
            pos = arc_pos(u, 0.45, 0.78, (330, 700), (648, 716), 170, "io")
        st.scooter(pos, 126, tilt=math.sin(t * 8) * 7, wheel=wheel)
        cam = (380, 740, 1.04)

    elif n == 12:
        # Khách đội xe chạy vòng quanh ghế như đua
        st.chair(400, 1086, 340)
        info = tu_at(150, 1162, 398, expr="ngac", hair=0.95, half_hair=True,
                     hand_l=(-0.34, 0.42), hand_r=(0.20, 0.72), look=0.9)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=157, view="34")
        ang = (t - t0) * 1.9
        kx = 452 + math.cos(ang) * 142
        ky = 1128 + math.sin(ang) * 44
        kh = 402 - math.sin(ang) * 24
        khach = st.person("khach", kx, ky, kh, expr="tit" if u > 0.4 else "cuoi",
                          blink=blink(t, 1.6), look=0.7,
                          hand_l=(-0.40, 0.72), hand_r=(0.40, 0.72),
                          leg=math.sin(t * 12), wig=math.sin(t * 18),
                          squash=1.0 - 0.035 * abs(math.sin(t * 12)))
        land = (khach["hair_top"][0], khach["hair_top"][1] + 34)
        st.speed_lines(land, False, t, 132)
        st.scooter(land, 132, tilt=math.sin(t * 12) * 6, wheel=wheel)
        st.sparkles(kx, ky - kh - 90, t, n=5, rad=64)
        cam = (390, 740, 1.06)

    elif n == 13:
        # Gương tiệm: Na kéo Tú ra gương, chỏm tóc phát sáng
        # gương lớn đè lên nền
        d = st.d
        d.rounded_rectangle([D(196), D(238), D(524), D(842)], radius=D(34),
                            fill=(150, 160, 175, 255), outline=OUTLINE, width=4)
        d.rounded_rectangle([D(214), D(256), D(506), D(824)], radius=D(26),
                            fill=(205, 238, 248, 255))
        d.line([(D(258), D(790)), (D(392), D(330))], fill=(255, 255, 255, 150), width=13)
        d.line([(D(340), D(800)), (D(452), D(430))], fill=(255, 255, 255, 100), width=8)
        # hình phản chiếu Tú (mờ, lật)
        refl, ra = tu_sprite(392, "ngac", (-0.30, 0.40), (0.30, 0.40), 0.0, -0.3, 0.95)
        refl = refl.transpose(Image.FLIP_LEFT_RIGHT)
        alpha = refl.split()[3].point(lambda a: int(a * 0.55))
        refl.putalpha(alpha)
        st.img.alpha_composite(refl, (int(D(404) - ra["ground"][0]), int(D(1064) - ra["ground"][1])))
        st.sparkles(368, 560, t, n=6, rad=88, col=(140, 230, 240))
        info = tu_at(252, 1176, 414, expr="ngac", hair=0.95, half_hair=True,
                     hand_l=(-0.32, 0.44), hand_r=(0.22, 0.86), look=0.5)
        st.cap((info["hand_l"][0] - 6, info["hand_l"][1] + 8), tilt=58, width=164, view="34")
        na_at(520, 1176, 392, expr="cuoi", hand_l=(-0.44, 0.90), hand_r=gesture(t, 0.04),
              look=-0.8)
        cam = (362, 730, 1.03)

    elif n == 14:
        # Tú vuốt chỏm dựng huyền thoại, tạo dáng anh hùng
        na_at(528, 1168, 392, expr="tit", hand_l=(-0.36, 0.72 + math.sin(t * 10) * 0.05),
              hand_r=(0.36, 0.72 + math.cos(t * 10) * 0.05), look=-0.8)
        grow = seg(u, 0.12, 0.55, "back")
        hair = lerp(0.95, 1.38, grow)
        stroke = math.sin(clamp((u - 0.05) / 0.5) * math.pi * 2.2) if u < 0.6 else 0
        hand_r = (0.10 + stroke * 0.10, 1.06) if u < 0.62 else (0.44, 0.88)
        info = tu_at(300, 1162, 424, expr="cuoi", hair=hair, half_hair=u < 0.35,
                     hand_l=(-0.36, 0.50), hand_r=hand_r, look=0.3,
                     squash=1.0 + 0.02 * grow)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=167, view="34")
        if u > 0.4:
            st.sparkles(info["tuft_top"][0], info["tuft_top"][1] + 26, t, n=8, rad=84)
            # tia hào quang
            for i in range(8):
                ang = i * math.pi / 4 + t * 0.7
                x0 = info["tuft_top"][0] + math.cos(ang) * 96
                y0 = info["tuft_top"][1] + 26 + math.sin(ang) * 70
                x1 = info["tuft_top"][0] + math.cos(ang) * 128
                y1 = info["tuft_top"][1] + 26 + math.sin(ang) * 94
                st.d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=(255, 214, 64, 190), width=5)
        cam = (360, lerp(740, 700, u), lerp(1.04, 1.18, u))

    elif n == 15:
        # Xe trên đầu khách quay gương về Tú, máy rừ rừ
        info = tu_at(238, 1162, 420, expr="cuoi", hair=1.34, hand_l=(-0.36, 0.50),
                     hand_r=(0.44, 0.88), look=0.8)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=167, view="34")
        na_at(428, 1168, 388, expr="cuoi", hand_r=(0.44, 0.84), look=0.8)
        khach = st.person("khach", 606, 1136, 408, expr="ngac", blink=blink(t, 1.6),
                          hand_l=(-0.36, 0.66), hand_r=(0.36, 0.66), look=-0.8,
                          wig=math.sin(t * 20))
        land = (khach["hair_top"][0], khach["hair_top"][1] + 34)
        shake = math.sin(t * 46) * (1.5 + 3.5 * u)
        st.scooter((land[0] + shake, land[1]), 134, flip=True,
                   tilt=math.sin(t * 10) * 5, wheel=wheel)
        st.dashed_arrow((land[0] - 80, land[1] - 70),
                        (info["tuft_top"][0] + 36, info["tuft_top"][1]), t, col=(13, 148, 138))
        cam = (420, 720, 1.10)

    elif n == 16:
        # Tú giơ mũ cao, xe bay vòng trái tim về mũ
        na_at(452, 1168, 388, expr="tit", hand_l=(-0.36, 0.74), hand_r=(0.36, 0.74), look=0.6)
        khach = st.person("khach", 622, 1136, 400, expr="ngac", blink=blink(t, 1.6),
                          hand_l=(-0.38, 0.80), hand_r=(0.38, 0.80), look=-0.8)
        raise_k = seg(u, 0.02, 0.22, "out")
        hand_l = (lerp(-0.36, -0.30, raise_k), lerp(0.50, 1.14, raise_k))
        info = tu_at(262, 1162, 420, expr="cuoi", hair=1.34, hand_l=hand_l,
                     hand_r=wave_hand(t, (0.40, 0.84)), look=0.7)
        cap_pos = (info["hand_l"][0], info["hand_l"][1] - 26)
        st.cap(cap_pos, tilt=-10 + math.sin(t * 6) * 4, width=204, view="34")
        start = (khach["hair_top"][0], khach["hair_top"][1] + 34)
        goal = (cap_pos[0] + 118, cap_pos[1] - 44)
        if u < 0.25:
            pos = (start[0] + math.sin(t * 44) * 2.5, start[1])
            st.scooter(pos, 134, flip=True, tilt=math.sin(t * 10) * 5, wheel=wheel)
        else:
            pos = arc_pos(u, 0.25, 1.0, start, goal, 205, "io")
            pos = (pos[0], pos[1] + math.sin((u - 0.25) / 0.75 * math.pi * 2) * 42)
            trail = []
            for i in range(1, 8):
                uu = u - i * 0.035
                if uu > 0.25:
                    p = arc_pos(uu, 0.25, 1.0, start, goal, 205, "io")
                    trail.append((p[0] + 52, p[1] - 30))
            st.heart_trail(trail, t)
            st.speed_lines(pos, True, t, 136)
            st.scooter(pos, 136, flip=True, tilt=track(u, [(0.25, 14), (0.62, 0), (1.0, -12)]),
                       wheel=wheel, shadow_y=1100)
        cam = (lerp(430, 350, u), 710, 1.10)

    elif n == 17:
        # Slow-motion: xe chao đảo lướt qua mũ, cả tiệm nín thở
        tho_at(556, 1148, 414, expr="ngac", hand_l=(-0.42, 0.86), hand_r=(0.42, 0.86), look=-0.7)
        na_at(430, 1168, 388, expr="ngac", hand_l=(-0.20, 0.72), hand_r=(0.20, 0.72), look=-0.6)
        info = tu_at(250, 1162, 420, expr="ngac", hair=1.34, hand_l=(-0.30, 1.14),
                     hand_r=(0.30, 0.80), look=0.4)
        cap_pos = (info["hand_l"][0], info["hand_l"][1] - 26)
        st.cap(cap_pos, tilt=-10, width=204, view="34")
        start = (cap_pos[0] + 118, cap_pos[1] - 44)
        pos = arc_pos(u, 0, 1.0, start, (186, 592), 60, "io")
        pos = (pos[0], pos[1] + math.sin(u * math.pi * 3) * 26 * (1 - u * 0.4))
        st.scooter(pos, 138, flip=True, tilt=math.sin(t * 3.4) * 17, wheel=t * 1.6,
                   shadow_y=1100)
        # vệt chậm + vòng căng thẳng
        for i in range(4):
            k = ((t * 0.55 + i / 4) % 1.0)
            rr = 60 + 120 * k
            st.d.arc([D(pos[0] - rr), D(pos[1] - 60 - rr * 0.62),
                      D(pos[0] + rr), D(pos[1] - 60 + rr * 0.62)],
                     start=0, end=360, fill=(90, 140, 220, int(130 * (1 - k))), width=4)
        if u > 0.55:
            st.question(196, 430, t, 50)
        cam = (368, 700, 1.08)

    elif n == 18:
        # Bắp ôm hộp bánh ở cửa, xe nhảy đầu khách phía sau
        khach = st.person("khach", 596, 1136, 396, expr="ngac", blink=blink(t, 1.6),
                          hand_l=(-0.38, 0.78), hand_r=(0.38, 0.78), look=-0.6)
        hop = abs(math.sin((t - t0) * 2.6))
        land = (khach["hair_top"][0], khach["hair_top"][1] + 34 - hop * 92)
        st.scooter(land, 128, flip=math.sin((t - t0) * 2.6) > 0,
                   tilt=math.sin(t * 8) * 9, wheel=wheel)
        info = tu_at(392, 1162, 408, expr="ngac", hair=1.30, hand_l=(-0.34, 0.44),
                     hand_r=(0.36, 0.72), look=-0.8)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=162, view="34")
        enter = seg(u, 0.02, 0.30, "out")
        bap_gx = lerp(84, 212, enter)
        bap = st.person("bap", bap_gx, 1172, 392, expr="ngac", blink=blink(t, 0.9),
                        hand_l=(-0.20, 0.52), hand_r=(0.20, 0.52), look=0.8,
                        leg=math.sin(t * 10) if enter < 1 else 0.0,
                        squash=1.0 - 0.03 * abs(math.sin(t * 9)))
        box = cached(("cake", 142), lambda: draw_cake_box(int(142 * S)))
        st.img.alpha_composite(box, (int(D(bap_gx) - box.width / 2),
                                     int(D(bap["gy"] - 0.55 * 392) - box.height / 2)))
        cam = (380, 740, 1.05)

    elif n == 19:
        # Bắp đội hộp bánh che tóc; xe nghiêng gương ngó
        na_at(560, 1168, 386, expr="cuoi", hand_r=(0.34, 0.68), look=-0.8)
        info = tu_at(404, 1162, 408, expr="lo", hair=1.30, hand_l=(-0.34, 0.44),
                     hand_r=(-0.44, 0.80), look=-0.9)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=162, view="34")
        put = seg(u, 0.30, 0.55, "back")
        bap = st.person("bap", 206, 1172, 392, expr="ngac" if u < 0.55 else "tit",
                        blink=blink(t, 0.9),
                        hand_l=(lerp(-0.20, -0.30, put), lerp(0.52, 0.98, put)),
                        hand_r=(lerp(0.20, 0.30, put), lerp(0.52, 0.98, put)), look=0.6,
                        squash=1.0 - 0.04 * math.sin(clamp(put) * math.pi))
        box = cached(("cake", 176), lambda: draw_cake_box(int(176 * S)))
        box_y = lerp(bap["gy"] - 0.62 * 392, bap["head_top"][1] - 34, put)
        st.img.alpha_composite(box, (int(D(206) - box.width / 2),
                                     int(D(box_y) - box.height / 2)))
        # xe lơ lửng ngó hộp bánh
        pos = (392 + math.sin(t * 2.4) * 22, 520 + math.sin(t * 5.2) * 16)
        st.scooter(pos, 146, flip=True, tilt=math.sin(t * 6) * 10, wheel=wheel * 0.6,
                   shadow_y=1100)
        if u > 0.55:
            st.question(pos[0] - 84, pos[1] - 116, t, 48, (13, 148, 138))
        cam = (370, 720, 1.10)

    elif n == 20:
        # Xe đáp gọn lên chỏm chổi, bip hài lòng
        tho_at(588, 1136, 406, expr="ngac", hand_r=(0.36, 0.74), look=-0.8)
        na_at(466, 1168, 390, expr="cuoi", hand_l=(-0.36, 0.72), hand_r=(0.36, 0.72), look=-0.8)
        info = tu_at(316, 1162, 416, expr="ngac" if u < 0.62 else "cuoi", hair=1.32,
                     hand_l=(-0.34, 0.44), hand_r=(0.24, 0.78), look=-0.9)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=165, view="34")
        goal = (broom_top[0] + 8, broom_top[1] + 26)
        if u < 0.48:
            pos = arc_pos(u, 0.02, 0.48, (392, 520), goal, 150, "io")
            st.speed_lines(pos, True, t, 132)
            st.scooter(pos, 146, flip=True, tilt=track(u, [(0.02, 12), (0.48, -6)]),
                       wheel=wheel, shadow_y=1100)
        else:
            k = (u - 0.48) / 0.52
            bounce = abs(math.sin(k * 11)) * 13 * math.exp(-k * 2.6)
            st.scooter((goal[0], goal[1] - bounce), 152, flip=True,
                       tilt=math.sin(k * 11) * 7 * math.exp(-k * 2), wheel=0.5,
                       squash=1.0 - 0.07 * math.sin(min(k * 3, 1) * math.pi))
            st.sparkles(goal[0], goal[1] - 62, t, n=8, rad=82)
            if u > 0.66:
                st.question(info["head_top"][0] + 84, info["head_top"][1] - 92, t, 52)
        cam = (lerp(390, 344, u), lerp(720, 706, u), lerp(1.04, 1.13, u))

    elif n == 21:
        # Kết tập: Tú vuốt chỏm, Na cười, xe nhún trên chổi, vẫy chào
        goal = (broom_top[0] + 8, broom_top[1] + 26)
        bounce = abs(math.sin(t * 6.4)) * 11
        st.scooter((goal[0], goal[1] - bounce), 152, flip=True,
                   tilt=math.sin(t * 6.4) * 5, wheel=0.5)
        st.sparkles(goal[0], goal[1] - 62, t, n=6, rad=72)
        stroke = math.sin(clamp(u / 0.45) * math.pi * 2) if u < 0.45 else 0
        hand_r = (0.10 + stroke * 0.09, 1.06) if u < 0.48 else wave_hand(t, (0.40, 0.86))
        info = tu_at(356, 1162, 420, expr="tit" if u < 0.6 else "cuoi", hair=1.34,
                     hand_l=(-0.34, 0.44), hand_r=hand_r, look=-0.5 if u < 0.5 else 0.2)
        st.cap((info["hand_l"][0] - 8, info["hand_l"][1] + 10), tilt=58, width=167, view="34")
        na_at(552, 1168, 392, expr="tit", hand_l=wave_hand(t + 0.5, (-0.38, 0.84)),
              hand_r=(0.34, 0.60), look=-0.6)
        cam = (370, 720, lerp(1.16, 1.02, u))

    img = apply_camera(st.img, cam)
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
    # nhãn chờ TTS đầu tập
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE01 • Mũ rơi, xe chạy mất! — bản chờ giọng TTS"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 12, 14, (W + tw) / 2 + 12, 46],
                            radius=16, fill=(20, 26, 40, 185))
        d.text(((W - tw) / 2, 21), txt, font=f, fill=(255, 240, 205, 255))
    # phụ đề đốt theo thoại
    if sc["start"] + 0.25 <= t <= sc["end"] - 0.30:
        speaker, text = sc["speaker"], sc["text"]
        f_name = ImageFont.truetype(FONT_B, 17)
        f_txt = ImageFont.truetype(FONT_B, 21)
        lines = wrap_text(d, text, f_txt, W - 92)
        pill_h = 34 + len(lines) * 27 + 12
        y1 = H - 18
        y0 = y1 - pill_h
        d.rounded_rectangle([16, y0, W - 16, y1], radius=18, fill=(16, 20, 34, 208),
                            outline=(255, 255, 255, 70), width=2)
        col = SPEAKER_COLOR.get(speaker, (255, 255, 255))
        name = speaker.upper()
        nw = d.textlength(name, font=f_name) + 22
        d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 38], radius=14, fill=col + (255,))
        d.text((41, y0 + 14), name, font=f_name, fill=(24, 28, 40, 255))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f_txt)
            d.text(((W - tw) / 2, y0 + 44 + i * 27), ln, font=f_txt,
                   fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 160))
    # chữ kết tập
    if t > 164.2:
        k = clamp((t - 164.2) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE01"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Tập sau: xe lại gây chuyện gì đây?"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- âm thanh synth
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(21)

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

    def engine(t0, dur, f0, f1, gain=0.26):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.16 * np.sin(4 * ph)
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += np.convolve(rng.standard_normal(length), np.ones(24) / 24, mode="same") * 0.32
        add(sig * env(length, 0.03) * gain, t0)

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

    def snip(t0):
        add(noise(0.05, 0.30, lp=3, decay=0.02), t0)
        add(tone(2400, 1700, 0.06, 0.10, "sine", decay=0.025), t0)

    def steps(t0, count, gap=0.34, gain=0.20):
        for i in range(count):
            thump(t0 + i * gap, gain, 96)

    def arp(t0, notes, gap=0.13, gain=0.15, kind="pluck"):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, kind, decay=0.20), t0 + i * gap)

    # ---------- nhạc nền: vòng hợp âm vui, đổi cường độ theo đoạn
    # (t_start, t_end, bpm, gain, mood) mood: 0 nhẹ, 1 vui, 2 dồn, 3 căng, 4 xiếc
    sections = [(0, 18, 112, 0.85, 1), (18, 42, 96, 0.62, 0), (42, 68, 124, 0.95, 2),
                (68, 94, 132, 1.0, 2), (94, 111, 100, 0.7, 0), (111, 128, 122, 0.95, 1),
                (128, 136, 84, 0.55, 3), (136, 152, 138, 0.95, 4), (152, 168, 116, 0.9, 1)]
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
              (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]     # C G Am F
    roots = [130.8, 98.0, 110.0, 87.3]
    penta = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    mel_rng = np.random.default_rng(5)
    for (ts, te, bpm, gain, mood) in sections:
        beat = 60.0 / bpm
        bar = beat * 4
        tcur = ts
        bar_i = 0
        while tcur < te - 0.2:
            ci = bar_i % 4
            # đệm hợp âm
            for f in chords[ci]:
                add(tone(f, f, min(bar, te - tcur), 0.055 * gain, "sine"), tcur)
            # bass
            for b in range(4):
                tb = tcur + b * beat
                if tb >= te:
                    break
                add(tone(roots[ci] * (2 if b == 3 and mood >= 2 else 1),
                         roots[ci], beat * 0.9, 0.20 * gain, "pluck", decay=beat * 0.6), tb)
                # trống
                if mood != 3:
                    thump(tb, 0.30 * gain if b in (0, 2) else 0.16 * gain, 68)
                    add(noise(0.05, 0.10 * gain, lp=2, decay=0.02), tb + beat / 2)
                else:
                    thump(tb, 0.34 * gain, 55)     # nhịp tim căng
            # giai điệu
            if mood != 3:
                steps_n = 8 if mood >= 2 else 4
                for s_i in range(steps_n):
                    tm = tcur + s_i * bar / steps_n
                    if tm >= te or mel_rng.random() < 0.30:
                        continue
                    f = penta[int(mel_rng.integers(0, len(penta)))]
                    if mood == 4:
                        f *= 1.189 if s_i % 2 else 1.0     # màu xiếc
                    add(tone(f, f, bar / steps_n * 0.95, 0.105 * gain, "pluck",
                             decay=0.22), tm)
            else:  # căng: nốt dài trượt lên
                add(tone(392, 466, bar * 0.95, 0.09 * gain, "saw"), tcur)
            tcur += bar
            bar_i += 1

    # ---------- SFX theo cảnh
    add(noise(0.09, 0.28, lp=6, decay=0.03), 0.95)                 # pop nhấc mũ
    boing(1.05, 0.26)
    engine(1.05, 0.45, 54, 130, 0.28)
    engine(1.32, 1.5, 130, 82, 0.30)
    add(noise(1.1, 0.20, sweep=(90, 8)), 1.32)
    honk(1.62, 0.24)
    for i in range(3):
        snip(3.6 + i * 0.55)
    steps(10.6, 3)
    ting(14.5, 0.12, 1318)
    steps(18.2, 5, 0.36, 0.18)
    arp(21.0, [659, 784, 988], 0.16, 0.11)
    ting(24.8, 0.13)
    engine(26.4, 7.6, 58, 66, 0.20)                                # máy lụp bụp ở cổng
    for i in range(4):
        add(tone(1200, 1500, 0.12, 0.06, "sine", decay=0.06), 28.5 + i * 1.4)
    ting(38.2, 0.18)
    engine(38.4, 3.2, 66, 118, 0.24)
    engine(42.2, 2.4, 70, 126, 0.26)
    boing(44.7, 0.38)
    add(noise(1.9, 0.20, sweep=(70, 10)), 44.8)
    thump(46.9, 0.42, 72)
    honk(47.3, 0.24)
    add(tone(880, 1320, 0.3, 0.14, "sine", decay=0.15), 47.0)
    honk(54.5, 0.18, count=1)
    honk(56.8, 0.16, count=1)
    for i in range(8):                                             # trống dồn hàng khách
        thump(60.5 + i * 0.42, 0.16 + i * 0.02, 90)
    for i, th in enumerate((69.2, 71.4, 73.6, 75.8)):              # nhảy đầu
        boing(th - 0.9, 0.34)
        add(noise(0.8, 0.15, sweep=(60, 12)), th - 0.85)
        thump(th, 0.30, 76)
        honk(th + 0.25, 0.18, count=1)
    steps(77.4, 8, 0.30, 0.22)                                     # Tú đuổi
    boing(80.6, 0.34)
    thump(82.6, 0.46, 66)                                          # ôm chổi
    arp(83.0, [988, 1175, 988, 784], 0.17, 0.12)
    engine(85.4, 7.8, 74, 128, 0.26)                               # khách chạy vòng
    arp(88.5, [784, 988, 1175, 1568], 0.14, 0.13)
    arp(94.6, [523, 659, 784], 0.22, 0.11)                         # lắng xuống gương
    ting(99.5, 0.14)
    add(noise(0.35, 0.16, sweep=(12, 70)), 103.2)                  # vuốt tóc xoẹt
    arp(104.6, [523, 659, 784, 1046], 0.16, 0.18)                  # fanfare anh hùng
    ting(106.2, 0.16)
    engine(111.4, 7.2, 60, 138, 0.28)                              # máy rừ rừ tăng
    engine(119.6, 8.0, 138, 96, 0.30)                              # bay về mũ
    add(noise(5.5, 0.16, sweep=(80, 14)), 121.0)
    arp(123.5, [880, 1046, 1318], 0.18, 0.12)
    add(noise(6.5, 0.13, sweep=(16, 60)), 128.4)                   # gió slow-motion
    add(tone(196, 392, 6.8, 0.08, "saw"), 128.6)                   # riser căng
    steps(136.4, 4, 0.34, 0.18)
    arp(138.0, [784, 988, 784, 1175, 988, 1568], 0.15, 0.14)       # xiếc
    boing(140.5, 0.30)
    thump(148.6, 0.34, 80)                                         # hộp bánh lên đầu
    honk(150.2, 0.18, count=1)
    engine(152.4, 3.6, 84, 122, 0.26)
    boing(155.6, 0.34)
    add(tone(340, 210, 0.16, 0.38, "sine", decay=0.05), 156.9)     # gõ cán chổi
    honk(157.4, 0.26)
    arp(158.2, [784, 988, 1175, 1568], 0.15, 0.16)
    arp(162.0, [659, 784, 988, 784], 0.16, 0.13)                   # cười kết
    honk(164.6, 0.22)
    for f in (523.3, 659.3, 784.0, 1046.5):                        # hợp âm kết
        add(tone(f, f, 2.6, 0.13, "pluck", decay=1.1), 165.2)

    # fade đầu/cuối + chuẩn hoá đỉnh (loudnorm 2-pass ở bước ghép)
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
    yard, _ = backgrounds()
    st = Stage(yard)
    broom_top = st.broom(152, 1168, 382)
    info = st.tu(432, 1186, 520, expr="ngac", hand_l=(-0.42, 0.72), hand_r=(0.32, 1.12),
                 hair=1.25, look=-0.7, blink=0.0, scarf=0.4)
    cap_pos = (info["hand_r"][0], info["hand_r"][1] - 30)
    st.cap(cap_pos, tilt=14, width=252, view="34")
    na = st.person("na", 622, 1186, 396, expr="cuoi", hand_l=(-0.40, 0.84),
                   hand_r=(0.30, 0.58), look=-0.8)
    st.scooter((broom_top[0] + 8, broom_top[1] + 14), 178, flip=True, tilt=-4, wheel=0.5)
    st.sparkles(broom_top[0] + 8, broom_top[1] - 78, 1.3, n=8, rad=98)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    # dải tiêu đề trên
    d.rounded_rectangle([36, 40, 1044, 372], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 118)
    for i, txt in enumerate(("MŨ RƠI,", "XE CHẠY MẤT!")):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 62 + i * 138), txt, font=f1,
               fill=(255, 214, 64) if i == 0 else (255, 255, 255),
               stroke_width=5, stroke_fill=(20, 26, 40))
    # badge XE01
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 396, 286, 482], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 410), "XE01", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Xe đậu trên chổi?!"
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([1080 - tw - 76, 1718, 1044, 1806], radius=30,
                        fill=(13, 148, 138, 238), outline=(255, 255, 255, 255), width=4)
    d.text((1080 - tw - 40, 1736), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


# ---------------------------------------------------------------- render đoạn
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
        raise RuntimeError(f"ffmpeg lỗi {proc.returncode}:\n{err[-2000:]}")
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
            [1.8, 6, 14, 22, 30, 39, 47.5, 55, 63, 72, 82, 90, 98, 107, 115, 124, 132, 140, 149, 158, 165]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
