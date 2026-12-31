# QA — XE04 "Đội nhầm mũ xe giao hàng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/88/107/134/163s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-004…xe04.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (máy in tem rè rè, máy quét bíp, băng keo xoẹt, nhảy lò cò, xe nổ máy kéo
  trượt, bút gạch/viết địa chỉ, ký nhận, mở gói bật ra, còi xe) + SFX kế thừa
  xe04 (SFX-013 mở màn máy in tem, SFX-014 luật đóng gói, SFX-015 rắc rối leo
  thang, SFX-016 chốt đã giao) + phụ đề đốt theo thoại kèm tên người nói + SRT
  riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/166s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; đội nhầm mũ giao hàng → luật đóng gói thứ dưới bánh → địa chỉ đỉnh núi → đổi địa chỉ tiệm cạnh nhà → kéo trượt qua phố cổ → ký nhận mở gói → trả mũ, đội lại mũ xe vàng |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt khi đội lại mũ xe vàng cuối tập; lúc đội nhầm là mũ cam giao hàng + xe giao hàng mini thùng GIAO HÀNG trên đỉnh, người quấn băng keo chéo, tem trên trán/ngực; Na gỡ rối gạch địa chỉ/viết địa chỉ mới/ký thay, Bắp dán tem hàng dễ vỡ |
| Anh giao hàng + Cô bán hàng | 7.5/10 | Đồng phục xanh lá + mũ GIAO đọc tem chỉ núi; cô bán hàng áo hồng + tạp dề TIỆM mở gói, cầm mũ lắc đầu |
| Gag đóng gói + tem | 8.0/10 | Tia quét mã đỏ xuống áo, băng keo quấn thêm vòng, dải tem in liên tục, tem bay như lá, tem GIAO GẤP, gạch ĐỈNH NÚI XA viết TIỆM CẠNH NHÀ, phiếu ký nhận, tem cuối ĐÃ GIAO THÀNH CÔNG |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): tem bay, quấn băng keo dần, nhảy lò cò, kéo trượt nền phố cuộn + vệt tốc độ, bút gạch/viết, mở gói Tú bật ra, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: phố cổ nhà ống vàng + đèn lồng + núi xa, vỉa hè phố cổ cột đèn, cửa tiệm cạnh nhà biển TIỆM CẠNH NHÀ + mái hiên sọc |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm ANH GIAO HÀNG/CÔ BÁN HÀNG), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-004 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "ĐỘI NHẦM MŨ XE GIAO HÀNG / BỊ ĐÓNG GÓI?!", Tú ngạc quấn băng keo + xe giao hàng quét mã trên mũ, Bắp + thùng HÀNG DỄ VỠ, badge XE04, dòng "NGƯỜI NHẬN: ĐỈNH NÚI XA?!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE04.mp4`: 1080×1920 dọc, H.264, 30fps, 4.980 khung, 166.000s, 54,3 MB
  (vẽ 540×960 @15fps = 2.488 khung duy nhất + đệm khung cuối, scale lanczos,
  nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,02 LUFS**
  integrated, true peak −1,43 dBTP, LRA 3,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE04.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE04.jpg`: 1080×1920. `XE04-seo.json`: từ seo/XE04.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe04.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py + Stage của render_xe03.py, thêm rig mũ giao hàng cam + xe
  giao hàng mini thùng hàng/máy quét, băng keo quấn chéo, tem vận đơn/mã vạch,
  thùng giấy, cuộn băng keo, bút đổi địa chỉ.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Xe giao hàng trên mũ rời rạc (thùng/bánh/thân tách nhau), chữ GIAO HÀNG bị
   cắt → vẽ lại thân liền khối, bánh đè lên thân, thu nhỏ chữ thùng.
2. Băng keo như ván gỗ ngang, tem trán che mắt → băng keo mỏng nghiêng chéo
   trong hơn, tem trán nhỏ lệch trái trên lông mày.
3. Tem bay che mặt, tem HÀNG DỄ VỠ/GIAO GẤP/phiếu ký nhận che mặt nhân vật →
   tem bay đẩy ra hai bên, các tem lớn dịch xuống thân/sang phải.
4. Anh giao hàng chồng Tú cảnh 9/12, nhân vật phụ sát mép cảnh 13 → giãn vị trí.
5. Tạp dề cô bán hàng trắng trơn như biển trống, mũ giao hàng cầm tay che mặt
   cô cảnh 17 → thêm chữ TIỆM, thu nhỏ/dịch mũ cầm tay.
6. Badge cảnh đè xe trên mũ → nâng badge; thumbnail xe/tem che mặt → Tú nhỏ
   và thấp hơn, bỏ badge HÀNG DỄ VỠ trùng thùng.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Chữ GIAO HÀNG trên thùng xe mini đôi lúc bị badge/tiêu đề che một phần
  (thumbnail và tem lớn đã nói rõ); tem cuối cảnh 18 lúc đang rơi lướt qua
  thân Tú; tay Bắp lướt qua mép tem HÀNG DỄ VỠ cảnh 8.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE04-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (6), Bắp=Thái Sơn (1), Anh giao hàng=Phạm Tuyên (3;
  Nam·Bắc·tự nhiên, thử đối chứng cảnh 5 Whisper 0,923 > Quốc Tuấn 0,846 > Xuân Vĩnh 0,692;
  cùng preset Thợ cắt tóc XE01), Cô bán hàng=Quỳnh Anh (2; Nữ·Bắc·đọc truyện, thử đối chứng
  cảnh 15 Whisper 1,000 = Thục Đoan 1,000 > Ngọc Linh giữ dấu 0,700/bỏ dấu 1,000; chọn
  Quỳnh Anh vì mô tả đã rõ, cùng preset Cô bán bánh XE02; wav đối chứng
  `assets/tts-thu/giong/thu-vai-phu/`). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe04_xe05.py`, wav từng câu
  `assets/tts-thu/giong/XE04-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn 0s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe04_xe05.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE04.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.08 LUFS** integrated, true peak -1.44 dBTP,
  LRA 4.70 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps, 4.980 khung,
  166,000s, AAC 48kHz stereo, 56,968,353 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.873** (giữ dấu) / 0.926 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe04_xe05.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Sao người mình quấn đầy băng keo thế này?! | Ờ, sao người mình quấn đề ban kéo thế này? | 0.6 |
| 2 | Na | Cậu đội nhầm mũ xe giao hàng rồi. Xe trên mũ kia không phải xe của cậu. | Cậu độ nhẩm mũ xe giao hàng rồi, xe trên mũ kia không phải xe của cậu. | 0.882 |
| 5 | Anh giao hàng | Ai đặt gói hàng này vậy? Người nhận ở tận đỉnh núi cơ! | Ai đặt gói hàng này vậy? Người nhận ở tận đỉnh núi cơ. | 1.0 |
| 8 | Bắp | Gói hàng này còn biết kêu đói nữa, chắc hàng dễ vỡ. | Nói hàng này còn biết kêu đói nữa, chắc hàng dễ vỡ. | 0.917 |
| 15 | Cô bán hàng | Ủa, chị đâu có đặt gói hàng to thế này? | Ồ, chị đâu có đặt gói hàng to thế này. | 0.9 |
| 18 | Na | Bài học hôm nay: mũ nào cũng có luật của nó, đội thử cũng phải đọc kỹ. | Bài học hôm nay, mũ nào cũng có luật của nó, đội thử cũng phải đọc ký. | 0.941 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE04-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
