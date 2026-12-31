# QA — XE11 "Con đèo bị tuột khóa kéo" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/67/85/103/130/157s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe11
  `assets/nhac/NHAC-011…xe11.wav` loop crossfade + SFX kế thừa xe11 (SFX-041
  mở màn khóa kéo, SFX-042 luật kích hoạt, SFX-043 rắc rối leo thang cảnh 12,
  SFX-044 chốt hài cảnh 18) + SFX synth (khóa kéo xoẹt + răng khóa tách, gió
  đèo, núi rung, còi đoàn hai sườn, bíp xe trên mũ cảnh 5, bụng Bắp réo ọt ọt,
  dây kéo cót két, pô xe đoàn, tiếng hét/vọng túi áo) + phụ đề đốt theo thoại
  kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có
  TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/161s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; đèo tách đôi → luật răng khóa → núi nóng kéo phanh áo → đoàn chia hai sườn → vực mây → quán ăn bên kia → định nhảy qua → móc kéo khổng lồ → ghép từng răng (nóng tụt lại cảnh 12) → răng cuối → qua đèo chậm → trạm xăng trong túi áo |
| Nhân vật Tú/Na/Bắp/Bác trưởng đoàn | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Bác tóc bạc + ria + mũ bảo hiểm đỏ, Na kính + nơ hồng, Bắp áo cam. Cảnh đông người (4/14/15) nhân vật hơi chen |
| Gag áo núi khóa kéo | 8.0/10 | Hai sườn núi = hai vạt áo có cổ áo/túi áo/đường đèo chữ chi, 11 hàng răng khóa phát sáng, móc kéo đỏ trượt thật theo độ tách, khe mây giữa hai sườn, mặt núi nóng (má đỏ/sóng nhiệt) → cười, dây móc kéo xe, quán ăn + mùi bay, trạm xăng tí hon trong túi áo |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): khe khóa tách/ghép thật theo thời gian, móc kéo trượt, mây thung lung trôi, gió/sóng nhiệt, Tú lấy đà chạy, cả đoàn kéo dây nhún nhịp, Bắp chạy tới quán, đoàn xe chạy qua đèo vạch đường trôi, camera zoom/pan từng cảnh + máy rung cảnh 3/12, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Đèo Mây hai sườn đông/tây (biển SƯỜN ĐÔNG/SƯỜN TÂY theo JSON), đỉnh tuyết xa, đường chữ chi + thông, quán ăn sườn bên kia, le đường cỏ + mặt đường. Biển đèo đôi lúc bị nhân vật che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÁC TRƯỞNG ĐOÀN), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-011 loop + khóa kéo/răng tách/gió/còi/bụng réo/pô đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "CON ĐÈO / TUỘT KHÓA KÉO! / ÁO NÚI TÁCH ĐÔI?!", Tú ngạc nhiên + xe trên mũ, hai sườn răng khóa tách, mặt núi nóng, Na/Bắp, badge XE11, dòng "KÉO KHÓA GHÉP ĐƯỜNG ĐÈO!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE11.mp4`: 1080×1920 dọc, H.264, 30fps, 4.830 khung, 161.000s,
  56.161.811 byte (~54 MB; vẽ 540×960 @15fps = 2.415 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,19 LUFS**
  integrated, true peak −1,36 dBTP, LRA 6,3 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE11.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE11.jpg`: 1080×1920. `XE11-seo.json`: từ seo/XE11.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe11.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm núi áo khoác hai vạt + răng/móc khóa kéo + dây móc kéo
  + mặt núi nóng/cười + quán ăn/mùi bay + trạm xăng túi áo.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Quán ăn bị nhân vật che ở cảnh 6/11/15 → nâng quán lên sườn, thu cỡ, giãn nhân vật.
2. Vòng tay móc kéo đen như lỗ hổng ở cảnh 14–18 → tô kim loại sáng + lỗ trắng.
3. Bong bóng thoại cảnh 18 bị cắt chữ → rút ngắn câu, tăng cỡ chữ.
4. Chữ "TÁCH!"/"XOẸT…" đè mặt/mũ nhân vật → dời lên cao sang phải.
5. Cảnh 14 bốn nhân vật chen mặt → giãn, thu cỡ; thumbnail tay kéo Tú che cả khung → đổi pose chỉ tay, giãn Na/Bắp.
6. Biển "QUÁN ĂN" tràn khung biển → giảm cỡ chữ.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (4/14/15/16) nhân vật vẫn hơi chen; bong bóng cảnh 18 bị xe trên mũ Tú che chữ đầu một phần; biển tên đèo bị nhân vật che ở vài cảnh.
- File MP4 54 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE11-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (6), Bắp=Thái Sơn (2), Bác trưởng đoàn=Thiền Tâm Đức (4; Nam·Bắc·kể chuyện, thử đối chứng cảnh 3 Whisper 0,917 > Thiện Minh 0,833 > Thanh Bình 0,750; trùng preset Chủ tiệm XE07–XE09 nhưng khác tập/vai, kỳ vọng chững chạc chưa nghe). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe09_xe10_xe11.py` (+ đối chứng
  `thu_vai_phu_xe09_xe10_xe11.py`/`whisper_vai_phu_xe09_xe10_xe11.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE11-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe09_xe10_xe11.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE11.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.05 LUFS** integrated, true peak -1.45 dBTP,
  LRA 5.60 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 4.830 khung,
  161.000s, AAC 48kHz stereo, 56,162,553 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.778** (giữ dấu) / 0.896 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe09_xe10_xe11.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Đường đèo tách đôi như áo khoác kìa! | Ờ, đường đeo tách đôi như áo khoác kìa. | 0.778 |
| 3 | Bác trưởng đoàn | Núi nóng quá nên kéo phanh áo ra cho mát đấy mà. | Lúi nóng quá nên kéo phần áo rại cho mắt đấy mà. | 0.667 |
| 5 | Na | Không qua được đâu, hai sườn cách nhau cả thung lũng mây. | Không qua được đâu, hai xường cách nhau cả thùng lỗng mây. | 0.750 |
| 6 | Bắp | Bên kia có quán ăn, bên này chỉ có gió. Mình chọn nhầm sườn rồi. | Bên kia có quán ăn, bên này chỉ có gió. Mình trọn nhằm xương rồi. | 0.800 |
| 14 | Bác trưởng đoàn | Răng cuối cùng, cả đoàn cùng kéo nào! | rằng cuối cùng, cả đoạn cùng kéo nào. | 0.750 |
| 18 | Na | Núi vừa hỏi gì thế Tú? Nghe như tiếng vọng trong túi áo. | Núi vừa hỏi gì thế tú, nghe như kiếm vọng trong túi áo. | 0.923 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE11-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
