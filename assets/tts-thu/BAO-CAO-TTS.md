# Thử VieNeu-TTS CPU — 30/12/2026

- Cài: `python3 -m venv .venv-tts && .venv-tts/bin/pip install vieneu soundfile` → thành công, **vieneu 3.9.2**, soundfile 0.14.0, onnxruntime 1.32.0 (audit ghi 3.8.7; bản pip hiện tại 3.9.2). Không API trả phí, không GPU.
- Chạy: `Vieneu()` mặc định mode `v3turbo`, CPU ONNX, 48 kHz. Lần nạp đầu 134,1s (gồm tải weights từ HuggingFace; cảnh báo unauthenticated HF Hub). Script: `cong-cu-am-vfx/thu_tts.py`, log máy: `tts-thu-log.json`.
- Preset liệt kê được **25 giọng v3** (Adam bựa, Trúc Ly, Thiện Minh, Mai Anh, Hải Đăng, Thùy Dung, Thiền Tâm Đức, Ngọc Huyền, Quang Sơn, Ngọc Trân, Minh Đức, Phạm Tuyên, Thái Sơn, Xuân Vĩnh, Thanh Bình, Ngọc Linh, Đoan Trang, Thục Đoan, Minh Triết, Mỹ Duyên, Quỳnh Anh, Đức Trí, Kim Thanh, Adam, Quốc Tuấn). Không dùng 6 giọng v2 CC BY-NC (Binh/Tuyen/Vinh/Doan/Ly/Ngoc).
- Giấy phép theo audit-xalo2097: VieNeu-TTS v3 Turbo code+weights+preset **Apache-2.0**; khi xuất bản ghi công "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + bật nhãn nội dung tổng hợp.

| File | Preset | Câu | Dài | Infer | RTF | Peak |
|---|---|---|---:|---:|---:|---:|
| tts-thu-01.wav | Thiện Minh | Mũ ơi, xe trên mũ chạy mất rồi, chờ Tú với! | 2,96s | 6,83s | 2,31 | 0,59 |
| tts-thu-02.wav | Ngọc Huyền | Đừng hoảng, mình gỡ rối từng bước một nhé. | 2,40s | 3,66s | 1,52 | 0,54 |
| tts-thu-03.wav | Trúc Ly | Phượt xa thế này mà không có bánh mì thì Bắp xỉu mất! | 2,48s | 4,00s | 1,61 | 0,67 |

## Kiểm phát âm bằng Whisper (faster-whisper venv oddstick, CPU int8, language=vi)
- Lưu ý kỹ thuật: PyAV trong venv oddstick lỗi `TypeError: open() got an unexpected keyword argument 'metadata_errors'` khi mở file trực tiếp → giải mã WAV bằng numpy, resample 48→16 kHz, đưa mảng vào Whisper. Kết quả: `whisper-check.json` (base), `whisper-check-small.json` (small, tải thêm miễn phí).
- Whisper **base**: (1) "Mũ ơi sẽ trên mũ chạy mất rồi, trở tú với." (2) "Đừng hoàng, mình có rồi từng bước một nhé." (3) "Phật xa thế này mà không có bánh mì thì bắp xử mất."
- Whisper **small**: (1) "Mũ ơi, xe trên mũ chạy mất rồi, trở tú với." (2) "Đừng hoảng, mình cỡ xối từng bước 1 nhé!" (3) "Phụt xa thế này mà không có bánh mì thì bắp sửu mất."
- Nhận xét máy: cả 3 câu nhận diện tiếng Việt (lang_prob 1,0), nội dung chính đúng; sai lệch ở chờ→trở, gỡ rối→cỡ xối, Phượt→Phụt, xỉu→sửu (base sai nhiều hơn). Đây là giới hạn Whisper base/small + phát âm TTS chưa rõ một số phụ âm/dấu — **chưa có người nghe**, cần nghe thật trước khi khóa giọng Tú/Na/Bắp. Ước lượng sản xuất: RTF ~1,5–2,3 trên máy này → thoại 150–175s/tập tốn khoảng 4–7 phút infer/tập (chưa tính nạp model).
