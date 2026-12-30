"""Render tron tap XE21 "Dao chay tron khach du lich" (160s, 18 canh, kich-ban/XE21.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE12).
Tu/Na/Bap/Thuyen truong, dao toc dua co chan chay tron vi so tong do, ben pha,
pha tat may troi nhe, chai toc dua, tet hai bim. Camera zoom/pan that,
phu de dot + SRT. Am thanh: NHAC-021/NCH-011/SFX-081..084 san co + synth
song/may pha/coi/nuoc ban/chim/luoc. GIONG THOAI: HOLD cho TTS tieng Viet
(khong beep/formant gia thoai; mux sau theo SRT, khong render lai hinh).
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
from tu import draw_tu, draw_scooter, paste_rotated, OUTLINE
import chars
from chars import draw_person, draw_cake_box
from render_xe01 import clamp, lerp, ease, seg, track

# Thuyen truong: ao xanh navy, quan trang, toc bac (mu + rau ve de len)
chars.DESIGNS["captain"] = dict(top=(30, 74, 140, 255), top_sh=(22, 56, 108, 255),
                                pants=(240, 242, 246, 255), shoe=(44, 40, 52, 255),
                                hair="grey", chubby=1.08, skin=(244, 186, 146, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE21.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Thuyền trưởng": (140, 220, 245)}


def D(v):
    return v * S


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


def _tint_scooter(img, rgb):
    arr = np.array(img).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mask = (a > 40) & (r > 170) & (g > 120) & (b < 140) & (r > b + 70)
    shade = (0.55 + 0.45 * (r / 255.0))[..., None]
    arr[..., :3] = np.where(mask[..., None],
                            np.array(rgb, dtype=np.float32)[None, None, :] * shade * 1.18,
                            arr[..., :3])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def scooter_sprite(length, wheel, flip, tint=None):
    key = ("sc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip, tint)

    def make():
        img, a = draw_scooter(max(30, int(length * S)), wheel_angle=wheel, flip=flip)
        if tint:
            img = _tint_scooter(img, tint)
        return img, a
    return cached(key, make)


# ---------------------------------------------------------------- nen bien
def _base_bg(mode):
    """Troi + bien gradient. mode: day | sunset"""
    img = Image.new("RGB", (W, H), (135, 206, 250))
    d = ImageDraw.Draw(img, "RGBA")
    if mode == "sunset":
        sky = [(86, 92, 170), (238, 138, 110), (255, 196, 120)]
        sea = [(52, 110, 170), (38, 140, 180), (90, 190, 200)]
        sun_c, sun_y = (255, 176, 84), 520
    else:
        sky = [(86, 172, 242), (140, 210, 250), (205, 240, 252)]
        sea = [(24, 132, 196), (32, 164, 214), (92, 206, 226)]
        sun_c, sun_y = (255, 224, 92), 118
    for i in range(36):
        tt = i / 35
        c = tuple(int(sky[0][k] + (sky[2][k] - sky[0][k]) * tt) for k in range(3))
        d.rectangle([0, D(560 * tt), W, D(560 * (tt + 1 / 36)) + 2], fill=c)
    # mat troi + tia / hao quang
    sx = 596 if mode != "sunset" else 360
    for rr, al in [(120, 46), (92, 70)]:
        d.ellipse([D(sx - rr), D(sun_y - rr), D(sx + rr), D(sun_y + rr)],
                  fill=sun_c + (al,))
    d.ellipse([D(sx - 52), D(sun_y - 52), D(sx + 52), D(sun_y + 52)],
              fill=sun_c + (255,), outline=OUTLINE, width=max(1, int(3 * S)))
    if mode != "sunset":
        for a in range(8):
            ang = a * math.pi / 4 + 0.4
            d.line([(D(sx + math.cos(ang) * 64), D(sun_y + math.sin(ang) * 64)),
                    (D(sx + math.cos(ang) * 84), D(sun_y + math.sin(ang) * 84))],
                   fill=(255, 196, 40, 255), width=max(2, int(6 * S)))
    # nui xa hai ben chan troi
    d.polygon([(D(-30), D(560)), (D(90), D(452)), (D(210), D(560))],
              fill=(96, 150, 190, 200))
    d.polygon([(D(540), D(560)), (D(648), D(468)), (D(750), D(560))],
              fill=(96, 150, 190, 170))
    for i in range(30):
        tt = i / 29
        c = tuple(int(sea[0][k] + (sea[2][k] - sea[0][k]) * tt) for k in range(3))
        d.rectangle([0, D(560 + 720 * tt), W, D(560 + 720 * (tt + 1 / 30)) + 2], fill=c)
    d.rectangle([0, D(556), W, D(566)], fill=(255, 255, 255, 190))
    if mode == "sunset":   # vet nang vang tren mat bien
        for i in range(26):
            yy = 580 + i * 26
            ww = 60 + i * 9
            d.rounded_rectangle([D(360 - ww / 2), D(yy), D(360 + ww / 2), D(yy + 9)],
                                radius=D(5), fill=(255, 196, 110, 130))
    return img.convert("RGBA")


_BG = {}


def bg_base(mode):
    if mode not in _BG:
        _BG[mode] = _base_bg(mode)
    return _BG[mode]


def clouds(d, t, speed=9.0, warm=False):
    col = (255, 226, 205, 235) if warm else (255, 255, 255, 238)
    for i, (cx0, cy, sc) in enumerate([(120, 110, 1.0), (380, 66, 0.75),
                                       (560, 186, 0.6), (60, 238, 0.55)]):
        cx = (cx0 + t * speed * (0.7 + 0.2 * i)) % 860 - 70
        for dx, dy, r in [(-52, 8, 34), (0, -12, 44), (52, 8, 36), (0, 14, 40)]:
            d.ellipse([D(cx + (dx - r) * sc), D(cy + (dy - r * 0.62) * sc),
                       D(cx + (dx + r) * sc), D(cy + (dy + r * 0.62) * sc)], fill=col)
        d.ellipse([D(cx - 46 * sc), D(cy + 16 * sc), D(cx + 46 * sc),
                   D(cy + 34 * sc)], fill=(214, 236, 250, 190))


def waves(d, t, y0=600, y1=1240, n=16, alpha=150):
    """Song trang uon luon chay ngang (chuyen dong that)."""
    for i in range(n):
        yy = y0 + (y1 - y0) * i / max(1, n - 1)
        amp = 5 + 9 * i / n
        ln = 54 + 70 * i / n
        off = (t * (26 + i * 4) + i * 137) % 300
        for k in range(-1, 4):
            x = k * 300 - off + (i % 3) * 70
            pts = [(D(x + ln * j / 8), D(yy + math.sin(j / 8 * math.pi * 2 + t * 2.4 + i) * amp * 0.4))
                   for j in range(9)]
            d.line(pts, fill=(255, 255, 255, alpha), width=max(2, int((3 + i * 0.28) * S)),
                   joint="curve")


def birds(d, t, n=4, ybase=300, x0=-80, speed=46, col=(40, 60, 90)):
    for i in range(n):
        x = x0 + ((t * speed + i * 150) % 980)
        y = ybase + i * 44 + math.sin(t * 2 + i * 2) * 12
        flap = math.sin(t * 9 + i * 1.7) * 10
        d.arc([D(x - 30), D(y - 14 - flap), D(x), D(y + 14 - flap)], 200, 345,
              fill=col + (255,), width=max(2, int(4.4 * S)))
        d.arc([D(x), D(y - 14 - flap), D(x + 30), D(y + 14 - flap)], 195, 340,
              fill=col + (255,), width=max(2, int(4.4 * S)))


def splash(d, cx, cy, t, scale=1.0, n=9, col=(220, 246, 255)):
    for i in range(n):
        ph = (t * 1.9 + i / n) % 1.0
        ang = math.pi * (0.08 + 0.84 * i / max(1, n - 1))
        rr = (26 + 74 * ph) * scale
        x = cx + math.cos(ang) * rr * (1 if i % 2 else -1) * 0.9
        y = cy - math.sin(ang) * rr * 0.72 * (1 - ph * 0.55)
        r = (7.5 - 4 * ph) * scale
        d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                  fill=col + (int(235 * (1 - ph)),))
    d.ellipse([D(cx - 58 * scale), D(cy - 12 * scale), D(cx + 58 * scale),
               D(cy + 13 * scale)], outline=(255, 255, 255, 205),
              width=max(2, int(4.4 * S)))


def wake(d, cx, cy, t, length=260, flip=1):
    for i in range(4):
        yy = cy + i * 17
        ln = length * (0.55 + 0.16 * i)
        off = (t * 130 + i * 60) % 90
        for k in range(3):
            x = cx - flip * (k * 95 + off)
            d.line([(D(x), D(yy)), (D(x - flip * ln * 0.32), D(yy + 3))],
                   fill=(255, 255, 255, 165 - i * 26), width=max(2, int(5 * S)))


# ---------------------------------------------------------------- dao toc dua
ROCK = (128, 134, 148, 255)
ROCK_D = (98, 104, 120, 255)
ROCK_L = (160, 166, 180, 255)
SAND = (250, 224, 160, 255)
GRASS = (72, 190, 96, 255)
GRASS_D = (46, 158, 76, 255)
PALM = (34, 168, 84, 255)
PALM_D = (22, 138, 66, 255)
TRUNK = (150, 104, 66, 255)


def _fronds(d, tx, ty, length, t, messy, seed, sway=1.0):
    """Tan dua: la day hinh thoi cong ru. messy=1 roi xu lech huong, 0 muot deu."""
    for i in range(8):
        frac = i / 7
        base_ang = math.pi * (0.04 + 0.92 * frac)
        wob = math.sin(t * 2.6 + seed * 3 + i * 1.9) * 0.045 * sway
        jitter = ((i * 37 + seed * 13) % 10 - 5) / 5.0
        ang = base_ang + wob + jitter * 0.55 * messy
        ln = length * (0.86 + 0.26 * math.sin(math.pi * frac)) * (1 - 0.10 * messy * abs(jitter))
        spine = []
        for j in range(8):
            u = j / 7
            droop = (0.58 - 0.30 * messy) * u * u
            zig = math.sin(u * 8 + i * 2.4) * 20 * messy * u
            x = tx + math.cos(ang) * ln * u + zig * math.cos(ang + math.pi / 2)
            y = ty - math.sin(ang) * ln * u + droop * ln + zig * 0.35
            spine.append((x, y))
        col = PALM if i % 2 == 0 else PALM_D
        # phien la day: hai mep quanh song la, rong nhat o giua
        left, right = [], []
        for j, (x, y) in enumerate(spine):
            u = j / 7
            wdt = length * 0.085 * math.sin(math.pi * clamp(u * 1.08)) + 1.5
            dx, dy = math.cos(ang + math.pi / 2), -math.sin(ang + math.pi / 2)
            left.append((D(x + dx * wdt), D(y + dy * wdt)))
            right.append((D(x - dx * wdt), D(y - dy * wdt)))
        d.polygon(left + right[::-1], fill=col)
        d.line([(D(x), D(y)) for x, y in spine], fill=PALM_D,
               width=max(2, int(4.6 * S)), joint="curve")
        # tua la o dau ngon
        ex, ey = spine[-1]
        for sgn in (-1, 0, 1):
            a2 = ang + sgn * 0.45
            d.line([(D(ex), D(ey)), (D(ex + math.cos(a2) * length * 0.16),
                                     D(ey - math.sin(a2) * length * 0.16 + length * 0.07))],
                   fill=col, width=max(2, int(5.4 * S)))


def _braid(d, x0, y0, length, t, side, k, flower=True):
    """Bim toc la dua: chuoi dom xanh xen ke dung dua, dai theo k."""
    if k <= 0.02:
        return (x0, y0)
    n = max(2, int(9 * k))
    ex, ey = x0, y0
    for i in range(n):
        u = i / 8
        sway = math.sin(t * 2.8 + u * 3.2 + (0 if side < 0 else 1.6)) * 16 * u
        x = x0 + side * (26 * math.sin(u * 2.2) + 10 * u) + sway
        y = y0 + length * u
        r = 39 * (1 - u * 0.36)
        off = 16 if i % 2 == 0 else -16
        col = PALM if i % 2 == 0 else (96, 204, 110, 255)
        d.ellipse([D(x + off - r), D(y - r * 0.72), D(x + off + r), D(y + r * 0.72)],
                  fill=col, outline=OUTLINE, width=max(1, int(3 * S)))
        d.arc([D(x + off - r * 0.6), D(y - r * 0.4), D(x + off + r * 0.6),
               D(y + r * 0.4)], 200, 330, fill=PALM_D, width=max(1, int(3.4 * S)))
        ex, ey = x, y
    # day buoc + hoa bien o duoi bim
    d.ellipse([D(ex - 17), D(ey + 8), D(ex + 17), D(ey + 34)],
              fill=(255, 110, 160, 255), outline=OUTLINE, width=max(1, int(3 * S)))
    if flower:
        _flower(d, ex + side * 20, ey - 6, 21, (255, 150, 190))
    return (ex, ey + 22)


def _flower(d, cx, cy, r, col=(255, 150, 190)):
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        x, y = cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62
        d.ellipse([D(x - r * 0.52), D(y - r * 0.52), D(x + r * 0.52), D(y + r * 0.52)],
                  fill=col + (255,), outline=OUTLINE, width=max(1, int(2.4 * S)))
    d.ellipse([D(cx - r * 0.34), D(cy - r * 0.34), D(cx + r * 0.34), D(cy + r * 0.34)],
              fill=(255, 214, 64, 255), outline=OUTLINE, width=max(1, int(2.4 * S)))


def island(d, cx, water_y, scale, t, expr="lo", hair="messy", smooth_k=0.0,
           braid_k=0.0, run=0.0, arm="down", look=0.0, tilt=0.0, squash=1.0,
           flower=True):
    """Dao toc dua co chan. scale=be ngang than (px thiet ke), water_y=mat nuoc.
    hair: messy|smooth|braid|half (nua muot nua roi). run 0..1 toc do chay.
    Tra dict toa do: top (dinh toc), face, left/right (mép than)."""
    bob = abs(math.sin(t * (3 + run * 7))) * (4 + run * 15) if run > 0.02 else math.sin(t * 1.8) * 4
    cy = water_y - scale * 0.40 * squash - bob          # tam than da
    bw, bh = scale, scale * 0.62 * squash
    lean = tilt + run * 7
    # ---- chan da chay (ve truoc than)
    for sgn in (-1, 1):
        phase = t * (4 + run * 9) + (0 if sgn < 0 else math.pi)
        lift = max(0.0, math.sin(phase)) * (10 + run * 66) if run > 0.02 else 0
        swing = math.cos(phase) * run * scale * 0.16
        hip = (cx + sgn * bw * 0.24, cy + bh * 0.34)
        foot = (cx + sgn * bw * 0.30 + swing, water_y + 8 - lift)
        knee = ((hip[0] + foot[0]) / 2 + sgn * bw * 0.07, (hip[1] + foot[1]) / 2 - lift * 0.22)
        for wdt, col in [(scale * 0.145, OUTLINE), (scale * 0.115, ROCK)]:
            d.line([(D(hip[0]), D(hip[1])), (D(knee[0]), D(knee[1])),
                    (D(foot[0]), D(foot[1]))], fill=col,
                   width=max(2, int(wdt * S)), joint="curve")
        d.ellipse([D(knee[0] - scale * 0.055), D(knee[1] - scale * 0.05),
                   D(knee[0] + scale * 0.055), D(knee[1] + scale * 0.05)], fill=ROCK_L)
        # ban chan da phang
        fw = scale * 0.17
        d.ellipse([D(foot[0] - fw / 2), D(foot[1] - scale * 0.045),
                   D(foot[0] + fw / 2), D(foot[1] + scale * 0.05)],
                  fill=ROCK_D, outline=OUTLINE, width=max(1, int(3.2 * S)))
        for toe in (-0.32, 0, 0.32):
            d.ellipse([D(foot[0] + toe * fw - scale * 0.028), D(foot[1] - scale * 0.055),
                       D(foot[0] + toe * fw + scale * 0.028), D(foot[1] - scale * 0.005)],
                      fill=ROCK_L, outline=OUTLINE, width=max(1, int(2.2 * S)))
        if run > 0.05:
            splash(d, foot[0], water_y + 12, t + (0 if sgn < 0 else 0.5),
                   scale=scale / 330 * (0.6 + run * 0.8), n=8)
    # ---- tay da
    def rock_arm(sgn, mode):
        sh = (cx + sgn * bw * 0.44, cy + bh * 0.02)
        if mode == "wave":
            hand = (cx + sgn * bw * 0.72 + math.sin(t * 9) * 16, cy - bh * 0.52)
            elbow = (cx + sgn * bw * 0.66, cy - bh * 0.16)
        elif mode == "scratch" and sgn > 0:
            hand = (cx + bw * 0.30 + math.sin(t * 11) * 13, cy - bh * 0.62)
            elbow = (cx + bw * 0.68, cy - bh * 0.30)
        elif mode == "shy":
            hand = (cx + sgn * bw * 0.30, cy + bh * 0.10)
            elbow = (cx + sgn * bw * 0.62, cy + bh * 0.30)
        elif mode == "up":
            hand = (cx + sgn * bw * 0.64, cy - bh * 0.44 + math.sin(t * 7 + sgn) * 10)
            elbow = (cx + sgn * bw * 0.60, cy - bh * 0.22)
        else:  # down / chay vung tay
            swing = math.sin(t * (4 + run * 9) + (math.pi if sgn < 0 else 0)) * run * bw * 0.18
            hand = (cx + sgn * bw * 0.60 + swing, cy + bh * 0.40 - run * bh * 0.10)
            elbow = (cx + sgn * bw * 0.58, cy + bh * 0.20)
        for wdt, col in [(scale * 0.125, OUTLINE), (scale * 0.098, ROCK)]:
            d.line([(D(sh[0]), D(sh[1])), (D(elbow[0]), D(elbow[1])),
                    (D(hand[0]), D(hand[1]))], fill=col,
                   width=max(2, int(wdt * S)), joint="curve")
        hr = scale * 0.075
        d.ellipse([D(hand[0] - hr), D(hand[1] - hr), D(hand[0] + hr), D(hand[1] + hr)],
                  fill=ROCK_L, outline=OUTLINE, width=max(1, int(3 * S)))
        for fi in (-1, 0, 1):
            d.line([(D(hand[0] + fi * hr * 0.5), D(hand[1] - hr * 0.5)),
                    (D(hand[0] + fi * hr * 0.62), D(hand[1] - hr * 1.05))],
                   fill=ROCK_D, width=max(2, int(5 * S)))
        return hand
    hand_l = rock_arm(-1, arm)
    hand_r = rock_arm(1, arm)
    # ---- than da + cat + co
    d.ellipse([D(cx - bw / 2), D(cy - bh / 2), D(cx + bw / 2), D(cy + bh / 2)],
              fill=ROCK, outline=OUTLINE, width=max(2, int(4.4 * S)))
    # mat da sang/toi + vet nut
    d.pieslice([D(cx - bw / 2), D(cy - bh / 2), D(cx + bw * 0.16), D(cy + bh / 2)],
               start=90, end=270, fill=ROCK_L)
    d.ellipse([D(cx - bw / 2), D(cy - bh / 2), D(cx + bw / 2), D(cy + bh / 2)],
              outline=OUTLINE, width=max(2, int(4.4 * S)))
    for (fx, fy, fr) in [(-0.36, 0.18, 0.07), (0.38, 0.24, 0.06), (-0.20, 0.34, 0.05),
                         (0.24, -0.30, 0.045)]:
        d.ellipse([D(cx + fx * bw - fr * bw), D(cy + fy * bh - fr * bh),
                   D(cx + fx * bw + fr * bw), D(cy + fy * bh + fr * bh)],
                  fill=ROCK_D, outline=(80, 86, 100, 255), width=max(1, int(2.2 * S)))
    d.line([(D(cx - bw * 0.40), D(cy + bh * 0.02)), (D(cx - bw * 0.33), D(cy + bh * 0.16)),
            (D(cx - bw * 0.38), D(cy + bh * 0.28))], fill=ROCK_D,
           width=max(1, int(3.4 * S)), joint="curve")
    # bai cat vang + tham co tren dinh
    d.pieslice([D(cx - bw * 0.46), D(cy - bh * 0.62), D(cx + bw * 0.46), D(cy - bh * 0.14)],
               start=180, end=360, fill=SAND, outline=OUTLINE, width=max(1, int(3.4 * S)))
    d.pieslice([D(cx - bw * 0.40), D(cy - bh * 0.68), D(cx + bw * 0.40), D(cy - bh * 0.20)],
               start=180, end=360, fill=GRASS)
    for i in range(11):   # co tua mep
        gx = cx - bw * 0.38 + i * bw * 0.076
        gy = cy - bh * 0.42 - math.sin(i / 10 * math.pi) * bh * 0.16
        d.polygon([(D(gx - 9), D(gy)), (D(gx + math.sin(t * 3 + i) * 4), D(gy - 26)),
                   (D(gx + 9), D(gy))], fill=GRASS_D if i % 2 else GRASS)
    for (fx, fy) in [(-0.30, -0.40), (0.33, -0.38), (0.12, -0.47)]:
        _flower(d, cx + fx * bw, cy + fy * bh, 13, (255, 190, 90))
    # ---- mat dao
    fy = cy + bh * 0.10
    eye_dx, eye_r = bw * 0.17, bw * 0.075
    for sgn in (-1, 1):
        ex, ey = cx + sgn * eye_dx, fy - bh * 0.10
        if expr == "tit":
            d.arc([D(ex - eye_r), D(ey - eye_r * 0.7), D(ex + eye_r), D(ey + eye_r)],
                  200, 340, fill=OUTLINE, width=max(2, int(6 * S)))
        else:
            r = eye_r * (1.28 if expr == "ngac" else 1.0)
            d.ellipse([D(ex - r * 0.82), D(ey - r), D(ex + r * 0.82), D(ey + r)],
                      fill=(255, 255, 255, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            px = ex + look * r * 0.42
            py = ey + (r * 0.18 if expr == "lo" else -r * 0.08)
            pr = r * 0.46
            d.ellipse([D(px - pr), D(py - pr), D(px + pr), D(py + pr)],
                      fill=(28, 30, 40, 255))
            d.ellipse([D(px - pr * 0.3), D(py - pr * 0.75), D(px + pr * 0.35),
                       D(py - pr * 0.1)], fill=(255, 255, 255, 255))
        # long may la
        bw2 = eye_r * 1.5
        if expr == "lo":
            pts = [(ex - sgn * bw2, ey - eye_r * 1.85), (ex + sgn * bw2, ey - eye_r * 1.25)]
        elif expr == "ngac":
            pts = [(ex - bw2, ey - eye_r * 1.8), (ex, ey - eye_r * 2.15),
                   (ex + bw2, ey - eye_r * 1.8)]
        else:
            pts = [(ex - bw2, ey - eye_r * 1.55), (ex, ey - eye_r * 1.85),
                   (ex + bw2, ey - eye_r * 1.55)]
        d.line([(D(x), D(y)) for x, y in pts], fill=PALM_D,
               width=max(2, int(8 * S)), joint="curve")
        d.ellipse([D(cx + sgn * bw * 0.30 - bw * 0.055), D(fy + bh * 0.05),
                   D(cx + sgn * bw * 0.30 + bw * 0.055), D(fy + bh * 0.13)],
                  fill=(255, 150, 140, 165))
    # mui da + mieng
    d.ellipse([D(cx - bw * 0.035), D(fy - bh * 0.035), D(cx + bw * 0.035),
               D(fy + bh * 0.045)], fill=ROCK_L, outline=ROCK_D,
              width=max(1, int(2.6 * S)))
    my = fy + bh * 0.17
    if expr == "ngac":
        d.ellipse([D(cx - bw * 0.055), D(my - bh * 0.075), D(cx + bw * 0.055),
                   D(my + bh * 0.075)], fill=(140, 52, 48, 255), outline=OUTLINE,
                  width=max(1, int(3.4 * S)))
        d.ellipse([D(cx - bw * 0.034), D(my + bh * 0.02), D(cx + bw * 0.034),
                   D(my + bh * 0.07)], fill=(255, 120, 130, 255))
    elif expr == "lo":
        pts = [(cx - bw * 0.09 + i * bw * 0.03,
                my + (bh * 0.022 if i % 2 else -bh * 0.022)) for i in range(7)]
        d.line([(D(x), D(y)) for x, y in pts], fill=OUTLINE,
               width=max(2, int(6 * S)), joint="curve")
        if run > 0.4:   # mo hoi so
            for i, sgn in enumerate((-1, 1)):
                ph = (t * 2.2 + i * 0.5) % 1
                sx = cx + sgn * bw * (0.30 + ph * 0.14)
                sy = fy - bh * (0.30 - ph * 0.22)
                d.polygon([(D(sx), D(sy - 17)), (D(sx - 11), D(sy + 9)),
                           (D(sx + 11), D(sy + 9))], fill=(150, 220, 250, 235),
                          outline=OUTLINE, width=max(1, int(2.2 * S)))
    else:
        d.pieslice([D(cx - bw * 0.11), D(my - bh * 0.11), D(cx + bw * 0.11),
                    D(my + bh * 0.09)], start=15, end=165,
                   fill=(140, 52, 48, 255), outline=OUTLINE, width=max(1, int(3.4 * S)))
        d.rectangle([D(cx - bw * 0.085), D(my - bh * 0.035), D(cx + bw * 0.085),
                     D(my + bh * 0.012)], fill=(255, 255, 255, 255))
    # ---- toc dua (cum cay dua tren dinh)
    top_y = cy - bh * 0.52
    messy = 1.0 - smooth_k
    if hair == "smooth":
        messy = 0.06
    palms = [(-0.30, 0.78, -14), (-0.15, 1.0, -6), (0.0, 1.14, 2),
             (0.16, 1.0, 9), (0.31, 0.80, 16)]
    hair_top = top_y
    for pi, (fx, hs, lean_deg) in enumerate(palms):
        bx = cx + fx * bw
        by = top_y + bh * 0.10 + abs(fx) * bh * 0.22
        th = scale * 0.34 * hs
        tx = bx + lean_deg * 1.5 + math.sin(t * 2.2 + pi) * 4
        ty = by - th
        hair_top = min(hair_top, ty - scale * 0.20)
        # than cay cong + van
        pts = [(bx + (tx - bx) * (j / 6) ** 1.4, by + (ty - by) * j / 6) for j in range(7)]
        d.line([(D(x), D(y)) for x, y in pts], fill=OUTLINE,
               width=max(2, int(scale * 0.052 * S)), joint="curve")
        d.line([(D(x), D(y)) for x, y in pts], fill=TRUNK,
               width=max(2, int(scale * 0.040 * S)), joint="curve")
        for j in range(1, 6):
            x, y = pts[j]
            d.line([(D(x - scale * 0.02), D(y)), (D(x + scale * 0.02), D(y - 4))],
                   fill=(122, 82, 52, 255), width=max(1, int(3.4 * S)))
        m = messy
        if hair == "half":
            m = 0.08 if fx < 0 else 1.0
        if hair == "braid":
            m = 0.10
        _fronds(d, tx, ty, scale * 0.40 * hs, t, m, pi + 1,
                sway=1 + run * 1.6)
        # trai dua
        for ci, cdx in enumerate((-0.035, 0.0, 0.035)):
            cr = scale * 0.034
            d.ellipse([D(tx + cdx * scale - cr), D(ty + 6 - cr),
                       D(tx + cdx * scale + cr), D(ty + 6 + cr)],
                      fill=(96, 160, 72, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
    braid_ends = []
    if hair == "braid" or braid_k > 0.02:
        for sgn in (-1, 1):
            braid_ends.append(_braid(d, cx + sgn * bw * 0.40, cy - bh * 0.34,
                                     scale * 0.74, t, sgn,
                                     max(braid_k, 1.0 if hair == "braid" else 0),
                                     flower=flower))
    return {"cx": cx, "cy": cy, "top": hair_top, "face": (cx, fy),
            "left": cx - bw / 2, "right": cx + bw / 2, "water_y": water_y,
            "hand_l": hand_l, "hand_r": hand_r, "braid_ends": braid_ends,
            "hair_y": top_y - scale * 0.30}


# ---------------------------------------------------------------- pha / ben pha
def ferry(d, cx, water_y, scale, t, smoke=0.0, ramp=0.0, flip=1):
    """Pha cho xe: than, san, cabin, ong khoi, lan can, cau dan. scale=be ngang.
    Tra deck_y (mat san dung) + vi tri mui/duoi."""
    bob = math.sin(t * 1.9) * 5
    tilt = math.sin(t * 1.9 + 0.7) * 4
    deck_y = water_y - scale * 0.30 + bob
    hull_h = scale * 0.30
    x0, x1 = cx - scale / 2, cx + scale / 2
    # khoi may
    if smoke > 0.03:
        for i in range(6):
            ph = (t * 0.55 + i / 6) % 1
            sx = cx - flip * scale * 0.30 - flip * ph * 90
            sy = deck_y - scale * 0.52 - ph * 130
            r = (16 + ph * 34) * (scale / 520)
            d.ellipse([D(sx - r), D(sy - r * 0.78), D(sx + r), D(sy + r * 0.78)],
                      fill=(240, 244, 248, int(200 * smoke * (1 - ph))))
    # than tau
    d.polygon([(D(x0), D(deck_y)), (D(x1), D(deck_y)),
               (D(x1 - flip * scale * 0.10), D(deck_y + hull_h)),
               (D(x0 + flip * scale * 0.07), D(deck_y + hull_h))],
              fill=(214, 64, 58, 255), outline=OUTLINE, width=max(2, int(4.4 * S)))
    d.polygon([(D(x0), D(deck_y)), (D(x1), D(deck_y)),
               (D(x1 - flip * scale * 0.035), D(deck_y + hull_h * 0.34)),
               (D(x0 + flip * scale * 0.025), D(deck_y + hull_h * 0.34))],
              fill=(13, 148, 138, 255))
    d.line([(D(x0 + 8), D(deck_y + hull_h * 0.66)), (D(x1 - 8), D(deck_y + hull_h * 0.66))],
           fill=(255, 240, 205, 255), width=max(2, int(6 * S)))
    f = ImageFont.truetype(FONT_B, int(max(17, scale * 0.052) * S))
    d.text((D(cx + flip * scale * 0.16), D(deck_y + hull_h * 0.52)), "PHÀ RA ĐẢO",
           font=f, fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=2, stroke_fill=(140, 34, 30, 255))
    # san + vach ke xe
    d.rounded_rectangle([D(x0 - 8), D(deck_y - 16), D(x1 + 8), D(deck_y + 6)],
                        radius=D(9), fill=(196, 164, 116, 255), outline=OUTLINE,
                        width=max(1, int(3.6 * S)))
    for i in range(6):
        xx = x0 + scale * (0.10 + i * 0.15)
        d.line([(D(xx), D(deck_y - 13)), (D(xx), D(deck_y + 3))],
               fill=(160, 128, 84, 255), width=max(1, int(3.4 * S)))
    # cabin lai (duoi tau)
    cab_x = cx - flip * scale * 0.31
    cab_w, cab_h = scale * 0.34, scale * 0.40
    d.rounded_rectangle([D(cab_x - cab_w / 2), D(deck_y - cab_h),
                         D(cab_x + cab_w / 2), D(deck_y - 10)],
                        radius=D(18), fill=(255, 250, 238, 255), outline=OUTLINE,
                        width=max(2, int(4 * S)))
    d.rounded_rectangle([D(cab_x - cab_w / 2 - 12), D(deck_y - cab_h - 30),
                         D(cab_x + cab_w / 2 + 12), D(deck_y - cab_h + 14)],
                        radius=D(14), fill=(30, 74, 140, 255), outline=OUTLINE,
                        width=max(1, int(3.6 * S)))
    for i in range(3):
        wx = cab_x - cab_w * 0.32 + i * cab_w * 0.32
        d.rounded_rectangle([D(wx - cab_w * 0.115), D(deck_y - cab_h + 34),
                             D(wx + cab_w * 0.115), D(deck_y - cab_h * 0.52)],
                            radius=D(12), fill=(168, 226, 246, 255), outline=OUTLINE,
                            width=max(1, int(3.2 * S)))
        d.line([(D(wx - cab_w * 0.07), D(deck_y - cab_h * 0.56)),
                (D(wx + cab_w * 0.05), D(deck_y - cab_h + 40))],
               fill=(255, 255, 255, 220), width=max(2, int(5 * S)))
    # cua + phao cuu sinh
    d.rounded_rectangle([D(cab_x - 30), D(deck_y - cab_h * 0.44), D(cab_x + 30),
                         D(deck_y - 12)], radius=D(10), fill=(146, 102, 62, 255),
                        outline=OUTLINE, width=max(1, int(3.2 * S)))
    lx, ly = cab_x + flip * cab_w * 0.62, deck_y - cab_h * 0.62
    d.ellipse([D(lx - 34), D(ly - 34), D(lx + 34), D(ly + 34)],
              fill=(255, 255, 255, 255), outline=OUTLINE, width=max(1, int(3.4 * S)))
    for a in (0.4, 1.97, 3.54, 5.11):
        d.pieslice([D(lx - 34), D(ly - 34), D(lx + 34), D(ly + 34)],
                   start=math.degrees(a), end=math.degrees(a) + 42,
                   fill=(232, 64, 64, 255))
    d.ellipse([D(lx - 17), D(ly - 17), D(lx + 17), D(ly + 17)],
              fill=(255, 250, 238, 255), outline=OUTLINE, width=max(1, int(3 * S)))
    # ong khoi + cot co
    chx = cab_x - flip * cab_w * 0.28
    d.rounded_rectangle([D(chx - 24), D(deck_y - cab_h - 96), D(chx + 24),
                         D(deck_y - cab_h - 16)], radius=D(10),
                        fill=(52, 58, 72, 255), outline=OUTLINE,
                        width=max(1, int(3.4 * S)))
    d.rectangle([D(chx - 24), D(deck_y - cab_h - 96), D(chx + 24),
                 D(deck_y - cab_h - 72)], fill=(255, 198, 26, 255))
    mx = cab_x + flip * cab_w * 0.30
    d.line([(D(mx), D(deck_y - cab_h - 24)), (D(mx), D(deck_y - cab_h - 168))],
           fill=(90, 62, 40, 255), width=max(2, int(7 * S)))
    wave = math.sin(t * 7) * 6
    d.polygon([(D(mx), D(deck_y - cab_h - 168)),
               (D(mx + flip * 62), D(deck_y - cab_h - 150 + wave)),
               (D(mx), D(deck_y - cab_h - 128))],
              fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(3 * S)))
    # lan can mui tau
    rx0, rx1 = cx + flip * scale * 0.06, x1 - flip * 14
    for i in range(7):
        xx = rx0 + (rx1 - rx0) * i / 6
        d.line([(D(xx), D(deck_y - 62)), (D(xx), D(deck_y - 14))],
               fill=(240, 244, 248, 255), width=max(2, int(6 * S)))
    d.line([(D(rx0), D(deck_y - 62)), (D(rx1), D(deck_y - 62))],
           fill=(240, 244, 248, 255), width=max(2, int(7 * S)))
    d.line([(D(rx0), D(deck_y - 62)), (D(rx1), D(deck_y - 62))],
           fill=OUTLINE, width=max(1, int(2 * S)))
    # cau dan mui tau ha xuong
    if ramp > 0.02:
        tip_x = x1 + flip * scale * 0.34 * ramp
        tip_y = deck_y + (water_y + 26 - deck_y) * ramp
        d.polygon([(D(x1 - flip * 10), D(deck_y - 12)), (D(tip_x), D(tip_y - 10)),
                   (D(tip_x), D(tip_y + 12)), (D(x1 - flip * 10), D(deck_y + 14))],
                  fill=(170, 140, 96, 255), outline=OUTLINE,
                  width=max(1, int(3.6 * S)))
        for i in range(1, 5):
            u = i / 5
            xx = lerp(x1, tip_x, u)
            yy = lerp(deck_y, tip_y, u)
            d.line([(D(xx), D(yy - 11)), (D(xx), D(yy + 11))],
                   fill=(132, 104, 66, 255), width=max(1, int(3.4 * S)))
    splash(d, cx - flip * scale * 0.46, water_y + 14, t, scale=scale / 560, n=7)
    splash(d, cx + flip * scale * 0.47, water_y + 14, t + 0.4, scale=scale / 620, n=7)
    return {"deck_y": deck_y - 12, "cx": cx, "x0": x0, "x1": x1,
            "cabin": (cab_x, deck_y - cab_h), "water_y": water_y}


def pier(d, t, deck_y=1020, sign=True):
    """Ben pha tien canh: san go, coc, bien BEN PHA, moc neo, den."""
    for px in (70, 240, 470, 650):
        d.rounded_rectangle([D(px - 17), D(deck_y + 30), D(px + 17), D(1280)],
                            radius=D(8), fill=(110, 76, 48, 255), outline=OUTLINE,
                            width=max(1, int(3.2 * S)))
        splash(d, px, deck_y + 96, t + px * 0.01, scale=0.55, n=6)
    d.rectangle([0, D(deck_y), W, H], fill=(176, 138, 92, 255))
    for i in range(7):
        yy = deck_y + i * 38
        d.line([(0, D(yy)), (W, D(yy))], fill=(146, 110, 70, 255),
               width=max(2, int(4.4 * S)))
    for i in range(9):
        xx = i * 86 - (t * 0) % 86
        d.line([(D(xx), D(deck_y)), (D(xx - 30), D(1280))],
               fill=(160, 124, 80, 200), width=max(1, int(3.4 * S)))
    d.rectangle([0, D(deck_y), W, D(deck_y + 22)], fill=(206, 168, 116, 255))
    d.line([(0, D(deck_y)), (W, D(deck_y))], fill=OUTLINE, width=max(2, int(4.4 * S)))
    # moc neo + day
    for px in (96, 624):
        d.rounded_rectangle([D(px - 15), D(deck_y - 44), D(px + 15), D(deck_y + 8)],
                            radius=D(9), fill=(52, 58, 72, 255), outline=OUTLINE,
                            width=max(1, int(3.2 * S)))
        d.ellipse([D(px - 22), D(deck_y - 58), D(px + 22), D(deck_y - 34)],
                  fill=(74, 82, 98, 255), outline=OUTLINE, width=max(1, int(3 * S)))
    if sign:
        px, top = 108, deck_y - 330
        d.rounded_rectangle([D(px - 11), D(top + 60), D(px + 11), D(deck_y + 6)],
                            radius=D(7), fill=(146, 102, 62, 255), outline=OUTLINE,
                            width=max(1, int(3.2 * S)))
        d.rounded_rectangle([D(px - 86), D(top), D(px + 128), D(top + 92)],
                            radius=D(18), fill=(13, 148, 138, 255), outline=OUTLINE,
                            width=max(2, int(4.4 * S)))
        f1 = ImageFont.truetype(FONT_B, int(44 * S))
        d.text((D(px + 21), D(top + 34)), "BẾN PHÀ", font=f1,
               fill=(255, 255, 255, 255), anchor="mm")
        f2 = ImageFont.truetype(FONT_B, int(25 * S))
        d.text((D(px + 21), D(top + 70)), "RA ĐẢO →", font=f2,
               fill=(255, 240, 205, 255), anchor="mm")
        # den ben
        d.line([(D(648), D(deck_y)), (D(648), D(deck_y - 210))],
               fill=(52, 58, 72, 255), width=max(2, int(9 * S)))
        d.ellipse([D(622), D(deck_y - 262), D(674), D(deck_y - 210)],
                  fill=(255, 236, 160, 255), outline=OUTLINE,
                  width=max(1, int(3.6 * S)))
        d.polygon([(D(614), D(deck_y - 254)), (D(648), D(deck_y - 292)),
                   (D(682), D(deck_y - 254))], fill=(214, 64, 58, 255),
                  outline=OUTLINE, width=max(1, int(3.2 * S)))
    return deck_y


def shore(d, t, sand_y=1010):
    """Bo cat tren dao tien canh."""
    d.polygon([(0, D(sand_y + 70)), (D(180), D(sand_y)), (D(470), D(sand_y - 16)),
               (W, D(sand_y + 44)), (W, H), (0, H)], fill=SAND)
    d.polygon([(0, D(sand_y + 70)), (D(180), D(sand_y)), (D(470), D(sand_y - 16)),
               (W, D(sand_y + 44)), (W, D(sand_y + 96)), (D(430), D(sand_y + 40)),
               (D(170), D(sand_y + 56)), (0, D(sand_y + 118))],
              fill=(255, 240, 196, 255))
    for i in range(9):   # mep song vo bo chay
        x = (i * 96 + (t * 44) % 96) - 40
        d.arc([D(x), D(sand_y + 52 + (i % 3) * 14), D(x + 74),
               D(sand_y + 92 + (i % 3) * 14)], 15, 165,
              fill=(255, 255, 255, 220), width=max(2, int(5 * S)))
    rng = np.random.default_rng(21)
    for _ in range(26):
        x, y = rng.uniform(14, 706), rng.uniform(sand_y + 90, 1260)
        d.ellipse([D(x - 6), D(y - 4), D(x + 6), D(y + 4)],
                  fill=(232, 198, 132, 255))
    for (x, y) in [(66, 1150), (640, 1120), (560, 1210)]:   # vo so / sao bien
        _flower(d, x, y, 17, (255, 170, 150))
    return sand_y + 92


# ---------------------------------------------------------------- Stage + dao cu
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=46):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(40, 60, 60, alpha))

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

    def captain(self, gx, gy, h=440, expr="cuoi", hand_l=None, hand_r=None,
                blink=0.0, look=0.0, rub=0.0):
        """Thuyen truong: mu kep trang, rau bac, ao navy, khan vang."""
        info = self.person("captain", gx, gy, h, expr=expr, hand_l=hand_l,
                           hand_r=hand_r, blink=blink, look=look)
        d = self.d
        # rau bac quanh cam
        d.pieslice([D(gx - 0.150 * h), D(gy - 0.79 * h), D(gx + 0.150 * h),
                    D(gy - 0.52 * h)], start=18, end=162,
                   fill=(236, 238, 244, 255), outline=OUTLINE,
                   width=max(1, int(2.8 * S)))
        d.ellipse([D(gx - 0.045 * h), D(gy - 0.715 * h), D(gx + 0.045 * h),
                  D(gy - 0.665 * h)], fill=(190, 90, 80, 255), outline=OUTLINE,
                  width=max(1, int(2 * S)))
        # khan vang co ao + cuc ao vang
        d.polygon([(D(gx - 0.10 * h), D(gy - 0.605 * h)), (D(gx), D(gy - 0.50 * h)),
                   (D(gx + 0.10 * h), D(gy - 0.605 * h))],
                  fill=(255, 214, 64, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))
        for i in range(3):
            yy = gy - (0.46 - i * 0.055) * h
            d.ellipse([D(gx - 0.018 * h), D(yy - 0.018 * h), D(gx + 0.018 * h),
                       D(yy + 0.018 * h)], fill=(255, 214, 64, 255),
                      outline=OUTLINE, width=max(1, int(1.8 * S)))
        # mu kep thuyen truong
        top = gy - 1.0 * h
        d.pieslice([D(gx - 0.27 * h), D(top - 0.10 * h), D(gx + 0.27 * h),
                    D(top + 0.16 * h)], start=180, end=360,
                   fill=(255, 255, 255, 255), outline=OUTLINE,
                   width=max(1, int(3.4 * S)))
        d.rounded_rectangle([D(gx - 0.27 * h), D(top + 0.015 * h),
                             D(gx + 0.27 * h), D(top + 0.085 * h)], radius=D(8),
                            fill=(30, 74, 140, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.ellipse([D(gx - 0.30 * h), D(top + 0.055 * h), D(gx + 0.30 * h),
                   D(top + 0.125 * h)], fill=(24, 34, 58, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
        # mo neo vang tren mu
        ax, ay = gx, top - 0.035 * h
        d.line([(D(ax), D(ay - 0.045 * h)), (D(ax), D(ay + 0.04 * h))],
               fill=(255, 198, 26, 255), width=max(2, int(5 * S)))
        d.arc([D(ax - 0.045 * h), D(ay - 0.01 * h), D(ax + 0.045 * h),
               D(ay + 0.065 * h)], 20, 160, fill=(255, 198, 26, 255),
              width=max(2, int(5 * S)))
        d.ellipse([D(ax - 0.016 * h), D(ay - 0.062 * h), D(ax + 0.016 * h),
                   D(ay - 0.03 * h)], outline=(255, 198, 26, 255),
                  width=max(2, int(4 * S)))
        if rub > 0:   # dui mat: hai tay len mat (ve vong tron tay)
            for sgn in (-1, 1):
                hx = gx + sgn * 0.105 * h + math.sin(rub * 18 + sgn) * 7
                hy = gy - 0.815 * h
                d.ellipse([D(hx - 0.052 * h), D(hy - 0.052 * h),
                           D(hx + 0.052 * h), D(hy + 0.052 * h)],
                          fill=(244, 186, 146, 255), outline=OUTLINE,
                          width=max(1, int(2.8 * S)))
        return info

    def scooter(self, pos, length=320, flip=False, tilt=0.0, wheel=0.0, tint=None):
        self.shadow(pos[0], pos[1], length * 0.92, alpha=50)
        img, a = scooter_sprite(length, wheel, flip, tint)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    def rider(self, who, gx, gy, length=330, expr="cuoi", wheel=0.0, bob=0.0,
              look=0.0, blink=0.0, hand_up=None):
        h = length * 1.18
        gy2 = gy + bob
        hr = hand_up if hand_up else (0.40, 0.52)
        if who == "tu":
            info = self.tu(gx - length * 0.06, gy2, h, expr=expr,
                           hand_l=(-0.30, 0.40), hand_r=hr, blink=blink,
                           look=look, scarf=math.sin(wheel * 0.4))
            tint = None
        else:
            info = self.person(who, gx - length * 0.06, gy2, h, expr=expr,
                               hand_l=(-0.30, 0.40), hand_r=hr, blink=blink, look=look)
            tint = (150, 110, 230) if who == "na" else (238, 104, 26)
        self.scooter((gx, gy), length, wheel=wheel, tint=tint)
        info["basket"] = (gx + length * 0.40, gy - length * 0.52)
        return info

    # ---------- dao cu ----------
    def comb(self, cx, cy, length=230, angle=0.0, t=0.0):
        """Luoc lon chai toc dua: song luoc + rang dai."""
        d = self.d
        a = math.radians(angle)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        x0, y0 = cx - dx * length / 2, cy - dy * length / 2
        x1, y1 = cx + dx * length / 2, cy + dy * length / 2
        # rang luoc
        for i in range(13):
            u = i / 12
            bx, by = lerp(x0, x1, u), lerp(y0, y1, u)
            tl = length * 0.34 * (0.82 + 0.18 * math.sin(math.pi * u))
            d.line([(D(bx), D(by)), (D(bx + px * tl), D(by + py * tl))],
                   fill=(255, 150, 190, 255), width=max(2, int(9 * S)))
            d.ellipse([D(bx + px * tl - 6), D(by + py * tl - 6),
                       D(bx + px * tl + 6), D(by + py * tl + 6)],
                      fill=(255, 190, 215, 255))
        # song luoc + tay cam
        d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=OUTLINE,
               width=max(2, int(34 * S)), joint="curve")
        d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=(255, 110, 160, 255),
               width=max(2, int(27 * S)), joint="curve")
        d.line([(D(x0 + dx * 14), D(y0 + dy * 14 - 5)),
                (D(x1 - dx * 14), D(y1 - dy * 14 - 5))],
               fill=(255, 190, 215, 255), width=max(2, int(8 * S)))
        hx, hy = x0 - dx * length * 0.30, y0 - dy * length * 0.30
        d.line([(D(x0), D(y0)), (D(hx), D(hy))], fill=OUTLINE,
               width=max(2, int(30 * S)), joint="curve")
        d.line([(D(x0), D(y0)), (D(hx), D(hy))], fill=(232, 64, 120, 255),
               width=max(2, int(23 * S)), joint="curve")
        _flower(d, cx, cy - 4, 17, (255, 255, 255))
        return (hx, hy)

    def mirror(self, cx, cy, wdt=150, t=0.0):
        d = self.d
        hgt = wdt * 1.24
        d.line([(D(cx), D(cy + hgt / 2)), (D(cx - 16), D(cy + hgt / 2 + 92))],
               fill=(150, 104, 66, 255), width=max(2, int(17 * S)))
        d.ellipse([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2), D(cy + hgt / 2)],
                  fill=(196, 240, 250, 255), outline=(255, 198, 26, 255),
                  width=max(2, int(13 * S)))
        d.ellipse([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2), D(cy + hgt / 2)],
                  outline=OUTLINE, width=max(1, int(3.4 * S)))
        # bong tan dua muot trong guong
        _fronds(d, cx, cy + 16, wdt * 0.52, t, 0.05, 3)
        d.arc([D(cx - wdt * 0.34), D(cy - hgt * 0.36), D(cx + wdt * 0.10),
               D(cy + hgt * 0.20)], 120, 250, fill=(255, 255, 255, 235),
              width=max(2, int(10 * S)))
        return (cx - 16, cy + hgt / 2 + 92)

    def cake_box(self, cx, cy, wdt=170):
        img = draw_cake_box(int(wdt * S))
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))

    def cake(self, cx, cy, wdt=104):
        d = self.d
        d.ellipse([D(cx - wdt / 2), D(cy - wdt * 0.34), D(cx + wdt / 2),
                   D(cy + wdt * 0.34)], fill=(255, 224, 160, 255), outline=OUTLINE,
                  width=max(1, int(3.6 * S)))
        d.ellipse([D(cx - wdt * 0.40), D(cy - wdt * 0.30), D(cx + wdt * 0.40),
                   D(cy + wdt * 0.10)], fill=(255, 240, 205, 255))
        for dx, dy in ((-0.22, -0.10), (0.05, -0.16), (0.24, -0.04), (-0.05, 0.02)):
            d.ellipse([D(cx + dx * wdt - 7), D(cy + dy * wdt - 7),
                       D(cx + dx * wdt + 7), D(cy + dy * wdt + 7)],
                      fill=(120, 72, 40, 255))
        d.ellipse([D(cx - 13), D(cy - wdt * 0.42), D(cx + 13), D(cy - wdt * 0.42 + 26)],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))

    def coconut(self, cx, cy, r=44, cracked=0.0):
        d = self.d
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  fill=(96, 160, 72, 255), outline=OUTLINE, width=max(1, int(3.8 * S)))
        d.ellipse([D(cx - r * 0.62), D(cy - r * 0.78), D(cx + r * 0.10), D(cy - r * 0.08)],
                  fill=(140, 200, 104, 255))
        for dx in (-0.3, 0, 0.3):
            d.ellipse([D(cx + dx * r - 6), D(cy - r * 0.52), D(cx + dx * r + 6),
                       D(cy - r * 0.52 + 12)], fill=(60, 110, 48, 255))
        if cracked > 0:
            d.arc([D(cx - r * 0.8), D(cy - r * 0.3), D(cx + r * 0.8), D(cy + r * 0.5)],
                  15, 165, fill=(255, 255, 255, 255), width=max(2, int(7 * S)))

    def notebook(self, cx, cy, wdt=250, lines=(), t=0.0, col=(255, 250, 238),
                 title=None, write_k=1.0):
        d = self.d
        hgt = wdt * 1.18
        d.rounded_rectangle([D(cx - wdt / 2 + 10), D(cy - hgt / 2 + 12),
                             D(cx + wdt / 2 + 10), D(cy + hgt / 2 + 12)],
                            radius=D(16), fill=(40, 50, 70, 90))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(16), fill=col + (255,),
                            outline=OUTLINE, width=max(2, int(4 * S)))
        d.rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx - wdt / 2 + 30),
                     D(cy + hgt / 2)], fill=(232, 64, 64, 255))
        for i in range(7):
            yy = cy - hgt / 2 + 26 + i * hgt / 7
            d.ellipse([D(cx - wdt / 2 + 7), D(yy), D(cx - wdt / 2 + 23), D(yy + 16)],
                      fill=(255, 255, 255, 255), outline=OUTLINE,
                      width=max(1, int(2.2 * S)))
        yy = cy - hgt / 2 + 52
        if title:
            f = ImageFont.truetype(FONT_B, int(31 * S))
            d.text((D(cx + 16), D(yy)), title, font=f, fill=(30, 74, 140, 255),
                   anchor="mm")
            yy += 52
        f = ImageFont.truetype(FONT_B, int(30 * S))
        total = max(1, sum(len(s) for s in lines))
        shown = int(total * clamp(write_k))
        for s in lines:
            part = s[:max(0, shown)]
            shown -= len(s)
            if part:
                d.text((D(cx - wdt / 2 + 52), D(yy)), part, font=f,
                       fill=(36, 42, 60, 255), anchor="lm")
            yy += 48
        # but chi dang ghi
        if write_k < 1.0:
            bx = cx - wdt / 2 + 66 + (write_k * 7 % 1) * (wdt - 120)
            by = cy - hgt / 2 + 52 + (52 if title else 0) + int(write_k * len(lines)) * 48
            d.polygon([(D(bx), D(by)), (D(bx + 52), D(by - 66)), (D(bx + 72), D(by - 50))],
                      fill=(255, 198, 26, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            d.polygon([(D(bx), D(by)), (D(bx + 18), D(by - 22)), (D(bx + 30), D(by - 10))],
                      fill=(250, 230, 200, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
        return (cx, cy)

    def clipper_thought(self, cx, cy, t, scale=1.0):
        """Bong nghi: tong do cat cay (noi so cua dao)."""
        d = self.d
        for i, (dx, dy, r) in enumerate([(-70, 66, 17), (-38, 34, 25)]):
            d.ellipse([D(cx + dx * scale - r * scale), D(cy + dy * scale - r * scale),
                       D(cx + dx * scale + r * scale), D(cy + dy * scale + r * scale)],
                      fill=(255, 255, 255, 240), outline=OUTLINE,
                      width=max(1, int(3 * S)))
        bw, bh = 216 * scale, 158 * scale
        d.rounded_rectangle([D(cx - bw / 2), D(cy - bh / 2), D(cx + bw / 2),
                             D(cy + bh / 2)], radius=D(52 * scale),
                            fill=(255, 255, 255, 245), outline=OUTLINE,
                            width=max(2, int(4 * S)))
        # tong do rung
        jx = math.sin(t * 46) * 3.4
        bx, by = cx - 34 * scale + jx, cy + 8 * scale
        d.rounded_rectangle([D(bx - 27 * scale), D(by - 52 * scale), D(bx + 27 * scale),
                             D(by + 58 * scale)], radius=D(20 * scale),
                            fill=(52, 58, 72, 255), outline=OUTLINE,
                            width=max(1, int(3.4 * S)))
        for i in range(6):
            xx = bx - 30 * scale + i * 12 * scale
            d.polygon([(D(xx), D(by - 52 * scale)), (D(xx + 6 * scale), D(by - 76 * scale)),
                       (D(xx + 12 * scale), D(by - 52 * scale))],
                      fill=(205, 216, 228, 255), outline=OUTLINE,
                      width=max(1, int(2 * S)))
        d.ellipse([D(bx - 11 * scale), D(by - 16 * scale), D(bx + 11 * scale),
                   D(by + 6 * scale)], fill=(232, 64, 64, 255), outline=OUTLINE,
                  width=max(1, int(2.6 * S)))
        # cay dua bi cat + dau X do
        tx = cx + 58 * scale
        d.line([(D(tx), D(cy + 58 * scale)), (D(tx + 8 * scale), D(cy - 6 * scale))],
               fill=TRUNK, width=max(2, int(13 * scale * S)))
        _fronds(d, tx + 8 * scale, cy - 10 * scale, 62 * scale, t, 0.3, 5)
        d.ellipse([D(cx - bw * 0.40), D(cy - bh * 0.40), D(cx + bw * 0.40),
                   D(cy + bh * 0.40)], outline=(232, 64, 64, 255),
                  width=max(2, int(9 * S)))
        d.line([(D(cx - bw * 0.28), D(cy + bh * 0.28)), (D(cx + bw * 0.28),
                D(cy - bh * 0.28))], fill=(232, 64, 64, 255),
               width=max(2, int(9 * S)))

    def engine_off(self, cx, cy, t, scale=1.0):
        d = self.d
        r = 54 * scale
        pop = 1 + 0.05 * math.sin(t * 6)
        d.ellipse([D(cx - r * pop), D(cy - r * pop), D(cx + r * pop), D(cy + r * pop)],
                  fill=(255, 255, 255, 245), outline=OUTLINE,
                  width=max(2, int(4.4 * S)))
        f = ImageFont.truetype(FONT_B, int(30 * scale * S))
        d.text((D(cx), D(cy - 16 * scale)), "TẮT", font=f, fill=(30, 74, 140, 255),
               anchor="mm")
        d.text((D(cx), D(cy + 20 * scale)), "MÁY", font=f, fill=(30, 74, 140, 255),
               anchor="mm")
        d.ellipse([D(cx - r * 0.86), D(cy - r * 0.86), D(cx + r * 0.86),
                   D(cy + r * 0.86)], outline=(232, 64, 64, 255),
                  width=max(2, int(8 * S)))
        d.line([(D(cx - r * 0.60), D(cy + r * 0.60)), (D(cx + r * 0.60),
                D(cy - r * 0.60))], fill=(232, 64, 64, 255),
               width=max(2, int(8 * S)))

    def bubble(self, cx, cy, text, t, col=(255, 255, 255), tail=(0, 60),
               fsize=38, pop=1.0):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(fsize * S * (0.7 + 0.3 * clamp(pop))))
        tw = d.textlength(text, font=f) / S
        wdt, hgt = tw + 52, fsize * 1.72
        x0, y0 = cx - wdt / 2, cy - hgt / 2
        d.polygon([(D(cx + tail[0] - 16), D(cy + hgt / 2 - 6)),
                   (D(cx + tail[0] + tail[1] * 0.4), D(cy + hgt / 2 + abs(tail[1]))),
                   (D(cx + tail[0] + 18), D(cy + hgt / 2 - 6))],
                  fill=col + (255,), outline=OUTLINE, width=max(1, int(3 * S)))
        d.rounded_rectangle([D(x0), D(y0), D(x0 + wdt), D(y0 + hgt)], radius=D(26),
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

    def hearts(self, cx, cy, t, n=5, rad=86):
        for i in range(n):
            ph = (t * 0.55 + i / n) % 1
            x = cx + math.sin(i * 2.4 + t) * rad * 0.7
            y = cy - ph * 120
            sz = 13 + 8 * math.sin(ph * math.pi)
            al = int(235 * (1 - ph * 0.7))
            d = self.d
            d.ellipse([D(x - sz), D(y - sz * 0.72), D(x), D(y + sz * 0.28)],
                      fill=(255, 110, 160, al))
            d.ellipse([D(x), D(y - sz * 0.72), D(x + sz), D(y + sz * 0.28)],
                      fill=(255, 110, 160, al))
            d.polygon([(D(x - sz * 0.92), D(y)), (D(x + sz * 0.92), D(y)),
                       (D(x), D(y + sz * 1.15))], fill=(255, 110, 160, al))

    def question(self, x, y, t, size=56, col=(232, 64, 64)):
        bob = math.sin(t * 6) * 6
        f = ImageFont.truetype(FONT_B, int(size * S))
        self.d.text((D(x), D(y + bob)), "?", font=f, fill=col + (255,),
                    stroke_width=3, stroke_fill=(255, 255, 255, 255), anchor="mm")

    def rumble_lines(self, cx, cy, t, col=(200, 110, 50)):
        for i, dx in enumerate((-52, 0, 52)):
            k = 0.5 + 0.5 * math.sin(t * 13 + i * 2.1)
            r = 20 + 16 * k
            self.d.arc([D(cx + dx - r), D(cy - r * 0.7), D(cx + dx + r),
                        D(cy + r * 0.7)], start=200, end=340,
                       fill=col + (int(120 + 110 * k),), width=max(2, int(6 * S)))

    def notes(self, cx, cy, t, n=3, col=(40, 120, 190)):
        for i in range(n):
            ph = (t * 0.9 + i / n) % 1
            fx, fy = cx + ph * 110 - 40, cy - ph * 130
            f = ImageFont.truetype(FONT_B, int(42 * S))
            self.d.text((D(fx), D(fy)), "♪", font=f,
                        fill=col + (int(235 * (1 - ph)),), anchor="mm")


def blink(t, phase=0.0):
    return 1.0 if ((t + phase) % 3.1) > 2.97 else 0.0


def talk_bob(t, active):
    return math.sin(t * 11) * 3.0 if active else math.sin(t * 2.4) * 2.0


# ---------------------------------------------------------------- 18 canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


def draw_frame(t):
    sc = scene_at(t)
    n = sc["scene"]
    t0, t1 = sc["start"], sc["end"]
    u = clamp((t - t0) / (t1 - t0))
    speaker = sc["speaker"]
    mode = "sunset" if n == 18 else "day"
    st = Stage(bg_base(mode))
    d = st.d
    clouds(d, t, speed=10, warm=(mode == "sunset"))
    if n in (10, 18):
        birds(d, t, n=4, ybase=270 if n == 10 else 330, speed=52)
    waves(d, t, y0=600, y1=1230, n=15, alpha=120 if mode == "sunset" else 145)
    cam = (360, 700, 1.0)
    wheel = t * 9.0

    def tu_at(gx, gy, h=425, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 3.6))
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú") * 0.4, h, **kw)

    def na_at(gx, gy, h=405, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na") * 0.4, h, **kw)

    def bap_at(gx, gy, h=385, **kw):
        kw.setdefault("blink", blink(t, 2.0))
        kw.setdefault("wig", math.sin(t * 5))
        return st.person("bap", gx, gy + talk_bob(t, speaker == "Bắp") * 0.4, h, **kw)

    def cap_at(gx, gy, h=440, **kw):
        kw.setdefault("blink", blink(t, 0.8))
        return st.captain(gx, gy + talk_bob(t, speaker == "Thuyền trưởng") * 0.4, h, **kw)

    def gesture(amp=0.05, base=(0.36, 0.62)):
        return (base[0] + math.sin(t * 7.5) * amp,
                base[1] + math.cos(t * 7.5) * 0.04)

    def wave_hand(base=(0.38, 0.88)):
        return (base[0] + math.sin(t * 11) * 0.055, base[1] + math.cos(t * 11) * 0.02)

    if n == 1:
        # Dao nhac chan chay tron khoi ben pha
        ix = lerp(446, 562, seg(u, 0.05, 1.0, "io"))
        isc = lerp(372, 302, u)
        wake(d, ix - isc * 0.4, 826, t, length=240, flip=-1)
        island(d, ix, 812, isc, t, expr="lo", hair="messy", run=0.92,
               arm="down", look=-1.0)
        pier(d, t, deck_y=1012)
        st.scooter((512, 1096), 258, wheel=0.4)
        st.scooter((620, 1078), 216, wheel=0.4, tint=(150, 110, 230))
        tu_at(268, 1102, 452, expr="ngac", hand_l=(-0.32, 0.42),
              hand_r=(0.48, 0.96), look=0.95)
        st.question(392, 566, t, size=64)
        st.bubble(268, 470, "ĐẢO CÓ CHÂN?!", t, col=(255, 226, 110),
                  tail=(0, 54), fsize=40, pop=seg(u, 0.25, 0.55, "back"))
        cam = (364, 712, lerp(1.06, 1.0, u))

    elif n == 2:
        # Thuyen truong giai thich: dao so tong do
        island(d, 548, 768, 326, t, expr="lo", hair="messy", run=0.34,
               arm="shy", look=-0.9)
        st.clipper_thought(512, 268, t, scale=0.96)
        pier(d, t, deck_y=1012)
        cap_at(252, 1106, 456, expr="cuoi", hand_l=(-0.34, 0.44),
               hand_r=gesture(base=(0.40, 0.74)), look=0.7)
        tu_at(486, 1096, 392, expr="ngac", look=0.8,
              hand_l=(-0.30, 0.40), hand_r=(0.34, 0.70))
        na_at(622, 1088, 368, expr="lo", look=0.6)
        cam = (360, 718, lerp(1.0, 1.07, u))

    elif n == 3:
        # Tu vay goi, dao ngoai lai roi chay nhanh hon
        ix = lerp(478, 566, seg(u, 0.15, 1.0, "in"))
        isc = lerp(356, 296, u)
        wake(d, ix - isc * 0.42, 824, t, length=300, flip=-1)
        island(d, ix, 806, isc, t, expr="ngac", hair="messy",
               run=lerp(0.55, 1.0, u), arm="down", look=-1.0)
        f = ferry(d, 196, 906, 452, t, smoke=0.45)
        tu_at(292, f["deck_y"] + 16, 372, expr="cuoi", hand_l=(-0.34, 0.50),
              hand_r=wave_hand((0.40, 0.96)), look=0.9)
        st.scooter((150, f["deck_y"] + 18), 214, wheel=0.4, tint=(150, 110, 230))
        st.bubble(300, 408, "ĐẢO ƠI, ĐỪNG CHẠY!", t, col=(255, 240, 205),
                  tail=(30, 70), fsize=37, pop=seg(u, 0.08, 0.3, "back"))
        cam = (366, 714, lerp(1.0, 1.07, u))

    elif n == 4:
        # Pha tien toi, dao lui giu dung khoang cach
        fx = lerp(212, 308, u)
        ix = lerp(508, 584, u)
        island(d, ix, 788, 338, t, expr="lo", hair="messy", run=0.85,
               arm="down", look=-1.0)
        wake(d, ix - 150, 806, t, length=220, flip=-1)
        f = ferry(d, fx, 918, 508, t, smoke=1.0)
        wake(d, fx - 240, 936, t, length=200, flip=1)
        cap_at(fx - 118, f["deck_y"] + 14, 318, expr="lo",
               hand_l=(-0.32, 0.44), hand_r=(0.36, 0.62), look=0.8)
        na_at(fx + 96, f["deck_y"] + 16, 330, expr="cuoi",
              hand_l=(-0.30, 0.44), hand_r=gesture(base=(0.42, 0.78)), look=0.85)
        # mui ten khoang cach khong doi
        ax0, ax1, ay = fx + 252, ix - 168, 700
        d.line([(D(ax0), D(ay)), (D(ax1), D(ay))], fill=(255, 255, 255, 235),
               width=max(2, int(6 * S)))
        for xx, sgn in [(ax0, 1), (ax1, -1)]:
            d.polygon([(D(xx), D(ay)), (D(xx + sgn * 26), D(ay - 15)),
                       (D(xx + sgn * 26), D(ay + 15))],
                      fill=(255, 255, 255, 235), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
        st.bubble(430, 618, "GIỮ KHOẢNG CÁCH!", t, col=(214, 242, 255),
                  tail=(0, 34), fsize=34, pop=0.85)
        cam = (366, 716, lerp(1.05, 1.0, u))

    elif n == 5:
        # Bap om hop banh tren pha, bung keu
        island(d, 606, 706, 238, t, expr="lo", hair="messy", run=0.8,
               arm="down", look=-1.0)
        f = ferry(d, 306, 992, 640, t, smoke=0.4)
        b = bap_at(322, 1112, 468, expr="lo", hand_l=(-0.34, 0.60),
                   hand_r=(0.34, 0.60), look=0.7, squash=0.98)
        st.cake_box(322, 926, 188)
        tu_at(576, 1098, 404, expr="lo", hand_l=(-0.30, 0.42),
              hand_r=(0.36, 0.66), look=-0.7)
        st.rumble_lines(322, 1018, t)
        st.bubble(322, 452, "BÁNH NGUỘI MẤT RỒI!", t, col=(255, 226, 200),
                  tail=(0, 60), fsize=38, pop=seg(u, 0.15, 0.4, "back"))
        cam = (364, 724, lerp(1.0, 1.07, u))

    elif n == 6:
        # Tat may, pha troi im lang, dao dung lai to mo
        run_k = lerp(0.72, 0.0, seg(u, 0.18, 0.72, "out"))
        island(d, 588, 806, 356, t, expr="ngac" if u < 0.62 else "cuoi",
               hair="messy", run=run_k, arm="shy" if u > 0.55 else "down",
               look=-0.9)
        f = ferry(d, 262, 934, 552, t, smoke=max(0.0, 1 - u * 1.5))
        cap_at(140, f["deck_y"] + 14, 336, expr="ngac",
               hand_l=(-0.32, 0.44), hand_r=(0.38, 0.70), look=0.8)
        tu_at(386, f["deck_y"] + 16, 372, expr="cuoi",
              hand_l=(-0.44, 0.82), hand_r=(0.44, 0.82), look=0.7)
        st.engine_off(512, 408, t, scale=1.05)
        if u > 0.6:
            st.question(588, 470, t, size=58, col=(13, 148, 138))
            st.hearts(588, 560, t, n=4, rad=70)
        cam = (368, 718, lerp(1.06, 1.0, u))

    elif n == 7:
        # Can tan dua roi, dao gai dau nguong
        island(d, 446, 916, 528, t, expr="lo", hair="messy", run=0.0,
               arm="scratch", look=-0.55)
        na_at(148, 1106, 438, expr="ngac", hand_l=(-0.32, 0.44),
              hand_r=(0.48, 0.94), look=0.85)
        st.bubble(300, 300, "TÓC RỐI TUNG!", t, col=(255, 240, 205),
                  tail=(70, 60), fsize=40, pop=seg(u, 0.1, 0.35, "back"))
        cam = (372, 716, lerp(1.0, 1.08, u))

    elif n == 8:
        # Tu chai toc dua bang luoc lon, toc muot dan
        info = island(d, 478, 932, 506, t, expr="tit", hair="messy",
                      smooth_k=seg(u, 0.08, 0.92, "io"), run=0.0,
                      arm="shy", look=-0.4)
        f = ferry(d, 96, 1006, 472, t, smoke=0.0)
        tu_at(198, 1066, 462, expr="tit", hand_l=(-0.34, 0.52),
              hand_r=(0.46, 1.00), look=0.85)
        stroke = math.sin(t * 2.6) * 44
        comb_cx = 508 + stroke
        comb_cy = 492 + math.cos(t * 2.6) * 18 + u * 22
        st.comb(comb_cx, comb_cy, length=268, angle=-24 + math.sin(t * 2.6) * 7, t=t)
        st.hearts(520, 560, t, n=5, rad=92)
        st.sparkles(478, 430, t, n=7, rad=150)
        st.bubble(252, 330, "CHẢI NHẸ THÔI NHÉ!", t, col=(255, 226, 238),
                  tail=(0, 56), fsize=36, pop=seg(u, 0.05, 0.28, "back"))
        cam = (370, 720, lerp(1.05, 1.0, u))

    elif n == 9:
        # Thuyen truong dui mat, pha cap dao, xe lan len cat
        island(d, 536, 766, 368, t, expr="cuoi", hair="smooth", run=0.0,
               arm="wave", look=-0.7)
        f = ferry(d, 158, 916, 446, t, smoke=0.25, ramp=seg(u, 0.05, 0.45, "out"))
        shore(d, t, sand_y=992)
        cap_at(116, 1108, 368, expr="ngac", hand_l=(-0.30, 0.86),
               hand_r=(0.30, 0.86), look=0.8, rub=t if u > 0.12 else 0.0)
        go = seg(u, 0.30, 1.0, "io")
        bob = abs(math.sin(t * 12)) * 4
        st.rider("na", lerp(286, 404, go), 1082, 224, expr="tit",
                 wheel=wheel * 0.7, bob=-bob)
        st.rider("tu", lerp(380, 540, go), 1128, 272, expr="tit",
                 wheel=wheel * 0.7, bob=-bob, hand_up=wave_hand((0.38, 0.94)))
        st.bubble(360, 392, "ĐẢO ĐỨNG YÊN RỒI!", t, col=(214, 250, 220),
                  tail=(-90, 70), fsize=38, pop=seg(u, 0.2, 0.45, "back"))
        cam = (364, 722, lerp(1.0, 1.06, u))

    elif n == 10:
        # Na vo than dua, dao cuoi, chim bay ra
        island(d, 478, 862, 478, t, expr="tit", hair="smooth", run=0.0,
               arm="up", look=-0.5)
        shore(d, t, sand_y=1002)
        # than dua tien canh Na vo
        d.line([(D(356), D(1102)), (D(330), D(760))], fill=OUTLINE,
               width=max(2, int(34 * S)), joint="curve")
        d.line([(D(356), D(1102)), (D(330), D(760))], fill=TRUNK,
               width=max(2, int(27 * S)), joint="curve")
        for i in range(6):
            yy = 1050 - i * 52
            d.line([(D(344 - i * 2), D(yy)), (D(368 - i * 2), D(yy - 8))],
                   fill=(122, 82, 52, 255), width=max(1, int(4.4 * S)))
        _fronds(d, 330, 748, 168, t, 0.08, 7)
        na_at(208, 1106, 438, expr="cuoi", hand_l=(-0.32, 0.46),
              hand_r=(0.44, 0.82), look=0.8)
        tu_at(626, 1098, 402, expr="tit", hand_l=(-0.38, 0.80),
              hand_r=wave_hand((0.38, 0.88)), look=-0.6)
        st.hearts(478, 600, t, n=5, rad=96)
        st.notes(330, 640, t, n=3, col=(46, 158, 76))
        cam = (368, 720, lerp(1.05, 1.0, u))

    elif n == 11:
        # Bap tang banh, dua roi dap le
        island(d, 508, 812, 408, t, expr="cuoi", hair="smooth", run=0.0,
               arm="shy", look=-0.7)
        shore(d, t, sand_y=996)
        tu_at(124, 1098, 398, expr="ngac", hand_l=(-0.32, 0.44),
              hand_r=(0.42, 0.78), look=0.85)
        bap_at(282, 1108, 430, expr="tit", hand_l=(-0.36, 0.58),
               hand_r=(0.40, 0.52), look=0.7)
        st.cake_box(414, 1064, 168)
        drop = seg(u, 0.30, 0.62, "in")
        bounce = abs(math.sin(clamp((u - 0.62) / 0.38) * math.pi * 2)) * 34 \
            if u > 0.62 else 0
        cy = lerp(560, 1052, drop) - bounce
        st.coconut(528, cy, r=46, cracked=1 if u > 0.62 else 0)
        if u > 0.60:
            splash(d, 528, 1106, t, scale=0.7, n=7, col=(255, 240, 196))
            st.bubble(430, 430, "QUÀ ĐÁP LỄ!", t, col=(214, 250, 220),
                      tail=(60, 60), fsize=40, pop=seg(u, 0.62, 0.82, "back"))
        cam = (366, 722, lerp(1.0, 1.06, u))

    elif n == 12:
        # Tu gio guong, dao soi minh mat bien
        island(d, 462, 896, 512, t, expr="tit", hair="smooth", run=0.0,
               arm="shy", look=-0.45)
        shore(d, t, sand_y=1032)
        tu_at(148, 1108, 446, expr="cuoi", hand_l=(-0.34, 0.50),
              hand_r=(0.44, 0.92), look=0.85)
        st.mirror(316, 742, wdt=158, t=t)
        # phan chieu tan dua muot tren mat nuoc mep bo
        for i in range(3):
            rr = 70 + i * 44 + math.sin(t * 3 + i) * 8
            d.ellipse([D(560 - rr), D(1062 - rr * 0.22), D(560 + rr),
                       D(1062 + rr * 0.22)], outline=(255, 255, 255, 190 - i * 44),
                      width=max(2, int(4.4 * S)))
        _fronds(d, 560, 1078, 118, t, 0.05, 9)
        st.sparkles(462, 470, t, n=8, rad=164)
        st.bubble(300, 356, "ĐẸP TRAI NHẤT BIỂN!", t, col=(255, 240, 205),
                  tail=(40, 60), fsize=37, pop=seg(u, 0.12, 0.36, "back"))
        cam = (370, 720, lerp(1.06, 1.0, u))

    elif n == 13:
        # Dao xoay nguoi dua ben toc roi kia lai
        turn = math.sin(clamp(u) * math.pi)          # 0->1->0 khi xoay
        isc = 508 - turn * 74
        island(d, 452, 916, isc, t, expr="ngac", hair="half", run=0.16,
               arm="down", look=-0.4, squash=1 - turn * 0.05)
        shore(d, t, sand_y=1026)
        na_at(140, 1106, 432, expr="ngac", hand_l=(-0.32, 0.44),
              hand_r=(0.48, 0.88), look=0.85)
        tu_at(632, 1098, 404, expr="ngac", hand_l=(-0.40, 0.78),
              hand_r=(0.36, 0.62), look=-0.7)
        st.question(452, 360, t, size=62, col=(13, 148, 138))
        st.bubble(360, 452, "BÊN KIA CÒN RỐI?", t, col=(214, 242, 255),
                  tail=(60, 44), fsize=38, pop=seg(u, 0.35, 0.6, "back"))
        cam = (368, 720, lerp(1.0, 1.07, u))

    elif n == 14:
        # Tet hai bim la dua, Bap cai hoa bien
        info = island(d, 362, 946, 484, t, expr="tit", hair="braid",
                      braid_k=seg(u, 0.06, 0.9, "io"), run=0.0,
                      arm="up", look=-0.3)
        shore(d, t, sand_y=1046)
        tu_at(112, 1108, 424, expr="tit", hand_l=(-0.30, 0.52),
              hand_r=(0.42, 0.98), look=0.8)
        na_at(636, 1102, 412, expr="tit", hand_l=(-0.44, 0.98),
              hand_r=(0.32, 0.52), look=-0.8)
        b = bap_at(362, 1152, 332, expr="cuoi", hand_l=(-0.40, 0.92),
                   hand_r=(0.40, 0.92), look=0.3)
        _flower(d, b["hand_l"][0] - 8, b["hand_l"][1] - 22, 26, (255, 150, 190))
        _flower(d, b["hand_r"][0] + 8, b["hand_r"][1] - 22, 26, (255, 190, 90))
        st.hearts(362, 540, t, n=6, rad=110)
        st.sparkles(362, 430, t, n=7, rad=170, col=(255, 150, 190))
        cam = (364, 724, lerp(1.05, 1.0, u))

    elif n == 15:
        # Bap tang them banh tren phien da, dao hai bim
        island(d, 486, 862, 458, t, expr="cuoi", hair="braid", run=0.0,
               arm="wave", look=-0.6)
        shore(d, t, sand_y=1006)
        bap_at(186, 1106, 438, expr="tit", hand_l=(-0.34, 0.54),
               hand_r=(0.44, 0.74), look=0.8)
        # phien da + banh + song tron quanh
        d.ellipse([D(322), D(1018), D(508), D(1112)], fill=ROCK,
                  outline=OUTLINE, width=max(1, int(4 * S)))
        d.ellipse([D(348), D(1028), D(482), D(1086)], fill=ROCK_L)
        st.cake(415, 1006, 122)
        for i in range(3):
            rr = 108 + i * 40 + math.sin(t * 3.2 + i * 1.4) * 9
            d.ellipse([D(415 - rr), D(1096 - rr * 0.20), D(415 + rr),
                       D(1096 + rr * 0.20)], outline=(255, 255, 255, 200 - i * 48),
                      width=max(2, int(4.6 * S)))
        st.hearts(486, 580, t, n=5, rad=96)
        st.bubble(300, 420, "ĐẢO XINH NHẤT BIỂN!", t, col=(255, 226, 238),
                  tail=(50, 60), fsize=37, pop=seg(u, 0.1, 0.34, "back"))
        cam = (368, 722, lerp(1.0, 1.06, u))

    elif n == 16:
        # So tay phuot: tat may truoc, chai toc sau
        f = ferry(d, 360, 1006, 700, t, smoke=0.0)
        na_at(104, 1110, 430, expr="cuoi", hand_l=(-0.32, 0.48),
              hand_r=(0.46, 0.80), look=0.8)
        st.notebook(332, 696, wdt=278, title="SỔ TAY PHƯỢT",
                    lines=["1. TẮT MÁY", "2. CHẢI TÓC", "3. ĐỪNG RỒ GA!"],
                    t=t, write_k=seg(u, 0.08, 0.85, "io"))
        nod = math.sin(t * 5.2) * 0.018
        tu_at(538, 1102, 400, expr="tit", hand_l=(-0.36, 0.72),
              hand_r=(0.34, 0.52), look=-0.7, squash=1 + nod)
        cap_at(648, 1088, 338, expr="cuoi", hand_l=(-0.40, 0.66),
               hand_r=(0.30, 0.50), look=-0.8)
        st.notebook(624, 884, wdt=130, lines=["MANG", "LƯỢC!"], t=t,
                    col=(255, 240, 205), write_k=seg(u, 0.3, 0.95, "io"))
        cam = (366, 726, lerp(1.04, 1.0, u))

    elif n == 17:
        # Pha roi dao, dao vay hai bim chao
        island(d, 548, 836, 428, t, expr="cuoi", hair="braid", run=0.0,
               arm="wave", look=-0.8)
        fx = lerp(258, 176, u)
        f = ferry(d, fx, 952, 512, t, smoke=0.65)
        wake(d, fx - 240, 972, t, length=210, flip=1)
        cap_at(fx + 92, f["deck_y"] + 14, 342, expr="cuoi",
               hand_l=(-0.40, 0.64), hand_r=wave_hand((0.40, 0.92)), look=0.85)
        st.notebook(fx - 28, f["deck_y"] - 196, wdt=132, lines=["MANG", "LƯỢC!"],
                    t=t, col=(255, 240, 205))
        st.notes(fx + 170, f["deck_y"] - 330, t, n=3)
        st.hearts(548, 540, t, n=5, rad=92)
        cam = (366, 718, lerp(1.0, 1.06, u))

    else:  # 18 ket tap nang chieu
        jump = abs(math.sin(t * 4.6)) * 0.035
        island(d, 586, 856, 424, t, expr="tit", hair="braid", run=0.22,
               arm="up", look=-0.7, squash=1 + jump)
        f = ferry(d, 208, 968, 536, t, smoke=0.5)
        wake(d, -30, 988, t, length=200, flip=1)
        tu_at(128, f["deck_y"] + 16, 330, expr="tit", hand_l=(-0.36, 0.66),
              hand_r=wave_hand((0.40, 0.96)), look=0.8)
        na_at(256, f["deck_y"] + 16, 316, expr="tit", hand_l=(-0.40, 0.88),
              hand_r=wave_hand((0.38, 0.92)), look=0.7)
        b = bap_at(374, f["deck_y"] + 18, 300, expr="cuoi",
                   hand_l=(-0.36, 0.62), hand_r=(0.36, 0.62), look=0.6)
        st.cake_box(374, f["deck_y"] - 138, 124)
        st.notes(250, 430, t, n=3, col=(255, 176, 84))
        st.hearts(586, 540, t, n=6, rad=104)
        cam = (366, 720, lerp(1.05, 1.0, u))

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
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE21 • Đảo chạy trốn khách du lịch — bản chờ giọng TTS"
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
    if t > 156.4:
        k = clamp((t - 156.4) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE21"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Gặp đảo nhát: tắt máy trước, chải tóc sau!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- am thanh
SR = 48000
ASSETS = {
    "nhac": "assets/nhac/NHAC-021_nhac-nen-go-roi-thong-minh-ben-pha-ra-dao-xe21.wav",
    "mo": "assets/nhac-chuyen/NCH-011_nhac-chuyen-mo-dau-logo-mu-xe-luoc-chai-tan-dua-xe21.wav",
    "sfx81": "assets/sfx/SFX-081_sfx-tieng-mo-man-chuyen-la-luoc-chai-tan-dua-xe21.wav",
    "sfx82": "assets/sfx/SFX-082_sfx-tieng-luat-kich-hoat-luoc-chai-tan-dua-xe21.wav",
    "sfx83": "assets/sfx/SFX-083_sfx-tieng-rac-roi-leo-thang-luoc-chai-tan-dua-xe21.wav",
    "sfx84": "assets/sfx/SFX-084_sfx-tieng-chot-hai-luoc-chai-tan-dua-xe21.wav",
}


def _read_wav(rel):
    with wave.open(os.path.join(ROOT, rel), "rb") as wf:
        sr, ch, sw, nf = (wf.getframerate(), wf.getnchannels(),
                          wf.getsampwidth(), wf.getnframes())
        raw = wf.readframes(nf)
    assert sr == SR and sw == 2, (rel, sr, sw)
    sig = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 1:
        sig = np.stack([sig, sig], axis=1)
    else:
        sig = sig.reshape(-1, ch)[:, :2]
    return sig


def _movavg(sig, k):
    """Trung binh truot bang cumsum (nhanh hon convolve truc tiep)."""
    if k <= 1:
        return sig
    csum = np.concatenate([[0.0], np.cumsum(sig)])
    idx = np.arange(len(sig))
    lo = np.maximum(0, idx - k + 1)
    return (csum[idx + 1] - csum[lo]) / (idx + 1 - lo)


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(21)

    def add(sig, t0, gain=1.0):
        if sig.ndim == 1:
            sig = np.stack([sig, sig * 0.985], axis=1)
        i0 = int(t0 * SR)
        i1 = min(n, i0 + len(sig))
        if i1 > i0 and i0 < n:
            mix[max(0, i0):i1] += sig[:i1 - max(0, i0)] * gain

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

    def noise(dur, gain=0.25, lp=40, decay=None, sweep=None, attack=0.02):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if sweep:
            csum = np.concatenate([[0.0], np.cumsum(sig)])
            ks = np.maximum(1, np.linspace(sweep[0], sweep[1], length).astype(int))
            idx = np.arange(length)
            lo = np.maximum(0, idx - ks)
            sig = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * np.sqrt(ks)
        elif lp > 1:
            sig = _movavg(sig, lp) * math.sqrt(lp)
        return sig * env(length, attack, decay) * gain

    def engine(t0, dur, f0, f1, gain=0.24):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.16 * np.sin(4 * ph)
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += _movavg(rng.standard_normal(length), 24) * 0.30
        add(sig * env(length, 0.04) * gain, t0)

    def horn(t0, gain=0.26, dur=0.85):
        """Coi pha tram hai not."""
        for f in (164.8, 220.0, 329.6):
            add(tone(f, f * 0.985, dur, gain * (0.9 if f < 300 else 0.4), "saw"), t0)
        add(noise(dur, gain * 0.16, lp=30), t0)

    def honk(t0, gain=0.20, count=2):
        for i in range(count):
            add(tone(740, 720, 0.15, gain, "square"), t0 + i * 0.21)
            add(tone(925, 905, 0.15, gain * 0.55, "square"), t0 + i * 0.21)

    def boing(t0, gain=0.30, up=True):
        add(tone(160, 540, 0.34, gain, "sine", decay=0.16) if up
            else tone(430, 130, 0.30, gain, "sine", decay=0.13), t0)

    def thump(t0, gain=0.36, freq=82):
        add(tone(freq, freq * 0.55, 0.16, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.32, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.15, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.14):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def splash_sfx(t0, gain=0.22, dur=0.55):
        add(noise(dur, gain, sweep=(6, 70), decay=dur * 0.75, attack=0.008), t0)
        thump(t0, gain * 0.9, 74)

    def rock_steps(t0, dur, gain=0.26, rate=2.2):
        steps = int(dur * rate)
        for i in range(steps):
            tt = t0 + i / rate
            thump(tt, gain * (0.8 + 0.3 * math.sin(i * 2.1)), 62)
            splash_sfx(tt + 0.03, gain * 0.55, 0.42)

    def chirp(t0, gain=0.15, count=3):
        for i in range(count):
            add(tone(2300 + i * 240, 3400, 0.12, gain, "sine", decay=0.07), t0 + i * 0.19)
            add(tone(4600, 6200, 0.09, gain * 0.32, "sine", decay=0.05), t0 + i * 0.19)

    def rustle(t0, dur=1.4, gain=0.13):
        """La dua xao xac / luoc chai."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = _movavg(rng.standard_normal(length), 5)
        sig *= 0.45 + 0.55 * np.abs(np.sin(2 * np.pi * 0.85 * tt))
        add(sig * env(length, 0.08) * gain, t0)

    def stomach(t0):
        for i in range(3):
            add(tone(96 - i * 12, 58, 0.34, 0.30, "sine", decay=0.16), t0 + i * 0.42)
            add(noise(0.22, 0.10, lp=36, decay=0.10), t0 + i * 0.42)

    def clipper(t0, dur=1.5, gain=0.10):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 118 + 14 * np.sin(2 * np.pi * 9 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sign(np.sin(ph)) * 0.55 + 0.35 * np.sin(2 * ph)
        sig += _movavg(rng.standard_normal(length), 3) * 0.5
        add(sig * env(length, 0.03) * gain, t0)

    # ---------- nhac nen san co NHAC-021 (lap crossfade 2s) + mo dau NCH-011
    music = _read_wav(ASSETS["nhac"])
    xf = int(2.0 * SR)
    looped = np.zeros((n, 2))
    pos = 0
    first = True
    while pos < n:
        segm = music if first else music[xf:]
        take = min(len(segm), n - pos)
        if first:
            looped[pos:pos + take] += segm[:take]
        else:
            fade_in = np.linspace(0, 1, min(xf, take))[:, None]
            looped[pos:pos + min(xf, take)] *= (1 - fade_in)
            looped[pos:pos + take] += segm[:take] * np.concatenate(
                [fade_in, np.ones((max(0, take - xf), 1))])[:take]
        pos += take - (0 if first else 0)
        if take < len(segm):
            break
        pos -= xf
        first = False
        if pos >= n:
            break
    # ha nhac o doan tat may im lang (39-58s) va nang lai khi chai toc
    tt_all = np.arange(n) / SR
    duck = np.ones(n)
    for (a, b, g) in [(39, 49, 0.45), (49, 58, 0.62)]:
        m = (tt_all >= a) & (tt_all < b)
        duck[m] = g
    duck = _movavg(duck, int(0.7 * SR))
    looped *= (0.34 * duck)[:, None]
    mix += looped
    add(_read_wav(ASSETS["mo"]), 0.0, 0.55)
    add(_read_wav(ASSETS["sfx81"]), 0.35, 0.55)
    add(_read_wav(ASSETS["sfx83"]), 19.6, 0.55)
    add(_read_wav(ASSETS["sfx82"]), 57.6, 0.55)
    add(_read_wav(ASSETS["sfx84"]), 151.6, 0.6)
    add(_read_wav(ASSETS["sfx82"]), 114.6, 0.45)

    # ---------- song bien nen suot tap
    sea_len = n
    sea = _movavg(rng.standard_normal(sea_len), 90)
    sea *= math.sqrt(90)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * tt_all / 7.3) * np.sin(2 * np.pi * tt_all / 11.7 + 1.3)
    add(sea * swell * 0.085, 0.0)

    # ---------- SFX theo canh
    rock_steps(0.25, 2.6, 0.30, rate=2.4)                    # 1 dao chay
    boing(1.2, 0.22)
    horn(3.3, 0.24, 0.9)                                     # 2 coi pha
    clipper(6.2, 1.7, 0.085)                                 # tong do trong tuong tuong
    rustle(8.6, 2.0, 0.11)
    rock_steps(11.2, 8.4, 0.27, rate=2.9)                    # 3 rượt duoi
    arp(13.0, [523, 659, 784], 0.14, 0.11)
    engine(20.2, 9.4, 52, 86, 0.26)                          # 4 may pha
    rock_steps(20.4, 9.2, 0.25, rate=2.7)
    horn(24.5, 0.18, 0.7)
    stomach(31.0)                                            # 5 bung Bap
    stomach(34.6)
    splash_sfx(36.5, 0.16, 0.7)
    engine(39.2, 3.4, 84, 40, 0.24)                          # 6 may tat dan
    for i in range(4):
        thump(42.6 + i * 0.55, 0.16 - i * 0.03, 58)
    ting(46.5, 0.12, 1318)
    rustle(49.4, 7.8, 0.13)                                  # 7 la roi xao xac
    boing(53.5, 0.18, up=False)
    rustle(58.4, 9.2, 0.15)                                  # 8 chai toc
    arp(61.0, [659, 784, 988], 0.2, 0.10)
    arp(65.5, [784, 988, 1175], 0.2, 0.10)
    horn(68.4, 0.20, 0.8)                                    # 9 cap dao
    engine(69.4, 3.2, 56, 92, 0.20)
    splash_sfx(73.5, 0.20, 0.8)
    chirp(77.5, 0.16, 4)                                     # 10 chim hot
    rustle(79.0, 5.5, 0.11)
    chirp(83.5, 0.13, 3)
    thump(92.6, 0.42, 68)                                    # 11 dua roi bop
    boing(93.0, 0.24)
    ting(94.2, 0.13, 1760)
    arp(96.6, [523, 659, 784, 1046], 0.16, 0.12)             # 12 soi guong
    splash_sfx(100.5, 0.15, 0.7)
    rock_steps(106.4, 8.2, 0.24, rate=1.35)                  # 13 dao xoay cham
    rustle(109.0, 4.5, 0.12)
    rustle(115.4, 9.0, 0.14)                                 # 14 tet bim
    arp(118.5, [659, 784, 988, 1175], 0.18, 0.11)
    ting(122.5, 0.13, 2093)
    splash_sfx(127.0, 0.16, 0.8)                             # 15 song dua banh
    splash_sfx(130.5, 0.14, 0.8)
    arp(132.0, [784, 988, 1175], 0.16, 0.11)
    for i in range(9):                                       # 16 but ghi sot soat
        add(noise(0.32, 0.075, lp=4, decay=0.2), 134.6 + i * 0.92)
    ting(141.5, 0.11, 1568)
    horn(143.4, 0.26, 1.0)                                   # 17 coi chao
    engine(144.6, 7.2, 54, 88, 0.22)
    rustle(147.0, 4.0, 0.10)
    honk(152.6, 0.22, count=2)                               # 18 coi bip ket
    engine(153.2, 5.6, 62, 96, 0.20)
    chirp(154.5, 0.14, 3)
    arp(155.8, [659, 784, 988, 784], 0.16, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.6, 0.12, "pluck", decay=1.1), 157.2)

    fade = int(0.25 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    mix *= 0.94 / max(1e-6, np.abs(mix).max())
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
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
    st = Stage(bg_base("day"))
    d = st.d
    clouds(d, 3.0)
    waves(d, 3.0, y0=620, y1=1230, n=14, alpha=140)
    island(d, 438, 918, 528, 3.0, expr="lo", hair="braid", run=0.85,
           arm="down", look=-0.9)
    pier(d, 3.0, deck_y=1046, sign=False)
    st.tu(156, 1168, 486, expr="ngac", hand_l=(-0.34, 0.44),
          hand_r=(0.46, 0.94), look=0.9, blink=0.0, scarf=0.4)
    st.person("na", 612, 1158, 408, expr="ngac", hand_l=(-0.42, 0.72),
              hand_r=(0.36, 0.88), look=-0.7)
    st.comb(398, 606, length=188, angle=-22, t=3.0)
    st.sparkles(452, 470, 1.3, n=8, rad=150)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 100)
    for i, (txt, col) in enumerate((("ĐẢO CHẠY", (255, 214, 64)),
                                    ("TRỐN KHÁCH", (255, 255, 255)),
                                    ("DU LỊCH!", (110, 230, 150)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE21", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Sợ tông đơ nên nhấc chân chạy!"
    while d.textlength(txt, font=f3) > 920:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([1080 - tw - 76, 1718, 1044, 1806], radius=30,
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
            [1.6, 7, 15, 25, 34, 44, 53, 63, 72, 82, 91, 101, 110, 120,
             129, 138, 147, 156]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
