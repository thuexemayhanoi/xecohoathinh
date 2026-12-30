# QA — XE12 "Đường tắt dài nhất thế giới" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 20 cảnh trước render (3 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/26/52/77/94/112/137/162s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT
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
