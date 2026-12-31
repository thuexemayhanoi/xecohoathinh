# QA — XE45 "Đốt lửa bằng biển số" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích
8 khung từ MP4 cuối (`QA-contact8.jpg`, t=1.8/28/58/78/97.5/115.5/133.5/
160.5s) mở xem, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.
Scratch ở `hidden_files/xe45-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe45
  `assets/nhac/NHAC-045…xe45.wav` loop crossfade + SFX kế thừa xe45 (SFX-177
  mở màn, SFX-178 luật cảnh 2, SFX-179 rắc rối cảnh 14, SFX-180 chốt cảnh 18)
  + SFX synth (số nóng xèo xèo, nồi súp sôi ùng ục, tiếng số sáng lên, đồng hồ
  đếm phút, muôi/bát clink, húp súp, dế mèn, gió cỏ, chuông điện thoại, vỗ tay
  reo, số nguội dần) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux
  lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/165s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; số 8 đỏ rực hâm súp → luật đọc số nào nóng từng ấy phút → biển Tú toàn 0/1 nhiệt ít, nồi súp lớn nguội → Bắp số 9 → xếp xe đọc số 1 nối tiếp thành lò lửa dài, hát đồng ca → chủ quán tưởng sân khấu → Bắp đọc số điện thoại cả đồi sáng rực → dừng đọc, đơn tới, ăn tối dưới sao |
| Nhân vật Tú/Na/Bắp/Chủ quán | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam, Chủ quán khăn trắng + tạp dề kem + thực đơn. Cảnh đông (8–11/16/18) còn chen nhẹ |
| Gag biển số nhiệt | 8.0/10 | Biển số lớn số được đọc đỏ rực như than + hào quang + sóng nhiệt + tia lửa, đồng hồ đếm 8/1/9 phút kim quay, nồi súp sôi bong bóng theo mức nhiệt, kính lúp soi số 1, hàng 3 xe biển 1 sáng lần lượt kèm bong bóng "1!", thực đơn số điện thoại sáng từng số, cả đồi hào quang + tia sáng + số bay như sân khấu, điện thoại "ĐƠN TỚI!" |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): sóng nhiệt uốn lượn, súp sôi/hơi nước, kim đồng hồ quay, biển xe sáng lần lượt theo nhịp, số bay, đom đóm, chủ quán chạy lên đồi, camera zoom/pan từng cảnh + máy rung cảnh 14/15, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ; bánh xe trên mũ/xe đậu cố định góc (xe đang đậu cắm trại) để cache sprite |
| Bối cảnh | 7.5/10 | 3 biến thể: đồi cỏ hoàng hôn (mặt trời lặn, mây hồng, thông), bãi trại chạng vạng (lều, dây đèn, trăng sao), chân đồi đêm (quán ăn mái sọc, trăng, đom đóm). Thân xe tay ga đôi lúc bị nồi súp tiền cảnh che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-045 loop + xèo xèo/sôi súp/số sáng/đếm phút/húp súp/dế mèn/chuông điện thoại đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "ĐỐT LỬA / BẰNG BIỂN SỐ?! / ĐỌC SỐ NÀO • NÓNG TỪNG ẤY PHÚT", Tú ngạc nhiên + xe trên mũ, biển 29-A8 số 8 đỏ rực, nồi súp sôi, badge XE45, dòng "SỐ 8 ĐỎ RỰC NHƯ THAN!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE45.mp4`: 1080×1920 dọc, H.264, 30fps, 4.950 khung, 165.000s,
  59.889.922 byte (~57 MB; vẽ 540×960 @15fps = 2.475 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 165s, crf 18).
- Âm thanh AAC 48kHz stereo 192kbps. Loudnorm đo pass 1 trên bản mix:
  −18,25 LUFS / TP −1,02 dBTP; chỉnh gain +4,36 dB + limiter 0,79
  (level=false) theo số đo, đo lại trên MP4 cuối: **−14,04 LUFS**
  integrated, true peak −0,75 dBTP, LRA 2,9 (mục tiêu −14 LUFS đạt).
  Bản mux đầu TP +0,25 dBTP đã phát hiện khi đo lại và mux lại audio
  (limiter chặt hơn), hình copy nguyên.
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen,
  không đóng băng.
- `XE45.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE45.jpg`: 1080×1920. `XE45-seo.json`: từ seo/XE45.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe45.py` (stills/segment/audio/thumb/srt/seo), kế
  thừa Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm biển số nhiệt,
  nồi súp sôi, đồng hồ đếm phút, hàng xe nối nhiệt, thực đơn số điện thoại,
  chủ quán ăn, hào quang sân khấu + 3 bối cảnh đồi cỏ. Cache font + lượng tử
  squash/bánh xe cố định + camera bicubic nội bộ để render khả thi (scale
  cuối vẫn lanczos).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Hào quang nhiệt vẽ alpha lên ảnh RGBA thành mảng cam đặc che nửa khung,
   hơi nước trắng đặc như trứng, hàng 3 xe bị nhân vật/nồi che gần hết,
   thực đơn tràn chữ (ĐẶT MÓN đè GÀ NƯỚNG, số điện thoại tràn đáy), Bắp cảnh
   13 khuất sau quán, menu/điện thoại cảnh 17 bị cắt mép → hào quang/hơi nước
   vẽ overlay blend thật, hàng xe nâng cao, thực đơn cao hơn + chữ tự co theo
   bề rộng, giãn nhân vật/đạo cụ từng cảnh, đồng hồ đếm phút dời vào khung.
2. Nhãn "LÒ LỬA BIỂN SỐ"/"TOÀN 0 VÀ 1" bị mũ/đầu che, sóng nhiệt trên thực
   đơn nguệch ngoạc đè dòng món, chữ "NGUỘI DẦN…" bị tay che → bỏ nhãn thừa,
   sóng nhiệt thực đơn ngắn lại, dời chữ.
3. Loudness bản mux đầu −14,11 LUFS nhưng TP +0,25 dBTP → mux lại audio
   limiter 0,79, đo lại −14,04 LUFS / TP −0,75.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ). Bánh xe trên mũ/xe đậu không quay (xe đậu).
- Thân xe tay ga đôi lúc bị nồi súp tiền cảnh che một phần; chữ "9 PHÚT"
  trên đồng hồ bị cây che một phần ở vài khung; sóng nhiệt trên thực đơn
  cảnh 14/15 còn hơi nguệch ngoạc; tia sáng sân khấu hội tụ về phía nồi súp
  hơi gắt; cảnh đông người nhân vật còn chen nhẹ.
- Kịch bản gốc: cảnh 1 biển xe Tú có số 8 nhưng cảnh 5 biển Tú toàn 0 và 1 —
  dựng đúng nguyên văn JSON cả hai, không tự sửa kịch bản.
- File MP4 57 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, tiếp nối sau restart/OOM; thay mục HOLD ở trên)
- Kiểm wav trước khi thu: `assets/tts-thu/giong/XE45-NN.wav` có 0/18 file
  (worker trước lỗi restart drain/OOM trước khi thu) nên thu mới đủ 18 câu;
  6 wav thử vai phụ có sẵn được dùng lại để chốt preset (không thu lại).
  Chạy tuần tự nhẹ CPU (nice/taskset 2 core), không chạm tập khác.
- File mới: `XE45-giong.mp4` (bản cũ `XE45.mp4` giữ nguyên, md5 không đổi) +
  `XE45-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 4,950 khung, 165s,
  59,890,414 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
  Bản upload 720×1280 H.264 ~747kbps (mục tiêu 750k) + AAC 128k,
  18,234,970 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chủ quán ăn=Phạm Tuyên (thử đối chứng cảnh 11: Whisper 0,786/1,000 > Minh Triết 0,786/0,857 > Thanh Bình 0,643/0,714).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE45.json`
  (`assets/tts-thu/giong/XE45-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe43_xe44_xe45.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2.415–3.748s, cảnh 1 atempo ×1,035 (không cắt chữ), còn lại tempo=1,0;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log-xe43-xe45.json`,
  script `cong-cu-am-vfx/mux_giong_xe43_xe44_xe45.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,10 LUFS** integrated, true peak
  -1,47 dBTP, LRA 4,4; bản upload -14,11 LUFS, true peak
  -1,40 dBTP. volumedetect max -1,5 dB (giong) / -1,4 dB (upload),
  không histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.846** (giữ dấu) / 0.893 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa-xe43-xe45.json`
  (script `cong-cu-am-vfx/whisper_qa_xe43_xe44_xe45.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Số 8 trên biển xe đỏ rực như than kìa! | Ờ, số 8 trên biển xe đỏ rực như thàn kìa, | 0,818 / 1,000 |
| 2 | Na | Đọc số nào thì số đó tỏa nhiệt suốt từng ấy phút, | Đọc số nào thì số đó tỏa nhiệt suốt từng ấy phút, | 1,000 / 1,000 |
| 4 | Bắp | Súp sôi rồi, nhưng tám phút nữa hết nhiệt, ăn nhanh thôi, | Lúc sợ rồi, nhưng 8 phút nữa hết nhiệt ăn nhanh thôi, | 0,750 / 0,750 |
| 7 | Bắp | Xe mình biển số có số 9, đọc số 9 nóng chín phút luôn, | Tè mình biện số có số 9, đọc số 9 năm 9 phút luôn, | 0,714 / 0,786 |
| 11 | Chủ quán ăn | Đồi cỏ sáng rực thế kia, quán bác tưởng có sân khấu ca nhạc, | đổi cỏ sáng giúp thế kia, quán bắt tưởng có sân khấu ca nhạc, | 0,786 / 0,857 |
| 15 | Chủ quán ăn | Đọc số điện thoại mà cả đồi sáng như sân khấu luôn rồi, | lọc số điện thoại mà cả đồi sáng như sân khấu luôn rồi, | 0,923 / 0,923 |
| 18 | Bắp | Đặt được đồ ăn rồi, cả đồi sáng như sân khấu là quà tặng kèm, | Tạch được đồ ăn rồi, cả đồi sáng như sân khấu là quà tặng kèm, | 0,933 / 0,933 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE45-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
