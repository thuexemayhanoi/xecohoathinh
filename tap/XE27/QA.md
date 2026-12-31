# QA — XE27 "Gửi xe qua một mùa đông" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/78/97/115/142/160s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe27-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe27
  `assets/nhac/NHAC-027…xe27.wav` loop crossfade + SFX kế thừa xe27 (SFX-105
  mở màn, SFX-106 luật 1 phút = 1 tháng cảnh 2, SFX-107 rắc rối buổi diễn cuối
  cảnh 12, SFX-108 chốt cảnh 18) + SFX synth (kim đan len, đồng hồ tick nhanh
  rồi chậm lại cảnh 10, lật lịch, tiền lẻ leng keng, ghi ta gảy dây, vỗ tay,
  đóng dấu, bước dắt xe, gió tuyết) + phụ đề đốt theo thoại kèm tên người nói
  + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu
  theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/165s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; vé 12:00 → luật 1 phút = 1 tháng (đồng hồ quay nhanh, lịch lật) → đếm 10 tháng, khăn đan gần xong + kính râm mùa hè → tiền lẻ → ghi ta mini → áp phích ban nhạc bán vé → bản đồ lưu diễn → xe lắc gương từ chối về → khán giả năn nỉ, nhạc buồn → trả tiền đóng dấu, đồng hồ chậm lại → buổi diễn cuối, khăn bay như cờ → cúi chào cất đàn → dắt ra cổng tuyết tan nắng trưa → xin thêm 1 phút = 1 tháng lưu diễn |
| Nhân vật Tú/Na/Bắp/Nhân viên | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ, không che mặt); nhân viên bãi xe mũ P + áo ghi lê cam + ria, Na kính + nơ hồng, Bắp áo cam. Cảnh đông (13/18) nhân vật vẫn hơi chen, Na đứng hàng trước nhỏ hơn |
| Gag thời gian trong bãi | 8.0/10 | Xe đan khăn hồng kim đan nhịp + cuộn len, đếm số tháng 1–10 nảy dần kèm icon 4 mùa, đồng hồ vệt sáng thời gian, lịch lật số, ghi ta mini trên yên nốt nhạc bay, áp phích/bản đồ lưu diễn, dấu ĐÃ TRẢ đóng trên quầy, khăn bay như cờ khi diễn, lịch "+1 phút" chốt |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): kim đan, tuyết rơi, kim đồng hồ quay, lịch lật, tiền lẻ nảy, xe nhún gảy đàn, khán giả xe nhún/vỗ gương, đèn pin vẫy, Na ghi hình, xe cúi chào lăn về phía Tú, dắt xe ra cổng, confetti + đèn sân khấu quét, camera zoom/pan từng cảnh + rung nhẹ cảnh 1/17, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 4 biến thể: bãi xe mùa đông (mái che, biển P, "1 PHÚT = 1 THÁNG", hàng xe đậu phủ tuyết), quầy vé/đổi tiền lẻ, sân khấu rèm đỏ dây đèn, cổng bãi tuyết trong nắng ngoài |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-027 loop + đan len/đồng hồ/lịch/tiền lẻ/ghi ta/vỗ tay đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn "GỬI XE QUA / MỘT MÙA ĐÔNG! / 1 PHÚT = 1 THÁNG?!", Tú ngạc nhiên + xe trên mũ, xe đan khăn + ghi ta, đồng hồ thời gian, vé 12:00, badge XE27, dòng "XE ĐAN KHĂN, LẬP BAN NHẠC LUÔN!". Badge XE27 che một phần biển "BÃI XE" phía sau |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE27.mp4`: 1080×1920 dọc, H.264, 30fps, 4.950 khung, 165.000s,
  58.834.348 byte (~56 MB; vẽ 540×960 @15fps = 2.475 khung duy nhất, scale
  lanczos nhân đôi, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,02 LUFS**
  integrated, true peak −0,93 dBTP, LRA 2,3 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE27.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE27.jpg`: 1080×1920. `XE27-seo.json`: từ seo/XE27.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe27.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm xe đan khăn/ghi ta,
  đồng hồ thời gian, lịch lật, nhân viên bãi xe, khán giả xe, áp phích/bản đồ
  lưu diễn, 4 bối cảnh bãi/quầy/sân khấu/cổng.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Cảnh đông người chồng đầu/che mặt (3/5/6/7/9/13/14/17/18), xe chính bị crop
   mép phải, khán giả xe chìm dưới phụ đề → thu nhỏ nhân vật, giãn khoảng,
   so le hàng trước/sau (Na hàng trước cảnh 13/18), phóng xe chính, khán giả
   xe to hơn ở hai mép.
2. Cảnh 11–12 dùng nhầm nền quầy thay sân khấu → chuyển nền sân khấu rèm đỏ.
3. Vé nhạc bay che mặt nhân viên cảnh 6, dấu ĐÃ TRẢ che mặt cảnh 10, badge
   đồng hồ bị mũ Tú che, lịch cảnh 8/17 tràn mép/che biển quầy, tiêu đề áp
   phích bị cần ghi ta cắt → bỏ vé bay, dấu + vé đặt trên mặt quầy, badge vẽ
   sau nhân vật, dời lịch vào trong khung, thu nhỏ xe trong áp phích.
4. Tiền lẻ cảnh 4 như vương miện trên đầu Tú, ghi ta trông như Tú cầm ở
   thumbnail, bóng đen dưới đồng hồ → nâng vòng tiền, đổi pose thumbnail,
   bỏ bóng đồng hồ; biển "BÃI XE"/P bị camera crop → dời vào trong.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Khán giả xe ở tiền cảnh còn nhỏ như đồ chơi; cảnh 13 Na hàng trước nhỏ,
  điện thoại ghi hình hơi khuất sau Tú; cần ghi ta trong áp phích cảnh 6 vẫn
  cắt nhẹ chữ "BAN NHẠC XE"; badge XE27 trên thumbnail che một phần biển bãi.
- Khăn len hồng buông thẳng trước yếm xe, sọc đều hơi giống thang; xe chính
  nhỏ hơn nhân vật chibi nên gag đan khăn/ghi ta đọc ở mức vừa.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE27-giong.mp4` (bản cũ `XE27.mp4` giữ nguyên, md5 không đổi) +
  `XE27-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 4.950 khung, 165s,
  58.833.017 byte; audio AAC 48kHz stereo 192kbps (ffprobe đếm khung).
  Bản upload 720×1280 H.264 ~779kbps (mục tiêu 750k) + AAC 128k,
  18.885.036 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Nhân viên bãi xe=Minh Đức (thử đối chứng cảnh 2: Whisper 1,000 > Phạm Tuyên = Quốc Tuấn 0,909).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE27.json`
  (`assets/tts-thu/giong/XE27-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe27_xe29_xe30.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 1,912–3,787s, cảnh 1 atempo ×1,095 (không cắt chữ), còn lại tempo=1,0;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe27_xe29_xe30.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,04 LUFS** integrated, true peak
  -1,46 dBTP, LRA 4,8; bản upload -14,05 LUFS, true peak
  -1,38 dBTP. volumedetect max −1,5 dB (giong) / −1,4 dB (upload),
  histogram_0db không có → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,844** (giữ dấu) / 0,866 (bỏ dấu), lang_prob 1,0
  mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe27_xe29_xe30.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Mình lấy vé lúc trưa, quay lại xe đã đan khăn kìa! | Ừ, mình lời vẽ lúc chưa, quay lại xe đã đang khăn kìa. | 0,615 / 0,692 |
| 2 | Nhân viên bãi xe | Trong bãi này, mỗi phút bên ngoài dài bằng một tháng. | Trong bãi này, mỗi phút bên ngoài dài bằng một tháng. | 1.000 / 1.000 |
| 3 | Na | Cậu gửi xe mười phút, trong bãi đã qua mười tháng. | Cậu hồi xe 10 phút trong bãi đã qua 10 tháng. | 0,727 / 0,727 |
| 5 | Bắp | Xe còn học đàn nữa kìa, có ghi ta mini treo trên yên. | Tế còn học đàn nữa kìa có guitar mini treo trên yên. | 0,800 / 0,800 |
| 12 | Nhân viên bãi xe | Buổi diễn cuối cùng của ban nhạc xe, mọi người vỗ tay nào! | buổi diễn cuối cùng của ban nhạc xe, mọi người vô tay nào. | 0,923 / 1.000 |
| 15 | Tú | Về nhà thôi xe ơi, nhà mình nhớ cậu lắm rồi. | Về nhà thôi xe ơi, nhà mình nhớ cậu lắm rồi. | 1.000 / 1.000 |
| 18 | Na | Xe xin ở lại thêm một phút để đi lưu diễn luôn rồi. | Xe sinh ở lại thêm 1 phút để đi lưu diễn luôn rồi. | 0,846 / 0,846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE27-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
