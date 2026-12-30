"""Render trọn tập XE06 "Khách thuê xe là một cái bóng" (164s, 20 cảnh
theo kich-ban/XE06.json) — PIL CPU, tái dùng tu.py (Tú+mũ+xe) và chars.py (Na/Bắp).

Vẽ 540x960 @15fps (khung duy nhất), scale 1080x1920 @30fps khi ghép.
Nhân vật Tú/Na/Bắp + khách bóng (silhouette mắt trắng) + bóng xe + gà trống
+ dãy ô nối đường tối, camera zoom/pan thật, phụ đề đốt + SRT riêng.
Âm thanh: nhạc + SFX synth (numpy). GIỌNG THOẠI: HOLD chờ TTS tiếng Việt
(không có TTS Việt local trên máy — kiểm 30/12/2026).
CLI: stills | segment <t0> <t1> <out.mp4> | audio <out.wav> | thumb <out.jpg> | srt <out.srt>
"""
import json
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu import draw_tu, draw_scooter, paste_rotated, Ctx, OUTLINE
from chars import draw_person
from render_xe01 import clamp, lerp, ease, seg, track

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # hệ số vẽ: thiết kế 720x1280 -> 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE06.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Khách bóng": (110, 225, 210)}
SHADOW_COL = (24, 28, 50, 255)
SHADOW_RIM = (96, 120, 175, 255)


def D(v):
    return v * S



def rr_safe(draw, box, radius=0, fill=None, outline=None, width=1):
    """rounded_rectangle với radius kẹp an toàn (PIL lỗi khi radius sát nửa hộp)."""
    w = abs(box[2] - box[0]); h = abs(box[3] - box[1])
    rad = max(0.0, min(radius, w / 2 - 1, h / 2 - 1))
    draw.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)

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


def tu_sprite(h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, scarf=0.0):
    key = ("tu", int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(scarf, 0.25))
    return cached(key, lambda: draw_tu(int(h * S), expr=expr, cap="on",
                                       hand_l=hand_l, hand_r=hand_r, blink=blink,
                                       look_dx=look, leg_swing=leg,
                                       squash=squash, scarf_wave=scarf))


def person_sprite(kind, h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, wig=0.0):
    key = (kind, int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(wig, 0.25))
    return cached(key, lambda: draw_person(kind, int(h * S), expr=expr, hand_l=hand_l,
                                           hand_r=hand_r, blink=blink, look_dx=look,
                                           leg_swing=leg, squash=squash, hair_wiggle=wig))


def scooter_sprite(length, wheel, flip, squash=1.0):
    key = ("sc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip, r2(squash, 0.02))
    return cached(key, lambda: draw_scooter(max(30, int(length * S)), wheel_angle=wheel,
                                            flip=flip, squash=squash))


def _silhouette(img, col, rim_col=None, rim_px=5):
    """Đổi sprite thành bóng đen (giữ alpha), viền sáng tuỳ chọn."""
    alpha = img.split()[3]
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    if rim_col is not None:
        rim_a = alpha.filter(ImageFilter.MaxFilter(rim_px))
        rim = Image.new("RGBA", img.size, rim_col)
        rim.putalpha(rim_a)
        out.alpha_composite(rim)
    body = Image.new("RGBA", img.size, col)
    body.putalpha(alpha)
    out.alpha_composite(body)
    return out


def shadow_scooter_sprite(length, wheel, flip, alpha=238):
    key = ("shsc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip, int(alpha))
    def make():
        img, anchor = draw_scooter(max(30, int(length * S)), wheel_angle=wheel, flip=flip)
        out = _silhouette(img, (22, 26, 48, 255), (80, 220, 205, 150), 7)
        # trục bánh trắng + nan quay cho thấy bánh đang lăn
        d = ImageDraw.Draw(out)
        L = length * S
        for wx in (0.26 * L, 0.92 * L):
            x = out.width - wx if flip else wx
            y = 0.737 * L
            r = 0.055 * L
            a = wheel * (1 if not flip else -1)
            d.line([(x - math.cos(a) * r * 1.7, y - math.sin(a) * r * 1.7),
                    (x + math.cos(a) * r * 1.7, y + math.sin(a) * r * 1.7)],
                   fill=(200, 235, 240, 230), width=max(2, int(0.02 * L)))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 248, 250, 255))
        if alpha < 255:
            a_ch = out.split()[3].point(lambda v: int(v * alpha / 255))
            out.putalpha(a_ch)
        return out, anchor
    return cached(key, make)


# ---------------------------------------------------------------- khách bóng
def draw_shadow_person(height, expr="cuoi", hand_l=None, hand_r=None, blink=0.0,
                       crouch=0.0, alpha=255, flip=False, leg_swing=0.0):
    """Khách bóng đứng: silhouette đen, mũ quả dưa, mắt/miệng trắng.
    Hệ toạ độ như chars: y 0 đất -> 1 đỉnh đầu."""
    Hh = height
    Wd = int(Hh * 1.36)
    CH = int(Hh * 1.30)
    img = Image.new("RGBA", (Wd * 2, CH * 2), (0, 0, 0, 0))
    c = Ctx(img, Wd, (CH - 0.03 * Hh) * 2, Hh * 2)
    col = SHADOW_COL
    hl = hand_l if hand_l is not None else (-0.30, 0.345)
    hr = hand_r if hand_r is not None else (0.30, 0.345)
    drop = crouch * 0.16          # co ro: thân+đầu hạ xuống

    def arm(shoulder, hand, elbow_out):
        if hand[1] > 0.85:
            elbow = (shoulder[0] + (0.21 if elbow_out > 0 else -0.21), 0.60 - drop)
        else:
            elbow = ((shoulder[0] + hand[0]) / 2 + elbow_out,
                     (shoulder[1] + hand[1]) / 2 - 0.035)
        c.limb([shoulder, elbow], col, 0.105)
        c.limb([elbow, hand], col, 0.09)
        c.ellipse(hand[0] - 0.045, hand[1] - 0.05, hand[0] + 0.045, hand[1] + 0.045, col)

    sh_l, sh_r = (-0.19, 0.545 - drop), (0.19, 0.545 - drop)
    arm(sh_l, hl, -0.075)
    sw = leg_swing
    for sgn in (-1, 1):
        hip = (sgn * 0.105, 0.35 - drop * 0.6)
        knee = (sgn * (0.115 + crouch * 0.05) + sw * 0.05 * sgn, 0.20)
        ankle = (sgn * 0.12 + sw * 0.09 * sgn, 0.075)
        c.limb([hip, knee, ankle], col, 0.135)
        c.rrect(ankle[0] - 0.075, 0.012, ankle[0] + 0.095, 0.085, 0.032, col)
    tw = 0.20
    c.rrect(-tw - 0.015, 0.325 - drop * 0.6, tw + 0.015, 0.605 - drop, 0.07, col)
    # nơ cổ trắng nhỏ cho dễ nhận diện
    c.poly([(-0.055, 0.575 - drop), (0.0, 0.545 - drop), (-0.055, 0.515 - drop)],
           (240, 248, 250, 255), outline=False)
    c.poly([(0.055, 0.575 - drop), (0.0, 0.545 - drop), (0.055, 0.515 - drop)],
           (240, 248, 250, 255), outline=False)
    # đầu
    hw = 0.26
    top = 1.0 - drop
    c.rrect(-hw, 0.605 - drop, hw, top, 0.16, col)
    # mũ quả dưa
    c.ellipse(-hw - 0.07, top - 0.045, hw + 0.07, top + 0.035, col)
    c.rrect(-0.17, top - 0.01, 0.17, top + 0.13, 0.06, col)
    c.rrect(-0.17, top - 0.01, 0.17, top + 0.045, 0.02, (80, 220, 205, 255), outline=False)
    # mắt trắng
    ey = 0.815 - drop
    for ex in (-0.105, 0.105):
        if expr == "tit" or blink > 0.5:
            c.arc(ex - 0.05, ey - 0.04, ex + 0.05, ey + 0.045, 200, 340,
                  (255, 255, 255, 255), 0.02)
        else:
            r = 0.058 if expr == "ngac" else 0.046
            c.ellipse(ex - r * 0.82, ey - r, ex + r * 0.82, ey + r, (255, 255, 255, 255),
                      outline=False)
            c.ellipse(ex - r * 0.34, ey - r * 0.34, ex + r * 0.34, ey + r * 0.34,
                      (24, 28, 50, 255), outline=False)
    # miệng trắng
    my = 0.685 - drop
    if expr == "ngac":
        c.ellipse(-0.038, my - 0.045, 0.038, my + 0.035, (255, 255, 255, 255), outline=False)
    elif expr == "lo":
        pts = [(-0.045 + i * 0.015, my + (0.012 if i % 2 else -0.012)) for i in range(7)]
        c.line(pts, (255, 255, 255, 255), 0.02)
    elif expr == "tit":
        c.arc(-0.075, my - 0.045, 0.075, my + 0.05, 15, 165, (255, 255, 255, 255), 0.022)
    else:
        c.arc(-0.08, my - 0.02, 0.08, my + 0.075, 15, 165, (255, 255, 255, 255), 0.024)
    arm(sh_r, hr, 0.075)

    out = img.resize((Wd, CH), Image.LANCZOS)
    if alpha < 255:
        out.putalpha(out.split()[3].point(lambda v: int(v * alpha / 255)))
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    def anchor(u, v):
        return (int(Wd / 2 + (u if not flip else -u) * Hh), int(CH - 0.03 * Hh - v * Hh))
    return out, {"ground": anchor(0, 0), "head_top": anchor(0, 1.0 - drop),
                 "hand_l": anchor(hl[0], hl[1]), "hand_r": anchor(hr[0], hr[1])}


def draw_shadow_rider(height, expr="cuoi", blink=0.0, alpha=255, flip=False,
                      wave=0.0, crouch=0.0):
    """Khách bóng ngồi lái (nhìn ngang, hướng phải). height = cao tới đỉnh đầu
    khi ngồi tính từ mặt đất. Anchor ground = điểm dưới yên."""
    Hh = height
    Wd = int(Hh * 1.15)
    CH = int(Hh * 1.22)
    img = Image.new("RGBA", (Wd * 2, CH * 2), (0, 0, 0, 0))
    c = Ctx(img, Wd * 0.72, (CH - 0.03 * Hh) * 2, Hh * 2)
    col = SHADOW_COL
    drop = crouch * 0.10
    lean = 0.06
    # chân gập để sàn xe
    c.limb([(-0.05, 0.40 - drop), (0.16, 0.30 - drop), (0.20, 0.10)], col, 0.13)
    c.rrect(0.13, 0.03, 0.30, 0.10, 0.03, col)
    # thân ngả trước
    c.poly([(-0.20, 0.36 - drop), (0.02 + lean, 0.72 - drop), (0.20 + lean, 0.68 - drop),
            (0.10, 0.34 - drop)], col)
    c.ellipse(-0.22, 0.30 - drop, 0.12, 0.50 - drop, col)      # mông trên yên
    # tay lái (hoặc vẫy)
    shoulder = (0.13 + lean, 0.66 - drop)
    if wave > 0:
        hand = (0.34, 0.98 + math.sin(wave) * 0.04)
        c.limb([shoulder, (0.30, 0.80), hand], col, 0.09)
        c.ellipse(hand[0] - 0.045, hand[1] - 0.05, hand[0] + 0.045, hand[1] + 0.045, col)
    else:
        c.limb([shoulder, (0.30, 0.52 - drop), (0.44, 0.50 - drop)], col, 0.09)
        c.ellipse(0.40, 0.455 - drop, 0.49, 0.545 - drop, col)
    # đầu + mũ
    hx, hy = 0.10 + lean, 0.86 - drop
    c.rrect(hx - 0.20, hy - 0.20, hx + 0.20, hy + 0.14, 0.13, col)
    c.ellipse(hx - 0.26, hy + 0.10, hx + 0.26, hy + 0.17, col)
    c.rrect(hx - 0.13, hy + 0.13, hx + 0.13, hy + 0.24, 0.05, col)
    c.rrect(hx - 0.13, hy + 0.13, hx + 0.13, hy + 0.175, 0.02, (80, 220, 205, 255),
            outline=False)
    # mắt nhìn trước + miệng
    ey = hy - 0.01
    if blink > 0.5 or expr == "tit":
        c.arc(hx + 0.03, ey - 0.04, hx + 0.13, ey + 0.04, 200, 340,
              (255, 255, 255, 255), 0.02)
    else:
        r = 0.055 if expr == "ngac" else 0.045
        c.ellipse(hx + 0.08 - r * 0.82, ey - r, hx + 0.08 + r * 0.82, ey + r,
                  (255, 255, 255, 255), outline=False)
        c.ellipse(hx + 0.095 - r * 0.34, ey - r * 0.34, hx + 0.095 + r * 0.34,
                  ey + r * 0.34, (24, 28, 50, 255), outline=False)
    my = hy - 0.13
    if expr == "ngac":
        c.ellipse(hx + 0.045, my - 0.04, hx + 0.115, my + 0.03, (255, 255, 255, 255),
                  outline=False)
    elif expr == "lo":
        pts = [(hx + 0.02 + i * 0.015, my + (0.012 if i % 2 else -0.012)) for i in range(6)]
        c.line(pts, (255, 255, 255, 255), 0.02)
    else:
        c.arc(hx + 0.01, my - 0.015, hx + 0.14, my + 0.065, 15, 165,
              (255, 255, 255, 255), 0.024)
    out = img.resize((Wd, CH), Image.LANCZOS)
    if alpha < 255:
        out.putalpha(out.split()[3].point(lambda v: int(v * alpha / 255)))
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    gx = Wd * 0.36 if not flip else Wd * 0.64
    return out, {"ground": (int(gx), int(CH - 0.03 * Hh)),
                 "head_top": (int(gx + (0.10 if not flip else -0.10) * Hh),
                              int(CH - 0.03 * Hh - (1.0 - drop) * Hh))}


def shadow_person_sprite(h, expr, hand_l, hand_r, blink, crouch=0.0, alpha=255,
                         flip=False, leg=0.0):
    key = ("shp", int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(crouch, 0.05), int(alpha / 16), flip, r2(leg, 0.05))
    return cached(key, lambda: draw_shadow_person(
        int(h * S), expr=expr, hand_l=hand_l, hand_r=hand_r, blink=blink,
        crouch=crouch, alpha=alpha, flip=flip, leg_swing=leg))


def shadow_rider_sprite(h, expr, blink, alpha=255, flip=False, wave=0.0, crouch=0.0):
    key = ("shr", int(h), expr, blink, int(alpha / 16), flip,
           round(wave, 1) if wave else 0, r2(crouch, 0.05))
    return cached(key, lambda: draw_shadow_rider(
        int(h * S), expr=expr, blink=blink, alpha=alpha, flip=flip,
        wave=wave, crouch=crouch))


# ---------------------------------------------------------------- gà trống
def draw_rooster(height, phase=0.0, peck=0.0, puff=0.0, crow=0.0, flip=False):
    """Gà trống nhìn ngang hướng phải. height = cao tới mào. Anchor ground."""
    Hh = height
    Wd = int(Hh * 1.55)
    CH = int(Hh * 1.12)
    img = Image.new("RGBA", (Wd * 2, CH * 2), (0, 0, 0, 0))
    c = Ctx(img, Wd * 0.86, (CH - 0.02 * Hh) * 2, Hh * 2)
    step = math.sin(phase)
    # đuôi cong nhiều màu
    for i, (dx, dy, col) in enumerate([
            (-0.52, 0.98, (13, 148, 138, 255)), (-0.60, 0.86, (32, 116, 214, 255)),
            (-0.58, 0.72, (84, 184, 96, 255)), (-0.48, 0.62, (150, 110, 230, 255))]):
        sway = math.sin(phase * 0.7 + i) * 0.02
        c.line([(-0.18, 0.52), (dx * 0.72, (0.52 + dy) / 2 + 0.10),
                (dx + sway, dy)], col, 0.085)
    # chân bước
    for sgn, ph in ((1, step), (-1, -step)):
        hip = (sgn * 0.05, 0.34)
        foot = (sgn * 0.05 + ph * 0.11, 0.02 + max(0.0, ph) * 0.05)
        knee = ((hip[0] + foot[0]) / 2 + 0.03, 0.18)
        c.limb([hip, knee, foot], (245, 166, 35, 255), 0.045)
        for toe in (-0.055, 0.0, 0.06):
            c.line([foot, (foot[0] + 0.07, foot[1] + toe * 0.35)],
                   (245, 166, 35, 255), 0.03)
    # thân ưỡn ngực khi puff
    bw = 0.30 + puff * 0.05
    c.ellipse(-bw - 0.10, 0.28, bw + 0.06, 0.72 + puff * 0.05, (255, 244, 224, 255))
    c.ellipse(-bw - 0.10, 0.28, bw * 0.4, 0.62, (255, 205, 120, 255), outline=False)
    # cánh
    flap = math.sin(phase * 1.3) * 0.03
    c.poly([(-0.24, 0.62), (0.10, 0.66), (0.16, 0.40 + flap), (-0.10, 0.34),
            (-0.26, 0.46)], (232, 120, 50, 255))
    c.line([(-0.18, 0.56), (0.06, 0.44 + flap)], (196, 84, 36, 255), 0.03)
    c.line([(-0.14, 0.48), (0.08, 0.38 + flap)], (196, 84, 36, 255), 0.03)
    # cổ + đầu (peck: cúi xuống; crow: ngẩng lên)
    hx = 0.34 + peck * 0.10 - crow * 0.05
    hy = 0.84 - peck * 0.34 + crow * 0.07
    c.limb([(0.20, 0.58), (hx - 0.04, hy - 0.10)], (255, 170, 60, 255), 0.17)
    c.ellipse(hx - 0.13, hy - 0.13, hx + 0.13, hy + 0.13, (255, 244, 224, 255))
    # mào đỏ rung
    wig = math.sin(phase * 2.2) * 0.012
    for dx, r in ((-0.07, 0.055), (0.0, 0.07), (0.07, 0.055)):
        c.ellipse(hx + dx - r + wig, hy + 0.10, hx + dx + r + wig, hy + 0.10 + r * 1.7,
                  (232, 64, 64, 255))
    # mỏ (há khi gáy)
    open_k = crow * 0.07
    c.poly([(hx + 0.10, hy + 0.03), (hx + 0.30, hy - 0.01 + open_k * 0.4),
            (hx + 0.10, hy - 0.03)], (245, 166, 35, 255))
    c.poly([(hx + 0.10, hy - 0.04), (hx + 0.26, hy - 0.06 - open_k),
            (hx + 0.10, hy - 0.09)], (232, 140, 30, 255))
    # yếm đỏ
    c.ellipse(hx + 0.02, hy - 0.24, hx + 0.12, hy - 0.10, (232, 64, 64, 255))
    # mắt
    c.ellipse(hx - 0.015, hy + 0.005, hx + 0.065, hy + 0.085, (255, 255, 255, 255))
    c.ellipse(hx + 0.012, hy + 0.028, hx + 0.048, hy + 0.064, (30, 32, 42, 255),
              outline=False)
    out = img.resize((Wd, CH), Image.LANCZOS)
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    gx = Wd * 0.43 if not flip else Wd * 0.57
    return out, {"ground": (int(gx), int(CH - 0.02 * Hh)),
                 "head": (int(gx + (hx if not flip else -hx) * Hh),
                          int(CH - 0.02 * Hh - hy * Hh))}


def rooster_sprite(h, phase, peck=0.0, puff=0.0, crow=0.0, flip=False):
    key = ("ro", int(h), round(phase % (2 * math.pi), 1), r2(peck, 0.05),
           r2(puff, 0.05), r2(crow, 0.05), flip)
    return cached(key, lambda: draw_rooster(int(h * S), phase=phase, peck=peck,
                                            puff=puff, crow=crow, flip=flip))


# ---------------------------------------------------------------- ô che nắng
def draw_umbrella(width, color, open_k=1.0):
    """Ô che nắng: width = bề ngang tán khi bung hết. Anchor ground = chân cán."""
    Wd = int(width * 1.24)
    CH = int(width * 1.18)
    img = Image.new("RGBA", (Wd * 2, CH * 2), (0, 0, 0, 0))
    c = Ctx(img, Wd, (CH - 0.02 * width) * 2, width * 2)
    ok = clamp(open_k, 0.06, 1.0)
    half = 0.5 * ok
    top = 1.02
    rim = top - 0.30 * ok - 0.10 * (1 - ok)
    # cán
    c.limb([(0, 0.02), (0, top - 0.06)], (120, 78, 52, 255), 0.035)
    c.arc(-0.055, -0.02, 0.055, 0.09, 90, 300, (120, 78, 52, 255), 0.03)
    # tán vòm múi xen màu (mặt trên cong, mép dưới lượn sóng)
    def arc_y(x):
        return top - (top - rim) * (abs(x) / max(half, 1e-6)) ** 1.6
    n = 6
    for i in range(n):
        x0 = -half + 2 * half * i / n
        x1 = -half + 2 * half * (i + 1) / n
        xm = (x0 + x1) / 2
        col = color if i % 2 == 0 else (255, 255, 255, 255)
        c.poly([(x0, arc_y(x0)), (xm, arc_y(xm)), (x1, arc_y(x1)),
                (x1, rim + 0.015), (xm, rim - 0.035), (x0, rim + 0.015)], col)
    # gân ô
    for i in range(n + 1):
        x = -half + 2 * half * i / n
        c.line([(0, top - 0.02), (x, arc_y(x))], OUTLINE, 0.012)
    # viền tán lượn sóng
    pts = []
    for i in range(25):
        x = -half + 2 * half * i / 24
        y = top - (top - rim) * (abs(x) / max(half, 1e-6)) ** 1.6
        y -= 0.02 * abs(math.sin(i * math.pi / 4))
        pts.append((x, y))
    c.line(pts, OUTLINE, 0.016)
    c.ellipse(-0.03, top - 0.01, 0.03, top + 0.07, (232, 64, 64, 255))
    out = img.resize((Wd, CH), Image.LANCZOS)
    return out, {"ground": (Wd // 2, int(CH - 0.02 * width))}


def umbrella_sprite(w, color, open_k):
    key = ("um", int(w / 4) * 4, color, r2(open_k, 0.04))
    return cached(key, lambda: draw_umbrella(int(w * S), color, open_k))


def soft_patch(w, h, col):
    """Mảng tối/nắng mềm (ellipse mờ viền), kích thước thiết kế."""
    key = ("patch", int(w / 8) * 8, int(h / 8) * 8, col)
    def make():
        pw, ph = max(8, int(w * S)), max(8, int(h * S))
        img = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        m = min(pw, ph) * 0.16
        d.ellipse([m, m, pw - m, ph - m], fill=col)
        return img.filter(ImageFilter.GaussianBlur(max(3, min(pw, ph) * 0.09)))
    return cached(key, make)


# ---------------------------------------------------------------- bối cảnh quầy thuê xe
def shop_bg():
    img = Image.new("RGB", (W, H), (135, 206, 250))
    d = ImageDraw.Draw(img, "RGBA")

    def box(x0, y0, x1, y1):
        return [D(x0), D(y0), D(x1), D(y1)]

    def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
        rad = max(0.0, min(D(r), abs(x1 - x0) * S / 2 - 1, abs(y1 - y0) * S / 2 - 1))
        rr_safe(d, box(x0, y0, x1, y1), radius=rad, fill=fill,
                            outline=outline, width=max(1, int(ow * S)) if outline else 1)

    def el(x0, y0, x1, y1, fill, outline=None, ow=3):
        d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
                  width=max(1, int(ow * S)) if outline else 1)

    def poly(pts, fill, outline=None, ow=3):
        p = [(D(u), D(v)) for u, v in pts]
        d.polygon(p, fill=fill)
        if outline:
            d.line(p + [p[0]], fill=outline, width=max(1, int(ow * S)), joint="curve")

    def line(pts, fill, wdt=4):
        d.line([(D(u), D(v)) for u, v in pts], fill=fill,
               width=max(1, int(wdt * S)), joint="curve")

    # trời + mây (mặt trời vẽ động theo giờ)
    for i in range(48):
        t = i / 47
        d.rectangle([0, D(830 * t), W, D(830 * (t + 1 / 48)) + 2],
                    fill=(int(104 + 76 * t), int(192 + 44 * t), int(248 - 16 * t)))
    for (cx, cy, sc) in [(110, 84, 0.95), (330, 56, 0.7), (560, 110, 0.8)]:
        for (dx, dy, r) in [(-52, 8, 34), (0, -12, 44), (52, 8, 36), (0, 14, 40)]:
            el(cx + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
               cx + (dx + r) * sc, cy + (dy + r * 0.62) * sc, (255, 255, 255, 235))
    # nhà bên phải xa + cột điện + dây
    rr(596, 470, 724, 830, 12, (255, 226, 190), OUTLINE, 3)
    poly([(586, 478), (660, 408), (730, 478)], (196, 96, 76), OUTLINE, 3)
    rr(622, 540, 696, 640, 10, (178, 228, 240), OUTLINE, 3)
    line([(676, 300), (676, 830)], (120, 92, 70), 11)
    line([(628, 348), (724, 348)], (120, 92, 70), 8)
    line([(628, 348), (470, 300), (300, 330)], (58, 63, 74, 200), 3)
    line([(724, 348), (560, 392), (420, 372)], (58, 63, 74, 160), 3)
    for x in (640, 676, 712):
        el(x - 9, 332, x + 9, 356, (90, 98, 112), OUTLINE, 2)
    # cây lớn bên phải
    rr(636, 560, 664, 830, 10, (120, 78, 52), OUTLINE, 3)
    for (cx, cy, r, col) in [(650, 452, 96, (84, 184, 96)), (596, 512, 66, (104, 204, 112)),
                              (706, 516, 62, (74, 170, 88)), (650, 400, 62, (116, 214, 122))]:
        el(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82, col, OUTLINE, 3)
    for (dx, dy) in [(-40, -30), (30, -52), (52, 6), (-58, 22), (6, 30)]:
        el(650 + dx - 8, 452 + dy - 8, 650 + dx + 8, 452 + dy + 8, (255, 120, 150), OUTLINE, 2)

    # ---- nhà quầy thuê xe
    rr(36, 312, 576, 830, 18, (255, 243, 214), OUTLINE, 4)
    poly([(16, 322), (306, 216), (596, 322)], (232, 92, 76), OUTLINE, 4)
    poly([(52, 314), (306, 234), (560, 314)], (245, 120, 96))
    rr(84, 338, 528, 428, 16, (13, 148, 138), OUTLINE, 4)
    rr(96, 348, 516, 418, 12, (17, 172, 160))
    f = ImageFont.truetype(FONT_B, int(44 * S))
    txt = "CHO THUÊ XE MÁY"
    d.text((D(306) - d.textlength(txt, font=f) / 2, D(350)), txt, font=f,
           fill=(255, 255, 255), stroke_width=2, stroke_fill=(7, 110, 102))
    f2 = ImageFont.truetype(FONT_B, int(21 * S))
    txt2 = "TÚ  •  NA  •  BẮP"
    d.text((D(306) - d.textlength(txt2, font=f2) / 2, D(398)), txt2, font=f2,
           fill=(255, 230, 140))
    # mái hiên sọc xanh ngọc/trắng
    for i in range(10):
        col = (13, 172, 160) if i % 2 == 0 else (255, 255, 255)
        poly([(52 + i * 55, 452), (107 + i * 55, 452),
              (118 + i * 55, 512), (42 + i * 55, 512)], col, OUTLINE, 2)
    line([(42, 512), (612, 512)], OUTLINE, 4)
    # cửa ra vào (khe cửa vẽ động)
    rr(72, 548, 224, 830, 14, (120, 78, 52), OUTLINE, 4)
    rr(88, 568, 208, 716, 10, (178, 228, 240), OUTLINE, 3)
    line([(94, 700), (156, 584)], (255, 255, 255, 170), 9)
    line([(128, 706), (190, 600)], (255, 255, 255, 120), 6)
    el(192, 736, 216, 760, (255, 205, 66), OUTLINE, 3)
    rr(88, 764, 208, 816, 8, (146, 96, 64))
    # cửa sổ lớn: bóng xe trong tiệm + bảng chìa khóa
    rr(248, 548, 544, 756, 14, (178, 228, 240), OUTLINE, 4)
    rr(248, 548, 544, 612, 14, (205, 240, 248))
    line([(396, 548), (396, 756)], OUTLINE, 4)
    for (cx, cy) in [(322, 700), (472, 700)]:     # xe mờ trong kính
        el(cx - 58, cy - 58, cx - 22, cy - 22, (110, 160, 190, 200), OUTLINE, 2)
        el(cx + 24, cy - 58, cx + 60, cy - 22, (110, 160, 190, 200), OUTLINE, 2)
        poly([(cx - 52, cy - 40), (cx - 30, cy - 88), (cx + 26, cy - 88),
              (cx + 52, cy - 40)], (140, 190, 215, 200), OUTLINE, 2)
        rr(cx - 34, cy - 104, cx + 18, cy - 86, 8, (90, 130, 165, 220))
    line([(262, 736), (340, 574)], (255, 255, 255, 150), 10)
    line([(420, 740), (492, 584)], (255, 255, 255, 110), 7)
    # bảng giá/trang trí nhỏ (không ghi số)
    rr(256, 452, 356, 512, 10, (255, 255, 255), OUTLINE, 3)
    for i, col in enumerate([(232, 64, 64), (255, 198, 26), (13, 172, 160)]):
        rr(268, 464 + i * 15, 344, 474 + i * 15, 5, col)
    # chậu cây góc trái
    poly([(18, 792), (86, 792), (74, 848), (30, 848)], (214, 110, 72), OUTLINE, 3)
    for (dx, dy, r) in [(-24, -26, 26), (0, -44, 32), (24, -26, 26)]:
        el(52 + dx - r, 792 + dy - r, 52 + dx + r, 792 + dy + r, (84, 184, 96), OUTLINE, 2)

    # ---- sân + phố
    poly([(0, 830), (720, 830), (720, 1280), (0, 1280)], (242, 218, 182))
    poly([(0, 830), (720, 830), (720, 892), (0, 892)], (228, 200, 160))
    for y in (892, 956):
        line([(0, y), (720, y)], (210, 178, 134), 4)
    for x in range(-2, 9):
        line([(360 + (x - 3) * 66, 830), (360 + (x - 3) * 150, 1010)], (210, 178, 134), 4)
    # lòng đường
    poly([(0, 1010), (720, 1010), (720, 1216), (0, 1216)], (104, 116, 134))
    poly([(0, 1010), (720, 1010), (720, 1032), (0, 1032)], (150, 160, 175))
    for x in range(-40, 760, 120):
        rr(x, 1104, x + 62, 1122, 8, (255, 240, 190))
    poly([(0, 1216), (720, 1216), (720, 1280), (0, 1280)], (228, 200, 160))
    line([(0, 1216), (720, 1216)], (196, 168, 126), 5)
    return img.convert("RGBA")


_BG = None


def background():
    global _BG
    if _BG is None:
        _BG = shop_bg()
    return _BG


# ---------------------------------------------------------------- sân khấu + đạo cụ
class Stage:
    def __init__(self):
        self.img = background().copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=52):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(60, 45, 30, alpha))

    def paste(self, sprite, anchors, gx, gy):
        self.img.alpha_composite(sprite, (int(D(gx) - anchors["ground"][0]),
                                          int(D(gy) - anchors["ground"][1])))

    def patch(self, cx, cy, w, h, col=(28, 38, 78, 128)):
        img = soft_patch(w, h, col)
        self.img.alpha_composite(img, (int(D(cx) - img.width / 2),
                                       int(D(cy) - img.height / 2)))

    def sun_patch(self, cx, cy, w, h, alpha=86):
        self.patch(cx, cy, w, h, (255, 214, 92, alpha))

    def shade_band(self, pts, width=118, alpha=132, glow=False, t=0.0):
        """Dải tối nối liền (đường cho bóng chạy)."""
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        p = [(D(x), D(y)) for x, y in pts]
        ld.line(p, fill=(28, 38, 78, alpha), width=int(D(width)), joint="curve")
        for (x, y) in p:
            r = D(width) / 2
            ld.ellipse([x - r, y - r, x + r, y + r], fill=(28, 38, 78, alpha))
        self.img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(7)))
        if glow:
            for i in range(len(pts) - 1):
                n = 12
                for k in range(n):
                    u = k / n
                    if (k + int(t * 6)) % 2:
                        continue
                    x = lerp(pts[i][0], pts[i + 1][0], u)
                    y = lerp(pts[i][1], pts[i + 1][1], u)
                    self.d.ellipse([D(x - 9), D(y - 4), D(x + 9), D(y + 4)],
                                   fill=(110, 235, 220, 200))

    def sun(self, cx, cy, r=54, t=0.0, glare=0.0):
        d = self.d
        if glare > 0:
            gr = r * (1.65 + glare * 0.45)
            d.ellipse([D(cx - gr), D(cy - gr), D(cx + gr), D(cy + gr)],
                      fill=(255, 232, 130, int(30 * glare)))
        for i in range(12):
            a = i * math.pi / 6 + t * 0.25
            ln = r * (0.34 + 0.10 * math.sin(t * 3 + i * 1.7))
            d.line([(D(cx + math.cos(a) * (r + 8)), D(cy + math.sin(a) * (r + 8))),
                    (D(cx + math.cos(a) * (r + 8 + ln)), D(cy + math.sin(a) * (r + 8 + ln)))],
                   fill=(255, 196, 40, 255), width=max(3, int(7 * S)))
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  fill=(255, 224, 92, 255), outline=OUTLINE, width=3)
        d.ellipse([D(cx - r * 0.62), D(cy - r * 0.62), D(cx + r * 0.62), D(cy + r * 0.62)],
                  fill=(255, 240, 160, 255))
        # mặt trời cười/mệt theo nắng gắt
        for sgn in (-1, 1):
            d.ellipse([D(cx + sgn * r * 0.34 - 5), D(cy - r * 0.18 - 6),
                       D(cx + sgn * r * 0.34 + 5), D(cy - r * 0.18 + 6)],
                      fill=(146, 96, 20, 255))
        d.arc([D(cx - r * 0.34), D(cy - r * 0.05), D(cx + r * 0.34), D(cy + r * 0.42)],
              start=15, end=165, fill=(146, 96, 20, 255), width=max(3, int(5 * S)))

    def tu(self, gx, gy, h=410, expr="cuoi", hand_l=(-0.30, 0.345), hand_r=(0.30, 0.345),
           blink=0.0, look=0.0, leg=0.0, squash=1.0, scarf=0.0, shadow=True):
        if shadow:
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

    def shadow_person(self, gx, gy, h=400, expr="cuoi", hand_l=None, hand_r=None,
                      blink=0.0, crouch=0.0, alpha=255, flip=False, leg=0.0):
        hl = hand_l if hand_l is not None else (-0.30, 0.345)
        hr = hand_r if hand_r is not None else (0.30, 0.345)
        img, a = shadow_person_sprite(h, expr, hl, hr, blink, crouch, alpha, flip, leg)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hand_l": (gx + hl[0] * h, gy - hl[1] * h),
                "hand_r": (gx + hr[0] * h, gy - hr[1] * h)}

    def scooter(self, pos, length=200, flip=False, tilt=0.0, wheel=0.0, squash=1.0):
        img, a = scooter_sprite(length, wheel, flip, squash)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    def shadow_scooter(self, pos, length=260, flip=False, tilt=0.0, wheel=0.0, alpha=238):
        img, a = shadow_scooter_sprite(length, wheel, flip, alpha)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    def rider(self, pos, length=280, flip=False, expr="cuoi", blink=0.0, alpha=255,
              wave=0.0, crouch=0.0, wheel=0.0, tilt=0.0):
        """Bóng xe + khách ngồi lái; pos = điểm chạm đất giữa xe."""
        self.shadow_scooter(pos, length, flip, tilt, wheel, alpha=min(alpha, 238))
        h = length * 1.02
        img, a = shadow_rider_sprite(h, expr, blink, alpha, flip, wave, crouch)
        seat_x = pos[0] + (-0.10 * length if not flip else 0.10 * length)
        paste_rotated(self.img, img, a["ground"], (D(seat_x), D(pos[1] - 0.06 * length)), tilt)
        return {"head_top": (seat_x, pos[1] - 0.06 * length - h)}

    def rooster(self, gx, gy, h=200, phase=0.0, peck=0.0, puff=0.0, crow=0.0,
                flip=False, shadow_patch=True, patch_alpha=168):
        if shadow_patch:
            img0, a0 = rooster_sprite(h, phase, peck, puff, crow, flip)
            sil = _silhouette(img0, (28, 38, 78, 255))
            sil = sil.resize((sil.width, max(8, int(sil.height * 0.30))), Image.LANCZOS)
            sil.putalpha(sil.split()[3].point(lambda v: int(v * patch_alpha / 255)))
            sil = sil.filter(ImageFilter.GaussianBlur(3))
            self.img.alpha_composite(
                sil, (int(D(gx) - a0["ground"][0] + D(26)),
                      int(D(gy) - sil.height + D(16))))
        self.shadow(gx, gy, h * 0.85, alpha=44)
        img, a = rooster_sprite(h, phase, peck, puff, crow, flip)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h,
                "head": (gx + (0.34 if not flip else -0.34) * h, gy - 0.84 * h)}

    def umbrella(self, gx, gy, w=250, color=(232, 64, 64, 255), open_k=1.0, tilt=0.0,
                 shade=True):
        if shade and open_k > 0.3:
            self.patch(gx + tilt * 1.6, gy + 14, w * 1.06 * open_k, 92,
                       (28, 38, 78, int(126 * open_k)))
        img, a = umbrella_sprite(w, color, open_k)
        paste_rotated(self.img, img, a["ground"], (D(gx), D(gy)), tilt)

    def umbrella_rack(self, gx, gy, count=5):
        d = self.d
        cols = [(232, 64, 64), (255, 198, 26), (13, 172, 160), (150, 110, 230),
                (255, 138, 42)]
        for i in range(count):
            x = gx - 44 + i * 22
            lean = -14 + i * 7
            top_x = x + lean
            d.line([(D(x), D(gy - 66)), (D(top_x), D(gy - 238))],
                   fill=(120, 78, 52, 255), width=max(3, int(6 * S)))
            d.polygon([(D(top_x - 17), D(gy - 150)), (D(top_x), D(gy - 252)),
                       (D(top_x + 17), D(gy - 150))], fill=cols[i % 5] + (255,),
                      outline=OUTLINE)
            d.line([(D(top_x - 17), D(gy - 150)), (D(top_x + 17), D(gy - 150))],
                   fill=(255, 255, 255, 255), width=max(2, int(5 * S)))
        rr_safe(d, [D(gx - 66), D(gy - 96), D(gx + 66), D(gy)],
                            radius=D(14), fill=(13, 148, 138, 255), outline=OUTLINE, width=3)
        rr_safe(d, [D(gx - 66), D(gy - 96), D(gx + 66), D(gy - 70)],
                            radius=D(12), fill=(17, 172, 160, 255))

    def counter(self, x0, x1, top_y, ledger_k=None, write_t=0.0):
        d = self.d
        rr_safe(d, [D(x0), D(top_y), D(x1), D(top_y + 150)], radius=D(16),
                            fill=(146, 96, 64, 255), outline=OUTLINE, width=3)
        rr_safe(d, [D(x0 - 12), D(top_y - 22), D(x1 + 12), D(top_y + 16)],
                            radius=D(14), fill=(196, 142, 92, 255), outline=OUTLINE, width=3)
        rr_safe(d, [D(x0 + 26), D(top_y + 34), D(x1 - 26), D(top_y + 118)],
                            radius=D(12), fill=(170, 116, 76, 255))
        f = ImageFont.truetype(FONT_B, int(30 * S))
        txt = "QUẦY THUÊ XE"
        d.text((D((x0 + x1) / 2) - d.textlength(txt, font=f) / 2, D(top_y + 56)),
               txt, font=f, fill=(255, 240, 205, 255))
        if ledger_k is not None:
            self.ledger((x0 + x1) / 2, top_y - 26, 190, write_k=ledger_k)

    def ledger(self, cx, cy, w=190, write_k=0.0, tilt=0.0):
        """Sổ thuê xe mở, dòng chữ hiện dần theo write_k."""
        layer = Image.new("RGBA", (int(D(w) * 2), int(D(w) * 1.5)), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        lw, lh = layer.width, layer.height
        rr_safe(d, [6, 10, lw - 6, lh - 8], radius=16,
                            fill=(232, 64, 64, 255), outline=OUTLINE, width=4)
        rr_safe(d, [16, 18, lw / 2 - 4, lh - 18], radius=10,
                            fill=(255, 250, 235, 255))
        rr_safe(d, [lw / 2 + 4, 18, lw - 16, lh - 18], radius=10,
                            fill=(255, 246, 224, 255))
        d.line([(lw / 2, 18), (lw / 2, lh - 18)], fill=(200, 188, 164, 255), width=4)
        rows = 6
        for i in range(rows):
            y = 42 + i * (lh - 84) / rows
            for (xa, xb) in ((34, lw / 2 - 26), (lw / 2 + 26, lw - 34)):
                d.line([(xa, y), (xb, y)], fill=(206, 216, 228, 255), width=4)
            if write_k > i / rows:
                k = clamp((write_k - i / rows) * rows)
                xa = lw / 2 + 26
                xb = xa + (lw - 34 - xa) * k
                pts = [(xa + j * 7, y - 6 + math.sin(j * 1.9 + i) * 4)
                       for j in range(max(2, int((xb - xa) / 7)))]
                d.line(pts, fill=(38, 42, 54, 255), width=4)
        layer = layer.resize((layer.width // 2, layer.height // 2), Image.LANCZOS)
        if tilt:
            layer = layer.rotate(tilt, resample=Image.BICUBIC, expand=True)
        self.img.alpha_composite(layer, (int(D(cx) - layer.width / 2),
                                         int(D(cy) - layer.height / 2)))

    def money(self, cx, cy, rot=-14, scale=1.0):
        w, h = 118 * scale, 56 * scale
        layer = Image.new("RGBA", (int(D(w) * 2), int(D(h) * 2)), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        rr_safe(d, [4, 4, layer.width - 4, layer.height - 4], radius=12,
                            fill=(120, 220, 160, 255), outline=(20, 110, 70, 255), width=5)
        d.ellipse([layer.width / 2 - 26, layer.height / 2 - 26,
                   layer.width / 2 + 26, layer.height / 2 + 26],
                  fill=(210, 248, 220, 255), outline=(20, 110, 70, 255), width=4)
        f = ImageFont.truetype(FONT_B, 34)
        d.text((layer.width / 2 - d.textlength("₫", font=f) / 2, layer.height / 2 - 24),
               "₫", font=f, fill=(20, 110, 70, 255))
        for (x, y) in [(26, 26), (layer.width - 26, layer.height - 26)]:
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(210, 248, 220, 255))
        layer = layer.resize((layer.width // 2, layer.height // 2), Image.LANCZOS)
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
        self.img.alpha_composite(layer, (int(D(cx) - layer.width / 2),
                                         int(D(cy) - layer.height / 2)))

    def key(self, cx, cy, rot=24, scale=1.0):
        d = self.d
        a = math.radians(rot)
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        r = 26 * scale
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  outline=(245, 180, 30, 255), width=max(4, int(11 * S * scale)))
        x1, y1 = cx + ux * 20 * scale, cy + uy * 20 * scale
        x2, y2 = cx + ux * 96 * scale, cy + uy * 96 * scale
        d.line([(D(x1), D(y1)), (D(x2), D(y2))], fill=(245, 180, 30, 255),
               width=max(4, int(13 * S * scale)))
        for k, ln in ((0.72, 30), (0.92, 38)):
            bx, by = cx + ux * 96 * scale * k, cy + uy * 96 * scale * k
            d.line([(D(bx), D(by)), (D(bx + px * ln * scale), D(by + py * ln * scale))],
                   fill=(245, 180, 30, 255), width=max(4, int(11 * S * scale)))

    def cake(self, cx, cy, scale=1.0, shadow_col=None):
        d = self.d
        col = shadow_col
        body = col or (255, 182, 213, 255)
        cream = col or (255, 255, 255, 255)
        cherry = col or (232, 64, 64, 255)
        w = 104 * scale
        d.ellipse([D(cx - w * 0.62), D(cy + 26 * scale), D(cx + w * 0.62),
                   D(cy + 44 * scale)], fill=col or (205, 216, 228, 255),
                  outline=None if col else OUTLINE, width=3)
        rr_safe(d, [D(cx - w / 2), D(cy - 34 * scale), D(cx + w / 2),
                             D(cy + 32 * scale)], radius=D(14 * scale), fill=body,
                            outline=None if col else OUTLINE, width=3)
        for i in range(5):
            x = cx - w / 2 + w * (i + 0.5) / 5
            d.ellipse([D(x - 15 * scale), D(cy - 48 * scale), D(x + 15 * scale),
                       D(cy - 22 * scale)], fill=cream)
        d.ellipse([D(cx - 14 * scale), D(cy - 72 * scale), D(cx + 14 * scale),
                   D(cy - 44 * scale)], fill=cherry,
                  outline=None if col else OUTLINE, width=3)
        if not col:
            d.line([(D(cx + 4 * scale), D(cy - 68 * scale)),
                    (D(cx + 20 * scale), D(cy - 88 * scale))],
                   fill=(84, 140, 84, 255), width=max(3, int(5 * S)))

    def rolled_mat(self, cx, cy, rot=0.0, scale=1.0, unroll=0.0):
        """Bóng xe cuộn tròn như thảm đen, hé hình xe khi unroll."""
        layer = Image.new("RGBA", (int(D(300 * scale)), int(D(190 * scale))),
                          (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        lw, lh = layer.width, layer.height
        if unroll > 0.05:
            uw = lw * 0.56 * unroll
            rr_safe(d, [lw * 0.30, lh * 0.30, lw * 0.30 + uw, lh * 0.78],
                                radius=18, fill=(38, 46, 82, 242),
                                outline=(110, 235, 220, 255), width=5)
            # hình xe mờ trên thảm
            sx, sy = lw * 0.30 + uw / 2, lh * 0.62
            for dx in (-uw * 0.30, uw * 0.30):
                d.ellipse([sx + dx - 20, sy - 20, sx + dx + 20, sy + 20],
                          outline=(160, 235, 228, 220), width=6)
            d.line([(sx - uw * 0.30, sy), (sx - uw * 0.08, sy - 34),
                    (sx + uw * 0.16, sy - 34), (sx + uw * 0.30, sy)],
                   fill=(160, 235, 228, 220), width=7)
        # cuộn xoắn ốc
        cxr, cyr, r = lw * 0.30, lh * 0.54, lh * 0.27
        for i, rr in enumerate((1.0, 0.78, 0.56, 0.36, 0.18)):
            col = (24, 28, 50, 255) if i % 2 == 0 else (52, 62, 96, 255)
            d.ellipse([cxr - r * rr, cyr - r * rr, cxr + r * rr, cyr + r * rr],
                      fill=col, outline=(80, 220, 205, 255), width=3)
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
        self.img.alpha_composite(layer, (int(D(cx) - layer.width / 2),
                                         int(D(cy) - layer.height / 2)))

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

    def sweat(self, cx, cy, t, n=4):
        for i in range(n):
            ph = (t * 1.6 + i / n) % 1.0
            x = cx + (i - (n - 1) / 2) * 44 + math.sin(t * 9 + i) * 6
            y = cy - ph * 56
            sz = 10 * (1 - ph * 0.5)
            a = int(230 * (1 - ph))
            self.d.polygon([(D(x), D(y - sz * 1.5)), (D(x + sz * 0.8), D(y + sz * 0.5)),
                            (D(x - sz * 0.8), D(y + sz * 0.5))],
                           fill=(110, 200, 250, a), outline=(70, 150, 220, a))
            self.d.ellipse([D(x - sz * 0.8), D(y - sz * 0.3), D(x + sz * 0.8),
                            D(y + sz * 0.9)], fill=(110, 200, 250, a))

    def notes(self, cx, cy, t, n=4, col=(38, 42, 54)):
        f = ImageFont.truetype(FONT_B, int(38 * S))
        for i in range(n):
            ph = (t * 0.55 + i / n) % 1.0
            x = cx + math.sin(ph * 6 + i * 2.1) * 46 + (i - 1.5) * 30
            y = cy - ph * 130
            self.d.text((D(x), D(y)), "♪" if i % 2 else "♫", font=f,
                        fill=col + (int(220 * (1 - ph)),), anchor="mm")

    def cicadas(self, t, spots=((120, 560), (640, 470), (420, 400))):
        f = ImageFont.truetype(FONT_B, int(26 * S))
        for i, (x, y) in enumerate(spots):
            ph = (t * 1.3 + i * 0.37) % 1.0
            a = int(200 * math.sin(math.pi * ph))
            self.d.text((D(x + math.sin(t * 7 + i) * 8), D(y - ph * 44)), "ve~",
                        font=f, fill=(120, 90, 30, a), anchor="mm")

    def heat_waves(self, cx, cy, t, n=4, wdt=150):
        for i in range(n):
            x0 = cx - wdt / 2 + wdt * i / max(1, n - 1)
            pts = []
            for k in range(13):
                u = k / 12
                pts.append((D(x0 + math.sin(u * 9 - t * 7 + i * 1.6) * 11),
                            D(cy - u * 118)))
            self.d.line(pts, fill=(255, 140, 60, 190), width=max(3, int(6 * S)))

    def smoke_puff(self, cx, cy, k):
        for i in range(7):
            ang = i * 2 * math.pi / 7
            rr = 16 + k * 74
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.7 - k * 30
            r = 15 + k * 30
            a = int(190 * (1 - k))
            self.d.ellipse([D(x - r), D(y - r * 0.75), D(x + r), D(y + r * 0.75)],
                           fill=(70, 80, 115, a), outline=(40, 48, 80, a), width=2)

    def speed_lines(self, pos, flip, t, length=240):
        dirn = -1 if flip else 1
        for i, dy in enumerate((-150, -105, -60)):
            ln = 64 + 34 * math.sin(t * 19 + i * 2.1)
            x0 = pos[0] - dirn * length * 0.55
            self.d.line([(D(x0), D(pos[1] + dy)), (D(x0 - dirn * ln), D(pos[1] + dy))],
                        fill=(255, 255, 255, 175), width=4)

    def skid(self, x0, x1, y):
        for dy in (-7, 7):
            self.d.line([(D(x0), D(y + dy)), (D(x1), D(y + dy))],
                        fill=(40, 44, 58, 190), width=max(3, int(7 * S)))

    def dashed_arrow(self, p0, p1, t, col=(232, 64, 64)):
        n = 14
        for i in range(n):
            if (i + int(t * 8)) % 2 == 0:
                continue
            k0, k1 = i / n, (i + 0.8) / n
            x0 = lerp(p0[0], p1[0], k0)
            y0 = lerp(p0[1], p1[1], k0) - 90 * math.sin(math.pi * k0)
            x1 = lerp(p0[0], p1[0], k1)
            y1 = lerp(p0[1], p1[1], k1) - 90 * math.sin(math.pi * k1)
            self.d.line([(D(x0), D(y0)), (D(x1), D(y1))], fill=col + (220,), width=5)
        self.d.polygon([(D(p1[0]), D(p1[1])), (D(p1[0] - 28), D(p1[1] - 8)),
                        (D(p1[0] - 14), D(p1[1] + 22))], fill=col + (255,))

    def sun_wedge(self, edge_x, t, from_right=True):
        """Vệt nắng bò tới: mảng sáng có mép lượn sóng."""
        pts = []
        for i in range(17):
            y = 800 + i * 30
            x = edge_x + math.sin(i * 1.7 + t * 2.2) * 22
            pts.append((D(x), D(y)))
        if from_right:
            pts += [(D(740), D(1280)), (D(740), D(800))]
        else:
            pts += [(D(-20), D(1280)), (D(-20), D(800))]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(pts, fill=(255, 216, 100, 122))
        self.img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(9)))
        # mép nắng sáng
        edge = [(D(edge_x + math.sin(i * 1.7 + t * 2.2) * 22), D(800 + i * 30))
                for i in range(17)]
        self.d.line(edge, fill=(255, 190, 60, 220), width=max(3, int(6 * S)))


def blink(t, phase=0.0):
    return 1.0 if ((t + phase) % 3.1) > 2.97 else 0.0


def talk_bob(t, active):
    return math.sin(t * 11) * 3.0 if active else math.sin(t * 2.4) * 2.0


# ---------------------------------------------------------------- 20 cảnh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


UMBRELLA_COLS = [(232, 64, 64, 255), (255, 198, 26, 255), (13, 172, 160, 255),
                 (150, 110, 230, 255), (255, 138, 42, 255)]
BRIDGE_PTS = [(185, 985), (285, 1015), (385, 1045), (480, 1070), (565, 1085)]


def draw_frame(t):
    sc = scene_at(t)
    n = sc["scene"]
    t0, t1 = sc["start"], sc["end"]
    lt = t - t0
    u = clamp(lt / (t1 - t0))
    speaker = sc["speaker"]
    st = Stage()
    cam = (360, 740, 1.05)

    # mặt trời theo giờ: sáng -> trưa gắt -> chiều dịu
    sun_pos = track(t, [(0, (618, 138)), (31, (592, 118)), (39, (438, 104)),
                        (48, (360, 100)), (116, (360, 100)), (133, (472, 118)),
                        (164, (542, 142))])
    sun_r = track(t, [(0, 48), (39, 54), (48, 58), (116, 58), (164, 50)])
    glare = track(t, [(0, 0.25), (39, 0.8), (48, 1.0), (116, 1.0), (141, 0.45), (164, 0.3)])
    st.sun(sun_pos[0], sun_pos[1], sun_r, t, glare)

    def base_props(rack=5, parked=True, shade=142):
        if shade:
            st.patch(318, 908, 650, 216, (28, 38, 78, shade))
        if parked:
            st.shadow(112, 908, 170, 44)
            st.scooter((112, 908), 178, wheel=0.4)
            st.shadow(292, 908, 170, 44)
            st.scooter((292, 908), 178, wheel=1.2)
        if rack is not None:
            st.umbrella_rack(648, 956, rack)

    def tu_at(gx, gy=1128, h=412, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 3.6))
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú") * 0.4, h, **kw)

    def na_at(gx, gy=1128, h=398, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na") * 0.4, h, **kw)

    def bap_at(gx, gy=1128, h=392, **kw):
        kw.setdefault("blink", blink(t, 2.1))
        return st.person("bap", gx, gy + talk_bob(t, speaker == "Bắp") * 0.4, h, **kw)

    def cust_at(gx, gy=1128, h=408, **kw):
        kw.setdefault("blink", blink(t, 0.8))
        return st.shadow_person(gx, gy + talk_bob(t, speaker == "Khách bóng") * 0.4, h, **kw)

    def wave(base=(0.37, 0.84), ph=0.0):
        return (base[0] + math.sin(t * 11 + ph) * 0.05,
                base[1] + math.cos(t * 11 + ph) * 0.02)

    def gesture(amp=0.05):
        return (0.34 + math.sin(t * 7.5) * amp, 0.58 + math.cos(t * 7.5) * 0.04)

    def bridge(open_all=1.0, glow=False, upto=5):
        """Dãy ô + dải tối nối liền (cảnh 10-14)."""
        pts = BRIDGE_PTS[:upto]
        if len(pts) >= 2:
            st.shade_band(pts, width=118, alpha=142, glow=glow, t=t)
        for i, (x, y) in enumerate(pts):
            ok = clamp(open_all * 5 - i) if open_all < 1 else 1.0
            if ok > 0.03:
                st.umbrella(x, y + 6, 254, UMBRELLA_COLS[i], ease(ok, "back")
                            if ok < 1 else 1.0, tilt=math.sin(t * 2 + i) * 2)

    if n == 1:
        # khe cửa hé, tay bóng dúi tiền, Tú ngơ ngác
        base_props()
        rr_safe(st.d, [D(206), D(556), D(234), D(830)], radius=D(8),
                               fill=(16, 18, 34, 255))
        st.d.line([(D(234), D(556)), (D(234), D(830))], fill=OUTLINE, width=4)
        hand_x = track(lt, [(0, 262), (0.8, 326), (1.6, 314), (3, 338)]) \
            + math.sin(t * 9) * 5
        hand_y = 752 + math.sin(t * 7) * 7
        st.d.line([(D(220), D(742)), (D(hand_x - 34), D(hand_y + 8))],
                  fill=SHADOW_COL, width=max(8, int(34 * S)))
        st.d.ellipse([D(hand_x - 52), D(hand_y - 22), D(hand_x + 2), D(hand_y + 30)],
                     fill=SHADOW_COL)
        for i in range(3):
            st.d.line([(D(hand_x - 6), D(hand_y - 12 + i * 13)),
                       (D(hand_x + 26), D(hand_y - 16 + i * 13))],
                      fill=SHADOW_COL, width=max(5, int(13 * S)))
        st.money(hand_x + 62, hand_y - 6, rot=-14 + math.sin(t * 9) * 7)
        st.sparkles(hand_x + 62, hand_y - 6, t, n=5, rad=72)
        tu_at(482, h=432, expr="ngac", hand_l=(-0.46, 0.64 + math.sin(t * 8) * 0.03),
              hand_r=(0.34, 0.48), look=-0.9)
        st.question(482, 612, t)
        cam = (340, 762, lerp(1.50, 1.32, ease(u)))

    elif n == 2:
        base_props()
        st.counter(262, 520, 936)
        st.sun_wedge(track(lt, [(0, 780), (9, 628)]), t)
        tu_at(192, expr="ngac" if u < 0.4 else "cuoi", hand_l=(-0.30, 0.40),
              hand_r=gesture(), look=0.8)
        gx = track(lt, [(0, 560), (5, 548), (9, 522)])
        cust_at(gx, expr="cuoi", hand_l=(-0.30, 0.42), hand_r=wave())
        st.notes(522, 640, t, n=3, col=(70, 90, 140))
        cam = (372, 726, lerp(1.14, 1.03, ease(u)))

    elif n == 3:
        base_props()
        st.sun_wedge(track(lt, [(0, 700), (9, 540)]), t)
        st.sun_patch(520, 1030, 430, 240, 70)
        run_k = seg(lt, 0.6, 3.4)
        gx = lerp(238, 488, run_k)
        moving = 0.05 < run_k < 0.95
        tu_at(gx, expr="ngac", hand_l=(-0.32, 0.42),
              hand_r=(0.30, 0.99), look=math.sin(t * 2.6) * 0.9,
              leg=math.sin(t * 13) if moving else 0.0,
              squash=1.0 + (math.sin(t * 13) * 0.02 if moving else 0))
        cgx = track(lt, [(0, 548), (4, 330), (9, 264)])
        cust_at(cgx, expr="lo", hand_l=(-0.34, 0.55), hand_r=(0.30, 0.55),
                crouch=seg(lt, 3, 8) * 0.55)
        st.cicadas(t)
        cam = (378, 734, lerp(1.06, 1.16, ease(u)))

    elif n == 4:
        base_props()
        # bóng xe hiện dần cạnh khách
        alpha = int(238 * seg(lt, 5.2, 8.2))
        if alpha > 8:
            st.shadow_scooter((468, 1142), 306, wheel=0.6, alpha=alpha)
            if lt < 9.4:
                st.sparkles(468, 950, t, n=7, rad=110, col=(110, 235, 220))
        tu_at(138, h=406, expr="cuoi", hand_l=(-0.30, 0.40), hand_r=gesture(), look=0.7)
        na_at(292, expr="cuoi", hand_l=(-0.28, 0.52),
              hand_r=(0.30 + math.sin(t * 10) * 0.045, 0.50 + math.cos(t * 13) * 0.02),
              look=0.5, wig=math.sin(t * 5))
        st.ledger(372, 912, 204, write_k=clamp(u * 1.25), tilt=-4)
        cust_at(584, expr="cuoi", hand_l=(-0.44, 0.60), hand_r=(0.30, 0.42))
        # chìa khóa trượt vào vùng tối
        kk = seg(lt, 4.4, 7.0)
        if kk > 0:
            kx = lerp(398, 452, kk)
            ky = lerp(884, 892, kk) - math.sin(math.pi * kk) * 42
            st.key(kx, ky, rot=24 + kk * 160, scale=0.92)
            st.sparkles(kx, ky, t, n=4, rad=44)
        cam = (362, 726, lerp(1.18, 1.07, ease(u)))

    elif n == 5:
        # phóng dọc đường tối nối liền (bóng cây/cột điện)
        base_props(rack=5, parked=False, shade=90)
        path = [(80, 1016), (235, 1064), (390, 1032), (545, 1082), (678, 1042)]
        for (x, y) in path:
            st.patch(x, y, 318, 168, (28, 38, 78, 138))
        st.shade_band(path, width=104, alpha=110, glow=True, t=t)
        for x in (235, 545):      # thân cây/cột tạo bóng
            st.d.line([(D(x), D(1010)), (D(x - 8), D(760))], fill=(120, 92, 70, 255),
                      width=max(6, int(17 * S)))
            st.d.ellipse([D(x - 92), D(588), D(x + 92), D(778)],
                         fill=(84, 184, 96, 255), outline=OUTLINE, width=3)
            st.d.ellipse([D(x - 62), D(556), D(x + 62), D(712)],
                         fill=(116, 214, 122, 255))
        rx = track(lt, [(0, 30), (2, 238), (4, 428), (6, 596), (8, 768)])
        ry = 1052 + math.sin(rx / 118) * 26
        st.speed_lines((rx, ry), False, t, 290)
        st.rider((rx, ry), 292, expr="cuoi", blink=blink(t, 0.8),
                 wave=t * 11 if lt > 5.6 else 0.0, wheel=t * 10)
        st.notes(rx - 60, ry - 330, t, n=3, col=(70, 90, 140))
        cam = (track(lt, [(0, 300), (8, 448)]), 772, 1.06)

    elif n == 6:
        # trưa: nắng chia mảng, đường tối đứt, thắng gấp
        base_props(rack=5, parked=False, shade=70)
        shrink = lerp(1.0, 0.60, ease(seg(lt, 0.5, 5.5)))
        for (x, y) in [(110, 1026), (300, 1072), (492, 1046), (668, 1086)]:
            st.patch(x, y, 300 * shrink, 162 * shrink, (26, 36, 76, 172))
        st.sun_patch(396, 1058, 300, 200, 92)
        st.sun_patch(600, 1010, 260, 170, 84)
        rx = track(lt, [(0, 66), (2.2, 318), (3.8, 452), (4.6, 486), (9, 486)])
        tilt = -5 * seg(lt, 3.8, 4.6) * (1 - seg(lt, 5.6, 7.0))
        if lt > 4.0:
            st.skid(372, 478, 1082)
        st.speed_lines((rx, 1076), False, t, 290) if lt < 4.2 else None
        st.rider((rx, 1076), 292, expr="ngac" if lt > 3.6 else "cuoi",
                 blink=blink(t, 0.8), wheel=min(t, 4.4) * 10, tilt=tilt)
        if lt > 4.4:
            st.sweat(rx + 10, 800, t, n=3)
        tu_at(142, expr="lo", hand_l=(-0.34, 0.50), hand_r=(0.47, 0.74), look=0.9)
        st.sweat(142, 660, t, n=3)
        st.cicadas(t, spots=((150, 520), (620, 440), (420, 380), (250, 640)))
        cam = (362, 748, lerp(1.0, 1.09, ease(u)))

    elif n == 7:
        # kẹt trong mảng bóng bé xíu, vòng nắng khép dần
        base_props(rack=None, parked=False, shade=0)
        st.sun_patch(430, 1078, 760, 420, 104)
        pw = lerp(330, 216, ease(u))
        st.patch(430, 1088, pw, 140, (24, 32, 70, 168))
        tremble = math.sin(t * 27) * 2.4
        st.rider((430 + tremble, 1088), 252, expr="lo", blink=blink(t, 0.8),
                 crouch=0.35 + u * 0.55, wheel=2.0)
        st.sweat(438, 826, t, n=4)
        tu_at(218, h=398, expr="lo", hand_l=wave((-0.38, 0.84), 1.0),
              hand_r=(0.36, 0.60), look=0.9)
        st.cicadas(t)
        cam = (388, 822, lerp(1.28, 1.44, ease(u)))

    elif n == 8:
        base_props(rack=None, parked=False, shade=60)
        st.sun_patch(500, 1078, 520, 320, 88)
        st.patch(512, 1088, 262, 142, (24, 32, 70, 160))
        st.rider((512, 1088), 272, expr="lo", blink=blink(t, 0.8), crouch=0.7, wheel=2.0)
        run_k = seg(lt, 0.4, 2.6)
        gx = lerp(104, 318, run_k)
        moving = 0.05 < run_k < 0.95
        reach = seg(lt, 2.6, 3.2)
        stumble = seg(lt, 3.4, 4.0) * (1 - seg(lt, 5.6, 7.2))
        hand_r = (lerp(0.34, 0.54, reach), lerp(0.58, 0.60, reach)) \
            if stumble < 0.5 else wave((0.40, 0.88))
        tu_at(gx, expr="ngac" if lt > 3.2 else "lo",
              hand_l=(-0.36, 0.52) if not moving else (-0.34, 0.66),
              hand_r=hand_r, look=0.9,
              leg=math.sin(t * 14) if moving else 0.0,
              squash=1.0 - stumble * 0.09 + (math.sin(t * 14) * 0.02 if moving else 0))
        poof_k = clamp((lt - 3.3) / 1.1)
        if 0 < poof_k < 1:
            st.smoke_puff(452, 946, poof_k)
        if lt > 4.2:
            st.question(gx + 6, 640, t)
        cam = (366, 806, lerp(1.08, 1.18, ease(u)))

    elif n == 9:
        base_props()
        na_at(224, expr="cuoi", hand_l=(-0.30, 0.44), hand_r=(0.16, 0.73),
              look=track(lt, [(0, 0.2), (3.5, 0.9), (8, 0.9)]), wig=math.sin(t * 4))
        tu_at(428, expr="lo", hand_l=(-0.32, 0.46), hand_r=gesture(), look=0.7)
        if lt > 3.2:
            st.dashed_arrow((300, 700), (622, 760), t)
            st.sparkles(648, 806, t, n=8, rad=104)
            # bóng đèn ý tưởng trên đầu Na
            bx, by = 224, 618 + math.sin(t * 5) * 6
            st.d.ellipse([D(bx - 30), D(by - 34), D(bx + 30), D(by + 26)],
                         fill=(255, 236, 130, 255), outline=OUTLINE, width=3)
            rr_safe(st.d, [D(bx - 13), D(by + 24), D(bx + 13), D(by + 44)],
                                   radius=D(6), fill=(150, 160, 175, 255), outline=OUTLINE,
                                   width=3)
            for i in range(8):
                a = i * math.pi / 4 + t * 1.5
                st.d.line([(D(bx + math.cos(a) * 44), D(by - 4 + math.sin(a) * 44)),
                           (D(bx + math.cos(a) * 60), D(by - 4 + math.sin(a) * 60))],
                          fill=(255, 196, 40, 255), width=max(3, int(6 * S)))
        cam = (track(lt, [(0, 318), (4.5, 404), (8, 404)]), 742, 1.10)

    elif n == 10:
        # bung dãy ô làm cầu bóng
        base_props(rack=0, parked=True, shade=104)
        st.patch(612, 1092, 240, 132, (24, 32, 70, 158))
        prog = seg(lt, 0.8, 7.6)
        bridge(open_all=prog, glow=prog > 0.92)
        st.rider((602, 1096), 208, flip=True, expr="ngac", blink=blink(t, 0.8),
                 crouch=0.55, wheel=2.0)
        tu_gx = track(lt, [(0, 122), (4.5, 302), (9, 424)])
        na_gx = track(lt, [(0, 268), (4.5, 466), (9, 556)])
        planting = math.sin(t * 5.2)
        tu_at(tu_gx, h=402, expr="cuoi", hand_l=(-0.30, 0.52),
              hand_r=(0.40, 0.72 + planting * 0.10), look=0.6,
              leg=math.sin(t * 9) * 0.7, squash=1.0 + planting * 0.015)
        na_at(na_gx, h=392, expr="cuoi", hand_l=(-0.38, 0.70 - planting * 0.10),
              hand_r=(0.32, 0.52), look=0.4, leg=math.sin(t * 9 + 2) * 0.7,
              wig=math.sin(t * 6))
        if prog > 0.92:
            st.sparkles(400, 980, t, n=8, rad=150, col=(110, 235, 220))
        cam = (366, 766, lerp(1.04, 0.99, ease(u)) if u > 0 else 1.04)

    elif n == 11:
        # chạy về thì kẹt dưới bóng gà
        base_props(rack=0, parked=False, shade=70)
        bridge(glow=True)
        rx = track(lt, [(0, 636), (2.4, 470), (3.4, 428), (8, 428)])
        if lt > 3.0:
            st.skid(428, 512, 1096)
        st.speed_lines((rx, 1090), True, t, 240) if lt < 3.2 else None
        st.rider((rx, 1090), 244, flip=True,
                 expr="ngac" if lt > 3.2 else "cuoi", blink=blink(t, 0.8),
                 crouch=seg(lt, 3.4, 5.5) * 0.6, wheel=max(0.0, 3.4 - lt) * 9)
        ro_gx = track(lt, [(0, 120), (3.2, 322), (8, 348)])
        walking = lt < 3.4
        peck = (0.5 + 0.5 * math.sin(t * 6)) * seg(lt, 4.2, 5.0) if not walking else 0.0
        st.rooster(ro_gx, 1168, 222, phase=t * 11 if walking else 1.2,
                   peck=peck, patch_alpha=198)
        if lt > 4.0:
            st.question(rx - 10, 806, t, col=(70, 90, 200))
        cam = (384, 828, lerp(1.10, 1.22, ease(u)))

    elif n == 12:
        base_props(rack=0, parked=False, shade=70)
        bridge()
        st.rider((548, 1096), 222, flip=True, expr="lo", blink=blink(t, 0.8),
                 crouch=0.65, wheel=2.0)
        tu_at(158, h=418, expr="lo" if u < 0.6 else "cuoi",
              hand_l=wave((-0.40, 0.86)), hand_r=wave((0.42, 0.86), 2.2), look=0.8)
        crow = max(0.0, math.sin(clamp((lt - 1.8) / 1.6) * math.pi)) if lt < 3.6 else \
            max(0.0, math.sin(clamp((lt - 5.2) / 1.6) * math.pi))
        st.rooster(398, 1164, 238, phase=1.2 + math.sin(t * 3) * 0.4,
                   puff=seg(lt, 0.8, 3.0), crow=crow, patch_alpha=178)
        if crow > 0.25:
            hx, hy = 398 + 0.40 * 238, 1164 - 0.92 * 238
            for i in range(3):
                rr = 30 + i * 26 + math.sin(t * 10) * 5
                st.d.arc([D(hx - rr), D(hy - rr), D(hx + rr), D(hy + rr)],
                         start=-52, end=38, fill=(232, 64, 64, 220),
                         width=max(3, int(6 * S)))
            f = ImageFont.truetype(FONT_B, int(34 * S))
            st.d.text((D(hx + 66), D(hy - 66)), "Ò Ó O!", font=f,
                      fill=(232, 64, 64, 255), stroke_width=3,
                      stroke_fill=(255, 255, 255, 255), anchor="mm")
        cam = (366, 806, 1.12)

    elif n == 13:
        # Na nghiêng ô phủ qua bóng gà, nối lại đường
        base_props(rack=0, parked=False, shade=70)
        bridge(upto=3)
        tilt = lerp(6, -30, ease(seg(lt, 1.2, 4.2)))
        st.shade_band([(385, 1045), (512, 1080), (618, 1096)], width=112,
                      alpha=int(126 * seg(lt, 2.6, 4.6)), glow=lt > 4.6, t=t)
        st.umbrella(452, 1108, 302, UMBRELLA_COLS[3], 1.0, tilt=tilt)
        st.rooster(528, 1166, 216, phase=1.4, puff=0.8, patch_alpha=150)
        rev = seg(lt, 5.0, 6.0)
        st.rider((632, 1096), 228, flip=True, expr="cuoi", blink=blink(t, 0.8),
                 crouch=0.3, wheel=t * 6 * rev)
        na_at(196, h=408, expr="cuoi", hand_l=(-0.30, 0.48),
              hand_r=(0.46, 0.78 + math.sin(t * 3) * 0.02), look=0.8,
              wig=math.sin(t * 5))
        if lt > 4.6:
            st.sparkles(520, 1010, t, n=7, rad=110, col=(110, 235, 220))
        cam = (398, 812, lerp(1.08, 1.16, ease(u)))

    elif n == 14:
        # phóng vút theo dải ô về mái hiên
        base_props(rack=0, parked=True, shade=112)
        bridge(glow=True)
        rx = track(lt, [(0, 648), (3.2, 512), (5.6, 428), (7.0, 410), (9, 410)])
        ry = track(lt, [(0, 1094), (5.6, 1108), (9, 1108)])
        if lt > 6.4:
            st.skid(410, 494, 1114)
        st.speed_lines((rx, ry), True, t, 260) if lt < 6.2 else None
        st.rider((rx, ry), 262, flip=True, expr="cuoi", blink=blink(t, 0.8),
                 wave=t * 11 if lt > 7.0 else 0.0, wheel=max(0.0, 6.8 - lt) * 9)
        tu_at(148, h=404, expr="cuoi", hand_l=wave((-0.38, 0.84)),
              hand_r=(0.32, 0.54), look=0.8)
        na_at(260, h=394, expr="tit", hand_l=(-0.32, 0.54),
              hand_r=wave((0.38, 0.84), 1.4), look=0.7)
        if lt > 7.0:
            st.sparkles(410, 850, t, n=8, rad=120)
        cam = (track(lt, [(0, 436), (6, 330), (9, 330)]), 786, 1.08)

    elif n == 15:
        # trả bóng xe cuộn tròn nhẹ bẫng
        base_props(rack=0, parked=True, shade=112)
        na_at(150, h=392, expr="cuoi", hand_l=(-0.30, 0.46), hand_r=gesture(0.03),
              look=0.8)
        tu_at(272, h=424, expr="ngac", hand_l=(-0.30, 0.52),
              hand_r=(0.44, 0.66), look=0.8)
        cust_at(562, expr="cuoi", hand_l=(-0.46, 0.62), hand_r=(0.30, 0.44))
        mx = track(lt, [(0, 492), (2.2, 414), (8, 414)])
        my = 918 - abs(math.sin(t * 3.4)) * 26 * seg(lt, 2.4, 3.4)
        st.rolled_mat(mx, my, rot=math.sin(t * 3.4) * 7, scale=1.18,
                      unroll=seg(lt, 3.2, 5.6))
        if lt > 2.4:
            st.sparkles(mx, my - 40, t, n=5, rad=86, col=(110, 235, 220))
            st.question(272, 626, t)
        cam = (372, 764, lerp(1.12, 1.22, ease(u)))

    elif n == 16:
        # xe thật vẫn phơi nắng ngoài sân
        base_props(rack=0, parked=False, shade=96)
        st.shadow(112, 908, 170, 44)
        st.scooter((112, 908), 178, wheel=0.4)
        st.sun_patch(508, 1118, 470, 270, 100)
        st.shadow(446, 1156, 320, 58)
        st.scooter((446, 1156), 330, wheel=0.8)
        st.heat_waves(428, 884, t, n=4, wdt=190)
        st.sparkles(572, 920, t, n=5, rad=70)
        tu_at(142, expr="ngac", hand_l=(-0.32, 0.46), hand_r=(0.47, 0.70), look=0.9)
        na_at(268, h=394, expr="cuoi", hand_l=(-0.30, 0.48), hand_r=gesture(), look=0.8)
        st.cicadas(t)
        cam = (track(lt, [(0, 316), (4, 412), (9, 412)]), 800, 1.12)

    elif n == 17:
        # Bắp chìa bánh, bóng bánh hiện trên tường/kính
        base_props(rack=0, parked=True, shade=112)
        cake_k = seg(lt, 1.6, 4.2)
        if cake_k > 0:
            st.cake(420, 640, scale=0.7 + cake_k * 0.95,
                    shadow_col=(24, 28, 50, int(205 * cake_k)))
        tu_at(108, h=400, expr="cuoi", hand_l=(-0.30, 0.44), hand_r=(0.32, 0.54), look=0.8)
        bap_at(268, expr="cuoi", hand_l=(-0.34, 0.48), hand_r=(0.46, 0.71), look=0.8)
        st.cake(268 + 0.46 * 392, 1128 - 0.71 * 392 - 26, scale=0.92)
        shake = math.sin(t * 16) * 4 * seg(lt, 4.6, 5.6)
        cust_at(584 + shake, expr="tit", hand_l=(-0.38, 0.66), hand_r=(0.38, 0.66))
        if lt > 4.6:
            st.notes(584, 640, t, n=4, col=(70, 90, 140))
            st.sparkles(420, 640, t, n=6, rad=110, col=(110, 235, 220))
        cam = (372, 756, lerp(1.08, 1.17, ease(u)))

    elif n == 18:
        # Na kéo Bắp lùi vào mái hiên, vệt nắng bò tới chân rồi dừng
        base_props(rack=0, parked=True, shade=118)
        edge = track(lt, [(0, 800), (5.2, 592), (8, 592)])
        st.sun_wedge(edge, t)
        cust_at(596, expr="lo", hand_l=(-0.34, 0.56), hand_r=(0.30, 0.56), crouch=0.4)
        tu_at(122, expr="lo", hand_l=(-0.34, 0.52), hand_r=(0.38, 0.62), look=0.9)
        na_at(262, expr="lo", hand_l=(-0.30, 0.48), hand_r=(0.48, 0.60), look=0.9,
              wig=math.sin(t * 7))
        bap_gx = track(lt, [(0, 482), (2.6, 388), (8, 388)])
        bap_at(bap_gx, expr="ngac", hand_l=(-0.44, 0.60), hand_r=(0.40, 0.62),
               look=0.9, leg=math.sin(t * 12) * (1 - seg(lt, 2.4, 3.2)),
               squash=1.0 - seg(lt, 2.4, 3.2) * 0.03)
        st.cake(bap_gx + 0.40 * 392, 1128 - 0.62 * 392 - 24, scale=0.88)
        if lt > 4.6:
            st.sweat(262, 668, t, n=3)
            st.sweat(596, 668, t, n=3)
        cam = (380, 762, lerp(1.06, 1.14, ease(u)))

    elif n == 19:
        # khách bóng vẫy tay tan vào góc tối, gà đi ngang gật gù
        base_props(rack=0, parked=True, shade=118)
        rr_safe(st.d, [D(206), D(556), D(232), D(830)], radius=D(8),
                               fill=(16, 18, 34, 255))
        fade = seg(lt, 4.2, 7.4)
        cgx = lerp(512, 292, ease(seg(lt, 3.4, 7.4)))
        if fade < 0.98:
            cust_at(cgx, expr="cuoi", hand_l=(-0.32, 0.50), hand_r=wave(),
                    alpha=int(255 * (1 - fade)))
            st.sparkles(cgx, 820, t, n=5, rad=90, col=(110, 235, 220))
        tu_at(408, h=412, expr="cuoi", hand_l=wave((-0.38, 0.84)),
              hand_r=(0.32, 0.54), look=-0.6)
        na_at(574, h=396, expr="tit", hand_l=(-0.32, 0.54),
              hand_r=wave((0.38, 0.84), 1.2), look=-0.6)
        ro_gx = track(lt, [(0, 676), (8, 428)])
        st.rooster(ro_gx, 1172, 198, phase=t * 10, flip=True,
                   peck=0.35 + 0.3 * math.sin(t * 5), patch_alpha=120)
        cam = (366, 750, lerp(1.12, 1.04, ease(u)))

    elif n == 20:
        # ghi sổ chốt tập, xe trên mũ kêu bíp
        base_props(rack=0, parked=True, shade=112)
        bounce = abs(math.sin(t * 6)) * seg(lt, 4.4, 5.2)
        tu_at(292, h=432, expr="tit" if lt > 4.4 else "cuoi",
              hand_l=(-0.30, 0.50),
              hand_r=(0.30 + math.sin(t * 11) * 0.05, 0.50 + math.cos(t * 14) * 0.02),
              look=0.3, squash=1.0 + bounce * 0.025)
        st.counter(168, 516, 952, ledger_k=clamp(u * 1.3), write_t=t)
        na_at(566, h=400, expr="tit", hand_l=(-0.34, 0.62),
              hand_r=wave((0.38, 0.82), 0.8), look=-0.7)
        if lt > 4.4:
            bx, by = 292, 1128 - 432 - 150
            for i in range(3):
                rr = 44 + i * 30 + math.sin(t * 9) * 6
                st.d.arc([D(bx - rr), D(by - rr), D(bx + rr), D(by + rr)],
                         start=-160, end=-20, fill=(232, 64, 64, 225),
                         width=max(3, int(6 * S)))
            f = ImageFont.truetype(FONT_B, int(40 * S))
            st.d.text((D(bx + 118), D(by - 30)), "bíp!", font=f,
                      fill=(232, 64, 64, 255), stroke_width=3,
                      stroke_fill=(255, 255, 255, 255), anchor="mm")
            st.sparkles(430, 760, t, n=7, rad=110)
        cam = (366, 766, lerp(1.24, 1.05, ease(u)))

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
        txt = "XE06 • Khách thuê xe là một cái bóng — bản chờ giọng TTS"
        tw = d.textlength(txt, font=f)
        rr_safe(d, [(W - tw) / 2 - 12, 14, (W + tw) / 2 + 12, 46],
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
        rr_safe(d, [16, y0, W - 16, y1], radius=18, fill=(16, 20, 34, 208),
                            outline=(255, 255, 255, 70), width=2)
        col = SPEAKER_COLOR.get(speaker, (255, 255, 255))
        name = speaker.upper()
        nw = d.textlength(name, font=f_name) + 22
        rr_safe(d, [30, y0 + 10, 30 + nw, y0 + 38], radius=14, fill=col + (255,))
        d.text((41, y0 + 14), name, font=f_name, fill=(24, 28, 40, 255))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f_txt)
            d.text(((W - tw) / 2, y0 + 44 + i * 27), ln, font=f_txt,
                   fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 160))
    if t > 160.2:
        k = clamp((t - 160.2) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE06"
        tw = d.textlength(txt, font=f)
        rr_safe(d, [(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Mai khách bóng lại thuê sớm nhé!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- âm thanh synth
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(6)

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

    def engine(t0, dur, f0, f1, gain=0.24):
        """Máy bóng: trầm, vọng xa (ít hài cao)."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.42 * np.sin(2 * ph) + 0.16 * np.sin(3 * ph)
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += np.convolve(rng.standard_normal(length), np.ones(48) / 48, mode="same") * 0.22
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

    def steps(t0, count, gap=0.34, gain=0.20):
        for i in range(count):
            thump(t0 + i * gap, gain, 96)

    def arp(t0, notes, gap=0.13, gain=0.15, kind="pluck"):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, kind, decay=0.20), t0 + i * gap)

    def rustle(t0, dur=0.5, gain=0.16):
        add(noise(dur, gain, lp=5, decay=dur * 0.6), t0)

    def scratch(t0, dur=2.6, gain=0.10):
        for i in range(int(dur / 0.22)):
            add(noise(0.13, gain, lp=4, decay=0.06), t0 + i * 0.22)

    def jingle(t0):
        for i, f in enumerate((2093, 2637, 3136, 2637)):
            ting(t0 + i * 0.09, 0.09, f)

    def cicada(t0, dur, gain=0.05):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = np.sin(2 * np.pi * 4300 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 27 * tt))
        sig += 0.6 * np.sin(2 * np.pi * 5600 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * tt + 1))
        fade = int(0.4 * SR)
        e = np.ones(length)
        e[:fade] *= np.linspace(0, 1, fade)
        e[-fade:] *= np.linspace(1, 0, fade)
        add(sig * e * gain, t0)

    def brake(t0, dur=0.85, gain=0.20):
        add(tone(2100, 950, dur, gain, "saw", decay=dur * 0.7), t0)
        add(noise(dur, gain * 0.5, sweep=(6, 40), decay=dur * 0.7), t0)

    def poof(t0, gain=0.30):
        add(noise(0.55, gain, sweep=(70, 10), decay=0.25), t0)
        add(tone(300, 90, 0.4, gain * 0.7, "sine", decay=0.16), t0)

    def umbrella_pop(t0, gain=0.26):
        add(noise(0.10, gain, lp=8, decay=0.05), t0)
        boing(t0 + 0.03, gain * 0.8)

    def cluck(t0, gain=0.20):
        for i in range(3):
            add(tone(620, 380, 0.09, gain, "square", decay=0.05), t0 + i * 0.16)

    def crow(t0, gain=0.24):
        # gáy synth: vuốt tần số saw + formant
        for (dt, f0, f1, dur) in [(0, 660, 980, 0.22), (0.24, 980, 1240, 0.30),
                                  (0.56, 1240, 760, 0.42)]:
            add(tone(f0, f1, dur, gain, "saw", decay=dur * 0.8), t0 + dt)
            add(tone(f0 * 2.02, f1 * 2.02, dur, gain * 0.35, "sine", decay=dur * 0.8),
                t0 + dt)

    def creak(t0, dur=1.6, gain=0.10):
        add(tone(240, 390, dur, gain, "saw", decay=dur * 0.9), t0)

    # ---------- nhạc nền theo đoạn (mood: 0 nhẹ 1 vui 2 dồn 3 căng 4 xiếc 5 rờn rợn vui)
    sections = [(0, 12, 100, 0.80, 5), (12, 31, 108, 0.72, 0), (31, 48, 132, 0.95, 2),
                (48, 65, 92, 0.78, 3), (65, 82, 118, 0.90, 1), (82, 99, 126, 0.90, 4),
                (99, 116, 130, 0.95, 2), (116, 141, 104, 0.72, 0), (141, 149, 88, 0.62, 3),
                (149, 164, 112, 0.90, 1)]
    chords_maj = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
                  (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]      # C G Am F
    roots_maj = [130.8, 98.0, 110.0, 87.3]
    chords_min = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6),
                  (261.6, 329.6, 392.0), (196.0, 246.9, 293.7)]      # Am F C G
    roots_min = [110.0, 87.3, 130.8, 98.0]
    penta = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    penta_min = [440.0, 523.3, 587.3, 659.3, 784.0, 880.0]
    mel_rng = np.random.default_rng(11)
    for (ts, te, bpm, gain, mood) in sections:
        minor = mood in (3, 5)
        chords = chords_min if minor else chords_maj
        roots = roots_min if minor else roots_maj
        scale = penta_min if minor else penta
        beat = 60.0 / bpm
        bar = beat * 4
        tcur = ts
        bar_i = 0
        while tcur < te - 0.2:
            ci = bar_i % 4
            for f in chords[ci]:
                add(tone(f, f, min(bar, te - tcur), 0.055 * gain, "sine"), tcur)
            for b in range(4):
                tb = tcur + b * beat
                if tb >= te:
                    break
                add(tone(roots[ci] * (2 if b == 3 and mood >= 2 else 1),
                         roots[ci], beat * 0.9, 0.20 * gain, "pluck", decay=beat * 0.6), tb)
                if mood in (3, 5):
                    thump(tb, 0.30 * gain, 55)
                else:
                    thump(tb, 0.30 * gain if b in (0, 2) else 0.16 * gain, 68)
                    add(noise(0.05, 0.10 * gain, lp=2, decay=0.02), tb + beat / 2)
            if mood == 5:
                # theremin rờn rợn vui trượt nốt
                if bar_i % 2 == 0:
                    f0 = scale[int(mel_rng.integers(0, len(scale)))]
                    add(tone(f0, f0 * 1.189, bar * 0.9, 0.075 * gain, "sine"), tcur)
                if mel_rng.random() < 0.7:
                    add(tone(1568, 1568, 0.4, 0.05 * gain, "sine", decay=0.25),
                        tcur + beat * 2.5)
            elif mood == 3:
                add(tone(392, 466, bar * 0.95, 0.09 * gain, "saw"), tcur)
            else:
                steps_n = 8 if mood >= 2 else 4
                for s_i in range(steps_n):
                    tm = tcur + s_i * bar / steps_n
                    if tm >= te or mel_rng.random() < 0.30:
                        continue
                    f = scale[int(mel_rng.integers(0, len(scale)))]
                    if mood == 4:
                        f *= 1.189 if s_i % 2 else 1.0
                    add(tone(f, f, bar / steps_n * 0.95, 0.105 * gain, "pluck",
                             decay=0.22), tm)
            tcur += bar
            bar_i += 1

    # ---------- SFX theo cảnh
    rustle(0.5, 0.7, 0.20)                                  # tiền sột soạt
    rustle(1.7, 0.5, 0.15)
    add(tone(880, 622, 0.8, 0.07, "sine"), 1.1)             # rờn rợn
    cicada(3.5, 8.0, 0.028)
    add(noise(0.7, 0.10, sweep=(60, 14)), 4.2)              # khách vẫy/vọng
    steps(12.7, 6, 0.34, 0.17)                              # Tú chạy ra nắng
    cicada(13.0, 7.5, 0.045)
    scratch(21.6, 4.4, 0.10)                                # Na ghi sổ
    jingle(25.6)                                            # chìa khóa
    ting(26.6, 0.17)                                        # bóng xe hiện
    engine(28.6, 2.2, 46, 58, 0.18)                         # máy bóng nổ trầm
    engine(31.3, 6.6, 58, 118, 0.26)                        # phóng theo bóng cây
    add(noise(3.6, 0.15, sweep=(80, 12)), 32.0)
    cicada(39.2, 8.6, 0.062)                                # ve trưa kêu to
    brake(42.9, 0.9, 0.22)                                  # thắng gấp rìa mảng tối
    thump(43.9, 0.34, 70)
    add(tone(466, 622, 1.1, 0.10, "saw"), 48.4)             # căng: kẹt nắng
    cicada(48.5, 7.2, 0.055)
    steps(56.5, 7, 0.30, 0.20)                              # Tú lao ra
    poof(59.4, 0.32)                                        # tay xuyên qua bóng
    boing(60.0, 0.30, up=False)
    ting(68.4, 0.19)                                        # nảy ý tưởng
    arp(68.6, [784, 988, 1175], 0.15, 0.13)
    for i, tp in enumerate((74.0, 75.6, 77.2, 78.8, 80.4)):  # bung dãy ô
        umbrella_pop(tp, 0.27)
        steps(tp - 0.5, 2, 0.3, 0.13)
    ting(81.2, 0.16)
    engine(82.4, 3.4, 70, 112, 0.24)                        # khách chạy cầu bóng
    cluck(85.2, 0.22)                                       # gà cục tác
    brake(85.5, 0.8, 0.20)
    thump(86.4, 0.30, 72)
    add(noise(0.6, 0.13, sweep=(50, 12)), 90.6)             # Tú vẫy đuổi gà
    crow(92.0, 0.25)                                        # gà gáy thách thức
    crow(95.2, 0.22)
    creak(100.4, 1.8, 0.11)                                 # nghiêng ô cót két
    ting(102.8, 0.18)                                       # dải tối liền lại
    engine(104.2, 2.4, 52, 84, 0.20)
    engine(107.4, 6.2, 66, 124, 0.26)                       # phóng về quầy
    add(noise(3.2, 0.14, sweep=(80, 12)), 108.0)
    brake(113.6, 0.6, 0.13)
    arp(114.2, [659, 784, 988, 1175], 0.15, 0.14)           # nhẹ nhõm
    rustle(117.0, 1.1, 0.15)                                # vải cuộn bóng xe
    boing(119.2, 0.26)
    boing(120.8, 0.22)
    cicada(124.4, 8.2, 0.058)                               # sân nắng, xe phơi
    add(noise(6.5, 0.045, lp=3), 125.0)                     # hơi nóng xì xèo
    steps(133.6, 4, 0.32, 0.15)                             # Bắp tới
    ting(136.6, 0.14)
    arp(138.2, [988, 1175, 988, 1318], 0.14, 0.13)          # cười khúc khích (nhạc)
    add(tone(330, 440, 4.6, 0.07, "saw"), 142.0)            # vệt nắng bò tới
    thump(147.6, 0.30, 64)                                  # vệt nắng dừng, nín thở
    add(noise(1.4, 0.10, sweep=(14, 60)), 150.0)            # bóng tan vào tối
    add(tone(784, 392, 1.8, 0.08, "sine"), 150.2)
    cluck(153.4, 0.18)
    cluck(155.4, 0.15)
    scratch(157.6, 2.8, 0.10)                               # Tú ghi sổ
    honk(161.3, 0.24, count=1)                              # xe trên mũ bíp
    honk(162.1, 0.20, count=1)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.4, 0.13, "pluck", decay=1.0), 161.6)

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
    st = Stage()
    st.sun(618, 138, 52, 1.0, 0.5)
    st.patch(430, 920, 560, 230, (28, 38, 78, 132))
    st.shadow(112, 908, 170, 44)
    st.scooter((112, 908), 178, wheel=0.4)
    st.umbrella_rack(648, 956, 5)
    st.umbrella(652, 1148, 316, (232, 64, 64, 255), 1.0, tilt=-10)
    st.shadow_scooter((508, 1148), 300, wheel=0.8)
    st.shadow_person(596, 1136, 424, expr="cuoi", hand_l=(-0.32, 0.48),
                     hand_r=(0.38, 0.86))
    st.tu(258, 1188, 528, expr="ngac", hand_l=(-0.37, 0.66), hand_r=(0.40, 0.80),
          blink=0.0, look=0.8, scarf=0.4)
    st.money(258 - 0.37 * 528, 1188 - 0.66 * 528 - 34, rot=-16, scale=1.05)
    st.sparkles(508, 880, 1.3, n=7, rad=104, col=(110, 235, 220))
    st.rooster(128, 1212, 196, phase=1.2, puff=0.6, patch_alpha=150)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    rr_safe(d, [36, 40, 1044, 404], radius=44, fill=(16, 20, 34, 255),
                        outline=(110, 235, 220, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 104)
    for i, (txt, col) in enumerate((("KHÁCH THUÊ XE", (110, 235, 220)),
                                    ("LÀ CÁI BÓNG!", (255, 255, 255)))):
        tw = d.textlength(txt, font=f1)
        while tw > 940:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
            tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 78 + i * 150), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    rr_safe(d, [36, 428, 286, 514], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 442), "XE06", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Xe chỉ chạy trong bóng tối?!"
    tw = d.textlength(txt, font=f3)
    rr_safe(d, [1080 - tw - 76, 1718, 1044, 1806], radius=30,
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
            [(sc["start"] + sc["end"]) / 2 for sc in SCENES]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
