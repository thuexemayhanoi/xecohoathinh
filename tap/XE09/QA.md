# QA — XE09 "Thuê xe theo mét" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/88/106/133/160s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe09
  `assets/nhac/NHAC-009…xe09.wav` + `NHAC-059…xe09.wav` luân phiên loop
  crossfade + SFX kế thừa xe09 (SFX-033 mở màn thước dây, SFX-034 luật kích
  hoạt, SFX-035 rắc rối leo thang, SFX-036 chốt hài) + SFX synth (thước dây
  kéo xoẹt + click vạch mét, yên cót két, boing yên co giãn, còi xe BÍP hàng
  xe cảnh 10, tang quay ratchet, pô xe, máy đếm mét bíp tăng dần, ghế con
  trượt, tiền ting) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/165s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; đo xe bằng thước → bảng giá theo mét → yên co giãn → khách xuyên tỉnh yên dài qua sân/ra đường → đầu phố đuôi làng → ngồi đầu/cuối yên → yên như đoàn tàu → Bắp lăn trên yên → yên chắn phố còi xe → tang quay cuộn/nhả yên → dán nhãn kèm tang quay → khách nửa mét ngồi ghế con trượt sang quán bánh |
| Nhân vật Tú/Na/Bắp/Chủ tiệm/Khách | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Chủ tiệm tóc bạc + ria + tạp dề, Na kính + nơ hồng, Khách đi xa áo cam chỏm to, Khách kế tiếp áo xanh dương. Cảnh đông người (4/10/15) nhân vật hơi chen |
| Gag yên dài theo mét | 8.0/10 | Yên đen vạch mét + số mét trên yên, vệt sáng mét đường, số mét bay lên tăng dần (10m→500m), yên sóng nhấp nhô co giãn, tang quay cuộn yên thành vòng + tay quay + nhãn, thước dây 1,8m/0,5m, ghế con trượt nửa mét |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): yên dài ra/co giãn/cuộn vào tang quay thật theo thời gian, Tú chạy theo đầu yên có bước chân, Bắp lăn dọc yên, xe chạy vạch đường trôi, tang quay xoay + nhả yên, ghế trượt, camera zoom/pan từng cảnh + máy rung cảnh 10, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Tiệm thuê xe (biển "THUÊ THEO MÉT!", mái hiên, xe mẫu trong kính, vạch mét trên sân), đường trước tiệm cảnh 7–12, sân tiệm + quán bánh sát bên cảnh 13–18. Biển hiệu/quán bánh đôi lúc bị badge/nhân vật che một phần chữ |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm KHÁCH ĐI XA/KHÁCH KẾ TIẾP), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-009/059 loop + thước/yên/còi/tang quay/pô đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "THUÊ XE / THEO MÉT! / MUA MÉT ĐƯỜNG = MÉT YÊN?", Tú ngạc nhiên + xe trên mũ, thước dây 500m?!, yên dài vạch mét trước mặt, tang quay, Chủ tiệm, badge XE09, dòng "YÊN DÀI CHẮN CẢ PHỐ!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE09.mp4`: 1080×1920 dọc, H.264, 30fps, 4.950 khung, 165.000s,
  70.549.783 byte (~68 MB; vẽ 540×960 @15fps = 2.475 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,10 LUFS**
  integrated, true peak −1,28 dBTP, LRA 4,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE09.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE09.jpg`: 1080×1920. `XE09-seo.json`: từ seo/XE09.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe09.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm yên dài vạch mét + thước dây + tang quay + bảng giá
  theo mét + ghế con + quán bánh + số mét bay.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Yên dài bị nhân vật che ở hầu hết cảnh → đưa yên lên lớp trước, giãn nhân vật, thu cỡ.
2. Số mét bay đè mặt/biển hiệu (cảnh 1/4/5/6/8/9/14) → nâng cao, giảm số lượng.
3. Bảng giá chữ tràn khung, bị mũ Tú che → giảm cỡ chữ, nâng bảng.
4. Cảnh 4 bốn nhân vật + máy đếm mét chen nhau → giãn, thu cỡ, dời máy.
5. Cảnh 9 Bắp nằm bị cắt mép trái, bong bóng thoại tràn → rút khoảng lăn.
6. Cảnh 10 yên cắt ngang mặt hàng xe → hạ yên xuống ngang thân.
7. Nhãn "TANG QUAY" bị phụ đề/đầu nhân vật che → đưa nhãn lên thân tang quay.
8. Cảnh 15 nhãn "KÈM TANG QUAY" bị Tú che → vẽ Tú trước hàng xe.
9. Cảnh 17 thước dây đè mặt Na → nâng thước + bánh lên cao.
10. Cảnh 18 ghế con bị chân khách che → vẽ ghế lớp trước; thumbnail thước đè mặt → dời thước lên trên đầu, yên ra lớp trước.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (4/10/11/15) nhân vật vẫn hơi chen; tang quay cảnh 11 bị
  Chủ tiệm/Tú che một phần; chữ "QUÁN BÁNH" bị nhân vật che chữ đầu ở vài cảnh.
- File MP4 68 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE09-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (5 câu), Na=Ngọc Huyền (4), Bắp=Thái Sơn (1), Chủ tiệm=Thiền Tâm Đức (4; đã chốt XE07/XE08), Khách đi xa=Xuân Vĩnh (3; Nam·Bắc·tự nhiên, thử đối chứng cảnh 4 Whisper 0,900/giữ dấu, 1,000/bỏ dấu = Quốc Tuấn, chọn Xuân Vĩnh vì nghe đúng "tỉnh" và khác preset Khách thuê xe XE10, > Phạm Tuyên 0,800), Khách kế tiếp=Adam bựa (1; Nam·Bắc·tự nhiên, thử đối chứng cảnh 17 Whisper 1,000 = Đức Trí 1,000 > Quang Sơn 0,455). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe09_xe10_xe11.py` (+ đối chứng
  `thu_vai_phu_xe09_xe10_xe11.py`/`whisper_vai_phu_xe09_xe10_xe11.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE09-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe09_xe10_xe11.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE09.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.10 LUFS** integrated, true peak -1.47 dBTP,
  LRA 5.00 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 4.950 khung,
  165.000s, AAC 48kHz stereo, 70,550,224 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.874** (giữ dấu) / 0.968 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe09_xe10_xe11.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Chủ tiệm cầm thước dây đo chiếc xe kìa! | Ờ, chủ tiệm cầm thước dây đó chiếc xe kia. | 0.700 |
| 2 | Chủ tiệm | Ở đây thuê xe theo mét: mua bao nhiêu mét đường, nhận bấy nhiêu mét yên. | Ở đây thuê xe theo mét, mua bao nhiêu mét đường, nhận bấy nhiều mét yên. | 0.938 |
| 3 | Na | Đi càng xa, yên càng dài để ngồi cho thoải mái à? | Đi càng xa, yên càng dài để ngồi cho thoải mái à? | 1.000 |
| 4 | Khách đi xa | Cho tôi chuyến đi xuyên tỉnh, xa nhất có thể! | Cho tố chuyển đi xuyên tình xa nhất có thể. | 0.700 |
| 9 | Bắp | Yên dài thế này nằm ngủ dọc đường cũng được luôn. | Yên dạ thế này, nằm ngủ dọc đường cũng được luôn. | 0.909 |
| 17 | Khách kế tiếp | Cho tôi đi nửa mét thôi, sang quán bánh bên cạnh. | cho tôi đi nửa mét thôi sang quán bánh bên cạnh. | 1.000 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE09-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
