"""Render tron tap XE25 "Ban do kho bau tren lop" (169s, 18 canh, kich-ban/XE25.json).
Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE20).
Gag: hoa lop chi in ban do day du khi banh quay dung mot vong; lan qua da
bai cat day dau X roi tung; in rieng mot vong tren cat am ra ban do toi cay
dua nghieng; ruong kho bau chua bom xe + giay nhan "lop non day"; bom cang
lop, chon lai ruong cho nguoi sau, vet banh in dau X cuoi chao Dao Cat.
Am thanh: NHAC-025 + SFX-097..100 ke thua xe25 + SFX synth song bien/hai au/
banh lan tren cat/dao cat/ruong mo/giay nhan/bom hoi/may xe/gio cat.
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
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE25.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])
SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255),
                 "Bắp": (255, 150, 70), "Bác ngư dân": (120, 230, 170)}
TEAL = (13, 178, 160, 255)
RED = (232, 64, 64, 255)
SAND_D = (214, 176, 112, 255)


def scene_at(t):
    for sc in SCENES:
        if sc["start"] <= t < sc["end"]:
            return sc
    return SCENES[-1]


# ---------------------------------------------------------------- boi canh
def _bg(variant="island"):
    """island: Dao Cat ngay | wet: bai cat am + dua nghieng | gold: cho ruong
    nang vang chieu."""
    def make():
        img = Image.new("RGB", (W, H), (150, 216, 252))
        d = ImageDraw.Draw(img, "RGBA")
        skies = {
            "island": [(92, 184, 252), (150, 216, 252), (205, 242, 252)],
            "wet": [(104, 196, 250), (164, 226, 252), (214, 246, 252)],
            "gold": [(120, 190, 246), (190, 224, 248), (255, 232, 186)],
        }[variant]
        for i in range(24):
            k = i / 23
            c = tuple(int(lerp(skies[0][j], skies[2][j], k)) if k > 0.5
                      else int(lerp(skies[0][j], skies[1][j], k * 2))
                      for j in range(3))
            d.rectangle([0, int(H * 0.44 * i / 24), W,
                         int(H * 0.44 * (i + 1) / 24) + 1], fill=c)
        # mat troi + tia
        sx, sy = (596, 128) if variant != "gold" else (118, 150)
        d.ellipse([D(sx - 78), D(sy - 78), D(sx + 78), D(sy + 78)],
                  fill=(255, 224, 110, 110))
        d.ellipse([D(sx - 50), D(sy - 50), D(sx + 50), D(sy + 50)],
                  fill=(255, 228, 116, 255), outline=(255, 176, 40, 255), width=4)
        for i in range(8):
            a = i * math.pi / 4 + 0.35
            d.line([(D(sx + math.cos(a) * 60), D(sy + math.sin(a) * 60)),
                    (D(sx + math.cos(a) * 78), D(sy + math.sin(a) * 78))],
                   fill=(255, 196, 40, 255), width=5)
        # dao xa + thuyen neo
        d.ellipse([D(28), D(512), D(252), D(586)], fill=(92, 178, 128, 255),
                  outline=OUTLINE)
        d.ellipse([D(78), D(478), D(206), D(548)], fill=(70, 162, 108, 255),
                  outline=OUTLINE)
        # bien
        sea = (40, 170, 220) if variant != "gold" else (52, 172, 214)
        d.rectangle([0, D(548), W, D(842)], fill=sea + (255,))
        d.rectangle([0, D(548), W, D(580)],
                    fill=tuple(min(255, c + 46) for c in sea) + (255,))
        for i in range(8):  # gon song tinh tren mat bien
            x = 40 + (i * 149) % 640
            y = 612 + (i * 47) % 170
            d.arc([D(x - 34), D(y - 11), D(x + 34), D(y + 13)], start=15,
                  end=165, fill=(255, 255, 255, 150), width=4)
        # cat
        sand = (250, 222, 160) if variant != "wet" else (244, 210, 148)
        d.rectangle([0, D(842), W, H], fill=sand + (255,))
        d.rectangle([0, D(842), W, D(878)], fill=(255, 246, 214, 255))
        if variant == "wet":  # vung cat am phang tien canh
            d.ellipse([D(60), D(940), D(680), D(1180)],
                      fill=(222, 186, 126, 255), outline=(196, 158, 98, 255))
            d.ellipse([D(110), D(966), D(630), D(1146)],
                      fill=(232, 198, 138, 255))
        if variant == "gold":
            d.ellipse([D(120), D(952), D(620), D(1160)],
                      fill=(240, 206, 142, 255))
        for i in range(70):
            x = (i * 211) % 720
            y = 894 + (i * 53) % 356
            d.ellipse([D(x), D(y), D(x + 9), D(y + 5)],
                      fill=(232, 198, 130, 255))
        # vo so + sao bien tren cat
        for i, (x, y) in enumerate(((86, 1116), (648, 1096), (560, 1160),
                                    (150, 1172))):
            if i % 2:
                d.pieslice([D(x - 22), D(y - 18), D(x + 22), D(y + 18)],
                           start=180, end=360, fill=(255, 182, 213, 255),
                           outline=OUTLINE, width=2)
            else:
                pts = []
                for j in range(10):
                    a = -math.pi / 2 + j * math.pi / 5
                    r = 24 if j % 2 == 0 else 10
                    pts.append((D(x + math.cos(a) * r), D(y + math.sin(a) * r)))
                d.polygon(pts, fill=(255, 150, 80, 255), outline=OUTLINE)
        if variant == "island":
            # bang Dao Cat + co tam giac
            d.rectangle([D(36), D(600), D(48), D(872)],
                        fill=(120, 80, 48, 255), outline=OUTLINE)
            d.rounded_rectangle([D(8), D(604), D(198), D(664)], radius=D(14),
                                fill=(13, 148, 138, 255), outline=OUTLINE, width=3)
            f = ImageFont.truetype(FONT_B, int(34 * S))
            d.text((D(103), D(634)), "ĐẢO CÁT", font=f, anchor="mm",
                   fill=(255, 255, 255, 255))
            for i, col in enumerate(((232, 64, 64), (255, 214, 64),
                                     (64, 190, 120))):
                x = 58 + i * 52
                d.polygon([(D(x), D(548)), (D(x + 44), D(572)), (D(x), D(596))],
                          fill=col + (255,), outline=OUTLINE)
            d.line([(D(52), D(536)), (D(52), D(608))], fill=OUTLINE, width=3)
        # da + co bien mep cat
        for (rx, ry, rw) in ((66, 884, 104), (664, 890, 118)):
            d.ellipse([D(rx - rw / 2), D(ry - 34), D(rx + rw / 2), D(ry + 28)],
                      fill=(142, 150, 164, 255), outline=OUTLINE, width=3)
        for i in range(9):
            x = 30 + i * 82
            for sgn in (-1, 0, 1):
                d.line([(D(x), D(900)), (D(x + sgn * 13), D(862))],
                       fill=(52, 168, 96, 255), width=4)
        return img.convert("RGBA")
    return B.cached((f"bg25{variant}",), make)


# ---------------------------------------------------------------- dao cu
def waves(st, t, y0=806):
    for i in range(5):
        k = (t * 0.16 + i / 5) % 1.0
        y = lerp(694, y0 + 62, k)
        alpha = int(215 * (1 - abs(k - 0.75) * 2.2)) if k > 0.3 else int(90 * k / 0.3)
        pts = [(x, y + math.sin(x * 0.028 + t * 3.2 + i * 2) * 7)
               for x in range(-20, 761, 40)]
        st.line(pts, (255, 255, 255, max(0, min(230, alpha))), 7)


def gulls(st, t, n=3):
    for i in range(n):
        x = ((i * 260 + t * (34 + i * 7)) % 860) - 80
        y = 292 + i * 58 + math.sin(t * 2.2 + i * 2) * 16
        flap = math.sin(t * 7 + i * 1.7) * 13
        col = (52, 58, 74, 255)
        st.line([(x - 30, y - flap), (x - 6, y + 4), (x, y)], col, 6)
        st.line([(x, y), (x + 8, y + 4), (x + 32, y - flap)], col, 6)


def palm(st, gx, gy, h, t, lean=1):
    top_x = gx + lean * h * 0.24 + math.sin(t * 1.6 + gx) * 5
    top_y = gy - h
    pts = [(lerp(gx, top_x, k / 8) + math.sin(k / 8 * math.pi) * lean * 14,
            lerp(gy, top_y, k / 8)) for k in range(9)]
    st.line(pts, (140, 96, 58, 255), 21)
    for k in range(1, 8):  # van than dua
        x, y = pts[k]
        st.line([(x - 11, y), (x + 11, y - 6)], (116, 76, 44, 255), 5)
    for i in range(7):
        a = -math.pi * (0.06 + i * 0.145) + math.sin(t * 2.0 + i + gx) * 0.04
        ex = top_x + math.cos(a) * h * 0.48
        ey = top_y + math.sin(a) * h * 0.26 + h * 0.26
        mx = top_x + math.cos(a) * h * 0.30
        my = top_y + math.sin(a) * h * 0.38 - h * 0.04
        pts = []
        for k in range(9):
            u = k / 8
            pts.append(((1 - u) ** 2 * top_x + 2 * (1 - u) * u * mx + u ** 2 * ex,
                        (1 - u) ** 2 * top_y + 2 * (1 - u) * u * my + u ** 2 * ey))
        st.line(pts, (44, 168, 92, 255), 15)
    for dx in (-18, 14):
        st.el(top_x + dx - 17, top_y + 4, top_x + dx + 17, top_y + 38,
              (96, 168, 72, 255), OUTLINE, 3)
    return top_x, top_y


def boat(st, cx, cy, t, s=1.0):
    bob = math.sin(t * 1.8 + cx) * 6
    cy += bob
    st.poly([(cx - 74 * s, cy), (cx + 74 * s, cy), (cx + 52 * s, cy + 34 * s),
             (cx - 52 * s, cy + 34 * s)], (196, 84, 60, 255), OUTLINE)
    st.line([(cx, cy), (cx, cy - 92 * s)], (120, 80, 48, 255), 7)
    st.poly([(cx + 4 * s, cy - 90 * s), (cx + 58 * s, cy - 12 * s),
             (cx + 4 * s, cy - 12 * s)], (255, 248, 230, 255), OUTLINE)
    st.poly([(cx - 4 * s, cy - 78 * s), (cx - 44 * s, cy - 12 * s),
             (cx - 4 * s, cy - 12 * s)], (255, 214, 64, 255), OUTLINE)


def crab(st, cx, cy, t, startle=0.0):
    hop = abs(math.sin(t * 6)) * (6 + 16 * startle)
    cy -= hop
    for sgn in (-1, 1):
        for i in range(3):
            st.line([(cx + sgn * 26, cy + 8), (cx + sgn * (44 + i * 6),
                     cy + 20 - i * 4)], (232, 90, 60, 255), 7)
        claw_y = cy - 16 - startle * 22
        st.el(cx + sgn * 52 - 17, claw_y - 15, cx + sgn * 52 + 17,
              claw_y + 15, (245, 110, 70, 255), OUTLINE, 3)
    st.el(cx - 34, cy - 20, cx + 34, cy + 18, (245, 110, 70, 255), OUTLINE, 3)
    for sgn in (-1, 1):
        st.line([(cx + sgn * 12, cy - 18), (cx + sgn * 15, cy - 34)],
                OUTLINE, 5)
        st.el(cx + sgn * 15 - 8, cy - 44, cx + sgn * 15 + 8, cy - 28,
              (255, 255, 255, 255), OUTLINE, 2)
        st.el(cx + sgn * 15 - 3, cy - 39, cx + sgn * 15 + 3, cy - 33,
              OUTLINE, outline=None)


def fisher(st, gx, gy, h, expr, pose, t, look=0.8, squash=1.0):
    """Bac ngu dan = tho (ria + toc bac) + mu rom + luoi ca tren vai."""
    st.person("tho", gx, gy, h, expr=expr, pose=pose,
              blink=blink_at(t, 0.3), look=look, squash=squash)
    top = gy - h * squash
    hw = h * 0.34
    st.el(gx - hw, top - h * 0.015, gx + hw, top + h * 0.085,
          (240, 210, 130, 255), OUTLINE, 3)
    st.d.pieslice([D(gx - h * 0.21), D(top - h * 0.16), D(gx + h * 0.21),
                   D(top + h * 0.10)], start=180, end=360,
                  fill=(246, 222, 150, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
    st.rr(gx - h * 0.21, top - h * 0.015, gx + h * 0.21, top + h * 0.03, 8,
          TEAL, OUTLINE, 2)
    # luoi ca cuon ben hong trai
    nx, ny = gx - h * 0.30, gy - h * 0.42
    st.el(nx - 34, ny - 44, nx + 34, ny + 44, (190, 235, 245, 120), OUTLINE, 3)
    for i in range(-2, 3):
        st.line([(nx + i * 14, ny - 40), (nx + i * 14, ny + 40)],
                (120, 190, 210, 200), 3)
        st.line([(nx - 30, ny + i * 17), (nx + 30, ny + i * 17)],
                (120, 190, 210, 200), 3)


def x_mark(st, cx, cy, s, t, glow=1.0, col=RED):
    pulse = 1.0 + 0.10 * math.sin(t * 5.2 + cx * 0.05) * glow
    s *= pulse
    if glow > 0:
        st.el(cx - s * 1.35, cy - s * 0.95, cx + s * 1.35, cy + s * 0.95,
              (255, 214, 64, int(70 * glow)), outline=None)
    for (dx, dy) in ((1, 0.72), (1, -0.72)):
        st.line([(cx - s * dx, cy - s * dy), (cx + s * dx, cy + s * dy)],
                (255, 255, 255, 255), max(5, int(s * 0.34)))
        st.line([(cx - s * dx, cy - s * dy), (cx + s * dx, cy + s * dy)],
                col, max(4, int(s * 0.24)))


def track(st, pts, t, reveal=1.0, x_at=(), x_size=30):
    """Vet banh tren cat: hai duong ranh + vach hoa lop, hien dan theo reveal."""
    n = max(2, int(len(pts) * clamp(reveal)))
    vis = pts[:n]
    for off in (-13, 13):
        st.line([(x, y + off * 0.55) for x, y in vis], SAND_D, 9)
    for i in range(0, n - 1, 2):
        x, y = vis[i]
        st.line([(x - 8, y - 9), (x + 8, y + 9)], (196, 158, 98, 255), 6)
    for (xx, yy) in x_at:
        x_mark(st, xx, yy, x_size, t)


def curve_pts(x0, y0, x1, y1, bow=60, n=25):
    return [(lerp(x0, x1, k / (n - 1)),
             lerp(y0, y1, k / (n - 1)) + math.sin(k / (n - 1) * math.pi) * bow)
            for k in range(n)]


def tread_tire(st, cx, cy, r, rot, t, paint_valve=0.0, flat=0.0):
    """Lop phong to: hoa van quay, van banh (cham son do), xep khi flat>0."""
    ry = r * (1.0 - 0.38 * flat)
    cy2 = cy + r * 0.38 * flat
    st.el(cx - r, cy2 - ry, cx + r, cy2 + ry, (36, 38, 46, 255), OUTLINE, 4)
    for i in range(14):  # hoa lop
        a = rot + i * 2 * math.pi / 14
        x0, y0 = cx + math.cos(a) * r * 0.80, cy2 + math.sin(a) * ry * 0.80
        x1, y1 = cx + math.cos(a + 0.22) * r * 0.97, cy2 + math.sin(a + 0.22) * ry * 0.97
        st.line([(x0, y0), (x1, y1)], (96, 102, 118, 255), 9)
    st.el(cx - r * 0.58, cy2 - ry * 0.58, cx + r * 0.58, cy2 + ry * 0.58,
          (240, 244, 248, 255), OUTLINE, 3)
    for i in range(5):
        a = rot + i * 2 * math.pi / 5
        st.line([(cx, cy2), (cx + math.cos(a) * r * 0.52,
                 cy2 + math.sin(a) * ry * 0.52)], (120, 130, 145, 255), 10)
    st.el(cx - r * 0.16, cy2 - r * 0.16, cx + r * 0.16, cy2 + r * 0.16,
          (255, 205, 66, 255), OUTLINE, 3)
    # van banh tren vanh
    va = rot + 0.9
    vx, vy = cx + math.cos(va) * r * 0.66, cy2 + math.sin(va) * ry * 0.66
    st.line([(cx + math.cos(va) * r * 0.52, cy2 + math.sin(va) * ry * 0.52),
             (vx, vy)], OUTLINE, 8)
    st.el(vx - 11, vy - 11, vx + 11, vy + 11,
          RED if paint_valve > 0.5 else (150, 160, 175, 255), OUTLINE, 3)
    if paint_valve > 0.5:
        st.sparkles(vx, vy, t, n=5, rad=44)
    return vx, vy


def map_print(st, cx, cy, w, t, reveal=1.0):
    """Ban do in tren cat am: duong cong dut net, dua, dau X, la ban."""
    h = w * 0.44
    st.rr(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 26,
          (238, 204, 146, 255), (196, 158, 98, 255), 4)
    pts = [(cx - w * 0.38 + w * 0.72 * k / 16,
            cy + h * 0.26 - math.sin(k / 16 * math.pi * 1.25) * h * 0.42)
           for k in range(17)]
    n = max(2, int(len(pts) * clamp(reveal)))
    for i in range(n - 1):
        if i % 2 == 0:
            st.line([pts[i], pts[i + 1]], (150, 104, 58, 255), 8)
    # dua mini tren ban do
    px, py = cx + w * 0.30, cy - h * 0.18
    st.line([(px, py + 34), (px + 12, py - 22)], (140, 96, 58, 255), 8)
    for a in (-2.7, -2.0, -1.35, -0.65, -0.05):
        st.line([(px + 12, py - 22),
                 (px + 12 + math.cos(a) * 40, py - 22 + math.sin(a) * 26)],
                (44, 168, 92, 255), 8)
    if reveal > 0.82:
        x_mark(st, cx + w * 0.36, cy + h * 0.08, 26, t)
    # la ban + vet banh goc ban do
    st.el(cx - w / 2 + 16, cy - h / 2 + 14, cx - w / 2 + 64, cy - h / 2 + 62,
          (255, 248, 230, 255), OUTLINE, 3)
    st.poly([(cx - w / 2 + 40, cy - h / 2 + 20), (cx - w / 2 + 48, cy - h / 2 + 40),
             (cx - w / 2 + 32, cy - h / 2 + 40)], RED, OUTLINE)
    if w > 210:
        st.text(cx - w * 0.28, cy + h * 0.32, "1 VÒNG BÁNH", 24,
                (150, 104, 58, 255))


def law_panel(st, cx, cy, t):
    st.rr(cx - 168, cy - 128, cx + 168, cy + 128, 28, (255, 248, 230, 255),
          OUTLINE, 4)
    st.text(cx, cy - 96, "LUẬT ĐẢO CÁT", 34, (196, 44, 44, 255))
    tread_tire(st, cx - 82, cy + 8, 58, t * 1.4, t, paint_valve=1.0)
    # mui ten vong tron = 1 vong
    st.arc(cx - 150, cy - 62, cx - 14, cy + 74, 300, 130, TEAL, 8)
    st.poly([(cx - 30, cy - 58), (cx - 2, cy - 44), (cx - 36, cy - 30)],
            TEAL, OUTLINE)
    st.text(cx + 6, cy + 2, "=", 52, OUTLINE)
    map_print(st, cx + 96, cy + 12, 128, t, reveal=1.0)
    st.text(cx, cy + 102, "QUAY ĐÚNG 1 VÒNG = BẢN ĐỒ ĐỦ", 21,
            (24, 28, 40, 255))


def chest(st, cx, base, t, open_k=0.0, s=1.0, glow=0.0, bury=0.0):
    """Ruong go: than + nap mo, dai vang, khoa. bury: chim duoi cat 0..1."""
    w, h = 250 * s, 150 * s
    base = base + bury * h * 0.55
    if glow > 0:
        st.el(cx - w * 0.75, base - h * 1.7, cx + w * 0.75, base + 16,
              (255, 214, 64, int(66 * glow)), outline=None)
    if open_k > 0.05:  # nap mo ra sau + long ruong
        lid_y = base - h - open_k * 96 * s
        st.rr(cx - w / 2, lid_y, cx + w / 2, lid_y + 62 * s, 26 * s,
              (150, 98, 56, 255), OUTLINE, 4)
        st.rr(cx - w / 2, base - h, cx + w / 2, base - h + 34 * s, 12 * s,
              (84, 54, 32, 255), OUTLINE, 3)
    st.rr(cx - w / 2, base - h, cx + w / 2, base, 18 * s,
          (170, 112, 62, 255), OUTLINE, 4)
    for i in range(3):  # van go
        y = base - h + (i + 1) * h / 4
        st.line([(cx - w / 2 + 10, y), (cx + w / 2 - 10, y)],
                (140, 90, 48, 255), 5)
    if open_k <= 0.05:  # nap dong cong
        st.d.pieslice([D(cx - w / 2), D(base - h - 58 * s), D(cx + w / 2),
                       D(base - h + 58 * s)], start=180, end=360,
                      fill=(186, 126, 70, 255), outline=OUTLINE,
                      width=max(1, int(4 * S)))
    for dx in (-w * 0.36, 0, w * 0.36):  # dai vang
        st.rr(cx + dx - 13 * s, base - h - (30 * s if open_k <= 0.05 else 0),
              cx + dx + 13 * s, base, 8 * s, (255, 198, 26, 255), OUTLINE, 3)
    st.rr(cx - 26 * s, base - h - 6 * s, cx + 26 * s, base - h + 52 * s,
          12 * s, (255, 214, 64, 255), OUTLINE, 3)
    st.el(cx - 11 * s, base - h + 12 * s, cx + 11 * s, base - h + 34 * s,
          OUTLINE, outline=None)
    if bury > 0.02:  # cat lap truoc ruong
        st.el(cx - w * 0.62, base - 34 * s, cx + w * 0.62, base + 30 * s,
              (244, 214, 152, 255), outline=None)
        st.arc(cx - w * 0.62, base - 34 * s, cx + w * 0.62, base + 30 * s,
               180, 360, SAND_D, 6)


def pump(st, cx, base, t, stroke=0.0, s=1.0):
    """Bom xe dung: than, tay bom nhap len xuong theo stroke 0..1, ong hoi."""
    h = 190 * s
    hy = base - h - stroke * 54 * s
    st.rr(cx - 52 * s, base - 16 * s, cx + 52 * s, base, 10 * s,
          (90, 96, 112, 255), OUTLINE, 3)
    st.rr(cx - 24 * s, base - h, cx + 24 * s, base - 12 * s, 14 * s,
          (232, 64, 64, 255), OUTLINE, 4)
    st.rr(cx - 24 * s, base - h, cx - 6 * s, base - 12 * s, 10 * s,
          (255, 120, 110, 255), outline=None)
    st.line([(cx, base - h), (cx, hy + 14 * s)], (205, 216, 228, 255), 12)
    st.rr(cx - 58 * s, hy, cx + 58 * s, hy + 26 * s, 13 * s,
          (52, 58, 74, 255), OUTLINE, 3)
    # dong ho ap suat
    st.el(cx - 30 * s, base - h - 52 * s, cx + 30 * s, base - h + 8 * s,
          (255, 248, 230, 255), OUTLINE, 3)
    ang = lerp(-2.4, -0.7, stroke)
    st.line([(cx, base - h - 22 * s),
             (cx + math.cos(ang) * 22 * s, base - h - 22 * s + math.sin(ang) * 22 * s)],
            RED, 6)
    return cx + 24 * s, base - 30 * s  # dau ong hoi


def hose(st, x0, y0, x1, y1, t):
    mx, my = (x0 + x1) / 2, max(y0, y1) + 44 + math.sin(t * 7) * 5
    pts = []
    for k in range(13):
        u = k / 12
        x = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * mx + u ** 2 * x1
        y = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * my + u ** 2 * y1
        pts.append((x, y))
    st.line(pts, (52, 58, 74, 255), 10)
    st.line(pts, (120, 130, 145, 255), 4)


def shovel(st, x, y, ang, t):
    dx, dy = math.sin(ang), math.cos(ang)
    hx, hy = x - dx * 150, y - dy * 150
    st.line([(hx, hy), (x, y)], (170, 116, 76, 255), 15)
    st.rr(hx - 30, hy - 34, hx + 30, hy - 6, 12, (232, 64, 64, 255), OUTLINE, 3)
    px, py = -dy, dx
    st.poly([(x + px * 34, y + py * 34), (x - px * 34, y - py * 34),
             (x + dx * 62, y + dy * 62)], (150, 190, 220, 255), OUTLINE)


def sand_puffs(st, cx, cy, t, n=7, spread=90):
    for i in range(n):
        k = (t * 1.7 + i / n) % 1.0
        x = cx + (i - (n - 1) / 2) * spread / max(1, n - 1) + math.sin(i * 7) * 14
        y = cy - math.sin(k * math.pi) * (46 + (i % 3) * 18)
        r = 9 + 13 * k
        st.el(x - r, y - r * 0.7, x + r, y + r * 0.7,
              (244, 214, 152, int(225 * (1 - k))), outline=None)


def note_paper(st, cx, cy, t, lines, w=300, tilt=0.0):
    h = 64 + len(lines) * 46
    sway = math.sin(t * 2.6) * 4
    st.rr(cx - w / 2 + sway, cy - h / 2, cx + w / 2 + sway, cy + h / 2, 14,
          (255, 248, 230, 255), OUTLINE, 4)
    st.el(cx + sway - 12, cy - h / 2 + 8, cx + sway + 12, cy - h / 2 + 32,
          RED, OUTLINE, 2)
    for i, ln in enumerate(lines):
        col = (196, 44, 44, 255) if i == 0 else (24, 28, 40, 255)
        size = 36 if i == 0 else 30
        while size > 18 and st.text_w(ln, size) > w - 28:
            size -= 2
        st.text(cx + sway, cy - h / 2 + 62 + i * 46, ln, size, col)


def scooter_flat(st, cx, base, length, t, flat=1.0):
    """Xe tay ga lop truoc xep: ve xe thuong roi de lop xep + vanh cham cat."""
    st.scooter(cx, base, length, t=t)
    fx = cx + length * 0.346
    r = length * 0.155
    if flat > 0.03:
        ry = r * (1.0 - 0.52 * flat)
        cy = base - ry
        st.el(fx - r * 1.08, cy - ry, fx + r * 1.08, cy + ry,
              (36, 38, 46, 255), OUTLINE, 4)
        st.el(fx - r * 0.60, cy - ry * 0.72, fx + r * 0.60, cy + ry * 0.72,
              (240, 244, 248, 255), OUTLINE, 3)
        st.el(fx - 13, cy - 13, fx + 13, cy + 13, (255, 205, 66, 255),
              OUTLINE, 3)
        # nep lop xep hai ben + vet cat
        for sgn in (-1, 1):
            st.arc(fx + sgn * r * 0.55 - 26, base - 30, fx + sgn * r * 0.55 + 26,
                   base + 8, 180, 360, (96, 102, 118, 255), 6)
    return fx, base - r


# ---------------------------------------------------------------- canh
CAM = {i: ((360, 700, 1.02), (360 + (10 if i % 2 else -10), 694, 1.07))
       for i in range(1, 19)}
CAM[1] = ((360, 690, 1.10), (364, 684, 1.18))
CAM[9] = ((360, 720, 1.04), (360, 716, 1.16))
CAM[12] = ((360, 730, 1.06), (356, 724, 1.14))
CAM[18] = ((360, 700, 1.06), (360, 694, 1.02))


def cam_at(t, sc):
    (x0, y0, z0), (x1, y1, z1) = CAM[sc["scene"]]
    kk = ease(clamp((t - sc["start"]) / (sc["end"] - sc["start"])), "io")
    z = lerp(z0, z1, kk)
    cx, cy = lerp(x0, x1, kk), lerp(y0, y1, kk)
    if sc["scene"] in (3, 8):  # may rung theo xe lan / chay
        cx += math.sin(t * 19) * 3
        cy += math.cos(t * 23) * 2
    return (cx, cy, 1 + (z - 1) * 0.34)


def draw_frame(t, overlay=True):
    sc = scene_at(t)
    sn = sc["scene"]
    lt = t - sc["start"]
    variant = "island" if sn <= 6 else "wet" if sn <= 12 else "gold"
    st = Stage(_bg(variant))
    st.clouds(t)
    waves(st, t)
    gulls(st, t, n=3)
    boat(st, 560 if variant == "island" else 150, 636, t, s=0.9)
    gy = 1064
    bob = math.sin(t * 4.2) * 6
    laugh_sq = lambda ph=0.0: 1.0 - 0.035 * abs(math.sin(t * 6.2 + ph))
    defer = []

    def badge(*a, **k):
        defer.append(("badge", a, k))

    if sn == 1:  # hook 3s: vet banh hien dau X do phat sang
        k = seg(lt, 0.25, 1.6)
        palm(st, 92, gy + 8, 320, t, lean=1)
        track(st, curve_pts(300, 1096, 512, 1006, bow=44), t,
              reveal=k, x_at=[(528, 1002)] if k > 0.55 else (), x_size=42)
        st.scooter(430, gy + 6, 360, t=t)
        st.tu(196, gy + bob, 448, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        crab(st, 622, 1118, t, startle=k)
        if k > 0.55:
            st.sparkles(528, 1002, t, n=9, rad=88)
        badge(360, 252, "VỆT BÁNH HIỆN DẤU X?!", 46, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 2:  # Na giai thich luat + bang so do
        law_panel(st, 482, 428, t)
        st.scooter(588, gy + 10, 280, t=t)
        track(st, curve_pts(430, 1106, 612, 1036, bow=30), t,
              x_at=[(624, 1032)], x_size=28)
        st.person("na", 124, gy, 390, expr="cuoi", pose="point_up",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(308, gy, 404, expr="ngac", pose="wide",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "MỘT VÒNG BÁNH = MỘT BẢN ĐỒ!", 44, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 3:  # Tu lan xe lien tuc, dau X xuat hien khap noi
        k = (lt % 3.4) / 3.4
        bx = lerp(196, 540, ease(k, "io"))
        base = gy + 10 + abs(math.sin(t * 9)) * 6
        xs = [(150 + i * 96, 1072 - (i % 2) * 56) for i in range(6)
              if lt > 0.7 + i * 1.35]
        track(st, curve_pts(96, 1112, 648, 1046, bow=52), t,
              reveal=clamp(lt / 8.6), x_at=xs, x_size=30)
        sand_puffs(st, bx - 150, base - 4, t, n=6, spread=110)
        st.scooter(bx, base, 350, t=t * 2.6)
        st.tu(bx - 196, gy + abs(math.sin(t * 7)) * 8, 416, expr="cuoi",
              pose="push", blink=blink_at(t), look=1.0,
              leg=math.sin(t * 7) * 0.7, t=t)
        badge(360, 252, "LĂN THÊM VÀI VÒNG NỮA!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 4:  # bai cat day dau X chong cheo, ca nhom ngo ngac
        for i in range(26):
            x = 52 + (i * 173) % 620
            y = 900 + (i * 61) % 176
            x_mark(st, x, y, 22 + (i % 3) * 7, t + i, glow=0.6)
        st.person("bap", 118, gy, 384, expr="ngac", pose="wide",
                  blink=blink_at(t, 0.15), look=0.9)
        st.tu(352, gy + bob, 404, expr="ngac", pose="scratch",
              blink=blink_at(t), look=-0.8, t=t)
        fisher(st, 600, gy, 384, "tit", "hold", t, look=-0.9,
               squash=laugh_sq(2))
        badge(360, 252, "HÀNG TRĂM DẤU X RỒI?!", 46, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 5:  # bac chi bai dau X cua doan truoc, gio thoi cat mo dan
        k = seg(lt, 1.0, 8.4)
        for i in range(18):
            x = 60 + (i * 197) % 600
            y = 906 + (i * 59) % 150
            x_mark(st, x, y, 21 + (i % 3) * 7, t + i,
                   glow=0.5 * (1 - k), col=(214, 120, 110, 255))
        st.wind_lines(t, n=5, y0=880)
        sand_puffs(st, 360, 1046, t, n=9, spread=560)
        fisher(st, 190, gy, 408, "cuoi", "point", t, look=1.0)
        st.tu(448, gy, 404, expr="lo", pose="wide",
              blink=blink_at(t), look=-1.0, t=t)
        st.scooter(644, gy + 12, 216, t=t)
        badge(360, 252, "LĂN QUÁ ĐÀ — BẢN ĐỒ RỐI TUNG!", 44,
              (64, 130, 220, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 6:  # Na cham son van, chon bai cat am phang
        k = seg(lt, 1.2, 3.4)
        palm(st, 668, gy + 8, 330, t, lean=-1)
        # lop phong to ben phai, van duoc cham son do
        vx, vy = tread_tire(st, 528, 806, 128, 0.55, t, paint_valve=k)
        # co son cham vao van
        bx2 = lerp(430, vx - 26, ease(seg(lt, 0.4, 1.6), "io"))
        by2 = lerp(700, vy - 30, ease(seg(lt, 0.4, 1.6), "io"))
        st.line([(bx2 - 52, by2 - 62), (bx2, by2)], (170, 116, 76, 255), 13)
        st.poly([(bx2 - 14, by2 - 18), (bx2 + 16, by2 + 4), (bx2 - 4, by2 + 22)],
                RED, OUTLINE)
        st.person("na", 132, gy, 390, expr="cuoi", pose="point",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(312, gy, 404, expr="cuoi", pose="grip",
              blink=blink_at(t), look=0.9, t=t)
        st.rr(96, 1084, 624, 1120, 18, TEAL, OUTLINE, 3)
        st.text(360, 1103, "BÃI CÁT ẨM PHẲNG — IN RIÊNG MỘT VÒNG", 24,
                (255, 255, 255, 255))
        badge(360, 252, "CHẤM SƠN VAN BÁNH!", 46, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 7:  # lan dung mot vong, ban do hoan chinh hien ro
        k = seg(lt, 0.8, 7.4)
        palm(st, 664, gy + 8, 340, t, lean=-1)
        bx = lerp(238, 508, ease(k, "io"))
        base = gy - 84
        st.scooter(bx, base, 330, t=t * 2.2)
        # van do quay dung mot vong quanh banh truoc + cung tien do
        fx, fy = bx + 330 * 0.346, base - 330 * 0.155
        r = 330 * 0.155
        va = -math.pi / 2 + k * 2 * math.pi
        st.arc(fx - r - 14, fy - r - 14, fx + r + 14, fy + r + 14,
               -90, -90 + k * 360, TEAL, 9)
        st.el(fx + math.cos(va) * r - 13, fy + math.sin(va) * r - 13,
              fx + math.cos(va) * r + 13, fy + math.sin(va) * r + 13,
              RED, OUTLINE, 3)
        st.text(fx - 66, fy - r - 46, "ĐÚNG 1 VÒNG", 30, (13, 120, 110, 255),
                stroke=3)
        st.tu(140, gy, 412, expr="cuoi", pose="cheer",
              blink=blink_at(t), look=1.0, squash=laugh_sq(), t=t)
        map_print(st, 404, 1054, 396, t, reveal=seg(lt, 3.4, 8.2))
        if k > 0.9:
            st.sparkles(404, 1054, t, n=10, rad=180)
        badge(360, 252, "BẢN ĐỒ HIỆN RÕ RỒI NÀY!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 8:  # chay toi cay dua nghieng, Bap dao cat hang hai
        palm(st, 620, gy + 8, 390, t, lean=-1)
        dig = abs(math.sin(t * 5.4))
        sand_puffs(st, 566, gy - 6, t, n=8, spread=140)
        shovel(st, 558, gy - 26 - dig * 34, 0.62 - dig * 0.30, t)
        st.person("bap", 438, gy, 396, expr="cuoi", pose="push",
                  blink=blink_at(t, 0.15), look=1.0,
                  leg=math.sin(t * 5.4) * 0.4, squash=1.0 - dig * 0.04)
        run = abs(math.sin(t * 7.5)) * 10
        st.tu(222, gy - run, 408, expr="cuoi", pose="run",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 7.5) * 0.8, t=t)
        st.person("na", 78, gy - abs(math.cos(t * 7.5)) * 10, 372,
                  expr="cuoi", pose="run", blink=blink_at(t, 0.2), look=1.0,
                  leg=math.cos(t * 7.5) * 0.8)
        x_mark(st, 584, 1104, 34, t)
        badge(360, 252, "DẤU X CẠNH CÂY DỪA NGHIÊNG!", 44, RED,
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 9:  # xeng cham vat cung, ruong hien dan duoi cat
        k = seg(lt, 1.4, 7.8)
        palm(st, 660, gy + 8, 350, t, lean=-1)
        tap = abs(math.sin(t * 4.6))
        chest(st, 492, gy + 16, t, open_k=0.0, s=1.0,
              glow=0.4 + 0.4 * math.sin(t * 4), bury=1.0 - k)
        sand_puffs(st, 492, gy + 8, t, n=7, spread=200)
        shovel(st, 424, gy - 96 - tap * 26, 0.55 - tap * 0.22, t)
        st.sound_waves(492, gy - 140, t, col=(255, 198, 26), n=3, big=0.8)
        st.person("na", 126, gy, 390, expr="lo", pose="stop",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(296, gy, 404, expr="ngac", pose="cover_mouth",
              blink=blink_at(t), look=0.9, t=t)
        badge(360, 252, "ĐÀO NHẸ THÔI… CÓ RƯƠNG!", 46, (150, 110, 230, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 10:  # mo ruong: khong vang, chi bom + giay nhan
        k = seg(lt, 0.8, 3.2)
        palm(st, 84, gy + 8, 330, t, lean=1)
        chest(st, 478, gy + 26, t, open_k=k, s=1.08, glow=k)
        if k > 0.45:  # bom + giay nhan nhô len trong ruong
            rise = seg(lt, 2.6, 5.2)
            pump(st, 368, gy - 88 - rise * 30, t, stroke=0.4, s=0.72)
            note_paper(st, 574, gy - 252 - rise * 26, t,
                       ["GIẤY NHẮN", "đọc đi nào!"], w=204)
            st.sparkles(478, gy - 220, t, n=9, rad=170)
        st.tu(176, gy + bob, 440, expr="ngac", pose="point",
              blink=blink_at(t), look=1.0, t=t)
        for i, qx in enumerate((300, 356)):
            st.text(qx, 560 + math.sin(t * 4 + i * 2) * 12, "?", 64,
                    (232, 64, 64, 255), stroke=4)
        badge(360, 252, "KHO BÁU… KHÔNG CÓ VÀNG?!", 46, RED,
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 11:  # doc giay nhan: lop non day, lop xe xep lep
        palm(st, 676, gy + 8, 320, t, lean=-1)
        note_paper(st, 336, 498, t, ["LỐP NON ĐẤY!", "bơm lên nhé cháu"], w=308)
        st.tu(148, gy, 400, expr="ngac", pose="hold",
              blink=blink_at(t), look=0.7, t=t)
        scooter_flat(st, 602, gy + 12, 252, t, flat=seg(lt, 2.2, 5.4))
        fisher(st, 386, gy, 392, "tit", "point", t, look=1.0,
               squash=laugh_sq(1))
        badge(360, 252, "GIẤY NHẮN: LỐP NON ĐẤY!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 12:  # can lop xep, vanh cham cat, xe tren mu keu bip yeu
        palm(st, 88, gy + 8, 320, t, lean=1)
        fx, fy = scooter_flat(st, 452, gy + 16, 400, t, flat=1.0)
        st.arc(fx - 96, gy - 6, fx + 96, gy + 40, 180, 360, SAND_D, 8)
        st.text(fx - 52, fy - 112, "VÀNH CHẠM CÁT!", 32, (196, 44, 44, 255),
                stroke=3)
        st.tu(172, gy, 432, expr="lo", pose="scratch",
              blink=blink_at(t), look=1.0, t=t)
        st.sound_waves(172, gy - 432 - 118, t, col=(232, 130, 30), n=2,
                       big=0.55)
        st.person("bap", 614, gy, 372, expr="tit", pose="point_l", blink=0,
                  look=-1.0, squash=laugh_sq(3))
        badge(360, 252, "KHO BÁU LÀ CÁI BƠM!", 46, (13, 148, 138, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 13:  # bom lop cang tron, hoa lop ro net, ban do in sac
        k = seg(lt, 1.2, 8.0)
        stroke = 0.5 + 0.5 * math.sin(t * 5.6)
        palm(st, 676, gy + 8, 330, t, lean=-1)
        fx, fy = scooter_flat(st, 500, gy - 72, 336, t, flat=1.0 - k)
        hx, hy = pump(st, 282, gy + 6, t, stroke=stroke, s=1.0)
        hose(st, hx, hy, fx - 30, fy + 26, t)
        if k < 0.92:  # hoi xi ra moi nhip bom
            st.sparkles(fx - 30, fy + 26, t, n=5, rad=46,
                        col=(190, 235, 245, 255))
        st.tu(138, gy, 412, expr="cuoi", pose="push",
              blink=blink_at(t), look=1.0, squash=1.0 - stroke * 0.035, t=t)
        st.person("na", 622, gy, 372, expr="cuoi", pose="cheer",
                  blink=blink_at(t, 0.2), look=-1.0, squash=laugh_sq(2))
        map_print(st, 372, 1062, 352, t, reveal=seg(lt, 4.6, 9.0))
        badge(360, 252, "BƠM CĂNG — HOA LỐP RÕ NÉT!", 44, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    elif sn == 14:  # chay thu mot vong, dau X gon gang, doan reo ho
        k = (lt % 4.6) / 4.6
        bx = 360 + math.sin(k * 2 * math.pi) * 196
        base = gy + 6 + abs(math.sin(t * 9)) * 7
        track(st, curve_pts(120, 1116, 600, 1096, bow=40), t,
              x_at=[(360, 1120)], x_size=36)
        sand_puffs(st, bx - 150, base - 4, t, n=5, spread=100)
        st.scooter(bx, base, 350, t=t * 2.6)
        st.tu(bx - 42, base - 112, 396, expr="tit", pose="grip", blink=0,
              look=1.0, leg=math.sin(t * 7) * 0.5, squash=laugh_sq(), t=t)
        st.person("na", 86, gy, 364, expr="tit", pose="cheer", blink=0,
                  look=1.0, squash=laugh_sq(2))
        st.person("bap", 642, gy, 364, expr="tit", pose="cheer", blink=0,
                  look=-1.0, squash=laugh_sq(4))
        st.sparkles(360, 1120, t, n=8, rad=80)
        badge(360, 252, "XE CHẠY NHẸ HẲN RỒI!", 46, (64, 190, 120, 255),
              pop=abs(math.sin(t * 4.0)) * 0.8)
    elif sn == 15:  # bac vay tay, ruong chon lai, doan ra ben
        k = seg(lt, 1.0, 7.6)
        palm(st, 92, gy + 8, 330, t, lean=1)
        chest(st, 612, gy + 18, t, open_k=0.0, s=0.9, bury=0.3 + 0.5 * k)
        x_mark(st, 612, 1116, 30, t, glow=0.7)
        fisher(st, 150, gy, 408, "cuoi", "wave_a" if int(t * 2.2) % 2 else "wave_b",
               t, look=1.0)
        bx = lerp(340, 420, ease(k, "io"))
        st.scooter(bx + 92, gy + 12, 288, t=t * 1.6)
        st.tu(bx - 70, gy, 404, expr="cuoi", pose="push",
              blink=blink_at(t), look=1.0, leg=math.sin(t * 6) * 0.5, t=t)
        badge(360, 252, "KHO BÁU LÀ XE AN TOÀN VỀ NHÀ!", 42,
              (13, 148, 138, 255), pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 16:  # Na dat bom + giay vao ruong, chon lai dung dau X
        k = seg(lt, 2.0, 7.4)
        palm(st, 668, gy + 8, 340, t, lean=-1)
        chest(st, 486, gy + 26, t, open_k=1.0 - seg(lt, 5.6, 7.6), s=1.02,
              bury=seg(lt, 6.4, 8.8) * 0.8)
        if lt < 5.8:
            drop = seg(lt, 1.2, 4.6)
            pump(st, lerp(330, 428, ease(drop, "io")),
                 lerp(gy - 150, gy - 72, ease(drop, "io")), t,
                 stroke=0.3, s=0.66)
            note_paper(st, lerp(330, 542, ease(drop, "io")),
                       lerp(640, gy - 244, ease(drop, "io")), t,
                       ["LỐP NON ĐẤY!"], w=196)
        st.person("na", 232, gy, 388, expr="cuoi", pose="give",
                  blink=blink_at(t, 0.2), look=1.0)
        st.tu(84, gy, 376, expr="cuoi", pose="hold",
              blink=blink_at(t), look=1.0, t=t)
        shovel(st, 642, gy - 30, 0.5, t)
        if k > 0.75:
            x_mark(st, 486, 1118, 32, t)
        badge(360, 252, "ĐỂ LẠI CHO NGƯỜI SAU NHÉ!", 46, (150, 110, 230, 255),
              pop=abs(math.sin(t * 3.6)) * 0.7)
    elif sn == 17:  # Bap nhet them giay + banh, ca nhom cuoi, xe no may
        palm(st, 88, gy + 8, 330, t, lean=1)
        chest(st, 512, gy + 26, t, open_k=1.0 - seg(lt, 5.8, 7.8), s=1.0,
              bury=seg(lt, 6.6, 8.6) * 0.7)
        if lt < 6.0:
            drop = seg(lt, 1.0, 4.2)
            note_paper(st, lerp(356, 470, ease(drop, "io")),
                       lerp(624, gy - 216, ease(drop, "io")), t,
                       ["MANG BÁNH", "THEO NHÉ!"], w=216)
            # o banh mi nho
            cx2 = lerp(356, 548, ease(drop, "io"))
            cy2 = lerp(756, gy - 196, ease(drop, "io"))
            st.el(cx2 - 52, cy2 - 30, cx2 + 52, cy2 + 30,
                  (238, 186, 110, 255), OUTLINE, 3)
            for i in range(3):
                st.line([(cx2 - 28 + i * 28, cy2 - 18), (cx2 - 14 + i * 28,
                         cy2 + 6)], (196, 140, 72, 255), 7)
        st.person("bap", 268, gy, 412, expr="tit", pose="give", blink=0,
                  look=1.0, squash=laugh_sq(1))
        st.tu(128, gy, 416, expr="tit", pose="cover_mouth", blink=0,
              look=1.0, squash=laugh_sq(), t=t)
        st.scooter(640, gy + 14, 200, t=t * 2.0)
        sand_puffs(st, 566, gy + 2, t, n=5, spread=80)
        badge(360, 252, "NHỚ MANG BÁNH THEO!", 46, (232, 130, 30, 255),
              pop=abs(math.sin(t * 3.8)) * 0.8)
    else:  # 18 chot: chay doc bai, vet banh in dau X cuoi chao Dao Cat
        k = seg(lt, 0.4, 8.4)
        palm(st, 96, gy + 8, 340, t, lean=1)
        palm(st, 664, gy + 8, 300, t, lean=-1)
        track(st, curve_pts(70, 1126, 640, 1088, bow=46), t,
              reveal=k, x_at=[(356, 1130)] if k > 0.45 else (), x_size=44)
        bx = lerp(196, 520, ease(k, "io"))
        base = gy + 4 + abs(math.sin(t * 9)) * 7
        sand_puffs(st, bx - 160, base - 4, t, n=6, spread=110)
        st.speed_lines(bx - 120, base - 210, t, n=5)
        st.scooter(bx, base, 360, t=t * 2.8)
        st.tu(bx - 44, base - 114, 404, expr="tit", pose="grip", blink=0,
              look=1.0, leg=math.sin(t * 7) * 0.5, squash=laugh_sq(), t=t)
        fisher(st, 118, gy - 130, 300, "tit",
               "wave_a" if int(t * 2.2) % 2 else "wave_b", t, look=1.0,
               squash=laugh_sq(2))
        crab(st, 626, 1124, t, startle=0.7)
        if k > 0.45:
            st.sparkles(356, 1130, t, n=10, rad=96)
        badge(360, 252, "LỐP CĂNG — KHO BÁU ĐÃ TÌM THẤY!", 42, RED,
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
    txt = "XE25 • BẢN ĐỒ KHO BÁU TRÊN LỐP"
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
    rng = np.random.default_rng(25)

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

    def waves_amb(t0, dur=10.0, gain=0.10):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(90) / 90,
                          mode="same") * 9.5
        tt = np.arange(length) / SR
        swell = 0.45 + 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * tt)) ** 2
        add(sig * swell * env(length, 0.5) * gain, t0)

    def gull(t0, gain=0.09, pan=0.3):
        for i in range(2):
            add(tone(2100, 1350, 0.34, gain, "sine", decay=0.24),
                t0 + i * 0.42, pan=pan)

    def shimmer(t0, dur=5.0, gain=0.055):
        i = 0
        while i * 0.42 < dur:
            f = (1568, 2093, 2637, 1760)[i % 4]
            add(tone(f, f, 0.4, gain, "sine", decay=0.2), t0 + i * 0.42,
                pan=-0.3 if i % 2 else 0.3)
            i += 1

    def sand_roll(t0, dur=6.0, gain=0.10):
        """Banh lan tren cat: nhieu loc thap dap theo vong banh."""
        i = 0
        while i * 0.46 < dur:
            add(noise(0.34, gain * (0.7 + 0.3 * abs(math.sin(i * 2.1))),
                      lp=26, decay=0.22), t0 + i * 0.46,
                pan=-0.25 + 0.5 * (i * 0.46 / dur))
            i += 1

    def dig(t0, dur=6.0, gain=0.13):
        i = 0
        while i * 0.58 < dur:
            add(noise(0.22, gain, lp=18, decay=0.13), t0 + i * 0.58, pan=0.25)
            add(tone(150, 82, 0.2, gain * 0.8, "sine", decay=0.12),
                t0 + i * 0.58, pan=0.25)
            i += 1

    def thud(t0, gain=0.16):
        add(tone(132, 64, 0.34, gain, "sine", decay=0.2), t0)
        add(noise(0.16, gain * 0.6, lp=10, decay=0.09), t0)

    def creak(t0, dur=0.9, gain=0.10):
        length = int(dur * SR)
        f = 160 + 90 * np.sin(2 * np.pi * 3.1 * np.arange(length) / SR)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.5 * np.sin(2.7 * ph)) * env(length, 0.08, dur * 0.6)
        add(sig * gain, t0)

    def paper(t0, gain=0.10):
        for i in range(3):
            add(noise(0.28, gain, lp=3, decay=0.16), t0 + i * 0.34,
                pan=-0.2 + i * 0.2)

    def pump_hiss(t0, dur=6.8, gain=0.12):
        i = 0
        while i * 0.56 < dur:
            add(noise(0.3, gain * (0.75 + 0.25 * math.sin(i)), lp=7,
                      decay=0.18), t0 + i * 0.56, pan=0.15)
            add(tone(240, 170, 0.16, gain * 0.45, "sine", decay=0.1),
                t0 + i * 0.56, pan=0.15)
            i += 1

    def engine(t0, dur=8.6, gain=0.13):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 82 + 26 * np.sin(2 * np.pi * 0.5 * tt) + 30 * np.minimum(1, tt / 2)
        ph = 2 * np.pi * np.cumsum(f) / SR
        am = 0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt)
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * am
        add(sig * env(length, 0.25) * gain, t0)

    def whoosh(t0, dur=2.2, gain=0.15, up=True):
        length = int(dur * SR)
        sig = np.convolve(rng.standard_normal(length), np.ones(50) / 50,
                          mode="same") * 7.1
        f = np.linspace(320, 1250, length) if up else np.linspace(1100, 340, length)
        whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.18
        tt = np.arange(length) / SR
        swell = np.sin(np.pi * np.minimum(1, tt / dur)) ** 1.5
        add((sig + whistle) * swell * gain, t0)

    def horn_weak(t0, gain=0.09):
        # coi xe tren mu keu bip yeu ot (kich ban canh 12) - SFX, khong phai thoai
        for i, g in enumerate((1.0, 0.65)):
            add(tone(1180, 940, 0.22, gain * g, "square", decay=0.16),
                t0 + i * 0.34)

    def ting(t0, gain=0.12, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.11):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, "pluck", decay=0.20), t0 + i * gap)

    def pop(t0, gain=0.16):
        add(tone(320, 880, 0.16, gain, "sine", decay=0.1), t0)

    def boing(t0, gain=0.12):
        add(tone(520, 150, 0.55, gain, "sine", decay=0.34), t0)

    # nhac nen ke thua xe25: NHAC-025 mo man Dao Cat (loop crossfade)
    p = B._asset("assets/nhac/NHAC-025*xe25.wav")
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
    # SFX ke thua xe25: mo man / luat / rac roi / chot hai
    for pat, t0, g in (("assets/sfx/SFX-097*xe25.wav", 0.3, 0.9),
                       ("assets/sfx/SFX-098*xe25.wav", 3.3, 0.85),
                       ("assets/sfx/SFX-099*xe25.wav", 23.3, 0.9),
                       ("assets/sfx/SFX-100*xe25.wav", 160.3, 0.9)):
        p = B._asset(pat)
        if p:
            add(B._read_wav(p), t0, gain=g)

    # song bien nen suot tap
    tcur = 0.0
    while tcur < DUR:
        waves_amb(tcur, min(12.0, DUR - tcur), 0.085)
        tcur += 10.0

    # SFX synth theo hanh dong tung canh (moc: 0,3,13,23,33,43,53,63,73,83,
    # 93,103,113,123,133,142,151,160)
    sand_roll(0.2, 2.4, 0.09); pop(1.1, 0.15); shimmer(1.3, 1.6, 0.05)
    gull(2.0, 0.07)                                            # 1 dau X hien
    arp(4.0, [523, 659, 784], gain=0.10); ting(7.6, 0.10, 1760)
    shimmer(8.4, 3.4, 0.045)                                   # 2 luat
    sand_roll(13.4, 8.8, 0.11)
    for i in range(5):
        pop(14.6 + i * 1.55, 0.11)                             # 3 lan them vong
    boing(24.2, 0.11); boing(26.0, 0.10); boing(28.2, 0.09)
    gull(30.4, 0.08, pan=-0.3)                                 # 4 tram dau X
    whoosh(34.2, 4.6, 0.12); whoosh(40.2, 2.4, 0.09, up=False)  # 5 gio cat
    pop(44.6, 0.13); ting(46.2, 0.11, 2093); shimmer(47.0, 3.0, 0.05)
    sand_roll(49.4, 3.2, 0.07)                                 # 6 cham son van
    sand_roll(53.8, 6.8, 0.11); arp(60.6, [659, 784, 988, 1319], gap=0.12,
                                      gain=0.11)
    shimmer(61.2, 1.8, 0.05)                                   # 7 dung mot vong
    dig(64.2, 7.6, 0.12); gull(70.6, 0.07)                     # 8 dao o dua
    dig(73.8, 5.6, 0.10); thud(76.4, 0.17); thud(79.2, 0.15)
    ting(80.4, 0.11, 1568)                                     # 9 xeng cham ruong
    creak(84.0, 1.6, 0.10); pop(85.8, 0.15); paper(87.4, 0.09)
    boing(90.2, 0.10)                                          # 10 mo ruong
    paper(94.2, 0.11); boing(97.6, 0.12); sand_roll(99.6, 2.6, 0.07)
    # 11 giay nhan lop non
    horn_weak(105.2, 0.09); boing(108.4, 0.11); horn_weak(110.6, 0.07)
    # 12 lop xep, coi yeu
    pump_hiss(113.8, 7.6, 0.12); arp(121.0, [523, 659, 784, 1047],
                                      gap=0.11, gain=0.11)
    shimmer(121.8, 1.2, 0.05)                                  # 13 bom cang
    engine(123.6, 8.6, 0.12); sand_roll(124.2, 7.6, 0.08)
    arp(130.6, [784, 988, 1175], gain=0.10)                    # 14 chay thu
    sand_roll(133.8, 5.4, 0.08); dig(137.6, 3.4, 0.08)
    gull(140.4, 0.07, pan=-0.3)                                # 15 chon lai, ra ben
    paper(143.4, 0.09); thud(147.6, 0.14); dig(148.4, 2.6, 0.09)
    ting(150.4, 0.10, 1760)                                    # 16 de lai nguoi sau
    paper(152.4, 0.09); pop(155.6, 0.13); engine(157.2, 3.4, 0.10)
    # 17 them banh, no may
    engine(160.6, 7.8, 0.12); sand_roll(161.2, 6.8, 0.09)
    shimmer(163.4, 4.6, 0.055)
    arp(165.6, [1047, 1319, 1568, 2093], gap=0.12, gain=0.10)
    pop(168.0, 0.14)                                           # 18 dau X cuoi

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
    st = Stage(_bg("island"))
    st.clouds(1.6)
    waves(st, 1.6)
    gulls(st, 1.6, n=2)
    palm(st, 664, 1072, 360, 1.6, lean=-1)
    track(st, curve_pts(120, 1116, 446, 1096, bow=40), 1.6,
          x_at=[(472, 1094)], x_size=48)
    chest(st, 614, 1086, 1.6, open_k=0.85, s=0.88, glow=0.8)
    pump(st, 548, 972, 1.6, stroke=0.4, s=0.62)
    st.scooter(500, 1072, 300, t=1.6)
    st.tu(196, 1064, 492, expr="ngac", pose="point", blink=0, look=1.0, t=1.6)
    st.person("na", 368, 1064, 372, expr="ngac", pose="point_up", blink=0,
              look=0.9)
    st.sparkles(472, 1094, 1.6, n=10, rad=100)
    crab(st, 96, 1126, 1.6, startle=0.8)
    img = st.img.convert("RGB").resize((1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 36, 1044, 448], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    for i, (txt, col) in enumerate((("BẢN ĐỒ KHO BÁU", (255, 214, 64)),
                                    ("TRÊN LỐP XE!", (255, 255, 255)),
                                    ("1 VÒNG BÁNH = 1 BẢN ĐỒ?!", (140, 220, 255)))):
        size = 118 if i < 2 else 62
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
    d.text((66, 458), "XE25", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 50)
    txt = "DẤU X TRÊN CÁT — KHO BÁU LÀ CÁI BƠM?!"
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
    src = os.path.join(ROOT, "seo", "XE25.json")
    seo = json.load(open(src, encoding="utf-8")) if os.path.exists(src) else {}
    seo["episode"] = "XE25"
    seo["language"] = "vi"
    seo["duration_sec"] = int(DUR)
    seo["chapters"] = [{"time": f"{int(sc['start'] // 60)}:{int(sc['start'] % 60):02d}",
                        "label": f"Cảnh {sc['scene']}: {sc['speaker']}"}
                       for sc in SCENES]
    seo["files"] = {"mp4": "XE25.mp4", "srt": "XE25.srt",
                    "thumbnail": "XE25.jpg", "seo_json": "XE25-seo.json",
                    "qa": "QA.md", "contact_sheet": "QA-contact8.jpg",
                    "script_json": "kich-ban/XE25.json",
                    "engine": "engine/render_xe25.py"}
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
             118, 128, 138, 146.5, 156, 165]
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
