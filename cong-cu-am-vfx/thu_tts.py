#!/usr/bin/env python3
"""Thử VieNeu-TTS v3 Turbo CPU (Apache-2.0 preset), 3 câu / 3 preset."""
import json, time, traceback
from pathlib import Path
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tts-thu"; OUT.mkdir(parents=True, exist_ok=True)
# Preset v3 theo audit-xalo2097 (Apache-2.0); tránh 6 giọng v2 CC BY-NC
WANT = ["Thiện Minh", "Ngọc Huyền", "Trúc Ly"]
TEXTS = [
    "Mũ ơi, xe trên mũ chạy mất rồi, chờ Tú với!",
    "Đừng hoảng, mình gỡ rối từng bước một nhé.",
    "Phượt xa thế này mà không có bánh mì thì Bắp xỉu mất!",
]
log = {"engine": "vieneu pip package, mode=v3turbo (default), CPU ONNX", "results": []}
try:
    t0 = time.time()
    tts = Vieneu()  # default v3turbo
    log["load_s"] = round(time.time() - t0, 2)
    log["sample_rate"] = getattr(tts, "sample_rate", None)
    presets = tts.list_preset_voices()
    log["presets"] = [list(p) for p in presets]
    print("PRESETS", presets, "sr", log["sample_rate"], "load_s", log["load_s"], flush=True)
    names = [p[1] if len(p) > 1 else p[0] for p in presets]
    # list_preset_voices trả (description, id); id thường là tên giọng
    chosen = []
    for w in WANT:
        hit = [n for n in names if w.lower() in str(n).lower()] or [p[0] for p in presets if w.lower() in str(p[0]).lower()]
        chosen.append(hit[0] if hit else None)
    if any(c is None for c in chosen):
        # fallback: 3 preset đầu không thuộc danh sách CC BY-NC v2
        banned = {"binh", "tuyen", "vinh", "doan", "ly", "ngoc"}
        pool = [n for n in names if str(n).strip().lower() not in banned]
        chosen = [c or pool[i] for i, c in enumerate(chosen)]
    log["chosen"] = chosen
    for i, (voice_name, text) in enumerate(zip(chosen, TEXTS), 1):
        t0 = time.time()
        voice = tts.get_preset_voice(voice_name)
        wav = tts.infer(text, voice=voice)
        dt = time.time() - t0
        sr = int(getattr(tts, "sample_rate", 48000))
        path = OUT / f"tts-thu-{i:02d}.wav"
        sf.write(str(path), wav, sr)
        dur = len(wav) / sr
        r = {"file": str(path.relative_to(ROOT)), "preset": str(voice_name), "text": text,
             "sr": sr, "duration_s": round(dur, 3), "infer_s": round(dt, 2),
             "rtf": round(dt / dur, 3) if dur else None,
             "peak": float(abs(wav).max()) if len(wav) else 0}
        log["results"].append(r); print(r, flush=True)
    log["ok"] = len(log["results"]) == 3
except Exception:
    log["ok"] = False; log["error"] = traceback.format_exc()
    print(log["error"], flush=True)
(OUT / "tts-thu-log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
print("DONE ok=", log["ok"])
