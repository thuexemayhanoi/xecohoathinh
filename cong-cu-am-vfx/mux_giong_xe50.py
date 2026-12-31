#!/usr/bin/env python3
"""Căn thoại VieNeu vào mốc cảnh + ducking nhạc/SFX + loudnorm -14 LUFS + mux.
Chạy bằng python hệ thống (numpy/soundfile lấy từ .venv-tts):
  .venv-tts/bin/python cong-cu-am-vfx/mux_giong_xe50.py
Vào: tap/XE##/XE##.mp4 (giữ nguyên), assets/tts-thu/giong/XE##-NN.wav
Ra:  tap/XE##/XE##-giong.mp4 + tap/XE##/XE##-upload.mp4 (720x1280 H.264 750kbps AAC 128k faststart, từ bản giong), assets/tts-thu/giong/mix-log.json
Quy tắc: thoại đặt start+0.15s; nếu dài hơn cửa sổ cảnh (end-start-0.30) thì
atempo tăng tốc đúng tỉ lệ cần (không cắt chữ); ghi hệ số từng câu vào log.
Nhạc/SFX gốc hạ -5 dB + sidechaincompress ducking theo thoại. Loudnorm 2-pass.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
GIONG = ROOT / "assets" / "tts-thu" / "giong"
TMP = GIONG / "mix-tmp"; TMP.mkdir(parents=True, exist_ok=True)
SR = 48000

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL", " ".join(map(str, cmd))[:300]); print(r.stderr[-3000:]); sys.exit(1)
    return r

def trim_silence(x, sr, thresh=0.01, pad=0.03):
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * sr)); b = min(len(x), idx[-1] + int(pad * sr))
    return x[a:b]

def process_line(ep, s):
    """Trả (mảng mono float32 đã xử lý hiệu ứng+tốc độ, hệ số tốc độ, dài gốc)."""
    src = GIONG / f"{ep}-{s['scene']:02d}.wav"
    x, sr = sf.read(str(src), dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = trim_silence(x, sr)
    dur0 = len(x) / sr
    window = (s["end"] - s["start"]) - 0.30
    tempo = dur0 / window if dur0 > window else 1.0
    filters = []
    # XE50: không EQ/vang đặc biệt cho vai nào (Mẹ của Tú giữ nguyên preset)
    if tempo > 1.001:
        filters.append(f"atempo={tempo:.4f}")
    if filters:
        tin = TMP / f"{ep}-{s['scene']:02d}-in.wav"; tout = TMP / f"{ep}-{s['scene']:02d}-out.wav"
        sf.write(str(tin), x, sr)
        run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", str(tin), "-af", ",".join(filters),
             "-ar", str(SR), str(tout)])
        x, sr = sf.read(str(tout), dtype="float32")
        if x.ndim > 1:
            x = x.mean(axis=1)
    # chuẩn hoá đỉnh từng câu về -3 dBFS để thoại đều nhau (không nén)
    peak = float(np.abs(x).max()) if len(x) else 0
    if peak > 0:
        x = x * (10 ** (-3 / 20) / peak)
    return x, round(tempo, 3), round(dur0, 3), round(len(x) / SR, 3)

def loudnorm_measure(path):
    r = run(["ffmpeg", "-i", str(path), "-af",
             "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0))

results = json.loads((GIONG/"mix-log.json").read_text(encoding="utf-8")) if (GIONG/"mix-log.json").exists() else {}
for ep in (sys.argv[1:] or ["XE50"]):
    d = json.loads((ROOT / "kich-ban" / f"{ep}.json").read_text(encoding="utf-8"))
    total = d["duration_sec"]
    voice = np.zeros(int(total * SR), dtype=np.float32)
    lines = []
    for s in d["scenes"]:
        x, tempo, dur0, dur1 = process_line(ep, s)
        at = int((s["start"] + 0.15) * SR)
        end = min(len(voice), at + len(x))
        voice[at:end] += x[: end - at]
        lines.append({"scene": s["scene"], "speaker": s["speaker"], "text": s["text"],
                      "start": s["start"], "end": s["end"], "tts_dur_s": dur0,
                      "placed_dur_s": dur1, "tempo": tempo,
                      "overflow_s": round(max(0.0, s["start"] + 0.15 + dur1 - s["end"]), 3)})
        print(ep, lines[-1], flush=True)
    vpath = TMP / f"{ep}-voice.wav"; sf.write(str(vpath), voice, SR)
    src_mp4 = ROOT / "tap" / ep / f"{ep}.mp4"
    mix = TMP / f"{ep}-mix.wav"
    # bed = audio gốc (nhạc+SFX) hạ -5dB, sidechain duck theo thoại; thoại stereo
    fc = ("[0:a]aresample=48000,volume=0.56[bed];"
          "[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,asplit=2[vox][sc];"
          "[bed][sc]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=300:makeup=1[duck];"
          "[duck][vox]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[mix]")
    run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", str(src_mp4), "-i", str(vpath),
         "-filter_complex", fc, "-map", "[mix]", "-t", str(total), "-ar", str(SR), str(mix)])
    meas = loudnorm_measure(mix)
    print(ep, "loudnorm pass1", meas, flush=True)
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={meas['input_i']}"
          f":measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}"
          f":measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    out_mp4 = ROOT / "tap" / ep / f"{ep}-giong.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", str(src_mp4), "-i", str(mix),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln,
         "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-t", str(total),
         "-movflags", "+faststart", str(out_mp4)])
    final = loudnorm_measure(out_mp4)
    print(ep, "final loudnorm", final, flush=True)
    up_mp4 = ROOT / "tap" / ep / f"{ep}-upload.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-threads", "2", "-i", str(out_mp4),
         "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "veryfast",
         "-b:v", "750k", "-pix_fmt", "yuv420p", "-r", "30",
         "-c:a", "aac", "-b:a", "128k", "-ar", str(SR), "-ac", "2",
         "-movflags", "+faststart", str(up_mp4)])
    print(ep, "upload done", up_mp4.stat().st_size, flush=True)
    import fcntl
    with open(GIONG / ".mix-log.lock", "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        cur = json.loads((GIONG/"mix-log.json").read_text(encoding="utf-8")) if (GIONG/"mix-log.json").exists() else {}
        cur[ep] = {"lines": lines, "mix_pass1": meas, "final": final,
                   "out": str(out_mp4.relative_to(ROOT)),
                   "upload": str(up_mp4.relative_to(ROOT))}
        (GIONG / "mix-log.json").write_text(json.dumps(cur, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
print("DONE")
