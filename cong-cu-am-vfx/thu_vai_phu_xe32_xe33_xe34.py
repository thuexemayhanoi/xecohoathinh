#!/usr/bin/env python3
"""Thu đối chứng vai phụ XE32/XE33/XE34 (preset v3 Apache-2.0), chấm bằng Whisper.
Chạy: .venv-tts/bin/python cong-cu-am-vfx/thu_vai_phu_xe32_xe33_xe34.py
Ra: assets/tts-thu/giong/thu-vai-phu/<EP>-<scene>-<preset>.wav
Chủ tiệm XE32 dùng lại Thiền Tâm Đức (đã chốt XE07-XE09), không thử lại.
Không dùng 6 giọng v2 CC BY-NC (Binh/Tuyen/Vinh/Doan/Ly/Ngoc).
"""
import json, re, time, unicodedata
from pathlib import Path
import soundfile as sf
from vieneu import Vieneu

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tts-thu" / "giong" / "thu-vai-phu"; OUT.mkdir(parents=True, exist_ok=True)
CAND = {
    ("XE32", 2): ["Adam bựa", "Xuân Vĩnh", "Quốc Tuấn"],  # Khách sao Hỏa: Nam tự nhiên, khác Tú Hải Đăng/Chủ tiệm Thiền Tâm Đức, chất hài/khách lạ (chưa nghe)
    ("XE33", 2): ["Ngọc Linh", "Quỳnh Anh", "Thục Đoan"],  # Bà chủ quán phở: Nữ kể chuyện/đọc truyện, khác Na Ngọc Huyền; tuổi giọng chưa nghe
    ("XE34", 2): ["Minh Đức", "Phạm Tuyên", "Quốc Tuấn"],  # Nhân viên bảo hiểm vũ trụ: Nam tin tức/tự nhiên, khác Tú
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
