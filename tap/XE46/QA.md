# QA — XE46 "Khách sạn gấp vừa cốp xe" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: cảnh 8/12/14/
16/18 chồng đầu, nhân vật chính bị che → giãn người, đổi thứ tự vẽ Tú
lên lớp trước cảnh 16, dời chủ nhà trọ cảnh 18; túi lưu niệm cảnh 5
khuất sau Bắp → vẽ lớp trước; hóa đơn cảnh 3/9 cắt mép → dời vào trong;
Tú cảnh 6 đứng trống cạnh tháp → thêm khung cửa sổ để đọc là chui cửa
sổ; biển CÀ PHÊ/CHỢ MINI cảnh 7 bị Tú che → thu Tú, dời hai quán ra
biên; nam châm Trái Đất cảnh 16 sau đầu đoàn → nâng lên trên đầu;
thumbnail chật, Bắp cắt mép, biển KHÁCH SẠN bị che → thu người, dời
khách sạn), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.8/28/48/68/88/118/148/167.5s) mở xem, mở xem thumbnail cuối,
ffprobe, loudnorm đo lại trên file cuối, blackdetect + freezedetect
toàn bộ bản 540×960. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-046…sanh-khach-san-luu-niem-xe46.wav` (loop
  crossfade, gain theo đoạn) + SFX synth (khách sạn/tháp bật ra rầm,
  gói khăn, tháp kêu cót két, máy ảnh chụp, co lại chui vào khăn/túi,
  quét sân, khóa cốp, vỗ cốp leng keng, bước chân dắt xe/bỏ chạy, nam
  châm Trái Đất rung) + SFX kế thừa xe46 (SFX-181 mở màn nam châm,
  SFX-182 luật kích hoạt, SFX-183 rắc rối leo thang, SFX-184 chốt hài)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux
  lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/172s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; khăn → khách sạn mini + lễ tân tí hon → tháp chen cửa, chui cửa sổ → cà phê + chợ mini thành thành phố trong cốp → gói lại theo hóa đơn → khóa cốp → nam châm Trái Đất, cả đoàn bỏ chạy |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, không che mặt); Na cầm hóa đơn gỡ rối, Bắp mở túi/gói tháp/vỗ cốp |
| Chủ nhà trọ + khách | 7.5/10 | Chủ nhà trọ tóc bạc ria, chỉ chỗ phơi đồ, quét sân, tặng nam châm; khách nhà trọ chụp ảnh khu du lịch thu nhỏ cảnh 8 |
| Gag lưu niệm/thu nhỏ | 8.0/10 | Khách sạn bật ra có biển + cờ + lễ tân vẫy tay, tháp ngắm cảnh cabin kính thang máy chạy, quán cà phê/chợ mini, co lại chui vào khăn/túi, nam châm Trái Đất phát sáng |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bật ra phóng to, co lại xoay sao, quần áo phơi bay, thang máy tháp chạy, quét sân, dắt xe ra cổng, bỏ chạy, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Sân nhà trọ (mặt tiền, biển NHÀ TRỌ, cửa phòng, cây), phòng nhà trọ (cửa sổ, tranh, đồng hồ), cổng nhà trọ; ban ngày tươi sáng |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỦ NHÀ TRỌ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-046 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "KHÁCH SẠN GẤP VỪA CỐP XE?!", Tú ngạc + xe trên mũ rõ, khách sạn mini biển đỏ, khăn thêu, nam châm Trái Đất, Bắp, badge XE46, dòng "RÚT KHĂN LÀ CẢ KHÁCH SẠN BẬT RA!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE46.mp4`: 1080×1920 dọc, H.264, 30fps, 5.160 khung, 172.000s,
  38.253.574 byte (~37 MB; vẽ 540×960 @15fps = 2.580 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,02 LUFS** integrated, true peak −1,57 dBTP, LRA 1,7
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên toàn bộ bản
  540×960 (2.580 khung đoạn ghép): không khung đen, không đóng băng.
- `XE46.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE46.jpg`: 1080×1920. `XE46-seo.json`: từ seo/XE46.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe46.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig chủ nhà
  trọ/khách/lễ tân tí hon, khách sạn mini, tháp ngắm cảnh, quán cà phê/
  chợ mini, khăn lưu niệm thêu, hóa đơn, túi lưu niệm, cốp xe khóa,
  nam châm Trái Đất. Đoạn render + audio gốc ở
  `hidden_files/xe46-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Cảnh 8/12/14/16/18 nhân vật chồng đầu, Tú cảnh 16 chỉ thấy mũ sau
   Na/Bắp, chủ nhà trọ cảnh 18 bị đoàn chạy che → giãn người, thu nhỏ,
   đổi thứ tự vẽ.
2. Túi lưu niệm cảnh 5 khuất sau Bắp; hóa đơn cảnh 3/9 cắt mép khung;
   biển CÀ PHÊ/CHỢ MINI cảnh 7 bị Tú che → vẽ lại lớp trước/dời vị trí.
3. Tú cảnh 6 đứng cạnh tháp không đọc được là chui cửa sổ → thêm khung
   + bệ cửa sổ lớp trước, dấu X chặn hai cửa phòng.
4. Nam châm Trái Đất cảnh 16 nằm sau đầu đoàn; thumbnail Bắp cắt mép,
   biển KHÁCH SẠN bị che → nâng nam châm, thu người trong thumbnail.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 8 đoàn khách đứng thành hàng, thành phố mini phía sau bị che
  một phần thân dưới; cảnh 16 Bắp bị Tú che một phần; cảnh 14 Na bị
  kẹp giữa chủ nhà trọ và Tú lúc dắt xe.
- Biển KHÁCH SẠN một số cảnh bị đầu nhân vật che chữ cuối; khăn lưu
  niệm cảnh 2/9 nhìn giống tranh thêu hơn khăn thật.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE46-giong.mp4` (bản cũ `XE46.mp4` giữ nguyên, md5 `87e698960384263c9e02284dfd5e266e` không đổi).
  Hình copy nguyên stream (không render lại; bitrate hình khớp bản gốc), 1080×1920 H.264 30fps, 5.160 khung,
  172s, 38.253.269 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản nén upload: `XE46-upload.mp4` 720×1280 H.264 (đích 750kbps, thực đo ~787kbps) 30fps, 5.160 khung,
  172s, 19.859.277 byte; AAC 48kHz stereo 128kbps, faststart (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chủ nhà trọ=Thanh Bình (thử đối chứng cảnh 4: Whisper 0,929 bỏ dấu 1,000 = Thiền Tâm Đức/Thiện Minh 0,929 bỏ dấu 0,929). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE46.json`
  (`assets/tts-thu/giong/XE46-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe46_xe48_xe49.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 1,990–3,421s,
  cảnh 1 atempo ×1,034 (không cắt chữ), còn lại tempo=1,0; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe46_xe48_xe49.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,07 LUFS** integrated,
  true peak -1,46 dBTP, LRA 3,90;
  bản upload **-14,07 LUFS**, true peak -1,43 dBTP.
  volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db=0 → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,905** (giữ dấu) / 0,926 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe46_xe48_xe49.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Mình rút khăn, cả khách sạn bật ra giữa sân kìa! | Ờ, mình rút khăn, cả khách sạn bật ra giữa sân kìa. | 0,917 | 1,000 |
| 2 | Na | Đồ lưu niệm thu nhỏ mang theo cả nơi bán nó. | Đối lưu niệm thu nhỏ mang theo cả nơi bán nó. | 0,909 | 0,909 |
| 4 | Chủ nhà trọ | Sân nhà bác chật rồi, khách sạn của cháu chiếm hết chỗ phơi đồ. | Sân nhà mắc chật rồi, khách sạn của cháu chiếm hết chỗ phơi đồ. | 0,929 | 0,929 |
| 5 | Bắp | Mình mở túi lưu niệm của mình xem có gì bật ra không. | Đừng mở túi lưu niệm của mình, xem có gì bật ra không? | 0,923 | 0,923 |
| 8 | Chủ nhà trọ | Sân nhà bác thành khu du lịch thu nhỏ rồi các cháu ơi. | Sân nhà Bác thành khu du lịch thu nhỏ, rồi các cháu ơi! | 1,000 | 1,000 |
| 13 | Na | Đồ lưu niệm cất trong cốp, đừng rút ra ở sân nhà người ta nữa. | Đố lưu niệm cất trong cốt, đừng giúp già ở sân nhà người ta nữa. | 0,733 | 0,800 |
| 18 | Tú | Cảm ơn bác, nhưng quà này lớn quá, đoàn cháu xin chạy trước! | Cảm ơn bác, nhưng quà này lượn quá, đoàn cháu xin chạy trước. | 0,923 | 0,923 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE46-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA xác minh độc lập bản giọng (31/12/2026)
- Không thu/mux/nén lại: file đạt nên giữ nguyên. ffprobe đo lại:
  `XE46-giong.mp4` 1080×1920 H.264 30fps, 5.160 khung, 172,000s
  (khớp `kich-ban/XE46.json` duration_sec=172), AAC 48kHz stereo ~192kbps;
  `XE46-upload.mp4` 720×1280 H.264 30fps, 5.160 khung, 172,000s,
  AAC 48kHz stereo ~128kbps, faststart (moov trước mdat, kiểm byte offset).
- Loudnorm đo lại: giong **-14,070 LUFS**, true peak -1,460 dBTP,
  LRA 3,900; upload **-14,070 LUFS**, true peak -1,430 dBTP.
  Volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db không xuất hiện
  (=0 mẫu ở 0dB) → không clipping.
- Tràn cảnh: tính lại từ 54 wav (18/tập) + log `mix-log.json` (trim im lặng
  ngưỡng 0,01, pad 0,03s; đặt start+0,15s; thoại đặt 1,990–3,421s, tempo cảnh 1 atempo ×1,034, còn lại ×1,0)
  → tràn cảnh tối đa **0,000s**.
- Whisper small (faster-whisper CPU int8, vi) nghe lại 7 câu trích trực tiếp từ
  `XE46-giong.mp4` đúng mốc cảnh start–end (khác lần trước nghe wav rời),
  lang_prob 1,0 mọi câu; khớp trung bình **0,883** giữ dấu /
  **0,930** bỏ dấu (≥0,75):

| Cảnh (mốc) | Vai | Kịch bản | Whisper nghe bản mix | Khớp giữ dấu | Khớp bỏ dấu |
|---|---|---|---|---:|---:|
| 1 (0–3s) | Tú | Ơ? Mình rút khăn, cả khách sạn bật ra giữa sân kìa! | Ờ, mình rút khăn, cả khách sạn bật ra giữa sân kia. | 0,833 | 1,000 |
| 2 (3–13s) | Na | Đồ lưu niệm thu nhỏ mang theo cả nơi bán nó. | Đỗ lưu niệm thu nhỏ mang theo cả nơi bán nó. | 0,909 | 1,000 |
| 4 (23–33s) | Chủ nhà trọ | Sân nhà bác chật rồi, khách sạn của cháu chiếm hết chỗ phơi đồ. | Sân nhà bắt chật rồi, khách sạn của cháu chiếm hết chỗ phơi đồ. | 0,929 | 0,929 |
| 5 (33–43s) | Bắp | Mình mở túi lưu niệm của mình xem có gì bật ra không. | Đừng mở túi lưu niệm của mình, xem có gì bật ra không? | 0,923 | 0,923 |
| 8 (63–73s) | Chủ nhà trọ | Sân nhà bác thành khu du lịch thu nhỏ rồi các cháu ơi. | Sân nhà Bác thành khu du lịch thu nhỏ, rồi các cháu ơi! | 1,000 | 1,000 |
| 13 (113–123s) | Na | Đồ lưu niệm cất trong cốp, đừng rút ra ở sân nhà người ta nữa. | Đố lưu niệm các trong cốt, đừng giúp già ở sân nhà người ta nữa. | 0,667 | 0,733 |
| 18 (163–172s) | Tú | Cảm ơn bác, nhưng quà này lớn quá, đoàn cháu xin chạy trước! | Cảm ơn bác, nhưng quà này lần quá, đoàn cháu xin chạy trước. | 0,923 | 0,923 |

- Kết luận máy: ĐẠT (LUFS quanh −14, không clipping, Whisper bỏ dấu TB ≥0,75),
  không sửa file. ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — chưa khóa giọng, chưa đăng.
