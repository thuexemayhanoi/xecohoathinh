"""Render mẫu nhân vật Tú + clip thử XE01 10s (CPU, PIL + ffmpeg).

- Contact sheet nhiều góc: mau/tu-nhieu-goc.jpg
- Clip dọc: vẽ 720x1280 @30fps, scale 1080x1920, tiếng động tổng hợp
  bằng numpy (đề máy/còi/bước chân/boing/whoosh), SRT kèm, không đốt chữ.
Chạy: python3 render_xe01.py [contact|clip|all]
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tu import draw_tu, draw_cap, draw_scooter, paste_rotated, OUTLINE
from scene import render_background, draw_customer, layout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAU = os.path.join(ROOT, "mau")
W, H, FPS, DUR = 720, 1280, 30, 10.0
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


# ------------------------------------------------------------ tiện ích anim
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t, kind="io"):
    t = clamp(t)
    if kind == "io":
        return t * t * (3 - 2 * t)
    if kind == "in":
        return t * t
    if kind == "out":
        return 1 - (1 - t) ** 2
    if kind == "back":
        c = 1.70158
        return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
    return t


def seg(t, t0, t1, kind="io"):
    return ease((t - t0) / (t1 - t0), kind)


def track(t, keys):
    """keys: [(time, value)] hoặc [(time, (x, y))], nội suy smoothstep."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for (ta, va), (tb, vb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            k = ease((t - ta) / (tb - ta), "io")
            if isinstance(va, tuple):
                return tuple(lerp(a, b, k) for a, b in zip(va, vb))
            return lerp(va, vb, k)
    return keys[-1][1]


def arc_pos(t, t0, t1, p0, p1, height, kind="io"):
    k = seg(t, t0, t1, kind)
    x = lerp(p0[0], p1[0], k)
    y = lerp(p0[1], p1[1], k) - height * math.sin(math.pi * clamp((t - t0) / (t1 - t0)))
    return x, y


# ------------------------------------------------------------ contact sheet
def make_contact_sheet(path):
    panels = [
        ("front", "cuoi", "on", 0.0, "MẶT TRƯỚC — CƯỜI + XE TRÊN MŨ"),
        ("34", "ngac", "on", 0.0, "GÓC 3/4 — NGẠC NHIÊN"),
        ("side", "lo", "on", 0.0, "GÓC BÊN — LO LẮNG"),
        ("front", "cuoi", "lifted", 0.85, "TAY NHẤC MŨ + XE"),
        ("front", "tit", "off", 0.0, "THÁO MŨ — CHỎM TÓC DỰNG"),
        ("front", "cuoi", "held", 0.0, "CẦM MŨ — RIG TÁCH 3 PHẦN"),
    ]
    PW, PH, HEAD, FOOT = 440, 600, 84, 64
    sheet = Image.new("RGB", (PW * 3, HEAD + PH * 2 + FOOT), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, 0, PW * 3, HEAD], fill=(13, 148, 138))
    f_title = ImageFont.truetype(FONT_B, 40)
    title = "TÚ — XE CỘ HOẠT HÌNH  •  MẪU NHÂN VẬT"
    d.text(((PW * 3 - d.textlength(title, font=f_title)) / 2, 20),
           title, font=f_title, fill=(255, 255, 255))
    f_lab = ImageFont.truetype(FONT_B, 21)
    for i, (view, expr, cap, lift, label) in enumerate(panels):
        px, py = (i % 3) * PW, HEAD + (i // 3) * PH
        d.rectangle([px, py, px + PW, py + PH],
                    fill=(240, 248, 255) if i % 2 == 0 else (255, 248, 232))
        img, _ = draw_tu(440, view=view, expr=expr, cap=cap, cap_lift=lift,
                         wheel_angle=0.6)
        img.thumbnail((PW - 24, PH - 84))
        sheet.paste(img, (px + (PW - img.width) // 2, py + PH - 16 - img.height), img)
        d.text((px + (PW - d.textlength(label, font=f_lab)) / 2, py + 14),
               label, font=f_lab, fill=(30, 42, 62))
    d.rectangle([0, HEAD + PH * 2, PW * 3, HEAD + PH * 2 + FOOT],
                fill=(38, 42, 54))
    f_foot = ImageFont.truetype(FONT_R, 19)
    foot = "Tóc chỏm dựng • áo khoác vàng • khăn xanh ngọc • quần túi hộp • mũ chỉ vàng • xe 2 gương, 2 bánh"
    d.text(((PW * 3 - d.textlength(foot, font=f_foot)) / 2, HEAD + PH * 2 + 22),
           foot, font=f_foot, fill=(255, 240, 205))
    sheet.save(path, quality=92)
    return path


# ------------------------------------------------------------ tiếng động
SR = 44100


def synth_audio(path):
    n = int(SR * DUR)
    mix = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(7)

    def add(sig, t0, gain=1.0):
        i0 = int(t0 * SR)
        i1 = min(n, i0 + len(sig))
        if i1 > i0:
            mix[i0:i1] += sig[:i1 - i0] * gain

    def env(length, attack=0.01, decay=None):
        t = np.arange(length) / SR
        e = np.minimum(1.0, t / max(attack, 1e-4))
        if decay:
            e = e * np.exp(-t / decay)
        else:
            rel = int(0.03 * SR)
            if length > rel:
                e[-rel:] *= np.linspace(1, 0, rel)
        return e

    def tone(freq0, freq1, dur, gain=0.3, kind="sine", decay=None):
        length = int(dur * SR)
        t = np.arange(length) / SR
        f = np.linspace(freq0, freq1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        if kind == "saw":
            sig = 2 * (ph / (2 * np.pi) % 1) - 1
            sig = sig * 0.6 + 0.4 * np.sin(ph)
        elif kind == "square":
            sig = np.sign(np.sin(ph)) * 0.7 + 0.3 * np.sin(ph)
        else:
            sig = np.sin(ph) + 0.25 * np.sin(2 * ph)
        return sig * env(length, 0.008, decay) * gain

    def noise(dur, gain=0.3, lp=40, decay=None, sweep=None):
        length = int(dur * SR)
        sig = rng.standard_normal(length)
        if sweep:  # whoosh: lọc thông dải trượt bằng cửa sổ trung bình thay đổi
            out = np.zeros(length)
            for i in range(length):
                k = int(lerp(sweep[0], sweep[1], i / length))
                out[i] = sig[max(0, i - k):i + 1].mean() * math.sqrt(k)
            sig = out
        elif lp > 1:
            kernel = np.ones(lp) / lp
            sig = np.convolve(sig, kernel, mode="same") * math.sqrt(lp)
        return sig * env(length, 0.02, decay) * gain

    def engine(t0, dur, f0, f1, gain=0.32):
        length = int(dur * SR)
        t = np.arange(length) / SR
        f = np.linspace(f0, f1, length)
        ph = 2 * np.pi * np.cumsum(f) / SR
        sig = (np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)
               + 0.18 * np.sin(4 * ph))
        putter = 0.72 + 0.28 * np.sin(2 * np.pi * (f * 0.5) * t)
        sig = sig * putter
        sig += np.convolve(rng.standard_normal(length),
                           np.ones(24) / 24, mode="same") * 0.35
        add(sig * env(length, 0.03) * gain, t0)

    def honk(t0, gain=0.30):
        for dt in (0.0, 0.22):
            add(tone(740, 720, 0.16, gain, "square"), t0 + dt)
            add(tone(925, 905, 0.16, gain * 0.6, "square"), t0 + dt)

    def boing(t0, gain=0.35, up=True):
        add(tone(160, 520, 0.34, gain, "sine", decay=0.16) if up
            else tone(420, 130, 0.30, gain, "sine", decay=0.13), t0)

    def thump(t0, gain=0.4, freq=82):
        add(tone(freq, freq * 0.55, 0.16, gain, "sine", decay=0.05), t0)
        add(noise(0.07, gain * 0.35, lp=30, decay=0.03), t0)

    # bước chân Tú vào vị trí
    thump(0.18, 0.30); thump(0.48, 0.30); thump(0.78, 0.26)
    # chim hót nền nhẹ
    for t0, f0 in [(0.7, 2600), (3.9, 2900), (7.8, 2500)]:
        add(tone(f0, f0 * 1.35, 0.14, 0.045), t0)
        add(tone(f0 * 1.2, f0 * 0.9, 0.12, 0.04), t0 + 0.18)
    # nhấc mũ: pop + tóc bật boing
    add(noise(0.09, 0.30, lp=6, decay=0.03), 1.08)
    boing(1.32, 0.30)
    # đề máy rú ga trên mũ rồi phóng ra cổng
    engine(1.55, 0.55, 52, 128, 0.30)
    engine(2.05, 1.05, 128, 84, 0.34)
    add(noise(0.8, 0.20, sweep=(90, 8)), 2.05)          # whoosh phóng
    honk(2.28, 0.26)
    # quay đầu ở cổng: phanh rít + đề lại
    add(tone(1900, 900, 0.30, 0.07, "sine", decay=0.12), 3.05)
    thump(3.55, 0.34)
    engine(3.65, 1.0, 58, 132, 0.32)                    # rú ga lấy đà
    # nhảy qua đầu khách
    boing(4.62, 0.40)
    add(noise(1.15, 0.22, sweep=(70, 10)), 4.68)        # whoosh bay
    engine(4.65, 1.35, 132, 96, 0.26)
    add(tone(880, 1320, 0.28, 0.16, "sine", decay=0.14), 5.05)  # khách "á!"
    honk(5.38, 0.24)
    # tiếp đất + thở phào
    thump(6.02, 0.48, 70)
    boing(6.06, 0.26, up=False)
    add(noise(0.35, 0.14, lp=50, decay=0.12), 6.02)     # bụi
    for i, f0 in enumerate([659, 784, 988]):
        add(tone(f0, f0, 0.22, 0.13), 6.45 + i * 0.13)
    # xe quay về đáp chổi
    engine(7.05, 1.55, 66, 92, 0.28)
    boing(7.55, 0.26)
    boing(8.12, 0.24)
    add(tone(340, 210, 0.14, 0.36, "sine", decay=0.045), 8.62)  # gõ cán chổi
    add(tone(1250, 1750, 0.30, 0.08, "sine", decay=0.10), 8.78)  # thăng bằng
    honk(9.18, 0.28)
    for i, f0 in enumerate([784, 988, 1175, 1568]):
        add(tone(f0, f0, 0.30, 0.14), 9.42 + i * 0.12)

    mix *= 0.92 / max(1e-6, np.abs(mix).max())
    stereo = np.stack([mix, mix], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return path


SRT = """1
00:00:00,000 --> 00:00:01,600
Tú: Nhìn này! Mũ của Tú có xe xịn lắm!

2
00:00:01,600 --> 00:00:03,000
Tú: Xe ơi, phóng ra cổng nào!

3
00:00:03,000 --> 00:00:04,600
Khách: Ơ... xe quay lại kìa!

4
00:00:04,600 --> 00:00:06,200
Tú: Cẩn thận! Nhảy qua đầu khách nhé!

5
00:00:06,200 --> 00:00:07,400
Khách: Hay quá! Tóc mình vẫn nguyên!

6
00:00:07,400 --> 00:00:08,800
Tú: Về đây xe ơi, đáp lên chổi nào!

7
00:00:08,800 --> 00:00:10,000
Tú: Đỉnh! Chỏm tóc của Tú cũng đỉnh luôn!
"""


# ------------------------------------------------------------ clip XE01
def render_clip(mp4_path, srt_path):
    lay = layout(W, H)
    bg = render_background(W, H).convert("RGBA")
    tu_gx, tu_gy = lay["tu_ground"]
    tu_h = lay["tu_height"]
    cu_gx, cu_gy = lay["customer_ground"]
    cu_h = lay["customer_height"]
    broom_top = lay["broom_top"]
    cap_w = 0.52 * tu_h * 1.05
    cap_img, cap_info = draw_cap(cap_w, scooter=False, view="front")

    # mốc mũ: đội -> nhấc lên -> cầm bên hông
    cap_on = (tu_gx, tu_gy - 0.955 * tu_h)
    cap_up = (tu_gx + 0.29 * tu_h, tu_gy - 1.13 * tu_h)
    cap_held = (tu_gx - 0.29 * tu_h, tu_gy - 0.33 * tu_h)

    def cap_state(t):
        if t < 1.0:
            return cap_on, -6.0
        if t < 1.7:
            k = seg(t, 1.0, 1.7, "out")
            return (lerp(cap_on[0], cap_up[0], k),
                    lerp(cap_on[1], cap_up[1], k)), lerp(-6, -20, k)
        if t < 2.3:
            shake = math.sin(t * 55) * 1.6 if t > 1.55 else 0.0
            return (cap_up[0] + shake, cap_up[1] + shake * 0.5), -20 + shake
        if t < 3.4:
            k = seg(t, 2.3, 3.4, "io")
            x = lerp(cap_up[0], cap_held[0], k)
            y = lerp(cap_up[1], cap_held[1], k) - 60 * math.sin(math.pi * k)
            return (x, y), lerp(-20, 80, k)
        sway = math.sin(t * 2.2) * 2.0
        return (cap_held[0], cap_held[1] + sway), 80 + sway

    # điểm xe bám trên mũ lúc nhấc (điểm bắt đầu phóng)
    probe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    launch_pos = paste_rotated(probe, cap_img, cap_info["anchor"], cap_up, -20,
                               [cap_info["scooter_anchor"]])[0]
    gate_pos = (626, 748)
    ground_r = (620, 1062)     # đáp đất phải cổng, lấy đà
    jump_from = (610, 1052)
    land_pos = (378, 1058)
    broom_pos = (broom_top[0] + 14, broom_top[1] - 2)

    def scooter_state(t):
        """(pos điểm chạm đất, tilt độ, flip, độ dài xe, đang bay?)"""
        if t < 2.05:  # bám trên mũ
            pos, tilt = cap_state(t)
            probe2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sp = paste_rotated(probe2, cap_img, cap_info["anchor"], pos, tilt,
                               [cap_info["scooter_anchor"]])[0]
            rev = math.sin(t * 70) * 1.8 if t > 1.55 else 0.0
            return (sp[0] + rev, sp[1] + abs(rev) * 0.4), tilt, False, 0.52 * cap_w, False
        if t < 3.0:   # phóng ra cổng
            p = arc_pos(t, 2.05, 3.0, launch_pos, gate_pos, 120, "in")
            tilt = track(t, [(2.05, 14), (2.5, 2), (3.0, -10)])
            return p, tilt, False, lerp(0.52 * cap_w, 148, seg(t, 2.05, 2.6)), True
        if t < 3.65:  # quay đầu + đáp đất lấy đà
            p = arc_pos(t, 3.0, 3.65, gate_pos, ground_r, 26)
            tilt = track(t, [(3.0, -10), (3.3, 6), (3.65, 0)])
            return p, tilt, t >= 3.28, 148, t < 3.5
        if t < 4.62:  # rú ga, nhún lấy đà
            x = lerp(ground_r[0], jump_from[0], seg(t, 3.65, 4.62))
            bounce = abs(math.sin((t - 3.65) * 14)) * 5 * seg(t, 4.1, 4.62)
            return (x, 1058 - bounce), 4 * math.sin((t - 3.65) * 14), True, 148, False
        if t < 6.02:  # NHẢY qua đầu khách tóc dựng
            p = arc_pos(t, 4.62, 6.02, jump_from, land_pos, 545, "io")
            tilt = track(t, [(4.62, 16), (5.32, 0), (6.02, -14)])
            return p, tilt, True, 150, True
        if t < 7.05:  # tiếp đất, nhún, chờ
            k = (t - 6.02) / 0.5
            squash_y = math.sin(min(k, 1) * math.pi) * 7 if k < 1 else 0
            return (land_pos[0] - 8 * seg(t, 6.02, 6.6), land_pos[1] + squash_y * 0.3), \
                -6 * math.sin(min(k, 1) * math.pi), True, 148, False
        if t < 8.62:  # quay về đáp chổi (2 nhịp nhảy nhỏ)
            if t < 7.85:
                p = arc_pos(t, 7.05, 7.85, (land_pos[0] - 8, land_pos[1]),
                            (238, 1006), 120)
                tilt = track(t, [(7.05, 10), (7.85, -8)])
            else:
                p = arc_pos(t, 7.85, 8.62, (238, 1006), broom_pos, 150)
                tilt = track(t, [(7.85, 12), (8.62, -4)])
            return p, tilt, True, lerp(148, 126, seg(t, 7.05, 8.62)), True
        # thăng bằng trên đỉnh chổi
        wob = math.sin((t - 8.62) * 9) * 7 * math.exp(-(t - 8.62) * 1.6)
        return (broom_pos[0], broom_pos[1] + abs(wob) * 0.25), wob - 2, True, 126, False

    def tu_expr(t):
        if t < 2.05:
            return "cuoi"
        if t < 2.85:
            return "ngac"
        if t < 4.62:
            return "cuoi"
        if t < 6.02:
            return "lo"
        if t < 6.45:
            return "ngac"
        if t < 7.4:
            return "tit"
        return "cuoi"

    def customer_expr(t):
        if 4.75 < t < 6.3:
            return "ngac"
        if 6.3 <= t < 7.6:
            return "tit"
        return "thuong"

    # hạt bụi xác định (seed cố định)
    rng = np.random.default_rng(11)
    puffs = []
    for (t0, px, py, n_p, spread) in [(2.05, launch_pos[0], launch_pos[1], 10, 46),
                                      (3.55, ground_r[0], ground_r[1], 12, 60),
                                      (4.62, jump_from[0], jump_from[1], 12, 64),
                                      (6.02, land_pos[0], land_pos[1], 16, 78),
                                      ]:
        for _ in range(n_p):
            puffs.append((t0, px + rng.normal(0, spread * 0.4),
                          py + rng.normal(0, 8),
                          rng.normal(0, 55), rng.normal(-38, 26),
                          rng.uniform(9, 24)))

    wav_path = os.path.join(MAU, "_xe01_sfx.wav")
    synth_audio(wav_path)

    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav_path,
           "-vf", "scale=1080:1920:flags=lanczos",
           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
           "-t", str(DUR), "-movflags", "+faststart", mp4_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    wheel = 0.0
    prev_pos = None
    for frame in range(int(FPS * DUR)):
        t = frame / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")

        s_pos, s_tilt, s_flip, s_len, s_fly = scooter_state(t)
        if prev_pos is not None:
            dist = math.hypot(s_pos[0] - prev_pos[0], s_pos[1] - prev_pos[1])
            wheel += dist / max(18.0, s_len * 0.155) * (1 if not s_flip else -1)
        if 1.55 < t < 2.05 or 3.65 < t < 4.62:
            wheel += 0.55  # rú ga quay bánh tại chỗ
        prev_pos = s_pos

        # bóng xe trên mặt sân
        if t >= 2.05:
            shadow_y = 1078 if s_pos[1] < 1000 else s_pos[1] + 10
            hgt = clamp((1078 - s_pos[1]) / 560)
            swd = s_len * (0.82 - 0.38 * hgt)
            alpha = int(58 - 34 * hgt)
            d.ellipse([s_pos[0] - swd / 2, shadow_y - 9,
                       s_pos[0] + swd / 2, shadow_y + 9], fill=(60, 45, 30, alpha))

        # khách tóc dựng
        blink_cu = 1.0 if (t % 2.7) > 2.58 else 0.0
        wiggle = math.sin(t * 26) if 5.0 < t < 5.75 else 0.0
        cu_img, cu_a = draw_customer(cu_h, customer_expr(t), blink=blink_cu,
                                     bob=math.sin(t * 3.1) * 0.6,
                                     hair_wiggle=wiggle)
        img.alpha_composite(cu_img, (cu_gx - cu_a["ground"][0],
                                     cu_gy - cu_a["ground"][1]))

        # Tú: tay theo kịch bản
        cap_pos, cap_tilt = cap_state(t)
        def to_local(px, py):
            return ((px - tu_gx) / tu_h, (tu_gy - py) / tu_h)

        if t < 0.95:      # vẫy chào
            hand_r = (0.37 + math.sin(t * 11) * 0.045, 0.80)
        elif t < 3.1:     # tay phải giữ vành mũ, hạ mũ trao tay trái
            dx = 0.42 * cap_w
            hand_r = to_local(cap_pos[0] + dx * math.cos(math.radians(cap_tilt)),
                              cap_pos[1] - dx * math.sin(math.radians(cap_tilt)))
            hand_r = (clamp(hand_r[0], -0.45, 0.48), clamp(hand_r[1], 0.3, 1.16))
        elif t < 4.0:     # chỉ theo xe
            hand_r = track(t, [(3.1, (0.40, 0.72)), (4.0, (0.34, 0.52))])
        elif t < 4.62:
            hand_r = (0.32, 0.44)
        elif t < 6.02:    # lo: tay ôm má
            hand_r = (0.20, 0.72)
        elif t < 7.4:
            hand_r = (0.34, 0.66)
        elif t < 9.55:    # vuốt chỏm tóc
            hand_r = (0.06 + math.sin((t - 7.4) * 5.2) * 0.085,
                      1.045 + math.cos((t - 7.4) * 5.2) * 0.022)
        else:             # vẫy kết
            hand_r = (0.38 + math.sin(t * 12) * 0.05, 0.84)
        if t < 2.3:
            hand_l = (-0.30, 0.345)
        else:             # tay trái cầm mũ
            hand_l = to_local(cap_pos[0], cap_pos[1] + 6)
            hand_l = (clamp(hand_l[0], -0.48, 0.1), clamp(hand_l[1], 0.3, 0.75))

        hair = 0.0 if t < 1.05 else min(1.18, seg(t, 1.05, 1.45, "back") * 1.18)
        if t >= 1.45:
            hair = 1.0 + 0.16 * math.exp(-(t - 1.45) * 3.5) * math.cos((t - 1.45) * 11)
        if 7.4 < t < 9.55:
            hair *= 0.94 + 0.06 * math.sin((t - 7.4) * 5.2 + 1.2)
        squash = 1.0
        if t < 0.95:
            squash = 1.0 - 0.035 * abs(math.sin(t * 9.5))
        elif 2.05 < t < 2.5:
            squash = 1.0 + 0.03 * math.sin((t - 2.05) * 14)
        blink_tu = 1.0 if (t % 3.4) > 3.28 else 0.0
        look = clamp((s_pos[0] - tu_gx) / 380, -1, 1) if t > 2.0 else 0.25
        tremble = math.sin(t * 42) * 1.6 if 4.62 < t < 6.02 else 0.0
        tu_img, tu_a = draw_tu(tu_h, view="front", expr=tu_expr(t), cap="off",
                               hand_l=hand_l, hand_r=hand_r, blink=blink_tu,
                               look_dx=look, hair_scale=hair, squash=squash,
                               scarf_wave=math.sin(t * 3.6),
                               tuft_peek=(t < 1.05))
        img.alpha_composite(tu_img, (int(tu_gx - tu_a["ground"][0] + tremble),
                                     tu_gy - tu_a["ground"][1]))
        # bóng Tú
        d.ellipse([tu_gx - 128, tu_gy - 12, tu_gx + 128, tu_gy + 12],
                  fill=(60, 45, 30, 52))

        # mũ (rig riêng)
        paste_rotated(img, cap_img, cap_info["anchor"],
                      (cap_pos[0] + tremble, cap_pos[1]), cap_tilt)

        # vệt tốc độ khi xe bay nhanh
        if s_fly and t > 2.05:
            dirn = -1 if s_flip else 1
            for i, dy in enumerate((-52, -30, -8)):
                ln = 54 + 26 * math.sin(t * 17 + i * 2.1)
                x0 = s_pos[0] - dirn * (s_len * 0.52)
                d.line([(x0, s_pos[1] + dy), (x0 - dirn * ln, s_pos[1] + dy)],
                       fill=(255, 255, 255, 150), width=5)

        # xe (rig riêng, bánh quay)
        if not (50 < s_len < 220):
            print('BAD s_len', frame, t, s_len, s_pos, s_tilt, s_flip, flush=True)
        s_img, s_a = draw_scooter(s_len, wheel_angle=wheel, flip=s_flip)
        paste_rotated(img, s_img, s_a, s_pos, s_tilt)

        # bụi
        for (t0, px, py, vx, vy, r0) in puffs:
            age = t - t0
            if 0 <= age < 0.85:
                k = age / 0.85
                cxp, cyp = px + vx * age, py + vy * age - 14 * age * age
                r = r0 * (0.55 + k)
                d.ellipse([cxp - r, cyp - r * 0.72, cxp + r, cyp + r * 0.72],
                          fill=(238, 222, 196, int(150 * (1 - k))))

        # tia lấp lánh khi xe đáp chổi + vòng còi
        if 8.62 < t < 9.7:
            k = (t - 8.62) / 1.08
            for i in range(6):
                ang = i * math.pi / 3 + 0.4
                rr = 52 + 30 * k
                cxp = broom_pos[0] + math.cos(ang) * rr
                cyp = broom_pos[1] - 46 + math.sin(ang) * rr * 0.72
                sz = 11 * (1 - k) + 3
                d.polygon([(cxp, cyp - sz), (cxp + sz * 0.32, cyp - sz * 0.32),
                           (cxp + sz, cyp), (cxp + sz * 0.32, cyp + sz * 0.32),
                           (cxp, cyp + sz), (cxp - sz * 0.32, cyp + sz * 0.32),
                           (cxp - sz, cyp), (cxp - sz * 0.32, cyp - sz * 0.32)],
                          fill=(255, 214, 64, int(230 * (1 - k))))
        if 9.18 < t < 9.75:
            for i in range(2):
                k = ((t - 9.18) / 0.57 + i * 0.5) % 1.0
                rr = 26 + 58 * k
                d.arc([broom_pos[0] - 58 - rr, broom_pos[1] - 96 - rr * 0.7,
                       broom_pos[0] - 58 + rr, broom_pos[1] - 96 + rr * 0.7],
                      start=110, end=250, fill=(13, 148, 138, int(200 * (1 - k))),
                      width=5)

        proc.stdin.write(img.convert("RGB").tobytes())
        if frame % 60 == 0:
            print('frame', frame, 't', round(t,2), 'scooter', [round(v) for v in s_pos], round(s_len), flush=True)

    proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", "replace")
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg lỗi {proc.returncode}:\n{err[-3000:]}")
    os.remove(wav_path)
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(SRT)
    return mp4_path


if __name__ == "__main__":
    os.makedirs(MAU, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("contact", "all"):
        print(make_contact_sheet(os.path.join(MAU, "tu-nhieu-goc.jpg")))
    if what in ("clip", "all"):
        print(render_clip(os.path.join(MAU, "XE01-thu-10s.mp4"),
                          os.path.join(MAU, "XE01-thu-10s.srt")))
