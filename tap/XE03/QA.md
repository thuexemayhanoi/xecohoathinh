# QA — XE03 "Cái mũ đòi nghỉ phép" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/47/65/83/101/128/155s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-003…xe03.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (ngáy/ngáp xe ngủ võng, máy nổ lụp bụp, đếm 10 dấu tích lịch, xe lắc gương
  từ chối, gạch tranh biển/núi/hồ, máy in nhả phiếu, Bắp chạy ôm gối, xe hát
  bíp bíp chỉ đường, hai vòi phun bọt, xe lao vào chậu bọt, bong bóng vỡ,
  Bắp nhảy vào chậu) + SFX kế thừa xe03 (SFX-009 mở màn võng tí hon, SFX-010
  luật điểm nghỉ, SFX-011 rắc rối tự đặt phòng, SFX-012 chốt phòng ba suất)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng
  TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không
  render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/159s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe nằm võng treo biển xin nghỉ phép → luật mỗi chuyến 1 điểm nghỉ (lịch 10 chuyến 0 nghỉ) → mơ biển/núi/hồ bị gạch hết → máy in nhả phiếu phòng đôi → địa chỉ tiệm rửa xe → phòng đôi = 2 suất tắm bọt → Tú tắm bọt còn chỏm tóc → Bắp xin phòng ba suất |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); Na gỡ rối đếm lịch/soi phiếu, Bắp mê ăn ôm gối xin đi ké rồi nhảy vào chậu bọt |
| Chủ tiệm rửa xe | 7.5/10 | Áo xanh dương + tạp dề + ria mép + mũ lưỡi trai, mở màn hai vòi bọt (một cho xe lớn, một mini cho xe trên mũ) |
| Gag võng + phiếu + tắm bọt | 8.0/10 | Xe tí hon nằm võng đung đưa trên vành mũ + Zzz + biển XIN NGHỈ PHÉP 1 NGÀY, bong bóng mơ biển/núi/hồ, tranh bị gạch chéo đỏ, máy in nhả phiếu PHÒNG ĐÔI 2 SUẤT, chậu tắm bọt xe lăn vòng, bọt phủ kín Tú, biển hết hạn rơi, biển MAI LÀM VIỆC TIẾP |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): võng đung đưa, lịch tích dần, tranh gạch dần, máy in nhả phiếu dài dần, Bắp chạy/nhảy vào chậu, đoàn đi phố cuộn nền, vòi bọt phun hạt, bọt phình dần, bong bóng bay, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: tiệm xe (biển TIỆM XE, kệ mũ bảo hiểm, lịch tường), phố trước tiệm (nhà/cây cuộn khi đi), tiệm rửa xe (gạch xanh, vòi cuộn, PHÒNG TẮM BỌT, bong bóng) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỦ TIỆM RỬA XE), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-003 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "CÁI MŨ ĐÒI NGHỈ PHÉP / XE NGỦ VÕNG?!", Tú ngạc xe nằm võng trên mũ + biển xin nghỉ phép, Bắp + chậu tắm bọt, badge XE03, dòng "PHÒNG ĐÔI = 2 SUẤT TẮM BỌT?!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE03.mp4`: 1080×1920 dọc, H.264, 30fps, 4.770 khung, 159.000s, 67,0 MB
  (vẽ 540×960 @15fps = 2.385 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,03 LUFS**
  integrated, true peak −1,47 dBTP, LRA 3,2 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE03.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE03.jpg`: 1080×1920. `XE03-seo.json`: từ seo/XE03.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe03.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm rig mũ tách xe nằm võng, lịch/phiếu/máy in/tranh điểm
  nghỉ/bong bóng mơ/chậu tắm bọt/vòi phun bọt/đống bọt.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Võng bị xe che, biển nghỉ phép sát tay Tú → vẽ mép võng trước đè lên bánh
   xe, hạ biển xuống; biển phóng to cảnh 2 dịch trái tránh Zzz.
2. Hàng xe chờ giao cảnh 3 chồng nhau, lịch cảnh 4 đè Tú + nhãn bị cắt →
   thu xe giãn hàng, thu lịch + nhãn "10 CHUYẾN • 0 NGHỈ", Tú nhỏ lại.
3. Mũ trên ghế cảnh 5 quá nhỏ, tranh biển/núi/hồ cảnh 7 bị đầu Tú che tranh
   giữa → phóng mũ/võng trên ghế, nâng tranh lên trên đầu.
4. Phiếu cảnh 8/9 đè mặt, kính lúp cảnh 11 che chữ địa chỉ → giãn nhân vật,
   kính lúp dịch xuống góc phải phiếu.
5. Mũ chủ tiệm cảnh 14 vẽ đè mắt, vòi phun không rõ nguồn → nâng mũ lên đỉnh
   đầu, tia bọt xuất phát từ tay chỉ của chủ tiệm.
6. Bọt cảnh 16 chưa phủ hết Tú + chỏm tóc vẽ trên mũ; cảnh 17 mặt vẽ trùng
   mặt thật → bọt phình tới chỏm tóc, bỏ mặt vẽ trùng, đống bọt cao tới cằm.
7. Cảnh 18 chật, biển MAI LÀM VIỆC TIẾP bị cắt → giãn Na/Tú/Bắp, biển thành
   badge; thumbnail badge đè mũ + Bắp bị chậu che → nâng badge, dịch Bắp/chậu.
8. Render đoạn 40–80s crash font size ≤ 0 khi bong bóng mơ mới hiện (ease
   back âm) → kẹp cỡ chữ/tranh tối thiểu, chạy lại đoạn, kiểm 8 mốc quanh cảnh 6.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Biển nhỏ "XIN NGHỈ PHÉP" trên võng đôi lúc bị tay/mũ che một phần chữ (biển
  phóng to cảnh 2 và badge đã nói rõ); phiếu cảnh 8 bị tay Na che một góc;
  kính lúp cảnh 11 vẫn lướt qua mép chữ phiếu; cảnh 18 Na/Bắp hơi chật hai mép.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE03-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (8 câu), Na=Ngọc Huyền (7), Bắp=Thái Sơn (2), Chủ tiệm rửa xe=Thanh Bình (1;
  Nam·Bắc·kể chuyện, thử đối chứng cảnh 14 Whisper giữ dấu 0,625 > Quốc Tuấn 0,500
  > Phạm Tuyên 0,375; wav đối chứng `assets/tts-thu/giong/thu-vai-phu/`). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe02_xe03.py`, wav từng câu
  `assets/tts-thu/giong/XE03-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn 0s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe02_xe03.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE03.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.10 LUFS** integrated, true peak -1.43 dBTP,
  LRA 5.10 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps, 4.770 khung,
  159,000s, AAC 48kHz stereo, 70,005,651 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.684** (giữ dấu) / 0.809 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe02_xe03.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Xe trên mũ đang nằm võng ngủ kìa! | Ờ, xe trên mũ đang nằm vóng ngủ kìa. | 0.778 |
| 4 | Na | Mỗi chuyến đi, xe được chọn một điểm nghỉ. Hôm qua cậu chạy mười chuyến liền. | Mỗi chuyến đi sẽ được chọn 1 điểm nghỉ, không qua cậu chạy 10 chuyến liền. | 0.75 |
| 10 | Bắp | Nghỉ phép mà có phòng đôi, cho mình đi ké với! | Đị phép mà có phòng đôi, cho mình đi kế với. | 0.818 |
| 14 | Chủ tiệm rửa xe | Hai suất tắm bọt đặt trước, mời vào! | Tài xuất tắm bộ đặt trước. Mời vào! | 0.625 |
| 15 | Tú | À, phòng đôi là hai suất tắm bọt! | À, phòng đôi là 2 xuất tầm bột. | 0.5 |
| 18 | Bắp | Lần sau xe nghỉ phép, nhớ đặt phòng ba suất nha! | Lần sau sẽ nghĩ phép, nhớ đặt phòng ba xuất nhà. | 0.636 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE03-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
