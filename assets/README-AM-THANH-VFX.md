# Thư viện âm thanh + VFX Xe Cộ Hoạt Hình — 30/12/2026

Sinh nguyên bản bằng code (numpy/PIL), không mẫu thu ngoài, không API trả phí.
Script: `cong-cu-am-vfx/synth_audio.py`, `cong-cu-am-vfx/render_vfx.py`, `cong-cu-am-vfx/thu_tts.py`.
Tên file theo `asset-matrix.csv`; nhạc nền để ở `assets/nhac/` theo nhiệm vụ (matrix ghi `assets/nhac-nen/`).

## Số lượng thật (đã mở lại kiểm)
| Loại | Số | Định dạng | Dung lượng |
|---|---:|---|---:|
| SFX-001..200 `assets/sfx/` | 200 WAV | 48 kHz 16-bit mono, 0,31–3,63s | 26 MB |
| NHAC-001..060 `assets/nhac/` | 60 WAV loop | 48 kHz 16-bit stereo, 30,0–50,5s | 417 MB |
| NCH-001..030 `assets/nhac-chuyen/` | 30 WAV | 48 kHz 16-bit stereo, 3,2–5,72s | 25 MB |
| VFX-001..150 `assets/vfx/` | 150 PNG + 150 WebM + 150 JSON | PNG alpha 512², WebM VP9 alpha 256² 12fps 1,5s | 13 MB |
| TTS thử `assets/tts-thu/` | 3 WAV | VieNeu v3 Turbo CPU 48 kHz | xem BAO-CAO-TTS.md |

## Nội dung
- **SFX 28 họ tiếng** xoay đều theo giai đoạn matrix (mở màn/luật/rắc rối/chốt hài): đề máy ×10, ga tăng ×9, ga giảm ×4, còi xe ×10, còi bíp đôi ×10, phanh ×4, whoosh ×5, boing ×15, pop ×15, chuông ×15, xi nhan ×5, khóa xe ×10, bong bóng ×10, phép thuật ×10, còi trượt ×9, va chạm ×4, gió phượt ×4, mưa ×4, bước chân ×3, ăn nhai ×5, cười hài synth ×9, cơ khí ×4, điện zap ×5, té nước ×3, cót két ×4, trống hài ×5, mèo synth ×5, tim đập ×4. Mỗi ID seed riêng → biến thể cao độ/thời lượng khác nhau, tên riêng theo matrix.
- **Nhạc nền 6 tâm trạng × 10 biến thể**: vui nhộn mở màn, hành trình phượt nhẹ, gỡ rối thông minh, cao trào rắc rối, ấm áp về nhà, kỳ ảo phép thuật. Khác nhau tempo/root/hợp âm/giai điệu (seed); pad+bass+đệm gảy+giai điệu+trống synth; đuôi nốt cuốn vòng (wrap) để loop liền.
- **Nhạc chuyển 10 loại × 3**: mở đầu logo mũ xe (mô-típ 3 nốt + còi + ga), rắc rối một/hai, sting ngạc nhiên, gỡ rối thành công, kết tập, ngày mới, chuyển địa điểm, xe trên mũ phóng đi, bản sao xuất hiện.
- **VFX 20 họ hiệu ứng**: sao nổ, khói puff, tốc độ, tim bay, tia lửa, bong bóng, confetti, vòng sóng, tia sét, xoáy ốc, giọt nước, lá bay, nốt nhạc, dấu hỏi/than, bụi bánh xe, cầu vồng, bánh răng, mũ-xe mini, sao quay đầu, lửa hài. Mỗi ID seed/bảng màu riêng.

## QA
- `assets/qa-audio.csv` (290 dòng): **QA MÁY, CHƯA CÓ NGƯỜI NGHE**. Đo từng file: thời lượng, đỉnh (SFX/nhạc −3,0 dBFS, không clipping 0 mẫu), RMS (SFX −19,7..−7,1 dB; nhạc nền −18,0..−14,9; nhạc chuyển −17,4..−12,8), DC, im lặng đầu/cuối, trọng tâm phổ, độ nhảy loop (nhạc), sha256. Điểm máy: SFX min 8,0/TB 9,57; nhạc nền 10,0; nhạc chuyển min 9,3/TB 9,74; **0 file dưới 7, 0 trùng hash** (mở lại 290/290 file kiểm hash duy nhất + thông số WAV). Điểm máy chỉ chứng minh kỹ thuật sạch, không chứng minh tiếng hay/đúng cảm xúc — cần người nghe chọn trước khi khóa vào tập; nhạc nền khi trộn dưới thoại vẫn cần ducking/giảm gain.
- `assets/qa-vfx.csv` (150 dòng): điểm máy 8,5–10 (149×10, 1×8,5), alpha cover 2,0–34,5%, 0 trùng hash PNG. Đã xem mắt 3 contact sheet (`assets/vfx/contact-sheet-1..3.jpg`, nền caro): 150/150 có hình, nhận diện được họ hiệu ứng, mũ-xe mini rõ mũ xanh ngọc + 2 bánh xe vàng. Hạn chế thấy trên sheet: khói puff rất nhạt trên nền sáng, bụi bánh xe dạng khối mờ, vài vệt tốc độ bị cắt mép ở khung mẫu — dùng trên nền phim màu sẽ rõ hơn, chưa ghép thử vào cảnh thật.
- WebM alpha: VP9 `alpha_mode=1`; khi ghép bằng ffmpeg phải ép decoder `-c:v libvpx-vp9` mới lấy được alpha (decoder mặc định trả RGB đục) — đã kiểm khung VFX-013: RGBA, 73,2% trong suốt.
- TTS: VieNeu-TTS 3.9.2 cài được trong `.venv-tts` (925 MB), chạy CPU thật 3 câu/3 preset, Whisper base+small kiểm phát âm — chi tiết `assets/tts-thu/BAO-CAO-TTS.md`. Chưa khóa giọng nhân vật, chưa có người nghe.
