# QA — XE07 "Trả xe trước khi thuê" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục + 1 vòng
sửa sau contact sheet rồi render lại), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/28/48/68/98/128/146/165s) mở xem, ffprobe đếm
khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-007…xe07.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (băng keo hộp xe, chìa khóa leng keng, hai xe bíp, vịt kêu quạc quạc, bút
  vẽ bản đồ/ký cam kết, trống diễu hành vịt) + SFX kế thừa xe07 (SFX-025 mở
  màn hộp chưa bóc, SFX-026 luật một ngày, SFX-027 rắc rối leo thang,
  SFX-028 chốt diễu hành) + sting NCH-009 + phụ đề đốt theo thoại kèm tên
  người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS:
  thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/169s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; trả xe nguyên hộp → cửa trả đi trước một ngày → dấu móng vịt trên yên → đổi đường qua phố, dấu móng biến mất → chốt diễu hành vịt |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ + xe vàng trên đỉnh); Na gỡ rối soi yên/khoanh bản đồ, Bắp chỉ quán bánh + ăn mừng bằng bánh |
| Khách trả xe + Chủ tiệm | 7.5/10 | Khách áo xanh dương chìa khóa/gãi đầu/chạy lại giơ tờ rơi; chủ tiệm tóc bạc ria mép chỉ hai cửa |
| Gag hộp xe + dấu móng vịt | 8.0/10 | Hộp XE MỚI niêm phong, hai hộp cùng bíp, yên xe cận cảnh dấu móng mờ dần rồi hiện lại, bản đồ ao/đường phố vẽ tuyến đứt, cam kết tránh ao, giấy nhắc dán hộp, đoàn vịt diễu hành |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): khách dắt xe vào, tuyến bản đồ chạy, dấu móng mờ/hiện dần, vịt hành quân, khách chạy lại, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: quầy thuê xe hai cửa TRẢ XE HÔM NAY/CHO THUÊ NGÀY MAI + đồng hồ/lịch, sân tiệm mái hiên, đường qua phố quán bánh + biển AO |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm KHÁCH TRẢ XE/CHỦ TIỆM), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-007 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "TRẢ XE TRƯỚC KHI THUÊ?! XE CHƯA BÓC HỘP", Tú ngạc + xe trên mũ, hộp XE MỚI niêm phong, yên đầy dấu móng, vịt, badge XE07, dòng "YÊN XE ĐẦY DẤU MÓNG VỊT?!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE07.mp4`: 1080×1920 dọc, H.264, 30fps, 5.070 khung, 169.000s, 57,2 MB
  (vẽ 540×960 @15fps = 2.535 khung duy nhất, scale lanczos, nhân đôi khung
  lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,00 LUFS**
  integrated, true peak −1,41 dBTP, LRA 1,6 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE07.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE07.jpg`: 1080×1920. `XE07-seo.json`: từ seo/XE07.json, chapters đủ 18
  cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe07.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py + Stage của render_xe03.py, thêm rig hộp xe niêm phong,
  yên xe dấu móng vịt, vịt/dấu móng, bản đồ ao–đường phố, dòng thời gian
  hai cửa, tờ rơi diễu hành.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Timeline/bản đồ/yên xe cận cảnh che mặt nhân vật, nhân vật sát mép bị
   camera cắt → thu nhỏ/dịch đạo cụ, giãn vị trí nhân vật vào trong khung.
2. Vệt sáng cửa trả xe che nhãn cửa → đổi thành viền phát sáng.
3. Ao trên bản đồ bị khách che, chữ timeline tràn thẻ, tem NIÊM PHONG bị
   cắt, nhãn XE NGÀY MAI bị che → dời ao sang trái, rút chữ, thu nhỏ chữ
   tem, nhãn XE MAI; render lại toàn bộ sau contact sheet vòng 1.
4. Badge cảnh đè biển TIỆM THUÊ XE ở sân tiệm → nâng badge lên mái.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Vịt trong ao trên bản đồ hơi to so với ao; vài chữ phụ trên thẻ đạo cụ
  (QUÁN BÁNH, YÊN SẠCH BONG) bị tóc khách che một phần, badge + phụ đề đã
  nói rõ.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE07-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (1), Khách trả xe=Phạm Tuyên (4; Nam·Bắc·tự nhiên, thử đối chứng cảnh 2 Whisper 1,000 > Quốc Tuấn 0,889 > Xuân Vĩnh 0,667), Chủ tiệm=Thiền Tâm Đức (2; Nam·Bắc·kể chuyện, thử đối chứng cảnh 2 XE08 Whisper bỏ dấu 1,000/giữ dấu 0,846 > Thiện Minh bỏ dấu 0,923 > Thanh Bình 0,769; cùng preset Chủ trạm trăng XE31). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe07_xe08.py` (+ đối chứng
  `thu_vai_phu_xe07_xe08.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE07-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe07_xe08.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE07.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.00 LUFS** integrated, true peak -1.35 dBTP,
  LRA 3.70 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 5,070 khung,
  169.000s, AAC 48kHz stereo, 59,947,737 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.871** (giữ dấu) / 0.884 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe07_xe08.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Anh trả chiếc xe em còn chưa bóc hộp?! | Ơ, anh trả chiếc xem còn chưa bóp hục? | 0.632 |
| 2 | Khách trả xe | Anh thuê hôm qua, nay trả đúng hẹn nhé. | Anh thuê hôm qua, nay chả đúng hẹn nhé! | 0.889 |
| 3 | Na | Khoan, xe này trong kho vẫn còn nguyên niêm phong mà. | Khoan, xe này trong kho vẫn còn nguyên niêm phong mà. | 1.000 |
| 4 | Chủ tiệm | Cửa trả xe của tiệm mình đi trước cửa cho thuê đúng một ngày đấy cháu. | cửa trả xe của tiện mình đi trước cửa cho thuê đúng một ngày đấy cháu. | 0.938 |
| 11 | Bắp | Đường qua phố có quán bánh, đi đường đó là đúng bài rồi. | Đường qua phố có quán bánh, đi đường đó là đúng bài rồi. | 1.000 |
| 18 | Khách trả xe | Tú ơi! Mai phố tổ chức diễu hành vịt ngay đường qua phố! | Tụi ơi, mài phố tổ chức diễu hành việt ngay đường qua phố. | 0.769 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE07-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
