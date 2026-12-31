"""Render tron tap XE19 "Suong mu ban theo can" (163s, 18 canh, kich-ban/XE19.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE17).
Gag: suong cat trong cop no theo nhiet do -> co ban suong thai lat suong day
nhu dau o cho vung cao, Tu mua bo cop, nang trua suong bung che kin ben xe,
Na dan suong vao kho lanh ep thanh vien, mot vien tha vao tra nong lam ca
quan tra bien mat trong suong. Camera zoom/pan that, phu de dot + SRT.
Am thanh: NHAC-019 loop + SFX synth (dao thai suong, suong xi, may lanh u u,
coi xe trong suong, vien suong leng keng, tra soi) + SFX ke thua xe19
(SFX-073..076).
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

# Co ban suong (khan mo qua, ao cham) + chu quan tra (ria bac, tap de)
chars.DESIGNS["co"] = dict(top=(32, 150, 170, 255), top_sh=(22, 116, 134, 255),
                           pants=(96, 64, 140, 255), shoe=(90, 60, 40, 255),
                           hair="ponytail", chubby=1.04,
                           skin=(255, 210, 176, 255))
chars.DESIGNS["tra"] = dict(top=(120, 140, 90, 255), top_sh=(94, 112, 68, 255),
                            pants=(84, 72, 58, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.06,
                            skin=(248, 196, 156, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE19.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Cô bán sương": (110, 220, 235),
                 "Chủ quán trà": (160, 230, 170)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
FOG = (240, 248, 255)
FOG_SH = (196, 220, 240, 255)
ICE = (170, 225, 250, 255)
GRASS_D = (62, 158, 76, 255)
ASPH = (96, 102, 116, 255)
WOOD = (186, 138, 88, 255)
WOOD_D = (140, 98, 60, 255)
LEAF = (62, 176, 92, 255)


def D(v):
    return v * S


def mixc(a, b, k):
    return tuple(int(lerp(a[i], b[i], k)) for i in range(3)) + (255,)


# ---------------------------------------------------------------- boi canh
def _bg(kind="cho"):
    key = ("bg19", kind)

    def make():
        img = Image.new("RGB", (W, H), (170, 225, 250))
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

        def sky(sun=True):
            top, bot = (86, 172, 242), (216, 246, 252)
            for i in range(10):
                k = i / 9
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 58), W, X((i + 1) * 58)], fill=col)
            if sun:
                for i in range(8):
                    a = i * math.pi / 4
                    line([(632 + math.cos(a) * 62, 86 + math.sin(a) * 62),
                          (632 + math.cos(a) * 84, 86 + math.sin(a) * 84)],
                         (255, 214, 64, 255), 7)
                el(580, 34, 684, 138, (255, 224, 92, 255), OUTLINE, 4)
                el(600, 54, 664, 118, (255, 242, 166, 255))

        def mountains():
            poly([(-40, 560), (150, 300), (340, 560)], (104, 168, 140, 255))
            poly([(200, 580), (430, 255), (660, 580)], (82, 150, 124, 255))
            poly([(470, 560), (645, 330), (800, 560)], (116, 178, 148, 255))
            # dinh nui may trang (san may)
            for (mx, my) in [(150, 318), (430, 275), (645, 348)]:
                el(mx - 56, my - 26, mx + 56, my + 30, (245, 250, 255, 235))
                el(mx - 34, my - 44, mx + 34, my + 8, (255, 255, 255, 240))
            for (tx, ty, ts_) in [(96, 492, 42), (566, 500, 40),
                                  (656, 532, 32), (52, 550, 32)]:
                poly([(tx - ts_ * 0.5, ty), (tx, ty - ts_ * 1.5),
                      (tx + ts_ * 0.5, ty)], (44, 128, 84, 255))
                rr(tx - 5, ty - 4, tx + 5, ty + 20, 3, WOOD_D)

        def ground_road(y0=1006):
            d.rectangle([0, X(y0 - 90), W, H], fill=(150, 205, 120))
            poly([(-20, y0), (740, y0 - 26), (740, 1160), (-20, 1186)],
                 ASPH, outline=None)
            for i in range(6):
                x = i * 140 - 30
                line([(x, y0 + 72 - i * 5), (x + 72, y0 + 70 - i * 5)],
                     (255, 240, 180, 230), 7)

        def awning(cx, cy, wdt=330, s=1.0, c1=RED):
            for px in (-wdt * 0.44, wdt * 0.44):
                rr(cx + px - 8 * s, cy, cx + px + 8 * s, cy + 260 * s, 5,
                   WOOD_D, OUTLINE, 3)
            for i in range(6):
                x0 = cx - wdt * 0.56 + i * wdt * 1.12 / 6
                x1 = cx - wdt * 0.56 + (i + 1) * wdt * 1.12 / 6
                poly([(x0, cy + 18 * s), (x0 + wdt * 0.06, cy - 44 * s),
                      (x1 + wdt * 0.06, cy - 44 * s), (x1, cy + 18 * s)],
                     c1 if i % 2 == 0 else (255, 246, 226, 255))

        if kind == "cho":
            sky(); mountains()
            awning(210, 612, 380, 1.0)
            rr(44, 838, 376, 884, 8, WOOD, OUTLINE, 3)       # ban quay
            rr(64, 884, 84, 940, 4, WOOD_D)
            rr(336, 884, 356, 940, 4, WOOD_D)
            # ro rau + ro hoa cho vung cao
            for (bx, cols) in [(86, [(240, 90, 70), (255, 170, 60),
                                     (110, 210, 120)]),
                               (318, [(240, 110, 170), (255, 214, 64),
                                      (160, 120, 240)])]:
                for i, col in enumerate(cols):
                    el(bx + i * 26 - 16, 786 - (i % 2) * 14,
                       bx + i * 26 + 16, 818 - (i % 2) * 14, col + (255,),
                       OUTLINE, 2)
                poly([(bx - 34, 812), (bx + 86, 812), (bx + 70, 848),
                      (bx - 18, 848)], (196, 148, 92, 255))
            rr(452, 452, 698, 518, 16, TEAL, (255, 255, 255, 255), 4)
            txt(575, 485, "CHỢ VÙNG CAO", 31)
            rr(566, 518, 584, 660, 5, WOOD_D, OUTLINE, 3)
            ground_road()
            return img.convert("RGBA")

        if kind == "ben":
            sky(); mountains()
            # mai ben xe + ghe cho
            rr(36, 560, 470, 596, 10, (66, 110, 170, 255), OUTLINE, 3)
            for px in (64, 240, 436):
                rr(px, 596, px + 16, 900, 5, (90, 100, 120, 255), OUTLINE, 2)
            rr(56, 838, 300, 872, 8, WOOD, OUTLINE, 3)
            rr(72, 872, 90, 918, 4, WOOD_D)
            rr(262, 872, 280, 918, 4, WOOD_D)
            rr(452, 452, 698, 518, 16, (66, 110, 170, 255),
               (255, 255, 255, 255), 4)
            txt(575, 485, "BẾN XE", 42)
            rr(566, 518, 584, 660, 5, WOOD_D, OUTLINE, 3)
            # bang gio xe
            rr(496, 640, 676, 770, 10, (255, 252, 244, 255), OUTLINE, 3)
            txt(586, 668, "GIỜ XE", 30, INK)
            for i in range(3):
                line([(520, 700 + i * 26), (652, 700 + i * 26)],
                     (170, 185, 205, 255), 7)
            ground_road()
            return img.convert("RGBA")

        if kind == "kho":
            # trong kho lanh: tuong xanh bang, ke hang, bong tuyet
            top, bot = (120, 190, 230), (205, 238, 250)
            for i in range(12):
                k = i / 11
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 80), W, X((i + 1) * 80)], fill=col)
            for px in (60, 330, 600):                        # cot bang
                rr(px, 180, px + 44, 980, 10, (170, 222, 248, 200),
                   (255, 255, 255, 255), 3)
            rr(452, 452, 698, 518, 16, (40, 120, 190, 255),
               (255, 255, 255, 255), 4)
            txt(575, 485, "KHO LẠNH", 40)
            # ke hop lanh hai ben
            for (sx, sy) in [(36, 700), (36, 812), (560, 700), (560, 812)]:
                rr(sx, sy, sx + 150, sy + 16, 5, (90, 140, 180, 255),
                   OUTLINE, 2)
                for i in range(3):
                    rr(sx + 8 + i * 48, sy - 52, sx + 48 + i * 48, sy, 6,
                       (220, 242, 252, 255), OUTLINE, 2)
            d.rectangle([0, X(980), W, H], fill=(225, 244, 252))
            line([(0, 980), (720, 980)], (170, 215, 240, 255), 6)
            for i in range(7):                               # vet bang san
                line([(40 + i * 104, 1060), (110 + i * 104, 1036)],
                     (255, 255, 255, 200), 6)
            return img.convert("RGBA")

        # tra: quan tra ven ben xe
        sky(); mountains()
        awning(190, 600, 360, 1.0, c1=(62, 170, 96, 255))
        rr(36, 700, 330, 900, 10, (255, 240, 205, 255), OUTLINE, 3)
        poly([(20, 700), (183, 616), (346, 700)], (176, 84, 62, 255))
        rr(146, 786, 214, 900, 6, (120, 78, 52, 255), OUTLINE, 3)
        rr(56, 726, 108, 776, 5, (190, 235, 245, 255), OUTLINE, 3)
        rr(238, 726, 290, 776, 5, (190, 235, 245, 255), OUTLINE, 3)
        rr(452, 452, 698, 518, 16, (62, 150, 84, 255),
           (255, 255, 255, 255), 4)
        txt(575, 485, "QUÁN TRÀ", 40)
        rr(566, 518, 584, 660, 5, WOOD_D, OUTLINE, 3)
        # den long treo
        for (lx, col) in [(420, (240, 90, 80, 255)), (500, GOLD),
                          (640, (240, 110, 170, 255))]:
            line([(lx, 560), (lx, 606)], WOOD_D, 4)
            el(lx - 26, 606, lx + 26, 662, col, OUTLINE, 3)
            line([(lx - 26, 634), (lx + 26, 634)], (255, 255, 255, 200), 4)
        ground_road()
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- gag suong
def fog_puffs(st, cx, cy, t, rad=120, n=9, alpha=200, drift=26, seed=0):
    """Dam suong trang troi: ve tren overlay roi composite 1 lan (alpha deu,
    khong bao hoa trang khi cac dam chong nhau)."""
    ov = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for i in range(n):
        a = i * 2.399 + seed * 1.7
        rr_ = rad * (0.35 + 0.6 * ((i * 37 + seed * 13) % 10) / 10)
        x = cx + math.cos(a) * rr_ + math.sin(t * 0.9 + i * 1.3 + seed) * drift
        y = cy + math.sin(a) * rr_ * 0.55 \
            + math.cos(t * 1.2 + i * 1.7) * drift * 0.45
        pr = rad * (0.34 + 0.16 * math.sin(t * 2.0 + i * 2.3))
        od.ellipse([D(x - pr), D(y - pr * 0.66), D(x + pr), D(y + pr * 0.66)],
                   fill=FOG + (255,))
        od.ellipse([D(x - pr * 0.55), D(y - pr * 0.5),
                    D(x + pr * 0.4), D(y + pr * 0.3)],
                   fill=(255, 255, 255, 255))
    a_ch = ov.split()[3].point(lambda v: int(v * alpha / 255))
    ov.putalpha(a_ch)
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")


def fog_bank(st, t, k=1.0, top=560, bottom=1120):
    """Man suong day che kin khung nhung van thay bong nhan vat."""
    if k <= 0.02:
        return
    ov = Image.new("RGBA", st.img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rectangle([0, D(top), W, D(bottom)], fill=FOG + (255,))
    a_ch = ov.split()[3].point(lambda v: int(v * 0.34 * k))
    ov.putalpha(a_ch)
    st.img.alpha_composite(ov)
    st.d = ImageDraw.Draw(st.img, "RGBA")
    for i, (cx, cy, rad) in enumerate([(150, 760, 190), (400, 700, 220),
                                       (620, 800, 180), (260, 960, 230),
                                       (540, 990, 210), (360, 860, 240)]):
        fog_puffs(st, cx, cy, t, rad=rad, n=8,
                  alpha=int(150 * k), drift=34, seed=i + 1)


def fog_slice(st, cx, cy, w=170, h=64, ang=0.0, leaf=True):
    """Lat suong day trang nhu mieng dau, goi tren la xanh."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    if leaf:
        st.poly([P(-w * 0.62, h * 0.34), P(0, h * 0.62), P(w * 0.62, h * 0.34),
                 P(w * 0.4, h * 0.1), P(-w * 0.4, h * 0.1)], LEAF)
    body = [P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2),
            P(-w / 2, h / 2)]
    st.poly(body, (248, 252, 255, 255))
    st.poly([P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, -h * 0.08),
             P(-w / 2, -h * 0.08)], (255, 255, 255, 255), outline=None)
    st.line([P(-w / 2, h * 0.18), P(w / 2, h * 0.18)], FOG_SH, 6)
    for dx in (-0.3, 0.0, 0.3):                     # vet lanh lap lanh
        x, y = P(dx * w, -h * 0.26)
        st.line([(x - 9, y), (x + 9, y)], ICE, 5)
        st.line([(x, y - 9), (x, y + 9)], ICE, 5)


def fog_cube(st, cx, cy, s=56, ang=0.0):
    """Vien suong dong trang xanh, goc bo, lap lanh."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    st.poly([P(-s / 2, -s / 2), P(s / 2, -s / 2), P(s / 2, s / 2),
             P(-s / 2, s / 2)], (232, 246, 255, 255))
    st.poly([P(-s / 2, -s / 2), P(s / 2, -s / 2), P(s * 0.28, -s * 0.12),
             P(-s * 0.28, -s * 0.12)], (255, 255, 255, 255), outline=None)
    x, y = P(-s * 0.16, s * 0.1)
    st.line([(x - 10, y), (x + 10, y)], ICE, 5)
    st.line([(x, y - 10), (x, y + 10)], ICE, 5)


def cold_wisps(st, cx, cy, t, n=5, hgt=110, alpha=210):
    """Hoi lanh trang boc len, uon luon theo t."""
    for i in range(n):
        ph = ((t * 0.55 + i / n) % 1.0)
        x = cx + (i - (n - 1) / 2) * 34 + math.sin(ph * 9 + i * 2) * 16
        y = cy - ph * hgt
        r = 13 + ph * 26
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              FOG + (int(alpha * (1 - ph)),))


def scale_prop(st, cx, cy, t, tilt=0.0):
    """Can dia cho: tru, don can nghieng, dia can."""
    st.rr(cx - 12, cy - 120, cx + 12, cy + 60, 6, (90, 100, 120, 255),
          OUTLINE, 3)
    st.rr(cx - 52, cy + 52, cx + 52, cy + 78, 8, (66, 76, 96, 255),
          OUTLINE, 3)
    a = tilt * 0.16
    lx, ly = cx - math.cos(a) * 118, cy - 120 + math.sin(a) * 118
    rx, ry = cx + math.cos(a) * 118, cy - 120 - math.sin(a) * 118
    st.line([(lx, ly), (rx, ry)], (90, 100, 120, 255), 11)
    st.el(cx - 17, cy - 137, cx + 17, cy - 103, GOLD, OUTLINE, 3)
    for (px, py) in [(lx, ly), (rx, ry)]:
        st.line([(px, py), (px - 44, py + 52)], (120, 130, 150, 255), 4)
        st.line([(px, py), (px + 44, py + 52)], (120, 130, 150, 255), 4)
        st.arc(px - 52, py + 22, px + 52, py + 84, 15, 165,
               (170, 185, 205, 255), 13)
    return (lx, ly + 44), (rx, ry + 44)


def knife(st, cx, cy, ang=0.0, s=1.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(dx, dy):
        return (cx + (dx * ca - dy * sa) * s, cy + (dx * sa + dy * ca) * s)

    st.poly([P(-70, -16), P(58, -22), P(84, 2), P(58, 16), P(-70, 16)],
            (176, 202, 228, 255))
    st.line([P(-66, 12), P(56, 12)], (150, 170, 195, 255), 6)
    st.rr(*[min(P(58, -13)[0], P(112, 13)[0]), min(P(58, -13)[1], P(112, 13)[1]),
            max(P(58, -13)[0], P(112, 13)[0]), max(P(58, -13)[1], P(112, 13)[1])],
          10, WOOD_D, OUTLINE, 3)


def trunk_fog(st, gx, gy, length=340, open_k=0.0, bulge=0.0, t=0.0,
              cube=False, cake=False):
    """Cop xe: yen bat mo / cop phong len, suong ri ra khe."""
    sx = gx - length * 0.20
    sy = gy - length * 0.60
    if bulge > 0.02:                                  # cop phong nhu bong
        bw = length * (0.20 + 0.13 * bulge)
        bh = 40 + 66 * bulge
        st.el(sx - bw, sy - bh, sx + bw, sy + 40, (255, 205, 66, 255),
              OUTLINE, 3)
        st.el(sx - bw * 0.6, sy - bh * 0.92, sx + bw * 0.3, sy - bh * 0.3,
              (255, 240, 205, 255))
        st.line([(sx - bw * 0.92, sy - 6), (sx + bw * 0.92, sy - 6)],
                (34, 36, 44, 255), 8)
    if open_k > 0.02:
        st.rr(sx - length * 0.20, sy - 6, sx + length * 0.20, sy + 44, 12,
              (52, 56, 68, 255), OUTLINE, 3)
        fog_slice(st, sx - 30, sy - 26, w=150, h=54)
        if cake:
            st.el(sx + 58, sy - 62, sx + 118, sy - 18, (255, 220, 160, 255),
                  OUTLINE, 3)
            st.el(sx + 78, sy - 76, sx + 98, sy - 56, (232, 64, 64, 255),
                  OUTLINE, 2)
        if cube:
            fog_cube(st, sx + 62, sy - 40, s=52, ang=0.1)
        lid_y = sy - 96 * open_k
        st.line([(sx - length * 0.20, sy), (sx - length * 0.36, lid_y)],
                (34, 36, 44, 255), 30)
        st.line([(sx - length * 0.20, sy), (sx - length * 0.36, lid_y)],
                (74, 78, 92, 255), 12)
        cold_wisps(st, sx, sy - 40, t, n=5, hgt=120)


def plate(st, gx, gy, length=340, code="XE19"):
    px, py = gx - length * 0.44, gy - length * 0.34
    st.rr(px - 52, py - 26, px + 52, py + 26, 8, (255, 255, 255, 255),
          OUTLINE, 3)
    st.text(px, py, code, 34, INK)


def co_ban(st, gx, gy, h=420, expr="cuoi", pose="hold", blink=0, look=0.0):
    """Co ban suong: khan mo qua cham bi tren dau."""
    st.person("co", gx, gy, h, expr=expr, pose=pose, blink=blink, look=look)
    hy = gy - h * 0.985
    dome = [(gx + math.cos(a) * h * 0.27, hy + 6 - math.sin(a) * h * 0.21)
            for a in [math.pi * i / 12 for i in range(13)]]
    st.poly(dome, (240, 110, 170, 255))
    st.line([(gx - h * 0.29, hy + 8), (gx + h * 0.29, hy + 8)],
            (214, 76, 140, 255), 14)
    for dx in (-0.15, 0.0, 0.15):
        st.el(gx + dx * h - 9, hy - h * 0.13, gx + dx * h + 9,
              hy - h * 0.13 + 18, (255, 255, 255, 235))
    st.poly([(gx + h * 0.24, hy - 2), (gx + h * 0.38, hy + h * 0.16),
             (gx + h * 0.20, hy + h * 0.20)], (240, 110, 170, 255))


def chu_tra(st, gx, gy, h=415, expr="cuoi", pose="hold", blink=0, look=0.0):
    """Chu quan tra: non la, ria bac, tap de."""
    st.person("tra", gx, gy, h, expr=expr, pose=pose, blink=blink, look=look)
    hy = gy - h * 1.005
    st.poly([(gx - h * 0.34, hy + 6), (gx, hy - h * 0.17),
             (gx + h * 0.34, hy + 6)], (238, 204, 130, 255))
    st.line([(gx - h * 0.30, hy + 2), (gx + h * 0.30, hy + 2)],
            (206, 168, 96, 255), 5)
    st.line([(gx, hy - h * 0.16), (gx - h * 0.20, hy + 4)],
            (206, 168, 96, 255), 4)
    st.line([(gx, hy - h * 0.16), (gx + h * 0.20, hy + 4)],
            (206, 168, 96, 255), 4)
    st.poly([(gx - h * 0.14, gy - h * 0.58), (gx + h * 0.14, gy - h * 0.58),
             (gx + h * 0.17, gy - h * 0.33), (gx - h * 0.17, gy - h * 0.33)],
            (245, 240, 228, 255))


def warn_sign(st, cx, cy, w=300):
    st.rr(cx - w / 2, cy - 74, cx + w / 2, cy + 74, 16,
          (255, 248, 220, 255), RED, 5)
    st.poly([(cx - w / 2 + 18, cy - 52), (cx - w / 2 + 58, cy - 52),
             (cx - w / 2 + 38, cy - 14)], GOLD)
    st.text(cx - w / 2 + 38, cy - 38, "!", 34, INK)
    st.text(cx + 26, cy - 38, "SƯƠNG NỞ THEO", 33, RED)
    st.text(cx + 10, cy + 4, "NHIỆT ĐỘ!", 38, RED)
    st.text(cx, cy + 48, "cất cốp cẩn thận", 26, INK)


def cold_door(st, cx, cy, open_k=0.0, t=0.0):
    """Cua kho lanh mo, hoi lanh tran ra."""
    st.rr(cx - 120, cy - 230, cx + 120, cy + 230, 18, (66, 110, 160, 255),
          OUTLINE, 4)
    st.rr(cx - 96, cy - 206, cx + 96, cy + 206, 12, (30, 70, 120, 255),
          (255, 255, 255, 255), 3)
    if open_k > 0.03:
        ow = 96 * open_k
        st.rr(cx - 96, cy - 206, cx - 96 + ow * 2, cy + 206, 12,
              (200, 236, 252, 255))
        cold_wisps(st, cx, cy + 190, t, n=6, hgt=150, alpha=190)
        fog_puffs(st, cx, cy + 210, t, rad=110, n=7, alpha=190, seed=5)
    st.el(cx + 74, cy - 16, cx + 98, cy + 16, GOLD, OUTLINE, 3)
    st.text(cx, cy - 262, "KHO LẠNH", 36, (40, 120, 190, 255))


def press_machine(st, cx, cy, t):
    """May ep suong: pheu tren, vien suong roi xuong bang chuyen."""
    st.poly([(cx - 96, cy - 210), (cx + 96, cy - 210), (cx + 52, cy - 120),
             (cx - 52, cy - 120)], (120, 170, 210, 255))
    fog_puffs(st, cx, cy - 228, t, rad=86, n=6, alpha=165, seed=7)
    st.rr(cx - 104, cy - 122, cx + 104, cy + 30, 16, (66, 130, 190, 255),
          OUTLINE, 4)
    st.el(cx - 66, cy - 96, cx - 18, cy - 48, (255, 255, 255, 255), OUTLINE, 3)
    st.line([(cx - 42, cy - 72), (cx - 42 + math.sin(t * 5) * 16,
              cy - 88)], RED, 6)
    st.text(cx + 42, cy - 72, "ÉP SƯƠNG", 25)
    st.rr(cx - 44, cy + 30, cx + 44, cy + 74, 8, (40, 70, 110, 255),
          OUTLINE, 3)
    for i in range(3):                               # vien roi lap lai
        ph = ((t * 0.8 + i / 3) % 1.0)
        fog_cube(st, cx, cy + 92 + ph * 120, s=50, ang=ph * 0.8)
    st.rr(cx - 170, cy + 216, cx + 170, cy + 248, 10, (90, 100, 120, 255),
          OUTLINE, 3)
    for i in range(5):
        bx = cx - 140 + ((i * 70 + t * 90) % 300)
        st.el(bx - 13, cy + 222, bx + 13, cy + 242, (60, 66, 82, 255),
              OUTLINE, 2)
    for i in range(3):
        fog_cube(st, cx - 110 + i * 96, cy + 186, s=52, ang=i * 0.12)


def tea_table(st, cx, cy, t, steam=1.0):
    """Ban tra: am tra, ly tra da, hoi boc."""
    st.rr(cx - 150, cy, cx + 150, cy + 26, 8, WOOD, OUTLINE, 3)
    for px in (-122, 106):
        st.rr(cx + px, cy + 26, cx + px + 16, cy + 120, 4, WOOD_D,
              OUTLINE, 2)
    # am tra
    st.el(cx - 118, cy - 72, cx - 38, cy - 4, (62, 150, 120, 255), OUTLINE, 3)
    st.poly([(cx - 44, cy - 58), (cx - 8, cy - 78), (cx - 30, cy - 34)],
            (62, 150, 120, 255))
    st.arc(cx - 128, cy - 76, cx - 62, cy - 18, 95, 265,
           (44, 116, 92, 255), 10)
    st.el(cx - 92, cy - 88, cx - 64, cy - 66, GOLD, OUTLINE, 2)
    # ly tra
    st.poly([(cx + 34, cy - 86), (cx + 108, cy - 86), (cx + 98, cy - 6),
             (cx + 44, cy - 6)], (190, 235, 245, 210))
    st.poly([(cx + 40, cy - 62), (cx + 102, cy - 62), (cx + 98, cy - 10),
             (cx + 44, cy - 10)], (196, 130, 52, 235), outline=None)
    fog_cube(st, cx + 58, cy - 48, s=30, ang=0.2)
    fog_cube(st, cx + 86, cy - 34, s=26, ang=-0.15)
    st.line([(cx + 92, cy - 118), (cx + 76, cy - 40)], RED, 9)
    if steam > 0.03:
        cold_wisps(st, cx + 70, cy - 92, t, n=4, hgt=120 * steam,
                   alpha=int(215 * steam))


def sweat(st, cx, cy, t, n=5):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 3
        x, y = cx + math.cos(a) * 80, cy + math.sin(a) * 52 \
            - abs(math.sin(t * 5 + i)) * 14
        st.poly([(x, y - 17), (x - 11, y + 8), (x + 11, y + 8)],
                (120, 200, 250, 255))
        st.el(x - 11, y - 2, x + 11, y + 16, (120, 200, 250, 255))


def hearts(st, cx, cy, t, n=4, rad=80):
    for i in range(n):
        a = i / n * 2 * math.pi + t * 1.8
        x = cx + math.cos(a) * rad
        y = cy + math.sin(a) * rad * 0.62 - abs(math.sin(t * 4 + i)) * 12
        st.heart(x, y, 20 + 5 * math.sin(t * 5 + i * 2))


def exhaust(st, x, y, t, n=6, power=1.0):
    for i in range(n):
        k = ((t * 2.2 * power + i / n) % 1.0)
        px = x - k * 150 * power
        py = y - k * 46 + math.sin(t * 9 + i * 2) * 8
        r = 10 + k * 30
        st.el(px - r, py - r * 0.75, px + r, py + r * 0.75,
              (210, 218, 228, int(185 * (1 - k))), OUTLINE, 2)


def check_mark(st, cx, cy, s=34, col=(62, 190, 96, 255)):
    st.el(cx - s, cy - s, cx + s, cy + s, (255, 255, 255, 245), col, 6)
    st.line([(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.42),
             (cx + s * 0.55, cy - s * 0.45)], col, 11)


def sun_rays(st, cx, cy, t, k=1.0):
    for i in range(8):
        a = i * math.pi / 4 + t * 0.25
        r0, r1 = 66, 96 + 18 * math.sin(t * 4 + i) * k
        st.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0),
                 (cx + math.cos(a) * r1, cy + math.sin(a) * r1)],
                (255, 190, 40, int(230 * k)), 9)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 670, 1.02), (372, 662, 1.05))
CAM[7] = ((360, 705, 1.01), (360, 712, 1.04))
CAM[17] = ((360, 690, 1.03), (360, 684, 1.06))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("cho"))
    elif sn <= 12:
        st = Stage(_bg("ben"))
    elif sn <= 15:
        st = Stage(_bg("kho"))
    else:
        st = Stage(_bg("tra"))
    if sn not in (13, 14, 15):
        st.clouds(t)

    if sn == 1:
        # Co thai lat suong day tren thot, dat len can
        co_ban(st, 268, gy, 425, expr="cuoi", pose="hold",
               blink=blink_at(t, 0.4), look=0.8)
        st.rr(352, 806, 556, 840, 8, WOOD, OUTLINE, 3)      # thot
        fog_slice(st, 452, 766, w=188, h=76, leaf=False)
        cut = abs(math.sin(t * 3.4))
        knife(st, 452 + math.sin(t * 3.4) * 26, 696 + cut * 36, ang=0.12)
        fog_slice(st, 516, 776, w=70, h=62, ang=0.06, leaf=False)
        cold_wisps(st, 452, 716, t, n=5, hgt=100)
        (lx, ly), (rx, ry) = scale_prop(st, 116, 922, t,
                                        tilt=math.sin(t * 2.2) * 0.7)
        fog_slice(st, lx, ly - 26, w=104, h=44)
        st.tu(642, gy, 360, expr="ngac", pose=talk(t, "point", "wide"),
              blink=blink_at(t), look=-0.9)
        st.badge(360, 492, "THÁI SƯƠNG NHƯ THÁI ĐẬU?!", 36, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Co goi lat suong vao la, hoi lanh toa quanh quay
        co_ban(st, 216, gy, 425, expr="cuoi",
               pose=talk(t, "hold", "point"), blink=blink_at(t, 0.4),
               look=0.9)
        fog_slice(st, 356, gy - 262 + bob, w=176, h=70,
                  ang=math.sin(t * 2.4) * 0.05)
        cold_wisps(st, 356, gy - 310, t, n=6, hgt=140)
        fog_puffs(st, 300, 880, t, rad=150, n=7, alpha=150, seed=2)
        st.sparkles(356, gy - 262, t, n=6, rad=118, col=ICE)
        st.tu(586, gy, 420, expr="ngac", pose="hold",
              blink=blink_at(t), look=-0.9)
        st.badge(360, 492, "SƯƠNG NÚI BÁN THEO CÂN!", 36, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na doc bien canh bao, Tu da mo cop san
        warn_sign(st, 432, 600, w=330)
        st.person("na", 138, gy, 420, expr="lo",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.scooter(540, gy + 44, length=330)
        trunk_fog(st, 540, gy + 44, 330, open_k=seg(lt, 0.4, 1.6), t=t)
        plate(st, 540, gy + 44, 330)
        st.tu(648, gy - 66, 320, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 492, "SƯƠNG NỞ THEO NHIỆT ĐỘ!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Tu bo lat suong vao cop, hoi lanh pha ra, xe tren mu rung thich
        st.scooter(452, gy + 44, length=360)
        k = seg(lt, 0.5, 3.2)
        trunk_fog(st, 452, gy + 44, 360, open_k=1 - seg(lt, 4.2, 5.4), t=t)
        plate(st, 452, gy + 44, 360)
        if lt < 4.4:
            ax = lerp(238, 382, k)
            ay = lerp(gy - 330, gy - 252, k) - math.sin(k * math.pi) * 86
            fog_slice(st, ax, ay, w=150, h=58, ang=math.sin(t * 3) * 0.08)
        shake = math.sin(t * 22) * 3 if lt > 4.4 else 0
        st.tu(168 + shake, gy, 430, expr="tit",
              pose=talk(t, "hold", "cheer"), blink=blink_at(t), look=0.9)
        if lt > 4.4:
            st.rings(168, gy - 545, t, col=ICE, r0=20)
            st.bubble(262, gy - 612, "BÍP ♪", 32, tail=(186, gy - 545))
            cold_wisps(st, 382, gy - 230, t, n=5, hgt=110)
        st.badge(360, 492, "CỐP MÁT LẠNH RỒI!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Bap nhet banh vao cop canh lat suong, dong cop len duong
        st.scooter(452, gy + 44, length=360)
        trunk_fog(st, 452, gy + 44, 360,
                  open_k=1 - seg(lt, 5.6, 7.0), t=t, cake=lt > 2.6)
        plate(st, 452, gy + 44, 360)
        if lt < 2.8:
            k = seg(lt, 0.4, 2.6)
            ax = lerp(618, 470, k)
            ay = lerp(gy - 300, gy - 252, k) - math.sin(k * math.pi) * 70
            st.el(ax - 34, ay - 26, ax + 34, ay + 22, (255, 220, 160, 255),
                  OUTLINE, 3)
            st.el(ax - 11, ay - 40, ax + 11, ay - 20, (232, 64, 64, 255),
                  OUTLINE, 2)
        st.person("bap", 622, gy, 430, expr="tit",
                  pose=talk(t, "hold", "cheer"), blink=blink_at(t, 0.6),
                  look=-0.9)
        hearts(st, 622, gy - 520, t, n=4, rad=70)
        st.tu(150, gy, 420, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.8)
        if lt > 7.0:
            exhaust(st, 452 - 190, gy + 26, t, n=5, power=0.8)
        st.badge(360, 492, "ĐỂ BÁNH VÀO CỐP MÁT!", 36,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Nang len, cop phong dan, suong ri ra khe lan xuong duong
        sun_rays(st, 632, 86, t, k=1.0)
        k = seg(lt, 0.4, 8.6)
        st.scooter(452, gy + 44, length=360)
        trunk_fog(st, 452, gy + 44, 360, bulge=k, t=t)
        plate(st, 452, gy + 44, 360)
        fog_puffs(st, 382, gy - 215, t, rad=46 + 92 * k, n=8,
                  alpha=int(120 + 90 * k), seed=3)
        fog_puffs(st, 360, gy + 66, t, rad=170 * k + 40, n=7,
                  alpha=int(90 + 100 * k), seed=4)
        st.person("na", 152, gy, 420, expr="lo",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(640, gy, 350, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8)
        sweat(st, 152, gy - 450, t, n=4)
        st.badge(360, 492, "NẮNG LÊN, SƯƠNG BẮT ĐẦU NỞ!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Ben xe: suong tu cop bung ra, ca ben mat hut trong man trang
        k = seg(lt, 0.3, 7.5)
        st.scooter(430, gy + 44, length=360)
        trunk_fog(st, 430, gy + 44, 360, bulge=0.55 + 0.45 * k, t=t)
        plate(st, 430, gy + 44, 360)
        st.tu(156, gy, 430, expr="ngac", pose=talk(t, "wide", "point"),
              blink=blink_at(t), look=0.9)
        fog_bank(st, t, k=0.25 + 0.75 * k, top=600)
        fog_puffs(st, 360, gy - 260, t, rad=150 + 160 * k, n=9,
                  alpha=int(120 + 55 * k), seed=6)
        st.badge(360, 492, "SƯƠNG BUNG KÍN BẾN XE!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Bap quo tay trong suong, cham yen xe lanh ngat giat minh
        st.scooter(520, gy + 48, length=320)
        plate(st, 520, gy + 48, 320)
        jump = abs(math.sin(t * 3.2)) * 26 if lt > 4.5 else 0
        st.person("bap", 300, gy - jump, 430, expr="ngac",
                  pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t, 0.6),
                  look=0.9)
        st.tu(128, gy, 380, expr="lo", pose="wide",
              blink=blink_at(t), look=0.9)
        fog_bank(st, t, k=0.92, top=580)
        if lt > 4.5:
            st.sparkles(448, gy - 190, t, n=7, rad=64, col=ICE)
            st.bubble(360, 620, "LẠNH QUÁ!", 34, tail=(330, gy - 470))
        st.badge(360, 492, "CHỈ THẤY SƯƠNG LÀ SƯƠNG!", 35,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Na nhin mat troi trua, coi xe vong ra tu man trang
        sun_rays(st, 632, 86, t, k=1.0)
        st.scooter(540, gy + 52, length=300)
        st.person("na", 200, gy, 425, expr="lo",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(420, gy, 400, expr="lo", pose="scratch",
              blink=blink_at(t), look=0.7)
        fog_bank(st, t, k=0.85, top=600)
        if lt > 3.0:
            st.rings(622, 700, t, col=(255, 170, 60, 255), r0=24)
            st.bubble(560, 612, "BÍP BÍP!", 34, tail=(618, 688))
        st.badge(360, 492, "CÀNG NẮNG, SƯƠNG CÀNG BUNG!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Tu dat xe theo tieng Na, dam may suong bam theo cop
        walk = (lt % 6.0) / 6.0
        sx = lerp(300, 520, walk) if walk < 0.5 else lerp(520, 300, walk * 2 - 1)
        st.scooter(sx, gy + 44, length=340, wheel=t * 2.6)
        trunk_fog(st, sx, gy + 44, 340, bulge=0.8, t=t)
        fog_puffs(st, sx - 70, gy - 300, t, rad=170, n=9, alpha=165, seed=8)
        fog_puffs(st, sx - 190, gy - 210, t, rad=110, n=7, alpha=165, seed=9)
        st.tu(sx - 238, gy - abs(math.sin(t * 8)) * 10, 415, expr="lo",
              pose="push", blink=blink_at(t), look=0.9, leg=leg)
        st.person("na", 648, gy, 360, expr="cuoi", pose="wave_a",
                  blink=blink_at(t, 0.3), look=-0.9)
        st.bubble(596, 596, "BÊN NÀY!", 32, tail=(640, gy - 360))
        fog_bank(st, t, k=0.45, top=760)
        st.badge(360, 492, "ĐÁM MÂY RIÊNG BÁM THEO CỐP!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na mo cua kho lanh, hoi lanh hut suong vao trong
        k = seg(lt, 0.5, 3.0)
        cold_door(st, 505, 800, open_k=k, t=t)
        st.scooter(300, gy + 48, length=320)
        trunk_fog(st, 300, gy + 48, 320, bulge=0.7, t=t)
        fog_puffs(st, 330, gy - 320, t, rad=160, n=9, alpha=160, seed=10)
        for i in range(4):                           # vet hut ve cua kho
            ph = ((t * 0.7 + i / 4) % 1.0)
            ax = lerp(400, 540, ph)
            ay = lerp(gy - 330 + i * 40, 760 + i * 30, ph)
            st.line([(ax - 44, ay), (ax + 10, ay)], ICE, 7)
        st.person("na", 140, gy, 420, expr="cuoi",
                  pose=talk(t, "point", "hold"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(648, gy - 40, 310, expr="ngac", pose="wide",
              blink=blink_at(t), look=-0.7)
        fog_bank(st, t, k=0.4, top=780)
        st.badge(360, 492, "DẪN SƯƠNG VÀO KHO LẠNH!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Suong rut vao kho, ben xe ro net tro lai
        k = seg(lt, 0.4, 7.0)
        cold_door(st, 596, 800, open_k=1.0, t=t)
        st.scooter(392, gy + 44, length=350)
        trunk_fog(st, 392, gy + 44, 350, bulge=0.8 * (1 - k), t=t)
        plate(st, 392, gy + 44, 350)
        fog_puffs(st, lerp(330, 580, k), gy - 320, t,
                  rad=170 * (1 - k) + 50, n=9,
                  alpha=int(150 * (1 - k) + 45), seed=11)
        st.tu(156, gy, 430, expr="tit", pose=talk(t, "cheer", "point"),
              blink=blink_at(t), look=0.9)
        st.person("na", 640, gy - 120, 300, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.7)
        fog_bank(st, t, k=0.75 * (1 - k), top=640)
        if k > 0.75:
            check_mark(st, 360, 640, 40)
            st.sparkles(360, 640, t, n=8, rad=96)
        st.badge(360, 492, "BẾN XE HIỆN LẠI RỒI!", 37, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # May ep nha vien suong, Bap cam vien lanh buot tay
        press_machine(st, 302, 724, t)
        shake = math.sin(t * 24) * 4
        st.person("bap", 540 + shake, gy, 430, expr="ngac",
                  pose=talk(t, "hold", "wide"), blink=blink_at(t, 0.6),
                  look=-0.7)
        fog_cube(st, 540 + shake, gy - 262 + bob, s=72,
                 ang=math.sin(t * 3) * 0.1)
        cold_wisps(st, 540 + shake, gy - 310, t, n=4, hgt=90)
        st.sparkles(540 + shake, gy - 262, t, n=6, rad=76, col=ICE)
        st.person("na", 108, gy - 30, 320, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.3), look=0.9)
        st.tu(664, gy - 60, 300, expr="cuoi", pose="point_l",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 452, "ÉP SƯƠNG THÀNH VIÊN NHƯ ĐÁ BÀO!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Na dong vien suong vao hop cach nhiet, Tu cat mot vien vao cop
        st.rr(272, gy - 190, 468, gy - 60, 16, (120, 200, 235, 255),
              OUTLINE, 4)                                    # hop cach nhiet
        st.rr(262, gy - 226, 478, gy - 186, 14, (66, 150, 200, 255),
              OUTLINE, 3)
        st.text(370, gy - 124, "HỘP LẠNH", 34, INK)
        for i in range(3):
            fog_cube(st, 320 + i * 52, gy - 252, s=44, ang=i * 0.14)
        st.person("na", 140, gy, 420, expr="cuoi",
                  pose=talk(t, "hold", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.scooter(548, gy + 48, length=300)
        trunk_fog(st, 548, gy + 48, 300, open_k=1 - seg(lt, 5.4, 6.8),
                  t=t, cube=lt > 3.4)
        if lt < 3.6:
            k = seg(lt, 0.6, 3.4)
            ax = lerp(430, 488, k)
            ay = lerp(gy - 320, gy - 236, k) - math.sin(k * math.pi) * 60
            fog_cube(st, ax, ay, s=54, ang=k * 0.6)
        st.tu(652, gy - 66, 320, expr="cuoi", pose="hold",
              blink=blink_at(t), look=-0.8)
        st.badge(360, 492, "VIÊN SƯƠNG ĐỂ LÀM MÁT THÔI!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Mot vien nho: cop mat vua du, banh tuoi nguyen
        st.scooter(420, gy + 44, length=360)
        trunk_fog(st, 420, gy + 44, 360, open_k=seg(lt, 0.5, 1.8), t=t,
                  cube=True, cake=True)
        plate(st, 420, gy + 44, 360)
        cold_wisps(st, 350, gy - 250, t, n=4, hgt=96, alpha=170)
        check_mark(st, 560, gy - 330, 36)
        st.tu(150, gy, 430, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        st.person("bap", 626, gy, 390, expr="tit", pose="eat",
                  blink=blink_at(t, 0.6), look=-0.7)
        hearts(st, 626, gy - 470, t, n=4, rad=64)
        st.badge(360, 492, "MỘT VIÊN NHỎ LÀ VỪA ĐỦ!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Chu quan tra moi nghi chan, Tu lay vien suong tha vao ly
        chu_tra(st, 168, gy, 420, expr="cuoi",
                pose=talk(t, "hold", "wave_a"), blink=blink_at(t, 0.5),
                look=0.9)
        tea_table(st, 442, gy - 120, t, steam=0.7)
        st.tu(624, gy, 400, expr="cuoi", pose="hold",
              blink=blink_at(t), look=-0.8)
        fog_cube(st, 556, gy - 300 + bob, s=58, ang=math.sin(t * 2.6) * 0.1)
        cold_wisps(st, 556, gy - 340, t, n=3, hgt=80)
        st.badge(360, 492, "NGHỈ CHÂN UỐNG TRÀ ĐÁ KHÔNG?", 33,
                 (62, 150, 84, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Tha vien suong vao tra nong: hoi trang bung len manh
        k = seg(lt, 1.2, 7.5)
        tea_table(st, 360, gy - 110, t, steam=1.0)
        if lt < 1.6:
            kk = seg(lt, 0.2, 1.5)
            fog_cube(st, lerp(520, 430, kk), lerp(gy - 360, gy - 212, kk),
                     s=58, ang=kk * 0.5)
        fog_puffs(st, 430, gy - 260, t, rad=60 + 210 * k, n=9,
                  alpha=int(110 + 60 * k), seed=12)
        cold_wisps(st, 430, gy - 210, t, n=6, hgt=150 + 130 * k)
        st.tu(150, gy, 430, expr="tit", pose=talk(t, "point", "cheer"),
              blink=blink_at(t), look=0.9)
        st.person("bap", 620, gy, 380, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.6), look=-0.8)
        fog_bank(st, t, k=0.55 * k, top=700)
        st.badge(360, 492, "THẢ VIÊN SƯƠNG VÀO TRÀ NÓNG!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        # Ca quan tra chim trong suong, ca nhom cuoi trong man trang
        tea_table(st, 420, gy - 110, t, steam=1.0)
        chu_tra(st, 140, gy, 400, expr="tit", pose="wave_a",
                blink=blink_at(t, 0.5), look=0.8)
        st.tu(400, gy, 430, expr="tit", pose=talk(t, "cheer", "wide"),
              blink=blink_at(t), look=0.6)
        st.person("na", 610, gy, 390, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.3), look=-0.7)
        fog_bank(st, t, k=0.88, top=590)
        if lt > 2.2:
            st.bubble(196, 616, "TRÀ ĐÂY, TRÀ ĐÂY!", 32, tail=(156, gy - 420))
        hearts(st, 460, 660, t, n=4, rad=90)
        st.badge(360, 492, "QUÁN TRÀ BIẾN MẤT TRONG SƯƠNG!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 5.4:
            st.badge(360, 572, "XE CỘ HOẠT HÌNH • XE19", 34, RED,
                     pop=seg(lt, 5.6, 6.3, "back"))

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
    txt = "XE19 • SƯƠNG MÙ BÁN THEO CÂN"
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
# cuong do hoi suong nen theo canh (cho -> ben xe day -> kho -> quan tra)
FOG_KEYS = [(0, 0.30), (3, 0.35), (13, 0.30), (23, 0.40), (33, 0.38),
            (43, 0.65), (53, 1.0), (63, 0.95), (73, 0.9), (82, 0.8),
            (91, 0.7), (100, 0.45), (109, 0.35), (118, 0.3), (127, 0.25),
            (136, 0.3), (145, 0.75), (154, 1.0), (163, 0.85)]


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(19)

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

    def slice_sfx(t0, count=3, gain=0.16):
        """Dao thai suong xoet: tieng xet cao + tieng mem."""
        for i in range(count):
            add(noise(0.22, gain, sweep=(2, 26), decay=0.13), t0 + i * 0.92)
            add(tone(1800, 700, 0.16, gain * 0.35, "sine", decay=0.08),
                t0 + i * 0.92 + 0.05)

    def hiss(t0, dur=2.4, gain=0.10):
        """Suong xi xi."""
        add(noise(dur, gain, lp=3), t0)
        add(noise(dur * 0.7, gain * 0.6, sweep=(4, 18), decay=dur * 0.5),
            t0 + 0.2)

    def fridge(t0, dur=5.0, gain=0.09):
        """Tu lanh keu u u."""
        add(tone(98, 98, dur, gain, "sine"), t0)
        add(tone(196, 196, dur, gain * 0.45, "sine"), t0)
        add(noise(dur, gain * 0.35, lp=60), t0)

    def fog_swell(t0, dur=4.0, gain=0.20):
        """Suong no bung: hoi tran dan."""
        add(noise(dur, gain, sweep=(40, 6), decay=dur * 0.8), t0)
        add(tone(160, 320, dur, gain * 0.35, "sine", decay=dur * 0.7), t0)

    def birds(t0, count=4, gain=0.07):
        for i in range(count):
            f = 2600 + (i % 3) * 420
            add(tone(f, f * 1.35, 0.14, gain, "sine", decay=0.09),
                t0 + i * 0.34, pan=-0.4 + (i % 3) * 0.4)
            add(tone(f * 1.2, f * 0.95, 0.12, gain * 0.8, "sine",
                     decay=0.08), t0 + i * 0.34 + 0.16,
                pan=-0.4 + (i % 3) * 0.4)

    def bip(t0, count=2, pan=0.0, gain=0.13, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def horn(t0, count=2, gain=0.16):
        for i in range(count):
            add(tone(440, 440, 0.30, gain, "square", decay=0.22),
                t0 + i * 0.44, pan=0.5)
            add(tone(554, 554, 0.30, gain * 0.7, "square", decay=0.22),
                t0 + i * 0.44, pan=0.5)

    def pop(t0, gain=0.30, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def clink(t0, count=4, gain=0.10):
        """Vien suong leng keng."""
        for i in range(count):
            f = 2400 + (i % 3) * 500
            add(tone(f, f * 0.98, 0.24, gain, "sine", decay=0.12),
                t0 + i * 0.30, pan=-0.3 + (i % 3) * 0.3)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def whoosh(t0, dur=0.7, gain=0.20):
        add(noise(dur, gain, sweep=(18, 3), decay=dur * 0.75), t0)

    def engine(t0, dur=3.4, gain=0.18):
        for i, (f0, f1) in enumerate([(85, 165), (120, 210), (150, 240),
                                      (170, 120)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.35, lp=22), t0 + i * dur / 4)

    def cheer(t0, count=6, gain=0.11):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    def shiver(t0, count=8):
        for i in range(count):
            add(tone(1400 + (i % 2) * 300, 1100, 0.07, 0.05, "square",
                     decay=0.04), t0 + i * 0.14, pan=-0.3)

    def tea_splash(t0, gain=0.16):
        add(noise(0.5, gain, lp=8, decay=0.3), t0)
        for i in range(5):
            f = 1100 + rng.random() * 900
            add(tone(f, f * 0.6, 0.10, gain * 0.5, "sine", decay=0.05),
                t0 + 0.1 + i * 0.13, pan=float(rng.uniform(-0.5, 0.5)))

    # ---------- nhac nen ke thua NHAC-019 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-019*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (33, 0.92), (43, 0.98), (53, 1.0),
                     (73, 0.95), (91, 0.96), (109, 1.0), (127, 0.98),
                     (145, 1.02), (163, 0.9)]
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

    # ---------- nen hoi suong lien tuc theo cuong do tung canh (stereo)
    tt = np.arange(n) / SR
    fog_env = np.array([track(float(x), FOG_KEYS) for x in tt[::441]])
    fog_env = np.interp(tt, tt[::441], fog_env)
    for ch in range(2):
        raw = rng.standard_normal(n)
        lp = np.convolve(raw, np.ones(14) / 14, mode="same") * math.sqrt(14)
        hp = raw - np.convolve(raw, np.ones(90) / 90, mode="same")
        mix[:, ch] += (lp * 0.045 + hp * 0.016) * fog_env

    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-073*.wav", 0.3, 0.9)      # mo man lat suong thai day
    asset_at("assets/sfx/SFX-074*.wav", 13.4, 0.85)    # luat suong no theo nhiet
    asset_at("assets/sfx/SFX-075*.wav", 53.4, 0.85)    # rac roi ben xe kin suong
    asset_at("assets/sfx/SFX-076*.wav", 154.4, 0.9)    # chot quan tra trong suong

    # ---------- SFX synth theo canh
    birds(0.2, 3, 0.05)
    slice_sfx(0.4, 3, 0.17)                            # 1 dao thai suong
    ting(2.4, 0.13, 1760, pan=0.4)                     # can leng keng
    hiss(3.6, 3.0, 0.10)                               # 2 suong xi quanh quay
    arp(6.4, [523, 659, 784], 0.14, 0.10)
    clink(9.4, 3, 0.08)
    pop(13.6, 0.18)                                    # 3 bien canh bao
    sad(16.4)
    hiss(19.4, 2.4, 0.09)
    hiss(23.6, 3.2, 0.12)                              # 4 bo suong vao cop
    pop(27.4, 0.22)
    bip(28.6, 2, pan=-0.2)                             # xe tren mu bip thich
    arp(29.6, [659, 784, 988], 0.13, 0.10)
    pop(33.6, 0.18)                                    # 5 banh vao cop
    hiss(35.4, 2.6, 0.10)
    hearts_arp = [1046, 1319, 1568]
    arp(37.4, hearts_arp, 0.14, 0.09)
    engine(40.4, 2.6, 0.15)
    fog_swell(43.6, 5.0, 0.17)                         # 6 cop phong, suong ri
    hiss(46.4, 3.4, 0.12)
    shiver(49.4, 6)
    fog_swell(53.6, 6.0, 0.24)                         # 7 suong bung kin ben
    hiss(56.4, 4.0, 0.14)
    horn(59.4, 2, 0.13)
    pop(63.6, 0.20)                                    # 8 Bap cham yen lanh
    shiver(65.4, 10)
    hiss(67.4, 3.0, 0.11)
    arp(70.4, [494, 587, 740], 0.14, 0.09)
    horn(76.4, 2, 0.16)                                # 9 coi xe trong suong
    fog_swell(78.4, 3.6, 0.18)
    sad(80.4)
    engine(82.6, 3.2, 0.14)                            # 10 dat xe theo tieng Na
    hiss(84.4, 3.0, 0.11)
    bip(87.4, 2, pan=0.5, gain=0.10)
    whoosh(91.6, 2.2, 0.20)                            # 11 hut suong vao kho
    fridge(93.4, 6.0, 0.10)
    hiss(95.4, 3.4, 0.12)
    arp(98.4, [523, 659, 784, 1046], 0.13, 0.10)
    whoosh(100.6, 2.6, 0.18)                           # 12 suong rut, ben ro lai
    fridge(102.4, 5.0, 0.09)
    cheer(105.4, 6, 0.11)
    ting(107.4, 0.15, 2093)
    fridge(109.4, 7.0, 0.10)                           # 13 may ep vien suong
    clink(110.4, 6, 0.11)
    shiver(113.4, 8)
    clink(115.4, 4, 0.10)
    fridge(118.4, 6.0, 0.09)                           # 14 hop cach nhiet
    clink(119.4, 3, 0.09)
    pop(122.4, 0.20)
    arp(124.4, [659, 784, 988], 0.13, 0.10)
    hiss(127.6, 2.6, 0.08)                             # 15 mot vien vua du
    ting(130.4, 0.15, 2093)
    arp(132.4, [784, 988, 1175], 0.13, 0.10)
    birds(136.4, 4, 0.06)                              # 16 quan tra ven ben
    tea_splash(139.4, 0.13)
    clink(142.4, 3, 0.09)
    tea_splash(145.6, 0.18)                            # 17 vien suong vao tra
    fog_swell(146.4, 5.5, 0.24)
    hiss(149.4, 4.0, 0.14)
    shiver(152.4, 6)
    fog_swell(154.6, 5.0, 0.20)                        # 18 quan tra trong suong
    cheer(157.4, 7, 0.11)
    arp(159.4, [659, 784, 988, 1175, 1319], 0.12, 0.12)
    bip(161.2, 2, pan=-0.2)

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
    st.scooter(452, 1106, length=380)
    plate(st, 452, 1106, 380)
    trunk_fog(st, 452, 1106, 380, bulge=0.75, t=1.6)
    fog_puffs(st, 376, 806, 1.6, rad=180, n=9, alpha=165, seed=3)
    cold_wisps(st, 376, 900, 1.6, n=6, hgt=150)
    co_ban(st, 598, 1106, 350, expr="cuoi", pose="hold", blink=0, look=-0.8)
    fog_slice(st, 512, 946, w=146, h=58, ang=-0.06)
    st.tu(182, 1106, 490, expr="ngac", pose="point", blink=0, look=0.9)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("SƯƠNG MÙ", (255, 214, 64)),
                                    ("BÁN THEO CÂN?!", (255, 255, 255)),
                                    ("CẤT CỐP LÀ NỞ BUNG", (140, 220, 255)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE19", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "SƯƠNG CẤT CỐP NỞ THEO NHIỆT ĐỘ!"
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
    src = os.path.join(ROOT, "seo", "XE19.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE19"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE19.mp4", "srt": "XE19.srt",
                    "thumbnail": "XE19.jpg", "seo_json": "XE19-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE19.json",
                    "engine": "engine/render_xe19.py"}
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
        times = [float(x) for x in sys.argv[3].split(",")] \
            if len(sys.argv) > 3 else \
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 86.5, 95.5, 104.5, 113.5,
             122.5, 131.5, 140.5, 149.5, 158.5]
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
