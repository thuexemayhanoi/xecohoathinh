# Xe Cộ Hoạt Hình — 50 tập (XE01–XE50)
- Nhánh duy nhất ghi: production/tu-50. Không merge, không ghi đè main, không đăng mạng xã hội, không API trả phí.
- QA đạt >= 7/10 (Tu chốt 30/12/2026, thay mức 8/10 trong spec gốc). Không PASS khi chưa kiểm thật.
- Tú: tóc đen chỏm dựng, áo khoác vàng, áo trong trắng, khăn xanh ngọc, quần túi hộp xám than, giày xanh trắng; mũ lưỡi trai xanh ngọc chỉ vàng; xe tay ga vàng kem yên đen 2 gương 2 bánh trên đỉnh mũ, không che mặt. Rig tách Tú/mũ/xe.
- Na giỏi gỡ rối, Bắp mê ăn — chỉ xuất hiện khi chuyện cần. Tên chính Tú, không dùng tên riêng Tí (giữ "bé tí").
- Mỗi tập 150–175s, dọc 1080×1920, 30fps, giọng Việt, SRT, -14 LUFS, xuất MP4/SRT/JPG/JSON SEO. Ưu tiên code CPU.
- Ưu tiên XE01,06,12,16,21,28,31,36,41,47 rồi 40 tập còn lại theo lô 5.
- Kế thừa TTS/SFX/NHAC/VFX từ thuexemayhanoi/xalo2097 (chỉ đọc nguồn, sao chép sang đây). Thư viện tối thiểu: 200 SFX, 150 VFX, 60 nhạc nền, 30 nhạc chuyển cảnh/mở/kết.
- Checkpoint sau từng lô trong checkpoint/: đã làm/đã kiểm/còn thiếu/mã tiếp theo/lệnh chạy tiếp.

## Mở rộng Autopilot (Tu, 30/12/2026)
- Phim trường Stylized Blocky 3D bo góc, tươi sáng, ánh sáng điện ảnh; Three.js/WebGL hoặc CPU tương đương.
- Master Matrix tối thiểu 1.609 tài sản: nhân vật 74, bối cảnh 100, phương tiện 80, mũ/trang phục/phụ kiện 100, đạo cụ 250, chuyển động cơ thể 150, biểu cảm 60, khẩu hình 20, chuyển động phương tiện 80, camera 60, ánh sáng 30, thời tiết/môi trường 40, VFX 150, SFX 200, nhạc nền 60, nhạc chuyển 30, giọng TTS 25.
- QA: tài sản >=7/10, Tú mục tiêu 9/10, chuyển động 8/10, kịch bản 8/10, phim >=8/10.
- File gốc: MASTER-MATRIX.xlsx, ASSET-MATRIX.xlsx, SCRIPT-MATRIX.xlsx, QA-REPORT.xlsx, CHECKPOINT.md, ROADMAP.md.
- Kế thừa bi-video/bong/xalo2097 chỉ đọc nguồn. 10 giai đoạn theo ROADMAP.
