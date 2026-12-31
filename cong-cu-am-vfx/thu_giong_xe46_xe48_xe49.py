#!/usr/bin/env python3
"""Thu giọng VieNeu-TTS v3 (Apache-2.0) cho XE46, XE48, XE49, từng câu theo kich-ban.
Chạy: .venv-tts/bin/python cong-cu-am-vfx/thu_giong_xe46_xe48_xe49.py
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
    "Chủ nhà trọ": "Thanh Bình",    # Nam · Bắc · kể chuyện — thử đối chứng cảnh 4 XE46 Whisper 0,929 (bỏ dấu 1,000) = Thiền Tâm Đức/Thiện Minh 0,929 (0,929); tuổi giọng chưa nghe
    "Nhân viên bưu điện": "Mai Anh",  # Nữ · Bắc · tin tức — thử đối chứng cảnh 2 XE48 Whisper 0,857 (bỏ dấu 0,929) = Quỳnh Anh = Ngọc Linh, chọn chất tin tức quầy bưu điện, khác Mẹ/Na; giới tính vai không ghi trong kịch bản
    "Mẹ của Tú": "Quỳnh Anh",       # Nữ · Bắc · đọc truyện — thử đối chứng cảnh 17 XE48 Whisper 0,933 = Thục Đoan 0,933 > Ngọc Linh 0,733, chọn Quỳnh Anh vì mô tả đã rõ; tuổi giọng chưa nghe
    "Hướng dẫn viên": "Phạm Tuyên",  # Nam · Bắc · tự nhiên — thử đối chứng cảnh 2 XE49 Whisper 0,933 (bỏ dấu 1,000) > Quốc Tuấn 0,933 (0,933) > Xuân Vĩnh 0,867; giới tính vai không ghi trong kịch bản
    "Bác thợ máy": "Thiền Tâm Đức",  # Nam · Bắc · kể chuyện — thử đối chứng cảnh 15 XE49 Whisper 0,667 (bỏ dấu 0,917) > Thiện Minh 0,667 (0,833) > Thanh Bình 0,500; tuổi giọng chưa nghe
}
BANNED = {"binh", "tuyen", "vinh", "doan", "ly", "ngoc"}
assert not (set(v.lower() for v in VOICES.values()) & BANNED)

jobs = []
for ep in ("XE46", "XE48", "XE49"):
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    for s in d["scenes"]:
        jobs.append((ep, s))

log_path = OUT / "log-thu.json"
log = {"engine": "vieneu v3turbo CPU ONNX", "voices": dict(VOICES), "lines": []}
def write_log():
    # merge-safe: worker khac co the dang ghi log-thu.json song song
    cur = {}
    if log_path.exists():
        try: cur = json.loads(log_path.read_text(encoding="utf-8"))
        except Exception: cur = {}
    cur["engine"] = "vieneu v3turbo CPU ONNX"
    cur["voices"] = {**cur.get("voices", {}), **VOICES}
    cur["lines"] = [r for r in cur.get("lines", []) if r.get("episode") not in ("XE46", "XE48", "XE49")] + log["lines"]
    cur["total_lines"] = len(cur["lines"])
    cur["episodes"] = sorted({r["episode"] for r in cur["lines"]})
    if "load_s" in log: cur["load_s"] = log["load_s"]
    if "sample_rate" in log: cur["sample_rate"] = log["sample_rate"]
    log_path.write_text(json.dumps(cur, ensure_ascii=False, indent=2), encoding="utf-8")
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
    write_log()

write_log()
print("DONE", len(log["lines"]), flush=True)
