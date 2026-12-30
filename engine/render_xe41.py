"""Render tron tap XE41 "Leu mot nguoi chua ca doan" (164s, 18 canh, kich-ban/XE41.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE31).
Tu/Na/Bap/Le tan trong cop/12 khach cam trai: leu mot nguoi noi cop xe rong
thanh hanh lang khach san 3 tang, lac trong hanh lang, bam chia khoa tim xe
tieng bip dan ca doan ve cua cop, tra the phong, buffet lua trai.
Camera zoom/pan that, phu de dot + SRT. Am thanh: NHAC-041 + NCH-021 +
SFX-161..164 san co + synth cop/bip tim xe/chuong le tan/buoc chan/lua trai.
GIONG THOAI: HOLD cho TTS tieng Viet (khong beep/formant gia thoai; mux sau
theo SRT, khong render lai hinh).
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

# Le tan trong cop: ao vest do ruou, quan den, toc chom nho (no + the ten ve de len)
chars.DESIGNS["letan"] = dict(top=(158, 42, 66, 255), top_sh=(122, 30, 50, 255),
                              pants=(44, 42, 56, 255), shoe=(30, 28, 38, 255),
                              hair="tuft_small", chubby=0.98,
                              skin=(255, 206, 170, 255))
# 12 khach cam trai: mau ao/quan/toc khac nhau de dem du 12 nguoi
_GUEST_TOPS = [(64, 184, 110), (66, 140, 230), (240, 110, 150), (255, 170, 40),
               (140, 100, 220), (40, 190, 190), (235, 90, 80), (110, 200, 90),
               (90, 120, 240), (250, 130, 60), (200, 90, 200), (70, 170, 150)]
_GUEST_PANTS = [(52, 64, 96), (90, 70, 50), (60, 90, 120), (70, 110, 70),
                (80, 60, 100), (50, 80, 90), (96, 60, 60), (60, 100, 80),
                (70, 70, 110), (100, 80, 55), (90, 55, 90), (55, 95, 85)]
_GUEST_HAIR = ["tuft_big", "ponytail", "tuft_small", "ponytail", "tuft_big",
               "grey", "ponytail", "tuft_small", "tuft_big", "ponytail",
               "tuft_small", "grey"]
for _i in range(12):
    _top = _GUEST_TOPS[_i]
    chars.DESIGNS[f"g{_i}"] = dict(
        top=_top + (255,),
        top_sh=tuple(int(c * 0.78) for c in _top) + (255,),
        pants=_GUEST_PANTS[_i] + (255,), shoe=(245, 245, 245, 255),
        hair=_GUEST_HAIR[_i], chubby=0.94 + (_i % 4) * 0.07,
        skin=(255, 201 - (_i % 3) * 14, 163 - (_i % 3) * 12, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE41.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Lễ tân trong cốp": (255, 140, 160),
                 "Khách cắm trại": (130, 230, 170)}

# vi tri 12 khach quanh bai trai (hang sau nho, hang truoc lon)
GUEST_SPOTS = [(86, 1006), (176, 992), (266, 1006), (356, 992), (446, 1006),
               (536, 992), (626, 1006),
               (120, 1128), (228, 1144), (336, 1128), (444, 1144), (552, 1128)]


# ---------------------------------------------------------------- nen bai trai
def _pine(d, x, gy, h, col, col2):
    d.rectangle([D(x - h * 0.035), D(gy - h * 0.22), D(x + h * 0.035), D(gy)],
                fill=(110, 74, 48, 255))
    for i in range(3):
        wdt = h * (0.42 - i * 0.10)
        yb = gy - h * (0.16 + i * 0.26)
        yt = gy - h * (0.52 + i * 0.26)
        d.polygon([(D(x - wdt / 2), D(yb)), (D(x), D(yt)), (D(x + wdt / 2), D(yb))],
                  fill=(col if i % 2 == 0 else col2) + (255,),
                  outline=OUTLINE, width=max(1, int(2.6 * S)))


def _base_camp(dusk=False):
    img = Image.new("RGB", (W, H), (140, 210, 250))
    d = ImageDraw.Draw(img, "RGBA")
    top = (62, 52, 116) if dusk else (96, 184, 246)
    bot = (250, 150, 92) if dusk else (196, 238, 252)
    for i in range(36):
        tt = i / 35
        c = tuple(int(a + (b - a) * tt) for a, b in zip(top, bot))
        d.rectangle([0, D(760 * tt), W, D(760 * (tt + 1 / 36)) + 2], fill=c)
    # mat troi (thap khi chieu)
    sx, sy, sr = (566, 612, 74) if dusk else (608, 150, 58)
    for rr, al in [(sr + 34, 46), (sr + 16, 70)]:
        d.ellipse([D(sx - rr), D(sy - rr), D(sx + rr), D(sy + rr)],
                  fill=(255, 190, 90, al))
    d.ellipse([D(sx - sr), D(sy - sr), D(sx + sr), D(sy + sr)],
              fill=(255, 214, 92, 255), outline=OUTLINE, width=max(2, int(4 * S)))
    if dusk:  # sao som + trang
        for i in range(46):
            x, y = (i * 167 + 31) % 720, (i * 89 + 17) % 330
            r = 1.6 + (i % 3)
            d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                      fill=(255, 255, 255, 170))
        d.ellipse([D(72), D(84), D(146), D(158)], fill=(250, 246, 220, 255),
                  outline=OUTLINE, width=max(2, int(3.4 * S)))
        d.ellipse([D(96), D(70), D(168), D(150)],
                  fill=(62, 52, 116, 255))
    else:  # may trang
        for (x, y, sc) in [(150, 150, 1.0), (420, 104, 0.8), (262, 252, 0.66)]:
            for (dx, dy, r) in [(-52, 8, 34), (0, -12, 46), (54, 8, 36), (0, 14, 40)]:
                d.ellipse([D(x + (dx - r) * sc), D(y + (dy - r * 0.62) * sc),
                           D(x + (dx + r) * sc), D(y + (dy + r * 0.62) * sc)],
                          fill=(255, 255, 255, 238))
    # nui xa + rung thong 2 lop
    d.polygon([(D(-30), D(760)), (D(190), D(520)), (D(410), D(760))],
              fill=((96, 86, 140) if dusk else (116, 172, 196)) + (255,))
    d.polygon([(D(330), D(760)), (D(560), D(548)), (D(770), D(760))],
              fill=((84, 76, 130) if dusk else (100, 158, 186)) + (255,))
    for (x, h) in [(36, 300), (128, 356), (236, 292), (470, 330), (580, 286),
                   (676, 348)]:
        _pine(d, x, 796, h, (44, 96, 78) if dusk else (52, 140, 96),
              (36, 82, 66) if dusk else (42, 122, 82))
    # co bai trai
    gtop = (66, 128, 74) if dusk else (104, 196, 104)
    gbot = (40, 92, 54) if dusk else (70, 160, 82)
    for i in range(24):
        tt = i / 23
        c = tuple(int(a + (b - a) * tt) for a, b in zip(gtop, gbot))
        d.rectangle([0, D(760 + 520 * tt), W, D(760 + 520 * (tt + 1 / 24)) + 2],
                    fill=c)
    d.rectangle([0, D(756), W, D(766)], fill=(150, 220, 140, 255))
    # duong dat giua bai + co nho + hoa
    d.ellipse([D(40), D(1010), D(700), D(1246)],
              fill=((150, 116, 82) if dusk else (196, 164, 116)) + (255,))
    d.ellipse([D(96), D(1046), D(644), D(1216)],
              fill=((168, 132, 94) if dusk else (212, 182, 132)) + (255,))
    for i in range(60):
        x = (i * 113 + 27) % 720
        y = 800 + (i * 71) % 440
        d.line([(D(x), D(y)), (D(x - 4), D(y - 15))],
               fill=(46, 128, 66, 220), width=max(1, int(2.6 * S)))
        d.line([(D(x), D(y)), (D(x + 5), D(y - 12))],
               fill=(60, 150, 78, 220), width=max(1, int(2.6 * S)))
        if i % 6 == 0:
            col = [(255, 150, 190), (255, 230, 120), (255, 255, 255)][i % 3]
            d.ellipse([D(x - 6), D(y - 24), D(x + 6), D(y - 12)],
                      fill=col + (255,), outline=OUTLINE,
                      width=max(1, int(1.8 * S)))
    for (x, h) in [(-8, 240), (722, 258)]:  # thong tien canh 2 ben
        _pine(d, x, 1030, h, (38, 104, 70), (30, 88, 58))
    # bien bai trai
    d.line([(D(86), D(900)), (D(86), D(790))], fill=(120, 82, 52, 255),
           width=max(2, int(10 * S)))
    d.rounded_rectangle([D(16), D(716), D(196), D(792)], radius=D(16),
                        fill=(13, 148, 138, 255), outline=OUTLINE,
                        width=max(2, int(4 * S)))
    f = ImageFont.truetype(FONT_B, int(33 * S))
    d.text((D(106), D(754)), "BÃI TRẠI", font=f, fill=(255, 255, 255, 255),
           anchor="mm")
    return img.convert("RGBA")


# ---------------------------------------------------------------- nen khach san 3 tang
FLOOR_Y = [470, 712, 954]          # san ban cong tang 3 / 2 / 1 (tren -> duoi)
DOOR_X = [104, 252, 400, 548]


def _base_hotel():
    img = Image.new("RGB", (W, H), (250, 238, 214))
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(36):  # tuong kem am
        tt = i / 35
        c = tuple(int(a + (b - a) * tt) for a, b in
                  zip((252, 242, 220), (238, 214, 178)))
        d.rectangle([0, D(1030 * tt), W, D(1030 * (tt + 1 / 36)) + 2], fill=c)
    # tran + den chum ve dong o frame; dai trang tri tren cung
    d.rectangle([0, 0, W, D(96)], fill=(122, 42, 66, 255))
    d.rectangle([0, D(96), W, D(110)], fill=(255, 214, 64, 255))
    f = ImageFont.truetype(FONT_B, int(40 * S))
    d.text((D(360), D(50)), "KHÁCH SẠN TRONG CỐP", font=f,
           fill=(255, 240, 205, 255), anchor="mm")
    # 3 tang: cua phong + ban cong + lan can + bien tang
    for fi, fy in enumerate(FLOOR_Y):
        tang = 3 - fi
        for dx in DOOR_X:
            d.rounded_rectangle([D(dx - 52), D(fy - 196), D(dx + 52), D(fy)],
                                radius=D(14), fill=(146, 92, 58, 255),
                                outline=OUTLINE, width=max(2, int(4 * S)))
            d.rounded_rectangle([D(dx - 38), D(fy - 182), D(dx + 38), D(fy - 96)],
                                radius=D(10), fill=(168, 112, 72, 255),
                                outline=(110, 66, 40, 255),
                                width=max(1, int(3 * S)))
            d.rounded_rectangle([D(dx - 38), D(fy - 82), D(dx + 38), D(fy - 14)],
                                radius=D(10), fill=(168, 112, 72, 255),
                                outline=(110, 66, 40, 255),
                                width=max(1, int(3 * S)))
            d.ellipse([D(dx + 30), D(fy - 104), D(dx + 46), D(fy - 88)],
                      fill=(255, 214, 64, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
            fd = ImageFont.truetype(FONT_B, int(27 * S))
            d.rounded_rectangle([D(dx - 30), D(fy - 232), D(dx + 30), D(fy - 202)],
                                radius=D(8), fill=(13, 148, 138, 255),
                                outline=OUTLINE, width=max(1, int(2.6 * S)))
            d.text((D(dx), D(fy - 216)), f"{tang}0{DOOR_X.index(dx) + 1}",
                   font=fd, fill=(255, 255, 255, 255), anchor="mm")
            # den tuong canh cua
            d.ellipse([D(dx + 60), D(fy - 176), D(dx + 84), D(fy - 152)],
                      fill=(255, 240, 190, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
        # san ban cong + lan can vang
        d.rectangle([0, D(fy), W, D(fy + 20)], fill=(196, 158, 112, 255))
        d.rectangle([0, D(fy + 20), W, D(fy + 30)], fill=(150, 112, 76, 255))
        d.line([(0, D(fy - 58)), (W, D(fy - 58))], fill=(212, 164, 60, 255),
               width=max(2, int(8 * S)))
        for x in range(18, 721, 42):
            d.line([(D(x), D(fy - 58)), (D(x), D(fy))],
                   fill=(212, 164, 60, 255), width=max(1, int(5 * S)))
        # bien tang ben trai
        fb = ImageFont.truetype(FONT_B, int(30 * S))
        d.rounded_rectangle([D(8), D(fy - 196), D(46), D(fy - 96)], radius=D(12),
                            fill=(232, 64, 64, 255), outline=OUTLINE,
                            width=max(2, int(3.4 * S)))
        d.text((D(27), D(fy - 146)), f"T{tang}", font=fb,
               fill=(255, 255, 255, 255), anchor="mm")
    # cau thang noi tang ben phai (zigzag)
    for (x0, y0, x1, y1) in [(622, 954, 690, 712), (622, 712, 690, 470)]:
        steps = 7
        for i in range(steps):
            sx = lerp(x0, x1, i / steps)
            sy = lerp(y0, y1, i / steps)
            d.rounded_rectangle([D(sx - 8), D(sy - 12), D(sx + 42), D(sy)],
                                radius=D(5), fill=(170, 120, 80, 255),
                                outline=OUTLINE, width=max(1, int(2.6 * S)))
        d.line([(D(x0 + 6), D(y0 - 78)), (D(x1 + 30), D(y1 - 78))],
               fill=(212, 164, 60, 255), width=max(2, int(7 * S)))
    # tham do sanh + san
    for i in range(18):
        tt = i / 17
        c = tuple(int(a + (b - a) * tt) for a, b in
                  zip((214, 182, 140), (178, 142, 102)))
        d.rectangle([0, D(984 + 296 * tt), W, D(984 + 296 * (tt + 1 / 18)) + 2],
                    fill=c)
    d.polygon([(D(250), D(984)), (D(470), D(984)), (D(590), D(1280)),
               (D(130), D(1280))], fill=(178, 44, 62, 255))
    d.polygon([(D(282), D(984)), (D(438), D(984)), (D(532), D(1280)),
               (D(188), D(1280))], fill=(198, 58, 78, 255))
    for yy in range(1010, 1270, 52):
        wdt = 60 + (yy - 984) * 0.36
        d.line([(D(360 - wdt), D(yy)), (D(360 + wdt), D(yy))],
               fill=(255, 214, 64, 200), width=max(1, int(4 * S)))
    return img.convert("RGBA")


_BG = {}


def bg_base(mode):
    if mode not in _BG:
        _BG[mode] = (_base_camp(dusk=(mode == "dusk")) if mode in ("camp", "dusk")
                     else _base_hotel())
    return _BG[mode]


# ---------------------------------------------------------------- Stage mo rong
class CampStage(Stage):
    def tent(self, cx, gy, wdt=230, hgt=190, open_k=0.6, t=0.0, glow=0.0,
             label=True):
        """Leu mot nguoi be xiu: mai cam/xanh, cua mo he, sang vang ben trong."""
        d = self.d
        sway = math.sin(t * 2.2) * 4
        self.shadow(cx, gy, wdt * 1.05)
        apex = (cx + sway, gy - hgt)
        d.polygon([(D(cx - wdt / 2), D(gy)), (D(apex[0]), D(apex[1])),
                   (D(cx + wdt / 2), D(gy))], fill=(255, 138, 42, 255),
                  outline=OUTLINE, width=max(2, int(4.4 * S)))
        d.polygon([(D(cx - wdt / 2), D(gy)), (D(apex[0]), D(apex[1])),
                   (D(cx - wdt * 0.08), D(gy))], fill=(232, 108, 22, 255))
        d.line([(D(apex[0]), D(apex[1])), (D(cx + wdt * 0.30), D(gy))],
               fill=(255, 214, 64, 255), width=max(1, int(4 * S)))
        # cua leu: tam giac toi + mep lat theo open_k + anh sang
        dw, dh = wdt * 0.34, hgt * 0.72
        if glow > 0:
            for rr, al in [(dw * 1.5, 40), (dw * 1.15, 64)]:
                d.ellipse([D(cx - rr), D(gy - dh - rr * 0.5),
                           D(cx + rr), D(gy + rr * 0.28)],
                          fill=(255, 214, 92, int(al * glow)))
        d.polygon([(D(cx - dw / 2), D(gy)), (D(cx), D(gy - dh)),
                   (D(cx + dw / 2), D(gy))], fill=(64, 38, 54, 255),
                  outline=OUTLINE, width=max(1, int(3.4 * S)))
        if glow > 0:
            d.polygon([(D(cx - dw * 0.34), D(gy)), (D(cx), D(gy - dh * 0.82)),
                       (D(cx + dw * 0.34), D(gy))],
                      fill=(255, 224, 140, int(235 * glow)))
        flap = open_k * dw * 0.85
        d.polygon([(D(cx - dw / 2), D(gy)), (D(cx), D(gy - dh)),
                   (D(cx - dw / 2 - flap), D(gy - dh * 0.30))],
                  fill=(13, 172, 160, 255), outline=OUTLINE,
                  width=max(1, int(3.4 * S)))
        d.polygon([(D(cx + dw / 2), D(gy)), (D(cx), D(gy - dh)),
                   (D(cx + dw / 2 + flap * 0.7), D(gy - dh * 0.34))],
                  fill=(18, 190, 176, 255), outline=OUTLINE,
                  width=max(1, int(3.4 * S)))
        # coc + day neo + co nho tren dinh
        for sgn in (-1, 1):
            d.line([(D(cx + sgn * wdt * 0.42), D(gy - hgt * 0.30)),
                    (D(cx + sgn * wdt * 0.62), D(gy))],
                   fill=(255, 255, 255, 220), width=max(1, int(3 * S)))
            d.line([(D(cx + sgn * wdt * 0.62), D(gy)),
                    (D(cx + sgn * wdt * 0.62), D(gy - 16))],
                   fill=(120, 82, 52, 255), width=max(1, int(5 * S)))
        wave = math.sin(t * 6) * 6
        d.line([(D(apex[0]), D(apex[1])), (D(apex[0]), D(apex[1] - 44))],
               fill=OUTLINE, width=max(1, int(4 * S)))
        d.polygon([(D(apex[0]), D(apex[1] - 44)),
                   (D(apex[0] + 46), D(apex[1] - 34 + wave)),
                   (D(apex[0]), D(apex[1] - 22))], fill=(232, 64, 64, 255),
                  outline=OUTLINE, width=max(1, int(2.6 * S)))
        if label:
            f = ImageFont.truetype(FONT_B, int(25 * S))
            d.rounded_rectangle([D(cx - 86), D(gy + 8), D(cx + 86), D(gy + 50)],
                                radius=D(14), fill=(20, 26, 40, 215),
                                outline=(255, 214, 64, 255),
                                width=max(1, int(3 * S)))
            d.text((D(cx), D(gy + 30)), "LỀU 1 NGƯỜI", font=f,
                   fill=(255, 240, 205, 255), anchor="mm")
        return (cx, gy - dh * 0.5)

    def trunk_back(self, cx, cy, wdt=196, hgt=150, lid_k=1.0, glow=1.0):
        """Cop xe sau yen: than sau + nap mo bat len (lid_k 1=mo toang, 0=dong).
        Ve truoc nguoi chui ra; trunk_front ve de len phan duoi."""
        d = self.d
        if glow > 0:
            for rr, al in [(wdt * 0.78, 36), (wdt * 0.58, 58)]:
                d.ellipse([D(cx - rr), D(cy - hgt * 0.7 - rr * 0.4),
                           D(cx + rr), D(cy + rr * 0.34)],
                          fill=(255, 224, 140, int(al * glow)))
        # nap cop bat mo ve sau (xoay quanh mep trai)
        ang = -2.25 * clamp(lid_k)          # rad, mo nguoc len trai
        hx, hy = cx - wdt / 2, cy - hgt / 2
        lx = hx + math.cos(ang) * wdt * 0.96
        ly = hy + math.sin(ang) * wdt * 0.96
        px, py = -math.sin(ang), math.cos(ang)
        thick = 30
        d.polygon([(D(hx), D(hy)), (D(lx), D(ly)),
                   (D(lx + px * thick), D(ly + py * thick)),
                   (D(hx + px * thick), D(hy + py * thick))],
                  fill=(255, 205, 66, 255), outline=OUTLINE,
                  width=max(2, int(4.4 * S)))
        d.line([(D(hx + px * thick * 0.5), D(hy + py * thick * 0.5)),
                (D(lx + px * thick * 0.5), D(ly + py * thick * 0.5))],
               fill=(255, 240, 205, 255), width=max(1, int(6 * S)))
        # long cop toi + anh sang hanh lang
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                             D(cx + wdt / 2), D(cy + hgt / 2)], radius=D(30),
                            fill=(58, 40, 66, 255), outline=OUTLINE,
                            width=max(2, int(4.6 * S)))
        if glow > 0:
            d.rounded_rectangle([D(cx - wdt / 2 + 16), D(cy - hgt / 2 + 14),
                                 D(cx + wdt / 2 - 16), D(cy + hgt * 0.10)],
                                radius=D(22),
                                fill=(255, 226, 150, int(240 * glow)))
            # bong den chum ti hon trong cop
            d.line([(D(cx), D(cy - hgt / 2 + 16)), (D(cx), D(cy - hgt * 0.30))],
                   fill=(150, 104, 40, 255), width=max(1, int(4 * S)))
            for dx in (-34, 0, 34):
                d.ellipse([D(cx + dx - 11), D(cy - hgt * 0.32),
                           D(cx + dx + 11), D(cy - hgt * 0.32 + 22)],
                          fill=(255, 246, 200, 255), outline=OUTLINE,
                          width=max(1, int(2.2 * S)))

    def trunk_front(self, cx, cy, wdt=196, hgt=150):
        d = self.d
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt * 0.02),
                             D(cx + wdt / 2), D(cy + hgt / 2)], radius=D(28),
                            fill=(255, 205, 66, 255), outline=OUTLINE,
                            width=max(2, int(4.6 * S)))
        d.rounded_rectangle([D(cx - wdt / 2 + 18), D(cy + hgt * 0.10),
                             D(cx + wdt / 2 - 18), D(cy + hgt * 0.40)],
                            radius=D(18), fill=(255, 240, 205, 255))
        d.ellipse([D(cx - 30), D(cy + hgt * 0.16), D(cx + 30),
                   D(cy + hgt * 0.16 + 34)], fill=(232, 64, 64, 255),
                  outline=OUTLINE, width=max(1, int(3 * S)))
        d.line([(D(cx - wdt / 2 + 10), D(cy + hgt * 0.02)),
                (D(cx + wdt / 2 - 10), D(cy + hgt * 0.02))],
               fill=(13, 172, 160, 255), width=max(1, int(6 * S)))

    def connector(self, p0, p1, t=0.0, k=1.0):
        """Ong noi sang giua cop va leu: duong cong net dut chay."""
        d = self.d
        pts = []
        for i in range(25):
            u = i / 24
            x = lerp(p0[0], p1[0], u)
            y = lerp(p0[1], p1[1], u) - math.sin(math.pi * u) * 66 * k
            pts.append((D(x), D(y)))
        d.line(pts, fill=(13, 148, 138, 200), width=max(2, int(17 * S)),
               joint="curve")
        d.line(pts, fill=(120, 235, 220, 230), width=max(1, int(9 * S)),
               joint="curve")
        for i in range(6):  # hat sang chay doc ong
            u = (t * 0.45 + i / 6) % 1
            x = lerp(p0[0], p1[0], u)
            y = lerp(p0[1], p1[1], u) - math.sin(math.pi * u) * 66 * k
            r = 7 + 3 * math.sin(t * 8 + i)
            d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                      fill=(255, 240, 180, 255), outline=OUTLINE,
                      width=max(1, int(2 * S)))

    def mini_head(self, cx, cy, r=34, idx=0, expr="cuoi", t=0.0, bob=1.0):
        """Dau khach tho ra cua phong (mat + toc theo idx)."""
        d = self.d
        cy = cy + math.sin(t * 3.4 + idx * 1.7) * 4 * bob
        skin = (255, 201 - (idx % 3) * 14, 163 - (idx % 3) * 12)
        hair = _GUEST_HAIR[idx % 12]
        if hair == "ponytail":
            d.ellipse([D(cx - r * 1.02), D(cy - r * 0.2), D(cx - r * 0.45),
                       D(cy + r * 1.25)], fill=(28, 30, 40, 255))
        d.ellipse([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                  fill=skin + (255,), outline=OUTLINE,
                  width=max(1, int(3.2 * S)))
        if hair == "grey":
            d.pieslice([D(cx - r), D(cy - r * 1.05), D(cx + r), D(cy + r * 0.3)],
                       start=180, end=360, fill=(160, 162, 174, 255))
        elif hair == "ponytail":
            d.pieslice([D(cx - r), D(cy - r * 1.05), D(cx + r), D(cy + r * 0.35)],
                       start=180, end=360, fill=(28, 30, 40, 255))
            d.ellipse([D(cx + r * 0.34), D(cy - r * 1.14), D(cx + r * 0.72),
                       D(cy - r * 0.78)], fill=(255, 110, 160, 255),
                      outline=OUTLINE, width=max(1, int(2 * S)))
        else:
            for dx in (-0.55, 0.0, 0.55):
                d.polygon([(D(cx + (dx - 0.24) * r), D(cy - r * 0.72)),
                           (D(cx + dx * r * 1.25), D(cy - r * 1.42)),
                           (D(cx + (dx + 0.24) * r), D(cy - r * 0.72))],
                          fill=(28, 30, 40, 255), outline=OUTLINE,
                          width=max(1, int(2.2 * S)))
        for sgn in (-1, 1):  # mat
            ex = cx + sgn * r * 0.36
            if expr == "tit":
                d.arc([D(ex - r * 0.17), D(cy - r * 0.22), D(ex + r * 0.17),
                       D(cy + r * 0.16)], start=200, end=340,
                      fill=OUTLINE, width=max(1, int(3.4 * S)))
            else:
                rr = r * (0.21 if expr == "ngac" else 0.17)
                d.ellipse([D(ex - rr), D(cy - rr), D(ex + rr), D(cy + rr)],
                          fill=(255, 255, 255, 255), outline=OUTLINE,
                          width=max(1, int(2 * S)))
                d.ellipse([D(ex - rr * 0.45), D(cy - rr * 0.45),
                           D(ex + rr * 0.45), D(cy + rr * 0.45)],
                          fill=(30, 32, 42, 255))
        if expr == "ngac":
            d.ellipse([D(cx - r * 0.17), D(cy + r * 0.34), D(cx + r * 0.17),
                       D(cy + r * 0.72)], fill=(140, 52, 48, 255),
                      outline=OUTLINE, width=max(1, int(2.2 * S)))
        elif expr == "lo":
            pts = [(D(cx - r * 0.3 + i * r * 0.12),
                    D(cy + r * 0.55 + (5 if i % 2 else -5))) for i in range(6)]
            d.line(pts, fill=OUTLINE, width=max(1, int(3.4 * S)))
        else:
            d.arc([D(cx - r * 0.34), D(cy + r * 0.22), D(cx + r * 0.34),
                   D(cy + r * 0.72)], start=15, end=165, fill=OUTLINE,
                  width=max(1, int(3.6 * S)))
        return (cx, cy)

    def door_heads(self, t, idxs, expr="ngac", pop_k=1.0, dy=0.0):
        """Dau khach tho o cac cua 3 tang (idxs: list chi so khach)."""
        spots = [(dx + 6, fy - 118) for fy in FLOOR_Y for dx in DOOR_X]
        for j, idx in enumerate(idxs):
            x, y = spots[j % len(spots)]
            k = clamp(pop_k * 1.6 - j * 0.05)
            if k <= 0:
                continue
            # canh cua he mo sau dau
            self.d.rounded_rectangle(
                [D(x - 46), D(y - 66 + dy), D(x + 46), D(y + 118 + dy)],
                radius=D(12), fill=(84, 52, 66, 255), outline=OUTLINE,
                width=max(1, int(3 * S)))
            self.d.rounded_rectangle(
                [D(x - 34), D(y - 54 + dy), D(x + 34), D(y + 106 + dy)],
                radius=D(10), fill=(255, 226, 150, 255))
            hy = y + dy + (1 - ease(k, "back")) * 46
            top = _GUEST_TOPS[idx % 12]
            self.d.polygon([(D(x - 40), D(y + 118 + dy)), (D(x - 26), D(hy + 30)),
                            (D(x + 26), D(hy + 30)), (D(x + 40), D(y + 118 + dy))],
                           fill=top + (255,), outline=OUTLINE,
                           width=max(1, int(3 * S)))
            self.mini_head(x, hy, 38, idx, expr=expr, t=t)

    def chandelier(self, cx, cy, t=0.0, scale=1.0):
        d = self.d
        sway = math.sin(t * 1.6) * 7 * scale
        cx = cx + sway
        d.line([(D(cx), D(cy - 150 * scale)), (D(cx), D(cy - 26 * scale))],
               fill=(150, 104, 40, 255), width=max(1, int(6 * S)))
        for rr, al in [(118, 34), (84, 52)]:
            d.ellipse([D(cx - rr * scale), D(cy - rr * 0.55 * scale),
                       D(cx + rr * scale), D(cy + rr * 0.55 * scale)],
                      fill=(255, 224, 140, al))
        for tier, (rad, yy, nb) in enumerate([(104, 26, 7), (66, -24, 5)]):
            d.arc([D(cx - rad * scale), D(cy + (yy - 44) * scale),
                   D(cx + rad * scale), D(cy + (yy + 44) * scale)],
                  start=15, end=165, fill=(212, 164, 60, 255),
                  width=max(2, int(7 * S)))
            for i in range(nb):
                a = math.pi * (0.12 + 0.76 * i / max(1, nb - 1))
                x = cx - math.cos(a) * rad * scale
                y = cy + yy * scale + math.sin(a) * 30 * scale
                fl = 1 + 0.16 * math.sin(t * 9 + i * 2.2 + tier)
                d.ellipse([D(x - 13 * scale), D(y - 20 * scale * fl),
                           D(x + 13 * scale), D(y + 8 * scale)],
                          fill=(255, 246, 200, 255), outline=OUTLINE,
                          width=max(1, int(2.4 * S)))
        d.ellipse([D(cx - 17 * scale), D(cy - 20 * scale),
                   D(cx + 17 * scale), D(cy + 30 * scale)],
                  fill=(212, 164, 60, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
        self.sparkles(cx, cy, t, n=6, rad=118 * scale)

    def receptionist(self, gx, gy, h=420, expr="cuoi", hand_l=None, hand_r=None,
                     blink_=0.0, look=0.0, leg=0.0, book=False, tray=0.0):
        """Le tan: vest do ruou + so mi trang + no vang + the ten (+ so phong/khay the)."""
        info = self.person("letan", gx, gy, h, expr=expr, hand_l=hand_l,
                           hand_r=hand_r, blink=blink_, look=look, leg=leg)
        d = self.d
        d.polygon([(D(gx - 0.085 * h), D(gy - 0.605 * h)),
                   (D(gx + 0.085 * h), D(gy - 0.605 * h)),
                   (D(gx + 0.045 * h), D(gy - 0.40 * h)),
                   (D(gx - 0.045 * h), D(gy - 0.40 * h))],
                  fill=(255, 255, 255, 255), outline=OUTLINE,
                  width=max(1, int(2.6 * S)))
        for sgn in (-1, 1):  # no vang
            d.polygon([(D(gx), D(gy - 0.585 * h)),
                       (D(gx + sgn * 0.085 * h), D(gy - 0.625 * h)),
                       (D(gx + sgn * 0.085 * h), D(gy - 0.545 * h))],
                      fill=(255, 198, 26, 255), outline=OUTLINE,
                      width=max(1, int(2.4 * S)))
        d.ellipse([D(gx - 0.022 * h), D(gy - 0.607 * h), D(gx + 0.022 * h),
                   D(gy - 0.563 * h)], fill=(232, 64, 64, 255), outline=OUTLINE,
                  width=max(1, int(2 * S)))
        # the ten + cuc ao
        d.rounded_rectangle([D(gx + 0.085 * h), D(gy - 0.545 * h),
                             D(gx + 0.175 * h), D(gy - 0.495 * h)], radius=D(5),
                            fill=(255, 240, 205, 255), outline=OUTLINE,
                            width=max(1, int(2.2 * S)))
        d.line([(D(gx + 0.10 * h), D(gy - 0.52 * h)),
                (D(gx + 0.16 * h), D(gy - 0.52 * h))],
               fill=(232, 64, 64, 255), width=max(1, int(3.4 * S)))
        if book:
            hx, hy = info["hand_l"]
            d.rounded_rectangle([D(hx - 62), D(hy - 78), D(hx + 62), D(hy + 30)],
                                radius=D(12), fill=(13, 148, 138, 255),
                                outline=OUTLINE, width=max(2, int(4 * S)))
            d.rounded_rectangle([D(hx - 50), D(hy - 66), D(hx + 50), D(hy + 18)],
                                radius=D(9), fill=(255, 250, 238, 255))
            f = ImageFont.truetype(FONT_B, int(26 * S))
            d.text((D(hx), D(hy - 44)), "SỔ PHÒNG", font=f,
                   fill=(122, 42, 66, 255), anchor="mm")
            for i in range(3):
                d.line([(D(hx - 36), D(hy - 16 + i * 18)),
                        (D(hx + 36 - i * 12), D(hy - 16 + i * 18))],
                       fill=(150, 140, 130, 255), width=max(1, int(3.6 * S)))
        if tray > 0:
            hx, hy = info["hand_r"]
            d.ellipse([D(hx - 88), D(hy - 26), D(hx + 88), D(hy + 16)],
                      fill=(212, 164, 60, 255), outline=OUTLINE,
                      width=max(2, int(4 * S)))
            d.ellipse([D(hx - 70), D(hy - 20), D(hx + 70), D(hy + 8)],
                      fill=(240, 200, 100, 255))
            for i in range(int(round(tray * 6))):  # the phong tren khay
                x = hx - 52 + i * 21
                d.rounded_rectangle([D(x), D(hy - 58), D(x + 34), D(hy - 24)],
                                    radius=D(6),
                                    fill=[(66, 190, 230), (255, 170, 60),
                                          (130, 230, 170)][i % 3] + (255,),
                                    outline=OUTLINE, width=max(1, int(2.4 * S)))
                d.line([(D(x + 5), D(hy - 44)), (D(x + 29), D(hy - 44))],
                       fill=(255, 255, 255, 255), width=max(1, int(3.4 * S)))
        return info

    def key_fob(self, cx, cy, t=0.0, press=0.0, scale=1.0):
        """Chia khoa tim xe: than den + nut do bam xuong + vong chia."""
        d = self.d
        wdt, hgt = 86 * scale, 128 * scale
        d.ellipse([D(cx - 34 * scale), D(cy - hgt / 2 - 52 * scale),
                   D(cx + 34 * scale), D(cy - hgt / 2 + 16 * scale)],
                  outline=(180, 190, 205, 255), width=max(2, int(8 * S)))
        d.line([(D(cx + 22 * scale), D(cy - hgt / 2 - 34 * scale)),
                (D(cx + 66 * scale), D(cy - hgt / 2 - 78 * scale))],
               fill=(255, 198, 26, 255), width=max(2, int(13 * S)))
        d.line([(D(cx + 52 * scale), D(cy - hgt / 2 - 62 * scale)),
                (D(cx + 78 * scale), D(cy - hgt / 2 - 52 * scale))],
               fill=(255, 198, 26, 255), width=max(1, int(9 * S)))
        d.rounded_rectangle([D(cx - wdt / 2 + 8), D(cy - hgt / 2 + 10),
                             D(cx + wdt / 2 + 8), D(cy + hgt / 2 + 10)],
                            radius=D(26 * scale), fill=(20, 26, 40, 90))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                             D(cx + wdt / 2), D(cy + hgt / 2)],
                            radius=D(26 * scale), fill=(44, 48, 62, 255),
                            outline=OUTLINE, width=max(2, int(4.6 * S)))
        # nut bam tim xe (do, lun xuong khi press) + den LED
        by = cy - 16 * scale + press * 9 * scale
        d.ellipse([D(cx - 27 * scale), D(by - 27 * scale),
                   D(cx + 27 * scale), D(by + 27 * scale)],
                  fill=(232, 64, 64, 255), outline=OUTLINE,
                  width=max(2, int(4 * S)))
        f = ImageFont.truetype(FONT_B, int(30 * scale * S))
        d.text((D(cx), D(by + 2)), "BÍP", font=f,
               fill=(255, 255, 255, 255), anchor="mm")
        led = (120, 255, 150) if press > 0.4 else (90, 110, 90)
        d.ellipse([D(cx - 9 * scale), D(cy + 34 * scale),
                   D(cx + 9 * scale), D(cy + 52 * scale)],
                  fill=led + (255,), outline=OUTLINE, width=max(1, int(2.4 * S)))
        for i, dy in enumerate((74, 94)):
            d.line([(D(cx - 24 * scale), D(cy + dy * scale - 40 * scale)),
                    (D(cx + 24 * scale), D(cy + dy * scale - 40 * scale))],
                   fill=(120, 130, 150, 255), width=max(1, int(5 * S)))
        return (cx, by)

    def beep_rings(self, cx, cy, t, n=3, col=(255, 198, 26), max_r=190,
                   speed=0.85):
        d = self.d
        for i in range(n):
            ph = (t * speed + i / n) % 1
            r = 34 + ph * max_r
            al = int(235 * (1 - ph))
            d.arc([D(cx - r), D(cy - r * 0.82), D(cx + r), D(cy + r * 0.82)],
                  start=-58, end=58, fill=col + (al,),
                  width=max(2, int((9 - 5 * ph) * S)))
            d.arc([D(cx - r), D(cy - r * 0.82), D(cx + r), D(cy + r * 0.82)],
                  start=122, end=238, fill=col + (al,),
                  width=max(2, int((9 - 5 * ph) * S)))

    def echo_rings(self, cx, cy, t, col=(140, 220, 245), n=3, max_r=150):
        d = self.d
        for i in range(n):
            ph = (t * 0.55 + i / n) % 1
            r = 26 + ph * max_r
            al = int(200 * (1 - ph))
            d.ellipse([D(cx - r), D(cy - r * 0.72), D(cx + r), D(cy + r * 0.72)],
                      outline=col + (al,), width=max(1, int((7 - 4 * ph) * S)))

    def steam_bread(self, cx, cy, t, n=3, scale=1.0, drift=60):
        """Lan khoi thom hinh banh bay len."""
        d = self.d
        for i in range(n):
            ph = (t * 0.42 + i / n) % 1
            x = cx + math.sin(ph * 6.2 + i * 2.1) * 30 * scale + ph * drift
            y = cy - ph * 190 * scale
            al = int(225 * math.sin(math.pi * clamp(ph)))
            wdt = (64 + ph * 30) * scale
            d.ellipse([D(x - wdt / 2), D(y - wdt * 0.30), D(x + wdt / 2),
                       D(y + wdt * 0.30)], fill=(255, 224, 160, al),
                      outline=(200, 150, 90, al), width=max(1, int(3 * S)))
            d.arc([D(x - wdt * 0.26), D(y - wdt * 0.20), D(x + wdt * 0.26),
                   D(y + wdt * 0.12)], start=200, end=340,
                  fill=(190, 130, 70, al), width=max(1, int(3.6 * S)))

    def campfire(self, cx, gy, t, scale=1.0, grill=False):
        d = self.d
        self.shadow(cx, gy, 300 * scale, alpha=60)
        for rr, al in [(190, 30), (140, 46), (96, 62)]:
            d.ellipse([D(cx - rr * scale), D(gy - rr * 0.72 * scale),
                       D(cx + rr * scale), D(gy + rr * 0.30 * scale)],
                      fill=(255, 170, 70, al))
        for i in range(9):  # da xep vong
            a = math.pi * (0.06 + 0.88 * i / 8)
            x, y = cx - math.cos(a) * 128 * scale, gy - math.sin(a) * 26 * scale
            d.ellipse([D(x - 26 * scale), D(y - 18 * scale), D(x + 26 * scale),
                       D(y + 16 * scale)], fill=(140, 144, 156, 255),
                      outline=OUTLINE, width=max(1, int(3 * S)))
        for ang in (-24, 18, 0):  # cui
            a = math.radians(ang)
            dx, dy = math.cos(a) * 86 * scale, math.sin(a) * 30 * scale
            d.line([(D(cx - dx), D(gy - 12 * scale - dy)),
                    (D(cx + dx), D(gy - 12 * scale + dy))],
                   fill=OUTLINE, width=max(2, int(21 * scale * S)))
            d.line([(D(cx - dx), D(gy - 12 * scale - dy)),
                    (D(cx + dx), D(gy - 12 * scale + dy))],
                   fill=(130, 84, 50, 255), width=max(2, int(15 * scale * S)))
        for i, (wdt, hgt, col) in enumerate([(118, 168, (255, 120, 40)),
                                             (86, 136, (255, 170, 50)),
                                             (52, 100, (255, 224, 110))]):
            sway = math.sin(t * 7 + i * 1.9) * 13 * scale
            flick = 1 + 0.13 * math.sin(t * 11 + i * 2.6)
            d.polygon([(D(cx - wdt / 2 * scale), D(gy - 16 * scale)),
                       (D(cx + sway), D(gy - (16 + hgt * flick) * scale)),
                       (D(cx + wdt / 2 * scale), D(gy - 16 * scale)),
                       (D(cx + wdt * 0.22 * scale), D(gy - 44 * scale)),
                       (D(cx - wdt * 0.22 * scale), D(gy - 44 * scale))],
                      fill=col + (238,))
        for i in range(12):  # tia lua bay
            ph = (t * 0.7 + i / 12) % 1
            x = cx + math.sin(i * 2.7 + t * 2) * 56 * scale + ph * 40
            y = gy - 60 * scale - ph * 210 * scale
            r = (5 - 3 * ph) * scale
            d.ellipse([D(x - r), D(y - r), D(x + r), D(y + r)],
                      fill=(255, 200, 90, int(240 * (1 - ph))))
        if grill:
            gy2 = gy - 128 * scale
            for sgn in (-1, 1):
                d.line([(D(cx + sgn * 96 * scale), D(gy - 8)),
                        (D(cx + sgn * 78 * scale), D(gy2))],
                       fill=(90, 96, 110, 255), width=max(1, int(7 * S)))
            d.rounded_rectangle([D(cx - 112 * scale), D(gy2 - 12 * scale),
                                 D(cx + 112 * scale), D(gy2 + 10 * scale)],
                                radius=D(9), fill=(70, 76, 90, 255),
                                outline=OUTLINE, width=max(1, int(3.4 * S)))
            for i in range(3):
                self.cake(cx - 66 * scale + i * 66 * scale, gy2 - 26 * scale,
                          int(88 * scale))
            self.steam_bread(cx, gy2 - 60 * scale, t, n=3, scale=0.8 * scale,
                             drift=44)
        return (cx, gy - 120 * scale)

    def string_lights(self, t, y0=300, sag=86):
        d = self.d
        cols = [(255, 214, 92), (255, 140, 170), (130, 235, 220),
                (160, 200, 255)]
        for seg_i, (x0, x1) in enumerate([(-20, 372), (348, 740)]):
            pts = []
            for i in range(25):
                u = i / 24
                pts.append((D(lerp(x0, x1, u)),
                            D(y0 + math.sin(math.pi * u) * sag)))
            d.line(pts, fill=(40, 36, 54, 230), width=max(1, int(3.6 * S)))
            for i in range(1, 8):
                u = i / 8
                x = lerp(x0, x1, u)
                y = y0 + math.sin(math.pi * u) * sag
                col = cols[(i + seg_i * 3) % 4]
                tw = 0.75 + 0.25 * math.sin(t * 5 + i * 1.8 + seg_i)
                d.line([(D(x), D(y)), (D(x), D(y + 15))], fill=OUTLINE,
                       width=max(1, int(3.4 * S)))
                d.ellipse([D(x - 22), D(y + 4), D(x + 22), D(y + 48)],
                          fill=col + (int(52 * tw),))
                d.ellipse([D(x - 11), D(y + 13), D(x + 11), D(y + 39)],
                          fill=col + (255,), outline=OUTLINE,
                          width=max(1, int(2.4 * S)))

    def backpack(self, gx, gy, h, idx):
        col = _GUEST_TOPS[(idx + 5) % 12]
        d = self.d
        d.rounded_rectangle([D(gx - 0.30 * h), D(gy - 0.60 * h),
                             D(gx - 0.13 * h), D(gy - 0.34 * h)], radius=D(14),
                            fill=col + (255,), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.rounded_rectangle([D(gx - 0.265 * h), D(gy - 0.50 * h),
                             D(gx - 0.165 * h), D(gy - 0.38 * h)], radius=D(9),
                            fill=tuple(int(c * 0.75) for c in col) + (255,))

    def guest(self, idx, gx, gy, h=300, expr="cuoi", hand_l=None, hand_r=None,
              blink_=0.0, look=0.0, leg=0.0, pack=False):
        if pack:
            self.backpack(gx, gy, h, idx)
        return self.person(f"g{idx}", gx, gy, h, expr=expr, hand_l=hand_l,
                           hand_r=hand_r, blink=blink_, look=look, leg=leg)

    def counter(self, cx, cy, n, total=12, done=False):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(38 * S))
        txt = f"ĐẾM: {n}/{total}" + (" ✓ ĐỦ!" if done else "")
        tw = d.textlength(txt, font=f) / S
        d.rounded_rectangle([D(cx - tw / 2 - 26), D(cy - 36),
                             D(cx + tw / 2 + 26), D(cy + 36)], radius=D(24),
                            fill=(20, 150, 90, 242) if done else (20, 26, 40, 228),
                            outline=(255, 214, 64, 255),
                            width=max(2, int(4 * S)))
        d.text((D(cx), D(cy + 2)), txt, font=f, fill=(255, 255, 255, 255),
               anchor="mm")

    def sign(self, cx, cy, text, col=(13, 148, 138), fsize=34, arrow=None):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(fsize * S))
        tw = d.textlength(text, font=f) / S
        wdt, hgt = tw + 54, fsize * 1.86
        d.rounded_rectangle([D(cx - wdt / 2 + 7), D(cy - hgt / 2 + 9),
                             D(cx + wdt / 2 + 7), D(cy + hgt / 2 + 9)],
                            radius=D(16), fill=(20, 26, 44, 80))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2),
                             D(cx + wdt / 2), D(cy + hgt / 2)], radius=D(16),
                            fill=col + (255,), outline=OUTLINE,
                            width=max(2, int(4 * S)))
        d.text((D(cx), D(cy + 2)), text, font=f, fill=(255, 255, 255, 255),
               anchor="mm")
        if arrow:
            ax = cx + arrow * (wdt / 2 + 34)
            d.polygon([(D(ax + arrow * 30), D(cy)), (D(ax - arrow * 14),
                       D(cy - 24)), (D(ax - arrow * 14), D(cy + 24))],
                      fill=(255, 198, 26, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))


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
    mode = "hotel" if n in (3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 16) else \
        ("dusk" if n in (17, 18) else "camp")
    st = CampStage(bg_base(mode))
    d = st.d
    if mode == "dusk":
        st.string_lights(t, y0=286, sag=80)
    if mode == "hotel":
        st.chandelier(360, 212, t, scale=0.74)

    def tu_at(gx, gy, h=440, **kw):
        kw.setdefault("blink", blink(t, 0.4))
        kw.setdefault("scarf", math.sin(t * 2.6) * 0.7)
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú"), h, **kw)

    def na_at(gx, gy, h=420, **kw):
        kw.setdefault("blink", blink(t, 1.3))
        kw.setdefault("wig", math.sin(t * 2.8) * 0.8)
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na"), h, **kw)

    def bap_at(gx, gy, h=396, **kw):
        kw.setdefault("blink", blink(t, 2.1))
        return st.person("bap", gx, gy + talk_bob(t, speaker == "Bắp"), h, **kw)

    def gesture(amp=0.05, base=(0.37, 0.64), ph=0.0):
        return (base[0] + math.sin(t * 5.2 + ph) * amp,
                base[1] + math.cos(t * 4.4 + ph) * amp)

    def wave_hand(base=(0.40, 0.94), ph=0.0):
        return (base[0] + math.sin(t * 7.5 + ph) * 0.09, base[1])

    def emerge_guests(uu, trunk_c, spots, h_back=252, h_front=296,
                      expr="tit", stagger=0.055, pack=False):
        """12 khach lan luot chui ra tu cop roi ve vi tri; tra so da ra."""
        count = 0
        for i, (sx, sy) in enumerate(spots):
            k = clamp((uu - i * stagger) / 0.30)
            if k <= 0:
                continue
            count += 1
            hh = h_back if i < 7 else h_front
            if k < 0.45:      # dang chui len khoi cop
                kk = ease(k / 0.45, "back")
                gx = trunk_c[0] + math.sin(i * 2.4) * 26
                gy = lerp(trunk_c[1] + 26, trunk_c[1] - hh * 0.52, kk)
                st.guest(i, gx, gy, int(hh * 0.86), expr="ngac",
                         hand_l=(-0.42, 0.86), hand_r=(0.42, 0.86),
                         blink_=blink(t, i), pack=pack)
            else:             # nhay xuong ve cho, vuon vai
                kk = ease((k - 0.45) / 0.55, "io")
                gx = lerp(trunk_c[0], sx, kk)
                gy = lerp(trunk_c[1] - hh * 0.52, sy, kk) \
                    - math.sin(math.pi * kk) * 64
                stretch = seg(k, 0.82, 1.0)
                hl = (lerp(-0.34, -0.46, stretch), lerp(0.5, 1.02, stretch))
                hr = (lerp(0.34, 0.46, stretch), lerp(0.5, 1.02, stretch))
                st.guest(i, gx, gy, hh, expr=expr if k > 0.9 else "cuoi",
                         hand_l=hl, hand_r=hr, blink_=blink(t, i * 0.7),
                         leg=math.sin(t * 9 + i) * 0.7 * (1 - kk), pack=pack)
        return count

    cam = (360, 720, 1.0)

    if n == 1:
        # 12 khach chui ra khoi cop, Tu dem chi tay
        st.tent(584, 1078, 238, 204, open_k=0.85, t=t, glow=0.9)
        st.connector((300, 806), (520, 986), t)
        st.scooter((372, 1096), 344, wheel=0.4)
        trunk_c = (238, 848)
        st.trunk_back(*trunk_c, lid_k=seg(u, 0.0, 0.16, "back"), glow=1.0)
        cnt = emerge_guests(u, trunk_c, GUEST_SPOTS, pack=True)
        st.trunk_front(*trunk_c)
        st.counter(360, 196, cnt, done=(cnt >= 12))
        if cnt >= 12:
            st.sparkles(360, 196, t, n=7, rad=150)
        tu_at(96, 1164, 404, expr="ngac", hand_l=(-0.36, 0.52),
              hand_r=gesture(0.07, (0.46, 0.78)), look=0.9)
        st.bubble(140, 500, "12 NGƯỜI?!", t, col=(255, 226, 110),
                  tail=(0, 70), fsize=40, pop=seg(u, 0.55, 0.8, "back"))
        cam = (360, 724, lerp(1.06, 1.0, u))

    elif n == 2:
        # Na chi leu noi cop, tieng vong hanh lang tu cua leu
        st.scooter((218, 1104), 330, wheel=0.4)
        trunk_c = (92, 864)
        st.trunk_back(*trunk_c, glow=1.0)
        st.trunk_front(*trunk_c)
        st.connector((150, 820), (452, 972), t)
        door = st.tent(556, 1088, 268, 236, open_k=0.9, t=t, glow=1.0)
        st.echo_rings(548, 980, t, col=(140, 235, 220), max_r=168)
        st.notes(548, 880, t, n=3, col=(13, 148, 138))
        na_at(292, 1162, 404, expr="cuoi", hand_l=(-0.34, 0.50),
              hand_r=gesture(0.04, (0.48, 0.72)), look=0.9)
        tu_at(110, 1168, 392, expr="ngac", hand_l=(-0.40, 0.80),
              hand_r=(0.40, 0.80), look=0.85)
        st.bubble(372, 452, "LỀU NỐI CỐP!", t, col=(190, 245, 235),
                  tail=(70, 80), fsize=40, pop=seg(u, 0.15, 0.4, "back"))
        cam = (372, 730, lerp(1.0, 1.10, u))

    elif n == 3:
        # Trong leu: hanh lang 3 tang, den chum, khach tren ban cong
        st.door_heads(t, list(range(12)), expr="ngac",
                      pop_k=seg(u, 0.1, 0.75))
        st.sign(360, 318, "3 TẦNG PHÒNG!", col=(122, 42, 66), fsize=36)
        tu_at(190, 1172, 430, expr="ngac", hand_l=(-0.44, 0.84),
              hand_r=(0.44, 0.84), look=0.55)
        na_at(500, 1168, 402, expr="ngac", hand_l=(-0.42, 0.78),
              hand_r=(0.42, 0.78), look=-0.5)
        st.sparkles(360, 560, t, n=8, rad=210)
        st.bubble(360, 1018, "RỘNG QUÁ!", t, col=(255, 226, 110),
                  tail=(-90, 60), fsize=38, pop=seg(u, 0.45, 0.7, "back"))
        cam = (360, 700, lerp(1.0, 1.12, u))

    elif n == 4:
        # Le tan chui ra tu cop trong sanh, so phong, chi thang may
        st.door_heads(t, [1, 4, 8], expr="cuoi", pop_k=1.0)
        trunk_c = (360, 1052)
        st.trunk_back(*trunk_c, wdt=230, hgt=168,
                      lid_k=seg(u, 0.0, 0.2, "back"), glow=1.0)
        rise = seg(u, 0.08, 0.42, "back")
        gy_letan = lerp(1136, 1184, rise)
        hh = int(lerp(330, 448, rise))
        st.receptionist(360, gy_letan + talk_bob(t, True), hh, expr="cuoi",
                        hand_l=(-0.40, 0.52),
                        hand_r=gesture(0.05, (0.50, 0.74)), look=-0.6,
                        blink_=blink(t, 0.9), book=True)
        st.trunk_front(*trunk_c, wdt=230, hgt=168)
        st.sign(148, 884, "THANG MÁY", col=(13, 148, 138), fsize=32,
                arrow=-1)
        st.sparkles(360, 640, t, n=7, rad=150)
        tu_at(120, 1176, 384, expr="ngac", hand_l=(-0.38, 0.62),
              hand_r=(0.38, 0.62), look=0.8)
        na_at(612, 1174, 380, expr="cuoi", hand_l=(-0.34, 0.52),
              hand_r=(0.36, 0.66), look=-0.8)
        st.bubble(360, 472, "TẦNG 3 Ạ!", t, col=(255, 205, 220),
                  tail=(0, 76), fsize=40, pop=seg(u, 0.4, 0.65, "back"))
        cam = (360, 726, lerp(1.08, 1.02, u))

    elif n == 5:
        # Bap xoa bung, cua buffet mui banh
        st.door_heads(t, [2, 7], expr="cuoi", pop_k=1.0)
        # cua buffet lon giua sanh
        d.rounded_rectangle([D(268), D(700), D(452), D(1006)], radius=D(20),
                            fill=(146, 92, 58, 255), outline=OUTLINE,
                            width=max(2, int(5 * S)))
        d.rounded_rectangle([D(292), D(728), D(428), D(1006)], radius=D(14),
                            fill=(255, 226, 150, 255), outline=OUTLINE,
                            width=max(1, int(3.4 * S)))
        st.sign(440, 626, "BUFFET SÁNG", col=(232, 120, 40), fsize=34)
        st.cake(360, 902, 132)
        st.steam_bread(360, 838, t, n=3, scale=1.05, drift=54)
        rub = math.sin(t * 6.5) * 0.055
        bap_at(172, 1170, 408, expr="lo",
               hand_l=(-0.16 + rub, 0.44), hand_r=(0.16 - rub, 0.44),
               look=0.85)
        st.rumble_lines(172, 1170 - 0.40 * 408, t)
        tu_at(562, 1174, 398, expr="cuoi", hand_l=(-0.36, 0.54),
              hand_r=gesture(0.05, (0.42, 0.68)), look=-0.8)
        st.bubble(180, 540, "ĐÓI QUÁ...", t, col=(255, 226, 180),
                  tail=(0, 70), fsize=38, pop=seg(u, 0.2, 0.45, "back"))
        cam = (356, 730, lerp(1.0, 1.09, u))

    elif n == 6:
        # Ca doan ua vao nhan phong, Na dem, buoc chan vang 3 tang
        walkers = [(0, 120, 954), (1, 300, 954), (2, 470, 954),
                   (3, 210, 712), (4, 420, 712), (5, 160, 470),
                   (6, 380, 470)]
        for (idx, x0, fy) in walkers:
            gx = x0 + ((t * 62 + idx * 130) % 300) - 60
            bob = abs(math.sin(t * 8.5 + idx * 1.6)) * 9
            st.guest(idx, gx, fy - bob, 208, expr="cuoi",
                     hand_l=(-0.38, 0.62), hand_r=(0.38, 0.62),
                     blink_=blink(t, idx), leg=math.sin(t * 8.5 + idx) * 0.9,
                     pack=True)
        st.door_heads(t, [7, 9, 11], expr="ngac", pop_k=1.0)
        na_at(190, 1174, 414, expr="cuoi", hand_l=(-0.40, 0.56),
              hand_r=gesture(0.06, (0.48, 0.80)), look=0.6)
        # bang dem tren tay Na
        hx, hy = 190 - 0.40 * 414, 1174 - 0.56 * 414
        d.rounded_rectangle([D(hx - 54), D(hy - 74), D(hx + 54), D(hy + 34)],
                            radius=D(12), fill=(255, 250, 238, 255),
                            outline=OUTLINE, width=max(2, int(4 * S)))
        f = ImageFont.truetype(FONT_B, int(30 * S))
        d.text((D(hx), D(hy - 48)), "ĐỦ 12", font=f, fill=(20, 150, 90, 255),
               anchor="mm")
        for i in range(3):
            d.line([(D(hx - 34), D(hy - 18 + i * 20)),
                    (D(hx + 34 - i * 14), D(hy - 18 + i * 20))],
                   fill=(150, 140, 130, 255), width=max(1, int(4 * S)))
        tu_at(562, 1176, 400, expr="ngac", hand_l=(-0.40, 0.74),
              hand_r=(0.40, 0.74), look=-0.4)
        st.bubble(420, 1062, "NHẬN PHÒNG!", t, col=(190, 245, 210),
                  tail=(-80, 56), fsize=38, pop=seg(u, 0.25, 0.5, "back"))
        cam = (360, 712, lerp(1.07, 1.0, u))

    elif n == 7:
        # Giong khach vong tu xa, Tu quay vong tim huong
        st.door_heads(t, [0, 3, 5, 9], expr="lo", pop_k=1.0)
        for (x, y) in [(104, 594), (548, 352), (400, 836)]:
            st.echo_rings(x, y, t, col=(140, 230, 170), max_r=104)
        spin = math.sin(t * 3.6)
        tu_at(360 + spin * 46, 1174, 428, expr="lo",
              hand_l=(-0.44, 0.88), hand_r=(0.30 + spin * 0.14, 0.96),
              look=spin * 1.1)
        st.question(252, 640, t, size=62)
        st.question(478, 596, t + 0.7, size=52, col=(13, 148, 138))
        st.bubble(360, 1046, "PHÒNG MÌNH Ở ĐÂU?", t, col=(190, 245, 210),
                  tail=(120, 60), fsize=36, pop=seg(u, 0.2, 0.45, "back"))
        cam = (360 + spin * 22, 722, lerp(1.0, 1.08, u))

    elif n == 8:
        # Tu het goi, tieng dap vong 3 tang
        st.door_heads(t, list(range(12)), expr="lo", pop_k=1.0)
        for fy in FLOOR_Y:
            st.echo_rings(360, fy - 118, t, col=(255, 190, 120), max_r=190)
        shout = 0.5 + 0.5 * math.sin(t * 5.0)
        tu_at(360, 1176, 436, expr="ngac",
              hand_l=(-0.20, 0.72 + shout * 0.05),
              hand_r=(0.20, 0.72 + shout * 0.05), look=0.0)
        st.beep_rings(360, 1176 - 0.70 * 436, t, col=(255, 198, 26),
                      max_r=170, speed=0.7)
        st.bubble(360, 1058, "TẬP TRUNG Ở CỬA CỐP!", t, col=(255, 226, 110),
                  tail=(0, 54), fsize=34, pop=seg(u, 0.15, 0.4, "back"))
        cam = (360, 716, lerp(1.10, 1.0, u))

    elif n == 9:
        # Na ap tai vao tuong nghe buoc chan roi
        st.door_heads(t, [2, 6, 10], expr="lo", pop_k=1.0)
        # mang tuong lon ben trai + vet rung
        d.rounded_rectangle([D(28), D(560), D(238), D(1010)], radius=D(22),
                            fill=(238, 214, 178, 255), outline=OUTLINE,
                            width=max(2, int(5 * S)))
        for yy in range(640, 990, 84):
            d.line([(D(44), D(yy)), (D(222), D(yy))],
                   fill=(206, 178, 140, 255), width=max(1, int(4 * S)))
        for i in range(4):
            ph = (t * 0.9 + i / 4) % 1
            r = 22 + ph * 84
            d.arc([D(238 - r), D(800 - r), D(238 + r), D(800 + r)],
                  start=-64, end=64, fill=(232, 120, 40, int(220 * (1 - ph))),
                  width=max(1, int(6 * S)))
        for i, (fx, fy) in enumerate([(92, 680), (150, 760), (96, 850),
                                      (156, 930)]):
            d.ellipse([D(fx - 17), D(fy - 30), D(fx + 17), D(fy + 30)],
                      fill=(190, 150, 110, 200), outline=(150, 112, 76, 255),
                      width=max(1, int(2.6 * S)))
            d.ellipse([D(fx - 12), D(fy + 36), D(fx + 12), D(fy + 54)],
                      fill=(190, 150, 110, 200))
        na_at(356, 1174, 424, expr="lo", hand_l=(-0.46, 0.80),
              hand_r=(0.34, 0.52), look=-1.0)
        # ban tay cup tai
        ex, ey = 356 - 0.24 * 424, 1174 - 0.80 * 424
        d.ellipse([D(ex - 34), D(ey - 42), D(ex + 34), D(ey + 42)],
                  fill=(255, 214, 182, 255), outline=OUTLINE,
                  width=max(1, int(3.4 * S)))
        tu_at(614, 1176, 390, expr="lo", hand_l=(-0.38, 0.60),
              hand_r=(0.38, 0.60), look=-0.8)
        st.bubble(452, 1064, "VANG QUÁ...", t, col=(220, 205, 255),
                  tail=(-40, 56), fsize=38, pop=seg(u, 0.3, 0.55, "back"))
        cam = (372, 730, lerp(1.0, 1.10, u))

    elif n == 10:
        # Bap gio hop banh, mui thom dan vai khach thoi dau ra ngui
        st.door_heads(t, [0, 4, 8, 11], expr="tit", pop_k=1.0)
        st.steam_bread(360, 776, t, n=4, scale=1.15, drift=130)
        st.steam_bread(360, 776, t + 1.3, n=3, scale=0.95, drift=-130)
        bap_at(360, 1174, 424, expr="cuoi", hand_l=(-0.36, 0.60),
              hand_r=(0.36, 0.60), look=0.0)
        st.cake_box(360, 1174 - 0.52 * 424, 188)
        st.hearts(360, 700, t, n=5, rad=120)
        for i, (gx, fy) in enumerate([(150, 954), (570, 954)]):
            bob = abs(math.sin(t * 8 + i * 2)) * 8
            st.guest(1 + i * 5, gx + math.sin(t * 1.4 + i) * 22, fy - bob,
                     240, expr="tit", hand_l=(-0.38, 0.66),
                     hand_r=(0.38, 0.66), blink_=blink(t, i),
                     leg=math.sin(t * 8 + i) * 0.8)
        st.bubble(360, 1052, "BÁNH THƠM NÈ!", t, col=(255, 226, 180),
                  tail=(0, 58), fsize=38, pop=seg(u, 0.2, 0.45, "back"))
        cam = (360, 726, lerp(1.08, 1.0, u))

    elif n == 11:
        # Na bam chia khoa tim xe, song bip lan khap hanh lang
        st.door_heads(t, [3, 7], expr="ngac", pop_k=1.0)
        na_at(216, 1174, 424, expr="cuoi", hand_l=(-0.36, 0.54),
              hand_r=(0.42, 0.72), look=0.85)
        press = 1.0 if (t % 1.6) < 0.55 else 0.15
        kx, ky = 216 + 0.42 * 424, 1174 - 0.72 * 424
        st.beep_rings(kx + 30, ky - 60, t, col=(255, 198, 26), max_r=250,
                      speed=0.95)
        st.key_fob(kx + 34, ky - 70, t, press=press, scale=1.28)
        tu_at(606, 1176, 396, expr="ngac", hand_l=(-0.40, 0.76),
              hand_r=(0.40, 0.76), look=-0.85)
        st.bubble(430, 560, "BÍP! BÍP!", t, col=(255, 226, 110),
                  tail=(-30, 84), fsize=44, pop=seg(u, 0.15, 0.4, "back"))
        cam = (378, 724, lerp(1.0, 1.12, u))

    elif n == 12:
        # Khach lan theo tieng bip chui ra cop, dem du 12
        st.tent(586, 1086, 204, 168, open_k=0.85, t=t, glow=0.9)
        st.connector((306, 800), (526, 986), t)
        st.scooter((362, 1096), 356, wheel=0.4)
        trunk_c = (224, 842)
        st.beep_rings(trunk_c[0], trunk_c[1] - 70, t, col=(255, 198, 26),
                      max_r=230, speed=0.95)
        st.trunk_back(*trunk_c, glow=1.0)
        cnt = emerge_guests(u, trunk_c, GUEST_SPOTS, expr="cuoi",
                            stagger=0.05, pack=True)
        st.trunk_front(*trunk_c)
        st.counter(360, 196, cnt, done=(cnt >= 12))
        if cnt >= 12:
            st.sparkles(360, 196, t, n=8, rad=160)
            st.hearts(360, 300, t, n=5, rad=130)
        tu_at(96, 1166, 404, expr="cuoi", hand_l=(-0.38, 0.56),
              hand_r=wave_hand((0.44, 0.92)), look=0.8)
        na_at(624, 1170, 388, expr="cuoi", hand_l=(-0.36, 0.56),
              hand_r=(0.42, 0.70), look=-0.7)
        press = 1.0 if (t % 1.6) < 0.55 else 0.15
        st.key_fob(624 + 0.42 * 388, 1170 - 0.70 * 388 - 52, t, press=press,
                   scale=0.72)
        st.bubble(360, 452, "ĐỦ 12 NGƯỜI!", t, col=(190, 245, 210),
                  tail=(0, 70), fsize=40, pop=seg(u, 0.62, 0.85, "back"))
        cam = (360, 724, lerp(1.06, 1.0, u))

    elif n == 13:
        # Ve bai trai, Tu dong cop, leu xep nho lai
        shrink = seg(u, 0.35, 0.85)
        tw = lerp(232, 128, shrink)
        th = lerp(192, 96, shrink)
        st.tent(576, 1092, int(tw), int(th), open_k=lerp(0.85, 0.25, shrink),
                t=t, glow=lerp(0.9, 0.15, shrink))
        st.scooter((330, 1100), 344, wheel=0.4)
        trunk_c = (198, 848)
        lid = 1.0 - seg(u, 0.30, 0.62)
        st.trunk_back(*trunk_c, lid_k=lid, glow=lid)
        st.trunk_front(*trunk_c)
        if lid < 0.05:
            st.sparkles(trunk_c[0], trunk_c[1] - 90, t, n=5, rad=90)
        for i, (sx, sy) in enumerate(GUEST_SPOTS[:7]):
            st.guest(i, sx, sy, 252, expr="tit", hand_l=(-0.46, 1.0),
                     hand_r=(0.46, 1.0), blink_=blink(t, i), pack=True)
        tu_at(440, 1172, 414, expr="cuoi", hand_l=(-0.48, 0.66),
              hand_r=(0.38, 0.58), look=-0.7)
        na_at(632, 1174, 384, expr="tit", hand_l=(-0.40, 0.72),
              hand_r=(0.40, 0.72), look=-0.4)
        st.bubble(360, 452, "KỲ DIỆU!", t, col=(190, 245, 210),
                  tail=(-60, 76), fsize=42, pop=seg(u, 0.25, 0.5, "back"))
        cam = (362, 728, lerp(1.0, 1.08, u))

    elif n == 14:
        # Le tan chay theo cam khay, the phong bay ve khay
        st.tent(604, 1090, 176, 140, open_k=0.8, t=t, glow=0.8)
        st.scooter((196, 1102), 318, wheel=0.4)
        trunk_c = (74, 862)
        st.trunk_back(*trunk_c, glow=0.7)
        st.trunk_front(*trunk_c)
        run = seg(u, 0.05, 0.55)
        gx = lerp(600, 402, run)
        bob = abs(math.sin(t * 11)) * 13 * (1 - run * 0.55)
        tray_k = seg(u, 0.55, 0.95)
        st.receptionist(gx, 1186 - bob + talk_bob(t, True), 448, expr="cuoi",
                        hand_l=(-0.42, 0.62), hand_r=(0.48, 0.66),
                        look=-0.85, blink_=blink(t, 0.9),
                        leg=math.sin(t * 11) * 0.9 * (1 - run * 0.6),
                        tray=tray_k)
        # the phong bay tu phia Tu ve khay
        tray_pos = (gx + 0.48 * 448, 1186 - bob - 0.66 * 448 - 30)
        for i in range(6):
            k = clamp(seg(u, 0.5 + i * 0.055, 0.78 + i * 0.055))
            if 0 < k < 1:
                x = lerp(150, tray_pos[0], k)
                y = lerp(880, tray_pos[1], k) - math.sin(math.pi * k) * 130
                d.rectangle([D(x - 26), D(y - 17), D(x + 26), D(y + 17)],
                                    fill=[(66, 190, 230), (255, 170, 60),
                                          (130, 230, 170)][i % 3] + (255,),
                                    outline=OUTLINE, width=max(1, int(2.6 * S)))
                d.line([(D(x - 17), D(y)), (D(x + 17), D(y))],
                       fill=(255, 255, 255, 255), width=max(1, int(3.6 * S)))
        # vet chay
        for i in range(4):
            yy = 900 + i * 62
            xx = gx + 130 + (t * 260 + i * 70) % 130
            d.line([(D(xx), D(yy)), (D(xx + 64), D(yy))],
                   fill=(255, 255, 255, 170), width=max(1, int(6 * S)))
        tu_at(120, 1174, 406, expr="ngac", hand_l=(-0.40, 0.70),
              hand_r=(0.46, 0.72), look=0.85)
        st.sparkles(tray_pos[0], tray_pos[1] - 30, t, n=6, rad=86)
        st.bubble(428, 540, "TRẢ THẺ PHÒNG Ạ!", t, col=(255, 205, 220),
                  tail=(0, 80), fsize=36, pop=seg(u, 0.3, 0.55, "back"))
        cam = (364, 730, lerp(1.08, 1.0, u))

    elif n == 15:
        # Bap ngo cua phong an, hit mui banh
        st.door_heads(t, [5], expr="cuoi", pop_k=1.0)
        d.rounded_rectangle([D(392), D(730), D(600), D(1006)], radius=D(20),
                            fill=(146, 92, 58, 255), outline=OUTLINE,
                            width=max(2, int(5 * S)))
        d.rounded_rectangle([D(420), D(758), D(572), D(1006)], radius=D(14),
                            fill=(255, 226, 150, 255), outline=OUTLINE,
                            width=max(1, int(3.4 * S)))
        st.sign(516, 664, "PHÒNG ĂN SÁNG", col=(232, 120, 40), fsize=32)
        st.cake(496, 898, 140)
        st.cake(452, 952, 96)
        st.steam_bread(496, 826, t, n=4, scale=1.1, drift=-70)
        sniff = math.sin(t * 4.6) * 10
        bap_at(222 + sniff * 0.5, 1172, 424, expr="tit",
               hand_l=(-0.40, 0.62), hand_r=(0.44, 0.66), look=0.9)
        st.hearts(300, 700, t, n=6, rad=96)
        st.bubble(222, 540, "THƠM QUÁ!", t, col=(255, 226, 180),
                  tail=(0, 74), fsize=40, pop=seg(u, 0.2, 0.45, "back"))
        cam = (366, 730, lerp(1.0, 1.10, u))

    elif n == 16:
        # Na bam bip, khach 3 tang dong loat thoi dau ra
        press = 1.0 if (t % 1.6) < 0.55 else 0.15
        st.door_heads(t, list(range(12)), expr="ngac",
                      pop_k=seg(u, 0.18, 0.7))
        na_at(336, 1176, 428, expr="cuoi", hand_l=(-0.38, 0.56),
              hand_r=(0.44, 0.76), look=0.5)
        kx, ky = 336 + 0.44 * 428, 1176 - 0.76 * 428
        st.beep_rings(kx + 26, ky - 58, t, col=(255, 198, 26), max_r=280,
                      speed=0.95)
        st.key_fob(kx + 26, ky - 64, t, press=press, scale=1.16)
        tu_at(116, 1178, 386, expr="cuoi", hand_l=(-0.36, 0.54),
              hand_r=wave_hand((0.42, 0.88)), look=0.7)
        bap_at(646, 1178, 352, expr="cuoi", hand_l=(-0.38, 0.60),
               hand_r=(0.38, 0.60), look=-0.7)
        st.bubble(360, 1056, "BÍP LÀ VỀ CỬA CỐP!", t, col=(220, 205, 255),
                  tail=(40, 54), fsize=36, pop=seg(u, 0.3, 0.55, "back"))
        cam = (360, 716, lerp(1.10, 1.0, u))

    elif n == 17:
        # Buffet bai trai: Bap nuong banh, ca doan quay lua trai chieu
        st.tent(96, 1046, 172, 140, open_k=0.6, t=t, glow=0.7, label=False)
        st.tent(632, 1046, 172, 140, open_k=0.6, t=t + 1.0, glow=0.7,
                label=False)
        for i, (sx, sy) in enumerate([(176, 962), (360, 946), (544, 962), (648, 978)]):
            st.guest(i * 3, sx, sy, 238, expr="tit", hand_l=(-0.40, 0.66),
                     hand_r=(0.40, 0.66), blink_=blink(t, i))
        st.campfire(360, 1112, t, scale=1.24, grill=True)
        bap_at(140, 1174, 400, expr="cuoi", hand_l=(-0.36, 0.58),
              hand_r=gesture(0.06, (0.48, 0.70)), look=0.8)
        # xeng nuong banh tren tay Bap
        hx, hy = 140 + 0.48 * 400, 1174 - 0.70 * 400
        d.line([(D(hx), D(hy)), (D(hx + 104), D(hy + 56))],
               fill=(90, 96, 110, 255), width=max(1, int(8 * S)))
        st.cake(hx + 128, hy + 66, 84)
        tu_at(540, 1174, 406, expr="tit", hand_l=(-0.40, 0.68),
              hand_r=(0.40, 0.68), look=-0.7)
        na_at(644, 1168, 368, expr="cuoi", hand_l=(-0.36, 0.56),
              hand_r=wave_hand((0.42, 0.88), ph=1.2), look=-0.6)
        st.hearts(360, 820, t, n=5, rad=140)
        st.bubble(360, 560, "BUFFET BÃI TRẠI!", t, col=(255, 226, 180),
                  tail=(-110, 80), fsize=38, pop=seg(u, 0.2, 0.45, "back"))
        cam = (360, 736, lerp(1.06, 1.0, u))

    else:  # 18 ket tap
        st.tent(92, 1050, 168, 136, open_k=0.6, t=t, glow=0.8, label=False)
        st.tent(636, 1050, 168, 136, open_k=0.6, t=t + 1.0, glow=0.8,
                label=False)
        for i, (sx, sy) in enumerate([(120, 994), (222, 978), (498, 978),
                                      (600, 994)]):
            st.guest(i * 3 + 1, sx, sy, 236, expr="cuoi",
                     hand_l=(-0.42, 0.84),
                     hand_r=wave_hand((0.42, 0.90), ph=i * 1.3),
                     blink_=blink(t, i))
        st.campfire(238, 1116, t, scale=1.02, grill=False)
        tu_at(396, 1182, 446, expr="cuoi", hand_l=(-0.40, 0.62),
              hand_r=wave_hand((0.44, 0.94)), look=0.0)
        # xe tren mu Tu keu bip dung nhip
        press = 1.0 if (t % 1.6) < 0.55 else 0.15
        if press > 0.5:
            st.beep_rings(396, 1182 - 1.24 * 446, t, col=(255, 214, 64),
                          max_r=150, speed=1.1)
            st.bubble(528, 500, "BÍP BÍP!", t, col=(255, 226, 110),
                      tail=(-70, 60), fsize=38,
                      pop=seg(u, 0.25, 0.5, "back"))
        na_at(118, 1178, 390, expr="cuoi", hand_l=(-0.36, 0.56),
              hand_r=wave_hand((0.42, 0.90), ph=0.8), look=0.6)
        bap_at(612, 1176, 378, expr="tit", hand_l=(-0.38, 0.62),
               hand_r=(0.38, 0.62), look=-0.6)
        st.cake(612, 1176 - 0.56 * 378, 92)
        st.hearts(360, 780, t, n=6, rad=170)
        st.sparkles(360, 640, t, n=8, rad=220)
        cam = (360, 738, lerp(1.0, 1.07, u))

    img = apply_camera(st.img, cam)
    img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def draw_overlays(img, t, sc):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE41 • Lều một người chứa cả đoàn — bản chờ giọng TTS"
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
        txt = "HẾT TẬP XE41"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Lều càng bé, cốp càng to — nhớ chìa khóa tìm xe!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- am thanh
SR = 48000
ASSETS = {
    "nhac": "assets/nhac/NHAC-041_nhac-nen-am-ap-ve-nha-bai-trai-ven-rung-xe41.wav",
    "mo": "assets/nhac-chuyen/NCH-021_nhac-chuyen-mo-dau-logo-mu-xe-cop-xe-noi-hanh-lang-khach-san.wav",
    "sfx161": "assets/sfx/SFX-161_sfx-tieng-mo-man-chuyen-la-cop-xe-noi-hanh-lang-khach-san-xe.wav",
    "sfx162": "assets/sfx/SFX-162_sfx-tieng-luat-kich-hoat-cop-xe-noi-hanh-lang-khach-san-xe41.wav",
    "sfx163": "assets/sfx/SFX-163_sfx-tieng-rac-roi-leo-thang-cop-xe-noi-hanh-lang-khach-san-x.wav",
    "sfx164": "assets/sfx/SFX-164_sfx-tieng-chot-hai-cop-xe-noi-hanh-lang-khach-san-xe41.wav",
}


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(41)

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
        if kind == "square":
            sig = np.sign(np.sin(ph)) * 0.55 + 0.45 * np.sin(ph)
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

    def pop(t0, gain=0.32, f0=520):
        add(tone(f0, f0 * 0.34, 0.15, gain, "sine", decay=0.045), t0)
        add(noise(0.05, gain * 0.45, lp=6, decay=0.02, attack=0.002), t0)

    def thump(t0, gain=0.36, freq=80):
        add(tone(freq, freq * 0.55, 0.18, gain, "sine", decay=0.055), t0)
        add(noise(0.07, gain * 0.3, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.15, freq=2093):
        add(tone(freq, freq, 0.55, gain, "sine", decay=0.24), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.38, gain * 0.5, "sine", decay=0.17), t0)

    def bell(t0, gain=0.17):
        ting(t0, gain, 2637)
        ting(t0 + 0.22, gain * 0.9, 2637)

    def beep(t0, gain=0.20, count=2):
        """Tieng bip tim xe: 2 bip cao ro, vang nhe."""
        for i in range(count):
            add(tone(1975, 1975, 0.13, gain, "square"), t0 + i * 0.21)
            add(tone(2637, 2637, 0.13, gain * 0.45, "sine"), t0 + i * 0.21)
            add(tone(1975, 1975, 0.30, gain * 0.20, "sine", decay=0.13),
                t0 + i * 0.21 + 0.16)

    def arp(t0, notes, gap=0.14, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.38, gain, "pluck", decay=0.2), t0 + i * gap)

    def whoosh(t0, dur=1.1, gain=0.15):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        csum = np.concatenate([[0.0], np.cumsum(sig)])
        ks = np.maximum(1, np.linspace(90, 8, length).astype(int))
        idx = np.arange(length)
        lo = np.maximum(0, idx - ks)
        sig = (csum[idx + 1] - csum[lo]) / (idx + 1 - lo) * np.sqrt(ks)
        swell = np.sin(np.pi * np.arange(length) / length)
        add(sig * swell * gain, t0)

    def steps(t0, dur, gain=0.16, rate=3.4, echo=0.0):
        k = 0
        while k / rate < dur:
            tt = t0 + k / rate
            add(noise(0.07, gain * (0.8 + 0.4 * ((k * 37) % 5) / 5), lp=26,
                      decay=0.03, attack=0.004), tt)
            add(tone(96, 62, 0.09, gain * 0.8, "sine", decay=0.04), tt)
            if echo > 0:
                add(noise(0.09, gain * echo, lp=40, decay=0.06), tt + 0.34)
                add(noise(0.09, gain * echo * 0.6, lp=55, decay=0.08), tt + 0.68)
            k += 1

    def yawn(t0, gain=0.10):
        add(tone(420, 210, 0.55, gain, "sine", decay=0.30), t0)

    def rumble(t0, dur=1.4, gain=0.20):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        sig = np.sin(2 * np.pi * (52 + 14 * np.sin(2 * np.pi * 2.2 * tt)) * tt)
        sig *= 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 1.7 * tt))
        add(sig * env(length, 0.08) * gain, t0)

    def chirp(t0, gain=0.10, count=3):
        for i in range(count):
            add(tone(2900 + i * 240, 3600 + i * 200, 0.11, gain, "sine",
                     decay=0.06), t0 + i * 0.17)

    def crackle(t0, dur, gain=0.13):
        base = noise(dur, gain * 0.35, lp=18, attack=0.1)
        add(base, t0)
        k = 0
        while k * 0.23 < dur:
            if (k * 53) % 7 < 5:
                add(noise(0.035, gain * (0.7 + ((k * 29) % 5) / 6), lp=3,
                          decay=0.016, attack=0.002), t0 + k * 0.23)
            k += 1

    def card_flip(t0, gain=0.14):
        add(noise(0.09, gain, lp=4, decay=0.04, attack=0.003), t0)
        ting(t0 + 0.08, gain * 0.55, 3136)

    def cheer(t0, gain=0.13):
        arp(t0, [659, 784, 988, 1318], 0.12, gain)
        add(noise(0.8, gain * 0.5, lp=60, decay=0.4, attack=0.06), t0)

    # ---------- nhac nen NHAC-041 (lap crossfade 2s) + mo dau NCH-021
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
    for (a, b, g) in [(53, 72, 0.66), (91, 110, 0.72)]:  # lac / bip dan duong
        duck[(tt_all >= a) & (tt_all < b)] = g
    duck = _movavg(duck, int(0.7 * SR))
    looped *= (0.34 * duck)[:, None]
    mix += looped
    add(_read_wav(ASSETS["mo"]), 0.15, 0.50)         # mo dau logo mu xe
    add(_read_wav(ASSETS["sfx161"]), 0.4, 0.55)      # mo man chuyen la
    add(_read_wav(ASSETS["sfx162"]), 3.4, 0.55)      # luat kich hoat
    add(_read_wav(ASSETS["sfx163"]), 53.4, 0.55)     # rac roi leo thang
    add(_read_wav(ASSETS["sfx163"]), 72.4, 0.42)
    add(_read_wav(ASSETS["sfx164"]), 156.4, 0.60)    # chot hai ket tap
    add(_read_wav(ASSETS["sfx162"]), 91.4, 0.42)     # nay y bip tim xe

    # ---------- tieng nen: gio rung + chim bai trai (ngoai), hum sanh (trong)
    wind = _movavg(rng.standard_normal(n), 140) * math.sqrt(140)
    outdoor = np.zeros(n)
    for (a, b) in [(0, 13), (100, 138), (147, 164)]:
        outdoor[(tt_all >= a) & (tt_all < b)] = 1.0
    outdoor = _movavg(outdoor, int(0.8 * SR))
    add(wind * outdoor * (0.5 + 0.5 * np.sin(2 * np.pi * tt_all / 11.0)) * 0.045, 0.0)
    hum = np.sin(2 * np.pi * 110 * tt_all) * 0.010 \
        + np.sin(2 * np.pi * 220 * tt_all) * 0.005
    add(hum * (1 - outdoor), 0.0)
    for tt in (1.2, 6.5, 104.0, 122.0, 150.0, 159.0):
        chirp(tt, 0.085, 3)

    # ---------- SFX theo canh
    thump(0.35, 0.38, 72); pop(0.5, 0.36, 620)                    # 1 cop mo
    for i in range(12):
        pop(0.55 + i * 0.17, 0.20, 480 + i * 36)
    yawn(1.5, 0.09); yawn(2.2, 0.08)
    arp(2.35, [784, 988, 1175], 0.12, 0.11)
    whoosh(3.6, 2.2, 0.13); ting(6.0, 0.11, 1760)                 # 2 leu noi cop
    ting(9.5, 0.10, 1318)
    whoosh(13.4, 3.2, 0.16); arp(14.6, [523, 659, 784, 1046, 1318], 0.17, 0.12)
    ting(18.5, 0.11, 2093)                                        # 3 hanh lang 3 tang
    pop(23.5, 0.34, 540); bell(25.2, 0.16); bell(29.5, 0.13)      # 4 le tan
    steps(24.2, 2.4, 0.10, rate=3.0, echo=0.5)
    rumble(34.8, 1.6, 0.22); rumble(38.6, 1.2, 0.17)              # 5 Bap doi
    arp(40.5, [659, 784, 988], 0.15, 0.10)
    steps(43.5, 8.5, 0.15, rate=3.6, echo=0.55)                   # 6 doan nhan phong
    cheer(50.5, 0.10)
    for tt in (54.0, 57.5, 60.5):                                 # 7 giong vong
        arp(tt, [880, 880], 0.42, 0.07)
    steps(55.0, 5.5, 0.09, rate=2.8, echo=0.7)
    for tt in (63.0, 66.5, 69.5):                                 # 8 het goi vong
        beep(tt, 0.05, count=1)
        arp(tt + 0.5, [784, 659], 0.4, 0.07)
    steps(72.6, 7.5, 0.13, rate=3.8, echo=0.65)                   # 9 buoc chan roi
    arp(79.0, [587, 523, 587], 0.2, 0.09)
    arp(82.0, [659, 784, 988], 0.16, 0.11); pop(86.0, 0.24, 560)  # 10 mui banh
    pop(88.5, 0.22, 640)
    for tt in (92.0, 94.6, 97.2):                                 # 11 bam bip
        beep(tt, 0.21, count=2)
    arp(99.0, [784, 988, 1318], 0.14, 0.11)
    for tt in (100.6, 103.2, 105.8, 108.2):                       # 12 lan theo bip
        beep(tt, 0.19, count=2)
    for i in range(12):
        pop(101.0 + i * 0.55, 0.16, 520 + i * 30)
    cheer(108.6, 0.14)
    thump(114.6, 0.42, 64); pop(114.75, 0.26, 420)                # 13 dong cop
    whoosh(115.2, 1.6, 0.12); arp(117.0, [988, 784, 659], 0.16, 0.10)
    steps(119.4, 3.4, 0.17, rate=4.6)                             # 14 le tan chay
    bell(122.6, 0.15)
    for i in range(6):
        card_flip(124.6 + i * 0.55, 0.13)
    arp(128.0, [784, 988], 0.16, 0.10)
    arp(130.0, [659, 784, 988, 784], 0.18, 0.11)                  # 15 phong an
    rumble(134.5, 1.1, 0.14)
    for tt in (139.0, 141.6, 144.2):                              # 16 bip thoi dau
        beep(tt, 0.20, count=2)
        for i in range(4):
            pop(tt + 0.45 + i * 0.16, 0.15, 600 + i * 70)
    crackle(147.3, 16.2, 0.13)                                    # 17-18 lua trai
    arp(149.0, [523, 659, 784], 0.18, 0.10)
    cheer(153.5, 0.11)
    for tt in (157.0, 159.6, 162.0):                              # 18 xe tren mu bip
        beep(tt, 0.18, count=2)
    arp(160.6, [659, 784, 988, 784], 0.16, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.6, 0.11, "pluck", decay=1.1), 161.2)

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
    seo = json.load(open(os.path.join(ROOT, "seo", "XE41.json"), encoding="utf-8"))
    seo["chapters"] = [{"time": f"{int(sc['start']) // 60}:{int(sc['start']) % 60:02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE41.mp4", "srt": "XE41.srt", "thumbnail": "XE41.jpg",
                    "seo_json": "XE41-seo.json", "qa": "QA.md",
                    "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE41.json",
                    "engine": "engine/render_xe41.py"}
    seo["note"] = ("SEO JSON từ seo/XE41.json, chapters đủ 18 cảnh; không bịa số "
                   "liệu tìm kiếm/CTR; khai báo made-for-kids/AI vẫn null chờ Tu")
    seo["voice_status"] = ("HOLD — chờ TTS tiếng Việt mux sau theo SRT (18 câu, "
                           "start+0,25s); bản này nhạc NHAC-041 + NCH-021 + "
                           "SFX-161..164 + synth, phụ đề đốt; chưa có giọng thoại")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(seo, f, ensure_ascii=False, indent=2)
    return path


def make_thumbnail(path):
    st = CampStage(bg_base("camp"))
    # hang sau cao: leu phai, xe + cop giua, khach chui len tren dau hang truoc
    st.tent(596, 968, 252, 268, open_k=0.9, t=3.0, glow=1.0)
    st.connector((356, 788), (492, 918), 3.0)
    st.scooter((362, 1036), 344, wheel=0.4)
    trunk_c = (224, 800)
    st.trunk_back(*trunk_c, glow=1.0)
    for i, (gx, gy, hh) in enumerate([(168, 826, 246), (238, 800, 272),
                                      (308, 830, 240)]):
        st.guest(i * 4, gx, gy, hh, expr="ngac", hand_l=(-0.44, 0.88),
                 hand_r=(0.44, 0.88), pack=True)
    st.trunk_front(*trunk_c)
    st.counter(498, 588, 12, done=True)
    st.sparkles(238, 640, 1.3, n=7, rad=124)
    # hang truoc thap hon: Tu / le tan / Na / Bap
    st.tu(112, 1198, 432, expr="ngac", hand_l=(-0.36, 0.50),
          hand_r=(0.46, 0.76), look=0.85, scarf=0.4)
    st.receptionist(304, 1196, 348, expr="cuoi", hand_l=(-0.40, 0.52),
                    hand_r=(0.44, 0.66), look=-0.7, tray=1.0)
    st.person("na", 482, 1194, 372, expr="ngac", hand_l=(-0.42, 0.80),
              hand_r=(0.40, 0.68), look=-0.6)
    st.person("bap", 634, 1196, 342, expr="cuoi", hand_l=(-0.36, 0.56),
              hand_r=(0.36, 0.56), look=0.6)
    st.cake_box(634, 1196 - 0.48 * 342, 148)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 100)
    for i, (txt, col) in enumerate((("LỀU 1 NGƯỜI", (255, 214, 64)),
                                    ("CHỨA CẢ", (255, 255, 255)),
                                    ("ĐOÀN 12!", (140, 235, 200)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE41", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "12 người chui ra khỏi cốp xe!"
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
            [1.8, 8, 18, 28, 38, 48, 57, 67, 76, 86, 95, 105, 114, 124,
             133, 142, 152, 160]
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
