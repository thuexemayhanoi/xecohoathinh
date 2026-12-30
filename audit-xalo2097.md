# Audit repo thuexemayhanoi/xalo2097 cho dự án Xe Cộ Hoạt Hình 50 tập (xecohoathinh)

Ngày audit: 2026-12-30. Chỉ đọc qua GitHub connector (`/opt/hatch/bin/github`, `call-read-tool get_file_contents/list_commits`, `call-tool list_branches`). Không sửa repo nguồn. Không API trả phí.
Bảng chi tiết từng món: `audit-xalo2097.csv` (715 dòng = 705 món + 10 dòng hệ thống/công cụ).

## 1. Nhánh và mốc

Repo có 7 nhánh: `main` (c88ba68, 2026-12-25), `lam-v2` (8a9175a, 2026-12-25), `claude/serene-faraday-im94s9` (= main), `khai-v2`, `lam-v1`, `v1-kho-tai-san`, `v2-phim-01`.

- `lam-v2` = mốc hoàn thành V2 698 món, đã gộp vào main ngày 25/12/2026 (`bao-cao/v2/HOAN-THANH-V2.md`).
- `main` = lam-v2 + 7 món bổ sung chủ dự án duyệt 25/12 (NGUOI-033..036, GIONG-023..025) + `kich-ban/` (56 file: sổ tay + phim-01..55), `phim/phim-01/`, `Ma-tran-lam-phim.xlsx`, `cong-cu/kich_ban/`, `cong-cu/quay/`. lam-v2 không có các thư mục này.
- Kết luận dùng nguồn: lấy từ `main`. lam-v2 chỉ là mốc đối chiếu lịch sử.

## 2. AGENTS.md — luật cứng liên quan tái dùng

- Kho 705 món cho 55 phim sci-fi 3D "Thành Phố Số 9 năm 2097", phong cách Stylized Cinematic Sci-Fi 3D (bán chân thực công nghiệp), không phải hoạt hình hài/trẻ em.
- Luật 1: không tốn tiền/API trả phí. Luật 2: chỉ đồ tự làm hoặc CC0, ghi nguồn+giấy phép từng món; giấy phép khác phải hỏi. Luật 3: nguyên bản, không logo/nhãn hiệu thật, không nhái giọng/mặt người thật.
- **Luật 6 (quan trọng nhất cho xecohoathinh): kho xalo2097 chỉ dành cho kênh này, không đưa file sang kho kênh khác.** Được chép mã/mô hình từ kho khác của chủ dự án về `nguon-co-san/`, không sửa kho gốc. `nguon-co-san/README.md` cũng dặn: "Tuyệt đối không lấy nhân vật chính, logo, nhạc hiệu của kênh khác."
  → Về pháp lý, tài sản thuộc chủ dự án/CC0/Apache-2.0 nên chủ dự án có quyền cho dùng lại; nhưng theo luật nội bộ repo, chuyển sang xecohoathinh cần chủ dự án duyệt rõ, và không dùng nguyên nhận diện Trâu Sắt/nhân vật chính/nhạc hiệu.
- Cấp chất lượng: V1 ≥40 (bản thô, cấm xuất hiện trong phim đăng YouTube), V2 ≥70 (dùng trong phim), V3 ≥92 (cận cảnh). Âm thanh V2 chấm bằng máy (Whisper kiểm chữ, đo âm lượng/đỉnh/vòng lặp/phổ bằng `cong-cu/v2/do_am.py`), ghi rõ chưa có người nghe.
- Âm thanh chuẩn: WAV 48 kHz 24 bit, đỉnh ≤ −3 dBFS. Mỗi món: thư mục `tai-san/<LOẠI>/<MÃ>-<tên>/` gồm file gốc (V1) + `v2/` (bản dùng phim) + `status.json` từng cấp + script `.py` có seed + `preview.png`. Một số món phim 1 có thêm `v3/`.
- TTS không đọc tên MC/người kể/tên giọng; nhãn người nói bỏ trước khi chạy TTS.

## 3. Số lượng thật theo loại (đếm thư mục món trên GitHub)

| Loại | main | lam-v2 | QA V2 (báo cáo HOAN-THANH-V2, thang 100) |
|---|---:|---:|---|
| MAY xe/robot | 83 | 83 | min 75, TB 84,8 |
| CANH bối cảnh | 44 | 44 | min 80, TB 84,1 |
| NGUOI nhân vật | 36 | 32 | min 71, TB 75,3 (32 món cũ) |
| SV sinh vật | 11 | 11 | min 78, TB 80,4 |
| DAOCU đạo cụ | 153 | 153 | min 83, TB 86,8 |
| VL vật liệu | 60 | 60 | min 82, TB 86,4 |
| KX kỹ xảo/VFX | 34 | 34 | min 73, TB 83,1 |
| SFX tiếng động | 216 | 216 | min 70, TB 79,0 |
| NHAC nhạc | 43 | 43 | min 73, TB 81,5 |
| GIONG giọng | 25 | 22 | min 73, TB 80,2 (22 món cũ) |
| **Tổng** | **705** | **698** | TB 82,6; 705/705 Đạt ≥70 theo checkpoint main |

Cấu trúc gốc main: `AGENTS.md`, `README.md`, `Kho-tai-san-55-phim.xlsx`, `Ma-tran-lam-phim.xlsx`, `bao-cao/` (checkpoint + ảnh lô + `v2/` 665 file QA), `cong-cu/` (khuon 29 script, v2, v3, quay 12 script, kich_ban), `kich-ban/` 56, `nguon-co-san/`, `phim/phim-01/`, `tai-san/` 10 loại trên.

`nguon-co-san/` gồm: `glb/` 40 mô hình GLB + báo cáo, `anh/` 40 ảnh xem thử, `am-thanh/` 4 script sinh âm, `nhac/` 7 ogg + cues, `nguoi-va-giong/` (MPFB + voice_director), `trau-sat-gara/`, `xaythenao3d/`, `bian-daiduong/`, `bang-dung-lai.csv` 276 dòng. `phim/phim-01/` có clip thử, lời thoại 108 câu, góc quay 103 góc. `cong-cu/v2/` 30 mục (gồm `am/` 20 script âm thanh), `cong-cu/v3/` 18 mục, `cong-cu/khuon/` 29 script khuôn, `cong-cu/quay/` 12 script quay CPU.

## 4. Hệ TTS VieNeu-TTS và 25 giọng GIONG-001..025

### Engine
- VieNeu-TTS 3.8.7, weights `pnnbao-ump/VieNeu-TTS-v3-Turbo` rev b5daee790b, chạy CPU ONNX int8, 48 kHz. Code+weights+25 preset v3: **Apache-2.0**, thương mại/YouTube được, ghi công "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + bật nhãn nội dung tổng hợp. Codec MOSS-Audio-Tokenizer-Nano Apache-2.0.
- **Cấm**: 6 giọng VieNeu v2 (Binh, Tuyen, Vinh, Doan, Ly, Ngoc) CC BY-NC 4.0 — không có trong `presets/voices.json`, không được dùng thương mại.
- Qwen3-TTS (Apache-2.0, 9 preset, đa ngữ không tiếng Việt) chỉ dự phòng nhân vật nước ngoài; CPU chậm RTF 4,5–8 theo README voice_director.
- Đường sinh giọng trong repo: `cong-cu/v2/am/giong_doc.py` (đọc thô 250 câu mẫu, `Vieneu(device='cpu', backend='onnx', precision='int8')`, seed cố định, xuất WAV PCM24) → `cong-cu/v2/am/giong.py` diễn cảm (nhịp/bán âm/hơi/khàn/rung theo cảm xúc, ffmpeg rubberband) → `voice.json` + `status.json` trong `tai-san/GIONG/<mã>/v2/`. Sinh thoại phim mới: `cong-cu/quay/doc_thoai.py` (JSON [tệp, giọng, câu, nhiệt, tốc độ, bán âm]).
- Pipeline đầy đủ: `nguon-co-san/nguoi-va-giong/voice_director/vd.py` (46,8 KB) — phân vai, voice bible lock giữ giọng suốt series, cache theo hash, ASR kiểm lời + thu lại, SRT từ kịch bản, lipsync Rhubarb (MIT), ducking nhạc, master −14 LUFS/−1,5 dBTP, QA/manifest. Giấy phép từng thành phần: `voice_director/LICENSES.md` (kiểm 2026-12-11). Model nằm cache HuggingFace, không trong git.

### 25 giọng (đọc đủ voice.json + v2/status.json cả 25)
Mỗi giọng: 10 câu mẫu WAV mono PCM24 48 kHz (lưới lượng tử 20 bit), 5 cảm xúc, tham số nhịp/bán âm/cỡ thanh quản/hơi/khàn/rung trong `v2/voice.json`, QA V2 73–88/100 chấm bằng máy (chưa người nghe). Preset gốc chỉ dùng 21/25 preset; trùng preset được phân biệt bằng biến tấu:

| ID | Nhân vật xalo | Preset gốc | Nhịp | Bán âm | QA V2 |
|---|---|---|---:|---:|---:|
| GIONG-001 | Khải | Thiện Minh | 0,98 | −0,2 | 83 |
| GIONG-002 | An | Ngọc Huyền | 1,05 | +0,2 | 79 |
| GIONG-003 | Ông Bảy | Thiền Tâm Đức | 0,92 | −0,6 | 83 |
| GIONG-004 | Linh | Ngọc Linh | 0,97 | +0,2 | 81 |
| GIONG-005 | Trâu Sắt | Xuân Vĩnh | 0,92 | −2,4 | 73 |
| GIONG-006 | Điều Phối | Minh Đức | 1,00 | −0,2 | 88 |
| GIONG-007 | Thầy Lâm | Đức Trí | 0,88 | −0,5 | 83 |
| GIONG-008 | Người gác đèo (miền Trung) | Quang Sơn | 0,95 | −0,9 | 75 |
| GIONG-009 | Kỹ sư ngủ đông | Thục Đoan | 0,96 | −0,2 | 81 |
| GIONG-010 | Cha của Khải | Thiện Minh | 0,98 | +0,5 | 83 |
| GIONG-011 | Vị khách bí ẩn | Thanh Bình | 0,94 | +0,2 | 80 |
| GIONG-012 | Trưởng băng thu phí | Minh Triết | 0,97 | −1,0 | 76 |
| GIONG-013 | Trưởng làng | Kim Thanh | 0,95 | −1,4 | 81 |
| GIONG-014 | Bác sĩ đoàn | Mai Anh | 0,98 | 0 | 83 |
| GIONG-015 | Nữ tài xế xe số 7 | Đoan Trang | 1,06 | −1,6 | 77 |
| GIONG-016 | Tài xế xe số 9 | Hải Đăng | 1,06 | +1,1 | 83 |
| GIONG-017 | Con gái Robot Số 0 | Trúc Ly | 0,95 | +0,1 | 81 |
| GIONG-018 | Thị trưởng thị trấn | Thái Sơn | 0,93 | −0,8 | 82 |
| GIONG-019 | Robot Số 0 | Quốc Tuấn | 0,92 | −1,2 | 84 |
| GIONG-020 | Thống chế Drovik | Adam | 0,86 | −3,2 | 75 |
| GIONG-021 | Thủ lĩnh Mặt Trăng | Thùy Dung | 0,96 | −1,6 | 75 |
| GIONG-022 | Robot trẻ em | Quỳnh Anh | 0,97 | 0 | 79 |
| GIONG-023 | Người hàng xóm | Hải Đăng | 1,03 | −0,8 | 78 |
| GIONG-024 | Người đòi đuổi bớt người | Xuân Vĩnh | 1,05 | +0,4 | 79 |
| GIONG-025 | Chỉ huy Đội Đất | Quốc Tuấn | 0,95 | −1,5 | 76 |

Lưu ý QA giọng:
- `presets/voices.json` chỉ liệt kê 22 preset VieNeu (+9 Qwen); thiếu Thục Đoan, Thanh Bình, Minh Triết so với gói 25 preset — 3 preset này vẫn được dùng thật ở GIONG-009/011/012 và status ghi thuộc danh sách 25 giọng v3 Apache-2.0. Khi cast cho xecohoathinh phải bổ sung 3 preset này vào catalogue hoặc kiểm lại gói cài.
- Cảnh báo sẵn trong repo: GIONG-020 hạ −3,2 bán âm làm lời mờ (ASR sai 18,3%; câu 05 sai 62,5% sau xử lý), checkpoint chờ chủ dự án nghe quyết; GIONG-008 giọng miền Trung máy nghe sai dấu nhiều; GIONG-009/013 ghi nữ trong khi nhân vật dựng nam. Biến tấu mạnh (|bán âm| ≥1,5: GIONG-005, 013, 015, 020, 021, 025) cần nghe kiểm trước khi tái dùng.
- 7/25 giọng không có `voice.json` ở gốc thư mục (chỉ có `v2/voice.json`): GIONG-004, 005, 011, 021, 023, 024, 025. Schema voice.json gốc cũng không thống nhất (`id` vs `ma`). Lấy `v2/voice.json` làm chuẩn.

## 5. cong-cu/v2/do_am.py

- 5,3 KB, chỉ cần numpy. Lệnh: `do_am.py <ra.json> SFX|NHAC|GIONG …` — quét `tai-san/<loại>/<mã>/v2/*.wav`.
- Đo: định dạng (sr/bit/kênh), giây, đỉnh dBFS, mẫu chạm trần, lệch DC, RMS, im lặng đầu/cuối, dải động, trọng tâm phổ, độ khít nối vòng; SFX: số biến thể, gần–xa chênh dB và độ trầm, khác biệt giữa biến thể, món giống nhất theo phổ 20 dải; NHAC: tổng stem so với mix lệch bao nhiêu dB, mức tại điểm cắt; kèm giấy phép đọc từ `v2/status.json`.
- Giới hạn: giả định WAV PCM24 (reshape 3 byte/mẫu — file 16 bit sẽ lỗi/không đo đúng); chỉ đo bản v2, không đo v1/v3; không đo LUFS/true-peak, không ASR. Dùng ngay được trên máy local (numpy 1.26.4 có sẵn), nên mở rộng thêm LUFS/true-peak bằng ffmpeg loudnorm khi QA xecohoathinh.

## 6. Kho SFX / NHAC / VFX (KX)

Mẫu kiểm tra phân tầng (đầu/giữa/cuối mỗi loại, đọc v2/status.json + liệt kê file) khớp báo cáo V2; chưa đọc status từng món trong 216+43+34 món (giấy phép cột CSV theo loại, dựa mẫu + tuyên bố HOAN-THANH-V2 "món nào cũng có nguồn và giấy phép").

### SFX — 216 món
- Bản v2: thường 6 WAV = 3 biến thể × gần/xa (`-01-gan.wav`…), một số món 4 WAV (2 biến thể, vd SFX-216); WAV PCM24 48 kHz; kèm `.py`, `preview.png`, `status.json`.
- Nguồn/giấy phép mẫu (5/5): "Bản thu thật CC0 trên Freesound (qua bộ FSD50K), cắt, ghép vòng, phối lớp cùng tiếng tổng hợp của dự án — CC0 1.0 cho từng bản thu; phần dựng thuộc chủ dự án." Danh mục 408 bản thu CC0: `cong-cu/v2/am/nguon_cc0.csv` (mã Freesound, tên, người đăng, sha256; file gốc không nằm trong repo).
- V1 gốc là tiếng tổng hợp nguyên bản (NumPy/SciPy/FFmpeg, thuộc chủ dự án) — vd SFX-001.
- Dùng cho xecohoathinh: tốt nhất trong kho — tiếng xe/máy/cửa/mưa/gara/còi… chọn lọc theo tên món trong CSV, bỏ tiếng robot/laser/tàu vũ trụ. Bắt buộc nghe kiểm: QA V2 chấm bằng máy, chưa người nghe (281 món âm thanh).

### NHAC — 43 món
- Bản v2: 4 WAV = 3 stem mono (chủ đề/hòa âm/trống hoặc nền/đối giọng) + 1 mix stereo, PCM24 48 kHz, dài khoảng 50–73 giây (tính từ dung lượng; vd NHAC-001 mix 14,87 MB ≈ 51,6 s + bản dấu hiệu 5 s riêng). Một số món có thêm stem/mix bản 5 s.
- Nguồn/giấy phép mẫu (5/5): giai điệu/phối tự viết thuộc chủ dự án; mẫu nhạc cụ VSCO 2 Community Edition (Versilian Studios) CC0.
- `nguon-co-san/nhac/` có 7 bài ogg tạm từ repo video-youtube (ACE-Step) — README dặn kênh khác đang dùng, phim thật phải có bài riêng: không dùng cho xecohoathinh. Ghi chú giấy phép ACE-Step chưa thống nhất giữa README (MIT) và LICENSES.md (Apache-2.0).
- Dùng cho xecohoathinh: có điều kiện — không dùng nguyên chủ đề nhân vật xalo (nhạc hiệu kênh khác); stem/nhạc nền trung tính (mưa, bình yên, căng thẳng…) phối lại được. Nhạc sci-fi công nghiệp có thể không hợp hoạt hình xe cộ, cần nghe chọn.

### KX (VFX) — 34 món
- Bản v2: `.blend` + `.py` + ảnh png (preview/biến thể/fx-alpha) + clip mp4 (1–3 bản a/b/c) + `lop-alpha.webm` lớp alpha ghép cảnh; một số món có thư mục `cache/`. Mẫu 5/5: tự mô phỏng bằng code, thuộc chủ dự án, QA 80–87.
- Dùng cho xecohoathinh: có chọn lọc — tia lửa hàn, khói xả, bụi bánh xe, nứt đất, nổ nhiên liệu dùng được qua webm alpha/mp4 mà không cần Blender; hiệu ứng laser/robot/bụi ghép lại sci-fi thì không. Sửa hiệu ứng gốc cần Blender (máy local hiện không có Blender).

### Loại hình còn lại (MAY/CANH/NGUOI/SV/DAOCU/VL)
Định dạng mẫu: `.blend` + `.py` seed + `preview.png` (+ view-1..4) + `status.json`, gốc V1 và `v2/`. Giấy phép: thuộc chủ dự án; nền lấy từ `nguon-co-san/` (40 GLB từ xaythenao3d/bian-daiduong của chủ dự án, three.js MIT; MPFB dựng người; bảng dùng lại 276 dòng). Phong cách sci-fi bán chân thực lệch hẳn hoạt hình xe cộ: giá trị tái dùng chủ yếu ở VL (vật liệu), DAOCU gara/dụng cụ, khuôn script `cong-cu/khuon/` (29 script) và quy trình QA — không bê nguyên mô hình/nhân vật.

## 7. Máy local chạy TTS/Whisper CPU được gì (kiểm 2026-12-30)

Máy: 4 CPU, RAM 7,8 GB (trống ít lúc kiểm), đĩa trống 125 GB, Python 3.12.3, ffmpeg 9.1 (có rubberband, loudnorm, sidechaincompress), node/npm có, Blender không có.

| Hạng mục | Trạng thái local |
|---|---|
| TTS tiếng Việt (VieNeu/piper/espeak/edge-tts/pyttsx) | **Chưa có gì**: pip hệ thống không có vieneu/torch/onnxruntime/soundfile; `which espeak/piper/whisper/vtts` trống |
| Whisper | Có sẵn faster-whisper 1.2.1 + ctranslate2 4.9.5 trong venv `~/workspace/oddstick-gym-trailers/.venv`; cache HF có model **base** đủ file (142 MB) chạy CPU được; model **small** cache thiếu model.bin (chỉ 2,6 MB) — muốn dùng small phải tải lại (miễn phí) |
| onnxruntime | 1.32.0 có trong 2 venv workspace (oddstick, phimtruong/.venv-alpha) — nền để chạy VieNeu ONNX int8 sau khi cài gói |
| do_am.py | Chạy ngay: numpy/scipy hệ thống có sẵn |
| voice_director vd.py | Chưa chạy ngay: thiếu vtts (VieNeu), rhubarb, soundfile; faster-whisper dùng venv oddstick được |

Đường cài miễn phí đề xuất (chưa cài trong audit này): venv riêng + `pip install vieneu==3.8.7 soundfile` (kéo onnxruntime) + tải weights VieNeu-TTS-v3-Turbo từ HF; kiểm `vtts doctor`/chạy thử 1 câu đo RTF trên 4 CPU trước khi sản xuất 50 tập. Không cần GPU, không API trả phí.

## 8. Kết luận cho xecohoathinh + QA audit

Đối chiếu luật dự án `~/workspace/xecohoathinh/AGENTS.md` (Tu chốt 30/12/2026): kế thừa TTS/SFX/NHAC/VFX từ xalo2097 chỉ đọc nguồn, sao chép sang xecohoathinh — tức chủ dự án đã duyệt chuyển kênh, gỡ vướng luật 6 ở mục 2 (vẫn không dùng nguyên nhận diện Trâu Sắt/nhân vật chính/nhạc hiệu). Thư viện tối thiểu của dự án so với kho xalo2097:

| Hạng mục tối thiểu | Cần | xalo2097 có | Kết luận |
|---|---:|---:|---|
| SFX | 200 | 216 | Đủ số, chọn lọc + nghe kiểm |
| VFX | 150 | 34 (KX) | Thiếu 116 — phải dựng thêm |
| Nhạc nền | 60 | 43 (NHAC, gồm cả chủ đề) | Thiếu ít nhất 17, thực tế hơn vì loại chủ đề nhân vật |
| Nhạc chuyển cảnh/mở/kết | 30 | 0 riêng (chỉ dấu hiệu 5 s ở một số NHAC) | Phải làm mới, cắt từ stem NHAC được một phần |
| Giọng TTS | 25 | 25 (GIONG) | Đủ số hồ sơ, cast lại cho Tú/Na/Bắp + phụ |

Dùng được ngay/có điều kiện:
1. **Giọng**: 25 hồ sơ GIONG (preset + biến tấu + 5 cảm xúc) làm điểm xuất phát cast nhân vật xe cộ; sinh thoại mới bằng VieNeu CPU + doc_thoai.py/voice_director; ghi công Apache-2.0 + nhãn tổng hợp; nghe kiểm biến tấu mạnh.
2. **SFX 216**: kho tiếng CC0 + bản dựng, chọn tiếng xe/gara/đời thường, nghe kiểm từng tiếng dùng thật.
3. **NHAC 43**: stem/nhạc nền trung tính phối lại; không dùng chủ đề nhân vật xalo, không dùng 7 ogg tạm.
4. **KX 34**: lớp alpha webm/clip hiệu ứng đời thường (tia lửa, khói, bụi).
5. **Công cụ/quy trình**: do_am.py, voice_director, khuôn script, thang QA V2 ≥70 (7/10) + người kiểm độc lập, status.json nguồn/giấy phép từng món.

Không dùng nguyên: Trâu Sắt/MAY nhận diện, nhân vật chính NGUOI, cốt truyện/kịch bản 55 phim, nhạc hiệu, giọng mẫu câu thoại xalo, 6 giọng VieNeu v2 CC BY-NC.

Giới hạn audit (QA tự chấm 8/10): đếm món và đọc AGENTS/LICENSES/README/checkpoint/HOAN-THANH-V2 trực tiếp; đọc đủ 25/25 hồ sơ giọng; SFX/NHAC/KX kiểm mẫu phân tầng 5 món/loại + danh mục CC0, chưa đọc status.json của toàn bộ 705 món và chưa nghe/xem file media (connector chỉ đọc text/liệt kê); số file toàn repo xem mục 3. Điểm trừ: giấy phép từng món ngoài GIONG dựa mẫu+báo cáo, chưa xác minh độc lập từng status.json.
