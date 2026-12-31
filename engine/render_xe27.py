"""Render tron tap XE27 "Gui xe qua mot mua dong" (165s, 18 canh, kich-ban/XE27.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE23).
Gag: trong bai moi phut ngoai = mot thang; Tu gui 10 phut, xe qua mua dong
dan khan, hoc ghi ta, lap ban nhac ban ve, dien buoi cuoi roi xin o lai
them 1 phut de luu dien ca thang. Am thanh: NHAC-027 + SFX-105..108 ke thua
xe27 + SFX synth dan len/dong ho quay nhanh/lat lich/tien le/ghi ta/vo tay.
GIONG THOAI: HOLD cho TTS (khong beep gia thoai).
Ke thua Stage/sprites tu render_xe14 (tu.py/chars.py).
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE27.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Nhân viên bãi xe": (120, 230, 170)}
TEAL = (13, 178, 160, 255)
RED = (232, 64, 64, 255)
YARN = (255, 110, 160, 255)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _parked_row(d, y, cols, s=1.0):
    """Hang xe dau mo phia sau (chi hai mep de tranh roi nhan vat)."""
    for i, cx in enumerate((58, 150, 580, 672)):
        col = cols[i % len(cols)]
        for dx in (-30, 32):
            d.ellipse([D(cx + dx * s - 17 * s), D(y - 34 * s),
                       D(cx + dx * s + 17 * s), D(y)], fill=(40, 46, 62, 255),
                      outline=OUTLINE)
        d.polygon([(D(cx - 44 * s), D(y - 26 * s)), (D(cx - 26 * s), D(y - 66 * s)),
                   (D(cx + 24 * s), D(y - 68 * s)), (D(cx + 46 * s), D(y - 36 * s)),
                   (D(cx + 30 * s), D(y - 22 * s)), (D(cx - 28 * s), D(y - 20 * s))],
                  fill=col, outline=OUTLINE)
        d.rounded_rectangle([D(cx - 34 * s), D(y - 82 * s), D(cx + 16 * s),
                             D(y - 64 * s)], radius=D(8 * s),
                            fill=(36, 40, 54, 255), outline=OUTLINE)
        hx = cx + 38 * s
        d.line([(D(cx + 28 * s), D(y - 56 * s)), (D(hx), D(y - 98 * s))],
               fill=OUTLINE, width=max(3, int(7 * s)))
        for sgn in (-1, 1):
            mx = hx + sgn * 20 * s
            d.line([(D(hx + sgn * 8 * s), D(y - 96 * s)), (D(mx), D(y - 118 * s))],
                   fill=OUTLINE, width=3)
            d.ellipse([D(mx - 11 * s), D(y - 134 * s), D(mx + 11 * s),
                       D(y - 112 * s)], fill=(190, 235, 255, 255), outline=OUTLINE)


def _bg(variant="lot"):
    """lot: bai xe mua dong | booth: quay doi tien/ve | stage: san khau |
    gate: cong bai (tuyet trong, nang ngoai)."""
    def make():
        img = Image.new("RGB", (W, H), (90, 150, 190))
        d = ImageDraw.Draw(img, "RGBA")
        if variant == "stage":
            for i in range(24):
                c = (int(lerp(38, 74, i / 23)), int(lerp(34, 52, i / 23)),
                     int(lerp(92, 138, i / 23)))
                d.rectangle([0, int(H * i / 24), W, int(H * (i + 1) / 24) + 1], fill=c)
            # rem hai ben
            for sgn in (-1, 1):
                x0 = 0 if sgn < 0 else 720 - 86
                for j in range(5):
                    x = x0 + j * 18
                    d.rectangle([D(x), 0, D(x + 18), D(1010)],
                                fill=(168, 36, 72, 255) if j % 2 else (196, 48, 88, 255))
                d.polygon([(D(x0), D(1010)), (D(x0 + 86), D(1010)),
                           (D(x0 + 86), D(880)), (D(x0 + 40), D(960))],
                          fill=(150, 30, 64, 255))
            d.rectangle([0, 0, W, D(64)], fill=(150, 30, 64, 255))
            for i in range(9):  # tiem rem tren
                x = i * 84
                d.pieslice([D(x), D(-46), D(x + 96), D(86)], start=0, end=180,
                           fill=(196, 48, 88, 255), outline=OUTLINE)
            # bang hau san khau
            d.rounded_rectangle([D(150), D(322), D(570), D(428)], radius=D(26),
                                fill=(24, 28, 54, 255), outline=(255, 214, 64, 255),
                                width=4)
            f = ImageFont.truetype(FONT_B, int(40 * S))
            txt = "BAN NHẠC XE"
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, D(344)), txt, font=f, fill=(255, 214, 64, 255))
            f2 = ImageFont.truetype(FONT_B, int(25 * S))
            txt2 = "★ BUỔI DIỄN CUỐI ★"
            tw2 = d.textlength(txt2, font=f2)
            d.text((W / 2 - tw2 / 2, D(392)), txt2, font=f2, fill=(190, 235, 255, 255))
            # day den mau
            for row, yy in enumerate((150, 214)):
                pts = []
                for i in range(25):
                    x = 96 + i * 22
                    y = yy + math.sin(i / 24 * math.pi) * 34
                    pts.append((D(x), D(y)))
                d.line(pts, fill=(255, 240, 200, 160), width=2)
                cols = [(255, 110, 140), (255, 214, 64), (110, 230, 190),
                        (140, 190, 255), (210, 150, 255)]
                for i in range(12):
                    x = 108 + i * 46
                    y = yy + math.sin((x - 96) / 528 * math.pi) * 34
                    d.ellipse([D(x - 9), D(y - 2), D(x + 9), D(y + 16)],
                              fill=cols[(i + row) % 5] + (255,), outline=OUTLINE)
            # san san khau + san bai
            d.polygon([(0, D(1022)), (D(720), D(1022)), (W, H), (0, H)],
                      fill=(58, 62, 84, 255))
            d.rounded_rectangle([D(96), D(962), D(624), D(1046)], radius=D(18),
                                fill=(122, 82, 52, 255), outline=OUTLINE, width=4)
            d.rectangle([D(96), D(962), D(624), D(990)], fill=(156, 108, 68, 255))
            for i in range(8):
                x = 128 + i * 66
                d.line([(D(x), D(994)), (D(x), D(1042))], fill=(96, 62, 38, 255), width=3)
            return img.convert("RGBA")
        # ---- troi / tuong bai
        if variant == "gate":
            for i in range(16):
                c = (int(lerp(110, 205, i / 15)), int(lerp(185, 238, i / 15)), 250)
                d.rectangle([0, int(D(560) * i / 16), W,
                             int(D(560) * (i + 1) / 16) + 1], fill=c)
            d.ellipse([D(560), D(120), D(680), D(240)], fill=(255, 224, 92, 255),
                      outline=(255, 176, 0, 255), width=4)
            for i in range(8):
                a = i * math.pi / 4 + 0.3
                d.line([(D(620 + math.cos(a) * 68), D(180 + math.sin(a) * 68)),
                        (D(620 + math.cos(a) * 90), D(180 + math.sin(a) * 90))],
                       fill=(255, 196, 40, 255), width=5)
            d.rectangle([0, D(560), W, D(1022)], fill=(196, 222, 238, 255))
            d.rectangle([D(420), D(560), W, D(1022)], fill=(250, 236, 196, 255))
        else:
            for i in range(18):
                c = (int(lerp(86, 172, i / 17)), int(lerp(140, 205, i / 17)),
                     int(lerp(196, 236, i / 17)))
                d.rectangle([0, int(D(1010) * i / 18), W,
                             int(D(1010) * (i + 1) / 18) + 1], fill=c)
            # mai che bai xe + cot
            d.polygon([(0, D(96)), (D(720), D(60)), (D(720), D(128)), (0, D(168))],
                      fill=(52, 110, 138, 255), outline=OUTLINE)
            d.polygon([(0, D(168)), (D(720), D(128)), (D(720), D(150)), (0, D(192))],
                      fill=(255, 255, 255, 255))  # tuyet tren mai
            for x in (36, 676):
                d.rectangle([D(x), D(150), D(x + 22), D(1022)], fill=(70, 92, 112, 255),
                            outline=OUTLINE)
            # tuong sau + o cua so sang
            d.rectangle([D(58), D(430), D(662), D(1010)], fill=(214, 228, 240, 255),
                        outline=OUTLINE)
            for i in range(4):
                x = 92 + i * 148
                d.rounded_rectangle([D(x), D(466), D(x + 108), D(580)], radius=D(14),
                                    fill=(255, 238, 180, 255), outline=OUTLINE, width=3)
                d.line([(D(x + 54), D(466)), (D(x + 54), D(580))],
                       fill=OUTLINE, width=3)
            if variant == "booth":
                # quay: cua so giao dich + bang hieu
                d.rounded_rectangle([D(330), D(596), D(646), D(838)], radius=D(20),
                                    fill=(255, 252, 240, 255), outline=OUTLINE, width=4)
                d.rounded_rectangle([D(354), D(624), D(622), D(768)], radius=D(16),
                                    fill=(170, 222, 245, 255), outline=OUTLINE, width=3)
                d.line([(D(488), D(624)), (D(488), D(768))], fill=OUTLINE, width=3)
                d.rounded_rectangle([D(306), D(514), D(670), D(592)], radius=D(18),
                                    fill=TEAL, outline=OUTLINE, width=4)
                f = ImageFont.truetype(FONT_B, int(31 * S))
                for j, txt in enumerate(("QUẦY VÉ XE", "ĐỔI TIỀN LẺ")):
                    tw = d.textlength(txt, font=f)
                    d.text((D(488) - tw / 2, D(524 + j * 36)), txt, font=f,
                           fill=(255, 255, 255, 255))
            else:
                # bien P + bang bai xe
                d.rounded_rectangle([D(588), D(300), D(676), D(404)], radius=D(18),
                                    fill=(36, 110, 220, 255), outline=(255, 255, 255, 255),
                                    width=4)
                f = ImageFont.truetype(FONT_B, int(72 * S))
                tw = d.textlength("P", font=f)
                d.text((D(632) - tw / 2, D(314)), "P", font=f, fill=(255, 255, 255, 255))
                d.rounded_rectangle([D(52), D(316), D(344), D(404)], radius=D(18),
                                    fill=(255, 252, 240, 255), outline=OUTLINE, width=4)
                f2 = ImageFont.truetype(FONT_B, int(34 * S))
                txt = "BÃI XE"
                tw = d.textlength(txt, font=f2)
                d.text((D(198) - tw / 2, D(326)), txt, font=f2, fill=(24, 28, 40, 255))
                f3 = ImageFont.truetype(FONT_B, int(23 * S))
                txt = "1 PHÚT = 1 THÁNG"
                tw = d.textlength(txt, font=f3)
                d.text((D(198) - tw / 2, D(364)), txt, font=f3, fill=RED)
        # san bai + vach o + tuyet
        d.polygon([(0, D(1010)), (D(720), D(1010)), (W, H), (0, H)],
                  fill=(84, 96, 116, 255))
        for i in range(6):
            x = 24 + i * 132
            d.line([(D(x), D(1036)), (D(x - 34), H)], fill=(255, 255, 255, 205), width=6)
        d.line([(0, D(1036)), (W, D(1036))], fill=(255, 255, 255, 205), width=6)
        for i in range(14):
            x = (i * 197) % 700 + 10
            y = 1052 + (i * 61) % 200
            d.ellipse([D(x - 52), D(y - 13), D(x + 52), D(y + 13)],
                      fill=(255, 255, 255, 235))
        if variant != "gate":
            _parked_row(d, 1006, [(120, 180, 230, 255), (255, 160, 180, 255),
                                  (160, 220, 180, 255), (200, 180, 255, 255)], s=0.92)
            for i in range(10):  # tuyet dap tren xe dau
                x = 40 + (i * 173) % 640
                d.ellipse([D(x - 34), D(918 + (i % 3) * 8), D(x + 34),
                           D(940 + (i % 3) * 8)], fill=(255, 255, 255, 220))
        else:
            # cong bai: 2 tru + thanh ngang + rao mo
            for x in (86, 612):
                d.rounded_rectangle([D(x), D(430), D(x + 34), D(1030)], radius=D(12),
                                    fill=TEAL, outline=OUTLINE, width=4)
                d.ellipse([D(x - 4), D(398), D(x + 38), D(440)],
                          fill=(255, 214, 64, 255), outline=OUTLINE)
            d.rounded_rectangle([D(70), D(330), D(650), D(428)], radius=D(24),
                                fill=(255, 252, 240, 255), outline=OUTLINE, width=4)
            f = ImageFont.truetype(FONT_B, int(44 * S))
            txt = "CỔNG BÃI XE"
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, D(352)), txt, font=f, fill=(13, 140, 128, 255))
            for i in range(5):  # thanh rao da mo ben trai
                y = 620 + i * 72
                d.line([(D(120), D(y)), (D(238), D(y - 26))],
                       fill=(255, 255, 255, 255), width=9)
                d.line([(D(150), D(y - 7)), (D(196), D(y - 17))], fill=RED, width=9)
        return img.convert("RGBA")
    return B.cached((f"bg27{variant}",), make)


# ---------------------------------------------------------------- dao cu XE27
def snow(st, t, n=34, x0=16, x1=704, y0=210, y1=1080, speed=46):
    for i in range(n):
        k = ((t * speed + (i * 137) % 900) % (y1 - y0)) / (y1 - y0)
        x = lerp(x0, x1, (i * 0.618) % 1.0) + math.sin(t * 1.8 + i * 2.1) * 16
        y = lerp(y0, y1, k)
        r = 3 + (i % 4) * 1.6
        st.el(x - r, y - r, x + r, y + r, (255, 255, 255, 235), outline=None)


def time_streaks(st, cx, cy, t, rad=150, n=3):
    for i in range(n):
        r = rad * (0.72 + i * 0.22)
        a0 = (t * (140 + i * 60) + i * 130) % 360
        st.arc(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82, a0, a0 + 105,
               (140, 230, 255, 235), 7)
        a = math.radians(a0 + 105)
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.82
        st.el(x - 9, y - 9, x + 9, y + 9, (255, 240, 170, 255), outline=None)


def clock_fast(st, cx, cy, r, t, speed=1.0, label=None):
    st.el(cx - r, cy - r, cx + r, cy + r, (255, 252, 240, 255), OUTLINE, 5)
    st.el(cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86,
          (230, 245, 255, 255), outline=None)
    for i in range(12):
        a = i * math.pi / 6
        st.line([(cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74),
                 (cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86)],
                OUTLINE, 5 if i % 3 == 0 else 3)
    ma = -math.pi / 2 + t * 5.2 * speed
    ha = -math.pi / 2 + t * 0.44 * speed + 2.2
    st.line([(cx, cy), (cx + math.cos(ha) * r * 0.48, cy + math.sin(ha) * r * 0.48)],
            OUTLINE, 10)
    st.line([(cx, cy), (cx + math.cos(ma) * r * 0.74, cy + math.sin(ma) * r * 0.74)],
            RED, 7)
    st.el(cx - 11, cy - 11, cx + 11, cy + 11, (255, 198, 26, 255), OUTLINE, 3)
    if label:
        st.badge(cx, cy + r + 44, label, 30, RED, pop=abs(math.sin(t * 4)) * 0.5)


def calendar_flip(st, cx, cy, t, s=1.0, months=10, label="THÁNG"):
    wdt, hgt = 150 * s, 178 * s
    st.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy + hgt / 2, 16 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy - hgt / 2 + 46 * s, 16 * s,
          RED, outline=None)
    st.text(cx, cy - hgt / 2 + 24 * s, label, int(27 * s), (255, 255, 255, 255))
    for dx in (-0.3, 0.3):
        st.el(cx + dx * wdt - 9 * s, cy - hgt / 2 - 12 * s,
              cx + dx * wdt + 9 * s, cy - hgt / 2 + 12 * s,
              (190, 200, 215, 255), OUTLINE, 3)
    k = (t * 1.5) % 1.0
    num = int(t * 1.5) % months + 1
    # trang dang lat (meo theo k)
    fold = abs(math.cos(k * math.pi))
    st.poly([(cx - wdt / 2 + 8 * s, cy - hgt / 2 + 52 * s),
             (cx + (wdt / 2 - 8 * s) * (2 * fold - 1) * 0.9,
              cy - hgt / 2 + 40 * s),
             (cx + (wdt / 2 - 8 * s) * (2 * fold - 1) * 0.9, cy + hgt / 2 - 10 * s),
             (cx - wdt / 2 + 8 * s, cy + hgt / 2 - 10 * s)],
            (240, 248, 255, 255), OUTLINE)
    st.text(cx, cy + 26 * s, str(num), int(76 * s), RED, stroke=1)


def ticket(st, cx, cy, s, t, label="VÉ XE", sub="12:00"):
    sway = math.sin(t * 4.2) * 7 * s
    st.rr(cx - 76 * s, cy - 52 * s + sway * 0.3, cx + 76 * s, cy + 52 * s + sway * 0.3,
          14 * s, (255, 248, 214, 255), OUTLINE, 4)
    st.rr(cx - 76 * s, cy - 52 * s + sway * 0.3, cx + 76 * s, cy - 14 * s + sway * 0.3,
          14 * s, (255, 198, 26, 255), outline=None)
    st.text(cx, cy - 32 * s + sway * 0.3, label, int(28 * s), (90, 58, 0, 255))
    st.text(cx, cy + 18 * s + sway * 0.3, sub, int(34 * s), (24, 28, 40, 255))
    for i in range(7):
        x = cx - 60 * s + i * 20 * s
        st.el(x - 4 * s, cy + 40 * s + sway * 0.3 - 4 * s,
              x + 4 * s, cy + 40 * s + sway * 0.3 + 4 * s,
              (190, 170, 130, 255), outline=None)


def coins(st, cx, cy, t, n=6, s=1.0, spread=120):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * (spread / max(n - 1, 1)) \
            + math.sin(t * 5 + i * 1.7) * 6
        y = cy - abs(i - (n - 1) / 2) * 12 + math.sin(t * 6.4 + i * 2.2) * 12
        st.el(x - 23 * s, y - 23 * s, x + 23 * s, y + 23 * s,
              (255, 214, 64, 255), OUTLINE, 3)
        st.el(x - 15 * s, y - 15 * s, x + 15 * s, y + 15 * s,
              (255, 232, 140, 255), outline=None)
        st.text(x, y + 1, "₫", int(24 * s), (150, 96, 0, 255))


def guitar(st, cx, cy, s, t, strum=True):
    """Ghi ta mini treo tren yen xe, can cheo len phai."""
    bob = math.sin(t * 6.2) * 4 * s if strum else 0
    cy = cy + bob
    st.el(cx - 52 * s, cy - 34 * s, cx + 30 * s, cy + 48 * s,
          (196, 120, 62, 255), OUTLINE, 4)
    st.el(cx - 38 * s, cy - 52 * s, cx + 26 * s, cy + 12 * s,
          (222, 150, 84, 255), OUTLINE, 3)
    st.el(cx - 22 * s, cy - 20 * s, cx + 12 * s, cy + 14 * s,
          (70, 42, 26, 255), OUTLINE, 3)
    st.poly([(cx + 8 * s, cy - 34 * s), (cx + 74 * s, cy - 92 * s),
             (cx + 90 * s, cy - 76 * s), (cx + 28 * s, cy - 12 * s)],
            (120, 76, 44, 255), OUTLINE)
    st.rr(cx + 70 * s, cy - 104 * s, cx + 106 * s, cy - 70 * s, 9 * s,
          (90, 56, 34, 255), OUTLINE, 3)
    for i in range(3):
        off = (i - 1) * 7 * s + (math.sin(t * 26 + i) * 2.4 * s if strum else 0)
        st.line([(cx - 30 * s, cy + 26 * s + off * 0.3),
                 (cx + 84 * s, cy - 84 * s + off)], (255, 240, 205, 255), 2)
    if strum:  # guong xe gay dan: vet gay
        gx = cx - 4 * s + math.sin(t * 12.4) * 22 * s
        st.line([(gx, cy - 46 * s), (gx + 14 * s, cy + 22 * s)],
                (255, 255, 255, 230), max(3, int(6 * s)))


def music_notes(st, cx, cy, t, n=6, col=(150, 110, 230, 255), rise=190):
    for i in range(n):
        k = (t * 0.34 + i / n) % 1.0
        x = cx + math.sin(i * 2.4 + t * 2.2) * 66 + (i - n / 2) * 22
        y = cy - k * rise
        s = 15 + (i % 3) * 5
        a = int(255 * (1 - k * 0.75))
        c = col[:3] + (a,)
        st.el(x - s * 0.72, y - s * 0.5, x + s * 0.72, y + s * 0.5, c, outline=None)
        st.line([(x + s * 0.62, y - s * 0.2), (x + s * 0.62, y - s * 2.1)], c,
                max(3, int(s * 0.34)))
        st.poly([(x + s * 0.62, y - s * 2.1), (x + s * 1.55, y - s * 1.75),
                 (x + s * 0.62, y - s * 1.25)], c, outline=None)


def scarf_knit(st, cx, base_y, length, t, grow=1.0, wave=False):
    """Khan len hong quanh co xe + kim dan + cuon len; wave: khan bay nhu co."""
    L = length
    nx, ny = cx + 0.24 * L, base_y - 0.66 * L  # co xe
    # than khan quan quanh co
    st.rr(nx - 0.13 * L, ny - 0.07 * L, nx + 0.13 * L, ny + 0.06 * L, 0.05 * L,
          YARN, OUTLINE, 3)
    for i in range(4):
        x = nx - 0.09 * L + i * 0.06 * L
        st.line([(x, ny - 0.065 * L), (x, ny + 0.055 * L)],
                (232, 84, 138, 255), max(3, int(0.018 * L)))
    if wave:
        pts_top, pts_bot = [], []
        for i in range(9):
            k = i / 8
            x = nx - 0.10 * L - k * 0.62 * L
            y = ny - 0.02 * L - math.sin(k * 5.2 - t * 9) * 0.07 * L - k * 0.10 * L
            pts_top.append((x, y))
            pts_bot.append((x, y + 0.13 * L))
        st.poly(pts_top + pts_bot[::-1], YARN, OUTLINE)
        for i in range(1, 6):
            x, y = pts_top[i]
            st.line([(x, y + 4), (x, y + 0.13 * L - 4)],
                    (255, 190, 220, 255), max(3, int(0.02 * L)))
        for i in range(4):  # tua khan
            x, y = pts_bot[-1]
            st.line([(x, y - 0.10 * L + i * 0.035 * L),
                     (x - 0.09 * L, y - 0.12 * L + i * 0.04 * L
                      + math.sin(t * 9 + i) * 6)], YARN, max(3, int(0.02 * L)))
        return
    # duoi khan dang dan dai dan xuong san
    tail = (0.16 + 0.34 * clamp(grow)) * L
    sway = math.sin(t * 3.4) * 0.03 * L
    st.poly([(nx - 0.11 * L, ny + 0.04 * L), (nx + 0.02 * L, ny + 0.04 * L),
             (nx - 0.02 * L + sway, ny + tail), (nx - 0.15 * L + sway, ny + tail)],
            YARN, OUTLINE)
    rows = int(3 + grow * 6)
    for i in range(rows):
        y = ny + 0.08 * L + i * (tail - 0.06 * L) / max(rows, 1)
        st.line([(nx - 0.135 * L + sway * i / rows, y),
                 (nx + 0.005 * L + sway * i / rows, y)],
                (255, 190, 220, 255), max(3, int(0.016 * L)))
    # kim dan cheo nhau nhip nhang tren duoi khan
    kx, ky = nx - 0.05 * L + sway, ny + tail - 0.02 * L
    for sgn in (-1, 1):
        a = math.sin(t * 7.6 + (0 if sgn < 0 else math.pi)) * 0.22
        ex = kx + sgn * 0.30 * L * math.cos(a)
        ey = ky - 0.20 * L + sgn * math.sin(a) * 0.16 * L
        st.line([(kx, ky), (ex, ey)], (210, 220, 232, 255), max(3, int(0.02 * L)))
        st.el(ex - 7, ey - 7, ex + 7, ey + 7, (255, 198, 26, 255), OUTLINE, 2)
    # cuon len + soi len noi toi khan
    bx, by = nx - 0.34 * L, base_y - 0.09 * L
    st.line([(bx, by - 0.06 * L), (kx - 0.06 * L, ky + 0.04 * L)],
            YARN, max(3, int(0.016 * L)))
    st.el(bx - 0.085 * L, by - 0.085 * L, bx + 0.085 * L, by + 0.085 * L,
          YARN, OUTLINE, 3)
    for i in range(3):
        st.arc(bx - 0.07 * L, by - 0.07 * L + i * 0.045 * L,
               bx + 0.07 * L, by + 0.02 * L + i * 0.045 * L, 10, 170,
               (232, 84, 138, 255), 3)


def hero_bike(st, cx, base_y, length, t, scarf=0.0, scarf_wave=False,
              with_guitar=False, strum=True, sunglasses=False, bounce=0.0,
              tilt=0.0, mirror_wave=False):
    by = base_y - abs(math.sin(t * 6.4)) * bounce
    st.scooter(cx, by, length, t=t, tilt=tilt)
    L = length
    if scarf > 0 or scarf_wave:
        scarf_knit(st, cx, by, L, t, grow=scarf, wave=scarf_wave)
    if with_guitar:
        guitar(st, cx - 0.16 * L, by - 0.72 * L, L / 320, t, strum=strum)
    if sunglasses:  # kinh ram deo tren 2 guong (mua he)
        for (mx, my, r) in ((cx + 0.13 * L, by - 0.955 * L, 0.062 * L),
                            (cx + 0.305 * L, by - 0.98 * L, 0.068 * L)):
            st.el(mx - r, my - r * 0.72, mx + r, my + r * 0.72,
                  (30, 34, 48, 255), OUTLINE, 3)
            st.line([(mx - r * 0.6, my + r * 0.3), (mx + r * 0.2, my - r * 0.45)],
                    (255, 255, 255, 230), max(3, int(0.018 * L)))
        st.line([(cx + 0.19 * L, by - 0.965 * L), (cx + 0.24 * L, by - 0.975 * L)],
                OUTLINE, max(3, int(0.02 * L)))
    if mirror_wave:  # guong vay chao + tim
        mx, my = cx + 0.305 * L, by - 0.98 * L
        for i in range(3):
            r = 0.10 * L + i * 0.055 * L + math.sin(t * 6 + i) * 5
            st.arc(mx - r, my - r, mx + r, my + r, -70, 40,
                   (255, 150, 180, 235), 6)
        hx = mx + 0.16 * L + math.sin(t * 5) * 8
        hy = my - 0.16 * L + math.cos(t * 5) * 8
        s = 0.055 * L
        st.poly([(hx, hy + s), (hx - s * 1.2, hy - s * 0.2), (hx - s * 0.55, hy - s),
                 (hx, hy - s * 0.35), (hx + s * 0.55, hy - s),
                 (hx + s * 1.2, hy - s * 0.2)], (255, 90, 130, 255), OUTLINE)


def attendant(st, gx, gy, h, t, expr="cuoi", pose="point_up", look=0.6):
    """Nhan vien bai xe: tho + mu xanh ngoc huy hieu P + ao ghi le cam."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.35), look=look)
    # ao ghi le cam (than: gy-0.605h .. gy-0.325h)
    st.rr(gx - h * 0.145, gy - h * 0.585, gx + h * 0.145, gy - h * 0.36, 18,
          (255, 140, 40, 235), outline=None)
    st.poly([(gx - h * 0.07, gy - h * 0.585), (gx + h * 0.07, gy - h * 0.585),
             (gx, gy - h * 0.44)], (255, 252, 240, 255), outline=None)
    for sgn in (-1, 1):
        st.line([(gx + sgn * h * 0.10, gy - h * 0.60),
                 (gx + sgn * h * 0.10, gy - h * 0.34)],
                (255, 240, 170, 255), 7)
    top = gy - h
    hw = h * 0.27
    st.d.pieslice([D(gx - hw), D(top - h * 0.045), D(gx + hw), D(top + h * 0.20)],
                  start=180, end=360, fill=TEAL, outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - hw - 6, top + h * 0.055, gx + hw + 6, top + h * 0.105, 12,
          (10, 140, 128, 255), OUTLINE, 3)
    st.el(gx - 17, top - h * 0.03, gx + 17, top + h * 0.04,
          (255, 214, 64, 255), OUTLINE, 2)
    st.text(gx, top + h * 0.005, "P", 26, (120, 70, 0, 255))


def audience_bikes(st, t, y=1086, xs=(84, 196, 524, 636), s=0.62, clap=False):
    """Khan gia la cac xe khac nhun theo nhip / guong vo tay."""
    cols = [(120, 190, 240, 255), (255, 160, 180, 255),
            (160, 230, 180, 255), (200, 180, 255, 255)]
    for i, cx in enumerate(xs):
        bob = abs(math.sin(t * 6.4 + i * 1.5)) * 13
        by = y - bob
        col = cols[i % 4]
        st.shadow(cx, y + 6, 150 * s, 40)
        for dx in (-46, 48):
            st.el(cx + (dx - 24) * s, by - 48 * s, cx + (dx + 24) * s, by,
                  (36, 40, 54, 255), OUTLINE, 3)
            st.el(cx + (dx - 10) * s, by - 34 * s, cx + (dx + 10) * s, by - 14 * s,
                  (210, 220, 232, 255), OUTLINE, 2)
        st.poly([(cx - 58 * s, by - 34 * s), (cx - 30 * s, by - 78 * s),
                 (cx + 26 * s, by - 80 * s), (cx + 58 * s, by - 44 * s),
                 (cx + 40 * s, by - 30 * s), (cx - 34 * s, by - 28 * s)], col, OUTLINE)
        st.rr(cx - 44 * s, by - 96 * s, cx + 22 * s, by - 76 * s, 10 * s,
              (36, 40, 54, 255), OUTLINE, 3)
        hx = cx + 52 * s
        st.line([(cx + 38 * s, by - 66 * s), (hx, by - 112 * s)], OUTLINE,
                max(4, int(9 * s)))
        for sgn in (-1, 1):
            sway = math.sin(t * 9 + i * 2 + sgn) * (16 if clap else 7) * s
            mx = hx + sgn * 26 * s + sway
            my = by - 142 * s - (abs(math.sin(t * 9 + i)) * 12 * s if clap else 0)
            st.line([(hx + sgn * 12 * s, by - 114 * s), (mx, my)], OUTLINE, 4)
            st.el(mx - 13 * s, my - 14 * s, mx + 13 * s, my + 14 * s,
                  (190, 235, 255, 255), OUTLINE, 3)
        # mat cuoi tren yem truoc
        ex, ey = cx + 40 * s, by - 58 * s
        for sgn in (-1, 1):
            st.el(ex + sgn * 13 * s - 6 * s, ey - 8 * s, ex + sgn * 13 * s + 6 * s,
                  ey + 6 * s, (24, 28, 40, 255), outline=None)
        st.arc(ex - 14 * s, ey - 4 * s, ex + 14 * s, ey + 18 * s, 20, 160,
               OUTLINE, max(3, int(5 * s)))


def poster(st, cx, cy, t, s=1.0, title="BAN NHẠC XE", lines=("TỐI NAY!", "VÉ 1 CUỘN LEN")):
    st.rr(cx - 168 * s, cy - 196 * s, cx + 168 * s, cy + 196 * s, 24 * s,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - 168 * s, cy - 196 * s, cx + 168 * s, cy - 104 * s, 24 * s,
          (150, 90, 220, 255), outline=None)
    st.text(cx, cy - 152 * s, title, int(40 * s), (255, 255, 255, 255), stroke=1)
    hero_bike(st, cx, cy + 134 * s, 196 * s, t, scarf=0.8, with_guitar=True)
    music_notes(st, cx + 90 * s, cy - 60 * s, t, n=4, rise=90)
    for i, ln in enumerate(lines):
        st.text(cx, cy + (138 + i * 44) * s, ln, int(34 * s),
                RED if i == 0 else (24, 28, 40, 255), stroke=1 if i == 0 else 0)


def stamp(st, cx, cy, t, k, txt="ĐÃ TRẢ"):
    if k <= 0:
        return
    drop = (1 - ease(clamp(k), "out")) * 190
    sc = 1 + (1 - clamp(k)) * 0.5
    st.rr(cx - 80 * sc, cy - 40 * sc - drop, cx + 80 * sc, cy + 40 * sc - drop,
          16, (255, 255, 255, 40), (40, 180, 90, 255), 6)
    st.text(cx, cy - drop, txt, int(40 * sc), (40, 180, 90, 255), stroke=1)
    if k > 0.85:
        st.sparkles(cx, cy - 60, t, n=6, rad=110, col=(90, 230, 150, 255))


def confetti(st, t, n=36, y0=240, y1=1020):
    cols = [(255, 110, 140, 255), (255, 214, 64, 255), (110, 230, 190, 255),
            (140, 190, 255, 255), (210, 150, 255, 255)]
    for i in range(n):
        k = ((t * 90 + (i * 173) % 800) % (y1 - y0)) / (y1 - y0)
        x = 30 + (i * 0.618 % 1.0) * 660 + math.sin(t * 3 + i * 2.4) * 22
        y = lerp(y0, y1, k)
        a = t * 6 + i
        dx, dy = math.cos(a) * 13, math.sin(a) * 7
        st.line([(x - dx, y - dy), (x + dx, y + dy)], cols[i % 5], 8)


def spotlight(st, cx, tx, ty, t, col=(255, 240, 170)):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    sway = math.sin(t * 1.7 + cx) * 40
    d.polygon([(D(cx), D(120)), (D(tx - 170 + sway), D(ty)),
               (D(tx + 170 + sway), D(ty))], fill=col + (46,))
    d.ellipse([D(tx - 190 + sway), D(ty - 42), D(tx + 190 + sway), D(ty + 42)],
              fill=col + (60,))
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.12), (356, 672, 1.20))
CAM[11] = ((360, 700, 1.00), (360, 694, 1.06))
CAM[15] = ((360, 690, 1.05), (366, 684, 1.02))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (1, 17):
        cx += math.sin(t * 21) * 2.4
        cy += math.cos(t * 25) * 1.6
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    if sn <= 6:
        variant = "lot"
    elif sn <= 10:
        variant = "booth"
    elif sn in (15, 16):
        variant = "gate"
    else:
        variant = "stage"
    st = Stage(_bg(variant))
    gy = 1070
    bob = math.sin(t * 4.2) * 6
    walk = math.sin(t * 6.2) * 0.75
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))

    if sn == 1:  # hook: ve luc trua, xe dang dan khan trong tuyet
        hero_bike(st, 528, gy + 24, 368, t, scarf=0.55 + 0.1 * math.sin(t * 2))
        snow(st, t, n=30)
        st.tu(175, gy + bob * 0.4, 430, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        ticket(st, 345, 765, 0.9, t, "VÉ XE", "12:00")
        st.sparkles(520, gy - 270, t, n=6, rad=120)
        st.badge(350, 252, "XE ĐANG ĐAN KHĂN?!", 48, RED,
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # nhan vien giai thich luat: dong ho quay nhanh, lich lat
        clock_fast(st, 362, 515, 96, t, speed=1.0)
        time_streaks(st, 362, 515, t, rad=138)
        calendar_flip(st, 578, 525, t, s=0.72)
        attendant(st, 155, gy, 415, t, expr="cuoi", pose="point_up", look=0.9)
        st.tu(568, gy + bob * 0.4, 405, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.7, t=t)
        st.bubble(285, 402, "1 phút = 1 tháng!", 32, tail=(215, 500),
                  fill=(215, 255, 240, 255))
        st.badge(350, 252, "TRONG BÃI THỜI GIAN CHẠY NHANH!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 3:  # Na dem 10 thang: khan gan xong, kinh ram mua he
        hero_bike(st, 540, gy + 22, 360, t, scarf=0.95, sunglasses=True)
        for i in range(10):  # so thang nay len dan
            k = seg(lt, 0.5 + i * 0.72, 1.3 + i * 0.72)
            if k > 0:
                x = 84 + i * 61
                y = 468 - math.sin(i / 9 * math.pi) * 40 - (1 - k) * 36
                r = 21 + 5 * k
                st.el(x - r, y - r, x + r, y + r,
                      (150, 110, 230, 255) if i < 9 else RED, (255, 255, 255, 255), 3)
                st.text(x, y + 1, str(i + 1), 27, (255, 255, 255, 255))
        # icon mua xoay vong tren xe
        season = int(lt / 2.2) % 4
        sx, sy = 548, 598 + math.sin(t * 3.4) * 10
        if season == 0:
            for i in range(6):
                a = i * math.pi / 3 + t * 0.8
                st.line([(sx, sy), (sx + math.cos(a) * 34, sy + math.sin(a) * 34)],
                        (170, 225, 255, 255), 6)
        elif season == 1:
            st.el(sx - 30, sy - 30, sx + 30, sy + 30, (255, 224, 92, 255),
                  (255, 176, 0, 255), 4)
            for i in range(8):
                a = i * math.pi / 4 + t
                st.line([(sx + math.cos(a) * 38, sy + math.sin(a) * 38),
                         (sx + math.cos(a) * 52, sy + math.sin(a) * 52)],
                        (255, 196, 40, 255), 5)
        elif season == 2:
            st.poly([(sx, sy - 38), (sx + 28, sy + 16), (sx, sy + 38),
                     (sx - 28, sy + 16)], (255, 150, 60, 255), OUTLINE)
            st.line([(sx, sy - 34), (sx, sy + 44)], (160, 90, 40, 255), 5)
        else:
            for i in range(5):
                a = i * 2 * math.pi / 5 + t * 0.6
                px, py = sx + math.cos(a) * 26, sy + math.sin(a) * 26
                st.el(px - 17, py - 17, px + 17, py + 17,
                      (255, 150, 190, 255), OUTLINE, 2)
            st.el(sx - 14, sy - 14, sx + 14, sy + 14, (255, 214, 64, 255), OUTLINE, 2)
        st.person("na", 140, gy, 405, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(292, gy + 24 + bob * 0.4, 395, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        snow(st, t, n=16, x0=380, x1=700)
        st.badge(350, 252, "10 PHÚT = 10 THÁNG!", 48, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:  # Tu gio nam tien le, xe vay guong nhu ban cu
        hero_bike(st, 532, gy + 24, 365, t, scarf=0.9, mirror_wave=True)
        snow(st, t, n=22, x0=340, x1=700)
        st.tu(195, gy + bob * 0.4, 425, expr="ngac", pose="cheer",
              blink=blink_at(t), look=1.0, t=t)
        coins(st, 195, 548, t, n=6, s=0.8, spread=250)
        st.bubble(205, 428, "đổi tiền lẻ thôi mà!", 30, tail=(205, 520),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "CHỈ ĐI MỘT CHÚT THÔI MÀ!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # Bap phat hien ghi ta mini, xe khac nhun theo nhip
        audience_bikes(st, t, y=1102, xs=(78, 648), s=0.82)
        hero_bike(st, 545, gy + 20, 358, t, scarf=0.85, with_guitar=True, bounce=9)
        music_notes(st, 515, gy - 310, t, n=7)
        st.person("bap", 132, gy, 400, expr="ngac", pose="point",
                  blink=blink_at(t, 0.15), look=1.0, squash=laugh_sq())
        st.tu(308, gy + 24 + bob * 0.4, 392, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.badge(350, 252, "XE HỌC ĐÀN LUÔN RỒI!", 46, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 6:  # ap phich ban nhac, khan gia xep hang mua ve
        poster(st, 360, 592, t, s=0.8)
        attendant(st, 614, gy, 400, t, expr="tit", pose="point_l", look=-0.9)
        st.tu(120, gy + bob * 0.4, 405, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        audience_bikes(st, t, y=1102, xs=(92, 638), s=0.82, clap=True)
        st.badge(350, 252, "XE LẬP BAN NHẠC BÁN VÉ!", 44, (150, 90, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:  # Na xem ap phich luu dien khap cac goc bai
        # ban do luu dien: cac goc bai + duong di dut net
        st.rr(340, 404, 664, 796, 24, (255, 252, 240, 255), OUTLINE, 4)
        st.rr(340, 404, 664, 478, 24, (150, 90, 220, 255), outline=None)
        st.text(502, 442, "LƯU DIỄN KHẮP BÃI", 27, (255, 255, 255, 255), stroke=1)
        stops = [(408, 560), (540, 524), (612, 618), (505, 694), (405, 718)]
        prog = seg(lt, 0.6, 8.6)
        for i in range(len(stops) - 1):
            x0, y0 = stops[i]
            x1, y1 = stops[i + 1]
            for j in range(9):
                k0, k1 = j / 9, (j + 0.55) / 9
                if (i + k1) / (len(stops) - 1) <= prog + 0.12:
                    st.line([(lerp(x0, x1, k0), lerp(y0, y1, k0)),
                             (lerp(x0, x1, k1), lerp(y0, y1, k1))],
                            RED, 6)
        for i, (x, y) in enumerate(stops):
            on = prog >= i / (len(stops) - 1)
            st.el(x - 17, y - 17, x + 17, y + 17,
                  (255, 214, 64, 255) if on else (210, 218, 230, 255), OUTLINE, 3)
            st.text(x, y + 1, "★", 24, (150, 96, 0, 255) if on else (130, 140, 155, 255))
        hero_bike(st, 502, 788, 150, t, scarf=0.7, with_guitar=True, bounce=6)
        st.person("na", 142, gy, 408, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(288, gy + 24 + bob * 0.4, 390, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        snow(st, t, n=14, x0=350, x1=700, y0=820)
        st.badge(350, 252, "CÓ CẢ SỰ NGHIỆP ÂM NHẠC!", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 8:  # Tu don xe, xe lac guong chi lich dien toi nay
        shake = math.sin(t * 7.2) * 2.6
        hero_bike(st, 540, gy + 22, 358, t, scarf=0.85, with_guitar=True,
                  strum=False, tilt=shake)
        calendar_flip(st, 455, 452, t, s=0.68, months=1, label="TỐI NAY")
        st.bubble(292, 395, "tối nay diễn mà!", 30, tail=(500, 540),
                  fill=(255, 240, 205, 255))
        st.tu(178, gy + bob * 0.4, 420, expr="lo", pose="plead",
              blink=blink_at(t), look=1.0, t=t)
        ticket(st, 302, 805, 0.78, t, "VÉ XE", "12:10")
        st.badge(350, 252, "XE CHƯA MUỐN VỀ!", 48, RED,
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # khan gia nan ni, xe gay doan nhac buon
        hero_bike(st, 545, gy + 20, 358, t, scarf=0.9, with_guitar=True, bounce=3)
        music_notes(st, 512, gy - 300, t, n=6, col=(110, 160, 255, 255), rise=150)
        st.person("bap", 135, gy, 398, expr="lo", pose="plead",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(305, gy + 24 + bob * 0.4, 400, expr="lo", pose="plead",
              blink=blink_at(t), look=0.9, t=t)
        audience_bikes(st, t, y=1102, xs=(82, 642), s=0.82)
        for x in (82, 640):  # tim nan ni tren khan gia xe
            hx, hy = x + 30, 982 + math.sin(t * 5 + x) * 8
            st.poly([(hx, hy + 16), (hx - 19, hy - 3), (hx - 9, hy - 16),
                     (hx, hy - 6), (hx + 9, hy - 16), (hx + 19, hy - 3)],
                    (255, 90, 130, 255), OUTLINE)
        st.badge(350, 252, "CẢ BÃI ĐANG CHỜ NGHE NHẠC!", 40, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 10:  # Na tra tien gui, dong dau, dong ho cham lai
        slow = max(0.12, 1.0 - seg(lt, 3.4, 8.6) * 0.88)
        clock_fast(st, 150, 498, 78, t, speed=slow)
        attendant(st, 592, gy, 428, t, expr="cuoi", pose="give", look=-0.9)
        # quay dem ve sau nhan vien: che chan tu nhien, khong che mat/than tren
        st.rr(396, 884, 702, 1086, 20, (150, 104, 64, 255), OUTLINE, 4)
        st.rr(382, 856, 716, 900, 16, (186, 136, 86, 255), OUTLINE, 4)
        st.person("na", 252, gy, 408, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        coins(st, 420, 812 + math.sin(t * 4) * 8, t, n=5, s=0.78, spread=120)
        stamp(st, 505, 968, t, seg(lt, 4.6, 5.6))
        ticket(st, 642, 968, 0.58, t, "VÉ XE", "ĐÃ TRẢ")
        st.tu(102, gy + bob * 0.4, 378, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        st.badge(150, 612, "CHẬM LẠI…" if slow < 0.6 else "QUAY NHANH!",
                 25, (64, 130, 220, 255), pop=0.3)
        st.badge(350, 252, "THANH TOÁN XONG, CHỜ XE DIỄN!", 40, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 11:  # Tu ngoi ghe khan gia xem ban nhac xe dien
        spotlight(st, 150, 505, 1000, t)
        spotlight(st, 580, 505, 1000, t + 2.0, col=(190, 220, 255))
        hero_bike(st, 505, 1006, 355, t, scarf=0.9, with_guitar=True, bounce=12)
        music_notes(st, 465, 690, t, n=8)
        # ghe khan gia + Tu ngoi (ha thap, pose sit)
        st.rr(66, 946, 262, 1096, 22, (196, 48, 88, 255), OUTLINE, 4)
        st.rr(66, 946, 262, 1000, 22, (224, 80, 118, 255), outline=None)
        st.tu(164, 1046, 392, expr="tit", pose="cheer", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        audience_bikes(st, t, y=1104, xs=(345, 620), s=0.76, clap=True)
        st.badge(350, 252, "BUỔI DIỄN BẮT ĐẦU!", 48, (150, 90, 220, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 12:  # MC gioi thieu, khan bay nhu co, khan gia vo tay
        spotlight(st, 360, 515, 1000, t)
        hero_bike(st, 515, 1008, 350, t, scarf_wave=True, with_guitar=True, bounce=13)
        music_notes(st, 475, 675, t, n=8, col=(255, 150, 90, 255))
        confetti(st, t, n=30)
        attendant(st, 160, gy, 415, t, expr="tit", pose="cheer", look=0.8)
        # micro tren tay MC
        mx, my = 160 + 0.48 * 415, gy - 0.92 * 415
        st.line([(mx, my), (mx + 34, my - 52)], OUTLINE, 9)
        st.el(mx + 18, my - 88, mx + 62, my - 44, (60, 66, 84, 255), OUTLINE, 3)
        st.sound_waves(mx + 52, my - 66, t, col=(120, 230, 170), n=3, big=0.9)
        audience_bikes(st, t, y=1104, xs=(98, 628), s=0.78, clap=True)
        st.badge(350, 252, "BUỔI DIỄN CUỐI CÙNG!", 46, RED,
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 13:  # Bap vay den pin, Na ghi hinh, Tu reo ho
        spotlight(st, 200, 565, 1000, t)
        hero_bike(st, 578, 1006, 308, t, scarf_wave=True, with_guitar=True, bounce=12)
        music_notes(st, 530, 690, t, n=7, col=(255, 214, 64, 255))
        st.person("bap", 125, gy - 14, 390, expr="tit", pose="cheer", blink=0,
                  look=1.0, squash=laugh_sq())
        # den pin vay theo nhip
        fx = 285 + math.sin(t * 5.6) * 24
        fy = 648 + math.cos(t * 5.6) * 12
        st.rr(fx - 13, fy - 8, fx + 13, fy + 44, 8, (60, 66, 84, 255), OUTLINE, 3)
        st.el(fx - 19, fy - 34, fx + 19, fy + 4, (255, 248, 200, 255), OUTLINE, 3)
        st.sparkles(fx, fy - 16, t, n=5, rad=52, col=(255, 248, 200, 255))
        st.person("na", 275, gy + 26, 365, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=0.9)
        # dien thoai ghi hinh + cham do REC
        st.rr(338, 782, 398, 878, 12, (30, 34, 48, 255), OUTLINE, 3)
        st.rr(346, 794, 390, 852, 8, (150, 210, 245, 255), outline=None)
        if int(t * 2) % 2 == 0:
            st.el(350, 798, 366, 814, RED, outline=None)
        st.tu(428, gy - 14 + bob * 0.4, 385, expr="tit", pose="cheer", blink=0,
              look=0.8, squash=laugh_sq(2), t=t)
        audience_bikes(st, t, y=1106, xs=(84, 652), s=0.72, clap=True)
        st.badge(350, 252, "XE TÚ THÀNH NGÔI SAO!", 46, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 14:  # xe cu i chao, cat dan, lan ve phia Tu
        k = seg(lt, 1.2, 8.0)
        bow = math.sin(clamp(lt / 2.4) * math.pi) * 7 if lt < 2.4 else 0
        bx = lerp(560, 465, ease(k, "io"))
        hero_bike(st, bx, 1008, 330, t, scarf=0.9, mirror_wave=True, tilt=bow)
        # hop dan cat ben yen
        st.rr(bx + 118, 1008 - 96, bx + 224, 1008 - 8, 18,
              (90, 56, 34, 255), OUTLINE, 4)
        st.line([(bx + 118, 1008 - 52), (bx + 224, 1008 - 52)],
                (255, 214, 64, 255), 6)
        st.sparkles(bx + 110, 720, t, n=6, rad=76)
        confetti(st, t, n=18)
        st.person("na", 138, gy - 18, 395, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(282, gy + 22 + bob * 0.4, 398, expr="tit", pose="wave_a"
              if int(t * 2.4) % 2 == 0 else "wave_b", blink=0, look=1.0,
              squash=laugh_sq(), t=t)
        audience_bikes(st, t, y=1104, xs=(98, 642), s=0.76, clap=True)
        st.badge(350, 252, "DIỄN XONG RỒI, VỀ NHÀ THÔI!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 15:  # dat xe ra cong: tuyet tan, nang trua ben ngoai
        k = seg(lt, 0.4, 8.4)
        bx = lerp(430, 545, ease(k, "io"))
        hero_bike(st, bx, gy + 26, 315, t, scarf=0.85, with_guitar=False)
        # hop dan sau yen
        st.rr(bx - 168, gy - 248, bx - 72, gy - 176, 16,
              (90, 56, 34, 255), OUTLINE, 4)
        st.line([(bx - 168, gy - 212), (bx - 72, gy - 212)],
                (255, 214, 64, 255), 6)
        st.tu(bx - 310, gy + bob * 0.3, 420, expr="tit", pose="push", blink=0,
              look=1.0, leg=walk, squash=laugh_sq(), t=t)
        snow(st, t, n=int(26 * (1 - k)) + 4, x0=16, x1=430)
        # vung nuoc tuyet tan + tia nang
        st.el(120, 1064, 420, 1112, (170, 220, 250, 200), outline=None)
        st.sparkles(560, 560, t, n=7, rad=130, col=(255, 224, 92, 255))
        st.badge(350, 252, "VỀ NHÀ THÔI XE ƠI!", 48, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 16:  # nhan vien + khan gia tien, Tu dat xe ra cong
        k = seg(lt, 0.4, 8.4)
        bx = lerp(500, 588, ease(k, "io"))
        hero_bike(st, bx, gy + 28, 262, t, scarf=0.85, mirror_wave=True)
        st.tu(bx - 225, gy + bob * 0.3, 405, expr="tit", pose="push", blink=0,
              look=1.0, leg=walk, squash=laugh_sq(), t=t)
        attendant(st, 118, gy, 415, t, expr="tit", pose="wave_a"
                  if int(t * 2.4) % 2 == 0 else "wave_b", look=0.9)
        st.bubble(300, 498, "lần sau hẹn giờ nhé!", 30, tail=(190, 585),
                  fill=(215, 255, 240, 255))
        snow(st, t, n=12, x0=16, x1=380)
        st.badge(350, 252, "TẠM BIỆT BAN NHẠC XE!", 46, (64, 170, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 17:  # xe xin o lai them 1 phut = 1 thang luu dien (slow-mo)
        hero_bike(st, 542, gy + 22, 358, t, scarf=0.9, with_guitar=True,
                  bounce=5)
        calendar_flip(st, 440, 540, t * 0.55, s=0.72, months=12, label="LƯU DIỄN")
        time_streaks(st, 548, 800, t * 0.5, rad=190, n=3)
        music_notes(st, 500, gy - 300, t * 0.6, n=6, rise=150)
        st.person("bap", 135, gy, 398, expr="ngac", pose="point",
                  blink=blink_at(t, 0.15), look=1.0, squash=laugh_sq())
        st.tu(308, gy + 24 + bob * 0.4, 400, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        st.bubble(330, 400, "thêm 1 phút nữa nhé?", 30, tail=(520, 560),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "+1 PHÚT = 1 THÁNG LƯU DIỄN!", 42, (150, 90, 220, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    else:  # 18 chot: ca nhom cho them 1 phut, xe gay dan chao
        spotlight(st, 170, 558, 1000, t)
        spotlight(st, 570, 558, 1000, t + 1.6, col=(255, 200, 220))
        hero_bike(st, 558, 1008, 330, t, scarf_wave=True, with_guitar=True,
                  bounce=12)
        music_notes(st, 525, 685, t, n=8)
        confetti(st, t, n=34)
        snow(st, t, n=16, y0=300, y1=900)
        st.tu(148, gy + bob * 0.4, 418, expr="tit", pose="cover_ears", blink=0,
              look=0.9, squash=laugh_sq(), t=t)
        st.person("na", 318, gy + 26, 372, expr="tit", pose="cheer", blink=0,
                  look=0.8, squash=laugh_sq(1))
        audience_bikes(st, t, y=1106, xs=(88, 650), s=0.74, clap=True)
        st.badge(350, 252, "CHỜ THÊM 1 PHÚT NỮA!", 48, RED,
                 pop=abs(math.sin(t * 4.0)) * 0.8)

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
    txt = "XE27 • GỬI XE QUA MỘT MÙA ĐÔNG"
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
    rng = np.random.default_rng(27)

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
        if kind == "pluck":  # day ghi ta
            sig = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph) \
                + 0.08 * np.sin(4 * ph)
            decay = decay or dur * 0.55
        else:
            sig = np.sin(ph) + 0.25 * np.sin(2 * ph)
        return sig * env(length, 0.006, decay) * gain

    def noise(dur, gain=0.25, lp=40, decay=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def knit_clicks(t0, dur=5.0, gain=0.09, pan=0.3):
        """Kim dan len: click go nhe nhip deu."""
        i = 0
        while i * 0.42 < dur:
            for j in range(2):
                add(noise(0.035, gain, lp=6, decay=0.02),
                    t0 + i * 0.42 + j * 0.13, pan=pan)
                add(tone(2400, 1900, 0.04, gain * 0.35, "sine", decay=0.02),
                    t0 + i * 0.42 + j * 0.13, pan=pan)
            i += 1

    def clock_ticks(t0, dur=7.0, gain=0.10, rate=0.16):
        i = 0
        while i * rate < dur:
            add(noise(0.03, gain, lp=5, decay=0.018), t0 + i * rate,
                pan=-0.2 if i % 2 else 0.2)
            add(tone(1700 if i % 2 else 2100, 1500, 0.035, gain * 0.4,
                     "sine", decay=0.02), t0 + i * rate)
            i += 1

    def page_flips(t0, dur=7.0, gain=0.11):
        """Lat lich: xoat giay ngan lap lai."""
        i = 0
        while i * 0.67 < dur:
            length = int(0.22 * SR)
            sig = np.convolve(rng.standard_normal(length), np.ones(8) / 8,
                              mode="same") * 2.8
            tt = np.arange(length) / SR
            sig = sig * np.sin(np.pi * tt / 0.22) ** 2 * gain
            add(sig, t0 + i * 0.67, pan=0.35 if i % 2 else -0.1)
            i += 1

    def coin_clinks(t0, count=6, gain=0.11):
        for i in range(count):
            f = 2093 + (i % 3) * 349
            add(tone(f, f, 0.34, gain, "sine", decay=0.15), t0 + i * 0.17,
                pan=-0.25 + i * 0.1)
            add(tone(f * 1.5, f * 1.5, 0.22, gain * 0.45, "sine", decay=0.1),
                t0 + i * 0.17)

    def guitar_line(t0, notes, gap=0.24, gain=0.13, pan=0.15):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.62, gain, "pluck", decay=0.34), t0 + i * gap,
                pan=pan if i % 2 else -pan)
            add(tone(f / 2, f / 2, 0.5, gain * 0.5, "pluck", decay=0.3),
                t0 + i * gap)

    def applause(t0, dur=4.0, gain=0.13):
        i = 0
        while i * 0.09 < dur:
            add(noise(0.07, gain * (0.6 + 0.4 * math.sin(i * 1.7)), lp=10,
                      decay=0.045), t0 + i * 0.09,
                pan=0.45 if i % 3 == 0 else (-0.45 if i % 3 == 1 else 0.0))
            i += 1

    def wind_snow(t0, dur=7.0, gain=0.07):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(120) / 120,
                          mode="same") * 11
        tt = np.arange(length) / SR
        swell = 0.5 + 0.5 * np.sin(2 * np.pi * 0.14 * tt)
        add(sig * swell * env(length, 0.6) * gain, t0)

    def ting(t0, gain=0.12, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.4, gain, "pluck", decay=0.24), t0 + i * gap)

    def pop(t0, gain=0.16):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def stamp_thud(t0, gain=0.22):
        add(tone(140, 62, 0.3, gain, "sine", decay=0.16), t0)
        add(noise(0.09, gain * 0.7, lp=16, decay=0.06), t0)

    def steps(t0, dur=6.0, gain=0.09):
        i = 0
        while i * 0.48 < dur:
            add(noise(0.1, gain, lp=26, decay=0.07), t0 + i * 0.48,
                pan=-0.25 if i % 2 else 0.25)
            i += 1

    # nhac nen ke thua xe27: NHAC-027 go roi bai xe thoi gian (loop)
    p = B._asset("assets/nhac/NHAC-027*xe27.wav")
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
    # SFX ke thua xe27
    for pat, t0, g in (("assets/sfx/SFX-105*xe27.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-106*xe27.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-107*xe27.wav", 102.3, 0.9),
                       ("assets/sfx/SFX-108*xe27.wav", 156.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc 0,3,13,23,33,43,53,63,73,83,
    # 93,102,111,120,129,138,147,156)
    knit_clicks(0.4, 2.4, 0.11); wind_snow(0.3, 2.6, 0.08); pop(1.5, 0.15)  # 1
    clock_ticks(3.4, 8.8, 0.10); page_flips(3.8, 8.2, 0.10)                 # 2 luat
    ting(5.2, 0.11, 1760)
    for i in range(10):                                                     # 3 dem thang
        ting(13.9 + i * 0.72, 0.09, 1047 + i * 88)
    knit_clicks(14.0, 7.5, 0.08); wind_snow(13.5, 8.5, 0.06)
    coin_clinks(23.8, 7, 0.12); knit_clicks(24.5, 6.0, 0.07)                # 4 tien le
    arp(28.6, [784, 988, 1175], gain=0.10)
    guitar_line(33.6, [392, 494, 587, 784, 587, 494, 392, 494, 587, 784,     # 5 ghi ta
                       880, 784, 587, 494], gap=0.52, gain=0.13)
    applause(40.6, 2.0, 0.09)
    applause(43.6, 5.5, 0.11); coin_clinks(46.6, 5, 0.10)                   # 6 ban ve
    guitar_line(48.4, [523, 659, 784, 659], gap=0.4, gain=0.11)
    page_flips(53.6, 6.0, 0.09)                                             # 7 luu dien
    guitar_line(55.0, [440, 554, 659, 880, 659, 554], gap=0.62, gain=0.11)
    clock_ticks(63.4, 4.0, 0.07, rate=0.24)                                 # 8 xe lac guong
    guitar_line(66.0, [587, 587, 494, 440], gap=0.55, gain=0.11)
    guitar_line(73.6, [440, 392, 349, 330, 349, 392, 440], gap=0.95,         # 9 nhac buon
                gain=0.12)
    applause(79.6, 2.6, 0.08)
    coin_clinks(84.0, 6, 0.12); stamp_thud(87.9, 0.24); ting(88.6, 0.12, 2093)  # 10
    clock_ticks(83.4, 3.4, 0.09, rate=0.16)
    clock_ticks(87.4, 4.6, 0.07, rate=0.52)  # dong ho cham lai
    applause(93.4, 3.0, 0.13)                                               # 11 dien
    guitar_line(94.6, [392, 494, 587, 784, 988, 784, 587, 784, 880, 784,
                       587, 494, 587, 659], gap=0.46, gain=0.14)
    applause(102.4, 4.5, 0.14)                                              # 12 MC + vo tay
    guitar_line(104.0, [523, 659, 784, 1047, 784, 659, 784, 880], gap=0.5,
                gain=0.14)
    applause(111.4, 5.0, 0.13)                                              # 13 ngo i sao
    guitar_line(112.6, [587, 740, 880, 1175, 880, 740, 880, 988], gap=0.5,
                gain=0.13)
    ting(117.6, 0.10, 2637)
    applause(120.4, 4.0, 0.12)                                              # 14 cu i chao
    guitar_line(122.4, [784, 659, 587, 523, 587, 659], gap=0.55, gain=0.12)
    steps(129.6, 7.6, 0.10); wind_snow(129.5, 4.0, 0.06)                    # 15 ra cong
    arp(134.6, [523, 659, 784, 1047], gap=0.14, gain=0.11)
    applause(138.4, 4.5, 0.11); steps(139.0, 6.5, 0.09)                     # 16 tien
    guitar_line(143.4, [659, 784, 988], gap=0.5, gain=0.11)
    page_flips(147.6, 6.5, 0.09); clock_ticks(147.6, 7.5, 0.07, rate=0.4)   # 17 +1 phut
    guitar_line(150.6, [440, 554, 659, 880], gap=0.85, gain=0.12)
    applause(156.4, 5.5, 0.14)                                              # 18 chot
    guitar_line(157.6, [523, 659, 784, 1047, 880, 784, 659, 784, 1047],
                gap=0.5, gain=0.14)
    arp(162.6, [784, 988, 1175, 1568], gap=0.14, gain=0.11)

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
    st = Stage(_bg("lot"))
    clock_fast(st, 618, 545, 70, 1.6, speed=1.0)
    time_streaks(st, 618, 545, 1.6, rad=102)
    hero_bike(st, 500, 1076, 370, 1.6, scarf=0.8, with_guitar=True, bounce=8)
    music_notes(st, 460, 710, 1.6, n=7)
    snow(st, 1.6, n=36, y0=480)
    st.tu(186, 1070, 512, expr="ngac", pose="cheer", blink=0, look=1.0, t=1.6)
    ticket(st, 308, 848, 0.92, 1.6, "VÉ XE", "12:00")
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("GỬI XE QUA", (255, 214, 64)),
                                    ("MỘT MÙA ĐÔNG!", (255, 255, 255)),
                                    ("1 PHÚT = 1 THÁNG?!", (140, 220, 255)))):
        size = 128 if i < 2 else 76
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 56 + i * 138 if i < 2 else 348
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=RED,
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE27", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "XE ĐAN KHĂN, LẬP BAN NHẠC LUÔN!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36, 1810],
                        radius=30, fill=(150, 90, 220, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE27.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE27"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE27.mp4", "srt": "XE27.srt",
                    "thumbnail": "XE27.jpg", "seo_json": "XE27-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE27.json",
                    "engine": "engine/render_xe27.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 97, 106, 115, 124,
             133, 142, 151, 160]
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
