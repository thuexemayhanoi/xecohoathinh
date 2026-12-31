# QA — XE33 "Đường vành đai sao Thổ" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: sổ khách/biển
luật bị nhân vật che chữ → dời/phóng/vẽ sổ sau bà chủ; cổng đóng bị Tú che
+ biểu tượng hành quá to ở cổng nhỏ → dời cổng, thu biểu tượng/chữ theo
kích thước cổng; số đếm hành cảnh 9 khuất sau nhân vật rồi đè mặt → vẽ số
sau nhân vật và thu vòng số; chữ "HÀNH CÒN" cảnh 10 đè mũ/mặt Tú → dời
sang trái; bà chủ cảnh 14 bị Bắp che → dời bà + túi quẩy; xoắn ốc cảnh
17–18 mờ/nhỏ → tăng sáng mặt đường + hào quang; biển PHỞ VÀNH ĐAI bị đầu
nhân vật che → nâng lên dưới badge; lát hành quá to như đĩa rau → thu nhỏ
+ giảm hào quang), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/88/108/138/166.5s) mở xem, mở xem thumbnail cuối, ffprobe
đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-033…xe33.wav` (loop crossfade, gain theo đoạn) + nền
  trạm vũ trụ liên tục (hum trầm, khí nhẹ, tia sáng lấp lánh) + SFX synth
  (húp phở, chuông quán leng keng, máy xe vũ trụ, cổng chime/whoosh, đếm
  hành ting, ăn hành pop, quẩy giòn crunch, rung đất + cao tốc xoắn
  rumble) + SFX kế thừa xe33 (SFX-129 mở màn bát phở vòng hành, SFX-130
  luật kích hoạt, SFX-131 rắc rối chừa hành, SFX-132 chốt cao tốc xoắn)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ
  giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio,
  không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/171s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; qua quán phở lần thứ chín → luật ăn đủ một vòng hành → Tú chừa hành cổng đóng → đếm hành → Tú ăn hết cổng mở → mua quẩy mang theo → cao tốc xoắn xuất hiện |
| Nhân vật Tú/Na/Bắp/Bà chủ | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); bà chủ búi tóc bạc/kính lão/tạp dề vẫy tay/ghi sổ/gói quẩy; Na đọc luật/giữ tay lái, Bắp hai bát/xin quẩy |
| Gag vòng hành + cổng + xoắn | 8.0/10 | Bát phở lát hành xếp vòng phát sáng, đếm số 1–8 quanh bát, ăn từng lát có đếm ngược HÀNH CÒN n/8, cổng portal đóng ghi CHƯA MỞ → mở sáng có sao Thổ bên kia, đường cao tốc xoắn ốc vạch kẻ chạy + đèn đường |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): sao nhấp nháy, đá băng trôi, hơi phở bay, xe chạy/rung máy + khói xả, cổng xoay tia sáng, mặt đất rung cảnh 17, xoắn ốc lớn dần, camera zoom từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: trạm vành đai, quán phở sao Thổ, cổng lối ra (sao Thổ + vành đai băng, quán phở mái sọc/biển PHỞ VÀNH ĐAI/đèn lồng/nồi phở, đường vành đai phát sáng, module trạm) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (kể cả Bà chủ quán phở), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-033 loop + nền trạm vũ trụ + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "ĐƯỜNG VÀNH ĐAI SAO THỔ ĂN HẾT VÒNG HÀNH!", Tú ngạc + xe vàng trên mũ, bát phở vòng hành + cổng sáng + bà chủ, badge XE33, dòng "QUÁN PHỞ LẦN THỨ CHÍN!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE33.mp4`: 1080×1920 dọc, H.264, 30fps, 5.130 khung, 171.000s,
  63.425.399 byte (~60,5 MB; vẽ 540×960 @15fps = 2.565 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −1,67 dBTP, LRA 1,6
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE33.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE33.jpg`: 1080×1920. `XE33-seo.json`: từ seo/XE33.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe33.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig sao Thổ/vành
  đai, quán phở, bát phở vòng hành, cổng portal, cao tốc xoắn, bà chủ
  quán phở, sổ khách, biển luật, túi quẩy.
  Đoạn render + audio gốc ở `hidden_files/xe33-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Sổ khách cảnh 2 và biển luật cảnh 3 bị bà chủ/Na/Tú che chữ; cổng đóng
   cảnh 3/5/6 bị Tú che, biểu tượng hành/chữ CHƯA MỞ quá to ở cổng nhỏ →
   dời sổ/biển/cổng, vẽ sổ sau bà chủ, thu biểu tượng + chữ theo cổng.
2. Số đếm hành cảnh 9 khuất sau Bắp/Tú, vẽ lại sau nhân vật thì đè mặt →
   thu vòng số vào trong, dời Tú ra mép phải nhỏ hơn.
3. Chữ đếm "HÀNH CÒN" cảnh 10 đè mũ/mặt Tú; bà chủ cảnh 14 bị Bắp che gần
   hết; xoắn ốc cảnh 17–18 mờ và nhỏ sau quán → dời pill đếm sang trái,
   dời bà/túi quẩy, tăng sáng + hào quang mặt đường xoắn.
4. Biển PHỞ VÀNH ĐAI bị đầu nhân vật che, lát hành to như đĩa rau xanh →
   nâng biển lên dưới badge, thu lát hành + giảm hào quang.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Khung hình khá đông: biển quán/biển khu vực vài cảnh bị badge/bong bóng
  che một phần chữ; Na + bà chủ cảnh 12 đứng sát nhau, tay Na chồng nhẹ
  lên bà; pill "HÀNH CÒN" cảnh 10 mép phải chạm mũ Tú nhưng đọc rõ.
- Lát hành phát sáng vẫn hơi to kiểu hoạt hình; xoắn ốc cảnh 17 lúc mới
  hiện còn bị quầy quán che phần dưới.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại VieNeu-TTS (31/12/2026) — ĐÃ THU + MUX, CHƯA NGƯỜI NGHE DUYỆT
- Tiếp nối sau lỗi restart/OOM của worker trước: dùng lại 3 wav (cảnh 1–3), thu mới 15 câu (cảnh 4–18). Engine
  VieNeu-TTS v3 Turbo CPU ONNX (`.venv-tts`), preset v3 Apache-2.0,
  không dùng 6 giọng v2 CC BY-NC. Giọng: Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bà chủ quán phở=Quỳnh Anh.
  Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe32_xe33_xe34.py`, wav từng câu
  `assets/tts-thu/giong/XE33-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Mux (`cong-cu-am-vfx/mux_giong_xe32_xe33_xe34.py`, log
  `assets/tts-thu/giong/mix-log.json`): thoại đặt start+0,15s từng cảnh,
  không câu nào tăng tốc (tempo 1,0 cả 18 câu), tràn cảnh 0s cả 18 câu. Hình copy stream từ `XE33.mp4`
  (bản gốc không đổi). Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking
  theo thoại, loudnorm 2-pass mục tiêu −14 LUFS / TP −1,5.
- `XE33-giong.mp4`: 1080x1920 h264 30fps 2766kbps, 171.000s, 63.424.375 byte,
  aac 48000Hz 2ch 191kbps, loudnorm đo lại **-14.08 LUFS**, true peak
  -1.40 dBTP, LRA 4.1; volumedetect mean/max
  -17.1/-1.5 dB, không histogram_0db
  (không clipping).
- `XE33-upload.mp4`: 720x1280 h264 30fps 765kbps (nén từ bản giong, mục tiêu video 750kbps),
  171.000s, 19.292.727 byte, aac 48000Hz 2ch 127kbps, loudnorm đo lại
  **-14.10 LUFS**, true peak -1.34 dBTP, LRA 4.1;
  volumedetect mean/max -17.1/-1.5 dB,
  không histogram_0db (không clipping).
- Whisper small (faster-whisper CPU int8, vi, beam 5) nghe lại mẫu
  7 câu phủ mọi vai trên wav câu (cảnh tăng tốc nghe bản đã atempo),
  khớp từ trung bình **0.823** (giữ dấu) /
  **0.847** (bỏ dấu), lang_prob 1,0 mọi câu.
  Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe32_xe33_xe34.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Mình đi qua cùng một quán phở lần thứ chín kìa! | Ừ, mình đi qua cùng 1 quán phở lần thứ 9 kia. | 0.667/0.750 |
| 2 | Bà chủ quán phở | Lại gặp các cháu, vòng này là vòng thứ chín rồi đấy. | Lại gặp các cháu, vòng này là vòng thứ 9 rồi đấy. | 0.917/0.917 |
| 3 | Na | Vành đai chỉ có lối ra khi khách ăn đủ một vòng hành. | Vành đai chỉ có lối ra khi khách ăn đủ một vòng hành. | 1.000/1.000 |
| 5 | Bắp | Phở vũ trụ ngon thật, mình ăn hai bát rồi vẫn thèm. | Ở vũ trụ ngôn thật, mình ăn 2 bác rồi vẫn thèm. | 0.667/0.750 |
| 11 | Bà chủ quán phở | Ăn hết vòng hành rồi, cổng vành đai mở kìa các cháu. | Ăn hết tổng hành rồi, cùng vành đe mở kìa các cháu. | 0.750/0.750 |
| 12 | Na | Đúng luật rồi: ăn đủ một vòng hành, lối ra tự mở. | Đúng luật rồi, ăn đủ một phòng hành, lối ra tự mở. | 0.917/0.917 |
| 18 | Bắp | Một đường cao tốc xoắn xuất hiện luôn rồi, đi thử không Tú? | 1 đường cao tốc sáng xuất hiện luôn rồi, đi thử không tú. | 0.846/0.846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng/cảm xúc/độ rõ thật chưa
  được tai người xác nhận; điểm giọng chưa chấm PASS người. Cần Tu nghe
  `XE33-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội
  dung tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
