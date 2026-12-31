# QA — XE14 "Đoàn phượt mất khúc cua" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/87/105/132/159s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe14
  `assets/nhac/NHAC-014…xe14.wav` loop crossfade + SFX kế thừa xe14 (SFX-053
  mở màn, SFX-054 luật cảnh 4, SFX-055 rắc rối cảnh 9, SFX-056 chốt cảnh 18)
  + sting NCH-010 máy ảnh lấy đường cong + SFX synth (máy ảnh tách tách + flash,
  hút/trả đường cong whoosh, gió đèo, pô đoàn, phanh két, gà cục tác, bánh vuông
  cộp cộp, xóa ảnh pop) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại
  audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/164s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chụp mất cong → bếp giữa đường → chụp tiếp thẳng nữa → Bắp phanh trước nồi canh → bếp/chuồng gà/giàn phơi giữa đường → bánh vuông cộp cộp → gom máy, xóa ngược trả cong → bếp về ven đường → ôm cua → chốt mì thẳng như đũa |
| Nhân vật Tú/Na/Bắp/Bác/Du khách | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Du khách mũ nan + máy ảnh, Bác tóc bạc + ria + mũ bảo hiểm đỏ, Na kính + nơ hồng, Bắp áo cam. Cảnh đông người nhân vật hơi chen |
| Gag máy ảnh lấy đường cong | 8.0/10 | Đường đèo chữ S thẳng đơ thật theo thời gian, vệt sáng cong bị hút vào ống kính/trả lại khi xóa ảnh, bếp trượt vào giữa làn rồi về ven đường, ảnh in còn cong đối lập đường thật thẳng, bánh xe vuông quay + nảy cộp cộp rồi tròn lại, bát mì sợi thẳng đứng như đũa |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đường cong/thẳng biến hình, bếp trượt, flash máy ảnh, Tú chạy ngăn, đoàn chạy thẳng/ôm cua nghiêng xe, Bắp phóng + phanh, gà nhảy, sương trôi, xóa ảnh gạch chéo, camera zoom/pan từng cảnh + máy rung cảnh 7/10, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Đèo Sương (biển ĐÈO SƯƠNG/QUÁN VEN ĐÈO), đường chữ chi + cọc tiêu + thông + sương bay, bếp/quán ven đèo + nồi canh bốc hơi, chuồng gà, giàn phơi. Đạo cụ giữa đường đôi lúc bị nhân vật tiền cảnh che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm DU KHÁCH CHỤP ẢNH, BÁC TRƯỞNG ĐOÀN), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-014 loop + tách tách/hút cong/phanh/gà/cộp cộp/xóa ảnh/pô đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "ĐOÀN PHƯỢT / MẤT KHÚC CUA! / BẾP NẰM GIỮA ĐƯỜNG?!", Tú ngạc nhiên + xe trên mũ, bếp giữa đường thẳng, Na + Du khách flash máy ảnh, badge XE14, dòng "MÁY ẢNH LẤY MẤT ĐƯỜNG CONG!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE14.mp4`: 1080×1920 dọc, H.264, 30fps, 4.920 khung, 164.000s,
  53.100.902 byte (~51 MB; vẽ 540×960 @15fps = 2.460 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,11 LUFS**
  integrated, true peak −1,30 dBTP, LRA 4,6 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE14.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE14.jpg`: 1080×1920. `XE14-seo.json`: từ seo/XE14.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe14.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm đường đèo chữ S biến hình + máy ảnh/flash + bếp/chuồng
  gà/giàn phơi + ảnh in + xe bánh vuông + bát mì thẳng.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật mép khung bị cắt (Na/Du khách) → kéo vào trong, thu cỡ cảnh đông người.
2. Biển ĐÈO SƯƠNG bị badge che + chữ tràn biển → hạ biển xuống, giảm cỡ chữ.
3. Sương blob trắng che bếp/biển bếp → giảm alpha + kích thước sương.
4. Máy ảnh lớn cảnh 4 lẫn vào bếp → dời ra nền trời, vệt cong hút vào ống kính rõ.
5. Bắp đứng cạnh xe cảnh 7, Tú trôi trên đoàn cảnh 10, bát mì cảnh 18 bị che mặt
   → đặt Bắp lên yên + phanh, đoàn bánh vuông ra hậu cảnh, bát mì nâng lên bàn cao.
6. Flash thumbnail che mặt Na/Du khách → giảm flash; chữ TÁCH/KÉT đè biển bếp → dời.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (11/12/14/17/18) nhân vật vẫn hơi chen; chuồng gà/giàn phơi cảnh 8
  và xe bánh vuông cảnh 12 bị tiền cảnh che một phần; chữ "MÌ THẲNG NHƯ ĐŨA!" cảnh 18
  hơi đè biển quán.
- File MP4 51 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE14-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (2), Du khách chụp ảnh=Quốc Tuấn (3; Nam·Bắc·tự nhiên, thử đối chứng cảnh 3 Whisper 1,000 > Phạm Tuyên 0,909 = Xuân Vĩnh 0,909; trùng preset Khách cắm trại XE41/Khách thuê xe XE10 nhưng khác tập/vai), Bác trưởng đoàn=Thiền Tâm Đức (2; đã chốt XE11, dùng lại). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe13_xe14_xe15.py` (+ đối chứng
  `thu_vai_phu_xe13_xe14_xe15.py`/`whisper_vai_phu_xe13_xe14_xe15.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE14-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cảnh 1 tempo=1.106, còn lại 17 câu tempo=1,0, tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe13_xe14_xe15.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE14.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.12 LUFS** integrated, true peak -1.39 dBTP,
  LRA 4.80 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 4.920 khung,
  164.000s, AAC 48kHz stereo, 53,097,781 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.857** (giữ dấu) / 0.910 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe13_xe14_xe15.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Đường cong bỗng thẳng đơ, ôm trọn một căn bếp kìa! | Ờ, đừng con mục thẳng đơ, ôm chọn một căn bếp kìa. | 0.583 |
| 2 | Na | Vừa có tiếng máy ảnh chụp xong là đường mất cong. | Vừa có tiếng máy ảnh chụp xong là đường mất cong. | 1.000 |
| 3 | Du khách chụp ảnh | Tôi chỉ chụp cảnh đẹp thôi, sao đường thẳng mất rồi? | Tôi chỉ chụp cảnh đẹp thôi, sao đường thẳng mất rồi? | 1.000 |
| 6 | Bác trưởng đoàn | Khúc cua nữa lại thẳng rồi, đoàn sắp không ôm cua được. | Cúc cua nữa lại thắng rồi, đoàn sắp không ơm cua được. | 0.750 |
| 7 | Bắp | Đường thẳng thì chạy nhanh hơn, có gì đâu mà lo? | Đường thẳng thì chạy nhanh hơn, có gì đâu mà lo. | 1.000 |
| 18 | Na | Tấm này giữ được: mì trong bát thẳng như đũa, không ai mất đường cong cả. | Thấm này giữ được, mì trong bắt thẳng như đuốc, không ai mất đường cong cả. | 0.812 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE14-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
