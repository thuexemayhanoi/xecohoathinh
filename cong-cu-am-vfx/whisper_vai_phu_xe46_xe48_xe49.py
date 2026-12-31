#!/usr/bin/env python3
"""Whisper chấm wav đối chứng vai phụ XE46/XE48/XE49.
Chạy: ~/workspace/oddstick-gym-trailers/.venv/bin/python cong-cu-am-vfx/whisper_vai_phu_xe46_xe48_xe49.py
"""
import difflib, json, re, unicodedata, wave
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "assets" / "tts-thu" / "giong" / "thu-vai-phu"
CAND = {
    ("XE46", 4): ["Thanh Bình", "Thiền Tâm Đức", "Thiện Minh"],  # Chủ nhà trọ (tóc bạc ria): Nam kể chuyện, khác Tú, tuổi giọng chưa nghe
    ("XE48", 2): ["Mai Anh", "Quỳnh Anh", "Ngọc Linh"],          # Nhân viên bưu điện: Nữ tin tức/đọc truyện/kể chuyện, khác Na (giới tính vai không ghi trong kịch bản)
    ("XE48", 17): ["Quỳnh Anh", "Ngọc Linh", "Thục Đoan"],       # Mẹ của Tú: Nữ đọc truyện/kể chuyện, khác Na, tuổi giọng chưa nghe
    ("XE49", 2): ["Quốc Tuấn", "Phạm Tuyên", "Xuân Vĩnh"],      # Hướng dẫn viên: Nam tự nhiên, khác Tú (giới tính vai không ghi trong kịch bản)
    ("XE49", 15): ["Thanh Bình", "Thiền Tâm Đức", "Thiện Minh"], # Bác thợ máy: Nam kể chuyện, khác Tú/HDV, tuổi giọng chưa nghe
}
def slug(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def read_wav(path):
    with wave.open(str(path)) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32) / float(2 ** (8 * sw - 1))
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr
def norm(t, strip=False):
    t = t.lower()
    if strip:
        t = "".join(c for c in unicodedata.normalize("NFD", t)
                    if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.findall(r"[a-zà-ỹ0-9]+", t)
def ratio(a, b):
    return round(difflib.SequenceMatcher(None, a, b).ratio(), 3)

model = WhisperModel("small", device="cpu", compute_type="int8")
for (ep, sc), presets in CAND.items():
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    s = next(x for x in d["scenes"] if x["scene"] == sc)
    for p in presets:
        path = DIR / f"{ep}-{sc:02d}-{slug(p)}.wav"
        x, sr = read_wav(path)
        n = int(len(x) * 16000 / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        segs, info = model.transcribe(x, language="vi", beam_size=5)
        heard = " ".join(seg.text.strip() for seg in segs).strip()
        print(ep, sc, s["speaker"], "|", p, "| diac", ratio(norm(s["text"]), norm(heard)),
              "| nodiac", ratio(norm(s["text"], True), norm(heard, True)), "|", heard, flush=True)
print("DONE")
