"""Render tron tap XE45 "Dot lua bang bien so" (165s, 18 canh, kich-ban/XE45.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE37).
Gag: doc so nao tren bien so thi so do toa nhiet dung tung ay phut: so 8 do ruc
ham sup, bien Tu toan 0/1 nhiet it, Bap doc so 9, ca doan xep xe doc so 1 noi
tiep thanh lo lua dai, Bap doc so dien thoai tren thuc don lam ca doi sang ruc.
Am thanh: NHAC-045 + SFX-177..180 ke thua xe45 + SFX synth xeo xeo/soi sup/
tieng so nong/clink muoi/hup sup/de men/gio co/chuong dien thoai.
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

_font_cache = {}
_orig_truetype = ImageFont.truetype
def _truetype_cached(font, size, *a, **k):
    key = (font, int(size))
    if key not in _font_cache:
        _font_cache[key] = _orig_truetype(font, int(size), *a, **k)
    return _font_cache[key]
ImageFont.truetype = _truetype_cached
_orig_tu_sprite, _orig_person_sprite, _orig_scooter_sprite = \
    B.tu_sprite, B.person_sprite, B.scooter_sprite
B.tu_sprite = lambda h, e, po, blink=0, look=0.0, leg=0.0, squash=1.0, wheel=0.0: \
    _orig_tu_sprite(h, e, po, blink, look, leg, round(squash / 0.035) * 0.035, 0.0)
B.person_sprite = lambda kind, h, e, po, blink=0, look=0.0, leg=0.0, squash=1.0: \
    _orig_person_sprite(kind, h, e, po, blink, look, leg, round(squash / 0.035) * 0.035)
B.scooter_sprite = lambda length, wheel=0.0: _orig_scooter_sprite(length, 0.0)
def _apply_camera_fast(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))) \
              .resize((W, H), Image.BICUBIC)
B.apply_camera = _apply_camera_fast

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE45.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Chủ quán ăn": (120, 230, 170)}
RED = (232, 64, 64, 255)
HOT = (255, 84, 36, 255)
EMBER = (255, 150, 40, 255)
CREAM = (255, 248, 230, 255)
GREEN = (64, 190, 110, 255)
TEAL = (13, 178, 160, 255)
SOUP = (245, 150, 70, 255)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="sunset"):
    """sunset: doi co hoang hon | camp: bai trai chang vang | night: chan doi dem sao."""
    def make():
        img = Image.new("RGB", (W, H), (40, 40, 90))
        d = ImageDraw.Draw(img, "RGBA")

        def rr(x0, y0, x1, y1, r, fill, outline=OUTLINE, ow=3):
            d.rounded_rectangle([D(x0), D(y0), D(x1), D(y1)], radius=D(r),
                                fill=fill, outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=OUTLINE, ow=3):
            d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def sign(cx, cy, txt, fill, size=32):
            f = ImageFont.truetype(FONT_B, int(size * S))
            tw = d.textlength(txt, font=f) / S
            rr(cx - tw / 2 - 24, cy - size * 0.85, cx + tw / 2 + 24,
               cy + size * 0.85, 16, fill, OUTLINE, 3)
            d.text((D(cx), D(cy)), txt, font=f, anchor="mm",
                   fill=(255, 255, 255, 255))

        skies = {"sunset": ((86, 70, 150), (250, 150, 90)),
                 "camp": ((38, 44, 104), (150, 96, 140)),
                 "night": ((16, 24, 66), (52, 62, 116))}
        top_c, bot_c = skies[variant]
        for i in range(24):
            k = i / 23
            c = tuple(int(lerp(top_c[j], bot_c[j], k)) for j in range(3))
            d.rectangle([0, int(D(880) * i / 24), W, int(D(880) * (i + 1) / 24) + 1],
                        fill=c)
        if variant == "sunset":  # mat troi lan + may hong
            el(520, 430, 700, 610, (255, 190, 90, 90), outline=None)
            el(552, 462, 668, 578, (255, 214, 110, 255), (255, 160, 60, 255), 3)
            for (x, y, s) in ((120, 300, 1.0), (330, 210, 0.8), (590, 330, 0.7)):
                for (dx, dy, r) in ((-52, 8, 34), (0, -12, 46), (54, 8, 36)):
                    el(x + (dx - r) * s, y + (dy - r * 0.62) * s,
                       x + (dx + r) * s, y + (dy + r * 0.62) * s,
                       (255, 196, 170, 225), outline=None)
        else:  # sao + trang
            for i in range(52):
                x = (i * 167 + 40) % 700 + 10
                y = (i * 89) % 460 + 36
                r = 2.5 + (i % 3)
                el(x - r, y - r, x + r, y + r, (255, 246, 205, 225), outline=None)
            mx, my, mr = (616, 400, 46) if variant == "camp" else (104, 392, 52)
            el(mx - mr - 24, my - mr - 24, mx + mr + 24, my + mr + 24,
               (255, 240, 180, 46), outline=None)
            el(mx - mr, my - mr, mx + mr, my + mr, (255, 242, 196, 255), OUTLINE, 3)
            for (dx, dy, r) in ((-16, -10, 10), (14, 12, 12), (20, -20, 7)):
                el(mx + dx - r, my + dy - r, mx + dx + r, my + dy + r,
                   (238, 222, 168, 255), outline=None)
        # doi xa + cay thong hai ben
        d.polygon([(D(-40), D(900)), (D(190), D(650)), (D(430), D(900))],
                  fill=(44, 110, 84, 255) if variant == "sunset" else (30, 84, 74, 255),
                  outline=OUTLINE)
        d.polygon([(D(300), D(900)), (D(560), D(622)), (D(770), D(900))],
                  fill=(54, 128, 92, 255) if variant == "sunset" else (36, 96, 82, 255),
                  outline=OUTLINE)
        for (x, base, s) in ((44, 900, 1.15), (676, 900, 1.3), (120, 884, 0.8),
                             (606, 880, 0.75)):
            d.rectangle([D(x - 9 * s), D(base - 70 * s), D(x + 9 * s), D(base)],
                        fill=(110, 76, 48, 255), outline=OUTLINE, width=2)
            for i in range(3):
                wdt = (64 - i * 15) * s
                yb = base - (52 + i * 62) * s
                d.polygon([(D(x - wdt), D(yb)), (D(x), D(yb - 92 * s)),
                           (D(x + wdt), D(yb))],
                          fill=(38, 128, 84, 255) if variant == "sunset"
                          else (28, 102, 78, 255), outline=OUTLINE)
        if variant == "camp":  # leu trai + day den
            for (x, col) in ((108, (245, 150, 60, 255)), (612, (64, 170, 200, 255))):
                d.polygon([(D(x - 92), D(902)), (D(x), D(742)), (D(x + 92), D(902))],
                          fill=col, outline=OUTLINE)
                d.polygon([(D(x - 36), D(902)), (D(x), D(806)), (D(x + 36), D(902))],
                          fill=(52, 48, 72, 255), outline=OUTLINE)
                d.line([(D(x), D(742)), (D(x), D(902))], fill=OUTLINE, width=3)
            d.line([(0, D(330)), (360, D(382)), (W, D(330))], fill=OUTLINE, width=3)
            for i in range(7):
                x = 52 + i * 102
                y = 356 + int(26 * math.sin(i / 6 * math.pi))
                col = ((255, 198, 26, 255), (232, 64, 64, 255),
                       (64, 200, 180, 255))[i % 3]
                d.line([(D(x), D(y - 14)), (D(x), D(y + 4))], fill=OUTLINE, width=3)
                el(x - 15, y + 4, x + 15, y + 38, col, OUTLINE, 2)
                el(x - 24, y - 4, x + 24, y + 46, col[:3] + (52,), outline=None)
            sign(360, 158, "BÃI TRẠI ĐỒI CỎ", (24, 120, 84, 255), 32)
        elif variant == "night":  # quan an chan doi ben phai
            rr(508, 640, 712, 902, 12, (122, 84, 52, 255), OUTLINE, 3)
            for i in range(4):
                col = RED if i % 2 else CREAM
                xa = 492 + i * 60
                d.polygon([(D(xa), D(640)), (D(xa + 60), D(640)),
                           (D(xa + 48), D(706)), (D(xa + 12), D(706))],
                          fill=col, outline=OUTLINE)
            rr(528, 742, 692, 902, 10, (255, 226, 160, 255), OUTLINE, 3)
            f = ImageFont.truetype(FONT_B, int(30 * S))
            d.text((D(610), D(782)), "QUÁN ĂN", font=f, anchor="mm",
                   fill=(196, 44, 44, 255))
            for i in range(3):
                bx = 556 + i * 54
                el(bx - 20, 822, bx + 20, 850, (255, 255, 255, 255), OUTLINE, 2)
                el(bx - 14, 826, bx + 14, 844, SOUP, outline=None)
            sign(250, 158, "CHÂN ĐỒI CỎ", (13, 110, 130, 255), 32)
        else:
            sign(250, 158, "ĐỒI CỎ CẮM TRẠI", (196, 84, 40, 255), 32)
        # mat co
        d.rectangle([0, D(900), W, H],
                    fill=(84, 168, 92, 255) if variant == "sunset"
                    else (52, 128, 82, 255))
        d.polygon([(D(190), D(900)), (D(540), D(900)), (D(700), H), (D(30), H)],
                  fill=(104, 188, 104, 255) if variant == "sunset"
                  else (66, 146, 94, 255), outline=None)
        for i in range(30):  # co + hoa dai
            x = (i * 149) % 700 + 12
            y = 924 + (i * 67) % 320
            d.line([(D(x), D(y)), (D(x - 6), D(y - 24))],
                   fill=(120, 220, 130, 255), width=4)
            d.line([(D(x), D(y)), (D(x + 7), D(y - 26))],
                   fill=(92, 200, 116, 255), width=4)
            if i % 5 == 0:
                el(x + 12, y - 30, x + 26, y - 16,
                   ((255, 214, 64, 255), (255, 150, 190, 255))[i % 2], OUTLINE, 1)
        for i in range(6):  # da trai
            x = 60 + i * 122
            el(x, 1096 + (i % 2) * 52, x + 44, 1122 + (i % 2) * 52,
               (150, 158, 168, 255), OUTLINE, 2)
        return img.convert("RGBA")
    return B.cached((f"bg45{variant}",), make)


# ---------------------------------------------------------------- dao cu
def alpha_ellipses(st, ellipses):
    """Ve ellipse alpha that (blend) bang overlay, khong de alpha len anh RGBA."""
    ov = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    for (x0, y0, x1, y1, col) in ellipses:
        d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=col)
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")


def steam(st, cx, cy, t, n=3, s=1.0):
    ell = []
    for i in range(n):
        k = (t * 0.55 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 36 * s + math.sin(t * 3 + i * 2) * 9
        y = cy - k * 104 * s
        r = (14 + 17 * k) * s
        ell.append((x - r, y - r * 0.72, x + r, y + r * 0.72,
                    (255, 255, 255, int(165 * (1 - k * 0.72)))))
    alpha_ellipses(st, ell)


def heat_waves(st, cx, cy, t, heat=1.0, w=180, n=4):
    """Song nhiet uon luon bay len tu so nong."""
    if heat < 0.04:
        return
    for i in range(n):
        x0 = cx + (i - (n - 1) / 2) * (w / max(n - 1, 1))
        pts = []
        for j in range(13):
            k = j / 12
            pts.append((x0 + math.sin(k * 7 - t * 8 + i * 1.7) * 13 * k,
                        cy - k * (86 + 70 * heat)))
        st.line(pts, (255, 150, 60, int(90 + 140 * heat)), 7)
        k = (t * 0.9 + i / n) % 1.0  # tia lua nho
        sx, sy = pts[int(k * 12)]
        st.el(sx - 5, sy - 5, sx + 5, sy + 5,
              (255, 200, 80, int(235 * heat * (1 - k))), outline=None)


def plate(st, cx, cy, w, digits, t, hot=(), heat=1.0, label=None):
    """Bien so lon: so duoc doc do ruc nhu than + hao quang + song nhiet.
    hot = chi so ky tu dang nong."""
    h = w * 0.42
    pulse = 0.5 + 0.5 * math.sin(t * 6.4)
    if heat > 0.04 and hot:
        alpha_ellipses(st, [(cx - w * 0.62 * r, cy - h * 0.95 * r,
                             cx + w * 0.62 * r, cy + h * 0.95 * r,
                             (255, 110, 40, int(a * heat * (0.7 + 0.5 * pulse))))
                            for r, a in ((1.34, 40), (1.16, 62))])
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.20,
          (255, 252, 244, 255), OUTLINE, 4)
    st.rr(cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 - 12, cy + h / 2 - 12,
          h * 0.14, None, (52, 84, 150, 255), 3)
    for sgn in (-1, 1):  # oc vit
        st.el(cx + sgn * (w / 2 - 26) - 7, cy - 7, cx + sgn * (w / 2 - 26) + 7,
              cy + 7, (150, 160, 175, 255), OUTLINE, 2)
    size = h * 0.72
    while size > 18 and st.text_w(digits, size) > w - 76:
        size -= 3
    tw = st.text_w(digits, size)
    x = cx - tw / 2
    for i, ch in enumerate(digits):
        cw = st.text_w(ch, size)
        if i in hot and heat > 0.04:
            alpha_ellipses(st, [(x + cw / 2 - cw * 0.85, cy - size * 0.62,
                                 x + cw / 2 + cw * 0.85, cy + size * 0.62,
                                 (255, 120, 40,
                                  int(120 * heat * (0.65 + 0.55 * pulse))))])
            col = (255, int(70 + 60 * (1 - heat)), 30, 255)
            st.text(x + cw / 2, cy + 2, ch, size * (1 + 0.07 * pulse * heat),
                    col, stroke=2)
            heat_waves(st, x + cw / 2, cy - h / 2 - 6, t + i * 0.4,
                       heat=heat, w=cw * 0.9, n=2)
        else:
            st.text(x + cw / 2, cy + 2, ch, size, (24, 36, 72, 255))
        x += cw
    if label:
        st.text(cx, cy + h / 2 + 30, label, 27, (255, 240, 205, 255), stroke=3)


def soup_pot(st, cx, base, t, s=1.0, boil=1.0, ladle=True):
    """Noi sup lon: mat sup soi bong bong, hoi, muoi canh, chan ke."""
    w, h = 250 * s, 150 * s
    top = base - h
    for sgn in (-1, 1):  # chan ke + quai
        st.line([(cx + sgn * w * 0.34, base - 6), (cx + sgn * w * 0.44, base + 26 * s)],
                (70, 60, 54, 255), max(5, int(11 * s)))
        st.arc(cx + sgn * w * 0.52 - 26 * s, top + 26 * s,
               cx + sgn * w * 0.52 + 26 * s, top + 82 * s,
               90 if sgn < 0 else 270, 270 if sgn < 0 else 450,
               (90, 100, 118, 255), max(5, int(10 * s)))
    steam(st, cx, top - 30 * s, t, n=3, s=(0.5 + 0.7 * boil) * s)
    if ladle:  # muoi canh quay tron
        a = t * 2.2
        lx, ly = cx + math.cos(a) * w * 0.22, top - 8 * s
        st.line([(lx, ly), (lx + 66 * s, ly - 108 * s)], (150, 160, 175, 255),
                max(5, int(11 * s)))
        st.el(lx - 24 * s, ly - 12 * s, lx + 24 * s, ly + 16 * s,
              (205, 216, 228, 255), OUTLINE, 2)
    st.poly([(cx - w / 2, top), (cx + w / 2, top), (cx + w * 0.40, base),
             (cx - w * 0.40, base)], (84, 96, 118, 255), OUTLINE)
    st.line([(cx - w * 0.465, top + h * 0.34), (cx + w * 0.465, top + h * 0.34)],
            (64, 76, 98, 255), max(4, int(9 * s)))
    st.text(cx, top + h * 0.66, "SÚP", max(20, int(40 * s)), (255, 226, 160, 255))
    st.el(cx - w / 2, top - h * 0.20, cx + w / 2, top + h * 0.16, SOUP, OUTLINE, 3)
    st.el(cx - w * 0.36, top - h * 0.15, cx + w * 0.08, top + h * 0.05,
          (255, 196, 116, 255), outline=None)
    for i in range(7):  # bong bong soi / rau cu noi
        bx = cx - w * 0.38 + (i * 53 % int(w * 0.76))
        by = top - h * 0.04 + ((i * 29) % 3 - 1) * h * 0.05
        if i % 3 == 2:
            st.el(bx - 15 * s, by - 10 * s, bx + 15 * s, by + 10 * s,
                  (255, 170, 80, 255), OUTLINE, 2)  # ca rot
        elif i % 3 == 1:
            st.el(bx - 13 * s, by - 9 * s, bx + 13 * s, by + 9 * s,
                  GREEN, OUTLINE, 2)
        else:
            k = (t * (0.8 + boil) + i / 7) % 1.0
            r = (7 + 15 * k * boil + 4) * s
            st.el(bx - r, by - r * 0.7, bx + r, by + r * 0.7,
                  (255, 226, 170, int(120 + 110 * boil)), OUTLINE, 2)


def bowl(st, cx, cy, t, s=1.0):
    steam(st, cx, cy - 44 * s, t, n=2, s=0.55 * s)
    st.poly([(cx - 62 * s, cy - 20 * s), (cx + 62 * s, cy - 20 * s),
             (cx + 38 * s, cy + 34 * s), (cx - 38 * s, cy + 34 * s)],
            (255, 255, 255, 255), OUTLINE)
    st.el(cx - 62 * s, cy - 36 * s, cx + 62 * s, cy - 6 * s, SOUP, OUTLINE, 2)
    st.line([(cx + 10 * s, cy - 30 * s), (cx + 66 * s, cy - 78 * s)],
            (140, 96, 58, 255), max(4, int(8 * s)))


def timer_clock(st, cx, cy, t, minutes, heat=1.0, s=1.0):
    """Dong ho dem phut nhiet: kim quay, so phut lon."""
    r = 72 * s
    alpha_ellipses(st, [(cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14,
                         (255, 130, 50, int(70 * heat)))])
    st.el(cx - r, cy - r, cx + r, cy + r, CREAM, OUTLINE, 4)
    for i in range(12):
        a = i * math.pi / 6
        st.line([(cx + math.cos(a) * r * 0.84, cy + math.sin(a) * r * 0.84),
                 (cx + math.cos(a) * r * 0.95, cy + math.sin(a) * r * 0.95)],
                OUTLINE, 4)
    a = -math.pi / 2 + (t % 8) / 8 * math.pi * 2
    st.line([(cx, cy), (cx + math.cos(a) * r * 0.72, cy + math.sin(a) * r * 0.72)],
            HOT, 9)
    st.el(cx - 10, cy - 10, cx + 10, cy + 10, OUTLINE, outline=None)
    st.text(cx, cy + r * 0.48, f"{minutes} PHÚT", int(30 * s), (196, 44, 44, 255))


def scooter_plate(st, cx, base, L, t, digits="29-A8", hot=(), heat=1.0):
    """Xe tay ga + bien so nho sau xe phat nhiet (bien lon ve rieng khi can doc)."""
    bob = math.sin(t * 3.4 + cx) * 2.2
    st.scooter(cx, base + bob, L, t=t)
    px, py = cx - 0.47 * L, base + bob - 0.34 * L
    plate(st, px, py, 0.42 * L, digits, t, hot=hot, heat=heat)


def row_scooters(st, t, base, active, heat=1.0, L=216):
    """Hang 3 xe doan, bien so 1 sang lan luot theo active (0..2, -1 tat)."""
    for i, cx in enumerate((150, 372, 594)):
        on = 1.0 if i == active else (0.45 if active > i else 0.0)
        scooter_plate(st, cx, base, L, t + i * 1.3, digits=f"1{i}-01",
                      hot=(0, 3) if on else (), heat=heat * on)
        if i == active:
            st.bubble(cx, base - L - 58 + math.sin(t * 4 + i) * 6, "1!",
                      size=34, fill=(255, 226, 190, 255), tcol=(196, 44, 44, 255))


def owner(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0, menu=0.0):
    """Chu quan an = tho + tap de kem + bang do + thuc don cam tay."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.3), look=look, squash=squash)
    st.rr(gx - h * 0.15, gy - h * 0.65, gx + h * 0.15, gy - h * 0.24, 14,
          CREAM, OUTLINE, 3)
    st.rr(gx - h * 0.10, gy - h * 0.43, gx + h * 0.10, gy - h * 0.29, 8,
          (245, 232, 205, 255), OUTLINE, 2)
    st.line([(gx - h * 0.15, gy - h * 0.60), (gx + h * 0.15, gy - h * 0.60)],
            RED, 7)
    top = gy - h * squash
    hw = h * 0.245
    st.d.pieslice([D(gx - hw), D(top - h * 0.09), D(gx + hw), D(top + h * 0.17)],
                  start=180, end=360, fill=(255, 255, 255, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - hw, top + h * 0.015, gx + hw, top + h * 0.075, 10, RED, OUTLINE, 2)
    if menu > 0.03:
        sgn = 1 if look >= 0 else -1
        mx, my = gx + sgn * h * 0.40, gy - h * 0.52 + math.sin(t * 3.6) * 6
        st.rr(mx - 58, my - 76, mx + 58, my + 76, 12, CREAM, OUTLINE, 3)
        st.text(mx, my - 46, "THỰC ĐƠN", 24, (196, 44, 44, 255))
        for i, lab in enumerate(("SÚP NÓNG", "CƠM CHIÊN", "TRÀ ĐÁ")):
            st.text(mx, my - 8 + i * 34, lab, 21, (24, 28, 40, 255))


def menu_phone(st, cx, cy, t, hot_upto=-1, heat=1.0, w=420):
    """Thuc don lon + so dien thoai dat mon, tung so sang khi Bap doc."""
    h = w * 0.80
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 26, CREAM, OUTLINE, 4)
    tsize = 32
    while tsize > 18 and st.text_w("THỰC ĐƠN QUÁN ĂN", tsize) > w - 28:
        tsize -= 2
    st.text(cx, cy - h / 2 + 42, "THỰC ĐƠN QUÁN ĂN", tsize, (196, 44, 44, 255))
    for i, (lab, pr) in enumerate((("SÚP NÓNG", "30K"), ("CƠM CHIÊN", "35K"),
                                   ("GÀ NƯỚNG", "45K"))):
        y = cy - h / 2 + 100 + i * 44
        st.text(cx - w / 2 + 34, y, lab, 28, (24, 28, 40, 255), anchor="lm")
        st.text(cx + w / 2 - 34, y, pr, 28, (24, 120, 84, 255), anchor="rm")
    st.line([(cx - w / 2 + 28, cy + h / 2 - 92), (cx + w / 2 - 28, cy + h / 2 - 92)],
            OUTLINE, 3)
    st.text(cx, cy + h / 2 - 66, "ĐẶT MÓN:", 26, (24, 28, 40, 255))
    digits = "0909 8888"
    size = 52
    while size > 24 and st.text_w(digits, size) > w - 44:
        size -= 3
    tw = st.text_w(digits, size)
    x = cx - tw / 2
    for i, ch in enumerate(digits):
        cw = st.text_w(ch, size)
        if i <= hot_upto and ch.isdigit():
            pulse = 0.5 + 0.5 * math.sin(t * 7 + i)
            alpha_ellipses(st, [(x + cw / 2 - cw * 0.8, cy + h / 2 - 52,
                                 x + cw / 2 + cw * 0.8, cy + h / 2 + 2,
                                 (255, 120, 40,
                                  int(130 * heat * (0.6 + 0.6 * pulse))))])
            st.text(x + cw / 2, cy + h / 2 - 26, ch, size * 1.06, HOT, stroke=2)
            heat_waves(st, x + cw / 2, cy + h / 2 - 56, t + i * 0.3,
                       heat=heat * 0.20, w=cw * 0.8, n=2)
        else:
            st.text(x + cw / 2, cy + h / 2 - 26, ch, size, (24, 36, 72, 255))
        x += cw


def phone_ring(st, cx, cy, t, s=1.0):
    """Dien thoai reo: man hinh don hang + song chuong."""
    wob = math.sin(t * 26) * 4
    st.rr(cx - 52 * s + wob, cy - 96 * s, cx + 52 * s + wob, cy + 96 * s, 18 * s,
          (36, 42, 60, 255), OUTLINE, 3)
    st.rr(cx - 40 * s + wob, cy - 76 * s, cx + 40 * s + wob, cy + 62 * s, 10 * s,
          (190, 240, 220, 255), outline=None)
    st.check_mark(cx + wob, cy - 22 * s, ok=True, s=0.85 * s)
    st.text(cx + wob, cy + 34 * s, "ĐƠN TỚI!", int(21 * s), (24, 110, 64, 255))
    st.el(cx - 8 * s + wob, cy + 74 * s, cx + 8 * s + wob, cy + 88 * s,
          (160, 170, 190, 255), outline=None)
    st.sound_waves(cx, cy - 40 * s, t, col=(120, 230, 170), n=3, big=s)


def glow_hill(st, t, heat=1.0):
    """Ca doi sang ruc nhu san khau: hao quang do + tia sang + so bay."""
    pulse = 0.5 + 0.5 * math.sin(t * 5.2)
    alpha_ellipses(st, [(-160, 300, 880, 1160,
                         (255, 110, 40, int(64 * heat * (0.7 + 0.5 * pulse))))])
    for i in range(9):
        a = math.pi * (0.08 + i * 0.105)
        x1, y1 = 360 + math.cos(a) * 430, 1010 - math.sin(a) * 560
        st.line([(360, 1010), (x1, y1)],
                (255, 190, 80, int(90 * heat * (0.5 + 0.5 * math.sin(t * 6 + i)))),
                10)
    for i in range(8):  # con so bay len
        k = (t * 0.34 + i / 8) % 1.0
        x = 70 + (i * 173) % 580 + math.sin(t * 3 + i * 2) * 16
        y = lerp(980, 430, k)
        st.text(x, y, str((i * 3 + 8) % 10), 44 + 18 * math.sin(k * math.pi),
                (255, 170, 60, int(235 * heat * (1 - k * 0.55))), stroke=3)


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


def fireflies(st, t, n=14, y0=460, y1=980):
    for i in range(n):
        k = (t * 0.16 + i / n) % 1.0
        x = 36 + ((i * 173) % 648) + math.sin(t * 2.1 + i * 2.3) * 22
        y = lerp(y1, y0, k) + math.cos(t * 2.8 + i) * 14
        a = int(120 + 110 * math.sin(t * 4.4 + i * 1.9))
        st.el(x - 9, y - 9, x + 9, y + 9, (255, 236, 140, max(30, a // 3)),
              outline=None)
        st.el(x - 4, y - 4, x + 4, y + 4, (255, 246, 180, max(60, a)),
              outline=None)


def music_notes(st, cx, cy, t, n=5):
    for i in range(n):
        k = (t * 0.45 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * 74 + math.sin(t * 2.6 + i * 2) * 12
        y = cy - k * 150
        st.text(x, y, "♪" if i % 2 else "♫", 40,
                (255, 214, 120, int(235 * (1 - k * 0.5))), stroke=3)


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 690, 1.10), (364, 684, 1.18))
CAM[15] = ((360, 700, 1.04), (360, 692, 1.10))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (14, 15):  # may rung khi ca doi sang ruc
        cx += math.sin(t * 17) * 2.6
        cy += math.cos(t * 21) * 1.8
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "sunset" if sn <= 6 else "camp" if sn <= 12 else "night"
    st = Stage(_bg(variant))
    gy = 1052
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    if sn == 1:  # hook 3s: so 8 do ruc, noi sup bat dau soi
        heat = seg(lt, 0.1, 0.9)
        scooter_plate(st, 540, gy - 66, 330, t, digits="29-A8", hot=(4,),
                      heat=heat)
        plate(st, 496, 478, 336, "29-A8", t, hot=(4,), heat=heat,
              label="SỐ 8 NÓNG NHƯ THAN!")
        soup_pot(st, 428, gy + 16, t, s=0.86, boil=0.35 + 0.65 * heat)
        st.tu(152, gy + bob, 448, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "SỐ 8 ĐỎ RỰC NHƯ THAN!", 48, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na giai thich luat: doc so nao nong tung ay phut
        plate(st, 492, 452, 360, "29-A8", t, hot=(4,), heat=1.0)
        timer_clock(st, 600, 616, t, 8, heat=1.0, s=0.92)
        scooter_plate(st, 566, gy - 52, 262, t, digits="29-A8", hot=(4,), heat=0.9)
        soup_pot(st, 428, gy + 18, t, s=0.82, boil=1.0)
        st.person("na", 108, gy, 384, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(300, gy, 368, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "ĐỌC SỐ NÀO, NÓNG TỪNG ẤY PHÚT!", 42, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 3:  # Tu: dot lua bang bien so, khoi can cui
        glow_hill(st, t, heat=0.45)
        plate(st, 500, 462, 348, "29-A8", t, hot=(4,), heat=1.0)
        scooter_plate(st, 562, gy - 56, 282, t, digits="29-A8", hot=(4,), heat=0.9)
        soup_pot(st, 424, gy + 18, t, s=0.88, boil=1.0)
        st.tu(168, gy + bob, 436, expr="tit", pose="cheer", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        hearts(st, 300, 560, t, n=4)
        badge(360, 252, "ĐỐT LỬA BẰNG BIỂN SỐ!", 48, (196, 84, 40, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 4:  # Bap muc sup, an nhanh truoc khi so 8 nguoi
        heat = 1.0 - 0.55 * seg(lt, 1.0, 9.0)
        plate(st, 496, 452, 340, "29-A8", t, hot=(4,), heat=heat)
        timer_clock(st, 600, 590, t, max(1, 8 - int(lt // 1.4)), heat=heat, s=0.9)
        soup_pot(st, 430, gy + 18, t, s=0.95, boil=0.45 + 0.55 * heat)
        st.person("bap", 128, gy, 400, expr="tit", pose="eat", blink=0,
                  look=0.9, squash=laugh_sq(1))
        bowl(st, 252, gy - 268, t, s=0.95)
        st.tu(606, gy, 336, expr="tit", pose="eat", blink=0, look=-0.9,
              squash=laugh_sq(), t=t)
        badge(360, 252, "ĂN NHANH KẺO HẾT NHIỆT!", 46, (245, 150, 30, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 5:  # Na soi bien Tu: toan 0 va 1, nhiet it
        plate(st, 486, 468, 372, "10-01", t, hot=(0, 3), heat=0.30)
        # kinh lup soi so 1
        mx, my = 596, 468 + math.sin(t * 2.6) * 10
        st.el(mx - 62, my - 62, mx + 62, my + 62, (190, 230, 255, 90),
              (90, 100, 118, 255), 9)
        st.line([(mx + 44, my + 44), (mx + 96, my + 104)], (140, 96, 58, 255), 15)
        st.text(mx, my + 2, "1", 64, HOT, stroke=2)
        scooter_plate(st, 566, gy - 52, 268, t, digits="10-01", hot=(0, 3),
                      heat=0.3)
        soup_pot(st, 402, gy + 18, t, s=0.88, boil=0.35)
        st.person("na", 118, gy, 380, expr="lo", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(288, gy, 384, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.9, t=t)
        st.sweat(288, gy - 420, t, n=3)
        badge(360, 252, "BIỂN TÚ TOÀN 0 VÀ 1!", 48, (90, 110, 200, 255),
              pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 6:  # noi sup lon nguoi, so 1 nong 1 phut khong du
        plate(st, 500, 448, 330, "10-01", t, hot=(0,), heat=0.22)
        timer_clock(st, 600, 606, t, 1, heat=0.25, s=0.9)
        soup_pot(st, 452, gy + 22, t, s=1.28, boil=0.16)
        st.text(446, gy - 392, "NGUỘI DẦN…", 32, (170, 205, 245, 255), stroke=3)
        st.tu(150, gy, 428, expr="lo", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        st.sweat(150, gy - 462, t, n=4)
        badge(360, 252, "SỐ 1 NÓNG 1 PHÚT KHÔNG ĐỦ!", 44, (90, 110, 200, 255),
              pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 7:  # Bap doc so 9, sup soi tro lai
        heat = seg(lt, 0.6, 2.2)
        plate(st, 496, 452, 348, "29-A9", t, hot=(4,), heat=heat)
        timer_clock(st, 600, 610, t, 9, heat=heat, s=0.9)
        scooter_plate(st, 566, gy - 56, 280, t, digits="29-A9", hot=(4,),
                      heat=heat)
        soup_pot(st, 406, gy + 18, t, s=0.95, boil=0.2 + 0.8 * heat)
        st.person("bap", 114, gy + bob, 404, expr="tit", pose="point_up",
                  blink=0, look=1.0, squash=laugh_sq(1))
        st.tu(332, gy, 344, expr="tit", pose="cheer", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        badge(360, 252, "XE BẮP CÓ SỐ 9!", 50, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 8:  # Na: xep xe ca doan, doc so 1 noi tiep
        active = int(lt // 2.6) % 3
        row_scooters(st, t, 852, active, heat=1.0)
        soup_pot(st, 500, gy + 20, t, s=0.78, boil=0.85)
        st.person("na", 104, gy, 372, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(292, gy, 360, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "XẾP XE NỐI NHIỆT NÀO!", 48, (24, 140, 92, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 9:  # moi xe mot phut, lo lua dai
        active = int(lt // 1.7) % 3
        glow_hill(st, t, heat=0.5)
        row_scooters(st, t, 852, active, heat=1.0)
        soup_pot(st, 536, gy + 20, t, s=0.80, boil=1.0)
        st.tu(150, gy + bob, 408, expr="tit", pose="cheer", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        st.sparkles(486, gy - 300, t, n=8, rad=130)
        badge(360, 252, "MỖI XE MỘT PHÚT NHIỆT!", 46, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 10:  # doc so noi tiep vui nhu hat dong ca
        active = int(lt // 1.15) % 3
        row_scooters(st, t, 852, active, heat=1.0)
        music_notes(st, 460, 520, t, n=5)
        soup_pot(st, 512, gy + 20, t, s=0.84, boil=0.95)
        st.person("bap", 112, gy + bob, 388, expr="tit", pose="cheer", blink=0,
                  look=1.0, squash=laugh_sq(1))
        st.tu(310, gy, 360, expr="tit", pose="wave_a", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        badge(360, 252, "ĐỌC SỐ NHƯ HÁT ĐỒNG CA!", 46, (196, 84, 40, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 11:  # chu quan chay len xem, tuong san khau ca nhac
        glow_hill(st, t, heat=0.55)
        row_scooters(st, t, 852, int(lt // 1.7) % 3, heat=0.9, L=200)
        step = abs(math.sin(t * 6.0)) * 9
        ox = lerp(700, 580, seg(lt, 0.2, 3.2))
        owner(st, ox, gy - step, 362, "ngac", "run", t, look=-1.0, menu=1.0)
        soup_pot(st, 440, gy + 20, t, s=0.80, boil=0.95)
        st.tu(152, gy, 396, expr="ngac", pose="wide",
              blink=blink_at(t), look=1.0, t=t)
        badge(360, 252, "SÂN KHẤU CA NHẠC À?!", 48, (196, 44, 44, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 12:  # sup chin, an duoi sao, bien nguoi dan
        fireflies(st, t, n=12)
        heat = 0.55 - 0.4 * seg(lt, 1.0, 8.0)
        plate(st, 512, 452, 320, "10-01", t, hot=(0, 3), heat=heat)
        soup_pot(st, 500, gy + 18, t, s=0.9, boil=0.55)
        st.person("na", 104, gy, 372, expr="tit", pose="eat", blink=0,
                  look=0.9, squash=laugh_sq(2))
        bowl(st, 232, gy - 262, t, s=0.92)
        st.tu(336, gy, 372, expr="tit", pose="eat", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        hearts(st, 300, 560, t, n=5)
        badge(360, 252, "SÚP CHÍN RỒI!", 52, (46, 160, 90, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 13:  # Tu ghi so, Bap nhin thuc don mat sang
        fireflies(st, t, n=10)
        menu_phone(st, 516, 486, t, hot_upto=-1, w=372)
        soup_pot(st, 596, gy + 18, t, s=0.70, boil=0.4)
        st.tu(150, gy, 420, expr="cuoi", pose="give",
              blink=blink_at(t), look=1.0, t=t)
        # so tay + but
        st.rr(238, gy - 330, 338, gy - 196, 12, CREAM, OUTLINE, 3)
        st.line([(288, gy - 330), (288, gy - 196)], OUTLINE, 3)
        for i in range(3):
            st.line([(252, gy - 292 + i * 34), (278, gy - 292 + i * 34)],
                    (90, 110, 170, 255), 5)
            st.line([(300, gy - 292 + i * 34), (326, gy - 292 + i * 34)],
                    (90, 110, 170, 255), 5)
        st.line([(322, gy - 356), (356, gy - 268)], (245, 170, 40, 255), 13)
        st.person("bap", 452, gy, 348, expr="ngac", pose="point_up",
                  blink=blink_at(t, 0.15), look=-0.6)
        st.sparkles(452, gy - 400, t, n=6, rad=70)
        badge(360, 252, "GHI SỔ: MANG BIỂN SỐ ĐẸP!", 44, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 14:  # Bap doc so dien thoai, tung so do ruc
        upto = int(seg(lt, 0.8, 7.6) * 9) - 1
        heat = 0.45 + 0.55 * seg(lt, 0.8, 7.6)
        glow_hill(st, t, heat=heat * 0.75)
        menu_phone(st, 492, 486, t, hot_upto=upto, heat=heat, w=404)
        plate(st, 148, 782, 224, "29-A9", t, hot=(4,), heat=heat)
        soup_pot(st, 520, gy + 18, t, s=0.84, boil=0.4 + 0.6 * heat)
        st.person("bap", 138, gy + bob, 412, expr="tit", pose="point_up",
                  blink=0, look=1.0, squash=laugh_sq(1))
        st.tu(330, gy, 372, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "BẮP ĐỌC SỐ ĐIỆN THOẠI!", 46, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 15:  # ca doi sang nhu san khau, doan che mat
        glow_hill(st, t, heat=1.0)
        menu_phone(st, 506, 482, t, hot_upto=8, heat=1.0, w=384)
        soup_pot(st, 540, gy + 18, t, s=0.82, boil=1.0)
        owner(st, 128, gy, 396, "tit", "cheer", t, look=1.0,
              squash=laugh_sq(3), menu=0.0)
        st.tu(322, gy, 392, expr="ngac", pose="cover_ears",
              blink=blink_at(t), look=0.9, t=t)
        st.sweat(322, gy - 432, t, n=4)
        badge(360, 252, "CẢ ĐỒI SÁNG NHƯ SÂN KHẤU!", 44, RED,
              pop=abs(math.sin(t * 4.2)) * 0.9)
    elif sn == 16:  # Na: dung doc so, so nguoi dan, sao yen binh
        heat = 1.0 - 0.85 * seg(lt, 0.4, 6.4)
        glow_hill(st, t, heat=heat * 0.8)
        fireflies(st, t, n=int(6 + 8 * (1 - heat)))
        menu_phone(st, 516, 486, t, hot_upto=8 if heat > 0.5 else 3,
                   heat=heat, w=372)
        soup_pot(st, 548, gy + 18, t, s=0.8, boil=0.35 + 0.55 * heat)
        st.person("na", 116, gy, 396, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=1.0)
        st.person("bap", 300, gy, 372, expr="lo", pose="cover_mouth",
                  blink=blink_at(t, 0.15), look=0.9)
        st.tu(612, gy, 330, expr="cuoi", pose="wide",
              blink=blink_at(t), look=-0.9, t=t)
        badge(360, 252, "DỪNG ĐỌC SỐ ĐI BẮP!", 48, (90, 110, 200, 255),
              pop=abs(math.sin(t * 3.8)) * 0.7)
    elif sn == 17:  # dien thoai chu quan reo, don da toi
        fireflies(st, t, n=12)
        phone_ring(st, 562, 492, t, s=1.2)
        menu_phone(st, 264, 488, t, hot_upto=-1, w=300)
        soup_pot(st, 548, gy + 18, t, s=0.8, boil=0.5)
        st.tu(150, gy + bob, 420, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.person("bap", 344, gy, 364, expr="tit", pose="cheer", blink=0,
                  look=0.9, squash=laugh_sq(1))
        badge(360, 252, "ĐẶT ĐƯỢC ĐỒ ĂN CHƯA?", 48, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    else:  # 18 chot: chu quan mang do an, an toi duoi sao
        fireflies(st, t, n=16)
        plate(st, 540, 448, 300, "10-01", t, hot=(), heat=0.0,
              label="BIỂN ĐÃ NGUỘI HẲN")
        soup_pot(st, 516, gy + 18, t, s=0.86, boil=0.6)
        st.person("bap", 118, gy + bob, 404, expr="tit", pose="cheer", blink=0,
                  look=1.0, squash=laugh_sq(1))
        st.tu(308, gy, 392, expr="tit", pose="eat", blink=0, look=0.9,
              squash=laugh_sq(), t=t)
        bowl(st, 404, gy - 262, t, s=0.92)
        owner(st, 636, gy, 332, "tit", "give", t, look=-1.0,
              squash=laugh_sq(3), menu=0.0)
        # khay do an tien canh
        st.rr(446, gy - 150, 642, gy - 124, 10, (150, 160, 175, 255), OUTLINE, 3)
        for i, col in enumerate(((245, 150, 60, 255), (64, 190, 110, 255),
                                 (232, 64, 64, 255))):
            bx = 486 + i * 58
            st.el(bx - 24, gy - 186, bx + 24, gy - 150, (255, 255, 255, 255),
                  OUTLINE, 2)
            st.el(bx - 17, gy - 182, bx + 17, gy - 158, col, outline=None)
        hearts(st, 360, 580, t, n=5)
        badge(360, 252, "SÁNG CẢ ĐỒI = QUÀ TẶNG KÈM!", 42, (196, 84, 40, 255),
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
    txt = "XE45 • ĐỐT LỬA BẰNG BIỂN SỐ"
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
    rng = np.random.default_rng(45)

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

    def sizzle(t0, dur=3.0, gain=0.09):
        """So nong keu xeo xeo: xi nhe + tia lua pop."""
        add(noise(dur, gain, lp=3, decay=dur * 0.85), t0, pan=0.2)
        i = 0
        while i * 0.37 < dur:
            add(tone(1400 + (i % 4) * 420, 700, 0.09, gain * 0.55, "sine",
                     decay=0.05), t0 + i * 0.37, pan=0.25)
            i += 1

    def boil(t0, dur=7.0, gain=0.10):
        """Noi sup soi ung uc: bong bong tram."""
        i = 0
        while i * 0.46 < dur:
            f = 210 + (i % 4) * 70
            add(tone(f, f * 0.55, 0.24, gain, "sine", decay=0.16),
                t0 + i * 0.46, pan=0.1)
            i += 1
        add(noise(dur, gain * 0.4, lp=22, decay=dur * 0.9), t0, pan=0.1)

    def digit_ting(t0, gain=0.10, freq=1175):
        """Tieng so vua duoc doc sang len (SFX dao cu, khong phai thoai)."""
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def clink(t0, gain=0.09, n=3):
        for i in range(n):
            f = (2093, 2637, 2349)[i % 3]
            add(tone(f, f, 0.4, gain, "sine", decay=0.18), t0 + i * 0.5,
                pan=-0.25 + i * 0.25)

    def slurp(t0, gain=0.10):
        for i in range(3):
            add(noise(0.34, gain, lp=6, decay=0.2), t0 + i * 0.85, pan=0.1)
            add(tone(520, 940, 0.2, gain * 0.55, "sine", decay=0.13),
                t0 + i * 0.85 + 0.08, pan=0.1)

    def crickets(t0, dur=9.0, gain=0.032):
        i = 0
        while i * 0.62 < dur:
            add(tone(4200, 4200, 0.16, gain, "sine", decay=0.09),
                t0 + i * 0.62, pan=-0.4 + (i % 3) * 0.4)
            i += 1

    def wind_grass(t0, dur=8.0, gain=0.045):
        add(noise(dur, gain, lp=30, decay=dur * 0.9), t0)
        i = 0
        while i * 1.3 < dur:
            add(noise(0.7, gain * 0.8, lp=8, decay=0.45), t0 + i * 1.3,
                pan=-0.35 + (i % 3) * 0.35)
            i += 1

    def tick(t0, dur=4.0, gain=0.06):
        i = 0
        while i * 0.5 < dur:
            add(tone(1568 if i % 2 else 1175, 1568 if i % 2 else 1175,
                     0.1, gain, "sine", decay=0.05), t0 + i * 0.5, pan=0.3)
            i += 1

    def phone(t0, gain=0.10):
        for r in range(3):
            for i in range(2):
                add(tone(1245, 1245, 0.16, gain, "square", decay=0.12),
                    t0 + r * 1.15 + i * 0.24, pan=0.25)

    def cheer(t0, dur=2.6, gain=0.07):
        """Vo tay reo ho: burst noise ngan (khong gia giong nguoi)."""
        i = 0
        while i * 0.17 < dur:
            add(noise(0.07, gain, lp=5, decay=0.045), t0 + i * 0.17,
                pan=-0.4 + (i % 5) * 0.2)
            i += 1

    def steps(t0, dur=4.0, gain=0.07):
        i = 0
        while i * 0.4 < dur:
            add(noise(0.13, gain, lp=16, decay=0.08), t0 + i * 0.4,
                pan=0.4 - 0.7 * (i * 0.4 / dur))
            i += 1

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

    def cool_down(t0, dur=4.5, gain=0.09):
        """So nguoi dan: xeo xeo yeu + ting tram xuong."""
        sizzle(t0, dur, gain * 0.7)
        arp(t0 + 0.4, [1175, 988, 784, 659], gap=0.55, gain=gain)

    # nhac nen ke thua xe45: NHAC-045 go roi thong minh doi co (loop crossfade)
    p = B._asset("assets/nhac/NHAC-045*xe45.wav")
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
    # SFX ke thua xe45: mo man / luat canh 2 / rac roi canh 14 / chot canh 18
    for pat, t0, g in (("assets/sfx/SFX-177*xe45.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-178*xe45.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-179*xe45.wav", 120.3, 0.9),
                       ("assets/sfx/SFX-180*xe45.wav", 156.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,83,
    # 93,102,111,120,129,138,147,156)
    sizzle(0.25, 2.6, 0.11); boil(0.7, 2.2, 0.09); pop(1.0, 0.14)
    digit_ting(0.6, 0.11, 1319)                                          # 1 so 8
    digit_ting(4.2, 0.10, 1175); sizzle(4.2, 4.0, 0.07); boil(4.6, 7.6, 0.10)
    tick(7.6, 4.0, 0.05); arp(10.4, [523, 659, 784])                     # 2 luat
    cheer(14.0, 2.6, 0.07); boil(14.4, 7.6, 0.10); sizzle(15.0, 5.0, 0.07)
    arp(19.4, [659, 784, 1047])                                          # 3 dot lua
    clink(24.2, 0.09); slurp(25.4, 0.10); tick(28.0, 4.0, 0.055)
    boil(23.6, 6.0, 0.08); cool_down(30.0, 2.6, 0.07)                    # 4 an nhanh
    digit_ting(34.2, 0.07, 784); sizzle(34.2, 2.0, 0.045)
    boil(35.0, 5.0, 0.05); boing(39.4, 0.10)                             # 5 toan 0/1
    boil(43.6, 4.0, 0.04); tick(46.0, 2.0, 0.06); boing(49.6, 0.10)
    wind_grass(43.5, 8.6, 0.04)                                          # 6 sup nguoi
    digit_ting(54.2, 0.11, 1568); sizzle(54.2, 5.0, 0.09)
    boil(55.0, 7.0, 0.10); cheer(58.4, 2.2, 0.06)                        # 7 so 9
    for i in range(3):
        digit_ting(64.0 + i * 2.6, 0.09, 988 + i * 196)
    sizzle(64.0, 8.0, 0.06); boil(65.0, 7.0, 0.09)                       # 8 xep xe
    for i in range(5):
        digit_ting(73.8 + i * 1.7, 0.09, (988, 1175, 1319)[i % 3])
    boil(74.2, 8.0, 0.10); cheer(79.6, 2.4, 0.07)                        # 9 lo lua dai
    arp(83.8, [523, 659, 784, 1047, 784, 659], gap=0.55, gain=0.09)
    boil(84.4, 7.6, 0.08); clink(89.4, 0.08)                             # 10 dong ca
    steps(93.4, 3.4, 0.075); cheer(96.8, 2.0, 0.055)
    boil(94.2, 6.8, 0.08); sizzle(95.0, 5.0, 0.06)                       # 11 chu quan
    slurp(103.2, 0.10); clink(105.6, 0.09); crickets(102.5, 8.0)
    cool_down(107.6, 3.0, 0.07); shimmer(106.4, 3.4, 0.04)               # 12 sup chin
    crickets(111.5, 8.0); arp(113.4, [659, 784, 988], gain=0.08)
    pop(116.4, 0.11); shimmer(117.2, 2.6, 0.04)                          # 13 ghi so
    for i in range(8):  # tung so dien thoai sang len
        digit_ting(120.9 + i * 0.85, 0.09, 880 + i * 110)
    sizzle(121.2, 7.4, 0.10); boil(122.2, 6.4, 0.09)                     # 14 doc so DT
    sizzle(129.4, 7.6, 0.11); cheer(131.0, 3.0, 0.075)
    shimmer(132.4, 4.6, 0.05); boil(130.2, 6.8, 0.09)                    # 15 sang ca doi
    cool_down(138.6, 6.0, 0.09); crickets(140.5, 6.0)
    arp(144.4, [784, 659, 523], gap=0.4, gain=0.08)                      # 16 dung doc
    phone(148.2, 0.10); pop(152.0, 0.13); cheer(152.6, 2.4, 0.07)
    crickets(147.5, 8.0)                                                 # 17 don toi
    clink(157.2, 0.09); slurp(158.6, 0.10)
    arp(160.4, [1047, 1319, 1568, 2093], gap=0.12, gain=0.10)
    shimmer(159.8, 3.8, 0.05); crickets(156.5, 8.0)                      # 18 chot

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
    st = Stage(_bg("sunset"))
    scooter_plate(st, 562, 992, 330, 1.6, digits="29-A8", hot=(4,), heat=1.0)
    plate(st, 500, 640, 384, "29-A8", 1.6, hot=(4,), heat=1.0)
    soup_pot(st, 414, 1090, 1.6, s=0.90, boil=1.0)
    st.tu(188, 1064, 476, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ĐỐT LỬA", (255, 214, 64)),
                                    ("BẰNG BIỂN SỐ?!", (255, 255, 255)),
                                    ("ĐỌC SỐ NÀO • NÓNG TỪNG ẤY PHÚT",
                                     (255, 170, 110)))):
        size = 118 if i < 2 else 54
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
    d.text((66, 458), "XE45", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "SỐ 8 ĐỎ RỰC NHƯ THAN!"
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
    src = os.path.join(ROOT, "seo", "XE45.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE45"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE45.mp4", "srt": "XE45.srt",
                    "thumbnail": "XE45.jpg", "seo_json": "XE45-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE45.json",
                    "engine": "engine/render_xe45.py"}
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
            [1.8, 8, 18, 28, 38, 48, 58, 68, 78, 88, 97.5, 106.5,
             115.5, 124.5, 133.5, 142.5, 151.5, 160.5]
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
