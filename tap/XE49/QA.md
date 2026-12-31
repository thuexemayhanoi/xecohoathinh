# QA — XE49 "Tour tham quan bên trong động cơ" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: biển xưởng tràn
chữ → nới hộp/thu font; nhãn "THANG MÁY BUGI"/pill "MŨ XE VÀNG = VÉ VÀO
XE"/"MỨC DẦU" bị nhân vật che → vẽ lại sau nhân vật + nới pill; flash máy
ảnh thành vòng tròn kem che thân Tú/Na → thu bán kính + giảm alpha; cảnh 5
Bắp trùng Tú lúc vòng trượt khởi động → lệch pha + dời điểm bắt đầu; cảnh
3/4/6/10/12/14/15/17 nhân vật chồng nhau che piston/bugi/ảnh/khăn → tách
khoảng cách, dời ảnh kỷ niệm lên cao; thumbnail tay Tú che mặt hướng dẫn
viên + nhãn thang máy → dời cabin phải, vẽ nhãn sau), trích 8 khung từ MP4
cuối (`QA-contact8.jpg`, t=1.6/26.5/44.5/62.5/80.5/98.5/125.5/152.5s) mở
xem, mở xem thumbnail cuối, ffprobe đếm khung, loudnorm đo lại trên file
cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-049…xe49.wav` (loop crossfade, gain theo đoạn) + nền
  động cơ trầm + dầu sôi bong bóng liên tục + SFX synth (thang máy ding,
  thu nhỏ/lớn lại whoosh-pop, piston thump, trượt dầu + té dầu, leo vạch
  tick, máy ảnh tách, lau que thăm xì xì, còi xe bíp cuối tập) + SFX kế
  thừa xe49 (SFX-193 mở màn thang máy bugi, SFX-194 luật thu nhỏ, SFX-195
  rắc rối trượt xuống đáy, SFX-196 chốt ảnh bị lau) + sting chuyển cảnh
  NCH-015 lúc lên tới mặt máy + phụ đề đốt theo thoại kèm tên người nói +
  SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu
  theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/157s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; thang máy trên bugi → thu nhỏ vào động cơ → piston/hồ dầu → Bắp trượt dầu lạc xuống đáy máy tối → đèn mũ tìm thang đo dầu, leo vạch chia → chụp ảnh kỷ niệm cạnh piston → lớn trở lại → bác thợ lau que thăm làm mất ảnh → hẹn chụp máy thật |
| Nhân vật Tú/Na/Bắp/HDV/Bác thợ | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); hướng dẫn viên đồng phục xanh ngọc/mũ/huy hiệu HDV/cờ TOUR vẫy trong cabin; bác thợ áo xanh/mũ/huy hiệu THỢ lau que thăm; Na gỡ rối chỉ thang đo, Bắp mê ăn trượt dầu + nhớ bánh mì |
| Gag tour trong động cơ | 8.0/10 | Cabin thang máy kính cửa trượt trên bugi khổng lồ có nhãn, vòng thu nhỏ quanh Tú, piston lên xuống + trục khuỷu, hồ dầu lấp lánh bong bóng, dốc dầu trượt xuống đáy tối, thang đo dầu vạch số sáng như bậc thang, ảnh kỷ niệm mờ dần trên khăn dầu đen |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bánh răng quay, piston nhấp, dầu sóng/bong bóng nổi, tia bugi xoay, cửa thang máy trượt, Tú thu nhỏ/lớn lại thật theo thời gian, Bắp trượt ngang + trượt dốc, leo thang nhấp, khăn lau qua lại, ảnh mờ dần, camera zoom từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: xưởng du lịch động cơ (biển hiệu, cửa sổ, kệ dầu/bugi/tour, lốp dự phòng), bên trong động cơ (ống dẫn, đinh tán, bánh răng, hồ dầu), đáy động cơ tối hơn nhưng vẫn đọc rõ nhân vật |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (cả Hướng dẫn viên/Bác thợ máy), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-049 loop + nền động cơ/dầu sôi + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "TOUR BÊN TRONG ĐỘNG CƠ THU NHỎ!", Tú ngạc + xe vàng trên mũ rõ, cabin thang máy bugi + hướng dẫn viên vẫy, badge XE49, dòng "THANG MÁY TRÊN BUGI?!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE49.mp4`: 1080×1920 dọc, H.264, 30fps, 4.710 khung, 157.000s,
  63.453.547 byte (~60,5 MB; vẽ 540×960 @15fps = 2.355 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,03 LUFS** integrated, true peak −1,48 dBTP, LRA 1,5
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE49.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE49.jpg`: 1080×1920. `XE49-seo.json`: từ seo/XE49.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe49.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig xưởng du lịch/
  hang động cơ/đáy máy, thang máy bugi, piston + trục khuỷu, thang đo dầu
  vạch số, hướng dẫn viên, bác thợ máy, ảnh kỷ niệm/khăn dầu.
  Đoạn render + audio gốc ở `hidden_files/xe49-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Biển "XƯỞNG DU LỊCH ĐỘNG CƠ" tràn hộp; nhãn "THANG MÁY BUGI" cảnh
   1/10/13 và thumbnail bị chân/tay nhân vật che, chữ chạm mép pill; pill
   "MŨ XE VÀNG = VÉ VÀO XE" cảnh 2 bị mũ hướng dẫn viên che; pill "MỨC
   DẦU" cảnh 8 bị Na che → nới hộp/thu font, vẽ nhãn + pill sau nhân vật.
2. Flash máy ảnh cảnh 3/11/18 thành vòng tròn kem lớn che thân nhân vật
   → thu bán kính flash, giảm alpha.
3. Cảnh 5 Bắp trùng vị trí Tú lúc vòng trượt khởi động; cảnh 3/4/6/10/12/
   14/15/17 nhân vật chồng nhau che piston, bugi, ảnh kỷ niệm, khăn lau →
   lệch pha trượt, tách khoảng cách nhân vật, dời ảnh lên cao, bỏ Na thừa
   ở cảnh 17 (kịch bản chỉ Bắp + Tú).

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Khung hình khá đông: nhãn thang máy cảnh 10 còn bị chân Tú chạm chữ T;
  hướng dẫn viên cảnh 6 đứng sau Tú, mặt lộ một phần; chữ "KỶ NIỆM ĐỘNG
  CƠ" trên ảnh cảnh 12/17 bị tay/mũ chạm nhẹ nhưng đọc được; khoảnh khắc
  flash máy ảnh vẫn có vòng sáng kem ngắn trước thân nhân vật.
- Piston ở thumbnail phần lớn khuất sau cabin thang máy, chỉ lộ bánh răng.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE49-giong.mp4` (bản cũ `XE49.mp4` giữ nguyên, md5 `3e0f2829e96ba13f462fcdd5e07c3bcd` không đổi).
  Hình copy nguyên stream (không render lại; bitrate hình khớp bản gốc), 1080×1920 H.264 30fps, 4.710 khung,
  157s, 63.452.692 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản nén upload: `XE49-upload.mp4` 720×1280 H.264 (đích 750kbps, thực đo ~724kbps) 30fps, 4.710 khung,
  157s, 16.892.943 byte; AAC 48kHz stereo 128kbps, faststart (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Hướng dẫn viên=Phạm Tuyên (thử đối chứng cảnh 2: Whisper 0,933 bỏ dấu 1,000 > Quốc Tuấn 0,933 bỏ dấu 0,933 > Xuân Vĩnh 0,867; giới tính vai không ghi trong kịch bản), Bác thợ máy=Thiền Tâm Đức (thử đối chứng cảnh 15: Whisper 0,667 bỏ dấu 0,917 > Thiện Minh 0,667 bỏ dấu 0,833 > Thanh Bình 0,500). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE49.json`
  (`assets/tts-thu/giong/XE49-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe46_xe48_xe49.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 2,356–3,689s,
  tempo=1,0 toàn bộ; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe46_xe48_xe49.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,10 LUFS** integrated,
  true peak -1,46 dBTP, LRA 4,50;
  bản upload **-14,11 LUFS**, true peak -1,43 dBTP.
  volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db=0 → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,812** (giữ dấu) / 0,852 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe46_xe48_xe49.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Hướng dẫn viên mở cửa thang máy ngay trên bugi kìa! | Ơ, hướng dẫn viên mực ở thăm máy ngay trên Buzki à? | 0,583 | 0,583 |
| 2 | Hướng dẫn viên | Đội mũ xe vàng cho phép vào bên trong chiếc xe dưới dạng thu nhỏ. | Đội mũ xe vàng cho phép vào bên trong trước xe dưới dặng thu nhỏ. | 0,867 | 0,933 |
| 3 | Na | Đoàn mình thu nhỏ vào trong động cơ, tour tham quan đặc biệt thật. | Đàn mình thu nhỏ vào trong động cơ, tua tham quan đặc biệt thật. | 0,857 | 0,857 |
| 5 | Bắp | Mình trượt trên dầu được không, nhìn trơn trượt vui quá. | Mình trượt trên giàu được không? Nhìn chẳng trượt vui quá. | 0,818 | 0,818 |
| 11 | Hướng dẫn viên | Đoàn giỏi lắm, tự tìm được lối lên bằng thang đo dầu. | đoàn giỏi lắm, tự tìm được lối lên bằng thang đo dầu. | 1,000 | 1,000 |
| 15 | Bác thợ máy | Que thăm dầu bẩn quá, bác lau sạch cho xe nhé cháu. | quay thăm dầu bẩn quá, bắt lâu sạch cho xe nhé cháu. | 0,750 | 0,833 |
| 18 | Na | Ra ngoài mới biết bác thợ lau que thăm dầu đã lau sạch ảnh kỷ niệm. | ra ngoài mới biết bác thự lau quê thăm dầu đã lau sạch anh kỷ niệm. | 0,812 | 0,938 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE49-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA xác minh độc lập bản giọng (31/12/2026)
- Không thu/mux/nén lại: file đạt nên giữ nguyên. ffprobe đo lại:
  `XE49-giong.mp4` 1080×1920 H.264 30fps, 4.710 khung, 157,000s
  (khớp `kich-ban/XE49.json` duration_sec=157), AAC 48kHz stereo ~192kbps;
  `XE49-upload.mp4` 720×1280 H.264 30fps, 4.710 khung, 157,000s,
  AAC 48kHz stereo ~128kbps, faststart (moov trước mdat, kiểm byte offset).
- Loudnorm đo lại: giong **-14,100 LUFS**, true peak -1,460 dBTP,
  LRA 4,500; upload **-14,110 LUFS**, true peak -1,430 dBTP.
  Volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db không xuất hiện
  (=0 mẫu ở 0dB) → không clipping.
- Tràn cảnh: tính lại từ 54 wav (18/tập) + log `mix-log.json` (trim im lặng
  ngưỡng 0,01, pad 0,03s; đặt start+0,15s; thoại đặt 2,356–3,689s, tempo ×1,0 toàn bộ)
  → tràn cảnh tối đa **0,000s**.
- Whisper small (faster-whisper CPU int8, vi) nghe lại 7 câu trích trực tiếp từ
  `XE49-giong.mp4` đúng mốc cảnh start–end (khác lần trước nghe wav rời),
  lang_prob 1,0 mọi câu; khớp trung bình **0,766** giữ dấu /
  **0,832** bỏ dấu (≥0,75):

| Cảnh (mốc) | Vai | Kịch bản | Whisper nghe bản mix | Khớp giữ dấu | Khớp bỏ dấu |
|---|---|---|---|---:|---:|
| 1 (0–3s) | Tú | Ơ? Hướng dẫn viên mở cửa thang máy ngay trên bugi kìa! | Ơ, cường dẫn viên mực của thăm máy ngay trên boost kìa | 0,583 | 0,667 |
| 2 (3–13s) | Hướng dẫn viên | Đội mũ xe vàng cho phép vào bên trong chiếc xe dưới dạng thu nhỏ. | Đội mũ xe vàng cho phép vào bình trong chiếc xe dưới dạng thù nhỏ | 0,867 | 0,933 |
| 3 (13–22s) | Na | Đoàn mình thu nhỏ vào trong động cơ, tour tham quan đặc biệt thật. | Đang mình thu nhỏ vào trong động cơ, tui tham quan đặc biệt thật. | 0,857 | 0,857 |
| 5 (31–40s) | Bắp | Mình trượt trên dầu được không, nhìn trơn trượt vui quá. | Bình trượt trên dầu được không? Dành chán trượt cuối quá. | 0,636 | 0,636 |
| 11 (85–94s) | Hướng dẫn viên | Đoàn giỏi lắm, tự tìm được lối lên bằng thang đo dầu. | Đoàn giỏi lắm, tự tìm được lối lên bằng thang đo dầu. | 1,000 | 1,000 |
| 15 (121–130s) | Bác thợ máy | Que thăm dầu bẩn quá, bác lau sạch cho xe nhé cháu. | Quê thăm dầu bận quá, bắt lâu sạch cho xe nhé cháu. | 0,667 | 0,917 |
| 18 (148–157s) | Na | Ra ngoài mới biết bác thợ lau que thăm dầu đã lau sạch ảnh kỷ niệm. | ra ngoài mới biết bác thợ lao quê thăm dầu đã lao sạch tành kỷ niệm. | 0,750 | 0,812 |

- Kết luận máy: ĐẠT (LUFS quanh −14, không clipping, Whisper bỏ dấu TB ≥0,75),
  không sửa file. ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — chưa khóa giọng, chưa đăng.
