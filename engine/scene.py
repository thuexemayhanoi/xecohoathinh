"""Bối cảnh sân tiệm cắt tóc XE01 (PIL, CPU).

Khung thiết kế 720x1280 (dọc). render_background vẽ ở 2x rồi thu nhỏ.
Layout trả về các điểm neo: cổng, đầu khách, đỉnh chổi, vị trí Tú/khách.
Khách tóc dựng vẽ riêng (draw_customer) để đổi biểu cảm/nhấp nháy.
"""
import math
from PIL import Image, ImageDraw, ImageFont

SS = 2
OUTLINE = (38, 42, 54, 255)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def layout(w=720, h=1280):
    sx, sy = w / 720, h / 1280
    return {
        "tu_ground": (int(252 * sx), int(1184 * sy)),
        "tu_height": int(472 * sy),
        "customer_ground": (int(518 * sx), int(1064 * sy)),
        "customer_height": int(362 * sy),   # chiều cao khi ngồi tính từ đất
        "gate": (int(648 * sx), int(700 * sy)),
        "broom_top": (int(64 * sx), int(880 * sy)),
        "broom_base": (int(34 * sx), int(1142 * sy)),
        "ground_y": int(792 * sy),
    }


def _font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)


def render_background(w=720, h=1280):
    img = Image.new("RGB", (w * SS, h * SS), (135, 206, 250))
    d = ImageDraw.Draw(img, "RGBA")
    s = SS * w / 720  # hệ số từ toạ độ thiết kế 720x1280

    def X(u):
        return u * s

    def Y(v):
        return v * s * (h / 1280) / (w / 720)

    def box(x0, y0, x1, y1):
        return [X(x0), Y(y0), X(x1), Y(y1)]

    def rr(x0, y0, x1, y1, r, fill, outline=None, ow=3):
        d.rounded_rectangle(box(x0, y0, x1, y1), radius=X(r), fill=fill,
                            outline=outline, width=int(ow * s) if outline else 1)

    def el(x0, y0, x1, y1, fill, outline=None, ow=3):
        d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
                  width=int(ow * s) if outline else 1)

    def poly(pts, fill, outline=None, ow=3):
        p = [(X(u), Y(v)) for u, v in pts]
        d.polygon(p, fill=fill)
        if outline:
            d.line(p + [p[0]], fill=outline, width=int(ow * s), joint="curve")

    def line(pts, fill, wdt=4):
        d.line([(X(u), Y(v)) for u, v in pts], fill=fill,
               width=int(wdt * s), joint="curve")

    # ---- trời: gradient + mặt trời + mây
    for i in range(64):
        t = i / 63
        col = (int(110 + 70 * t), int(195 + 40 * t), int(248 - 18 * t))
        d.rectangle([0, Y(810 * t), w * SS, Y(810 * (t + 1 / 64)) + 2], fill=col)
    el(596, 52, 686, 142, (255, 224, 92), OUTLINE, 3)
    for a in range(8):
        ang = a * math.pi / 4
        line([(641 + math.cos(ang) * 56, 97 + math.sin(ang) * 56),
              (641 + math.cos(ang) * 72, 97 + math.sin(ang) * 72)],
             (255, 196, 40), 6)
    for (cx, cy, sc) in [(120, 96, 1.0), (360, 64, 0.75), (540, 150, 0.6)]:
        for (dx, dy, r) in [(-52, 8, 34), (0, -12, 44), (52, 8, 36), (0, 14, 40)]:
            el(cx + (dx - r) * sc, cy + (dy - r * 0.62) * sc,
               cx + (dx + r) * sc, cy + (dy + r * 0.62) * sc,
               (255, 255, 255, 235))

    # ---- nhà tiệm cắt tóc
    rr(38, 300, 560, 800, 18, (255, 243, 214), OUTLINE, 4)          # tường
    poly([(18, 308), (300, 208), (580, 308)], (232, 92, 76), OUTLINE, 4)  # mái
    poly([(52, 300), (300, 222), (548, 300)], (245, 120, 96))
    rr(96, 322, 504, 404, 16, (13, 148, 138), OUTLINE, 4)           # biển hiệu
    rr(108, 332, 492, 394, 12, (17, 172, 160))
    txt = "TIỆM CẮT TÓC"
    f = _font(int(42 * s))
    tw = d.textlength(txt, font=f)
    d.text((X(300) - tw / 2, Y(334)), txt, font=f, fill=(255, 255, 255),
           stroke_width=int(2 * s), stroke_fill=(7, 110, 102))
    txt2 = "TÓC ĐẸP  •  XE XINH"
    f2 = _font(int(21 * s))
    tw2 = d.textlength(txt2, font=f2)
    d.text((X(300) - tw2 / 2, Y(380)), txt2, font=f2, fill=(255, 230, 140))
    # mái hiên sọc
    for i in range(9):
        col = (255, 198, 26) if i % 2 == 0 else (255, 255, 255)
        poly([(70 + i * 52, 428), (122 + i * 52, 428),
              (132 + i * 52, 478), (60 + i * 52, 478)], col, OUTLINE, 2)
    # cửa ra vào + kính
    rr(84, 500, 228, 800, 14, (120, 78, 52), OUTLINE, 4)
    rr(100, 520, 212, 676, 10, (178, 228, 240), OUTLINE, 3)
    line([(106, 660), (170, 536)], (255, 255, 255, 170), 9)
    line([(140, 664), (198, 552)], (255, 255, 255, 120), 6)
    el(196, 692, 220, 716, (255, 205, 66), OUTLINE, 3)
    rr(104, 716, 208, 784, 8, (146, 96, 64))
    # cửa sổ lớn + ghế / gương bên trong (bóng mờ)
    rr(262, 500, 516, 716, 14, (178, 228, 240), OUTLINE, 4)
    rr(262, 500, 516, 560, 14, (205, 240, 248))
    line([(389, 500), (389, 716)], OUTLINE, 4)
    line([(276, 700), (360, 530)], (255, 255, 255, 150), 10)
    line([(430, 700), (500, 560)], (255, 255, 255, 110), 7)
    # gương tròn + kéo lược trang trí trong cửa sổ
    el(300, 576, 372, 648, (196, 232, 244), OUTLINE, 3)
    line([(316, 636), (352, 588)], (255, 255, 255, 200), 7)
    el(428, 576, 500, 648, (196, 232, 244), OUTLINE, 3)
    line([(444, 636), (480, 588)], (255, 255, 255, 200), 7)
    # cột barber xoay sọc
    rr(528, 486, 562, 700, 16, (255, 255, 255), OUTLINE, 4)
    for i in range(6):
        y0 = 502 + i * 33
        poly([(532, y0 + 16), (558, y0), (558, y0 + 16), (532, y0 + 32)],
             (232, 64, 64) if i % 2 == 0 else (32, 116, 214))
    rr(528, 486, 562, 700, 16, None, OUTLINE, 4)
    el(524, 462, 566, 500, (255, 205, 66), OUTLINE, 3)
    rr(520, 700, 570, 724, 8, (58, 63, 74), OUTLINE, 3)

    # ---- hàng rào + cổng bên phải (mở)
    for x in range(566, 716, 30):
        rr(x, 560, x + 16, 800, 6, (146, 96, 64), OUTLINE, 2)
    rr(560, 606, 720, 630, 8, (170, 116, 76), OUTLINE, 3)
    rr(560, 716, 720, 740, 8, (170, 116, 76), OUTLINE, 3)
    # cánh cổng mở hé, nghiêng phối cảnh
    poly([(648, 566), (716, 606), (716, 812), (648, 800)],
         (232, 92, 76, 255), OUTLINE, 4)
    for i in range(4):
        x0 = 656 + i * 15
        line([(x0, 580 + i * 8), (x0, 798)], (196, 66, 54), 5)
    line([(648, 640), (716, 676)], (196, 66, 54), 7)
    line([(648, 736), (716, 760)], (196, 66, 54), 7)
    el(700, 700, 722, 722, (58, 63, 74), OUTLINE, 3)
    # cây sau cổng
    el(636, 430, 760, 566, (84, 184, 96), OUTLINE, 3)
    el(600, 470, 700, 576, (104, 204, 112))
    rr(676, 540, 700, 640, 8, (120, 78, 52), OUTLINE, 3)

    # ---- sân: nền gạch phối cảnh
    poly([(0, 792), (720, 792), (720, 1280), (0, 1280)], (240, 214, 178))
    poly([(0, 792), (720, 792), (720, 856), (0, 856)], (226, 196, 156))
    for i, y in enumerate([856, 940, 1044, 1172]):
        line([(0, y), (720, y)], (206, 172, 128), 4)
    for x in range(-2, 9):
        line([(360 + (x - 3) * 66, 792), (360 + (x - 3) * 150, 1280)],
             (206, 172, 128), 4)
    # thảm cỏ hai bên
    poly([(0, 792), (150, 792), (60, 1280), (0, 1280)], (120, 208, 116))
    poly([(720, 792), (612, 792), (700, 1280), (720, 1280)], (120, 208, 116))
    # chậu cây
    for (px, py, sc) in [(612, 820, 0.85)]:
        poly([(px - 34 * sc, py), (px + 34 * sc, py),
              (px + 24 * sc, py + 52 * sc), (px - 24 * sc, py + 52 * sc)],
             (214, 110, 72), OUTLINE, 3)
        for (dx, dy, r) in [(-24, -26, 26), (0, -44, 32), (24, -26, 26)]:
            el(px + (dx - r) * sc, py + (dy - r) * sc,
               px + (dx + r) * sc, py + (dy + r) * sc,
               (84, 184, 96), OUTLINE, 2)
        for (dx, dy) in [(-16, -40), (14, -52), (2, -24)]:
            el(px + dx * sc - 7, py + dy * sc - 7,
               px + dx * sc + 7, py + dy * sc + 7, (255, 120, 150), OUTLINE, 2)

    # ---- ghế cắt tóc (khách vẽ riêng đè lên)
    gx, gy = 518, 1064
    el(gx - 92, gy - 26, gx + 92, gy + 8, (0, 0, 0, 46))           # bóng
    rr(gx - 78, gy - 118, gx + 78, gy - 92, 12, (58, 63, 74), OUTLINE, 3)
    rr(gx - 16, gy - 96, gx + 16, gy - 30, 8, (150, 160, 175), OUTLINE, 3)
    el(gx - 62, gy - 40, gx + 62, gy - 6, (90, 98, 112), OUTLINE, 3)
    rr(gx - 96, gy - 196, gx - 66, gy - 168, 12, (58, 63, 74), OUTLINE, 3)
    rr(gx + 66, gy - 196, gx + 96, gy - 168, 12, (58, 63, 74), OUTLINE, 3)
    rr(gx - 82, gy - 300, gx + 82, gy - 108, 26, (232, 92, 76), OUTLINE, 4)
    rr(gx - 82, gy - 300, gx + 82, gy - 252, 24, (245, 120, 96))

    # ---- chổi dựng bên trái (đỉnh cán là chỗ xe đáp)
    bx0, by0 = 34, 1142
    bx1, by1 = 64, 880
    line([(bx0 + 14, by0 - 86), (bx1, by1)], (170, 116, 76), 15)
    line([(bx0 + 14, by0 - 86), (bx1, by1)], (196, 142, 92), 8)
    el(bx1 - 11, by1 - 11, bx1 + 11, by1 + 11, (232, 92, 76), OUTLINE, 3)
    # đầu chổi xoè
    for i in range(9):
        t = i / 8
        ex = bx0 - 44 + t * 104
        line([(bx0 + 12, by0 - 92), (ex, by0 + 6)],
             (238, 198, 92) if i % 2 == 0 else (222, 172, 66), 9)
    rr(bx0 - 6, by0 - 116, bx0 + 34, by0 - 82, 8, (13, 148, 138), OUTLINE, 3)
    el(bx0 - 58, by0 - 8, bx0 + 76, by0 + 16, (0, 0, 0, 40))

    return img.resize((w, h), Image.LANCZOS)


def draw_customer(height=430, expr="thuong", blink=0.0, bob=0.0,
                  hair_wiggle=0.0):
    """Khách ngồi ghế, tóc dựng cao, choàng khăn cắt tóc.
    height tính từ mặt đất tới đỉnh đầu (chưa gồm tóc dựng).
    Trả về (img, anchors): 'ground', 'hair_top', 'head_top'."""
    from tu import Ctx, OUTLINE, SKIN, SKIN_SH, HAIR, HAIR_HI, BLUSH, MOUTH_IN, TONGUE
    SS_L = 2
    W = int(height * 0.86)
    CH = int(height * 1.34)
    img = Image.new("RGBA", (W * SS_L, CH * SS_L), (0, 0, 0, 0))
    gy = (CH - 0.02 * height) * SS_L
    c = Ctx(img, W * SS_L / 2, gy, height * SS_L)
    b = bob * 0.012

    # chân thõng + giày
    for sgn in (-1, 1):
        c.limb([(sgn * 0.10, 0.30 + b), (sgn * 0.13, 0.16), (sgn * 0.13, 0.06)],
               (70, 96, 150, 255), 0.11)
        c.rrect(sgn * 0.13 - 0.07, 0.005, sgn * 0.13 + 0.085, 0.065, 0.028,
                (245, 245, 245, 255))
        c.rrect(sgn * 0.13 - 0.07, 0.04, sgn * 0.13 + 0.085, 0.068, 0.02,
                (232, 92, 76, 255), outline=False)
    # khăn choàng cắt tóc (thân)
    c.poly([(-0.13, 0.70 + b), (0.13, 0.70 + b), (0.265, 0.24),
            (-0.265, 0.24)], (64, 170, 220, 255))
    c.rrect(-0.265, 0.20, 0.265, 0.30, 0.05, (64, 170, 220, 255))
    for i, yy in enumerate([0.58, 0.46, 0.34]):
        hw_s = [0.145, 0.185, 0.225][i]
        c.line([(-hw_s, yy + b), (hw_s, yy + b)],
               (255, 255, 255, 200), 0.018)
    # tay thò ra vịn ghế / giơ lên khi ngạc nhiên
    if expr == "ngac":
        for sgn in (-1, 1):
            c.limb([(sgn * 0.20, 0.52 + b), (sgn * 0.34, 0.66 + b),
                    (sgn * 0.38, 0.82 + b)], SKIN, 0.062)
            c.ellipse(sgn * 0.38 - 0.04, 0.78 + b, sgn * 0.38 + 0.04,
                      0.87 + b, SKIN)
    else:
        for sgn in (-1, 1):
            c.limb([(sgn * 0.22, 0.48 + b), (sgn * 0.30, 0.36 + b)], SKIN, 0.062)
            c.ellipse(sgn * 0.30 - 0.04, 0.315 + b, sgn * 0.30 + 0.04,
                      0.40 + b, SKIN)
    # cổ + đầu
    c.rrect(-0.055, 0.66 + b, 0.055, 0.76 + b, 0.02, SKIN_SH)
    for sgn in (-1, 1):
        c.ellipse(sgn * 0.20 - 0.04, 0.80 + b, sgn * 0.20 + 0.04, 0.89 + b, SKIN)
    c.rrect(-0.205, 0.68 + b, 0.205, 1.0 + b, 0.13, SKIN)
    # tóc dựng cao (5 chông) — xe nhảy qua đỉnh này
    wig = hair_wiggle * 0.02
    spikes = [(-0.15, 0.16, -0.10), (-0.08, 0.24, -0.04), (0.0, 0.29, 0.02),
              (0.08, 0.25, 0.07), (0.15, 0.17, 0.12)]
    for (dx, hgt, tip) in spikes:
        c.poly([(dx - 0.055, 0.965 + b), (dx + tip + wig, 0.97 + hgt + b),
                (dx + 0.055, 0.965 + b)], HAIR)
    c.rrect(-0.205, 0.935 + b, 0.205, 1.0 + b, 0.05, HAIR)
    c.line([(-0.02, 1.02 + b), (0.02 + wig, 1.20 + b)], HAIR_HI, 0.016)
    # mặt
    for sgn in (-1, 1):
        ex = sgn * 0.085
        if expr == "ngac":
            c.line([(ex - 0.05, 0.925 + b), (ex, 0.945 + b),
                    (ex + 0.05, 0.925 + b)], HAIR, 0.022)
        else:
            c.line([(ex - 0.05, 0.905 + b), (ex + 0.05, 0.905 + b)], HAIR, 0.022)
        if blink > 0.5 or expr == "tit":
            c.arc(ex - 0.04, 0.835 + b, ex + 0.04, 0.885 + b, 200, 340,
                  OUTLINE, 0.016)
        else:
            r = 0.052 if expr == "ngac" else 0.042
            c.ellipse(ex - r * 0.8, 0.86 + b - r, ex + r * 0.8,
                      0.86 + b + r, (255, 255, 255, 255), ow=0.008)
            c.ellipse(ex - 0.018, 0.842 + b, ex + 0.018, 0.878 + b,
                      (30, 32, 42, 255), outline=False)
            c.ellipse(ex - 0.008, 0.862 + b, ex + 0.01, 0.88 + b,
                      (255, 255, 255, 255), outline=False)
        c.ellipse(sgn * 0.14 - 0.04, 0.775 + b, sgn * 0.14 + 0.04,
                  0.81 + b, BLUSH, outline=False)
    c.arc(-0.018, 0.79 + b, 0.024, 0.825 + b, 300, 130, SKIN_SH, 0.013)
    if expr == "ngac":
        c.ellipse(-0.034, 0.705 + b, 0.034, 0.775 + b, MOUTH_IN)
        c.ellipse(-0.02, 0.708 + b, 0.02, 0.735 + b, TONGUE, outline=False)
    elif expr == "tit":
        c.arc(-0.06, 0.71 + b, 0.06, 0.79 + b, 15, 165, OUTLINE, 0.018)
    else:
        c.arc(-0.055, 0.715 + b, 0.055, 0.785 + b, 20, 160, OUTLINE, 0.018)

    out = img.resize((W, CH), Image.LANCZOS)

    def anchor(u, v):
        return (int(W / 2 + u * height), int(CH - 0.02 * height - v * height))

    return out, {"ground": anchor(0, 0), "head_top": anchor(0, 1.0 + b),
                 "hair_top": anchor(0.02, 1.26 + b)}
