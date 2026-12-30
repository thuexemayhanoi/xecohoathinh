"""Engine vẽ nhân vật Tú + mũ + xe tay ga trên mũ (PIL, CPU).

Thiết kế chốt cứng:
- Tú: tóc đen chỏm dựng, lông mày linh hoạt, cười tinh nghịch, áo khoác vàng,
  áo trong trắng, khăn xanh ngọc, quần túi hộp xám than, giày xanh trắng,
  hoạt hình khối bo góc, đủ tay chân.
- Mũ lưỡi trai xanh ngọc, chỉ vàng. Xe tay ga vàng kem, yên đen, 2 gương,
  2 bánh, nằm trên đỉnh mũ, dài ~nửa bề ngang đầu, không che mặt.
- Rig tách Tú / mũ / xe: tháo mũ, quay bánh, nhún, đổi biểu cảm
  (cuoi / ngac / lo / tit).

Mọi hàm vẽ ở độ phân giải gấp SS lần rồi thu nhỏ để khử răng cưa.
Toạ độ nhân vật: x trong [-0.5, 0.5], y từ 0 (mặt đất) đến 1.0 (đỉnh đầu),
nhân với chiều cao nhân vật (px).
"""
import math
from PIL import Image, ImageDraw

SS = 2  # supersampling

OUTLINE = (38, 42, 54, 255)
SKIN = (255, 201, 163, 255)
SKIN_SH = (244, 172, 128, 255)
HAIR = (28, 30, 40, 255)
HAIR_HI = (72, 80, 104, 255)
JACKET = (255, 198, 26, 255)
JACKET_SH = (238, 166, 10, 255)
SHIRT = (255, 255, 255, 255)
SCARF = (15, 181, 168, 255)
SCARF_SH = (8, 148, 138, 255)
PANTS = (58, 63, 74, 255)
PANTS_SH = (44, 48, 58, 255)
SHOE = (32, 116, 214, 255)
SHOE_SH = (22, 88, 170, 255)
CAP = (13, 172, 160, 255)
CAP_SH = (8, 138, 130, 255)
STITCH = (255, 214, 64, 255)
SCOOT = (255, 205, 66, 255)
SCOOT_CREAM = (255, 240, 205, 255)
SEAT = (34, 36, 44, 255)
TIRE = (36, 38, 46, 255)
CHROME = (205, 216, 228, 255)
BLUSH = (255, 150, 140, 160)
MOUTH_IN = (140, 52, 48, 255)
TONGUE = (255, 120, 130, 255)


def _lerp(a, b, t):
    return a + (b - a) * t


class Ctx:
    """Bộ chuyển toạ độ nhân vật -> px trên layer supersampled."""

    def __init__(self, img, cx, ground_y, h):
        self.img = img
        self.d = ImageDraw.Draw(img)
        self.cx = cx
        self.gy = ground_y
        self.h = h

    def x(self, u):
        return self.cx + u * self.h

    def y(self, v):
        return self.gy - v * self.h

    def p(self, u, v):
        return (self.x(u), self.y(v))

    def w(self, u):
        return max(1, int(round(u * self.h)))

    def line(self, pts, fill, width_u):
        pts = [self.p(u, v) for u, v in pts]
        self.d.line(pts, fill=fill, width=self.w(width_u), joint="curve")
        r = self.w(width_u) / 2
        for (px, py) in (pts[0], pts[-1]):
            self.d.ellipse([px - r, py - r, px + r, py + r], fill=fill)

    def limb(self, pts, fill, width_u, outline=True):
        if outline:
            self.line(pts, OUTLINE, width_u + 0.022)
        self.line(pts, fill, width_u)

    def rrect(self, u0, v0, u1, v1, rad_u, fill, outline=True, ow=0.011):
        box = [self.x(u0), self.y(v1), self.x(u1), self.y(v0)]
        rad = min(self.w(rad_u), abs(box[2] - box[0]) / 2 - 1,
                  abs(box[3] - box[1]) / 2 - 1)
        self.d.rounded_rectangle(
            box, radius=max(0, rad), fill=fill,
            outline=OUTLINE if outline else None,
            width=self.w(ow) if outline else 1)

    def ellipse(self, u0, v0, u1, v1, fill, outline=True, ow=0.011):
        box = [self.x(u0), self.y(v1), self.x(u1), self.y(v0)]
        self.d.ellipse(box, fill=fill,
                       outline=OUTLINE if outline else None,
                       width=self.w(ow) if outline else 1)

    def poly(self, pts, fill, outline=True, ow=0.011):
        pts = [self.p(u, v) for u, v in pts]
        self.d.polygon(pts, fill=fill)
        if outline:
            self.d.line(pts + [pts[0]], fill=OUTLINE, width=self.w(ow),
                        joint="curve")

    def arc(self, u0, v0, u1, v1, start, end, fill, width_u):
        box = [self.x(u0), self.y(v1), self.x(u1), self.y(v0)]
        self.d.arc(box, start=start, end=end, fill=fill,
                   width=self.w(width_u))


# ---------------------------------------------------------------- xe tay ga
def draw_scooter(length, wheel_angle=0.0, flip=False, squash=1.0):
    """Xe tay ga nhìn ngang. length = chiều dài xe (px).
    Trả về (img, anchor) với anchor = điểm chạm đất giữa 2 bánh (px trong img).
    Xe hướng sang phải nếu flip=False."""
    L = length * SS
    W = int(L * 1.18)
    H = int(L * 0.92)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # toạ độ xe: u 0..1 theo chiều dài, v 0 = mặt đất, 1 = đỉnh gương
    c = Ctx(img, W * 0.09, H * 0.97, L)  # h = L, u nhân L

    def U(u):
        return u  # u tính theo L

    wr = 0.155          # bán kính bánh / L
    rear = (0.17, wr)
    front = (0.83, wr)

    # thân sau + yên
    c.poly([(0.10, 0.30), (0.13, 0.52), (0.30, 0.60), (0.52, 0.58),
            (0.56, 0.44), (0.50, 0.30), (0.30, 0.24), (0.16, 0.24)], SCOOT)
    # mảng kem thân sau
    c.poly([(0.15, 0.34), (0.18, 0.50), (0.34, 0.55), (0.48, 0.53),
            (0.50, 0.42), (0.42, 0.32), (0.24, 0.30)], SCOOT_CREAM,
           outline=False)
    # sàn để chân
    c.rrect(0.42, 0.20, 0.72, 0.30, 0.045, SCOOT)
    c.rrect(0.46, 0.245, 0.68, 0.285, 0.02, SEAT, outline=False)
    # yếm trước cong
    c.poly([(0.66, 0.22), (0.70, 0.55), (0.76, 0.72), (0.86, 0.74),
            (0.90, 0.60), (0.88, 0.34), (0.84, 0.20)], SCOOT)
    c.poly([(0.72, 0.30), (0.75, 0.56), (0.80, 0.68), (0.86, 0.68),
            (0.87, 0.50), (0.84, 0.32)], SCOOT_CREAM, outline=False)
    # chắn bùn trước / sau
    c.arc(front[0] - wr - 0.035, front[1] - wr - 0.035,
          front[0] + wr + 0.035, front[1] + wr + 0.035,
          180, 355, SCOOT, 0.055)
    c.arc(rear[0] - wr - 0.03, rear[1] - wr - 0.03,
          rear[0] + wr + 0.03, rear[1] + wr + 0.03,
          185, 330, SCOOT, 0.05)
    # phuộc trước
    c.limb([(0.80, 0.62), front], CHROME, 0.035)
    # cổ lái + tay lái
    c.limb([(0.80, 0.66), (0.74, 0.82)], SCOOT_SH if False else JACKET_SH, 0.05)
    c.limb([(0.66, 0.845), (0.80, 0.825)], SEAT, 0.04)
    # đèn pha
    c.ellipse(0.795, 0.66, 0.885, 0.76, (255, 246, 200, 255))
    c.ellipse(0.825, 0.69, 0.865, 0.735, (255, 255, 255, 255), outline=False)
    # yên đen dài
    c.rrect(0.13, 0.565, 0.56, 0.665, 0.05, SEAT)
    c.rrect(0.17, 0.615, 0.52, 0.65, 0.018, (74, 78, 92, 255), outline=False)
    # đuôi xe + đèn hậu
    c.ellipse(0.055, 0.44, 0.14, 0.54, (232, 64, 64, 255))
    # ống xả
    c.limb([(0.30, 0.17), (0.10, 0.13)], CHROME, 0.055)
    c.ellipse(0.045, 0.095, 0.125, 0.175, (150, 160, 175, 255))
    # 2 gương: gương xa (sau, nhỏ hơn) + gương gần
    c.limb([(0.72, 0.835), (0.635, 0.94)], SEAT, 0.022, outline=False)
    c.ellipse(0.555, 0.90, 0.695, 1.01, CAP)
    c.ellipse(0.578, 0.92, 0.672, 0.99, (190, 235, 245, 255), outline=False)
    c.limb([(0.76, 0.84), (0.80, 0.955)], SEAT, 0.024, outline=False)
    c.ellipse(0.73, 0.92, 0.88, 1.045, CAP)
    c.ellipse(0.755, 0.94, 0.855, 1.025, (205, 242, 250, 255), outline=False)

    # bánh xe (vẽ sau thân để đè lên) + nan hoa quay
    for (wu, wv) in (rear, front):
        c.ellipse(wu - wr, wv - wr, wu + wr, wv + wr, TIRE)
        c.ellipse(wu - wr * 0.62, wv - wr * 0.62,
                  wu + wr * 0.62, wv + wr * 0.62, (240, 244, 248, 255))
        for i in range(3):
            a = wheel_angle + i * math.pi / 3
            dx, dy = math.cos(a) * wr * 0.55, math.sin(a) * wr * 0.55
            c.line([(wu - dx, wv - dy), (wu + dx, wv + dy)],
                   (120, 130, 145, 255), 0.028)
        c.ellipse(wu - 0.035, wv - 0.035, wu + 0.035, wv + 0.035, SCOOT)

    out = img.resize((W // SS, H // SS), Image.LANCZOS)
    if squash != 1.0:
        out = out.resize((out.width, max(1, int(out.height * squash))),
                         Image.LANCZOS)
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
    anchor = (out.width // 2, int(out.height * 0.97 * (squash if squash else 1)))
    return out, anchor


# ---------------------------------------------------------------- mũ
def draw_cap(width, scooter=True, wheel_angle=0.0, flip=False, view="front"):
    """Mũ lưỡi trai xanh ngọc chỉ vàng, chỏm thấp; scooter=True đặt xe trên đỉnh.
    width = bề ngang mũ (px). view: front (lưỡi trai phía trước) | 34 | side.
    Trả về (img, {'anchor': tâm vành dưới mũ, 'scooter_anchor': đỉnh mũ})."""
    W = int(width * 1.62 * SS)
    H = int(width * 1.06 * SS)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    c = Ctx(img, W / 2, width * 0.86 * SS, width * SS)
    dome_h = 0.32

    # lưỡi trai theo góc nhìn
    if view == "side":
        brim = (0.02, -0.055, 0.82, 0.065)
    elif view == "34":
        brim = (-0.18, -0.06, 0.72, 0.055)
    else:
        brim = (-0.53, -0.09, 0.53, 0.035)
    c.ellipse(brim[0], brim[1], brim[2], brim[3], CAP_SH)
    c.ellipse(brim[0] + 0.02, brim[1] + 0.028, brim[2] - 0.02, brim[3],
              CAP, outline=False)
    # chỉ vàng trên lưỡi trai
    c.arc(brim[0] + 0.07, brim[1] + 0.01, brim[2] - 0.07, brim[3] + 0.03,
          20, 160, STITCH, 0.014)
    # chỏm mũ thấp
    c.d.pieslice([c.x(-0.5), c.y(dome_h), c.x(0.5), c.y(-dome_h)],
                 start=180, end=360, fill=CAP, outline=OUTLINE,
                 width=c.w(0.02))
    c.d.pieslice([c.x(-0.5), c.y(dome_h), c.x(-0.02), c.y(-dome_h)],
                 start=180, end=272, fill=CAP_SH)
    c.d.pieslice([c.x(-0.36), c.y(dome_h * 0.92), c.x(0.24), c.y(-0.10)],
                 start=198, end=298, fill=(60, 205, 192, 255))
    # đường chỉ vàng chia múi: từ nút đỉnh toả xuống vành
    for ex in (-0.47, -0.24, 0.24, 0.47):
        pts = []
        for i in range(11):
            t = i / 10
            u = ex * (t ** 0.8)
            v = dome_h * math.cos(t * math.pi / 2) ** 0.9
            pts.append((u, v))
        c.line(pts, STITCH, 0.013)
    # vành dưới + nút đỉnh
    c.rrect(-0.505, -0.032, 0.505, 0.04, 0.032, CAP_SH)
    c.ellipse(-0.05, dome_h - 0.035, 0.05, dome_h + 0.035, STITCH)

    out = img.resize((W // SS, H // SS), Image.LANCZOS)
    anchor = (out.width // 2, int(width * 0.86))
    scoot_anchor = (out.width // 2, int(width * (0.86 - 0.295)))
    if scooter:
        # xe dài ~ nửa bề ngang đầu; mũ ~ bề ngang đầu -> xe = 0.52 * width
        s_img, s_anchor = draw_scooter(width * 0.52, wheel_angle, flip=flip)
        px = scoot_anchor[0] - s_anchor[0]
        py = scoot_anchor[1] - s_anchor[1] + 2
        if py < 0:
            new = Image.new("RGBA", (out.width, out.height - py), (0, 0, 0, 0))
            new.alpha_composite(out, (0, -py))
            anchor = (anchor[0], anchor[1] - py)
            scoot_anchor = (scoot_anchor[0], scoot_anchor[1] - py)
            out = new
            py = 0
        out.alpha_composite(s_img, (px, py))
    if flip:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = (out.width - anchor[0], anchor[1])
        scoot_anchor = (out.width - scoot_anchor[0], scoot_anchor[1])
    return out, {"anchor": anchor, "scooter_anchor": scoot_anchor}


# ---------------------------------------------------------------- Tú
def _hair_tuft(c, cx_u, base_v, scale, lean=0.0):
    """Chỏm tóc dựng đen: các chông nhọn xoè lên."""
    if scale <= 0.02:
        return
    spikes = [(-0.13, 0.10, -0.20), (-0.07, 0.17, -0.10), (0.0, 0.21, 0.02),
              (0.07, 0.18, 0.12), (0.13, 0.11, 0.22)]
    for (dx, hgt, tip_dx) in spikes:
        bx = cx_u + dx * scale
        tx = cx_u + (dx + tip_dx * 0.55 + lean) * scale
        ty = base_v + hgt * scale
        wdt = 0.055 * scale
        c.poly([(bx - wdt, base_v - 0.01), (tx, ty), (bx + wdt, base_v - 0.01)],
               HAIR)
    # vệt sáng
    c.line([(cx_u - 0.02 * scale, base_v + 0.03 * scale),
            (cx_u + (0.01 + lean) * scale, base_v + 0.15 * scale)],
           HAIR_HI, 0.016 * scale)


def _face(c, view, expr, blink, look_dx, face_dx):
    """Mắt, mày linh hoạt, mũi, miệng theo biểu cảm."""
    d = c.d
    if view == "side":
        eyes = [(0.10, 0.815, 0.045)]
    elif view == "34":
        eyes = [(-0.085 + face_dx, 0.815, 0.052), (0.105 + face_dx, 0.815, 0.046)]
    else:
        eyes = [(-0.105, 0.815, 0.055), (0.105, 0.815, 0.055)]

    # lông mày
    for (ex, ey, er) in eyes:
        side = 1 if ex >= face_dx else -1
        if view == "side":
            side = 1
        bw = er * 1.55
        if expr == "ngac":      # mày nhấc cao, cong
            y0 = ey + er + 0.055
            pts = [(ex - bw, y0 - 0.012), (ex, y0 + 0.02), (ex + bw, y0 - 0.012)]
        elif expr == "lo":      # mày xếch lo lắng (trong cao, ngoài thấp)
            y_in = ey + er + 0.045
            y_out = ey + er + 0.005
            pts = [(ex - side * bw, y_in), (ex + side * bw, y_out)]
        elif expr == "tit":     # mày thả lỏng cong nhẹ
            y0 = ey + er + 0.035
            pts = [(ex - bw, y0), (ex, y0 + 0.018), (ex + bw, y0)]
        else:                   # cuoi: một mày nhướng tinh nghịch
            lift = 0.05 if side > 0 else 0.028
            y0 = ey + er + lift
            pts = [(ex - bw, y0 - 0.008), (ex, y0 + 0.016), (ex + bw, y0 - 0.004)]
        c.line(pts, HAIR, 0.026)

    # mắt
    for (ex, ey, er) in eyes:
        if expr == "tit" or blink > 0.5:
            c.arc(ex - er, ey - er * 0.8, ex + er, ey + er * 0.9,
                  200, 340, OUTLINE, 0.02)
            continue
        r = er * (1.25 if expr == "ngac" else 1.0)
        c.ellipse(ex - r * 0.82, ey - r, ex + r * 0.82, ey + r,
                  (255, 255, 255, 255), ow=0.009)
        px = ex + look_dx * 0.02
        py = ey - (0.012 if expr == "ngac" else 0.0)
        pr = r * (0.42 if expr == "ngac" else 0.5)
        c.ellipse(px - pr, py - pr, px + pr, py + pr, (30, 32, 42, 255),
                  outline=False)
        c.ellipse(px - pr * 0.35, py + pr * 0.25, px + pr * 0.25,
                  py + pr * 0.85, (255, 255, 255, 255), outline=False)

    # mũi
    if view == "side":
        c.ellipse(0.155, 0.732, 0.228, 0.802, SKIN)
        c.rrect(0.145, 0.725, 0.195, 0.81, 0.01, SKIN, outline=False)
    else:
        nx = face_dx + (0.01 if view == "34" else 0.0)
        c.arc(nx - 0.02, 0.735, nx + 0.028, 0.775, 300, 130, SKIN_SH, 0.014)

    # má hồng
    if view != "side":
        for sgn in (-1, 1):
            c.ellipse(face_dx + sgn * 0.17 - 0.045, 0.715,
                      face_dx + sgn * 0.17 + 0.045, 0.755, BLUSH,
                      outline=False)

    # miệng
    mx = face_dx + (0.10 if view == "side" else 0.0)
    if expr == "ngac":
        c.ellipse(mx - 0.038, 0.645, mx + 0.038, 0.72, MOUTH_IN)
        c.ellipse(mx - 0.024, 0.648, mx + 0.024, 0.68, TONGUE, outline=False)
    elif expr == "lo":
        pts = [(mx - 0.045 + i * 0.015, 0.685 + (0.010 if i % 2 else -0.010))
               for i in range(7)]
        c.line(pts, OUTLINE, 0.018)
    elif expr == "tit":
        c.arc(mx - 0.07, 0.645, mx + 0.07, 0.735, 15, 165, OUTLINE, 0.02)
    else:  # cười tinh nghịch: miệng mở lệch, răng trắng
        c.poly([(mx - 0.085, 0.705), (mx + 0.095, 0.72), (mx + 0.06, 0.645),
                (mx - 0.02, 0.63), (mx - 0.07, 0.66)], MOUTH_IN)
        c.poly([(mx - 0.078, 0.702), (mx + 0.088, 0.716), (mx + 0.07, 0.685),
                (mx - 0.055, 0.678)], (255, 255, 255, 255), outline=False)
        c.ellipse(mx - 0.03, 0.63, mx + 0.045, 0.665, TONGUE, outline=False)


def draw_tu(height, view="front", expr="cuoi", cap="on", cap_lift=0.0,
            wheel_angle=0.0, hand_l=None, hand_r=None, blink=0.0,
            look_dx=0.0, hair_scale=None, facing=1, leg_swing=0.0,
            squash=1.0, scarf_wave=0.0, tuft_peek=False):
    """Vẽ Tú. height = chiều cao tới đỉnh đầu (px, chưa gồm mũ/xe/chỏm tóc).

    view: 'front' | '34' | 'side'   expr: 'cuoi'|'ngac'|'lo'|'tit'
    cap: 'on' (đội, kèm xe) | 'off' (không mũ) | 'lifted' (tay nhấc mũ,
         cap_lift 0..1, kèm xe) | 'held' (cầm mũ bên hông, không xe)
    hand_l/hand_r: toạ độ tay (u, v) tuỳ chọn, mặc định buông xuôi.
    facing: 1 nhìn phải / -1 nhìn trái (áp dụng cho side & lật tổng thể).
    Trả về (img, anchors): anchors gồm 'ground' (điểm giữa 2 chân),
    'head_top', 'cap_anchor', 'scooter_anchor', 'tuft_top' (px trong img).
    """
    H = height
    pad_top = 0.58
    W = int(H * 1.36)
    CH = int(H * (1.0 + pad_top + 0.03))
    img = Image.new("RGBA", (W * SS, CH * SS), (0, 0, 0, 0))
    cx = W * SS / 2
    gy = (CH - 0.03 * H) * SS
    c = Ctx(img, cx, gy, H * SS)
    side = view == "side"
    face_dx = 0.045 if view == "34" else 0.0
    head_w = 0.40 if side else 0.52
    head_cx = 0.02 if side else (0.015 if view == "34" else 0.0)
    torso_w = 0.30 if side else 0.40

    if hair_scale is None:
        hair_scale = 0.0 if cap == "on" else (0.3 + 0.85 * cap_lift if cap == "lifted" else 1.0)

    # ---- tay sau (bên trái màn hình khi side/34) vẽ trước thân
    def arm(shoulder, hand, sleeve, elbow_out):
        if hand[1] > 0.85:
            elbow = (shoulder[0] + (0.21 if elbow_out > 0 else -0.21), 0.60)
        else:
            mx = (shoulder[0] + hand[0]) / 2 + elbow_out
            my = (shoulder[1] + hand[1]) / 2 - 0.035
            elbow = (mx, my)
        c.limb([shoulder, elbow], sleeve, 0.105)
        c.limb([elbow, hand], sleeve, 0.09)
        # cổ tay áo + bàn tay
        c.ellipse(hand[0] - 0.045, hand[1] - 0.05,
                  hand[0] + 0.045, hand[1] + 0.045, SKIN)
        for i in (-1, 0, 1):
            c.line([(hand[0] + i * 0.022, hand[1] - 0.035),
                    (hand[0] + i * 0.026, hand[1] - 0.052)], SKIN_SH, 0.011)

    sh_l = (-torso_w / 2 + 0.01, 0.545)
    sh_r = (torso_w / 2 - 0.01, 0.545)
    if side:
        sh_l, sh_r = (-0.03, 0.545), (0.05, 0.545)
    hl = hand_l if hand_l is not None else (-0.30, 0.345)
    hr = hand_r if hand_r is not None else (0.30, 0.345)
    if side:
        hl = hand_l if hand_l is not None else (-0.16, 0.35)
        hr = hand_r if hand_r is not None else (0.20, 0.35)
    if cap == "lifted":
        hr = hand_r if hand_r is not None else (
            _lerp(0.26, 0.33, cap_lift), _lerp(0.86, 1.10, cap_lift))
    if cap == "held":
        hl = hand_l if hand_l is not None else (-0.34, 0.42)

    arm(sh_l, hl, JACKET_SH, -0.075)

    # ---- chân + giày
    sw = leg_swing
    if side:
        legs = [((-0.02, 0.34), (-0.10 - sw * 0.06, 0.20), (-0.14 - sw * 0.10, 0.075), PANTS_SH),
                ((0.05, 0.34), (0.12 + sw * 0.05, 0.20), (0.15 + sw * 0.10, 0.075), PANTS)]
    else:
        legs = [((-0.105, 0.35), (-0.115 - sw * 0.03, 0.20), (-0.12 - sw * 0.05, 0.075), PANTS),
                ((0.105, 0.35), (0.115 + sw * 0.03, 0.20), (0.12 + sw * 0.05, 0.075), PANTS)]
    for (hip, knee, ankle, col) in legs:
        c.limb([hip, knee, ankle], col, 0.135)
        # túi hộp trên đùi
        tx, ty = (hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2
        sgn = 1 if hip[0] >= 0 else -1
        if not side or col == PANTS:
            c.rrect(tx + (0.028 if sgn > 0 else -0.095), ty - 0.055,
                    tx + (0.095 if sgn > 0 else -0.028), ty + 0.045,
                    0.018, PANTS_SH if col == PANTS else PANTS)
            c.line([(tx + (0.032 if sgn > 0 else -0.091), ty + 0.02),
                    (tx + (0.091 if sgn > 0 else -0.032), ty + 0.02)],
                   STITCH, 0.01)
        # gấu quần
        c.limb([ankle, (ankle[0], ankle[1] + 0.035)], PANTS_SH, 0.14)
        # giày xanh trắng, mũi hướng ra ngoài/trước
        fx = ankle[0]
        toe = 0.075 if side else sgn * 0.02
        c.rrect(fx - 0.075, 0.012, fx + 0.075 + toe, 0.085, 0.032, SHOE)
        c.rrect(fx - 0.078, 0.0, fx + 0.078 + toe, 0.032, 0.014,
                (255, 255, 255, 255))
        c.rrect(fx + 0.045 + toe * 0.6, 0.028, fx + 0.075 + toe, 0.08,
                0.012, (255, 255, 255, 255), outline=False)
        c.line([(fx - 0.04, 0.07), (fx + 0.03, 0.07)], (255, 255, 255, 255), 0.014)

    # ---- thân: áo khoác vàng mở, áo trong trắng
    tw = torso_w / 2
    c.poly([(-tw, 0.60), (tw, 0.60), (tw + 0.015, 0.33), (-tw - 0.015, 0.33)],
           JACKET)
    # bo góc vai/hông bằng ellipse cùng màu viền vẽ tay
    c.rrect(-tw - 0.015, 0.325, tw + 0.015, 0.605, 0.07, JACKET)
    if side:
        c.poly([(0.02, 0.60), (tw + 0.01, 0.585), (tw + 0.015, 0.34),
                (0.05, 0.335)], SHIRT)
        c.line([(0.045, 0.595), (0.065, 0.34)], JACKET_SH, 0.02)
    else:
        ox = face_dx * 0.5
        c.poly([(ox - 0.085, 0.605), (ox + 0.085, 0.605),
                (ox + 0.105, 0.335), (ox - 0.105, 0.335)], SHIRT)
        c.line([(ox - 0.085, 0.60), (ox - 0.105, 0.34)], JACKET_SH, 0.018)
        c.line([(ox + 0.085, 0.60), (ox + 0.105, 0.34)], JACKET_SH, 0.018)
        # túi áo khoác
        for sgn in (-1, 1):
            c.rrect(sgn * 0.115 if sgn > 0 else -0.185, 0.36,
                    sgn * 0.185 if sgn > 0 else -0.115, 0.435, 0.016,
                    JACKET_SH)
    # cổ áo
    c.poly([(-tw + 0.01, 0.605), (-0.06, 0.56), (-0.10, 0.615)], JACKET_SH)
    c.poly([(tw - 0.01, 0.605), (0.06, 0.56), (0.10, 0.615)], JACKET_SH)
    # cạp quần
    c.rrect(-tw - 0.005, 0.315, tw + 0.005, 0.365, 0.02, PANTS)
    c.rrect(-0.035, 0.322, 0.035, 0.358, 0.008, STITCH)

    # ---- khăn xanh ngọc
    wave = scarf_wave * 0.03
    if side:
        c.poly([(-0.10, 0.575), (-0.20 - wave, 0.40), (-0.13 - wave, 0.36),
                (-0.045, 0.52)], SCARF)
        c.line([(-0.175 - wave, 0.405), (-0.115 - wave, 0.375)],
               STITCH, 0.014)
    else:
        tx = -0.145 + wave
        c.poly([(tx - 0.055, 0.575), (tx + 0.055, 0.575),
                (tx + 0.055 + wave, 0.395), (tx + 0.01 + wave, 0.365),
                (tx - 0.035 + wave, 0.40)], SCARF)
        c.line([(tx - 0.03 + wave, 0.425), (tx + 0.05 + wave, 0.425)],
               STITCH, 0.014)
        c.line([(tx - 0.025 + wave, 0.455), (tx + 0.052 + wave, 0.455)],
               (255, 255, 255, 255), 0.012)
    c.rrect(-0.145, 0.555, 0.145, 0.635, 0.038, SCARF)
    c.rrect(-0.145, 0.555, 0.145, 0.59, 0.03, SCARF_SH, outline=False)
    c.ellipse(-0.175, 0.545, -0.085, 0.625, SCARF)  # nút khăn

    # ---- đầu
    hw = head_w / 2
    if not side:
        for sgn in (-1, 1):
            if view == "34" and sgn > 0:
                continue
            c.ellipse(head_cx + sgn * hw - 0.045, 0.745,
                      head_cx + sgn * hw + 0.045, 0.845, SKIN)
            c.ellipse(head_cx + sgn * hw - 0.02, 0.775,
                      head_cx + sgn * hw + 0.02, 0.82, SKIN_SH,
                      outline=False)
    c.rrect(head_cx - hw, 0.605, head_cx + hw, 1.0, 0.16, SKIN)
    if side:
        c.ellipse(head_cx - 0.085, 0.765, head_cx - 0.005, 0.85, SKIN, outline=False)
        c.ellipse(head_cx - 0.062, 0.79, head_cx - 0.028, 0.83, SKIN_SH,
                  outline=False)
    # tóc hai bên / sau gáy
    if side:
        c.poly([(head_cx - hw - 0.005, 0.985), (head_cx - hw + 0.085, 1.0),
                (head_cx - hw + 0.04, 0.82), (head_cx - hw - 0.008, 0.75)],
               HAIR)
    elif cap == "off" or cap == "held" or cap_lift > 0.25:
        for sgn in (-1, 1):
            c.poly([(head_cx + sgn * hw, 0.985),
                    (head_cx + sgn * (hw - 0.075), 1.0),
                    (head_cx + sgn * (hw - 0.02), 0.86),
                    (head_cx + sgn * hw, 0.82)], HAIR)
    _face(c, view, expr, blink, look_dx, face_dx if not side else 0.0)

    # chỏm tóc dựng (trước mũ khi đội: chỏm nhỏ ló phía trước)
    tuft_cx = head_cx + (0.03 if side else 0.0)
    _hair_tuft(c, tuft_cx, 0.985, hair_scale,
               lean=-0.04 if side else 0.0)

    # ---- tay trước
    arm(sh_r, hr, JACKET, 0.075)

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

    anchors = {
        "ground": anchor(0, 0),
        "head_top": anchor(head_cx, 1.0),
        "cap_anchor": anchor(head_cx, 0.955),
        "tuft_top": anchor(tuft_cx, 0.985 + 0.21 * hair_scale),
        "hand_r": anchor(hr[0], hr[1]),
        "hand_l": anchor(hl[0], hl[1]),
    }

    # ---- mũ (+ xe) tách rig
    if cap in ("on", "lifted", "held"):
        cap_w = head_w * H * 1.05
        with_scooter = cap in ("on", "lifted")
        cap_img, cap_info = draw_cap(cap_w, scooter=with_scooter,
                                     wheel_angle=wheel_angle, view=view)
        if cap == "on":
            tilt = -6
            pos = anchors["cap_anchor"]
        elif cap == "lifted":
            tilt = -6 - 16 * cap_lift
            pos = anchor(_lerp(head_cx, 0.30, cap_lift),
                         _lerp(0.955, 1.13, cap_lift))
        else:  # held bên hông trái, lưỡi trai chúc xuống
            tilt = 80
            pos = anchor(hl[0] - 0.02, hl[1] + 0.02)
        rot = cap_img.rotate(tilt, resample=Image.BICUBIC, expand=True)
        # tâm anchor sau khi xoay (expand): tính bằng biến đổi toạ độ
        a = math.radians(-tilt)
        ox, oy = cap_info["anchor"]
        ccx, ccy = cap_img.width / 2, cap_img.height / 2
        rx = ccx + (ox - ccx) * math.cos(a) - (oy - ccy) * math.sin(a)
        ry = ccy + (ox - ccx) * math.sin(a) + (oy - ccy) * math.cos(a)
        # offset do expand
        rx += (rot.width - cap_img.width) / 2
        ry += (rot.height - cap_img.height) / 2
        out.alpha_composite(rot, (int(pos[0] - rx), int(pos[1] - ry)))
        sx, sy = cap_info["scooter_anchor"]
        srx = ccx + (sx - ccx) * math.cos(a) - (sy - ccy) * math.sin(a)
        sry = ccy + (sx - ccx) * math.sin(a) + (sy - ccy) * math.cos(a)
        srx += (rot.width - cap_img.width) / 2
        sry += (rot.height - cap_img.height) / 2
        anchors["scooter_anchor"] = (int(pos[0] - rx + srx),
                                     int(pos[1] - ry + sry))
        anchors["cap_pos"] = pos
        if (cap == "on" or tuft_peek) and view != "side":
            dd = ImageDraw.Draw(out)
            bx, by = pos[0] - int(0.055 * H), pos[1] + int(0.012 * H)
            for dx, th in ((-0.042, 0.052), (0.0, 0.075), (0.042, 0.056)):
                cxp = bx + int(dx * H)
                dd.polygon([(cxp - int(0.026 * H), by),
                            (cxp + int(dx * 0.5 * H), by - int(th * H)),
                            (cxp + int(0.026 * H), by)],
                           fill=HAIR, outline=OUTLINE)

    if cap == "off" and tuft_peek and view != "side":
        dd = ImageDraw.Draw(out)
        bx = anchors["cap_anchor"][0] - int(0.055 * H)
        by = anchors["cap_anchor"][1] + int(0.012 * H)
        for dx, th in ((-0.042, 0.052), (0.0, 0.075), (0.042, 0.056)):
            cxp = bx + int(dx * H)
            dd.polygon([(cxp - int(0.026 * H), by),
                        (cxp + int(dx * 0.5 * H), by - int(th * H)),
                        (cxp + int(0.026 * H), by)],
                       fill=HAIR, outline=OUTLINE)

    if facing < 0:
        out = out.transpose(Image.FLIP_LEFT_RIGHT)
        anchors = {k: (out.width - v[0], v[1]) for k, v in anchors.items()}
    return out, anchors


def paste_rotated(base, layer, anchor, pos, angle_deg, extra_points=()):
    """Dán layer đã xoay quanh anchor của nó vào base tại pos.
    angle_deg: dương = ngược chiều kim đồng hồ (mũi xe chúc lên nếu hướng phải).
    Trả về list toạ độ đã biến đổi của extra_points (trong hệ base)."""
    rot = layer.rotate(angle_deg, resample=Image.BICUBIC, expand=True)
    a = math.radians(-angle_deg)
    ccx, ccy = layer.width / 2, layer.height / 2
    offx = (rot.width - layer.width) / 2
    offy = (rot.height - layer.height) / 2

    def xf(pt):
        dx, dy = pt[0] - ccx, pt[1] - ccy
        rx = ccx + dx * math.cos(a) - dy * math.sin(a) + offx
        ry = ccy + dx * math.sin(a) + dy * math.cos(a) + offy
        return rx, ry

    ax, ay = xf(anchor)
    base.alpha_composite(rot, (int(pos[0] - ax), int(pos[1] - ay)))
    return [(pos[0] - ax + xf(p)[0], pos[1] - ay + xf(p)[1])
            for p in extra_points]
