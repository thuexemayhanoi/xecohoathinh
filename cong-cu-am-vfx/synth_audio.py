#!/usr/bin/env python3
"""
Thư viện âm thanh synth nguyên bản Xe Cộ Hoạt Hình (numpy, không mẫu thu ngoài).
200 SFX + 60 nhạc nền loop + 30 nhạc chuyển, WAV 48kHz 16-bit, đỉnh -3 dBFS.
Tên file lấy từ asset-matrix.csv (nhạc nền: thư mục assets/nhac theo nhiệm vụ).
QA máy từng file -> assets/qa-audio.csv. QA MÁY, chưa có người nghe.
"""
import csv, hashlib, math, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
PEAK = 10 ** (-3 / 20)  # 0.708

# ---------- helpers ----------
def t_arr(dur): return np.arange(int(SR * dur)) / SR
def env(dur, a=0.005, d=None, curve=2.0):
    t = t_arr(dur); e = np.ones_like(t)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na) ** 0.7
    if d is None: d = dur * 0.7
    nd = max(1, int(d * SR)); nd = min(nd, len(e))
    e[-nd:] *= np.linspace(1, 0, nd) ** curve
    return e
def tone(freq, dur, kind="sine", phase=0.0):
    """freq: scalar hoặc array cùng độ dài (Hz theo thời gian)."""
    t = t_arr(dur)
    if np.isscalar(freq): ph = 2 * np.pi * freq * t + phase
    else: ph = 2 * np.pi * np.cumsum(freq) / SR + phase
    if kind == "sine": return np.sin(ph)
    if kind == "tri": return 2 / np.pi * np.arcsin(np.sin(ph))
    if kind == "saw":  # saw mềm: vài harmonic
        return sum(np.sin(k * ph) / k for k in (1, 2, 3, 4, 5)) * 0.55
    if kind == "square":
        return sum(np.sin(k * ph) / k for k in (1, 3, 5)) * 0.8
    raise ValueError(kind)
def sweep(f0, f1, dur, exp=True):
    t = t_arr(dur) / dur
    return f0 * (f1 / f0) ** t if exp else f0 + (f1 - f0) * t
def noise(dur, rng): return rng.standard_normal(int(SR * dur))
def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    y = np.fft.irfft(X * m, len(x))
    p = np.max(np.abs(y)) or 1
    return y / p
def place(buf, sig, start_s, gain=1.0, wrap=False):
    s = int(start_s * SR)
    if wrap:
        s %= len(buf); first = min(len(sig), len(buf) - s)
        buf[s:s + first] += sig[:first] * gain
        rest = sig[first:]
        while len(rest):
            take = min(len(rest), len(buf)); buf[:take] += rest[:take] * gain; rest = rest[take:]
    else:
        end = min(len(buf), s + len(sig))
        if end > s: buf[s:end] += sig[:end - s] * gain
    return buf
def finish(x, target_rms_db=None):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1: x = x - x.mean()
    else: x = x - x.mean(axis=0)
    # fade 3ms hai đầu chống click (nhạc loop xử lý riêng, không gọi fade)
    p = np.max(np.abs(x)) or 1
    x = x / p * PEAK
    rms = np.sqrt(np.mean(x ** 2))
    if target_rms_db is not None:
        want = 10 ** (target_rms_db / 20)
        if rms < want:  # nén mềm tanh rồi chuẩn đỉnh lại
            for drive in (1.5, 2.5, 4.0, 6.0):
                y = np.tanh(x * drive / PEAK) * PEAK
                if np.sqrt(np.mean(y ** 2)) >= want * 0.92: x = y; break
                x = y
    return x
def fade_edges(x, ms=4):
    n = int(SR * ms / 1000)
    if x.ndim == 1:
        x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n)
    else:
        x[:n] *= np.linspace(0, 1, n)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x
def write_wav(path, x):
    path.parent.mkdir(parents=True, exist_ok=True)
    xi = np.clip(np.round(x * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(xi.tobytes())

# ---------- SFX: 24 họ tiếng ----------
def sfx(kind, seed):
    rng = np.random.default_rng(seed)
    v = 0.85 + rng.random() * 0.35          # biến thể cao độ
    w = 0.85 + rng.random() * 0.4           # biến thể thời lượng
    if kind == "de-may":  # đề máy: mô tơ quay + máy nổ bắt
        dur = 1.6 * w; buf = np.zeros(int(SR * dur))
        for i in range(7):
            seg = tone(sweep(55 * v, 42 * v, 0.13), 0.13, "saw") * env(0.13, 0.01, 0.08)
            place(buf, seg, i * 0.16, 0.8)
            place(buf, fft_filter(noise(0.05, rng), 300, 2500) * env(0.05, 0.002, 0.04), i * 0.16, 0.35)
        eng = tone(sweep(60 * v, 95 * v, dur - 1.1), dur - 1.1, "saw")
        am = 0.6 + 0.4 * np.sin(2 * np.pi * (18 * v) * t_arr(dur - 1.1))
        place(buf, eng * am * env(dur - 1.1, 0.05, 0.25), 1.1, 0.9)
        return buf
    if kind == "ga-tang-toc":  # vặn ga
        dur = 2.2 * w; f = sweep(70 * v, 210 * v, dur) * (1 + 0.06 * np.sin(2 * np.pi * 7 * t_arr(dur)))
        am = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR * 2)
        return tone(f, dur, "saw") * am * env(dur, 0.08, 0.5) + fft_filter(noise(dur, rng), 400, 4000) * 0.12 * env(dur, 0.1, 0.6)
    if kind == "ga-giam":  # nhả ga về garanti
        dur = 2.0 * w; f = sweep(200 * v, 62 * v, dur)
        am = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(f) / SR * 2)
        return tone(f, dur, "saw") * am * env(dur, 0.05, 0.7)
    if kind == "coi-xe":  # còi hai tông
        dur = 0.7 * w; e = env(dur, 0.01, 0.15, 1.2)
        return (tone(440 * v, dur, "square") + tone(554 * v, dur, "square")) * 0.5 * e
    if kind == "coi-dip":  # còi bíp bíp đôi
        buf = np.zeros(int(SR * 0.9 * w))
        for i, st in enumerate((0, 0.42 * w)):
            d = 0.3 * w
            place(buf, (tone(660 * v, d, "square") + tone(830 * v, d, "square")) * 0.5 * env(d, 0.008, 0.08), st)
        return buf
    if kind == "phanh":  # phanh rít + lốp
        dur = 1.4 * w
        squeal = tone(sweep(2400 * v, 1500 * v, dur) * (1 + 0.02 * np.sin(2 * np.pi * 30 * t_arr(dur))), dur) * 0.5
        tire = fft_filter(noise(dur, rng), 500, 3500) * 0.7
        return (squeal + tire) * env(dur, 0.06, 0.45)
    if kind == "whoosh":  # vụt qua
        dur = 0.9 * w; n = noise(dur, rng)
        # quét dải tần bằng cách trộn 3 bản lọc với trọng số theo thời gian
        tt = t_arr(dur) / dur
        lo = fft_filter(n, 100, 700); mid = fft_filter(n, 600, 2200); hi = fft_filter(n, 2000, 7000)
        x = lo * (1 - tt) ** 2 + mid * 2 * tt * (1 - tt) * 2 + hi * tt ** 2
        return x * np.sin(np.pi * tt) ** 1.5
    if kind == "boing":  # lò xo hài
        dur = 0.8 * w; f = 140 * v * np.exp(-3 * t_arr(dur)) * (1 + 0.9 * np.sin(2 * np.pi * 9 * v * t_arr(dur)) * np.exp(-2.5 * t_arr(dur)))
        return tone(np.maximum(f, 40), dur) * env(dur, 0.004, dur * 0.85, 1.6)
    if kind == "pop":  # nổ bong bóng / pop miệng
        dur = 0.35 * w
        return tone(sweep(520 * v, 110 * v, dur), dur) * env(dur, 0.002, dur * 0.9, 2.5) \
            + fft_filter(noise(dur, rng), 800, 6000) * 0.25 * env(dur, 0.001, 0.05)
    if kind == "chuong":  # chuông xe đạp / chuông gió
        dur = 1.8 * w; buf = np.zeros(int(SR * dur)); base = 1568 * v
        for j, st in enumerate((0, 0.22 * w, 0.47 * w)):
            d = dur - st; t = t_arr(d)
            sig = sum(np.sin(2 * np.pi * base * r * t) * np.exp(-t * (3 + k)) / (k + 1)
                      for k, r in enumerate((1, 2.76, 5.4, 8.9)))
            place(buf, sig * env(d, 0.002, d * 0.9, 1.2), st, 0.8 - j * 0.15)
        return buf
    if kind == "xi-nhan":  # rơ-le xi nhan tách tách
        buf = np.zeros(int(SR * 1.6 * w))
        for i in range(6):
            place(buf, fft_filter(noise(0.04, rng), 1500, 7000) * env(0.04, 0.001, 0.03), i * 0.27 * w, 0.9)
            place(buf, tone(1900 * v, 0.05) * env(0.05, 0.001, 0.04), i * 0.27 * w, 0.35)
        return buf
    if kind == "khoa-xe":  # bấm khóa tìm xe: chirp đôi
        buf = np.zeros(int(SR * 0.8 * w))
        for st in (0, 0.3 * w):
            place(buf, tone(sweep(1800 * v, 2600 * v, 0.16 * w), 0.16 * w) * env(0.16 * w, 0.005, 0.08), st)
        return buf
    if kind == "bong-bong":  # bong bóng nước
        dur = 1.5 * w; buf = np.zeros(int(SR * dur))
        for i in range(9):
            st = rng.random() * (dur - 0.3); d = 0.16 + rng.random() * 0.14
            f0 = (300 + rng.random() * 500) * v
            place(buf, tone(sweep(f0, f0 * 1.9, d), d) * env(d, 0.01, d * 0.8), st, 0.55)
        return buf + fft_filter(noise(dur, rng), 200, 1200) * 0.08
    if kind == "phep-thuat":  # lấp lánh phép thuật
        dur = 1.8 * w; buf = np.zeros(int(SR * dur))
        scale = [0, 4, 7, 11, 12, 16, 19, 24]
        for i, s in enumerate(scale):
            f = 880 * v * 2 ** (s / 12); st = i * 0.13 * w; d = dur - st; t = t_arr(d)
            place(buf, (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 2.2), st, 0.5)
        return buf
    if kind == "truot-whistle":  # còi trượt hài lên/xuống
        dur = 1.1 * w; tt = t_arr(dur) / dur
        f = (500 + 900 * np.sin(np.pi * tt)) * v
        return tone(f, dur) * env(dur, 0.03, 0.25) + tone(f * 2, dur) * 0.15 * env(dur, 0.03, 0.25)
    if kind == "va-cham":  # đụng thùng / thud hài (không bạo lực)
        dur = 0.8 * w
        return tone(sweep(150 * v, 45 * v, dur), dur) * env(dur, 0.003, dur * 0.8, 1.8) \
            + fft_filter(noise(dur, rng), 80, 900) * 0.8 * env(dur, 0.002, 0.25)
    if kind == "gio-phuot":  # gió đường phượt
        dur = 3.0 * w; tt = t_arr(dur)
        am = 0.55 + 0.45 * np.sin(2 * np.pi * 0.35 * v * tt) * np.sin(2 * np.pi * 0.13 * tt + 1)
        return fft_filter(noise(dur, rng), 120, 1600) * am * env(dur, 0.5, 0.7, 1.2)
    if kind == "mua":  # mưa rào nhẹ
        dur = 3.0 * w; buf = fft_filter(noise(dur, rng), 900, 9000) * 0.55 * env(dur, 0.4, 0.6, 1.2)
        for i in range(40):
            st = rng.random() * (dur - 0.1)
            place(buf, fft_filter(noise(0.05, rng), 2000, 9000) * env(0.05, 0.001, 0.04), st, 0.3)
        return buf
    if kind == "buoc-chan":  # bước chạy hài
        buf = np.zeros(int(SR * 1.8 * w))
        for i in range(7):
            st = i * 0.26 * w; d = 0.18
            place(buf, tone(sweep(130 * v, 60 * v, d), d) * env(d, 0.004, 0.14), st, 0.75)
            place(buf, fft_filter(noise(d, rng), 200, 1800) * env(d, 0.002, 0.1), st, 0.4)
        return buf
    if kind == "an-nhai":  # nhai bánh mì giòn (gag Bắp)
        buf = np.zeros(int(SR * 1.7 * w))
        for i in range(5):
            st = i * 0.34 * w
            for j in range(4):
                place(buf, fft_filter(noise(0.06, rng), 700, 5000) * env(0.06, 0.001, 0.05),
                      st + j * 0.055, 0.7 - j * 0.12)
        return buf
    if kind == "cuoi-hai":  # nhịp cười synth "ha-ha" formant (không phải giọng người)
        buf = np.zeros(int(SR * 1.4 * w))
        for i in range(5):
            st = i * 0.26 * w; d = 0.19; f0 = (300 - i * 18) * v; t = t_arr(d)
            sig = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3, 4))
            sig *= (0.6 + 0.4 * np.sin(2 * np.pi * 730 * t)) * env(d, 0.015, 0.12, 1.4)
            place(buf, sig, st, 0.8)
        return buf
    if kind == "co-khi":  # cờ lê / ratchet sửa xe
        buf = np.zeros(int(SR * 1.5 * w))
        for i in range(14):
            st = i * 0.1 * w
            place(buf, fft_filter(noise(0.03, rng), 2500, 9000) * env(0.03, 0.001, 0.025), st, 0.85)
            place(buf, tone(3200 * v, 0.04) * env(0.04, 0.001, 0.03), st, 0.25)
        return buf
    if kind == "dien-zap":  # tia điện phép thuật
        dur = 0.7 * w
        f = sweep(2800 * v, 500 * v, dur) * (1 + 0.25 * np.sin(2 * np.pi * 55 * t_arr(dur)))
        return tone(f, dur, "square") * 0.5 * env(dur, 0.004, dur * 0.8) \
            + fft_filter(noise(dur, rng), 3000, 10000) * 0.5 * env(dur, 0.002, dur * 0.7)
    if kind == "nuoc-splash":  # té nước rửa xe
        dur = 1.6 * w; tt = t_arr(dur) / dur
        x = fft_filter(noise(dur, rng), 400, 6000) * np.sin(np.pi * np.minimum(tt * 1.15, 1)) ** 1.3
        buf = x.copy()
        for i in range(16):
            st = 0.3 + rng.random() * (dur - 0.6)
            place(buf, tone(sweep(700 * v, 1400 * v, 0.09), 0.09) * env(0.09, 0.005, 0.07), st, 0.22)
        return buf
    if kind == "cot-ket":  # cửa/cốp kêu cót két
        dur = 1.2 * w; tt = t_arr(dur)
        f = (420 + 260 * np.sin(2 * np.pi * 1.6 * v * tt)) * v
        return tone(f, dur, "saw") * 0.6 * env(dur, 0.05, 0.35) * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * tt))
    if kind == "trong-hai":  # trống hài ba-dum-tss
        buf = np.zeros(int(SR * 1.3 * w))
        for st, f0 in ((0, 160), (0.28 * w, 130)):
            place(buf, tone(sweep(f0 * v, f0 * 0.45 * v, 0.3), 0.3) * env(0.3, 0.003, 0.25), st, 0.95)
        place(buf, fft_filter(noise(0.7, rng), 5000, 12000) * env(0.7, 0.002, 0.6, 1.3), 0.56 * w, 0.65)
        return buf
    if kind == "keu-meo-synth":  # mèo synth meo (không thu thật)
        dur = 1.0 * w; tt = t_arr(dur) / dur
        f = (620 + 380 * np.sin(np.pi * tt) ** 1.5) * v
        return (tone(f, dur, "tri") + tone(f * 2, dur) * 0.25) * env(dur, 0.06, 0.3)
    if kind == "tim-dap":  # tim đập hồi hộp
        buf = np.zeros(int(SR * 2.0 * w))
        for i in range(4):
            for off, g in ((0, 0.95), (0.19 * w, 0.65)):
                st = i * 0.5 * w + off
                place(buf, tone(sweep(75 * v, 42 * v, 0.16), 0.16) * env(0.16, 0.005, 0.13), st, g)
        return buf
    raise ValueError(kind)

SFX_KINDS = ["de-may", "ga-tang-toc", "coi-xe", "whoosh", "boing", "pop", "chuong", "xi-nhan",
             "phanh", "ga-giam", "coi-dip", "khoa-xe", "bong-bong", "phep-thuat", "truot-whistle",
             "va-cham", "gio-phuot", "mua", "buoc-chan", "an-nhai", "cuoi-hai", "co-khi",
             "dien-zap", "nuoc-splash", "cot-ket", "trong-hai", "keu-meo-synth", "tim-dap"]
# họ tiếng ưu tiên theo 4 giai đoạn matrix
STAGE_KINDS = {
    "Tiếng mở màn chuyện lạ": ["chuong", "phep-thuat", "pop", "khoa-xe", "boing", "coi-dip", "bong-bong", "truot-whistle", "de-may", "coi-xe"],
    "Tiếng luật kích hoạt": ["phep-thuat", "dien-zap", "whoosh", "chuong", "khoa-xe", "boing", "pop", "xi-nhan", "de-may", "ga-tang-toc"],
    "Tiếng rắc rối leo thang": ["ga-tang-toc", "phanh", "va-cham", "tim-dap", "cot-ket", "co-khi", "truot-whistle", "cuoi-hai", "ga-giam", "gio-phuot", "mua", "buoc-chan", "nuoc-splash"],
    "Tiếng chốt hài": ["boing", "trong-hai", "pop", "cuoi-hai", "coi-dip", "chuong", "an-nhai", "keu-meo-synth", "coi-xe", "bong-bong"],
}

# ---------- nhạc ----------
NOTE = lambda midi: 440 * 2 ** ((midi - 69) / 12)
_NOTE_CACHE = {}
def note_sig(midi, dur, kind="pluck", vel=1.0):
    key = (midi, round(dur, 4), kind, vel)
    if key in _NOTE_CACHE: return _NOTE_CACHE[key]
    out = _note_sig_raw(midi, dur, kind, vel); _NOTE_CACHE[key] = out; return out
def _note_sig_raw(midi, dur, kind="pluck", vel=1.0):
    f = NOTE(midi); t = t_arr(dur)
    if kind == "pluck":
        x = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 2 * t) + 0.18 * np.sin(2 * np.pi * f * 3 * t)
        return x * np.exp(-t * 3.2) * vel
    if kind == "bell":
        x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)
        return x * np.exp(-t * 1.8) * vel
    if kind == "bass":
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * env(dur, 0.01, dur * 0.5, 1.2) * vel
    if kind == "pad":
        x = sum(np.sin(2 * np.pi * f * k * t + k) / (k * 1.6) for k in (1, 2, 3))
        return x * env(dur, dur * 0.3, dur * 0.35, 1.1) * vel
    if kind == "lead":
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
        ph = 2 * np.pi * np.cumsum(f * vib) / SR
        return (np.sin(ph) + 0.25 * np.sin(2 * ph)) * env(dur, 0.02, dur * 0.45, 1.2) * vel
    raise ValueError(kind)

MOODS = {  # mood: (tempo range, mode scale, progressions bậc, mật độ trống, nhạc cụ giai điệu)
    "vui nhộn mở màn":      ((116, 132), [0, 2, 4, 7, 9], [[0, 5, 3, 4], [0, 3, 4, 5]], 1.0, "pluck"),
    "hành trình phượt nhẹ": ((96, 112),  [0, 2, 4, 7, 9], [[0, 4, 5, 3], [0, 3, 5, 4]], 0.8, "pluck"),
    "gỡ rối thông minh":    ((100, 118), [0, 2, 3, 7, 9], [[0, 3, 5, 4], [0, 5, 2, 4]], 0.7, "bell"),
    "cao trào rắc rối":     ((124, 142), [0, 2, 3, 7, 8], [[0, 0, 5, 4], [0, 3, 0, 4]], 1.0, "lead"),
    "ấm áp về nhà":         ((76, 92),   [0, 2, 4, 7, 9], [[0, 5, 3, 4], [0, 3, 5, 3]], 0.4, "lead"),
    "kỳ ảo phép thuật":     ((84, 100),  [0, 2, 4, 6, 9], [[0, 4, 3, 5], [0, 5, 4, 3]], 0.5, "bell"),
}
CHORD = {0: [0, 4, 7], 2: [2, 5, 9], 3: [3, 7, 10], 4: [4, 7, 11], 5: [5, 9, 12]}

def music(mood_key, variant, seed):
    rng = np.random.default_rng(seed)
    (tlo, thi), scale, progs, drum_amt, lead_kind = MOODS[mood_key]
    tempo = tlo + (thi - tlo) * ((variant * 37 % 10) / 9)
    beat = 60 / tempo; bars = 16
    dur = bars * 4 * beat
    while dur < 30: bars += 4; dur = bars * 4 * beat
    while dur > 58: bars -= 4; dur = bars * 4 * beat
    root = 57 + [0, 2, 4, 5, 7, 9, 11, -3, -1, 3][variant]  # A3 quanh
    prog = progs[variant % len(progs)]
    L = np.zeros(int(SR * dur)); R = np.zeros(int(SR * dur))
    kick = tone(sweep(120, 45, 0.14), 0.14) * env(0.14, 0.002, 0.12)
    snare = fft_filter(noise(0.12, rng), 1500, 8000) * env(0.12, 0.001, 0.1)
    hat = fft_filter(noise(0.04, rng), 6000, 13000) * env(0.04, 0.001, 0.035)
    def add(sig, start, pan=0.0, gain=1.0):
        place(L, sig, start, gain * math.sqrt((1 - pan) / 2 + 0.25), wrap=True)
        place(R, sig, start, gain * math.sqrt((1 + pan) / 2 + 0.25), wrap=True)
    # giai điệu: mô-típ 2 ô nhịp sinh theo seed, lặp có biến tấu cuối mỗi 4 ô
    motif = []
    deg = 4
    for i in range(16):
        deg = int(np.clip(deg + rng.integers(-2, 3), 0, len(scale) + 3))
        motif.append((deg, rng.random() > 0.22))
    for bar in range(bars):
        chord_deg = prog[bar % 4]
        chord = [root + 12 + c for c in CHORD[chord_deg]]
        bar_t = bar * 4 * beat
        for c in chord: add(note_sig(c, 4 * beat, "pad", 0.32), bar_t, pan=(c % 3 - 1) * 0.35)
        for b in range(4):
            bt = bar_t + b * beat
            add(note_sig(root - 12 + chord_deg, beat * 0.95, "bass", 0.75), bt)
            if drum_amt > 0.45:
                add(kick, bt, gain=0.8 * drum_amt)
                if b in (1, 3):
                    add(snare, bt, gain=0.42 * drum_amt)
            for sub in (0, 0.5):
                add(hat, bt + sub * beat, pan=0.4 if sub else -0.4, gain=0.20 * drum_amt)
            # hợp âm gảy đệm
            for ci, c in enumerate(chord):
                add(note_sig(c + 12, beat * 0.9, "pluck", 0.30), bt + ci * beat * 0.12, pan=(ci - 1) * 0.4)
        # giai điệu 8 nốt móc đơn / ô
        for i in range(8):
            idx = (bar % 2) * 8 + i
            deg, on = motif[idx]
            if bar % 4 == 3 and i >= 6: deg = min(deg + 2, len(scale) + 3)  # biến tấu
            if not on: continue
            octv, d = divmod(deg, len(scale))
            midi = root + 24 + scale[d] + 12 * octv
            add(note_sig(midi, beat * 0.62, lead_kind, 0.62), bar_t + i * beat * 0.5,
                pan=0.25 * math.sin(i), gain=1.0)
    x = np.column_stack([L, R])
    x = finish(x, target_rms_db=-18)  # không fade: loop wrap sẵn
    return x, {"tempo": round(tempo, 1), "bars": bars, "root_midi": root,
               "prog": "-".join(str(p) for p in prog), "lead": lead_kind}

def sting(kind_key, variant, seed):
    rng = np.random.default_rng(seed)
    root = 60 + [0, 4, 7][variant]
    dur = 3.2 + variant * 0.9 + (seed % 5) * 0.18   # 3.2–5.7s
    L = np.zeros(int(SR * dur)); R = np.zeros(int(SR * dur))
    def add(sig, start, pan=0.0, gain=1.0):
        place(L, sig, start, gain * math.sqrt((1 - pan) / 2 + 0.25))
        place(R, sig, start, gain * math.sqrt((1 + pan) / 2 + 0.25))
    k = kind_key
    if "mở đầu logo" in k:      # mô-típ logo mũ xe: 3 nốt + còi nhẹ + ga
        for i, s in enumerate([0, 7, 12]): add(note_sig(root + 12 + s, 1.6, "bell", 0.8), 0.15 + i * 0.34, pan=(i - 1) * 0.3)
        add((tone(440, 0.35, "square") + tone(554, 0.35, "square")) * 0.22 * env(0.35, 0.01, 0.12), 1.25)
        add(tone(sweep(70, 160, 1.6), 1.6, "saw") * 0.35 * env(1.6, 0.1, 0.6), dur - 1.9)
    elif "rắc rối một" in k:
        for i, s in enumerate([0, 3, 6, 3, 6, 10]): add(note_sig(root + s, 0.55, "pluck", 0.8), i * 0.3, pan=(-1) ** i * 0.4)
        add(fft_filter(noise(1.2, rng), 300, 3000) * 0.4 * env(1.2, 0.2, 0.6), dur - 1.6)
    elif "rắc rối hai" in k:
        for i, s in enumerate([12, 10, 6, 3, 0]): add(note_sig(root + s, 0.7, "lead", 0.8), i * 0.36)
        add(tone(sweep(900, 220, 1.1), 1.1) * 0.4 * env(1.1, 0.03, 0.5), dur - 1.5)
    elif "ngạc nhiên" in k:
        add(fft_filter(noise(0.8, rng), 400, 5000) * np.sin(np.pi * t_arr(0.8) / 0.8) ** 2, 0, gain=0.7)
        for s in (0, 6, 12): add(note_sig(root + 12 + s, 2.0, "bell", 0.75), 0.75)
    elif "gỡ rối thành công" in k:
        for i, s in enumerate([0, 4, 7, 12, 16]): add(note_sig(root + s, 1.8, "bell", 0.8), i * 0.24, pan=(i - 2) * 0.2)
    elif "kết tập" in k:
        for i, s in enumerate([7, 4, 0]): add(note_sig(root + 12 + s, 1.4, "lead", 0.8), i * 0.42)
        for s in (0, 4, 7, 12): add(note_sig(root + s, dur - 1.5, "pad", 0.55), 1.3)
        add(tone(sweep(160, 62, 1.8), 1.8, "saw") * 0.3 * env(1.8, 0.05, 0.9), dur - 2.0)
    elif "ngày mới" in k:
        for i, s in enumerate([0, 4, 7, 11, 12]): add(note_sig(root + 12 + s, 2.2, "bell", 0.65), i * 0.38, pan=(i - 2) * 0.25)
        add(fft_filter(noise(dur - 1, rng), 2000, 9000) * 0.10 * env(dur - 1, 0.6, 1.2, 1.2), 0.4)
    elif "địa điểm" in k:
        for i in range(8): add(note_sig(root + [0, 4, 7, 12][i % 4], 0.6, "pluck", 0.7), i * 0.26, pan=-0.7 + i * 0.2)
        add(tone(sweep(80, 190, 2.0), 2.0, "saw") * 0.32 * env(2.0, 0.15, 0.7), 0.6)
    elif "phóng đi" in k:
        add(fft_filter(noise(1.4, rng), 300, 6000) * np.sin(np.pi * t_arr(1.4) / 1.4) ** 1.5, 0, gain=0.8)
        add(tone(sweep(70, 240, 1.8), 1.8, "saw") * 0.5 * env(1.8, 0.08, 0.6), 0.2)
        for i, s in enumerate([12, 16, 19, 24]): add(note_sig(root + s, 1.2, "bell", 0.7), 1.5 + i * 0.18)
    elif "bản sao" in k:
        for rep in range(3):
            for i, s in enumerate([0, 7, 12]):
                add(note_sig(root + 12 + s, 0.9, "pluck", 0.75 - rep * 0.18), rep * 0.62 + i * 0.2, pan=(-0.5, 0, 0.5)[rep])
    else:
        for i, s in enumerate([0, 4, 7, 12]): add(note_sig(root + s, 1.5, "bell", 0.8), i * 0.3)
    x = fade_edges(finish(np.column_stack([L, R]), target_rms_db=-17))
    return x

# ---------- QA máy ----------
def qa_audio(x, dur_lo, dur_hi, loop=False):
    mono = x if x.ndim == 1 else x.mean(axis=1)
    dur = len(mono) / SR
    peak = float(np.max(np.abs(x))); peak_db = 20 * math.log10(peak) if peak else -99
    rms = float(np.sqrt(np.mean(x ** 2))); rms_db = 20 * math.log10(rms) if rms else -99
    clip = int(np.sum(np.abs(x) >= 0.999))
    dc = float(abs(np.mean(mono)))
    # im lặng đầu/cuối (ngưỡng -50 dBFS)
    idx = np.where(np.abs(mono) > 10 ** (-50 / 20))[0]
    head = idx[0] / SR if len(idx) else dur; tail = dur - idx[-1] / SR if len(idx) else dur
    X = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
    f = np.fft.rfftfreq(len(mono), 1 / SR)
    centroid = float((f * X).sum() / (X.sum() or 1))
    loop_jump = float(abs(mono[0] - mono[-1])) if loop else 0.0
    score = 10.0
    if not (dur_lo <= dur <= dur_hi): score -= 3
    if peak_db > -1 or peak_db < -9: score -= 2
    if clip: score -= 3
    if not (-32 <= rms_db <= -10): score -= 2
    elif not (-26 <= rms_db <= -12): score -= 0.7
    if dc > 0.005: score -= 1
    if head > 0.35: score -= 0.7
    if not loop and tail > 1.2: score -= 0.7
    if not (80 <= centroid <= 9000): score -= 1
    if loop and loop_jump > 0.08: score -= 1.5
    return {"dur_s": round(dur, 3), "peak_db": round(peak_db, 2), "rms_db": round(rms_db, 2),
            "clip_samples": clip, "dc": round(dc, 6), "head_silence_s": round(float(head), 3),
            "tail_silence_s": round(float(tail), 3), "centroid_hz": int(centroid),
            "loop_jump": round(loop_jump, 5), "score": round(max(score, 0), 1)}

def main():
    import sys
    only = sys.argv[1] if len(sys.argv) > 1 else None  # sfx | nhac | nch | None=tất cả
    rows = list(csv.DictReader(open(ROOT / "asset-matrix.csv", encoding="utf-8-sig")))
    qa_rows, hashes = [], {}
    def emit(row, folder, x, kind_label, dur_lo, dur_hi, loop=False, extra=""):
        name = Path(row["Đường dẫn dự kiến"]).name
        path = ROOT / "assets" / folder / name
        write_wav(path, x)
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        dup = h in hashes; hashes[h] = row["ID"]
        q = qa_audio(x, dur_lo, dur_hi, loop)
        if dup: q["score"] = max(0, q["score"] - 3)
        qa_rows.append({"ID": row["ID"], "loai": row["Loại"], "ten_matrix": row["Tên tài sản"],
                        "synth": kind_label, "file": str(path.relative_to(ROOT)),
                        "sr": SR, "channels": 1 if x.ndim == 1 else 2, **q,
                        "sha256": h[:16], "trung_hash": "CO" if dup else "khong",
                        "qa_loai": "QA may - CHUA CO NGUOI NGHE", "ghi_chu": extra})
        return q
    # SFX 200
    sfx_rows = [r for r in rows if r["Loại"] == "SFX"] if only in (None, "sfx") else []
    stage_count = {}
    for i, r in enumerate(sfx_rows):
        stage = r["Cảnh/giai đoạn"]; pool = STAGE_KINDS.get(stage, SFX_KINDS)
        cnt = stage_count.get(stage, 0); stage_count[stage] = cnt + 1
        kind = pool[cnt % len(pool)]  # xoay đều trong họ tiếng của giai đoạn
        for attempt in range(3):
            x = fade_edges(finish(sfx(kind, 10000 + i * 17 + attempt * 7919), target_rms_db=-19))
            q = qa_audio(x, 0.25, 4.5)
            if q["score"] >= 7: break
        emit(r, "sfx", x, kind, 0.25, 4.5, extra=f"stage={stage}; attempt={attempt+1}")
    print("SFX xong", len(sfx_rows), flush=True)
    # Nhạc nền 60
    mood_count = {}
    if only in (None, "nhac"): pass
    else: rows = [r for r in rows if r["Loại"] != "Nhạc nền"]
    for i, r in enumerate([r for r in rows if r["Loại"] == "Nhạc nền"] if only in (None, "nhac") else []):
        mood = next(k for k in MOODS if k in r["Tên tài sản"])
        variant = mood_count.get(mood, 0); mood_count[mood] = variant + 1
        for attempt in range(3):
            x, info = music(mood, variant, 50000 + i * 131 + attempt * 7919)
            q = qa_audio(x, 30, 60, loop=True)
            if q["score"] >= 7: break
        emit(r, "nhac", x, f"nhac-nen:{mood}", 30, 60, loop=True,
             extra=f"variant={variant+1}/10 tempo={info['tempo']} bars={info['bars']} root_midi={info['root_midi']} prog={info['prog']} lead={info['lead']} attempt={attempt+1}")
        print(r["ID"], mood, variant + 1, q, flush=True)
    # Nhạc chuyển 30
    nch_count = {}
    for i, r in enumerate([r for r in rows if r["Loại"] == "Nhạc chuyển"] if only in (None, "nch") else []):
        key = r["Tên tài sản"].split("—")[0].replace("Nhạc chuyển", "").strip()
        variant = nch_count.get(key, 0); nch_count[key] = variant + 1
        for attempt in range(3):
            x = sting(key, variant, 90000 + i * 71 + attempt * 7919)
            q = qa_audio(x, 3, 6)
            if q["score"] >= 7: break
        emit(r, "nhac-chuyen", x, f"nhac-chuyen:{key}", 3, 6, extra=f"variant={variant+1}/3 attempt={attempt+1}")
    print("NCH xong", flush=True)
    out = ROOT / "assets" / "qa-audio.csv"
    if only and out.exists():  # giữ QA các loại không chạy lại, thay loại vừa chạy
        keep_types = {"sfx": "SFX", "nhac": "Nhạc nền", "nch": "Nhạc chuyển"}
        old = [r for r in csv.DictReader(open(out, encoding="utf-8")) if r["loai"] != keep_types[only]]
        order = {"SFX": 0, "Nhạc nền": 1, "Nhạc chuyển": 2}
        qa_rows = sorted(old + qa_rows, key=lambda r: (order[r["loai"]], r["ID"]))
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.DictWriter(fh, fieldnames=list(qa_rows[0].keys())); wtr.writeheader(); wtr.writerows(qa_rows)
    from collections import Counter
    print(Counter(r["loai"] for r in qa_rows))
    print("score min", min(float(r["score"]) for r in qa_rows), "duoi7", sum(float(r["score"]) < 7 for r in qa_rows),
          "trung hash", sum(r["trung_hash"] == "CO" for r in qa_rows), "clip", sum(r["clip_samples"] for r in qa_rows))
    print("QA ->", out)

if __name__ == "__main__":
    main()
