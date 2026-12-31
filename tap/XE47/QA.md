# QA — XE47 "Hộ chiếu cho bánh trước" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/25/54/82/101/120/139/158s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-047…xe47.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (phanh két/còi, đóng dấu cộp, giấy hộ chiếu sột soạt, kính lúp lách cách,
  nhạc buồn không trùng, túi bánh, ting nảy ý tưởng, bánh lăn qua mực lép nhép,
  kéo cắt/dán giấy, thanh chắn nâng, ga xe xuất ngoại, nhạc khựng + bíp nhỏ im
  thin thít, nhạc suy nghĩ, nhai bánh, còi bíp xe trên mũ) + SFX/NCH kế thừa
  xe47 (SFX-185 mở màn, SFX-186 luật mỗi bánh một hộ chiếu, SFX-187 rắc rối
  ảnh không trùng, SFX-188 chốt hài xe trên mũ, NCH-029 sting/kết tập) + phụ đề
  đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây
  đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/160s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; bánh trước qua vạch/bánh sau bị giữ → hộ chiếu từng bánh → ảnh lốp cũ không trùng lốp mới → lăn mực in vân lốp chụp lại → đóng dấu qua biên → cán bộ chỉ xe trên mũ → hộp bánh đóng dấu đã kiểm tra |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); Na gỡ rối cắt/dán ảnh vân lốp, Bắp mê ăn chia bánh qua vạch + hộp bánh. Đoàn xe cảnh 13/18 nhân vật chồng nhau hơi chật |
| Cán bộ cửa khẩu tí hon | 8.0/10 | Bé hơn hẳn Tú, đứng trên bục, đồng phục navy + mũ kepi sao vàng, cầu vai, cà vạt đỏ, kính đẩy lên xuống, lắc đầu/gật gù/ăn bánh đóng dấu; chỉ tay lên mũ Tú cảnh 14 rõ gag |
| Gag vân lốp + hộ chiếu | 8.0/10 | Bánh xe có mặt (ngạc/lo/xấu hổ/tít), rãnh lốp mới sâu chữ V đối chiếu ảnh lốp cũ bóng loáng, hộ chiếu mở ảnh vân lốp + dấu đỏ ĐÃ QUA/TRÙNG KHỚP, khay mực gợn sóng, vệt in vân lốp hiện dần trên giấy, thanh chắn nâng bánh sau đoàn tụ |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): xe chổng chênh rung, bánh sau rung muốn lăn, kính lúp lia soi lốp, lăn bánh qua mực để lại vệt in, kéo cắt chạy dọc giấy, đóng dấu nảy, thanh chắn nâng, đoàn xe cuộn nền + cờ vẫy, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Cổng "CỬA KHẨU TÍ HON", bốt KIỂM TRA/HỘ CHIẾU, nhà/cây tí hon, hai bên vạch khác màu đất/đường, vạch biên phát sáng, cờ hai bên. Biển cổng + badge đôi lúc sát nhau |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CÁN BỘ CỬA KHẨU), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-047 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "HỘ CHIẾU BÁNH TRƯỚC / BÁNH SAU KẸT?!", Tú ngạc + xe trên mũ, hộ chiếu ảnh vân lốp dấu ĐÃ QUA, cán bộ tí hon trên bục, thanh chắn giữ bánh sau, badge XE47, dòng "ẢNH PHẢI TRÙNG TỪNG RÃNH LỐP!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE47.mp4`: 1080×1920 dọc, H.264, 30fps, 4.800 khung, 160.000s, 57,0 MB
  (vẽ 540×960 @15fps = 2.400 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,01 LUFS**
  integrated, true peak −1,50 dBTP, LRA 3,6 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE47.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE47.jpg`: 1080×1920. `XE47-seo.json`: từ seo/XE47.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe47.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm nhân vật Cán bộ cửa khẩu tí hon + bánh xe nhân vật +
  hộ chiếu/ảnh vân lốp/khay mực/vệt in/con dấu/thanh chắn/vạch biên.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Badge tiêu đề đè biển cổng + nhãn BÊN NÀY/BÊN KIA đè badge → thu nhỏ biển
   cổng, badge nâng lên y=414, bỏ nhãn hai bên (badge đã nói rõ).
2. Nhân vật/xe tràn hai mép khung cảnh 1/3/8/13/18 → kéo vào trong, thu xe
   500→462, đoàn xe spread nhỏ lại, Tú cảnh 14/17 hạ 528/500→472/462.
3. Dấu đỏ hộ chiếu/hộp bánh thành khối đỏ đặc (alpha không blend) → nền hồng
   nhạt đặc, chữ dấu đọc rõ; vạch biên bớt dày.
4. Rãnh lốp trông như răng bánh răng → rãnh chữ V mảnh/sâu vừa, phân biệt rõ
   lốp mới sâu hoắm với ảnh lốp cũ mòn bóng loáng.
5. Hộ chiếu to che mặt Na/Tú/cán bộ cảnh 2/4/11/12 → thu nhỏ + dịch vị trí.
6. Thumbnail lấy khung cảnh 1 bị camera cắt mặt Tú/badge → dựng khung
   thumbnail riêng rộng hơn, badge vẽ sau cán bộ.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Nhãn "BÁNH TRƯỚC ✓ QUA" cảnh 1/3 bị cán bộ che một phần chữ; dấu TRÙNG KHỚP
  cảnh 12 sát thanh chắn; giấy in vân lốp cảnh 10 che chân Na một đoạn.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE47-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (4), Bắp=Thái Sơn (2), Cán bộ cửa khẩu=Minh Đức (6;
  Nam·Bắc·tin tức, thử đối chứng cảnh 2/12 Whisper bỏ dấu 0,900 = Thanh Bình 0,900
  > Minh Triết 0,843, chọn phong cách tin tức cho vai cán bộ). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe47.py`, wav từng câu
  `assets/tts-thu/giong/XE47-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn 0s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe47.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE47.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.09 LUFS** integrated, true peak -1.46 dBTP,
  LRA 5.30 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps, 160,000s,
  AAC 48kHz stereo, 59.728.274 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.921** (giữ dấu) / 0.943 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe47.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Bánh trước qua biên giới rồi, bánh sau bị giữ lại là sao?! | Bánh trước có biên giới rồi, bánh xong bị giữ lại là sao? | 0.846 |
| 2 | Cán bộ cửa khẩu | Mỗi bánh phải có hộ chiếu riêng. Ảnh chân dung phải trùng từng rãnh lốp. | Mỗi bánh phải có hộ chiếu riêng, ảnh chân dung phải trung từng dãnh lốp. | 0.867 |
| 4 | Na | Luật ở đây rõ ràng lắm: bánh nào cũng phải có ảnh trùng vân lốp mới được qua. | Luật ở đây rõ ràng lắm, bánh nào cũng phải có ảnh trùng vân lúc mới được qua. | 0.944 |
| 8 | Bắp | Thay lốp mới mà quên chụp ảnh mới, giờ kẹt ở biên giới luôn rồi! | 2 lớp mới mà quên chụp ảnh mới, giờ kẹt ở biên giới luôn rồi. | 0.867 |
| 12 | Cán bộ cửa khẩu | Trùng khớp hoàn toàn. Bánh sau được phép qua biên giới. | trùng khớp hoàn toàn. Bánh sau được phép qua biên giới. | 1.0 |
| 18 | Na | Thôi, về nhà làm hộ chiếu cho cả mũ lẫn xe, lần sau qua cửa khẩu cho đủ bộ. | Thôi, về nhà làm hộ chiếu cho cả mũ lẫn xe lần sau qua cửa khẩu cho đủ bộ. | 1.0 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/nghiêm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE47-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA lại giọng trên bản mix + bản upload (31/12/2026, lệnh Tu 04:52)
- Mục giọng 30/12 ở trên đã có (Whisper trên wav rời). Lần này kiểm phần
  còn thiếu: ffprobe + loudnorm đo lại + volumedetect cả `-giong.mp4` và
  `-upload.mp4`, Whisper small (faster-whisper CPU int8, vi, beam 5) nghe
  lại 6 câu trích trực tiếp từ bản mix `-giong.mp4` đúng mốc cảnh, tràn
  cảnh theo mix-log. Đây là QA máy, **chưa có người nghe duyệt**.
- `-giong.mp4`: 1080×1920 H.264 30fps 160,000s, 59.728.274 byte, video
  ~2.786kbps, AAC 48kHz stereo ~192kbps, loudnorm **-14,09 LUFS**,
  true peak -1,46 dBTP, LRA 5,30, volumedetect mean -16,6 /
  max -1,5 dB, histogram_0db=0 (không clipping).
- `-upload.mp4`: 720×1280 H.264 30fps 160,000s, 17.667.928 byte, video
  ~747kbps, AAC 48kHz stereo ~128kbps, loudnorm **-14,10 LUFS**,
  true peak -1,41 dBTP, LRA 5,30, volumedetect mean -16,6 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- Tràn cảnh: 0s cả 18 câu (dư tối thiểu 0,168s, tempo 1,0 cả 18 câu).
- Whisper bản mix 6 câu: khớp trung bình **0,845** (giữ dấu) /
  **0,871** (bỏ dấu), lang_prob 1,0 mọi câu, không câu nào bỏ dấu
  <0,5 → **không thu lại câu nào, không sửa file**.

| Cảnh | Vai | Whisper nghe (bản mix) | Khớp giữ/bỏ dấu |
|---:|---|---|---:|
| 1 | Tú | Bánh chưa có biên giới rồi, bánh sao bị sứ lại là sao? | 0,692/0,692 |
| 2 | Cán bộ cửa khẩu | Mỗi bánh phải có hộ chiếu riêng, ảnh chân dung phải chung từng dãnh lốt. | 0,800/0,800 |
| 4 | Na | Luật ở đây rõ ràng lắm, bánh nào cũng phải có ảnh trùng vân lúc mới được qua. | 0,944/0,944 |
| 8 | Bắp | 2 lớp mới mà quên chụp ảnh mới giờ kẹt ở biên giới luôn rồi | 0,867/0,933 |
| 12 | Cán bộ cửa khẩu | Chúng khớp hoàn toàn. Bánh sâu được phép qua biên giới. | 0,818/0,909 |
| 18 | Na | Thôi, về nhà làm hộ chiếu cho cả mũ lẫn xe lần sau qua cửa khẩu cho đủ mộ. | 0,947/0,947 |
- Câu thấp nhất cảnh 1 (0,692, cửa sổ 3s mở đầu có nhạc/SFX; wav rời 30/12 khớp 0,846): đủ chữ, không <0,5 nên không thu lại.
- ⚠️ Chưa người nghe: chất giọng/cảm xúc/độ rõ thật vẫn chờ Tu nghe
  duyệt; điểm giọng chưa chấm PASS người.
