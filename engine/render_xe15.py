"""Render tron tap XE15 "Cau treo so do cao" (171s, 18 canh, kich-ban/XE15.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE14).
Gag: cau treo nhan hoa co hai dau len om mat vi nhin xuong vuc qua moi guong xe
(ke ca 2 guong xe tren mu Tu); che guong khong an thua -> cho cau ngam anh dong
co qua guong, cau duoi thang, doan qua cau, chot cau cui xuong gam co.
Am thanh: NHAC-015 + SFX-057..060 + NCH-003 ke thua xe15 + SFX synth cot ket/
gio thung lung/coi xe/po xe/gam co. GIONG THOAI: HOLD cho TTS.
Ke thua Stage/sprites/POSES tu render_xe14 (tu.py/chars.py), boi canh + dao cu
+ 18 canh + am thanh rieng XE15.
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE15.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác trưởng đoàn": (120, 230, 170)}


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg():
    """Thung lung: troi, nui xa, vach nui hai ben, vuc sau + song, co tien canh."""
    def make():
        img = Image.new("RGB", (W, H), (140, 210, 250))
        d = ImageDraw.Draw(img, "RGBA")
        for i in range(20):
            c = (int(lerp(96, 200, i / 19)), int(lerp(182, 240, i / 19)), 252)
            d.rectangle([0, int(H * 0.62 * i / 20), W,
                         int(H * 0.62 * (i + 1) / 20) + 1], fill=c)
        d.ellipse([D(44), D(38), D(148), D(142)], fill=(255, 224, 92, 255),
                  outline=(255, 176, 0, 255), width=4)
        for i in range(8):
            a = i * math.pi / 4 + 0.4
            d.line([(D(96 + math.cos(a) * 62), D(90 + math.sin(a) * 62)),
                    (D(96 + math.cos(a) * 82), D(90 + math.sin(a) * 82))],
                   fill=(255, 196, 40, 255), width=5)
        # nui xa giua + tuyet
        for (pts, col) in (
                ([(120, 640), (280, 330), (420, 520), (520, 380), (620, 640)],
                 (126, 176, 208, 255)),
                ([(240, 640), (380, 420), (500, 560), (590, 460), (680, 640)],
                 (104, 162, 196, 255))):
            d.polygon([(D(x), D(y)) for x, y in pts], fill=col, outline=OUTLINE)
        d.polygon([(D(246), D(392)), (D(280), D(330)), (D(316), D(392)),
                   (D(292), D(376)), (D(280), D(396)), (D(264), D(374))],
                  fill=(255, 252, 240, 255), outline=OUTLINE)
        # vuc sau: nen xanh sam giua hai vach nui
        d.rectangle([0, D(620), W, D(1030)], fill=(38, 92, 110, 255))
        d.polygon([(D(210), D(1030)), (D(300), D(700)), (D(420), D(700)),
                   (D(520), D(1030))], fill=(30, 76, 96, 255))
        # song uon luon duoi vuc
        pts = [(360 + math.sin(i / 22 * math.pi * 2.4) * 84, 648 + i * 17)
               for i in range(23)]
        d.line([(D(x), D(y)) for x, y in pts], fill=(140, 220, 245, 255),
               width=int(D(26)), joint="curve")
        d.line([(D(x), D(y)) for x, y in pts], fill=(205, 244, 252, 255),
               width=int(D(10)), joint="curve")
        # vach nui trai/phai (bo cau) xanh la
        d.polygon([(D(-20), D(560)), (D(140), D(640)), (D(105), D(1030)),
                   (D(-20), D(1030))], fill=(66, 158, 92, 255), outline=OUTLINE)
        d.polygon([(D(740), D(560)), (D(580), D(640)), (D(615), D(1030)),
                   (D(740), D(1030))], fill=(58, 146, 86, 255), outline=OUTLINE)
        for (px, py, s) in ((58, 720, 0.9), (662, 720, 0.9), (70, 880, 0.75),
                            (652, 880, 0.8)):
            d.rectangle([D(px - 7 * s), D(py - 38 * s), D(px + 7 * s), D(py)],
                        fill=(120, 80, 48, 255), outline=OUTLINE)
            for j in range(3):
                wdt = (54 - j * 12) * s
                yy = py - 32 * s - j * 38 * s
                d.polygon([(D(px - wdt), D(yy)), (D(px + wdt), D(yy)),
                           (D(px), D(yy - 56 * s))],
                          fill=(40, 142, 80, 255) if j % 2 == 0 else (54, 164, 92, 255),
                          outline=OUTLINE)
        # tien canh: bai co + duong dat noi dau cau
        d.rectangle([0, D(968), W, H], fill=(92, 188, 92, 255))
        d.rectangle([0, D(968), W, D(994)], fill=(126, 214, 110, 255))
        d.rectangle([0, D(1092), W, H], fill=(150, 118, 84, 255))
        d.rectangle([0, D(1092), W, D(1110)], fill=(178, 144, 104, 255))
        for i in range(6):
            x = 16 + i * 124
            d.rounded_rectangle([D(x), D(1168), D(x + 72), D(1188)],
                                radius=D(9), fill=(255, 240, 205, 255))
        for i in range(30):
            x = (i * 173) % 720
            y = 1006 + (i * 37) % 66
            d.line([(D(x), D(y)), (D(x - 5), D(y - 20))],
                   fill=(52, 150, 70, 255), width=3)
            d.line([(D(x), D(y)), (D(x + 6), D(y - 22))],
                   fill=(52, 150, 70, 255), width=3)
            if i % 3 == 0:
                d.ellipse([D(x - 6), D(y - 30), D(x + 6), D(y - 18)],
                          fill=(255, 150, 180, 255), outline=OUTLINE)
        return img.convert("RGBA")
    return B.cached(("bg15",), make)


# ---------------------------------------------------------------- dao cu XE15
def deck_pts(curl, t, shake=0.0, graze=0.0, n=33):
    """Mat cau: curl 0 thang, 1 co hai dau len; graze dau phai cui xuong co."""
    pts = []
    for i in range(n):
        k = i / (n - 1)
        x = lerp(46, 674, k)
        end = abs(k - 0.5) * 2            # 0 giua, 1 hai dau
        y = 578 + math.sin(k * math.pi) * 30 \
            - curl * 168 * (end ** 2.6) \
            + graze * 338 * (max(0.0, k - 0.60) / 0.40) ** 2 \
            + math.sin(t * 17 + k * 9) * shake * (0.4 + end)
        pts.append((x, y))
    return pts


def bridge(st, t, curl=0.85, shake=3.0, mood="so", graze=0.0, peek=0.0):
    """Cau treo nhan hoa: thap, cap, mat cau van go, mat o giua, tay om mat."""
    pts = deck_pts(curl, t, shake, graze)
    # thap cau hai dau
    for tx in (108, 612):
        st.rr(tx - 17, 318, tx + 17, 660, 10, (196, 84, 64, 255), OUTLINE, 3)
        st.rr(tx - 26, 300, tx + 26, 336, 10, (164, 62, 48, 255), OUTLINE, 3)
        st.rr(tx - 26, 478, tx + 26, 508, 8, (164, 62, 48, 255), OUTLINE, 3)
    # cap chinh cong + cap treo doc
    for sgn, tx in ((-1, 108), (1, 612)):
        cable = []
        for i in range(17):
            k = i / 16
            x = lerp(tx, 360, k)
            y = lerp(320, 548, k) + math.sin(k * math.pi) * 58 \
                - curl * 52 * (1 - k)
            cable.append((x, y))
        st.line(cable, (52, 58, 74, 255), 7)
    for i in range(2, 31, 3):
        x, y = pts[i]
        # diem cap tren: noi suy parabol don gian
        cy = 320 + (1 - abs(x - 360) / 360) * 222
        st.line([(x, min(cy, y - 8)), (x, y)], (52, 58, 74, 200), 4)
    # lan can hai mep mat cau
    rail = [(x, y - 44) for x, y in pts]
    st.line(rail, (150, 96, 56, 255), 9)
    for i in range(0, 33, 4):
        x, y = pts[i]
        st.line([(x, y), (x, y - 44)], (120, 76, 44, 255), 7)
    # mat cau: van go day
    st.line(pts, OUTLINE, 40)
    st.line(pts, (196, 140, 84, 255), 32)
    st.line([(x, y - 8) for x, y in pts], (222, 172, 112, 255), 10)
    for i in range(1, 32, 2):
        x, y = pts[i]
        st.line([(x, y - 14), (x, y + 14)], (150, 96, 56, 255), 5)
    # mat cau o giua (tren bang go treo duoi mat cau)
    mx, my = 360, pts[16][1] - 16
    st.rr(mx - 96, my - 58, mx + 96, my + 62, 34, (255, 240, 205, 255), OUTLINE, 4)
    look_down = 15 if mood in ("so", "run") else (-8 if mood == "co" else 2)
    for sgn in (-1, 1):
        ex = mx + sgn * 40
        if mood == "vui" or mood == "gam":
            st.arc(ex - 24, my - 34, ex + 24, my + 6, 200, 340,
                   (38, 42, 54, 255), 8)
        else:
            st.el(ex - 23, my - 38, ex + 23, my + 10, (255, 255, 255, 255), OUTLINE, 3)
            st.el(ex - 9, my - 16 + look_down, ex + 9, my + 2 + look_down,
                  (38, 42, 54, 255), outline=None)
            st.el(ex - 3, my - 13 + look_down, ex + 4, my - 6 + look_down,
                  (255, 255, 255, 255), outline=None)
            # long may so hai / vui
            brow_y = my - 52 - (6 if mood == "so" else 0)
            st.line([(ex - 24, brow_y + (10 if sgn < 0 else -2) * (1 if mood == "so" else 0)),
                     (ex + 24, brow_y + (-2 if sgn < 0 else 10) * (1 if mood == "so" else 0))],
                    (38, 42, 54, 255), 7)
    if mood in ("so", "run"):
        wave = [(mx - 34 + i * 12, my + 36 + math.sin(t * 14 + i * 1.7) * 6)
                for i in range(7)]
        st.line(wave, (140, 52, 48, 255), 7)
        st.sweat(mx, my - 96, t, n=4)
    elif mood == "gam":
        st.el(mx - 30, my + 18, mx + 30, my + 54, (140, 52, 48, 255), OUTLINE, 3)
        st.el(mx - 16, my + 36, mx + 16, my + 52, (255, 120, 130, 255), outline=None)
        for i in range(5):  # co trong mieng
            gx = mx - 26 + i * 13
            st.line([(gx, my + 24), (gx - 4, my + 2 - (i % 2) * 8)],
                    (52, 170, 80, 255), 6)
    else:
        st.arc(mx - 32, my + 2, mx + 32, my + 52, 15, 165, (140, 52, 48, 255), 8)
        st.el(mx - 52, my + 8, mx - 30, my + 28, (255, 150, 140, 170), outline=None)
        st.el(mx + 30, my + 8, mx + 52, my + 28, (255, 150, 140, 170), outline=None)
    # hai dau cau co len = tay om mat khi curl cao
    if curl > 0.45:
        cover = clamp((curl - 0.45) / 0.55) * (1 - peek)
        for sgn in (-1, 1):
            hx = lerp(mx + sgn * 300, mx + sgn * 44, cover)
            hy = lerp(470, my - 16, cover) + math.sin(t * 15 + sgn) * shake * 0.8
            st.line([(mx + sgn * 310, 578 - curl * 150), (hx + sgn * 40, hy + 70),
                     (hx, hy)], OUTLINE, 42)
            st.line([(mx + sgn * 310, 578 - curl * 150), (hx + sgn * 40, hy + 70),
                     (hx, hy)], (196, 140, 84, 255), 34)
            st.el(hx - 40, hy - 34, hx + 40, hy + 34, (222, 172, 112, 255), OUTLINE, 4)
            for f in range(3):
                st.line([(hx - 22 + f * 22, hy - 28), (hx - 22 + f * 22, hy + 24)],
                        (150, 96, 56, 255), 5)
    if graze > 0.55:
        ex, ey = pts[-1][0] - 58, pts[-1][1]
        chomp = 0.5 + 0.5 * math.sin(t * 7.5)
        st.el(ex - 52, ey - 26 - chomp * 12, ex + 34, ey + 30,
              (140, 52, 48, 255), OUTLINE, 4)
        st.el(ex - 34, ey + 8, ex + 20, ey + 28, (255, 120, 130, 255), outline=None)
        for i in range(5):
            gx = ex - 40 + i * 16
            st.line([(gx, ey + 16), (gx - 5, ey - 16 - (i % 2) * 10)],
                    (52, 170, 80, 255), 7)
    return pts


def valley_clouds(st, t, n=4):
    for i in range(n):
        k = ((t * 0.03 + i / n) % 1.25) - 0.12
        cx = lerp(-140, 860, k)
        cy = 836 + (i % 2) * 76 + math.sin(t * 0.8 + i * 2.0) * 12
        for (dx, dy, rx, ry) in ((-46, 6, 56, 19), (0, -6, 76, 25), (52, 7, 60, 20)):
            st.el(cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry,
                  (255, 255, 255, 150), outline=None)


def mirror(st, cx, cy, r, kind="vuc", t=0.0, glow=0.0):
    """Guong xe tron: trong guong la vuc sau hoac dong co."""
    if glow > 0:
        gr = r + 14 + 8 * math.sin(t * 6)
        st.el(cx - gr, cy - gr, cx + gr, cy + gr, (255, 90, 90, int(110 * glow)),
              outline=None)
    st.line([(cx, cy + r), (cx - r * 0.3, cy + r + 44)], (52, 58, 74, 255), 9)
    st.el(cx - r, cy - r, cx + r, cy + r, (13, 172, 160, 255), OUTLINE, 4)
    ir = r * 0.8
    if kind == "vuc":
        st.el(cx - ir, cy - ir, cx + ir, cy + ir, (38, 92, 110, 255), outline=None)
        st.poly([(cx - ir, cy + ir * 0.9), (cx - ir * 0.25, cy - ir * 0.2),
                 (cx + ir * 0.1, cy + ir * 0.9)], (66, 158, 92, 255), outline=None)
        st.poly([(cx + ir, cy + ir * 0.9), (cx + ir * 0.3, cy - ir * 0.2),
                 (cx - ir * 0.05, cy + ir * 0.9)], (58, 146, 86, 255), outline=None)
        pts = [(cx + math.sin(i / 8 * 5) * ir * 0.18, cy - ir * 0.1 + i * ir * 0.13)
               for i in range(9)]
        st.line(pts, (160, 226, 248, 255), max(3, int(r * 0.09)))
        st.text(cx, cy - ir * 0.62, "VỰC!", max(17, int(r * 0.34)),
                (255, 255, 255, 255), stroke=2)
    elif kind == "co":
        st.el(cx - ir, cy - ir, cx + ir, cy + ir, (126, 214, 110, 255), outline=None)
        st.el(cx - ir, cy + ir * 0.25, cx + ir, cy + ir * 1.25,
              (92, 188, 92, 255), outline=None)
        for i in range(9):
            gx = cx - ir * 0.7 + i * ir * 0.17
            st.line([(gx, cy + ir * 0.55), (gx - 4, cy + ir * 0.2)],
                    (52, 150, 70, 255), 4)
            if i % 3 == 0:
                st.el(gx - 6, cy + ir * 0.05, gx + 6, cy + ir * 0.22,
                      (255, 150, 180, 255), outline=None)
        st.el(cx + ir * 0.35, cy - ir * 0.75, cx + ir * 0.72, cy - ir * 0.38,
              (255, 224, 92, 255), outline=None)
    else:  # che khan
        st.el(cx - ir, cy - ir, cx + ir, cy + ir, (186, 150, 255, 255), outline=None)
        for i in range(-2, 3):
            st.line([(cx - ir, cy + i * ir * 0.36), (cx + ir, cy + i * ir * 0.36 - 10)],
                    (150, 110, 230, 255), 6)
    st.arc(cx - ir * 0.7, cy - ir * 0.85, cx + ir * 0.3, cy + ir * 0.15,
           120, 215, (255, 255, 255, 220), max(3, int(r * 0.08)))


def grass_photo(st, cx, cy, t, s=1.0, tilt=0.0):
    wdt, hgt = 210 * s, 156 * s
    bob = math.sin(t * 2.6) * 5
    cy = cy + bob
    st.rr(cx - wdt / 2 - 10, cy - hgt / 2 - 10, cx + wdt / 2 + 10,
          cy + hgt / 2 + 22, 14, (255, 255, 255, 255), OUTLINE, 4)
    st.rr(cx - wdt / 2, cy - hgt / 2, cx + wdt / 2, cy + hgt / 2, 8,
          (170, 230, 250, 255), outline=None)
    st.el(cx + wdt * 0.24, cy - hgt * 0.42, cx + wdt * 0.44, cy - hgt * 0.14,
          (255, 224, 92, 255), outline=None)
    st.poly([(cx - wdt / 2, cy + hgt / 2), (cx - wdt * 0.18, cy - hgt * 0.05),
             (cx + wdt * 0.16, cy + hgt / 2)], (126, 214, 110, 255), outline=None)
    st.poly([(cx - wdt * 0.05, cy + hgt / 2), (cx + wdt * 0.3, cy - hgt * 0.12),
             (cx + wdt / 2, cy + hgt / 2)], (92, 188, 92, 255), outline=None)
    for i in range(11):
        gx = cx - wdt * 0.42 + i * wdt * 0.085
        gy = cy + hgt * (0.34 - (i % 3) * 0.07)
        st.line([(gx, gy), (gx - 4, gy - 22 * s)], (52, 150, 70, 255), 5)
        if i % 3 == 1:
            st.el(gx - 7, gy - 34 * s, gx + 7, gy - 20 * s,
                  (255, 150, 180, 255), outline=None)
    st.text(cx, cy + hgt / 2 + 4, "ĐỒNG CỎ", int(21 * s), (38, 42, 54, 255))


def queue_scooters(st, t, xs, gy=1064, mirrors="vuc", glow=0.0, s=1.0):
    for i, x in enumerate(xs):
        st.scooter(x, gy - 4, int(216 * s), t + i * 0.7)
        mirror(st, x + 66 * s, gy - 196 * s, int(34 * s),
               kind=mirrors if isinstance(mirrors, str) else mirrors[i],
               t=t + i, glow=glow)


def mini_rider(st, cx, base_y, t, kind="khach2", s=1.0, lean=0.0):
    st.scooter(cx, base_y, int(190 * s), t * 2, tilt=lean)
    st.person(kind, cx - 26 * s, base_y - 62 * s, int(238 * s), expr="cuoi",
              pose="grip", blink=blink_at(t, cx), look=0.8,
              squash=1.0 - 0.02 * abs(math.sin(t * 7 + cx)))


def sign_post(st, cx, cy, txt):
    st.rr(cx - 7, cy, cx + 7, cy + 120, 6, (120, 80, 48, 255), OUTLINE, 2)
    st.rr(cx - 104, cy - 64, cx + 104, cy, 16, (13, 120, 110, 255),
          (255, 255, 255, 255), 4)
    st.text(cx, cy - 32, txt, 25, (255, 255, 255, 255))


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 680, 1.12), (356, 672, 1.20))
CAM[7] = ((360, 690, 1.06), (368, 684, 1.16))
CAM[13] = ((360, 700, 1.00), (360, 696, 1.04))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (4, 8):
        cx += math.sin(t * 21) * 3
        cy += math.cos(t * 25) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    st = Stage(_bg())
    st.clouds(t)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    wave_pose = "wave_a" if int(t * 2.4) % 2 == 0 else "wave_b"
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))

    if sn == 1:  # cau co hai dau om mat
        curl = lerp(0.25, 0.92, seg(lt, 0.3, 2.2))
        bridge(st, t, curl=curl, shake=3.5, mood="so")
        valley_clouds(st, t)
        st.scooter(520, gy - 4, 220, t)
        mirror(st, 588, gy - 200, 36, "vuc", t, glow=0.8)
        st.tu(238, gy + bob, 442, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        st.badge(360, 252, "CẦU CO LÊN ÔM MẶT?!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na: cau so do cao, dang nhin xuong vuc
        bridge(st, t, curl=0.86, shake=3.0, mood="so")
        valley_clouds(st, t)
        st.wind_lines(t, n=4, y0=520)
        queue_scooters(st, t, [470, 618], mirrors="vuc", glow=0.5, s=0.92)
        st.person("na", 168, gy, 418, expr="lo", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(338, gy, 410, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.bubble(258, 458, "cầu sợ độ cao!", 32, tail=(230, 560),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "CẦU TREO SỢ ĐỘ CAO!", 44, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.2)) * 0.6)
    elif sn == 3:  # Bac gai dau, gio thoi cau co them
        curl = 0.88 + 0.10 * (0.5 + 0.5 * math.sin(lt * 1.4))
        bridge(st, t, curl=curl, shake=3.6, mood="so")
        valley_clouds(st, t, n=5)
        st.wind_lines(t, n=6, y0=560)
        queue_scooters(st, t, [500, 634], mirrors="vuc", glow=0.4, s=0.88)
        st.bac(190, gy, 426, expr="lo", pose="scratch",
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(368, gy, 406, expr="lo", pose="wide",
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(292, 458, "qua kiểu gì đây?", 31, tail=(250, 558),
                  fill=(210, 245, 225, 255))
        st.badge(350, 252, "ĐOÀN KẸT Ở ĐẦU CẦU!", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 4:  # Tu dat xe toi, cau liet guong thay vuc run manh
        k = seg(lt, 0.4, 5.6)
        bridge(st, t, curl=lerp(0.8, 0.97, k), shake=lerp(2.5, 5.5, k), mood="so")
        valley_clouds(st, t)
        sx = lerp(150, 420, k)
        st.scooter(sx + 110, gy - 4, 238, t * 1.4)
        mirror(st, sx + 184, gy - 214, 40, "vuc", t, glow=k)
        st.tu(sx, gy - abs(math.sin(t * 8)) * (8 if lt < 5.6 else 0), 430,
              expr="lo", pose="push", blink=blink_at(t), look=1.0,
              leg=math.sin(t * 10) * 0.8 if lt < 5.6 else 0.0, t=t)
        if lt > 5.6:
            st.text(360, 470, "CÓT KÉT…!", 44, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "ĐỪNG NHÌN XUỐNG, CẦU ƠI!", 42, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 5:  # luat: cau nhin qua moi guong; Na che guong minh
        bridge(st, t, curl=0.84, shake=3.2, mood="so")
        valley_clouds(st, t)
        queue_scooters(st, t, [452, 600], mirrors=["che", "vuc"], glow=0.7, s=0.92)
        mirror(st, 566, 540, 52, "vuc", t, glow=0.9)
        st.person("na", 164, gy, 420, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(330, gy, 408, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.bubble(252, 458, "gương nào cũng chiếu vực!", 29, tail=(230, 558),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "CẦU NHÌN QUA MỌI GƯƠNG XE!", 40, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 6:  # Bap che het guong doan, guong tren mu Tu van chieu vuc
        bridge(st, t, curl=0.88, shake=3.4, mood="so")
        valley_clouds(st, t)
        queue_scooters(st, t, [468, 612], mirrors="che", s=0.9)
        st.person("bap", 556, gy, 408, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.15), look=-0.8)
        st.tu(216, gy + bob, 438, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        # hai guong nho tren mu Tu phat sang chieu vuc
        mirror(st, 178, gy - 548, 30, "vuc", t, glow=0.9)
        mirror(st, 262, gy - 548, 30, "vuc", t + 1, glow=0.9)
        st.bubble(392, 458, "bịt hết gương rồi mà?", 30, tail=(470, 558),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "CHE HẾT GƯƠNG — VẪN RUN!", 42, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 7:  # can guong xe tren mu chieu vuc sau
        bridge(st, t, curl=0.9, shake=3.8, mood="so")
        valley_clouds(st, t)
        st.tu(240, gy, 470, expr="ngac", pose="point_up",
              blink=blink_at(t), look=0.6, t=t)
        mirror(st, 470, 560, 86, "vuc", t, glow=0.9)
        mirror(st, 612, 640, 58, "vuc", t + 1, glow=0.7)
        st.line([(300, gy - 560), (420, 600)], (255, 90, 90, 200), 6)
        st.text(498, 438, "VỰC SÂU HUN HÚT!", 34, (232, 64, 64, 255), stroke=2)
        st.badge(350, 252, "XE TRÊN MŨ CŨNG CÓ GƯƠNG!", 42, (150, 110, 230, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 8:  # xe toi gan la cau co, doan lui lai (lap)
        ph = (lt % 3.4) / 3.4
        adv = math.sin(ph * math.pi)
        bridge(st, t, curl=0.78 + 0.2 * adv, shake=2.6 + 3 * adv, mood="so")
        valley_clouds(st, t)
        st.wind_lines(t, n=4, y0=540)
        for i, bx in enumerate((406, 532)):
            x = bx + adv * 48 - i * 10
            st.scooter(x, gy - 4, 204, t + i)
            mirror(st, x + 62, gy - 186, 32, "vuc", t + i, glow=adv)
            st.person(("khach2", "khach")[i], x - 52, gy - 70, 330,
                      expr="lo", pose="grip", blink=blink_at(t, i * 0.3), look=1.0)
        st.bac(178, gy, 424, expr="lo", pose="stop",
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(336, gy, 404, expr="lo", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        st.badge(350, 252, "XE TỚI GẦN — CẦU LẠI CO!", 44, (232, 64, 64, 255),
                 pop=abs(math.sin(t * 4.2)) * 0.8)
    elif sn == 9:  # Na: cho cau ngam dong co qua guong
        bridge(st, t, curl=0.82, shake=2.8, mood="so")
        valley_clouds(st, t)
        grass_photo(st, 548, 500, t, s=0.98)
        st.sparkles(548, 500, t, n=8, rad=150)
        st.person("na", 168, gy, 420, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(340, gy, 414, expr="ngac", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        mirror(st, 576, gy - 250, 44, "co", t, glow=0.0)
        st.bubble(272, 458, "cho cầu ngắm đồng cỏ!", 30, tail=(250, 558),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "ĐỔI GƯƠNG — NGẮM ĐỒNG CỎ!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 10:  # Tu giu anh truoc guong mu, cau he mat nhin
        k = seg(lt, 1.0, 8.0)
        bridge(st, t, curl=lerp(0.82, 0.52, k), shake=lerp(3.0, 1.4, k),
               mood="so" if k < 0.5 else "co", peek=k * 0.75)
        valley_clouds(st, t)
        st.tu(252, gy, 442, expr="cuoi", pose="hold",
              blink=blink_at(t), look=1.0, t=t)
        grass_photo(st, 528, 566, t, s=0.92)
        mirror(st, 252, gy - 560, 34, "co", t)
        mirror(st, 632, 452, 46, "co", t)
        st.sparkles(528, 566, t, n=7, rad=140, col=(140, 230, 140, 255))
        st.bubble(300, 446, "chỉ có cỏ xanh thôi!", 31, tail=(330, 540),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "CẦU ƠI, NHÌN CỎ NÈ!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 11:  # Bap: cau thich co, duoi thang ra
        k = seg(lt, 0.6, 7.6)
        bridge(st, t, curl=lerp(0.5, 0.1, k), shake=lerp(1.4, 0.5, k),
               mood="co" if k < 0.7 else "vui", peek=1.0)
        valley_clouds(st, t)
        grass_photo(st, 360, 428, t, s=0.78)
        st.sparkles(360, 560, t, n=9, rad=190, col=(140, 230, 140, 255))
        st.person("bap", 196, gy, 420, expr="cuoi", pose="cheer",
                  blink=blink_at(t, 0.15), look=1.0,
                  squash=1.0 - 0.03 * abs(math.sin(t * 6)))
        st.tu(420, gy, 420, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=0.7, t=t)
        st.person("na", 596, gy, 404, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=-0.8)
        st.badge(350, 252, "CẦU THÍCH CỎ — DUỖI RA RỒI!", 42, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # ca doan cho, giu anh dung goc, cau yen han
        bridge(st, t, curl=0.07, shake=0.4, mood="co", peek=1.0)
        valley_clouds(st, t)
        queue_scooters(st, t, [486, 620], mirrors="co", s=0.9)
        grass_photo(st, 566, 476, t, s=0.8)
        st.person("na", 164, gy, 418, expr="cuoi", pose="stop",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(332, gy, 412, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(256, 462, "đừng đổi góc nhé!", 30, tail=(230, 562),
                  fill=(240, 230, 255, 255))
        st.badge(350, 252, "GIỮ ẢNH — CẦU YÊN HẲN!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.6)
    elif sn == 13:  # doan qua cau cham rai, cau van ngam co
        pts = bridge(st, t, curl=0.05, shake=0.5, mood="vui", peek=1.0)
        valley_clouds(st, t)
        for i in range(3):
            kk = clamp(((lt * 0.075 + i * 0.27) % 1.18) - 0.08)
            idx = int(kk * 32)
            x, y = pts[idx]
            mini_rider(st, x, y - 6, t + i * 0.8,
                       kind=("khach2", "khach", "khach2")[i], s=0.72)
        grass_photo(st, 604, 432, t, s=0.64)
        st.tu(196, gy, 428, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 384, gy, 408, expr="cuoi", pose="hold",
                  blink=blink_at(t, 0.2), look=0.9)
        st.badge(350, 252, "CẦU THẲNG RỒI — QUA THÔI!", 44, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # qua het, cam on cau dung cam, cau tho phao
        bridge(st, t, curl=0.04, shake=0.6, mood="vui", peek=1.0)
        valley_clouds(st, t)
        for i in range(3):  # hoi tho phao
            k = ((lt * 0.5 + i / 3) % 1.0)
            st.el(430 + k * 90 - 26, 660 - k * 60 - 18, 430 + k * 90 + 26,
                  660 - k * 60 + 18, (255, 255, 255, int(150 * (1 - k))),
                  outline=None)
        queue_scooters(st, t, [520, 640], mirrors="co", s=0.86)
        st.bac(190, gy, 428, expr="cuoi", pose=wave_pose,
               blink=blink_at(t, 0.3), look=1.0)
        st.tu(372, gy, 414, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=0.8, t=t)
        st.bubble(286, 458, "cảm ơn cầu dũng cảm!", 30, tail=(260, 558),
                  fill=(210, 245, 225, 255))
        st.badge(350, 252, "QUA HẾT RỒI!", 46, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 15:  # Na cat anh vao cop, Tu ghi so
        bridge(st, t, curl=0.04, shake=0.4, mood="co", peek=1.0)
        valley_clouds(st, t)
        st.scooter(520, gy - 4, 240, t)
        k = seg(lt, 2.0, 5.0)
        grass_photo(st, lerp(452, 496, k), lerp(560, gy - 210, k), t,
                    s=lerp(0.8, 0.42, k))
        st.person("na", 598, gy, 404, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=-0.8)
        st.tu(216, gy, 424, expr="cuoi", pose="hold",
              blink=blink_at(t), look=0.9, t=t)
        # so hanh trinh
        st.rr(292, gy - 282, 396, gy - 178, 12, (255, 255, 255, 255), OUTLINE, 4)
        st.line([(344, gy - 282), (344, gy - 178)], (200, 205, 215, 255), 4)
        for i in range(3):
            st.line([(306, gy - 250 + i * 26), (380, gy - 250 + i * 26)],
                    (120, 160, 220, 255), 5)
        st.text(344, gy - 264, "SỔ ĐOÀN", 21, (13, 120, 110, 255), stroke=2)
        st.badge(350, 252, "NHỚ MANG ẢNH ĐỒNG CỎ!", 44, (13, 148, 138, 255),
                 pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 16:  # Tu vay, cau duoi thang huong ve dong co xa
        bridge(st, t, curl=0.02, shake=0.4, mood="vui", peek=1.0)
        valley_clouds(st, t)
        st.sparkles(600, 560, t, n=7, rad=110, col=(140, 230, 140, 255))
        grass_photo(st, 604, 466, t, s=0.62)
        st.tu(220, gy, 440, expr="cuoi", pose=wave_pose,
              blink=blink_at(t), look=1.0, t=t)
        st.person("na", 420, gy, 408, expr="cuoi", pose=wave_pose,
                  blink=blink_at(t, 0.2), look=0.9)
        st.bubble(324, 458, "lần sau ngắm cỏ tiếp nhé!", 29, tail=(300, 558),
                  fill=(255, 240, 205, 255))
        st.badge(350, 252, "HẸN GẶP LẠI, CẦU ƠI!", 44, (64, 130, 220, 255),
                 pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 17:  # dau cau cui xuong bai co (slow-mo cam giac)
        k = seg(lt, 0.8, 8.2)
        bridge(st, t, curl=0.02, shake=0.3, mood="co", graze=k, peek=1.0)
        valley_clouds(st, t)
        # bai co lon ben phai duoi dau cau
        st.el(440, 952, 706, 1072, (92, 188, 92, 255), OUTLINE, 3)
        for i in range(14):
            gx = 500 + i * 16
            st.line([(gx, 1006), (gx - 5, 962 - (i % 3) * 12)],
                    (52, 150, 70, 255), 6)
            if i % 4 == 0:
                st.el(gx - 7, 946 - (i % 3) * 12, gx + 7, 962 - (i % 3) * 12,
                      (255, 150, 180, 255), outline=None)
        st.person("bap", 196, gy, 420, expr="ngac", pose="point",
                  blink=blink_at(t, 0.15), look=1.0)
        st.tu(378, gy, 412, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        st.text(516, 452, "CẦU CÚI XUỐNG…?", 38, (232, 130, 30, 255), stroke=2)
        st.badge(350, 252, "NÓ ĐỊNH LÀM GÌ VẬY?", 44, (232, 130, 30, 255),
                 pop=abs(math.sin(t * 3.4)) * 0.7)
    else:  # 18 cau gam co ngon lanh, ca doan cuoi, xe tren mu bip chao
        bridge(st, t, curl=0.02, shake=0.3, mood="gam", graze=1.0, peek=1.0)
        valley_clouds(st, t)
        st.el(440, 952, 706, 1072, (92, 188, 92, 255), OUTLINE, 3)
        for i in range(14):
            gx = 500 + i * 16
            sway = math.sin(t * 9 + i) * 5 if gx > 590 else 0
            st.line([(gx, 1006), (gx - 5 + sway, 962 - (i % 3) * 12)],
                    (52, 150, 70, 255), 6)
        for i in range(6):  # la co bay khi gam
            k = ((t * 0.9 + i / 6) % 1.0)
            st.el(620 + math.sin(i * 7) * 40 + k * 30, 940 - k * 90,
                  636 + math.sin(i * 7) * 40 + k * 30, 954 - k * 90,
                  (92, 200, 100, int(230 * (1 - k))), outline=None)
        st.text(548, 724, "NHẰM NHẰM!", 30, (52, 150, 70, 255), stroke=2)
        st.person("na", 122, gy, 400, expr="tit", pose="cover_mouth",
                  blink=0, look=1.0, squash=laugh_sq())
        st.tu(292, gy, 416, expr="tit", pose="cheer",
              blink=0, look=0.9, squash=laugh_sq(2), t=t)
        st.person("bap", 456, gy, 394, expr="tit", pose="eat",
                  blink=0, look=0.8, squash=laugh_sq(4))
        st.sound_waves(292, gy - 556, t, col=(255, 170, 40), n=3, big=0.8)
        st.text(292, gy - 656, "BÍP BÍP!", 34, (232, 130, 30, 255), stroke=2)
        st.sparkles(360, 540, t, n=8, rad=150)
        st.badge(350, 252, "CẦU GẶM CỎ LUÔN RỒI!", 44, (150, 110, 230, 255),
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
    txt = "XE15 • CẦU TREO SỢ ĐỘ CAO"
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
    rng = np.random.default_rng(15)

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

    def creak(t0, dur=2.4, gain=0.16, base=120.0, pan=0.0):
        """Cau cot ket: go/cap keu ran theo nhip rung."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = base * (1 + 0.4 * np.sin(2 * np.pi * 1.6 * tt))
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(3 * ph) + 0.25 * np.sin(5 * ph)) * \
            (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 0.8 * tt)))
        add(sig * env(length, 0.05) * gain, t0, pan=pan)

    def wind(t0, dur=7.0, gain=0.12, pan=0.0):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.5
        tt = np.arange(length) / SR
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.15 * tt + pan))
        add(sig * swell * env(length, 0.5) * gain, t0, pan=pan)

    def horn(t0, gain=0.14, pan=0.0, dur=0.32):
        add(tone(392, 392, dur, gain, "square"), t0, pan=pan)
        add(tone(494, 494, dur, gain * 0.7, "square"), t0, pan=pan)

    def bip(t0, gain=0.15, count=2):
        for i in range(count):
            add(tone(1320, 1260, 0.14, gain, "square"), t0 + i * 0.20)
            add(tone(1650, 1580, 0.14, gain * 0.5, "square"), t0 + i * 0.20)

    def engine(t0, dur=3.0, gain=0.2, rev=False):
        length = int(dur * SR)
        rate = np.linspace(15, 29, length) if rev else np.full(length, 18.0)
        pulse = (np.sin(2 * np.pi * np.cumsum(rate) / SR) > 0.25).astype(float)
        f = np.linspace(60, 94, length) if rev else np.full(length, 64.0)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sign(np.sin(ph)) * 0.7 + 0.3 * np.sin(2 * ph)) * \
            (0.35 + 0.65 * pulse)
        sig += np.convolve(rng.standard_normal(length), np.ones(24) / 24,
                           mode="same") * 4.5 * pulse
        add(sig * env(length, 0.04) * gain, t0)

    def ting(t0, gain=0.13, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.12):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def sigh(t0, gain=0.16):
        add(noise(1.6, gain, lp=60), t0)
        add(tone(520, 300, 1.4, gain * 0.5, "sine", decay=0.8), t0)

    def munch(t0, dur=7.0, gain=0.2):
        """Cau gam co: nham nham mem + la co sot soat."""
        i = 0
        while i * 0.62 < dur:
            add(noise(0.22, gain, lp=26, decay=0.13), t0 + i * 0.62,
                pan=0.3 if i % 2 else -0.1)
            add(tone(180, 110, 0.2, gain * 0.7, "sine", decay=0.12),
                t0 + i * 0.62 + 0.08)
            i += 1

    def cloth(t0, gain=0.14):
        add(noise(0.5, gain, lp=14, decay=0.3), t0)

    # nhac nen ke thua xe15: NHAC-015 go roi thung lung cau treo (loop)
    p = B._asset("assets/nhac/NHAC-015*xe15.wav")
    if p:
        clip0 = B._read_wav(p)
        tcur = 0.0
        while tcur < DUR:
            clip = clip0.copy()
            fade = int(2.0 * SR)
            if len(clip) > 2 * fade:
                clip[:fade] *= np.linspace(0, 1, fade)[:, None]
                clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
            add(clip, tcur, gain=0.60)
            tcur += len(clip) / SR - 2.0
    # SFX ke thua xe15 + sting guong phan chieu vuc
    for pat, t0, g in (("assets/sfx/SFX-057*xe15.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-058*xe15.wav", 33.3, 0.85),
                       ("assets/sfx/SFX-059*xe15.wav", 63.3, 0.9),
                       ("assets/sfx/SFX-060*xe15.wav", 162.3, 0.9),
                       ("assets/nhac-chuyen/NCH-003*.wav", 34.6, 0.55)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # SFX synth theo hanh dong tung canh
    creak(0.5, 2.4, 0.20); wind(0.4, 2.6, 0.10)            # 1 cau co om mat
    bip(1.8, 0.11)
    wind(3.4, 9.0, 0.13); creak(4.4, 3.0, 0.15)            # 2 gio thung lung
    arp(7.0, [659, 784, 988], gain=0.09)
    wind(13.4, 9.0, 0.15); creak(15.0, 3.4, 0.17)          # 3 gio thoi co them
    horn(19.6, 0.12, pan=0.4, dur=0.3)
    engine(23.6, 4.6, 0.16)                                # 4 Tu dat xe toi
    creak(28.4, 3.6, 0.22, base=105)
    ting(31.4, 0.10, 2093)
    creak(33.6, 3.0, 0.16); wind(33.6, 9.0, 0.11)          # 5 luat guong
    cloth(36.4, 0.15); ting(38.6, 0.11, 1760)
    cloth(43.6, 0.16); cloth(45.2, 0.14); cloth(46.8, 0.14)  # 6 che het guong
    creak(48.6, 3.2, 0.18); ting(50.8, 0.12, 2093)
    creak(53.6, 3.6, 0.20, base=98); wind(53.6, 9.0, 0.12)  # 7 guong tren mu
    ting(57.4, 0.12, 1568); ting(60.4, 0.10, 2093)
    engine(63.6, 3.0, 0.18, rev=True); creak(65.2, 2.6, 0.20)  # 8 toi-lui lap
    engine(67.2, 2.4, 0.15); creak(68.6, 2.4, 0.19)
    horn(71.4, 0.12, pan=-0.4, dur=0.3)
    arp(73.6, [523, 659, 784], gain=0.11); cloth(75.4, 0.12)  # 9 anh dong co
    ting(78.6, 0.12, 2093); wind(73.6, 9.0, 0.09)
    creak(83.6, 2.6, 0.12, base=140)                       # 10 cau he mat
    arp(87.6, [659, 784, 988], gain=0.11); ting(90.6, 0.11, 1760)
    arp(93.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)  # 11 duoi thang
    creak(95.6, 3.0, 0.10, base=160); sigh(99.6, 0.13)
    wind(103.6, 9.0, 0.08); ting(107.6, 0.09, 2093)        # 12 yen han cho
    engine(113.6, 8.6, 0.19)                               # 13 qua cau
    creak(115.6, 4.0, 0.09, base=170); horn(119.6, 0.11, pan=0.4, dur=0.3)
    sigh(123.8, 0.17); arp(126.6, [523, 659, 784, 1047], gap=0.11, gain=0.12)
    horn(130.4, 0.12, pan=-0.4, dur=0.3); bip(131.6, 0.11)  # 14 qua het
    cloth(135.6, 0.13); ting(138.6, 0.10, 1760)            # 15 cat anh, ghi so
    arp(140.6, [659, 784, 988], gain=0.10)
    bip(144.6, 0.12); arp(147.6, [784, 988, 1175], gain=0.11)  # 16 vay chao
    wind(143.6, 9.0, 0.09)
    creak(153.6, 5.0, 0.11, base=150)                      # 17 cui xuong co
    ting(158.6, 0.10, 1568)
    munch(162.6, 7.6, 0.20)                                # 18 gam co
    bip(164.6, 0.14, count=3); arp(167.2, [523, 659, 784, 1047], gap=0.11, gain=0.12)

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
    st = Stage(_bg())
    st.clouds(1.6)
    bridge(st, 1.6, curl=0.92, shake=3.0, mood="so")
    valley_clouds(st, 1.6)
    mirror(st, 600, 500, 58, "vuc", 1.6, glow=0.9)
    st.tu(212, 1064, 486, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 452, 1064, 414, expr="ngac", pose="point", blink=0, look=0.8)
    grass_photo(st, 596, 880, 1.6, s=0.78)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("CẦU TREO", (255, 214, 64)),
                                    ("SỢ ĐỘ CAO!", (255, 255, 255)),
                                    ("CO LÊN ÔM MẶT?!", (140, 220, 255)))):
        size = 132 if i < 2 else 72
        f1 = ImageFont.truetype(FONT_B, size)
        while d.textlength(txt, font=f1) > 950:
            size -= 4
            f1 = ImageFont.truetype(FONT_B, size)
        tw = d.textlength(txt, font=f1)
        y = 52 + i * 136 if i < 2 else 356
        d.text(((1080 - tw) / 2, y), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 130, 30, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE15", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "CHO CẦU NGẮM ĐỒNG CỎ QUA GƯƠNG!"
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
    src = os.path.join(ROOT, "seo", "XE15.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE15"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE15.mp4", "srt": "XE15.srt",
                    "thumbnail": "XE15.jpg", "seo_json": "XE15-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE15.json",
                    "engine": "engine/render_xe15.py"}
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
            [1.6, 8, 18, 28, 38, 48, 58, 68, 78, 88, 98, 108, 118, 128,
             138, 148, 158, 167]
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
