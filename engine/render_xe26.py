"""Render tron tap XE26 "Cay xang ban ngay hom qua" (158s, 18 canh,
kich-ban/XE26.json). Ve 540x960 @15fps khung duy nhat, scale lanczos
1080x1920 @30fps khi ghep (nhan doi khung, nhu XE24).
Gag: xang ngay hom qua - moi lit dua xe+nguoi ve sang hom truoc: xe sach
bong nhung bung doi (sang hom qua chua an), lop va mo dan roi xep (sang
hom qua thung lop), bom dung nua lit ve trua hom qua (lop va xong, bung
no) nhung dung luc chua tra tien va lop -> bac tho doi no.
Am thanh: NHAC-026 loop + SFX synth (bom xang ri ri, bung reo ot ot,
xi hoi lop, dong ho quay nguoc, may xe, bip, ting tra tien) + SFX ke thua
xe26 (SFX-101..104) + nhac ket NCH-026.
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

# Bac ban xang: ao xanh duong tram xang, mu luoi trai do, ria mep bac
chars.DESIGNS["bacxang"] = dict(top=(36, 110, 190, 255), top_sh=(26, 86, 152, 255),
                                pants=(52, 64, 84, 255), shoe=(30, 34, 44, 255),
                                hair="grey", chubby=1.06,
                                skin=(248, 190, 150, 255))
# Bac tho va lop: ao nau cam, khan ran tren dau, tap de, ria mep
chars.DESIGNS["bactho"] = dict(top=(196, 110, 52, 255), top_sh=(164, 88, 40, 255),
                               pants=(70, 66, 78, 255), shoe=(90, 60, 40, 255),
                               hair="grey", chubby=1.10,
                               skin=(244, 182, 140, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE26.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác bán xăng": (110, 200, 255),
                 "Bác thợ vá lốp": (255, 170, 110)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
GOLD = (255, 198, 26, 255)
GOLD_L = (255, 232, 140, 255)
CREAM = (255, 248, 230, 255)
GREY = (120, 130, 145, 255)
GREEN = (62, 190, 96, 255)
ORANGE = (255, 150, 60, 255)
SKY_T, SKY_B = (86, 178, 242), (214, 242, 252)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="tram"):
    key = ("bg26", kind)

    def make():
        img = Image.new("RGB", (W, H), SKY_B)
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

        def sky(sunset=False):
            top, bot = ((250, 150, 90), (255, 226, 170)) if sunset \
                else (SKY_T, SKY_B)
            for i in range(9):
                k = i / 8
                col = tuple(int(lerp(top[j], bot[j], k)) for j in range(3))
                d.rectangle([0, X(i * 58), W, X((i + 1) * 58)], fill=col)
            sx, sy = (600, 430) if sunset else (96, 96)
            for i in range(8):
                a = i * math.pi / 4
                line([(sx + math.cos(a) * 60, sy + math.sin(a) * 60),
                      (sx + math.cos(a) * 84, sy + math.sin(a) * 84)],
                     (255, 214, 64, 255), 7)
            el(sx - 54, sy - 54, sx + 54, sy + 54, (255, 224, 92, 255),
               OUTLINE, 4)
            el(sx - 34, sy - 34, sx + 34, sy + 34, (255, 242, 166, 255))

        def ground(y0=880, road=True):
            d.rectangle([0, X(y0), W, H], fill=(196, 204, 214))
            d.rectangle([0, X(y0), W, X(y0 + 26)], fill=(168, 178, 192))
            if road:
                d.rectangle([0, X(1096), W, H], fill=(92, 100, 116))
                for i in range(6):
                    rr(20 + i * 124, 1168, 88 + i * 124, 1184, 6,
                       (255, 240, 180, 255))
            for i in range(8):
                gx = 30 + (i * 97) % 660
                el(gx, y0 + 52 + (i * 53) % 130, gx + 52,
                   y0 + 64 + (i * 53) % 130, (178, 188, 202, 255))

        def tree(cx, cy, s=1.0):
            line([(cx, cy), (cx + 8 * s, cy - 130 * s)], (140, 98, 60, 255),
                 int(17 * s))
            for (dx, dy, r) in [(-52, -168, 52), (0, -208, 62), (54, -166, 50),
                                (-26, -128, 44), (30, -126, 44)]:
                el(cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s,
                   cy + (dy + r) * s, (72, 178, 96, 255), OUTLINE, 3)

        def sign(cx, cy, s, col=TEAL, size=34, wdt=270):
            rr(cx - wdt / 2, cy - 36, cx + wdt / 2, cy + 36, 16, col,
               (255, 255, 255, 255), 4)
            txt(cx, cy, s, size)
            rr(cx - 9, cy + 36, cx + 9, cy + 150, 5, (140, 98, 60, 255),
               OUTLINE, 3)

        if kind == "tram":
            sky(); ground()
            # mai che tram xang
            for px in (56, 664):
                rr(px - 13, 330, px + 13, 890, 6, (150, 160, 176, 255),
                   OUTLINE, 3)
            rr(18, 238, 702, 332, 26, RED, OUTLINE, 4)
            rr(18, 238, 702, 282, 26, (255, 246, 226, 255), OUTLINE, 3)
            txt(360, 262, "TRẠM XĂNG", 40, RED)
            txt(360, 308, "BÁN NGÀY HÔM QUA", 34, GOLD_L)
            # nha nho + cua so sau
            rr(486, 560, 700, 884, 10, (255, 240, 205, 255), OUTLINE, 3)
            poly([(470, 562), (593, 478), (716, 562)], TEAL)
            rr(522, 620, 612, 716, 8, (170, 226, 248, 255), OUTLINE, 3)
            rr(626, 730, 688, 884, 8, (150, 104, 66, 255), OUTLINE, 3)
            tree(52, 892, 0.85)
            # cot gia xang
            rr(28, 560, 118, 884, 10, (255, 255, 255, 255), OUTLINE, 3)
            rr(28, 560, 118, 622, 10, RED, OUTLINE, 3)
            txt(73, 592, "XĂNG", 26)
            txt(73, 662, "HÔM", 30, INK)
            txt(73, 706, "QUA", 30, RED)
            txt(73, 772, "1 LÍT", 26, TEAL)
            txt(73, 812, "= HÔM QUA", 19, INK)
            return img.convert("RGBA")

        if kind == "duong":
            sky(); ground(860)
            tree(66, 884, 1.05); tree(662, 880, 0.95); tree(560, 866, 0.7)
            # cot moc chi duong
            rr(612, 640, 632, 884, 6, (140, 98, 60, 255), OUTLINE, 3)
            poly([(540, 652), (700, 652), (722, 684), (700, 716),
                  (540, 716)], TEAL)
            txt(624, 684, "VÁ LỐP →", 27)
            poly([(540, 730), (676, 730), (676, 790), (540, 790),
                  (520, 760)], GOLD)
            txt(600, 760, "← HÔM QUA", 24, INK)
            # hang rao + co
            for i in range(7):
                rr(16 + i * 46, 796, 40 + i * 46, 884, 5,
                   (255, 246, 226, 255), OUTLINE, 2)
            rr(8, 822, 330, 842, 5, (232, 200, 150, 255), OUTLINE, 2)
            sign(168, 560, "ĐƯỜNG VỀ TIỆM VÁ", TEAL, 27, 330)
            return img.convert("RGBA")

        # tiem va lop (hoang hon khi kind == tiem_hoang)
        sunset = kind == "tiem_hoang"
        sky(sunset); ground()
        rr(18, 470, 470, 884, 12, (255, 236, 200, 255), OUTLINE, 3)
        poly([(0, 474), (244, 372), (488, 474)], RED)
        rr(44, 392, 444, 466, 16, TEAL, (255, 255, 255, 255), 4)
        txt(244, 430, "TIỆM VÁ LỐP", 42)
        rr(64, 540, 250, 884, 10, (120, 130, 145, 255), OUTLINE, 3)
        for i in range(5):
            line([(72, 596 + i * 58), (242, 596 + i * 58)],
                 (92, 102, 118, 255), 6)
        rr(286, 560, 424, 680, 8, (170, 226, 248, 255), OUTLINE, 3)
        txt(355, 606, "VÁ NHANH", 26, INK)
        txt(355, 644, "LẤY NGAY", 26, RED)
        # chong lop xe + lop treo
        for i in range(3):
            el(528, 806 - i * 62, 664, 886 - i * 62, (52, 56, 68, 255),
               OUTLINE, 3)
            el(564, 828 - i * 62, 628, 864 - i * 62, (240, 244, 248, 255),
               OUTLINE, 3)
        el(540, 520, 660, 640, (52, 56, 68, 255), OUTLINE, 3)
        el(574, 552, 626, 608, (255, 236, 200, 255), OUTLINE, 3)
        line([(600, 470), (600, 522)], OUTLINE, 6)
        tree(700, 892, 0.8)
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def pump(st, cx, gy, liters=None, t=0.0, hose_to=None, glow=False):
    """Cot bom xang: than do/trang, man hinh so lit phat sang, voi bom."""
    st.shadow(cx, gy, 150)
    st.rr(cx - 62, gy - 330, cx + 62, gy, 16, (255, 255, 255, 255), OUTLINE, 4)
    st.rr(cx - 62, gy - 330, cx + 62, gy - 252, 16, RED, OUTLINE, 3)
    st.text(cx, gy - 291, "XĂNG", 30)
    st.text(cx, gy - 262, "HÔM QUA", 21, GOLD_L)
    # man hinh lit
    col = (255, 246, 190, 255) if glow else (226, 240, 248, 255)
    st.rr(cx - 48, gy - 238, cx + 48, gy - 168, 10, col, OUTLINE, 3)
    if liters is not None:
        st.text(cx, gy - 214, f"{liters:.1f}".replace(".", ","), 40, INK)
        st.text(cx, gy - 182, "LÍT", 20, RED)
    else:
        st.text(cx, gy - 203, "— —", 30, GREY)
    st.rr(cx - 48, gy - 152, cx + 48, gy - 96, 8, TEAL, OUTLINE, 3)
    st.text(cx, gy - 132, "1 LÍT =", 19)
    st.text(cx, gy - 106, "HÔM QUA", 19, GOLD_L)
    st.rr(cx - 62, gy - 34, cx + 62, gy, 8, (92, 102, 118, 255), OUTLINE, 3)
    if glow:
        st.sparkles(cx, gy - 203, t, n=6, rad=86, col=GOLD)
    # voi bom + sung bom
    if hose_to:
        hx, hy = hose_to
        pts = [(cx - 62, gy - 210),
               ((cx + hx) / 2 - 30, max(gy - 130, hy + 90)),
               (hx + 34, hy + 44), (hx, hy)]
        st.line(pts, (52, 56, 68, 255), 13)
        st.line(pts, (92, 102, 118, 255), 6)
        st.poly([(hx - 6, hy - 34), (hx + 26, hy - 22), (hx + 14, hy + 8),
                 (hx - 14, hy + 2)], RED)
        st.line([(hx - 2, hy - 30), (hx - 16, hy - 52)], OUTLINE, 8)
    else:
        st.line([(cx + 62, gy - 210), (cx + 92, gy - 140),
                 (cx + 84, gy - 70)], (52, 56, 68, 255), 12)
        st.poly([(cx + 68, gy - 96), (cx + 100, gy - 88), (cx + 92, gy - 58),
                 (cx + 66, gy - 64)], RED)


def bao(st, cx, cy, s=52, bite=0.0, steam_t=None):
    """Banh bao trang: chom xoan tren dinh, hoi nong bay."""
    if steam_t is not None:
        for i in range(3):
            k = (steam_t * 0.7 + i / 3) % 1.0
            x = cx + (i - 1) * s * 0.42 + math.sin(steam_t * 4 + i * 2) * 6
            y = cy - s * 0.72 - k * 56
            st.arc(x - 13, y - 16, x + 13, y + 16, 200, 340,
                   (255, 255, 255, int(210 * (1 - k))), 6)
    st.el(cx - s, cy - s * 0.78, cx + s, cy + s * 0.78,
          (255, 252, 244, 255), OUTLINE, 3)
    st.el(cx - s * 0.62, cy - s * 0.52, cx + s * 0.30, cy + s * 0.30,
          (255, 255, 255, 255))
    for a in (-0.7, -0.25, 0.2, 0.65):
        st.line([(cx + math.sin(a) * s * 0.55, cy - s * 0.34),
                 (cx, cy - s * 0.72)], (226, 214, 196, 255), 5)
    st.el(cx - 11, cy - s * 0.84, cx + 11, cy - s * 0.62,
          (255, 246, 226, 255), OUTLINE, 2)
    if bite > 0:                      # vet can lo nhan
        bx, by = cx + s * 0.78, cy - s * 0.30
        st.el(bx - 24 * bite, by - 20 * bite, bx + 24 * bite,
              by + 20 * bite, (255, 214, 170, 255), OUTLINE, 2)


def tray_bao(st, cx, cy, t):
    bao(st, cx - 44, cy - 30, 40, steam_t=t)
    bao(st, cx + 44, cy - 30, 40, steam_t=t + 0.4)
    bao(st, cx, cy - 66, 42, steam_t=t + 0.8)
    st.poly([(cx - 104, cy), (cx + 104, cy), (cx + 78, cy + 26),
             (cx - 78, cy + 26)], (196, 148, 92, 255))
    st.rr(cx - 110, cy - 10, cx + 110, cy + 4, 6, (170, 120, 72, 255),
          OUTLINE, 3)


def belly(st, gx, gy, h, t, power=1.0):
    """Bung reo: vong song + rung quanh bung Tu."""
    cx, cy = gx, gy - h * 0.44
    st.rings(cx, cy, t * (0.8 + 0.4 * power), col=ORANGE, n=3,
             r0=int(30 * power))
    for i in range(4):
        a = t * 9 + i * math.pi / 2
        x, y = cx + math.cos(a) * 62 * power, cy + math.sin(a) * 40 * power
        st.line([(x - 10, y), (x + 10, y)], ORANGE, 6)


def time_swirl(st, cx, cy, t, rad=170, n=10):
    """Vet sang ngay hom qua xoan quanh xe/nguoi + sao vang."""
    for i in range(n):
        a = t * 2.6 + i * 2 * math.pi / n
        x, y = cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.52
        st.star(x, y, 13 + 5 * math.sin(t * 6 + i * 2), GOLD, rot=a)
        a2 = a - 0.42
        st.line([(cx + math.cos(a2) * rad, cy + math.sin(a2) * rad * 0.52),
                 (x, y)], GOLD_L, 6)


def clock_yesterday(st, cx, cy, t, label="HÔM QUA", back=True, s=74):
    st.el(cx - s, cy - s, cx + s, cy + s, (255, 252, 244, 255), GOLD, 8)
    st.el(cx - s, cy - s, cx + s, cy + s, None, OUTLINE, 3)
    for i in range(12):
        a = i * math.pi / 6
        st.line([(cx + math.cos(a) * s * 0.82, cy + math.sin(a) * s * 0.82),
                 (cx + math.cos(a) * s * 0.94, cy + math.sin(a) * s * 0.94)],
                INK, 4)
    spin = -t * 3.2 if back else t * 1.2
    for ln, ang, wdt in ((0.52, spin * 0.4 - 1.2, 9), (0.78, spin, 6)):
        st.line([(cx, cy), (cx + math.cos(ang) * s * ln,
                            cy + math.sin(ang) * s * ln)], RED, wdt)
    st.el(cx - 9, cy - 9, cx + 9, cy + 9, INK)
    if label:
        st.badge(cx, cy + s + 30, label, 25, RED)


def invoice(st, cx, cy, t, stamp="CHƯA TRẢ", w=250):
    h = w * 1.18
    wob = math.sin(t * 3.2) * 3
    st.rr(cx - w / 2 + 8, cy - h / 2 + 10 + wob, cx + w / 2 + 8,
          cy + h / 2 + 10 + wob, 12, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2 + wob, cx + w / 2, cy + h / 2 + wob, 12,
          CREAM, OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2 + wob, cx + w / 2,
          cy - h / 2 + h * 0.20 + wob, 12, TEAL, OUTLINE, 3)
    st.text(cx, cy - h / 2 + h * 0.10 + wob, "HOÁ ĐƠN VÁ LỐP", int(w * 0.105))
    st.text(cx, cy - h * 0.16 + wob, "Lốp thủng: vá xong", int(w * 0.082), INK)
    st.text(cx, cy - h * 0.02 + wob, "Ngày: HÔM QUA", int(w * 0.082), INK)
    st.text(cx, cy + h * 0.12 + wob, "Tiền vá: chưa trả", int(w * 0.082), RED)
    if stamp:
        st.rr(cx - w * 0.34, cy + h * 0.24 + wob, cx + w * 0.34,
              cy + h * 0.42 + wob, 10, (255, 255, 255, 0), RED, 5)
        st.text(cx, cy + h * 0.33 + wob, stamp, int(w * 0.13), RED)


def money_fly(st, x0, y0, x1, y1, t, n=5):
    for i in range(n):
        k = ((t * 0.55 + i / n) % 1.0)
        x = lerp(x0, x1, k)
        y = lerp(y0, y1, k) - math.sin(k * math.pi) * 90
        ang = math.sin(t * 7 + i * 2) * 0.4
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [(x + dx * ca - dy * sa, y + dx * sa + dy * ca)
               for dx, dy in ((-38, -20), (38, -20), (38, 20), (-38, 20))]
        st.poly(pts, (150, 224, 160, 255))
        st.el(x - 13, y - 13, x + 13, y + 13, (220, 250, 220, 255),
              GREEN, 3)
        st.text(x, y, "₫", 22, (30, 130, 70, 255))


def flat_tire(st, gx, gy, length, k, t, patch=True):
    """Lop sau xep dan theo k (0 cang -> 1 xep han) + vet va mo dan."""
    if k <= 0.02:
        if patch:
            px, py = gx - length * 0.33, gy - length * 0.155
            st.rr(px - 26, py - 40, px + 26, py - 6, 8, GOLD, OUTLINE, 3)
            st.text(px, py - 23, "VÁ", 20, INK)
        return
    px = gx - length * 0.33
    r = length * 0.155
    squash = 1 - 0.42 * k
    st.el(px - r * (1 + 0.16 * k), gy - 2 * r * squash, px + r * (1 + 0.16 * k),
          gy + 4, (52, 56, 68, 255), OUTLINE, 3)
    st.el(px - r * 0.60, gy - 2 * r * squash + r * 0.34, px + r * 0.60,
          gy - r * 0.10, (240, 244, 248, 255), OUTLINE, 3)
    st.el(px - 13, gy - r * squash - 6, px + 13, gy - r * squash + 20,
          GOLD, OUTLINE, 2)
    if patch and k < 0.85:            # vet va mo dan
        a = int(255 * (1 - k / 0.85))
        st.rr(px - 26, gy - 2 * r * squash - 6, px + 26,
              gy - 2 * r * squash + 28, 8, GOLD[:3] + (a,), OUTLINE, 2)
    # hoi xi ra
    for i in range(4):
        kk = (t * 1.6 + i / 4) % 1.0
        x = px - r - 12 - kk * 64
        y = gy - 26 - kk * 44 + math.sin(t * 8 + i) * 6
        st.el(x - 10 - kk * 12, y - 8 - kk * 9, x + 10 + kk * 12,
              y + 8 + kk * 9, (255, 255, 255, int(200 * (1 - kk))))


def plate(st, gx, gy, length=340, code="XE26"):
    px, py = gx - length * 0.44, gy - length * 0.34
    st.rr(px - 52, py - 26, px + 52, py + 26, 8, (255, 255, 255, 255),
          OUTLINE, 3)
    st.text(px, py, code, 34, INK)


def bac_xang(st, gx, gy, h=425, expr="cuoi", pose="point_up", blink=0,
             look=0.0, leg=0.0):
    st.person("bacxang", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    hy = gy - h * 0.985
    dome = [(gx + math.cos(a) * h * 0.27, hy + 6 - math.sin(a) * h * 0.20)
            for a in [math.pi * i / 12 for i in range(13)]]
    st.poly(dome, RED)
    st.line([(gx - h * 0.30, hy + 8), (gx + h * 0.30, hy + 8)],
            (196, 44, 52, 255), 14)
    st.poly([(gx + h * 0.10, hy + 2), (gx + h * 0.40, hy + 16),
             (gx + h * 0.12, hy + 22)], (196, 44, 52, 255))  # luoi trai
    st.text(gx, hy - h * 0.105, "XĂNG", int(h * 0.062))
    # ria mep bac
    st.poly([(gx - h * 0.11, gy - h * 0.285), (gx, gy - h * 0.305),
             (gx + h * 0.11, gy - h * 0.285), (gx + h * 0.06, gy - h * 0.325),
             (gx, gy - h * 0.31), (gx - h * 0.06, gy - h * 0.325)],
            (150, 152, 164, 255))


def bac_tho(st, gx, gy, h=425, expr="cuoi", pose="point", blink=0,
            look=0.0, leg=0.0):
    st.person("bactho", gx, gy, h, expr=expr, pose=pose, blink=blink,
              look=look, leg=leg)
    # tap de kem
    st.poly([(gx - h * 0.14, gy - h * 0.58), (gx + h * 0.14, gy - h * 0.58),
             (gx + h * 0.18, gy - h * 0.33), (gx - h * 0.18, gy - h * 0.33)],
            (245, 240, 228, 255))
    st.rr(gx - h * 0.085, gy - h * 0.455, gx + h * 0.085, gy - h * 0.36, 6,
          (226, 216, 196, 255), OUTLINE, 2)
    st.text(gx, gy - h * 0.515, "VÁ LỐP", int(h * 0.052), TEAL)
    # khan ran tren dau + ria mep
    hy = gy - h * 0.99
    st.rr(gx - h * 0.27, hy - h * 0.055, gx + h * 0.27, hy + h * 0.045, 12,
          TEAL, OUTLINE, 3)
    st.line([(gx - h * 0.27, hy - h * 0.005), (gx + h * 0.27, hy - h * 0.005)],
            GOLD, 6)
    st.poly([(gx - h * 0.11, gy - h * 0.285), (gx, gy - h * 0.305),
             (gx + h * 0.11, gy - h * 0.285), (gx + h * 0.06, gy - h * 0.325),
             (gx, gy - h * 0.31), (gx - h * 0.06, gy - h * 0.325)],
            (90, 92, 104, 255))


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


def calc_board(st, cx, cy, t):
    """Bang tinh cua Na: +0,5 lit -> trua hom qua."""
    st.rr(cx - 230, cy - 150, cx + 230, cy + 150, 18, CREAM, OUTLINE, 4)
    st.text(cx, cy - 112, "NA TÍNH TOÁN", 30, TEAL)
    st.rr(cx - 196, cy - 82, cx - 36, cy + 22, 12, (255, 246, 190, 255),
          GOLD, 4)
    st.text(cx - 116, cy - 52, "+ 0,5", 44, INK)
    st.text(cx - 116, cy - 8, "LÍT NỮA", 26, RED)
    st.line([(cx - 24, cy - 30), (cx + 34, cy - 30)], RED, 11)
    st.poly([(cx + 34, cy - 52), (cx + 78, cy - 30), (cx + 34, cy - 8)], RED)
    clock_yesterday(st, cx + 148, cy - 34, t, label=None, back=False, s=56)
    st.text(cx + 148, cy + 52, "TRƯA", 26, INK)
    st.text(cx + 148, cy + 82, "HÔM QUA", 26, RED)
    st.text(cx - 116, cy + 66, "lốp vá xong ✓", 27, GREEN)
    st.text(cx - 116, cy + 104, "bụng no ✓", 27, GREEN)
    check_mark(st, cx + 196, cy + 108, 30)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.00), (360, 686, 1.03)) for i in range(1, 19)}
CAM[1] = ((360, 660, 1.03), (372, 652, 1.06))
CAM[6] = ((380, 710, 1.02), (392, 716, 1.06))
CAM[9] = ((360, 690, 1.02), (360, 696, 1.05))
CAM[15] = ((360, 695, 1.03), (360, 688, 1.06))
CAM[18] = ((360, 690, 1.03), (360, 690, 1.00))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("tram"))
    elif sn <= 12:
        st = Stage(_bg("duong"))
    elif sn == 18:
        st = Stage(_bg("tiem_hoang"))
    else:
        st = Stage(_bg("tiem"))
    st.clouds(t)

    if sn == 1:
        # Bom xong: xe sach bong loang, bung Tu reo am
        pump(st, 624, gy + 36, liters=3.0, t=t, hose_to=(486, gy - 120),
             glow=True)
        st.scooter(464, gy + 44, length=356, wheel=0.6)
        plate(st, 464, gy + 44, 356)
        st.sparkles(448, gy - 190, t, n=9, rad=150)
        time_swirl(st, 448, gy - 170, t, rad=185, n=8)
        st.tu(182, gy, 428, expr="ngac", pose="hug", blink=blink_at(t),
              look=0.7)
        belly(st, 182, gy, 428, t, 1.15)
        st.bubble(330, 560, "ỌT ỌT ỌT!", 34, tail=(240, gy - 250))
        st.badge(360, 486, "XE SẠCH BONG, BỤNG RÉO ẦM?!", 35, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))

    elif sn == 2:
        # Bac ban xang chi bien tram + cot bom toa vet sang
        st.scooter(520, gy + 52, length=300, wheel=0.6)
        plate(st, 520, gy + 52, 300)
        pump(st, 640, gy + 36, liters=3.0, t=t, glow=True)
        bac_xang(st, 126, gy, 408, expr="cuoi",
                 pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.4),
                 look=0.9)
        st.tu(366, gy, 416, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.7)
        belly(st, 366, gy, 416, t, 0.85)
        clock_yesterday(st, 588, 600, t, label="HÔM QUA", s=56)
        st.badge(330, 470, "TRẠM NÀY BÁN XĂNG NGÀY HÔM QUA!", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na giai thich luat: moi lit = ve sang hom truoc
        st.scooter(516, gy + 52, length=306, wheel=0.6)
        plate(st, 516, gy + 52, 306)
        st.sparkles(516, gy - 180, t, n=7, rad=130)
        st.person("na", 130, gy, 404, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(368, gy, 418, expr="lo", pose="hug", blink=blink_at(t),
              look=-0.6)
        belly(st, 368, gy, 418, t, 1.0)
        clock_yesterday(st, 592, 596, t, label="SÁNG HÔM TRƯỚC", s=56)
        st.badge(322, 462, "MỖI LÍT = VỀ SÁNG HÔM TRƯỚC!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Sang hom qua chua an: Bap dua banh bao, Tu an ngau nghien
        st.scooter(452, gy + 58, length=296, wheel=0.6)
        plate(st, 452, gy + 58, 296)
        st.person("bap", 578, gy, 398, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.6), look=-0.9)
        tray_bao(st, 578, gy - 216, t)
        bite = 0.4 + 0.6 * abs(math.sin(t * 3.4))
        st.tu(224, gy + bob * 0.4, 424, expr="tit",
              pose=talk(t, "eat", "hold"), blink=blink_at(t), look=0.8)
        bao(st, 306, gy - 300 + math.sin(t * 6.8) * 7, 46, bite=bite,
            steam_t=t)
        st.bubble(420, 566, "NGON QUÁ!", 31, tail=(330, gy - 350))
        st.badge(340, 486, "SÁNG HÔM QUA CHƯA ĂN GÌ!", 34, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        # Vua an xong bung lai reo, lop bui hom qua bay khoi xe
        st.scooter(486, gy + 52, length=316, wheel=0.6)
        plate(st, 486, gy + 52, 316)
        for i in range(7):            # bui xam bay nguoc len
            k = (t * 0.45 + i / 7) % 1.0
            x = 486 + math.cos(i * 2.4) * 130 + k * 40
            y = gy - 120 - k * 190
            st.el(x - 20, y - 13, x + 20, y + 13,
                  (170, 176, 188, int(190 * (1 - k))))
        st.sparkles(486, gy - 190, t, n=8, rad=140)
        st.tu(202, gy, 424, expr="ngac", pose="hug", blink=blink_at(t),
              look=0.7)
        belly(st, 202, gy, 424, t, 1.25)
        st.person("bap", 618, gy, 388, expr="ngac", pose="point_l",
                  blink=blink_at(t, 0.6), look=-0.9)
        bao(st, 512, gy - 262, 36, steam_t=t)
        st.bubble(336, 556, "ỌT ỌT NỮA?!", 33, tail=(258, gy - 260))
        st.badge(340, 480, "VỪA ĂN XONG LẠI ĐÓI RỒI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Vet va lop mo dan, lop bat dau xi hoi
        k = seg(lt, 0.6, 8.2)
        st.scooter(470, gy + 52, length=330, wheel=0.6)
        plate(st, 470, gy + 52, 330)
        flat_tire(st, 470, gy + 52, 330, k * 0.75, t)
        st.person("na", 118, gy, 400, expr="lo",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(346, gy, 412, expr="ngac", pose="wide", blink=blink_at(t),
              look=0.8)
        st.bubble(520, 566, "XÌ XÌ XÌ...", 32, tail=(420, gy - 60))
        st.badge(348, 486, "LỐP ĐANG VỀ LÚC BỊ THỦNG!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Tu dat xe lop xep tren duong ve tiem va
        k = (lt % 9.0) / 9.0
        sx = lerp(330, 470, k)
        st.scooter(sx, gy + 52, length=336, wheel=t * 1.6, tilt=-2.5)
        plate(st, sx, gy + 52, 336)
        flat_tire(st, sx, gy + 52, 336, 1.0, t)
        st.tu(sx - 244, gy + abs(math.sin(t * 7.5)) * -6, 414, expr="lo",
              pose="push", blink=blink_at(t), look=0.9, leg=leg)
        sweat(st, sx - 244, gy - 380, t, n=5)
        time_swirl(st, sx, gy - 180, t, rad=190, n=8)
        st.badge(360, 486, "SÁNG HÔM QUA MÌNH THỦNG LỐP!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Bac chi dong ho lit: bom day binh, ve sau ngay hom qua
        pump(st, 600, gy + 40, liters=3.0 + seg(lt, 0.5, 7.5) * 1.5, t=t,
             glow=True)
        st.scooter(392, gy + 56, length=312, wheel=0.6)
        plate(st, 392, gy + 56, 312)
        flat_tire(st, 392, gy + 56, 312, 0.9, t)
        bac_xang(st, 122, gy, 404, expr="cuoi",
                 pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.4),
                 look=0.9)
        st.tu(312, gy, 408, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        clock_yesterday(st, 584, 592, t, label="VỀ SÂU HÔM QUA", s=54)
        st.badge(322, 456, "BƠM CÀNG NHIỀU, VỀ CÀNG SÂU!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        # Na tinh toan: nua lit nua -> trua hom qua
        st.scooter(516, gy + 56, length=300, wheel=0.6)
        plate(st, 516, gy + 56, 300)
        flat_tire(st, 516, gy + 56, 300, 0.8, t)
        st.tu(622, gy, 392, expr="ngac", pose="point_up",
              blink=blink_at(t), look=-0.4)
        calc_board(st, 344, 600, t)
        st.person("na", 112, gy, 396, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.sparkles(622, gy - 472, t, n=6, rad=66)
        st.badge(360, 424, "NỬA LÍT NỮA LÀ ĐÚNG MỐC!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        # Bom dung nua lit: vet sang xoan, lop cang lai dan
        k = seg(lt, 0.8, 7.6)
        pump(st, 634, gy + 40, liters=k * 0.5, t=t, hose_to=(520, gy - 110),
             glow=True)
        st.scooter(440, gy + 52, length=330, wheel=0.6)
        plate(st, 440, gy + 52, 330)
        flat_tire(st, 440, gy + 52, 330, 0.85 * (1 - k), t)
        time_swirl(st, 440, gy - 185, t, rad=200, n=11)
        bac_xang(st, 120, gy, 400, expr="cuoi", pose="grip",
                 blink=blink_at(t, 0.4), look=0.9)
        st.tu(292, gy - abs(math.sin(t * 5.2)) * 8, 412, expr="tit",
              pose=talk(t, "cheer", "point"), blink=blink_at(t), look=0.8)
        if k > 0.92:
            check_mark(st, 440, 560, 40)
        st.badge(340, 478, "ĐÚNG NỬA LÍT, KHÔNG HƠN KHÔNG KÉM!", 29, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Lop cang, bung no nhu trua hom qua
        st.scooter(482, gy + 52, length=322, wheel=0.6)
        plate(st, 482, gy + 52, 322)
        flat_tire(st, 482, gy + 52, 322, 0.0, t)
        st.sparkles(482, gy - 190, t, n=9, rad=145)
        check_mark(st, 376, gy - 130, 34)
        st.tu(208, gy + bob * 0.3, 424, expr="tit", pose="hug",
              blink=blink_at(t), look=0.7)
        st.person("bap", 618, gy - abs(math.sin(t * 5.2)) * 10, 390,
                  expr="tit", pose="cheer", blink=blink_at(t, 0.6),
                  look=-0.8)
        bao(st, 540, gy - 300, 38, steam_t=t)
        st.bubble(360, 556, "NO NÊ RỒI!", 33, tail=(280, gy - 330))
        st.badge(340, 480, "LỐP CĂNG RỒI, BỤNG CŨNG NO!", 33, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        # Na kiem tra: dung moc trua hom qua
        st.scooter(500, gy + 56, length=310, wheel=0.6)
        plate(st, 500, gy + 56, 310)
        flat_tire(st, 500, gy + 56, 310, 0.0, t)
        st.person("na", 128, gy, 404, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.3), look=0.8)
        st.tu(428, gy, 414, expr="tit", pose="wide", blink=blink_at(t),
              look=-0.5)
        st.rr(76, gy - 322, 200, gy - 156, 12, CREAM, OUTLINE, 4)
        st.text(138, gy - 290, "KIỂM TRA", 23, TEAL)
        for i, s in enumerate(("Lốp vá ✓", "Bụng no ✓", "Xe sạch ✓")):
            st.text(138, gy - 250 + i * 38, s, 24, GREEN)
        clock_yesterday(st, 606, 592, t, label="TRƯA HÔM QUA", back=False,
                        s=54)
        st.badge(330, 462, "ĐÚNG MỐC: TRƯA HÔM QUA!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        # Tu no may ve nha, bac ban xang vay chao
        k = seg(lt, 0.4, 8.4)
        sx = lerp(380, 510, k)
        for i in range(5):            # khoi xa
            kk = (t * 0.8 + i / 5) % 1.0
            x = sx - 180 - kk * 90
            y = gy - 30 - kk * 60
            st.el(x - 14 - kk * 16, y - 11 - kk * 12, x + 14 + kk * 16,
                  y + 11 + kk * 12, (230, 236, 244, int(200 * (1 - kk))))
        st.scooter(sx, gy + 52, length=336, wheel=t * 5.0)
        plate(st, sx, gy + 52, 336)
        flat_tire(st, sx, gy + 52, 336, 0.0, t)
        st.tu(sx - 202, gy - abs(math.sin(t * 7.5)) * 5, 408, expr="cuoi",
              pose="grip", blink=blink_at(t), look=0.9, leg=leg)
        bac_xang(st, 88, gy, 356, expr="cuoi",
                 pose=talk(t, "wave_a", "wave_b"), blink=blink_at(t, 0.4),
                 look=0.9)
        st.badge(370, 486, "LẦN SAU ĐỌC KỸ BIỂN TRẠM XĂNG!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Bac tho va lop chay ra vay, tay cam hoa don
        k = seg(lt, 0.3, 3.2)
        bx = lerp(700, 540, k)
        st.scooter(300, gy + 56, length=318, wheel=0.6)
        plate(st, 300, gy + 56, 318)
        st.tu(140, gy, 416, expr="ngac", pose="grip", blink=blink_at(t),
              look=0.9)
        bac_tho(st, bx, gy - abs(math.sin(t * 8)) * 9, 408, expr="ngac",
                pose=talk(t, "wave_a", "point_l"), blink=blink_at(t, 0.5),
                look=-0.9, leg=leg if k < 1 else 0.0)
        invoice(st, bx - 148, gy - 292, t, stamp="CHƯA TRẢ", w=160)
        st.bubble(430, 528, "TÚ ƠI, DỪNG LẠI!", 32, tail=(bx - 60, gy - 400))
        st.badge(330, 462, "BÁC THỢ VÁ LỐP GỌI LẠI KÌA!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        # Hoa don chua thanh toan to giua khung
        st.scooter(210, gy + 62, length=272, wheel=0.6)
        plate(st, 210, gy + 62, 272)
        st.tu(136, gy, 412, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        bac_tho(st, 618, gy, 400, expr="cuoi",
                pose=talk(t, "point_l", "hold"), blink=blink_at(t, 0.5),
                look=-0.9)
        invoice(st, 378, 648, t, stamp="CHƯA TRẢ", w=248)
        sweat(st, 136, gy - 386, t, n=4)
        st.badge(360, 440, "HOÁ ĐƠN HÔM QUA CHƯA TRẢ?!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Na giai thich: ve dung luc chua tra tien
        st.scooter(512, gy + 58, length=300, wheel=0.6)
        plate(st, 512, gy + 58, 300)
        invoice(st, 580, 664, t, stamp="CHƯA TRẢ", w=178)
        st.person("na", 126, gy, 404, expr="cuoi",
                  pose=talk(t, "point", "point_up"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(350, gy, 416, expr="lo", pose="scratch", blink=blink_at(t),
              look=0.6)
        st.bubble(300, 548, "HÔM QUA MÌNH VỘI ĐI...", 29,
                  tail=(360, gy - 430))
        st.badge(330, 462, "VỀ ĐÚNG LÚC CHƯA TRẢ TIỀN!", 33, ORANGE,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        # Bac tho chia tay, Tu moc tui tra tien, ca nhom cuoi
        st.scooter(452, gy + 62, length=296, wheel=0.6)
        plate(st, 452, gy + 62, 296)
        st.tu(224, gy - abs(math.sin(t * 5.2)) * 7, 422, expr="tit",
              pose=talk(t, "hold", "point"), blink=blink_at(t), look=0.8)
        bac_tho(st, 592, gy - abs(math.sin(t * 5.2 + 1)) * 7, 408,
                expr="tit", pose="plead", blink=blink_at(t, 0.5), look=-0.9)
        money_fly(st, 318, gy - 290, 516, gy - 280, t, n=5)
        invoice(st, 614, 548, t, stamp="ĐÃ TRẢ ✓", w=158)
        st.bubble(404, 540, "HA HA HA!", 34, tail=(330, gy - 420))
        st.sparkles(420, gy - 330, t, n=7, rad=110, col=GOLD)
        st.badge(340, 462, "TRẢ NỢ NGÀY HÔM QUA NÀO!", 34, GREEN,
                 pop=seg(lt, 0.2, 0.9, "back"))

    else:  # 18
        # Tra xong, xe bip, chay ve hoang hon, bung reo nhe
        k = seg(lt, 0.4, 8.4)
        sx = lerp(384, 512, k)
        st.scooter(sx, gy + 52, length=336, wheel=t * 5.0)
        plate(st, sx, gy + 52, 336)
        flat_tire(st, sx, gy + 52, 336, 0.0, t)
        st.tu(sx - 204, gy - abs(math.sin(t * 7.5)) * 5, 412, expr="tit",
              pose="grip", blink=blink_at(t), look=0.9, leg=leg)
        belly(st, sx - 204, gy, 412, t, 0.55)
        st.person("bap", 104, gy - abs(math.sin(t * 7.5)) * 6, 372,
                  expr="tit", pose="push", blink=blink_at(t, 0.6), look=0.9,
                  leg=leg)
        bao(st, 188, gy - 268, 36, steam_t=t)
        st.bubble(sx + 60, 566, "BÍP BÍP! ♪", 33, tail=(sx + 110, gy - 300))
        st.sparkles(600, 430, t, n=7, rad=96, col=GOLD_L)
        st.badge(360, 486, "XĂNG HÔM QUA NHẮC NỢ GIỎI NHẤT!", 31, RED,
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
    txt = "XE26 • CÂY XĂNG BÁN NGÀY HÔM QUA"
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
    rng = np.random.default_rng(26)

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

    def pump_hum(t0, dur=2.6, gain=0.13):
        """Bom xang keu ri ri: hum tram + rung + nhieu loc thap."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 92 + 14 * np.sin(2 * np.pi * 6.5 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph))
        sig = sig * (0.75 + 0.25 * np.sin(2 * np.pi * 13 * tt))
        add(sig * env(length, 0.08) * gain, t0, pan=0.25)
        add(noise(dur, gain * 0.55, lp=26), t0, pan=0.25)
        for i in range(int(dur / 0.5)):     # tic tic so lit nhay
            add(tone(1568, 1568, 0.07, 0.07, "sine", decay=0.04),
                t0 + 0.3 + i * 0.5, pan=0.3)

    def belly_rumble(t0, count=3, gain=0.22, pan=-0.2):
        """Bung reo ot ot: xung sin tram uon tan so."""
        for i in range(count):
            length = int(0.42 * SR)
            tt = np.arange(length) / SR
            f = 68 + 46 * np.sin(2 * np.pi * 2.6 * tt + i)
            ph = 2 * np.pi * np.cumsum(f) / SR
            sig = (np.sin(ph) + 0.45 * np.sin(2 * ph)) \
                * env(length, 0.03, 0.26) * gain
            add(sig, t0 + i * 0.52, pan=pan)

    def hiss(t0, dur=1.8, gain=0.16, pan=0.2, down=True):
        add(noise(dur, gain, lp=3, sweep=(3, 16) if down else (16, 3)),
            t0, pan=pan)

    def clock_back(t0, count=7, gain=0.10):
        """Dong ho quay nguoc: tic tac ha dan."""
        for i in range(count):
            f = 1900 - i * 150
            add(tone(f, f * 0.8, 0.06, gain, "square", decay=0.035),
                t0 + i * 0.21, pan=0.3 - i * 0.08)

    def nom(t0, count=5, gain=0.16):
        for i in range(count):
            add(tone(240, 130, 0.13, gain, "sine", decay=0.07),
                t0 + i * 0.34, pan=-0.15)
            add(noise(0.07, gain * 0.4, lp=20, decay=0.04), t0 + i * 0.34)

    def paper(t0, gain=0.14, pan=0.3):
        add(noise(0.5, gain, lp=4, sweep=(4, 12), decay=0.4), t0, pan=pan)
        add(noise(0.35, gain * 0.8, lp=4, sweep=(12, 4), decay=0.3),
            t0 + 0.45, pan=pan)

    def cash(t0):
        for i, f in enumerate((1319, 1568, 2093)):
            add(tone(f, f, 0.34, 0.13, "pluck", decay=0.2), t0 + i * 0.13,
                pan=0.25)
        add(noise(0.22, 0.10, lp=5, decay=0.16), t0 + 0.42, pan=0.3)

    def bip(t0, count=2, pan=0.2, gain=0.11, base=2093):
        for i in range(count):
            add(tone(base, base, 0.11, gain, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def pop(t0, gain=0.26, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.14, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def whoosh(t0, dur=0.7, gain=0.18):
        add(noise(dur, gain, sweep=(18, 3), decay=dur * 0.75), t0)

    def engine(t0, dur=3.4, gain=0.16):
        for i, (f0, f1) in enumerate([(85, 165), (120, 210), (150, 240),
                                      (170, 120)]):
            add(tone(f0, f1, dur / 4 + 0.12, gain, "square"),
                t0 + i * dur / 4)
            add(noise(dur / 4, gain * 0.35, lp=22), t0 + i * dur / 4)

    def cheer(t0, count=6, gain=0.10):
        for i in range(count):
            add(tone(660 + (i % 4) * 165, 880 + (i % 4) * 165, 0.20, gain,
                     "pluck", decay=0.14), t0 + i * 0.22,
                pan=-0.6 + (i % 4) * 0.4)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.12, "pluck", decay=0.30),
                t0 + i * 0.36)

    def steps(t0, count=8, gain=0.09):
        for i in range(count):
            add(tone(210, 120, 0.10, gain, "sine", decay=0.05),
                t0 + i * 0.42, pan=-0.35 if i % 2 == 0 else 0.35)

    # ---------- nhac nen ke thua NHAC-026 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-026*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.92), (41, 0.98), (59, 0.94),
                     (77, 1.0), (95, 0.96), (113, 0.98), (131, 0.95),
                     (149, 1.0), (158, 0.9)]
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

    asset_at("assets/sfx/SFX-101*.wav", 0.3, 0.9)      # mo man cot bom qua khu
    asset_at("assets/sfx/SFX-102*.wav", 3.4, 0.85)     # luat kich hoat
    asset_at("assets/sfx/SFX-103*.wav", 50.4, 0.85)    # rac roi lop xep
    asset_at("assets/sfx/SFX-104*.wav", 149.4, 0.9)    # chot hai nhac no
    asset_at("assets/nhac-chuyen/NCH-026*.wav", 152.6, 0.75)  # nhac ket tap

    # ---------- SFX synth theo canh
    pump_hum(0.2, 2.4, 0.12)                           # 1 bom xong, bung reo
    belly_rumble(1.2, 3, 0.24)
    ting(2.5, 0.11, 1760, pan=0.3)
    clock_back(3.8, 8)                                 # 2 luat hom qua
    whoosh(5.6, 1.0, 0.14)
    belly_rumble(7.6, 2, 0.18)
    arp(9.6, [523, 659, 784], 0.14, 0.10)
    clock_back(13.6, 9)                                # 3 moi lit ve sang truoc
    belly_rumble(16.4, 3, 0.22)
    whoosh(19.4, 1.1, 0.13)
    belly_rumble(23.4, 2, 0.20)                        # 4 doi -> an banh bao
    nom(25.2, 6, 0.16)
    pop(28.6, 0.16, pan=0.3)
    cheer(30.0, 4, 0.09)
    belly_rumble(32.6, 4, 0.25)                        # 5 an xong lai doi
    whoosh(35.4, 1.2, 0.13)
    sad(37.6)
    belly_rumble(39.6, 2, 0.18)
    hiss(41.6, 2.6, 0.15)                              # 6 lop xi hoi
    clock_back(44.8, 7)
    hiss(47.2, 2.0, 0.13)
    sad(49.0)
    steps(50.6, 10, 0.09)                              # 7 dat xe lop xep
    hiss(52.4, 2.4, 0.12)
    whoosh(55.4, 1.0, 0.12)
    sad(57.2)
    pump_hum(59.4, 3.0, 0.11)                          # 8 bom day binh
    clock_back(62.8, 9)
    belly_rumble(65.4, 2, 0.17)
    pop(67.2, 0.18)
    arp(68.6, [659, 784, 988, 1319], 0.15, 0.11)       # 9 Na tinh toan
    ting(71.4, 0.13, 2093)
    arp(73.4, [784, 988, 1175], 0.13, 0.10)
    pump_hum(77.4, 5.2, 0.14)                          # 10 bom dung nua lit
    whoosh(79.6, 1.6, 0.16)
    hiss(81.4, 2.2, 0.11, down=False)                  # lop cang lai
    ting(84.6, 0.15, 2093)
    cheer(85.2, 4, 0.09)
    cheer(86.6, 6, 0.11)                               # 11 lop cang bung no
    pop(88.6, 0.18)
    arp(90.6, [659, 784, 988, 1175], 0.13, 0.11)
    nom(93.0, 2, 0.10)
    arp(95.6, [523, 659, 784, 1046], 0.14, 0.10)       # 12 kiem tra dung moc
    ting(98.4, 0.13, 1760)
    ting(100.6, 0.13, 2093)
    cheer(102.2, 5, 0.10)
    engine(104.6, 3.8, 0.16)                           # 13 no may ve nha
    bip(108.8, 2, pan=0.3)
    whoosh(110.6, 1.0, 0.12)
    steps(113.4, 7, 0.11)                              # 14 bac tho chay ra
    paper(115.2, 0.15)
    pop(117.4, 0.20)
    sad(119.4)
    paper(122.6, 0.16)                                 # 15 hoa don chua tra
    sad(124.6)
    belly_rumble(127.6, 2, 0.14)
    clock_back(131.6, 7)                               # 16 ve luc chua tra
    paper(134.4, 0.13)
    arp(136.6, [587, 740, 880], 0.14, 0.10)
    cash(140.6)                                        # 17 tra tien
    cheer(142.4, 7, 0.11)
    cash(145.4)
    arp(147.4, [659, 784, 988, 1175], 0.12, 0.11)
    engine(149.6, 3.6, 0.15)                           # 18 chay ve hoang hon
    bip(153.8, 2, pan=0.25)
    belly_rumble(155.2, 2, 0.13)
    arp(156.4, [659, 784, 988, 1175, 1319], 0.12, 0.11)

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
    st = Stage(_bg("tram"))
    pump(st, 632, 1106, liters=0.5, t=1.6, hose_to=(516, 986), glow=True)
    st.scooter(452, 1110, length=372, wheel=0.6)
    flat_tire(st, 452, 1110, 372, 0.0, 1.6)
    time_swirl(st, 452, 900, 1.6, rad=210, n=10)
    clock_yesterday(st, 548, 648, 1.6, label="HÔM QUA", s=62)
    st.tu(196, 1110, 500, expr="ngac", pose="hug", blink=0, look=0.8)
    belly(st, 196, 1110, 500, 1.6, 1.2)
    plate(st, 452, 1110, 372)
    bao(st, 356, 688, 42, steam_t=1.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CÂY XĂNG BÁN", (255, 214, 64)),
                                    ("NGÀY HÔM QUA?!", (255, 255, 255)),
                                    ("BƠM XONG BỤNG RÉO ẦM", (140, 220, 255)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE26", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "MỖI LÍT XĂNG = VỀ SÁNG HÔM TRƯỚC!"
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
    src = os.path.join(ROOT, "seo", "XE26.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE26"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE26.mp4", "srt": "XE26.srt",
                    "thumbnail": "XE26.jpg", "seo_json": "XE26-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE26.json",
                    "engine": "engine/render_xe26.py"}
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
            [1.6, 8, 18, 27.5, 36.5, 45.5, 54.5, 63.5, 72.5, 81.5, 90.5,
             99.5, 108.5, 117.5, 126.5, 135.5, 144.5, 153.5]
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
