# QA — XE50 "Về nhà bằng nút tìm xe" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: biển QUẢNG
TRƯỜNG bị cắt chữ → nới biển; bong bóng cảnh 1 cắt mép, chữ BÍP cảnh 3/10
bị che, cụm ngõ cảnh 5–6 bị nhân vật che, biển NGÕ NHÀ TÚ trùng hai lớp ở
cảnh 7–12 → tắt biển cụm ngõ; điện thoại cảnh 8/9 và biển DỪNG đè mặt,
sổ luật cảnh 12 bị che + thứ tự vẽ cụm ngõ/xe, chữ BRỪM/BÍP BÍP cảnh
13/14 khuất, mặt mẹ cảnh 16–18 bị badge/hàng nhân vật dưới che → hạ quỹ
đạo bay, thu nhỏ hai hàng; thumbnail badge XE50 che xe trên mũ mẹ + tay mẹ
cắt khung → dời badge sang trái, hạ mẹ), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/28/48/68/87.5/114.5/141.5/159.5s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect +
freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại (bíp chìa khóa tìm xe và bíp xe
  là tiếng động theo kịch bản, không phải giả thoại). Bản này có nhạc nền
  kế thừa `assets/nhac/NHAC-050…quang-truong-que-nha-xe50.wav` (loop
  crossfade, gain theo đoạn) + nền gió/chim + SFX synth (bíp chìa, nhà chạy
  rầm rầm 4 chân, cả ngõ rục rịch/trượt, cửa nhà mở, điện thoại gọi mẹ, nổ
  máy xe tự chạy, máy ảnh chụp, mẹ bay whoosh) + SFX kế thừa xe50
  (SFX-197 mở màn chìa bấm tìm xe, SFX-198 luật gọi thứ chứa xe, SFX-199
  rắc rối cả ngõ kéo đến, SFX-200 chốt mẹ bay tới luôn) + sting NCH-008
  cảnh 17 + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, banner
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại
  audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/164s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; bấm chìa nhà chạy tới quảng trường → luật gọi thứ chứa xe → cả ngõ kéo đến → mẹ dắt xe ra sân, xe tự chạy tới → về nhà mẹ đội mũ xe, lỡ bấm 2 lần mẹ bay vòng sân |
| Nhân vật Tú/Na/Bắp/Mẹ | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt; cảnh 14–18 nhường mũ cho mẹ nên tóc chỏm), Na kính/nơ hồng gỡ rối, Bắp mê bánh, mẹ áo hồng tạp dề đội mũ xe bay |
| Gag nút tìm xe | 8.0/10 | Chìa khóa TÌM XE phát sóng + vệt sáng tới vật chứa xe, nhà 4 chân móng nhà chạy/dừng/quay đầu, cửa mở thấy xe trong phòng khách, cả ngõ trên bệ trượt hàng xóm thò đầu vẫy tay, biển DỪNG, sổ LUẬT XE, mũ xe rung mẹ nhấc bổng bay vòng sân |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): nhà/ngõ trượt thật, chân nhà bước + bụi, nhân vật nhún/đổi pose theo nhịp thoại, xe tự chạy bánh quay, mẹ bay quỹ đạo + vệt sao, confetti, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Quảng trường (tháp đồng hồ, đài phun nước, cờ tam giác, biển QUẢNG TRƯỜNG), ngõ nhà Tú (cổng ngõ, đèn lồng, nhà hai bên), sân nhà Tú (biển SÂN NHÀ TÚ, hàng rào, cây, chậu hoa) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (kể cả "MẸ CỦA TÚ"), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-050 loop + nền gió/chim + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "VỀ NHÀ BẰNG NÚT TÌM XE! NHÀ CHẠY TỚI ĐÓN", Tú ngạc + xe vàng trên mũ, chìa TÌM XE phát sóng, nhà chạy cửa mở thấy xe, mẹ bay đội mũ xe, badge XE50, dòng "BẤM 2 LẦN, NHÀ TỚI LUÔN!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE50.mp4`: 1080×1920 dọc, H.264, 30fps, 4.920 khung, 164.000s,
  85,8 MB (85.813.262 byte; vẽ 540×960 @15fps = 2.460 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,02 LUFS** integrated, true peak −1,91 dBTP, LRA 2,0
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE50.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE50.jpg`: 1080×1920. `XE50-seo.json`: từ seo/XE50.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe50.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig nhà chạy 4
  chân, cụm ngõ trượt có hàng xóm, chìa khóa tìm xe + vệt sóng, mẹ đội
  mũ xe bay. Đoạn render + audio gốc ở `hidden_files/xe50-work/`
  (không để /tmp).
- Không commit/push/đăng theo lệnh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Biển QUẢNG TRƯỜNG cắt chữ hai mép; bong bóng cảnh 1 cắt mép trái;
   chữ BÍP/BÍP BÍP cảnh 3/10/14 bị chìa/tay che → nới biển, dời chữ.
2. Cụm ngõ cảnh 5–6 bị Tú/nhà che gần hết, biển NGÕ NHÀ TÚ trùng hai lớp
   cảnh 7–12 (nền ngõ + cụm ngõ) → dời cụm ngõ ra giữa-sau, tắt biển cụm
   khi nền đã có biển.
3. Điện thoại cảnh 8/9 đè mặt Na/Tú, biển DỪNG cảnh 8 đè mũ Tú, sổ luật
   cảnh 12 bị che và cụm ngõ vẽ đè xe → dời/bỏ điện thoại cảnh 9, đổi thứ
   tự vẽ, phóng sổ.
4. Mặt mẹ cảnh 16 bị biển DỪNG/Na che, cảnh 17–18 badge che mũ/mặt mẹ và
   hàng nhân vật dưới che thân mẹ → dời mẹ, hạ quỹ đạo bay, thu nhỏ cả
   hai hàng cảnh 18.
5. Thumbnail badge XE50 che xe trên mũ mẹ, tay mẹ cắt mép phải, biển
   QUẢNG TRƯỜNG cắt chữ → dời badge sang trái, hạ mẹ vào khung.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ). File cuối 85,8 MB hơi lớn do preset faster/crf16
  và tranh CPU khi mux.
- Cảnh 5 cụm ngõ vẫn bị nhà/Tú che một phần (vẫn thấy biển + mái nhà);
  cảnh 13 Bắp bị Na che một phần (vẫn thấy đầu + bánh); cảnh 18 xe trên
  mũ mẹ còn chạm badge khi bay qua giữa khung; thumbnail biển NHÀ TÚ bị
  tay Tú che một phần, biển QUẢNG TRƯỜNG bị badge XE50 che một phần.
- Mẹ dùng chung dáng tóc đuôi ngựa/nơ với Na (đổi màu áo + tạp dề + búi
  tóc) nên trông trẻ; dấu tiếng Việt trên biển/badge bằng DejaVu Sans
  Bold có chỗ lệch nhẹ (cùng hệ font các tập trước).
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE50-giong.mp4` + `XE50-upload.mp4` (bản cũ `XE50.mp4` giữ nguyên,
  md5 `96684dcd75650060fe8eee287e7f723a` không đổi).
  Hình copy stream nguyên (không render lại), 1080×1920 H.264 30fps, 4.920 khung,
  164,000s, 85.809.807 byte; audio AAC 48kHz stereo ~192kbps (ffprobe).
  Bản upload: 720×1280 H.264 30fps, 4.920 khung, video ~770kbps đo thực
  (đặt `-b:v 750k` như các lô trước) + AAC ~128kbps, 18.590.174 byte,
  faststart (moov trước mdat, cả hai bản).
- Giọng VieNeu-TTS v3 Turbo CPU (`.venv-tts`), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Mẹ của Tú=Quỳnh Anh
  (cùng preset Mẹ của Tú XE48; thử đối chứng cảnh 17 XE48 Whisper 0,933 =
  Thục Đoan > Ngọc Linh 0,733). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE50.json`
  (`assets/tts-thu/giong/XE50-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe50.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2,375–3,978s,
  tempo=1,0 mọi câu (không atempo, không cắt chữ), tràn cảnh 0s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe50.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,08 LUFS**, true peak -1,42 dBTP,
  LRA 4,30; bản upload **-14,09 LUFS**, true peak -1,35 dBTP, LRA 4,30.
  volumedetect max -1,4 dB (giong) / -1,4 dB (upload), không histogram_0db
  → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,731** (giữ dấu) / 0,811 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe50.py`). Không câu nào bỏ dấu <0,5
  (thấp nhất cảnh 1 Tú 0,500/0,600, Whisper nghe lệch "chìa/căn"→"chờ/các")
  → không thu lại câu nào theo ngưỡng các lô trước.

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Mình bấm chìa, cả căn nhà chạy tới kìa! | Ừ, mình bấm chờ cả các nhà sẽ tới kia. | 0,500 / 0,600 |
| 2 | Na | Bấm hai lần sẽ gọi thứ đang chứa chiếc xe đến tận nơi. | Bấm 2 lần sẽ gọi cử đang chúa trước xe đến tận nôi. | 0,615 / 0,769 |
| 4 | Bắp | Về nhà bằng nút tìm xe, nhà tự tới đón, tiện nhất thế giới. | Ở nhà bằng lúc tìm xa, nhà từ tới đó tiện nhất thế giới. | 0,643 / 0,714 |
| 9 | Mẹ của Tú | Mẹ dắt xe ra sân rồi, Tú bấm chìa lại đi con. | Mẹ rất xe ra sân rồi, tu bấm chia lại đi con. | 0,750 / 0,917 |
| 12 | Na | Luật rõ rồi: bấm hai lần gọi thứ chứa xe, nên xe phải ở ngoài sân. | Luật rõ rồi, bấm 2 lần gọi cử chứa xe nên xe phải ở ngoài sân. | 0,875 / 0,875 |
| 17 | Tú | Ơ, mình lỡ bấm hai lần rồi, thứ chứa xe là mũ trên đầu mẹ! | Âu mình lỡ bấm 2 lần rồi, thưa chưa xe là mũ trên đầu mẹ. | 0,733 / 0,800 |
| 18 | Mẹ của Tú | Mẹ đội luôn mũ có xe lên đầu, lần này chính mẹ bay tới luôn rồi! | Mẹ đội luôn mũ có xe lên đầu. Lần này chính mẹ bay tới luôn rồi. | 1,000 / 1,000 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai Mẹ),
  cảm xúc và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS.
  Cần Tu nghe `XE50-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Không commit/push/đăng ở lô này.
