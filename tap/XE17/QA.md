# QA — XE17 "Mưa riêng cho từng xe" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa: cột mưa alpha bị
PIL vẽ đặc che chồng áo → composite trong suốt thật + vẽ chồng áo sau cột
mưa, mây mưa bị badge che → hạ cột mưa, giảm zoom camera cắt mép, giỏ rau
che mặt Bắp → hạ giỏ, lịch thuê bị che → nâng lịch, mũ bảo hiểm trưởng đoàn
vẽ chỏm đặc), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/88/117.5/144.5/162.5s) mở xem, ffprobe đếm khung, loudnorm
đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 31/12/2026, xem mục cuối file)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-017…xe17.wav` (loop crossfade, gain theo đoạn) + nền
  mưa liên tục theo cường độ từng cảnh (nhỏ ở yên xe → bão cảnh 6 → tan
  cảnh 16–18) + SFX synth (sấm nhỏ, nước chảy róc rách/tia nước, áo mưa
  sột soạt khi gom/chia, nổ máy, chim, run lạnh, cầu vồng arp, xe trên mũ
  bíp, giọt mưa cuối) + SFX kế thừa xe17 (SFX-065 mở màn áo mưa mã xe,
  SFX-066 luật mưa theo xe, SFX-067 rắc rối bão riêng, SFX-068 chốt thuê
  xe theo vụ) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại
  audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/167s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; ô mưa trên yên → áo mã trùng biển số → gom áo thành bão → chia lại mưa nhỏ → mang chồng áo tưới vườn khô → ông chủ xin thuê xe theo vụ |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ + xe vàng trên đỉnh, lá che mưa cảnh bão); Na gỡ rối gom/chia áo, Bắp đứng ké bão rửa mặt + ôm giỏ rau |
| Bác trưởng đoàn + ông chủ vườn | 7.5/10 | Trưởng đoàn mũ bảo hiểm vàng + đoàn phượt khô ráo; ông chủ nón lá, râu bạc, tạp dề, nhảy cẫng khi rau sống lại, tặng giỏ rau |
| Gag ô mưa vuông theo mã xe | 8.0/10 | Cột mưa vuông viền đứt nét + mây riêng bám đúng yên, lớn dần khi gom áo, tách thành nhiều ô nhỏ khi chia, chồng áo nhãn XE17–XE21 rõ, vườn khô nứt nẻ → xanh ngẩng lá theo mưa |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): hạt mưa rơi/tia nước thật, dắt xe ô mưa bám theo, áo bay vào cốp, đoàn xe chạy mỗi xe một ô mưa, rau xanh dần, giọt mưa cuối rơi đúng yên, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: trạm nghỉ đèo (mái che, biển TRẠM NGHỈ ĐÈO, vòi tưới), đường qua vườn rau (hàng rào, luống khô), vườn rau (nhà + mái hiên, biển VƯỜN RAU) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÁC TRƯỞNG ĐOÀN, ÔNG CHỦ VƯỜN), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-017 loop + nền mưa theo cường độ + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "MƯA RIÊNG CHO TỪNG XE?! MỘT Ô TRÊN YÊN XE", Tú ngạc + xe trên mũ, ô mưa viền đứt nét trên yên, Na cầm áo mưa nhãn XE17, cầu vồng, badge XE17, dòng "ÁO MƯA MÃ NÀO, MƯA THEO XE ĐÓ!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE17.mp4`: 1080×1920 dọc, H.264, 30fps, 5.010 khung, 167.000s,
  49,7 MB (52.058.234 byte; vẽ 540×960 @15fps = 2.505 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,05 LUFS** integrated, true peak −1,33 dBTP, LRA 2,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 3 đoạn
  540×960: không khung đen, không đóng băng.
- `XE17.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE17.jpg`: 1080×1920. `XE17-seo.json`: từ seo/XE17.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe17.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig bác trưởng
  đoàn/ông chủ vườn/đoàn phượt, ô mưa vuông trong suốt + mây riêng, áo
  mưa nhãn mã + chồng áo, cốp xe mở, luống rau khô→xanh, giỏ rau, lịch
  thuê xe mùa khô. Đoạn render + audio gốc ở `hidden_files/xe17-render/`
  (không để /tmp vì tmpfs 512MB đã đầy bởi các tập khác).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Cột mưa vẽ alpha đặc che chồng áo/mã xe → composite overlay trong suốt
   thật, chồng áo vẽ sau cột mưa.
2. Mây mưa bị badge che, zoom camera cắt nhân vật ở mép → hạ cột mưa,
   giảm zoom, kéo nhân vật vào trong.
3. Áo mưa cảnh 2 bị Na/cột mưa che nhãn, giỏ rau che mặt Bắp, lịch thuê
   bị che chữ → dời/hạ/nâng từng đạo cụ.
4. Mũ bảo hiểm trưởng đoàn thành vệt vàng ngang trán → vẽ chỏm mũ đặc.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Biển số XE17 trên xe bị chân Tú che một phần ở vài cảnh/thumbnail
  (nhãn áo mưa XE17 vẫn rõ).
- Cảnh 4/8/15 đông nhân vật, vài người bị che một phần ở mép nhóm.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE17-giong.mp4` (bản cũ `XE17.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 5.010 khung,
  167s, 52.058.447 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác trưởng đoàn=Thiền Tâm Đức (đã chốt XE11), Ông chủ vườn=Minh Triết (thử đối chứng cảnh 11: Whisper 0,857 > Thanh Bình = Thiện Minh 0,786). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE17.json`
  (`assets/tts-thu/giong/XE17-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe17_xe18_xe19.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 1,976–3,126s,
  cửa sổ cảnh nên **không câu nào phải tăng tốc** (tempo=1,0, tràn 0s) — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe17_xe18_xe19.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file cuối **-14,09 LUFS** integrated,
  true peak -1,41 dBTP, LRA 4,50.
  volumedetect max -1,4 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,772** (giữ dấu) / 0,828 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe17_xe18_xe19.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Mưa rơi đúng một ô bằng cái yên xe kìa! | Ờ, mưa rơi đúng 1 ô bằng cái yên xe kìa. | 0,818 |
| 2 | Na | Áo mưa của cậu có mã xe nào thì mưa theo xe đó. | Áo mưa của cậu có mãn xe nào thì mưa theo xe đó? | 0,923 |
| 4 | Bác trưởng đoàn | Cả đoàn khô ráo, mỗi xe Tú có mưa riêng. | Cả đoàn khô ráo mỗi xe tú có mưa dinh. | 0,900 |
| 7 | Bắp | Bão riêng của Tú mát thật, cho mình đứng ké một góc. | Ở riêng của tui mắc thật, cho mình đứng kẽ một gốc. | 0,583 |
| 11 | Ông chủ vườn | Các cháu mang mưa đi đâu thế, vườn của bác khô cả tháng rồi! | Các cháu mang mươi đi đầu thế giường của bác khu cạch tháng rồi. | 0,643 |
| 14 | Ông chủ vườn | Mưa tới rồi! Rau của bác sống lại rồi! | Mưa tới rồi, trong cuộc bác sống này rồi. | 0,667 |
| 18 | Na | Ông chủ vườn xin thuê xe theo vụ để mang mưa về vườn kìa Tú. | Ông chủ vườn xinh thuê xe theo vụ để mang mưa về vườn kia tú. | 0,867 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE17-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
