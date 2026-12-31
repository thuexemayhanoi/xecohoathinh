# QA — XE22 "Xe máy bị say sóng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa: vệt xanh tái vẽ
alpha trực tiếp thành mảng xanh đặc che mất xe vàng trên mũ → composite
overlay alpha nhẹ; giỏ/hải sâm/màn hình phim bị nhân vật che ở cảnh
4/5/8–12 → đưa tiền cảnh; biển hiệu bị cắt mép, sóng tiền cảnh đè chân →
dời vị trí), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/88/116.5/143.5/161.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-022…xe22.wav` (loop crossfade, gain theo đoạn) + nền
  sóng biển liên tục theo cường độ từng cảnh (lắc mạnh → khoang → cập bến
  êm) + SFX synth (xe ợ bong bóng ọc ọc, còi phà trầm, sóng vỗ mạn, cá
  đuối vỗ cánh, biến hình pop, trượt sàn bến, té nước, hải âu, thân phà
  cót két) + SFX kế thừa xe22 (SFX-085 mở màn bong bóng ợ, SFX-086 luật
  giỏ biến đồ biển, SFX-087 rắc rối dép cá đuối, SFX-088 chốt dép nhảy về
  biển) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux
  lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/166s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe ợ bong bóng → giỏ biến đồ biển (bánh mì→hải sâm, dép→cá đuối) → phim đường bằng chữa say → cập bến bánh mì trở lại, dép nhảy khỏi chậu đòi bơi về biển |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, vệt xanh tái + bong bóng khi say sóng, nhạt dần khi xem phim); Na gỡ rối mở giỏ/bật phim, Bắp cầm hải sâm + bị dép kéo trượt |
| Thuyền trưởng phà | 7.5/10 | Mũ trắng neo vàng, áo trắng cầu vai vàng, khăn navy, râu bạc; chỉ dép cá đuối cảnh 6, báo cập bến, chào đoàn xuống phà |
| Gag giỏ biến đồ biển | 8.0/10 | Hải sâm gai mềm co lại, cá đuối dép vỗ cánh có quai dép đỏ + đuôi uốn, bong bóng ợ thành cá nhỏ, màn hình phim đường thẳng vạch kẻ chạy, chậu nước cá đuối bơi vòng |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): phà lắc thật bằng xoay khung giảm dần khi cập bến, nhân vật đung đưa theo sóng, bong bóng bay, cá đuối vỗ cánh/nhảy cung, Bắp trượt, dắt xe xuống bến, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: phà biển (lan can, phao cứu sinh, biển PHÀ BIỂN, hải đăng, đảo xa), khoang phà (cửa sổ nhìn ra biển, ghế dài, biển KHOANG PHÀ), bến phà (cầu dẫn, cọc neo, thùng gỗ, biển BẾN PHÀ) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm THUYỀN TRƯỞNG PHÀ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-022 loop + nền sóng biển theo cường độ + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "XE MÁY BỊ SAY SÓNG?! GIỎ BIẾN ĐỒ BIỂN", Tú ngạc + xe vàng trên mũ ợ bong bóng thành cá, giỏ hải sâm + cá đuối, thuyền trưởng, badge XE22, dòng "DÉP BIẾN THÀNH CÁ ĐUỐI!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE22.mp4`: 1080×1920 dọc, H.264, 30fps, 4.980 khung, 166.000s,
  82,5 MB (86.473.155 byte; vẽ 540×960 @15fps = 2.490 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,03 LUFS** integrated, true peak −2,00 dBTP, LRA 1,5
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE22.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE22.jpg`: 1080×1920. `XE22-seo.json`: từ seo/XE22.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe22.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig thuyền trưởng
  phà, giỏ xe/bánh mì/hải sâm/cá đuối dép/dép, màn hình phim đường bằng,
  chậu nước, bong bóng ợ, phà lắc xoay khung.
  Đoạn render + audio gốc ở `hidden_files/xe22-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Vệt xanh tái quanh xe trên mũ vẽ alpha trực tiếp lên ảnh RGBA thành
   mảng xanh đặc che mất xe vàng → composite overlay 1 lần alpha nhẹ,
   xe vàng + bong bóng rõ, vệt xanh chỉ là quầng say sóng.
2. Giỏ cảnh 4, hải sâm cảnh 5, màn hình phim cảnh 8–11, món biến hình
   cảnh 12 bị nhân vật che → vẽ tiền cảnh sau nhân vật, hải sâm hạ xuống
   tầm tay Bắp (trước đè miệng như râu).
3. Biển PHÀ BIỂN/KHOANG PHÀ bị cắt mép phải, sóng tiền cảnh đè lên chân/
   giày, Na thừa chen cảnh 16, bong bóng thoại che màn hình cảnh 9/11 →
   thu biển/lùi vào trong, sóng xuống dưới chân, bỏ Na cảnh 16, dời
   bong bóng thoại.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Biển KHOANG PHÀ vẫn bị camera zoom cắt nhẹ chữ À ở mép phải vài cảnh;
  tiêu đề trên màn hình phim bị Tú che một phần ở cảnh 8/10.
- Cảnh 4/15 đông nhân vật, Tú nhỏ ở mép phải / Na bị che một phần.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE22-giong.mp4` (bản cũ `XE22.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 4.980 khung,
  166s, 86,473,223 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE22-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 166s, 18,376,697 byte (ffprobe);
  loudnorm đo lại **-14,11 LUFS**, true peak -1,35 dBTP, LRA 3,90.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Thuyền trưởng phà=Thiền Tâm Đức (thử đối chứng cảnh 6: Whisper 0,786, bỏ dấu 0,929 > Thanh Bình = Minh Triết 0,643; cùng preset Bác trưởng đoàn).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE22.json`
  (`assets/tts-thu/giong/XE22-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe20_xe22_xe23.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 1,967–4,299s,
  cảnh 1 atempo ×1,095 (không cắt chữ), còn lại tempo=1,0; tràn 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe20_xe22_xe23.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file giong **-14,09 LUFS** integrated,
  true peak -1,43 dBTP, LRA 3,90.
  volumedetect max -1,4 dB (giong+upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 6 câu phủ mọi vai, khớp từ trung bình
  **0,676** (giữ dấu) / 0,801 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe20_xe22_xe23.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Xe trên mũ tái xanh, ợ ra bong bóng kìa! | Ờ, xe trên mũ tái xanh tự dạp bóng bóng kia. | 0,545 | 0,818 |
| 2 | Na | Xe của cậu say sóng rồi, phà đang lắc mạnh đấy. | sẽ của cậu xây sống rồi, và đang lắp mạnh đấy. | 0,545 | 0,636 |
| 6 | Thuyền trưởng phà | Đồ trong giỏ biến thành đồ biển là dấu hiệu xe say sóng nặng. | Đồ trong giọ biến thành đồ biển là giấu hiệu xe xây sống nặng. | 0,714 | 0,857 |
| 10 | Bắp | Phim đường bằng hay thật, mình xem cũng hết say sóng. | phim dựng bằng hệ thật, mình xem cũng hết xe sống. | 0,636 | 0,727 |
| 16 | Thuyền trưởng phà | Phà cập bến, đoàn xuống phà, nhớ mang theo đôi dép đặc biệt. | Phạ cập binh, đoàn xuống phạ, nhớ mang theo đôi giếp đặc biệt. | 0,692 | 0,846 |
| 18 | Na | Xe khỏe rồi, nhưng đôi dép vẫn đòi bơi về biển kìa Tú. | Xe khỏe rồi, nhưng đôi xếp vẫn đòi bơi về biển kìa tú. | 0,923 | 0,923 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE22-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
