# QA — XE02 "Xi nhan mọc trên tai" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/88/118/138/166s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe02
  `assets/nhac/NHAC-002…xe02.wav` (0–84s) + `NHAC-052…xe02.wav` (82–170s),
  loop crossfade, gain theo đoạn + SFX kế thừa xe02 (SFX-005 mở màn quán bánh
  đầu ngõ, SFX-006 luật báo hướng theo ý định, SFX-007 rắc rối ý định chia hai,
  SFX-008 chốt hài nợ tiền bánh) + SFX synth (xi nhan tách tách pan trái/phải
  khớp nhịp đèn từng cảnh, nhanh dần khi hai tai loạn, đồng bộ khi mang bánh
  về nhà, yếu ớt cuối tập; còi bíp xe trên mũ, bước chân, bụng réo ọt ọt,
  whoosh quay vòng, túi bánh sột soạt, ting nảy ý tưởng, nhai bánh) + phụ đề
  đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây
  đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/170s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; tai trái nháy → liếc quán tai phải nháy → hai tai loạn/quay vòng/chạy vòng → mang bánh về nhà hai hướng trùng → tai tắt ở sân → nháy yếu vì nợ tiền bánh hôm qua |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); Na gỡ rối bịt tai/treo túi bánh lên xe mũ, Bắp mê ăn ôm túi bánh. Đoàn 3 người cảnh 15 hơi chật |
| Cô bán bánh + quầy bánh | 7.5/10 | Búi tóc bạc, kính, tạp dề in bánh, quầy mái sọc hồng biển "QUÁN BÁNH"/"BÁNH NÓNG", khay bánh; cảnh 9 đứng cạnh quầy chỉ tay hỏi mua chịu |
| Gag xi nhan trên tai | 8.0/10 | Đèn vàng có mũi tên hướng mọc hai tai, phát sáng + tia chớp, xe trên mũ nháy cùng nhịp; trái=nhà (xanh ngọc), phải=bánh (cam), hai tai loạn nhịp nhanh khi ý định chia hai, đồng bộ một nhịp khi trùng hướng, tắt xám ở sân, nháy yếu cuối tập; mũi tên sáng hai hướng + biển chỉ đường ngã ba |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đi/chạy vòng tròn để vệt sáng, quay vòng chóng mặt sao quay, bị kéo qua lại hai hướng, bụng réo sóng âm, mùi bánh bay tim, túi bánh treo lên xe mũ nảy, đoàn đi đều nốt nhạc, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Ngõ nhỏ nhà hai bên + dây đèn + chậu hoa, ngã ba cột biển NHÀ/QUÁN BÁNH, sân nhà Tú cổng xanh + cây + chậu hoa. Biển nhà đôi lúc bị nhân vật che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CÔ BÁN BÁNH), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-002/052 loop + SFX đúng hành động, tách tách pan theo tai. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "XI NHAN MỌC TRÊN TAI TÚ! / RẼ NHÀ HAY QUÁN BÁNH?", Tú ngạc hai tai nháy vàng + xe trên mũ, Na chỉ tay, quầy bánh, badge XE02, dòng "XE TRÊN MŨ BÁO HƯỚNG THEO Ý ĐỊNH!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE02.mp4`: 1080×1920 dọc, H.264, 30fps, 5.100 khung, 170.000s, 88.684.813 byte
  (~85 MB; vẽ 540×960 @15fps = 2.550 khung duy nhất, scale lanczos, nhân đôi
  khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,04 LUFS**
  integrated, true peak −1,43 dBTP, LRA 3,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE02.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE02.jpg`: 1080×1920. `XE02-seo.json`: từ seo/XE02.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe02.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm Cô bán bánh + quầy bánh + đèn xi nhan tai/xe mũ +
  mũi tên sáng + túi bánh/mùi bánh + biển chỉ đường.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật/badge/bubble tràn hai mép khung nhiều cảnh → camera zoom nhẹ lại,
   badge/bubble tự bo vào khung, thu nhỏ nhân vật/quầy.
2. Túi bánh to như tạp dề che thân Bắp → thu nhỏ, dời sang bên/lower.
3. Cô bán bánh đứng trên quầy rồi bị mái che/khay bánh che mặt → đứng cạnh
   quầy, chỉ tay, mặt rõ; bỏ Na khỏi cảnh 9 đúng JSON (chỉ Tú + Cô).
4. Thumbnail chật, biển quầy bị badge che/cắt mép → bỏ túi bánh + badge trùng,
   quầy thu vào trong, nền ngõ thường thay ngã ba.
5. Đèn xi nhan xe trên mũ to như bánh xe phụ → thu nhỏ, dời ra hai đầu xe.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Biển "QUÁN BÁNH" cảnh 4 bị túi bánh che một phần chữ; bóng nghĩ "NHÀ NHÀ NHÀ"
  cảnh 6 sát mép trái; biển NHÀ TÚ cảnh 13/15 bị nhân vật che một phần.
- File MP4 85 MB (crf 17); muốn nhẹ hơn nén lại crf 19–20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE02-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (7 câu), Na=Ngọc Huyền (7), Bắp=Thái Sơn (3), Cô bán bánh=Quỳnh Anh (1;
  Nữ·Bắc·đọc truyện, thử đối chứng cảnh 9 Whisper bỏ dấu 0,909 > Thục Đoan 0,818
  > Ngọc Linh 0,636; wav đối chứng `assets/tts-thu/giong/thu-vai-phu/`). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe02_xe03.py`, wav từng câu
  `assets/tts-thu/giong/XE02-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn 0s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe02_xe03.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE02.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.07 LUFS** integrated, true peak -1.43 dBTP,
  LRA 4.80 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps, 5.100 khung,
  170,000s, AAC 48kHz stereo, 88,687,214 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.796** (giữ dấu) / 0.867 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe02_xe03.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Tai trái mình đang nháy vàng này! | Ừ, tay trái mình đang nhảy vào này. | 0.5 |
| 2 | Na | Cậu định rẽ trái à? Sao xe trên mũ cũng chớp theo thế? | Cậu định dễ trái à? Sao xe trên mũ cũng chấp theo thế? | 0.846 |
| 7 | Bắp | Sao hai tai cậu chớp loạn như đèn hội vậy? | Sao hai tai cầu chấp loạn như đèn hồi vấy? | 0.6 |
| 9 | Cô bán bánh | Cháu nháy đèn kiểu này là muốn mua chịu nữa hả? | Sau nháy đèn kiểu này là muốn mua chịu nữa hả? | 0.909 |
| 13 | Na | Không cần chọn nữa. Mang bánh về nhà, hai hướng sẽ trùng nhau. | Không cần chọn nữa, mang bánh về nhà, hai hướng sẽ chủng nhau. | 0.923 |
| 17 | Tú | Hết rồi! Ý định về nhà và ăn bánh đã gặp nhau. | Hết rồi, ý định về nhà và ăn bánh đã gặp nhau. | 1.0 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE02-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
