# QA — XE23 "Bãi đỗ xe dưới đáy biển" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/58/88/108/128/148/168s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe23-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe23
  `assets/nhac/NHAC-023…xe23.wav` loop crossfade + SFX kế thừa xe23 (SFX-089
  mở màn, SFX-090 luật vé 8 chân cảnh 4, SFX-091 rắc rối giá gấp bốn cảnh 12,
  SFX-092 chốt cảnh 18) + SFX synth (bong bóng nước, càng cua kêu tách, sóng
  ngầm/bơi, vỏ sò leng keng, bước đi ngang, đếm chân ting tăng dần, splash lên
  mặt nước, bíp xe) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux
  lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/173s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; vé vỏ sò 8 chân → 3 khu 2/4/8 chân → hồi tưởng 4 người đứng cạnh = 8 chân → gọi đủ nhóm đếm 2-4-6-8 mở rào san hô → giá gấp bốn → đi ngang như cua được giảm một nửa → chốt đi ngang quen trên bãi biển |
| Nhân vật Tú/Na/Bắp/Bác/Cua/Bạch tuộc | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ, không che mặt, bong bóng lặn trong suốt); chú cua giữ xe mũ P mắt cuống càng kep tách, bạch tuộc 8 xúc tu khu 8 chân, Na kính + nơ hồng, Bắp áo cam, bác mũ bảo hiểm đỏ. Cảnh đông người (9/10/16/17/18) hơi chen, nhân vật chồng nhau một phần |
| Gag xếp xe theo số chân | 8.0/10 | Vé vỏ sò ghi số 8 phát sáng, biển khu 2/4/8 chân kèm hình bàn chân, ô trống "?" ở khu 2 chân, vòng đếm 2 chân của Tú, bong bóng hồi tưởng số 2-4-6-8 cộng dồn, rào san hô mở khi đủ 8 chân, bảng giá 2 chân = 1 vỏ / 8 chân = 4 vỏ bị gạch giảm một nửa, cả nhóm đi ngang mũi tên hai chiều |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): cua kep càng/bước ngang, cá bơi đàn + tán loạn khi Bắp va san hô, bong bóng nổi, Bắp bơi vòng, nhóm bơi vào cảnh 9, đếm chân nảy số, dắt xe ra, vỏ sò tiền bay trả lại, đoàn bơi lên mặt nước, đi ngang lắc bước, camera zoom/pan từng cảnh + máy rung cảnh 1/14, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 5 biến thể: rạn san hô, bãi đỗ vạch ô trên cát, khu 8 chân, mặt nước sáng, bãi biển trên bờ (trời/biển/cát/dừa). Tia sáng đáy biển hơi đều như rèm |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (cua cam đỏ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-023 loop + bong bóng/càng cua/sóng ngầm/vỏ sò/đi ngang đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "BÃI ĐỖ XE / DƯỚI ĐÁY BIỂN! / VÉ GHI 8 CHÂN?!", Tú ngạc nhiên + xe trên mũ + bong bóng lặn, cua kep vé vỏ sò số 8, biển khu 8 chân, bạch tuộc ló sau cua, badge XE23, dòng "XẾP XE THEO SỐ CHÂN NGƯỜI GỬI!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE23.mp4`: 1080×1920 dọc, H.264, 30fps, 5.190 khung, 173.000s,
  92.059.933 byte (~88 MB; vẽ 540×960 @15fps = 2.595 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,03 LUFS**
  integrated, true peak −1,00 dBTP, LRA 2,2 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE23.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE23.jpg`: 1080×1920. `XE23-seo.json`: từ seo/XE23.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe23.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm cua giữ xe + bạch tuộc
  + vé vỏ sò + biển khu số chân + rào san hô + bảng giá + bong bóng lặn +
  5 bối cảnh biển/bãi biển.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Bong bóng lặn thành blob xanh đục che kín mặt (ImageDraw không blend alpha
   trên ảnh RGBA) → vẽ overlay alpha_composite; quầng sáng vé/biển thành vòng
   viền thay đĩa đục; bong bóng hồi tưởng cũng overlay.
2. Mũ giữ xe che mắt cua → thu nhỏ mũ, vẽ mắt cuống sau mũ; bảng giá tràn chữ
   và bị Tú/bong bóng che mép → giảm cỡ chữ, dời bảng, bong bóng tiền cảnh chỉ
   chạy hai mép khung.
3. Xe đoàn đậu quá nhỏ như đồ chơi → phóng icon xe; bong bóng thoại che mặt/
   vé ở cảnh 2/4/8 → dời lên cao, rút ngắn chữ; Tú đứng trên xe/cua cảnh 8 →
   nâng lên bơi cạnh xe.
4. Cảnh đông người (6/9/10/13/16/17/18) nhân vật chồng/clip mép → thu nhỏ,
   giãn khoảng, giảm biên độ bước ngang; số đếm chân cảnh 10 bị bong bóng che
   → đã rõ ở contact8.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh nhóm đông vẫn hơi chen; bảng giá cảnh 12 số "8" bị cụm bong bóng che
  một phần; tia sáng đáy biển hơi đều; nhân vật dưới biển chủ yếu đứng/bob
  trên cát thay vì bơi ngang thân.
- File MP4 88 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE23-giong.mp4` (bản cũ `XE23.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 5.190 khung,
  173s, 92,055,889 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE23-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 173s, 19,165,032 byte (ffprobe);
  loudnorm đo lại **-14,12 LUFS**, true peak -1,40 dBTP, LRA 4,40.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chú cua giữ xe=Adam bựa (thử đối chứng cảnh 4: Whisper 0,750, bỏ dấu 0,833 > Quốc Tuấn 0,667 > Xuân Vĩnh 0,522; cùng preset Mây nhiếp ảnh XE16/Tú bản sao XE28).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE23.json`
  (`assets/tts-thu/giong/XE23-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe20_xe22_xe23.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 2,241–3,795s,
  tempo=1,0 mọi câu; tràn 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe20_xe22_xe23.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file giong **-14,11 LUFS** integrated,
  true peak -1,46 dBTP, LRA 4,30.
  volumedetect max -1,5 dB (giong+upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 6 câu phủ mọi vai, khớp từ trung bình
  **0,795** (giữ dấu) / 0,839 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe20_xe22_xe23.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Chú cua đưa vé giữ xe bằng vỏ sò kìa! | Ơ, chú cua đưa về giữ xe bằng vỏ sau kia | 0,727 | 0,909 |
| 4 | Chú cua giữ xe | Vé của cháu ghi tám chân, xe ở khu tám chân cơ. | Vẽ của cháu ghi 8 chân sẽ ở khu 8 chân cơ. | 0,667 | 0,75 |
| 5 | Bắp | Tám chân là bạch tuộc gửi xe, sao vé của Tú lại tám chân? | Nắm chân là bạch tụi gửi xe so vé của tú lại 8 chân. | 0,714 | 0,714 |
| 6 | Na | Lúc gửi xe, có ai đứng cạnh cậu không Tú? | Lúc gửi G có ai đứng cạnh cậu không tú? | 0,9 | 0,9 |
| 15 | Chú cua giữ xe | Đi ngang giỏi thế này, ta trừ tiền giữ xe cho cả nhóm. | Đi ngang rõi thế này, ta chưa tiền giữ xe cho cả nhóm. | 0,846 | 0,846 |
| 18 | Bắp | Đi ngang quen rồi, giờ đi thẳng mình lại thấy lạ lạ. | Đi ngang quen rồi, giờ đi thẳng mình đã thấy lạ lạ. | 0,917 | 0,917 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE23-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
