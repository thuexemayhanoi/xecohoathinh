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
| Tú (chính) | **Hải Đăng** | Nam · Bắc · Phong cách tự nhiên | Kỳ vọng nam trẻ, vui, tự nhiên (chưa nghe) | XE01, XE12, XE06, XE16, XE21, XE28, XE31, XE36, XE41, XE47, XE02, XE03, XE04, XE05, XE07, XE08, XE09, XE10, XE11, XE13, XE14, XE15, XE17, XE18, XE19, XE20, XE22, XE23, XE27, XE29, XE30, XE39, XE40, XE42, XE46, XE48, XE49, XE50, XE43, XE44, XE45, XE35, XE37, XE38 |
| Na (gỡ rối) | **Ngọc Huyền** | Nữ · Bắc · Giọng đọc tự nhiên | Nữ rõ chữ; đã thử ở `tts-thu-02.wav`, Whisper nhận đúng ý chính | XE01, XE12, XE06, XE16, XE21, XE28, XE31, XE36, XE41, XE47, XE02, XE03, XE04, XE05, XE07, XE08, XE09, XE10, XE11, XE13, XE14, XE15, XE17, XE18, XE19, XE20, XE22, XE23, XE27, XE29, XE30, XE39, XE40, XE42, XE46, XE48, XE49, XE50, XE43, XE44, XE45, XE35, XE37, XE38 |
| Bắp (mê ăn) | **Thái Sơn** | Nam · Nam · Phong cách kể chuyện | Kỳ vọng nam trầm/ấm hơn Tú (chưa nghe); khác vùng Bắc của Tú để phân biệt | XE01, XE12, XE06, XE16, XE21, XE28, XE31, XE36, XE41, XE47, XE02, XE03, XE04, XE05, XE07, XE08, XE09, XE10, XE11, XE13, XE14, XE15, XE17, XE18, XE19, XE20, XE22, XE23, XE27, XE29, XE30, XE39, XE40, XE42, XE46, XE48, XE49, XE50, XE43, XE44, XE45, XE35, XE37, XE38 |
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

| Chủ trạm trăng | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Kỳ vọng chững chạc hơn Tú (chưa nghe); Whisper mẫu cảnh 2/11 khớp 0,905/0,933 | XE31 |
| GPS háu ăn | **Minh Đức** | Nam · Bắc · Phong cách tin tức | Chất chỉ đường; + EQ loa GPS (highpass 250 Hz, lowpass 3,8 kHz) khi trộn, Whisper mẫu cảnh 2/14 khớp 0,815/0,929. Cùng preset Bộ đàm XE12 | XE36 |
| Cô bán bánh rong | **Ngọc Linh** | Nữ · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Na; Whisper mẫu cảnh 6 khớp 0,875 | XE36 |
| Lễ tân trong cốp | **Mai Anh** | Nữ · Bắc · Phong cách tin tức | Chất lễ tân; + vang nhẹ aecho 55ms/0,15 (hành lang), Whisper mẫu cảnh 4/14 khớp 1,000/0,900 | XE41 |
| Khách cắm trại | **Quốc Tuấn** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; Whisper mẫu cảnh 7 khớp 0,867 | XE41 |

| Cán bộ cửa khẩu | **Minh Đức** | Nam · Bắc · Phong cách tin tức | Chất cán bộ nghiêm/thông báo; thử đối chứng cảnh 2/12 XE47 Whisper bỏ dấu 0,900 = Thanh Bình 0,900 > Minh Triết 0,843, chọn phong cách tin tức. Cùng preset Bộ đàm XE12/GPS XE36, không EQ/vang | XE47 |

| Cô bán bánh | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ 1 câu; thử đối chứng cảnh 9 XE02 Whisper bỏ dấu 0,909 > Thục Đoan 0,818 > Ngọc Linh 0,636 | XE02 |
| Chủ tiệm rửa xe | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | Vai phụ 1 câu; cùng preset Bác dẫn đường XE12/Thuyền trưởng XE21, kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 14 XE03 Whisper giữ dấu 0,625 > Quốc Tuấn 0,500 > Phạm Tuyên 0,375 | XE03 |
| Anh giao hàng | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; cùng preset Thợ cắt tóc XE01; thử đối chứng cảnh 5 XE04 Whisper 0,923 > Quốc Tuấn 0,846 > Xuân Vĩnh 0,692 | XE04 |
| Cô bán hàng | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ, khác preset Na; cùng preset Cô bán bánh XE02; thử đối chứng cảnh 15 XE04 Whisper 1,000 = Thục Đoan 1,000 > Ngọc Linh giữ dấu 0,700 (bỏ dấu 1,000), chọn Quỳnh Anh vì mô tả đã rõ | XE04 |
| Bà hàng xóm | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ 1 câu; thử đối chứng cảnh 17 XE05 Whisper 1,000 > Đoan Trang 0,800 > Ngọc Linh 0,700; tuổi giọng chưa nghe | XE05 |
| Khách trả xe | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; cùng preset Thợ cắt tóc XE01/Anh giao hàng XE04; thử đối chứng cảnh 2 XE07 Whisper 1,000 > Quốc Tuấn 0,889 > Xuân Vĩnh 0,667 | XE07 |
| Chủ tiệm | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Cùng preset Chủ trạm trăng XE31; kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 2 XE08 Whisper bỏ dấu 1,000 (giữ dấu 0,846) > Thiện Minh bỏ dấu 0,923 > Thanh Bình 0,769 | XE07, XE08, XE09 |
| Khách đi xa | **Xuân Vĩnh** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; cùng preset Khách tóc dựng XE01; thử đối chứng cảnh 4 XE09 Whisper 0,900 (bỏ dấu 1,000) = Quốc Tuấn, chọn Xuân Vĩnh vì nghe đúng "tỉnh" và khác preset Khách thuê xe XE10; > Phạm Tuyên 0,800 | XE09 |
| Khách kế tiếp | **Adam bựa** | Nam · Bắc · Phong cách tự nhiên | Vai phụ 1 câu; cùng preset Mây nhiếp ảnh XE16/Tú bản sao XE28; thử đối chứng cảnh 17 XE09 Whisper 1,000 = Đức Trí 1,000 > Quang Sơn 0,455, chọn Adam bựa (Bắc, tự nhiên) | XE09 |
| Bà cụ | **Ngọc Linh** | Nữ · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Na; cùng preset Cô bán bánh rong XE36; thử đối chứng cảnh 2 XE10 Whisper 0,818 = Quỳnh Anh = Thục Đoan, chọn Ngọc Linh (kể chuyện, Bắc); tuổi giọng chưa nghe | XE10 |
| Khách thuê xe | **Quốc Tuấn** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; cùng preset Khách cắm trại XE41; thử đối chứng cảnh 4 XE10 Whisper 0,900 (bỏ dấu 1,000) > Xuân Vĩnh 0,900 (bỏ dấu 0,900) > Phạm Tuyên 0,700 | XE10 |
| Bác trưởng đoàn | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Cùng preset Chủ tiệm XE07–XE09/Chủ trạm trăng XE31, kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 3 XE11 Whisper 0,917 > Thiện Minh 0,833 > Thanh Bình 0,750 | XE11, XE14, XE15, XE17, XE18 |
| Bà chủ quán | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ, khác preset Na; cùng preset Cô bán bánh XE02/Cô bán hàng XE04/Bà hàng xóm XE05; thử đối chứng cảnh 4 XE13 Whisper 0,615 (bỏ dấu 0,769) > Ngọc Linh 0,538 (0,615) > Thục Đoan 0,385 (0,538); tuổi giọng chưa nghe | XE13 |
| Du khách chụp ảnh | **Quốc Tuấn** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Bác trưởng đoàn; cùng preset Khách cắm trại XE41/Khách thuê xe XE10; thử đối chứng cảnh 3 XE14 Whisper 1,000 > Phạm Tuyên 0,909 = Xuân Vĩnh 0,909 | XE14 |

| Ông chủ vườn | **Minh Triết** | Nam · Nam · Phong cách tin tức | Vai phụ, khác preset Tú/Bác trưởng đoàn; thử đối chứng cảnh 11 XE17 Whisper 0,857 (bỏ dấu 0,929) > Thanh Bình = Thiện Minh 0,786 (0,929); tuổi giọng chưa nghe | XE17 |
| Cô bán sương | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ 1 câu, khác preset Na; cùng preset Bà chủ quán XE13; thử đối chứng cảnh 2 XE19 Whisper 0,769 > Ngọc Linh 0,615 > Thục Đoan 0,538 | XE19 |
| Chủ quán trà | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ 1 câu, khác preset Tú; cùng preset Thợ cắt tóc XE01/Anh giao hàng XE04/Khách trả xe XE07; thử đối chứng cảnh 16 XE19 Whisper 0,875 > Thanh Bình 0,750 > Thiện Minh 0,625; tuổi giọng chưa nghe | XE19 |

| Chủ bãi biển | **Thiện Minh** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Khách bóng XE06; thử đối chứng cảnh 6 XE20 Whisper 0,917 (bỏ dấu 1,000) > Phạm Tuyên 0,833 > Thanh Bình 0,667; tuổi giọng chưa nghe | XE20 |
| Thuyền trưởng phà | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Bác trưởng đoàn XE11/XE14/XE15/XE17/XE18; thử đối chứng cảnh 6 XE22 Whisper 0,786 (bỏ dấu 0,929) > Thanh Bình = Minh Triết 0,643; tuổi giọng chưa nghe | XE22 |
| Chú cua giữ xe | **Adam bựa** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Bắp; cùng preset Mây nhiếp ảnh XE16/Tú bản sao XE28; thử đối chứng cảnh 4 XE23 Whisper 0,750 (bỏ dấu 0,833) > Quốc Tuấn 0,667 > Xuân Vĩnh 0,522; tuổi giọng chưa nghe | XE23 |
| Nhân viên bãi xe | **Minh Đức** | Nam · Bắc · Phong cách tin tức | Vai phụ, khác preset Tú; cùng preset Bộ đàm XE12/GPS XE36/Cán bộ cửa khẩu XE47; thử đối chứng cảnh 2 XE27 Whisper 1,000 > Phạm Tuyên = Quốc Tuấn 0,909 | XE27 |
| Bác thợ máy | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Bác trưởng đoàn XE11/XE14/XE15/XE17/XE18/Chủ trạm trăng XE31; thử đối chứng cảnh 4 XE30 Whisper 1,000 (bỏ dấu 1,000) > Thanh Bình 0,923 (1,000) > Thiện Minh 0,846; tuổi giọng chưa nghe | XE30 |

| Bác lái đò | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Cùng preset Chủ tiệm/Bác trưởng đoàn/Chủ trạm trăng, kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 2 XE39 Whisper 1,000 > Thanh Bình 0,909 > Thiện Minh 0,818 | XE39 |
| Chủ quán đèo | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | Cùng preset Bác dẫn đường/Thuyền trưởng/Chủ tiệm rửa xe, kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 2 XE40 Whisper 0,933 > Thiền Tâm Đức 0,867 > Minh Triết 0,600 | XE40 |
| Em út của Tú | **Trúc Ly** | Nữ · Bắc · Phong cách tự nhiên | Vai phụ 1 câu, khác preset Na; + nâng cao độ ×1,06 (rubberband) khi trộn cho giọng em nhỏ, Whisper bản đã nâng khớp 0,690/0,828; thử đối chứng cảnh 17 XE42 bản gốc 0,759/0,828 hoà Đoan Trang/Mai Anh, chọn tự nhiên; giới/tuổi giọng chưa nghe | XE42 |

| Chủ nhà trọ | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Bác dẫn đường XE12/Thuyền trưởng XE21/Chủ tiệm rửa xe XE03, kỳ vọng chững chạc (chưa nghe); thử đối chứng cảnh 4 XE46 Whisper 0,929 (bỏ dấu 1,000) = Thiền Tâm Đức/Thiện Minh 0,929 (0,929); tuổi giọng chưa nghe | XE46 |
| Nhân viên bưu điện | **Mai Anh** | Nữ · Bắc · Phong cách tin tức | Chất quầy bưu điện, khác preset Na/Mẹ; cùng preset Lễ tân trong cốp XE41 (không vang); thử đối chứng cảnh 2 XE48 Whisper 0,857 (bỏ dấu 0,929) = Quỳnh Anh = Ngọc Linh, chọn chất tin tức; giới tính vai không ghi trong kịch bản | XE48 |
| Mẹ của Tú | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ, khác preset Na; cùng preset Cô bán bánh XE02/Cô bán hàng XE04/Bà hàng xóm XE05/Bà chủ quán XE13/Cô bán sương XE19; thử đối chứng cảnh 17 XE48 Whisper 0,933 = Thục Đoan 0,933 > Ngọc Linh 0,733, chọn Quỳnh Anh vì mô tả đã rõ; tuổi giọng chưa nghe | XE48, XE50 |
| Hướng dẫn viên | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Bác thợ máy; cùng preset Thợ cắt tóc XE01/Anh giao hàng XE04/Khách trả xe XE07/Chủ quán trà XE19; thử đối chứng cảnh 2 XE49 Whisper 0,933 (bỏ dấu 1,000) > Quốc Tuấn 0,933 (0,933) > Xuân Vĩnh 0,867; giới tính vai không ghi trong kịch bản | XE49 |
| Bác thợ máy | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Vai phụ 1 câu, khác preset Tú/Hướng dẫn viên; cùng preset Chủ trạm trăng XE31/Chủ tiệm XE07–XE09/Bác trưởng đoàn XE11; thử đối chứng cảnh 15 XE49 Whisper 0,667 (bỏ dấu 0,917) > Thiện Minh 0,667 (0,833) > Thanh Bình 0,500; tuổi giọng chưa nghe | XE49 |

| Chị cứu hộ bãi tắm | **Mai Anh** | Nữ · Bắc · Phong cách tin tức | Vai phụ, khác preset Na; cùng preset Lễ tân XE41/Nhân viên bưu điện XE48 (không vang); thử đối chứng cảnh 5 XE24 Whisper 0,917 (bỏ dấu 1,000) > Ngọc Linh 0,750 > Quỳnh Anh 0,583; tuổi giọng chưa nghe | XE24 |
| Bác ngư dân | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Chủ trạm trăng XE31/Chủ tiệm XE07–XE09/Bác trưởng đoàn XE11; thử đối chứng cảnh 5 XE25 Whisper 0,933 (bỏ dấu 1,000) > Thiện Minh 0,600 > Thanh Bình 0,533; tuổi giọng chưa nghe | XE25 |
| Bác bán xăng | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Bác thợ vá lốp; cùng preset Thợ cắt tóc XE01/Anh giao hàng XE04/Khách trả xe XE07/Chủ quán trà XE19; thử đối chứng cảnh 2 XE26 Whisper 0,875 > Minh Đức = Thanh Bình 0,812; tuổi giọng chưa nghe | XE26 |
| Bác thợ vá lốp | **Quốc Tuấn** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú/Bác bán xăng; cùng preset Khách cắm trại XE41/Khách thuê xe XE10/Du khách XE14; thử đối chứng cảnh 17 XE26 Whisper 0,900 > Xuân Vĩnh 0,800 > Thiện Minh 0,700; tuổi giọng chưa nghe | XE26 |

Dự phòng nếu nghe thật không hợp (cùng giới/phong cách, vẫn Apache-2.0):
Tú → Adam bựa (Nam·Bắc·tự nhiên, tên gợi chất hài) hoặc Thiện Minh (kể chuyện,
đã thử `tts-thu-01.wav`); Na → Trúc Ly / Đoan Trang; Bắp → Quang Sơn
(Nam·Trung·tự nhiên) hoặc Đức Trí (Nam·Nam·đọc truyện).

## QA lại 31/12/2026 (lệnh Tu 04:52) — XE21 cảnh 8/18 + XE31/XE36/XE41/XE47
- Whisper small nghe lại trực tiếp từ bản mix `-giong.mp4` đúng mốc cảnh
  (không chỉ wav rời như 30/12) + ffprobe/loudnorm/volumedetect cả bản
  `-upload.mp4`. Chi tiết từng tập trong `tap/XE##/QA.md` mục 31/12.
  Đây là QA máy, **chưa có người nghe duyệt** — preset/chất giọng vẫn
  chưa khóa bằng tai người.
- XE21 cảnh 8 (Tú/Hải Đăng): khớp 0,692 giữ dấu / 0,846 bỏ dấu; cảnh 18:
  0,769/0,846. Đủ chữ, lệch dấu thanh do Whisper (đảo→đạo, chải→chảy,
  phượt→phần), wav gốc nghe cùng nội dung → không thu lại, không đổi preset.
- Khớp Whisper bản mix trung bình 6 câu/tập (giữ dấu/bỏ dấu):
  XE31 0,825/0,912 · XE36 0,891/0,914 · XE41 0,808/0,817 ·
  XE47 0,845/0,871. Không câu nào bỏ dấu <0,5 (thấp nhất XE41 cảnh 5
  "buffet" 0,640) → không thu lại câu nào, preset giữ nguyên.
- LUFS đo lại: bản `-giong` -13,96…-14,09, bản `-upload` -13,97…-14,10;
  không clipping (max -1,1…-1,5 dB, histogram_0db=0); tràn cảnh 0s cả
  5 tập. Riêng XE21-upload true peak -1,11 dBTP (AAC 128k vượt trần
  -1,5), vẫn không clipping.

## QA xác minh độc lập XE46/XE48/XE49 (31/12/2026)
- Worker mux kết thúc không báo cáo nên đo lại toàn bộ, không thu/mux lại
  (file đạt): ffprobe giong 1080×1920 30fps khớp thời lượng kịch bản
  (XE46 172s/5.160 khung, XE48 168s/5.040, XE49 157s/4.710), upload
  720×1280 30fps AAC 128k faststart (moov trước mdat) cả 3 tập.
- LUFS đo lại giong/upload: XE46 −14,07/−14,07 · XE48 −14,06/−14,06 ·
  XE49 −14,10/−14,11; true peak −1,40…−1,46 dBTP; volumedetect max
  −1,4…−1,5 dB, histogram_0db=0 → không clipping. Tràn cảnh tính lại từ
  54 wav + `mix-log.json` = 0,000s cả 3 tập.
- Whisper small nghe lại 7 câu/tập trích trực tiếp từ bản `-giong.mp4`
  đúng mốc cảnh (lần trước nghe wav rời): khớp TB giữ dấu/bỏ dấu
  XE46 0,883/0,930 · XE48 0,797/0,858 · XE49 0,766/0,832 (bỏ dấu ≥0,75).
  Chi tiết từng câu trong `tap/XE##/QA.md` mục QA xác minh độc lập.
  Đây là QA máy, **chưa có người nghe duyệt** — preset/chất giọng vẫn
  chưa khóa bằng tai người, chưa đăng.

## XE32–XE34 (31/12/2026, tiếp nối sau restart/OOM)
- Vai chính giữ nguyên: Tú=**Hải Đăng**, Na=**Ngọc Huyền**, Bắp=**Thái Sơn**
  (preset v3 Apache-2.0, không 6 giọng v2 CC BY-NC). XE32 dùng lại 18/18 wav
  đã thu, XE33 dùng lại 3 + thu mới 15, XE34 thu mới 18/18; chạy tuần tự
  từng tập, mux `-giong.mp4` + `-upload.mp4` đủ 3 tập. **Chưa người nghe duyệt.**

| Vai | Preset v3 | Mô tả preset (máy liệt kê) | Lý do chọn / xử lý thêm | Tập dùng |
|---|---|---|---|---|
| Khách sao Hỏa | **Adam bựa** | Nam · Bắc · Phong cách tự nhiên | Vai phụ, khác preset Tú; thử đối chứng cảnh 2 XE32 Whisper 1,000 > Xuân Vĩnh = Quốc Tuấn 0,800; không EQ/vang | XE32 |
| Chủ tiệm | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | Dùng lại preset Chủ tiệm XE07–XE09; kỳ vọng chững chạc (chưa nghe) | XE32 |
| Bà chủ quán phở | **Quỳnh Anh** | Nữ · Bắc · Phong cách đọc truyện | Vai phụ, khác preset Na; thử đối chứng cảnh 2 XE33 Whisper giữ dấu 0,917 > Thục Đoan 0,833 > Ngọc Linh 0,750; tuổi giọng chưa nghe | XE33 |
| Nhân viên bảo hiểm vũ trụ | **Minh Đức** | Nam · Bắc · Phong cách tin tức | Chất cán bộ/thông báo; thử đối chứng cảnh 2 XE34 Whisper 0,846 > Phạm Tuyên 0,769 > Quốc Tuấn 0,692; cùng preset Bộ đàm XE12/GPS XE36, không EQ | XE34 |

- Whisper small mẫu 7 câu/tập (giữ dấu/bỏ dấu): XE32 0,801/0,872 ·
  XE33 0,823/0,847 · XE34 0,772/0,878 (cảnh 1 XE34 atempo ×1,184,
  khớp 0,385/0,692 — đủ chữ, lệch dấu do Whisper). LUFS bản `-giong`
  -14,05…-14,08, bản `-upload` -14,06…-14,10; không clipping
  (max -1,3…-1,5 dB, không histogram_0db); tràn cảnh 0s cả 3 tập.
  Chi tiết `tap/XE32|XE33|XE34/QA.md` mục 31/12. Chưa commit/push/đăng.

## XE43–XE45 (31/12/2026, tiếp nối sau restart/OOM)
- Kiểm wav: XE43/XE44/XE45 có 0/54 wav chính (worker trước chết trước khi thu),
  chỉ có 6 wav thử vai phụ — dùng lại 6 wav đó chấm Whisper chốt preset, thu mới
  đủ 54 câu tuần tự nhẹ CPU. Mux `-giong.mp4` + `-upload.mp4` đủ 3 tập
  (lần mux XE43 đầu bị SIGTERM lúc đo loudnorm cuối, chạy lại trọn).
  **Chưa người nghe duyệt**, chưa commit/push/đăng.

| Vai | Preset v3 | Mô tả preset (máy liệt kê) | Lý do chọn / xử lý thêm | Tập dùng |
|---|---|---|---|---|
| Bác kiểm lâm | **Thiện Minh** | Nam · Bắc · Phong cách kể chuyện | Vai phụ, khác preset Tú; cùng preset Khách bóng XE06/Chủ bãi biển XE20; thử đối chứng cảnh 7 XE43 Whisper 0,846/0,846 > Thiền Tâm Đức 0,769/0,846 > Thanh Bình 0,692/0,769; tuổi giọng chưa nghe | XE43, XE44 |
| Chủ quán ăn | **Phạm Tuyên** | Nam · Bắc · Phong cách tự nhiên | Vai phụ ("quán bác"), khác preset Tú; cùng preset Thợ cắt tóc XE01/Anh giao hàng XE04; thử đối chứng cảnh 11 XE45 Whisper 0,786/1,000 > Minh Triết 0,786/0,857 > Thanh Bình 0,643/0,714; tuổi giọng chưa nghe | XE45 |

- Whisper small mẫu 7 câu/tập (giữ dấu/bỏ dấu): XE43 0,790/0,824 ·
  XE44 0,782/0,845 · XE45 0,846/0,893 (thấp nhất XE43 cảnh 1 bỏ dấu 0,600,
  "bugi" nghe thành "bú"; không câu nào bỏ dấu <0,5 nên không thu lại).
  LUFS bản `-giong` -14,09/-14,07/-14,10, bản `-upload` -14,11/-14,08/-14,11;
  không clipping (max -1,3…-1,5 dB, không histogram_0db; riêng XE43-upload
  true peak -1,20 dBTP do AAC 128k vượt trần -1,5, vẫn không clipping);
  tràn cảnh 0s cả 3 tập, chỉ XE45 cảnh 1 atempo ×1,035.
  Chi tiết `tap/XE43|XE44|XE45/QA.md` mục 31/12.

## XE35, XE37, XE38 (31/12/2026, tiếp nối sau restart/OOM)
- Kiểm wav: XE35 có 4/18 wav chính đạt (dùng lại, thu 14 câu thiếu);
  XE37/XE38 0/18 wav chính (chỉ có wav thử vai phụ đã chấm chốt preset từ
  worker trước). Thu bổ sung tuần tự nhẹ CPU đủ 54/54 câu, mux `-giong.mp4`
  + `-upload.mp4` đủ 3 tập (mux XE37 lần đầu bị SIGTERM lúc encode upload,
  chạy lại trọn). **Chưa người nghe duyệt**, chưa commit/push/đăng.

| Vai | Preset v3 | Mô tả preset (máy liệt kê) | Lý do chọn / xử lý thêm | Tập dùng |
|---|---|---|---|---|
| Chủ khách sạn sao | **Thanh Bình** | Nam · Bắc · Phong cách kể chuyện | thử đối chứng cảnh 8 Whisper 0,923 (bỏ dấu 1,000) > Thiền Tâm Đức 0,846 > Thiện Minh 0,769; cùng preset Bác dẫn đường XE12/Thuyền trưởng XE21; tuổi giọng chưa nghe | XE35 |
| Chủ quán phở đêm | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | thử đối chứng cảnh 6 Whisper 1,000 > Thanh Bình 0,750 > Minh Triết 0,500; cùng preset Chủ trạm trăng XE31/Chủ tiệm XE07–XE09; tuổi giọng chưa nghe | XE37 |
| Chủ lò bánh | **Thiền Tâm Đức** | Nam · Bắc · Phong cách kể chuyện | thử đối chứng cảnh 6 Whisper 0,833 (bỏ dấu 0,917) > Phạm Tuyên 0,833 (0,833) > Thanh Bình 0,667; cùng preset Chủ quán phở đêm XE37; tuổi giọng chưa nghe | XE38 |

- Whisper small mẫu 7 câu/tập (giữ dấu/bỏ dấu): XE35 0,799/0,890 ·
  XE37 0,755/0,845 · XE38 0,829/0,880 (thấp nhất XE37 cảnh 1 bỏ dấu 0,600,
  XE38 cảnh 1 atempo ×1,122 khớp 0,615/0,615; không câu nào bỏ dấu <0,5
  nên không thu lại). LUFS bản `-giong` -14,07/-14,09/-14,05, bản `-upload`
  -14,08/-14,11/-14,06; không clipping (max -1,4…-1,5 dB, không
  histogram_0db); tràn cảnh 0s cả 3 tập.
  Chi tiết `tap/XE35|XE37|XE38/QA.md` mục 31/12.
