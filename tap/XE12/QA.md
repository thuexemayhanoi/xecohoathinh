# QA — XE12 "Đường tắt dài nhất thế giới" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 20 cảnh trước render (3 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/26/52/77/94/112/137/162s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Cùng tình trạng XE01: không có TTS Việt local dùng được trên máy.
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền + tiếng động synth
  (gỗ kẽo kẹt, đường mọc rầm rầm, rè bộ đàm + bip mở kênh, tiếng vẹt kêu chất chim,
  phanh két, rót trà, bụng kêu) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Bong bóng thoại "SẮP TỚI CHƯA?" / "TỚI RỒI!"
  giúp đọc gag khi chưa có giọng. Khi có TTS: thu 20 câu theo SRT, mux lại audio,
  không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 20 cảnh/165s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chốt vẹt mở dịch vụ chỉ đường cảnh 19–20 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt) |
| Na / Bắp / Bác / Vẹt | 7.5/10 | Na kính tròn + nơ hồng gỡ rối; Bắp áo cam mê bánh; Bác nón lá + râu bạc + gậy; Vẹt xanh mỏ cam vỗ cánh/mở mỏ/nghiêng đầu. Bắp cảnh 4 bị che một phần ở hàng sau |
| Gag biển + đường + km | 8.0/10 | Biển "ĐƯỜNG TẮT" kéo dài từng khúc ván cảnh 1 và dài theo km; đường đất uốn lượn leo đèo mọc thêm khúc cua mỗi câu hỏi (km 1→9), biển "CÒN x km" nhảy số + phóng to; "Tới rồi!" đường co lại km 9→0 |
| Bộ đàm / giỏ xe | 7.5/10 | Bộ đàm rung + sóng âm trong giỏ cảnh 8–9, Na mở giỏ vẹt thò đầu cảnh 10; bộ đàm hơi giống hộp đen ở cỡ gần |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): lái xe nhún + bánh quay + cây/cột mốc chạy ngược, vẹt vỗ cánh, biển/đường mọc-co, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh ngã ba đèo | 8.0/10 | Núi tuyết, đồi thông, ngã ba đường nhựa/đường đất, cổng "ĐIỂM HẸN", bàn trà; mây trôi, cờ đích phấp phới |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm VẸT, BỘ ĐÀM, BÁC DẪN ĐƯỜNG), đọc rõ; SRT 20 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc synth vòng C–G–Am–F đổi tempo/tâm trạng 10 đoạn + SFX đúng hành động. Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng, Tú + Na ngạc nhiên, vẹt trên biển dài, biển km 9; một chữ trên biển nền bị gương xe trên mũ che một phần |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE12.mp4`: 1080×1920 dọc, H.264, 30fps, 4.950 khung, 165.000s, 89.3 MB
  (vẽ 540×960 @15fps = 2.475 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo, loudnorm 2-pass: đo lại **−13.98 LUFS** integrated,
  true peak −1.38 dBTP, LRA 7.2 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE12.srt`: 20 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE12.jpg`: 1080×1920. `XE12-seo.json`: từ seo/XE12.json, chapters đủ 20 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe12.py` (stills/segment/audio/thumb/srt), dùng tu.py/chars.py,
  thêm nhân vật Bác dẫn đường + vẹt + biển co giãn/biển km/bộ đàm/thẻ im lặng/bàn trà.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Tay Bác chỉ đường thành thanh ngang che mặt Na (cảnh 2/15/16) → đổi góc tay.
2. Biển "ĐƯỜNG TẮT" bị mũ + xe trên mũ che chữ → nâng biển lên trên đầu nhân vật.
3. Banner "ĐIỂM HẸN" bị vẹt/mũ che → nâng cổng đích; bàn trà bị Tú/Na che → vẽ sau cùng.
4. Nhân vật chồng nhau cảnh 4/10/12/15/18/20 → giãn vị trí, đổi thứ tự vẽ giỏ xe/xe.
5. Biển km bị cắt mép phải + phụ đề che số → dời vào trong, nâng cao.
6. Thumbnail: mào vẹt bị dải tiêu đề cắt, tay Tú thành thanh vàng trên đầu Na → thu nhỏ vẹt, đổi tay.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Người lái xe chân bị thân xe che, trông hơi giống ngồi xe đồ chơi ở vài khung.
- Đáy biển km đôi lúc chạm pill phụ đề khi camera zoom sâu; số km vẫn đọc được.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE12-giong.mp4` (bản cũ `XE12.mp4` giữ nguyên). Hình copy nguyên
  (không render lại), audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU, preset Apache-2.0 (không giọng CC BY-NC):
  Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác dẫn đường=Thanh Bình, Vẹt=Trúc Ly (cao độ ×1,06), Bộ đàm=Minh Đức (EQ 400Hz–3kHz). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 20 câu thu từng câu theo `kich-ban/XE12.json`
  (`assets/tts-thu/giong/XE12-NN.wav`), đặt start+0,15s từng cảnh; mọi câu ngắn
  hơn cửa sổ cảnh nên **không câu nào phải tăng tốc** (tempo=1,0, tràn 0s — log
  `assets/tts-thu/giong/mix-log.json`). Thoại chiếm ~2–4,7s đầu mỗi cảnh 7–10s.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.04 LUFS** integrated, true peak -1.46 dBTP,
  LRA 5.40 (mục tiêu −14 LUFS đạt). volumedetect max −1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 8 câu,
  khớp từ trung bình **0.845** (giữ dấu) / 0.884 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`:

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ kìa! Biển 'đường tắt' đang dài ra trước mắt mình! | Ok, biển đường tắt đang giải ra trước mặt mình. | 0.667 |
| 2 | Bác dẫn đường | Đường tắt này lạ lắm cháu ơi. Hỏi 'sắp tới chưa' là nó mọc thêm một cây số. | Đường tác này là Lam Châu Ây. Hỏi sắp tới chưa là nó mọc thêm 1 cây số? | 0.667 |
| 4 | Na | Xuất phát thôi. Đường tắt mà không ai hỏi thì chắc ngắn lắm. | xuất pha thôi. Đừng tắt mà không ai hỏi khi chấp ngắn lắm. | 0.692 |
| 5 | Bắp | Đi nãy giờ rồi... ủa, mình sắp tới chưa vậy? | Đi nãy giờ rồi. Ủa, mình sắp tới chưa vậy? | 1.000 |
| 8 | Bộ đàm | Sắp tới chưa? Sắp tới chưa? Nghe rõ trả lời! | Sắp tới chưa? Sắp tới chưa? Nghe rõ trả lời. | 1.000 |
| 11 | Vẹt | Sắp tới chưa? Sắp tới chưa? | Sắp tới chưa? Sắp tới chưa? | 1.000 |
| 14 | Vẹt | Tới... rồi! Tới rồi! | Tới, rồi tới rồi! | 1.000 |
| 17 | Bắp | Đi đường tắt mà dài vậy, bánh mình mang theo ăn hết sạch từ cây số thứ ba rồi! | Thì điện tác mà dài vậy, bánh mịnh mang theo ăn hết sạch từ cây số thứ 3 rồi. | 0.737 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE12-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
