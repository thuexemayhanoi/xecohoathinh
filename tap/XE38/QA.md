# QA — XE38 "Bánh mì dài bằng chuyến đi" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: bối cảnh đen do
`_bg` trả ảnh gốc trong suốt thay vì `st.img` → sửa; khúc bánh che mặt khách
cảnh 8/9, hộp pa tê che mặt Tú cảnh 15, mũi tên bảng cảnh báo đè chữ cảnh 2,
badge cảnh 3 đè biển lò/cảnh 13 bị cắt chữ, nhân vật chồng đầu cảnh 1/7/10/14,
tay Bắp che mặt Na cảnh 9 → giãn/hạ/đổi tư thế), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.8/28/48/68/88/118/147.5/165.5s) mở xem,
mở xem thumbnail cuối, ffprobe, loudnorm đo lại trên file cuối,
blackdetect + freezedetect toàn bộ bản 540×960. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-038…lo-banh-mi-xe38.wav` (loop crossfade, gain theo đoạn)
  + SFX synth (bánh nở phình, bẻ bánh giòn, chuông lò, ngửi/nhai, động cơ xe,
  bíp xe trên mũ, reo) + SFX kế thừa xe38 (SFX-149 mở màn ổ bánh dài,
  SFX-150 luật kích hoạt, SFX-151 rắc rối leo thang, SFX-152 chốt hài)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ
  giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio,
  không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/170s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; bánh dài qua ba phố → quấn quảng trường → cấm cắt → tiệc dọc đường bẻ ngắn dần → đi thẳng mang pa tê cho khách cuối hàng |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, không che mặt); Na đếm ngã rẽ trên bản đồ, Bắp ngửi/bẻ khúc to |
| Chủ lò + khách dọc đường | 7.5/10 | Chủ lò tạp dề + ria bạc, bảng cảnh báo/bản đồ; khách 4 màu áo xếp hàng, bẻ bánh, chụp ảnh flash |
| Gag bánh dài | 8.0/10 | Ổ bánh phát sáng dài dần theo ngã rẽ, quấn vòng đài phun nước, dấu cấm cắt + dao, ngắn dần theo khúc bẻ, pa tê hộp có nhãn, mẩu bánh rơi khỏi cốp cuối tập |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bánh dài/ngắn dần, Tú đẩy xe vòng quảng trường, nền phố/quảng trường cuộn khi đi thẳng, hàng khách nhún vẫy, hơi bánh/crumbs/flash động, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: mặt tiền lò bánh (biển LÒ BÁNH MÌ, lò lửa, kệ bánh), phố nhà màu + cây vỉa hè, quảng trường + đài phun nước + đèn đường |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỦ LÒ BÁNH), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-038 loop + SFX đúng hành động từng cảnh (nở/bẻ/chuông xoay theo JSON). Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "BÁNH MÌ DÀI BẰNG CHUYẾN ĐI?!", Tú ngạc + xe trên mũ rõ, bánh dài chéo khung, Bắp, badge XE38, dòng "MỖI NGÃ RẼ, BÁNH DÀI THÊM MỘT GANG!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE38.mp4`: 1080×1920 dọc, H.264, 30fps, 5.100 khung, 170.000s,
  39.326.671 byte (~38 MB; vẽ 540×960 @15fps = 2.550 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −1,79 dBTP, LRA 1,5
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên toàn bộ bản
  540×960 (2.552 khung đoạn ghép): không khung đen, không đóng băng.
- `XE38.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE38.jpg`: 1080×1920. `XE38-seo.json`: từ seo/XE38.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe38.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig chủ lò/khách,
  ổ bánh dài phát sáng, bảng cảnh báo, bản đồ ngã rẽ, đài phun nước,
  hộp pa tê, dao + dấu cấm cắt. Đoạn render + audio gốc ở
  `hidden_files/xe38-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Bối cảnh đen toàn bộ ở stills vòng 1 (`_bg` trả ảnh gốc trong suốt,
   Stage vẽ lên bản copy) → trả `st.img`.
2. Khúc bánh cảnh 8/9 và hộp pa tê cảnh 15 che mặt nhân vật → hạ xuống
   ngực/đưa sang giỏ xe.
3. Mũi tên bảng cảnh báo cảnh 2 đè dòng chữ, badge cảnh 3 đè biển lò,
   badge cảnh 13 bị cắt chữ + đè biển ĐẦU PHỐ → dời/thu/rút chữ.
4. Nhân vật chồng đầu cảnh 1/5/7/10/14, tay Bắp che mặt Na cảnh 9,
   tay chủ lò che khách cảnh 10 → giãn khoảng cách, đổi tư thế.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 4 đài phun nước bị ổ bánh quấn + Tú/xe che phần lớn, chỉ thấy
  một phần bể/cột nước.
- Cảnh 15 nhãn hộp pa tê bị tay Na che một phần; cảnh 17 xe máy bị cắt
  mép phải khung; thumbnail Bắp chạm mép phải.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- Tiếp nối sau restart/OOM: 0/18 wav chính có sẵn (chỉ có 3 wav thử vai phụ), thu mới đủ 18 câu; chạy tuần tự nhẹ CPU
  (2 thread, nice) tránh OOM. File mới: `XE38-giong.mp4` (bản cũ `XE38.mp4`
  giữ nguyên). Hình copy nguyên (không render lại), 1080×1920 H.264 30fps,
  170s, 39,325,678 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE38-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 170s, 18,351,497 byte
  (ffprobe); loudnorm đo lại **-14.06 LUFS**, true peak
  -1.40 dBTP, LRA 3.60.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn,
  Chủ lò bánh=Thiền Tâm Đức (thử đối chứng cảnh 6 Whisper 0,833 (bỏ dấu 0,917) > Phạm Tuyên 0,833 (0,833) > Thanh Bình 0,667; cùng preset Chủ quán phở đêm XE37; tuổi giọng chưa nghe).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE38.json`
  (`assets/tts-thu/giong/XE38-NN.wav`, script
  `cong-cu-am-vfx/thu_giong_xe35_xe37_xe38.py`), đặt start+0,15s từng cảnh;
  thoại đặt dài 2,207–4,344s,
  cảnh 1 atempo ×1,122, còn lại tempo=1,0; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe35_xe37_xe38.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: bản `-giong` đo lại **-14.05 LUFS**, true peak
  -1.48 dBTP, LRA 3.60. Volumedetect:
  max -1.5 dB (`-giong`) / -1.4 dB (`-upload`), không
  histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,829** (giữ dấu) /
  0,880 (bỏ dấu), lang_prob 1,0 mọi câu; không câu nào
  bỏ dấu <0,5 nên không thu lại. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe35_xe37_xe38.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Ổ bánh thò ra khỏi cốp, kéo dài qua ba phố kìa! | Ơ, hầu bánh thò ra khỏi cốt, kéo dài có 3 phút kìa. | 0,615 | 0,615 |
| 2 | Chủ lò bánh | Bánh ở lò này nở thêm một gang mỗi khi xe qua một ngã rẽ. | Bánh ở lò này nỡ thêm mục găng mỗi khi xe qua mục ngã rẻ. | 0,667 | 0,867 |
| 3 | Na | Cậu qua càng nhiều ngã rẽ, bánh càng dài ra. | Cậu qua càng nhiều ngã rẽ, bánh càng dài ra. | 1,000 | 1,000 |
| 5 | Bắp | Bánh dài thế này ăn cả tuần không hết, thơm quá đi. | Bán dài thế này ăn cả tuần không hết, thơm quá đi. | 0,917 | 0,917 |
| 10 | Chủ lò bánh | Tiệc bánh dọc đường vui thế này, lò bánh của bác nổi tiếng luôn. | Tiệt bánh dọc đường vui thế này, lo bánh của bác nổi tiếng luôn. | 0,857 | 0,929 |
| 16 | Tú | Pa tê tới rồi đây, mời anh ăn bánh kẹp pa tê! | Thà Tế tới rồi đây, mời anh ăn bánh kẹp thà Tê. | 0,750 | 0,833 |
| 18 | Chủ lò bánh | Lần sau mua bánh nhớ đi thẳng về nhà, đừng qua ngã rẽ nhé cháu. | lần sau mua bánh nhớ đi thẳng về nhà, đừng qua ngã rẽ nhé cháu. | 1,000 | 1,000 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm
  xúc và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS.
  Cần Tu nghe `XE38-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
