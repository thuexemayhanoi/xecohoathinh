"""Render tron tap XE31 "Va lop tren Mat Trang" (161s, 18 canh, kich-ban/XE31.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE21).
Tu/Na/Bap/Chu tram trang, lo thung boc nhu mieng dan chuyen mu -> ao ->
tui quan -> hop banh -> dan tuong thanh cua so ngam sao/Trai Dat.
Camera zoom/pan that, phu de dot + SRT. Am thanh: NHAC-031 + SFX-121..124
san co + synth pop/boing/banh troi/dong dau/may xe. GIONG THOAI: HOLD cho
TTS tieng Viet (khong beep/formant gia thoai; mux sau theo SRT).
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
from tu import OUTLINE
import chars
from render_xe01 import clamp, lerp, ease, seg, track
from render_xe21 import (Stage, S, W, H, FPS, D, FONT_B, apply_camera,
                         wrap_text, blink, talk_bob, _read_wav, _movavg)

# Chu tram trang: ao trang bac (bo do phi hanh), quan xam xanh, toc bac;
# vong mu bao hiem + rau bac + gay ve de len trong MoonStage.keeper.
chars.DESIGNS["tho"] = dict(top=(216, 226, 240, 255), top_sh=(176, 190, 212, 255),
                            pants=(96, 110, 140, 255), shoe=(52, 56, 72, 255),
                            hair="grey", chubby=1.06, skin=(248, 190, 150, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE31.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Chủ trạm trăng": (160, 235, 220)}

# sao co dinh (x, y, r, pha) trong he thiet ke 720x1280
STARS = [((i * 173 + 41) % 720, (i * 97 + 23) % 430, 1.6 + (i % 4), i * 1.37)
         for i in range(90)]
CRATERS = [(90, 1090, 62), (300, 1160, 84), (560, 1080, 54), (660, 1180, 76),
           (180, 1220, 48), (470, 1230, 60)]


# ---------------------------------------------------------------- nen tram trang
def _base_bg(mode):
    img = Image.new("RGB", (W, H), (10, 14, 38))
    d = ImageDraw.Draw(img, "RGBA")
    # bau troi vu tru gradient
    sky_top = 1280 if mode == "outside" else 360
    for i in range(40):
        tt = i / 39
        c = tuple(int(a + (b - a) * tt) for a, b in
                  zip((8, 12, 40), (38, 52, 110) if mode == "outside" else (30, 44, 96)))
        d.rectangle([0, D(sky_top * tt), W, D(sky_top * (tt + 1 / 40)) + 2], fill=c)
    # Trai Dat xa (ngoai troi to hon)
    if mode == "outside":
        ex, ey, er = 588, 196, 86
    else:
        ex, ey, er = 96, 108, 44
    for rr, al in [(er + 26, 34), (er + 13, 52)]:
        d.ellipse([D(ex - rr), D(ey - rr), D(ex + rr), D(ey + rr)], fill=(90, 180, 255, al))
    d.ellipse([D(ex - er), D(ey - er), D(ex + er), D(ey + er)],
              fill=(52, 140, 235, 255), outline=OUTLINE, width=max(1, int(3 * S)))
    for (dx, dy, rx, ry) in [(-0.38, -0.30, 0.34, 0.22), (0.18, -0.52, 0.30, 0.18),
                             (0.30, 0.16, 0.36, 0.26), (-0.22, 0.44, 0.28, 0.18)]:
        d.ellipse([D(ex + (dx - rx) * er), D(ey + (dy - ry) * er),
                   D(ex + (dx + rx) * er), D(ey + (dy + ry) * er)], fill=(74, 196, 110, 255))
    d.arc([D(ex - er * 0.8), D(ey - er * 0.55), D(ex + er * 0.5), D(ey + er * 0.1)],
          150, 300, fill=(255, 255, 255, 200), width=max(2, int(7 * S)))
    if mode == "station":
        # tuong tram: tam panel sang + duong ghep + dinh tan
        d.rectangle([0, D(330), W, D(1030)], fill=(196, 208, 226, 255))
        for i in range(24):
            tt = i / 23
            c = tuple(int(a + (b - a) * tt) for a, b in zip((210, 220, 236), (168, 182, 206)))
            d.rectangle([0, D(330 + 700 * tt), W, D(330 + 700 * (tt + 1 / 24)) + 2], fill=c)
        for x in range(0, 721, 144):
            d.line([(D(x), D(330)), (D(x), D(1030))], fill=(140, 156, 182, 255),
                   width=max(1, int(3 * S)))
        for y in (470, 700, 900):
            d.line([(0, D(y)), (W, D(y))], fill=(140, 156, 182, 255),
                   width=max(1, int(3 * S)))
        for x in range(36, 720, 72):
            for y in (356, 1004):
                d.ellipse([D(x - 6), D(y - 6), D(x + 6), D(y + 6)],
                          fill=(120, 136, 164, 255), outline=OUTLINE,
                          width=max(1, int(2 * S)))
        # mai vom + ong thong gio + den
        d.pieslice([D(-120), D(196), D(840), D(560)], start=180, end=360,
                   fill=(226, 234, 246, 255), outline=OUTLINE, width=max(2, int(5 * S)))
        d.rectangle([0, D(330), W, D(352)], fill=(13, 172, 160, 255))
        d.rectangle([0, D(330), W, D(340)], fill=(255, 214, 64, 255))
        for x in (150, 360, 570):
            d.ellipse([D(x - 30), D(366), D(x + 30), D(398)],
                      fill=(255, 246, 200, 255), outline=OUTLINE, width=max(1, int(3 * S)))
        # cua khi (airlock) ben trai
        d.rounded_rectangle([D(26), D(560), D(176), D(1030)], radius=D(52),
                            fill=(150, 168, 196, 255), outline=OUTLINE,
                            width=max(2, int(5 * S)))
        d.rounded_rectangle([D(48), D(584), D(154), D(1030)], radius=D(38),
                            fill=(110, 130, 164, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.ellipse([D(72), D(640), D(130), D(698)], fill=(24, 34, 70, 255),
                   outline=(255, 214, 64, 255), width=max(2, int(6 * S)))
        d.ellipse([D(84), D(652), D(104), D(672)], fill=(255, 255, 255, 255))
        d.ellipse([D(122), D(806), D(168), D(852)], outline=(255, 198, 26, 255),
                   width=max(2, int(9 * S)))
        d.line([(D(145), D(806)), (D(145), D(852))], fill=(255, 198, 26, 255),
               width=max(2, int(7 * S)))
        # bien tram
        f = ImageFont.truetype(FONT_B, int(37 * S))
        d.rounded_rectangle([D(196), D(396), D(640), D(458)], radius=D(18),
                            fill=(16, 28, 58, 255), outline=(255, 214, 64, 255),
                            width=max(2, int(4 * S)))
        d.text((D(418), D(427)), "TRẠM MẶT TRĂNG", font=f,
               fill=(255, 240, 205, 255), anchor="mm")
        # san bui trang
        floor_y = 1030
    else:
        # doi trang xa + tram mai vom ben trai
        d.polygon([(D(-20), D(790)), (D(160), D(660)), (D(340), D(790))],
                  fill=(150, 158, 178, 255))
        d.polygon([(D(430), D(800)), (D(610), D(682)), (D(750), D(800))],
                  fill=(138, 146, 168, 255))
        d.pieslice([D(-90), D(470), D(330), D(920)], start=180, end=360,
                   fill=(216, 226, 240, 255), outline=OUTLINE, width=max(2, int(5 * S)))
        d.rectangle([0, D(692), D(238), D(706)], fill=(13, 172, 160, 255))
        d.ellipse([D(52), D(560), D(150), D(658)], fill=(24, 34, 70, 255),
                   outline=(255, 214, 64, 255), width=max(2, int(7 * S)))
        d.ellipse([D(72), D(580), D(96), D(604)], fill=(255, 255, 255, 255))
        f = ImageFont.truetype(FONT_B, int(26 * S))
        d.text((D(152), D(736)), "TRẠM TRĂNG", font=f, fill=(16, 28, 58, 255),
               anchor="mm")
        # cot ang-ten + den nhap nhay (den ve dong o frame)
        d.line([(D(196), D(560)), (D(196), D(392))], fill=(205, 216, 228, 255),
               width=max(2, int(7 * S)))
        d.line([(D(158), D(440)), (D(234), D(440))], fill=(205, 216, 228, 255),
               width=max(2, int(5 * S)))
        floor_y = 790
    # mat trang xam + ho thien thach
    for i in range(26):
        tt = i / 25
        c = tuple(int(a + (b - a) * tt) for a, b in zip((188, 194, 208), (128, 134, 152)))
        d.rectangle([0, D(floor_y + (1280 - floor_y) * tt), W,
                     D(floor_y + (1280 - floor_y) * (tt + 1 / 26)) + 2], fill=c)
    d.rectangle([0, D(floor_y), W, D(floor_y + 8)], fill=(226, 232, 242, 255))
    for (cx, cy, r) in CRATERS:
        if cy < floor_y + 40:
            continue
        d.ellipse([D(cx - r), D(cy - r * 0.30), D(cx + r), D(cy + r * 0.30)],
                  fill=(142, 148, 166, 255), outline=(104, 110, 130, 255),
                  width=max(1, int(3 * S)))
        d.ellipse([D(cx - r * 0.62), D(cy - r * 0.17), D(cx + r * 0.62),
                   D(cy + r * 0.17)], fill=(116, 122, 142, 255))
    for (x, y) in [(60, 1120), (640, 1060), (420, 1200), (240, 1064)]:
        if y > floor_y + 30:
            d.polygon([(D(x - 26), D(y + 14)), (D(x - 8), D(y - 18)),
                       (D(x + 20), D(y - 10)), (D(x + 28), D(y + 14))],
                      fill=(160, 166, 184, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
    return img.convert("RGBA")


_BG = {}


def bg_base(mode):
    if mode not in _BG:
        _BG[mode] = _base_bg(mode)
    return _BG[mode]


def stars(d, t, ymax=430):
    for (x, y, r, ph) in STARS:
        if y > ymax:
            continue
        a = int(120 + 135 * (0.5 + 0.5 * math.sin(t * 3.2 + ph)))
        d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)], fill=(255, 255, 255, a))
        if r > 4:
            d.line([(D(x - r * 2.6), D(y)), (D(x + r * 2.6), D(y))],
                   fill=(255, 255, 255, a // 2), width=max(1, int(2 * S)))


def dust(d, t, n=14, y0=900, y1=1180):
    """Bui trang / hat sang troi cham (khong trong luc)."""
    for i in range(n):
        x = (i * 137 + 60 + t * (7 + i % 5)) % 760 - 20
        y = y0 + (i * 53) % (y1 - y0) + math.sin(t * 1.4 + i * 2.0) * 14
        r = 2.4 + (i % 3)
        d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                  fill=(255, 255, 255, 90 + (i % 4) * 30))


# ---------------------------------------------------------------- Stage mo rong
class MoonStage(Stage):
    def keeper(self, gx, gy, h=440, expr="cuoi", hand_l=None, hand_r=None,
               blink_=0.0, look=0.0, cane=True):
        """Chu tram trang: bo bac, vong mu bao hiem, rau bac, gay chong."""
        info = self.person("tho", gx, gy, h, expr=expr, hand_l=hand_l,
                           hand_r=hand_r, blink=blink_, look=look)
        d = self.d
        # rau bac quanh cam (duoi mieng)
        d.pieslice([D(gx - 0.145 * h), D(gy - 0.78 * h), D(gx + 0.145 * h),
                    D(gy - 0.52 * h)], start=25, end=155,
                   fill=(236, 238, 244, 255), outline=OUTLINE,
                   width=max(1, int(2.8 * S)))
        d.ellipse([D(gx - 0.042 * h), D(gy - 0.715 * h), D(gx + 0.042 * h),
                  D(gy - 0.668 * h)], fill=(190, 90, 80, 255), outline=OUTLINE,
                  width=max(1, int(2 * S)))
        # huy hieu mat trang tren nguc + dai lung
        d.ellipse([D(gx + 0.06 * h), D(gy - 0.575 * h), D(gx + 0.15 * h),
                   D(gy - 0.485 * h)], fill=(255, 226, 110, 255), outline=OUTLINE,
                  width=max(1, int(2.4 * S)))
        d.ellipse([D(gx + 0.095 * h), D(gy - 0.555 * h), D(gx + 0.135 * h),
                   D(gy - 0.515 * h)], fill=(226, 196, 92, 255))
        # vong mu bao hiem trong + ang-ten sao
        d.ellipse([D(gx - 0.315 * h), D(gy - 1.14 * h), D(gx + 0.315 * h),
                   D(gy - 0.52 * h)], fill=None,
                  outline=(150, 225, 240, 235), width=max(2, int(5 * S)))
        d.arc([D(gx - 0.26 * h), D(gy - 1.08 * h), D(gx + 0.02 * h),
               D(gy - 0.72 * h)], 130, 250, fill=(255, 255, 255, 220),
              width=max(2, int(6 * S)))
        ax = gx + 0.20 * h
        d.line([(D(ax), D(gy - 1.10 * h)), (D(ax + 0.05 * h), D(gy - 1.30 * h))],
               fill=(205, 216, 228, 255), width=max(2, int(4.4 * S)))
        self.sparkles(ax + 0.05 * h, gy - 1.33 * h, 1.0, n=4, rad=20,
                      col=(255, 214, 64))
        if cane:
            hx, hy = info["hand_r"]
            d.line([(D(hx), D(hy)), (D(hx + 34), D(gy + 4))],
                   fill=OUTLINE, width=max(2, int(13 * S)), joint="curve")
            d.line([(D(hx), D(hy)), (D(hx + 34), D(gy + 4))],
                   fill=(150, 104, 66, 255), width=max(2, int(9 * S)), joint="curve")
            d.arc([D(hx - 26), D(hy - 40), D(hx + 14), D(hy + 6)], 180, 340,
                  fill=(150, 104, 66, 255), width=max(2, int(9 * S)))
            d.ellipse([D(hx + 22), D(gy - 8), D(hx + 46), D(gy + 8)],
                      fill=(255, 214, 64, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
        return info

    def hole(self, cx, cy, r=54, t=0.0, peel=0.5, window=False, earth_k=0.0):
        """Lo thung den tron nhu mieng dan; window=True: cua so sao + Trai Dat."""
        d = self.d
        wob = 1 + 0.03 * math.sin(t * 5.0)
        r = r * wob
        if window:
            # vong khung cua so
            d.ellipse([D(cx - r - 16), D(cy - r - 16), D(cx + r + 16), D(cy + r + 16)],
                      fill=(13, 172, 160, 255), outline=OUTLINE,
                      width=max(2, int(5 * S)))
            d.ellipse([D(cx - r - 5), D(cy - r - 5), D(cx + r + 5), D(cy + r + 5)],
                      fill=(255, 214, 64, 255))
        d.ellipse([D(cx - r - 4), D(cy - r - 4), D(cx + r + 4), D(cy + r + 4)],
                  outline=(255, 255, 255, 255), width=max(2, int(4 * S)))
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  fill=(12, 16, 40, 255), outline=OUTLINE,
                  width=max(2, int(4.4 * S)))
        # sao trong lo
        for i in range(16 if window else 7):
            ang = i * 2.39996
            rr = r * (0.18 + 0.72 * ((i * 37) % 10) / 10)
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
            a = int(140 + 115 * (0.5 + 0.5 * math.sin(t * 4 + i * 1.9)))
            sr = 2.2 + (i % 3) * 1.3
            d.ellipse([D(x - sr), D(y - sr), D(x + sr), D(y + sr)],
                      fill=(255, 255, 255, a))
        if window and earth_k > 0:
            er = r * 0.42 * clamp(earth_k)
            ex, ey = cx + r * 0.30, cy - r * 0.26
            d.ellipse([D(ex - er), D(ey - er), D(ex + er), D(ey + er)],
                      fill=(52, 140, 235, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            for (dx, dy, rx, ry) in [(-0.3, -0.25, 0.34, 0.22), (0.28, 0.18, 0.36, 0.26)]:
                d.ellipse([D(ex + (dx - rx) * er), D(ey + (dy - ry) * er),
                           D(ex + (dx + rx) * er), D(ey + (dy + ry) * er)],
                          fill=(74, 196, 110, 255))
            d.arc([D(ex - er * 0.8), D(ey - er * 0.5), D(ex + er * 0.4), D(ey + er * 0.1)],
                  150, 300, fill=(255, 255, 255, 210), width=max(2, int(5 * S)))
            # dinh tan khung
            for i in range(8):
                ang = i * math.pi / 4 + 0.2
                x, y = cx + math.cos(ang) * (r + 10), cy + math.sin(ang) * (r + 10)
                d.ellipse([D(x - 6), D(y - 6), D(x + 6), D(y + 6)],
                          fill=(255, 240, 205, 255), outline=OUTLINE,
                          width=max(1, int(2 * S)))
        elif peel > 0:
            # mep boc cong len (mieng dan dang bong)
            k = clamp(peel)
            px, py = cx + r * 0.72, cy - r * 0.72
            d.polygon([(D(cx + r * 0.30), D(cy - r * 0.95)),
                       (D(px + 30 * k), D(py - 34 * k)),
                       (D(cx + r * 0.98), D(cy - r * 0.28))],
                      fill=(226, 232, 242, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            d.arc([D(cx - r * 0.78), D(cy - r * 0.78), D(cx + r * 0.30),
                   D(cy + r * 0.30)], 130, 250, fill=(255, 255, 255, 190),
                  width=max(2, int(6 * S)))
        return (cx, cy)

    def floating_cakes(self, t, spots, scale=1.0):
        for i, (x, y) in enumerate(spots):
            fx = x + math.sin(t * 0.9 + i * 1.7) * 16
            fy = y + math.cos(t * 1.15 + i * 2.3) * 15
            self.cake(fx, fy, int(92 * scale))

    def pocket_items(self, t, ox, oy, k):
        """Do tu tui quan troi ra: chia khoa, dong xu, co le, keo."""
        d = self.d
        items = [(-120, -70), (-40, -130), (60, -110), (130, -50), (-90, 30), (90, 40)]
        for i, (dx, dy) in enumerate(items):
            x = ox + dx * k + math.sin(t * 1.6 + i * 2.1) * 12
            y = oy + dy * k + math.cos(t * 1.9 + i * 1.6) * 12
            if i % 4 == 0:      # chia khoa vang
                d.ellipse([D(x - 17), D(y - 17), D(x + 17), D(y + 17)],
                          outline=(255, 198, 26, 255), width=max(2, int(8 * S)))
                d.line([(D(x + 12), D(y + 12)), (D(x + 40), D(y + 40))],
                       fill=(255, 198, 26, 255), width=max(2, int(9 * S)))
                d.line([(D(x + 30), D(y + 40)), (D(x + 42), D(y + 28))],
                       fill=(255, 198, 26, 255), width=max(2, int(7 * S)))
            elif i % 4 == 1:    # dong xu
                d.ellipse([D(x - 21), D(y - 21), D(x + 21), D(y + 21)],
                          fill=(255, 214, 64, 255), outline=OUTLINE,
                          width=max(1, int(3 * S)))
                f = ImageFont.truetype(FONT_B, int(26 * S))
                d.text((D(x), D(y)), "★", font=f, fill=(180, 120, 10, 255), anchor="mm")
            elif i % 4 == 2:    # co le
                d.line([(D(x - 26), D(y + 26)), (D(x + 18), D(y - 18))],
                       fill=(170, 182, 200, 255), width=max(2, int(13 * S)))
                d.ellipse([D(x + 2), D(y - 40), D(x + 40), D(y - 2)],
                          outline=(170, 182, 200, 255), width=max(2, int(11 * S)))
            else:               # keo hong
                d.ellipse([D(x - 20), D(y - 20), D(x + 20), D(y + 20)],
                          fill=(255, 110, 160, 255), outline=OUTLINE,
                          width=max(1, int(3 * S)))
                d.polygon([(D(x - 18), D(y)), (D(x - 44), D(y - 16)), (D(x - 40), D(y + 16))],
                          fill=(255, 170, 205, 255), outline=OUTLINE,
                          width=max(1, int(2.6 * S)))
                d.polygon([(D(x + 18), D(y)), (D(x + 44), D(y - 16)), (D(x + 40), D(y + 16))],
                          fill=(255, 170, 205, 255), outline=OUTLINE,
                          width=max(1, int(2.6 * S)))

    def invoice(self, cx, cy, wdt=300, write_k=1.0, stamp_k=0.0, extra=True):
        d = self.d
        hgt = wdt * 1.16
        d.rounded_rectangle([D(cx - wdt / 2 + 10), D(cy - hgt / 2 + 12),
                             D(cx + wdt / 2 + 10), D(cy + hgt / 2 + 12)],
                            radius=D(16), fill=(20, 26, 44, 90))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(16), fill=(255, 250, 238, 255),
                            outline=OUTLINE, width=max(2, int(4 * S)))
        f1 = ImageFont.truetype(FONT_B, int(40 * S))
        d.text((D(cx), D(cy - hgt / 2 + 46)), "HÓA ĐƠN", font=f1,
               fill=(16, 28, 58, 255), anchor="mm")
        d.line([(D(cx - wdt / 2 + 26), D(cy - hgt / 2 + 82)),
                (D(cx + wdt / 2 - 26), D(cy - hgt / 2 + 82))],
               fill=(13, 172, 160, 255), width=max(2, int(5 * S)))
        lines = ["Phòng trạm", "+ Cửa sổ sao" if extra else "Vá lốp: 0đ",
                 "Tổng: thêm tiền!"]
        f = ImageFont.truetype(FONT_B, int(27 * S))
        total = sum(len(s) for s in lines)
        shown = int(total * clamp(write_k))
        yy = cy - hgt / 2 + 128
        for s in lines:
            part = s[:max(0, shown)]
            shown -= len(s)
            if part:
                col = (232, 64, 64, 255) if s.startswith("+") or s.startswith("Tổng") \
                    else (36, 42, 60, 255)
                d.text((D(cx - wdt / 2 + 30), D(yy)), part, font=f, fill=col, anchor="lm")
            yy += 54
        # but dang ghi
        if write_k < 1.0:
            bx = cx - wdt / 2 + 44 + (write_k * 9 % 1) * (wdt - 100)
            by = cy - hgt / 2 + 128 + int(write_k * len(lines)) * 54
            d.polygon([(D(bx), D(by)), (D(bx + 54), D(by - 68)), (D(bx + 74), D(by - 52))],
                      fill=(255, 198, 26, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
        if stamp_k > 0:
            k = ease(clamp(stamp_k), "back")
            r = 74 * k
            sx, sy = cx + wdt * 0.20, cy + hgt * 0.30
            d.ellipse([D(sx - r), D(sy - r * 0.72), D(sx + r), D(sy + r * 0.72)],
                      outline=(232, 64, 64, 255), width=max(2, int(7 * S)))
            f2 = ImageFont.truetype(FONT_B, int(34 * S))
            d.text((D(sx), D(sy)), "ĐÃ TRẢ", font=f2, fill=(232, 64, 64, 255),
                   anchor="mm")
        return (cx, cy)

    def sign_board(self, cx, cy, text, col=(13, 148, 138), fsize=34):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(fsize * S))
        tw = d.textlength(text, font=f) / S
        wdt, hgt = tw + 56, fsize * 1.9
        d.line([(D(cx - wdt / 2 + 24), D(cy - hgt / 2)), (D(cx - wdt / 2 + 24), D(cy - hgt / 2 - 44))],
               fill=(150, 104, 66, 255), width=max(2, int(7 * S)))
        d.line([(D(cx + wdt / 2 - 24), D(cy - hgt / 2)), (D(cx + wdt / 2 - 24), D(cy - hgt / 2 - 44))],
               fill=(150, 104, 66, 255), width=max(2, int(7 * S)))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(16), fill=col + (255,),
                            outline=OUTLINE, width=max(2, int(4 * S)))
        d.text((D(cx), D(cy + 2)), text, font=f, fill=(255, 255, 255, 255), anchor="mm")

    def money(self, cx, cy, t=0.0):
        d = self.d
        for i, (dx, dy, ang) in enumerate([(-36, 8, -14), (0, -12, 4), (38, 10, 16)]):
            x, y = cx + dx, cy + dy + math.sin(t * 4 + i) * 5
            d.rounded_rectangle([D(x - 52), D(y - 30), D(x + 52), D(y + 30)],
                                radius=D(10), fill=(120, 220, 150, 255),
                                outline=OUTLINE, width=max(1, int(3.4 * S)))
            d.ellipse([D(x - 17), D(y - 17), D(x + 17), D(y + 17)],
                      fill=(255, 240, 205, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
            f = ImageFont.truetype(FONT_B, int(24 * S))
            d.text((D(x), D(y)), "★", font=f, fill=(46, 150, 80, 255), anchor="mm")


def blink_(t, phase=0.0):
    return blink(t, phase)


# ---------------------------------------------------------------- 18 canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAKE_SPOTS = [(120, 560), (250, 470), (420, 540), (580, 470), (640, 640),
              (180, 720), (520, 730), (350, 640)]


def draw_frame(t):
    sc = scene_at(t)
    n = sc["scene"]
    t0, t1 = sc["start"], sc["end"]
    u = clamp((t - t0) / (t1 - t0))
    speaker = sc["speaker"]
    outside = n in (17, 18)
    st = MoonStage(bg_base("outside" if outside else "station"))
    d = st.d
    stars(d, t, ymax=760 if outside else 330)
    if outside:
        # den ang-ten nhap nhay
        a = int(120 + 135 * (0.5 + 0.5 * math.sin(t * 5.0)))
        d.ellipse([D(184), D(378), D(208), D(402)], fill=(255, 90, 90, a))
    dust(d, t, n=12, y0=520, y1=1120)
    cam = (360, 712, 1.0)
    wheel = t * 9.0
    # troi nhe khong trong luc: nhan vat nhun cham
    floaty = math.sin(t * 1.9) * 7

    def tu_at(gx, gy, h=430, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 2.6))
        return st.tu(gx, gy + floaty + talk_bob(t, speaker == "Tú") * 0.35, h, **kw)

    def na_at(gx, gy, h=412, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy - floaty * 0.8 +
                         talk_bob(t, speaker == "Na") * 0.35, h, **kw)

    def bap_at(gx, gy, h=392, **kw):
        kw.setdefault("blink", blink(t, 2.0))
        kw.setdefault("wig", math.sin(t * 4.2))
        return st.person("bap", gx, gy + floaty * 0.9 +
                         talk_bob(t, speaker == "Bắp") * 0.35, h, **kw)

    def keep_at(gx, gy, h=446, **kw):
        kw.setdefault("blink_", blink(t, 0.8))
        return st.keeper(gx, gy + talk_bob(t, speaker == "Chủ trạm trăng") * 0.3,
                         h, **kw)

    def gesture(amp=0.05, base=(0.36, 0.62)):
        return (base[0] + math.sin(t * 7.0) * amp, base[1] + math.cos(t * 7.0) * 0.04)

    def wave_hand(base=(0.38, 0.90)):
        return (base[0] + math.sin(t * 9.0) * 0.06, base[1] + math.cos(t * 9.0) * 0.02)

    WIN = (500, 652)   # vi tri cua so tren tuong (canh 8-16)

    if n == 1:
        # Lo thung boc khoi lop xe bay len dinh mu Tu
        st.scooter((470, 1108), 330, wheel=0.5)
        tu_at(238, 1108, 452, expr="ngac", hand_l=(-0.34, 0.52),
              hand_r=(0.44, 0.86), look=0.7, squash=0.97)
        # banh truoc xe ~ (470+0.33*330, 1108-0.155*330)
        k = seg(u, 0.10, 0.78, "io")
        hx = lerp(578, 252, k) + math.sin(k * math.pi) * -30
        hy = lerp(1056, 596, k) - math.sin(k * math.pi) * 130
        # vet bay dut doan
        for i in range(6):
            kk = clamp(k - i * 0.07)
            tx = lerp(578, 252, kk) + math.sin(kk * math.pi) * -30
            ty = lerp(1056, 596, kk) - math.sin(kk * math.pi) * 130
            d.ellipse([D(tx - 7), D(ty - 7), D(tx + 7), D(ty + 7)],
                      fill=(255, 255, 255, 150 - i * 20))
        st.hole(hx, hy, r=52, t=t, peel=1 - k * 0.6)
        if u > 0.72:
            st.sparkles(252, 596, t, n=6, rad=86)
            st.question(392, 560, t, size=62)
        st.bubble(300, 500, "PÓC! LỖ THỦNG BAY!", t, col=(255, 226, 110),
                  tail=(-30, 70), fsize=38, pop=seg(u, 0.35, 0.6, "back"))
        cam = (362, 716, lerp(1.07, 1.0, u))

    elif n == 2:
        # Chu tram chong gay chi lo tren mu, lo truot xuong vanh mu
        keep_at(196, 1108, 452, expr="cuoi", hand_l=(-0.32, 0.46),
                hand_r=(0.46, 0.78), look=0.8)
        tu_at(452, 1108, 438, expr="ngac", hand_l=(-0.32, 0.44),
              hand_r=(0.36, 0.72), look=-0.6, squash=1 + math.sin(t * 3) * 0.012)
        na_at(632, 1098, 380, expr="lo", look=-0.7)
        slide = seg(u, 0.25, 0.9, "io")
        st.hole(lerp(446, 540, slide), lerp(612, 668, slide), r=48, t=t, peel=0.35)
        st.bubble(360, 500, "BÓC NHƯ MIẾNG DÁN!", t, col=(214, 250, 235),
                  tail=(-80, 66), fsize=38, pop=seg(u, 0.12, 0.38, "back"))
        cam = (364, 718, lerp(1.0, 1.06, u))

    elif n == 3:
        # Tu phui mu, lo nhay sang nguc ao vang
        na_at(596, 1098, 392, expr="ngac", hand_l=(-0.40, 0.78),
              hand_r=(0.34, 0.58), look=-0.85)
        brush = math.sin(t * 13) * 0.07
        tu_at(322, 1108, 462, expr="ngac", hand_l=(-0.34, 0.48),
              hand_r=(0.30 + brush, 0.98), look=0.3)
        k = seg(u, 0.34, 0.66, "io")
        hx = lerp(408, 322, k)
        hy = lerp(606, 838, k) - math.sin(k * math.pi) * 90
        st.hole(hx, hy, r=50, t=t, peel=0.7 if 0.3 < u < 0.7 else 0.3)
        if u > 0.66:
            st.sparkles(322, 838, t, n=6, rad=84, col=(255, 150, 120))
        st.bubble(330, 500, "DÍNH VÀO ÁO RỒI!", t, col=(255, 226, 200),
                  tail=(0, 72), fsize=39, pop=seg(u, 0.5, 0.74, "back"))
        cam = (360, 716, lerp(1.06, 1.0, u))

    elif n == 4:
        # Na giơ tay ngan; lo sang tui quan, do troi ra
        na_at(178, 1108, 430, expr="lo", hand_l=(-0.34, 0.50),
              hand_r=(0.50, 0.88), look=0.9)
        tu_at(468, 1108, 448, expr="ngac", hand_l=(-0.38, 0.72),
              hand_r=(0.40, 0.66), look=-0.5)
        k = seg(u, 0.18, 0.48, "io")
        hx = lerp(468, 566, k)
        hy = lerp(842, 966, k) - math.sin(k * math.pi) * 60
        st.hole(hx, hy, r=52, t=t, peel=0.5)
        out_k = seg(u, 0.45, 0.95, "out")
        if out_k > 0:
            st.pocket_items(t, 566, 950, out_k)
        st.bubble(360, 500, "ĐỪNG PHỦI NỮA!", t, col=(255, 226, 238),
                  tail=(-110, 70), fsize=40, pop=seg(u, 0.08, 0.32, "back"))
        cam = (364, 718, lerp(1.0, 1.06, u))

    elif n == 5:
        # Bap om hop banh ne, lo troi cham ve phia hop
        dodge = math.sin(t * 2.2) * 52
        bx = 268 + dodge
        tu_at(586, 1108, 420, expr="lo", hand_l=(-0.36, 0.70),
              hand_r=(0.38, 0.80), look=-0.85)
        bap_at(bx, 1108, 430, expr="lo", hand_l=(-0.36, 0.60),
               hand_r=(0.36, 0.60), look=0.85, squash=0.98)
        st.cake_box(bx, 908, 196)
        k = seg(u, 0.05, 1.0, "io")
        hx = lerp(520, bx + 150, k)
        hy = lerp(540, 872, k) + math.sin(t * 2.6) * 18
        for i in range(5):
            kk = clamp(k - i * 0.06)
            tx, ty = lerp(520, bx + 150, kk), lerp(540, 872, kk)
            d.ellipse([D(tx - 6), D(ty - 6), D(tx + 6), D(ty + 6)],
                      fill=(255, 255, 255, 140 - i * 22))
        st.hole(hx, hy, r=50, t=t, peel=0.55)
        st.bubble(320, 500, "ĐỪNG DÍNH HỘP BÁNH!", t, col=(255, 226, 200),
                  tail=(0, 76), fsize=37, pop=seg(u, 0.1, 0.34, "back"))
        cam = (360, 716, lerp(1.05, 1.0, u))

    elif n == 6:
        # Tu nhay chup lo, va hop banh, banh bay tung toe troi
        jump = math.sin(clamp(u * 1.15) * math.pi)
        bap_at(540, 1108, 416, expr="ngac", hand_l=(-0.42, 0.84),
               hand_r=(0.42, 0.84), look=-0.8)
        na_at(118, 1102, 386, expr="ngac", hand_l=(-0.42, 0.80),
              hand_r=(0.38, 0.70), look=0.85)
        tu_at(lerp(250, 420, seg(u, 0.1, 0.55, "io")), 1108 - jump * 190, 442,
              expr="ngac", hand_l=(-0.44, 0.96), hand_r=(0.46, 1.0), look=0.7,
              leg=math.sin(t * 9) * 0.6)
        burst = seg(u, 0.48, 0.9, "out")
        st.cake_box(lerp(540, 500, burst), lerp(916, 980, burst), 180)
        if burst > 0:
            spots = [(lerp(540, x, burst), lerp(880, y, burst)) for (x, y) in CAKE_SPOTS]
            st.floating_cakes(t, spots, scale=1.05)
        st.hole(lerp(470, 640, seg(u, 0.5, 1.0, "io")),
                lerp(700, 600, seg(u, 0.5, 1.0, "io")) + math.sin(t * 3) * 14,
                r=48, t=t, peel=0.6)
        st.bubble(360, 500, "BÁNH BAY HẾT RỒI!", t, col=(255, 226, 110),
                  tail=(40, 70), fsize=39, pop=seg(u, 0.52, 0.76, "back"))
        cam = (362, 714, lerp(1.06, 1.0, u))

    elif n == 7:
        # Chu tram vot banh troi ngang mat, can mot mieng
        st.floating_cakes(t, [(110, 540), (620, 520), (580, 760), (140, 780)], scale=0.9)
        keep_at(340, 1108, 478, expr="tit", hand_l=(-0.34, 0.52),
                hand_r=(0.30, 0.74), look=0.55)
        bite_x = 340 + 0.34 * 478 * 0.55
        bite_y = 1108 - 0.80 * 478 + math.sin(t * 2.2) * 8
        st.cake(bite_x + 52, bite_y + 6, 118)
        # vet can: vong tron mau nen cat vao banh
        d.ellipse([D(bite_x + 78), D(bite_y - 32), D(bite_x + 124), D(bite_y + 14)],
                  fill=(196, 208, 226, 255))
        st.hearts(430, 620, t, n=4, rad=76)
        st.bubble(360, 500, "KHÔNG VÁ BẰNG KEO ĐÂU!", t, col=(214, 250, 235),
                  tail=(-20, 74), fsize=36, pop=seg(u, 0.1, 0.34, "back"))
        cam = (360, 716, lerp(1.0, 1.07, u))

    elif n == 8:
        # Na nhin lo tren tuong, sao qua lo -> nay y tuong
        st.hole(WIN[0], WIN[1], r=112, t=t, window=True, earth_k=seg(u, 0.4, 1.0))
        st.sparkles(WIN[0], WIN[1], t, n=8, rad=150)
        na_at(196, 1108, 448, expr="ngac", hand_l=(-0.34, 0.50),
              hand_r=(0.50, 0.90), look=0.9)
        tu_at(404, 1108, 404, expr="ngac", hand_l=(-0.32, 0.46),
              hand_r=(0.36, 0.70), look=0.75)
        if u > 0.45:    # bong den y tuong
            lx, ly = 196, 500 + math.sin(t * 3.4) * 8
            d.ellipse([D(lx - 38), D(ly - 46), D(lx + 38), D(ly + 30)],
                      fill=(255, 240, 150, 255), outline=OUTLINE,
                      width=max(2, int(4 * S)))
            d.rounded_rectangle([D(lx - 17), D(ly + 28), D(lx + 17), D(ly + 54)],
                                radius=D(6), fill=(150, 160, 175, 255), outline=OUTLINE,
                                width=max(1, int(3 * S)))
            st.sparkles(lx, ly, t, n=6, rad=66)
        st.bubble(330, 500, "GIỐNG CỬA SỔ NGẮM SAO?", t, col=(214, 242, 255),
                  tail=(-90, 70), fsize=36, pop=seg(u, 0.35, 0.6, "back"))
        cam = (366, 714, lerp(1.05, 1.0, u))

    elif n == 9:
        # Tu + Na cung an lo phang len tuong thanh cua so
        press = seg(u, 0.15, 0.7, "io")
        st.hole(WIN[0], WIN[1], r=lerp(96, 118, press), t=t, window=press > 0.55,
                earth_k=seg(u, 0.55, 1.0), peel=1 - press)
        na_at(122, 1108, 424, expr="tit", hand_l=(-0.32, 0.52),
              hand_r=(0.52, 0.94), look=0.9)
        tu_at(332, 1108, 446, expr="cuoi", hand_l=(-0.30, 0.50),
              hand_r=(0.50, 0.98), look=0.85)
        if press > 0.6:
            st.sparkles(WIN[0], WIN[1], t, n=9, rad=162)
            st.hearts(430, 500, t, n=4, rad=80)
        st.bubble(320, 500, "DÁN LÀM CỬA SỔ LUÔN!", t, col=(255, 226, 110),
                  tail=(30, 74), fsize=38, pop=seg(u, 0.3, 0.55, "back"))
        cam = (364, 716, lerp(1.0, 1.06, u))

    elif n == 10:
        # Bap gom banh, ngoi canh cua so an ngam Trai Dat
        st.hole(WIN[0], WIN[1], r=118, t=t, window=True, earth_k=1.0)
        gather = seg(u, 0.05, 0.6, "io")
        spots = [(lerp(x, 300, gather), lerp(y, 930, gather)) for (x, y) in CAKE_SPOTS[:5]]
        st.floating_cakes(t, spots, scale=0.85)
        tu_at(612, 1102, 384, expr="tit", hand_l=(-0.38, 0.78),
              hand_r=wave_hand((0.38, 0.86)), look=-0.6)
        na_at(96, 1102, 378, expr="tit", hand_l=(-0.40, 0.80),
              hand_r=(0.36, 0.62), look=0.7)
        bap_at(310, 1108, 448, expr="tit", hand_l=(-0.36, 0.60),
               hand_r=(0.38, 0.72), look=0.75, squash=0.97)
        st.cake_box(310, 946, 184)
        st.cake(310 + 0.38 * 448 * 0.8, 1108 - 0.72 * 448 - 26, 96)
        st.hearts(430, 520, t, n=5, rad=92)
        st.notes(300, 560, t, n=3, col=(13, 148, 138))
        cam = (362, 716, lerp(1.05, 1.0, u))

    elif n == 11:
        # Chu tram rut hoa don ghi them dong phong cua so
        st.hole(604, 560, r=84, t=t, window=True, earth_k=1.0)
        tu_at(596, 1108, 396, expr="lo", hand_l=(-0.34, 0.52),
              hand_r=(0.34, 0.64), look=-0.8)
        keep_at(168, 1108, 446, expr="cuoi", hand_l=(-0.34, 0.56),
                hand_r=(0.42, 0.72), look=0.8, cane=False)
        st.invoice(392, 800, wdt=318, write_k=seg(u, 0.12, 0.88, "io"))
        st.bubble(340, 500, "PHÒNG CỬA SỔ: GIÁ KHÁC!", t, col=(255, 240, 205),
                  tail=(-110, 70), fsize=36, pop=seg(u, 0.4, 0.65, "back"))
        cam = (362, 718, lerp(1.0, 1.06, u))

    elif n == 12:
        # Tu cam hoa don ngo ngac, Na che mieng cuoi, xe tren mu bip
        keep_at(620, 1102, 392, expr="tit", hand_l=(-0.34, 0.52),
                hand_r=(0.34, 0.60), look=-0.8)
        na_at(118, 1108, 420, expr="tit", hand_l=(-0.34, 0.52),
              hand_r=(0.16, 0.74), look=0.85)
        tu_at(368, 1108, 462, expr="ngac", hand_l=(-0.40, 0.66),
              hand_r=(0.40, 0.66), look=0.2, squash=1 + math.sin(t * 4) * 0.01)
        st.invoice(368, 906, wdt=252, write_k=1.0)
        st.question(238, 560, t, size=66)
        if u > 0.45:
            st.bubble(520, 470, "BIP!", t, col=(214, 242, 255),
                      tail=(-60, 60), fsize=42, pop=seg(u, 0.45, 0.65, "back"))
            st.notes(470, 560, t, n=2, col=(232, 64, 64))
        cam = (360, 716, lerp(1.06, 1.0, u))

    elif n == 13:
        # Na tra tien, chu tram dong dau, treo bien phong cua so
        st.hole(WIN[0] + 40, 580, r=96, t=t, window=True, earth_k=1.0)
        st.sign_board(WIN[0] + 52, 748, "PHÒNG CỬA SỔ", fsize=30)
        tu_at(644, 1102, 356, expr="tit", hand_l=(-0.38, 0.76),
              hand_r=wave_hand((0.38, 0.86)), look=-0.7)
        na_at(150, 1108, 432, expr="cuoi", hand_l=(-0.34, 0.50),
              hand_r=(0.48, 0.62), look=0.85)
        keep_at(372, 1108, 446, expr="cuoi", hand_l=(-0.40, 0.60),
                hand_r=(0.36, 0.80), look=-0.7, cane=False)
        pay = seg(u, 0.15, 0.55, "io")
        st.money(lerp(330, 372, pay), lerp(848, 858, pay), t=t)
        st.invoice(372, 952, wdt=240, write_k=1.0,
                   stamp_k=seg(u, 0.58, 0.8, "out"))
        if u > 0.62:
            st.sparkles(420, 920, t, n=6, rad=90)
        st.bubble(300, 500, "TÍNH RA CÒN LỜI!", t, col=(214, 250, 220),
                  tail=(-80, 70), fsize=39, pop=seg(u, 0.1, 0.34, "back"))
        cam = (362, 718, lerp(1.0, 1.06, u))

    elif n == 14:
        # Bap tung banh troi vong qua cua so quay lai tay
        st.hole(WIN[0], 600, r=112, t=t, window=True, earth_k=1.0)
        st.sign_board(WIN[0] + 52, 778, "PHÒNG CỬA SỔ", fsize=30)
        bap_at(216, 1108, 452, expr="tit", hand_l=(-0.36, 0.58),
               hand_r=(0.44, 0.94), look=0.85)
        # quy dao elip quanh cua so, diem dau/cuoi o tay Bap
        ang = lerp(-2.35, -2.35 + 2 * math.pi, seg(u, 0.08, 0.96, "io"))
        cx, cy, rx, ry = 392, 700, 210, 190
        cake_x, cake_y = cx + math.cos(ang) * rx, cy + math.sin(ang) * ry
        for i in range(7):
            aa = ang - i * 0.16
            tx, ty = cx + math.cos(aa) * rx, cy + math.sin(aa) * ry
            d.ellipse([D(tx - 6), D(ty - 6), D(tx + 6), D(ty + 6)],
                      fill=(255, 255, 255, 150 - i * 18))
        st.cake(cake_x, cake_y, 104)
        st.sparkles(cake_x, cake_y, t, n=4, rad=64)
        st.bubble(280, 500, "VỚT LẠI ĂN TIẾP!", t, col=(255, 226, 200),
                  tail=(0, 74), fsize=40, pop=seg(u, 0.15, 0.4, "back"))
        cam = (362, 716, lerp(1.05, 1.0, u))

    elif n == 15:
        # Banh troi cham vao dung mieng Bap, nhai lim dim
        st.hole(596, 548, r=80, t=t, window=True, earth_k=1.0)
        st.floating_cakes(t, [(120, 560), (620, 780), (140, 820)], scale=0.85)
        chew = math.sin(t * 10) * 0.018 if u > 0.62 else 0.0
        bap_at(330, 1108, 478, expr="tit" if u > 0.5 else "ngac",
               hand_l=(-0.40, 0.66), hand_r=(0.40, 0.66), look=0.8,
               squash=0.98 + chew)
        k = seg(u, 0.08, 0.62, "io")
        cake_x = lerp(620, 386, k)
        cake_y = lerp(600, 1108 - 0.68 * 478, k) + math.sin(t * 2.8) * 10 * (1 - k)
        if u < 0.78:
            st.cake(cake_x, cake_y, int(112 * (1 - 0.45 * seg(u, 0.62, 0.78))))
        if u > 0.62:
            st.hearts(330, 600, t, n=5, rad=96)
            st.notes(470, 640, t, n=3, col=(255, 150, 70))
        st.bubble(320, 500, "BÁNH BAY TỚI MIỆNG!", t, col=(255, 226, 200),
                  tail=(0, 76), fsize=38, pop=seg(u, 0.4, 0.65, "back"))
        cam = (360, 716, lerp(1.0, 1.07, u))

    elif n == 16:
        # Tu ha mieng don banh troi, Na vot gom vao hop
        st.hole(WIN[0] + 30, 576, r=92, t=t, window=True, earth_k=1.0)
        bap_at(604, 1102, 364, expr="tit", hand_l=(-0.40, 0.78),
               hand_r=(0.38, 0.66), look=-0.7)
        na_at(140, 1108, 424, expr="tit", hand_l=(-0.38, 0.84),
              hand_r=(0.42, 0.90), look=0.8)
        st.cake_box(196, 966, 168)
        gather = seg(u, 0.1, 0.9, "io")
        spots = [(lerp(x, 196, gather), lerp(y, 920, gather))
                 for (x, y) in [(120, 560), (620, 760), (300, 520)]]
        st.floating_cakes(t, spots, scale=0.82)
        tu_at(392, 1108, 460, expr="ngac", hand_l=(-0.42, 0.78),
              hand_r=(0.42, 0.78), look=0.55)
        k = seg(u, 0.12, 0.72, "io")
        cake_x = lerp(640, 440, k)
        cake_y = lerp(700, 1108 - 0.68 * 460, k) + math.sin(t * 3) * 10 * (1 - k)
        if u < 0.88:
            st.cake(cake_x, cake_y, int(104 * (1 - 0.5 * seg(u, 0.72, 0.88))))
        if u > 0.72:
            st.hearts(392, 610, t, n=5, rad=92)
        st.bubble(330, 500, "KHỎI CẦN TAY LUÔN!", t, col=(255, 226, 110),
                  tail=(30, 74), fsize=38, pop=seg(u, 0.3, 0.55, "back"))
        cam = (362, 716, lerp(1.05, 1.0, u))

    elif n == 17:
        # Doan xe lan banh tren be mat trang, vet banh tren bui
        go = seg(u, 0.02, 1.0, "io")
        # vet banh dut doan sau xe
        for i in range(16):
            x = 60 + i * 40 + (go * 60 % 40)
            for dy in (0, 26):
                d.rounded_rectangle([D(x), D(1128 + dy), D(x + 22), D(1140 + dy)],
                                    radius=D(6), fill=(110, 116, 136, 190))
        bob = abs(math.sin(t * 7.5)) * 9    # nhay cham kieu trang
        st.rider("bap", lerp(138, 196, go), 1106, 214, expr="tit",
                 wheel=wheel * 0.55, bob=-bob * 0.8)
        st.rider("na", lerp(348, 414, go), 1136, 246, expr="tit",
                 wheel=wheel * 0.55, bob=-bob)
        st.rider("tu", lerp(540, 592, go), 1100, 272, expr="cuoi",
                 wheel=wheel * 0.55, bob=-bob * 1.1,
                 hand_up=wave_hand((0.40, 0.94)))
        dust(d, t, n=10, y0=1020, y1=1160)
        st.sparkles(596, 620, t, n=6, rad=90)
        st.bubble(360, 500, "LỖ THÀNH CỬA SỔ, ĐI TIẾP!", t, col=(255, 226, 110),
                  tail=(120, 76), fsize=36, pop=seg(u, 0.12, 0.38, "back"))
        cam = (364, 720, lerp(1.05, 1.0, u))

    else:  # 18 ket tap
        # Chu tram vay tay tien, doan xe nho dan phia xa, sao lap lanh
        keep_at(196, 1108, 452, expr="tit", hand_l=(-0.34, 0.56),
                hand_r=wave_hand((0.42, 0.96)), look=0.85)
        go = seg(u, 0.02, 1.0, "io")
        sc_ = lerp(1.0, 0.80, go)  # nho hon nua thi xe tren mu vo radius
        bob = abs(math.sin(t * 7.5)) * 7
        st.rider("na", lerp(430, 560, go), lerp(1086, 1010, go), int(212 * sc_ / 8) * 8,
                 expr="tit", wheel=wheel * 0.55, bob=-bob)
        st.rider("tu", lerp(566, 656, go), lerp(1064, 992, go), int(236 * sc_ / 8) * 8,
                 expr="tit", wheel=wheel * 0.55, bob=-bob,
                 hand_up=wave_hand((0.40, 0.94)))
        st.rider("bap", lerp(322, 452, go), lerp(1108, 1032, go), int(196 * sc_ / 8) * 8,
                 expr="cuoi", wheel=wheel * 0.55, bob=-bob * 0.8)
        st.hearts(430, 560, t, n=6, rad=104)
        st.notes(360, 640, t, n=3, col=(160, 235, 220))
        st.sparkles(560, 420, t, n=8, rad=130)
        cam = (362, 720, lerp(1.0, 1.05, u))

    img = apply_camera(st.img, cam)
    img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def draw_overlays(img, t, sc):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE31 • Vá lốp trên Mặt Trăng — bản chờ giọng TTS"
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
    if t > DUR - 3.6:
        k = clamp((t - (DUR - 3.6)) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE31"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Lỗ thủng thành cửa sổ ngắm sao!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- am thanh
SR = 48000
ASSETS = {
    "nhac": "assets/nhac/NHAC-031_nhac-nen-vui-nhon-mo-man-tram-mat-trang-xe31.wav",
    "sfx121": "assets/sfx/SFX-121_sfx-tieng-mo-man-chuyen-la-lo-thung-boc-nhu-mieng-dan-xe31.wav",
    "sfx122": "assets/sfx/SFX-122_sfx-tieng-luat-kich-hoat-lo-thung-boc-nhu-mieng-dan-xe31.wav",
    "sfx123": "assets/sfx/SFX-123_sfx-tieng-rac-roi-leo-thang-lo-thung-boc-nhu-mieng-dan-xe31.wav",
    "sfx124": "assets/sfx/SFX-124_sfx-tieng-chot-hai-lo-thung-boc-nhu-mieng-dan-xe31.wav",
}


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(31)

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

    def noise(dur, gain=0.25, lp=40, decay=None, attack=0.02):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if lp > 1:
            sig = _movavg(sig, lp) * math.sqrt(lp)
        return sig * env(length, attack, decay) * gain

    def pop(t0, gain=0.34, f0=520):
        """Tieng 'poc' boc mieng dan."""
        add(tone(f0, f0 * 0.32, 0.16, gain, "sine", decay=0.045), t0)
        add(noise(0.06, gain * 0.5, lp=6, decay=0.02, attack=0.002), t0)

    def boing(t0, gain=0.26, up=True):
        add(tone(170, 560, 0.36, gain, "sine", decay=0.17) if up
            else tone(450, 135, 0.32, gain, "sine", decay=0.14), t0)

    def thump(t0, gain=0.34, freq=80):
        add(tone(freq, freq * 0.55, 0.17, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.3, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.14, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.14, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.36, gain, "pluck", decay=0.2), t0 + i * gap)

    def whoosh(t0, dur=1.1, gain=0.16):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        csum = np.concatenate([[0.0], np.cumsum(sig)])
        ks = np.maximum(1, np.linspace(90, 8, length).astype(int))
        idx = np.arange(length)
        lo = np.maximum(0, idx - ks)
        sig = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * np.sqrt(ks)
        swell = np.sin(np.pi * np.arange(length) / length)
        add(sig * swell * gain, t0)

    def clink(t0, gain=0.16):
        for i, f in enumerate((2637, 3520, 2093)):
            add(tone(f, f * 0.99, 0.28, gain * (1 - i * 0.22), "sine", decay=0.09),
                t0 + i * 0.07)

    def crunch(t0, gain=0.22, count=3):
        for i in range(count):
            add(noise(0.09, gain, lp=3, decay=0.035, attack=0.003), t0 + i * 0.24)

    def scratch(t0, dur=1.6, gain=0.09):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = _movavg(rng.standard_normal(length), 4)
        sig *= 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 2.6 * tt))
        add(sig * env(length, 0.05) * gain, t0)

    def engine(t0, dur, f0, f1, gain=0.22):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += _movavg(rng.standard_normal(length), 24) * 0.28
        add(sig * env(length, 0.05) * gain, t0)

    def honk(t0, gain=0.2, count=1):
        for i in range(count):
            add(tone(880, 860, 0.16, gain, "square"), t0 + i * 0.24)
            add(tone(1100, 1080, 0.16, gain * 0.5, "square"), t0 + i * 0.24)

    # ---------- nhac nen NHAC-031 (lap crossfade 2s)
    music = _read_wav(ASSETS["nhac"])
    xf = int(2.0 * SR)
    looped = np.zeros((n, 2))
    pos, first = 0, True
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
        pos += take
        if take < len(segm):
            break
        pos -= xf
        first = False
        if pos >= n:
            break
    tt_all = np.arange(n) / SR
    duck = np.ones(n)
    for (a, b, g) in [(30, 39, 0.62), (58, 68, 0.7)]:   # cang cham / nay y tuong
        duck[(tt_all >= a) & (tt_all < b)] = g
    duck = _movavg(duck, int(0.7 * SR))
    looped *= (0.34 * duck)[:, None]
    mix += looped
    add(_read_wav(ASSETS["sfx121"]), 0.3, 0.55)      # mo man chuyen la
    add(_read_wav(ASSETS["sfx122"]), 3.2, 0.55)      # luat kich hoat
    add(_read_wav(ASSETS["sfx123"]), 38.8, 0.55)     # rac roi leo thang
    add(_read_wav(ASSETS["sfx123"]), 19.7, 0.4)
    add(_read_wav(ASSETS["sfx124"]), 152.7, 0.6)     # chot hai ket tap
    add(_read_wav(ASSETS["sfx122"]), 67.7, 0.42)     # dan cua so

    # ---------- tieng nen tram trang: hum dien + gio lang
    hum = np.sin(2 * np.pi * 96 * tt_all) * 0.012 + np.sin(2 * np.pi * 192 * tt_all) * 0.006
    add(hum, 0.0)
    air = _movavg(rng.standard_normal(n), 120) * math.sqrt(120)
    add(air * (0.5 + 0.5 * np.sin(2 * np.pi * tt_all / 13.0)) * 0.035, 0.0)

    # ---------- SFX theo canh
    pop(0.7, 0.4, 620); whoosh(0.8, 1.3, 0.18); pop(2.2, 0.36, 480)     # 1 boc khoi lop
    ting(2.5, 0.12, 1760)
    boing(6.0, 0.18, up=False); pop(9.6, 0.28, 440)                    # 2 truot vanh mu
    pop(14.6, 0.38, 560); boing(15.0, 0.24); pop(17.4, 0.34, 500)      # 3 nhay sang ao
    pop(22.4, 0.36, 540)                                               # 4 sang tui quan
    for i in range(6):
        clink(24.2 + i * 0.85, 0.15)
    whoosh(30.4, 7.5, 0.10); ting(34.0, 0.10, 1318)                    # 5 lo troi cham
    ting(37.2, 0.10, 1175)
    boing(40.2, 0.28); thump(43.8, 0.4, 72); pop(44.1, 0.3, 600)       # 6 va hop banh
    for i in range(8):
        clink(44.4 + i * 0.55, 0.11)
    crunch(52.2, 0.24, 4); arp(55.0, [659, 784, 988], 0.16, 0.1)       # 7 can banh
    arp(61.5, [523, 659, 784, 1046], 0.18, 0.13); ting(65.5, 0.12, 2093)  # 8 nay y
    pop(72.6, 0.42, 460); thump(72.7, 0.3, 66)                         # 9 dan cua so
    arp(73.4, [659, 784, 988, 1318], 0.16, 0.12)
    crunch(81.5, 0.2, 3); arp(84.0, [784, 988, 1175], 0.18, 0.1)       # 10 an ngam sao
    scratch(88.6, 6.5, 0.085); ting(95.6, 0.11, 1568)                  # 11 ghi hoa don
    honk(101.8, 0.22, count=1); boing(103.4, 0.16, up=False)           # 12 bip xe tren mu
    clink(108.6, 0.18); clink(110.2, 0.15)                             # 13 tra tien
    thump(112.6, 0.44, 58); pop(112.7, 0.26, 380)                      # dong dau cop
    whoosh(117.0, 6.0, 0.13); ting(122.8, 0.12, 1760)                  # 14 banh vong
    whoosh(126.4, 4.2, 0.12); crunch(131.2, 0.26, 4)                   # 15 banh vao mieng
    arp(133.0, [784, 988, 1175], 0.15, 0.1)
    whoosh(136.2, 4.6, 0.12); crunch(141.0, 0.24, 3)                   # 16 Tu don banh
    for i in range(4):
        clink(138.0 + i * 1.1, 0.09)
    engine(143.4, 8.6, 54, 92, 0.24); honk(146.2, 0.18, count=2)       # 17 lan banh
    engine(153.4, 6.2, 62, 84, 0.18); honk(155.4, 0.16, count=2)       # 18 ket
    arp(156.4, [659, 784, 988, 784], 0.16, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.8, 0.12, "pluck", decay=1.2), 157.8)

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


# ---------------------------------------------------------------- SRT / SEO / thumb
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


def write_seo(path):
    seo = json.load(open(os.path.join(ROOT, "seo", "XE31.json"), encoding="utf-8"))
    seo["chapters"] = [{"time": f"{int(sc['start']) // 60}:{int(sc['start']) % 60:02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE31.mp4", "srt": "XE31.srt", "thumbnail": "XE31.jpg",
                    "seo_json": "XE31-seo.json", "qa": "QA.md",
                    "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE31.json",
                    "engine": "engine/render_xe31.py"}
    seo["note"] = ("SEO JSON từ seo/XE31.json, chapters đủ 18 cảnh; không bịa số "
                   "liệu tìm kiếm/CTR; khai báo made-for-kids/AI vẫn null chờ Tu")
    seo["voice_status"] = ("HOLD — chờ TTS tiếng Việt mux sau theo SRT (18 câu, "
                           "start+0,25s); bản này nhạc NHAC-031 + SFX-121..124 + "
                           "synth, phụ đề đốt; chưa có giọng thoại")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(seo, f, ensure_ascii=False, indent=2)
    return path


def make_thumbnail(path):
    st = MoonStage(bg_base("station"))
    d = st.d
    stars(d, 3.0, ymax=330)
    st.hole(512, 720, r=128, t=3.0, window=True, earth_k=1.0)
    st.sign_board(512, 890, "PHÒNG CỬA SỔ", fsize=30)
    st.keeper(632, 1158, 372, expr="tit", hand_l=(-0.34, 0.56),
              hand_r=(0.40, 0.92), blink_=0.0, look=-0.7)
    st.person("na", 452, 1162, 392, expr="ngac", hand_l=(-0.42, 0.80),
              hand_r=(0.36, 0.70), look=-0.6)
    st.tu(178, 1172, 486, expr="ngac", hand_l=(-0.34, 0.48),
          hand_r=(0.44, 0.74), look=0.85, blink=0.0, scarf=0.4)
    st.hole(148, 628, r=48, t=3.0, peel=0.7)     # lo thung dinh tren mu Tu
    st.person("bap", 330, 1178, 348, expr="cuoi", hand_l=(-0.36, 0.60),
              hand_r=(0.36, 0.60), look=0.6)
    st.cake_box(330, 1010, 168)
    st.floating_cakes(3.0, [(620, 980)], scale=0.85)
    st.sparkles(512, 720, 1.3, n=8, rad=168)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 100)
    for i, (txt, col) in enumerate((("VÁ LỐP", (255, 214, 64)),
                                    ("TRÊN MẶT", (255, 255, 255)),
                                    ("TRĂNG!", (140, 235, 220)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE31", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Lỗ thủng bóc như miếng dán!"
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
    elif what == "seo":
        print(write_seo(sys.argv[2]))
