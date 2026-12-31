"""Render tron tap XE39 "Cho noi ban tieng dong co" (159s, 18 canh,
kich-ban/XE39.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE34).
Gag: tieng may roi xuong nuoc noi thanh qua bong, bac lai do vot bang vot;
Tu mua nham bong tieng may xay sinh to gan vao xe, ghe sinh to xep hang
theo; Na nghe nhip hut quen thuoc tim tieng xe cu; bac tang bong tieng
khoi dong nho, cat vao cop khoa ky.
Am thanh: NHAC-039 loop + SFX synth (vot vot/splash, bong pop, may xay
re, may xe phut phut hut nhip, de may, ca nhay, khoa cop, cheer) + SFX
ke thua xe39 (SFX-153..156).
GIONG THOAI: HOLD cho TTS tieng Viet (mux sau, khong beep gia thoai).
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
from render_xe03 import (Stage, cached, blink_at, talk, wrap_text,
                         _read_wav, _asset)

# Bac lai do: ao xanh la dam, quan nau, khan ran + non la ve overlay
chars.DESIGNS["bacdo"] = dict(top=(46, 140, 104, 255),
                              top_sh=(34, 110, 80, 255),
                              pants=(104, 78, 52, 255),
                              shoe=(90, 60, 40, 255),
                              hair="tuft_small", chubby=1.06,
                              skin=(248, 196, 150, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE39.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác lái đò": (110, 220, 180)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREY = (120, 130, 145, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
PINK = (255, 110, 160, 255)
PURPLE = (150, 90, 230, 255)
WATER = (36, 164, 186, 255)
WOOD = (146, 96, 56, 255)
WOOD_D = (110, 70, 40, 255)


def D(v):
    return v * S


def blend_el(st, x0, y0, x1, y1, fill):
    layer = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer, "RGBA").ellipse([D(x0), D(y0), D(x1), D(y1)],
                                           fill=fill)
    st.img.alpha_composite(layer)
    st.d = ImageDraw.Draw(st.img, "RGBA")


def blend_poly(st, pts, fill):
    layer = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer, "RGBA").polygon([(D(x), D(y)) for x, y in pts],
                                           fill=fill)
    st.img.alpha_composite(layer)
    st.d = ImageDraw.Draw(st.img, "RGBA")


# ---------------------------------------------------------------- boi canh
def _bg(kind="cho"):
    key = ("bg39", kind)

    def make():
        img = Image.new("RGB", (W, H), (150, 220, 245))
        d = ImageDraw.Draw(img, "RGBA")

        def X(u):
            return D(u)

        def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
            rad = max(0.0, min(X(r), (x1 - x0) * S / 2 - 1,
                               (y1 - y0) * S / 2 - 1))
            d.rounded_rectangle([int(X(x0)), int(X(y0)), int(X(x1)),
                                 int(X(y1))], radius=rad, fill=fill,
                                outline=outline,
                                width=max(1, int(ow * S)) if outline else 1)

        def el(x0, y0, x1, y1, fill, outline=None, ow=3):
            d.ellipse([X(x0), X(y0), X(x1), X(y1)], fill=fill, outline=outline,
                      width=max(1, int(ow * S)) if outline else 1)

        def txt(cx, cy, s, size, fill=(255, 255, 255, 255)):
            f = ImageFont.truetype(FONT_B, int(size * S))
            d.text((X(cx), X(cy)), s, font=f, fill=fill, anchor="mm",
                   stroke_width=max(1, int(2 * S)),
                   stroke_fill=(20, 26, 40, 255))

        def line(pts, fill, w=4):
            d.line([(X(x), X(y)) for x, y in pts], fill=fill,
                   width=max(1, int(w * S)), joint="curve")

        def poly(pts, fill, outline=OUTLINE):
            d.polygon([(X(x), X(y)) for x, y in pts], fill=fill,
                      outline=outline)

        def boat(cx, cy, wdt, awn, label=None, fruit=True):
            """Ghe hang nho: than go, mai che, cay beo treo hang."""
            hw = wdt / 2
            poly([(cx - hw, cy), (cx + hw, cy), (cx + hw - 34, cy + 52),
                  (cx - hw + 34, cy + 52)], WOOD)
            line([(cx - hw + 8, cy + 20), (cx + hw - 8, cy + 20)], WOOD_D, 5)
            # mai che
            poly([(cx - hw + 16, cy - 66), (cx, cy - 104),
                  (cx + hw - 16, cy - 66), (cx + hw - 30, cy - 50),
                  (cx - hw + 30, cy - 50)], awn)
            for sx in (-hw + 34, hw - 34):
                line([(cx + sx, cy - 52), (cx + sx, cy)], WOOD_D, 6)
            if fruit:
                for i, col in enumerate((ORANGE, RED, GOLD, GREEN, PINK)):
                    fx = cx - hw + 44 + i * (wdt - 88) / 4
                    el(fx - 17, cy - 34, fx + 17, cy - 2, col, OUTLINE, 3)
                    el(fx - 6, cy - 40, fx + 8, cy - 28, GREEN)
            if label:
                rr(cx - 74, cy - 148, cx + 74, cy - 104, 12,
                   (255, 255, 255, 255), RED, 4)
                txt(cx, cy - 126, label, 30, RED)
            # cay beo
            bx = cx + hw - 12
            line([(bx, cy - 4), (bx, cy - 168)], WOOD_D, 6)
            for i, col in enumerate((ORANGE, PINK, GOLD)):
                fy = cy - 156 + i * 40
                el(bx - 15, fy - 15, bx + 15, fy + 15, col, OUTLINE, 3)

        # troi sang som
        for i in range(9):
            k = i / 8
            col = tuple(int(lerp((255, 214, 150)[j], (140, 216, 248)[j], k))
                        for j in range(3))
            d.rectangle([0, X(i * 82), W, X((i + 1) * 82)], fill=col)
        el(566, 262, 686, 382, (255, 226, 110, 255), GOLD, 4)  # mat troi
        for (cx, cy, sc) in ((120, 318, 0.8), (330, 282, 0.62)):
            for (dx, dy, r) in ((-46, 8, 30), (0, -12, 40), (46, 8, 32)):
                el(cx + (dx - r) * sc, cy + (dy - r * 0.6) * sc,
                   cx + (dx + r) * sc, cy + (dy + r * 0.6) * sc,
                   (255, 255, 255, 225))
        # hang dua xa
        for i in range(6):
            px = 30 + i * 132
            line([(px, 716), (px + 12, 560)], (70, 140, 80, 255), 9)
            for a in (-0.9, -0.45, 0, 0.45, 0.9):
                line([(px + 12, 560),
                      (px + 12 + math.sin(a) * 66, 560 - math.cos(a) * 40 + 22)],
                     (52, 168, 88, 255), 8)
        # mat nuoc
        d.rectangle([0, X(700), W, H], fill=(36, 164, 186))
        for i in range(7):
            k = i / 6
            col = tuple(int(lerp((52, 186, 204)[j], (18, 120, 160)[j], k))
                        for j in range(3))
            d.rectangle([0, X(700 + i * 84), W, X(700 + (i + 1) * 84)],
                        fill=col)
        for i in range(26):  # song nuoc tinh
            sx = (i * 167 + 40) % 700
            sy = 724 + (i * 89) % 300
            line([(sx, sy), (sx + 44, sy)], (190, 240, 250, 150), 5)

        if kind == "cho":
            boat(128, 726, 238, TEAL)
            boat(592, 726, 238, ORANGE)
            boat(360, 692, 210, PINK)
            rr(85, 138, 635, 252, 22, TEAL, (255, 255, 255, 255), 4)
            txt(360, 182, "CHỢ NỔI", 52)
            txt(360, 230, "BÁN TIẾNG ĐỘNG CƠ ★", 27, GOLD_L)
        elif kind == "kenh":
            boat(122, 730, 232, PINK, label="SINH TỐ")
            boat(598, 730, 232, GREEN, label="SINH TỐ")
            boat(360, 690, 200, ORANGE)
            rr(85, 138, 635, 252, 22, (214, 84, 130, 255),
               (255, 255, 255, 255), 4)
            txt(360, 182, "KÊNH CHỢ NỔI", 46)
            txt(360, 230, "GHE SINH TỐ XẾP HÀNG ★", 27, GOLD_L)
        else:  # ben do
            boat(128, 726, 238, (150, 90, 230, 255))
            boat(592, 726, 238, TEAL)
            # cot ben + den long
            for px in (56, 664):
                rr(px - 13, 520, px + 13, 760, 8, WOOD_D, OUTLINE, 3)
                el(px - 27, 452, px + 27, 520, RED, GOLD, 4)
                line([(px, 452), (px, 428)], GOLD, 6)
                txt(px, 486, "★", 30, GOLD_L)
            rr(85, 138, 635, 252, 22, (38, 120, 160, 255),
               (255, 255, 255, 255), 4)
            txt(360, 182, "BẾN ĐÒ CHỢ NỔI", 44)
            txt(360, 230, "TIẾNG XE CŨ QUAY VỀ ★", 27, GOLD_L)

        # ghe lon tien canh: san go nhan vat dung (mat san y=1036)
        poly([(6, 1036), (714, 1036), (660, 1280), (60, 1280)], WOOD)
        d.rectangle([0, X(1036), W, X(1064)], fill=(176, 124, 76))
        for i in range(9):
            line([(i * 90 - 20, 1064), (i * 90 - 66, 1280)], WOOD_D, 5)
        for yy in (1110, 1186):
            line([(0, yy), (720, yy)], WOOD_D, 5)
        line([(0, 1036), (720, 1036)], OUTLINE, 6)
        # sot trai cay hai mep san
        for px, col in ((52, ORANGE), (668, PINK)):
            poly([(px - 40, 990), (px + 40, 990), (px + 30, 1040),
                  (px - 30, 1040)], (196, 148, 88, 255))
            for dx, dy in ((-20, 976), (4, 962), (24, 978)):
                el(px + dx - 17, dy - 17, px + dx + 17, dy + 17, col,
                   OUTLINE, 3)
        return img.convert("RGBA")

    return cached(key, make)


def waves(st, t, n=12, y0=760, y1=1010):
    for i in range(n):
        x = (i * 173 + int(t * 46) + i * 37) % 760 - 30
        y = y0 + (i * 67) % max(1, (y1 - y0))
        st.line([(x, y), (x + 52, y)], (200, 244, 252, 170), 5)


# ---------------------------------------------------------------- nhan vat phu
def bac(st, gx, gy, h=408, expr="cuoi", pose="point", blink=0, look=0.0,
        nod=0.0):
    """Bac lai do: non la, khan ran quanh co, ria bac."""
    st.person("bacdo", gx, gy + nod, h, expr=expr, pose=pose, blink=blink,
              look=look)
    # khan ran (caro do trang) quanh co
    ny = gy + nod - h * 0.585
    st.rr(gx - 54, ny - 6, gx + 54, ny + 30, 14, (250, 246, 240, 255),
          OUTLINE, 3)
    for i in range(-2, 3):
        st.line([(gx + i * 22, ny - 4), (gx + i * 22, ny + 28)], RED, 5)
    st.line([(gx - 52, ny + 12), (gx + 52, ny + 12)], RED, 5)
    # ria bac nho tren mieng
    my = gy + nod - h * 0.712
    st.poly([(gx - 34, my), (gx - 6, my - 9), (gx, my - 3), (gx + 6, my - 9),
             (gx + 34, my), (gx + 12, my + 11), (gx - 12, my + 11)],
            (226, 230, 236, 255))
    # non la
    hy = gy + nod - h * 0.965
    st.el(gx - h * 0.34, hy - 16, gx + h * 0.34, hy + 22,
          (238, 210, 140, 255), OUTLINE, 4)
    st.poly([(gx - h * 0.30, hy + 2), (gx, hy - h * 0.20),
             (gx + h * 0.30, hy + 2)], (246, 224, 160, 255))
    for k in (-0.18, -0.09, 0.0, 0.09, 0.18):
        st.line([(gx, hy - h * 0.20), (gx + k * h * 1.5, hy + 4)],
                (196, 164, 96, 255), 4)
    st.el(gx - 11, hy - h * 0.20 - 8, gx + 11, hy - h * 0.20 + 12, RED,
          OUTLINE, 3)


def sweat(st, cx, cy, t, n=5):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 3
        x, y = cx + math.cos(a) * 80, cy + math.sin(a) * 52 \
            - abs(math.sin(t * 5 + i)) * 14
        st.poly([(x, y - 17), (x - 11, y + 8), (x + 11, y + 8)],
                (120, 200, 250, 255))
        st.el(x - 11, y - 2, x + 11, y + 16, (120, 200, 250, 255))


def check_mark(st, cx, cy, s=34, col=GREEN):
    st.el(cx - s, cy - s, cx + s, cy + s, (255, 255, 255, 245), col, 6)
    st.line([(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.42),
             (cx + s * 0.55, cy - s * 0.45)], col, 11)


def qmarks(st, cx, cy, t, n=3):
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * 74
        y = cy + math.sin(t * 4 + i * 1.6) * 12
        st.text(x, y, "?", 52, GOLD_L, stroke=3)


def note(st, cx, cy, s=26, col=INK, rot=0.0):
    """Not nhac ve tay."""
    dx, dy = math.sin(rot) * s * 0.3, -math.cos(rot) * s * 0.1
    st.el(cx - s * 0.42, cy - s * 0.30, cx + s * 0.42, cy + s * 0.30, col)
    st.line([(cx + s * 0.38, cy - s * 0.08),
             (cx + s * 0.38 + dx, cy - s * 1.25 + dy)], col, 7)
    st.poly([(cx + s * 0.38 + dx, cy - s * 1.25 + dy),
             (cx + s * 0.95 + dx, cy - s * 1.02 + dy),
             (cx + s * 0.42 + dx, cy - s * 0.72 + dy)], col)


# ---------------------------------------------------------------- dao cu
BALL_STYLE = {
    "xay": ((255, 150, 60, 255), (255, 214, 150, 255), "MÁY XAY"),
    "xe": ((36, 196, 186, 255), (170, 244, 238, 255), "TIẾNG XE"),
    "cu": ((255, 198, 26, 255), (255, 240, 180, 255), "XE CŨ ★"),
    "de": ((232, 64, 64, 255), (255, 196, 196, 255), "KHỞI ĐỘNG"),
}


def sound_ball(st, cx, cy, r=54, kind="xe", t=0.0, label=True, rings=True,
               vib=0.0, glow=0.4):
    """Qua bong tieng dong co: bong glossy, icon ben trong, nhan duoi."""
    col, lite, lab = BALL_STYLE[kind]
    if vib:
        cx += math.sin(t * 34) * vib
        cy += math.cos(t * 29) * vib * 0.7
    if glow > 0.05:
        blend_el(st, cx - r * 1.4, cy - r * 1.4, cx + r * 1.4, cy + r * 1.4,
                 lite[:3] + (int(72 * glow),))
    if rings:
        st.rings(cx, cy, t, col=col, n=3, r0=int(r * 0.95))
    st.el(cx - r, cy - r, cx + r, cy + r, col, OUTLINE, 5)
    st.el(cx - r * 0.62, cy - r * 0.78, cx - r * 0.05, cy - r * 0.30,
          (255, 255, 255, 205))
    if kind == "xay":  # may xay sinh to
        jw = r * 0.52
        st.poly([(cx - jw, cy - r * 0.42), (cx + jw, cy - r * 0.42),
                 (cx + jw * 0.72, cy + r * 0.30), (cx - jw * 0.72, cy + r * 0.30)],
                (255, 255, 255, 235))
        st.rr(cx - jw - 4, cy - r * 0.60, cx + jw + 4, cy - r * 0.40, 7, RED,
              OUTLINE, 3)
        for i, fc in enumerate((PINK, ORANGE, GREEN)):
            fx = cx - jw * 0.55 + i * jw * 0.55
            fy = cy + r * 0.10 - (i % 2) * r * 0.22 \
                + math.sin(t * 16 + i * 2.1) * 4
            st.el(fx - r * 0.17, fy - r * 0.17, fx + r * 0.17, fy + r * 0.17,
                  fc, OUTLINE, 2)
        st.rr(cx - jw * 0.8, cy + r * 0.30, cx + jw * 0.8, cy + r * 0.52, 7,
              INK, OUTLINE, 3)
    elif kind == "de":  # tia khoi dong
        st.poly([(cx + r * 0.16, cy - r * 0.62), (cx - r * 0.34, cy + r * 0.10),
                 (cx - r * 0.02, cy + r * 0.10), (cx - r * 0.18, cy + r * 0.62),
                 (cx + r * 0.38, cy - r * 0.12), (cx + r * 0.04, cy - r * 0.12)],
                (255, 240, 170, 255))
    else:  # not nhac + song am
        note(st, cx - r * 0.10, cy + r * 0.28, s=r * 0.52, col=(255, 255, 255, 255),
             rot=math.sin(t * 5) * 0.12)
        st.star(cx + r * 0.52, cy - r * 0.48, r * 0.20, (255, 255, 255, 255),
                rot=t * 2)
    if label and r >= 34:
        st.rr(cx - r * 0.95, cy + r * 0.86, cx + r * 0.95, cy + r * 0.86 + 36,
              16, (255, 255, 255, 245), OUTLINE, 3)
        st.text(cx, cy + r * 0.86 + 18, lab, 24, INK)
    return cx, cy


def floating_balls(st, t, specs):
    """Bong noi tren mat nuoc: (x, y, r, kind) nhap nho + bong nuoc."""
    for i, (x, y, r, kind) in enumerate(specs):
        by = y + math.sin(t * 2.2 + i * 1.7) * 9
        st.el(x - r * 1.15, by + r * 0.62, x + r * 1.15, by + r * 0.98,
              (190, 240, 250, 120))
        sound_ball(st, x, by, r=r, kind=kind, t=t + i, label=False,
                   rings=False, glow=0.35)


def net(st, hx, hy, tx, ty, t=0.0, ball=None):
    """Vot vot: can tu tay (hx,hy) den vong vot tam (tx,ty)."""
    st.line([(hx, hy), (tx, ty)], WOOD_D, 11)
    st.el(tx - 74, ty - 58, tx + 74, ty + 58, (210, 244, 250, 110), TEAL, 7)
    for k in (-0.6, -0.3, 0.0, 0.3, 0.6):
        st.line([(tx + k * 110, ty - 52), (tx + k * 110, ty + 52)],
                (255, 255, 255, 170), 3)
        st.line([(tx - 68, ty + k * 82), (tx + 68, ty + k * 82)],
                (255, 255, 255, 170), 3)
    if ball:
        sound_ball(st, tx, ty - 6, r=42, kind=ball, t=t, label=False,
                   rings=True, glow=0.6)


def splash(st, cx, cy, t, n=9, spread=90):
    for i in range(n):
        k = (t * 1.7 + i / n) % 1.0
        x = cx + math.sin(i * 2.4) * spread * k
        y = cy - math.sin(k * math.pi) * 74
        st.el(x - 8, y - 12, x + 8, y + 12, (170, 232, 250, 235))


def scooter_rings(st, cx, cy, t, col=GOLD, hiccup=False, big=1.0):
    """Vong tieng tu ong xa; hiccup = hut mot nhip (vong dut quang)."""
    for i in range(3):
        k = ((t * 1.5 + i / 3) % 1.0)
        if hiccup and 0.62 < k < 0.86:
            continue  # nhip hut quen thuoc
        r = (30 + k * 86) * big
        a = int(235 * (1 - k))
        st.arc(cx - r, cy - r, cx + r, cy + r, 118, 242, col[:3] + (a,), 7)
    note(st, cx - 66 * big, cy - 88 * big + math.sin(t * 4) * 8, s=24,
         col=INK)


def puffs(st, cx, cy, t, n=4):
    for i in range(n):
        k = (t * 0.9 + i / n) % 1.0
        x = cx - k * 110
        y = cy - k * 56
        r = 13 + k * 22
        blend_el(st, x - r, y - r * 0.8, x + r, y + r * 0.8,
                 (235, 242, 248, int(170 * (1 - k))))


def mini_boat(st, cx, cy, s=1.0, label="SINH TỐ", awn=PINK, wave_t=None,
              cup=True):
    """Ghe sinh to nho tien canh, nguoi ban vay tay / chia ly."""
    hw = 118 * s
    st.poly([(cx - hw, cy), (cx + hw, cy), (cx + hw - 30 * s, cy + 46 * s),
             (cx - hw + 30 * s, cy + 46 * s)], WOOD)
    st.poly([(cx - hw + 12 * s, cy - 58 * s), (cx, cy - 92 * s),
             (cx + hw - 12 * s, cy - 58 * s), (cx + hw - 26 * s, cy - 44 * s),
             (cx - hw + 26 * s, cy - 44 * s)], awn)
    for sx in (-hw + 30 * s, hw - 30 * s):
        st.line([(cx + sx, cy - 46 * s), (cx + sx, cy)], WOOD_D, 6)
    # nguoi ban nho
    st.el(cx - 24 * s, cy - 78 * s, cx + 24 * s, cy - 30 * s,
          (255, 214, 182, 255), OUTLINE, 3)
    st.poly([(cx - 30 * s, cy - 66 * s), (cx, cy - 96 * s),
             (cx + 30 * s, cy - 66 * s)], (238, 210, 140, 255))
    st.el(cx - 13 * s, cy - 58 * s, cx - 3 * s, cy - 48 * s, INK)
    st.el(cx + 3 * s, cy - 58 * s, cx + 13 * s, cy - 48 * s, INK)
    st.arc(cx - 12 * s, cy - 52 * s, cx + 12 * s, cy - 34 * s, 15, 165, INK, 4)
    if wave_t is not None:  # tay vay
        wa = math.sin(wave_t * 7) * 16 * s
        st.line([(cx + 22 * s, cy - 34 * s), (cx + 58 * s + wa, cy - 78 * s)],
                (255, 214, 182, 255), int(13 * s))
        st.el(cx + 50 * s + wa, cy - 88 * s, cx + 68 * s + wa, cy - 70 * s,
              (255, 214, 182, 255), OUTLINE, 3)
    if cup:  # ly sinh to chia ra
        ux, uy = cx - 66 * s, cy - 52 * s
        st.line([(cx - 20 * s, cy - 34 * s), (ux + 8 * s, uy + 22 * s)],
                (255, 214, 182, 255), int(13 * s))
        st.poly([(ux - 19 * s, uy - 26 * s), (ux + 19 * s, uy - 26 * s),
                 (ux + 13 * s, uy + 26 * s), (ux - 13 * s, uy + 26 * s)],
                (255, 170, 90, 255))
        st.line([(ux + 6 * s, uy - 26 * s), (ux + 20 * s, uy - 52 * s)], RED, 6)
        st.el(ux - 20 * s, uy - 40 * s, ux + 2 * s, uy - 20 * s, PINK,
              OUTLINE, 2)
    if label:
        st.rr(cx - 66 * s, cy + 4 * s, cx + 66 * s, cy + 40 * s, 10,
              (255, 255, 255, 255), RED, 3)
        st.text(cx, cy + 22 * s, label, int(26 * s), RED)


def blender_big(st, cx, cy, s=1.0, t=0.0):
    jw = 52 * s
    st.poly([(cx - jw, cy - 70 * s), (cx + jw, cy - 70 * s),
             (cx + jw * 0.74, cy + 34 * s), (cx - jw * 0.74, cy + 34 * s)],
            (235, 248, 252, 240))
    st.rr(cx - jw - 5, cy - 94 * s, cx + jw + 5, cy - 68 * s, 8, RED, OUTLINE, 3)
    for i, fc in enumerate((PINK, ORANGE, GREEN, GOLD)):
        fx = cx - jw * 0.55 + (i % 2) * jw * 1.1
        fy = cy - 26 * s + (i // 2) * 44 * s + math.sin(t * 18 + i * 2) * 6
        st.el(fx - 19 * s, fy - 19 * s, fx + 19 * s, fy + 19 * s, fc, OUTLINE, 3)
    st.rr(cx - jw * 0.82, cy + 34 * s, cx + jw * 0.82, cy + 72 * s, 9, INK,
          OUTLINE, 3)
    st.el(cx - 12 * s, cy + 44 * s, cx + 12 * s, cy + 64 * s, GOLD, OUTLINE, 3)


def fish(st, cx, cy, s=1.0, flip=1, col=(255, 150, 60, 255)):
    st.el(cx - 44 * s, cy - 20 * s, cx + 44 * s, cy + 20 * s, col, OUTLINE, 3)
    st.poly([(cx - flip * 40 * s, cy), (cx - flip * 72 * s, cy - 26 * s),
             (cx - flip * 72 * s, cy + 26 * s)], col)
    st.el(cx + flip * 20 * s - 6, cy - 10 * s, cx + flip * 20 * s + 6,
          cy + 2 * s, INK)
    ax0, ax1 = sorted((cx + flip * 26 * s, cx + flip * 44 * s))
    st.arc(ax0, cy - 4 * s, ax1, cy + 12 * s, 300, 60, INK, 4)


def key_ball(st, cx, cy, t=0.0):
    """Chia khoa xe treo bong khoi dong nho."""
    st.el(cx - 26, cy - 26, cx + 26, cy + 26, None, GOLD, 8)
    st.line([(cx + 18, cy + 18), (cx + 58, cy + 58)], GREY, 10)
    st.line([(cx + 44, cy + 44), (cx + 66, cy + 30)], GREY, 8)
    st.line([(cx + 56, cy + 56), (cx + 78, cy + 42)], GREY, 8)
    sound_ball(st, cx - 44, cy + 52 + math.sin(t * 4) * 5, r=34, kind="de",
               t=t, label=False, rings=True, glow=0.6)


def trunk(st, cx, gy, open_k=0.0, t=0.0):
    """Cop xe / thung dung bong, nap mo-dong theo open_k."""
    st.shadow(cx, gy + 8, 250)
    st.rr(cx - 104, gy - 118, cx + 104, gy, 20, TEAL, OUTLINE, 4)
    st.rr(cx - 104, gy - 70, cx + 104, gy - 44, 8, GOLD, OUTLINE, 3)
    lid_y = gy - 118 - open_k * 66
    st.rr(cx - 112, lid_y - 34, cx + 112, lid_y + 6, 16, (10, 120, 112, 255),
          OUTLINE, 4)
    st.text(cx, gy - 92, "CỐP XE", 27)
    # o khoa
    st.rr(cx - 22, gy - 40, cx + 22, gy - 4, 8, (248, 250, 252, 255),
          OUTLINE, 3)
    st.el(cx - 8, gy - 32, cx + 8, gy - 16, INK)
    st.line([(cx, gy - 24), (cx, gy - 10)], INK, 6)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((368, 672, 1.05), (378, 662, 1.08))
CAM[7] = ((360, 706, 1.02), (360, 712, 1.05))
CAM[8] = ((330, 690, 1.02), (392, 690, 1.02))
CAM[12] = ((372, 688, 1.01), (384, 684, 1.04))
CAM[17] = ((360, 700, 1.02), (360, 742, 1.10))
CAM[18] = ((360, 700, 1.04), (360, 692, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4

    if sn <= 6:
        st = Stage(_bg("cho"))
    elif sn <= 12:
        st = Stage(_bg("kenh"))
    else:
        st = Stage(_bg("ben"))
    waves(st, t)

    if sn == 1:
        # Bac vot bong tieng xe khoi mat nuoc, Tu ngac nhin
        floating_balls(st, t, [(296, 902, 38, "xe"), (452, 928, 32, "cu")])
        bac(st, 580, gy, 388, expr="cuoi", pose="point_l",
            blink=blink_at(t, 0.4), look=-0.9)
        st.tu(126, gy, 398, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        dip = math.sin(t * 2.6) * 24
        net(st, 512, 782, 386, 772 + dip, t=t, ball="xe")
        splash(st, 386, 852 + dip * 0.4, t, n=7, spread=70)
        st.bubble(226, 556, "VỚT TIẾNG XE KÌA!", 31, tail=(196, gy - 400))
        st.badge(360, 468, "BÁC VỚT TIẾNG XE BẰNG VỢT!", 33, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Bac chi mat kenh day bong am thanh
        floating_balls(st, t, [(262, 806, 42, "xe"), (364, 862, 48, "cu"),
                               (466, 806, 42, "xay"), (312, 716, 30, "de"),
                               (424, 716, 30, "xe")])
        for i, x in enumerate((262, 364, 466)):
            note(st, x + 52, 716 + math.sin(t * 3.4 + i * 1.8) * 10, s=22,
                 col=INK)
        bac(st, 152, gy, 392, expr="cuoi",
            pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.4),
            look=0.9)
        st.tu(594, gy, 398, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        st.bubble(240, 556, "NỔI THÀNH BÓNG!", 32, tail=(206, gy - 400))
        st.badge(360, 468, "TIẾNG MÁY RƠI NƯỚC NỔI THÀNH BÓNG!", 30, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na cham thu bong: keu khi cham, tat khi buong (nhip 4s)
        touch = 0.5 + 0.5 * math.sin(t * 1.57)
        on = touch > 0.35
        sound_ball(st, 360, 706, r=82, kind="xe", t=t, rings=on,
                   glow=0.75 if on else 0.15, vib=2.0 if on else 0.0)
        if on:
            note(st, 496, 620 + math.sin(t * 4) * 10, s=28, col=INK)
            note(st, 228, 640 + math.cos(t * 4) * 10, s=24, col=TEAL)
        else:
            st.text(360, 586, "… im …", 34, GREY, stroke=2)
        st.person("na", 152, gy, 390, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(594, gy, 396, expr="ngac", pose="point_l", blink=blink_at(t),
              look=-0.9)
        st.badge(360, 468, "CHẠM LÀ KÊU, BUÔNG LÀ TẮT!", 33, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Xe Tu mat tieng: den sang, im ru, dau X tren not nhac
        st.scooter(478, gy, length=300, wheel=0.6)
        blend_el(st, 576, 786, 706, 886, (255, 240, 170, 70))  # den pha
        st.el(584, 810, 636, 862, (255, 248, 200, 255), OUTLINE, 4)
        st.star(610, 836, 14, GOLD, rot=t * 2)
        note(st, 348, 668, s=30, col=GREY)
        st.line([(310, 628), (386, 716)], RED, 11)
        st.line([(386, 628), (310, 716)], RED, 11)
        st.tu(140, gy + bob * 0.4, 402, expr="lo",
              pose=talk(t, "push", "point"), blink=blink_at(t), look=0.9)
        sweat(st, 154, gy - 396, t, n=4)
        st.bubble(238, 556, "XE IM RU RỒI…", 32, tail=(212, gy - 400))
        st.badge(360, 468, "XE MẤT TIẾNG MÁY TỪ SÁNG!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap cam bong may xay rung rung, mui trai cay
        sound_ball(st, 360, 700, r=84, kind="xay", t=t, rings=True, vib=3.2,
                   glow=0.7)
        for i, (x, y) in enumerate(((240, 600), (484, 592), (360, 566))):
            st.heart(x, y + math.sin(t * 3.4 + i * 1.5) * 10, 20,
                     col=(255, 140, 60, 255))
        st.person("bap", 158, gy - abs(math.sin(t * 5.2)) * 8, 404,
                  expr="tit", pose="hold", blink=blink_at(t, 0.6), look=0.9)
        st.tu(594, gy, 396, expr="cuoi", pose="point_l", blink=blink_at(t),
              look=-0.9)
        st.bubble(500, 556, "VUI TAI THẬT!", 32, tail=(548, gy - 392))
        st.badge(350, 468, "BÓNG KÊU NHƯ MÁY XAY SINH TỐ!", 32, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Bac xep hang bong, Tu phan van chon
        kinds = ["xe", "xay", "cu", "de"]
        for i, kind in enumerate(kinds):
            x = 196 + i * 110
            y = 706 + math.sin(t * 2.6 + i * 1.4) * 8
            st.rr(x - 46, 772, x + 46, 794, 8, WOOD_D, OUTLINE, 3)
            sound_ball(st, x, y, r=46, kind=kind, t=t + i, label=True,
                       rings=(i == int(t * 0.9) % 4), glow=0.5)
        qmarks(st, 560, 612, t, n=2)
        bac(st, 146, gy, 388, expr="cuoi",
            pose=talk(t, "point", "wide"), blink=blink_at(t, 0.4), look=0.9)
        st.tu(600, gy, 396, expr="lo", pose="scratch", blink=blink_at(t),
              look=-0.8)
        st.badge(350, 468, "CHỌN KỸ NHÉ CHÁU!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Gan bong may xay vao xe: xe rung, keu may xay vang kenh
        shake = math.sin(t * 30) * 4
        st.tu(118, gy + bob * 0.4, 394, expr="tit",
              pose=talk(t, "point", "cheer"), blink=blink_at(t), look=0.9)
        st.person("bap", 586, gy - abs(math.sin(t * 5.2 + 1)) * 9, 400,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6), look=-0.9)
        st.scooter(360 + shake, gy, length=330, wheel=t * 2.2)
        sound_ball(st, 360 + shake, 688, r=56, kind="xay", t=t, rings=True,
                   vib=3.0, glow=0.8)
        scooter_rings(st, 216, 946, t, col=ORANGE, big=1.25)
        puffs(st, 206, 972, t, n=4)
        st.badge(360, 468, "GẮN BÓNG MÁY XAY VÀO XE!", 34, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Xe di den dau, ghe sinh to vay goi den do
        shake = math.sin(t * 30) * 3.5
        for i in range(4):  # vet toc do
            y = 820 + i * 52
            x = 120 + ((t * 260 + i * 90) % 480)
            st.line([(x, y), (x + 64, y)], (255, 255, 255, 180), 6)
        st.tu(122, gy, 390, expr="ngac", pose="point", blink=blink_at(t),
              look=0.9)
        st.person("na", 580, gy, 386, expr="lo", pose="point_l",
                  blink=blink_at(t, 0.3), look=-0.9)
        mini_boat(st, 132, 972, s=0.78, awn=PINK, wave_t=t)
        mini_boat(st, 588, 972, s=0.78, awn=GREEN, wave_t=t + 1.3)
        st.scooter(360 + shake + math.sin(t * 1.4) * 20, gy - 2, length=310,
                   wheel=t * 5)
        sound_ball(st, 360 + shake, 694, r=50, kind="xay", t=t, label=False,
                   rings=True, vib=2.6, glow=0.7)
        st.badge(360, 468, "HÀNG SINH TỐ VẪY GỌI KHÁCH!", 33, PINK,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Ghe sinh to xep hang theo xe, chia ly trai cay cho xay
        st.tu(118, gy, 390, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        st.person("bap", 584, gy, 384, expr="tit", pose="point_l",
                  blink=blink_at(t, 0.6), look=-0.9)
        st.scooter(360, gy - 64, length=300, wheel=t * 3)
        sound_ball(st, 360, 652, r=52, kind="xay", t=t, label=False,
                   rings=True, vib=2.8, glow=0.75)
        mini_boat(st, 140, 1002, s=0.82, awn=PINK, wave_t=t)
        mini_boat(st, 360, 1022, s=0.88, awn=ORANGE, wave_t=t + 0.8)
        mini_boat(st, 580, 1002, s=0.82, awn=GREEN, wave_t=t + 1.6)
        st.bubble(360, 556, "MÁY XAY DI ĐỘNG?!", 32, tail=(360, 612))
        st.badge(360, 468, "GHE SINH TỐ XẾP HÀNG CHỜ XAY!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bac cuoi chi hang bong tieng xe cu cuoi ghe
        for i in range(3):
            x = 302 + i * 92
            y = 716 + math.sin(t * 2.6 + i * 1.4) * 8
            st.rr(x - 40, 776, x + 40, 798, 8, WOOD_D, OUTLINE, 3)
            sound_ball(st, x, y, r=42, kind="cu" if i == 1 else "xe",
                       t=t + i, label=(i == 1), rings=(i == 1), glow=0.65)
        for i in range(9):  # mui ten dut net toi bong xe cu
            k = i / 8
            if (i + int(t * 6)) % 2 == 0:
                x = lerp(238, 380, k)
                y = lerp(720, 668, k) - math.sin(k * math.pi) * 60
                st.el(x - 10, y - 10, x + 10, y + 10, GOLD)
        st.poly([(398, 676), (364, 650), (370, 690)], GOLD)
        bac(st, 152, gy, 392, expr="tit",
            pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.4),
            look=0.9)
        st.tu(610, gy, 394, expr="ngac", pose="scratch", blink=blink_at(t),
              look=-0.8)
        st.badge(360, 468, "TIẾNG XE CŨ Ở CUỐI GHE!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na lang nghe tung bong, bong xe cu hut mot nhip
        kinds = ["xe", "xay", "cu", "de"]
        hot = 2
        for i, kind in enumerate(kinds):
            x = 196 + i * 110
            y = 706 + math.sin(t * 2.6 + i * 1.4) * 8
            if i == hot:
                blend_el(st, x - 92, y - 92, x + 92, y + 92,
                         (255, 232, 140, 110))
            sound_ball(st, x, y, r=48, kind=kind, t=t + i, label=True,
                       rings=(i == hot), glow=0.85 if i == hot else 0.3,
                       vib=1.6 if i == hot else 0.0)
        st.text(416, 606, "PHỤT… PHỤT… (hụt 1 nhịp)", 29, INK, stroke=2)
        st.person("na", 146, gy, 390, expr="cuoi", pose="scratch",
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu(600, gy, 396, expr="ngac", pose="point_l", blink=blink_at(t),
              look=-0.9)
        st.badge(350, 468, "NGHE NHỊP HỤT QUEN THUỘC!", 33, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Tu om bong xe cu gan vao xe, may no hut nhip than quen
        st.scooter(452, gy, length=330, wheel=0.6)
        sound_ball(st, 452, 686, r=56, kind="cu", t=t, rings=True, glow=0.85)
        scooter_rings(st, 306, 946, t, col=GOLD, hiccup=True, big=1.2)
        puffs(st, 296, 972, t, n=4)
        st.tu(146, gy + bob * 0.4, 404, expr="tit",
              pose=talk(t, "hug", "cheer"), blink=blink_at(t), look=0.9)
        st.heart(292, 640 + math.sin(t * 3.4) * 10, 26)
        st.heart(596, 616 + math.sin(t * 3.4 + 1.4) * 10, 20)
        check_mark(st, 612, 796, 34)
        st.badge(350, 468, "ĐÚNG TIẾNG XE MÌNH RỒI!", 35, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Xe keu dung giong cu, ghe sinh to tan ra, kenh yen binh
        out = seg(lt, 0.5, 6.5) * 120
        st.tu(120, gy - abs(math.sin(t * 5.2)) * 9, 392, expr="tit",
              pose="cheer", blink=blink_at(t), look=0.9)
        st.person("bap", 582, gy - abs(math.sin(t * 5.2 + 1)) * 9, 400,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6), look=-0.9)
        mini_boat(st, 128 - out, 978, s=0.76, awn=PINK, wave_t=t)
        mini_boat(st, 592 + out, 978, s=0.76, awn=GREEN, wave_t=t + 1)
        st.scooter(360, gy - 2, length=320, wheel=t * 2.4)
        sound_ball(st, 360, 682, r=54, kind="cu", t=t, rings=True, glow=0.8)
        scooter_rings(st, 222, 940, t, col=GOLD, hiccup=True, big=1.1)
        st.badge(360, 468, "XE KÊU ĐÚNG GIỌNG CŨ RỒI!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Bac tang bong nho tieng khoi dong, Tu gan vao chia khoa
        k = seg(lt, 1.0, 4.2)
        bx = lerp(268, 462, k)
        by = lerp(700, 682, k) - math.sin(k * math.pi) * 84
        sound_ball(st, bx, by, r=46, kind="de", t=t, rings=True, glow=0.85)
        if k > 0.92:
            key_ball(st, 536, 632, t=t)
        bac(st, 152, gy, 392, expr="cuoi",
            pose=talk(t, "hold", "point"), blink=blink_at(t, 0.4), look=0.9)
        st.tu(594, gy, 398, expr="tit", pose="hold", blink=blink_at(t),
              look=-0.8)
        st.sparkles(360, 664, t, n=7, rad=140, col=GOLD_L)
        st.bubble(360, 556, "TẶNG THÊM NÀY!", 32, tail=(300, 700))
        st.badge(360, 468, "TẶNG TIẾNG KHỞI ĐỘNG DỰ PHÒNG!", 31, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Na nghe thu bong khoi dong: to vang, ca nhay len
        sound_ball(st, 360, 702, r=78, kind="de", t=t, rings=True, vib=3.4,
                   glow=0.9)
        st.rings(360, 702, t, col=RED, n=3, r0=116)
        for i, (fx, ph) in enumerate(((196, 0.0), (300, 1.4), (452, 2.6),
                                      (548, 0.8))):
            kk = (t * 0.85 + ph / 6.28) % 1.0
            fy = 1006 - math.sin(kk * math.pi) * 130
            fish(st, fx, fy, s=0.85, flip=1 if i % 2 == 0 else -1,
                 col=[ORANGE, TEAL, PINK, GOLD][i])
            splash(st, fx, 1018, t + ph, n=5, spread=44)
        st.person("na", 150, gy, 388, expr="ngac", pose="hug",
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu(594, gy, 396, expr="ngac", pose="hug", blink=blink_at(t),
              look=-0.8)
        st.bubble(360, 556, "TO QUÁ TRỜI!", 33, tail=(360, 646))
        st.badge(360, 468, "ĐỀ MÁY VANG, CÁ NHẢY LÊN!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Tu dat xe len bo, ghe hang vay tay chao
        mini_boat(st, 118, 966, s=0.78, awn=PINK, wave_t=t, cup=False)
        mini_boat(st, 606, 966, s=0.78, awn=TEAL, wave_t=t + 1.2, cup=False)
        walk = math.sin(t * 7.5) * 0.9
        st.scooter(430, gy, length=330, wheel=t * 2.0)
        sound_ball(st, 430, 690, r=50, kind="cu", t=t, label=False,
                   rings=True, glow=0.7)
        scooter_rings(st, 292, 946, t, col=GOLD, hiccup=True, big=1.0)
        st.tu(168, gy + bob * 0.5, 402, expr="tit", pose="push",
              blink=blink_at(t), look=0.9, leg=walk)
        st.heart(300, 620 + math.sin(t * 3.4) * 10, 24)
        st.bubble(252, 556, "CẢM ƠN BÁC NHÉ!", 32, tail=(224, gy - 400))
        st.badge(360, 468, "XE CÓ TIẾNG, THÊM DỰ PHÒNG!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Bap cuoi, Tu cat bong khoi dong vao cop khoa ky
        open_k = 1.0 - seg(lt, 3.2, 5.4)
        drop = seg(lt, 1.2, 3.2)
        trunk(st, 360, gy, open_k=open_k, t=t)
        if drop < 1.0:
            sound_ball(st, 360, lerp(652, 916, drop), r=44, kind="de", t=t,
                       label=False, rings=True, glow=0.8)
        if lt > 5.4:
            check_mark(st, 512, 872, 34)
            st.text(360, 652, "KHÓA KỸ RỒI! 🔒".replace(" 🔒", ""), 34, INK,
                    stroke=2)
        st.person("bap", 152, gy - abs(math.sin(t * 5.2)) * 9, 404,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6), look=0.9)
        st.tu(594, gy, 398, expr="tit", pose=talk(t, "hold", "point_l"),
              blink=blink_at(t), look=-0.9)
        st.bubble(226, 556, "CẢ XÓM DẬY LUÔN!", 31, tail=(206, gy - 392))
        st.badge(360, 468, "CẤT VÀO CỐP, KHÓA KỸ NẮP!", 34, PURPLE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Bac vay vot chao, bong am thanh lap lanh tren kenh
        floating_balls(st, t, [(268, 842, 44, "cu"), (366, 902, 50, "xe"),
                               (464, 842, 44, "xay"), (316, 748, 32, "de"),
                               (424, 748, 32, "cu")])
        dip = math.sin(t * 4.4) * 16
        net(st, 224, 748, 322, 640 + dip, t=t)
        bac(st, 160, gy + bob * 0.4, 394, expr="tit",
            pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t, 0.4),
            look=0.9)
        st.tu(594, gy - abs(math.sin(t * 5.2)) * 9, 398, expr="tit",
              pose="cheer", blink=blink_at(t), look=-0.8)
        for i in range(12):
            kk = (t * 0.5 + i / 12) % 1.0
            x = 60 + (i * 57) % 600
            y = 540 + kk * 260
            st.star(x, y, 12, [GOLD, TEAL, RED, PINK][i % 4], rot=t + i)
        st.bubble(486, 556, "HẸN GẶP LẠI!", 32, tail=(548, gy - 392))
        st.badge(360, 468, "TIẾNG RƠI LÀ BÁC VỚT HẾT!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    img = apply_camera(st.img, cam_at(t, sc))
    if overlay:
        img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    k = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, k)
    return (lerp(x0, x1, k), lerp(y0, y1, k), 1 + (z - 1) * 0.55)


def apply_camera(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))) \
              .resize((W, H), Image.LANCZOS)


def draw_overlays(img, t, sc):
    img = img.convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    f = ImageFont.truetype(FONT_B, 15)
    txt = "XE39 • CHỢ NỔI BÁN TIẾNG ĐỘNG CƠ"
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([14, 12, 14 + tw + 28, 46], radius=17,
                        fill=(16, 20, 34, 225), outline=(255, 214, 64, 255),
                        width=2)
    d.text((28, 20), txt, font=f, fill=(255, 240, 205, 255))
    if t < 5.0:
        txt2 = "bản chờ giọng TTS"
        tw2 = d.textlength(txt2, font=f)
        d.rounded_rectangle([W - tw2 - 42, 12, W - 14, 46], radius=17,
                            fill=(232, 64, 64, 230),
                            outline=(255, 255, 255, 255), width=2)
        d.text((W - tw2 - 28, 20), txt2, font=f, fill=(255, 255, 255, 255))
    f_name = ImageFont.truetype(FONT_B, 17)
    f_txt = ImageFont.truetype(FONT_B, 21)
    lines = wrap_text(d, sc["text"], f_txt, W - 72)[:3]
    box_h = 46 + len(lines) * 27
    y0 = H - box_h - 16
    d.rounded_rectangle([16, y0, W - 16, H - 16], radius=18,
                        fill=(13, 17, 28, 228), outline=(255, 255, 255, 90),
                        width=2)
    name = sc["speaker"].upper()
    nw = d.textlength(name, font=f_name) + 22
    col = SPEAKER_COLOR.get(sc["speaker"], (255, 255, 255))
    d.rounded_rectangle([30, y0 + 10, 30 + nw, y0 + 40], radius=15,
                        fill=col + (255,))
    d.text((41, y0 + 15), name, font=f_name, fill=(24, 28, 40, 255))
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f_txt)
        d.text(((W - tw) / 2, y0 + 48 + i * 27), ln, font=f_txt,
               fill=(255, 255, 255, 255), stroke_width=2,
               stroke_fill=(0, 0, 0, 255))
    return img


# ---------------------------------------------------------------- am thanh
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(39)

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

    def noise(dur, gain=0.25, lp=40, decay=None, sweep=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if sweep:
            out = np.zeros(length)
            csum = np.concatenate([[0], np.cumsum(sig)])
            for i in range(length):
                kk = max(1, int(lerp(sweep[0], sweep[1], i / length)))
                lo = max(0, i - kk)
                out[i] = (csum[i + 1] - csum[lo]) / (i + 1 - lo) * math.sqrt(kk)
            sig = out
        elif lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def splash_sfx(t0, gain=0.20, pan=0.0, count=3):
        for i in range(count):
            add(noise(0.34, gain, lp=10, sweep=(4, 26), decay=0.26),
                t0 + i * 0.30, pan=pan)
            add(tone(620 - i * 90, 240, 0.20, gain * 0.5, "sine", decay=0.10),
                t0 + i * 0.30, pan=pan)

    def pop(t0, gain=0.22, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def bubble_bloop(t0, count=5, gain=0.13):
        for i in range(count):
            f = 340 + (i % 4) * 130
            add(tone(f, f * 1.7, 0.18, gain, "sine", decay=0.10),
                t0 + i * 0.34, pan=-0.5 + (i % 4) * 0.33)

    def twinkle(t0, count=6, gain=0.10):
        for i in range(count):
            f = [1568, 2093, 2637, 3136][i % 4]
            add(tone(f, f, 0.30, gain, "sine", decay=0.18), t0 + i * 0.21,
                pan=-0.5 + (i % 4) * 0.33)

    def click(t0, gain=0.22, pan=0.0):
        add(noise(0.04, gain, lp=4, decay=0.025), t0, pan=pan)
        add(tone(1250, 900, 0.08, gain * 0.7, "square", decay=0.05), t0,
            pan=pan)

    def whoosh(t0, dur=0.9, gain=0.16, down=True):
        add(noise(dur, gain, sweep=(18, 3) if down else (3, 18),
                  decay=dur * 0.75), t0)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def cheer(t0, count=6, gain=0.10):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def blender(t0, dur=4.5, gain=0.13):
        """May xay sinh to: re cao + nhieu xay trai cay."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 420 + 90 * np.sin(2 * np.pi * 6.5 * tt) \
            + np.linspace(0, 130, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sign(np.sin(ph)) * 0.5 + 0.5 * np.sin(ph)) \
            * env(length, 0.12) * gain
        add(sig, t0)
        add(noise(dur, gain * 0.8, lp=6), t0)
        for i in range(6):  # cuc trai cay dap vao thanh coi
            add(noise(0.06, gain * 0.9, lp=8, decay=0.04),
                t0 + 0.4 + i * dur / 7, pan=-0.4 + (i % 3) * 0.4)

    def engine_putt(t0, dur=4.5, gain=0.16, hiccup=False):
        """May xe phut phut; hiccup = hut mot nhip quen thuoc."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(68, 112, length) + 7 * np.sin(2 * np.pi * 6 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        pulse = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 8.5 * tt))
        if hiccup:
            gap = ((tt % 1.18) > 0.94).astype(float)
            pulse = pulse * (1 - 0.92 * gap)
        sig = (np.sign(np.sin(ph)) * 0.55 + 0.45 * np.sin(ph)) * pulse \
            * env(length, 0.15) * gain
        add(sig, t0)
        add(noise(dur, gain * 0.3, lp=24), t0)

    def starter(t0, gain=0.20, dur=1.5):
        """De may: ke ke ke roi no bung."""
        for i in range(4):
            add(tone(180 + i * 26, 130, 0.16, gain * 0.8, "square",
                     decay=0.09), t0 + i * 0.20)
            add(noise(0.08, gain * 0.5, lp=10, decay=0.05), t0 + i * 0.20)
        engine_putt(t0 + 0.86, dur, gain * 1.15, hiccup=True)

    def lock_click(t0):
        click(t0, 0.26)
        add(tone(880, 880, 0.35, 0.12, "sine", decay=0.22), t0 + 0.10)
        click(t0 + 0.28, 0.20, pan=0.3)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.12, "pluck", decay=0.30),
                t0 + i * 0.36)

    # ---------- nhac nen ke thua NHAC-039 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-039*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (42, 0.98), (60, 0.94),
                     (78, 1.0), (96, 0.96), (114, 0.98), (132, 0.95),
                     (150, 1.0), (159, 0.9)]
        pos = 0
        while pos < n:
            seg_len = min(len(loop), n - pos)
            t_mid = (pos + seg_len / 2) / SR
            g = track(t_mid, gain_keys)
            mix[pos:pos + seg_len] += loop[:seg_len] * g
            pos += seg_len
    else:
        chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
                  (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
        tcur, bi = 0.0, 0
        while tcur < DUR - 0.2:
            for f in chords[bi % 4]:
                add(tone(f, f, 2.0, 0.07, "sine"), tcur)
            add(tone(chords[bi % 4][0] / 2, chords[bi % 4][0] / 2, 1.8,
                     0.16, "pluck", decay=0.9), tcur)
            tcur += 2.0
            bi += 1

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-153*.wav", 0.3, 0.9)      # mo man vot tieng xe
    asset_at("assets/sfx/SFX-154*.wav", 3.4, 0.85)     # luat bong tieng may
    asset_at("assets/sfx/SFX-155*.wav", 51.4, 0.85)    # rac roi may xay
    asset_at("assets/sfx/SFX-156*.wav", 150.4, 0.9)    # chot hai vot het

    # ---------- SFX synth theo canh
    splash_sfx(0.5, 0.20, pan=0.25)                    # 1 vot vot
    bubble_bloop(1.4, 4)
    pop(2.3, 0.18)
    splash_sfx(3.6, 0.16, count=4)                     # 2 kenh day bong
    bubble_bloop(5.2, 7)
    twinkle(8.6, 6, 0.10)
    engine_putt(13.6, 2.2, 0.13)                       # 3 cham la keu
    pop(16.1, 0.16)
    engine_putt(17.4, 2.2, 0.13)
    pop(19.9, 0.16)
    twinkle(21.2, 5, 0.09)
    click(23.6, 0.20)                                  # 4 xe mat tieng
    click(25.2, 0.16, pan=-0.3)
    sad(26.6)
    splash_sfx(29.6, 0.13, count=2)
    blender(33.5, 4.6, 0.12)                           # 5 bong may xay
    bubble_bloop(38.6, 4)
    arp(40.0, [659, 784, 988], 0.14, 0.10)
    bubble_bloop(42.5, 6)                              # 6 xep hang bong
    pop(45.2, 0.15)
    pop(46.8, 0.15, pan=0.4)
    arp(48.4, [523, 587, 659, 784], 0.16, 0.10)
    click(51.6, 0.20)                                  # 7 gan bong may xay
    blender(52.2, 6.2, 0.14)
    cheer(57.6, 5, 0.10)
    blender(60.4, 5.6, 0.13)                           # 8 ghe sinh to vay
    whoosh(62.2, 1.6, 0.13)
    cheer(66.4, 6, 0.10)
    blender(69.4, 5.2, 0.13)                           # 9 xep hang cho xay
    bubble_bloop(75.2, 4)
    pop(76.8, 0.16)
    splash_sfx(78.5, 0.15, count=3)                    # 10 tieng xe cu cuoi ghe
    bubble_bloop(81.0, 5)
    arp(84.4, [587, 740, 880], 0.14, 0.11)
    engine_putt(87.6, 2.0, 0.12, hiccup=True)          # 11 nghe nhip hut
    pop(90.0, 0.15)
    engine_putt(90.8, 3.4, 0.15, hiccup=True)
    twinkle(94.6, 5, 0.10)
    click(96.6, 0.20)                                  # 12 gan tieng xe cu
    engine_putt(97.2, 6.4, 0.16, hiccup=True)
    cheer(102.6, 6, 0.10)
    engine_putt(105.5, 5.6, 0.15, hiccup=True)         # 13 dung giong cu
    splash_sfx(108.6, 0.12, count=2)
    cheer(111.6, 6, 0.10)
    pop(114.6, 0.20)                                   # 14 tang khoi dong
    whoosh(115.2, 1.4, 0.13, down=False)
    starter(117.6, 0.16, 1.6)
    twinkle(120.6, 6, 0.10)
    starter(123.5, 0.22, 2.2)                          # 15 de vang ca nhay
    splash_sfx(126.4, 0.20, count=5)
    bubble_bloop(129.4, 4)
    engine_putt(132.5, 5.8, 0.15, hiccup=True)         # 16 dat xe len bo
    splash_sfx(135.6, 0.12, count=2)
    arp(138.6, [659, 784, 988, 1175], 0.13, 0.11)
    pop(141.6, 0.18)                                   # 17 cat vao cop
    whoosh(142.4, 1.2, 0.12)
    lock_click(146.6)
    cheer(148.0, 5, 0.10)
    splash_sfx(150.6, 0.16, count=4)                   # 18 vay vot chao
    bubble_bloop(153.2, 6)
    cheer(155.4, 7, 0.11)
    arp(156.8, [659, 784, 988, 1175, 1319], 0.12, 0.11)

    fade = int(0.25 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)[:, None]
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None]
    mix *= 0.94 / max(1e-6, np.abs(mix).max())
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------- SRT/thumb/SEO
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
    st = Stage(_bg("cho"))
    waves(st, 1.6)
    floating_balls(st, 1.6, [(470, 952, 36, "cu"), (566, 896, 30, "de")])
    st.scooter(452, 1128, length=360, wheel=0.6)
    scooter_rings(st, 292, 1010, 1.6, col=ORANGE, big=1.2)
    st.tu(166, 1146, 472, expr="ngac", pose="point", blink=0, look=0.9)
    sound_ball(st, 452, 806, r=72, kind="xay", t=1.6, rings=True, vib=2.6,
               glow=0.85)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CHỢ NỔI BÁN", (255, 214, 64)),
                                    ("TIẾNG ĐỘNG CƠ", (255, 255, 255)),
                                    ("XE KÊU MÁY XAY?!", (110, 220, 210)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 70 + i * 118), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE39", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "TIẾNG MÁY NỔI THÀNH BÓNG TRÊN KÊNH!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(13, 148, 138, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE39.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE39"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE39.mp4", "srt": "XE39.srt",
                    "thumbnail": "XE39.jpg", "seo_json": "XE39-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE39.json",
                    "engine": "engine/render_xe39.py"}
    seo.setdefault("declarations", {"made_for_kids": None, "ai_content": None,
                                    "note": "Chưa tự khai — chờ quyết định của Tu khi đăng"})
    seo["declarations"]["made_for_kids"] = None
    seo["declarations"]["ai_content"] = None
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
        times = [float(x) for x in sys.argv[3].split(",")] \
            if len(sys.argv) > 3 else \
            [1.8, 8, 18, 28, 37.5, 46.5, 55.5, 64.5, 73.5, 82.5, 91.5, 100.5,
             109.5, 118.5, 127.5, 136.5, 145.5, 154.5]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]),
                             sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
    elif what == "seo":
        print(write_seo(sys.argv[2]))
