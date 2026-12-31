# QA — XE19 "Sương mù bán theo cân" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: sương vẽ chồng
lớp bão hòa trắng che hết nhân vật → composite overlay 1 lần alpha đều để
thấy bóng người trong sương, cân cảnh 1 bị cô che → đưa tiền cảnh, biển
cảnh báo/máy ép/hộp lạnh bị che chữ → dời vị trí), trích 8 khung từ MP4
cuối (`QA-contact8.jpg`, t=1.6/28/48/68/86.5/113.5/140.5/158.5s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect +
freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 31/12/2026, xem mục cuối file)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-019…xe19.wav` (loop crossfade, gain theo đoạn) + nền
  hơi sương liên tục theo cường độ từng cảnh (chợ nhẹ → bến xe dày → kho
  lạnh → quán trà bung) + SFX synth (dao thái sương xoẹt, sương xì xì, tủ
  lạnh ù ù, sương nở bung, còi xe trong sương, viên sương leng keng, trà
  sủi, xe trên mũ bíp, chim chợ) + SFX kế thừa xe19 (SFX-073 mở màn lát
  sương thái dày, SFX-074 luật sương nở theo nhiệt, SFX-075 rắc rối bến
  xe kín sương, SFX-076 chốt quán trà trong sương) + phụ đề đốt theo
  thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây
  đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại
  hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/163s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; thái lát sương bán theo cân → cất cốp nở theo nắng → bến xe kín sương → dẫn vào kho lạnh ép viên → một viên thả trà nóng làm quán trà biến mất |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ + xe vàng trên đỉnh); Na gỡ rối đọc biển/dẫn sương vào kho, Bắp nhét bánh vào cốp + cầm viên sương lạnh buốt |
| Cô bán sương + chủ quán trà | 7.5/10 | Cô khăn mỏ quạ chấm bi thái sương trên thớt + cân đĩa; chủ quán nón lá, râu bạc, tạp dề, tiếng gọi vọng ra trong sương cảnh kết |
| Gag sương nở theo nhiệt độ | 8.0/10 | Lát sương dày như đậu, cốp phồng dần rỉ sương, màn sương trong thấy bóng người phủ kín bến xe, đám mây riêng bám theo cốp, hút vào kho lạnh, máy ép nhả viên, hơi trà bung mạnh |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): dao thái lên xuống, hơi lạnh bốc, sương trôi/phình, dắt xe mây sương bám theo, viên sương rơi từ máy ép, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 4 bối cảnh: chợ vùng cao (mái che, biển CHỢ VÙNG CAO, rổ hàng), bến xe (mái chờ, biển BẾN XE, bảng giờ xe), kho lạnh (cột băng, kệ hộp lạnh), quán trà (nhà + đèn lồng, biển QUÁN TRÀ) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CÔ BÁN SƯƠNG, CHỦ QUÁN TRÀ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-019 loop + nền hơi sương theo cường độ + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "SƯƠNG MÙ BÁN THEO CÂN?! CẤT CỐP LÀ NỞ BUNG", Tú ngạc + xe trên mũ, cốp phồng sương, cô bán sương cầm lát sương, badge XE19, dòng "SƯƠNG CẤT CỐP NỞ THEO NHIỆT ĐỘ!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE19.mp4`: 1080×1920 dọc, H.264, 30fps, 4.890 khung, 163.000s,
  51,3 MB (53.838.833 byte; vẽ 540×960 @15fps = 2.445 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,07 LUFS** integrated, true peak −0,99 dBTP, LRA 3,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 3 đoạn
  540×960: không khung đen, không đóng băng.
- `XE19.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE19.jpg`: 1080×1920. `XE19-seo.json`: từ seo/XE19.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe19.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig cô bán sương/
  chủ quán trà, lát sương/viên sương/cân đĩa/dao, cốp phồng rỉ sương,
  màn sương overlay trong, cửa kho lạnh + máy ép sương, bàn trà.
  Đoạn render + audio gốc ở `hidden_files/xe19-render/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Sương vẽ nhiều lớp ellipse alpha chồng nhau bão hòa trắng, che hết
   nhân vật cảnh 7–12/17/18 → vẽ sương trên overlay rồi composite 1 lần
   với alpha tổng, thấy bóng người trong sương.
2. Cân đĩa cảnh 1 bị cô bán sương che, dao trắng trên lát sương trắng
   khó thấy → cân đưa tiền cảnh trái, lưỡi dao đậm màu hơn.
3. Biển cảnh báo cảnh 3, máy ép cảnh 13, hộp lạnh cảnh 14 bị nhân vật/
   badge che chữ → dời từng đạo cụ.
4. Cô bán sương thumbnail bị cắt mép phải, chữ biển chợ tràn hộp →
   kéo vào trong, giảm cỡ chữ biển.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Biển số XE19 trên xe bị chân Tú che một phần ở vài cảnh/thumbnail.
- Cảnh 10/11 đông nhân vật trong sương, vài người bị che một phần.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE19-giong.mp4` (bản cũ `XE19.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 4.890 khung,
  163s, 53.838.828 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Cô bán sương=Quỳnh Anh (thử đối chứng cảnh 2: Whisper 0,769 > Ngọc Linh 0,615 > Thục Đoan 0,538), Chủ quán trà=Phạm Tuyên (thử đối chứng cảnh 16: Whisper 0,875 > Thanh Bình 0,750 > Thiện Minh 0,625). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE19.json`
  (`assets/tts-thu/giong/XE19-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe17_xe18_xe19.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 1,719–3,232s,
  cửa sổ cảnh nên cảnh 1 atempo ×1,022 (không cắt chữ), còn lại tempo=1,0; tràn 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe17_xe18_xe19.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file cuối **-14,13 LUFS** integrated,
  true peak -1,44 dBTP, LRA 4,90.
  volumedetect max -1,4 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,732** (giữ dấu) / 0,795 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe17_xe18_xe19.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Cô bán hàng đang thái một lát sương dày kìa! | Ừ, cô bán hàng đang thái một lắt xương dày kìa. | 0,727 |
| 2 | Cô bán sương | Sương núi bán theo cân, mua về làm mát cốp xe là nhất. | Sựng lũy bán theo kênh, mua về làm mát cốt xe là nhất. | 0,692 |
| 3 | Na | Sương cất trong cốp sẽ nở theo nhiệt độ. Cẩn thận đấy Tú. | Sương cất trong cốt sẽ nở theo nhiệt độ, cẩn thận đấy tú. | 0,923 |
| 5 | Bắp | Cốp mát thế này để bánh vào là khỏi hỏng. | để bắn vào là khỏi hóng. | 0,500 |
| 8 | Bắp | Mình không thấy xe mình đâu nữa, chỉ thấy sương là sương. | Tình không thấy sẽ mình đâu nữa, chỉ thấy sương là sương. | 0,833 |
| 16 | Chủ quán trà | Các cháu nghỉ chân uống trà đá không? | Các chóng nghĩ chân uống trà đá không? | 0,750 |
| 18 | Na | Tú ơi, quán trà biến mất trong sương rồi kìa! | Tụi ơi, quán trả biến mất trong xương rồi kìa. | 0,700 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE19-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
