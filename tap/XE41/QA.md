# QA — XE41 "Lều một người chứa cả đoàn" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/25/48/67/86/105/124/152s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Không dùng giọng beep/formant giả thoại. Bản này có nhạc + tiếng động
  (xem mục Âm thanh) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu.
- Khi có TTS: thu 18 câu theo `XE41.srt` (mốc start+0,25s từng cảnh),
  mux lại audio (duck nhạc/SFX dưới thoại, loudnorm lại −14 LUFS),
  không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối + stills 18 cảnh)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/164s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; luật lều nối cốp → hành lang 3 tầng → lạc → bíp tìm xe → trả thẻ → buffet |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt) |
| Na / Bắp / Lễ tân / 12 khách | 7.5/10 | Na kính tròn gỡ rối bấm chìa khóa; Bắp áo cam xoa bụng/ôm hộp bánh/nướng bánh; lễ tân vest đỏ rượu nơ vàng sổ phòng + khay thẻ; 12 khách 12 màu áo/tóc khác nhau đếm đủ |
| Cốp + lều nối + đếm 12 người | 7.5/10 | Cốp mở toang sáng đèn chùm tí hon, ống nối sáng chạy hạt sang lều 1 người, 12 khách lần lượt chui ra nhảy xuống vươn vai, bảng ĐẾM n/12 → ✓ ĐỦ (cảnh 1, 12); đóng cốp lều xẹp lại (13) |
| Hành lang khách sạn 3 tầng | 8.0/10 | 3 ban công T1/T2/T3, 12 cửa phòng đánh số 101–304, lan can vàng, cầu thang nối tầng, đèn chùm đung đưa, thảm đỏ, biển KHÁCH SẠN TRONG CỐP; đầu khách thò cửa đồng loạt khi bíp (16) |
| Lạc + gỡ rối bằng tiếng bíp | 8.0/10 | Vòng vọng 3 tầng, Tú quay vòng, Na áp tai tường dấu chân, mùi bánh dẫn vài người, chìa khóa nút BÍP đỏ sóng âm lan, đoàn lần theo bíp chui ra cốp đếm đủ |
| Trả thẻ phòng + buffet lửa trại | 7.5/10 | Lễ tân chạy theo, 6 thẻ bay về khay; chiều xuống đèn dây, lửa trại nướng bánh khói thơm, xe trên mũ Tú bíp nhịp kết |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): khách chui/nhảy/vươn vai, đi nhận phòng chân bước, lửa bập bùng tia lửa, khói bánh, sóng bíp/vọng, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh bãi trại | 7.5/10 | Rừng thông, núi, biển BÃI TRẠI, đường đất, hoa cỏ; chiều tím sao sớm trăng khuyết đèn dây |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (TÚ/NA/BẮP/LỄ TÂN TRONG CỐP/KHÁCH CẮM TRẠI), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc sẵn có NHAC-041 (lặp crossfade, duck cảnh lạc/bíp) + NCH-021 mở đầu + SFX-161/162/163/164 đúng beat + synth cốp cộp/ngáp/chuông lễ tân/bụng kêu/bước chân vang/bíp tìm xe/thẻ bay/lửa tí tách/chim rừng. Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng, Tú ngạc nhiên, khách chui cốp, bảng ĐẾM 12/12 ✓ ĐỦ, lễ tân/Na/Bắp hộp bánh; lều bị hàng trước che một phần, chỉ thấy chóp + cờ |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE41.mp4`: 1080×1920 dọc, H.264, 30fps, 4.920 khung, 164.000s, 125.366.418 byte
  (vẽ 540×960 @15fps khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14.00 LUFS** integrated,
  true peak −1.64 dBTP, LRA 6.7 (mục tiêu −14 LUFS đạt đúng).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản thu nhỏ 270×480:
  không khung đen, không đóng băng.
- `XE41.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE41.jpg`: 1080×1920. `XE41-seo.json`: từ seo/XE41.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe41.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py + Stage của render_xe21.py, thêm bãi trại/hành lang 3 tầng/
  cốp-lều nối/lễ tân/12 khách/chìa khóa bíp/lửa trại.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật chính quá to che cốp/lều/lửa trại → thu nhỏ + hạ vị trí toàn tập,
   lều phóng to, lửa trại nâng cao.
2. Đầu khách thò cửa trông như xác ướp (mảng sáng dài) → thêm vai áo màu theo
   từng khách, đầu to hơn.
3. Hộp bánh che mặt Bắp (cảnh 10 + thumbnail) → hạ hộp xuống ngực, tay thấp theo.
4. Chìa khóa tìm xe bị đầu Tú/Bắp che (cảnh 11, 16) → phóng to khóa, giãn vị trí.
5. Biển BUFFET SÁNG/PHÒNG ĂN SÁNG bị khói bánh che chữ → dời biển lên/ lệch bên.
6. Thumbnail 2 vòng: hàng trước che hết cốp/lều, bảng đếm tràn mép → dựng lại
   bố cục hàng sau cao (khách chui cốp trên đầu hàng trước), counter vào trong khung.
7. Render đoạn 123–164s vỡ 1 khung (PIL rounded_rectangle thẻ bay, t≈125,33s)
   → đổi thẻ bay sang rectangle, render lại đoạn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh 1/12 đoàn khách đông chồng nhau quanh xe kiểu chen chúc; lều bị đoàn che
  một phần khi đếm đủ. Biển KHÁCH SẠN TRONG CỐP bị cắt mép trên khi camera zoom.
- File MP4 120MB (crf16 upscale); muốn nhẹ hơn nén lại crf19–20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (30/12/2026) — `XE41-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Lễ tân trong cốp=Mai Anh (+vang nhẹ aecho 55ms/0,15), Khách cắm trại=Quốc Tuấn. Bảng giọng `assets/tts-thu/bang-giong.md`;
  script `cong-cu-am-vfx/thu_giong_xe31_xe36_xe41.py`, wav từng câu
  `assets/tts-thu/giong/XE41-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; chỉ cảnh 1 tăng tốc atempo ×1,134 cho vừa cửa sổ 3s, tràn 0s; 17 câu còn lại tempo=1,0
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe31_xe36_xe41.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE41.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-13.96 LUFS** integrated, true peak -1.45 dBTP,
  LRA 5.50 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps,
  AAC 48kHz stereo.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.777** (giữ dấu) / 0.8 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe31_xe36_xe41.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Một, hai, ba... mười hai người chui ra khỏi cốp xe mình kìa! | 1, 2, 3, 12 người chui ra khỏi cúp xe mình kìa. | 0.56 |
| 2 | Na | Lều của cậu nối với cốp xe. Nó rộng bằng số phòng mình đặt hụt trên đường đấy. | Leu của cậu nối với cốt xe nó dộng bằng số phòng mình đặt thuật trên đường đấy. | 0.778 |
| 4 | Lễ tân trong cốp | Chào quý khách! Phòng của đoàn ở tầng ba, thang máy bên tay trái ạ! | Chào quý khách, phòng của đoàn ở tầng ba thang máy bên tay trái ạ. | 1.0 |
| 5 | Bắp | Khách sạn trong cốp có buffet sáng không vậy? Mình đói rồi! | Tạch sạn trong cướp có bơ phét sáng không vậy? Bình đối rồi! | 0.56 |
| 7 | Khách cắm trại | Tú ơi, phòng mình ở đâu? Hành lang này dài quá, đi mãi không hết! | Tụi ơi, phòng mình ở đâu? Hành lan này dài quá, đi mãi không hết. | 0.867 |
| 14 | Lễ tân trong cốp | Quý khách ơi, trả thẻ phòng giúp em với ạ! | Quý khách ơi, trạc thẻ phòng giúp em với ạ. | 0.9 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE41-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA lại giọng trên bản mix + bản upload (31/12/2026, lệnh Tu 04:52)
- Mục giọng 30/12 ở trên đã có (Whisper trên wav rời). Lần này kiểm phần
  còn thiếu: ffprobe + loudnorm đo lại + volumedetect cả `-giong.mp4` và
  `-upload.mp4`, Whisper small (faster-whisper CPU int8, vi, beam 5) nghe
  lại 6 câu trích trực tiếp từ bản mix `-giong.mp4` đúng mốc cảnh, tràn
  cảnh theo mix-log. Đây là QA máy, **chưa có người nghe duyệt**.
- `-giong.mp4`: 1080×1920 H.264 30fps 164,000s, 125.367.048 byte, video
  ~5.915kbps, AAC 48kHz stereo ~192kbps, loudnorm **-13,96 LUFS**,
  true peak -1,45 dBTP, LRA 5,50, volumedetect mean -17,0 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- `-upload.mp4`: 720×1280 H.264 30fps 164,000s, 18.231.082 byte, video
  ~752kbps, AAC 48kHz stereo ~128kbps, loudnorm **-13,97 LUFS**,
  true peak -1,42 dBTP, LRA 5,50, volumedetect mean -17,0 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- Tràn cảnh: 0s cả 18 câu (dư tối thiểu 0,142s, chỉ cảnh 1 atempo ×1,134 như log cũ).
- Whisper bản mix 6 câu: khớp trung bình **0,808** (giữ dấu) /
  **0,817** (bỏ dấu), lang_prob 1,0 mọi câu, không câu nào bỏ dấu
  <0,5 → **không thu lại câu nào, không sửa file**.

| Cảnh | Vai | Whisper nghe (bản mix) | Khớp giữ/bỏ dấu |
|---:|---|---|---:|
| 1 | Tú | 1, 2, 3, 12 người chui ra khỏi cúp xe mình kìa | 0,800/0,720 |
| 2 | Na | Leu của cậu nối với cốt xe, nó dộng bằng số phòng mình đã thuật trên đường đấy. | 0,722/0,778 |
| 4 | Lễ tân trong cốp | Chào quý khách, phòng của đoàn ở tầm 3 thang máy bên tay trái ạ. | 0,933/0,933 |
| 5 | Bắp | Cát sạn trong cướp có bơ phét sáng không vậy? Bình đỡi rồi! | 0,560/0,640 |
| 7 | Khách cắm trại | Tụi ơi, phòng mình ở đâu? Hành lang này dài quá, đi mãi không hết | 0,933/0,933 |
| 14 | Lễ tân trong cốp | Quý khách ơi, chạy thẻ phòng giúp em với ạ. | 0,900/0,900 |
- Câu thấp nhất cảnh 5 (bỏ dấu 0,640, vẫn >0,5): từ mượn "buffet" Whisper nghe "bơ phét", đủ chữ; cảnh 1 Whisper viết số 1/2/3/12 đúng nội dung. Vang lễ tân không làm mất chữ (cảnh 4/14 khớp 0,933/0,900).
- ⚠️ Chưa người nghe: chất giọng/cảm xúc/độ rõ thật vẫn chờ Tu nghe
  duyệt; điểm giọng chưa chấm PASS người.
