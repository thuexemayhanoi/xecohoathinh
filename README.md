# Xe Cộ Hoạt Hình — 50 tập (XE01–XE50)

> **Kênh đăng:** Thuê xe máy Hà Nội - Nguyễn Tú (@thuexemayhanoi, UCmVzjo7Itg_BVoK46eFbOhA) — kênh này cho web **thuexemaynguyentu.com** (Tu ghi nhớ 31/12/2026). Xe Cộ Hoạt Hình XE01–XE50 hẹn 01–25/01/2027 18:00+21:00, 10 trailer 26–30/01/2027.

Hoạt hình dọc 1080×1920, mỗi tập 150–175s, nhân vật chính Tú (áo khoác vàng, khăn xanh ngọc, mũ lưỡi trai xanh ngọc có xe tay ga vàng kem trên đỉnh). Repo: thuexemayhanoi/xecohoathinh, nhánh ghi duy nhất `production/tu-50`.

## Trạng thái 31/12/2026 (đồng bộ cuối theo file thực)
- Dựng trọn 50/50 (XE01–XE50), QA phim 7,6–7,9/10: đạt ngưỡng Tu chốt ≥7, CHƯA đạt mục tiêu spec mở rộng ≥8 (engine PIL 540×960@15fps nhân đôi 30fps, không phải Three.js 3D thật) — không nâng điểm.
- Giọng VieNeu-TTS mux 50/50 (QA máy LUFS/Whisper, chưa người nghe duyệt, không chấm PASS giọng); bản -upload.mp4 720×1280 có 49/50 (thiếu XE01 local, đã hẹn giờ).
- Upload @thuexemayhanoi: XE01–XE03 đã hẹn giờ 01–02/01/2027 (9m5m1vE8ack, mu9VHWXAXa4, 5-SdvN0V5Lc), XE04 đang upload slot 02/01 21:00, sẵn sàng 46 tập XE05–XE50 slot 18:00/21:00 Asia/Ho_Chi_Minh tới XE50 25/01/2027 21:00. 10 Shorts trailer chưa có slot.
- Kịch bản 50/50; thư viện SFX 200, nhạc 60+30, VFX 150. Binary local chưa lên Drive; gói push text chờ Tu canh thẻ phê duyệt (checkpoint/push-queue.md), chưa push.

## File chính
- `MASTER-MATRIX.xlsx` / `.csv` — 50 tập: trạng thái, QA, slot upload, Video ID.
- `SCRIPT-MATRIX.xlsx` / `.csv` — kịch bản 50 tập (luật lạ, rắc rối, gỡ, chốt).
- `QA-REPORT.xlsx` / `.csv` — điểm QA từng tập + hạn chế.
- `ASSET-MATRIX.xlsx` / `asset-matrix.csv` — 1.609 tài sản.
- `checkpoint/CHECKPOINT.md` — lịch sử + tổng kết đồng bộ; `checkpoint/push-queue.md` — gói push text chờ thẻ Tu.
- `dang/upload-queue.md` — hàng đợi upload; `kich-ban/` kịch bản; `engine/` render; `tap/` sản phẩm từng tập (MP4 local, không push binary); `assets/` SFX/nhạc/VFX/giọng.
