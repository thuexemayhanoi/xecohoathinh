"""Render tron tap XE04 "Doi nham mu xe giao hang" (166s, 18 canh, kich-ban/XE04.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE03).
Gag: Tu doi nham mu giao hang -> xe giao hang mini tren mu quet ma, bang keo
tu quan, tem van don in lien tuc, dia chi dinh nui -> Na doi dia chi tiem canh
nha -> Tu bi keo truot qua pho co -> ky nhan, mo goi, tra mu, doi lai mu xe
vang. Camera zoom/pan that tung canh, phu de dot + SRT.
Am thanh: nhac nen NHAC-004 (assets/nhac, loop crossfade) + SFX synth (numpy)
+ SFX ke thua xe04 (SFX-013..016). GIONG THOAI: HOLD cho TTS tieng Viet
(mux sau, khong dung beep/formant gia thoai).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt> | seo <out.json>
"""
import glob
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

# Co ban hang (ao hong, toc duoi ngua) + Anh giao hang (dong phuc xanh la)
chars.DESIGNS["co"] = dict(top=(255, 110, 160, 255), top_sh=(232, 84, 134, 255),
                           pants=(96, 64, 120, 255), shoe=(255, 255, 255, 255),
                           hair="ponytail", chubby=1.04,
                           skin=(255, 214, 182, 255))
chars.DESIGNS["giaohang"] = dict(top=(24, 168, 120, 255),
                                 top_sh=(16, 132, 94, 255),
                                 pants=(44, 62, 58, 255),
                                 shoe=(30, 34, 44, 255), hair="tuft_small",
                                 chubby=1.02, skin=(248, 196, 156, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE04.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Cô bán hàng": (255, 150, 195),
                 "Anh giao hàng": (110, 230, 180)}

ORANGE = (255, 122, 26, 255)
ORANGE_SH = (228, 94, 12, 255)
TAPE = (240, 212, 160, 185)
TAPE_SH = (222, 188, 128, 200)
BOXC = (205, 152, 96, 255)
BOX_SH = (176, 124, 72, 255)
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="pho", scroll=0):
    scroll_q = int(scroll // 10 * 10)
    key = ("bg04", kind, scroll_q)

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

        # troi + mat troi + nui xa (dia chi dinh nui)
        for i in range(10):
            k = i / 9
            col = (int(lerp(104, 208, k)), int(lerp(192, 242, k)),
                   int(lerp(248, 252, k)))
            d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
        el(52, 40, 140, 128, (255, 224, 92, 255), OUTLINE, 4)
        el(70, 58, 122, 110, (255, 240, 160, 255))
        d.polygon([(X(430), X(470)), (X(580), X(238)), (X(720), X(470))],
                  fill=(120, 176, 150, 255), outline=OUTLINE)
        d.polygon([(X(548), X(288)), (X(580), X(238)), (X(614), X(290)),
                   (X(594), X(276)), (X(580), X(298)), (X(564), X(276))],
                  fill=(255, 255, 255, 255))

        if kind == "tiem":
            # cua tiem canh nha: mat tien lon, mai hien, cua + cua so
            rr(26, 330, 694, 952, 14, (255, 236, 196, 255), OUTLINE, 4)
            d.polygon([(X(6), X(342)), (X(360), X(262)), (X(714), X(342))],
                      fill=(176, 84, 62, 255), outline=OUTLINE)
            rr(96, 356, 624, 452, 18, TEAL, (255, 255, 255, 255), 5)
            rr(114, 370, 606, 438, 12, (255, 252, 244, 255))
            txt(360, 404, "TIỆM CẠNH NHÀ", 46, TEAL)
            # mai hien soc
            for i in range(8):
                x0 = 60 + i * 76
                d.polygon([(X(x0), X(486)), (X(x0 + 76), X(486)),
                           (X(x0 + 62), X(548)), (X(x0 + 14), X(548))],
                          fill=(232, 64, 64, 255) if i % 2 == 0
                          else (255, 252, 240, 255), outline=OUTLINE)
            # cua ra vao + cua so bay hang
            rr(452, 580, 632, 952, 12, (120, 78, 52, 255), OUTLINE, 4)
            rr(478, 612, 606, 760, 10, (190, 235, 245, 255), OUTLINE, 3)
            el(588, 796, 614, 822, (255, 214, 64, 255), OUTLINE, 3)
            txt(542, 690, "MỞ CỬA", 26, TEAL)
            rr(84, 580, 396, 820, 12, (190, 235, 245, 255), OUTLINE, 4)
            line([(240, 580), (240, 820)], OUTLINE, 4)
            for i, col in enumerate([(232, 64, 64), (255, 198, 26),
                                     (13, 172, 160), (255, 110, 160),
                                     (150, 110, 230), (32, 116, 214)]):
                hx = 140 + (i % 3) * 100
                hy = 660 if i < 3 else 768
                rr(hx - 34, hy - 30, hx + 34, hy + 30, 10, col + (255,),
                   OUTLINE, 3)
            rr(84, 836, 396, 952, 10, (250, 220, 165, 255), OUTLINE, 3)
            txt(240, 894, "ĐỒ TẠP HOÁ • MŨ XE", 27, (120, 78, 30, 255))
            # den long hai ben
            for lx in (70, 650):
                line([(lx, 452), (lx, 500)], OUTLINE, 4)
                el(lx - 30, 500, lx + 30, 578, (255, 170, 40, 255), OUTLINE, 3)
                line([(lx - 30, 539), (lx + 30, 539)], (200, 110, 20, 255), 4)
        else:
            # pho co / via he: nha ong vang cuon theo scroll + den long
            signs = ["PHỞ", "CÀ PHÊ", "BÁNH MÌ", "TẠP HOÁ", "TRÀ ĐÁ", "CHÈ"]
            for i in range(-1, 6):
                x0 = -(scroll_q % 190) + i * 190
                idx = scroll_q // 190 + i
                if idx % 2 == 0:
                    top = 416 + (idx % 3) * 36
                    col = [(250, 214, 130), (245, 196, 150), (250, 226, 170),
                           (238, 206, 170)][idx % 4]
                    rr(x0 + 14, top, x0 + 150, 952, 10, col + (255,),
                       OUTLINE, 3)
                    d.polygon([(X(x0 + 2), X(top + 6)),
                               (X(x0 + 82), X(top - 58)),
                               (X(x0 + 162), X(top + 6))],
                              fill=(150, 72, 54, 255), outline=OUTLINE)
                    for wy in (top + 44, top + 118):
                        rr(x0 + 32, wy, x0 + 66, wy + 52, 6,
                           (150, 104, 66, 255), OUTLINE, 3)
                        rr(x0 + 98, wy, x0 + 132, wy + 52, 6,
                           (150, 104, 66, 255), OUTLINE, 3)
                    rr(x0 + 24, top + 206, x0 + 140, top + 250, 8,
                       [(200, 60, 50), TEAL, (232, 130, 30)][idx % 3]
                       if isinstance([(200, 60, 50), TEAL,
                                      (232, 130, 30)][idx % 3], tuple)
                       else TEAL, OUTLINE, 3)
                    txt(x0 + 82, top + 228, signs[idx % 6], 26)
                    rr(x0 + 54, top + 268, x0 + 110, 952, 8,
                       (120, 78, 52, 255), OUTLINE, 3)
                else:
                    rr(x0 + 78, 780, x0 + 100, 952, 8, (120, 78, 52, 255),
                       OUTLINE, 3)
                    for (cx, cy, r) in [(89, 676, 76), (42, 730, 50),
                                        (136, 730, 50)]:
                        el(x0 + cx - r, cy - r * 0.8, x0 + cx + r,
                           cy + r * 0.8, (72, 178, 96, 255), OUTLINE, 3)
                    # den long treo tren cay
                    for j, lcol in enumerate([(255, 120, 90), (255, 200, 60),
                                              (255, 150, 190)]):
                        lx = x0 + 44 + j * 46
                        line([(lx, 640), (lx, 664)], OUTLINE, 3)
                        el(lx - 16, 664, lx + 16, 706, lcol + (255,),
                           OUTLINE, 3)
            if kind == "viahe":
                # cot den + thung hang via he
                line([(648, 952), (648, 470)], (52, 62, 78, 255), 12)
                line([(648, 470), (588, 442)], (52, 62, 78, 255), 10)
                el(548, 414, 612, 472, (255, 240, 190, 255), OUTLINE, 4)
                rr(622, 928, 674, 966, 8, (52, 62, 78, 255), OUTLINE, 3)
        # via he + long duong
        d.rectangle([0, X(952), W, X(1006)], fill=(222, 208, 188))
        for i in range(7):
            x = -((scroll_q) % 120) + i * 120
            line([(x, 952), (x - 26, 1006)], (196, 182, 160, 255), 4)
        d.rectangle([0, X(1006), W, H], fill=(96, 102, 116))
        for i in range(7):
            x = -((scroll_q * 1.7) % 160) + i * 160
            rr(x, 1126, x + 90, 1146, 9, (255, 240, 190, 255))
        return img.convert("RGBA")
    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def barcode(st, cx, cy, w, h=26):
    x = cx - w / 2
    i = 0
    while x < cx + w / 2 - 4:
        bw = [3, 6, 2, 8, 4, 2, 6, 3][i % 8]
        st.rr(x, cy - h / 2, x + bw, cy + h / 2, 1, (30, 34, 48, 255))
        x += bw + 4
        i += 1


def label_card(st, cx, cy, w, lines, header="TEM VẬN ĐƠN", stamp=None,
               code=True):
    h = w * 0.86
    st.rr(cx - w / 2 + 7, cy - h / 2 + 9, cx + w / 2 + 7, cy + h / 2 + 9,
          12, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 12,
          (255, 252, 240, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.22, 12,
          ORANGE, OUTLINE, 3)
    st.text(cx, cy - h / 2 + h * 0.11, header, int(w * 0.095))
    for i, (txt, col, sz) in enumerate(lines):
        st.text(cx, cy - h * 0.14 + i * h * 0.175, txt, int(w * sz), col)
    if code:
        barcode(st, cx, cy + h * 0.36, w * 0.62, int(w * 0.11))
    if stamp:
        r = w * 0.34
        st.el(cx - r, cy + h * 0.02 - r * 0.52, cx + r,
              cy + h * 0.02 + r * 0.52, (220, 248, 232, 238),
              (13, 172, 130, 255), 5)
        st.text(cx, cy + h * 0.02, stamp, int(w * 0.085), (13, 150, 110, 255))


def delivery_scooter(st, cx, gy, length=210, wheel=0.6, tilt=0.0):
    """Xe giao hang mini cam: thung hang sau lung + may quet ma truoc."""
    L = length
    # than xe lien khoi tu banh sau den yem truoc
    st.poly([(cx - L * 0.42, gy - L * 0.16), (cx - L * 0.38, gy - L * 0.44),
             (cx - L * 0.04, gy - L * 0.48), (cx + L * 0.10, gy - L * 0.30),
             (cx + L * 0.28, gy - L * 0.28), (cx + L * 0.30, gy - L * 0.52),
             (cx + L * 0.42, gy - L * 0.58), (cx + L * 0.47, gy - L * 0.44),
             (cx + L * 0.44, gy - L * 0.18), (cx + L * 0.18, gy - L * 0.14),
             (cx - L * 0.16, gy - L * 0.14)], ORANGE)
    st.rr(cx - L * 0.02, gy - L * 0.30, cx + L * 0.30, gy - L * 0.20, 8,
          ORANGE_SH, OUTLINE, 3)
    # den pha + tay lai + guong
    st.el(cx + L * 0.34, gy - L * 0.58, cx + L * 0.47, gy - L * 0.45,
          (255, 246, 200, 255), OUTLINE, 3)
    st.line([(cx + L * 0.32, gy - L * 0.56), (cx + L * 0.25, gy - L * 0.72)],
            ORANGE_SH, 8)
    st.line([(cx + L * 0.12, gy - L * 0.74), (cx + L * 0.31, gy - L * 0.72)],
            (34, 36, 44, 255), 7)
    st.line([(cx + L * 0.27, gy - L * 0.73), (cx + L * 0.36, gy - L * 0.88)],
            (34, 36, 44, 255), 4)
    st.el(cx + L * 0.30, gy - L * 0.97, cx + L * 0.45, gy - L * 0.84,
          ORANGE, OUTLINE, 3)
    st.el(cx + L * 0.33, gy - L * 0.94, cx + L * 0.42, gy - L * 0.87,
          (205, 242, 250, 255))
    # yen + thung hang sau lung (tem trang + chu GIAO HANG)
    st.rr(cx - L * 0.34, gy - L * 0.55, cx + L * 0.08, gy - L * 0.46, 8,
          (34, 36, 44, 255), OUTLINE, 3)
    bx0, by1 = cx - L * 0.60, gy - L * 0.48
    st.rr(bx0, by1 - L * 0.50, bx0 + L * 0.44, by1, 10, ORANGE, OUTLINE, 4)
    st.rr(bx0, by1 - L * 0.50, bx0 + L * 0.44, by1 - L * 0.39, 8, ORANGE_SH,
          OUTLINE, 3)
    st.rr(bx0 + L * 0.06, by1 - L * 0.35, bx0 + L * 0.38, by1 - L * 0.07, 6,
          (255, 252, 240, 255), OUTLINE, 2)
    st.text(bx0 + L * 0.22, by1 - L * 0.28, "GIAO HÀNG",
            max(10, int(L * 0.066)), ORANGE_SH)
    barcode(st, bx0 + L * 0.22, by1 - L * 0.15, L * 0.24, int(L * 0.085))
    # may quet ma nho tren tay lai
    st.rr(cx + L * 0.06, gy - L * 0.86, cx + L * 0.20, gy - L * 0.75, 6,
          (52, 62, 78, 255), OUTLINE, 3)
    st.el(cx + L * 0.105, gy - L * 0.83, cx + L * 0.155, gy - L * 0.78,
          RED, OUTLINE, 2)
    # banh xe de len than
    for sgn in (-1, 1):
        wx = cx + sgn * L * 0.32
        wy = gy - L * 0.14
        st.el(wx - L * 0.14, wy - L * 0.14, wx + L * 0.14, wy + L * 0.14,
              (36, 38, 46, 255), OUTLINE, 3)
        st.el(wx - L * 0.075, wy - L * 0.075, wx + L * 0.075, wy + L * 0.075,
              (240, 244, 248, 255), OUTLINE, 2)
        for i in range(3):
            a = wheel + i * math.pi / 3
            st.line([(wx - math.cos(a) * L * 0.07, wy - math.sin(a) * L * 0.07),
                     (wx + math.cos(a) * L * 0.07, wy + math.sin(a) * L * 0.07)],
                    (120, 130, 145, 255), 4)
        st.el(wx - L * 0.03, wy - L * 0.03, wx + L * 0.03, wy + L * 0.03,
              ORANGE, OUTLINE, 2)


def delivery_cap(st, gx, gy, h, t, wheel=0.6, scan=False, shake=0.0):
    """Mu giao hang cam tren dau Tu + xe giao hang mini tren dinh mu."""
    cx = gx + shake * math.sin(t * 26) * 6
    cy = gy - 0.955 * h                      # tam vanh duoi mu
    cw = 0.546 * h
    # luoi trai + chom mu cam
    st.el(cx - cw * 0.53, cy - 0.09 * h, cx + cw * 0.53, cy + 0.035 * h,
          ORANGE_SH, OUTLINE, 3)
    st.d.pieslice([D(cx - cw / 2), D(cy - 0.32 * cw), D(cx + cw / 2),
                   D(cy + 0.32 * cw)], start=180, end=360, fill=ORANGE,
                  outline=OUTLINE, width=max(2, int(3 * S)))
    for ex in (-0.36, 0.0, 0.36):
        st.line([(cx, cy - 0.30 * cw), (cx + ex * cw, cy - 0.02 * h)],
                (255, 255, 255, 255), 3)
    st.rr(cx - cw * 0.505, cy - 0.032 * h, cx + cw * 0.505, cy + 0.04 * h,
          0.03 * h, ORANGE_SH, OUTLINE, 3)
    # xe giao hang mini dung tren dinh mu (banh cham dinh mu)
    delivery_scooter(st, cx + 0.02 * h, cy - 0.30 * cw + 4, length=0.42 * h,
                     wheel=wheel)
    if scan:
        # tia quet do tu may quet xuong ma vach tren ao Tu
        sx, sy = cx + 0.10 * h, cy - 0.30 * cw - 0.36 * h
        tx, ty = gx + 0.17 * h, gy - 0.52 * h
        for i in range(3):
            off = (i - 1) * 16
            st.line([(sx, sy), (tx + off, ty)], (255, 60, 60, 170), 4)
        st.el(tx - 38, ty - 25, tx + 38, ty + 25, (255, 252, 240, 245),
              OUTLINE, 3)
        barcode(st, tx, ty, 56, 28)


def tape_wrap(st, gx, gy, h, level=0.7, t=0.0, forehead=True):
    """Bang keo quan quanh nguoi Tu: level 0..1 so vong + tem tren tran/nguc."""
    bands = int(2 + level * 6)
    for i in range(bands):
        v = 0.14 + i * (0.46 / max(1, bands - 1)) if bands > 1 else 0.4
        y = gy - v * h
        wdt = h * (0.27 - abs(v - 0.42) * 0.08)
        tilt = 20 if i % 2 == 0 else -20
        st.poly([(gx - wdt, y - tilt), (gx + wdt, y + tilt),
                 (gx + wdt, y + tilt + h * 0.034),
                 (gx - wdt, y - tilt + h * 0.034)],
                TAPE if i % 2 == 0 else TAPE_SH)
        st.line([(gx - wdt, y - tilt), (gx + wdt, y + tilt)],
                (196, 158, 96, 255), 3)
    # tem van don tren nguc
    st.rr(gx - 0.11 * h, gy - 0.56 * h, gx + 0.13 * h, gy - 0.42 * h, 8,
          (255, 252, 240, 255), OUTLINE, 3)
    st.text(gx + 0.01 * h, gy - 0.525 * h, "HÀNG", max(11, int(h * 0.045)), RED)
    barcode(st, gx + 0.01 * h, gy - 0.465 * h, 0.16 * h, int(h * 0.05))
    if forehead:
        st.rr(gx - 0.20 * h, gy - 0.94 * h, gx - 0.04 * h, gy - 0.885 * h, 7,
              (255, 252, 240, 255), OUTLINE, 3)
        barcode(st, gx - 0.12 * h, gy - 0.912 * h, 0.11 * h, int(h * 0.035))


def flying_labels(st, t, cx, cy, n=9, spread=240, seed=0):
    for i in range(n):
        k = ((t * 0.30 + i / n + seed * 0.13) % 1.0)
        x = cx + (1 if i % 2 == 0 else -1) * (spread * 0.55 + (i * 37) % 90) + (k - 0.5) * 90
        y = cy - k * 300 + math.sin(t * 3 + i * 2.0) * 14
        wdt = 54 + (i * 23) % 30
        a = int(245 * (1 - k * 0.5))
        st.rr(x - wdt / 2, y - 20, x + wdt / 2, y + 20, 6,
              (255, 252, 240, a), OUTLINE, 2)
        st.rr(x - wdt / 2, y - 20, x + wdt / 2, y - 6, 5,
              ORANGE[:3] + (a,))
        barcode(st, x, y + 7, wdt * 0.6, 14)


def cardboard_box(st, cx, gy, w=240, open_k=0.0, label="HÀNG DỄ VỠ"):
    h = w * 0.72
    st.shadow(cx, gy, w * 1.05)
    st.rr(cx - w / 2, gy - h, cx + w / 2, gy, 10, BOXC, OUTLINE, 4)
    st.rr(cx - w * 0.07, gy - h, cx + w * 0.07, gy, 4, TAPE_SH)
    flap = open_k * w * 0.30
    st.poly([(cx - w / 2, gy - h), (cx, gy - h - 6 - flap),
             (cx - w * 0.06, gy - h + 4)], BOX_SH)
    st.poly([(cx + w / 2, gy - h), (cx, gy - h - 6 - flap),
             (cx + w * 0.06, gy - h + 4)], BOX_SH)
    st.rr(cx - w * 0.34, gy - h * 0.72, cx + w * 0.34, gy - h * 0.30, 8,
          (255, 252, 240, 255), OUTLINE, 3)
    if label:
        st.text(cx, gy - h * 0.60, label, int(w * 0.095), RED)
    barcode(st, cx, gy - h * 0.42, w * 0.44, int(w * 0.09))


def tape_roll(st, cx, cy, r=52, t=0.0):
    st.el(cx - r, cy - r, cx + r, cy + r, TAPE, OUTLINE, 4)
    st.el(cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45,
          (255, 252, 240, 255), OUTLINE, 3)
    st.line([(cx + r * 0.8, cy + r * 0.4),
             (cx + r * 1.7, cy + r * 0.9 + math.sin(t * 4) * 8)], TAPE_SH, 16)


def pen(st, x, y, ang=-0.7, length=120):
    dx, dy = math.cos(ang) * length, math.sin(ang) * length
    st.line([(x, y), (x + dx, y + dy)], (32, 90, 200, 255), 13)
    st.poly([(x - 10, y + 4), (x + 4, y - 10),
             (x + dx * 0.16, y + dy * 0.16)], (255, 214, 64, 255))
    st.el(x + dx - 9, y + dy - 9, x + dx + 9, y + dy + 9, RED, OUTLINE, 2)


def person_cap(st, gx, gy, h, col, txt=""):
    cy = gy - 0.955 * h
    cw = 0.546 * h
    st.el(gx - cw * 0.53, cy - 0.09 * h, gx + cw * 0.53, cy + 0.035 * h,
          col, OUTLINE, 3)
    st.d.pieslice([D(gx - cw / 2), D(cy - 0.32 * cw), D(gx + cw / 2),
                   D(cy + 0.32 * cw)], start=180, end=360, fill=col,
                  outline=OUTLINE, width=max(2, int(3 * S)))
    if txt:
        st.text(gx, cy - 0.10 * h, txt, max(12, int(h * 0.05)),
                (255, 255, 255, 255))


def tu_packed(st, gx, gy, h, t, expr="ngac", pose="wide", blink=0, look=0.0,
              leg=0.0, level=0.7, scan=False, wheel=0.6, shake=0.0,
              forehead=True):
    """Tu doi mu giao hang, nguoi quan bang keo."""
    st.tu(gx, gy, h, expr, pose, blink, look, leg, cap="flat")
    tape_wrap(st, gx, gy, h, level=level, t=t, forehead=forehead)
    delivery_cap(st, gx, gy, h, t, wheel=wheel, scan=scan, shake=shake)


def speed_lines(st, cx, cy, t, n=7, direction=-1):
    for i in range(n):
        k = ((t * 2.2 + i / n) % 1.0)
        x = cx + direction * (60 + k * 260)
        y = cy - 190 + i * 58
        ln = 60 + (i % 3) * 34
        st.line([(x, y), (x + direction * ln, y)],
                (255, 255, 255, int(220 * (1 - k))), 7)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.05), (360, 678, 1.12)) for i in range(1, 19)}
CAM[1] = ((360, 630, 1.14), (360, 600, 1.22))
CAM[12] = ((330, 700, 1.05), (410, 690, 1.11))
CAM[13] = ((360, 700, 1.05), (380, 690, 1.12))
CAM[18] = ((360, 690, 1.06), (360, 690, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("pho"))
    elif sn <= 12:
        st = Stage(_bg("viahe", scroll=lt * 260 if sn == 12 else 0))
    elif sn == 13:
        st = Stage(_bg("pho", scroll=lt * 320))
    else:
        st = Stage(_bg("tiem"))
    st.clouds(t)

    if sn == 1:
        # Can mat Tu quan bang keo, tem tren tran, tem bay nhu la
        tu_packed(st, 340, gy + 30, 540, t, expr="ngac",
                  pose=talk(t, "wide", "scratch"), blink=blink_at(t),
                  level=0.75)
        flying_labels(st, t, 360, 760, n=9, spread=270)
        st.badge(360, 338, "SAO MÌNH QUẤN ĐẦY BĂNG KEO?!", 33, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))
        tape_roll(st, 592, 880, 54, t)

    elif sn == 2:
        st.person("na", 172, gy, 440, expr="cuoi",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.3),
                  look=0.9)
        tu_packed(st, 508, gy, 470, t, expr="ngac", pose="scratch",
                  blink=blink_at(t), look=-0.6, level=0.7, scan=True)
        st.badge(360, 348, "ĐỘI NHẦM MŨ GIAO HÀNG RỒI!", 33, ORANGE_SH,
                 pop=seg(lt, 0.2, 0.9, "back"))
        st.rings(508, gy - 470 * 1.30, t, col=RED, r0=30)

    elif sn == 3:
        # May quet bip, bang keo tu quan them vong
        level = lerp(0.45, 1.0, seg(lt, 1.2, 6.5))
        tu_packed(st, 300, gy, 500, t, expr="lo",
                  pose=talk(t, "wide", "plead"), blink=blink_at(t),
                  level=level, scan=lt > 1.0)
        cardboard_box(st, 580, gy + 6, 230, open_k=seg(lt, 4.5, 6.0))
        tape_roll(st, 580, gy - 250, 48, t)
        flying_labels(st, t, 420, 720, n=7, spread=250, seed=1)
        if lt > 1.0:
            st.badge(360, 348, "BÍP! QUẤN THÊM MỘT VÒNG!", 33, RED,
                     pop=seg(lt, 1.1, 1.8, "back"))

    elif sn == 4:
        st.person("na", 168, gy, 450, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        tu_packed(st, 520, gy, 470, t, expr="ngac", pose="scratch",
                  blink=blink_at(t), look=-0.6, level=0.9)
        # dai tem in ra lien tuc tu thung hang tren mu, ru xuong
        strip = seg(lt, 0.8, 7.5)
        sx, sy = 452, gy - 470 * 1.28
        for i in range(int(strip * 7)):
            yy = sy + i * 52 + math.sin(t * 3 + i) * 5
            st.rr(sx - 44, yy, sx + 44, yy + 46, 6, (255, 252, 240, 255),
                  OUTLINE, 2)
            barcode(st, sx, yy + 23, 58, 20)
        st.badge(360, 348, "ĐÓNG GÓI THỨ DƯỚI BÁNH XE!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))
        st.line([(300, 560), (452, gy - 470 * 1.22)], RED, 6)
        st.poly([(452, gy - 470 * 1.22), (424, gy - 470 * 1.22 - 14),
                 (428, gy - 470 * 1.22 + 16)], RED)

    elif sn == 5:
        # Anh giao hang doc tem, chi nui xa, Tu lac dau
        shake = math.sin(t * 9) * 0.5
        tu_packed(st, 252, gy, 470, t, expr="lo", pose="plead",
                  blink=blink_at(t), look=shake, level=0.9, shake=shake)
        st.person("giaohang", 548, gy, 460, expr="ngac",
                  pose=talk(t, "point_up", "hold"), blink=blink_at(t, 0.45),
                  look=-0.7)
        person_cap(st, 548, gy, 460, (24, 168, 120, 255), "GIAO")
        label_card(st, 548, 756, 230,
                   [("NGƯỜI NHẬN:", INK, 0.085),
                    ("ĐỈNH NÚI XA", RED, 0.115)], header="TEM VẬN ĐƠN")
        st.badge(430, 348, "NGƯỜI NHẬN Ở TẬN ĐỈNH NÚI?!", 32, RED,
                 pop=seg(lt, 0.3, 1.0, "back"))
        st.line([(610, 470), (648, 330)], RED, 7)
        st.poly([(648, 330), (620, 344), (646, 362)], RED)

    elif sn == 6:
        # Na go bang keo den dau may in them tem den day
        st.person("na", 186, gy, 450, expr="lo",
                  pose=talk(t, "push", "grip"), blink=blink_at(t, 0.3),
                  look=0.9)
        tu_packed(st, 512, gy, 480, t, expr="lo",
                  pose=talk(t, "wide", "plead"), blink=blink_at(t),
                  look=-0.8, level=lerp(0.55, 1.0, seg(lt, 2.0, 8.0)))
        # soi bang keo Na keo ra
        st.line([(330, gy - 300), (452, gy - 330 + math.sin(t * 6) * 12)],
                TAPE_SH, 18)
        tape_roll(st, 318, gy - 286, 44, t)
        flying_labels(st, t, 500, 700, n=11, spread=260, seed=2)
        st.badge(360, 348, "MÌNH KHÔNG PHẢI HÀNG!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 7:
        # Bang keo quan chan, Tu nhay lo co
        hop = abs(math.sin(t * 5.6)) * 54
        st.person("na", 172, gy, 440, expr="cuoi",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.3),
                  look=0.9)
        tu_packed(st, 500, gy - hop, 480, t, expr="lo", pose="wide",
                  blink=blink_at(t), leg=leg, level=1.0)
        st.rr(500 - 92, gy - hop - 128, 500 + 92, gy - hop - 82, 14, TAPE_SH,
              OUTLINE, 3)
        st.text(500, gy - hop - 105, "CHÂN BỊ QUẤN!", 24, (120, 84, 30, 255))
        cardboard_box(st, 640, gy + 8, 170, open_k=0.4, label="HÀNG")
        st.badge(360, 348, "CÀNG GỠ CÀNG ĐÓNG CHẶT!", 33, ORANGE_SH,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        # Bap dan tem hang de vo
        tu_packed(st, 300, gy, 490, t, expr="lo", pose="plead",
                  blink=blink_at(t), look=0.9, level=1.0)
        run = seg(lt, 0.2, 1.8, "out")
        bx = lerp(820, 560, run)
        st.person("bap", bx, gy - (abs(math.sin(t * 9)) * 14 if lt < 2.0
                                   else 0), 440, expr="cuoi",
                  pose="push" if lt < 3.2 else talk(t, "point_l", "cheer"),
                  blink=blink_at(t, 0.6), look=-0.9,
                  leg=leg if lt < 2.0 else 0.0)
        if lt > 2.6:
            st.rr(276, gy - 300, 424, gy - 216, 12, (255, 252, 240, 255),
                  RED, 5)
            st.text(350, gy - 272, "HÀNG DỄ VỠ", 30, RED)
            st.text(350, gy - 240, "⚠ BIẾT KÊU ĐÓI", 22, INK)
        st.badge(360, 348, "GÓI HÀNG BIẾT KÊU ĐÓI?!", 34, (232, 130, 30, 255),
                 pop=seg(lt, 3.0, 3.7, "back"))

    elif sn == 9:
        # Xe mini no may, Tu bi keo truot
        drag = seg(lt, 2.4, 8.6)
        tx = lerp(348, 500, drag)
        st.person("giaohang", 142, gy, 450, expr="ngac",
                  pose=talk(t, "point", "wide"), blink=blink_at(t, 0.45),
                  look=0.9)
        person_cap(st, 142, gy, 450, (24, 168, 120, 255), "GIAO")
        tu_packed(st, tx, gy, 480, t, expr="ngac", pose="wide",
                  blink=blink_at(t), leg=-leg if lt > 2.4 else 0.0, level=1.0,
                  wheel=t * 7 if lt > 2.4 else 0.6, shake=1.0 if lt > 2.4
                  else 0.0)
        if lt > 2.4:
            speed_lines(st, tx - 60, gy - 260, t)
            st.rings(tx, gy - 480 * 1.30, t, col=RED, r0=32)
        st.badge(360, 348, "XE SẮP TỰ CHẠY ĐI GIAO CẬU!", 32, RED,
                 pop=seg(lt, 0.3, 1.0, "back"))

    elif sn == 10:
        # Tu bam cot den, tem in GIAO GAP
        tu_packed(st, 470, gy, 490, t, expr="lo", pose="grip",
                  blink=blink_at(t), look=-0.9, level=1.0, wheel=t * 5,
                  shake=0.7)
        st.line([(560, gy - 300), (648, gy - 360)], (255, 201, 163, 255), 20)
        st.person("na", 196, gy, 440, expr="ngac",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.3),
                  look=0.9)
        if lt > 2.2:
            label_card(st, 602, 652, 216,
                       [("GIAO GẤP!", RED, 0.16),
                        ("ĐỈNH NÚI XA", INK, 0.10)],
                       header="TEM MỚI IN")
        st.badge(360, 348, "SẮP BỊ GIAO LÊN NÚI RỒI!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        # Na gach dia chi dinh nui, viet dia chi tiem canh nha
        st.person("na", 178, gy, 450, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.3), look=0.9)
        tu_packed(st, 596, gy, 430, t, expr="ngac", pose="plead",
                  blink=blink_at(t), look=-0.9, level=0.95)
        label_card(st, 392, 650, 330,
                   [("ĐỈNH NÚI XA", (150, 150, 160, 255), 0.105),
                    ("TIỆM CẠNH NHÀ", TEAL, 0.105) if lt > 4.6
                    else ("ĐỊA CHỈ MỚI: …", INK, 0.09)],
                   header="ĐỔI ĐỊA CHỈ NHẬN")
        cross = seg(lt, 1.4, 2.8)
        if cross > 0.02:
            st.line([(272, 622), (lerp(272, 512, cross), 652)], RED, 10)
            st.line([(272, 652), (lerp(272, 512, cross), 622)], RED, 10)
        px = lerp(300, 500, seg(lt, 3.4, 6.2))
        pen(st, px, 716 + math.sin(t * 7) * 4, ang=-0.85, length=130)
        st.badge(360, 382, "ĐỔI ĐỊA CHỈ NHẬN HÀNG!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 6.4:
            st.sparkles(392, 650, t, n=8, rad=190)

    elif sn == 12:
        # Xe quay dau keo Tu truot ve tiem
        drag = seg(lt, 0.6, 8.2)
        tx = lerp(310, 500, drag)
        st.person("giaohang", 138, gy, 430, expr="cuoi",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.45),
                  look=0.9)
        person_cap(st, 138, gy, 430, (24, 168, 120, 255), "GIAO")
        tu_packed(st, tx, gy + bob * 0.5, 480, t, expr="ngac", pose="wide",
                  blink=blink_at(t), leg=-leg, level=1.0, wheel=t * 8)
        speed_lines(st, tx - 70, gy - 280, t)
        flying_labels(st, t, tx - 120, 760, n=6, spread=150, seed=3)
        st.badge(400, 348, "GIAO TRONG MỘT PHÚT!", 35, TEAL,
                 pop=seg(lt, 0.3, 1.0, "back"))
        # mui ten ve tiem
        st.line([(560, 520), (640, 520)], TEAL, 12)
        st.poly([(686, 520), (632, 490), (632, 550)], TEAL)

    elif sn == 13:
        # Truot qua hang quan, moi nguoi ne ra, tem bay sau lung
        tx = 380 + math.sin(t * 2.2) * 26
        st.person("khach", 152, gy, 420, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.2), look=0.9)
        st.person("tho", 600, gy, 430, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.5), look=-0.9)
        tu_packed(st, tx, gy + bob * 0.6, 500, t, expr="lo", pose="wide",
                  blink=blink_at(t), leg=-leg, level=1.0, wheel=t * 9)
        speed_lines(st, tx - 80, gy - 300, t, n=8)
        flying_labels(st, t, tx - 170, 780, n=8, spread=130, seed=4)
        st.badge(360, 348, "HÀNG NÀY LÀ NGƯỜI THẬT ĐẤY!", 33, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        # Dung truoc tiem, phieu ky nhan, Na ky thay
        st.person("na", 196, gy, 450, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.3), look=0.9)
        tu_packed(st, 536, gy, 470, t, expr="ngac", pose="plead",
                  blink=blink_at(t), look=-0.8, level=0.95)
        label_card(st, 384, 668, 280,
                   [("ĐÃ TỚI NƠI ✓", TEAL, 0.11),
                    ("KÝ TÊN: NA ✎" if lt > 4.4 else "KÝ TÊN: …",
                     INK, 0.10)], header="PHIẾU KÝ NHẬN")
        if lt > 3.2:
            pen(st, lerp(300, 450, seg(lt, 3.4, 5.6)), 700, ang=-0.8,
                length=120)
        st.badge(360, 348, "KÝ TÊN LÀ ĐƯỢC MỞ GÓI!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))
        if lt > 6.0:
            st.sparkles(392, 630, t, n=8, rad=175)

    elif sn == 15:
        # Co ban hang mo bang keo, Tu bat ra toc dung xu
        open_k = seg(lt, 2.6, 4.4)
        st.person("co", 196, gy, 460, expr="ngac",
                  pose=talk(t, "push", "wide"), blink=blink_at(t, 0.35),
                  look=0.9)
        st.rr(196 - 62, gy - 460 * 0.58, 196 + 62, gy - 460 * 0.32, 14,
              (255, 252, 240, 255), OUTLINE, 3)          # tap de co ban hang
        st.text(196, gy - 460 * 0.45, "TIỆM", 26, (232, 84, 134, 255))
        if open_k < 0.55:
            tu_packed(st, 512, gy, 480, t, expr="ngac", pose="wide",
                      blink=blink_at(t), look=-0.8,
                      level=lerp(1.0, 0.35, open_k * 1.6))
        else:
            pop_y = math.sin(clamp((open_k - 0.55) / 0.45) * math.pi) * 46
            st.tu(512, gy - pop_y, 480, expr="tit", pose="cheer",
                  blink=blink_at(t), cap="bare")
            # toc dung xu hon moi ngay
            for dx, th in [(-52, 66), (-18, 92), (18, 96), (52, 70)]:
                st.poly([(512 + dx - 24, gy - pop_y - 462),
                         (512 + dx * 1.35, gy - pop_y - 462 - th),
                         (512 + dx + 24, gy - pop_y - 462)],
                        (28, 30, 40, 255))
            flying_labels(st, t, 512, 780, n=9, spread=220, seed=5)
            tape_roll(st, 640, gy - 60, 46, t)
            cardboard_box(st, 512, gy + 10, 250, open_k=1.0, label="ĐÃ MỞ")
        st.badge(360, 348, "Ủa, GÓI HÀNG TO THẾ NÀY?!", 33,
                 (232, 84, 134, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        # Tu tra mu giao hang, doi lai mu xe vang quen thuoc
        swap = seg(lt, 3.4, 5.2)
        if swap < 0.5:
            st.tu(330, gy, 500, expr="cuoi", pose=talk(t, "point", "hold"),
                  blink=blink_at(t), look=0.7, cap="bare")
            # mu giao hang cam tren tay phai
            delivery_cap(st, 548, gy - 330 + 0.955 * 360, 360, t, wheel=0.6)
        else:
            st.tu(330, gy + bob * 0.5, 500, expr="tit", pose="cheer",
                  blink=blink_at(t))
            st.rings(330, gy - 500 * 1.22, t, r0=34)
            st.sparkles(330, gy - 500 * 1.20, t, n=8, rad=120)
            delivery_cap(st, 566, gy - 346 + 0.955 * 330, 330, t, wheel=0.6)
            cardboard_box(st, 580, gy + 8, 220, open_k=0.7, label="TRẢ MŨ")
        st.badge(360, 348, "ĐỘI LẠI MŨ XE VÀNG RỒI!", 34, TEAL,
                 pop=seg(lt, 4.6, 5.3, "back"))

    elif sn == 17:
        st.person("co", 272, gy, 460, expr="tit",
                  pose=talk(t, "hold", "wave_a"), blink=blink_at(t, 0.35),
                  look=0.8)
        st.rr(272 - 62, gy - 460 * 0.58, 272 + 62, gy - 460 * 0.32, 14,
              (255, 252, 240, 255), OUTLINE, 3)
        st.text(272, gy - 460 * 0.45, "TIỆM", 26, (232, 84, 134, 255))
        delivery_cap(st, 132, gy - 280 + 0.955 * 280, 280, t,
                     wheel=math.sin(t * 3) * 0.8)
        st.tu(540, gy + bob * 0.6, 480, expr="tit",
              pose=talk(t, "cheer", "wide"), blink=blink_at(t), look=-0.7)
        flying_labels(st, t, 420, 820, n=6, spread=260, seed=6)
        st.badge(360, 348, "CHỊ CHỈ ĐẶT CÁI MŨ THÔI MÀ!", 33,
                 (232, 84, 134, 255), pop=seg(lt, 0.2, 0.9, "back"))
        for i, (hx, hy) in enumerate([(400, 520), (470, 470), (330, 480)]):
            st.heart(hx, hy + math.sin(t * 3.4 + i * 2) * 10, 24,
                     (255, 120, 160, 255))

    elif sn == 18:
        st.person("na", 190, gy, 450, expr="tit",
                  pose=talk(t, "point_up", "cheer"), blink=blink_at(t, 0.3),
                  look=0.8)
        nod = abs(math.sin(t * 4.2)) * 8
        st.tu(520, gy + nod, 480, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.6)
        st.rings(520, gy - 480 * 1.22, t, r0=32)
        # tem cuoi roi xuong: da giao thanh cong
        fall = seg(lt, 2.4, 5.2, "in")
        lx, ly = lerp(460, 338, fall), lerp(540, gy - 100, fall)
        label_card(st, lx, ly, 300,
                   [("ĐÃ GIAO", TEAL, 0.14), ("THÀNH CÔNG ✓", TEAL, 0.12)],
                   header="TEM CUỐI", stamp="ĐÃ GIAO ✓" if lt > 5.4 else None)
        st.badge(360, 348, "ĐỘI THỬ CŨNG PHẢI ĐỌC KỸ!", 34, TEAL,
                 pop=seg(lt, 0.3, 1.0, "back"))
        if lt > 6.6:
            st.badge(360, 452, "XE CỘ HOẠT HÌNH • XE04", 34, RED,
                     pop=seg(lt, 6.8, 7.5, "back"))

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
    txt = "XE04 • ĐỘI NHẦM MŨ XE GIAO HÀNG"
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
    rng = np.random.default_rng(4)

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

    def engine(t0, dur, f0, f1, gain=0.24, pan=0.0):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
               + 0.16 * np.sin(4 * ph))
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += np.convolve(rng.standard_normal(length),
                           np.ones(24) / 24, mode="same") * 0.32
        add(sig * env(length, 0.03) * gain, t0, pan=pan)

    def honk(t0, gain=0.18, count=2, pan=0.0, base=880):
        for i in range(count):
            add(tone(base, base - 20, 0.15, gain, "square"), t0 + i * 0.21,
                pan=pan)
            add(tone(base * 1.25, base * 1.22, 0.15, gain * 0.55, "square"),
                t0 + i * 0.21, pan=pan)

    def pop(t0, gain=0.30, pan=0.0):
        add(tone(520, 150, 0.16, gain, "sine", decay=0.06), t0, pan=pan)
        add(noise(0.09, gain * 0.4, lp=18, decay=0.04), t0, pan=pan)

    def ting(t0, gain=0.15, freq=1568, pan=0.0):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0, pan=pan)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine",
                 decay=0.16), t0, pan=pan)

    def arp(t0, notes, gap=0.13, gain=0.13):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def scan_beep(t0, count=2, pan=0.0):
        for i in range(count):
            add(tone(2093, 2093, 0.11, 0.14, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

    def tape_rip(t0, dur=0.8, gain=0.20, pan=0.0):
        add(noise(dur, gain, sweep=(2, 7), decay=dur * 0.7), t0, pan=pan)
        for i in range(4):
            add(noise(0.09, gain * 0.9, lp=3, decay=0.05),
                t0 + i * dur / 4, pan=pan)

    def printer_sfx(t0, dur=3.4):
        for i in range(14):
            add(noise(0.12, 0.15, lp=6, decay=0.07), t0 + i * dur / 14,
                pan=-0.4 + (i % 3) * 0.25)
            add(tone(1800, 1400, 0.06, 0.06, "square", decay=0.03),
                t0 + i * dur / 14)
        scan_beep(t0 + dur + 0.15, 2)

    def slide(t0, dur=3.0, gain=0.16):
        add(noise(dur, gain, sweep=(36, 12)), t0)
        add(tone(300, 620, dur, 0.05, "sine"), t0)

    def scratch_pen(t0, dur=2.2):
        for i in range(9):
            add(noise(0.16, 0.13, lp=3, decay=0.09), t0 + i * dur / 9,
                pan=-0.2 + (i % 3) * 0.2)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    # ---------- nhac nen ke thua NHAC-004 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-004*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.9), (43, 0.95), (63, 1.0), (83, 1.05),
                     (103, 1.05), (121, 1.1), (139, 0.95), (157, 1.0),
                     (166, 0.9)]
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

    # ---------- SFX ke thua xe04
    def asset_at(pattern, t0, gain=0.8, pan=0.0):
        p = _asset(pattern)
        if p:
            add(_read_wav(p), t0, gain=gain, pan=pan)
            return True
        return False

    asset_at("assets/sfx/SFX-013*.wav", 0.3, 0.9)      # mo man may in tem
    asset_at("assets/sfx/SFX-014*.wav", 23.4, 0.85)    # luat dong goi
    asset_at("assets/sfx/SFX-015*.wav", 73.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-016*.wav", 157.4, 0.9)    # chot hai da giao

    # ---------- SFX synth theo canh
    printer_sfx(0.5, 2.0)                              # 1 tem bay, bang keo
    tape_rip(1.4, 0.9)
    pop(2.4, 0.22, pan=0.3)
    scan_beep(4.2, 3, pan=0.4)                         # 2 quet ma tren ao
    tape_rip(6.4, 1.2, pan=0.3)
    arp(10.6, [523, 659, 784], 0.14, 0.09)
    scan_beep(14.0, 2, pan=-0.2)                       # 3 bip quan them vong
    tape_rip(15.2, 1.6)
    tape_rip(18.4, 1.4, pan=0.3)
    sad(20.4)
    printer_sfx(24.2, 4.2)                             # 4 dai tem in lien tuc
    scan_beep(29.6, 2, pan=0.3)
    arp(30.6, [659, 784, 988], 0.13, 0.10)
    pop(34.2, 0.22, pan=0.4)                           # 5 doc tem dinh nui
    sad(37.4)
    honk(41.2, 0.11, count=1, base=760, pan=-0.4)
    tape_rip(44.2, 1.6, pan=-0.3)                      # 6 Na go bang keo
    printer_sfx(46.4, 3.2)
    tape_rip(50.2, 1.2, pan=0.3)
    for i in range(7):                                 # 7 nhay lo co
        pop(53.6 + i * 1.12, 0.17, pan=0.3)
        tape_rip(54.1 + i * 1.12, 0.35, 0.10, pan=0.3)
    arp(61.0, [523, 659, 784], 0.13, 0.09)
    for i in range(5):                                 # 8 Bap chay dan tem
        pop(63.6 + i * 0.34, 0.13, pan=0.5)
    tape_rip(66.2, 0.9, pan=0.2)
    pop(67.4, 0.26, pan=0.1)
    arp(68.2, [659, 784, 988], 0.13, 0.11)
    engine(75.4, 2.2, 70, 150, 0.22, pan=0.3)          # 9 xe no may keo truot
    slide(77.2, 4.6, 0.14)
    honk(79.6, 0.14, count=2, base=880, pan=0.3)
    tape_rip(84.2, 1.0, pan=0.2)                       # 10 bam cot den
    printer_sfx(85.6, 2.6)
    scan_beep(88.6, 3, pan=0.2)
    honk(90.8, 0.12, count=2, base=1175, pan=0.2)
    scratch_pen(94.4, 2.0)                             # 11 gach + viet dia chi
    scratch_pen(97.2, 2.4)
    ting(100.6, 0.16, 2093)
    arp(101.2, [784, 988, 1175], 0.13, 0.11)
    engine(103.6, 3.0, 80, 160, 0.22, pan=0.2)         # 12 quay dau keo truot
    slide(105.2, 5.6, 0.15)
    honk(107.4, 0.13, count=2, base=880, pan=0.3)
    slide(112.4, 6.8, 0.16)                            # 13 truot qua hang quan
    engine(112.6, 6.4, 76, 150, 0.19, pan=0.1)
    for i in range(3):
        honk(114.2 + i * 1.9, 0.11, count=2, base=1046, pan=0.2)
        pop(115.0 + i * 1.9, 0.14, pan=-0.4 + i * 0.4)
    pop(121.6, 0.24, pan=0.2)                          # 14 dung tiem ky nhan
    scan_beep(122.6, 2, pan=0.2)
    scratch_pen(124.4, 2.0)
    ting(127.6, 0.16, 2093)
    arp(128.2, [659, 784, 988, 1175], 0.13, 0.11)
    tape_rip(131.2, 1.8, pan=-0.3)                     # 15 mo bang keo
    tape_rip(133.4, 1.4, pan=0.2)
    pop(135.2, 0.34, pan=0.3)                          # Tu bat ra
    arp(135.8, [523, 659, 784, 1046], 0.13, 0.12)
    pop(140.2, 0.22, pan=-0.2)                         # 16 tra mu, doi mu vang
    honk(144.6, 0.15, count=2, base=1175, pan=-0.2)
    arp(145.6, [659, 784, 988, 1175], 0.13, 0.12)
    arp(149.2, [784, 988, 1175], 0.14, 0.11)           # 17 ca nhom cuoi
    for i in range(4):
        pop(150.4 + i * 1.3, 0.13, pan=-0.3 + i * 0.2)
    honk(155.2, 0.12, count=2, base=880)
    ting(159.8, 0.15, 1568, pan=0.2)                   # 18 tem cuoi roi
    pop(162.4, 0.24, pan=0.1)
    scan_beep(162.8, 2, pan=0.1)
    arp(163.4, [659, 784, 988, 1175], 0.14, 0.12)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.0, 0.11, "pluck", decay=0.9), 164.0)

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
    st = Stage(_bg("pho"))
    st.clouds(1.6)
    tu_packed(st, 300, 1092, 500, 1.6, expr="ngac", pose="wide", blink=0,
              level=0.95, scan=True)
    flying_labels(st, 1.6, 360, 820, n=9, spread=280)
    st.person("bap", 618, 1076, 390, expr="tit", pose="push", blink=0,
              look=-0.8)
    cardboard_box(st, 612, 1086, 240, open_k=0.5)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("ĐỘI NHẦM MŨ", (255, 214, 64)),
                                    ("XE GIAO HÀNG", (255, 255, 255)),
                                    ("BỊ ĐÓNG GÓI?!", (255, 150, 80)))):
        f1 = ImageFont.truetype(FONT_B, 118)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE04", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "NGƯỜI NHẬN: ĐỈNH NÚI XA?!"
    while d.textlength(txt, font=f3) > 980:
        f3 = ImageFont.truetype(FONT_B, f3.size - 2)
    tw = d.textlength(txt, font=f3)
    d.rounded_rectangle([(1080 - tw) / 2 - 36, 1718, (1080 + tw) / 2 + 36,
                         1810], radius=30, fill=(228, 94, 12, 242),
                        outline=(255, 255, 255, 255), width=4)
    d.text(((1080 - tw) / 2, 1738), txt, font=f3, fill=(255, 255, 255))
    img.save(path, quality=92)
    return path


def write_seo(path):
    src = os.path.join(ROOT, "seo", "XE04.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE04"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE04.mp4", "srt": "XE04.srt",
                    "thumbnail": "XE04.jpg", "seo_json": "XE04-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE04.json",
                    "engine": "engine/render_xe04.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 107, 116, 125,
             134, 143, 152, 161]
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
