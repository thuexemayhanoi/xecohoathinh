"""Render tron tap XE44 "Dan muoi me xe dien" (158s, 18 canh, kich-ban/XE44.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE37).
Gag: muoi hut dien o o sac xe dien se phat sang theo mau den xe (vang);
den nhap nhay keo ca dan vao leu Tu sang nhu den long; Na dat den xe mini
canh bien chi loi, muoi thanh den duong soi loi mon; chot muoi pin yeu dau
tren mui Tu, Tu hat hoi.
Am thanh: NHAC-044 + SFX-173..176 ke thua xe44 + SFX synth muoi vo ve/
de men rung dem/den nhap nhay/o sac hum/keo khoa leu/buoc chan co/hat hoi.
GIONG THOAI: HOLD cho TTS. Ke thua Stage/sprites tu render_xe14 (tu.py/chars.py).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt> | seo <out.json>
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
import render_xe14 as B
from render_xe14 import Stage, blink_at, FONT_B, FONT_R, W, H, FPS, S, D
from tu import OUTLINE
from render_xe01 import clamp, lerp, ease, seg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE44.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác kiểm lâm": (120, 230, 170)}
RED = (232, 64, 64, 255)
CREAM = (255, 248, 230, 255)
GLOW = (255, 214, 64)          # mau den xe vang
GLOW2 = (255, 236, 150)
TEAL = (13, 178, 160, 255)
GREEN = (64, 190, 110, 255)
BROWN = (140, 96, 58, 255)


def blend(col, a, bg=(26, 54, 68)):
    """Tron mau glow voi nen dem (Stage draw thay alpha, khong blend)."""
    k = clamp(a / 255.0)
    return tuple(int(lerp(bg[i], col[i], k)) for i in range(3)) + (255,)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="edge"):
    """edge: bia rung o sac | camp: bai trai leu | trail: loi mon trong rung."""
    def make():
        img = Image.new("RGB", (W, H), (18, 26, 64))
        d = ImageDraw.Draw(img, "RGBA")

        def rr(x0, y0, x1, y1, r, fill, outline=OUTLINE, ow=3):
            d.rounded_rectangle([D(x0), D(y0), D(x1), D(y1)], radius=D(r),
                                fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=OUTLINE, ow=3):
            d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def sign(cx, cy, txt, fill, size=30):
            f = ImageFont.truetype(FONT_B, int(size * S))
            tw = d.textlength(txt, font=f) / S
            rr(cx - tw / 2 - 22, cy - size * 0.85, cx + tw / 2 + 22,
               cy + size * 0.85, 15, fill, OUTLINE, 3)
            d.text((D(cx), D(cy)), txt, font=f, anchor="mm",
                   fill=(255, 255, 255, 255))

        def pine(x, base, h, col, trunk=(92, 64, 42, 255)):
            d.rectangle([D(x - h * 0.035), D(base - h * 0.16),
                         D(x + h * 0.035), D(base)], fill=trunk, outline=OUTLINE)
            for i in range(3):
                wdt = h * (0.34 - i * 0.075)
                yb = base - h * (0.10 + i * 0.27)
                yt = yb - h * 0.42
                d.polygon([(D(x - wdt), D(yb)), (D(x), D(yt)),
                           (D(x + wdt), D(yb))], fill=col, outline=OUTLINE)

        # troi dem + sao + trang
        for i in range(24):
            k = i / 23
            c = tuple(int(lerp(a, b, k)) for a, b in
                      zip((16, 24, 66), (44, 76, 104)))
            d.rectangle([0, int(D(902) * i / 24), W, int(D(902) * (i + 1) / 24) + 1],
                        fill=c)
        for i in range(52):
            x = (i * 167 + 40) % 700 + 10
            y = (i * 89) % 400 + 34
            r = 2.5 + (i % 3)
            el(x - r, y - r, x + r, y + r, (255, 246, 205, 220), outline=None)
        mx, my, mr = 616, 158, 52
        el(mx - mr - 28, my - mr - 28, mx + mr + 28, my + mr + 28,
           (255, 240, 180, 44), outline=None)
        el(mx - mr, my - mr, mx + mr, my + mr, (255, 242, 196, 255), OUTLINE, 3)
        for (dx, dy, r) in ((-18, -12, 11), (16, 14, 14), (24, -24, 8)):
            el(mx + dx - r, my + dy - r, mx + dx + r, my + dy + r,
               (238, 222, 168, 255), outline=None)
        # doi xa + thong xa
        d.polygon([(D(-40), D(902)), (D(200), D(660)), (D(460), D(902))],
                  fill=(24, 66, 70, 255), outline=OUTLINE)
        d.polygon([(D(300), D(902)), (D(560), D(630)), (D(770), D(902))],
                  fill=(28, 78, 76, 255), outline=OUTLINE)
        for i in range(9):
            x = 30 + i * 84 + (22 if i % 2 else 0)
            pine(x, 902, 330 + (i * 61) % 170, (30, 104, 84, 255))
        if variant == "camp":
            sign(212, 168, "BÃI TRẠI BÌA RỪNG", (24, 120, 84, 255), 28)
            # leu nho xa hai ben + day den trai
            for (x, col) in ((96, (64, 140, 200, 255)), (628, (232, 140, 60, 255))):
                d.polygon([(D(x - 92), D(902)), (D(x), D(742)), (D(x + 92), D(902))],
                          fill=col, outline=OUTLINE)
                d.polygon([(D(x - 30), D(902)), (D(x), D(812)), (D(x + 30), D(902))],
                          fill=(30, 34, 52, 255), outline=OUTLINE)
            d.line([(D(30), D(520)), (D(360), D(576)), (D(690), D(520))],
                   fill=OUTLINE, width=3)
            for i in range(7):
                x = 70 + i * 96
                y = 540 + int(30 * math.sin(i / 6 * math.pi))
                el(x - 13, y, x + 13, y + 26,
                   ((255, 198, 26, 255), (232, 100, 100, 255),
                    (100, 220, 200, 255))[i % 3], OUTLINE, 2)
        elif variant == "trail":
            sign(216, 168, "LỐI MÒN TRONG RỪNG", (24, 120, 84, 255), 27)
            for (x, h) in ((52, 560), (668, 600), (126, 470), (600, 500)):
                pine(x, 910, h, (22, 88, 66, 255))
        else:
            sign(198, 168, "BÌA RỪNG • CẮM TRẠI", (24, 120, 84, 255), 27)
            for (x, h) in ((46, 540), (676, 580)):
                pine(x, 910, h, (22, 88, 66, 255))
        # mat dat co + loi mon / khoang trong
        d.rectangle([0, D(902), W, H], fill=(40, 96, 66, 255))
        if variant == "trail":
            d.polygon([(D(288), D(902)), (D(448), D(902)), (D(640), H),
                       (D(90), H)], fill=(196, 172, 130, 255), outline=OUTLINE)
            for i in range(5):
                y = 950 + i * 64
                d.line([(D(330 - i * 40), D(y)), (D(410 + i * 40), D(y))],
                       fill=(168, 144, 104, 255), width=4)
        else:
            el(60, 930, 660, 1150, (54, 116, 78, 255), outline=None)
            el(150, 980, 570, 1120, (196, 172, 130, 160), outline=None)
        for i in range(26):  # co + hoa dem
            x = (i * 149) % 700 + 12
            y = 924 + (i * 67) % 320
            if variant == "trail" and 150 < x < 580 and y < 1100:
                continue
            d.line([(D(x), D(y)), (D(x - 6), D(y - 24))],
                   fill=(84, 198, 120, 255), width=4)
            d.line([(D(x), D(y)), (D(x + 7), D(y - 26))],
                   fill=(64, 178, 108, 255), width=4)
            if i % 4 == 0:
                el(x - 5, y - 34, x + 5, y - 24, (255, 214, 120, 255),
                   outline=None)
        return img.convert("RGBA")
    return B.cached((f"bg44{variant}",), make)


# ---------------------------------------------------------------- dao cu
def mosquito(st, x, y, s=1.0, glow=1.0, t=0.0, flip=1, dim=False):
    """Muoi: bung phat sang vang nhu den xe, canh dap, voi dai, chan que."""
    g = clamp(glow)
    col = GLOW if not dim else (255, 170, 90)
    if g > 0.03:
        r = (36 + 15 * math.sin(t * 5 + x)) * s
        st.el(x - r, y - r, x + r, y + r, blend(col, 112 * g), outline=None)
        r2 = r * 0.58
        st.el(x - r2, y - r2, x + r2, y + r2, blend(GLOW2, 155 * g),
              outline=None)
    flap = abs(math.sin(t * 34 + x * 0.7 + y))
    for sgn in (-1, 1):  # canh trong cheo len sau, dap nhanh
        tipx = x - flip * (30 + 12 * flap) * s + sgn * 7 * s
        tipy = y - (30 + 20 * flap) * s
        st.poly([(x, y - 8 * s), (tipx, tipy),
                 (tipx + flip * 16 * s, tipy + 13 * s),
                 (x + flip * 8 * s, y - 2 * s)],
                blend((215, 238, 255), 165), outline=None)
    # chan que
    for i, dx in enumerate((-14, 0, 14)):
        st.line([(x + dx * s, y + 8 * s),
                 (x + (dx - 12) * s, y + 34 * s),
                 (x + (dx - 22) * s, y + 52 * s)], OUTLINE, max(2, int(3.2 * s)))
    # bung thon dai phat sang (sau) + nguc + dau + voi
    belly = tuple(int(lerp(a, b, g)) for a, b in zip((90, 84, 96), col)) + (255,)
    st.poly([(x - flip * 4 * s, y - 15 * s), (x - flip * 30 * s, y - 17 * s),
             (x - flip * 50 * s, y - 7 * s), (x - flip * 52 * s, y + 5 * s),
             (x - flip * 30 * s, y + 16 * s), (x - flip * 4 * s, y + 16 * s)],
            belly, OUTLINE)
    for i in range(3):
        xx = x - flip * (17 + i * 12) * s
        st.line([(xx, y - 12 * s), (xx, y + 13 * s)],
                (120, 92, 40, 255) if g > 0.4 else OUTLINE, max(2, int(3 * s)))
    st.el(x - 13 * s, y - 14 * s, x + 15 * s, y + 14 * s,
          (70, 66, 84, 255), OUTLINE, 2)
    hx = x + flip * 20 * s
    st.el(hx - 12 * s, y - 13 * s, hx + 12 * s, y + 11 * s,
          (84, 78, 100, 255), OUTLINE, 2)
    st.el(hx + flip * 2 * s - 5 * s, y - 8 * s, hx + flip * 2 * s + 5 * s,
          y + 2 * s, (40, 36, 52, 255), outline=None)  # mat
    st.line([(hx + flip * 10 * s, y + 2 * s),
             (hx + flip * 44 * s, y + 8 * s)], OUTLINE, max(2, int(3.6 * s)))
    for sgn in (-1, 1):  # rau
        st.line([(hx + flip * 6 * s, y - 10 * s),
                 (hx + flip * 22 * s, y - (24 + sgn * 5) * s)],
                OUTLINE, max(2, int(2.6 * s)))
    return hx + flip * 44 * s, y + 8 * s  # dau voi


def swarm_orbit(st, cx, cy, t, n=8, rx=150, ry=86, glow=1.0, s=0.8, speed=1.0):
    for i in range(n):
        a = t * speed * 1.5 + i * 2 * math.pi / n
        x = cx + math.cos(a) * rx
        y = cy + math.sin(a) * ry + math.sin(t * 6 + i * 2) * 8
        mosquito(st, x, y, s=s, glow=glow * (0.75 + 0.25 * math.sin(t * 4 + i)),
                 t=t + i, flip=1 if math.cos(a + 1.57) > 0 else -1)


def swarm_trail(st, t, n=9, glow=1.0, s=0.78):
    """Muoi xep hang sang doc loi mon (tu xa toi gan)."""
    for i in range(n):
        k = i / max(1, n - 1)
        x = lerp(398, 150, k) + math.sin(t * 3 + i * 1.7) * 10 + (66 if i % 2 else -66) * (0.4 + k)
        y = lerp(884, 1076, k) + math.cos(t * 4 + i * 2) * 7
        mosquito(st, x, y, s=s * (0.65 + 0.55 * k), glow=glow, t=t + i,
                 flip=1 if i % 2 else -1)


def charger(st, cx, base, t, pct=72, blink=True):
    """O sac xe dien: tru + man hinh % + 4 o cam + tia set + den LED."""
    w, h = 128, 300
    st.shadow(cx, base, 170)
    st.rr(cx - w / 2, base - h, cx + w / 2, base, 20, (52, 120, 150, 255),
          OUTLINE, 3)
    st.rr(cx - w / 2 + 12, base - h + 16, cx + w / 2 - 12, base - h + 96, 12,
          (20, 34, 48, 255), OUTLINE, 2)
    st.text(cx, base - h + 44, "SẠC XE ĐIỆN", 16, (140, 240, 220, 255))
    st.text(cx, base - h + 76, f"{int(pct)}%", 34, GLOW + (255,))
    # tia set
    st.poly([(cx + 7, base - h + 104), (cx - 15, base - h + 146),
             (cx - 1, base - h + 146), (cx - 10, base - h + 182),
             (cx + 19, base - h + 132), (cx + 3, base - h + 132)],
            GLOW + (255,), OUTLINE)
    sockets = []
    for i in range(4):
        sx = cx - 36 + (i % 2) * 72
        sy = base - 138 + (i // 2) * 54
        st.rr(sx - 24, sy - 20, sx + 24, sy + 20, 9, CREAM, OUTLINE, 2)
        for dx in (-9, 9):
            st.el(sx + dx - 4, sy - 6, sx + dx + 4, sy + 6, OUTLINE,
                  outline=None)
        sockets.append((sx, sy))
    led = (120, 255, 160, 255) if (not blink or math.sin(t * 6) > -0.2) \
        else (70, 120, 90, 255)
    st.el(cx - 10, base - h - 14, cx + 10, base - h + 6, led, OUTLINE, 2)
    return sockets


def e_scooter(st, cx, base, L, t, lamp="on", cable_to=None):
    """Xe dien: scooter ke thua + den pha sang/nhap nhay + day sac."""
    st.scooter(cx, base, L, t=t)
    hx, hy = cx + 0.355 * L, base - 0.71 * L
    on = lamp == "on" or (lamp == "blink" and math.sin(t * 7) > -0.1)
    if on:
        st.poly([(hx, hy - 14), (hx + 0.52 * L, hy - 44), (hx + 0.52 * L, hy + 62),
                 (hx, hy + 18)], blend(GLOW, 72), outline=None)
        st.el(hx - 34, hy - 34, hx + 34, hy + 34, blend(GLOW2, 130), outline=None)
    st.el(hx - 17, hy - 17, hx + 17, hy + 17,
          GLOW + (255,) if on else (150, 150, 140, 255), OUTLINE, 3)
    st.el(hx - 7, hy - 7, hx + 7, hy + 7, (255, 252, 230, 255), outline=None)
    if cable_to:  # day sac tu o sac toi xe
        x0, y0 = cable_to
        x1, y1 = cx - 0.08 * L, base - 0.42 * L
        pts = [(lerp(x0, x1, k / 16),
                lerp(y0, y1, k / 16) + math.sin(k / 16 * math.pi) * 56)
               for k in range(17)]
        st.line(pts, OUTLINE, 9)
        st.line(pts, (40, 44, 58, 255), 5)
        st.rr(x1 - 14, y1 - 18, x1 + 14, y1 + 12, 7, RED, OUTLINE, 2)
    return hx, hy


def tent(st, cx, base, t, w=330, glow=0.0, col=(64, 150, 190, 255),
         door_open=0.0, label=None):
    """Leu tam giac; glow>0 sang nhu den long, bong muoi ben trong."""
    h = w * 0.82
    g = clamp(glow)
    if g > 0.30:
        r = w * 0.66
        st.el(cx - r, base - h - r * 0.42, cx + r, base + 26,
              blend(GLOW, 88 * g), outline=None)
    body = tuple(int(lerp(a, b, g * 0.85)) for a, b in
                 zip(col[:3], (255, 196, 84))) + (255,)
    st.shadow(cx, base, w * 1.05)
    st.poly([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)], body,
            OUTLINE)
    st.poly([(cx - w / 2, base), (cx, base - h), (cx - w * 0.16, base)],
            tuple(int(c * 0.82) for c in body[:3]) + (255,), outline=None)
    dw = w * 0.30
    door_col = tuple(int(lerp(a, b, g)) for a, b in
                     zip((26, 32, 50), (255, 226, 140))) + (255,)
    st.poly([(cx - dw / 2, base), (cx, base - h * 0.62), (cx + dw / 2, base)],
            door_col, OUTLINE)
    if door_open > 0.03:  # cua mo lech sang phai
        st.poly([(cx, base - h * 0.62), (cx + dw / 2, base),
                 (cx + dw * (0.5 + 0.42 * door_open), base)],
                tuple(int(c * 0.8) for c in body[:3]) + (255,), OUTLINE)
    st.line([(cx, base - h), (cx, base - h - 44)], OUTLINE, 5)
    flap = math.sin(t * 5) * 7
    st.poly([(cx, base - h - 44), (cx + 56, base - h - 32 + flap),
             (cx, base - h - 18)], RED, OUTLINE)
    for sgn in (-1, 1):  # day neo + coc
        st.line([(cx + sgn * w * 0.34, base - h * 0.34),
                 (cx + sgn * w * 0.62, base)], OUTLINE, 3)
    if g > 0.25:  # bong muoi bay trong leu sang
        for i in range(5):
            x = cx + math.sin(t * 2.6 + i * 2.2) * w * 0.26
            y = base - h * 0.34 - (i % 3) * h * 0.14 + math.cos(t * 3.4 + i) * 9
            mosquito(st, x, y, s=0.52, glow=0.25, t=t + i,
                     flip=1 if i % 2 else -1)
    if label:
        st.text(cx, base - 26, label, 25, (255, 240, 205, 255), stroke=3)
    return cx, base - h


def signpost(st, cx, base, t, lamp=False, lamp_blink=False):
    """Bien chi loi go: 2 mui ten + den mini tren dinh (neu co)."""
    st.shadow(cx, base, 120)
    st.rr(cx - 13, base - 330, cx + 13, base, 8, BROWN, OUTLINE, 3)
    st.poly([(cx - 118, base - 322), (cx + 88, base - 322),
             (cx + 130, base - 292), (cx + 88, base - 262),
             (cx - 118, base - 262)], (245, 214, 150, 255), OUTLINE)
    st.text(cx - 8, base - 292, "LỐI MÒN →", 30, (90, 58, 30, 255))
    st.poly([(cx + 104, base - 238), (cx - 76, base - 238),
             (cx - 118, base - 210), (cx - 76, base - 182),
             (cx + 104, base - 182)], (196, 226, 180, 255), OUTLINE)
    st.text(cx + 6, base - 210, "← BÃI TRẠI", 27, (36, 92, 54, 255))
    top = base - 330
    if lamp:
        mini_lamp(st, cx, top - 34, t, blink=lamp_blink, s=1.0)
    return cx, top


def mini_lamp(st, cx, cy, t, blink=False, s=1.0):
    """Den xe mini thao tu mu Tu: than tron vang, quai, quang sang."""
    on = not blink or math.sin(t * 7) > -0.1
    if on:
        r = 62 * s
        st.el(cx - r, cy - r, cx + r, cy + r, blend(GLOW, 92), outline=None)
    st.arc(cx - 22 * s, cy - 44 * s, cx + 22 * s, cy - 6 * s, 180, 360,
           OUTLINE, max(3, int(6 * s)))
    st.el(cx - 30 * s, cy - 30 * s, cx + 30 * s, cy + 30 * s,
          GLOW + (255,) if on else (160, 155, 140, 255), OUTLINE, 3)
    st.el(cx - 13 * s, cy - 13 * s, cx + 13 * s, cy + 13 * s,
          (255, 252, 230, 255), outline=None)
    st.rr(cx - 20 * s, cy + 26 * s, cx + 20 * s, cy + 40 * s, 6,
          (52, 58, 74, 255), OUTLINE, 2)


def ranger(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0,
           notebook=0.0, shade=0.0, flashlight=0.0):
    """Bac kiem lam = tho + mu rong vanh xanh + ao gile xanh + so tay/den pin."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.35), look=look, squash=squash)
    # gile xanh kiem lam de len than
    st.rr(gx - h * 0.125, gy - h * 0.64, gx + h * 0.125, gy - h * 0.34, 14,
          (46, 130, 84, 255), OUTLINE, 3)
    st.line([(gx, gy - h * 0.64), (gx, gy - h * 0.34)], (30, 96, 62, 255), 6)
    for sgn in (-1, 1):
        st.rr(gx + sgn * h * 0.085 - h * 0.045, gy - h * 0.50,
              gx + sgn * h * 0.085 + h * 0.045, gy - h * 0.38, 6,
              (36, 110, 70, 255), OUTLINE, 2)
    st.el(gx - h * 0.085 - 11, gy - h * 0.615, gx - h * 0.085 + 11,
          gy - h * 0.565, GLOW + (255,), OUTLINE, 2)  # huy hieu
    top = gy - h * squash
    hw = h * 0.30
    st.el(gx - hw, top - h * 0.035, gx + hw, top + h * 0.075,
          (36, 110, 70, 255), OUTLINE, 3)  # vanh mu
    st.d.pieslice([D(gx - hw * 0.72), D(top - h * 0.14), D(gx + hw * 0.72),
                   D(top + h * 0.10)], start=180, end=360,
                  fill=(52, 146, 94, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - hw * 0.72, top - h * 0.015, gx + hw * 0.72, top + h * 0.045,
          8, BROWN, OUTLINE, 2)
    sgn = 1 if look >= 0 else -1
    if shade > 0.03:  # tay che mat vi leu sang choi
        hx2 = gx + sgn * h * 0.16
        hy2 = top + h * 0.16
        st.line([(gx + sgn * h * 0.20, gy - h * 0.58), (hx2, hy2)],
                (248, 190, 150, 255), int(h * 0.075))
        st.rr(hx2 - h * 0.13, hy2 - h * 0.045, hx2 + h * 0.13,
              hy2 + h * 0.045, 12, (248, 190, 150, 255), OUTLINE, 2)
    if notebook > 0.03:
        nx, ny = gx + sgn * h * 0.40, gy - h * 0.52
        st.rr(nx - 52, ny - 66, nx + 52, ny + 66, 10, CREAM, OUTLINE, 3)
        st.line([(nx, ny - 66), (nx, ny + 66)], (200, 180, 150, 255), 4)
        st.text(nx, ny - 40, "MUỖI ĐÈN", 20, (36, 92, 54, 255))
        for i in range(3):
            st.line([(nx - 38, ny - 8 + i * 26), (nx + 38, ny - 8 + i * 26)],
                    (150, 160, 175, 255), 4)
        px = nx + 24 + math.sin(t * 7) * 12  # but ghi
        st.line([(px, ny + 30), (px + 26, ny - 22)], RED, 8)
    if flashlight > 0.03:
        fx, fy = gx + sgn * h * 0.38, gy - h * 0.50
        st.poly([(fx, fy - 12), (fx + sgn * 190, fy - 58),
                 (fx + sgn * 190, fy + 66), (fx, fy + 16)],
                blend((255, 240, 180), 80), outline=None)
        st.rr(min(fx, fx + sgn * 44), fy - 15, max(fx, fx + sgn * 44),
              fy + 15, 7, (52, 58, 74, 255), OUTLINE, 2)
        st.el(fx + sgn * 44 - 12, fy - 13, fx + sgn * 44 + 12, fy + 13,
              GLOW2 + (255,), OUTLINE, 2)


def pillow(st, cx, cy, t, s=1.0):
    bob = math.sin(t * 5) * 4
    st.rr(cx - 62 * s, cy - 40 * s + bob, cx + 62 * s, cy + 40 * s + bob,
          26 * s, (255, 240, 246, 255), OUTLINE, 3)
    st.text(cx, cy + bob, "♥", int(40 * s), (245, 110, 150, 255))


def campfire(st, cx, base, t, s=1.0):
    for i in range(6):
        a = i * math.pi / 3
        x, y = cx + math.cos(a) * 62 * s, base + math.sin(a) * 16 * s
        st.el(x - 20 * s, y - 13 * s, x + 20 * s, y + 13 * s,
              (130, 134, 148, 255), OUTLINE, 2)
    for sgn in (-1, 1):
        st.line([(cx - 44 * s, base + 4), (cx + 44 * s, base - 16 * s)],
                BROWN, int(13 * s))
        st.line([(cx + 44 * s, base + 4), (cx - 44 * s, base - 16 * s)],
                (110, 74, 44, 255), int(13 * s))
    fl = 1 + 0.16 * math.sin(t * 9)
    st.el(cx - 56 * s, base - 126 * s, cx + 56 * s, base - 12 * s,
          blend((255, 170, 70), 60), outline=None)
    st.poly([(cx - 34 * s, base - 8), (cx, base - 100 * s * fl),
             (cx + 34 * s, base - 8)], (245, 130, 40, 255), outline=None)
    st.poly([(cx - 19 * s, base - 8), (cx, base - 66 * s * fl),
             (cx + 19 * s, base - 8)], (255, 198, 64, 255), outline=None)


def hearts(st, cx, cy, t, n=5):
    for i in range(n):
        k = (t * 0.5 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 56 + math.sin(t * 2.4 + i * 2) * 10
        y = cy - k * 126
        s = 12 + 7 * math.sin(k * math.pi)
        col = (245, 110, 150, int(235 * (1 - k * 0.55)))
        st.el(x - s, y - s * 0.8, x, y + s * 0.35, col, outline=None)
        st.el(x, y - s * 0.8, x + s, y + s * 0.35, col, outline=None)
        st.poly([(x - s * 0.92, y), (x + s * 0.92, y), (x, y + s * 1.25)],
                col, outline=None)


def fireflies(st, t, n=14, y0=430, y1=980):
    for i in range(n):
        k = (t * 0.15 + i / n) % 1.0
        x = 36 + ((i * 173) % 648) + math.sin(t * 2.1 + i * 2.3) * 22
        y = lerp(y1, y0, k) + math.cos(t * 2.8 + i) * 14
        a = int(110 + 100 * math.sin(t * 4.4 + i * 1.9))
        st.el(x - 8, y - 8, x + 8, y + 8, (190, 255, 170, max(26, a // 3)),
              outline=None)
        st.el(x - 3.5, y - 3.5, x + 3.5, y + 3.5,
              (220, 255, 200, max(50, a)), outline=None)


def zzz(st, cx, cy, t, n=3):
    for i in range(n):
        k = (t * 0.42 + i / n) % 1.0
        st.text(cx + k * 54, cy - k * 104, "Z", 28 + k * 30,
                (160, 200, 255, int(235 * (1 - k * 0.6))), stroke=2)


def light_trail(st, pts, t, col=GLOW):
    """Vet sang uon luon theo duong bay cua dan muoi."""
    st.line(pts, blend(col, 130), 13)
    st.line(pts, blend(GLOW2, 185), 6)
    for i in range(5):
        k = (t * 0.55 + i / 5) % 1.0
        x, y = pts[min(len(pts) - 1, int(k * len(pts)))]
        st.sparkles(x, y, t + i, n=3, rad=30, col=GLOW + (255,))


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 690, 1.10), (364, 684, 1.18))
CAM[18] = ((360, 700, 1.08), (360, 694, 1.03))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (6, 7):  # may rung khi leu sang / Bap chay
        cx += math.sin(t * 17) * 3
        cy += math.cos(t * 21) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "edge" if sn <= 6 else "camp" if sn <= 12 else "trail"
    st = Stage(_bg(variant))
    gy = 1052
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    if sn == 1:  # hook 3s: dan muoi xep hang cam voi vao o sac
        e_scooter(st, 606, gy + 10, 218, t, lamp="on",
                  cable_to=(468, gy - 210))
        socks = charger(st, 468, gy + 6, t, pct=58 + lt * 9)
        for i, (sx, sy) in enumerate(socks):  # 4 con cam voi thang vao o
            mosquito(st, sx - 122, sy - 8 + math.sin(t * 6 + i * 2) * 5,
                     s=1.0, glow=seg(lt, 0.3 + i * 0.35, 1.6 + i * 0.35),
                     t=t + i, flip=1)
        for i in range(3):  # hang cho phia sau
            mosquito(st, 322 - i * 6, 596 + i * 92 + math.sin(t * 5 + i * 2) * 9,
                     s=0.88, glow=0.25 + 0.2 * i, t=t + i * 1.3, flip=1)
        st.tu(162, gy + bob, 428, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "MUỖI CẮM VÒI SẠC ĐIỆN?!", 48, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na giai thich luat: hut dien phat sang mau den xe
        hx, hy = e_scooter(st, 552, gy + 8, 284, t, lamp="on")
        pts = [(lerp(430, 640, k / 20),
                700 - math.sin(k / 20 * math.pi) * 190 + math.sin(k / 20 * 9 - t * 5) * 14)
               for k in range(21)]
        light_trail(st, pts, t)
        for i in range(6):
            k = (t * 0.22 + i / 6) % 1.0
            x, y = pts[int(k * 20)]
            mosquito(st, x, y - 14, s=0.8, glow=0.4 + 0.6 * k, t=t + i, flip=1)
        st.person("na", 124, gy, 380, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(316, gy, 392, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "HÚT ĐIỆN = PHÁT SÁNG VÀNG!", 44, (196, 130, 20, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 3:  # dan muoi sang vang bay quanh bai trai nhu dom dom
        tent(st, 150, gy + 6, t, w=280, glow=0.12, col=(232, 140, 60, 255))
        tent(st, 576, gy + 6, t, w=280, glow=0.12, col=(64, 150, 190, 255))
        fireflies(st, t, n=10)
        swarm_orbit(st, 360, 552, t, n=10, rx=252, ry=118, glow=1.0, s=0.86)
        st.tu(360, gy + bob, 408, expr="tit", pose="cheer", blink=0,
              look=0.6, squash=laugh_sq(), t=t)
        campfire(st, 360, gy + 40, t, s=1.05)
        badge(360, 252, "ĐOM ĐÓM PHIÊN BẢN XE ĐIỆN!", 42, (196, 130, 20, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 4:  # Bap tron trong leu, muoi sang bay ngoai cua khong dot ai
        tent(st, 300, gy + 8, t, w=420, glow=0.18, col=(232, 140, 60, 255),
             door_open=0.7)
        st.person("bap", 300, gy + 4, 330, expr="lo", pose="hug",
                  blink=blink_at(t, 0.15), look=0.9)
        pillow(st, 300, gy - 190, t, s=0.85)
        swarm_orbit(st, 300, 520, t, n=7, rx=215, ry=92, glow=0.95, s=0.78)
        st.check_mark(566, 462, ok=True, s=1.05)
        st.text(566, 524, "KHÔNG ĐỐT AI!", 25, (150, 240, 180, 255), stroke=3)
        st.tu(578, gy, 392, expr="cuoi", pose="point",
              blink=blink_at(t), look=-0.7, t=t)
        badge(360, 252, "MUỖI NO ĐIỆN CÓ ĐỐT KHÔNG?", 42, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # den xe nhap nhay bao sac keo dan muoi ve quanh den
        hx, hy = e_scooter(st, 508, gy + 6, 318, t, lamp="blink",
                           cable_to=(112, gy - 210))
        charger(st, 120, gy + 6, t, pct=86)
        swarm_orbit(st, hx + 6, hy - 36, t, n=9, rx=108, ry=100, glow=1.0,
                    s=0.78, speed=1.35)
        st.tu(386, gy, 344, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.person("na", 252, gy, 380, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        badge(360, 252, "ĐÈN NHẤP NHÁY KÉO MUỖI VỀ!", 42, RED,
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 6:  # dan muoi tran vao leu Tu, leu sang ruc nhu den long
        k = seg(lt, 0.4, 3.2)
        tent(st, 468, gy + 8, t, w=400, glow=0.25 + 0.75 * k,
             col=(64, 150, 190, 255), door_open=0.5, label="LỀU TÚ")
        for i in range(7):  # dong muoi bay vao cua leu
            kk = (t * 0.34 + i / 7) % 1.0
            x = lerp(120, 468, kk)
            y = lerp(470, gy - 190, kk) + math.sin(kk * 9 - t * 6) * 26
            mosquito(st, x, y, s=0.8, glow=1.0, t=t + i, flip=1)
        st.tu(150, gy + bob, 424, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.sweat(150, gy - 452, t, n=4)
        badge(360, 252, "LỀU TÚ SÁNG NHƯ ĐÈN LỒNG!", 44, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 7:  # Bap om goi chay sang leu Tu ngu ke
        tent(st, 566, gy + 8, t, w=306, glow=0.95, col=(64, 150, 190, 255),
             door_open=0.6, label="LỀU TÚ")
        tent(st, 138, gy + 8, t, w=232, glow=0.05, col=(232, 140, 60, 255))
        run_k = 0.5 + 0.5 * math.sin(lt * 0.85 - 1.2)  # chay qua chay lai
        bx = lerp(206, 338, run_k)
        step = abs(math.sin(t * 7.0)) * 9
        st.person("bap", bx, gy - step, 364, expr="cuoi", pose="hug",
                  blink=blink_at(t, 0.15), look=1.0,
                  leg=math.sin(t * 7.0) * 0.55)
        pillow(st, bx + 6, gy - 216 - step, t, s=0.9)
        st.tu(478, gy, 372, expr="cuoi", pose="wave_a",
              blink=blink_at(t), look=-0.8, t=t)
        swarm_orbit(st, 566, 556, t, n=6, rx=140, ry=82, glow=1.0, s=0.72)
        badge(360, 252, "QUA NGỦ KÉ LỀU SÁNG NHẤT!", 44, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 8:  # bac kiem lam ghe trai, che mat vi leu sang nhu san khau
        tent(st, 562, gy + 8, t, w=322, glow=1.0, col=(64, 150, 190, 255),
             door_open=0.4, label="LỀU TÚ")
        swarm_orbit(st, 562, 548, t, n=6, rx=142, ry=82, glow=1.0, s=0.72)
        ranger(st, 138, gy, 412, "lo", "stop", t, look=1.0, shade=1.0,
               flashlight=0.0)
        st.tu(336, gy, 388, expr="lo", pose="scratch",
              blink=blink_at(t), look=-0.6, t=t)
        st.sweat(340, gy - 420, t, n=3)
        badge(360, 252, "SÁNG CHÓI MẮT LUÔN CHÁU ƠI!", 42, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # Na thao den mini tren mu Tu dat canh bien chi loi
        signpost(st, 578, gy + 6, t, lamp=False)
        k = seg(lt, 2.2, 6.2)  # den di tu mu Tu toi bien
        st.tu(196, gy, 420, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        st.person("na", 392, gy, 392, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        lx = lerp(196, 578, k)
        ly = lerp(gy - 520, gy - 364, k) - math.sin(k * math.pi) * 70
        mini_lamp(st, lx, ly, t, blink=True, s=1.05)
        if k < 0.25:
            st.sparkles(196, gy - 520, t, n=6, rad=64)
        swarm_orbit(st, lx, ly, t, n=5, rx=104, ry=64, glow=0.9, s=0.66,
                    speed=1.3)
        badge(360, 252, "ĐẶT ĐÈN CẠNH BIỂN CHỈ LỐI!", 44, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 10:  # dan muoi roi leu bay toi bien chi loi xep hang sang
        tent(st, 150, gy + 8, t, w=290, glow=0.55 - 0.4 * seg(lt, 1, 6),
             col=(64, 150, 190, 255), door_open=0.7, label="LỀU TÚ")
        signpost(st, 586, gy + 6, t, lamp=True, lamp_blink=True)
        pts = [(lerp(220, 580, k / 20),
                lerp(gy - 240, gy - 390, k / 20) - math.sin(k / 20 * math.pi) * 185
                + math.sin(k / 20 * 8 - t * 5) * 16) for k in range(21)]
        light_trail(st, pts, t)
        for i in range(8):
            kk = (t * 0.26 + i / 8) % 1.0
            x, y = pts[int(kk * 20)]
            mosquito(st, x, y - 12, s=0.78, glow=1.0, t=t + i, flip=1)
        st.tu(356, gy + bob, 404, expr="tit", pose="point", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        badge(360, 252, "MUỖI BAY THEO ĐÈN RA KHỎI LỀU!", 40, (13, 148, 138, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 11:  # loi mon sang ruc nho muoi den, doan di dao dem
        signpost(st, 592, gy + 4, t, lamp=True)
        swarm_trail(st, t, n=9, glow=1.0)
        step = abs(math.sin(t * 5.2)) * 8
        st.person("bap", 152, gy - step, 384, expr="tit", pose="run", blink=0,
                  look=1.0, leg=math.sin(t * 5.2) * 0.55, squash=laugh_sq(1))
        st.tu(356, gy - abs(math.cos(t * 5.2)) * 8, 396, expr="cuoi",
              pose="run", blink=blink_at(t), look=0.8,
              leg=math.cos(t * 5.2) * 0.55, t=t)
        hearts(st, 300, 540, t, n=4)
        badge(360, 252, "LỐI MÒN SÁNG RỰC NHỜ MUỖI ĐÈN!", 40, (196, 130, 20, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # bac kiem lam ghi so: muoi dien lam den chi loi
        signpost(st, 590, gy + 4, t, lamp=True)
        swarm_orbit(st, 590, gy - 364, t, n=7, rx=126, ry=80, glow=1.0, s=0.72)
        tent(st, 108, gy + 8, t, w=220, glow=0.08, col=(232, 140, 60, 255))
        ranger(st, 212, gy, 416, "cuoi", "give", t, look=1.0, notebook=1.0,
               squash=1.0 - 0.02 * abs(math.sin(t * 3.2)))
        st.tu(516, gy, 360, expr="tit", pose="cheer", blink=0, look=-0.5,
              squash=laugh_sq(), t=t)
        badge(360, 252, "ĐÈN ĐƯỜNG TIẾT KIỆM ĐIỆN NHẤT!", 42, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:  # muoi xep hang quanh bien, sang deu khong dot nguoi
        signpost(st, 526, gy + 6, t, lamp=True)
        swarm_orbit(st, 526, gy - 360, t, n=10, rx=158, ry=112, glow=1.0,
                    s=0.8, speed=0.8)
        st.check_mark(636, 446, ok=True, s=1.0)
        st.text(630, 506, "SÁNG ĐỀU!", 24, (150, 240, 180, 255), stroke=3)
        st.person("na", 148, gy, 378, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(332, gy, 388, expr="tit", pose="cheer", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        badge(360, 252, "SÁNG ĐỀU — KHÔNG ĐỐT NGƯỜI!", 44, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 14:  # leu toi lai, doan chui vao leu ngu ngon
        tent(st, 330, gy + 8, t, w=430, glow=0.10, col=(64, 150, 190, 255),
             door_open=0.55, label="LỀU TÚ")
        swarm_trail(st, t, n=7, glow=0.75, s=0.7)
        fireflies(st, t, n=10)
        st.tu(330, gy + 2, 356, expr="tit", pose="cover_mouth", blink=0,
              look=0.5, t=t)
        zzz(st, 430, gy - 330, t)
        badge(360, 252, "LỀU TỐI LẠI — NGỦ NGON THÔI!", 44, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 15:  # Bap ngap nhin loi mon sang qua cua leu
        tent(st, 300, gy + 8, t, w=430, glow=0.14, col=(232, 140, 60, 255),
             door_open=0.8)
        swarm_trail(st, t, n=8, glow=0.9)
        st.person("bap", 300, gy + 2, 344, expr="tit", pose="cover_mouth",
                  blink=0, look=0.9, squash=laugh_sq(2))
        pillow(st, 196, gy - 150, t, s=0.8)
        zzz(st, 392, gy - 320, t)
        st.person("na", 556, gy, 348, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=-0.8)
        st.tu(656, gy, 318, expr="tit", pose="wave_a", blink=0, look=-1.0, t=t)
        badge(360, 252, "ĐÈN MUỖI SÁNG TỚI SÁNG MAI?", 44, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 16:  # muoi het dien ve o sac, con khac sang thay cho
        charger(st, 128, gy + 6, t, pct=64)
        signpost(st, 586, gy + 6, t, lamp=True)
        swarm_orbit(st, 586, gy - 364, t, n=6, rx=120, ry=78, glow=1.0, s=0.7)
        k = (lt % 4.5) / 4.5  # vong doi: mo dan ve sac, sang len thay cho
        x = lerp(560, 196, k)
        y = lerp(gy - 400, gy - 250, k) - math.sin(k * math.pi) * 120
        mosquito(st, x, y, s=0.85, glow=1.0 - k * 0.85, t=t, flip=-1, dim=True)
        x2 = lerp(196, 560, k)
        y2 = lerp(gy - 300, gy - 430, k) - math.sin(k * math.pi) * 90
        mosquito(st, x2, y2, s=0.85, glow=0.25 + k * 0.75, t=t + 2, flip=1)
        st.person("na", 292, gy, 380, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(466, gy, 388, expr="cuoi", pose="wide",
              blink=blink_at(t), look=0.7, t=t)
        badge(360, 252, "ĐÈN ĐƯỜNG TỰ DUY TRÌ LUÔN!", 44, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 17:  # Tu tat den leu, rung dem yen binh, loi mon van sang
        tent(st, 240, gy + 8, t, w=380, glow=0.06, col=(64, 150, 190, 255),
             door_open=0.3, label="LỀU TÚ")
        swarm_trail(st, t, n=8, glow=0.8, s=0.72)
        fireflies(st, t, n=14)
        st.tu(528, gy, 404, expr="tit", pose="wave_a", blink=0, look=-0.5,
              squash=laugh_sq(), t=t)
        zzz(st, 330, gy - 360, t)
        hearts(st, 470, 520, t, n=4)
        badge(360, 252, "SÁNG MAI VỀ KHÔNG LẠC ĐÂU!", 46, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    else:  # 18 chot: muoi pin yeu dau tren mui Tu nhap nhay, Tu hat hoi
        signpost(st, 590, gy + 4, t, lamp=True)
        swarm_orbit(st, 590, gy - 364, t, n=5, rx=104, ry=70, glow=0.9, s=0.66)
        sneeze = seg(lt, 6.4, 6.9) * (1 - seg(lt, 7.6, 8.6))
        ranger(st, 128, gy, 412, "tit", "point", t, look=1.0,
               squash=laugh_sq(2))
        st.tu(392, gy, 448, expr="ngac" if sneeze < 0.5 else "tit",
              pose="wide" if sneeze > 0.3 else "grip",
              blink=1 if sneeze > 0.3 else blink_at(t), look=0.35,
              squash=1.0 - 0.05 * sneeze, t=t)
        # muoi dau tren mui Tu (mat giua, mui ~ gy-0.80h)
        nx, ny = 392 + 34, gy - 448 * 0.755
        blink_g = 0.25 + 0.75 * (1 if math.sin(t * 9) > 0 else 0.15)
        mosquito(st, nx, ny, s=0.62, glow=blink_g, t=t, flip=1, dim=True)
        if sneeze > 0.25:
            st.bubble(392, 430, "HẮT XÌ!", size=40, fill=(255, 240, 220, 255),
                      tcol=(196, 44, 44, 255))
            for i in range(9):  # tia hat hoi
                a = -0.5 + i * 0.16
                r = 60 + sneeze * 90 + (i % 3) * 26
                x = nx + 60 + math.cos(a) * r
                y = ny + 26 + math.sin(a) * r * 0.6
                st.el(x - 6, y - 6, x + 6, y + 6, (180, 225, 255, 230),
                      outline=None)
            mosquito(st, nx + 150 * sneeze, ny - 90 * sneeze, s=0.72,
                     glow=0.7, t=t + 1, flip=1, dim=True)
        badge(360, 252, "PIN YẾU — ĐẬU TRÊN MŨI TÚ!", 44, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)

    for kind, a, k2 in defer:
        getattr(st, kind)(*a, **k2)
    img = B.apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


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
    txt = "XE44 • ĐÀN MUỖI MÊ XE ĐIỆN"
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


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(44)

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
        elif kind == "saw":
            sig = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
            sig = np.convolve(sig, np.ones(24) / 24, mode="same") * 1.6
        elif kind == "pluck":
            sig = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.18 * np.sin(3 * ph)
            decay = decay or dur * 0.55
        else:
            sig = np.sin(ph) + 0.25 * np.sin(2 * ph)
        return sig * env(length, 0.008, decay) * gain

    def noise(dur, gain=0.25, lp=40, decay=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def buzz(t0, dur=6.0, gain=0.045, base=620, pan=0.0):
        """Muoi vo ve: saw cao + rung AM canh dap (SFX con trung, khong thoai)."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = base + 90 * np.sin(2 * np.pi * 0.7 * tt) + 40 * np.sin(2 * np.pi * 2.3 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.16 * np.sin(3 * ph)
        am = 0.55 + 0.45 * np.sin(2 * np.pi * 23 * tt)
        add(sig * am * env(length, 0.25) * gain, t0, pan=pan)

    def crickets(t0, dur=9.0, gain=0.030):
        i = 0
        while i * 0.62 < dur:
            add(tone(4200, 4200, 0.16, gain, "sine", decay=0.09),
                t0 + i * 0.62, pan=-0.4 + (i % 3) * 0.4)
            i += 1

    def night_forest(t0, dur=9.0, gain=0.035):
        add(noise(dur, gain, lp=70), t0)
        crickets(t0 + 0.3, dur - 0.6, gain * 0.85)

    def charger_hum(t0, dur=6.0, gain=0.05):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = np.sin(2 * np.pi * 120 * tt) + 0.4 * np.sin(2 * np.pi * 240 * tt)
        add(sig * env(length, 0.3) * gain, t0, pan=0.2)
        i = 0
        while i * 1.4 < dur:  # bip sac day dan
            add(tone(1320, 1320, 0.12, gain * 0.9, "sine", decay=0.07),
                t0 + 0.6 + i * 1.4, pan=0.25)
            i += 1

    def blink_click(t0, dur=7.0, gain=0.07):
        i = 0
        while i * 0.9 < dur:
            add(tone(1760, 1760, 0.09, gain, "square", decay=0.05),
                t0 + i * 0.9, pan=0.3)
            add(tone(1175, 1175, 0.09, gain * 0.8, "square", decay=0.05),
                t0 + i * 0.9 + 0.45, pan=0.3)
            i += 1

    def zipper(t0, gain=0.11):
        add(noise(0.9, gain, lp=3, decay=0.55), t0, pan=-0.2)
        add(tone(900, 2400, 0.8, gain * 0.4, "saw", decay=0.5), t0, pan=-0.2)

    def steps_grass(t0, dur=7.0, gain=0.065):
        i = 0
        while i * 0.44 < dur:
            add(noise(0.16, gain, lp=10, decay=0.1), t0 + i * 0.44,
                pan=-0.3 + 0.6 * (i * 0.44 / dur))
            i += 1

    def sneeze(t0, gain=0.20):
        add(noise(0.14, gain * 0.5, lp=6, decay=0.08), t0)          # hit vao
        add(noise(0.42, gain, lp=3, decay=0.24), t0 + 0.22)          # hat xi
        add(tone(700, 220, 0.4, gain * 0.45, "saw", decay=0.24), t0 + 0.22)

    def ting(t0, gain=0.10, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.095):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.13):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.10):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    def shimmer(t0, dur=5.0, gain=0.045):
        i = 0
        while i * 0.42 < dur:
            f = (1568, 2093, 2637, 1760)[i % 4]
            add(tone(f, f, 0.4, gain, "sine", decay=0.2), t0 + i * 0.42,
                pan=-0.3 if i % 2 else 0.3)
            i += 1

    def yawn_slide(t0, gain=0.07):
        add(tone(620, 300, 0.9, gain, "sine", decay=0.6), t0, pan=-0.2)

    def campfire_crackle(t0, dur=8.0, gain=0.05):
        add(noise(dur, gain * 0.7, lp=26), t0)
        i = 0
        while i * 0.53 < dur:
            add(noise(0.07, gain * 1.3, lp=2, decay=0.04), t0 + i * 0.53,
                pan=-0.3 + (i % 3) * 0.3)
            i += 1

    # nhac nen ke thua xe44: NHAC-044 hanh trinh phuot nhe bia rung dem (loop)
    p = B._asset("assets/nhac/NHAC-044*xe44.wav")
    if p:
        clip0 = B._read_wav(p)
        tcur = 0.0
        while tcur < DUR:
            clip = clip0.copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.58)
            tcur += len(clip) / SR - 2.0
    # SFX ke thua xe44: mo man / luat canh 2 / rac roi canh 6 / chot canh 18
    for pat, t0, g in (("assets/sfx/SFX-173*xe44.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-174*xe44.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-175*xe44.wav", 41.3, 0.9),
                       ("assets/sfx/SFX-176*xe44.wav", 149.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,32,41,50,59,68,77,
    # 86,95,104,113,122,131,140,149)
    buzz(0.25, 2.6, 0.055, base=660, pan=0.25); charger_hum(0.3, 2.6, 0.05)
    pop(1.2, 0.12)                                                       # 1
    buzz(3.5, 9.0, 0.042, base=620); night_forest(3.5, 9.0)
    arp(6.4, [523, 659, 784]); shimmer(9.0, 3.4, 0.04); ting(11.4, 0.09, 1760)  # 2 luat
    buzz(13.5, 9.0, 0.045, base=640); campfire_crackle(13.5, 9.0)
    shimmer(15.0, 5.0, 0.045); arp(19.4, [659, 784, 988])                # 3 dom dom
    zipper(23.6); buzz(24.0, 7.6, 0.04, base=600, pan=-0.15)
    night_forest(23.5, 8.4); ting(29.4, 0.09, 2093)                      # 4 Bap so ngua
    blink_click(32.5, 8.0, 0.065); buzz(32.5, 8.2, 0.05, base=680, pan=0.3)
    charger_hum(32.5, 8.0, 0.045)                                        # 5 den nhap nhay
    buzz(41.5, 8.2, 0.06, base=700); shimmer(43.0, 5.0, 0.05)
    boing(47.4, 0.10); zipper(45.2, 0.09)                                # 6 leu sang
    steps_grass(50.5, 8.0, 0.07); buzz(50.5, 8.2, 0.042, base=630)
    pop(54.4, 0.11); pop(57.2, 0.10)                                     # 7 Bap chay
    steps_grass(59.5, 3.4, 0.06); buzz(59.5, 8.2, 0.045, base=650)
    shimmer(62.0, 4.0, 0.05); ting(66.4, 0.09, 1175)                     # 8 kiem lam
    blink_click(68.5, 8.0, 0.055); buzz(68.5, 8.2, 0.046, base=660, pan=0.2)
    arp(72.4, [523, 659, 784, 1047]); pop(75.6, 0.11)                    # 9 dat den
    buzz(77.5, 8.2, 0.052, base=690); shimmer(79.0, 5.0, 0.045)
    arp(83.4, [784, 988, 1319])                                          # 10 roi leu
    steps_grass(86.5, 8.4, 0.065); buzz(86.5, 8.2, 0.044, base=640)
    shimmer(89.0, 4.4, 0.04)                                             # 11 loi mon sang
    buzz(95.5, 8.2, 0.042, base=630); night_forest(95.5, 8.4)
    ting(99.4, 0.09, 1568); arp(101.4, [659, 784, 988])                  # 12 ghi so
    buzz(104.5, 8.2, 0.044, base=650); shimmer(106.0, 5.0, 0.042)
    ting(110.4, 0.09, 2093)                                              # 13 sang deu
    night_forest(113.5, 8.4, 0.04); buzz(113.5, 8.2, 0.032, base=590)
    yawn_slide(116.4); zipper(119.2, 0.08)                               # 14 ngu ngon
    night_forest(122.5, 8.4, 0.04); buzz(122.5, 8.2, 0.036, base=600)
    yawn_slide(125.4); ting(128.6, 0.08, 1568)                           # 15 Bap ngap
    charger_hum(131.5, 8.0, 0.045); buzz(131.5, 8.2, 0.046, base=660)
    blink_click(134.5, 5.0, 0.05); arp(137.4, [523, 784, 1047])           # 16 tu duy tri
    night_forest(140.5, 8.4, 0.042); buzz(140.5, 8.2, 0.034, base=600)
    shimmer(143.0, 4.0, 0.04); yawn_slide(146.4, 0.06)                   # 17 yen binh
    buzz(149.5, 7.6, 0.04, base=720, pan=0.15); night_forest(149.5, 8.2, 0.038)
    blink_click(151.0, 4.0, 0.05); sneeze(155.55, 0.20)
    pop(156.4, 0.12); arp(156.7, [1047, 1319, 1568, 2093], gap=0.12, gain=0.10)  # 18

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
    st = Stage(_bg("camp"))
    tent(st, 540, 1072, 1.6, w=330, glow=0.28, col=(64, 150, 190, 255),
         door_open=0.5)
    socks = charger(st, 612, 1072, 1.6, pct=88)
    for i, (sx, sy) in enumerate(socks):
        mosquito(st, sx - 112, sy - 6, s=0.9, glow=1.0, t=1.6 + i, flip=1)
    swarm_orbit(st, 492, 592, 1.6, n=8, rx=176, ry=98, glow=1.0, s=0.82)
    st.tu(196, 1064, 476, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    mosquito(st, 356, 486, s=1.05, glow=1.0, t=1.6, flip=1)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ĐÀN MUỖI", (255, 214, 64)),
                                    ("MÊ XE ĐIỆN?!", (255, 255, 255)),
                                    ("HÚT ĐIỆN = PHÁT SÁNG VÀNG", (140, 240, 190)))):
        size = 118 if i < 2 else 56
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 56 + i * 136 if i < 2 else 356
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE44", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MUỖI THÀNH ĐÈN ĐƯỜNG LỐI MÒN!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(196, 44, 44, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE44.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE44"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE44.mp4", "srt": "XE44.srt",
                    "thumbnail": "XE44.jpg", "seo_json": "XE44-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE44.json",
                    "engine": "engine/render_xe44.py"}
    seo["declarations"] = {"made_for_kids": None, "ai_content": None,
                           "note": "Chưa tự khai — chờ quyết định của Tu khi đăng"}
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
            [1.8, 8, 18, 27.5, 36.5, 45.5, 54.5, 63.5, 72.5, 81.5, 90.5, 99.5,
             108.5, 117.5, 126.5, 135.5, 144.5, 155.5]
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
