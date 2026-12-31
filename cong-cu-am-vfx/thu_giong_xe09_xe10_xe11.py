#!/usr/bin/env python3
"""Thu giọng VieNeu-TTS v3 (Apache-2.0) cho XE09, XE10, XE11, từng câu theo kich-ban.
Chạy: .venv-tts/bin/python cong-cu-am-vfx/thu_giong_xe09_xe10_xe11.py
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
    "Chủ tiệm": "Thiền Tâm Đức",     # Nam · Bắc · kể chuyện — đã chốt XE07/XE08, dùng lại XE09
    "Khách đi xa": "Xuân Vĩnh",      # Nam · Bắc · tự nhiên — thử đối chứng cảnh 4 XE09 Whisper 0,900/1,000 = Quốc Tuấn (chọn Xuân Vĩnh vì nghe đúng "tỉnh", khác preset Khách thuê xe XE10) > Phạm Tuyên 0,800/1,000
    "Khách kế tiếp": "Adam bựa",     # Nam · Bắc · tự nhiên — thử đối chứng cảnh 17 XE09 Whisper 1,000 = Đức Trí 1,000 > Quang Sơn 0,455; chọn Adam bựa (Bắc, tự nhiên)
    "Bà cụ": "Ngọc Linh",            # Nữ · Bắc · kể chuyện — thử đối chứng cảnh 2 XE10 Whisper 0,818 = Quỳnh Anh = Thục Đoan; chọn Ngọc Linh (kể chuyện, Bắc), tuổi giọng chưa nghe
    "Khách thuê xe": "Quốc Tuấn",    # Nam · Bắc · tự nhiên — thử đối chứng cảnh 4 XE10 Whisper 0,900/1,000 > Xuân Vĩnh 0,900/0,900 > Phạm Tuyên 0,700
    "Bác trưởng đoàn": "Thiền Tâm Đức",  # Nam · Bắc · kể chuyện — thử đối chứng cảnh 3 XE11 Whisper 0,917 > Thiện Minh 0,833 > Thanh Bình 0,750; trùng preset Chủ tiệm nhưng khác tập/vai, kỳ vọng chững chạc (chưa nghe)
}
BANNED = {"binh", "tuyen", "vinh", "doan", "ly", "ngoc"}
assert not (set(v.lower() for v in VOICES.values()) & BANNED)

jobs = []
for ep in ("XE09", "XE10", "XE11"):
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    for s in d["scenes"]:
        jobs.append((ep, s))

log_path = OUT / "log-thu.json"
prev = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
log = {"engine": "vieneu v3turbo CPU ONNX",
       "voices": {**prev.get("voices", {}), **VOICES},
       "lines": [r for r in prev.get("lines", []) if r.get("episode") not in ("XE09", "XE10", "XE11")]}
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
