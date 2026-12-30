# Bảng giọng Xe Cộ Hoạt Hình — VieNeu-TTS v3 Turbo (30/12/2026)

- Engine: VieNeu-TTS 3.9.2, mode `v3turbo`, CPU ONNX trong `.venv-tts`, 48 kHz.
  Xem `BAO-CAO-TTS.md` (thử 3 câu) và `cong-cu-am-vfx/thu_giong_xe01_xe12.py`.
- Giấy phép: preset v3 **Apache-2.0** (theo audit-xalo2097). **Không dùng** 6 giọng
  v2 CC BY-NC: Binh / Tuyen / Vinh / Doan / Ly / Ngoc.
- Khi xuất bản: ghi công "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0"
  + bật nhãn nội dung tổng hợp (quyết định khai báo vẫn của Tu).
- ⚠️ **CHƯA CÓ NGƯỜI NGHE.** Chọn preset chỉ dựa trên mô tả máy liệt kê
  (giới tính/vùng/phong cách) + Whisper nghe lại đối chiếu chữ. Tuổi/độ trầm/vui
  thật của từng preset chưa được tai người xác nhận — cần Tu nghe mẫu trước khi
  khóa giọng cho 50 tập. Nếu sai chất giọng, đổi preset trong bảng này rồi thu lại
  (script cache theo file, xóa wav của vai đó để thu lại).

| Vai | Preset v3 | Mô tả preset (máy liệt kê) | Lý do chọn / xử lý thêm | Tập dùng |
|---|---|---|---|---|
| Tú (chính) | **Hải Đăng** | Nam · Bắc · Phong cách tự nhiên | Kỳ vọng nam trẻ, vui, tự nhiên (chưa nghe) | XE01, XE12, XE06, XE16, XE21, XE28 |
| Na (gỡ rối) | **Ngọc Huyền** | Nữ · Bắc · Giọng đọc tự nhiên | Nữ rõ chữ; đã thử ở `tts-thu-02.wav`, Whisper nhận đúng ý chính | XE01, XE12, XE06, XE16, XE21, XE28 |
| Bắp (mê ăn) | **Thái Sơn** | Nam · Nam · Phong cách kể chuyện | Kỳ vọng nam trầm/ấm hơn Tú (chưa nghe); khác vùng Bắc của Tú để phân biệt | XE01, XE12, XE06, XE16, XE21, XE28 |
| Thợ cắt tóc | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú | XE01 |
| Khách tóc dựng | **Xuân Vĩnh** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Thợ | XE01 |
| Bác dẫn đường | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | Phong cách kể chuyện, kỳ vọng chững chạc hơn (chưa nghe) | XE12 |
| Vẹt | **Trúc Ly** | Nữ · Bắc · Phong cách tự nhiên | + nâng cao độ ×1,06 (rubberband) cho chất vẹt khi trộn — ×1,18 làm Whisper nghe sai hẳn ("Sắp đổi chiều", 0/4 từ câu 14) nên đã hạ; ×1,06 Whisper nghe đúng | XE12 |
| Bộ đàm | **Minh Đức** | Nam · Bắc · Phong cách tin tức | + EQ bộ đàm (highpass 400 Hz, lowpass 3 kHz) khi trộn | XE12 |
| Khách bóng | **Thiện Minh** | Nam · Bắc · Phong cách kể chuyện | + vang nhẹ aecho 55ms/0,22 khi trộn (sfx "vang như trong hang"). Quang Sơn (Nam·Trung) thử trước bị Whisper nghe sai nặng (khớp 0,31–0,62) nên đổi; Thiện Minh khớp 0,79–0,86 | XE06 |
| Mây nhiếp ảnh | **Adam bựa** | Nam · Bắc · Phong cách tự nhiên | Chất hài/chỉ huy, khác preset Tú; Whisper mẫu khớp 0,857/0,857 | XE16 |
| Mây trợ lý | **Đoan Trang** | Nữ · Bắc · Phong cách tự nhiên | + nâng cao độ ×1,06 (rubberband) cho giọng mây nhỏ; Whisper mẫu khớp 0,846 | XE16 |

| Thuyền trưởng | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | Cùng preset Bác dẫn đường XE12; kỳ vọng chững chạc (chưa nghe). Thử đối chứng cảnh 2 XE21 Whisper khớp 0,927 > Thiền Tâm Đức 0,850 > Thiện Minh 0,750 | XE21 |
| Người hẹn Tú | **Trúc Ly** | Nữ · Bắc · Phong cách tự nhiên | Không nâng cao độ như Vẹt XE12; cảnh 4 XE28 qua điện thoại EQ nhẹ (highpass 300 Hz, lowpass 3,4 kHz) khi trộn. Thử đối chứng cảnh 4 khớp 0,944 > Ngọc Linh/Quỳnh Anh 0,889 | XE28 |
| Tú bản sao | **Adam bựa** | Nam · Bắc · Phong cách tự nhiên | Preset khác Tú (Hải Đăng) để phân biệt bản sao cuối cảnh 18; cùng preset Mây nhiếp ảnh XE16 | XE28 |

Dự phòng nếu nghe thật không hợp (cùng giới/phong cách, vẫn Apache-2.0):
Tú → Adam bựa (Nam·Bắc·tự nhiên, tên gợi chất hài) hoặc Thiện Minh (kể chuyện,
đã thử `tts-thu-01.wav`); Na → Trúc Ly / Đoan Trang; Bắp → Quang Sơn
(Nam·Trung·tự nhiên) hoặc Đức Trí (Nam·Nam·đọc truyện).
