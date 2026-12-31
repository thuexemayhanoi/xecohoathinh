# QA — XE39 "Chợ nổi bán tiếng động cơ" (bản dựng trọn tập, 30/12/2026)

Tiếp nối worker trước (lỗi restart drain ở giai đoạn cuối): engine
`engine/render_xe39.py`, 4 segment + `audio.wav` + stills/contact ở
`hidden_files/xe39-work/`, MP4/SRT/JPG/SEO đã mux sẵn trong `tap/XE39/`
— không dựng lại. Phiên này kiểm thật lại toàn bộ và bổ sung QA.md còn thiếu:
mở xem `stills18c.jpg` (18 cảnh), `QA-contact8.jpg` (8 khung trích từ MP4
cuối, t=1.8/28/46.5/64.5/82.5/109.5/127.5/154.5s), thumbnail cuối, trích
thêm khung t=4.8s và 5.6s từ MP4 cuối kiểm banner chờ giọng, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect toàn bộ bản
540×960 (cùng khung hình nguồn của bản cuối). Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-039…cho-noi-mien-song-nuoc-xe39.wav` (loop) + SFX
  synth (vợt vớt/splash, bóng pop, máy xay rè, máy xe phụt hụt nhịp, đề
  máy, cá nhảy, khóa cốp, reo) + SFX kế thừa xe39 (SFX-153 mở màn vớt
  tiếng xe, SFX-154 luật bóng tiếng máy, SFX-155 rắc rối máy xay,
  SFX-156 chốt hài vớt hết) + phụ đề đốt theo thoại kèm tên người nói +
  SRT riêng, nhãn đỏ "bản chờ giọng TTS" 5 giây đầu (thấy ở t=1.8s và
  4.8s, đã tắt ở t=5.6s — kiểm trên MP4 cuối). Khi có TTS: thu 18 câu
  theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên stills 18 cảnh + khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/159s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; vớt bóng tiếng máy → mua nhầm bóng máy xay → ghe sinh tố xếp hàng → Na nghe nhịp hụt tìm tiếng xe cũ → tặng bóng khởi động cất cốp khóa kỹ |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng mẫu chốt mọi cảnh: áo khoác vàng, áo trong trắng, khăn xanh ngọc, quần xám than, mũ xanh ngọc chỉ vàng + xe tay ga vàng trên đỉnh mũ, không che mặt; Na kính/tím gỡ rối nghe nhịp hụt, Bắp cam mê ăn cầm bóng máy xay |
| Bác lái đò + ghe sinh tố | 7.5/10 | Bác nón lá, áo xanh, khăn rằn, vợt vớt bóng; ghe hàng trái cây + biển SINH TỐ xếp hàng theo xe |
| Gag bóng tiếng động cơ | 8.0/10 | Bóng nốt nhạc nổi trên kênh, bóng máy xay cam gắn xe kêu rè, bóng XE CŨ vàng nhịp hụt, bóng khởi động đỏ tia sét làm cá nhảy, cất cốp |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bóng nổi/nhấp nhô, vợt vớt, xe rung theo tiếng máy xay, sóng kênh, cá nhảy, biểu cảm đổi theo cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: chợ nổi, kênh chợ nổi (ghe sinh tố xếp hàng), bến đò chợ nổi (tiếng xe cũ quay về); ghe trái cây, dừa, mặt kênh xanh |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÁC LÁI ĐÒ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-039 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "CHỢ NỔI BÁN TIẾNG ĐỘNG CƠ / XE KÊU MÁY XAY?!", Tú ngạc + xe trên mũ rõ, bóng máy xay trên xe vàng, badge XE39, dòng "TIẾNG MÁY NỔI THÀNH BÓNG TRÊN KÊNH!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE39.mp4`: 1080×1920 dọc, H.264, 30fps, 4.770 khung, 159.000s đúng
  `duration_sec` JSON, 61.957.378 byte (~59 MB; vẽ 540×960 @15fps =
  2.385 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps),
  sha256 đầu `66b4b9f50b476b7b`.
- Âm thanh AAC 48kHz stereo ~192kbps, loudnorm đo lại trên MP4 cuối:
  **−14,02 LUFS** integrated, true peak −1,72 dBTP, LRA 2,4
  (mục tiêu −14 LUFS đạt, không cần mux lại).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên toàn bộ bản
  540×960 (`hidden_files/xe39-work/video540.mp4`, ghép từ seg1–4
  40+40+40+39s): không khung đen, không đóng băng.
- `XE39.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh, câu cuối
  02:30,250 → 02:38,700.
- `XE39.jpg`: 1080×1920. `XE39-seo.json`: chapters đủ 18 cảnh,
  voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe39.py` (stills/segment/audio/thumb/srt/seo).
  Đoạn render + audio gốc + stills/contact ở `hidden_files/xe39-work/`.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- 5 giây đầu nhãn đỏ "bản chờ giọng TTS" đè một phần pill tiêu đề góc
  trái trên (chữ "ĐỘNG CƠ" bị che một phần); tắt sau 5s.
- Một số nhãn nhỏ bị che/cắt mép ở vài cảnh: pill "MÁY XAY/XE CŨ" bị
  nhân vật/bóng che một phần (cảnh 5/6/10/13), biển SINH TỐ sát mép khung
  (cảnh 8/9/16), Tú cảnh 1 sát mép trái.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE39-giong.mp4` + `XE39-upload.mp4` (bản cũ `XE39.mp4` giữ nguyên, md5 không đổi).
  Hình copy stream nguyên (không render lại), 1080×1920 H.264 30fps, 4770 khung,
  159s, 61,957,315 byte; audio AAC 48kHz stereo ~192kbps (ffprobe).
  Bản upload: 720×1280 H.264 30fps ~742kbps (mục tiêu 750kbps) + AAC 128k,
  17,477,108 byte, faststart (moov trước mdat).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác lái đò=Thiền Tâm Đức (thử đối chứng cảnh 2: Whisper 1,000 > Thanh Bình 0,909 > Thiện Minh 0,818). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE39.json`
  (`assets/tts-thu/giong/XE39-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe39_xe40_xe42.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 1,778–4,533s,
  tempo=1,0 mọi câu (không atempo, không cắt chữ), tràn cảnh 0s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe39_xe40_xe42.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,06 LUFS**, true peak -1,46 dBTP,
  LRA 3,90; bản upload **-14,07 LUFS**, true peak -1,42 dBTP.
  volumedetect max -1,5 dB (giong) / -1,4 dB (upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,761** (giữ dấu) / 0,856 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe39_xe40_xe42.py`). Cảnh 1 Tú thu lần đầu Whisper 0,300/0,400 (<0,5 bỏ dấu) nên thu lại 1 lần cùng preset Hải Đăng → 0,400/0,600, đã thay wav + mux/nén lại; vẫn là câu thấp nhất mẫu ("Bác lái đò/vợt" Whisper nghe lệch), cần tai người kiểm.

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Bác lái đò vớt tiếng xe bằng vợt kìa! | Ờ, bắt lại đầu vứt tiếng xe bằng vật kìa. | 0,4 / 0,6 |
| 2 | Bác lái đò | Tiếng máy rơi xuống nước sẽ nổi thành từng quả bóng. | Tiếng máy rời xuống nước sẽ nổi thành từng quả bóng. | 0,909 / 1,0 |
| 3 | Na | Mỗi quả bóng là một tiếng xe, mua về gắn vào xe là kêu theo. | Mỗi quả bóng là một tiếng xe, mua về gắn vào xe là kêu theo. | 1,0 / 1,0 |
| 5 | Bắp | Quả bóng này kêu như máy xay sinh tố, nghe vui tai thật. | Và bóng này kêu như mấy sài sinh tố nghe vui tài thật. | 0,692 / 0,846 |
| 10 | Bác lái đò | Tiếng máy xay hợp với ghe sinh tố, không hợp với xe máy đâu. | Tiến máy xây hợp với chè sinh tố, không hợp với xe máy đâu. | 0,786 / 0,857 |
| 15 | Na | Tiếng khởi động này to lắm, sáng mai cả xóm bật dậy đấy. | Tiếng khởi động ngày to lắm, sáng mai cả són bật dậy đây. | 0,769 / 0,846 |
| 18 | Bác lái đò | Nhớ nhé cháu, tiếng xe rơi xuống nước là bác vớt được hết. | nhở nhé cháu, tiến xe rơi xuống nước là bắt vớt được hết. | 0,769 / 0,846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi/giới vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE39-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Không commit/push/đăng ở lô này.
