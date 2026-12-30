"""Render tron tap XE12 "Duong tat dai nhat the gioi" (165s, 20 canh, kich-ban/XE12.json).

Ve 540x960 @15fps khung duy nhat, scale 1080x1920 @30fps khi ghep (nhu XE01).
Tu/Na/Bap/Bac dan duong/Vet, nga ba deo, bien duong tat keo dai, bien km nhay so,
duong moc them khuc moi cau hoi "Sap toi chua?", bo dam trong gio xe, vet hoc
"Toi roi!" lam duong co lai. Camera zoom/pan that, phu de dot + SRT.
Am thanh: nhac + SFX synth (numpy). GIONG THOAI: HOLD cho TTS tieng Viet
(khong dung beep/formant gia thoai; chi nhac/SFX/tieng vet keu that chat chim).
CLI: stills <out> [times] | segment <t0> <t1> <out.mp4> | audio <out.wav>
     thumb <out.jpg> | srt <out.srt>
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
from tu import draw_tu, draw_cap, draw_scooter, paste_rotated, OUTLINE
import chars
from chars import draw_person
from render_xe01 import clamp, lerp, ease, seg, track, arc_pos

# Bac dan duong: toc bac hai ben (kieu grey cua chars), ao nau, khong tap de/ria
chars.DESIGNS["bac"] = dict(top=(146, 102, 62, 255), top_sh=(118, 80, 46, 255),
                            pants=(74, 70, 62, 255), shoe=(70, 48, 32, 255),
                            hair="grey", chubby=1.02, skin=(244, 186, 146, 255))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.75                      # thiet ke 720x1280 -> ve 540x960
W, H, FPS = 540, 960, 15
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SCRIPT = json.load(open(os.path.join(ROOT, "kich-ban", "XE12.json"), encoding="utf-8"))
SCENES = SCRIPT["scenes"]
DUR = float(SCRIPT["duration_sec"])

SPEAKER_COLOR = {"Tú": (255, 198, 26), "Na": (186, 150, 255), "Bắp": (255, 150, 70),
                 "Bác dẫn đường": (255, 214, 150), "Vẹt": (110, 230, 150),
                 "Bộ đàm": (140, 220, 245)}


def D(v):
    return v * S


# ---------------------------------------------------------------- cache sprite
_cache = {}


def cached(key, fn):
    if key not in _cache:
        if len(_cache) > 700:
            _cache.clear()
        _cache[key] = fn()
    return _cache[key]


def r2(v, step=0.02):
    return round(v / step) * step


def tu_sprite(h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, scarf=0.0):
    key = ("tu", int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(scarf, 0.25))
    return cached(key, lambda: draw_tu(int(h * S), expr=expr, cap="on", wheel_angle=0.6,
                                       hand_l=hand_l, hand_r=hand_r, blink=blink,
                                       look_dx=look, leg_swing=leg,
                                       squash=squash, scarf_wave=scarf))


def person_sprite(kind, h, expr, hand_l, hand_r, blink, look, leg=0.0, squash=1.0, wig=0.0):
    key = (kind, int(h), expr, r2(hand_l[0]), r2(hand_l[1]), r2(hand_r[0]), r2(hand_r[1]),
           blink, r2(look, 0.1), r2(leg, 0.05), r2(squash, 0.01), r2(wig, 0.25))
    return cached(key, lambda: draw_person(kind, int(h * S), expr=expr, hand_l=hand_l,
                                           hand_r=hand_r, blink=blink, look_dx=look,
                                           leg_swing=leg, squash=squash, hair_wiggle=wig))


def _tint_scooter(img, rgb):
    arr = np.array(img).astype(np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mask = (a > 40) & (r > 170) & (g > 120) & (b < 140) & (r > b + 70)
    shade = (0.55 + 0.45 * (r / 255.0))[..., None]
    arr[..., :3] = np.where(mask[..., None],
                            np.array(rgb, dtype=np.float32)[None, None, :] * shade * 1.18,
                            arr[..., :3])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def scooter_sprite(length, wheel, flip, tint=None):
    key = ("sc", int(length / 4) * 4, round(wheel % (2 * math.pi), 1), flip, tint)
    def make():
        img, a = draw_scooter(max(30, int(length * S)), wheel_angle=wheel, flip=flip)
        if tint:
            img = _tint_scooter(img, tint)
        return img, a
    return cached(key, make)


# ---------------------------------------------------------------- vet
def draw_parrot(h, flap=0.0, beak=0.0, tilt=0.0, blink=0.0):
    """Vet xanh: than, canh vo (flap -1..1), mo mo (beak 0..1), dau nghieng.
    Tra (img, anchors ground/head). h = chieu cao than+dau (px ve)."""
    SS = 2
    Wd, Hd = int(h * 1.5), int(h * 1.55)
    img = Image.new("RGBA", (Wd * SS, Hd * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, gy = Wd * SS / 2, Hd * SS * 0.92
    u = h * SS / 100.0        # don vi: 100 = chieu cao vet

    def P(x, y):
        # nghieng dau/than quanh chan
        a = math.radians(tilt)
        dx, dy = x * u, -y * u
        return (cx + dx * math.cos(a) - dy * math.sin(a),
                gy + dx * math.sin(a) + dy * math.cos(a))

    def poly(pts, fill, ow=2.2):
        p = [P(x, y) for x, y in pts]
        d.polygon(p, fill=fill)
        d.line(p + [p[0]], fill=OUTLINE, width=max(1, int(ow * u)), joint="curve")

    def el(x0, y0, x1, y1, fill, ow=2.2):
        p0, p1 = P(x0, y1), P(x1, y0)
        d.ellipse([min(p0[0], p1[0]), min(p0[1], p1[1]),
                   max(p0[0], p1[0]), max(p0[1], p1[1])],
                  fill=fill, outline=OUTLINE if ow else None,
                  width=max(1, int(ow * u)) if ow else 1)

    def line(pts, fill, wdt=3.0):
        d.line([P(x, y) for x, y in pts], fill=fill,
               width=max(1, int(wdt * u)), joint="curve")

    GREEN, GREEN_D, BELLY = (52, 199, 110, 255), (28, 158, 82, 255), (214, 246, 190, 255)
    # duoi dai xanh duong
    poly([(-8, 34), (-30, -6), (-18, -10), (2, 26)], (38, 140, 220, 255))
    poly([(-2, 32), (-14, -12), (-4, -13), (8, 24)], (52, 175, 235, 255))
    # chan
    for dx in (-9, 9):
        line([(dx, 16), (dx, 2)], (240, 160, 60, 255), 3.4)
        for toe in (-7, 0, 7):
            line([(dx, 2), (dx + toe, -2)], (240, 160, 60, 255), 2.6)
    # than bau duc
    el(-27, 12, 27, 74, GREEN)
    el(-17, 16, 19, 58, BELLY, ow=0)
    # canh sau (trai) vo
    wy = 46 + flap * 26
    poly([(-20, 62), (-52, wy + 14), (-46, wy - 12), (-16, 34)], GREEN_D)
    line([(-22, 56), (-44, wy + 2)], (20, 120, 64, 255), 2.4)
    # dau tron
    el(-24, 62, 28, 112, GREEN)
    el(-8, 66, 26, 96, BELLY, ow=0)          # ma trang xanh nhat
    # mao do dung
    for dx, hh in ((-12, 20), (-2, 26), (9, 21)):
        poly([(dx - 6, 104), (dx + 2, 104 + hh), (dx + 8, 102)], (232, 64, 64, 255))
    # mat to
    if blink > 0.5:
        line([(2, 94), (18, 94)], OUTLINE, 3.0)
    else:
        el(0, 84, 22, 106, (255, 255, 255, 255), ow=1.8)
        el(7, 89, 19, 101, (28, 30, 40, 255), ow=0)
        el(12, 95, 17, 100, (255, 255, 255, 255), ow=0)
    # mo cong cam, mo ra khi keu
    open_px = beak * 13
    poly([(20, 96), (46, 88), (40, 76), (22, 80)], (255, 150, 42, 255))
    poly([(21, 80), (40, 76 - open_px), (30, 66 - open_px), (20, 70)],
         (238, 118, 30, 255))
    if beak > 0.15:
        poly([(23, 79), (38, 76 - open_px * 0.6), (28, 72)], (140, 52, 48, 255), ow=0)
    # canh truoc (phai) vo manh
    wy2 = 44 - flap * 30
    poly([(14, 64), (54, wy2 + 16), (48, wy2 - 14), (12, 32)], (64, 214, 128, 255))
    line([(18, 56), (46, wy2 + 2)], GREEN_D, 2.6)
    line([(16, 46), (42, wy2 - 6)], GREEN_D, 2.2)
    out = img.resize((Wd, Hd), Image.LANCZOS)
    return out, {"ground": (Wd // 2, int(Hd * 0.92)), "head": (Wd // 2, int(Hd * 0.92 - h * 0.95))}


def parrot_sprite(h, flap, beak, tilt, blink):
    key = ("vet", int(h), r2(flap, 0.1), r2(beak, 0.1), r2(tilt, 2), blink)
    return cached(key, lambda: draw_parrot(int(h * S), flap, beak, tilt, blink))


# ---------------------------------------------------------------- bien km theo thoi gian
# (thoi diem, km sau moc) - moi cau hoi +1, "toi roi" co lai ve 0
KM_KEYS = [(0, 1), (36.5, 2), (58.0, 3), (60.5, 4), (63.0, 5), (68.0, 6),
           (71.0, 7), (84.0, 8), (87.0, 9), (109.5, 6), (111.0, 3),
           (112.5, 1), (114.0, 0)]


def km_at(t):
    km, pop = 1, 0.0
    for tk, kv in KM_KEYS:
        if t >= tk:
            km = kv
            pop = max(0.0, 1.0 - (t - tk) / 0.55) if tk > 0 else 0.0
    return km, pop


# ---------------------------------------------------------------- boi canh
def _base_bg(mode):
    """Nen tinh: troi, nui, doi, cay thong xa. mode: fork | road | dest"""
    img = Image.new("RGB", (W, H), (135, 206, 250))
    d = ImageDraw.Draw(img, "RGBA")

    def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
        d.rounded_rectangle([D(x0), D(y0), D(x1), D(y1)], radius=D(r), fill=fill,
                            outline=outline, width=max(1, int(ow * S)) if outline else 1)

    def el(x0, y0, x1, y1, fill, outline=None, ow=3):
        d.ellipse([D(x0), D(y0), D(x1), D(y1)], fill=fill, outline=outline,
                  width=max(1, int(ow * S)) if outline else 1)

    def poly(pts, fill, outline=None, ow=3):
        p = [(D(u), D(v)) for u, v in pts]
        d.polygon(p, fill=fill)
        if outline:
            d.line(p + [p[0]], fill=outline, width=max(1, int(ow * S)), joint="curve")

    def line(pts, fill, wdt=4):
        d.line([(D(u), D(v)) for u, v in pts], fill=fill,
               width=max(1, int(wdt * S)), joint="curve")

    # troi gradient + mat troi
    for i in range(40):
        tt = i / 39
        d.rectangle([0, D(660 * tt), W, D(660 * (tt + 1 / 40)) + 2],
                    fill=(int(104 + 84 * tt), int(190 + 44 * tt), int(248 - 14 * tt)))
    el(588, 46, 682, 140, (255, 224, 92), OUTLINE, 3)
    for a in range(8):
        ang = a * math.pi / 4 + 0.4
        line([(635 + math.cos(ang) * 58, 93 + math.sin(ang) * 58),
              (635 + math.cos(ang) * 76, 93 + math.sin(ang) * 76)], (255, 196, 40), 6)
    # nui xa tim xanh + tuyet
    poly([(-40, 660), (120, 300), (270, 660)], (104, 128, 190))
    poly([(84, 392), (120, 300), (158, 392), (136, 372), (120, 392), (102, 370)],
         (245, 250, 255))
    poly([(430, 660), (600, 270), (760, 660)], (92, 116, 178))
    poly([(560, 364), (600, 270), (642, 364), (618, 342), (600, 366), (580, 340)],
         (245, 250, 255))
    # doi xanh giua (noi duong uon luon leo)
    poly([(-60, 700), (90, 470), (300, 430), (470, 480), (620, 440), (780, 520),
          (780, 720), (-60, 720)], (86, 176, 96))
    poly([(-60, 720), (140, 560), (360, 540), (560, 570), (780, 610),
          (780, 740), (-60, 740)], (70, 160, 84))
    # thong xa tren doi
    for i, (x, y, sc) in enumerate([(70, 560, 0.8), (150, 520, 0.65), (250, 500, 0.75),
                                     (520, 520, 0.7), (610, 500, 0.85), (680, 560, 0.65),
                                     (40, 630, 1.0), (700, 640, 1.0)]):
        _pine(d, x, y, 92 * sc)
    # dat co + duong dat tien canh
    d.rectangle([0, D(700), W, H], fill=(96, 190, 92))
    for i in range(24):
        tt = i / 23
        d.rectangle([0, D(700 + 580 * tt), W, D(700 + 580 * (tt + 1 / 24)) + 2],
                    fill=(int(96 + 26 * tt), int(190 - 22 * tt), int(92 - 10 * tt)))
    if mode == "road":
        # duong ngang tien canh (doan dang di)
        poly([(-20, 980), (740, 980), (740, 1280), (-20, 1280)], (196, 164, 116))
        poly([(-20, 980), (740, 980), (740, 1010), (-20, 1010)], (214, 184, 134))
        poly([(-20, 1240), (740, 1240), (740, 1280), (-20, 1280)], (176, 144, 100))
    else:
        # nga ba: duong chinh trai (nhua xam) + duong tat dat phai, gap o giua
        poly([(-30, 1280), (150, 1280), (330, 740), (262, 730)], (104, 110, 124))
        poly([(16, 1280), (44, 1280), (302, 742), (288, 740)], (250, 240, 200))
        poly([(430, 1280), (760, 1280), (420, 740), (356, 738)], (205, 170, 118))
        poly([(560, 1280), (600, 1280), (398, 742), (386, 742)], (232, 204, 152))
        el(250, 706, 470, 786, (214, 182, 128))     # khoang dat nga ba
    # hoa co trang tri
    rng = np.random.default_rng(12)
    for _ in range(46):
        x, y = rng.uniform(8, 712), rng.uniform(760, 1260)
        col = [(255, 214, 64), (255, 150, 180), (255, 255, 255)][int(rng.integers(0, 3))]
        el(x - 5, y - 5, x + 5, y + 5, col)
    return img.convert("RGBA")


def _pine(d, x, y, h):
    """Cay thong bo goc tai (x, y=chan cay), chieu cao h (toa do thiet ke)."""
    d.rounded_rectangle([D(x - h * 0.045), D(y - h * 0.22), D(x + h * 0.045), D(y)],
                        radius=D(4), fill=(122, 82, 52, 255))
    for i, (ww, yy) in enumerate([(0.62, 0.16), (0.48, 0.42), (0.33, 0.66)]):
        top = y - h * (yy + 0.38)
        d.polygon([(D(x - h * ww / 2), D(y - h * yy)), (D(x), D(top)),
                   (D(x + h * ww / 2), D(y - h * yy))],
                  fill=[(34, 128, 70, 255), (42, 148, 80, 255), (54, 168, 92, 255)][i],
                  outline=(26, 96, 54, 255), width=max(1, int(2.4 * S)))


_BG = {}


def bg_base(mode):
    if mode not in _BG:
        _BG[mode] = _base_bg(mode)
    return _BG[mode]


def draw_winding_road(d, km, grow_k, t):
    """Duong tat uon luon leo doi: so khuc cua = km, khuc cuoi moc dan theo grow_k.
    Ve duong dat kem vien nau + vach giua, co diem den (co) o cuoi khi km nho."""
    # diem uon: zigzag leo tu nga ba (360,745) len doi
    pts = [(360, 745)]
    n = max(1, km + 1)
    for i in range(n):
        yy = 745 - (i + 1) * (215 / max(3, n))
        xx = 360 + (150 if i % 2 == 0 else -150) * (1 - i / (n + 2) * 0.45)
        pts.append((xx, yy))
    pts.append((360, 745 - 215 - 26))
    # khuc cuoi dang moc: cat ngan diem cuoi theo grow_k
    if grow_k < 1.0 and len(pts) >= 2:
        x0, y0 = pts[-2]
        x1, y1 = pts[-1]
        pts[-1] = (lerp(x0, x1, 0.25 + 0.75 * grow_k), lerp(y0, y1, 0.25 + 0.75 * grow_k))
    for wdt, col in [(30, (146, 112, 72, 255)), (22, (222, 192, 140, 255))]:
        d.line([(D(u), D(v)) for u, v in pts], fill=col,
               width=max(2, int(wdt * S)), joint="curve")
        for (u, v) in pts:
            d.ellipse([D(u - wdt / 2), D(v - wdt / 2 * 0.62),
                       D(u + wdt / 2), D(v + wdt / 2 * 0.62)], fill=col)
    # vach giua chay (chuyen dong huong di)
    for i in range(len(pts) - 1):
        for k in range(5):
            u = (k + (t * 0.7) % 1) / 5
            if u > 1:
                continue
            x = lerp(pts[i][0], pts[i + 1][0], u)
            y = lerp(pts[i][1], pts[i + 1][1], u)
            d.ellipse([D(x - 5), D(y - 3), D(x + 5), D(y + 3)],
                      fill=(255, 250, 230, 235))
    # co dich o cuoi duong khi sap toi
    ex, ey = pts[-1]
    d.line([(D(ex), D(ey)), (D(ex), D(ey - 58))], fill=(90, 62, 40, 255),
           width=max(2, int(5 * S)))
    wave = math.sin(t * 7) * 5
    d.polygon([(D(ex), D(ey - 58)), (D(ex + 44), D(ey - 46 + wave)),
               (D(ex), D(ey - 32))], fill=(232, 64, 64, 255), outline=OUTLINE,
              width=max(1, int(2.4 * S)))
    return pts[-1]


# ---------------------------------------------------------------- Stage + dao cu
class Stage:
    def __init__(self, bg):
        self.img = bg.copy()
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def shadow(self, gx, gy, wdt, alpha=50):
        self.d.ellipse([D(gx - wdt / 2), D(gy - 11), D(gx + wdt / 2), D(gy + 11)],
                       fill=(50, 60, 36, alpha))

    def paste(self, sprite, anchors, gx, gy):
        self.img.alpha_composite(sprite, (int(D(gx) - anchors["ground"][0]),
                                          int(D(gy) - anchors["ground"][1])))

    def tu(self, gx, gy, h=420, expr="cuoi", hand_l=(-0.30, 0.345), hand_r=(0.30, 0.345),
           blink=0.0, look=0.0, leg=0.0, squash=1.0, scarf=0.0):
        self.shadow(gx, gy, h * 0.62)
        img, a = tu_sprite(h, expr, hand_l, hand_r, blink, look, leg, squash, scarf)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hand_l": (gx + hand_l[0] * h, gy - hand_l[1] * h),
                "hand_r": (gx + hand_r[0] * h, gy - hand_r[1] * h)}

    def person(self, kind, gx, gy, h=400, expr="cuoi", hand_l=None, hand_r=None,
               blink=0.0, look=0.0, leg=0.0, squash=1.0, wig=0.0):
        self.shadow(gx, gy, h * 0.60)
        hl = hand_l if hand_l is not None else (-0.30, 0.345)
        hr = hand_r if hand_r is not None else (0.30, 0.345)
        img, a = person_sprite(kind, h, expr, hl, hr, blink, look, leg, squash, wig)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head_top": (gx, gy - h),
                "hand_l": (gx + hl[0] * h, gy - hl[1] * h),
                "hand_r": (gx + hr[0] * h, gy - hr[1] * h)}

    def bac(self, gx, gy, h=430, expr="cuoi", hand_l=None, hand_r=None,
            blink=0.0, look=0.0, staff=True):
        """Bac dan duong: nguoi ao nau + non la + rau bac + gay chong."""
        info = self.person("bac", gx, gy, h, expr=expr, hand_l=hand_l,
                           hand_r=hand_r, blink=blink, look=look)
        d = self.d
        # rau bac quanh cam (duoi mieng)
        d.pieslice([D(gx - 0.155 * h), D(gy - 0.80 * h), D(gx + 0.155 * h),
                    D(gy - 0.50 * h)], start=15, end=165,
                   fill=(232, 234, 240, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))
        d.ellipse([D(gx - 0.045 * h), D(gy - 0.715 * h), D(gx + 0.045 * h),
                  D(gy - 0.665 * h)], fill=(190, 90, 80, 255), outline=OUTLINE,
                  width=max(1, int(2 * S)))
        # non la
        top = gy - 1.02 * h
        d.polygon([(D(gx - 0.34 * h), D(gy - 0.93 * h)), (D(gx), D(top - 0.10 * h)),
                   (D(gx + 0.34 * h), D(gy - 0.93 * h))],
                  fill=(232, 200, 120, 255), outline=OUTLINE, width=max(1, int(3 * S)))
        for fx in (-0.22, -0.11, 0.0, 0.11, 0.22):
            d.line([(D(gx), D(top - 0.10 * h)),
                    (D(gx + fx * h * 1.45), D(gy - 0.93 * h))],
                   fill=(196, 160, 84, 255), width=max(1, int(2.2 * S)))
        d.ellipse([D(gx - 0.34 * h), D(gy - 0.965 * h), D(gx + 0.34 * h),
                   D(gy - 0.895 * h)], fill=(240, 212, 138, 255), outline=OUTLINE,
                  width=max(1, int(3 * S)))
        if staff:
            hx, hy = info["hand_l"]
            d.line([(D(hx), D(hy - 0.16 * h)), (D(hx - 14), D(gy))],
                   fill=(122, 82, 52, 255), width=max(2, int(9 * S)))
            d.line([(D(hx), D(hy - 0.16 * h)), (D(hx - 14), D(gy))],
                   fill=(160, 112, 70, 255), width=max(1, int(4 * S)))
            d.ellipse([D(hx - 11), D(hy - 0.16 * h - 11), D(hx + 11),
                       D(hy - 0.16 * h + 11)], fill=(122, 82, 52, 255),
                      outline=OUTLINE, width=max(1, int(2.4 * S)))
        return info

    def parrot(self, gx, gy, h=170, flap=0.0, beak=0.0, tilt=0.0, blink=0.0,
               shadow=True):
        if shadow:
            self.shadow(gx, gy, h * 0.8, alpha=42)
        img, a = parrot_sprite(h, flap, beak, tilt, blink)
        self.paste(img, a, gx, gy)
        return {"gx": gx, "gy": gy, "h": h, "head": (gx, gy - 0.95 * h)}

    def scooter(self, pos, length=320, flip=False, tilt=0.0, wheel=0.0, tint=None):
        self.shadow(pos[0], pos[1], length * 0.92, alpha=54)
        img, a = scooter_sprite(length, wheel, flip, tint)
        paste_rotated(self.img, img, a, (D(pos[0]), D(pos[1])), tilt)

    def rider(self, who, gx, gy, length=330, expr="cuoi", wheel=0.0, bob=0.0,
              look=0.0, blink=0.0, hand_up=None):
        """Nguoi lai xe: ve nguoi truoc, xe de len chan, tay dua ve ghi dong."""
        h = length * 1.18
        gy2 = gy + bob
        if who == "tu":
            hr = hand_up if hand_up else (0.40, 0.52)
            info = self.tu(gx - length * 0.06, gy2, h, expr=expr,
                           hand_l=(-0.30, 0.40), hand_r=hr, blink=blink,
                           look=look, scarf=math.sin(wheel * 0.4))
            tint = None
        else:
            hr = hand_up if hand_up else (0.40, 0.52)
            info = self.person(who, gx - length * 0.06, gy2, h, expr=expr,
                               hand_l=(-0.30, 0.40), hand_r=hr, blink=blink, look=look)
            tint = (150, 110, 230) if who == "na" else (238, 104, 26)
        self.scooter((gx, gy), length, wheel=wheel, tint=tint)
        info["basket"] = (gx + length * 0.40, gy - length * 0.52)
        info["front"] = (gx + length * 0.42, gy)
        return info

    # ---------- bien duong tat keo dai ----------
    def sign_shortcut(self, px, gy, board_y, length, t, text="ĐƯỜNG TẮT",
                      small=False, wobble=0.0):
        """Cot + tam bien mui ten dai `length` px (thiet ke), chia khuc van.
        Tra toa do dau mui ten."""
        d = self.d
        bh = 54 if small else 68
        # cot go
        d.rounded_rectangle([D(px - 13), D(board_y - 6), D(px + 13), D(gy)],
                            radius=D(7), fill=(146, 102, 62, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.line([(D(px - 4), D(board_y + 30)), (D(px - 4), D(gy - 16))],
               fill=(118, 80, 46, 255), width=max(1, int(4 * S)))
        # than bien chia khuc (moi khuc 64px, khuc moi sang hon)
        x0 = px - 16
        x1 = x0 + length
        seg_w = 64
        nseg = max(1, int(math.ceil(length / seg_w)))
        for i in range(nseg):
            sx0 = x0 + i * seg_w
            sx1 = min(x1, sx0 + seg_w)
            col = (255, 205, 66, 255) if i % 2 == 0 else (255, 188, 40, 255)
            if i == nseg - 1 and wobble > 0:
                col = (255, 224, 110, 255)
            d.rectangle([D(sx0), D(board_y - bh / 2), D(sx1), D(board_y + bh / 2)],
                        fill=col)
            d.line([(D(sx0), D(board_y - bh / 2)), (D(sx0), D(board_y + bh / 2))],
                   fill=(196, 140, 30, 255), width=max(1, int(3.4 * S)))
            # dinh vit
            d.ellipse([D(sx0 + 8), D(board_y - 6), D(sx0 + 20), D(board_y + 6)],
                      fill=(150, 160, 175, 255), outline=OUTLINE,
                      width=max(1, int(1.8 * S)))
        # mui ten dau bien
        tip = x1 + (40 if not small else 30)
        d.polygon([(D(x1 - 4), D(board_y - bh / 2 - 13)), (D(tip), D(board_y)),
                   (D(x1 - 4), D(board_y + bh / 2 + 13))],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(3.4 * S)))
        d.rectangle([D(x0), D(board_y - bh / 2), D(x1), D(board_y + bh / 2)],
                    outline=OUTLINE, width=max(1, int(4 * S)))
        # chu tren bien (thu nho neu bien ngan)
        fsize = 40 if not small else 30
        f = ImageFont.truetype(FONT_B, int(fsize * S))
        while d.textlength(text, font=f) > D(length - 56) and fsize > 17:
            fsize -= 3
            f = ImageFont.truetype(FONT_B, int(fsize * S))
        d.text((D(x0 + 30), D(board_y)), text, font=f, fill=(40, 34, 20, 255),
               anchor="lm")
        return (tip, board_y)

    def km_sign(self, gx, gy, km, pop=0.0, scale=1.0):
        """Bien cot moc km: trang do, so nhay + phong to khi pop."""
        d = self.d
        sc = scale * (1 + 0.30 * pop)
        wdt, hgt = 118 * sc, 132 * sc
        self.shadow(gx, gy, wdt * 0.9)
        d.rounded_rectangle([D(gx - 11 * sc), D(gy - hgt * 0.42), D(gx + 11 * sc), D(gy)],
                            radius=D(5), fill=(150, 160, 175, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        top = gy - hgt
        d.rounded_rectangle([D(gx - wdt / 2), D(top), D(gx + wdt / 2), D(gy - hgt * 0.36)],
                            radius=D(16 * sc), fill=(255, 255, 255, 255),
                            outline=OUTLINE, width=max(1, int(4 * S)))
        d.rounded_rectangle([D(gx - wdt / 2), D(top), D(gx + wdt / 2),
                             D(top + hgt * 0.30)], radius=D(16 * sc),
                            fill=(232, 64, 64, 255))
        d.rectangle([D(gx - wdt / 2), D(top + hgt * 0.20), D(gx + wdt / 2),
                     D(top + hgt * 0.30)], fill=(232, 64, 64, 255))
        f1 = ImageFont.truetype(FONT_B, int(30 * sc * S))
        d.text((D(gx), D(top + hgt * 0.15)), "CÒN", font=f1,
               fill=(255, 255, 255, 255), anchor="mm")
        f2 = ImageFont.truetype(FONT_B, int(52 * sc * S))
        d.text((D(gx), D(top + hgt * 0.50)), f"{km} km", font=f2,
               fill=(30, 34, 48, 255), anchor="mm")
        if pop > 0.25:
            self.sparkles(gx, top - 8, pop * 3, n=6, rad=64 * sc,
                          col=(232, 64, 64))
        return (gx, top)

    # ---------- gio xe + bo dam ----------
    def basket(self, cx, cy, wdt=170, lid_open=0.0):
        """Gio xe nan nau, nap mo theo lid_open 0..1. cy = mieng gio."""
        d = self.d
        hgt = wdt * 0.72
        d.polygon([(D(cx - wdt / 2), D(cy)), (D(cx + wdt / 2), D(cy)),
                   (D(cx + wdt * 0.38), D(cy + hgt)), (D(cx - wdt * 0.38), D(cy + hgt))],
                  fill=(196, 148, 84, 255), outline=OUTLINE, width=max(1, int(3.6 * S)))
        for i in range(1, 4):
            yy = cy + hgt * i / 4
            inset = wdt * 0.12 * i / 4
            d.line([(D(cx - wdt / 2 + inset), D(yy)), (D(cx + wdt / 2 - inset), D(yy))],
                   fill=(160, 116, 60, 255), width=max(1, int(4 * S)))
        for i in range(-2, 3):
            d.line([(D(cx + i * wdt * 0.18), D(cy + 4)),
                    (D(cx + i * wdt * 0.14), D(cy + hgt - 4))],
                   fill=(170, 126, 66, 255), width=max(1, int(4 * S)))
        # mieng gio + nap
        d.rounded_rectangle([D(cx - wdt / 2 - 8), D(cy - 15), D(cx + wdt / 2 + 8),
                             D(cy + 13)], radius=D(12), fill=(170, 126, 66, 255),
                            outline=OUTLINE, width=max(1, int(3.4 * S)))
        if lid_open > 0.02:
            ang = lid_open * 1.9
            lx = cx - wdt / 2 - math.cos(ang) * wdt * 0.5
            ly = cy - 14 - math.sin(ang) * wdt * 0.42
            d.line([(D(cx - wdt / 2), D(cy - 14)), (D(lx), D(ly))],
                   fill=(146, 102, 62, 255), width=max(2, int(15 * S)))
            d.ellipse([D(lx - 13), D(ly - 13), D(lx + 13), D(ly + 13)],
                      fill=(170, 126, 66, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
        return (cx, cy)

    def walkie(self, cx, cy, wdt=92, t=0.0, shake=0.0, tilt=0.0):
        """Bo dam den: ang-ten, loa, den do nhap nhay, rung khi phat."""
        d = self.d
        jx = math.sin(t * 55) * 4 * shake
        cx += jx
        hgt = wdt * 1.45
        # ang-ten
        ax = cx - wdt * 0.30
        d.line([(D(ax), D(cy - hgt / 2)), (D(ax - 14 - tilt), D(cy - hgt / 2 - 86))],
               fill=(40, 44, 56, 255), width=max(2, int(9 * S)))
        d.ellipse([D(ax - 24 - tilt), D(cy - hgt / 2 - 102),
                   D(ax - 4 - tilt), D(cy - hgt / 2 - 82)],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(16),
                            fill=(44, 50, 66, 255), outline=OUTLINE,
                            width=max(1, int(4 * S)))
        d.rounded_rectangle([D(cx - wdt / 2 + 10), D(cy - hgt / 2 + 12),
                             D(cx + wdt / 2 - 10), D(cy - hgt * 0.08)],
                            radius=D(10), fill=(66, 76, 98, 255))
        for r_ in range(3):
            for c_ in range(4):
                x = cx - wdt * 0.30 + c_ * wdt * 0.20
                y = cy - hgt * 0.36 + r_ * hgt * 0.11
                d.ellipse([D(x - 5), D(y - 5), D(x + 5), D(y + 5)],
                          fill=(24, 28, 40, 255))
        # man hinh + den phat
        d.rounded_rectangle([D(cx - wdt * 0.32), D(cy + hgt * 0.02),
                             D(cx + wdt * 0.10), D(cy + hgt * 0.20)],
                            radius=D(7), fill=(140, 230, 190, 255), outline=OUTLINE,
                            width=max(1, int(2.6 * S)))
        on = (t * 2.2) % 1 < 0.62
        d.ellipse([D(cx + wdt * 0.20), D(cy + hgt * 0.03), D(cx + wdt * 0.38),
                   D(cy + hgt * 0.03 + wdt * 0.18)],
                  fill=(255, 70, 60, 255) if on else (130, 60, 56, 255),
                  outline=OUTLINE, width=max(1, int(2.4 * S)))
        for i in range(3):
            x = cx - wdt * 0.28 + i * wdt * 0.28
            d.ellipse([D(x - 11), D(cy + hgt * 0.28), D(x + 11),
                       D(cy + hgt * 0.28 + 22)], fill=(255, 198, 26, 255),
                      outline=OUTLINE, width=max(1, int(2.4 * S)))
        return (cx, cy - hgt / 2)

    def sound_waves(self, cx, cy, t, col=(232, 64, 64), n=3, r0=44):
        for i in range(n):
            k = ((t * 1.15 + i / n) % 1.0)
            r = r0 + k * 86
            a = int(235 * (1 - k))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=-52, end=52, fill=col + (a,),
                       width=max(2, int(7 * S)))
            self.d.arc([D(cx - r), D(cy - r), D(cx + r), D(cy + r)],
                       start=128, end=232, fill=col + (a,),
                       width=max(2, int(7 * S)))

    def bubble(self, cx, cy, text, t, col=(255, 255, 255), tail=(0, 60),
               fsize=38, pop=1.0):
        d = self.d
        f = ImageFont.truetype(FONT_B, int(fsize * S * (0.7 + 0.3 * pop)))
        tw = d.textlength(text, font=f) / S
        wdt, hgt = tw + 52, fsize * 1.72
        x0, y0 = cx - wdt / 2, cy - hgt / 2
        d.polygon([(D(cx + tail[0] - 16), D(cy + hgt / 2 - 6)),
                   (D(cx + tail[0] + tail[1] * 0.4), D(cy + hgt / 2 + abs(tail[1]))),
                   (D(cx + tail[0] + 18), D(cy + hgt / 2 - 6))],
                  fill=col + (255,), outline=OUTLINE, width=max(1, int(3 * S)))
        d.rounded_rectangle([D(x0), D(y0), D(x0 + wdt), D(y0 + hgt)], radius=D(26),
                            fill=col + (255,), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        d.text((D(cx), D(cy + 2)), text, font=f, fill=(30, 34, 48, 255), anchor="mm")
        return (cx, cy)

    # ---------- dao cu nho ----------
    def cake(self, cx, cy, wdt=92, bite=0.0, wrapper_only=False):
        d = self.d
        if wrapper_only:
            d.polygon([(D(cx - wdt / 2), D(cy)), (D(cx - wdt * 0.30), D(cy - wdt * 0.34)),
                       (D(cx + wdt * 0.34), D(cy - wdt * 0.28)), (D(cx + wdt / 2), D(cy + 8)),
                       (D(cx + wdt * 0.2), D(cy + wdt * 0.22)),
                       (D(cx - wdt * 0.24), D(cy + wdt * 0.20))],
                      fill=(245, 240, 230, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            d.line([(D(cx - wdt * 0.3), D(cy)), (D(cx + wdt * 0.3), D(cy + 4))],
                   fill=(200, 190, 170, 255), width=max(1, int(3.4 * S)))
            return
        d.ellipse([D(cx - wdt / 2), D(cy - wdt * 0.34), D(cx + wdt / 2),
                   D(cy + wdt * 0.34)], fill=(255, 224, 160, 255), outline=OUTLINE,
                  width=max(1, int(3.4 * S)))
        d.ellipse([D(cx - wdt * 0.40), D(cy - wdt * 0.30), D(cx + wdt * 0.40),
                   D(cy + wdt * 0.10)], fill=(255, 240, 205, 255))
        for dx, dy in ((-0.22, -0.10), (0.05, -0.16), (0.24, -0.04), (-0.05, 0.02)):
            d.ellipse([D(cx + dx * wdt - 7), D(cy + dy * wdt - 7),
                       D(cx + dx * wdt + 7), D(cy + dy * wdt + 7)],
                      fill=(120, 72, 40, 255))
        if bite > 0:
            d.ellipse([D(cx + wdt * 0.28), D(cy - wdt * 0.40),
                       D(cx + wdt * 0.62), D(cy - wdt * 0.02)],
                      fill=(0, 0, 0, 0))

    def silence_card(self, cx, cy, wdt=104, tilt=0.0):
        d = self.d
        hgt = wdt * 1.28
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy + hgt / 2)], radius=D(14),
                            fill=(255, 255, 255, 255), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        d.rounded_rectangle([D(cx - wdt / 2), D(cy - hgt / 2), D(cx + wdt / 2),
                             D(cy - hgt * 0.18)], radius=D(14),
                            fill=(13, 172, 160, 255))
        f = ImageFont.truetype(FONT_B, int(27 * S))
        d.text((D(cx), D(cy - hgt * 0.34)), "IM LẶNG", font=f,
               fill=(255, 255, 255, 255), anchor="mm")
        # bong thoai bi gach cheo
        by = cy + hgt * 0.14
        d.rounded_rectangle([D(cx - 30), D(by - 24), D(cx + 30), D(by + 18)],
                            radius=D(16), fill=(255, 240, 205, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.polygon([(D(cx - 8), D(by + 16)), (D(cx - 16), D(by + 34)),
                   (D(cx + 10), D(by + 16))], fill=(255, 240, 205, 255),
                  outline=OUTLINE, width=max(1, int(2.6 * S)))
        for dx in (-15, 0, 15):
            d.ellipse([D(cx + dx - 4), D(by - 7), D(cx + dx + 4), D(by + 1)],
                      fill=(90, 98, 112, 255))
        d.ellipse([D(cx - 42), D(by - 40), D(cx + 42), D(by + 44)],
                  outline=(232, 64, 64, 255), width=max(2, int(8 * S)))
        d.line([(D(cx - 30), D(by + 32)), (D(cx + 30), D(by - 28))],
               fill=(232, 64, 64, 255), width=max(2, int(8 * S)))

    def tea_table(self, cx, gy, t, pour=0.0):
        d = self.d
        self.shadow(cx, gy, 300)
        # ban tre
        d.rounded_rectangle([D(cx - 150), D(gy - 150), D(cx + 150), D(gy - 118)],
                            radius=D(12), fill=(170, 116, 76, 255), outline=OUTLINE,
                            width=max(1, int(3.6 * S)))
        for dx in (-122, 122):
            d.line([(D(cx + dx), D(gy - 122)), (D(cx + dx * 1.12), D(gy))],
                   fill=(146, 98, 62, 255), width=max(2, int(15 * S)))
        # am tra
        ax, ay = cx - 62, gy - 150
        d.ellipse([D(ax - 52), D(ay - 74), D(ax + 52), D(ay + 4)],
                  fill=(64, 160, 190, 255), outline=OUTLINE, width=max(1, int(3.6 * S)))
        d.ellipse([D(ax - 26), D(ay - 92), D(ax + 26), D(ay - 62)],
                  fill=(50, 138, 168, 255), outline=OUTLINE, width=max(1, int(3 * S)))
        d.ellipse([D(ax - 9), D(ay - 102), D(ax + 9), D(ay - 84)],
                  fill=(255, 198, 26, 255), outline=OUTLINE, width=max(1, int(2.6 * S)))
        # voi am + quai
        tilt = pour * 26
        d.polygon([(D(ax + 40), D(ay - 58)), (D(ax + 88), D(ay - 78 - tilt)),
                   (D(ax + 92), D(ay - 58 - tilt)), (D(ax + 48), D(ay - 34))],
                  fill=(50, 138, 168, 255), outline=OUTLINE, width=max(1, int(3 * S)))
        d.arc([D(ax - 92), D(ay - 84), D(ax - 30), D(ay - 6)], start=95, end=268,
              fill=(50, 138, 168, 255), width=max(2, int(11 * S)))
        if pour > 0.15:
            sx = ax + 90
            d.line([(D(sx), D(ay - 62 - tilt)), (D(sx + 16), D(gy - 168))],
                   fill=(190, 140, 80, 220), width=max(2, int(6 * S)))
        # chen tra + hoi
        for i, dx in enumerate((38, 92, 132)):
            cxx, cyy = cx + dx, gy - 150
            d.polygon([(D(cxx - 24), D(cyy - 30)), (D(cxx + 24), D(cyy - 30)),
                       (D(cxx + 16), D(cyy)), (D(cxx - 16), D(cyy))],
                      fill=(255, 255, 255, 255), outline=OUTLINE,
                      width=max(1, int(3 * S)))
            d.ellipse([D(cxx - 24), D(cyy - 38), D(cxx + 24), D(cyy - 24)],
                      fill=(190, 140, 80, 255), outline=OUTLINE,
                      width=max(1, int(2.6 * S)))
            for k in range(2):
                ph = t * 2.2 + i + k * 1.7
                sx = cxx - 8 + k * 16 + math.sin(ph) * 6
                d.arc([D(sx - 11), D(cyy - 86 - (ph % 1) * 14), D(sx + 11),
                       D(cyy - 48 - (ph % 1) * 14)], start=200, end=330,
                      fill=(255, 255, 255, 165), width=max(1, int(4.4 * S)))

    def sparkles(self, cx, cy, t, n=7, rad=70, col=(255, 214, 64)):
        for i in range(n):
            ang = i * 2 * math.pi / n + t * 1.7
            rr = rad * (0.75 + 0.3 * math.sin(t * 5 + i * 2.0))
            x, y = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr * 0.72
            sz = 9 + 6 * (0.5 + 0.5 * math.sin(t * 7 + i * 1.7))
            self.d.polygon([(D(x), D(y - sz)), (D(x + sz * 0.32), D(y - sz * 0.32)),
                            (D(x + sz), D(y)), (D(x + sz * 0.32), D(y + sz * 0.32)),
                            (D(x), D(y + sz)), (D(x - sz * 0.32), D(y + sz * 0.32)),
                            (D(x - sz), D(y)), (D(x - sz * 0.32), D(y - sz * 0.32))],
                           fill=col + (225,))

    def question(self, x, y, t, size=56, col=(232, 64, 64)):
        bob = math.sin(t * 6) * 6
        f = ImageFont.truetype(FONT_B, int(size * S))
        self.d.text((D(x), D(y + bob)), "?", font=f, fill=col + (255,),
                    stroke_width=3, stroke_fill=(255, 255, 255, 255), anchor="mm")

    def rumble_lines(self, cx, cy, t, col=(150, 100, 60)):
        for i, dx in enumerate((-52, 0, 52)):
            k = 0.5 + 0.5 * math.sin(t * 13 + i * 2.1)
            r = 20 + 16 * k
            self.d.arc([D(cx + dx - r), D(cy - r * 0.7), D(cx + dx + r),
                        D(cy + r * 0.7)], start=200, end=340,
                       fill=col + (int(120 + 110 * k),), width=max(2, int(6 * S)))

    def speed_lines(self, x, y, t, flip=False):
        dirn = -1 if flip else 1
        for i, dy in enumerate((-70, -38, -6)):
            ln = 60 + 34 * math.sin(t * 19 + i * 2.1)
            self.d.line([(D(x), D(y + dy)), (D(x - dirn * ln), D(y + dy))],
                        fill=(255, 255, 255, 170), width=max(2, int(6 * S)))


def blink(t, phase=0.0):
    return 1.0 if ((t + phase) % 3.1) > 2.97 else 0.0


def talk_bob(t, active):
    return math.sin(t * 11) * 3.0 if active else math.sin(t * 2.4) * 2.0


def clouds(d, t, speed=9.0):
    for i, (cx0, cy, sc) in enumerate([(120, 110, 1.0), (380, 70, 0.75),
                                        (560, 170, 0.6), (60, 230, 0.55)]):
        cx = (cx0 + t * speed * (0.7 + 0.2 * i)) % 860 - 70
        for dx, dy, r in [(-52, 8, 34), (0, -12, 44), (52, 8, 36), (0, 14, 40)]:
            d.ellipse([D(cx + (dx - r) * sc), D(cy + (dy - r * 0.62) * sc),
                       D(cx + (dx + r) * sc), D(cy + (dy + r * 0.62) * sc)],
                      fill=(255, 255, 255, 238))
        d.ellipse([D(cx - 46 * sc), D(cy + 16 * sc), D(cx + 46 * sc),
                   D(cy + 34 * sc)], fill=(214, 236, 250, 200))


def roadside(d, t, speed=300.0):
    """Cay + cot moc chay nguoc khi dang di duong (parallax tien canh)."""
    off = (t * speed) % 260
    for i in range(-1, 5):
        x = i * 260 - off + 60
        _pine(d, x, 985, 210)
        x2 = i * 260 - off + 190
        d.rounded_rectangle([D(x2 - 9), D(920), D(x2 + 9), D(990)], radius=D(5),
                            fill=(255, 255, 255, 255), outline=OUTLINE,
                            width=max(1, int(2.6 * S)))
        d.rectangle([D(x2 - 9), D(920), D(x2 + 9), D(944)], fill=(232, 64, 64, 255))
    # vach duong chay
    off2 = (t * speed * 1.6) % 190
    for i in range(-1, 6):
        x = i * 190 - off2
        d.rounded_rectangle([D(x), D(1136), D(x + 96), D(1158)], radius=D(10),
                            fill=(255, 246, 210, 235))


# ---------------------------------------------------------------- 20 canh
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
    km, km_pop = km_at(t)
    mode = "road" if 4 <= n <= 14 else ("dest" if n in (15, 16) else "fork")
    st = Stage(bg_base(mode))
    d = st.d
    clouds(d, t, speed=26 if mode == "road" else 9)
    # duong uon luon moc/co: khuc cuoi moc dan sau moi moc km
    grow = 1.0
    for tk, _kv in KM_KEYS:
        if 0 < t - tk < 0.9:
            grow = ease((t - tk) / 0.9, "out")
    if mode != "dest":
        draw_winding_road(d, km, grow, t)
    if mode == "road":
        roadside(d, t, speed=330 if n in (4, 15) else 120)
    cam = (360, 700, 1.0)
    wheel = t * 9.0

    def tu_at(gx, gy, h=425, **kw):
        kw.setdefault("blink", blink(t, 0.3))
        kw.setdefault("scarf", math.sin(t * 3.6))
        return st.tu(gx, gy + talk_bob(t, speaker == "Tú") * 0.4, h, **kw)

    def na_at(gx, gy, h=405, **kw):
        kw.setdefault("blink", blink(t, 1.2))
        return st.person("na", gx, gy + talk_bob(t, speaker == "Na") * 0.4, h, **kw)

    def bap_at(gx, gy, h=385, **kw):
        kw.setdefault("blink", blink(t, 2.0))
        kw.setdefault("wig", math.sin(t * 5))
        return st.person("bap", gx, gy + talk_bob(t, speaker == "Bắp") * 0.4, h, **kw)

    def bac_at(gx, gy, h=435, **kw):
        kw.setdefault("blink", blink(t, 0.8))
        return st.bac(gx, gy + talk_bob(t, speaker == "Bác dẫn đường") * 0.4, h, **kw)

    def gesture(amp=0.05, base=(0.36, 0.62)):
        return (base[0] + math.sin(t * 7.5) * amp,
                base[1] + math.cos(t * 7.5) * 0.04)

    def wave(base=(0.38, 0.86)):
        return (base[0] + math.sin(t * 11) * 0.05, base[1] + math.cos(t * 11) * 0.02)

    def sign_back(length=None, px=118, by=538, gy=905, small=False):
        if length is None:
            length = min(340, 185 + km * 17)
        return st.sign_shortcut(px, gy, by, length, t, small=small,
                                wobble=km_pop)

    def vet_talk():
        return abs(math.sin(t * 12.5))

    if n == 1:
        # Can bien keo dai truoc mat Tu
        ln = lerp(185, 318, seg(t, 0.55, 2.55, "io"))
        tip = st.sign_shortcut(150, 1010, 498, ln, t, wobble=seg(t, 0.55, 2.55))
        if 0.55 < t < 2.7:
            st.sparkles(tip[0] - 30, 498, t * 2, n=6, rad=58, col=(255, 188, 40))
            for i in range(3):
                d.line([(D(tip[0] - 96 - i * 8), D(450 - i * 16)),
                        (D(tip[0] - 40), D(450 - i * 16))],
                       fill=(146, 102, 62, 190), width=max(2, int(5 * S)))
        tu_at(238, 1120, 455, expr="ngac", hand_l=(-0.32, 0.40),
              hand_r=(0.46, 0.98), look=0.9)
        st.question(330, 600, t)
        st.km_sign(612, 1108, km, km_pop, scale=0.92)
        cam = (372, 690, lerp(1.22, 1.08, u))

    elif n == 2:
        sign_back()
        bac_at(548, 1105, 445, expr="cuoi", hand_l=(-0.34, 0.42),
               hand_r=(-0.32, 0.66), look=-0.8)   # chi duong uon luon
        tu_at(198, 1115, 425, expr="ngac", look=0.8,
              hand_l=(-0.30, 0.40), hand_r=(0.34, 0.72))
        na_at(372, 1085, 392, expr="ngac", look=0.7)
        st.km_sign(618, 1108, km, km_pop, scale=0.82)
        cam = (360, 715, lerp(1.0, 1.10, u))

    elif n == 3:
        sign_back()
        tu_at(250, 1120, 445, expr="cuoi", hand_l=(-0.42, 0.78),
              hand_r=gesture(base=(0.42, 0.80)), look=0.5)
        na_at(452, 1095, 400, expr="cuoi", look=-0.6)
        nod = math.sin(t * 8) * 0.02
        b = bap_at(612, 1105, 388, expr="tit", hand_l=(-0.34, 0.66),
                   hand_r=(0.20, 0.72 + nod), squash=1 + nod)
        st.cake(b["hand_r"][0] + 16, b["hand_r"][1] - 8, 96, bite=0.4)
        st.bubble(250, 452, "CẤM HỎI CÂU ĐÓ!", t, col=(255, 226, 110),
                  tail=(0, 54), fsize=36, pop=seg(t, t0 + 1.2, t0 + 1.7, "back"))
        cam = (370, 720, lerp(1.08, 1.0, u))

    elif n == 4:
        sign_back(length=300)
        bob = abs(math.sin(t * 13)) * 5
        st.rider("bap", 432, 978, 232, expr="tit", wheel=wheel, bob=-bob * 0.6)
        st.rider("na", 548, 1088, 298, expr="cuoi", wheel=wheel, bob=-bob)
        info = st.rider("tu", 238, 1135, 348, expr="tit", wheel=wheel,
                        bob=-bob, look=0.6)
        st.basket(info["basket"][0], info["basket"][1], 118)
        st.speed_lines(90, 1010, t)
        # not huýt sao
        for i in range(3):
            ph = (t * 1.4 + i / 3) % 1
            fx, fy = 330 + ph * 90, 640 - ph * 110
            f = ImageFont.truetype(FONT_B, int(40 * S))
            d.text((D(fx), D(fy)), "♪", font=f,
                   fill=(40, 120, 190, int(235 * (1 - ph))), anchor="mm")
        cam = (360, 730, lerp(1.0, 1.12, u))

    elif n == 5:
        # Bap buot mieng hoi -> khuc cua moc ra, km nhay
        bob = abs(math.sin(t * 11)) * 4
        st.rider("na", 540, 1015, 258, expr="ngac", wheel=wheel * 0.6, bob=-bob)
        b = st.rider("bap", 268, 1125, 350, expr="ngac", wheel=wheel * 0.6,
                     bob=-bob, hand_up=(0.30, 0.86))
        st.cake(b["hand_r"][0] + 30, b["hand_r"][1], 92, wrapper_only=True)
        st.rider("tu", 566, 1115, 318, expr="lo", wheel=wheel * 0.6, bob=-bob,
                 look=-0.8)
        if t > 36.5:
            st.question(268, 560, t, size=66)
            st.sparkles(360, 610, t * 2, n=8, rad=105, col=(232, 64, 64))
        st.km_sign(618, 1108, km, km_pop, scale=0.95)
        cam = (360, 720, track(t, [(t0, 1.02), (36.5, 1.14), (t1, 1.05)]))

    elif n == 6:
        # Dung xe, Tu quay lai "mang", bien km nhay
        st.rider("na", 566, 1030, 262, expr="lo", wheel=0.4)
        st.rider("bap", 548, 1130, 322, expr="lo", wheel=0.4, look=-0.7,
                 hand_up=(0.16, 0.78))
        tu_at(238, 1135, 445, expr="lo", hand_l=(-0.44, 0.86),
              hand_r=gesture(base=(0.44, 0.92)), look=0.9)
        st.scooter((300, 1148), 330, wheel=0.4)
        # vet phanh
        for i in range(2):
            d.line([(D(120), D(1140 + i * 16)), (D(300), D(1140 + i * 16))],
                   fill=(70, 60, 50, 170), width=max(2, int(8 * S)))
        st.bubble(238, 470, "ĐÃ DẶN RỒI MÀ!", t, col=(255, 214, 200),
                  tail=(0, 50), fsize=37, pop=seg(t, t0 + 0.8, t0 + 1.3, "back"))
        st.km_sign(620, 1108, km, km_pop, scale=0.9)
        cam = (370, 725, lerp(1.12, 1.02, u))

    elif n == 7:
        # Na phat the im lang, Bap ngam banh
        st.rider("bap", 580, 1045, 258, expr="tit", wheel=0.4)
        na = na_at(300, 1120, 435, expr="cuoi", hand_l=(-0.44, 0.72),
                   hand_r=(0.42, 0.94), look=0.4)
        st.silence_card(na["hand_r"][0] + 26, na["hand_r"][1] - 44, 112)
        st.silence_card(na["hand_l"][0] - 24, na["hand_l"][1] - 40, 100)
        tu_at(118, 1105, 400, expr="ngac", look=0.8)
        b = bap_at(592, 1130, 390, expr="tit", hand_l=(-0.30, 0.50),
                   hand_r=(0.24, 0.74))
        st.cake(b["hand_r"][0] + 8, b["hand_r"][1] - 52, 88)  # banh sat mieng
        cam = (360, 720, lerp(1.0, 1.14, u))

    elif n == 8:
        # Can bo dam trong gio xe rung, tieng hoi phat ra, duong moc moi cau
        st.rider("na", 596, 1035, 252, expr="ngac", wheel=wheel * 0.4)
        st.rider("bap", 120, 1045, 240, expr="ngac", wheel=wheel * 0.4)
        info = st.rider("tu", 300, 1145, 368, expr="ngac", wheel=wheel * 0.4,
                        look=0.9)
        bx, by = info["basket"]
        pulse = max(0.0, 1 - min(abs(t - 58), abs(t - 60.5), abs(t - 63)) / 0.9)
        st.walkie(bx, by - 56, 88, t=t, shake=0.4 + pulse)
        st.basket(bx, by, 168, lid_open=0.25)
        st.sound_waves(bx, by - 96, t, col=(40, 150, 200), r0=70)
        if pulse > 0.15:
            st.bubble(360, 408, "SẮP TỚI CHƯA?", t, col=(214, 242, 255),
                      tail=(60, 90), fsize=42, pop=pulse)
        st.km_sign(618, 1108, km, km_pop, scale=0.95)
        cam = (380, 720, lerp(1.06, 1.20, u))

    elif n == 9:
        # Tu chom toi tat bo dam, tieng van vang
        st.rider("na", 580, 1050, 262, expr="lo", wheel=wheel * 0.35)
        lean = math.sin(t * 6.5) * 0.05
        info = st.rider("tu", 290, 1145, 368, expr="lo", wheel=wheel * 0.35,
                        look=0.9, hand_up=(0.52 + lean, 0.78))
        bx, by = info["basket"]
        st.walkie(bx, by - 52, 86, t=t, shake=1.0)
        st.basket(bx, by, 164, lid_open=0.3)
        st.sound_waves(bx, by - 92, t, col=(232, 64, 64), r0=64)
        st.question(210, 560, t)
        st.question(430, 520, t + 1.3, size=46)
        st.km_sign(618, 1108, km, km_pop, scale=0.95)
        cam = (370, 725, lerp(1.16, 1.04, u))

    elif n == 10:
        # Na mo gio: vet tho dau ra
        info = st.rider("tu", 196, 1125, 330, expr="ngac", wheel=0.4, look=0.9)
        na = na_at(560, 1120, 430, expr="cuoi", hand_l=(-0.48, 0.66),
                   hand_r=(0.30, 0.50), look=-0.8)
        bx, by = 392, 952
        st.scooter((392, 1148), 330, wheel=0.4, tint=(150, 110, 230))
        lid = seg(t, t0 + 2.2, t0 + 3.4, "back")
        if lid > 0.25:
            pop = seg(t, t0 + 2.6, t0 + 3.6, "back")
            st.parrot(bx, by - 6, 168 * max(0.2, pop), flap=math.sin(t * 14) * 0.7,
                      beak=vet_talk() * 0.8, tilt=math.sin(t * 3) * 9)
            st.sparkles(bx, by - 150, t * 2, n=7, rad=88)
        st.walkie(bx - 74, by - 30, 72, t=t, shake=0.0)
        st.basket(bx, by, 196, lid_open=lid)
        cam = (370, 725, lerp(1.04, 1.18, u))

    elif n == 11:
        # Vet vo canh hoi lien tuc, km nhay vu vu
        st.rider("bap", 596, 1050, 256, expr="ngac", wheel=wheel * 0.3)
        info = st.rider("tu", 226, 1140, 350, expr="lo", wheel=wheel * 0.3,
                        look=0.9, hand_up=(0.30, 1.02))
        bx, by = info["basket"]
        st.parrot(bx + 6, by - 16, 196, flap=math.sin(t * 16),
                  beak=vet_talk(), tilt=math.sin(t * 4) * 8)
        st.basket(bx, by + 8, 168, lid_open=0.85)
        pulse = max(0.0, 1 - min(abs(t - 84), abs(t - 87)) / 1.1)
        if pulse > 0.1:
            st.bubble(392, 400, "SẮP TỚI CHƯA?", t, col=(214, 250, 220),
                      tail=(30, 120), fsize=44, pop=pulse)
        st.sound_waves(bx + 40, by - 170, t, col=(52, 180, 100), r0=56)
        st.km_sign(616, 1108, km, km_pop, scale=1.02)
        cam = (375, 720, lerp(1.10, 1.20, u))

    elif n == 12:
        # Tu om dau, Bap chia banh do vet
        tu_at(196, 1125, 445, expr="lo", hand_l=(-0.30, 1.04),
              hand_r=(0.30, 1.04), look=0.7, squash=0.97)
        st.scooter((252, 1148), 322, wheel=0.4)
        na_at(80, 1052, 332, expr="lo", look=0.8)
        b = bap_at(548, 1120, 398, expr="cuoi", hand_l=(-0.48, 0.80),
                   hand_r=(0.30, 0.50), look=-0.7)
        st.cake(b["hand_l"][0] - 30, b["hand_l"][1] - 12, 98)
        st.parrot(392, 962, 188, flap=math.sin(t * 9) * 0.55, beak=vet_talk() * 0.7,
                  tilt=-12 + math.sin(t * 3) * 6)
        st.basket(392, 978, 176, lid_open=0.85)
        st.question(196, 548, t, size=62)
        cam = (360, 725, lerp(1.02, 1.12, u))

    elif n == 13:
        # Na day vet noi "Toi roi!" bang banh
        na = na_at(232, 1120, 445, expr="cuoi", hand_l=(-0.30, 0.48),
                   hand_r=(0.50, 0.80), look=0.85)
        st.cake(na["hand_r"][0] + 44, na["hand_r"][1] - 16, 102)
        st.scooter((540, 1150), 316, wheel=0.4, tint=(150, 110, 230))
        talk = abs(math.sin(t * 6))     # Na noi cham rai
        st.parrot(540, 1005, 224, flap=math.sin(t * 5) * 0.25,
                  beak=0.15 + 0.2 * talk, tilt=13 * math.sin(t * 2.2),
                  blink=blink(t, 0.5))
        st.basket(540, 1022, 190, lid_open=0.85)
        # chu day hien tung tu
        words = ["TỚI", "RỒI!"]
        shown = 1 + (1 if u > 0.45 else 0)
        st.bubble(360, 430, " ".join(words[:shown]), t, col=(255, 240, 190),
                  tail=(-40, 80), fsize=52, pop=seg(u, 0.05, 0.25, "back"))
        st.sparkles(500, 800, t, n=6, rad=76)
        cam = (380, 720, lerp(1.08, 1.20, u))

    elif n == 14:
        # Vet keu "Toi roi!" duong co ngan tung khuc, dich hien ra
        st.rider("bap", 600, 1048, 252, expr="ngac", wheel=wheel * 0.5)
        st.rider("na", 552, 1128, 310, expr="ngac", wheel=wheel * 0.5, look=-0.7)
        info = st.rider("tu", 238, 1142, 356, expr="ngac", wheel=wheel * 0.5,
                        look=0.8)
        bx, by = info["basket"]
        st.parrot(bx + 4, by - 14, 200, flap=math.sin(t * 17),
                  beak=vet_talk(), tilt=math.sin(t * 5) * 7)
        st.basket(bx, by + 8, 170, lid_open=0.9)
        pulse = max(0.0, 1 - min(abs(t - 109.5), abs(t - 112)) / 1.2)
        st.bubble(360, 398, "TỚI RỒI!", t, col=(255, 224, 110),
                  tail=(-20, 110), fsize=56, pop=max(0.35, pulse))
        st.sparkles(360, 600, t * 2.2, n=9, rad=130)
        st.km_sign(618, 1108, km, km_pop, scale=1.0)
        cam = (360, 715, lerp(1.18, 1.0, u))

    elif n == 15:
        # Phong qua khuc cua cuoi toi diem hen, bac da ngoi uong tra
        # cong dich
        for px in (86, 634):
            d.rounded_rectangle([D(px - 13), D(492), D(px + 13), D(1010)],
                                radius=D(8), fill=(146, 102, 62, 255), outline=OUTLINE,
                                width=max(1, int(3.4 * S)))
        sag = 26
        d.polygon([(D(86), D(492)), (D(360), D(492 + sag)), (D(634), D(492)),
                   (D(634), D(572)), (D(360), D(572 + sag)), (D(86), D(572))],
                  fill=(232, 64, 64, 255), outline=OUTLINE, width=max(1, int(4 * S)))
        f = ImageFont.truetype(FONT_B, int(52 * S))
        d.text((D(360), D(538)), "ĐIỂM HẸN", font=f, fill=(255, 255, 255, 255),
               anchor="mm", stroke_width=2, stroke_fill=(160, 34, 34, 255))
        bac_at(596, 1068, 372, expr="cuoi", hand_l=(-0.34, 0.42),
               hand_r=(0.38, 0.84), look=-0.8)
        st.tea_table(512, 1128, t, pour=0.0)
        bob = abs(math.sin(t * 13)) * 5
        st.rider("na", 108, 1018, 236, expr="tit", wheel=wheel, bob=-bob)
        info = st.rider("tu", 288, 1142, 352, expr="tit", wheel=wheel, bob=-bob,
                        hand_up=wave(base=(0.36, 0.96)))
        bx, by = info["basket"]
        st.parrot(bx + 4, by - 14, 178, flap=math.sin(t * 15), beak=vet_talk() * 0.8)
        st.basket(bx, by + 8, 164, lid_open=0.9)
        st.speed_lines(96, 1020, t)
        cam = (360, 725, lerp(1.06, 1.0, u))

    elif n == 16:
        # Bac rot tra, vet dau tren bien da co be xiu
        tip = st.sign_shortcut(96, 1010, 596, 132, t, small=True)
        st.parrot(tip[0] - 46, 568, 150, flap=math.sin(t * 6) * 0.3,
                  beak=0.2 + 0.3 * abs(math.sin(t * 7)), tilt=math.sin(t * 2.6) * 8)
        pour = 0.5 + 0.5 * math.sin(t * 2.4)
        bac_at(572, 1118, 432, expr="cuoi", hand_l=(-0.34, 0.42),
               hand_r=(-0.34, 0.58), look=-0.7)
        tu_at(152, 1122, 408, expr="tit", look=0.8,
              hand_l=(-0.30, 0.50), hand_r=(0.36, 0.66))
        na_at(262, 1082, 356, expr="tit", look=0.6)
        st.tea_table(428, 1146, t, pour=pour)
        cam = (365, 730, lerp(1.0, 1.12, u))

    elif n == 17:
        # Bap gio vo banh rong, bung keu, vet nghieng dau dong cam
        sign_back(length=210)
        b = bap_at(300, 1125, 448, expr="lo", hand_l=(-0.46, 0.92),
                   hand_r=(0.34, 0.52), squash=0.98)
        st.cake(b["hand_l"][0] - 26, b["hand_l"][1] - 20, 112, wrapper_only=True)
        st.rumble_lines(300, 880, t)
        st.bubble(300, 452, "ỌC ỌC...", t, col=(255, 240, 220), tail=(0, 56),
                  fsize=40, pop=0.6 + 0.4 * abs(math.sin(t * 6)))
        st.scooter((548, 1150), 310, wheel=0.4, tint=(238, 104, 26))
        st.parrot(548, 1015, 212, flap=math.sin(t * 4) * 0.2, beak=0.12,
                  tilt=17 + math.sin(t * 2) * 5)
        st.basket(548, 1032, 184, lid_open=0.85)
        cam = (365, 725, lerp(1.06, 1.16, u))

    elif n == 18:
        # Ca doan gio the im lang tuyen the
        sign_back(length=225)
        na = na_at(384, 1128, 448, expr="cuoi", hand_l=(-0.42, 0.62),
                   hand_r=(0.42, 0.98), look=0.3)
        st.silence_card(na["hand_r"][0] + 24, na["hand_r"][1] - 52, 116)
        tu = tu_at(192, 1112, 418, expr="tit", hand_l=(-0.38, 0.74),
                   hand_r=(0.32, 0.48), look=0.5)
        st.silence_card(tu["hand_l"][0] - 16, tu["hand_l"][1] - 40, 96)
        b = bap_at(610, 1118, 402, expr="tit", hand_l=(-0.40, 0.98),
                   hand_r=(0.30, 0.48), look=-0.4)
        st.silence_card(b["hand_l"][0] - 20, b["hand_l"][1] - 48, 104)
        st.sparkles(360, 560, t, n=8, rad=150, col=(255, 214, 64))
        cam = (360, 720, lerp(1.12, 1.0, u))

    elif n == 19:
        # Vet mo dich vu chi duong o nga ba
        sign_back(length=200, px=86, by=538, gy=900)
        # bien dich vu cua vet
        d.rounded_rectangle([D(398), D(700), D(428), D(1060)], radius=D(8),
                            fill=(146, 102, 62, 255), outline=OUTLINE,
                            width=max(1, int(3.4 * S)))
        d.rounded_rectangle([D(330), D(560), D(664), D(712)], radius=D(22),
                            fill=(52, 199, 110, 255), outline=OUTLINE,
                            width=max(1, int(4.4 * S)))
        f1 = ImageFont.truetype(FONT_B, int(47 * S))
        d.text((D(497), D(612)), "CHỈ ĐƯỜNG", font=f1, fill=(255, 255, 255, 255),
               anchor="mm", stroke_width=2, stroke_fill=(24, 110, 62, 255))
        f2 = ImageFont.truetype(FONT_B, int(33 * S))
        d.text((D(497), D(668)), "VẸT • TỚI RỒI!", font=f2,
               fill=(255, 246, 200, 255), anchor="mm")
        st.parrot(497, 562, 216, flap=math.sin(t * 13) * 0.8, beak=vet_talk(),
                  tilt=math.sin(t * 3.4) * 8)
        st.sound_waves(560, 430, t, col=(52, 180, 100), r0=40)
        # khach qua duong dung nghe
        st.person("khach", 168, 1118, 412, expr="ngac", blink=blink(t, 1.6),
                  hand_l=(-0.30, 0.46), hand_r=(0.38, 0.80), look=0.85)
        st.scooter((238, 1142), 300, wheel=0.4, tint=(64, 184, 110))
        st.bubble(438, 352, "AI CẦN CHỈ ĐƯỜNG?", t, col=(214, 250, 220),
                  tail=(0, 44), fsize=38, pop=seg(u, 0.1, 0.3, "back"))
        cam = (375, 710, lerp(1.0, 1.14, u))

    else:  # 20 ket tap
        sign_back(length=240, px=86, by=538, gy=900)
        # bien dich vu nho ben phai + vet tien doan
        d.rounded_rectangle([D(566), D(712), D(592), D(1040)], radius=D(7),
                            fill=(146, 102, 62, 255), outline=OUTLINE,
                            width=max(1, int(3 * S)))
        d.rounded_rectangle([D(478), D(600), D(688), D(718)], radius=D(18),
                            fill=(52, 199, 110, 255), outline=OUTLINE,
                            width=max(1, int(4 * S)))
        f1 = ImageFont.truetype(FONT_B, int(36 * S))
        d.text((D(583), D(644)), "CHỈ ĐƯỜNG", font=f1, fill=(255, 255, 255, 255),
               anchor="mm")
        f2 = ImageFont.truetype(FONT_B, int(28 * S))
        d.text((D(583), D(684)), "TỚI RỒI!", font=f2, fill=(255, 246, 200, 255),
               anchor="mm")
        st.parrot(583, 602, 176, flap=math.sin(t * 14) * 0.85, beak=vet_talk(),
                  tilt=math.sin(t * 3) * 8)
        bob = abs(math.sin(t * 12)) * 5
        go = seg(t, t0 + 3.4, t1, "in") * 130
        st.rider("bap", 132 + go * 0.7, 1038, 242, expr="tit", wheel=wheel,
                 bob=-bob, hand_up=wave(base=(-0.36, 0.92)))
        st.rider("na", 478 + go * 0.85, 1096, 296, expr="tit", wheel=wheel,
                 bob=-bob, hand_up=wave(base=(0.36, 0.94)))
        info = st.rider("tu", 282 + go, 1145, 356, expr="tit", wheel=wheel,
                        bob=-bob, hand_up=wave(base=(0.38, 0.98)))
        bx, by = info["basket"]
        st.basket(bx, by, 150, lid_open=0.5)
        st.walkie(bx, by - 34, 76, t=t, shake=0.0)
        cam = (360, 725, lerp(1.10, 1.0, u))

    img = apply_camera(st.img, cam)
    img = draw_overlays(img, t, sc)
    return img.convert("RGB")


def apply_camera(img, cam):
    cx, cy, zoom = cam
    if zoom <= 1.001:
        return img
    cw, ch = W / zoom, H / zoom
    x0 = clamp(D(cx) - cw / 2, 0, W - cw)
    y0 = clamp(D(cy) - ch / 2, 0, H - ch)
    crop = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return crop.resize((W, H), Image.LANCZOS)


def wrap_text(d, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_overlays(img, t, sc):
    d = ImageDraw.Draw(img, "RGBA")
    if t < 5.0:
        f = ImageFont.truetype(FONT_B, 15)
        txt = "XE12 • Đường tắt dài nhất thế giới — bản chờ giọng TTS"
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
    if t > 161.4:
        k = clamp((t - 161.4) / 1.2)
        f = ImageFont.truetype(FONT_B, 34)
        txt = "HẾT TẬP XE12"
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle([(W - tw) / 2 - 20, 58, (W + tw) / 2 + 20, 118],
                            radius=20, fill=(13, 148, 138, int(225 * k)),
                            outline=(255, 255, 255, int(220 * k)), width=3)
        d.text(((W - tw) / 2, 70), txt, font=f, fill=(255, 255, 255, int(255 * k)))
        f2 = ImageFont.truetype(FONT_B, 17)
        txt2 = "Ai hỏi “sắp tới chưa”, qua chỗ vẹt nhé!"
        tw2 = d.textlength(txt2, font=f2)
        d.text(((W - tw2) / 2, 128), txt2, font=f2, fill=(255, 255, 255, int(255 * k)),
               stroke_width=2, stroke_fill=(20, 40, 60, int(220 * k)))
    return img


# ---------------------------------------------------------------- am thanh synth
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(12)

    def add(sig, t0, gain=1.0):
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

    def noise(dur, gain=0.25, lp=40, decay=None, sweep=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if sweep:
            out = np.zeros(length)
            csum = np.concatenate([[0], np.cumsum(sig)])
            for i in range(length):
                k = max(1, int(lerp(sweep[0], sweep[1], i / length)))
                lo = max(0, i - k)
                out[i] = (csum[i + 1] - csum[lo]) / (i + 1 - lo) * math.sqrt(k)
            sig = out
        elif lp > 1:
            sig = np.convolve(sig, np.ones(lp) / lp, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def engine(t0, dur, f0, f1, gain=0.26):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.16 * np.sin(4 * ph)
        sig *= 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * tt)
        sig += np.convolve(rng.standard_normal(length), np.ones(24) / 24, mode="same") * 0.32
        add(sig * env(length, 0.03) * gain, t0)

    def honk(t0, gain=0.22, count=2):
        for i in range(count):
            add(tone(740, 720, 0.15, gain, "square"), t0 + i * 0.21)
            add(tone(925, 905, 0.15, gain * 0.55, "square"), t0 + i * 0.21)

    def boing(t0, gain=0.32, up=True):
        add(tone(160, 540, 0.34, gain, "sine", decay=0.16) if up
            else tone(430, 130, 0.30, gain, "sine", decay=0.13), t0)

    def thump(t0, gain=0.36, freq=82):
        add(tone(freq, freq * 0.55, 0.16, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.32, lp=30, decay=0.03), t0)

    def ting(t0, gain=0.16, freq=1568):
        add(tone(freq, freq, 0.5, gain, "sine", decay=0.22), t0)
        add(tone(freq * 1.5, freq * 1.5, 0.35, gain * 0.5, "sine", decay=0.16), t0)

    def arp(t0, notes, gap=0.13, gain=0.15, kind="pluck"):
        for i, f in enumerate(notes):
            add(tone(f, f, 0.34, gain, kind, decay=0.20), t0 + i * gap)

    def creak(t0, dur=1.6, gain=0.16):
        """Go keo ket: saw truot cham + rung."""
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 130 + 90 * tt / dur + 26 * np.sin(2 * np.pi * 7 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (2 * (ph / (2 * np.pi) % 1) - 1) * 0.5 + 0.4 * np.sin(ph)
        sig *= 0.55 + 0.45 * np.sin(2 * np.pi * 3.1 * tt)
        add(sig * env(length, 0.06) * gain, t0)

    def rumble(t0, dur=1.1, gain=0.30):
        """Duong moc ram ram: tram + da lan."""
        add(tone(58, 42, dur, gain, "sine", decay=dur * 0.7), t0)
        add(noise(dur, gain * 0.55, sweep=(70, 16)), t0)
        for i in range(3):
            thump(t0 + 0.12 + i * dur / 3.2, gain * 0.8, 66)

    def chirp(t0, gain=0.17, up=True, count=2):
        """Tieng vet/chim keu (SFX chim that chat, khong gia thoai)."""
        for i in range(count):
            if up:
                add(tone(2100, 3200, 0.13, gain, "sine", decay=0.07), t0 + i * 0.19)
                add(tone(4200, 6000, 0.10, gain * 0.35, "sine", decay=0.05), t0 + i * 0.19)
            else:
                add(tone(3200, 1900, 0.15, gain, "sine", decay=0.08), t0 + i * 0.21)

    def static_burst(t0, dur=0.7, gain=0.13):
        """Re bo dam + bip mo kenh (tieng may, khong gia giong nguoi)."""
        add(noise(dur, gain, lp=3, decay=dur * 0.8), t0)
        add(tone(1560, 1560, 0.09, gain * 0.8, "square", decay=0.05), t0)
        add(tone(1170, 1170, 0.09, gain * 0.7, "square", decay=0.05), t0 + dur - 0.12)

    def brake(t0, dur=0.8):
        add(tone(2400, 1500, dur, 0.10, "sine", decay=dur * 0.6), t0)
        add(noise(dur, 0.12, sweep=(8, 60)), t0)

    def whistle(t0, dur=1.6):
        length = int(dur * SR)
        tt = np.arange(length) / SR
        f = 1500 + 420 * np.sin(2 * np.pi * 2.6 * tt)
        ph = 2 * np.pi * np.cumsum(f) / SR
        add(np.sin(ph) * env(length, 0.05) * 0.075, t0)

    def stomach(t0):
        for i in range(3):
            add(tone(96 - i * 12, 58, 0.34, 0.30, "sine", decay=0.16), t0 + i * 0.42)
            add(noise(0.22, 0.10, lp=36, decay=0.10), t0 + i * 0.42)

    # ---------- nhac nen theo doan (C-G-Am-F, doi tempo/tam trang)
    # mood: 0 nhe, 1 vui, 2 don, 3 cang, 4 xiec
    sections = [(0, 21, 112, 0.85, 1), (21, 39, 126, 0.95, 2), (39, 56, 104, 0.75, 0),
                (56, 82, 130, 0.95, 2), (82, 99, 138, 1.0, 4), (99, 108, 96, 0.65, 0),
                (108, 125, 128, 1.0, 1), (125, 141, 100, 0.70, 0),
                (141, 149, 92, 0.70, 3), (149, 165, 120, 0.92, 1)]
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7),
              (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    roots = [130.8, 98.0, 110.0, 87.3]
    penta = [523.3, 587.3, 659.3, 784.0, 880.0, 1046.5]
    mel_rng = np.random.default_rng(7)
    for (ts, te, bpm, gain, mood) in sections:
        beat = 60.0 / bpm
        bar = beat * 4
        tcur, bar_i = ts, 0
        while tcur < te - 0.2:
            ci = bar_i % 4
            for f in chords[ci]:
                add(tone(f, f, min(bar, te - tcur), 0.055 * gain, "sine"), tcur)
            for b in range(4):
                tb = tcur + b * beat
                if tb >= te:
                    break
                add(tone(roots[ci] * (2 if b == 3 and mood >= 2 else 1), roots[ci],
                         beat * 0.9, 0.20 * gain, "pluck", decay=beat * 0.6), tb)
                if mood != 3:
                    thump(tb, 0.30 * gain if b in (0, 2) else 0.16 * gain, 68)
                    add(noise(0.05, 0.10 * gain, lp=2, decay=0.02), tb + beat / 2)
                else:
                    thump(tb, 0.34 * gain, 55)
            if mood != 3:
                steps_n = 8 if mood >= 2 else 4
                for s_i in range(steps_n):
                    tm = tcur + s_i * bar / steps_n
                    if tm >= te or mel_rng.random() < 0.30:
                        continue
                    f = penta[int(mel_rng.integers(0, len(penta)))]
                    if mood == 4:
                        f *= 1.189 if s_i % 2 else 1.0
                    add(tone(f, f, bar / steps_n * 0.95, 0.105 * gain, "pluck",
                             decay=0.22), tm)
            else:
                add(tone(392, 466, bar * 0.95, 0.09 * gain, "saw"), tcur)
            tcur += bar
            bar_i += 1

    # ---------- SFX theo canh
    creak(0.55, 2.0, 0.18)                       # 1 bien keo dai
    boing(2.55, 0.24)
    add(noise(8.0, 0.07, sweep=(90, 40)), 3.2)   # 2 gio deo
    chirp(4.2, 0.10, up=True, count=3)
    chirp(8.6, 0.09, up=False, count=2)
    arp(12.4, [523, 659, 784], 0.15, 0.12)       # 3 quyet tam
    thump(16.0, 0.30, 80)
    engine(21.2, 1.2, 56, 128, 0.30)             # 4 de may xuat phat
    engine(22.4, 8.2, 118, 132, 0.24)
    whistle(24.0, 2.2)
    honk(29.4, 0.16, count=1)
    chirp(36.5, 0.13, up=True, count=2)          # 5 Bap hoi -> duong moc
    rumble(36.7, 1.4, 0.34)
    creak(36.7, 1.2, 0.13)
    brake(39.3, 0.9)                             # 6 phanh ket
    thump(40.2, 0.36, 72)
    ting(41.0, 0.15, 1318)                       # bien km nhay
    add(noise(0.5, 0.14, lp=6, decay=0.2), 48.6)  # 7 phat the sot soat
    arp(50.0, [784, 659, 523], 0.16, 0.10)
    for tk in (58.0, 60.5, 63.0):                # 8 bo dam hoi 3 lan
        static_burst(tk - 0.35, 0.8, 0.14)
        rumble(tk + 0.15, 1.0, 0.28)
        ting(tk + 0.3, 0.11, 1568)
    for tk in (68.0, 71.0):                      # 9 tat khong duoc
        static_burst(tk - 0.3, 0.7, 0.13)
        rumble(tk + 0.15, 0.9, 0.26)
    add(noise(0.6, 0.16, sweep=(50, 10)), 75.2)  # 10 mo gio xe
    boing(75.8, 0.30)
    chirp(76.0, 0.18, up=True, count=3)
    arp(77.2, [988, 1175, 1318], 0.14, 0.12)
    for tk in (84.0, 87.0):                      # 11 vet hoi, km nhay
        chirp(tk - 0.2, 0.19, up=True, count=3)
        rumble(tk + 0.2, 1.1, 0.30)
        for i in range(4):
            ting(tk + 0.25 + i * 0.16, 0.10, 1318 + i * 180)
    boing(90.6, 0.28, up=False)                  # 12 roi ren
    chirp(93.0, 0.15, up=True, count=2)
    chirp(96.4, 0.15, up=False, count=2)
    arp(99.5, [523, 659], 0.3, 0.11)             # 13 day cham rai
    ting(102.5, 0.13)
    ting(105.5, 0.13, 1760)
    chirp(108.6, 0.20, up=True, count=4)         # 14 vet keu toi roi
    add(noise(4.6, 0.20, sweep=(14, 80)), 109.2)  # duong co vu vu
    creak(109.4, 2.6, 0.12)
    arp(110.0, [523, 659, 784, 1046, 1318], 0.16, 0.16)
    for tk in (109.5, 111.0, 112.5, 114.0):
        ting(tk, 0.12, 1568)
    engine(116.2, 4.6, 82, 140, 0.28)            # 15 phong toi dich
    honk(120.6, 0.20)
    chirp(121.2, 0.16, up=True, count=3)
    arp(122.4, [784, 988, 1175, 1568], 0.15, 0.14)
    add(noise(2.6, 0.10, sweep=(24, 70)), 126.2)  # 16 rot tra
    chirp(128.0, 0.10, up=True, count=2)
    ting(131.2, 0.12, 2093)
    stomach(134.0)                               # 17 bung keu
    stomach(137.6)
    chirp(139.4, 0.11, up=False, count=2)
    arp(141.6, [392, 523, 659, 784], 0.22, 0.13)  # 18 tuyen the
    thump(144.8, 0.32, 76)
    chirp(149.6, 0.18, up=True, count=4)         # 19 vet chi duong
    arp(152.0, [659, 784, 988], 0.15, 0.12)
    chirp(155.4, 0.16, up=True, count=3)
    honk(158.6, 0.24)                            # 20 coi bip ket tap
    engine(159.4, 4.4, 78, 136, 0.26)
    chirp(160.2, 0.17, up=True, count=3)
    arp(161.6, [659, 784, 988, 784], 0.16, 0.13)
    for f in (523.3, 659.3, 784.0, 1046.5):
        add(tone(f, f, 2.6, 0.13, "pluck", decay=1.1), 162.4)

    fade = int(0.25 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    mix *= 0.94 / max(1e-6, np.abs(mix).max())
    stereo = np.stack([mix, mix * 0.985], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------- SRT / thumbnail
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
    st = Stage(bg_base("fork"))
    d = st.d
    clouds(d, 3.0)
    draw_winding_road(d, 7, 1.0, 3.0)
    # bien keo dai vuot khung phai
    st.sign_shortcut(84, 1020, 488, 430, 3.0, wobble=0.6)
    st.parrot(548, 512, 172, flap=0.7, beak=0.85, tilt=-6)
    st.km_sign(650, 1112, 9, 0.5, scale=0.72)
    st.tu(228, 1186, 520, expr="ngac", hand_l=(-0.34, 0.42),
          hand_r=(0.44, 0.78), look=0.9, blink=0.0, scarf=0.4)
    st.person("na", 492, 1186, 430, expr="ngac", hand_l=(-0.40, 0.66),
              hand_r=(0.34, 0.86), look=-0.7)
    st.sparkles(500, 500, 1.3, n=8, rad=104)
    img = st.img.resize((1080, 1920), Image.LANCZOS).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([36, 40, 1044, 420], radius=44, fill=(16, 20, 34, 255),
                        outline=(255, 214, 64, 255), width=6)
    f1 = ImageFont.truetype(FONT_B, 104)
    for i, (txt, col) in enumerate((("ĐƯỜNG TẮT", (255, 214, 64)),
                                    ("DÀI NHẤT", (255, 255, 255)),
                                    ("THẾ GIỚI!", (110, 230, 150)))):
        tw = d.textlength(txt, font=f1)
        d.text(((1080 - tw) / 2, 56 + i * 122), txt, font=f1, fill=col,
               stroke_width=5, stroke_fill=(20, 26, 40))
    f2 = ImageFont.truetype(FONT_B, 54)
    d.rounded_rectangle([36, 444, 286, 530], radius=28, fill=(232, 64, 64, 255),
                        outline=(255, 255, 255, 255), width=5)
    d.text((66, 458), "XE12", font=f2, fill=(255, 255, 255))
    f3 = ImageFont.truetype(FONT_B, 46)
    txt = "Hỏi là đường dài thêm?!"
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
            [1.8, 7, 16, 26, 37.5, 43, 52, 61, 69, 77, 86, 94, 103, 112, 120,
             129, 137, 145, 154, 162]
        print(make_stills(sys.argv[2], times))
    elif what == "segment":
        print(render_segment(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]))
    elif what == "audio":
        print(synth_audio(sys.argv[2]))
    elif what == "thumb":
        print(make_thumbnail(sys.argv[2]))
    elif what == "srt":
        print(write_srt(sys.argv[2]))
