# QA — XE28 "Tắc đường vì chính mình" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/28/47/68.5/86/104/125/161.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-028…xe28.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (còi chồng nhau, bụp xuất hiện/tan, chuông điện thoại, rồ ga, phanh két,
  bụng kêu, bút gạch lịch, tắt máy/thở phào) + SFX/NCH kế thừa xe28
  (SFX-109 mở màn, NCH-010 sting bản sao, NCH-012 đổi lịch, SFX-112 chốt hài)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS"
  5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/163s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; 20→21→40 Tú, Na đổi lịch hẹn, Tú cuối nhầm ngã tư. Cảnh 15 bản sao vẽ mờ "(TƯỞNG TƯỢNG…)" vì cảnh 12 đã tan hết — giữ gag hộp bánh mà không mâu thuẫn |
| Nhân vật Tú + bản sao | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); hàng bản sao chìa cùng bằng lái, gật đầu đồng loạt, nhấc điện thoại, rồ ga, tan dần đếm ngược |
| Na / Bắp / Người hẹn | 7.5/10 | Na kính tròn đếm vạch + lịch hẹn gạch "QUÁN CÀ PHÊ" viết "★ NGÃ TƯ NÀY!"; Bắp ôm hộp bánh đếm 4 bánh ≠ 20 Tú; Người hẹn áo hồng chạy tới dụi mắt. Hộp bánh hơi giống yếm hồng khi ôm trước ngực |
| Gag ngã tư + đèn giao thông | 8.0/10 | Ngã tư chữ thập, quán cà phê điểm hẹn cũ, biển "NGÃ TƯ NÀY", đồng hồ hẹn, đèn đỏ/vàng/xanh đổi đúng nhịp (xanh mà không đi được cảnh 6, xanh thông đường cảnh 18), vạch đi bộ |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bản sao nhún/lệch pha, chớp mắt, vẫy tay, rồ ga rung + khói xả, bụp xuất hiện/tan, người hẹn chạy, Tú cuối phóng tới phanh két, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Nhà phố, quán cà phê, tiệm xe Tú, cây, mây trôi, mặt trời; camera zoom đôi lúc cắt mép biển hiệu nền |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm NGƯỜI HẸN TÚ, TÚ BẢN SAO), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-028 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng, biển bản sao chìa bằng lái + xe trên mũ rõ, badge XE28, dòng "20 TÚ CÙNG MỘT NGÃ TƯ?!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE28.mp4`: 1080×1920 dọc, H.264, 30fps, 4.890 khung, 163.000s, 140.9 MB
  (vẽ 540×960 @15fps = 2.445 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−13.98 LUFS** integrated,
  true peak −1.43 dBTP, LRA 4.0 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE28.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE28.jpg`: 1080×1920. `XE28-seo.json`: từ seo/XE28.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe28.py` (stills/segment/audio/thumb/srt/seo), dùng tu.py/chars.py,
  thêm nhân vật Người hẹn Tú + lịch hẹn gạch/viết + điện thoại lớn + hàng bản sao 20/40.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Emoji 📍/🍰/📞 thành ô tofu trong lịch/bong bóng → đổi ★.
2. Lịch hẹn cảnh 9/14 bị camera zoom cắt mép, chữ bài học tràn hộp → thu nhỏ lịch,
   mở camera, giảm cỡ chữ bài học.
3. Hộp bánh che mặt/thân Bắp, nắp hộp bay ngang mắt cảnh 13 → hạ + thu nhỏ hộp,
   nắp bay chéo lên trái.
4. Tú gốc cảnh 12 bị Na/Người hẹn che, Tú cảnh 18 bị che khi lái đi → giãn vị trí,
   vẽ Tú sau cùng ở tiền cảnh.
5. Điện thoại lớn + bong bóng cảnh 4/7/10 tràn khung phải → lui vào trong, giảm chữ.
6. Thẻ bằng lái cảnh 1 bị hàng mũ che → thẻ to hơn, tay giơ cao hơn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Hàng bản sao hàng sau bị mũ hàng trước che một phần mặt — đọc thành "biển Tú tắc đường",
  đúng gag nhưng mặt từng bản sao hàng sau không rõ.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE28-giong.mp4` (bản cũ `XE28.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps 163s,
  audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Người hẹn Tú=Trúc Ly
  (Nữ·Bắc·tự nhiên; thử đối chứng cảnh 4 Whisper khớp 0,944 > Ngọc Linh 0,889 =
  Quỳnh Anh 0,889; cảnh 4 qua điện thoại nên EQ nhẹ highpass 300Hz/lowpass
  3,4kHz khi trộn, cảnh 11 trực tiếp không EQ), Tú bản sao=Adam bựa
  (Nam·Bắc·tự nhiên, preset khác Tú để phân biệt bản sao cuối).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu theo `kich-ban/XE28.json`
  (`assets/tts-thu/giong/XE28-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe21_xe28.py`),
  đặt start+0,15s từng cảnh; mọi câu ngắn hơn cửa sổ cảnh nên **không câu nào
  phải tăng tốc** (tempo=1,0, tràn 0s, thoại dài 2,15–4,43s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe21_xe28.py`).
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.03 LUFS** integrated, true peak -1.34 dBTP,
  LRA 5.50 (mục tiêu −14 LUFS đạt). volumedetect max −1,4 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai
  (cảnh 4 nghe bản đã EQ điện thoại), khớp từ trung bình **0.839** (giữ dấu) /
  0.910 (bỏ dấu), lang_prob 1,0 mọi câu. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe21_xe28.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Sao hai mươi người giống hệt mình cùng chìa một bằng lái vậy?! | Sau hai mấy người giống hệt mình cùng chia một bằng lái vậy. | 0.769 |
| 4 | Người hẹn Tú | Tú ơi, mình hẹn ở quán cà phê mà, sao cậu đứng cả đoàn ở ngã tư vậy? | Tu ơi mình hẹn ở quán cà phê mà, sao cậu đứng cả đoàn ường ngã từ vậy? | 0.833 |
| 6 | Na | Thấy chưa? Ai cũng muốn đi trước để khỏi muộn, nên hàng xe chỉ dài thêm thôi. | Thế chưa? Ai cũng muốn đi trước để khỏi muộn nên hàng xe chỉ dài thêm thôi. | 0.941 |
| 7 | Bắp | Đông Tú vậy thì chia bánh sao cho đủ đây trời? | Trong túi vậy thì chia bánh sao cho đủ đây trời. | 0.818 |
| 11 | Người hẹn Tú | Được luôn! Mình đang ở gần ngã tư, tới ngay đây! | Được luôn, mình đang ở gần ngã tư từ ngày đây. | 0.818 |
| 18 | Tú bản sao | Ủa, ngã tư này mới đúng chứ? Mình đứng nhầm ngã tư nãy giờ! | Ủa, Nga Tư này mới đúng chứ? Mình đứng nhầm Nga Tư nãy giờ. | 0.857 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE28-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
