#!/usr/bin/env python3
"""Whisper nghe lại mẫu thoại XE39/XE40/XE42 đối chiếu chữ kịch bản.
Chạy bằng venv oddstick (faster-whisper, model small, CPU int8):
  ~/workspace/oddstick-gym-trailers/.venv/bin/python cong-cu-am-vfx/whisper_qa_xe39_xe40_xe42.py
PyAV trong venv đó lỗi mở file trực tiếp -> giải mã bằng soundfile/numpy, resample 16k.
Mẫu: 7 câu/tập, phủ các vai. Khớp = tỉ lệ từ (bỏ dấu câu, thường hoá;
báo cả bản giữ dấu và bỏ dấu tiếng Việt). Đây là kiểm máy, CHƯA người nghe.
"""
import difflib, json, re, sys, unicodedata
from pathlib import Path
import wave
import numpy as np
from faster_whisper import WhisperModel

def read_wav(path):
    with wave.open(str(path)) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    dt = {2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float32) / float(2 ** (8 * sw - 1))
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr

ROOT = Path(__file__).resolve().parent.parent
GIONG = ROOT / "assets" / "tts-thu" / "giong"
SAMPLES = {  # 7 cau/tap, phu moi vai
    "XE39": [1, 2, 3, 5, 10, 15, 18],  # Tu, Bac lai do, Na, Bap, Bac lai do, Na, Bac lai do
    "XE40": [1, 2, 3, 5, 10, 16, 18],  # Tu, Chu quan deo, Na, Bap, Na, Chu quan deo, Na
    "XE42": [1, 2, 4, 8, 13, 17, 18],  # Tu, Na, Bap, Na, Bap, Em ut cua Tu, Na
}

def norm(t, strip_diac=False):
    t = t.lower()
    if strip_diac:
        t = "".join(c for c in unicodedata.normalize("NFD", t)
                    if unicodedata.category(c) != "Mn").replace("đ", "d")
    return re.findall(r"[a-zà-ỹ0-9]+", t)

def ratio(a, b):
    return round(difflib.SequenceMatcher(None, a, b).ratio(), 3)

model = WhisperModel("small", device="cpu", compute_type="int8")
_qp = GIONG / "whisper-qa.json"
out = json.loads(_qp.read_text(encoding="utf-8")) if _qp.exists() else {}
for ep, scenes in ((k, SAMPLES[k]) for k in (sys.argv[1:] or SAMPLES)):
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    by = {s["scene"]: s for s in d["scenes"]}
    rows = []
    for sc in scenes:
        s = by[sc]
        # ưu tiên bản đã xử lý hiệu ứng (vẹt/bộ đàm/atempo) nếu có
        cand = GIONG / "mix-tmp" / f"{ep}-{sc:02d}-out.wav"
        path = cand if cand.exists() else GIONG / f"{ep}-{sc:02d}.wav"
        x, sr = read_wav(path)
        if sr != 16000:
            n = int(len(x) * 16000 / sr)
            x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
        segs, info = model.transcribe(x, language="vi", beam_size=5)
        heard = " ".join(seg.text.strip() for seg in segs).strip()
        r = {"scene": sc, "speaker": s["speaker"], "file": path.name,
             "script": s["text"], "whisper": heard,
             "match_diac": ratio(norm(s["text"]), norm(heard)),
             "match_nodiac": ratio(norm(s["text"], True), norm(heard, True)),
             "lang_prob": round(float(info.language_probability), 3)}
        rows.append(r); print(ep, r, flush=True)
    out[ep] = {"rows": rows,
               "avg_match_diac": round(sum(r["match_diac"] for r in rows) / len(rows), 3),
               "avg_match_nodiac": round(sum(r["match_nodiac"] for r in rows) / len(rows), 3)}
    import fcntl
    with open(GIONG / ".whisper-qa.lock", "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        cur = json.loads((GIONG/"whisper-qa.json").read_text(encoding="utf-8")) if (GIONG/"whisper-qa.json").exists() else {}
        cur[ep] = out[ep]
        (GIONG / "whisper-qa.json").write_text(json.dumps(cur, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
print("DONE", {k: (v["avg_match_diac"], v["avg_match_nodiac"]) for k, v in out.items()})
