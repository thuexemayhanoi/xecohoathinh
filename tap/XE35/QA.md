# QA — XE35 "Trạm sạc bằng lời ru" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa: đầu xe điện nhỏ,
thumbnail bị bong bóng mơ che mặt xe + tay Tú che cảnh → phóng đầu xe, dời
bong bóng, đổi pose; cảnh 6/7 tia đèn pha chiếu ra ngoài khung → lật xe
chiếu về phía đoàn; cảnh 8 xe bị cắt mép phải, cảnh 18 chồng chéo, biển
KHÁCH SẠN SAO trên tòa nhà bị nhân vật che → kéo vào trong, dời biển lên
đỉnh tòa nhà, giãn nhân vật), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/88/108/135.5/162.5s) mở xem, ffprobe đếm khung, loudnorm đo
lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại (bíp sạc pin và hộp nhạc ru là
  tiếng động theo kịch bản, không phải giả thoại). Bản này có nhạc nền kế
  thừa `assets/nhac/NHAC-035…xe35.wav` (loop crossfade, gain theo đoạn) +
  nền đêm sao (hum trầm, dế kêu, sáng chim hót) + SFX synth (ngáp xe điện,
  hộp nhạc ru tự sáng tác, bíp sạc pin cao dần, chuông pin đầy, ngáy khò
  khò, gương rung, gõ yên xe, pop) + SFX kế thừa xe35 (SFX-137 mở màn xe
  ngáp đầy pin, SFX-138 luật sạc bằng lời ru, SFX-139 rắc rối xe thức canh,
  SFX-140 chốt xe xin ngủ thêm) + phụ đề đốt theo thoại kèm tên người nói +
  SRT riêng, banner "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu
  theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/167s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe ngáp đầy pin → luật sạc bằng lời ru → xe Tú thức canh sợ trộm, pin không nhích → ôm khóa chống trộm như gấu bông ngủ sâu mơ về đích, pin đầy → sáng xe ngáy khò khò không chịu dậy, cả đoàn ngồi chờ |
| Nhân vật Tú/Na/Bắp/chủ khách sạn | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); chủ khách sạn tóc xám đeo kính, Na hát ru, Bắp ru bài bánh nướng + ăn sáng cảnh cuối |
| Gag xe điện ngủ sạc | 8.0/10 | Xe điện xanh ngọc đèn pha là mắt, gương là tai rung khi sợ, vạch pin + tia sét trên thân đổi mức từng cảnh (cạn nhấp nháy đỏ → đầy phát sáng xanh), giường sạc + chăn sao, ôm gối khóa hồng, bong bóng mơ bánh nướng/đường sao về đích, Zzz + ngáy |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): xe thở/ngáp/lim dim/hé một mắt, gương rung, tia đèn pha quét, nốt nhạc ru bay, bong bóng mơ xe chạy, sao nhấp nháy, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: sảnh khách sạn sao đêm (cửa sổ vòm sao/trăng, đèn sao treo, biển tên), bãi xe đêm, bãi xe sáng (tòa nhà biển KHÁCH SẠN SAO, mặt trời, chim) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-035 loop + nền đêm sao + hộp nhạc ru + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "TRẠM SẠC BẰNG LỜI RU! XE NGỦ MƠ ĐẦY PIN", Tú ngạc + xe vàng trên mũ, xe điện ôm khóa ngủ trên giường pin đầy, bong bóng mơ về đích, badge XE35, dòng "ÔM KHÓA NGỦ SAY, PIN ĐẦY!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE35.mp4`: 1080×1920 dọc, H.264, 30fps, 5.010 khung, 167.000s,
  39,3 MB (39.259.506 byte; vẽ 540×960 @15fps = 2.505 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −2,05 dBTP, LRA 1,1
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE35.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE35.jpg`: 1080×1920. `XE35-seo.json`: từ seo/XE35.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe35.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig xe điện nhân
  hóa (đèn pha-mắt, gương-tai, vạch pin), giường sạc, gối ôm khóa chống
  trộm, bong bóng giấc mơ, hộp nhạc ru.
  Đoạn render + audio gốc ở `hidden_files/xe35-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Đầu xe điện nhỏ, thumbnail bị bong bóng mơ che kín mặt xe và tay Tú
   dựng che cảnh → phóng đầu/gương xe, dời bong bóng mơ lên cao, đổi pose
   Tú sang cheer.
2. Cảnh 6/7 tia đèn pha xe canh chiếu ra ngoài mép khung, không đọc được
   → lật xe (flip) chiếu đèn về phía đoàn; cảnh 8 xe bị cắt nửa ở mép phải
   → kéo giường xe vào trong.
3. Biển KHÁCH SẠN SAO trên tòa nhà bãi xe bị nhân vật/xe che chữ → dời
   biển lên đỉnh tòa nhà, hạ hàng cửa sổ xuống.
4. Cảnh 12/18 nhân vật chồng chéo, bánh ăn sáng của Bắp bị che; vài nhân
   vật sát mép trái/phải → giãn vị trí, dời bánh, kéo vào trong khung.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 6/12/18 vẫn hơi đông nhân vật quanh giường xe; biển KHÁCH SẠN SAO
  trong sảnh bị đèn sao treo che nhẹ một chữ ở vài cảnh; chữ "khò khò…"
  cảnh 15 bị tòa nhà làm mờ một phần.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- Tiếp nối sau restart/OOM: dùng lại 4 wav đạt XE35-01…04 của worker trước, thu mới 14 câu còn thiếu; chạy tuần tự nhẹ CPU
  (2 thread, nice) tránh OOM. File mới: `XE35-giong.mp4` (bản cũ `XE35.mp4`
  giữ nguyên). Hình copy nguyên (không render lại), 1080×1920 H.264 30fps,
  167s, 39,257,997 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE35-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 167s, 18,628,208 byte
  (ffprobe); loudnorm đo lại **-14.08 LUFS**, true peak
  -1.37 dBTP, LRA 4.00.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn,
  Chủ khách sạn sao=Thanh Bình (thử đối chứng cảnh 8 Whisper 0,923 (bỏ dấu 1,000) > Thiền Tâm Đức 0,846 > Thiện Minh 0,769; cùng preset Bác dẫn đường XE12/Thuyền trưởng XE21; tuổi giọng chưa nghe).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE35.json`
  (`assets/tts-thu/giong/XE35-NN.wav`, script
  `cong-cu-am-vfx/thu_giong_xe35_xe37_xe38.py`), đặt start+0,15s từng cảnh;
  thoại đặt dài 2,146–4,124s,
  tempo=1,0 mọi câu; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe35_xe37_xe38.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: bản `-giong` đo lại **-14.07 LUFS**, true peak
  -1.40 dBTP, LRA 4.00. Volumedetect:
  max -1.4 dB (`-giong`) / -1.4 dB (`-upload`), không
  histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,799** (giữ dấu) /
  0,890 (bỏ dấu), lang_prob 1,0 mọi câu; không câu nào
  bỏ dấu <0,5 nên không thu lại. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe35_xe37_xe38.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Xe điện ngáp một cái rồi sáng đủ pin kìa! | Ờ, xe điện ngáp 1 cái rồi sáng đủ pin kìa. | 0,818 | 0,909 |
| 2 | Chủ khách sạn sao | Xe ở khách sạn này chỉ tích điện trong lúc ngủ mơ. | Sai ở khách sạn này chỉ tích điện trong lúc ngủ mơ. | 0,917 | 0,917 |
| 3 | Na | Xe ngủ mơ càng sâu, pin càng đầy. Ru xe ngủ là cách sạc. | Xe ngủ mơ càng sâu, pin càng đầy, dù xe ngủ là cách sạc. | 0,929 | 0,929 |
| 5 | Bắp | Mình ru xe bằng bài hát về bánh nướng, xe mơ thấy bánh là no pin. | Mình rô xe bằng bài hát về bánh nướng, xe mờ thấy bánh là nô pin. | 0,812 | 0,938 |
| 8 | Chủ khách sạn sao | Xe sợ mất trộm thì không mơ được, pin không đầy đâu cháu. | Xe sở mất trộm thì không mưa được, viên không đẩy đầu cháu. | 0,615 | 0,846 |
| 14 | Tú | Sáng rồi, pin đầy, đoàn mình lên đường thôi! | Sáng rồi, pin đẩy đoàn mình lên đường thôi. | 0,889 | 1,000 |
| 18 | Chủ khách sạn sao | Sáng pin đầy, xe xin ngủ thêm vì mơ sắp về đích rồi. | Sáng pin đây, sẽ sinh ngủ thêm vì mơ sắp phải đích dội. | 0,615 | 0,692 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm
  xúc và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS.
  Cần Tu nghe `XE35-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
