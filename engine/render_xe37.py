"""Render tron tap XE37 "Quan pho do vao binh xang" (163s, 18 canh, kich-ban/XE37.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE30).
Gag: xe o pho dem chay bang nuoc dung, topping quyet dinh tieng may:
pho bo tai -> may rong nhu bo, pho ga -> may gay nhu ga trong giua dem,
pho chay -> may em nhu ru; ong po phun soi pho, doan qua pho dem vao vuon
tre, mang non dong loat keu "mang day".
Am thanh: NHAC-037 + SFX-145..148 ke thua xe37 + SFX synth ong po phun pho/
bo rong/ga gay/may em xi xup/rot nuoc dung/hup pho/cho dem/de men/rung tre.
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE37.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ quán phở đêm": (120, 230, 170)}
RED = (232, 64, 64, 255)
CREAM = (255, 248, 230, 255)
NOODLE = (255, 236, 190, 255)
BROTH = (245, 176, 80, 255)
BROWN = (140, 96, 58, 255)
GREEN = (64, 190, 110, 255)
TEAL = (13, 178, 160, 255)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="market"):
    """market: cho dem quan pho | street: pho dem nha dan | bamboo: vuon tre."""
    def make():
        img = Image.new("RGB", (W, H), (24, 32, 72))
        d = ImageDraw.Draw(img, "RGBA")

        def rr(x0, y0, x1, y1, r, fill, outline=OUTLINE, ow=3):
            d.rounded_rectangle([D(x0), D(y0), D(x1), D(y1)], radius=D(r),
                                fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=OUTLINE, ow=3):
            d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def sign(cx, cy, txt, fill, size=34, tcol=(255, 255, 255, 255)):
            f = ImageFont.truetype(FONT_B, int(size * S))
            tw = d.textlength(txt, font=f) / S
            rr(cx - tw / 2 - 24, cy - size * 0.85, cx + tw / 2 + 24,
               cy + size * 0.85, 16, fill, OUTLINE, 3)
            d.text((D(cx), D(cy)), txt, font=f, anchor="mm", fill=tcol)

        def lantern(x, y, col, r=22):
            d.line([(D(x), D(y - r - 26)), (D(x), D(y - r))], fill=OUTLINE, width=3)
            el(x - r, y - r, x + r, y + r * 1.15, col, OUTLINE, 2)
            d.line([(D(x - r), D(y)), (D(x + r), D(y))],
                   fill=(255, 214, 64, 255), width=3)
            d.line([(D(x), D(y + r * 1.15)), (D(x), D(y + r * 1.15 + 16))],
                   fill=(255, 214, 64, 255), width=3)

        # troi dem + sao + trang
        top_c = (22, 30, 78) if variant != "bamboo" else (16, 44, 66)
        bot_c = (72, 62, 128) if variant != "bamboo" else (36, 92, 92)
        for i in range(24):
            k = i / 23
            c = tuple(int(lerp(top_c[j], bot_c[j], k)) for j in range(3))
            d.rectangle([0, int(D(900) * i / 24), W, int(D(900) * (i + 1) / 24) + 1],
                        fill=c)
        for i in range(46):
            x = (i * 167 + 40) % 700 + 10
            y = (i * 89) % 430 + 36
            r = 2.5 + (i % 3)
            el(x - r, y - r, x + r, y + r, (255, 246, 205, 220), outline=None)
        mx, my, mr = (612, 168, 54) if variant != "bamboo" else (566, 196, 72)
        el(mx - mr - 26, my - mr - 26, mx + mr + 26, my + mr + 26,
           (255, 240, 180, 46), outline=None)
        el(mx - mr, my - mr, mx + mr, my + mr, (255, 242, 196, 255), OUTLINE, 3)
        for (dx, dy, r) in ((-20, -12, 11), (16, 14, 14), (24, -24, 8)):
            el(mx + dx - r, my + dy - r, mx + dx + r, my + dy + r,
               (238, 222, 168, 255), outline=None)

        if variant == "market":
            # nha pho dem xa sau
            for (x0, top, x1, wall) in ((0, 430, 210, (88, 76, 118)),
                                        (196, 388, 420, (102, 84, 126)),
                                        (406, 420, 586, (84, 74, 116)),
                                        (572, 396, 720, (96, 80, 122))):
                d.rectangle([D(x0), D(top), D(x1), D(900)], fill=wall + (255,),
                            outline=OUTLINE, width=3)
                d.polygon([(D(x0 - 12), D(top + 8)), (D((x0 + x1) / 2), D(top - 62)),
                           (D(x1 + 12), D(top + 8))], fill=(58, 48, 92, 255),
                          outline=OUTLINE)
                for wy in (top + 70, top + 196, top + 322):
                    for wx in (x0 + 30, x1 - 82):
                        if wy < 800:
                            rr(wx, wy, wx + 52, wy + 76, 8,
                               (255, 214, 120, 255), OUTLINE, 3)
                            d.line([(D(wx + 26), D(wy)), (D(wx + 26), D(wy + 76))],
                                   fill=OUTLINE, width=3)
            # gian hang hai ben: mai soc + quay + den
            for (sx, flip) in ((6, 1), (714, -1)):
                for i in range(4):
                    col = (232, 64, 64, 255) if i % 2 else CREAM
                    xa = sx + flip * i * 52
                    xb = sx + flip * (i + 1) * 52
                    d.polygon([(D(xa), D(548)), (D(xb), D(548)),
                               (D(xb - flip * 14), D(628)), (D(xa - flip * 14), D(628))],
                              fill=col, outline=OUTLINE)
                xq0, xq1 = sorted((sx + flip * 8, sx + flip * 196))
                rr(xq0, 800, xq1, 902, 10, (122, 84, 52, 255), OUTLINE, 3)
                d.rectangle([D(xq0), D(800), D(xq1), D(830)], fill=(96, 64, 40, 255))
                for i in range(3):  # bat pho tren quay
                    bx = sx + flip * (48 + i * 58)
                    el(bx - 24, 756, bx + 24, 788, (255, 255, 255, 255), OUTLINE, 2)
                    el(bx - 18, 760, bx + 18, 780, BROTH, outline=None)
                    for k in range(3):  # hoi
                        hx = bx - 10 + k * 10
                        d.arc([D(hx - 8), D(716), D(hx + 8), D(752)], 200, 340,
                              fill=(255, 255, 255, 190), width=3)
                lantern(sx + flip * 66, 676, (255, 170, 60, 255), 24)
                lantern(sx + flip * 150, 664, (232, 64, 64, 255), 21)
            sign(360, 164, "CHỢ ĐÊM • PHỞ ĐÊM", (196, 44, 44, 255), 34)
            # day den long ngang
            d.line([(0, D(300)), (360, D(348)), (W, D(300))], fill=OUTLINE, width=3)
            for i in range(7):
                x = 52 + i * 102
                y = 322 + int(26 * math.sin(i / 6 * math.pi))
                lantern(x, y + 30, ((232, 64, 64, 255), (255, 198, 26, 255),
                                    (64, 200, 180, 255))[i % 3], 20)
        elif variant == "street":
            for (x0, top, x1, wall) in ((0, 404, 196, (96, 82, 128)),
                                        (182, 362, 392, (112, 92, 136)),
                                        (378, 398, 566, (92, 80, 124)),
                                        (552, 370, 720, (106, 88, 132))):
                d.rectangle([D(x0), D(top), D(x1), D(902)], fill=wall + (255,),
                            outline=OUTLINE, width=3)
                d.polygon([(D(x0 - 12), D(top + 8)), (D((x0 + x1) / 2), D(top - 66)),
                           (D(x1 + 12), D(top + 8))], fill=(62, 52, 98, 255),
                          outline=OUTLINE)
                for wy in (top + 76, top + 212, top + 348):
                    for wx in (x0 + 28, x1 - 80):
                        if wy < 810:
                            lit = (wx + wy) % 3 != 0
                            rr(wx, wy, wx + 52, wy + 78, 8,
                               (255, 220, 130, 255) if lit else (70, 84, 128, 255),
                               OUTLINE, 3)
                            d.line([(D(wx + 26), D(wy)), (D(wx + 26), D(wy + 78))],
                                   fill=OUTLINE, width=3)
                            d.line([(D(wx), D(wy + 39)), (D(wx + 52), D(wy + 39))],
                                   fill=OUTLINE, width=2)
                rr((x0 + x1) / 2 - 32, 770, (x0 + x1) / 2 + 32, 902, 10,
                   (84, 58, 92, 255), OUTLINE, 3)
            sign(148, 168, "PHỐ ĐÊM", (13, 120, 110, 255), 34)
            d.line([(0, D(292)), (360, D(336)), (W, D(292))], fill=OUTLINE, width=3)
            for i in range(7):
                x = 52 + i * 102
                y = 314 + int(24 * math.sin(i / 6 * math.pi))
                lantern(x, y + 30, ((255, 198, 26, 255), (232, 64, 64, 255),
                                    (255, 150, 90, 255))[i % 3], 20)
            # den duong
            for x in (44, 676):
                d.line([(D(x), D(902)), (D(x), D(560))], fill=OUTLINE, width=6)
                el(x - 26, 500, x + 26, 566, (255, 226, 140, 255), OUTLINE, 3)
                el(x - 44, 482, x + 44, 584, (255, 220, 130, 52), outline=None)
        else:  # bamboo
            # doi xa + tre sau
            d.polygon([(D(-40), D(902)), (D(180), D(640)), (D(420), D(902))],
                      fill=(30, 92, 84, 255), outline=OUTLINE)
            d.polygon([(D(300), D(902)), (D(560), D(612)), (D(770), D(902))],
                      fill=(36, 104, 92, 255), outline=OUTLINE)
            for i in range(15):
                x = 18 + i * 50 + (16 if i % 2 else 0)
                wdt = 17 if i % 3 else 23
                col = (52, 158, 96, 255) if i % 2 else (66, 178, 108, 255)
                top = 300 + (i * 53) % 190
                d.rectangle([D(x - wdt / 2), D(top), D(x + wdt / 2), D(902)],
                            fill=col, outline=OUTLINE, width=2)
                for y in range(top + 84, 890, 96):
                    d.line([(D(x - wdt / 2), D(y)), (D(x + wdt / 2), D(y))],
                           fill=(34, 118, 72, 255), width=4)
                for sgn in (-1, 1):  # la tre
                    ly = top + 40 + (i % 4) * 30
                    d.polygon([(D(x), D(ly)), (D(x + sgn * 48), D(ly - 26)),
                               (D(x + sgn * 56), D(ly + 2)), (D(x + sgn * 6), D(ly + 14))],
                              fill=(84, 198, 120, 255), outline=OUTLINE)
            sign(216, 170, "VƯỜN TRE CUỐI PHỐ", (24, 120, 84, 255), 28)
        # mat duong / san
        if variant == "bamboo":
            d.rectangle([0, D(902), W, H], fill=(62, 116, 82, 255))
            d.polygon([(D(210), D(902)), (D(520), D(902)), (D(660), H), (D(60), H)],
                      fill=(196, 176, 138, 255), outline=OUTLINE)
            for i in range(5):
                y = 952 + i * 62
                d.line([(D(300 - i * 34), D(y)), (D(430 + i * 34), D(y))],
                       fill=(168, 148, 110, 255), width=4)
            for i in range(18):  # co + la rung
                x = (i * 149) % 700 + 12
                y = 926 + (i * 67) % 300
                if 150 < x < 580 and y < 1080:
                    continue
                d.line([(D(x), D(y)), (D(x - 6), D(y - 22))],
                       fill=(84, 198, 120, 255), width=4)
                d.line([(D(x), D(y)), (D(x + 7), D(y - 24))],
                       fill=(64, 178, 108, 255), width=4)
        else:
            d.rectangle([0, D(902), W, H], fill=(66, 70, 96, 255))
            d.rectangle([0, D(902), W, D(950)], fill=(128, 122, 142, 255))
            for i in range(6):
                x = 20 + i * 122
                d.line([(D(x), D(902)), (D(x), D(950))],
                       fill=(104, 98, 118, 255), width=3)
            for i in range(5):
                x = 36 + i * 150
                rr(x, 1064, x + 84, 1084, 9, (255, 224, 140, 255), outline=None)
            for i in range(12):  # vet sang den tren duong
                x = (i * 173) % 680 + 20
                el(x - 30, 966 + (i % 3) * 44, x + 30, 982 + (i % 3) * 44,
                   (255, 214, 120, 44), outline=None)
        return img.convert("RGBA")
    return B.cached((f"bg37{variant}",), make)


# ---------------------------------------------------------------- dao cu
def steam(st, cx, cy, t, n=3, s=1.0, col=(255, 255, 255)):
    for i in range(n):
        k = (t * 0.55 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 34 * s + math.sin(t * 3 + i * 2) * 8
        y = cy - k * 92 * s
        r = (13 + 15 * k) * s
        st.el(x - r, y - r * 0.72, x + r, y + r * 0.72,
              col + (int(175 * (1 - k * 0.75)),), outline=None)


def noodle_strand(st, pts, w=9):
    st.line(pts, (196, 150, 84, 255), w + 5)
    st.line(pts, NOODLE, w)
    for i in range(2, len(pts) - 1, 6):  # hanh la bam soi
        x, y = pts[i]
        st.el(x - 3.5, y - 3.5, x + 3.5, y + 3.5, GREEN, outline=None)


def exhaust_noodles(st, ex, ey, t, n=2, length=230, lift=120):
    """Hai soi pho dai phun tu ong po, uon luon bay len trai."""
    for j in range(n):
        pts = []
        for i in range(25):
            k = i / 24
            x = ex - k * length * (1.0 - j * 0.14)
            y = ey - (k ** 0.72) * lift * (1 - j * 0.20) \
                + math.sin(k * 9 - t * 7 + j * 2.4) * 18 * k - j * 34 * k
            pts.append((x, y))
        noodle_strand(st, pts, 13 - j * 2)
        # dau soi cuon tron
        x, y = pts[-1]
        st.arc(x - 20, y - 20, x + 20, y + 20, 40, 330, NOODLE, 8)


def pho_bowl(st, cx, cy, t, s=1.0, topping="veggie", tilt=0.0, chop=True):
    """Bat pho lon: nuoc dung, soi pho, topping, dua gap soi, hoi."""
    w, h = 196 * s, 92 * s
    steam(st, cx, cy - h * 0.62, t, n=3, s=s)
    # soi pho duoc gap len
    if chop:
        lift = math.sin(t * 2.6) * 7 * s
        for j in range(3):
            pts = [(cx - 34 * s + j * 30 * s + math.sin(k / 8 * 5 + t * 4 + j) * 6 * s,
                    cy - 16 * s - k / 8 * (96 + lift) * s) for k in range(9)]
            noodle_strand(st, pts, max(4, int(6 * s)))
        st.line([(cx + 6 * s, cy - 118 * s + lift), (cx + 96 * s, cy - 176 * s)],
                BROWN, max(4, int(9 * s)))
        st.line([(cx + 26 * s, cy - 112 * s + lift), (cx + 112 * s, cy - 156 * s)],
                BROWN, max(4, int(9 * s)))
    # than bat
    st.poly([(cx - w / 2, cy - h * 0.42), (cx + w / 2, cy - h * 0.42),
             (cx + w * 0.30, cy + h * 0.52), (cx - w * 0.30, cy + h * 0.52)],
            (255, 255, 255, 255), OUTLINE)
    st.rr(cx - w * 0.34, cy + h * 0.50, cx + w * 0.34, cy + h * 0.68, 10 * s,
          (64, 130, 220, 255), OUTLINE, 3)
    st.line([(cx - w * 0.44, cy + h * 0.06), (cx + w * 0.44, cy + h * 0.06)],
            (64, 130, 220, 255), max(4, int(9 * s)))
    st.text(cx, cy + h * 0.30, "PHỞ", max(18, int(34 * s)), (196, 44, 44, 255))
    # mat nuoc dung
    st.el(cx - w / 2, cy - h * 0.66, cx + w / 2, cy - h * 0.20, BROTH, OUTLINE, 3)
    st.el(cx - w * 0.38, cy - h * 0.60, cx + w * 0.10, cy - h * 0.34,
          (255, 210, 130, 255), outline=None)
    for i in range(6):  # soi pho noi
        x = cx - w * 0.36 + i * w * 0.145
        st.arc(x - 17 * s, cy - h * 0.52, x + 17 * s, cy - h * 0.30,
               15, 165, NOODLE, max(3, int(6 * s)))
    if topping == "beef":
        for (dx, dy) in ((-0.26, -0.46), (0.02, -0.52), (0.28, -0.44)):
            st.el(cx + (dx - 0.13) * w, cy + (dy - 0.10) * h,
                  cx + (dx + 0.13) * w, cy + (dy + 0.10) * h,
                  (168, 84, 62, 255), OUTLINE, 2)
            st.arc(cx + (dx - 0.07) * w, cy + (dy - 0.05) * h,
                   cx + (dx + 0.07) * w, cy + (dy + 0.05) * h,
                   20, 200, (255, 226, 205, 255), 4)
    elif topping == "chicken":
        for (dx, dy) in ((-0.24, -0.46), (0.10, -0.52), (0.30, -0.42)):
            st.el(cx + (dx - 0.11) * w, cy + (dy - 0.09) * h,
                  cx + (dx + 0.11) * w, cy + (dy + 0.09) * h,
                  (255, 238, 205, 255), OUTLINE, 2)
        st.el(cx - 16 * s, cy - h * 0.62, cx + 16 * s, cy - h * 0.36,
              (255, 214, 64, 255), OUTLINE, 2)  # long do trung
    else:  # chay: nam + rau
        for (dx, dy) in ((-0.26, -0.44), (0.24, -0.46)):
            st.poly([(cx + (dx - 0.13) * w, cy + dy * h),
                     (cx + dx * w, cy + (dy - 0.20) * h),
                     (cx + (dx + 0.13) * w, cy + dy * h)],
                    (196, 140, 96, 255), OUTLINE)
            st.rr(cx + (dx - 0.04) * w, cy + dy * h, cx + (dx + 0.04) * w,
                  cy + (dy + 0.12) * h, 5, CREAM, OUTLINE, 2)
        for i in range(5):
            x = cx - w * 0.3 + i * w * 0.15
            st.el(x - 11 * s, cy - h * 0.56, x + 11 * s, cy - h * 0.40,
                  GREEN, OUTLINE, 2)


def broth_tank(st, cx, base, t, s=1.0, level=0.75, label="NƯỚC DÙNG"):
    """Binh dung nuoc dung (binh xang cua pho dem)."""
    w, h = 150 * s, 196 * s
    st.rr(cx - w / 2, base - h, cx + w / 2, base, 22 * s, (64, 150, 220, 255),
          OUTLINE, 3)
    lh = h * 0.78 * clamp(level)
    st.rr(cx - w / 2 + 12 * s, base - 14 * s - lh, cx + w / 2 - 12 * s,
          base - 14 * s, 14 * s, BROTH, outline=None)
    for i in range(4):  # soi pho trong binh
        x = cx - w * 0.3 + i * w * 0.2
        st.arc(x - 15 * s, base - 60 * s - (i % 2) * 34 * s,
               x + 15 * s, base - 34 * s - (i % 2) * 34 * s, 15, 165, NOODLE, 5)
    st.rr(cx - 34 * s, base - h - 30 * s, cx + 34 * s, base - h + 8 * s, 10 * s,
          (232, 64, 64, 255), OUTLINE, 3)  # nap
    st.rr(cx - w / 2 + 10 * s, base - h + 34 * s, cx + w / 2 - 10 * s,
          base - h + 92 * s, 12 * s, CREAM, OUTLINE, 2)
    size = int(27 * s)
    while size > 14 and st.text_w(label, size) > w - 26 * s:
        size -= 2
    st.text(cx, base - h + 64 * s, label, size, (196, 44, 44, 255))
    steam(st, cx, base - h - 44 * s, t, n=2, s=0.7 * s)


def topping_board(st, cx, cy, t, w=404, hl=None):
    """Bang topping: bo tai rong / ga gay / chay em. hl = hang sang."""
    h = w * 0.62
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 26, CREAM, OUTLINE, 4)
    st.text(cx, cy - h / 2 + 38, "TOPPING = TIẾNG MÁY", 28, (196, 44, 44, 255))
    rows = (("beef", "BÒ TÁI", "RỐNG!", (168, 84, 62, 255)),
            ("chicken", "GÀ", "GÁY!", (245, 160, 40, 255)),
            ("veggie", "CHAY", "ÊM RU", (46, 160, 90, 255)))
    for i, (kind, name, snd, col) in enumerate(rows):
        y = cy - h / 2 + 96 + i * (h - 118) / 2.6
        if hl == kind:
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            st.rr(cx - w / 2 + 16, y - 34, cx + w / 2 - 16, y + 34, 18,
                  (255, 224, 120, int(150 + 90 * pulse)), col, 3)
        ix = cx - w / 2 + 62
        if kind == "beef":
            st.el(ix - 34, y - 22, ix + 34, y + 22, (168, 84, 62, 255), OUTLINE, 3)
            st.arc(ix - 18, y - 12, ix + 18, y + 12, 20, 210,
                   (255, 226, 205, 255), 5)
            for sgn in (-1, 1):
                st.arc(ix + sgn * 30 - 16, y - 44, ix + sgn * 30 + 16, y - 12,
                       200 if sgn < 0 else 290, 340 if sgn < 0 else 70,
                       CREAM, 8)
        elif kind == "chicken":
            st.el(ix - 32, y - 20, ix + 28, y + 24, (255, 255, 255, 255), OUTLINE, 3)
            for k in range(3):
                st.el(ix + 8 + k * 13 - 9, y - 42 - (k == 1) * 8,
                      ix + 8 + k * 13 + 9, y - 20, RED, OUTLINE, 2)
            st.poly([(ix + 26, y - 8), (ix + 48, y), (ix + 26, y + 8)],
                    (255, 170, 40, 255), OUTLINE)
            st.el(ix + 12, y - 12, ix + 22, y - 2, OUTLINE, outline=None)
        else:
            st.poly([(ix - 34, y + 2), (ix, y - 38), (ix + 34, y + 2)],
                    (196, 140, 96, 255), OUTLINE)
            st.rr(ix - 10, y, ix + 10, y + 28, 6, CREAM, OUTLINE, 2)
            st.el(ix + 18, y - 34, ix + 46, y - 12, GREEN, OUTLINE, 2)
        st.text(cx - w / 2 + 112, y + 2, name, 30, (24, 28, 40, 255), anchor="lm")
        st.text(cx + w / 2 - 26, y + 2, "→ " + snd, 30, col, anchor="rm")


_FG_NOODLES = []


def flush_noodles(st):
    """Ve soi pho ong po o tien canh (khong bi nhan vat che)."""
    for (ex, ey, t, length, lift) in _FG_NOODLES:
        exhaust_noodles(st, ex, ey, t, n=2, length=length, lift=lift)
    _FG_NOODLES.clear()


def pho_scooter(st, cx, base, L, t, mode="veggie", noodles=1.0, shake=0.0,
                waves=0, wave_col=(255, 198, 26), sleep=0.0, proud=0.0,
                noodle_len=230):
    """Xe tay ga chay bang nuoc dung: ong po phun pho, topping doi dang/tieng.
    mode: beef (sung+tai bo, rung manh) | chicken (mao+mo ga, canh flap) |
    veggie (mam la xanh, em) | none."""
    sh = shake * math.sin(t * 26) * 4
    bob = math.sin(t * 3.4) * 2.4 + abs(sh)
    st.scooter(cx + sh, base + bob, L, t=t)
    hx, hy = cx + sh + 0.355 * L, base + bob - 0.71 * L     # den pha
    m1 = (cx + sh + 0.14 * L, base + bob - 0.955 * L)       # guong xa
    m2 = (cx + sh + 0.32 * L, base + bob - 0.98 * L)        # guong gan
    ex, ey = cx + sh - 0.46 * L, base + bob - 0.13 * L      # ong po
    if mode == "beef":
        for (mx, my) in (m1, m2):  # tai bo hai guong
            st.el(mx - 0.075 * L, my - 0.045 * L, mx + 0.02 * L, my + 0.05 * L,
                  (196, 130, 100, 255), OUTLINE, 3)
            st.el(mx - 0.05 * L, my - 0.02 * L, mx - 0.005 * L, my + 0.03 * L,
                  (245, 190, 170, 255), outline=None)
        for sgn in (-1, 1):  # sung cong tren den pha
            st.arc(hx + sgn * 0.10 * L - 0.075 * L, hy - 0.30 * L,
                   hx + sgn * 0.10 * L + 0.075 * L, hy - 0.06 * L,
                   190 if sgn < 0 else 300, 330 if sgn < 0 else 80, CREAM, 11)
        # vong mui bo duoi den pha
        st.el(hx - 0.075 * L, hy + 0.10 * L, hx + 0.075 * L, hy + 0.24 * L,
              (245, 190, 170, 255), OUTLINE, 3)
        for sgn in (-1, 1):
            st.el(hx + sgn * 0.038 * L - 7, hy + 0.155 * L,
                  hx + sgn * 0.038 * L + 7, hy + 0.195 * L, (150, 84, 72, 255),
                  outline=None)
        steam(st, hx, hy + 0.06 * L, t, n=2, s=L / 340)
    elif mode == "chicken":
        for k in range(3):  # mao ga tren guong gan
            r = 0.052 * L * (1.15 if k == 1 else 0.9)
            x = m2[0] - 0.07 * L + k * 0.07 * L
            y = m2[1] - 0.10 * L - (0.03 * L if k == 1 else 0)
            st.el(x - r, y - r, x + r, y + r, RED, OUTLINE, 3)
        st.poly([(hx + 0.045 * L, hy - 0.02 * L), (hx + 0.20 * L, hy + 0.05 * L),
                 (hx + 0.045 * L, hy + 0.13 * L)], (255, 170, 40, 255), OUTLINE)
        st.el(hx - 0.03 * L, hy + 0.14 * L, hx + 0.035 * L, hy + 0.26 * L,
              RED, OUTLINE, 2)  # yem ga
        flap = math.sin(t * 9) * 0.06 * L  # canh flap ben than xe
        st.poly([(cx + sh - 0.05 * L, base + bob - 0.52 * L),
                 (cx + sh - 0.34 * L, base + bob - 0.66 * L - flap),
                 (cx + sh - 0.30 * L, base + bob - 0.38 * L),
                 (cx + sh + 0.02 * L, base + bob - 0.34 * L)],
                (255, 255, 255, 255), OUTLINE)
        for i in range(3):
            st.line([(cx + sh - 0.28 * L + i * 0.09 * L,
                      base + bob - 0.58 * L - flap * 0.6),
                     (cx + sh - 0.24 * L + i * 0.09 * L, base + bob - 0.42 * L)],
                    (210, 220, 235, 255), 5)
    elif mode == "veggie":
        sway = math.sin(t * 3.2) * 6  # mam la tren guong
        st.line([(m2[0], m2[1] - 0.03 * L), (m2[0] + sway, m2[1] - 0.16 * L)],
                (46, 160, 90, 255), 7)
        for sgn in (-1, 1):
            st.poly([(m2[0] + sway, m2[1] - 0.15 * L),
                     (m2[0] + sway + sgn * 0.13 * L, m2[1] - 0.24 * L),
                     (m2[0] + sway + sgn * 0.15 * L, m2[1] - 0.10 * L),
                     (m2[0] + sway + sgn * 0.03 * L, m2[1] - 0.09 * L)],
                    GREEN, OUTLINE)
        st.sparkles(cx + sh, base + bob - 0.62 * L, t, n=6, rad=0.40 * L,
                    col=(150, 240, 180, 255))
    if noodles > 0.03:
        _FG_NOODLES.append((ex, ey, t, noodle_len * noodles, 0.58 * L))
        steam(st, ex - 16, ey - 26, t, n=2, s=L / 380)
    if waves:
        st.sound_waves(hx + 0.10 * L, hy, t, col=wave_col, n=waves,
                       big=L / 330)
    if sleep > 0.03:
        for i in range(3):
            k = (t * 0.42 + i / 3) % 1.0
            st.text(m2[0] + 26 + k * 50, m2[1] - 24 - k * 96, "Z",
                    28 + k * 28, (160, 200, 255, int(235 * (1 - k * 0.6))),
                    stroke=2)
    if proud > 0.03:
        st.sparkles(cx + sh + 0.1 * L, base + bob - 0.72 * L, t, n=8,
                    rad=0.42 * L)
    return hx, hy, m2, (ex, ey)


def pour_broth(st, bx, by, tx, ty, t, topping="beef"):
    """Do nuoc dung tu bat nghieng vao binh xang (yen xe): dong am + giot."""
    for j in range(3):
        pts = []
        for i in range(13):
            k = i / 12
            x = lerp(bx, tx, k) + math.sin(k * 7 - t * 9 + j * 2) * 7 * k \
                + (j - 1) * 9
            y = lerp(by, ty, k * k * 0.4 + k * 0.6)
            pts.append((x, y))
        st.line(pts, BROTH, 9 - j * 2)
    for i in range(6):
        k = (t * 1.7 + i / 6) % 1.0
        x = lerp(bx, tx, k) + math.sin(i * 7) * 12
        y = lerp(by, ty, k)
        st.el(x - 6, y - 8, x + 6, y + 8, (255, 210, 130, 235), outline=None)
    steam(st, tx, ty - 14, t, n=2, s=0.8)
    # nap binh xang mo tren yen
    st.el(tx - 30, ty - 16, tx + 30, ty + 14, (52, 58, 74, 255), OUTLINE, 3)
    st.el(tx - 18, ty - 9, tx + 18, ty + 8, BROTH, outline=None)


def owner(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0, ladle=0.0):
    """Chu quan pho dem = tho + khan trang + tap de kem + muoi canh."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.3), look=look, squash=squash)
    st.rr(gx - h * 0.15, gy - h * 0.65, gx + h * 0.15, gy - h * 0.24, 14,
          CREAM, OUTLINE, 3)
    st.rr(gx - h * 0.10, gy - h * 0.43, gx + h * 0.10, gy - h * 0.29, 8,
          (245, 232, 205, 255), OUTLINE, 2)
    st.line([(gx - h * 0.15, gy - h * 0.60), (gx + h * 0.15, gy - h * 0.60)],
            RED, 7)
    st.line([(gx - h * 0.17, gy - h * 0.65), (gx - h * 0.05, gy - h * 0.80)],
            CREAM, 9)
    st.line([(gx + h * 0.17, gy - h * 0.65), (gx + h * 0.05, gy - h * 0.80)],
            CREAM, 9)
    top = gy - h * squash  # khan xep trang + nut do
    hw = h * 0.245
    st.d.pieslice([D(gx - hw), D(top - h * 0.09), D(gx + hw), D(top + h * 0.17)],
                  start=180, end=360, fill=(255, 255, 255, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - hw, top + h * 0.015, gx + hw, top + h * 0.075, 10,
          (245, 240, 228, 255), OUTLINE, 2)
    sgn = 1 if look >= 0 else -1
    st.el(gx + sgn * hw * 0.72 - 13, top - h * 0.015,
          gx + sgn * hw * 0.72 + 13, top + h * 0.05, RED, OUTLINE, 2)
    if ladle > 0.03:
        lx = gx + sgn * h * 0.36
        ly = gy - h * 0.56 + math.sin(t * 4.4) * 9 * ladle
        st.line([(lx, ly), (lx + sgn * 30, ly - 84)], (150, 160, 175, 255), 11)
        st.el(lx + sgn * 30 - 30, ly - 118, lx + sgn * 30 + 30, ly - 72,
              (205, 216, 228, 255), OUTLINE, 3)
        st.el(lx + sgn * 30 - 21, ly - 108, lx + sgn * 30 + 21, ly - 82,
              BROTH, outline=None)
        steam(st, lx + sgn * 30, ly - 124, t, n=2, s=0.6)


def noise_sign(st, cx, cy, t, level=0.9, w=380):
    """Bien quy dinh tieng on pho dem + dong ho do on."""
    h = w * 0.56
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 24,
          (255, 248, 230, 255), OUTLINE, 4)
    st.text(cx, cy - h / 2 + 40, "PHỐ ĐÊM: CẤM ỒN!", 32, (196, 44, 44, 255))
    gx, gy2, r = cx - w * 0.24, cy + h * 0.22, 74
    for i, col in enumerate(((64, 190, 110, 255), (255, 198, 26, 255),
                             (232, 64, 64, 255))):
        st.arc(gx - r, gy2 - r, gx + r, gy2 + r, 180 + i * 60, 238 + i * 60,
               col, 17)
    ang = math.radians(180 + 180 * clamp(level) + math.sin(t * 13) * 7 * level)
    st.line([(gx, gy2), (gx + math.cos(ang) * r * 0.82,
                         gy2 + math.sin(ang) * r * 0.82)], OUTLINE, 8)
    st.el(gx - 11, gy2 - 11, gx + 11, gy2 + 11, OUTLINE, outline=None)
    st.text(cx + w * 0.20, cy + 6, "RỐNG / GÁY", 32, (196, 44, 44, 255))
    st.text(cx + w * 0.20, cy + 52, "= MỜI RA PHỐ!", 30, (24, 28, 40, 255))


def bamboo_shoot(st, cx, base, t, s=1.0, pop=1.0):
    """Mang non nhoi len: than xanh lop vo + la."""
    h = 150 * s * clamp(pop)
    if h < 8:
        return
    w = 62 * s
    st.poly([(cx - w / 2, base), (cx, base - h), (cx + w / 2, base)],
            (120, 205, 110, 255), OUTLINE)
    for i in range(1, 4):
        y = base - h * i / 4
        ww = w / 2 * (1 - i / 4.6)
        st.line([(cx - ww, y), (cx + ww, y)], (70, 160, 84, 255), 6)
        st.poly([(cx - ww, y + 4), (cx, y - 20 * s), (cx + ww, y + 4)],
                (150, 222, 130, 255), outline=None)
    sway = math.sin(t * 3.4 + cx) * 5
    for sgn in (-1, 1):
        st.poly([(cx, base - h + 8), (cx + sgn * 52 * s + sway, base - h - 30 * s),
                 (cx + sgn * 58 * s + sway, base - h + 8)],
                GREEN, OUTLINE)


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


def window_neighbor(st, cx, cy, t, mood="angry", s=1.0):
    """Dan pho dem mo cua so: dau + vai + tay chi."""
    w, h = 132 * s, 158 * s
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
          (255, 220, 130, 255), OUTLINE, 4)
    st.rr(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 12,
          8, (255, 238, 180, 255), outline=None)
    bob = math.sin(t * 5.2 + cx) * 4
    st.el(cx - 34 * s, cy - 52 * s + bob, cx + 34 * s, cy + 20 * s + bob,
          (255, 201, 163, 255), OUTLINE, 3)
    st.d.pieslice([D(cx - 36 * s), D(cy - 60 * s + bob), D(cx + 36 * s),
                   D(cy + 6 * s + bob)], start=180, end=360,
                  fill=(52, 48, 72, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    for sgn in (-1, 1):  # mat + may
        ex = cx + sgn * 15 * s
        st.el(ex - 5 * s, cy - 16 * s + bob, ex + 5 * s, cy - 5 * s + bob,
              OUTLINE, outline=None)
        if mood == "angry":
            st.line([(ex - sgn * 12 * s, cy - 24 * s + bob),
                     (ex + sgn * 10 * s, cy - 34 * s + bob)], OUTLINE, 6)
    if mood == "angry":
        st.arc(cx - 15 * s, cy + 2 * s + bob, cx + 15 * s, cy + 26 * s + bob,
               200, 340, OUTLINE, 6)
    elif mood == "sleep":
        st.arc(cx - 13 * s, cy - 2 * s + bob, cx + 13 * s, cy + 22 * s + bob,
               15, 165, OUTLINE, 6)
        st.text(cx + 48 * s, cy - 52 * s, "Z", 30, (120, 170, 240, 255), stroke=2)
    else:
        st.arc(cx - 15 * s, cy - 8 * s + bob, cx + 15 * s, cy + 22 * s + bob,
               15, 165, OUTLINE, 6)
    st.poly([(cx - 46 * s, cy + h / 2 - 8), (cx - 30 * s, cy + 24 * s + bob),
             (cx + 30 * s, cy + 24 * s + bob), (cx + 46 * s, cy + h / 2 - 8)],
            (96, 130, 200, 255), OUTLINE)
    if mood == "angry":  # tay chi ra cong
        st.line([(cx + 34 * s, cy + 40 * s), (cx + 76 * s, cy + 8 * s)],
                (255, 201, 163, 255), 15)
    elif mood == "wave":
        wy = math.sin(t * 7 + cx) * 12
        st.line([(cx + 34 * s, cy + 40 * s), (cx + 72 * s, cy - 30 * s + wy)],
                (255, 201, 163, 255), 15)
        st.el(cx + 62 * s, cy - 46 * s + wy, cx + 84 * s, cy - 22 * s + wy,
              (255, 201, 163, 255), OUTLINE, 2)
    st.line([(cx, cy - h / 2), (cx, cy + h / 2)], OUTLINE, 4)


def fireflies(st, t, n=16, y0=420, y1=980):
    for i in range(n):
        k = (t * 0.16 + i / n) % 1.0
        x = 36 + ((i * 173) % 648) + math.sin(t * 2.1 + i * 2.3) * 22
        y = lerp(y1, y0, k) + math.cos(t * 2.8 + i) * 14
        a = int(120 + 110 * math.sin(t * 4.4 + i * 1.9))
        st.el(x - 9, y - 9, x + 9, y + 9, (255, 236, 140, max(30, a // 3)),
              outline=None)
        st.el(x - 4, y - 4, x + 4, y + 4, (255, 246, 180, max(60, a)),
              outline=None)


def falling_leaves(st, t, n=12, shake=0.0):
    for i in range(n):
        k = (t * (0.24 + shake * 0.3) + i / n) % 1.0
        x = 40 + ((i * 197) % 640) + math.sin(t * 3 + i * 2) * (18 + shake * 26)
        y = lerp(360, 1040, k)
        s = 13 + (i % 3) * 4
        st.poly([(x, y - s), (x + s * 0.55, y), (x, y + s), (x - s * 0.55, y)],
                (110, 215, 130, int(225 * (1 - k * 0.4))), outline=None)


def scent_trail(st, x0, y0, x1, y1, t):
    """Vet mui thom uon luon tu ong po toi mui Bap."""
    pts = []
    for i in range(21):
        k = i / 20
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) + math.sin(k * 8 - t * 5) * 20
        pts.append((x, y))
    st.line(pts, (255, 210, 130, 210), 10)
    for i in range(4):
        k = (t * 0.5 + i / 4) % 1.0
        x, y = pts[int(k * 20)]
        st.text(x, y - 22, "♪", 30, (255, 214, 120, int(230 * (1 - k * 0.5))),
                stroke=2)


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 690, 1.10), (364, 684, 1.18))
CAM[12] = ((350, 700, 1.04), (372, 694, 1.08))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (4, 9):  # may rung khi xe rong/gay
        cx += math.sin(t * 19) * 3
        cy += math.cos(t * 23) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "market" if sn <= 6 else "street" if sn <= 12 else "bamboo"
    st = Stage(_bg(variant))
    gy = 1052
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    if sn == 1:  # hook 3s: ong po phun hai soi pho dai
        k = seg(lt, 0.15, 1.1)
        pho_scooter(st, 474, gy + 4, 366, t, mode="none", noodles=k,
                    noodle_len=250, waves=2, wave_col=(255, 198, 26))
        pho_bowl(st, 584, 512, t, s=0.68, topping="veggie")
        st.tu(158, gy + bob, 448, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "ỐNG PÔ PHUN PHỞ?!", 50, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # chu quan giai thich luat nuoc dung
        topping_board(st, 496, 452, t, w=392)
        pho_scooter(st, 542, gy + 8, 282, t, mode="veggie", noodles=0.55,
                    noodle_len=150)
        owner(st, 112, gy, 384, "cuoi", "point", t, look=1.0, ladle=1.0)
        st.tu(312, gy, 362, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "XE CHẠY BẰNG NƯỚC DÙNG!", 44, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 3:  # Na doc bang topping
        topping_board(st, 492, 448, t, w=404,
                      hl=("beef", "chicken", "veggie")[int(lt // 3) % 3])
        pho_scooter(st, 552, gy + 8, 264, t, mode="none", noodles=0.4,
                    noodle_len=130)
        st.person("na", 106, gy, 372, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(300, gy, 380, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "BÒ RỐNG • GÀ GÁY • CHAY ÊM", 42, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 4:  # Tu do pho bo tai, xe rong nhu bo
        pho_scooter(st, 486, gy + 6, 352, t, mode="beef",
                    noodles=seg(lt, 2.2, 3.4), noodle_len=215, shake=1.0,
                    waves=3, wave_col=(255, 120, 90))
        st.tu(150, gy + bob, 420, expr="tit", pose="give", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        pour_broth(st, 344, gy - 416, 486 - 0.16 * 352, gy - 0.60 * 352, t, "beef")
        pho_bowl(st, 316, gy - 472, t, s=0.74, topping="beef", chop=False)
        badge(360, 252, "BÒ TÁI = XE RỐNG!", 50, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 5:  # tieng rong vang cho dem, hang quan dong cua
        for (x, lab) in ((120, "ĐÓNG CỬA"), (600, "ĐÓNG CỬA")):
            st.rr(x - 84, 470, x + 84, 640, 14, (96, 100, 122, 255), OUTLINE, 3)
            for i in range(5):
                st.line([(x - 84, 502 + i * 32), (x + 84, 502 + i * 32)],
                        (70, 74, 96, 255), 6)
            st.text(x, 448, lab, 30, (255, 214, 120, 255), stroke=3)
        pho_scooter(st, 490, gy + 6, 340, t, mode="beef", noodles=0.8,
                    noodle_len=190, shake=1.0, waves=3, wave_col=(255, 120, 90))
        st.person("bap", 118, gy, 372, expr="lo", pose="cover_ears",
                  blink=blink_at(t, 0.15), look=0.9)
        st.tu(296, gy, 384, expr="lo", pose="cover_ears",
              blink=blink_at(t), look=0.9, t=t)
        st.sweat(300, gy - 420, t, n=4)
        badge(360, 252, "RỐNG TO QUÁ RỒI!", 48, RED,
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 6:  # chu quan chi bien cam on
        noise_sign(st, 478, 452, t, level=0.88, w=392)
        pho_scooter(st, 548, gy + 8, 272, t, mode="beef", noodles=0.5,
                    noodle_len=140, shake=0.6, waves=2, wave_col=(255, 150, 90))
        st.tu(132, gy, 396, expr="lo", pose="scratch",
              blink=blink_at(t), look=1.0, t=t)
        owner(st, 318, gy, 376, "lo", "point_up", t, look=0.9, ladle=0.0)
        badge(360, 252, "PHỐ ĐÊM KHÔNG CHỊU NỔI ĐÂU!", 42, (196, 44, 44, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:  # doi pho ga, xe gay giua dem
        pho_scooter(st, 486, gy + 6, 352, t, mode="chicken",
                    noodles=seg(lt, 2.0, 3.2), noodle_len=215, shake=0.5,
                    waves=3, wave_col=(255, 198, 26))
        st.tu(150, gy + bob, 420, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        pour_broth(st, 344, gy - 416, 486 - 0.16 * 352, gy - 0.60 * 352, t, "chicken")
        pho_bowl(st, 316, gy - 472, t, s=0.74, topping="chicken", chop=False)
        # mat troi gia moc len vi tieng gay
        sx, sy = 624, 452 + math.sin(t * 3) * 8
        st.el(sx - 40, sy - 40, sx + 40, sy + 40, (255, 228, 116, 255),
              (255, 176, 40, 255), 3)
        for i in range(8):
            a = i * math.pi / 4 + t * 0.7
            st.line([(sx + math.cos(a) * 50, sy + math.sin(a) * 50),
                     (sx + math.cos(a) * 68, sy + math.sin(a) * 68)],
                    (255, 196, 40, 255), 7)
        st.text(sx, sy + 72, "SÁNG RỒI?", 26, (255, 240, 205, 255), stroke=3)
        badge(360, 252, "PHỞ GÀ = XE GÁY!", 50, (245, 150, 30, 255),
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 8:  # dan pho mo cua so, chi ra cong pho
        window_neighbor(st, 116, 500, t, mood="angry")
        window_neighbor(st, 606, 478, t, mood="angry", s=0.9)
        # cong pho dem
        st.rr(508, 656, 530, 902, 8, BROWN, OUTLINE, 2)
        st.rr(626, 656, 648, 902, 8, BROWN, OUTLINE, 2)
        st.rr(488, 604, 668, 662, 14, (196, 44, 44, 255), OUTLINE, 3)
        st.text(578, 634, "CỔNG PHỐ", 30, (255, 255, 255, 255))
        pho_scooter(st, 462, gy + 6, 312, t, mode="chicken", noodles=0.65,
                    noodle_len=170, shake=0.5, waves=2, wave_col=(255, 198, 26))
        st.person("na", 118, gy, 380, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(282, gy, 392, expr="lo", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.sweat(282, gy - 420, t, n=4)
        badge(360, 252, "SẮP BỊ MỜI RA KHỎI PHỐ!", 44, RED,
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 9:  # ca doan xe rong va gay theo topping
        pho_scooter(st, 372, 938, 214, t, mode="beef", noodles=0.6,
                    noodle_len=130, shake=0.8)
        pho_scooter(st, 638, 938, 214, t + 1.3, mode="chicken", noodles=0.6,
                    noodle_len=130, shake=0.5)
        pho_scooter(st, 494, gy + 6, 324, t, mode="chicken", noodles=0.75,
                    noodle_len=180, shake=0.6, waves=3, wave_col=(255, 198, 26))
        window_neighbor(st, 110, 478, t, mood="angry", s=0.9)
        window_neighbor(st, 618, 470, t, mood="sleep", s=0.9)
        st.person("bap", 116, gy, 380, expr="lo", pose="cover_ears",
                  blink=blink_at(t, 0.15), look=0.9)
        st.tu(298, gy, 396, expr="lo", pose="cover_ears",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "RỐNG + GÁY SUỐT ĐÊM!", 46, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 10:  # chu quan bung pho chay, Tu do vao binh
        pho_scooter(st, 500, gy + 6, 344, t, mode="none",
                    noodles=seg(lt, 3.0, 4.6) * 0.55, noodle_len=175)
        owner(st, 118, gy, 388, "cuoi", "give", t, look=1.0, ladle=1.0)
        st.tu(258, gy + bob, 372, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        pour_broth(st, 396, gy - 440, 500 - 0.16 * 344, gy - 0.60 * 344, t, "veggie")
        pho_bowl(st, 368, gy - 496, t, s=0.74, topping="veggie", chop=False)
        hearts(st, 430, 520, t, n=4)
        badge(360, 252, "PHỞ CHAY — ÊM NHƯ RU!", 46, (46, 160, 90, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 11:  # xe no may em ru, xi xup nhe
        pho_scooter(st, 500, gy + 6, 352, t, mode="veggie", noodles=0.6,
                    noodle_len=190, waves=1, wave_col=(150, 240, 180),
                    proud=0.6)
        st.check_mark(624, 500, ok=True, s=1.15)
        st.text(624, 566, "ĐÚNG LUẬT!", 28, (150, 240, 180, 255), stroke=3)
        st.tu(150, gy + bob, 420, expr="tit", pose="cheer", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        st.person("na", 304, gy, 364, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        badge(360, 252, "ÊM RU — XÌ XỤP NHẸ THÔI!", 44, (46, 160, 90, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 12:  # doan qua pho dem nhe nhang, dan vay tay
        window_neighbor(st, 108, 492, t, mood="wave")
        window_neighbor(st, 612, 492, t, mood="wave", s=0.9)
        step = abs(math.sin(t * 5.0)) * 8
        pho_scooter(st, 486, gy + 6 - step * 0.3, 340, t, mode="veggie",
                    noodles=0.55, noodle_len=185, proud=0.5)
        st.speed_lines(360, gy - 240, t, n=4, col=(180, 240, 210, 170))
        st.tu(196, gy - step, 412, expr="tit", pose="run", blink=0, look=1.0,
              leg=math.sin(t * 5.0) * 0.55, squash=laugh_sq(), t=t)
        st.person("na", 624, gy, 322, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(2))
        hearts(st, 430, 540, t, n=5)
        badge(360, 252, "QUA PHỐ ĐÊM NHẸ NHÀNG!", 46, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:  # Bap ngui mui pho chay, bung reo, duoc tang bat that
        fireflies(st, t, n=10)
        pho_scooter(st, 502, gy + 6, 322, t, mode="veggie", noodles=0.5,
                    noodle_len=170)
        scent_trail(st, 502 - 0.46 * 322, gy - 90, 196, gy - 310, t)
        st.person("bap", 132, gy, 396, expr="tit", pose="eat", blink=0,
                  look=0.9, squash=laugh_sq(1))
        # bung reo: vong song quanh bung
        for i in range(3):
            k = (t * 1.9 + i / 3) % 1.0
            r = 30 + k * 56
            st.arc(132 - r, gy - 170 - r * 0.7, 132 + r, gy - 170 + r * 0.7,
                   -50, 50, (255, 198, 26, int(220 * (1 - k))), 6)
        st.text(132, gy - 470, "ỌT ỌT!", 34, (255, 214, 120, 255), stroke=3)
        pho_bowl(st, 322, gy - 300, t, s=0.8, topping="veggie")
        owner(st, 622, gy, 332, "cuoi", "give", t, look=-1.0, ladle=0.0)
        badge(360, 252, "THƠM QUÁ — ĐÓI BỤNG LUÔN!", 44, (245, 150, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # doan an pho that, xe dau ngoan keu em nhu meo ngu
        fireflies(st, t, n=10)
        pho_scooter(st, 572, gy + 8, 228, t, mode="veggie", noodles=0.3,
                    noodle_len=105, sleep=1.0)
        owner(st, 106, gy, 368, "cuoi", "give", t, look=1.0, ladle=1.0)
        st.tu(272, gy, 384, expr="tit", pose="eat", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        st.person("bap", 424, gy, 336, expr="tit", pose="eat", blink=0,
                  look=-0.6, squash=laugh_sq(2))
        # ban an tien canh + hai bat pho (de len chan, khong che mat)
        st.rr(84, gy - 168, 470, gy - 128, 12, BROWN, OUTLINE, 3)
        for x in (118, 436):
            st.line([(x, gy - 128), (x, gy - 4)], BROWN, 13)
        pho_bowl(st, 196, gy - 206, t, s=0.60, topping="veggie")
        pho_bowl(st, 362, gy - 206, t + 0.7, s=0.60, topping="beef")
        hearts(st, 300, 520, t, n=4)
        badge(360, 252, "ĂN PHỞ THẬT Ở QUÁN NHÉ!", 44, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 15:  # doan vao duong vuon tre, trang sang
        fireflies(st, t, n=18)
        falling_leaves(st, t, n=8)
        step = abs(math.sin(t * 5.0)) * 8
        pho_scooter(st, 492, gy + 6 - step * 0.3, 340, t, mode="veggie",
                    noodles=0.5, noodle_len=180, proud=0.5)
        st.person("na", 118, gy - abs(math.cos(t * 5.0)) * 8, 376,
                  expr="cuoi", pose="run", blink=blink_at(t, 0.2), look=1.0,
                  leg=math.cos(t * 5.0) * 0.55)
        st.tu(288, gy - step, 404, expr="cuoi", pose="run",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 5.0) * 0.55, t=t)
        badge(360, 252, "PHÍA TRƯỚC: VƯỜN TRE!", 46, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # xe em qua vuon tre, soi pho cuoi dap len la tre
        fireflies(st, t, n=18)
        falling_leaves(st, t, n=10)
        pho_scooter(st, 496, gy + 6, 352, t, mode="veggie", noodles=0.45,
                    noodle_len=200, proud=0.6)
        # soi pho bay dap len la tre ben trai
        k = seg(lt, 2.4, 6.4)
        ex, ey = 496 - 0.46 * 352, gy - 0.13 * 352
        lx, ly = 104, 566
        pts = []
        for i in range(21):
            kk = i / 20 * k
            x = lerp(ex, lx, kk)
            y = lerp(ey, ly, kk) - math.sin(kk * math.pi) * 130 \
                + math.sin(kk * 9 - t * 6) * 12
            pts.append((x, y))
        if len(pts) > 2:
            noodle_strand(st, pts, 8)
        st.poly([(lx - 8, ly + 26), (lx - 84, ly - 34), (lx + 66, ly - 40),
                 (lx + 30, ly + 22)], (84, 198, 120, 255), OUTLINE)
        if k > 0.92:
            st.sparkles(lx, ly - 20, t, n=6, rad=64)
        st.tu(168, gy + bob, 424, expr="tit", pose="wave_a", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        badge(360, 252, "YÊN BÌNH THẬT ĐẤY!", 48, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:  # vuon tre rung rinh, doan dung xe nhin quanh
        fireflies(st, t, n=14)
        falling_leaves(st, t, n=16, shake=1.0)
        # than tre rung hai ben (ve de len nen)
        for (x, ph) in ((52, 0.0), (668, 1.7), (118, 3.1), (604, 4.4)):
            sway = math.sin(t * 6.4 + ph) * 13
            st.line([(x, 902), (x + sway, 430)], (66, 178, 108, 255), 24)
            st.line([(x, 902), (x + sway, 430)], (34, 118, 72, 255), 5)
            for sgn in (-1, 1):
                st.poly([(x + sway, 470), (x + sway + sgn * 74, 420),
                         (x + sway + sgn * 82, 462), (x + sway + sgn * 10, 500)],
                        (84, 198, 120, 255), OUTLINE)
        pho_scooter(st, 496, gy + 6, 330, t, mode="veggie", noodles=0.35,
                    noodle_len=150)
        st.person("bap", 116, gy, 384, expr="ngac", pose="point_up",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(310, gy, 396, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        for i, x in enumerate((210, 360, 500)):
            st.text(x, 506 + math.sin(t * 4 + i * 2) * 10, "?", 64,
                    (255, 214, 120, 255), stroke=4)
        badge(360, 252, "SAO VƯỜN TRE RUNG THẾ KIA?!", 42, (24, 140, 92, 255),
              pop=abs(math.sin(t * 4.2)) * 0.9)
    else:  # 18 chot: mang non dong loat keu "mang day"
        fireflies(st, t, n=18)
        falling_leaves(st, t, n=8)
        pho_scooter(st, 482, gy + 6, 332, t, mode="veggie", noodles=0.5,
                    noodle_len=185, proud=0.8)
        st.person("na", 112, gy, 372, expr="tit", pose="cheer", blink=0,
              look=1.0, squash=laugh_sq(2))
        st.tu(286, gy, 392, expr="tit", pose="cheer", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        st.person("bap", 628, gy, 324, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(4))
        # mang non tien canh hai goc + giua, nhoi len lan luot
        shoots = ((62, 1.25), (212, 0.95), (404, 0.85), (662, 1.3), (566, 0.8))
        for i, (x, s) in enumerate(shoots):
            bamboo_shoot(st, x, gy + 34, t + i, s=s,
                         pop=seg(lt, 0.5 + i * 0.85, 1.7 + i * 0.85))
        for i, (x, y) in enumerate(((128, 596), (606, 584), (366, 540))):
            if lt > 1.2 + i * 1.1:
                st.bubble(x, y + math.sin(t * 3.6 + i * 2) * 7, "MĂNG ĐÂY!",
                          size=31, fill=(220, 248, 220, 255),
                          tcol=(24, 110, 64, 255))
        badge(360, 252, "MĂNG ĐÂY! MĂNG ĐÂY!", 48, (24, 140, 92, 255),
              pop=abs(math.sin(t * 4.2)) * 0.9)

    flush_noodles(st)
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
    txt = "XE37 • QUÁN PHỞ ĐỔ VÀO BÌNH XĂNG"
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
    rng = np.random.default_rng(37)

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

    def spray(t0, dur=2.4, gain=0.11):
        """Ong po phun soi pho: xi hoi + plop soi pho."""
        add(noise(dur, gain, lp=4, decay=dur * 0.7), t0, pan=0.2)
        i = 0
        while i * 0.42 < dur:
            add(tone(420 + (i % 3) * 160, 180, 0.16, gain * 0.9, "sine",
                     decay=0.1), t0 + i * 0.42, pan=0.25)
            i += 1

    def moo(t0, dur=1.5, gain=0.17):
        """May rong nhu bo (SFX may, khong phai thoai)."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 118 + 46 * np.sin(np.pi * np.minimum(tt / dur, 1)) \
            + 7 * np.sin(2 * np.pi * 11 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.28 * np.sin(3 * ph)
        e = np.minimum(1, tt / 0.16) * np.exp(-np.maximum(0, tt - dur * 0.55) / 0.4)
        add(sig * e * gain, t0, pan=0.15)
        add(noise(dur * 0.7, gain * 0.32, lp=18, decay=0.6), t0 + 0.1, pan=0.15)

    def crow(t0, gain=0.12):
        """May gay nhu ga trong: chuoi chirp len cao (SFX may)."""
        for i, (f0, f1, d) in enumerate(((880, 1320, 0.22), (1040, 1560, 0.24),
                                         (1240, 1760, 0.34), (1560, 1180, 0.30))):
            add(tone(f0, f1, d, gain, "square", decay=d * 0.8),
                t0 + i * 0.26, pan=0.15)

    def engine_mode(t0, dur=7.0, gain=0.075, base=74):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = base + 9 * np.sin(2 * np.pi * 0.5 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 8.0 * tt)) ** 2
        sig = (np.sin(ph) + 0.5 * np.sin(2 * ph)) * am
        add(sig * env(length, 0.3) * gain, t0, pan=0.15)

    def slurp(t0, gain=0.10):
        """Tieng xi xup nuoc dung nhe."""
        for i in range(3):
            add(noise(0.34, gain, lp=6, decay=0.2), t0 + i * 0.85, pan=0.1)
            add(tone(520, 940, 0.2, gain * 0.55, "sine", decay=0.13),
                t0 + i * 0.85 + 0.08, pan=0.1)

    def pour(t0, dur=2.6, gain=0.10):
        add(noise(dur, gain, lp=7, decay=dur * 0.75), t0, pan=-0.1)
        i = 0
        while i * 0.3 < dur:
            add(tone(760 + (i % 4) * 190, 520, 0.14, gain * 0.6, "sine",
                     decay=0.09), t0 + i * 0.3, pan=-0.05)
            i += 1

    def clink(t0, gain=0.09, n=3):
        for i in range(n):
            f = (2093, 2637, 2349)[i % 3]
            add(tone(f, f, 0.4, gain, "sine", decay=0.18), t0 + i * 0.5,
                pan=-0.25 + i * 0.25)

    def shutter(t0, gain=0.11):
        for i in range(2):
            add(noise(0.5, gain, lp=16, decay=0.34), t0 + i * 1.1,
                pan=-0.3 + i * 0.6)
            add(tone(190, 120, 0.2, gain, "sine", decay=0.12),
                t0 + i * 1.1 + 0.42, pan=-0.3 + i * 0.6)

    def crickets(t0, dur=9.0, gain=0.032):
        i = 0
        while i * 0.62 < dur:
            add(tone(4200, 4200, 0.16, gain, "sine", decay=0.09),
                t0 + i * 0.62, pan=-0.4 + (i % 3) * 0.4)
            i += 1

    def murmur(t0, dur=8.0, gain=0.04):
        add(noise(dur, gain, lp=90), t0)
        i = 0
        while i * 1.15 < dur:
            add(tone(300 + (i % 4) * 70, 240, 0.3, gain * 0.8, "sine",
                     decay=0.2), t0 + i * 1.15, pan=-0.35 + (i % 3) * 0.35)
            i += 1

    def rustle(t0, dur=7.0, gain=0.075):
        add(noise(dur, gain, lp=5, decay=dur * 0.8), t0)
        i = 0
        while i * 0.8 < dur:
            add(noise(0.45, gain * 0.9, lp=3, decay=0.3), t0 + i * 0.8,
                pan=-0.35 + (i % 3) * 0.35)
            i += 1

    def belly(t0, gain=0.13):
        for i in range(3):
            add(tone(96, 64, 0.42, gain, "sine", decay=0.28), t0 + i * 0.62,
                pan=-0.25)
            add(noise(0.3, gain * 0.5, lp=24, decay=0.2), t0 + i * 0.62 + 0.1,
                pan=-0.25)

    def steps(t0, dur=7.0, gain=0.07):
        i = 0
        while i * 0.44 < dur:
            add(noise(0.13, gain, lp=16, decay=0.08), t0 + i * 0.44,
                pan=-0.3 + 0.6 * (i * 0.44 / dur))
            i += 1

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

    # nhac nen ke thua xe37: NHAC-037 vui nhon cho dem pho (loop crossfade)
    p = B._asset("assets/nhac/NHAC-037*xe37.wav")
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
    # SFX ke thua xe37: mo man / luat canh 2 / rac roi canh 9 / chot canh 18
    for pat, t0, g in (("assets/sfx/SFX-145*xe37.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-146*xe37.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-147*xe37.wav", 73.3, 0.9),
                       ("assets/sfx/SFX-148*xe37.wav", 154.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,82,
    # 91,100,109,118,127,136,145,154)
    spray(0.25, 2.5, 0.12); pop(1.0, 0.14); murmur(0.3, 2.5, 0.04)      # 1
    murmur(3.5, 9.0, 0.04); clink(5.2, 0.08); arp(7.4, [523, 659, 784])
    slurp(10.2, 0.08)                                                    # 2 luat
    arp(14.0, [392, 523, 659], gap=0.16); ting(17.6, 0.09, 1760)
    moo(19.4, 1.3, 0.11); crow(21.2, 0.09); slurp(20.4, 0.07)            # 3 bang
    pour(23.6, 2.8, 0.11); moo(26.8, 1.7, 0.19); spray(27.0, 3.4, 0.11)
    engine_mode(27.2, 5.4, 0.09, base=66); moo(30.4, 1.4, 0.15)          # 4 bo
    moo(33.6, 1.7, 0.18); shutter(35.4, 0.11); murmur(34.0, 8.0, 0.05)
    engine_mode(34.0, 8.4, 0.08, base=66); moo(39.6, 1.4, 0.14)          # 5 rong
    ting(44.0, 0.10, 1175); moo(46.2, 1.2, 0.12); boing(49.4, 0.10)
    murmur(43.5, 8.6, 0.04)                                              # 6 bien on
    pour(53.6, 2.8, 0.11); crow(56.8, 0.14); spray(57.0, 3.2, 0.10)
    engine_mode(57.2, 5.2, 0.075, base=92); crow(60.2, 0.12)             # 7 ga
    crow(63.6, 0.13); murmur(64.0, 8.4, 0.055); boing(68.4, 0.10)
    steps(69.4, 3.0, 0.06)                                               # 8 dan pho
    moo(73.8, 1.5, 0.15); crow(75.6, 0.13); moo(77.4, 1.3, 0.13)
    crow(79.2, 0.12); engine_mode(73.6, 8.0, 0.08, base=78)              # 9 doan xe
    pour(82.8, 3.0, 0.11); slurp(86.4, 0.09); shimmer(86.8, 3.6, 0.045)
    clink(84.2, 0.08)                                                    # 10 pho chay
    engine_mode(91.6, 8.0, 0.055, base=58); slurp(93.2, 0.09)
    arp(96.4, [659, 784, 988], gain=0.09); ting(98.6, 0.09, 2093)        # 11 em ru
    steps(100.6, 7.6, 0.065); engine_mode(100.6, 8.0, 0.05, base=58)
    slurp(104.2, 0.07); shimmer(105.4, 3.2, 0.04)                        # 12 qua pho
    crickets(109.5, 8.0); belly(111.0, 0.13); slurp(114.2, 0.09)
    clink(115.6, 0.09)                                                   # 13 Bap doi
    crickets(118.5, 8.0); slurp(120.0, 0.10); clink(122.4, 0.09)
    slurp(124.6, 0.09); engine_mode(119.0, 7.0, 0.035, base=52)          # 14 an pho
    crickets(127.5, 8.0); steps(128.0, 7.0, 0.06)
    engine_mode(128.0, 7.6, 0.05, base=58); rustle(131.0, 4.4, 0.05)     # 15 vuon tre
    crickets(136.5, 8.0); engine_mode(136.6, 7.6, 0.048, base=56)
    slurp(139.4, 0.07); shimmer(141.4, 3.4, 0.04); pop(143.4, 0.10)      # 16 yen binh
    rustle(145.4, 8.0, 0.10); crickets(145.5, 8.0); boing(149.6, 0.10)
    ting(151.8, 0.08, 1175)                                              # 17 tre rung
    pop(155.0, 0.13); pop(156.2, 0.12); pop(157.4, 0.13); pop(158.6, 0.12)
    arp(159.4, [1047, 1319, 1568, 2093], gap=0.12, gain=0.10)
    shimmer(158.8, 3.8, 0.05); crickets(154.5, 8.0)                      # 18 mang day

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
    st = Stage(_bg("market"))
    pho_scooter(st, 500, 1072, 356, 1.6, mode="beef", noodles=1.0,
                noodle_len=175, waves=2, wave_col=(255, 150, 90), proud=0.5)
    pho_bowl(st, 592, 540, 1.6, s=0.74, topping="veggie")
    st.tu(196, 1064, 476, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    flush_noodles(st)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ỐNG PÔ", (255, 214, 64)),
                                    ("PHUN PHỞ?!", (255, 255, 255)),
                                    ("BÒ RỐNG • GÀ GÁY • CHAY ÊM", (140, 240, 190)))):
        size = 118 if i < 2 else 58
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
    d.text((66, 458), "XE37", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "QUÁN PHỞ ĐỔ VÀO BÌNH XĂNG!"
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
    src = os.path.join(ROOT, "seo", "XE37.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE37"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE37.mp4", "srt": "XE37.srt",
                    "thumbnail": "XE37.jpg", "seo_json": "XE37-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE37.json",
                    "engine": "engine/render_xe37.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 77.5, 86.5, 95.5, 104.5,
             113.5, 122.5, 131.5, 140.5, 149.5, 158.5]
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
