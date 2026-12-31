#!/usr/bin/env python3
"""Thu đối chứng vai phụ XE46/XE48/XE49 (preset v3 Apache-2.0), chấm bằng Whisper.
Chạy: .venv-tts/bin/python cong-cu-am-vfx/thu_vai_phu_xe46_xe48_xe49.py
Ra: assets/tts-thu/giong/thu-vai-phu/<EP>-<scene>-<preset>.wav
Không dùng 6 giọng v2 CC BY-NC (Binh/Tuyen/Vinh/Doan/Ly/Ngoc).
"""
import json, re, time, unicodedata
from pathlib import Path
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tts-thu" / "giong" / "thu-vai-phu"; OUT.mkdir(parents=True, exist_ok=True)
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

tts = Vieneu(); sr = int(getattr(tts, "sample_rate", 48000)); print("loaded sr", sr, flush=True)
for (ep, sc), presets in CAND.items():
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    s = next(x for x in d["scenes"] if x["scene"] == sc)
    for p in presets:
        path = OUT / f"{ep}-{sc:02d}-{slug(p)}.wav"
        if path.exists() and path.stat().st_size > 1000:
            print("cache", path.name); continue
        t0 = time.time(); wav = tts.infer(s["text"], voice=tts.get_preset_voice(p))
        sf.write(str(path), wav, sr)
        print(ep, sc, s["speaker"], p, round(len(wav)/sr, 2), "s infer", round(time.time()-t0, 1), flush=True)
print("DONE")
