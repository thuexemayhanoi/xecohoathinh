"""Render tron tap XE30 "Chiec xe gia di theo cay so" (168s, 18 canh, kich-ban/XE30.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE25).
Gag: xe moc ria mep bac + kinh lao tren guong sau chuyen xuyen tinh; tuoi xe =
cay so tren dong ho chia muoi (760 km = 76 tuoi); xe ho khu khu, ngu gat, ke
chuyen pho xua, thanh huong dan vien ke chuyen cho ca doan.
Am thanh: NHAC-030 + SFX-117..120 ke thua xe30 + SFX synth may xe ho/ngay/
chuong leng keng/bip tram/tieng xuong may/chim pho xua/rot tra/chup hinh.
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE30.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác thợ máy": (120, 230, 170)}
TEAL = (13, 178, 160, 255)
RED = (232, 64, 64, 255)
SILVER = (228, 232, 240, 255)
SILVER_D = (168, 176, 192, 255)
CREAM = (255, 248, 230, 255)
BROWN = (140, 96, 58, 255)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="workshop"):
    """workshop: xuong may | street: pho xua | stall: quan nuoc pho xua."""
    def make():
        img = Image.new("RGB", (W, H), (170, 222, 250))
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
            rr(cx - tw / 2 - 26, cy - size * 0.85, cx + tw / 2 + 26,
               cy + size * 0.85, 16, fill, OUTLINE, 3)
            d.text((D(cx), D(cy)), txt, font=f, anchor="mm", fill=tcol)

        if variant == "workshop":
            d.rectangle([0, 0, W, D(880)], fill=(196, 222, 232, 255))
            for i in range(6):  # gach tuong mo
                y = 120 + i * 128
                d.line([(0, D(y)), (W, D(y))], fill=(172, 200, 214, 255), width=3)
            d.rectangle([0, D(880), W, H], fill=(148, 158, 172, 255))
            d.rectangle([0, D(880), W, D(908)], fill=(172, 182, 196, 255))
            for i in range(9):  # van san be tong
                x = 30 + i * 84
                d.line([(D(x), D(916)), (D(x - 34), H)],
                       fill=(128, 138, 154, 255), width=3)
            # cua so sang + tia nang
            rr(452, 120, 672, 392, 18, (214, 242, 252, 255), OUTLINE, 4)
            d.line([(D(562), D(120)), (D(562), D(392))], fill=OUTLINE, width=4)
            d.line([(D(452), D(256)), (D(672), D(256))], fill=OUTLINE, width=4)
            el(560, 148, 640, 228, (255, 228, 116, 255), (255, 176, 40, 255), 3)
            d.polygon([(D(452), D(392)), (D(672), D(392)), (D(560), D(880)),
                       (D(300), D(880))], fill=(255, 240, 180, 52))
            # ke dung cu trai
            rr(28, 300, 238, 640, 12, (120, 86, 58, 255), OUTLINE, 3)
            for i, y in enumerate((392, 492, 592)):
                d.rectangle([D(38), D(y), D(228), D(y + 16)],
                            fill=(96, 66, 42, 255))
            for i, (x, y, col) in enumerate(((66, 344, (232, 64, 64)),
                                             (126, 344, (64, 130, 220)),
                                             (186, 344, (255, 198, 26)),
                                             (70, 446, (64, 190, 120)),
                                             (140, 446, (150, 110, 230)),
                                             (196, 446, (255, 138, 42)))):
                rr(x - 22, y - 30, x + 22, y + 44, 8, col + (255,), OUTLINE, 3)
                d.rectangle([D(x - 22), D(y - 30), D(x + 22), D(y - 12)],
                            fill=(52, 58, 74, 255))
            for i, x in enumerate((72, 132, 192)):  # co le treo
                d.line([(D(x), D(516)), (D(x), D(584))],
                       fill=(150, 160, 175, 255), width=7)
                el(x - 13, 500, x + 13, 528, (190, 200, 214, 255), OUTLINE, 2)
            sign(152, 148, "XƯỞNG MÁY", (13, 148, 138, 255), 36)
            # den treo
            d.line([(D(360), 0), (D(360), D(96))], fill=OUTLINE, width=4)
            d.polygon([(D(316), D(150)), (D(404), D(150)), (D(378), D(96)),
                       (D(342), D(96))], fill=(232, 64, 64, 255), outline=OUTLINE)
            el(338, 140, 382, 184, (255, 240, 180, 255), OUTLINE, 2)
            # hop dung cu + lop du phong nam ngang san
            rr(552, 772, 692, 876, 14, (232, 64, 64, 255), OUTLINE, 3)
            d.rectangle([D(552), D(812), D(692), D(830)], fill=(196, 44, 44, 255))
            rr(596, 742, 648, 778, 10, outline=OUTLINE, ow=4, fill=None)
            el(566, 700, 678, 762, (36, 38, 46, 255), OUTLINE, 3)
            el(596, 716, 648, 746, (240, 244, 248, 255), OUTLINE, 2)
            rr(36, 748, 128, 876, 14, (64, 130, 220, 255), OUTLINE, 3)
            d.text((D(82), D(812)), "DẦU", font=ImageFont.truetype(FONT_B, 24),
                   anchor="mm", fill=(255, 255, 255, 255))
            # ban do pho xua tren tuong
            rr(262, 300, 430, 452, 10, CREAM, OUTLINE, 3)
            for i in range(4):
                y = 336 + i * 28
                d.line([(D(282), D(y)), (D(410), D(y + (14 if i % 2 else -8)))],
                       fill=(196, 170, 120, 255), width=4)
            el(330, 356, 362, 388, (232, 64, 64, 255), OUTLINE, 2)
            d.text((D(346), D(430)), "PHỐ XƯA", anchor="mm",
                   font=ImageFont.truetype(FONT_B, 19), fill=(150, 104, 58, 255))
        else:
            skies = [(104, 196, 250), (168, 226, 252), (222, 246, 252)]
            for i in range(20):
                k = i / 19
                c = tuple(int(lerp(skies[0][j], skies[2][j], k)) if k > 0.5
                          else int(lerp(skies[0][j], skies[1][j], k * 2))
                          for j in range(3))
                d.rectangle([0, int(D(560) * i / 20), W,
                             int(D(560) * (i + 1) / 20) + 1], fill=c)
            el(566, 78, 666, 178, (255, 228, 116, 255), (255, 176, 40, 255), 4)
            # nha pho xua mai ngoi hai ben
            houses = ((8, 372, 196, (250, 224, 178), (196, 84, 60)),
                      (188, 330, 372, (255, 238, 196), (176, 72, 52)),
                      (372, 356, 548, (244, 214, 170), (150, 96, 58)),
                      (548, 322, 714, (252, 230, 186), (196, 84, 60)))
            for (x0, top, x1, wall, roof) in houses:
                d.rectangle([D(x0), D(top + 84), D(x1), D(884)],
                            fill=wall + (255,), outline=OUTLINE, width=3)
                d.polygon([(D(x0 - 14), D(top + 92)), (D((x0 + x1) / 2), D(top)),
                           (D(x1 + 14), D(top + 92))],
                          fill=roof + (255,), outline=OUTLINE)
                for i in range(5):  # song ngoi
                    yy = top + 26 + i * 15
                    d.line([(D(x0 + 8 + i * 6), D(yy)), (D(x1 - 8 - i * 6), D(yy))],
                           fill=tuple(max(0, c - 34) for c in roof) + (255,), width=3)
                for (wx, wy) in ((x0 + 34, top + 150), (x1 - 84, top + 150),
                                 (x0 + 34, top + 300), (x1 - 84, top + 300)):
                    if wy < 800:
                        rr(wx, wy, wx + 50, wy + 78, 8, (150, 216, 240, 255),
                           OUTLINE, 3)
                        d.line([(D(wx + 25), D(wy)), (D(wx + 25), D(wy + 78))],
                               fill=OUTLINE, width=3)
                rr((x0 + x1) / 2 - 34, 742, (x0 + x1) / 2 + 34, 884, 10,
                   (120, 80, 48, 255), OUTLINE, 3)
            # cay xanh giua pho
            d.rectangle([D(330), D(560), D(356), D(884)], fill=(120, 80, 48, 255),
                        outline=OUTLINE, width=2)
            for (cx, cy, r) in ((292, 520, 74), (394, 512, 80), (343, 448, 88)):
                el(cx - r, cy - r * 0.78, cx + r, cy + r * 0.78,
                   (64, 176, 96, 255), OUTLINE, 3)
            for i in range(8):  # den long do treo day
                x = 44 + i * 90
                y = 312 + (16 if i % 2 else 0)
                d.line([(D(x), D(y - 34)), (D(x), D(y - 12))], fill=OUTLINE, width=3)
                el(x - 20, y - 14, x + 20, y + 30, (232, 64, 64, 255), OUTLINE, 2)
                d.line([(D(x - 20), D(y + 8)), (D(x + 20), D(y + 8))],
                       fill=(255, 214, 64, 255), width=3)
            d.line([(0, D(278)), (W, D(296))], fill=OUTLINE, width=3)
            # duong + via he
            d.rectangle([0, D(884), W, H], fill=(116, 124, 140, 255))
            d.rectangle([0, D(884), W, D(934)], fill=(196, 188, 170, 255))
            for i in range(6):
                x = 20 + i * 122
                d.line([(D(x), D(884)), (D(x), D(934))],
                       fill=(168, 160, 142, 255), width=3)
            for i in range(5):
                x = 36 + i * 150
                rr(x, 1036, x + 84, 1056, 9, (255, 240, 180, 255), outline=None)
            if variant == "street":
                sign(122, 640, "PHỐ XƯA", (150, 96, 58, 255), 32)
            else:
                # quan nuoc: mai che soc + ban ghe nhua + am tra
                for i in range(7):
                    col = (13, 178, 160, 255) if i % 2 else (255, 248, 230, 255)
                    d.polygon([(D(56 + i * 88), D(560)), (D(144 + i * 88), D(560)),
                               (D(128 + i * 88), D(646)), (D(72 + i * 88), D(646))],
                              fill=col, outline=OUTLINE)
                sign(360, 506, "QUÁN NƯỚC PHỐ XƯA", (196, 84, 60, 255), 34)
                for x in (92, 628):  # cot mai
                    d.rectangle([D(x - 8), D(630), D(x + 8), D(890)],
                                fill=(120, 80, 48, 255), outline=OUTLINE, width=2)
                for (tx, ty) in ((118, 952), (602, 952)):  # ban nhua xanh
                    rr(tx - 74, ty - 58, tx + 74, ty - 34, 10,
                       (64, 150, 220, 255), OUTLINE, 3)
                    for sgn in (-1, 1):
                        d.line([(D(tx + sgn * 52), D(ty - 34)),
                                (D(tx + sgn * 62), D(ty + 58))],
                               fill=(44, 110, 170, 255), width=8)
                    el(tx - 30, ty - 96, tx + 30, ty - 52, (240, 244, 248, 255),
                       OUTLINE, 3)  # am tra
                    d.polygon([(D(tx + 26), D(ty - 84)), (D(tx + 56), D(ty - 70)),
                               (D(tx + 26), D(ty - 60))],
                              fill=(240, 244, 248, 255), outline=OUTLINE)
                    for sgn in (-1, 1):  # chen tra
                        rr(tx + sgn * 52 - 13, ty - 62, tx + sgn * 52 + 13,
                           ty - 40, 6, (255, 214, 64, 255), OUTLINE, 2)
                for x in (238, 482):  # ghe nhua do
                    rr(x - 40, 986, x + 40, 1014, 9, (232, 64, 64, 255),
                       OUTLINE, 3)
                    for sgn in (-1, 1):
                        d.line([(D(x + sgn * 28), D(1014)),
                                (D(x + sgn * 36), D(1066))],
                               fill=(196, 44, 44, 255), width=7)
        return img.convert("RGBA")
    return B.cached((f"bg30{variant}",), make)


# ---------------------------------------------------------------- dao cu
def old_scooter(st, cx, base, L, t, mustache=1.0, glasses=1.0, cough=0.0,
                sleep=0.0, blanket=0.0, scarf=0.0, guide=0.0, proud=0.0,
                sad=0.0, glow_glasses=0.0):
    """Xe tay ga gia: ria bac duoi den pha, kinh lao tren 2 guong, ho/ngu/
    chan/khan len/bien huong dan vien tuy canh. L = chieu dai xe (design)."""
    bob = math.sin(t * 3.1) * 2.2 + cough * abs(math.sin(t * 9.0)) * 5
    base = base + bob
    st.scooter(cx, base, L, t=t * (0.4 if sleep else 1.0))
    hx, hy = cx + 0.355 * L, base - 0.71 * L          # den pha
    m1 = (cx + 0.14 * L, base - 0.955 * L)            # guong xa
    m2 = (cx + 0.32 * L, base - 0.98 * L)             # guong gan
    if blanket > 0.03:  # chan dap len yen
        k = blanket
        st.rr(cx - 0.40 * L, base - (0.56 + 0.10 * k) * L, cx + 0.10 * L,
              base - 0.40 * L, 0.05 * L, (150, 110, 230, 255), OUTLINE, 3)
        for i in range(4):
            x = cx - 0.34 * L + i * 0.12 * L
            st.line([(x, base - 0.60 * L), (x, base - 0.44 * L)],
                    (255, 214, 64, 255), 6)
        st.rr(cx - 0.40 * L, base - (0.56 + 0.10 * k) * L, cx + 0.10 * L,
              base - (0.50 + 0.10 * k) * L, 0.04 * L, (255, 248, 230, 255),
              OUTLINE, 2)
    if scarf > 0.03:  # khan len quong co xe
        k = scarf
        st.arc(cx + 0.16 * L, base - 0.86 * L, cx + 0.52 * L, base - 0.52 * L,
               300, 190, (232, 64, 64, 255), max(6, int(0.075 * L * k)))
        sway = math.sin(t * 2.6) * 8
        st.rr(cx + 0.20 * L + sway, base - 0.66 * L, cx + 0.30 * L + sway,
              base - 0.34 * L, 0.035 * L, (232, 64, 64, 255), OUTLINE, 3)
        for i in range(3):
            y = base - (0.58 - i * 0.09) * L
            st.line([(cx + 0.21 * L + sway, y), (cx + 0.29 * L + sway, y)],
                    (255, 214, 64, 255), 6)
    if guide > 0.03:  # bien huong dan vien treo truoc xe + co
        sway = math.sin(t * 2.2) * 4
        bx, by = cx + 0.30 * L + sway, base - 0.30 * L
        st.line([(hx - 6, hy + 0.16 * L), (bx - 0.16 * L, by - 0.10 * L)],
                OUTLINE, 4)
        st.line([(hx + 10, hy + 0.16 * L), (bx + 0.16 * L, by - 0.10 * L)],
                OUTLINE, 4)
        st.rr(bx - 0.21 * L, by - 0.11 * L, bx + 0.21 * L, by + 0.11 * L,
              0.04 * L, (255, 198, 26, 255), OUTLINE, 3)
        size = 30
        while size > 16 and st.text_w("HƯỚNG DẪN VIÊN", size) > 0.40 * L:
            size -= 2
        st.text(bx, by + 2, "HƯỚNG DẪN VIÊN", size, (24, 28, 40, 255))
        fx = cx + 0.10 * L  # co tam giac tren yen sau
        st.line([(fx, base - 0.62 * L), (fx, base - 1.02 * L)], OUTLINE, 5)
        wave = math.sin(t * 6) * 6
        st.poly([(fx, base - 1.02 * L), (fx + 0.20 * L, base - 0.96 * L + wave),
                 (fx, base - 0.88 * L)], RED, OUTLINE)
    # ria mep bac duoi den pha (rung theo may / ngu)
    if mustache > 0.03:
        wig = math.sin(t * (2.2 if sleep else 5.2)) * (10 if sleep else 5)
        my = hy + 0.075 * L
        mw = 0.185 * L * mustache
        for sgn in (-1, 1):
            st.poly([(hx, my - 0.035 * L),
                     (hx + sgn * mw * 0.55, my - 0.01 * L + wig * 0.3),
                     (hx + sgn * mw, my + 0.055 * L + wig * sgn * 0.4),
                     (hx + sgn * mw * 0.88, my + 0.135 * L + wig * 0.5),
                     (hx + sgn * mw * 0.42, my + 0.105 * L),
                     (hx, my + 0.05 * L)], SILVER, OUTLINE)
            for i in range(3):  # soi ria
                st.line([(hx + sgn * mw * 0.15, my + 0.02 * L),
                         (hx + sgn * mw * (0.55 + i * 0.16),
                          my + (0.045 + i * 0.014) * L + wig * 0.4)],
                        SILVER_D, 4)
    # kinh lao tren hai guong
    if glasses > 0.03:
        droop = sad * 0.05 * L
        r = 0.088 * L * glasses
        if glow_glasses > 0:
            st.el(m2[0] - r * 1.7, m2[1] - r * 1.7, m2[0] + r * 1.7,
                  m2[1] + r * 1.7, (255, 214, 64, int(80 * glow_glasses)),
                  outline=None)
        st.line([(m1[0] + r * 0.8, m1[1] + droop * 0.4),
                 (m2[0] - r * 0.8, m2[1] + droop)], (52, 58, 74, 255), 6)
        for (mx, myy) in (m1, m2):
            yy = myy + (droop if mx == m2[0] else droop * 0.4)
            st.el(mx - r, yy - r, mx + r, yy + r, (190, 235, 245, 46),
                  (40, 44, 58, 255), 7)
            st.line([(mx - r * 0.55, yy + r * 0.5), (mx + r * 0.1, yy - r * 0.6)],
                    (255, 255, 255, 200), 5)
        # mat nham khi ngu / buon
        if sleep > 0.5 or sad > 0.5:
            for (mx, myy) in (m1, m2):
                st.arc(mx - r * 0.45, myy - r * 0.3, mx + r * 0.45,
                       myy + r * 0.45, 15, 165, OUTLINE, 6)
    if cough > 0.03:  # khoi ho tu ong xa sau xe
        ex, ey = cx - 0.46 * L, base - 0.13 * L
        for i in range(6):
            k = (t * 1.9 + i / 6) % 1.0
            x = ex - k * 120
            y = ey - math.sin(k * math.pi) * 44 - k * 26
            r = 10 + 24 * k
            st.el(x - r, y - r * 0.75, x + r, y + r * 0.75,
                  (205, 214, 226, int(215 * (1 - k) * cough)), outline=None)
    if sleep > 0.03:  # Zzz bay len
        for i in range(3):
            k = (t * 0.42 + i / 3) % 1.0
            st.text(m2[0] + 30 + k * 56, m2[1] - 26 - k * 104, "Z",
                    30 + k * 30, (120, 160, 235, int(235 * (1 - k * 0.6))),
                    stroke=2)
    if proud > 0.03:
        st.sparkles(cx + 0.1 * L, base - 0.72 * L, t, n=8, rad=0.42 * L)
    return hx, hy, m2


def odometer(st, cx, cy, t, km=760, reveal=1.0, w=330):
    """Dong ho cay so phat sang: so nhay dan toi km."""
    shown = int(km * clamp(reveal))
    st.rr(cx - w / 2, cy - 74, cx + w / 2, cy + 74, 24, (24, 28, 40, 255),
          (255, 214, 64, 255), 4)
    st.text(cx, cy - 44, "ĐỒNG HỒ CÂY SỐ", 25, (255, 214, 64, 255))
    digits = f"{shown:03d}"
    dw = 62
    x0 = cx - dw * 1.5 - 34
    for i, ch in enumerate(digits):
        x = x0 + i * (dw + 8)
        st.rr(x, cy - 18, x + dw, cy + 52, 10, (255, 248, 230, 255), OUTLINE, 3)
        st.text(x + dw / 2, cy + 18, ch, 52, (196, 44, 44, 255))
    st.text(cx + w / 2 - 44, cy + 18, "km", 36, (255, 255, 255, 255))
    if reveal > 0.92:
        st.sparkles(cx, cy, t, n=7, rad=w * 0.55)


def law_panel(st, cx, cy, t, reveal=1.0):
    st.rr(cx - 196, cy - 118, cx + 196, cy + 118, 26, CREAM, OUTLINE, 4)
    st.text(cx, cy - 84, "LUẬT TUỔI XE", 36, (196, 44, 44, 255))
    km = int(760 * clamp(reveal))
    st.text(cx, cy - 22, f"{km} km ÷ 10", 54, (24, 28, 40, 255))
    age = int(76 * clamp(reveal))
    st.rr(cx - 128, cy + 24, cx + 128, cy + 96, 20, (255, 198, 26, 255),
          OUTLINE, 3)
    st.text(cx, cy + 61, f"= {age} TUỔI!", 44, (24, 28, 40, 255))


def mechanic(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0, wrench=0.0):
    """Bac tho may = tho (toc bac ria) + mu xanh + tap de nau + co le."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.3), look=look, squash=squash)
    top = gy - h * squash
    # tap de
    st.rr(gx - h * 0.145, gy - h * 0.64, gx + h * 0.145, gy - h * 0.26, 14,
          (122, 84, 52, 255), OUTLINE, 3)
    st.rr(gx - h * 0.10, gy - h * 0.44, gx + h * 0.10, gy - h * 0.30, 8,
          (96, 64, 40, 255), OUTLINE, 2)
    st.line([(gx - h * 0.17, gy - h * 0.64), (gx - h * 0.05, gy - h * 0.80)],
            (122, 84, 52, 255), 9)
    st.line([(gx + h * 0.17, gy - h * 0.64), (gx + h * 0.05, gy - h * 0.80)],
            (122, 84, 52, 255), 9)
    # mu luoi trai xanh duong
    hw = h * 0.24
    st.d.pieslice([D(gx - hw), D(top - h * 0.10), D(gx + hw),
                   D(top + h * 0.16)], start=180, end=360,
                  fill=(64, 130, 220, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    sgn = 1 if look >= 0 else -1
    st.rr(gx + (0 if sgn > 0 else -hw * 1.25), top + h * 0.015,
          gx + (hw * 1.25 if sgn > 0 else 0), top + h * 0.065, 10,
          (44, 102, 184, 255), OUTLINE, 2)
    if wrench > 0.03:  # co le trong tay phai
        wx, wy = gx + h * 0.34, gy - h * 0.52 + math.sin(t * 5) * 8 * wrench
        st.line([(wx, wy), (wx + 44, wy - 52)], (150, 160, 175, 255), 13)
        st.el(wx + 30, wy - 82, wx + 74, wy - 38, (190, 200, 214, 255),
              OUTLINE, 3)
        st.poly([(wx + 52, wy - 82), (wx + 76, wy - 60), (wx + 52, wy - 56)],
                (196, 222, 232, 255), outline=None)


def memory_bubble(st, cx, cy, w, t, kind="road", tail=None):
    """Bong bong ky uc sepia: road=duong dat cau tre | ferry=ben do |
    stall=quan nuoc xua | houses=nha pho xua."""
    h = w * 0.62
    if tail:
        st.poly([(cx - 20, cy + h / 2 - 8), (cx + 26, cy + h / 2 - 8), tail],
                (255, 248, 230, 255), OUTLINE)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 34,
          (250, 236, 200, 255), OUTLINE, 4)
    x0, y0, x1, y1 = cx - w / 2 + 14, cy - h / 2 + 14, cx + w / 2 - 14, cy + h / 2 - 14
    st.el(cx + w * 0.30 - 30, y0 + 8, cx + w * 0.30 + 30, y0 + 68,
          (255, 214, 110, 255), OUTLINE, 2)  # mat troi xua
    if kind == "road":
        st.poly([(cx - 34, y1), (cx + 34, y1), (cx + 8, cy - 6), (cx - 8, cy - 6)],
                (214, 176, 112, 255), OUTLINE)  # duong dat
        for sgn in (-1, 1):  # ruong + cay
            st.el(cx + sgn * w * 0.32 - 52, cy + 6, cx + sgn * w * 0.32 + 52,
                  cy + 62, (140, 200, 110, 255), OUTLINE, 2)
            tx = cx + sgn * w * 0.38
            st.line([(tx, cy + 30), (tx, cy - 34)], BROWN, 10)
            st.el(tx - 40, cy - 92, tx + 40, cy - 24, (96, 176, 96, 255),
                  OUTLINE, 2)
        # cau tre cong
        pts = [(lerp(x0 + 30, x1 - 30, k / 12),
                cy + 44 - math.sin(k / 12 * math.pi) * 40) for k in range(13)]
        st.line(pts, (196, 170, 96, 255), 12)
        for k in range(0, 13, 3):
            x, y = pts[k]
            st.line([(x, y), (x, y + 30)], BROWN, 6)
    elif kind == "ferry":
        st.rr(x0, cy + 16, x1, y1, 16, (110, 196, 226, 255), outline=None)
        for i in range(4):
            x = x0 + 40 + i * (w - 110) / 3
            st.arc(x - 30, cy + 34 + (i % 2) * 26, x + 30, cy + 58 + (i % 2) * 26,
                   15, 165, (255, 255, 255, 220), 5)
        bx, by = cx, cy + 26 + math.sin(t * 2.2) * 5  # thuyen do
        st.poly([(bx - 88, by), (bx + 88, by), (bx + 58, by + 36),
                 (bx - 58, by + 36)], BROWN, OUTLINE)
        st.line([(bx, by), (bx, by - 78)], BROWN, 7)
        st.poly([(bx + 4, by - 76), (bx + 52, by - 8), (bx + 4, by - 8)],
                CREAM, OUTLINE)
        for i in range(5):  # gach ben do
            x = x0 + 18 + i * 44
            st.rr(x, y1 - 34, x + 38, y1 - 8, 5, (196, 110, 84, 255), OUTLINE, 2)
        st.text(cx - w * 0.30, y0 + 34, "BẾN ĐÒ", 28, (150, 96, 58, 255))
    elif kind == "stall":
        for i in range(5):  # mai quan xua
            col = (196, 84, 60, 255) if i % 2 else CREAM
            st.poly([(x0 + 26 + i * (w - 52) / 5, cy - 44),
                     (x0 + 26 + (i + 1) * (w - 52) / 5, cy - 44),
                     (x0 + 36 + (i + 1) * (w - 52) / 5, cy - 6),
                     (x0 + 36 + i * (w - 52) / 5, cy - 6)], col, OUTLINE)
        st.rr(cx - 86, cy + 30, cx + 86, cy + 54, 8, BROWN, OUTLINE, 3)
        for sgn in (-1, 1):
            st.line([(cx + sgn * 64, cy + 54), (cx + sgn * 72, y1 - 6)],
                    BROWN, 8)
            st.el(cx + sgn * 44 - 24, cy - 2, cx + sgn * 44 + 24, cy + 32,
                  (240, 244, 248, 255), OUTLINE, 2)  # am tra xua
        st.text(cx, y0 + 32, "QUÁN NƯỚC XƯA", 27, (150, 96, 58, 255))
    else:  # houses
        for i, (hx, hw2, hh) in enumerate(((-0.34, 0.26, 0.34), (-0.06, 0.30, 0.42),
                                           (0.26, 0.24, 0.30))):
            bx = cx + hx * w
            st.rr(bx - hw2 * w / 2, y1 - hh * h - 30, bx + hw2 * w / 2, y1 - 8,
                  8, (250, 230, 190, 255), OUTLINE, 2)
            st.poly([(bx - hw2 * w / 2 - 10, y1 - hh * h - 26), (bx, y1 - hh * h - 78),
                     (bx + hw2 * w / 2 + 10, y1 - hh * h - 26)],
                    (176, 72, 52, 255), OUTLINE)
            st.rr(bx - 16, y1 - 62, bx + 16, y1 - 8, 6, BROWN, OUTLINE, 2)
    # hat bui thoi gian
    for i in range(7):
        k = (t * 0.35 + i / 7) % 1.0
        x = x0 + ((i * 97) % max(40, int(w - 60)))
        y = lerp(y1 - 16, y0 + 16, k)
        st.el(x - 5, y - 5, x + 5, y + 5, (255, 214, 64, int(200 * (1 - k))),
              outline=None)


def time_dust(st, t, n=16, y0=420, y1=980):
    for i in range(n):
        k = (t * 0.22 + i / n) % 1.0
        x = 40 + ((i * 167) % 640) + math.sin(t * 1.8 + i * 2) * 16
        y = lerp(y1, y0, k)
        r = 4 + 5 * math.sin(k * math.pi)
        st.el(x - r, y - r, x + r, y + r,
              (255, 224, 140, int(190 * math.sin(k * math.pi))), outline=None)


def signpost(st, gx, gy, t, txt="PHỐ XƯA", col=(150, 96, 58, 255), hh=300):
    st.rr(gx - 9, gy - hh, gx + 9, gy, 7, BROWN, OUTLINE, 2)
    sway = math.sin(t * 2.4) * 3
    st.poly([(gx - 104, gy - hh - 18 + sway), (gx + 78, gy - hh - 18 + sway),
             (gx + 118, gy - hh + 18 + sway), (gx + 78, gy - hh + 54 + sway),
             (gx - 104, gy - hh + 54 + sway)], col, OUTLINE)
    size = 34
    while size > 18 and st.text_w(txt, size) > 168:
        size -= 2
    st.text(gx - 12, gy - hh + 19 + sway, txt, size, (255, 255, 255, 255))


def old_map(st, cx, cy, w, t, reveal=1.0):
    h = w * 0.66
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 16, CREAM, OUTLINE, 4)
    st.text(cx, cy - h / 2 + 34, "BẢN ĐỒ PHỐ XƯA", 28, (150, 96, 58, 255))
    pts = [(cx - w * 0.36 + w * 0.72 * k / 14,
            cy + h * 0.26 - math.sin(k / 14 * math.pi * 1.3) * h * 0.36)
           for k in range(15)]
    n = max(2, int(len(pts) * clamp(reveal)))
    for i in range(n - 1):
        if i % 2 == 0:
            st.line([pts[i], pts[i + 1]], (196, 84, 60, 255), 8)
    for (dx, dy, lab) in ((-0.34, 0.18, "XƯỞNG"), (0.0, -0.18, "BẾN ĐÒ"),
                          (0.34, 0.10, "QUÁN NƯỚC")):
        x, y = cx + dx * w, cy + dy * h
        st.el(x - 13, y - 13, x + 13, y + 13, RED, OUTLINE, 2)
        st.text(x, y + 34, lab, 20, (24, 28, 40, 255))


def far_map(st, cx, cy, w, t, reveal=1.0):
    h = w * 0.68
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 16,
          (222, 242, 252, 255), OUTLINE, 4)
    st.text(cx, cy - h / 2 + 34, "CHUYẾN PHƯỢT XA", 29, (44, 102, 184, 255))
    for (dx, s) in ((-0.28, 1.0), (0.05, 1.25), (0.34, 0.9)):  # nui
        bx, by = cx + dx * w, cy + h * 0.30
        st.poly([(bx - 62 * s, by), (bx, by - 104 * s), (bx + 62 * s, by)],
                (120, 170, 130, 255), OUTLINE)
        st.poly([(bx - 18 * s, by - 76 * s), (bx, by - 104 * s),
                 (bx + 18 * s, by - 76 * s)], (255, 255, 255, 255), OUTLINE)
    pts = [(cx - w * 0.38 + w * 0.76 * k / 14,
            cy + h * 0.34 - math.sin(k / 14 * math.pi) * h * 0.22)
           for k in range(15)]
    n = max(2, int(len(pts) * clamp(reveal)))
    for i in range(n - 1):
        if i % 2 == 0:
            st.line([pts[i], pts[i + 1]], RED, 8)
    st.text(cx - w * 0.38, cy + h * 0.44, "NHÀ", 20, (24, 28, 40, 255))
    st.text(cx + w * 0.36, cy + h * 0.44, "ĐÍCH XA", 20, (24, 28, 40, 255))


def chair(st, cx, base, col=(64, 150, 220, 255), s=1.0):
    st.rr(cx - 52 * s, base - 128 * s, cx + 52 * s, base - 96 * s, 10 * s,
          col, OUTLINE, 3)
    st.rr(cx - 52 * s, base - 62 * s, cx + 52 * s, base - 34 * s, 10 * s,
          col, OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx + sgn * 40 * s, base - 96 * s), (cx + sgn * 46 * s, base)],
                col, 10)


def phone_cam(st, cx, cy, t):
    st.rr(cx - 34, cy - 58, cx + 34, cy + 58, 12, (24, 28, 40, 255),
          OUTLINE, 3)
    st.rr(cx - 26, cy - 42, cx + 26, cy + 38, 8, (170, 222, 250, 255),
          outline=None)
    if int(t * 1.6) % 2 == 0:
        st.el(cx - 20, cy - 38, cx - 6, cy - 24, RED, outline=None)
    st.text(cx + 8, cy - 30, "REC", 17, (24, 28, 40, 255))
    st.el(cx - 12, cy + 40, cx + 12, cy + 56, (255, 214, 64, 255), OUTLINE, 2)


def notebook(st, cx, cy, t):
    sway = math.sin(t * 3.4) * 4
    st.rr(cx - 52 + sway, cy - 66, cx + 52 + sway, cy + 66, 10,
          (255, 255, 255, 255), OUTLINE, 3)
    st.line([(cx + sway, cy - 66), (cx + sway, cy + 66)], OUTLINE, 3)
    for i in range(5):
        y = cy - 42 + i * 22
        st.line([(cx - 40 + sway, y), (cx - 10 + sway, y)],
                (150, 170, 200, 255), 4)
        st.line([(cx + 10 + sway, y), (cx + 40 + sway, y)],
                (150, 170, 200, 255), 4)
    st.line([(cx + 30 + sway, cy + 20), (cx + 62 + sway, cy - 34)],
            (255, 198, 26, 255), 10)  # but chi


def cake(st, cx, cy, t):
    st.el(cx - 46, cy - 26, cx + 46, cy + 26, (238, 186, 110, 255), OUTLINE, 3)
    for i in range(3):
        st.line([(cx - 26 + i * 26, cy - 14), (cx - 12 + i * 26, cy + 8)],
                (196, 140, 72, 255), 7)


def hearts(st, cx, cy, t, n=5):
    for i in range(n):
        k = (t * 0.5 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 58 + math.sin(t * 2.4 + i * 2) * 10
        y = cy - k * 130
        s = 13 + 7 * math.sin(k * math.pi)
        col = (245, 110, 150, int(235 * (1 - k * 0.55)))
        st.el(x - s, y - s * 0.8, x, y + s * 0.35, col, outline=None)
        st.el(x, y - s * 0.8, x + s, y + s * 0.35, col, outline=None)
        st.poly([(x - s * 0.92, y), (x + s * 0.92, y), (x, y + s * 1.25)],
                col, outline=None)


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 690, 1.10), (364, 684, 1.18))
CAM[15] = ((360, 720, 1.06), (360, 714, 1.16))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (7, 11):  # may rung nhe: xe ngay / doan di theo xe
        cx += math.sin(t * 17) * 3
        cy += math.cos(t * 21) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "workshop" if sn <= 6 else "street" if sn <= 12 else "stall"
    st = Stage(_bg(variant))
    if variant != "workshop":
        st.clouds(t)
    gy = 1052
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    if sn == 1:  # hook 3s: xe moc ria bac, kinh lao, ho khu khu
        k = seg(lt, 0.2, 1.4)
        old_scooter(st, 452, gy + 4, 400, t, mustache=k, glasses=k, cough=1.0)
        odometer(st, 452, 428, t, reveal=seg(lt, 0.6, 2.6), w=320)
        st.tu(168, gy + bob, 448, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        if k > 0.5:
            st.sparkles(452 + 0.355 * 400, gy - 0.62 * 400, t, n=8, rad=84)
        badge(360, 252, "XE MỌC RIA MÉP BẠC?!", 48, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na giai thich luat tuoi xe + bang 760/10=76
        law_panel(st, 478, 424, t, reveal=seg(lt, 0.8, 6.4))
        old_scooter(st, 530, gy + 8, 300, t, cough=0.55)
        st.person("na", 110, gy, 372, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(272, gy, 392, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "TUỔI XE = CÂY SỐ ÷ 10!", 46, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 3:  # xe gat guong cham rai, ria rung, bui thoi gian
        time_dust(st, t)
        old_map(st, 206, 436, 284, t, reveal=seg(lt, 1.0, 7.6))
        nod = abs(math.sin(t * 1.9)) * 9
        old_scooter(st, 502, gy + 4 + nod, 360, t, cough=0.4)
        st.sound_waves(502 + 0.32 * 360, gy - 0.98 * 384, t,
                       col=(255, 198, 26), n=3, big=0.8)
        st.tu(152, gy, 400, expr="ngac", pose="scratch",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "ĐI CÀNG NHIỀU CÀNG GIÀ?", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 4:  # bac tho lau xe khan mem, xe bip tram nhu ong cu cuoi
        old_scooter(st, 522, gy + 6, 344, t, cough=0.35)
        mechanic(st, 150, gy, 400, "cuoi", "give", t, look=1.0, wrench=0.0)
        # khan mem lau yen xe qua lai
        kx = 522 - 0.27 * 344 + math.sin(t * 3.6) * 58
        ky = gy - 0.66 * 344 + math.cos(t * 3.6) * 10
        st.rr(kx - 46, ky - 22, kx + 46, ky + 26, 16, (170, 226, 245, 255),
              OUTLINE, 3)
        st.sparkles(kx, ky - 30, t, n=5, rad=64)
        st.tu(332, gy, 364, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.8, t=t)
        st.sound_waves(522 + 0.355 * 344, gy - 0.71 * 372, t,
                       col=(13, 178, 160), n=2, big=0.7)
        badge(360, 252, "XE NHƯ ÔNG CỤ — CHĂM NHẸ NHÀNG!", 42,
              (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 5:  # xe deo kinh lao doc bien bao, Tu chinh kinh
        signpost(st, 640, gy + 6, t, txt="PHỐ XƯA", hh=430)
        old_scooter(st, 496, gy + 6, 344, t, glasses=1.15, cough=0.3)
        st.tu(302, gy + bob, 392, expr="cuoi", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("bap", 110, gy, 344, expr="ngac", pose="point",
                  blink=blink_at(t, 0.15), look=1.0)
        badge(360, 252, "XE ĐEO KÍNH LÃO ĐỌC BIỂN!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 6:  # xe ke chuyen duong dat cau tre, bong bong ky uc
        memory_bubble(st, 444, 462, 420, t, kind="road",
                      tail=(540, gy - 0.80 * 324))
        old_scooter(st, 540, gy + 6, 324, t, cough=0.45)
        st.person("na", 104, gy, 364, expr="ngac", pose="cover_mouth",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(262, gy, 384, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        time_dust(st, t, n=10, y0=640, y1=980)
        badge(360, 252, "XE KỂ CHUYỆN ĐƯỜNG ĐẤT XƯA!", 44, (150, 110, 230, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 7:  # hop doan: xe ngay kho kho, ria phap phong
        st.rr(120, 330, 600, 402, 20, (255, 198, 26, 255), OUTLINE, 4)
        st.text(360, 367, "HỌP ĐOÀN", 46, (24, 28, 40, 255))
        for x in (150, 570):
            st.line([(x, 402), (x, 470)], OUTLINE, 5)
        chair(st, 150, gy + 2, col=(232, 64, 64, 255))
        chair(st, 616, gy + 2, col=(64, 190, 120, 255))
        old_scooter(st, 452, gy + 6, 384, t, sleep=1.0, cough=0.0)
        st.tu(176, gy, 420, expr="lo", pose="stop",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "XE ƠI ĐỪNG NGỦ GẬT NHÉ!", 46, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 8:  # xe gia nghi trua: ghe ke, Tu dap khan len yen
        chair(st, 620, gy + 2, col=(150, 110, 230, 255), s=1.15)
        old_scooter(st, 414, gy + 6, 364, t, sleep=0.85,
                    blanket=seg(lt, 1.2, 4.6))
        st.tu(158, gy, 412, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        mechanic(st, 612, gy, 356, "cuoi", "point_l", t, look=-1.0)
        badge(360, 252, "XE GIÀ CẦN NGHỈ TRƯA!", 46, (64, 130, 220, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 9:  # chuyen phuot xa: ban do dich xa, xe lac guong buon
        far_map(st, 368, 444, 404, t, reveal=seg(lt, 0.8, 7.4))
        sway = math.sin(t * 2.0) * 10
        old_scooter(st, 528 + sway, gy + 6, 324, t, sad=1.0, cough=0.3)
        st.tu(140, gy, 396, expr="lo", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.person("bap", 302, gy, 360, expr="lo", pose="scratch",
                  blink=blink_at(t, 0.15), look=0.8)
        badge(360, 252, "CHUYẾN XA… XE ĐI ĐƯỢC KHÔNG?", 44, RED,
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 10:  # moi xe lam huong dan vien ke chuyen pho xua
        old_scooter(st, 502, gy + 6, 360, t, guide=seg(lt, 1.0, 3.6),
                    proud=seg(lt, 3.4, 5.0), cough=0.3)
        st.person("na", 110, gy, 368, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(266, gy + bob, 388, expr="tit", pose="cheer", blink=0,
              look=0.9, squash=laugh_sq(), t=t)
        badge(360, 252, "XE LÀM HƯỚNG DẪN VIÊN!", 48, (13, 148, 138, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 11:  # doan di theo xe gia qua pho xua ke chuyen
        memory_bubble(st, 250, 448, 340, t, kind="houses",
                      tail=(430, gy - 0.86 * 330))
        step = abs(math.sin(t * 5.2)) * 8
        old_scooter(st, 492, gy + 6 - step * 0.4, 320, t, guide=1.0,
                    cough=0.4)
        st.tu(268, gy - step, 396, expr="cuoi", pose="run",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 5.2) * 0.55, t=t)
        st.person("na", 118, gy - abs(math.cos(t * 5.2)) * 8, 364,
                  expr="cuoi", pose="run", blink=blink_at(t, 0.2), look=1.0,
                  leg=math.cos(t * 5.2) * 0.55)
        st.person("bap", 652, gy, 318, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(2))
        badge(360, 252, "XE DẪN ĐOÀN ĐI PHỐ XƯA!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # bong bong ben do xua, Bap ghi chep
        memory_bubble(st, 428, 460, 424, t, kind="ferry",
                      tail=(570, gy - 0.82 * 252))
        old_scooter(st, 570, gy + 8, 252, t, guide=1.0, cough=0.35)
        mechanic(st, 108, gy, 364, "cuoi", "point", t, look=1.0)
        st.person("bap", 262, gy, 356, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.15), look=0.9)
        notebook(st, 350, gy - 164, t)
        st.tu(428, gy, 338, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "PHỐ NÀY XƯA LÀ BẾN ĐÒ!", 46, (64, 130, 220, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 13:  # Bap an banh nghe xe ke quan nuoc xua
        memory_bubble(st, 436, 456, 404, t, kind="stall",
                      tail=(548, gy - 0.82 * 304))
        old_scooter(st, 548, gy + 8, 304, t, guide=1.0, cough=0.35)
        st.person("bap", 132, gy, 388, expr="tit", pose="eat", blink=0,
                  look=0.9, squash=laugh_sq(1))
        cake(st, 220, gy - 260 + math.sin(t * 5) * 6, t)
        st.tu(308, gy, 368, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "HAY HƠN SÁCH LỊCH SỬ!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # Na quay phim xe ke chuyen, doan quay quan
        old_scooter(st, 502, gy + 6, 344, t, guide=1.0, proud=0.7,
                    cough=0.4)
        memory_bubble(st, 462, 438, 352, t, kind="road",
                      tail=(540, gy - 0.84 * 344))
        st.person("na", 112, gy, 368, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=1.0)
        phone_cam(st, 206, gy - 244, t)
        st.tu(296, gy, 356, expr="tit", pose="cheer", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        st.person("bap", 648, gy, 328, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(3))
        badge(360, 252, "KHO CHUYỆN QUÝ CỦA ĐOÀN!", 46, (150, 110, 230, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 15:  # Tu vuot ria xe, xe bip am ap, kinh sang len
        old_scooter(st, 436, gy + 6, 400, t, guide=1.0, cough=0.25,
                    glow_glasses=0.6 + 0.4 * math.sin(t * 4))
        hearts(st, 436 + 0.2 * 400, gy - 0.86 * 400, t)
        st.tu(158, gy + bob, 424, expr="tit", pose="give", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        st.sound_waves(436 + 0.355 * 400, gy - 0.71 * 420, t,
                       col=(245, 110, 150), n=2, big=0.7)
        badge(360, 252, "CẬU LÀ KHO BÁU CỦA ĐOÀN!", 46, (232, 64, 120, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 16:  # bac tang khan len, Tu quang cho xe
        old_scooter(st, 452, gy + 6, 376, t, guide=1.0,
                    scarf=seg(lt, 2.0, 5.4), cough=0.3)
        mechanic(st, 622, gy, 352, "cuoi", "give", t, look=-1.0)
        st.tu(152, gy, 400, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        if lt > 5.0:
            hearts(st, 452, gy - 0.92 * 376, t, n=4)
        badge(360, 252, "KHĂN LEN TẶNG XE GIÀ!", 48, RED,
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:  # xep ghe quanh xe, xe hang giong may mo man
        for (x, col) in ((108, (232, 64, 64, 255)), (248, (64, 190, 120, 255)),
                         (612, (255, 198, 26, 255))):
            chair(st, x, gy + 4, col=col)
        old_scooter(st, 500, gy + 6, 356, t, guide=1.0, scarf=1.0,
                    cough=0.55, proud=0.5)
        st.sound_waves(500 + 0.355 * 356, gy - 0.71 * 388, t,
                       col=(255, 198, 26), n=3, big=0.85)
        st.person("bap", 114, gy, 360, expr="tit", pose="cheer", blink=0,
              look=1.0, squash=laugh_sq(1))
        st.tu(298, gy, 364, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "BUỔI KỂ CHUYỆN BẮT ĐẦU!", 46, (13, 148, 138, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    else:  # 18 chot: xe mo man cau quen thuoc cua ong cu ke chuyen
        old_scooter(st, 482, gy + 6, 360, t, guide=1.0, scarf=1.0,
                    proud=0.8, cough=0.4)
        # bong bong chu lon
        bw, bh = 604, 196
        bx, by = 360, 446
        st.poly([(bx + 60, by + bh / 2 - 6), (bx + 116, by + bh / 2 - 6),
                 (482 + 0.32 * 360, gy - 0.96 * 360)], CREAM, OUTLINE)
        st.rr(bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2, 36,
              CREAM, OUTLINE, 4)
        st.text(bx, by - 52, "“HỒI ÔNG BẰNG TUỔI CÁC CHÁU,", 30,
                (24, 28, 40, 255))
        st.text(bx, by + 2, "CHỖ NÀY CHƯA CÓ CÁC CHÁU!”", 32,
                (196, 44, 44, 255))
        st.text(bx, by + 58, "— xe già 76 tuổi —", 27, (150, 96, 58, 255))
        st.person("na", 104, gy, 364, expr="tit", pose="cheer", blink=0,
                  look=1.0, squash=laugh_sq(2))
        st.tu(258, gy, 384, expr="tit", pose="cover_mouth", blink=0,
              look=0.9, squash=laugh_sq(), t=t)
        st.person("bap", 650, gy, 330, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(4))
        time_dust(st, t, n=12, y0=600, y1=980)
        badge(360, 252, "XE GIÀ — KHO CHUYỆN PHỐ XƯA!", 44, RED,
              pop=abs(math.sin(t * 4.0)) * 0.8)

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
    txt = "XE30 • CHIẾC XE GIÀ ĐI THEO CÂY SỐ"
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
    rng = np.random.default_rng(30)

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

    def noise(dur, gain=0.25, lp=40, decay=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def cough_engine(t0, dur=4.0, gain=0.13):
        """May xe gia ho khu khu: xung tram dut quang + hoi po."""
        i = 0
        while i * 0.52 < dur:
            tt = t0 + i * 0.52
            add(tone(96, 58, 0.30, gain, "square", decay=0.18), tt, pan=0.2)
            add(noise(0.20, gain * 0.55, lp=14, decay=0.12), tt + 0.05, pan=0.2)
            if i % 3 == 2:  # ho manh hon
                add(tone(120, 64, 0.36, gain * 1.15, "square", decay=0.2),
                    tt + 0.26, pan=0.2)
            i += 1

    def idle_old(t0, dur=8.0, gain=0.075):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 68 + 10 * np.sin(2 * np.pi * 0.45 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 7.5 * tt)) ** 2
        sig = (np.sin(ph) + 0.5 * np.sin(2 * ph)) * am
        add(sig * env(length, 0.3) * gain, t0, pan=0.15)

    def bell(t0, gain=0.11, n=3):
        """Chuong xe leng keng."""
        for i in range(n):
            f = (2093, 2637, 2349)[i % 3]
            add(tone(f, f, 0.42, gain, "sine", decay=0.2), t0 + i * 0.24,
                pan=-0.2 + i * 0.2)

    def bip_low(t0, gain=0.10, n=2):
        """Coi xe tram bip bip nhu ong cu cuoi - SFX, khong phai thoai."""
        for i in range(n):
            add(tone(392, 349, 0.30, gain, "square", decay=0.22),
                t0 + i * 0.44, pan=0.15)

    def snore(t0, dur=7.0, gain=0.11):
        i = 0
        while i * 1.7 < dur:
            add(noise(0.85, gain, lp=30, decay=0.55), t0 + i * 1.7, pan=0.2)
            add(tone(88, 62, 0.8, gain * 0.8, "sine", decay=0.5),
                t0 + i * 1.7, pan=0.2)
            add(noise(0.4, gain * 0.6, lp=22, decay=0.28), t0 + i * 1.7 + 1.0,
                pan=0.2)
            i += 1

    def shimmer(t0, dur=5.0, gain=0.05):
        i = 0
        while i * 0.42 < dur:
            f = (1568, 2093, 2637, 1760)[i % 4]
            add(tone(f, f, 0.4, gain, "sine", decay=0.2), t0 + i * 0.42,
                pan=-0.3 if i % 2 else 0.3)
            i += 1

    def birds(t0, dur=9.0, gain=0.045):
        i = 0
        while i * 1.35 < dur:
            f = 2400 + (i % 3) * 420
            add(tone(f, f * 1.25, 0.18, gain, "sine", decay=0.12),
                t0 + i * 1.35, pan=-0.35 + (i % 3) * 0.35)
            add(tone(f * 1.2, f, 0.16, gain * 0.8, "sine", decay=0.11),
                t0 + i * 1.35 + 0.24, pan=-0.35 + (i % 3) * 0.35)
            i += 1

    def workshop_amb(t0, dur=10.0, gain=0.05):
        i = 0
        while i * 1.9 < dur:
            add(tone(1180 + (i % 4) * 260, 900, 0.16, gain, "sine",
                     decay=0.09), t0 + i * 1.9, pan=-0.4 + (i % 3) * 0.4)
            add(noise(0.10, gain * 0.7, lp=6, decay=0.06), t0 + i * 1.9 + 0.7,
                pan=0.3)
            i += 1

    def paper(t0, gain=0.09):
        for i in range(3):
            add(noise(0.28, gain, lp=3, decay=0.16), t0 + i * 0.34,
                pan=-0.2 + i * 0.2)

    def wipe(t0, dur=6.0, gain=0.07):
        i = 0
        while i * 0.62 < dur:
            add(noise(0.42, gain, lp=9, decay=0.3), t0 + i * 0.62, pan=0.1)
            i += 1

    def steps(t0, dur=7.0, gain=0.08):
        i = 0
        while i * 0.44 < dur:
            add(noise(0.13, gain, lp=16, decay=0.08), t0 + i * 0.44,
                pan=-0.3 + 0.6 * (i * 0.44 / dur))
            i += 1

    def tea(t0, gain=0.09):
        add(noise(1.1, gain, lp=5, decay=0.8), t0, pan=-0.2)  # rot tra
        for i in range(3):
            add(tone(1760 + i * 320, 1760 + i * 320, 0.3, gain * 0.7,
                     "sine", decay=0.16), t0 + 1.3 + i * 0.5, pan=0.2)

    def shutter(t0, gain=0.11):
        for i in range(3):
            add(noise(0.07, gain, lp=2, decay=0.04), t0 + i * 1.15, pan=-0.25)
            add(noise(0.07, gain * 0.8, lp=2, decay=0.04), t0 + i * 1.15 + 0.13,
                pan=-0.25)

    def chair_scrape(t0, gain=0.09):
        for i in range(3):
            add(noise(0.34, gain, lp=20, decay=0.22), t0 + i * 0.8,
                pan=-0.3 + i * 0.3)

    def ting(t0, gain=0.11, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.10):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.14):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.11):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    # nhac nen ke thua xe30: NHAC-030 ky ao xuong may pho xua (loop crossfade)
    p = B._asset("assets/nhac/NHAC-030*xe30.wav")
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
    # SFX ke thua xe30: mo man / luat / rac roi (canh 9) / chot hai (canh 18)
    for pat, t0, g in (("assets/sfx/SFX-117*xe30.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-118*xe30.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-119*xe30.wav", 73.3, 0.9),
                       ("assets/sfx/SFX-120*xe30.wav", 159.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,83,
    # 93,103,113,123,132,141,150,159)
    cough_engine(0.2, 2.6, 0.14); pop(1.0, 0.15); shimmer(1.4, 1.5, 0.05)
    workshop_amb(0.4, 2.4, 0.04)                              # 1 ria bac
    arp(4.2, [523, 659, 784], gain=0.10); ting(8.6, 0.10, 1760)
    cough_engine(9.6, 2.6, 0.09); workshop_amb(4.0, 8.6, 0.04)  # 2 luat
    idle_old(13.4, 9.0, 0.07); bell(15.2, 0.10); bell(19.6, 0.09)
    shimmer(16.4, 4.0, 0.04)                                   # 3 gat guong
    wipe(23.6, 7.6, 0.07); bip_low(27.2, 0.10); bip_low(30.4, 0.085)
    workshop_amb(24.0, 8.4, 0.04)                              # 4 lau xe
    bell(33.8, 0.10); pop(36.4, 0.12); ting(38.8, 0.10, 2093)
    cough_engine(40.2, 2.4, 0.09)                              # 5 kinh lao
    idle_old(43.4, 9.0, 0.065); shimmer(45.0, 6.4, 0.045)
    arp(49.6, [392, 523, 659], gap=0.16, gain=0.085)           # 6 ke duong dat
    birds(53.4, 9.0, 0.04); snore(54.0, 8.4, 0.11); boing(61.4, 0.10)
    # 7 ngay hop doan
    birds(63.4, 9.0, 0.04); wipe(64.4, 3.4, 0.06); snore(66.4, 6.0, 0.09)
    chair_scrape(64.0, 0.08)                                   # 8 nghi trua
    paper(73.8, 0.09); boing(77.2, 0.11); cough_engine(79.4, 3.0, 0.10)
    birds(74.0, 8.4, 0.035)                                    # 9 phuot xa?
    pop(83.8, 0.14); bell(85.6, 0.11, n=4); arp(88.4, [659, 784, 988, 1319],
                                                gap=0.12, gain=0.11)
    bip_low(90.6, 0.10)                                        # 10 huong dan vien
    steps(93.6, 8.6, 0.075); idle_old(93.6, 9.0, 0.06); birds(94.0, 8.4, 0.04)
    bell(99.8, 0.09)                                           # 11 dan doan
    shimmer(104.0, 6.8, 0.045); paper(107.6, 0.085); idle_old(103.6, 9.0, 0.055)
    arp(110.4, [440, 587, 740], gap=0.15, gain=0.085)          # 12 ben do
    tea(113.8, 0.09); idle_old(114.4, 8.0, 0.055); pop(119.6, 0.11)
    birds(114.0, 8.4, 0.035)                                   # 13 quan nuoc xua
    shutter(123.8, 0.11); shimmer(125.4, 5.4, 0.045)
    idle_old(123.6, 8.0, 0.06); bip_low(129.6, 0.09)           # 14 quay phim
    bip_low(133.4, 0.11, n=3); shimmer(135.4, 4.6, 0.05)
    arp(138.4, [784, 988, 1175], gain=0.09)                     # 15 kho bau
    wipe(141.8, 4.4, 0.065); pop(145.6, 0.12); bip_low(147.4, 0.09)
    # 16 khan len
    chair_scrape(150.6, 0.09); cough_engine(153.2, 3.2, 0.11)
    bell(156.8, 0.10, n=4)                                     # 17 hang giong
    bip_low(160.2, 0.11, n=3); shimmer(161.8, 5.2, 0.055)
    arp(164.6, [1047, 1319, 1568, 2093], gap=0.12, gain=0.10)
    pop(167.2, 0.13)                                           # 18 chot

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
    st = Stage(_bg("street"))
    st.clouds(1.6)
    old_scooter(st, 504, 1072, 396, 1.6, guide=1.0, scarf=1.0, proud=0.8,
                cough=0.5)
    odometer(st, 484, 452, 1.6, reveal=1.0, w=340)
    st.tu(172, 1064, 484, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 322, 1064, 336, expr="ngac", pose="point_up", blink=0,
              look=0.9)
    st.sparkles(504 + 0.355 * 396, 1072 - 0.62 * 396, 1.6, n=9, rad=92)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("XE GIÀ 76 TUỔI", (255, 214, 64)),
                                    ("MỌC RIA MÉP?!", (255, 255, 255)),
                                    ("760 km ÷ 10 = 76 TUỔI!", (140, 220, 255)))):
        size = 118 if i < 2 else 64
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
    d.text((66, 458), "XE30", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "XE ĐEO KÍNH LÃO KỂ CHUYỆN PHỐ XƯA!"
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
    src = os.path.join(ROOT, "seo", "XE30.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE30"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE30.mp4", "srt": "XE30.srt",
                    "thumbnail": "XE30.jpg", "seo_json": "XE30-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE30.json",
                    "engine": "engine/render_xe30.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108,
             118, 128, 136.5, 145.5, 154.5, 163.5]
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
