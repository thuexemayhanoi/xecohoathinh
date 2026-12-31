# QA — XE15 "Cầu treo sợ độ cao" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/88/118/148/167s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe15
  `assets/nhac/NHAC-015…xe15.wav` loop crossfade + SFX kế thừa xe15 (SFX-057
  mở màn, SFX-058 luật cảnh 5, SFX-059 rắc rối cảnh 8, SFX-060 chốt cảnh 18)
  + sting NCH-003 gương phản chiếu vực + SFX synth (cầu cót két, gió thung
  lũng, còi/bíp xe, pô đoàn qua cầu, khăn che gương, thở phào, gặm cỏ nhồm
  nhoàm) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ
  giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio,
  không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/171s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; cầu co ôm mặt → luật nhìn qua mọi gương → che gương vẫn run vì gương trên mũ → ảnh đồng cỏ qua gương → cầu duỗi thẳng, đoàn qua → chốt cầu cúi gặm cỏ |
| Nhân vật Tú/Na/Bắp/Bác | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Bác tóc bạc + mũ bảo hiểm đỏ, Na kính + nơ hồng, Bắp áo cam. Cảnh đông người (8/18) nhân vật hơi chen |
| Gag cầu treo sợ độ cao | 8.0/10 | Cầu nhân hoá có mặt/bảng mặt giữa cầu, hai đầu co lên thành tay ôm mặt, mắt liếc xuống vực, mồ hôi + miệng run; gương xe chiếu "VỰC!" phát sáng đỏ kể cả 2 gương nhỏ trên mũ; ảnh đồng cỏ đổi hình trong gương, cầu hé mắt rồi duỗi thẳng; đầu cầu cúi xuống bãi cỏ gặm nhồm nhoàm, lá cỏ bay |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): cầu co/duỗi biến hình + rung theo mức sợ, Tú dắt xe tới, đoàn tới–lui lặp cảnh 8, đoàn chạy qua mặt cầu cảnh 13, mây dưới vực trôi, gió, lá cỏ bay, camera zoom/pan từng cảnh + máy rung cảnh 4/8, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Thung lũng: núi tuyết xa, vực sâu + sông uốn lượn dưới cầu, mây dưới vực, vách núi thông hai bờ, tháp/cáp cầu treo đỏ. Mặt cầu đôi lúc bị nhân vật tiền cảnh che một phần |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-015 loop + cót két/gió/còi/pô/gặm cỏ đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "CẦU TREO / SỢ ĐỘ CAO! / CO LÊN ÔM MẶT?!", Tú ngạc nhiên + xe trên mũ, mặt cầu hé mắt sợ sau lưng, gương "VỰC!", ảnh đồng cỏ, badge XE15, dòng "CHO CẦU NGẮM ĐỒNG CỎ QUA GƯƠNG!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE15.mp4`: 1080×1920 dọc, H.264, 30fps, 5.128 khung, 171.000s,
  58.015.724 byte (~56 MB; vẽ 540×960 @15fps = 2.564 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,06 LUFS**
  integrated, true peak −1,39 dBTP, LRA 3,6 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE15.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE15.jpg`: 1080×1920. `XE15-seo.json`: từ seo/XE15.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe15.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm cầu treo nhân hoá
  co/duỗi/gặm cỏ + gương vực/đồng cỏ + ảnh đồng cỏ + thung lũng.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Mặt cầu bị nhân vật tiền cảnh che kín, vực không thấy → nâng mặt cầu lên,
   mặt cầu đặt trên mặt cầu, mở rộng vực + sông, thu vách núi hai bờ.
2. Biển CẦU TREO bị xe/biển che chữ → bỏ biển, badge đã nói rõ.
3. Gương che khăn đè mặt Bắp, chữ "VỰC SÂU HUN HÚT!"/"NHẰM NHẰM!" tràn mép,
   đoàn cảnh 8 bị cắt mép phải → dời/thu các đạo cụ và chữ vào trong khung.
4. Ảnh đồng cỏ che mặt cầu cảnh 9–12, sổ đoàn đè người Tú cảnh 15, đầu cầu
   gặm cỏ bị Bắp che cảnh 18 → dời ảnh sang bên, hạ sổ, giãn nhóm sang trái.
5. Render đoạn đầu hỏng vì /tmp đầy (tmpfs 512MB) → chuyển scratch sang
   `hidden_files/xe15-work/`, render lại đủ 4 đoạn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Mặt cầu cảnh co ôm mặt chỉ hé một mắt (đúng gag) nhưng đôi lúc bị mũ Tú/bong
  bóng thoại che một phần; cảnh 8/18 nhân vật vẫn hơi chen; chữ "NHẰM NHẰM!"
  cảnh 18 nhỏ, nằm trên nền cỏ.
- File MP4 56 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE15-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (6), Bắp=Thái Sơn (3), Bác trưởng đoàn=Thiền Tâm Đức (3; đã chốt XE11, dùng lại XE14/XE15, kỳ vọng chững chạc chưa nghe). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe13_xe14_xe15.py` (+ đối chứng
  `thu_vai_phu_xe13_xe14_xe15.py`/`whisper_vai_phu_xe13_xe14_xe15.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE15-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe13_xe14_xe15.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE15.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.11 LUFS** integrated, true peak -1.41 dBTP,
  LRA 4.40 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 5.128 khung,
  171.000s, AAC 48kHz stereo, 58,016,317 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.770** (giữ dấu) / 0.863 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe13_xe14_xe15.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Cây cầu co hai đầu lên ôm mặt kìa! | Ừ, cây cầu có 2 đầu lên nó mặt kìa. | 0.600 |
| 2 | Na | Cầu treo này sợ độ cao. Nó đang nhìn xuống vực. | Câu chơi này sợ độ cao, nó đang nhìn xuống vực. | 0.818 |
| 3 | Bác trưởng đoàn | Cầu treo mà sợ độ cao thì đoàn qua kiểu gì đây? | Câu treo mà sợ độ cao thì đoàn quá kiểu gì đây? | 0.833 |
| 6 | Bắp | Hay mình bịt hết gương của cả đoàn lại? | Mày mình bịt hết, vương có cả đoàn lại. | 0.667 |
| 14 | Bác trưởng đoàn | Qua hết rồi, cảm ơn cây cầu dũng cảm! | Qua hết rồi, cảm ơn cây cầu dũng cảm. | 1.000 |
| 18 | Na | Cầu duỗi thẳng rồi cúi xuống gặm cỏ luôn rồi. | Câu dưới thẳng rồi cuối xuống gặm cỏ luôn rồi. | 0.700 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE15-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
