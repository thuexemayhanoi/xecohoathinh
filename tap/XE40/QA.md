# QA — XE40 "Cà phê làm xe thức trắng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: bảng lịch
trình bị đầu nhân vật che mục cuối → nâng bảng; badge cắt mép khung
cảnh 1/5/8/13/16/17 → rút chữ/dời tâm; cốc cà phê cảnh 2 + ấm trà/cốc
cảnh 12 khuất sau nhân vật → vẽ lại lớp trước; cốc cà phê cảnh 16 che
mặt chủ quán → dời; nhóm thể dục/ngắm sao chồng đầu → giãn/hạ chiều
cao; dải ngân hà vẽ thành mây → đổi chấm sao; biển nền bãi trại/đỉnh
đèo đè badge → bỏ biển), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.8/28/48/68/88/116.5/143.5/163.5s) mở xem,
mở xem thumbnail cuối, ffprobe, loudnorm đo lại trên file cuối,
blackdetect + freezedetect toàn bộ bản 540×960. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-040…quan-deo-dem-xe40.wav` (loop crossfade, gain
  theo đoạn) + SFX synth (lau nan hoa rít/leng keng, giọt cà phê plip,
  dựng/hạ trại, còi thể dục, gà gáy nhầm, gió đêm đèo, dế mèn, trà
  nóng, bíp hỏi sao, ngáp) + SFX kế thừa xe40 (SFX-157 mở màn giọt cà
  phê, SFX-158 luật kích hoạt, SFX-159 rắc rối leo thang, SFX-160 chốt
  hài) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux
  lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/166s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; giọt cà phê → xe lau nan hoa/dựng-hạ trại/đèn pha bình minh/gà gáy nhầm/xếp hành lý/còi thể dục → thêm mục ngắm sao → xe nghỉ → hỏi tên sao tới sáng |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, không che mặt); Na viết lịch trình, Bắp tập thể dục ngủ gật/ngắm sao |
| Chủ quán đèo + đoàn | 7.5/10 | Chủ quán tóc bạc ria, pha trà, tắt đèn quán; đoàn tập thể dục giữa đêm, ngắm sao cuối tập |
| Gag cà phê/lịch trình | 8.0/10 | Đồng hồ 3:00 sáng, cốc cà phê + giọt rơi vào bình, bảng lịch trình tick từng mục + mục mới viết tay, đèn pha quét/mờ dần/bật lại, khăn đắp yên xe |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): khăn lau quay quanh bánh, lều dựng/hạ theo chu kỳ, chùm đèn pha quét, đoàn nhảy thể dục, sao nhấp nháy, Zzz, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh đêm: quán đèo (biển QUÁN ĐÈO • CÀ PHÊ, đèn treo, cửa sổ ấm), bãi trại (lều, dây đèn, thông), đỉnh đèo ngắm sao (ngân hà, chòm sao nối nét, hửng sáng cuối tập) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỦ QUÁN ĐÈO), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-040 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "CÀ PHÊ LÀM XE THỨC TRẮNG CẢ ĐÊM?!", Tú ngạc + xe trên mũ rõ, cốc cà phê + giọt, đồng hồ 3:00 SÁNG, Bắp, badge XE40, dòng "3H SÁNG XE TỰ LÀM HẾT LỊCH TRÌNH!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE40.mp4`: 1080×1920 dọc, H.264, 30fps, 4.980 khung, 166.000s,
  41.885.221 byte (~40 MB; vẽ 540×960 @15fps = 2.490 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,00 LUFS** integrated, true peak −2,07 dBTP, LRA 1,8
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên toàn bộ bản
  540×960 (2.490 khung đoạn ghép): không khung đen, không đóng băng.
- `XE40.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE40.jpg`: 1080×1920. `XE40-seo.json`: từ seo/XE40.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe40.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig chủ quán
  đèo/đoàn, bảng lịch trình tick mục, cốc/giọt cà phê, lều dựng-hạ,
  chùm đèn pha, gà rừng, ấm trà, đồng hồ 3 giờ sáng, chòm sao.
  Đoạn render + audio gốc ở `hidden_files/xe40-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Bảng lịch trình cảnh 3/7/10 bị đầu/mũ nhân vật che mục cuối, dòng
   mục mới cảnh 10 tràn mép bảng → nâng bảng, rút chữ mục mới.
2. Badge cắt mép khung cảnh 1/5/8/13/16/17/18 (pop phóng 1.25×) →
   rút chữ, dời tâm về giữa khung.
3. Cốc cà phê cảnh 2, ấm trà + cốc cảnh 12 khuất sau nhân vật/bàn;
   cốc cảnh 16 che mặt chủ quán → vẽ lại lớp trước/dời vị trí.
4. Nhóm thể dục cảnh 8, nhóm ngắm sao cảnh 18 chồng đầu; biển nền
   "BÃI TRẠI ĐÈO"/"ĐỈNH ĐÈO NGẮM SAO" đè badge → giãn người, bỏ biển.
5. Dải ngân hà vẽ thành mảng mây xám; nhãn đồng hồ "3:00 SÁNG" tràn
   khung đỏ → chấm sao nhỏ, nới khung + thu chữ.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 6 gà rừng nhỏ, bị chùm đèn pha + Tú che một phần; cảnh 8 đoàn
  thể dục đứng sau Tú, thấy rõ đầu nhưng thân bị che một phần.
- Cảnh 3/7/10 xe vàng trên mũ Tú chạm dòng cuối bảng lịch trình;
  cảnh 18 nhóm 4 người đứng sát nhau ở nửa trái khung.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE40-giong.mp4` + `XE40-upload.mp4` (bản cũ `XE40.mp4` giữ nguyên, md5 không đổi).
  Hình copy stream nguyên (không render lại), 1080×1920 H.264 30fps, 4980 khung,
  166s, 41,883,637 byte; audio AAC 48kHz stereo ~192kbps (ffprobe).
  Bản upload: 720×1280 H.264 30fps ~730kbps (mục tiêu 750kbps) + AAC 128k,
  17,997,724 byte, faststart (moov trước mdat).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chủ quán đèo=Thanh Bình (thử đối chứng cảnh 2: Whisper 0,933 > Thiền Tâm Đức 0,867 > Minh Triết 0,600). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE40.json`
  (`assets/tts-thu/giong/XE40-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe39_xe40_xe42.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2,134–4,104s,
  tempo=1,0 mọi câu (không atempo, không cắt chữ), tràn cảnh 0s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe39_xe40_xe42.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,07 LUFS**, true peak -1,45 dBTP,
  LRA 3,70; bản upload **-14,08 LUFS**, true peak -1,41 dBTP.
  volumedetect max -1,5 dB (giong) / -1,4 dB (upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,806** (giữ dấu) / 0,851 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe39_xe40_xe42.py`).

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Ba giờ sáng, xe tự lau từng nan hoa kìa! | Ờ, 3 giờ sáng sẽ tự lau từng năn hoa kìa. | 0,636 / 0,818 |
| 2 | Chủ quán đèo | Một giọt cà phê vào bình xăng là xe thức trắng làm hết lịch trình. | Một dọt cà phê vào bình sang là xe thức trắng làm hết lịch trình. | 0,867 / 0,867 |
| 3 | Na | Xe làm hết việc ghi trong lịch trình ngay đêm đó, không ngủ. | sẽ làm hết việc kỳ trong lịch trình ngay đêm đó không ngủ. | 0,846 / 0,846 |
| 5 | Bắp | Xe dựng trại, hạ trại rồi chuẩn bị đón bình minh bằng đèn pha kìa. | Xa dựng trại, ha trại, rồi chuẩn bị đón bình minh bằng đèn phá kìa. | 0,8 / 0,933 |
| 10 | Na | Thêm mục vào lịch trình: nằm yên ngắm sao đến sáng. | Khi mục vào lịch trình, nằm yên ngắm sau đêm sáng. | 0,727 / 0,727 |
| 16 | Chủ quán đèo | Sáng mai quán bác mở cửa, mời đoàn cà phê thật cho người. | Đãng mai quán bác mở cửa. Mời đoàn cà phê thật cho người. | 0,923 / 0,923 |
| 18 | Na | Xe đánh thức cả đoàn để hỏi tên từng ngôi sao luôn rồi. | Xe đánh khức cả đoàn để hỏi tên từng nguôi sao luôn rồi. | 0,846 / 0,846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi/giới vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE40-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Không commit/push/đăng ở lô này.
