"""Render tron tap XE07 "Tra xe truoc khi thue" (169s, 18 canh, kich-ban/XE07.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE04).
Gag: khach tra xe con nguyen hop -> cua tra di truoc cua thue mot ngay ->
yen xe day dau mong vit (mai di qua ao) -> doi duong qua pho, dau mong bien
mat -> chot hai: mai pho dieu hanh vit. Camera zoom/pan that, phu de dot+SRT.
Am thanh: NHAC-007 loop + SFX synth + SFX ke thua xe07 (SFX-025..028) +
NCH-009 sting chot. GIONG THOAI: HOLD cho TTS tieng Viet (mux sau).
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

# Khach tra xe (ao xanh duong) + Chu tiem (toc bac, ria, tap de - khung "tho")
chars.DESIGNS["khach"] = dict(top=(32, 116, 214, 255), top_sh=(22, 88, 168, 255),
                              pants=(52, 64, 96, 255), shoe=(240, 240, 240, 255),
                              hair="tuft_big", chubby=1.0,
                              skin=(255, 201, 163, 255))
chars.DESIGNS["tho"] = dict(top=(13, 148, 138, 255), top_sh=(10, 116, 108, 255),
                            pants=(70, 66, 78, 255), shoe=(90, 60, 40, 255),
                            hair="grey", chubby=1.08, skin=(248, 190, 150, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE07.json"),
                        encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Khách trả xe": (110, 190, 255),
                 "Chủ tiệm": (110, 230, 200)}
RED = (232, 64, 64, 255)
TEAL = (13, 148, 138, 255)
INK = (40, 60, 90, 255)
BOXC = (205, 152, 96, 255)
BOX_SH = (176, 124, 72, 255)
TAPE = (240, 212, 160, 200)
ORANGE = (255, 140, 30, 255)
POND = (64, 170, 220, 255)


def D(v):
    return v * S


# ---------------------------------------------------------------- boi canh
def _bg(kind="quay", scroll=0):
    scroll_q = int(scroll // 10 * 10)
    key = ("bg07", kind, scroll_q)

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

        def sky():
            for i in range(10):
                k = i / 9
                col = (int(lerp(104, 208, k)), int(lerp(192, 242, k)),
                       int(lerp(248, 252, k)))
                d.rectangle([0, X(i * 62), W, X((i + 1) * 62)], fill=col)
            el(586, 36, 682, 132, (255, 224, 92, 255), OUTLINE, 4)
            el(604, 54, 664, 114, (255, 240, 160, 255))

        if kind == "quay":
            d.rectangle([0, 0, W, X(940)], fill=(255, 240, 205))
            for i in range(6):
                d.rectangle([0, X(300 + i * 108), W, X(304 + i * 108)],
                            fill=(250, 220, 165))
            rr(60, 138, 660, 262, 24, (13, 148, 138, 255),
               (255, 255, 255, 255), 5)
            rr(78, 154, 642, 246, 16, (255, 252, 244, 255))
            txt(360, 190, "CHO THUÊ XE MÁY", 52, (13, 128, 118, 255))
            txt(360, 232, "TRẢ XE • THUÊ XE • MỖI NGÀY", 24, (90, 70, 40, 255))
            for lx in (130, 360, 590):
                line([(lx, 0), (lx, 66)], OUTLINE, 5)
                d.polygon([(X(lx - 42), X(108)), (X(lx + 42), X(108)),
                           (X(lx + 18), X(62)), (X(lx - 18), X(62))],
                          fill=(255, 198, 26, 255), outline=OUTLINE)
                el(lx - 17, 100, lx + 17, 126, (255, 244, 190, 255), OUTLINE, 3)
            # hai cua: TRA (sang, hom nay) | THUE (mo, ngay mai)
            for (x0, label, sub, lit) in [(30, "TRẢ XE", "HÔM NAY", True),
                                          (502, "CHO THUÊ", "NGÀY MAI", False)]:
                glow = (255, 214, 64, 120) if lit else (120, 140, 170, 60)
                rr(x0 - 8, 372, x0 + 196, 948, 18, glow)
                rr(x0, 384, x0 + 188, 940, 14,
                   (255, 198, 26, 255) if lit else (150, 170, 200, 255),
                   OUTLINE, 4)
                rr(x0 + 18, 404, x0 + 170, 560, 10,
                   (190, 235, 245, 255) if lit else (170, 200, 225, 255),
                   OUTLINE, 3)
                line([(x0 + 94, 404), (x0 + 94, 560)], OUTLINE, 4)
                rr(x0 + 18, 580, x0 + 170, 660, 10, (255, 252, 244, 255),
                   OUTLINE, 3)
                txt(x0 + 94, 606, label, 30,
                    (232, 64, 64, 255) if lit else (90, 110, 140, 255))
                txt(x0 + 94, 638, sub, 24, INK)
                el(x0 + 148, 730, x0 + 172, 754, (255, 252, 240, 255),
                   OUTLINE, 3)
                if lit:
                    el(x0 + 70, 452, x0 + 118, 500, (255, 224, 92, 255),
                       OUTLINE, 3)
                else:
                    el(x0 + 72, 452, x0 + 116, 496, (240, 246, 252, 255),
                       OUTLINE, 3)
                    el(x0 + 92, 444, x0 + 124, 484, (170, 200, 225, 255))
            # dong ho + lich giua tuong
            el(306, 300, 414, 408, (255, 255, 255, 255), OUTLINE, 5)
            line([(360, 354), (360, 318)], OUTLINE, 6)
            line([(360, 354), (390, 368)], RED, 6)
            el(350, 344, 370, 364, RED, OUTLINE, 2)
            rr(282, 428, 438, 528, 10, (255, 255, 255, 255), OUTLINE, 3)
            rr(282, 428, 438, 462, 10, RED, OUTLINE, 3)
            txt(360, 445, "LỊCH", 24)
            txt(360, 492, "HÔM NAY", 26, RED)
            # quay le tan giua
            rr(238, 856, 482, 940, 12, (170, 116, 76, 255), OUTLINE, 4)
            rr(226, 832, 494, 862, 10, (196, 142, 92, 255), OUTLINE, 3)
            txt(360, 902, "QUẦY", 26)
            d.rectangle([0, X(940), W, H], fill=(206, 196, 178))
            for i in range(7):
                line([(i * 120 - 60, 940), (i * 120 - 140, 1280)],
                     (178, 166, 148, 255), 4)
            return img.convert("RGBA")

        if kind == "san":
            sky()
            rr(40, 300, 680, 940, 12, (255, 240, 205, 255), OUTLINE, 4)
            d.polygon([(X(20), X(306)), (X(360), X(196)), (X(700), X(306))],
                      fill=(176, 84, 62, 255), outline=OUTLINE)
            rr(110, 330, 610, 436, 18, TEAL, (255, 255, 255, 255), 4)
            txt(360, 370, "TIỆM THUÊ XE", 46)
            txt(360, 412, "SÂN TIỆM • XE SẴN SÀNG", 23, (220, 250, 246, 255))
            for i in range(8):   # mai hien soc
                x0 = 60 + i * 75
                col = (255, 110, 160, 255) if i % 2 else (255, 252, 244, 255)
                d.polygon([(X(x0), X(452)), (X(x0 + 75), X(452)),
                           (X(x0 + 62), X(512)), (X(x0 + 13), X(512))],
                          fill=col, outline=OUTLINE)
            for x0 in (80, 520):  # cua so
                rr(x0, 560, x0 + 120, 720, 12, (190, 235, 245, 255), OUTLINE, 3)
                line([(x0 + 60, 560), (x0 + 60, 720)], OUTLINE, 3)
            rr(300, 560, 420, 940, 12, (120, 78, 52, 255), OUTLINE, 4)
            el(392, 740, 412, 760, (255, 214, 64, 255), OUTLINE, 2)
            # cay + hang rao
            rr(636, 700, 660, 940, 8, (120, 78, 52, 255), OUTLINE, 3)
            for (cx, cy, r) in [(648, 620, 72), (596, 676, 48), (700, 676, 48)]:
                el(cx - r, cy - r * 0.8, cx + r, cy + r * 0.8,
                   (72, 178, 96, 255), OUTLINE, 3)
            d.rectangle([0, X(940), W, H], fill=(216, 204, 186))
            d.rectangle([0, X(940), W, X(966)], fill=(150, 210, 140))
            for i in range(7):
                line([(i * 120 - 60, 966), (i * 120 - 140, 1280)],
                     (190, 178, 158, 255), 4)
            return img.convert("RGBA")

        # pho: duong qua pho, quan banh, bien chi ao
        sky()
        houses = [(0, 430, (250, 205, 120), "TIỆM XE"),
                  (190, 380, (245, 190, 190), "QUÁN BÁNH"),
                  (390, 440, (170, 228, 200), "CÀ PHÊ"),
                  (570, 400, (190, 215, 250), "TẠP HOÁ")]
        for (x0, top, col, name) in houses:
            x0 -= scroll_q % 720
            for xx in (x0, x0 + 720):
                rr(xx + 8, top, xx + 182, 940, 10, col + (255,), OUTLINE, 3)
                d.polygon([(X(xx - 2), X(top + 6)), (X(xx + 95), X(top - 62)),
                           (X(xx + 192), X(top + 6))],
                          fill=(176, 84, 62, 255), outline=OUTLINE)
                rr(xx + 62, top + 170, xx + 128, 940, 8, (120, 78, 52, 255),
                   OUTLINE, 3)
                for wy in (top + 46, top + 116):
                    rr(xx + 26, wy, xx + 66, wy + 48, 6,
                       (190, 235, 245, 255), OUTLINE, 3)
                    rr(xx + 124, wy, xx + 164, wy + 48, 6,
                       (190, 235, 245, 255), OUTLINE, 3)
                rr(xx + 18, top + 228, xx + 172, top + 272, 8,
                   (232, 130, 30, 255) if name == "QUÁN BÁNH" else TEAL,
                   OUTLINE, 3)
                txt(xx + 95, top + 250, name, 25)
        # bien chi ao ben phai
        rr(612, 600, 636, 940, 6, (120, 78, 52, 255), OUTLINE, 3)
        rr(528, 612, 700, 676, 12, POND, OUTLINE, 3)
        txt(614, 644, "AO →", 32)
        d.rectangle([0, X(940), W, X(992)], fill=(216, 204, 186))
        d.rectangle([0, X(992), W, H], fill=(96, 102, 116))
        for i in range(7):
            x = -((scroll_q * 1.7) % 160) + i * 160
            rr(x, 1112, x + 90, 1132, 9, (255, 240, 190, 255))
        return img.convert("RGBA")

    return cached(key, make)


# ---------------------------------------------------------------- dao cu
def duck_print(st, x, y, s=26, alpha=255, rot=0.0):
    col = (255, 140, 30, int(alpha))
    for dx, dy in [(-0.55, -0.45), (0, -0.72), (0.55, -0.45)]:
        px = x + (dx * math.cos(rot) - dy * math.sin(rot)) * s
        py = y + (dx * math.sin(rot) + dy * math.cos(rot)) * s
        st.el(px - s * 0.30, py - s * 0.42, px + s * 0.30, py + s * 0.42, col)
    st.el(x - s * 0.42, y - s * 0.10, x + s * 0.42, y + s * 0.55, col)


def duck(st, cx, cy, s=70, t=0.0, flip=1, march=0.0):
    bob = abs(math.sin(t * 7 + cx * 0.05)) * 8 * march
    cy -= bob
    st.shadow(cx, cy + s * 0.52, s * 1.5, alpha=40)
    st.el(cx - s * 0.72, cy - s * 0.42, cx + s * 0.72, cy + s * 0.48,
          (255, 240, 160, 255), OUTLINE, 3)
    st.poly([(cx - flip * s * 0.62, cy - s * 0.30),
             (cx - flip * s * 1.02, cy - s * 0.62),
             (cx - flip * s * 0.78, cy + s * 0.02)], (255, 224, 92, 255))
    hx = cx + flip * s * 0.58
    st.el(hx - s * 0.40, cy - s * 1.02, hx + s * 0.40, cy - s * 0.22,
          (255, 240, 160, 255), OUTLINE, 3)
    st.poly([(hx + flip * s * 0.30, cy - s * 0.68),
             (hx + flip * s * 0.92, cy - s * 0.52),
             (hx + flip * s * 0.30, cy - s * 0.38)], ORANGE)
    st.el(hx + flip * s * 0.02 - 6, cy - s * 0.82,
          hx + flip * s * 0.02 + 6, cy - s * 0.82 + 12, (30, 32, 42, 255))
    flap = math.sin(t * 9 + cx) * 0.18 * (0.4 + march)
    st.el(cx - s * 0.42, cy - s * (0.28 + flap), cx + s * 0.34,
          cy + s * 0.30, (255, 224, 92, 255), OUTLINE, 3)
    for sgn in (-1, 1):
        fx = cx + sgn * s * 0.30 + math.sin(t * 7 + sgn * 2) * 10 * march
        st.line([(cx + sgn * s * 0.26, cy + s * 0.42),
                 (fx, cy + s * 0.62)], ORANGE, 6)
        duck_print(st, fx, cy + s * 0.68, s * 0.30, 255)


def boxed_scooter(st, cx, gy, w=300, open_k=0.0, seal=True, note=None,
                  label="XE MỚI"):
    h = w * 0.78
    st.shadow(cx, gy, w * 1.05)
    if open_k > 0.05:   # xe lo ra khi mo nap
        st.scooter(cx, gy - h * 0.52 * ease(clamp(open_k), "out"),
                   length=w * 0.92, wheel=0.6, shadow=False)
    st.rr(cx - w / 2, gy - h, cx + w / 2, gy, 14, BOXC, OUTLINE, 4)
    st.rr(cx - w / 2, gy - h, cx - w / 2 + w * 0.16, gy, 14, BOX_SH,
          outline=None)
    # nap hop
    lift = ease(clamp(open_k), "out") * h * 0.34
    st.poly([(cx - w / 2, gy - h), (cx, gy - h - 26 - lift),
             (cx, gy - h + 8), (cx - w / 2, gy - h + 34)], BOX_SH)
    st.poly([(cx + w / 2, gy - h), (cx, gy - h - 26 - lift),
             (cx, gy - h + 8), (cx + w / 2, gy - h + 34)], BOXC)
    st.line([(cx, gy - h - 24 - lift), (cx, gy)], TAPE, 20)
    st.line([(cx - w / 2, gy - h * 0.52), (cx + w / 2, gy - h * 0.52)],
            TAPE, 16)
    # hinh xe in tren hop
    st.el(cx - w * 0.30, gy - h * 0.34, cx - w * 0.30 + w * 0.20,
          gy - h * 0.34 + w * 0.20, None, (120, 78, 40, 255), 6)
    st.el(cx + w * 0.12, gy - h * 0.34, cx + w * 0.12 + w * 0.20,
          gy - h * 0.34 + w * 0.20, None, (120, 78, 40, 255), 6)
    st.line([(cx - w * 0.20, gy - h * 0.26), (cx - w * 0.02, gy - h * 0.46),
             (cx + w * 0.20, gy - h * 0.26)], (120, 78, 40, 255), 8)
    st.rr(cx - w * 0.34, gy - h * 0.86, cx + w * 0.34, gy - h * 0.62, 10,
          (255, 252, 240, 255), OUTLINE, 3)
    st.text(cx, gy - h * 0.74, label, int(w * 0.105), RED)
    if seal:
        r = w * 0.17
        st.el(cx + w * 0.24 - r, gy - h * 0.30 - r * 0.62,
              cx + w * 0.30 + r, gy - h * 0.30 + r * 0.62,
              (252, 220, 220, 240), RED, 4)
        st.text(cx + w * 0.30, gy - h * 0.30, "NIÊM PHONG", int(w * 0.045), RED)
    if note:
        st.rr(cx - w * 0.42, gy - h - 92, cx + w * 0.42, gy - h - 18, 10,
              (255, 240, 150, 255), OUTLINE, 3)
        for i, ln in enumerate(note):
            st.text(cx, gy - h - 68 + i * 30, ln, 24, INK)


def seat_closeup(st, cx, cy, w=330, duck_alpha=255, glow=False):
    h = w * 0.52
    st.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
          26, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 26,
          (255, 252, 240, 255), OUTLINE, 4)
    st.text(cx, cy - h / 2 + 26, "YÊN XE", 26, INK)
    # yen den
    st.rr(cx - w * 0.40, cy - h * 0.18, cx + w * 0.40, cy + h * 0.34,
          h * 0.24, (44, 48, 62, 255), OUTLINE, 4)
    st.rr(cx - w * 0.40, cy - h * 0.18, cx + w * 0.40, cy - h * 0.02,
          h * 0.16, (80, 88, 108, 255), outline=None)
    if duck_alpha > 4:
        for i, (dx, dy, rot) in enumerate([(-0.26, 0.10, -0.3),
                                           (-0.02, 0.02, 0.25),
                                           (0.22, 0.12, -0.15),
                                           (0.05, 0.24, 0.4)]):
            duck_print(st, cx + dx * w, cy + dy * h, w * 0.068,
                       duck_alpha, rot)
    if glow:
        st.sparkles(cx, cy + h * 0.14, 1.7, n=7, rad=w * 0.42,
                    col=(255, 170, 60, 255))


def form_card(st, cx, cy, w, lines, header="PHIẾU THUÊ XE", stamp=None):
    st.ticket(cx, cy, w, lines, header=header, stamp=stamp)


def key_prop(st, x, y, ang=-0.6, s=64):
    dx, dy = math.cos(ang), math.sin(ang)
    st.el(x - s * 0.34, y - s * 0.34, x + s * 0.34, y + s * 0.34, None,
          (255, 198, 26, 255), 9)
    x1, y1 = x + dx * s * 1.25, y + dy * s * 1.25
    st.line([(x + dx * s * 0.3, y + dy * s * 0.3), (x1, y1)],
            (255, 198, 26, 255), 11)
    for k in (0.85, 1.1):
        bx, by = x + dx * s * k, y + dy * s * k
        st.line([(bx, by), (bx - dy * s * 0.34, by + dx * s * 0.34)],
                (255, 198, 26, 255), 9)
    st.sparkles(x, y, 2.3, n=5, rad=s * 0.85)


def pen(st, x, y, ang=-0.8, length=120):
    dx, dy = math.cos(ang), math.sin(ang)
    st.line([(x, y), (x - dx * length, y - dy * length)], RED, 13)
    st.poly([(x, y), (x - dx * 26 - dy * 10, y - dy * 26 + dx * 10),
             (x - dx * 26 + dy * 10, y - dy * 26 - dx * 10)], INK)


def timeline(st, cx, cy, w=520, prog=1.0):
    h = 190
    st.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
          18, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 18,
          (255, 252, 240, 255), OUTLINE, 4)
    st.text(cx, cy - h / 2 + 30, "DÒNG THỜI GIAN", 27, INK)
    x0, x1, yy = cx - w * 0.32, cx + w * 0.32, cy + 18
    st.line([(x0, yy), (lerp(x0, x1, clamp(prog)), yy)], TEAL, 12)
    st.poly([(x1 + 34, yy), (x1 - 6, yy - 22), (x1 - 6, yy + 22)], TEAL)
    for (xx, lab, sub, col) in [(x0, "TRẢ XE", "HÔM NAY", RED),
                                (x1, "THUÊ XE", "NGÀY MAI", TEAL)]:
        st.el(xx - 34, yy - 34, xx + 34, yy + 34, col, OUTLINE, 4)
        st.text(xx, yy, "↩" if col == RED else "→", 34)
        st.text(xx, yy + 58, lab, 24, col)
        st.text(xx, yy - 58, sub, 22, INK)
    duck_print(st, cx, yy - 52, 26, 220, 0.3)


def map_card(st, cx, cy, w=500, pond_prog=0.0, street_prog=0.0,
             cross_pond=0.0, circle_street=0.0, bakery=False):
    h = w * 0.78
    st.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
          16, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 16,
          (235, 248, 225, 255), OUTLINE, 4)
    st.text(cx - w * 0.16, cy - h / 2 + 28, "BẢN ĐỒ PHỐ", 28, INK)
    x0, y0 = cx - w * 0.42, cy - h * 0.34
    x1, y1 = cx + w * 0.42, cy + h * 0.40
    # ao + vit
    st.el(cx - w * 0.30, cy - h * 0.02, cx + w * 0.06, cy + h * 0.36,
          POND, OUTLINE, 3)
    st.text(cx - w * 0.12, cy + h * 0.27, "AO", 28)
    duck(st, cx - w * 0.18, cy + h * 0.12, 42, 1.2)
    duck(st, cx - w * 0.02, cy + h * 0.18, 34, 2.6, flip=-1)
    # duong pho (tren) + quan banh
    for i in range(4):
        hx = x0 + i * w * 0.22
        st.rr(hx, y0, hx + w * 0.17, y0 + h * 0.20, 6,
              [(250, 205, 120, 255), (245, 190, 190, 255),
               (170, 228, 200, 255), (190, 215, 250, 255)][i], OUTLINE, 2)
    if bakery:
        st.badge(cx - w * 0.05, y0 + h * 0.10, "QUÁN BÁNH", 24,
                 (232, 130, 30, 255))
    st.line([(x0, y1), (x0, cy - h * 0.10), (x1 - w * 0.05, cy - h * 0.10)],
            (255, 255, 255, 255), 26)
    st.line([(x0, y1), (x0, cy - h * 0.10), (x1 - w * 0.05, cy - h * 0.10)],
            (170, 180, 195, 255), 3)
    # diem bat dau / dich
    st.el(x0 - 20, y1 - 20, x0 + 20, y1 + 20, RED, OUTLINE, 3)
    st.text(x0, y1 + 34, "TIỆM", 22, RED)
    st.star(x1 - w * 0.05, cy - h * 0.10, 26, (255, 198, 26, 255))
    # tuyen ao (dut, do) chay dan
    if pond_prog > 0.02:
        pts = [(x0, y1), (cx - w * 0.16, cy + h * 0.16),
               (cx + w * 0.10, cy + h * 0.02), (x1 - w * 0.05, cy - h * 0.10)]
        draw_dashed(st, pts, pond_prog, RED)
    if street_prog > 0.02:
        pts = [(x0, y1), (x0, cy - h * 0.10), (x1 - w * 0.05, cy - h * 0.10)]
        draw_dashed(st, pts, street_prog, TEAL)
    if cross_pond > 0.02:
        k = ease(clamp(cross_pond), "out")
        ax, ay = cx - w * 0.28, cy + h * 0.02
        bx, by = cx + w * 0.04, cy + h * 0.32
        st.line([(ax, ay), (lerp(ax, bx, k), lerp(ay, by, k))], RED, 13)
        if cross_pond > 0.5:
            k2 = ease(clamp((cross_pond - 0.5) * 2), "out")
            st.line([(bx, ay), (lerp(bx, ax, k2), lerp(ay, by, k2))], RED, 13)
    if circle_street > 0.02:
        k = clamp(circle_street)
        st.arc(cx - w * 0.30, cy - h * 0.30, cx + w * 0.34, cy + h * 0.02,
               -90, -90 + 360 * k, TEAL, 9)


def draw_dashed(st, pts, prog, col):
    segs = []
    total = 0
    for a, b in zip(pts, pts[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        segs.append((a, b, ln))
        total += ln
    want = total * clamp(prog)
    done = 0
    for a, b, ln in segs:
        if done >= want:
            break
        k = min(1.0, (want - done) / ln)
        ex, ey = lerp(a[0], b[0], k), lerp(a[1], b[1], k)
        steps = max(2, int(ln * k / 26))
        for i in range(steps):
            if i % 2 == 0:
                t0, t1 = i / steps, min(1.0, (i + 1) / steps)
                st.line([(lerp(a[0], ex, t0), lerp(a[1], ey, t0)),
                         (lerp(a[0], ex, t1), lerp(a[1], ey, t1))], col, 9)
        done += ln


def flyer(st, cx, cy, w=280, t=0.0):
    h = w * 1.05
    st.rr(cx - w / 2 + 8, cy - h / 2 + 10, cx + w / 2 + 8, cy + h / 2 + 10,
          14, (30, 34, 48, 70))
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 14,
          (255, 248, 220, 255), OUTLINE, 4)
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + h * 0.24, 14,
          RED, OUTLINE, 3)
    st.text(cx, cy - h / 2 + h * 0.12, "DIỄU HÀNH VỊT", int(w * 0.115))
    duck(st, cx - w * 0.18, cy + h * 0.02, 58, t, march=1)
    duck(st, cx + w * 0.24, cy + h * 0.10, 46, t + 1, march=1)
    st.text(cx, cy + h * 0.34, "MAI • ĐƯỜNG PHỐ", int(w * 0.082), INK)
    for i in range(4):
        duck_print(st, cx - w * 0.33 + i * w * 0.22, cy + h * 0.44, 20, 230,
                   0.2)


def cake(st, cx, cy, w=130):
    st.el(cx - w / 2, cy + w * 0.18, cx + w / 2, cy + w * 0.42,
          (255, 255, 255, 255), OUTLINE, 3)
    st.rr(cx - w * 0.38, cy - w * 0.08, cx + w * 0.38, cy + w * 0.26, 12,
          (255, 240, 205, 255), OUTLINE, 3)
    st.rr(cx - w * 0.38, cy - w * 0.08, cx + w * 0.38, cy + w * 0.06, 10,
          (255, 150, 180, 255), outline=None)
    st.el(cx - 16, cy - w * 0.30, cx + 16, cy - w * 0.08, RED, OUTLINE, 2)
    st.line([(cx, cy - w * 0.30), (cx + 12, cy - w * 0.44)], TEAL, 5)


def speed_lines(st, cx, cy, t, n=7):
    for i in range(n):
        yy = cy + (i - n // 2) * 44
        ln = 90 + ((i * 37 + int(t * 160)) % 70)
        st.line([(cx - ln, yy), (cx, yy)], (255, 255, 255, 200), 7)


# ---------------------------------------------------------------- canh
def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


CAM = {i: ((360, 690, 1.05), (360, 678, 1.12)) for i in range(1, 19)}
CAM[1] = ((360, 630, 1.14), (360, 600, 1.22))
CAM[6] = ((360, 660, 1.08), (370, 640, 1.16))
CAM[13] = ((360, 690, 1.05), (380, 680, 1.12))
CAM[18] = ((360, 690, 1.06), (360, 690, 1.02))


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    gy = 1046
    bob = math.sin(t * 5.2) * 4
    leg = math.sin(t * 7.5) * 0.9

    if sn <= 6:
        st = Stage(_bg("quay"))
    elif sn <= 12:
        st = Stage(_bg("san"))
    else:
        st = Stage(_bg("pho", scroll=lt * 60 if sn == 18 else 0))
    if sn >= 7:
        st.clouds(t)

    if sn == 1:
        # Khach dat xe nguyen hop toi quay, Tu cam phieu chua ghi ten
        kx = lerp(820, 585, seg(lt, 0, 1.6, "out"))
        boxed_scooter(st, kx - 145, gy + 6, 255, seal=True)
        st.person("khach", kx, gy, 420, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.4), look=-0.8,
                  leg=leg if lt < 1.6 else 0)
        st.tu(222, gy + bob * 0.4, 480, expr="ngac",
              pose=talk(t, "wide", "hold"), blink=blink_at(t), look=0.9)
        form_card(st, 150, 884, 185,
                  [("TÊN: …………", INK, 0.10), ("XE: CHƯA BÓC", RED, 0.10)],
                  header="PHIẾU THUÊ")
        st.badge(360, 332, "XE CHƯA BÓC HỘP MÀ ĐÃ TRẢ?!", 33, RED,
                 pop=seg(lt, 0.1, 0.7, "back"))
        st.rings(455, gy - 230, t, col=RED, r0=30)

    elif sn == 2:
        st.tu(222, gy, 460, expr="ngac", pose="scratch",
              blink=blink_at(t), look=0.8)
        boxed_scooter(st, 402, gy + 8, 250, seal=True)
        st.person("khach", 568, gy, 440, expr="cuoi",
                  pose=talk(t, "point_l", "hold"), blink=blink_at(t, 0.4),
                  look=-0.9)
        key_prop(st, 472, gy - 300 + math.sin(t * 4) * 6, ang=-2.6, s=54)
        st.badge(360, 336, "THUÊ HÔM QUA, TRẢ ĐÚNG HẸN!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 3:
        # Na kiem tra kho: hai hop xe giong het cung bip
        boxed_scooter(st, 192, gy + 8, 240, seal=True, label="TRONG KHO")
        boxed_scooter(st, 532, gy + 8, 240, seal=True, label="VỪA TRẢ")
        st.person("na", 360, gy, 450, expr="ngac",
                  pose=talk(t, "wide", "point_up"), blink=blink_at(t, 0.3),
                  look=math.sin(t * 2.2) * 0.9)
        for bx in (192, 532):
            st.rings(bx, gy - 230, t, col=TEAL, r0=26)
            st.bubble(bx, gy - 330, "BÍP!", 30, tail=(bx, gy - 290))
        st.badge(360, 330, "KHO VẪN CÒN NGUYÊN NIÊM PHONG!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 4:
        # Chu tiem chi hai cua
        st.person("tho", 252, gy, 450, expr="cuoi",
                  pose=talk(t, "point_l", "point"), blink=blink_at(t, 0.5),
                  look=math.sin(t * 1.6) * 0.8)
        st.tu(512, gy, 440, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.7)
        glow = 0.5 + 0.5 * math.sin(t * 4)
        st.rr(22, 376, 226, 948, 18, None, (255, 170, 30, int(140 + 100 * glow)), 10)
        st.line([(196, 620), (120, 640)], RED, 8)
        st.poly([(104, 642), (140, 622), (142, 660)], RED)
        timeline(st, 384, 452, 360, prog=seg(lt, 1.0, 5.5))
        st.badge(360, 330, "CỬA TRẢ ĐI TRƯỚC MỘT NGÀY!", 34, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 5:
        st.tu(224, gy + bob * 0.4, 460, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.8)
        timeline(st, 440, 548, 370, prog=seg(lt, 0.6, 6.5))
        nod = abs(math.sin(t * 4.5)) * 10
        st.person("khach", 592, gy + nod, 400, expr="tit", pose="hold",
                  blink=blink_at(t, 0.4), look=-0.8)
        boxed_scooter(st, 448, gy + 10, 235, seal=True)
        st.badge(360, 332, "TRẢ HÔM NAY → MAI MỚI THUÊ?", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 6:
        # Na soi yen xe: dau mong vit
        st.person("na", 208, gy, 440, expr="ngac",
                  pose=talk(t, "point", "push"), blink=blink_at(t, 0.3),
                  look=0.9)
        seat_closeup(st, 438, 606, 340, duck_alpha=255, glow=True)
        st.magnifier(532, 606, 165)
        st.tu(600, gy, 390, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.9)
        boxed_scooter(st, 438, gy + 10, 250, seal=False, label="XE MAI")
        st.badge(360, 332, "YÊN XE ĐẦY DẤU MÓNG VỊT!", 35, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))
        duck(st, 120, 470 + math.sin(t * 3) * 8, 54, t)

    elif sn == 7:
        st.tu(226, gy + bob * 0.5, 470, expr="ngac",
              pose=talk(t, "point", "wide"), blink=blink_at(t), look=0.9)
        seat_closeup(st, 472, 566, 310, duck_alpha=235, glow=True)
        st.person("khach", 592, gy, 430, expr="lo", pose="scratch",
                  blink=blink_at(t, 0.4), look=-0.8)
        duck(st, 392, 900 + math.sin(t * 5) * 6, 62, t, march=0.6)
        duck_print(st, 300, 980, 30, 200, 0.3)
        duck_print(st, 356, 1004, 30, 160, -0.2)
        st.badge(360, 296, "MAI ANH ĐI QUA AO À?!", 36, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 8:
        shake = math.sin(t * 9) * 0.9
        st.tu(212, gy, 450, expr="lo", pose="wide", blink=blink_at(t),
              look=shake)
        map_card(st, 442, 716, 440, pond_prog=seg(lt, 0.8, 7.5))
        st.person("khach", 600, gy, 420, expr="cuoi",
                  pose=talk(t, "point_l", "hold"), blink=blink_at(t, 0.4),
                  look=-0.9)
        st.badge(360, 296, "ĐƯỜNG TẮT QUA BỜ AO CHO NHANH!", 32, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 9:
        st.person("na", 208, gy, 440, expr="cuoi",
              pose=talk(t, "point", "push"), blink=blink_at(t, 0.3), look=0.9)
        map_card(st, 448, 716, 440, pond_prog=1.0,
                 street_prog=seg(lt, 2.2, 8.0),
                 cross_pond=seg(lt, 1.0, 2.6),
                 circle_street=seg(lt, 3.0, 6.5))
        st.tu(604, gy, 390, expr="ngac", pose="point_l",
              blink=blink_at(t), look=-0.9)
        st.badge(360, 296, "TRÁNH AO, DẤU MÓNG SẼ BIẾN MẤT", 31, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 10:
        st.tu(222, gy + bob * 0.4, 460, expr="cuoi",
              pose=talk(t, "point", "hold"), blink=blink_at(t), look=0.8)
        signed = lt > 5.2
        form_card(st, 430, 664, 280,
                  [("MAI ĐI ĐƯỜNG PHỐ", TEAL, 0.095),
                   ("NÉ SẠCH AO HỒ", RED, 0.095),
                   ("KÝ: KHÁCH ✓" if signed else "KÝ: …………", INK, 0.09)],
                  header="CAM KẾT TRÁNH AO",
                  stamp="ĐÃ KÝ ✓" if signed else None)
        if 2.6 < lt < 6.4:
            pen(st, lerp(360, 540, seg(lt, 2.8, 5.4)),
                742 + math.sin(t * 7) * 4, length=125)
        st.person("khach", 600, gy, 420, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.4), look=-0.9)
        fade = lerp(255, 110, seg(lt, 5.4, 8.5))
        seat_closeup(st, 448, 928, 250, duck_alpha=int(fade))
        st.badge(360, 296, "KÝ CAM KẾT: NÉ SẠCH AO HỒ!", 34, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 11:
        bx = lerp(-120, 222, seg(lt, 0, 1.8, "out"))
        st.person("bap", bx, gy - (abs(math.sin(t * 9)) * 14 if lt < 2 else 0),
                  450, expr="tit", pose="point", blink=blink_at(t, 0.6),
                  look=0.9, leg=leg if lt < 1.8 else 0)
        cake(st, bx + 128, gy - 300, 120)
        map_card(st, 462, 716, 430, street_prog=seg(lt, 1.6, 7.5),
                 cross_pond=1.0, bakery=True)
        st.person("khach", 606, gy, 410, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.4), look=-0.8)
        st.badge(360, 296, "ĐƯỜNG PHỐ CÓ QUÁN BÁNH NỮA!", 34,
                 (232, 130, 30, 255), pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 12:
        st.person("khach", 228, gy, 450, expr="lo", pose="scratch",
                  blink=blink_at(t, 0.4), look=0.8)
        seat_closeup(st, 462, 600, 330, duck_alpha=110, glow=False)
        for i, (qx, qy) in enumerate([(368, 500), (480, 462), (592, 500)]):
            st.text(qx, qy + math.sin(t * 4 + i * 2) * 9, "?", 54, RED,
                    stroke=3)
        st.tu(600, gy, 400, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.9)
        duck(st, 150, 900, 54, t)
        st.badge(360, 296, "KHÔNG QUA AO, SAO CÓ DẤU MÓNG?", 31, RED,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 13:
        st.person("na", 214, gy, 450, expr="cuoi",
                  pose=talk(t, "point_up", "point"), blink=blink_at(t, 0.3),
                  look=0.9)
        fade = int(lerp(190, 0, seg(lt, 1.6, 7.5)))
        seat_closeup(st, 462, 600, 340, duck_alpha=fade,
                     glow=fade > 60)
        st.scooter(462, gy + 8, length=290, wheel=0.6)
        if lt > 6.8:
            st.rings(462, gy - 190, t, col=TEAL, r0=28)
            st.bubble(462, gy - 300, "BÍP ♪", 30, tail=(462, gy - 262))
            st.sparkles(462, 600, t, n=8, rad=210)
        st.tu(606, gy, 390, expr="ngac", pose="cheer",
              blink=blink_at(t), look=-0.9)
        st.badge(360, 332, "TƯƠNG LAI VỪA ĐỔI ĐƯỜNG RỒI!", 33, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 14:
        st.tu(232, gy + bob * 0.4, 460, expr="cuoi",
              pose=talk(t, "point", "hold"), blink=blink_at(t), look=0.8)
        boxed_scooter(st, 462, gy + 8, 270, seal=True, label="XE MAI")
        form_card(st, 445, 596, 240,
                  [("NGÀY MAI", TEAL, 0.11), ("YÊN SẠCH BONG ✓", INK, 0.09)],
                  header="PHIẾU THUÊ", stamp=None)
        kx = lerp(618, 830, seg(lt, 4.8, 9.4))
        if kx < 800:
            st.person("khach", kx, gy - abs(math.sin(t * 8)) * 10, 420,
                      expr="tit", pose="wave_a", blink=blink_at(t, 0.4),
                      look=-0.8, leg=leg if lt > 4.8 else 0)
        st.badge(360, 332, "MAI GIAO ĐÚNG CHIẾC NÀY, YÊN SẠCH!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 15:
        st.person("tho", 206, gy, 440, expr="tit",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.5),
                  look=0.9)
        st.tu(364, gy + bob * 0.6, 460, expr="tit", pose="cheer",
              blink=blink_at(t), look=-0.4)
        st.person("na", 508, gy, 410, expr="tit", pose="hold",
                  blink=blink_at(t, 0.3), look=-0.8)
        form_card(st, 508, 816, 160, [("SỔ XE ✓", TEAL, 0.11)],
                  header="SỔ TIỆM")
        hop = abs(math.sin(t * 5.6)) * 30
        st.person("bap", 622, gy - hop, 350, expr="tit", pose="cheer",
                  blink=blink_at(t, 0.6), look=-0.8)
        cake(st, 622, gy - hop - 372, 92)
        st.sparkles(364, 620, t, n=8, rad=200)
        st.badge(360, 332, "TRẢ TRƯỚC KHI THUÊ VẪN XỬ ĐƯỢC!", 32, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 16:
        st.person("na", 210, gy, 450, expr="cuoi",
                  pose=talk(t, "point", "wave_a"), blink=blink_at(t, 0.3),
                  look=0.9)
        st.tu(404, gy + bob * 0.4, 450, expr="cuoi", pose="push",
              blink=blink_at(t), look=0.7)
        note = ["⚠ TRÁNH AO", "ĐI ĐƯỜNG PHỐ →"] if lt > 3.0 else None
        boxed_scooter(st, 568, gy + 8, 250, seal=True, note=note,
                      label="XE MAI")
        if lt <= 3.0:
            st.rr(482, 700, 654, 774, 10, (255, 240, 150, 255), OUTLINE, 3)
            st.text(568, 724, "⚠ TRÁNH AO", 24, INK)
            st.text(568, 754, "ĐI ĐƯỜNG PHỐ →", 22, INK)
        st.badge(360, 332, "DÁN GIẤY NHẮC LÊN HỘP XE!", 35, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 17:
        st.tu(360, gy + bob * 0.6, 520, expr="tit",
              pose=talk(t, "cheer", "wide"), blink=blink_at(t))
        st.rings(360, gy - 520 * 1.24, t, r0=34)
        st.sparkles(360, gy - 520 * 1.22, t, n=8, rad=130)
        boxed_scooter(st, 172, gy + 8, 215, seal=True,
                      note=["⚠ TRÁNH AO", "ĐI ĐƯỜNG PHỐ →"], label="XE MAI")
        duck(st, 592, 920, 56, t)
        st.line([(542, 850), (642, 950)], RED, 12)
        st.line([(642, 850), (542, 950)], RED, 12)
        st.badge(360, 330, "KHÔNG AO, KHÔNG VỊT!", 38, TEAL,
                 pop=seg(lt, 0.2, 0.9, "back"))

    elif sn == 18:
        kx = lerp(860, 614, seg(lt, 0, 2.2, "out"))
        st.tu(202, gy, 460, expr="ngac", pose="wide", blink=blink_at(t),
              look=0.9)
        st.person("na", 348, gy, 420, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.3), look=0.9)
        st.person("khach", kx, gy - (abs(math.sin(t * 9)) * 14 if lt < 2.2
                                      else 0), 450, expr="ngac", pose="point_up",
                  blink=blink_at(t, 0.4), look=-0.8,
                  leg=leg if lt < 2.2 else 0)
        if lt < 2.2:
            speed_lines(st, kx - 90, gy - 280, t)
        flyer(st, 498, 566, 235, t)
        # doan vit dieu hanh ngang duong
        for i in range(4):
            dx = ((lt * 150 + i * 185) % 900) - 90
            duck(st, dx, 1006 + (i % 2) * 34, 56 - (i % 2) * 8, t + i,
                 march=1)
        fade = int(lerp(0, 255, seg(lt, 3.2, 6.5)))
        if fade > 4:
            seat_closeup(st, 202, 892, 240, duck_alpha=fade, glow=True)
        st.badge(360, 326, "MAI DIỄU HÀNH VỊT Ở ĐƯỜNG PHỐ!", 32, RED,
                 pop=seg(lt, 0.3, 1.0, "back"))
        if lt > 6.4:
            st.badge(360, 420, "XE CỘ HOẠT HÌNH • XE07", 34, RED,
                     pop=seg(lt, 6.6, 7.3, "back"))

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
    txt = "XE07 • TRẢ XE TRƯỚC KHI THUÊ"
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
    rng = np.random.default_rng(7)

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

    def honk(t0, gain=0.18, count=2, pan=0.0, base=880):
        for i in range(count):
            add(tone(base, base - 20, 0.15, gain, "square"), t0 + i * 0.21,
                pan=pan)
            add(tone(base * 1.25, base * 1.22, 0.15, gain * 0.55, "square"),
                t0 + i * 0.21, pan=pan)

    def bip(t0, count=2, pan=0.0):
        for i in range(count):
            add(tone(2093, 2093, 0.11, 0.13, "square", decay=0.08),
                t0 + i * 0.24, pan=pan)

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

    def quack(t0, count=2, gain=0.20, pan=0.0):
        for i in range(count):
            length = int(0.22 * SR)
            tt = np.arange(length) / SR
            f = np.linspace(460, 290, length) * (1 + 0.10 * np.sin(2 * np.pi * 32 * tt))
            ph = 2 * np.pi * np.cumsum(f) / SR
            sig = (np.sign(np.sin(ph)) * 0.55 + 0.45 * np.sin(2 * ph))
            sig *= 0.65 + 0.35 * np.sin(2 * np.pi * 28 * tt)
            add(sig * env(length, 0.015, decay=0.16) * gain,
                t0 + i * 0.30, pan=pan)

    def tape_rip(t0, dur=0.8, gain=0.20, pan=0.0):
        add(noise(dur, gain, sweep=(2, 7), decay=dur * 0.7), t0, pan=pan)
        for i in range(4):
            add(noise(0.09, gain * 0.9, lp=3, decay=0.05),
                t0 + i * dur / 4, pan=pan)

    def scratch_pen(t0, dur=2.2):
        for i in range(9):
            add(noise(0.16, 0.13, lp=3, decay=0.09), t0 + i * dur / 9,
                pan=-0.2 + (i % 3) * 0.2)

    def sad(t0):
        for i, f in enumerate([392, 370, 349, 311]):
            add(tone(f, f * 0.94, 0.42, 0.13, "pluck", decay=0.30),
                t0 + i * 0.36)

    def drum(t0, dur=4.0):
        steps = int(dur / 0.42)
        for i in range(steps):
            add(tone(150, 70, 0.16, 0.30, "sine", decay=0.09), t0 + i * 0.42)
            add(noise(0.07, 0.12, lp=8, decay=0.04), t0 + i * 0.42 + 0.21)

    # ---------- nhac nen ke thua NHAC-007 (loop crossfade 1.2s)
    music_path = _asset("assets/nhac/NHAC-007*.wav")
    if music_path:
        mus = _read_wav(music_path)
        xf = int(1.2 * SR)
        loop = mus.copy()
        if len(loop) > 2 * xf:
            fade = np.linspace(0, 1, xf)[:, None]
            loop[:xf] = loop[:xf] * fade + loop[-xf:] * (1 - fade)
            loop = loop[:-xf]
        gain_keys = [(0, 0.95), (23, 0.9), (43, 0.95), (63, 1.0), (83, 1.05),
                     (103, 1.05), (123, 1.0), (143, 0.95), (160, 1.05),
                     (169, 0.9)]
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

    asset_at("assets/sfx/SFX-025*.wav", 0.3, 0.9)      # mo man hop chua boc
    asset_at("assets/sfx/SFX-026*.wav", 23.4, 0.85)    # luat mot ngay
    asset_at("assets/sfx/SFX-027*.wav", 83.4, 0.85)    # rac roi leo thang
    asset_at("assets/sfx/SFX-028*.wav", 160.4, 0.9)    # chot hai dieu hanh
    asset_at("assets/nhac-chuyen/NCH-009*.wav", 158.6, 0.7)

    # ---------- SFX synth theo canh
    tape_rip(0.5, 0.8)                                 # 1 xe nguyen hop toi
    pop(1.7, 0.26, pan=0.3)
    honk(2.2, 0.12, count=1, base=1175, pan=0.3)
    ting(4.0, 0.16, 2093, pan=0.4)                     # 2 chia khoa
    bip(6.0, 2, pan=0.3)
    arp(10.4, [523, 659, 784], 0.14, 0.09)
    bip(14.0, 2, pan=-0.5)                             # 3 hai xe cung bip
    bip(14.7, 2, pan=0.5)
    bip(18.4, 2, pan=-0.5)
    bip(19.1, 2, pan=0.5)
    sad(20.4)
    ting(24.2, 0.16, 1568, pan=-0.4)                   # 4 hai cua
    arp(27.0, [392, 523, 659, 784], 0.16, 0.10)
    pop(31.4, 0.22)
    scratch_pen(34.0, 2.4)                             # 5 ve dong thoi gian
    arp(38.0, [523, 659, 784], 0.13, 0.10)
    pop(41.2, 0.20, pan=0.4)
    quack(44.2, 2, pan=0.3)                            # 6 dau mong vit
    pop(47.0, 0.24, pan=0.3)
    quack(50.2, 1, pan=-0.3)
    quack(54.2, 3, pan=0.4)                            # 7 qua ao a
    sad(58.4)
    scratch_pen(64.0, 2.6)                             # 8 ban do duong tat
    quack(68.4, 2, pan=0.5)
    honk(71.2, 0.11, count=1, base=760, pan=-0.4)
    scratch_pen(74.4, 2.6)                             # 9 khoanh duong pho
    ting(79.6, 0.16, 2093)
    arp(80.4, [659, 784, 988], 0.13, 0.11)
    scratch_pen(85.6, 2.6)                             # 10 ky cam ket
    ting(90.4, 0.17, 2093)
    arp(91.0, [784, 988, 1175], 0.13, 0.11)
    for i in range(4):                                 # 11 Bap chay vao
        pop(93.4 + i * 0.36, 0.13, pan=-0.4)
    ting(97.2, 0.16, 1568, pan=-0.3)                   # quan banh
    arp(99.0, [523, 659, 784, 1046], 0.13, 0.11)
    quack(104.4, 1, gain=0.14, pan=0.3)                # 12 dau mong con mo
    sad(107.4)
    pop(111.2, 0.20)
    arp(114.4, [392, 523, 659], 0.16, 0.10)            # 13 tuong lai doi
    bip(120.2, 2, pan=0.2)
    arp(121.0, [784, 988, 1175], 0.13, 0.11)
    tape_rip(124.2, 0.9, pan=0.2)                      # 14 cat xe vao kho
    scratch_pen(127.0, 2.0)
    honk(131.2, 0.12, count=2, base=1175, pan=0.5)
    arp(134.2, [523, 659, 784, 1046], 0.13, 0.12)      # 15 mung
    for i in range(4):
        pop(137.0 + i * 1.1, 0.14, pan=-0.3 + i * 0.2)
    tape_rip(143.4, 0.8, pan=0.3)                      # 16 dan giay nhac
    pop(146.2, 0.26, pan=0.3)
    ting(149.2, 0.15, 2093)
    honk(152.4, 0.14, count=2, base=1175, pan=-0.2)    # 17 tu tin
    arp(155.2, [659, 784, 988, 1175], 0.13, 0.12)
    for i in range(5):                                 # 18 khach chay lai
        pop(160.3 + i * 0.36, 0.14, pan=0.5)
    drum(162.4, 5.6)                                   # dieu hanh vit
    quack(162.6, 3, gain=0.22, pan=-0.3)
    quack(164.4, 3, gain=0.22, pan=0.3)
    quack(166.2, 2, gain=0.20)
    arp(166.8, [659, 784, 988, 1175], 0.14, 0.12)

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
    st = Stage(_bg("quay"))
    st.tu(262, 1106, 500, expr="ngac", pose="wide", blink=0, look=0.9)
    boxed_scooter(st, 532, 1112, 300, seal=True, label="XE MỚI")
    seat_closeup(st, 532, 756, 300, duck_alpha=255, glow=True)
    duck(st, 128, 880, 72, 1.4, march=0.6)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("TRẢ XE TRƯỚC", (255, 214, 64)),
                                    ("KHI THUÊ?!", (255, 255, 255)),
                                    ("XE CHƯA BÓC HỘP", (255, 150, 80)))):
        f1 = ImageFont.truetype(FONT_B, 112)
        while d.textlength(txt, font=f1) > 950:
            f1 = ImageFont.truetype(FONT_B, f1.size - 4)
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE07", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "YÊN XE ĐẦY DẤU MÓNG VỊT?!"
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
    src = os.path.join(ROOT, "seo", "XE07.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE07"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE07.mp4", "srt": "XE07.srt",
                    "thumbnail": "XE07.jpg", "seo_json": "XE07-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE07.json",
                    "engine": "engine/render_xe07.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128,
             137, 146, 155, 165]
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
