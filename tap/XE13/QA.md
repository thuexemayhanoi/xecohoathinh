# QA — XE13 "Dốc trôi về sân nhà" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: giảm zoom camera
cắt nhân vật ở mép, cuộn thảm dốc đưa ra tiền cảnh to hơn, kính lão bà chủ
trong suốt thay mảng trắng đục, giãn bố cục cảnh 4/8/13/16/17/18, rút badge
tràn khung, thumbnail bỏ bắp ngô che má Tú + cuộn dốc ra trước), trích 8
khung từ MP4 cuối (`QA-contact8.jpg`, t=1.6/26.5/44.5/62.5/80.5/98.5/125.5/
152.5s) mở xem, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-013…xe13.wav` (loop crossfade, gain theo đoạn) + SFX
  synth (chân chống kêu tách, đất cuộn rì rào, suối xa, chim núi, nổ máy
  rev, nồi ngô pop, ván gỗ thốc, thảm dốc duỗi ra, xe trên mũ bíp, ăn ngô)
  + SFX kế thừa xe13 (SFX-049 mở màn ván/chân chống, SFX-050 luật neo mặt
  đường, SFX-051 rắc rối leo thang, SFX-052 chốt bán hết ngô) + sting
  NCH-017 lúc dốc về chỗ cũ + phụ đề đốt theo thoại kèm tên người nói + SRT
  riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo
  SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/157s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; dựng xe → dốc cuộn như thảm → quán + ruộng bậc thang xếp hàng trôi theo → kê ván tách neo → dốc duỗi về chỗ cũ → bà xin kéo nữa vì bán hết ngô |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ + xe vàng trên đỉnh); Na gỡ rối soi chân chống/kê ván, Bắp chỉ mê nồi ngô + ăn ngô |
| Bà chủ quán | 7.5/10 | Tóc bạc búi, kính lão trong suốt, áo đỏ cam + tạp dề, bám cột quán, giữ nồi ngô, bóng đèn ý tưởng cảnh 17 |
| Gag chân chống neo dốc + tấm ván | 7.5/10 | Thảm mặt đường cuộn sóng có cuộn xoắn ốc tiền cảnh, vệt sáng neo rung như dây thun từ chân chống, quán trượt xuống, ruộng nhích từng bậc, ván kê chuyển vệt sáng sang ván, dốc duỗi như thảm trải lại. Cuộn xoắn hơi giống bia ngắm khi đứng yên |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): thảm cuộn/duỗi thật, quán trượt, dắt xe leg-swing, nổ máy rung + khói + đường tốc độ, ngô sắp đổ, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: bản trên núi (nhà sàn, ruộng bậc thang, biển BẢN TRÊN NÚI), dốc về bản (cột mốc 13), sân quán nước (gạch sân, chậu hoa) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÀ CHỦ QUÁN), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-013 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "DỐC TRÔI VỀ SÂN NHÀ?! KÉO CẢ QUÁN NGÔ", Tú ngạc + xe trên mũ, bà chủ + quán, cuộn dốc tiền cảnh, ván kê + vệt sáng neo, badge XE13, dòng "CHÂN CHỐNG NEO CẢ CON DỐC!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE13.mp4`: 1080×1920 dọc, H.264, 30fps, 4.710 khung, 157.000s,
  67,5 MB (70.756.657 byte; vẽ 540×960 @15fps = 2.355 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,03 LUFS** integrated, true peak −1,45 dBTP, LRA 2,7
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE13.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE13.jpg`: 1080×1920. `XE13-seo.json`: từ seo/XE13.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe13.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig bà chủ quán
  (búi tóc/kính lão/tạp dề), thảm dốc cuộn xoắn ốc, vệt sáng neo, chân
  chống + tấm ván, quán nước trượt, nồi/bắp ngô, ruộng bậc thang nhích bậc.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Zoom camera cắt nhân vật/badge ở mép khung → giảm zoom, kéo nhân vật
   vào trong, rút ngắn badge cảnh 7/8/9/16.
2. Cuộn thảm dốc nhỏ, bị xe che → đưa ra tiền cảnh, bán kính ~100, vẽ sau xe.
3. Kính lão bà chủ thành mảng trắng đục che mắt → fill trong suốt, chỉ viền.
4. Cảnh 8/13/16/17/18 đông, quán bị người che, biển HẾT NGÔ bị tay che →
   giãn vị trí, nâng quán lên nền sau, dời biển.
5. Thumbnail bắp ngô dính má Tú, cuộn dốc bị bà che → bỏ ngô, cuộn dốc vẽ
   tiền cảnh sau bà, Tú đổi pose chỉ tay.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cuộn xoắn ốc của thảm dốc khi đứng yên hơi giống bia ngắm/bánh xe phụ;
  chuyển động cuộn + badge + vệt sáng neo làm rõ gag khi xem thật.
- Cảnh 8 bốn nhân vật vẫn chật, cảnh 14 Tú dắt xe đi ngang che Na thoáng qua.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE13-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (6), Bắp=Thái Sơn (2), Bà chủ quán=Quỳnh Anh (4; Nữ·Bắc·đọc truyện, thử đối chứng cảnh 4 Whisper 0,615/0,769 > Ngọc Linh 0,538/0,615 > Thục Đoan 0,385/0,538; trùng preset Cô bán bánh XE02/Cô bán hàng XE04/Bà hàng xóm XE05 nhưng khác tập/vai, tuổi giọng chưa nghe). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe13_xe14_xe15.py` (+ đối chứng
  `thu_vai_phu_xe13_xe14_xe15.py`/`whisper_vai_phu_xe13_xe14_xe15.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE13-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe13_xe14_xe15.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE13.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.11 LUFS** integrated, true peak -1.46 dBTP,
  LRA 4.60 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 4.710 khung,
  157.000s, AAC 48kHz stereo, 70,752,899 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.906** (giữ dấu) / 0.919 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe13_xe14_xe15.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Cả con dốc đang cuộn về phía bánh xe kìa! | Ừ, cả con giúp đang cuộn về phía bánh xe kìa. | 0.818 |
| 2 | Na | Chân chống neo được mặt đường vào xe. Cậu vừa neo cả con dốc. | Trân chống neo được mặt đường vào xe, cậu vừa neo cả con dốc. | 0.929 |
| 4 | Bà chủ quán | Cháu kéo dốc đi đâu thế, quán của bà ở trên dốc đấy! | Chào kéo dốc vi đau thế, quán của bà ở trên dốc đấy. | 0.769 |
| 7 | Bắp | Kéo thêm quán nước về bản thì tiện, khỏi đi xa mua ngô. | Kéo thêm quán nước về bản thì tiện khỏi đi xa mua ngô. | 1.000 |
| 13 | Bà chủ quán | Quán của bà về đúng chỗ rồi, ngô vẫn còn nguyên! | Quán của bà về đúng chỗ rồi, ngô vẫn còn nguyên. | 1.000 |
| 18 | Na | Bà xin kéo thêm lần nữa vì bán hết ngô rồi kìa Tú. | Bà xin kéo thêm lần nữa vì bán hết nô rồi kìa tú. | 0.923 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE13-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
