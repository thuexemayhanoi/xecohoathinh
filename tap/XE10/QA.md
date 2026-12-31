# QA — XE10 "Chìa khóa chọn khách" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục: tán ô
vòm cong thay tam giác nhọn, giãn nhân vật, xe vàng ra trước, bà cụ vẽ
giữa nhóm dưới ô), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/88/118/148/167s) mở xem, ffprobe đếm khung, loudnorm đo
lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-010…xe10.wav` (loop crossfade, gain theo đoạn) + SFX
  synth (chìa leng keng, xe bíp, mưa rào, lau xe, ngửi/ăn bánh, ô bung,
  xe lăn lại núp ô) + SFX kế thừa xe10 (SFX-037 mở màn ô bà cụ, SFX-038
  luật chìa chọn khách, SFX-039 mưa leo thang, SFX-040 chốt cả bãi núp ô)
  + sting NCH-008 + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/172s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chìa rúc túi bà → thi chăm xe thua → hồi tưởng bà che ô cho xe vàng → bà trao chìa → mưa, cả bãi xe núp ô bà |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ + xe vàng trên đỉnh); Na gỡ rối chỉ xe/giải thích luật, Bắp chỉ ngửi bánh + núp ô |
| Bà cụ + Khách thuê xe | 7.5/10 | Bà tóc bạc búi, kính lão, áo bà ba tím mận, túi áo nơi chìa rúc, gậy chống, ô lớn; khách áo xanh dương xòe tiền, lau xe, nhận chìa hai tay, che áo mưa cho xe |
| Gag chìa khóa + ô bà cụ | 8.0/10 | Chìa vàng có mắt bay vào túi bà, lắc đầu từ chối tiền, rúc sâu khi bị dỗ, ló ra rồi trốn, phát sáng ấm trong túi, trao tay ngoan ngoãn; ô bung che cả nhóm, xe khắp bãi tự lăn lại xếp vòng bíp cảm ơn |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): chìa bay theo cung, khăn lau xoay, mưa rơi/vũng nước gợn, nhóm chạy núp ô, xe lăn vào vòng, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: bãi xe + bảng móc chìa, góc mái che, quầy bãi xe trời mưa tối dần + mây đen |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÀ CỤ/KHÁCH THUÊ XE), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-010 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "CHÌA KHÓA CHỌN KHÁCH?! RÚC VÀO TÚI BÀ", Tú ngạc + xe trên mũ, bà cụ dưới ô, chìa vàng có mắt, xe vàng, mưa, badge XE10, dòng "CẢ BÃI XE NÚP Ô BÀ!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE10.mp4`: 1080×1920 dọc, H.264, 30fps, 5.160 khung, 172.000s,
  63,3 MB (vẽ 540×960 @15fps = 2.580 khung duy nhất, scale lanczos,
  nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,03 LUFS** integrated, true peak −1,62 dBTP, LRA 2,6
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE10.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE10.jpg`: 1080×1920. `XE10-seo.json`: từ seo/XE10.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe10.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig bà cụ
  (búi tóc/kính lão/túi áo/gậy), chìa khóa có mắt, ô vòm cong bung,
  mưa/vũng nước, bong bóng hồi tưởng, xe nhuộm màu lăn vòng quanh ô.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Tán ô vẽ thành tam giác nhọn che mặt → vẽ lại vòm cong 6 múi xen kẽ.
2. Búi tóc bà như gương trán, kính che mắt → búi lệch sau đầu vẽ trước
   người, kính nhỏ/nhạt hơn.
3. Nhân vật sát mép bị cắt, xe vàng bị người che, tiền/chìa đè mặt →
   thu nhỏ/giãn vị trí, xe vàng đưa ra trước giữa khung, dời đạo cụ.
4. Cảnh 15 áo mưa hình thoi như diều → hình thang phủ xe; cảnh 16–18
   bà bị nhóm che → vẽ bà sau cùng giữa nhóm trước tán ô; thumbnail ô
   che mặt bà/Tú → nâng tán ô, đổi hướng chìa.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Kính lão bà cụ hơi đục, mắt sau kính mờ; hồi tưởng cảnh 10 bà mini
  trong bong bóng hơi chật, badge + phụ đề đã nói rõ.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE10-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (5 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (1), Bà cụ=Ngọc Linh (4; Nữ·Bắc·kể chuyện, thử đối chứng cảnh 2 Whisper 0,818 = Quỳnh Anh = Thục Đoan, chọn Ngọc Linh vì phong cách kể chuyện/Bắc, tuổi giọng chưa nghe), Khách thuê xe=Quốc Tuấn (3; Nam·Bắc·tự nhiên, thử đối chứng cảnh 4 Whisper 0,900/1,000 > Xuân Vĩnh 0,900/0,900 > Phạm Tuyên 0,700). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe09_xe10_xe11.py` (+ đối chứng
  `thu_vai_phu_xe09_xe10_xe11.py`/`whisper_vai_phu_xe09_xe10_xe11.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE10-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe09_xe10_xe11.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE10.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.08 LUFS** integrated, true peak -1.30 dBTP,
  LRA 4.50 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 5.160 khung,
  172.000s, AAC 48kHz stereo, 66,379,498 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.760** (giữ dấu) / 0.833 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe09_xe10_xe11.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Chìa khóa tự rúc vào túi bà cụ kìa! | Hơ, xìa khóa tự dúc vào túi bà cụ kìa. | 0.700 |
| 2 | Bà cụ | Ủa, cái gì kêu leng keng trong túi bà thế này? | Ủa? Cái gì kêu lên kèng trong túi mà thế này? | 0.727 |
| 3 | Na | Chìa này chọn khách: nó chỉ theo người từng chăm sóc chiếc xe. | Chiều nay chọn khách, nó chỉ theo người từng chăm sóc trước xe. | 0.769 |
| 4 | Khách thuê xe | Tôi trả giá cao nhất, đưa chìa cho tôi đi! | Ôi chả giá cao nhất, đưa chia cho tôi đi. | 0.700 |
| 8 | Bắp | Hay chìa thích mùi bánh trong túi bà? Mình cũng thích. | Ngày chia thích mùi bánh trong túi bà, mình cũng thích. | 0.818 |
| 10 | Bà cụ | Mỗi hôm trời mưa, bà đều che ô cho nó khỏi ướt yên. | Mỗi hôm trời mưa, ba điều che ô cho nó khỏi ướt yên. | 0.846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE10-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
