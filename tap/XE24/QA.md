# QA — XE24 "Chiếc phao muốn làm bánh xe" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: bè đồ bơi cảnh
8/10/11 bị nhân vật che → đưa bè lên cao, thu nhỏ nhân vật, đổi thứ tự vẽ;
bảng sơ đồ cảnh 7 bị Na/Tú che chữ → vẽ bảng sau nhân vật, rút ngắn chú
thích; phao cứu sinh chị cứu hộ cảnh 5 ra ngoài khung → chuyển sang tay
trái; Bắp cảnh 12/16 và bóng bàn cảnh 17/18 bị cắt/khuất → kéo vào khung),
trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/18/38/58/76.5/94.5/121.5/157.5s) mở xem, mở xem thumbnail cuối,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect +
freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-024…xe24.wav` (loop crossfade, gain theo đoạn) + nền
  sóng biển liên tục theo cường độ từng cảnh (bãi tắm → mép nước → bãi
  cát) + SFX synth (phao vịt chít chít, xe lạch bạch xen kẽ trái/phải,
  sóng vỗ, té nước, chân vịt đạp bơi, còi cứu hộ, bóng bàn nảy tốc tốc,
  chim biển) + SFX kế thừa xe24 (SFX-093 mở màn phao gắn trục, SFX-094
  luật truyền cách di chuyển, SFX-095 rắc rối xe đòi xuống nước, SFX-096
  chốt bóng bàn) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/162s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; phao vịt gắn trục → xe lạch bạch thích nước → gắn chân vịt bơi kéo bè vào bờ → tháo phao xe đi thẳng → chốt xe đẻ bóng bàn |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, phao vịt nhỏ gắn trục xe con); Na vẽ sơ đồ/tháo phao, Bắp đi bộ nhanh hơn xe + vỗ yên xe ướt |
| Chị cứu hộ bãi tắm | 7.5/10 | Áo đỏ, mũ đỏ chữ thập trắng, còi treo cổ, phao cứu sinh đỏ/trắng; cảnh báo xe đòi xuống tắm, tặng phao kỷ niệm |
| Gag phao truyền cách đi của vịt | 8.0/10 | Phao vịt nhảy lên mũ, xe lắc lạch bạch chân vịt cam đạp, lông vịt bay, xe hướng ra biển, bơi đẩy bè, nước chảy ròng ròng, ngồi xuống cát rung như ấp trứng, bóng bàn trắng lăn ra |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): phao nhảy vòng cung, xe lắc/bob từng nhịp, sóng/bọt/bong bóng chuyển động, bè trôi, bóng bàn nảy lăn, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: bãi tắm (ghế cứu hộ, ô che, cọ, biển BÃI TẮM, thuyền buồm), mép nước (biển lớn, bọt sóng), bãi cát khô (ô che, xô xẻng, biển BÃI CÁT) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỊ CỨU HỘ BÃI TẮM), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-024 loop + nền sóng biển theo cường độ + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "CHIẾC PHAO MUỐN LÀM BÁNH XE?! XE ĐI LẠCH BẠCH NHƯ VỊT", Tú ngạc + phao vịt trên mũ, xe chân vịt + phao lớn, badge XE24, dòng "GẮN PHAO VÀO TRỤC, XE HỌC THEO VỊT!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE24.mp4`: 1080×1920 dọc, H.264, 30fps, 4.860 khung, 162.000s,
  64,0 MB (67.138.444 byte; vẽ 540×960 @15fps = 2.430 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,03 LUFS** integrated, true peak −1,27 dBTP, LRA 2,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 3 đoạn
  540×960: không khung đen, không đóng băng.
- `XE24.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE24.jpg`: 1080×1920. `XE24-seo.json`: từ seo/XE24.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe24.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig chị cứu hộ,
  phao vịt/chân vịt/bè đồ bơi/bảng sơ đồ/giỏ xe/bóng bàn, xe lạch bạch.
  Đoạn render + audio gốc ở `hidden_files/xe24-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Bè đồ bơi cảnh 8/10/11 bị Bắp/Tú/Na che gần hết → bè đưa lên cao và
   sang phải, thu nhỏ nhân vật, cảnh 10 vẽ xe/bè sau Na.
2. Bảng sơ đồ cảnh 7 bị Na/Tú che hai mép, tiêu đề bị đầu vịt đè → vẽ
   bảng sau nhân vật, vịt trong bảng nhỏ lại, chú thích rút ngắn.
3. Phao cứu sinh chị cứu hộ cảnh 5 nằm ngoài khung phải → chuyển sang
   phía trái, xe lùi lại tránh đè chị cứu hộ.
4. Bắp cảnh 12/16 bị cắt mép phải, bóng bàn cảnh 17 khuất sau giỏ xe và
   cảnh 18 khuất sau chân Na → kéo tất cả vào trong khung.
5. Bong bóng thoại cảnh 1 đè badge, phao trên mũ hơi lớn che xe con →
   dời bong bóng lên, thu nhỏ phao trên mũ.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Biển số XE24 trên xe bị chân Tú che một phần ở vài cảnh/thumbnail
  (thấy "E24"/"24").
- Cảnh 10/11 đông nhân vật + bè, bè còn bị che một phần; cảnh 5 xe còn
  đè nhẹ sau chị cứu hộ.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE24-giong.mp4` + `XE24-upload.mp4`
- Tiếp nối worker trước bị restart/OOM: kiểm tra thấy 0 wav XE24 lúc bắt đầu
  (script + đối chứng vai phụ còn nguyên), thu mới đủ 18 câu, tuần tự từng tập.
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (4), Chị cứu hộ bãi tắm=Mai Anh (3; Nữ·Bắc·tin tức, thử đối chứng cảnh 5 Whisper 0,917/bỏ dấu 1,000 > Ngọc Linh 0,750 > Quỳnh Anh 0,583; cùng preset Lễ tân XE41/Nhân viên bưu điện XE48, không vang/EQ). Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe24_xe25_xe26.py` (+ đối chứng
  `thu_vai_phu_xe24_xe25_xe26.py`/`whisper_vai_phu_xe24_xe25_xe26.py`, wav thử
  `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu `assets/tts-thu/giong/XE24-NN.wav`.
- Căn thoại start+0,15s từng cảnh; cảnh 1 tempo 1,024, còn lại 1,0, tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe24_xe25_xe26.py`).
  Hình copy stream, bản gốc `XE24.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại `XE24-giong.mp4` **-14.08 LUFS** integrated, true peak -1.44 dBTP,
  LRA 3.60; ffprobe 1080×1920 H.264 30/1, 4860 khung, 162.000s,
  AAC 48kHz stereo 192kbps, 67,138,483 byte. Volumedetect max -1.4 dB,
  histogram_0db không có (0 mẫu clipping).
- `XE24-upload.mp4`: 720×1280 H.264 750kbps + AAC 128kbps faststart, 17,278,222 byte,
  162.000s, đo lại -14.10 LUFS, true peak -1.38 dBTP, max -1.4 dB, không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.829** (giữ dấu) / 0.865 (bỏ dấu),
  thấp nhất bỏ dấu 0.727. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json` (script `cong-cu-am-vfx/whisper_qa_xe24_xe25_xe26.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---|---|---|---|---|
| 1 | Tú | Ơ? Phao vịt nhảy vào trục bánh xe đồ chơi trên mũ kìa! | Ơ, pha vịt nhảy vào chụp bánh xe đồ chơi trên mũ kìa. | 0.846/0.846 |
| 2 | Na | Thứ gì gắn vào trục đều truyền cách di chuyển cho xe. | thứ gì gắn vào trục đều chuyển cách di chuyển cho xe. | 0.917/0.917 |
| 4 | Bắp | Xe đi kiểu vịt này dễ thương, nhưng chậm quá Tú ơi. | đã đi kiểu vịt này dễ thương. Nhừng chạm quá túi. | 0.609/0.783 |
| 5 | Chị cứu hộ bãi tắm | Xe cứ thấy nước là đòi xuống tắm, cẩn thận đấy cháu. | Xe cứ thấy nước là đòi xuống tấm, cẩn thận đấy cháu. | 0.917/1.000 |
| 11 | Chị cứu hộ bãi tắm | Bè vào bờ rồi, cảm ơn chiếc xe vịt dũng cảm! | Đề vào bờ rồi, cảm ơn chức xe vịt súng cảm. | 0.727/0.727 |
| 14 | Tú | Xe đi thẳng rồi, không lạch bạch nữa! | Xe đi thẳng rồi, không lịch bạch nữa! | 0.875/0.875 |
| 18 | Na | Lên cạn xe đẻ một quả bóng bàn luôn rồi kìa. | lên cạn xe đẻ 1 quả bóng bàn luôn rồi kìa. | 0.909/0.909 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — đây là QA máy (Whisper/ffprobe/loudnorm),
  chưa chấm PASS chất giọng; chờ Tu nghe duyệt trước khi đăng. Chưa commit/push/đăng.
