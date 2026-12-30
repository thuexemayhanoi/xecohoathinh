"""Nhân vật phụ XE01: Na, Bắp, Thợ cắt tóc, Khách đứng + đạo cụ chổi/hộp bánh/kéo/kính lúp.
Cùng hệ toạ độ với tu.py: x [-0.5,0.5], y 0 đất -> 1 đỉnh đầu, nhân chiều cao px.
"""
import math
from PIL import Image, ImageDraw
from tu import Ctx, OUTLINE, SKIN, SKIN_SH, HAIR, HAIR_HI, BLUSH, MOUTH_IN, TONGUE

SS = 2

DESIGNS = {
    # top, top_sh, pants, shoe, hair_style, chubby, skin
    "na":   dict(top=(150, 110, 230, 255), top_sh=(122, 84, 196, 255),
                 pants=(52, 84, 150, 255), shoe=(255, 110, 160, 255),
                 hair="ponytail", chubby=0.92, skin=(255, 214, 182, 255)),
    "bap":  dict(top=(255, 138, 42, 255), top_sh=(232, 108, 22, 255),
                 pants=(84, 140, 84, 255), shoe=(255, 255, 255, 255),
                 hair="tuft_small", chubby=1.28, skin=(255, 206, 170, 255)),
    "tho":  dict(top=(72, 160, 200, 255), top_sh=(50, 128, 166, 255),
                 pants=(70, 66, 78, 255), shoe=(90, 60, 40, 255),
                 hair="grey", chubby=1.05, skin=(248, 190, 150, 255)),
    "khach": dict(top=(64, 184, 110, 255), top_sh=(44, 150, 86, 255),
                  pants=(52, 64, 96, 255), shoe=(240, 240, 240, 255),
                  hair="tuft_big", chubby=1.0, skin=(255, 201, 163, 255)),
}


def _face(c, expr, blink, look_dx, glasses=False, mustache=False, chubby=1.0):
    eyes = [(-0.105, 0.815, 0.052), (0.105, 0.815, 0.052)]
    for (ex, ey, er) in eyes:
        side = 1 if ex >= 0 else -1
        bw = er * 1.5
        if expr == "ngac":
            y0 = ey + er + 0.052
            pts = [(ex - bw, y0 - 0.01), (ex, y0 + 0.02), (ex + bw, y0 - 0.01)]
        elif expr == "lo":
            pts = [(ex - side * bw, ey + er + 0.042), (ex + side * bw, ey + er + 0.004)]
        else:
            y0 = ey + er + 0.034
            pts = [(ex - bw, y0), (ex, y0 + 0.016), (ex + bw, y0)]
        c.line(pts, HAIR, 0.024)
        if expr == "tit" or blink > 0.5:
            c.arc(ex - er, ey - er * 0.8, ex + er, ey + er * 0.9, 200, 340, OUTLINE, 0.019)
        else:
            r = er * (1.28 if expr == "ngac" else 1.0)
            c.ellipse(ex - r * 0.82, ey - r, ex + r * 0.82, ey + r, (255, 255, 255, 255), ow=0.009)
            px = ex + look_dx * 0.02
            py = ey - (0.012 if expr == "ngac" else 0.0)
            pr = r * (0.42 if expr == "ngac" else 0.5)
            c.ellipse(px - pr, py - pr, px + pr, py + pr, (30, 32, 42, 255), outline=False)
            c.ellipse(px - pr * 0.35, py + pr * 0.25, px + pr * 0.25, py + pr * 0.85,
                      (255, 255, 255, 255), outline=False)
        if glasses:
            c.ellipse(ex - 0.085, ey - 0.085, ex + 0.085, ey + 0.085, None, ow=0.014)
    if glasses:
        c.line([(-0.02, 0.825), (0.02, 0.825)], OUTLINE, 0.014)
        c.line([(-0.19, 0.83), (-0.25, 0.85)], OUTLINE, 0.012)
        c.line([(0.19, 0.83), (0.25, 0.85)], OUTLINE, 0.012)
    c.arc(-0.02, 0.735, 0.028, 0.775, 300, 130, SKIN_SH, 0.014)
    for sgn in (-1, 1):
        bx = sgn * 0.17 * min(chubby, 1.15)
        c.ellipse(bx - 0.048, 0.71, bx + 0.048, 0.755, BLUSH, outline=False)
    if mustache:
        c.poly([(-0.11, 0.715), (-0.02, 0.735), (0.0, 0.71), (0.02, 0.735),
                (0.11, 0.715), (0.07, 0.685), (0.0, 0.695), (-0.07, 0.685)],
               (90, 92, 104, 255))
    if expr == "ngac":
        c.ellipse(-0.04, 0.64, 0.04, 0.72, MOUTH_IN)
        c.ellipse(-0.025, 0.643, 0.025, 0.678, TONGUE, outline=False)
    elif expr == "lo":
        pts = [(-0.045 + i * 0.015, 0.678 + (0.01 if i % 2 else -0.01)) for i in range(7)]
        c.line(pts, OUTLINE, 0.018)
    elif expr == "tit":
        c.arc(-0.075, 0.64, 0.075, 0.735, 15, 165, OUTLINE, 0.02)
    else:
        c.poly([(-0.085, 0.705), (0.095, 0.72), (0.06, 0.64), (-0.02, 0.625), (-0.07, 0.66)],
               MOUTH_IN)
        c.poly([(-0.078, 0.702), (0.088, 0.716), (0.07, 0.682), (-0.055, 0.675)],
               (255, 255, 255, 255), outline=False)
        c.ellipse(-0.03, 0.625, 0.045, 0.66, TONGUE, outline=False)


def draw_person(kind, height, expr="cuoi", hand_l=None, hand_r=None, blink=0.0,
                look_dx=0.0, leg_swing=0.0, squash=1.0, hair_wiggle=0.0):
    d = DESIGNS[kind]
    H = height
    W = int(H * 1.36)
    CH = int(H * 1.42)
    img = Image.new("RGBA", (W * SS, CH * SS), (0, 0, 0, 0))
    c = Ctx(img, W * SS / 2, (CH - 0.03 * H) * SS, H * SS)
    ch = d["chubby"]
    skin = d["skin"]
    torso_w = 0.40 * ch
    head_w = 0.52 * (0.96 + 0.10 * (ch - 1))

    def arm(shoulder, hand, sleeve, elbow_out):
        if hand[1] > 0.85:
            elbow = (shoulder[0] + (0.21 if elbow_out > 0 else -0.21), 0.60)
        else:
            elbow = ((shoulder[0] + hand[0]) / 2 + elbow_out,
                     (shoulder[1] + hand[1]) / 2 - 0.035)
        c.limb([shoulder, elbow], sleeve, 0.105 * ch)
        c.limb([elbow, hand], sleeve, 0.09 * ch)
        c.ellipse(hand[0] - 0.045, hand[1] - 0.05, hand[0] + 0.045, hand[1] + 0.045, skin)

    sh_l = (-torso_w / 2 + 0.01, 0.545)
    sh_r = (torso_w / 2 - 0.01, 0.545)
    hl = hand_l if hand_l is not None else (-0.30 * ch, 0.345)
    hr = hand_r if hand_r is not None else (0.30 * ch, 0.345)

    # tóc đuôi ngựa sau lưng (Na)
    if d["hair"] == "ponytail":
        wig = hair_wiggle * 0.02
        c.poly([(-0.16, 0.99), (-0.30 - wig, 0.86), (-0.34 - wig, 0.52),
                (-0.24, 0.44), (-0.17, 0.62), (-0.13, 0.88)], HAIR)
        c.ellipse(-0.27, 0.92, -0.15, 1.02, (255, 110, 160, 255))

    arm(sh_l, hl, d["top_sh"], -0.075)

    # chân + giày
    sw = leg_swing
    for sgn in (-1, 1):
        hip = (sgn * 0.105 * ch, 0.35)
        knee = (sgn * 0.115 * ch + sw * 0.05 * sgn, 0.20)
        ankle = (sgn * 0.12 * ch + sw * 0.09 * sgn, 0.075)
        c.limb([hip, knee, ankle], d["pants"], 0.135 * ch)
        c.rrect(ankle[0] - 0.075, 0.012, ankle[0] + 0.095, 0.085, 0.032, d["shoe"])
        c.rrect(ankle[0] - 0.078, 0.0, ankle[0] + 0.098, 0.032, 0.014,
                (255, 255, 255, 255))

    # thân
    tw = torso_w / 2
    c.rrect(-tw - 0.015, 0.325, tw + 0.015, 0.605, 0.07, d["top"])
    c.rrect(-tw - 0.015, 0.325, -tw + 0.05, 0.605, 0.05, d["top_sh"], outline=False)
    if kind == "na":  # túi hoodie + dây rút
        c.rrect(-0.09, 0.36, 0.09, 0.45, 0.02, d["top_sh"])
        c.line([(-0.04, 0.58), (-0.05, 0.50)], (255, 255, 255, 255), 0.014)
        c.line([(0.04, 0.58), (0.05, 0.50)], (255, 255, 255, 255), 0.014)
        c.ellipse(-0.035, 0.485, 0.035, 0.545, (255, 214, 64, 255))  # huy hiệu sao
    elif kind == "bap":  # hình bánh trên áo
        c.ellipse(-0.085, 0.42, 0.085, 0.56, (255, 240, 205, 255))
        c.ellipse(-0.03, 0.52, 0.03, 0.58, (232, 64, 64, 255))
        c.line([(-0.07, 0.47), (0.07, 0.47)], (255, 150, 180, 255), 0.02)
    elif kind == "tho":  # tạp dề
        c.poly([(-0.13, 0.58), (0.13, 0.58), (0.17, 0.33), (-0.17, 0.33)],
               (245, 240, 228, 255))
        c.rrect(-0.08, 0.36, 0.08, 0.45, 0.015, (226, 216, 196, 255))
        c.line([(-0.13, 0.58), (-0.17, 0.33)], (200, 188, 164, 255), 0.014)
        c.line([(0.13, 0.58), (0.17, 0.33)], (200, 188, 164, 255), 0.014)
    elif kind == "khach":
        c.line([(-tw, 0.50), (tw, 0.50)], (255, 255, 255, 220), 0.03)
    c.rrect(-tw - 0.005, 0.315, tw + 0.005, 0.365, 0.02, d["pants"])

    # đầu
    hw = head_w / 2
    for sgn in (-1, 1):
        c.ellipse(sgn * hw - 0.045, 0.745, sgn * hw + 0.045, 0.845, skin)
    c.rrect(-hw, 0.605, hw, 1.0, 0.16, skin)
    # tóc
    wig = hair_wiggle * 0.02
    if d["hair"] == "ponytail":
        for sgn in (-1, 1):  # lọn tóc dài hai bên mặt
            c.poly([(sgn * hw, 0.99), (sgn * (hw - 0.085), 0.97),
                    (sgn * (hw - 0.045), 0.66), (sgn * (hw + 0.015), 0.60),
                    (sgn * hw, 0.80)], HAIR)
        c.poly([(-hw, 0.90), (-hw, 1.0), (hw, 1.0), (hw, 0.90),
                (0.14, 0.955), (0.0, 0.925), (-0.14, 0.955)], HAIR)
        c.line([(-0.16, 0.97), (0.05, 0.945)], HAIR_HI, 0.016)
        # nơ hồng trên đỉnh lệch phải
        c.poly([(0.17, 1.0), (0.27, 1.07), (0.27, 0.96)], (255, 110, 160, 255))
        c.poly([(0.17, 1.0), (0.08, 1.08), (0.09, 0.95)], (255, 140, 185, 255))
        c.ellipse(0.145, 0.975, 0.195, 1.025, (232, 64, 120, 255))
    elif d["hair"] == "grey":
        for sgn in (-1, 1):
            c.poly([(sgn * hw, 0.99), (sgn * (hw - 0.09), 1.0),
                    (sgn * (hw - 0.03), 0.84), (sgn * hw, 0.80)],
                   (150, 152, 164, 255))
        c.arc(-0.16, 0.93, 0.16, 1.06, 20, 160, (170, 172, 184, 255), 0.02)
    elif d["hair"] in ("tuft_big", "tuft_small"):
        sc = 1.25 if d["hair"] == "tuft_big" else 0.7
        spikes = [(-0.13, 0.13, -0.16), (-0.07, 0.20, -0.07), (0.0, 0.24, 0.02),
                  (0.07, 0.21, 0.10), (0.13, 0.14, 0.18)]
        for (dx, hgt, tip) in spikes:
            bx = dx * sc
            tx = (dx + tip * 0.55) * sc + wig
            c.poly([(bx - 0.055 * sc, 0.975), (tx, 0.985 + hgt * sc),
                    (bx + 0.055 * sc, 0.975)], HAIR)
        c.rrect(-hw, 0.93, hw, 1.0, 0.05, HAIR)
        c.line([(-0.02, 1.0), (0.01 + wig, 1.16 * sc)], HAIR_HI, 0.015)
    _face(c, expr, blink, look_dx, glasses=(kind == "na"),
          mustache=(kind == "tho"), chubby=ch)
    arm(sh_r, hr, d["top"], 0.075)

    out = img.resize((W, CH), Image.LANCZOS)
    if squash != 1.0:
        nw = int(W * (2 - squash) ** 0.5)
        nh = int(CH * squash)
        resized = out.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (W, CH), (0, 0, 0, 0))
        canvas.alpha_composite(resized, ((W - nw) // 2, CH - nh))
        out = canvas

    def anchor(u, v):
        return (int(W / 2 + u * H), int(CH - 0.03 * H - v * H))

    anchors = {"ground": anchor(0, 0), "head_top": anchor(0, 1.0),
               "hair_top": anchor(0, 1.28 if d["hair"] == "tuft_big" else 1.12),
               "hand_l": anchor(hl[0], hl[1]), "hand_r": anchor(hr[0], hr[1])}
    return out, anchors


def draw_broom_tuft(height=340):
    """Chổi dựng chỏm xù lên trên (như tóc dựng). Trả (img, anchors tuft_top/ground)."""
    H = height
    W = int(H * 0.62)
    img = Image.new("RGBA", (W * SS, int(H * 1.06) * SS), (0, 0, 0, 0))
    c = Ctx(img, W * SS / 2, H * SS, H * SS)
    # cán
    c.limb([(0.0, 0.0), (0.0, 0.62)], (170, 116, 76, 255), 0.055)
    c.limb([(0.0, 0.0), (0.0, 0.62)], (196, 142, 92, 255), 0.03)
    # đai buộc
    c.rrect(-0.075, 0.58, 0.075, 0.68, 0.02, (13, 148, 138, 255))
    c.line([(-0.075, 0.63), (0.075, 0.63)], (255, 214, 64, 255), 0.014)
    # chỏm rơm xù
    for i in range(11):
        t = i / 10
        bx = -0.05 + t * 0.10
        tx = -0.24 + t * 0.48
        ty = 0.92 + 0.13 * math.sin(math.pi * t)
        col = (238, 198, 92, 255) if i % 2 == 0 else (222, 172, 66, 255)
        c.line([(bx, 0.66), ((bx + tx) / 2, 0.82), (tx, ty)], col, 0.034)
    for i in range(7):
        t = i / 6
        tx = -0.17 + t * 0.34
        c.line([(0, 0.68), (tx, 1.02 + 0.05 * math.sin(math.pi * t))],
               (246, 214, 120, 255), 0.026)
    out = img.resize((W, int(H * 1.06)), Image.LANCZOS)
    return out, {"ground": (W // 2, H), "tuft_top": (W // 2, int(H - 1.03 * H) + 6)}


def draw_cake_box(w=150):
    H = int(w * 0.78)
    img = Image.new("RGBA", (w * SS, H * SS), (0, 0, 0, 0))
    c = Ctx(img, w * SS / 2, H * SS, w * SS)
    c.rrect(-0.46, 0.02, 0.46, 0.62, 0.05, (255, 182, 213, 255))
    c.rrect(-0.50, 0.58, 0.50, 0.76, 0.05, (255, 130, 180, 255))
    c.rrect(-0.07, 0.02, 0.07, 0.76, 0.02, (255, 255, 255, 255), outline=False)
    c.ellipse(-0.16, 0.30, 0.16, 0.52, (255, 240, 205, 255))
    c.ellipse(-0.045, 0.44, 0.045, 0.53, (232, 64, 64, 255))
    out = img.resize((w, H), Image.LANCZOS)
    return out


def draw_scissors(w=90, open_k=0.5):
    H = int(w * 1.1)
    img = Image.new("RGBA", (w * SS, H * SS), (0, 0, 0, 0))
    c = Ctx(img, w * SS / 2, H * SS, w * SS)
    a = 0.18 + 0.30 * open_k
    for sgn in (-1, 1):
        tip = (sgn * a, 1.02)
        c.poly([(-sgn * 0.05, 0.38), tip, (sgn * 0.02, 0.36)],
               (205, 216, 228, 255))
        c.ellipse(sgn * 0.16 - 0.13, 0.02, sgn * 0.16 + 0.13, 0.34,
                  (0, 0, 0, 0), ow=0.045)
        c.line([(sgn * 0.10, 0.30), (0, 0.42)], (150, 160, 175, 255), 0.04)
    c.ellipse(-0.045, 0.375, 0.045, 0.465, (255, 198, 26, 255))
    return img.resize((w, H), Image.LANCZOS)


def draw_magnifier(w=110):
    img = Image.new("RGBA", (w * SS, int(w * 1.35) * SS), (0, 0, 0, 0))
    c = Ctx(img, w * SS / 2, int(w * 1.35) * SS, w * SS)
    c.limb([(0.10, 0.42), (0.34, 0.02)], (120, 78, 52, 255), 0.09)
    c.ellipse(-0.42, 0.48, 0.42, 1.32, (190, 235, 245, 110), ow=0.055)
    c.arc(-0.30, 0.62, 0.18, 1.10, 120, 240, (255, 255, 255, 220), 0.05)
    return img.resize((w, int(w * 1.35)), Image.LANCZOS)
