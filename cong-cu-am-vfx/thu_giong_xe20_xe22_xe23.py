#!/usr/bin/env python3
"""Thu giọng VieNeu-TTS v3 (Apache-2.0) cho XE20, XE22, XE23, từng câu theo kich-ban.
Chạy: .venv-tts/bin/python cong-cu-am-vfx/thu_giong_xe20_xe22_xe23.py
Cache: assets/tts-thu/giong/<EP>-<scene:02d>.wav (bỏ qua file đã có, >0 byte)
Log:   assets/tts-thu/giong/log-thu.json
Không dùng 6 giọng v2 CC BY-NC (Binh/Tuyen/Vinh/Doan/Ly/Ngoc).
"""
import json, time
from pathlib import Path
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tts-thu" / "giong"; OUT.mkdir(parents=True, exist_ok=True)

# Vai -> preset v3 (mô tả lấy từ list_preset_voices, xem bang-giong.md)
VOICES = {
    "Tú": "Hải Đăng",              # Nam · Bắc · tự nhiên (bang-giong.md)
    "Na": "Ngọc Huyền",             # Nữ · Bắc · tự nhiên
    "Bắp": "Thái Sơn",              # Nam · Nam · kể chuyện
    "Chủ bãi biển": "Thiện Minh",   # Nam · Bắc · kể chuyện — thử đối chứng cảnh 6 XE20 Whisper 0,917 (bỏ dấu 1,000) > Phạm Tuyên 0,833 > Thanh Bình 0,667; tuổi giọng chưa nghe
    "Thuyền trưởng phà": "Thiền Tâm Đức",  # Nam · Bắc · kể chuyện — thử đối chứng cảnh 6 XE22 Whisper 0,786 (bỏ dấu 0,929) > Thanh Bình = Minh Triết 0,643; cùng preset Bác trưởng đoàn; tuổi giọng chưa nghe
    "Chú cua giữ xe": "Adam bựa",   # Nam · Bắc · tự nhiên — thử đối chứng cảnh 4 XE23 Whisper 0,750 (bỏ dấu 0,833) > Quốc Tuấn 0,667 > Xuân Vĩnh 0,522; cùng preset Mây nhiếp ảnh XE16/Tú bản sao XE28
}
BANNED = {"binh", "tuyen", "vinh", "doan", "ly", "ngoc"}
assert not (set(v.lower() for v in VOICES.values()) & BANNED)

jobs = []
for ep in ("XE20", "XE22", "XE23"):
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    for s in d["scenes"]:
        jobs.append((ep, s))

log_path = OUT / "log-thu.json"
prev = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
log = {"engine": "vieneu v3turbo CPU ONNX",
       "voices": {**prev.get("voices", {}), **VOICES},
       "lines": [r for r in prev.get("lines", []) if r.get("episode") not in ("XE20", "XE22", "XE23")]}
done = {}
if log_path.exists():
    try:
        done = {r["file"]: r for r in json.loads(log_path.read_text(encoding="utf-8"))["lines"]}
    except Exception:
        done = {}

todo = [(ep, s) for ep, s in jobs
        if not ((OUT / f"{ep}-{s['scene']:02d}.wav").exists()
                and (OUT / f"{ep}-{s['scene']:02d}.wav").stat().st_size > 1000)]
print(f"tong {len(jobs)} cau, can thu {len(todo)}", flush=True)

tts = None
preset_cache = {}
for ep, s in jobs:
    name = f"{ep}-{s['scene']:02d}.wav"
    path = OUT / name
    if (ep, s) not in todo and name in done:
        log["lines"].append(done[name]); continue
    if tts is None:
        t0 = time.time(); tts = Vieneu()
        log["load_s"] = round(time.time() - t0, 2)
        log["sample_rate"] = int(getattr(tts, "sample_rate", 48000))
        print("loaded", log["load_s"], "sr", log["sample_rate"], flush=True)
        try:
            print("PRESETS", tts.list_preset_voices(), flush=True)
        except Exception as e:
            print("PRESETS-ERR", e, flush=True)
    preset = VOICES[s["speaker"]]
    if preset not in preset_cache:
        preset_cache[preset] = tts.get_preset_voice(preset)
    t0 = time.time()
    wav = tts.infer(s["text"], voice=preset_cache[preset])
    dt = time.time() - t0
    sr = int(getattr(tts, "sample_rate", 48000))
    sf.write(str(path), wav, sr)
    r = {"file": name, "episode": ep, "scene": s["scene"], "speaker": s["speaker"],
         "preset": preset, "text": s["text"], "start": s["start"], "end": s["end"],
         "sr": sr, "duration_s": round(len(wav) / sr, 3), "infer_s": round(dt, 2),
         "peak": round(float(abs(wav).max()), 4) if len(wav) else 0}
    log["lines"].append(r)
    print(r, flush=True)
    log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")

log["total_lines"] = len(log["lines"])
log["episodes"] = sorted({r["episode"] for r in log["lines"]})
log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
print("DONE", log["total_lines"], flush=True)
