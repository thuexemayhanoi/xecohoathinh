#!/usr/bin/env python3
"""
VFX code PIL nguyên bản Xe Cộ Hoạt Hình: 150 ID theo asset-matrix.csv.
Mỗi ID: PNG alpha 512x512 (khung đỉnh) + WebM alpha VP9 256x256 12fps 1.5s + JSON mô tả.
Contact sheet 3 tấm để kiểm mắt. QA máy -> assets/qa-vfx.csv (điểm máy + đã xem contact sheet).
"""
import csv, hashlib, json, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "vfx"; OUT.mkdir(parents=True, exist_ok=True)
PALETTES = [
    [(255, 183, 3), (251, 133, 0), (255, 209, 102), (2, 195, 154)],
    [(0, 180, 216), (144, 224, 239), (2, 195, 154), (255, 209, 102)],
    [(239, 71, 111), (255, 209, 102), (255, 140, 170), (255, 255, 255)],
    [(131, 56, 236), (255, 0, 110), (58, 134, 255), (255, 209, 102)],
    [(6, 214, 160), (255, 209, 102), (17, 138, 178), (255, 255, 255)],
    [(255, 112, 67), (255, 202, 40), (38, 198, 218), (255, 255, 255)],
]
KINDS = ["sao-no", "khoi-puff", "toc-do", "tim-bay", "tia-lua", "bong-bong", "confetti",
         "vong-song", "tia-set", "xoay-oc", "giot-nuoc", "la-bay", "not-nhac", "dau-hoi-than",
         "bui-banh-xe", "cau-vong", "banh-rang", "mu-xe-mini", "sao-quay-dau", "lua-hai"]
STAGE_KINDS = {
    "Hiệu ứng luật kích hoạt": ["sao-no", "tia-set", "vong-song", "xoay-oc", "cau-vong", "mu-xe-mini", "tia-lua", "giot-nuoc"],
    "Hiệu ứng rắc rối tăng cấp": ["khoi-puff", "toc-do", "bui-banh-xe", "tia-lua", "sao-quay-dau", "banh-rang", "dau-hoi-than"],
    "Hiệu ứng chốt hài": ["tim-bay", "confetti", "bong-bong", "sao-no", "not-nhac", "la-bay", "lua-hai"],
}

def star(d, cx, cy, r, rot, fill, inner=0.45, points=5):
    pts = []
    for i in range(points * 2):
        rad = r if i % 2 == 0 else r * inner
        a = rot + i * math.pi / points - math.pi / 2
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    d.polygon(pts, fill=fill)

def heart(d, cx, cy, s, fill):
    d.ellipse([cx - s, cy - s * 0.75, cx, cy + s * 0.25], fill=fill)
    d.ellipse([cx, cy - s * 0.75, cx + s, cy + s * 0.25], fill=fill)
    d.polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05), (cx, cy + s)], fill=fill)

def frame(kind, seed, p, size=512):
    """p: 0..1 tiến trình hiệu ứng. Trả RGBA."""
    rng = np.random.default_rng(seed)
    pal = PALETTES[seed % len(PALETTES)]
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx = cy = size / 2
    ease = 1 - (1 - p) ** 3
    fade = int(255 * (1 if p < 0.7 else max(0.15, 1 - (p - 0.7) / 0.3 * 0.85)))
    n = 14 + seed % 10
    parts = [(rng.random() * 2 * math.pi, 0.25 + rng.random() * 0.75, 0.5 + rng.random(),
              rng.integers(0, len(pal))) for _ in range(n)]
    if kind == "sao-no":
        for a, dist, sc, ci in parts:
            r = ease * dist * size * 0.42
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            star(d, x, y, size * 0.045 * sc * (0.4 + ease), a + p * 3, pal[ci] + (fade,))
        star(d, cx, cy, size * 0.13 * (0.3 + ease), p * 2, pal[0] + (fade,), points=8)
    elif kind == "khoi-puff":
        for i, (a, dist, sc, ci) in enumerate(parts):
            r = ease * dist * size * 0.30
            x = cx + r * math.cos(a); y = cy + r * math.sin(a) * 0.7 - ease * size * 0.10
            rad = size * (0.05 + 0.10 * ease) * sc
            grey = 210 + (i % 3) * 15
            d.ellipse([x - rad, y - rad * 0.8, x + rad, y + rad * 0.8], fill=(grey, grey, grey + 5, int(fade * 0.75)))
    elif kind == "toc-do":
        for i in range(16):
            y = size * (0.12 + 0.76 * rng.random()); ln = size * (0.25 + 0.45 * rng.random()) * (0.4 + ease)
            x0 = size * 1.05 - ease * size * 1.25 - (i % 4) * size * 0.06
            wdt = max(3, int(size * 0.012 * (1 + rng.random())))
            d.line([x0, y, x0 + ln, y], fill=pal[i % len(pal)] + (fade,), width=wdt)
            d.ellipse([x0 - wdt, y - wdt, x0 + wdt, y + wdt], fill=pal[i % len(pal)] + (fade,))
    elif kind == "tim-bay":
        for a, dist, sc, ci in parts[:12]:
            x = cx + math.cos(a) * dist * size * 0.36 + math.sin(p * 6 + a) * size * 0.02
            y = cy + size * 0.32 - ease * dist * size * 0.62
            heart(d, x, y, size * 0.045 * sc * (0.5 + ease * 0.7), pal[ci % 3] + (fade,))
    elif kind == "tia-lua":
        for a, dist, sc, ci in parts:
            r0 = ease * dist * size * 0.18; r1 = r0 + size * 0.16 * sc
            d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a),
                    cx + r1 * math.cos(a), cy + r1 * math.sin(a)],
                   fill=pal[ci] + (fade,), width=max(3, int(size * 0.01)))
            d.ellipse([cx + r1 * math.cos(a) - 5, cy + r1 * math.sin(a) - 5,
                       cx + r1 * math.cos(a) + 5, cy + r1 * math.sin(a) + 5], fill=(255, 240, 180, fade))
    elif kind == "bong-bong":
        for a, dist, sc, ci in parts[:13]:
            x = cx + math.cos(a) * dist * size * 0.36
            y = cy + size * 0.36 - ease * dist * size * 0.7
            rad = size * 0.055 * sc * (0.6 + ease * 0.6)
            d.ellipse([x - rad, y - rad, x + rad, y + rad], outline=pal[ci] + (fade,), width=max(3, int(size * 0.008)))
            d.ellipse([x - rad * 0.45, y - rad * 0.55, x - rad * 0.1, y - rad * 0.2], fill=(255, 255, 255, int(fade * 0.8)))
    elif kind == "confetti":
        for a, dist, sc, ci in parts:
            x = cx + math.cos(a) * dist * size * 0.42
            y = cy - size * 0.38 + ease * dist * size * 0.78
            wdt, hgt = size * 0.035 * sc, size * 0.018 * sc
            rot = a + p * 7
            pts = [(x + dx * math.cos(rot) - dy * math.sin(rot), y + dx * math.sin(rot) + dy * math.cos(rot))
                   for dx, dy in ((-wdt, -hgt), (wdt, -hgt), (wdt, hgt), (-wdt, hgt))]
            d.polygon(pts, fill=pal[ci] + (fade,))
    elif kind == "vong-song":
        squash = 0.55 + (seed % 5) * 0.09; ox = ((seed // 7) % 5 - 2) * size * 0.02
        for i in range(3 + seed % 3):
            rr = ease * size * (0.10 + i * (0.09 + (seed % 4) * 0.015))
            if rr > 4:
                d.ellipse([cx + ox - rr, cy - rr * squash, cx + ox + rr, cy + rr * squash],
                          outline=pal[(i + seed) % len(pal)] + (int(fade * (1 - i * 0.15)),), width=max(4, int(size * (0.010 + (seed % 3) * 0.003))))
        star(d, cx + ox, cy, size * (0.05 + (seed % 4) * 0.012) * (0.4 + ease), p * 4 + seed, pal[seed % len(pal)] + (fade,), points=5 + seed % 4)
    elif kind == "tia-set":
        for j in range(3):
            x = cx + (j - 1) * size * 0.24; pts = [(x, size * 0.08)]
            steps = 6
            for i in range(1, steps + 1):
                pts.append((x + (rng.random() - 0.5) * size * 0.16, size * 0.08 + ease * size * 0.8 * i / steps))
            d.line(pts, fill=pal[j % len(pal)] + (fade,), width=max(5, int(size * 0.018)), joint="curve")
            d.line(pts, fill=(255, 255, 220, fade), width=max(2, int(size * 0.006)), joint="curve")
    elif kind == "xoay-oc":
        for arm in range(3):
            pts = []
            for i in range(60):
                q = i / 59 * ease; a = arm * 2.1 + q * 7 + p * 3; r = q * size * 0.44
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            if len(pts) > 1:
                d.line(pts, fill=pal[arm % len(pal)] + (fade,), width=max(5, int(size * 0.016)))
        for a, dist, sc, ci in parts[:8]:
            star(d, cx + math.cos(a + p * 4) * dist * size * 0.4, cy + math.sin(a + p * 4) * dist * size * 0.4,
                 size * 0.03 * sc, a, pal[ci] + (fade,))
    elif kind == "giot-nuoc":
        for a, dist, sc, ci in parts[:14]:
            x = cx + math.cos(a) * dist * size * 0.4
            y = cy - size * 0.05 + ease * dist * size * 0.42 - math.sin(min(ease, 1) * math.pi) * size * 0.18
            s = size * 0.035 * sc
            d.polygon([(x, y - s * 1.5), (x - s, y + s * 0.5), (x + s, y + s * 0.5)], fill=pal[ci] + (fade,))
            d.ellipse([x - s, y - s * 0.2, x + s, y + s * 1.1], fill=pal[ci] + (fade,))
    elif kind == "la-bay":
        for a, dist, sc, ci in parts[:12]:
            x = cx + math.cos(a) * dist * size * 0.42 + math.sin(p * 5 + a) * size * 0.04
            y = cy - size * 0.36 + ease * dist * size * 0.74
            s = size * 0.05 * sc; rot = a + p * 5
            pts = [(x + s * math.cos(rot), y + s * math.sin(rot)),
                   (x + s * 0.4 * math.cos(rot + 1.8), y + s * 0.4 * math.sin(rot + 1.8)),
                   (x - s * math.cos(rot), y - s * math.sin(rot)),
                   (x + s * 0.4 * math.cos(rot - 1.8), y + s * 0.4 * math.sin(rot - 1.8))]
            d.polygon(pts, fill=(90 + ci * 30, 190, 90, fade) if ci % 2 else pal[ci] + (fade,))
    elif kind == "not-nhac":
        try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size * 0.16))
        except Exception: font = ImageFont.load_default()
        for i, (a, dist, sc, ci) in enumerate(parts[:9]):
            x = cx + math.cos(a) * dist * size * 0.38
            y = cy + size * 0.3 - ease * dist * size * 0.6
            d.text((x, y), "♪" if i % 2 else "♫", font=font, fill=pal[ci] + (fade,), anchor="mm")
    elif kind == "dau-hoi-than":
        try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(size * 0.30 * (0.5 + ease * 0.6)))
        except Exception: font = ImageFont.load_default()
        ch = "!" if seed % 2 else "?"
        for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
            d.text((cx + dx, cy + dy), ch, font=font, fill=(255, 255, 255, fade), anchor="mm")
        d.text((cx, cy), ch, font=font, fill=pal[0] + (fade,), anchor="mm")
        for a, dist, sc, ci in parts[:8]:
            star(d, cx + math.cos(a) * size * 0.4, cy + math.sin(a) * size * 0.4, size * 0.03 * sc, a, pal[ci] + (fade,))
    elif kind == "bui-banh-xe":
        for i, (a, dist, sc, ci) in enumerate(parts):
            x = cx - size * 0.36 + ease * dist * size * 0.55
            y = cy + size * 0.26 - abs(math.sin(a)) * ease * size * 0.2
            rad = size * (0.04 + 0.08 * ease) * sc
            tan = (214, 188, 150) if i % 2 else (190, 165, 130)
            d.ellipse([x - rad, y - rad * 0.75, x + rad, y + rad * 0.75], fill=tan + (int(fade * 0.8),))
    elif kind == "cau-vong":
        cols = [(255, 89, 94), (255, 170, 60), (255, 220, 80), (90, 200, 110), (70, 160, 255), (160, 100, 255)]; cols = cols[seed % 3:] + cols[:seed % 3]
        for i, c in enumerate(cols):
            rr = size * (0.38 + parts[0][1] * 0.07 - i * 0.045) * (0.3 + 0.7 * ease)
            d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 180, 360, fill=c + (fade,), width=max(6, int(size * 0.038)))
        for sx in (-1, 1):
            x = cx + sx * size * (0.36 + parts[0][1] * 0.07) * (0.3 + 0.7 * ease)
            for dx, dy, rad in ((-0.05, 0, 0.07), (0.02, -0.03, 0.09), (0.08, 0, 0.06)):
                d.ellipse([x + (dx - rad) * size, cy + (dy - rad) * size, x + (dx + rad) * size, cy + (dy + rad) * size],
                          fill=(255, 255, 255, int(fade * 0.95)))
    elif kind == "banh-rang":
        for gx, gy, gr, direction in ((cx - size * (0.02 + (seed % 4) * 0.03), cy + size * ((seed // 5) % 3 - 1) * 0.04, 0.20 + parts[0][1] * 0.07, 1), (cx + size * (0.26 + (seed % 3) * 0.04), cy - size * (0.22 + (seed % 4) * 0.03), 0.10 + parts[1][1] * 0.05, -1)):
            r = size * gr * (0.5 + ease * 0.6)
            for i in range(8):
                a = direction * p * 4 + parts[2][0] + i * math.pi / 4
                d.polygon([(gx + r * 0.78 * math.cos(a - 0.16), gy + r * 0.78 * math.sin(a - 0.16)),
                           (gx + r * math.cos(a - 0.10), gy + r * math.sin(a - 0.10)),
                           (gx + r * math.cos(a + 0.10), gy + r * math.sin(a + 0.10)),
                           (gx + r * 0.78 * math.cos(a + 0.16), gy + r * 0.78 * math.sin(a + 0.16))],
                          fill=pal[seed % len(pal)] + (fade,))
            d.ellipse([gx - r * 0.8, gy - r * 0.8, gx + r * 0.8, gy + r * 0.8], fill=pal[(seed + 1) % len(pal)] + (fade,))
            d.ellipse([gx - r * 0.32, gy - r * 0.32, gx + r * 0.32, gy + r * 0.32], fill=(0, 0, 0, 0))
    elif kind == "mu-xe-mini":
        # mũ xanh ngọc + xe vàng trên đỉnh (biểu tượng dự án, vẽ code đơn giản)
        s = size * (0.5 + ease * 0.5)
        d.pieslice([cx - s * 0.34, cy - s * 0.05, cx + s * 0.34, cy + s * 0.55], 180, 360, fill=(0, 180, 170, fade))
        d.rectangle([cx - s * 0.42, cy + s * 0.22, cx + s * 0.46, cy + s * 0.31], fill=(0, 150, 145, fade))
        d.line([cx - s * 0.34, cy + s * 0.10, cx + s * 0.34, cy + s * 0.10], fill=(255, 200, 40, fade), width=max(4, int(s * 0.03)))
        wy = cy - s * 0.16
        for wx in (cx - s * 0.16, cx + s * 0.17):
            d.ellipse([wx - s * 0.075, wy - s * 0.075, wx + s * 0.075, wy + s * 0.075], outline=(40, 40, 50, fade), width=max(4, int(s * 0.03)))
        d.line([cx - s * 0.16, wy, cx - s * 0.02, wy - s * 0.13, cx + s * 0.10, wy - s * 0.13, cx + s * 0.17, wy],
               fill=(255, 183, 3, fade), width=max(5, int(s * 0.045)), joint="curve")
        d.ellipse([cx - s * 0.05, wy - s * 0.20, cx + s * 0.13, wy - s * 0.10], fill=(255, 220, 120, fade))
        for a, dist, sc, ci in parts[:8]:
            star(d, cx + math.cos(a) * size * 0.42, cy + math.sin(a) * size * 0.4, size * 0.028 * sc, a, pal[ci] + (fade,))
    elif kind == "sao-quay-dau":
        rx = size * (0.27 + (seed % 5) * 0.025); ry = rx * (0.34 + (seed % 3) * 0.07)
        for i in range(4 + seed % 3):
            a = p * 6.28 + seed + i * 2 * math.pi / (4 + seed % 3)
            x = cx + math.cos(a) * rx; y = cy - size * 0.08 + math.sin(a) * ry
            star(d, x, y, size * (0.042 + (seed % 4) * 0.008), a, pal[(i + seed) % len(pal)] + (fade,))
        d.arc([cx - rx, cy - size * 0.08 - ry, cx + rx, cy - size * 0.08 + ry], 0, 360,
              fill=(255, 255, 255, int(fade * 0.55)), width=max(3, int(size * 0.008)))
    elif kind == "lua-hai":
        for i, (a, dist, sc, ci) in enumerate(parts[:12]):
            x = cx + (i / 11 - 0.5) * size * 0.62
            h = size * (0.22 + 0.3 * abs(math.sin(a + p * 8))) * ease
            wdt = size * 0.055 * sc
            col = [(255, 90, 40), (255, 150, 30), (255, 205, 60)][i % 3]
            d.polygon([(x - wdt, cy + size * 0.34), (x + math.sin(p * 9 + i) * size * 0.03, cy + size * 0.34 - h),
                       (x + wdt, cy + size * 0.34)], fill=col + (fade,))
    else:
        raise ValueError(kind)
    return img

def render_webm(kind, seed, path, frames=18, fps=12, size=256):
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{size}x{size}", "-r", str(fps), "-i", "-",
         "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "32",
         "-deadline", "realtime", "-cpu-used", "6", str(path)],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(frames):
        proc.stdin.write(frame(kind, seed, i / (frames - 1), size).tobytes())
    proc.stdin.close(); err = proc.stderr.read().decode(); proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg webm loi: {err[:500]}")

def main():
    rows = list(csv.DictReader(open(ROOT / "asset-matrix.csv", encoding="utf-8-sig")))
    vfx = [r for r in rows if r["Loại"] == "VFX"]
    qa, hashes, thumbs = [], {}, []
    for i, r in enumerate(vfx):
        stage = r["Cảnh/giai đoạn"]; pool = STAGE_KINDS.get(stage, KINDS)
        ep = int(r["Tập sử dụng"][2:]) if r["Tập sử dụng"].startswith("XE") else i
        kind = pool[(ep + i // 50) % len(pool)]
        seed = 70000 + i * 37
        base = Path(r["Đường dẫn dự kiến"]).stem
        png = OUT / f"{base}.png"; webm = OUT / f"{base}.webm"; js = OUT / f"{base}.json"
        img = frame(kind, seed, 0.62, 512); img.save(png)
        render_webm(kind, seed, webm)
        alpha = np.asarray(img)[:, :, 3]
        cover = float((alpha > 16).mean() * 100)
        bbox = img.getbbox()
        h = hashlib.sha256(png.read_bytes()).hexdigest()
        dup = h in hashes; hashes[h] = r["ID"]
        score = 10.0
        if cover < 0.5: score -= 4
        elif cover < 2: score -= 1.5
        if cover > 75: score -= 2
        if bbox is None: score -= 5
        if webm.stat().st_size < 2000: score -= 2
        if dup: score -= 3
        meta = {"id": r["ID"], "ten_matrix": r["Tên tài sản"], "tap": r["Tập sử dụng"],
                "giai_doan": stage, "hieu_ung_code": kind, "seed": seed,
                "png": png.name, "webm_alpha": webm.name, "webm": "VP9 yuva420p 256x256 12fps 18 khung 1.5s",
                "nguon": "code PIL nguyen ban cong-cu-am-vfx/render_vfx.py", "qa_may": round(score, 1)}
        js.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        qa.append({"ID": r["ID"], "ten_matrix": r["Tên tài sản"], "hieu_ung": kind,
                   "file_png": str(png.relative_to(ROOT)), "file_webm": str(webm.relative_to(ROOT)),
                   "alpha_cover_pct": round(cover, 2), "bbox": str(bbox),
                   "png_bytes": png.stat().st_size, "webm_bytes": webm.stat().st_size,
                   "sha256_png": h[:16], "trung_hash": "CO" if dup else "khong",
                   "diem_may_10": round(score, 1),
                   "qa_loai": "QA may + xem contact sheet; chua ghep vao phim"})
        thumbs.append((r["ID"], kind, img.copy()))
        if (i + 1) % 25 == 0: print(i + 1, "/", len(vfx), flush=True)
    # contact sheets 50/tấm, nền caro để thấy alpha
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except Exception: font = ImageFont.load_default()
    for sheet in range(3):
        part = thumbs[sheet * 50:(sheet + 1) * 50]
        cols, rows_n, cell = 10, 5, 190
        sheet_img = Image.new("RGB", (cols * cell, rows_n * (cell + 26)), (245, 245, 245))
        d = ImageDraw.Draw(sheet_img)
        for idx, (vid, kind, img) in enumerate(part):
            x0 = (idx % cols) * cell; y0 = (idx // cols) * (cell + 26)
            for yy in range(0, cell, 24):
                for xx in range(0, cell, 24):
                    if (xx // 24 + yy // 24) % 2:
                        d.rectangle([x0 + xx, y0 + yy, x0 + xx + 24, y0 + yy + 24], fill=(205, 205, 215))
            th = img.resize((cell, cell), Image.LANCZOS)
            sheet_img.paste(th, (x0, y0), th)
            d.rectangle([x0, y0 + cell, x0 + cell, y0 + cell + 26], fill=(30, 30, 40))
            d.text((x0 + 5, y0 + cell + 4), f"{vid} {kind}", font=font, fill=(255, 255, 255))
        sp = OUT / f"contact-sheet-{sheet + 1}.jpg"
        sheet_img.save(sp, quality=88); print("sheet", sp)
    out = ROOT / "assets" / "qa-vfx.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wtr = csv.DictWriter(fh, fieldnames=list(qa[0].keys())); wtr.writeheader(); wtr.writerows(qa)
    print("VFX", len(qa), "min score", min(q["diem_may_10"] for q in qa),
          "duoi7", sum(q["diem_may_10"] < 7 for q in qa), "trung", sum(q["trung_hash"] == "CO" for q in qa))
    from collections import Counter; print(Counter(q["hieu_ung"] for q in qa))

if __name__ == "__main__":
    main()
