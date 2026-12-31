# QA — XE30 "Chiếc xe già đi theo cây số" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục + sửa nhỏ
cảnh 4/5/12/17), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.8/28/48/68/88/118/145.5/163.5s) mở xem, ffprobe đếm khung, loudnorm đo
lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe30-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe30
  `assets/nhac/NHAC-030…xe30.wav` loop crossfade + SFX kế thừa xe30 (SFX-117
  mở màn, SFX-118 luật cảnh 2, SFX-119 rắc rối cảnh 9, SFX-120 chốt cảnh 18)
  + SFX synth (máy xe già ho khụ khụ, máy nổ trầm, chuông leng keng, còi bip
  trầm của xe theo kịch bản, ngáy khò khò, tiếng xưởng máy, chim phố xưa,
  bước chân đoàn, rót trà, chụp hình, kéo ghế, khăn lau xe) + phụ đề đốt
  theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây
  đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/168s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe mọc ria bạc + kính lão → luật 760 km ÷ 10 = 76 tuổi → lau xe/đọc biển/kể đường đất → ngủ gật họp đoàn, nghỉ trưa, lo chuyến xa → làm hướng dẫn viên phố xưa, bến đò, quán nước xưa → khăn len, buổi kể chuyện, chốt "hồi ông bằng tuổi các cháu…" |
| Nhân vật Tú/Na/Bắp/Bác thợ máy | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam, Bác mũ xanh + tạp dề nâu + ria bạc. Cảnh đông người (12/14/18) còn chen nhẹ |
| Gag xe già | 8.0/10 | Ria mép bạc dưới đèn pha rung theo máy, kính lão trên hai gương, đồng hồ cây số nhảy số phát sáng, bảng luật 760÷10=76, khói ho ống xả, Zzz + chăn đắp yên, bong bóng ký ức sepia (đường đất/cầu tre, bến đò, quán nước xưa, nhà phố xưa), biển HƯỚNG DẪN VIÊN + cờ, khăn len quàng cổ xe, tim bay |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): ria rung, khói ho, số đồng hồ nhảy, khăn lau qua lại, bong bóng ký ức + bụi thời gian bay, Zzz, đoàn bước theo xe, biển/cờ đung đưa, máy quay phim REC, tim bay, camera zoom/pan từng cảnh + máy rung cảnh 7/11, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 biến thể: xưởng máy (kệ đồ nghề, cửa sổ nắng, hộp dụng cụ, bản đồ phố xưa), phố xưa (nhà mái ngói, đèn lồng, cây xanh), quán nước phố xưa (mái che sọc, bàn ghế nhựa, ấm trà). Biển quán đôi lúc bị bong bóng/đầu nhân vật che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-030 loop + ho khụ khụ/chuông/bip trầm/ngáy/chim phố xưa/rót trà/chụp hình đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "XE GIÀ 76 TUỔI / MỌC RIA MÉP?! / 760 km ÷ 10 = 76 TUỔI!", Tú ngạc nhiên + xe trên mũ, Na chỉ tay, xe ria bạc kính lão + biển hướng dẫn viên, đồng hồ 760 km, badge XE30, dòng "XE ĐEO KÍNH LÃO KỂ CHUYỆN PHỐ XƯA!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE30.mp4`: 1080×1920 dọc, H.264, 30fps, 5.040 khung, 168.000s,
  54.708.659 byte (~52 MB; vẽ 540×960 @15fps = 2.520 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 168s, crf 18).
- Âm thanh AAC 48kHz stereo 192kbps. Loudnorm đo pass 1 trên bản mix:
  −14,91 LUFS / TP −1,01 dBTP; chỉnh gain +0,91 dB + limiter 0,891 theo số
  đo, đo lại trên MP4 cuối: **−14,01 LUFS** integrated, true peak
  −0,97 dBTP, LRA 1,7 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen,
  không đóng băng.
- `XE30.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE30.jpg`: 1080×1920. `XE30-seo.json`: từ seo/XE30.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe30.py` (stills/segment/audio/thumb/srt/seo), kế
  thừa Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm xe già
  ria bạc/kính lão/ho/ngủ/chăn/khăn len/biển hướng dẫn viên, đồng hồ cây số,
  bảng luật tuổi xe, bong bóng ký ức sepia, bác thợ máy, biển chỉ đường,
  bản đồ phố xưa/phượt xa, ghế/điện thoại quay/sổ ghi chép/bánh + 3 bối cảnh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Kính lão to như bóng bay che gương, ria phẳng như giấy, chồng lốp đen
   trong xưởng trông như đèn giao thông sau đầu xe → thu nhỏ kính + viền đậm,
   ria dày rủ xuống, thay chồng lốp bằng hộp dụng cụ + lốp nằm ngang.
2. Cảnh 4/5/6/8/9/10/12/13/14/17 nhân vật chen che mặt nhau, xe/bác bị cắt
   mép phải, biển PHỐ XƯA khuất sau Bắp, sổ ghi chép che mặt → giãn người,
   thu nhỏ, dời xe/đạo cụ, nâng biển chỉ đường cao hơn gương xe.
3. Bong bóng chữ cảnh 18 tràn mép, biển XƯỞNG MÁY bị badge che, đèn lồng
   chồng badge → thu nhỏ chữ/mở rộng bong bóng, dời biển xưởng, hạ dây đèn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Ria bạc nhìn hơi giống nơ trắng ở khung nhỏ; cảnh đông người (12/14/18)
  nhân vật còn chen nhẹ, Na bị Tú che một phần ở cảnh 10; tạp dề bác thợ
  máy hơi vuông; biển QUÁN NƯỚC PHỐ XƯA đôi lúc bị bong bóng ký ức che.
- File MP4 52 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE30-giong.mp4` (bản cũ `XE30.mp4` giữ nguyên, md5 không đổi) +
  `XE30-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 5.040 khung, 168s,
  54.708.284 byte; audio AAC 48kHz stereo 192kbps (ffprobe đếm khung).
  Bản upload 720×1280 H.264 ~776kbps (mục tiêu 750k) + AAC 128k,
  19.164.029 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác thợ máy=Thiền Tâm Đức (thử đối chứng cảnh 4: Whisper 1,000 > Thanh Bình 0,923 > Thiện Minh 0,846).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE30.json`
  (`assets/tts-thu/giong/XE30-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe27_xe29_xe30.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2,078–4,052s, cảnh 1 atempo ×1,017 (không cắt chữ), còn lại tempo=1,0;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe27_xe29_xe30.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,10 LUFS** integrated, true peak
  -1,45 dBTP, LRA 4,2; bản upload -14,11 LUFS, true peak
  -1,40 dBTP. volumedetect max −1,5 dB (giong) / −1,4 dB (upload),
  histogram_0db không có → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,846** (giữ dấu) / 0,882 (bỏ dấu), lang_prob 1,0
  mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe27_xe29_xe30.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Xe mình mọc ria mép sau chuyến xuyên tỉnh kìa! | Ừ, sẽ mình mọc DMF sau chuyến xuyên tỉnh kìa. | 0,667 / 0,667 |
| 2 | Na | Số tuổi của xe bằng quãng đường trên đồng hồ chia cho mười. | số tuổi của xe bằng quãng đường trên đồng hồ chia cho 10, | 0,923 / 0,923 |
| 4 | Bác thợ máy | Xe này giờ như ông cụ, phải chăm sóc nhẹ nhàng thôi cháu. | Xe này giờ như ống cụ, phải chăm sóc nhẹ nhàng thôi cháu. | 0,923 / 1.000 |
| 5 | Bắp | Xe đòi kính lão để đọc biển số xe khác kìa. | để đòi kính láo để đập biển số xe khác kìa. | 0,727 / 0,818 |
| 12 | Bác thợ máy | Phố này ngày xưa là bến đò, xe nhớ rõ từng viên gạch. | Phố này ngày xưa là Bến Đò, xe nhớ rõ từng viên cạnh. | 0,923 / 0,923 |
| 15 | Tú | Xe ơi, cậu không già, cậu là kho báu của đoàn mình. | Xe ơi, cậu không già, cậu là khó báo của đoàn mình. | 0,833 / 0,917 |
| 18 | Na | Xe mở màn bằng câu quen thuộc của mọi ông cụ kể chuyện. | sẽ mở màn bằng câu quen thuộc của mọi ông cụ kể chuyện. | 0,923 / 0,923 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE30-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
