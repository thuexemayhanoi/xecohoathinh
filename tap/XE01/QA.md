# QA — XE01 "Mũ rơi, xe chạy mất!" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 21 cảnh trước render, trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/22/47/72/90/115/140/160s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Không có TTS Việt local trên máy: VieNeu / espeak / piper đều không cài sẵn,
  không có torch/onnxruntime/model .onnx nào trong workspace.
- Đã thử edge-tts: cài free vào venv /tmp (30 MB, không trả phí, không model lớn)
  nhưng kết nối `speech.platform.bing.com` bị proxy chặn SSL
  (`WRONG_VERSION_NUMBER`, qua proxy thì `CERTIFICATE_VERIFY_FAILED` self-signed).
  Không tắt verify TLS nên không dùng được.
- Theo chỉ đạo: KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền +
  tiếng động synth + phụ đề đốt theo thoại (kèm tên người nói) + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 21 câu theo SRT,
  mux lại audio, không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 21 cảnh/168s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn, chốt xe đáp chổi cảnh 20–21 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt; nửa đầu xù/nửa cắt gọn cảnh 2–13, chỏm huyền thoại cảnh 14+ |
| Na / Bắp / Thợ / Khách | 7.5/10 | Na kính tròn + nơ hồng + kính lúp; Bắp áo cam + hộp bánh; Thợ ria mép + tạp dề + kéo; Khách chỏm dựng. Bắp chưa thật mập |
| Xe nhảy đầu + chổi | 7.5/10 | Xe phóng cổng, nhảy từng đầu khách, bay vòng trái tim, slow-motion, đáp chỏm chổi nhún; gương xe nhỏ ở cỡ xa |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): chạy/nhảy/vẫy/vuốt tóc/đội hộp bánh, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ ở cú bay nhanh |
| Bối cảnh sân + trong tiệm | 8.0/10 | Sân tiệm mẫu + nội thất mới: 3 gương, ghế, cột barber, thảm đỏ; gương cảnh 13 có phản chiếu |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 21 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc synth vòng C–G–Am–F đổi tempo/tâm trạng 9 đoạn + SFX đúng hành động (đề máy, còi, boing, kéo, ting, gõ cán chổi). Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn, Tú ngạc nhiên giơ mũ, xe đậu chỏm chổi rõ, Na bên cạnh |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE01.mp4`: 1080×1920 dọc, H.264, 30fps, 5.040 khung, 168.000s, 52.6 MB
  (vẽ 540×960 @15fps = 2.520 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo, loudnorm 2-pass: đo lại **−13.98 LUFS** integrated,
  true peak −1.43 dBTP, LRA 7.0 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE01.srt`: 21 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE01.jpg`: 1080×1920. `XE01-seo.json`: copy seo/XE01.json, chapters đủ 21 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Mũ cầm/nhấc trông như ô (lưỡi trai mặt trước quá rộng) → góc 3/4, thu nhỏ khi cầm.
2. Kính Na bị thủng mắt (fill trong suốt xoá pixel) → bỏ fill, thêm tóc hai bên + nơ hồng.
3. Xe trên đầu khách nhỏ/lơ lửng → tăng cỡ, lún vào chỏm tóc.
4. Cảnh 5/17/20 camera cắt nhân vật/xe → nới zoom, dời chổi vào khung (x=152).
5. Cảnh 11 chổi bị Tú che, cảnh 13 phản chiếu gương bị che → dời vị trí/camera.
6. Thumbnail: dải chữ trong suốt lộ mặt trời, xe trên chổi bị tay che, Na cắt mép
   → dải chữ đục, đổi tay giơ mũ, dời bố cục.

## Lỗi còn lại (nhẹ, chấp nhận)
- Mũ nhấc cao vẫn hơi giống ô ở vài khung; gương xe nhỏ khi xe ở xa.
- Khách ngồi hàng loạt giống hệt nhau (đúng gag "cả đoàn chỏm dựng" nhưng ít biến thể mặt).
- Chuyển động 15fps; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE01-giong.mp4` (bản cũ `XE01.mp4` giữ nguyên). Hình copy nguyên
  (không render lại), audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU, preset Apache-2.0 (không giọng CC BY-NC):
  Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Thợ cắt tóc=Phạm Tuyên, Khách tóc dựng=Xuân Vĩnh. Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 21 câu thu từng câu theo `kich-ban/XE01.json`
  (`assets/tts-thu/giong/XE01-NN.wav`), đặt start+0,15s từng cảnh; mọi câu ngắn
  hơn cửa sổ cảnh nên **không câu nào phải tăng tốc** (tempo=1,0, tràn 0s — log
  `assets/tts-thu/giong/mix-log.json`). Thoại chiếm ~2–4,7s đầu mỗi cảnh 7–10s.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.02 LUFS** integrated, true peak -1.45 dBTP,
  LRA 5.50 (mục tiêu −14 LUFS đạt). volumedetect max −1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 8 câu,
  khớp từ trung bình **0.889** (giữ dấu) / 0.919 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`:

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Xe của mình đâu rồi?! | Ờ, xe của mình đâu rồi? | 0.833 |
| 3 | Tú | Cháu chỉ nhấc mũ chào chú thôi! Nó tự chạy mất tiêu rồi! | Cháu chỉ nhất mũ chào chú thôi. Nó tự chạy mất tiêu rồi. | 0.923 |
| 4 | Na | Khoan. Xe trên mũ của cậu chưa bao giờ chạy lung tung. Nó đang tìm cái gì đó. | Hoan xe trên mũ của cậu chưa bao giờ chạy lung tung. Nó đang tìm cái gì đó. | 0.944 |
| 6 | Na | Nó tìm cái đầu có kiểu tóc giống chủ. Mà đầu cậu đang... nửa này nửa kia. | Nó tìm cái đầu có kiểu tóc giống chủ mà đầu cậu đang nửa này nửa kia. | 1.000 |
| 9 | Thợ cắt tóc | Chết rồi, hôm nay chú cắt kiểu chỏm dựng cho cả đoàn khách! | Chết rồi, hôm nay chú cắp kiểu chổm dựng cho cả đoàn khách. | 0.846 |
| 12 | Khách tóc dựng | Nó đậu đầu tôi thì tôi là chủ, đúng không? Cho tôi mượn chạy một vòng! | Ráo đậu đầu tôi thì tôi là chủ, đúng không? Cho tôi mượn chạy một vàong. | 0.875 |
| 18 | Bắp | Mình tới cắt tóc mà thấy xe nhảy đầu này qua đầu kia, tưởng tiệm có xiếc luôn! | Từng tới cắt tóc và thấy xe nhảy đầu này qua đầu kia, tưởng tiệm có giết luôn. | 0.833 |
| 21 | Na | Thì chổi cũng có chỏm dựng, lại còn không bao giờ đi cắt tóc. | thì trồi cũng có trỏm dựng, lại còn không bao giờ đi cắt tóc. | 0.857 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE01-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
