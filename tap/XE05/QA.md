# QA — XE05 "Xe bé bằng hạt đỗ" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/28/48/68/88/118/138/168s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe05
  `assets/nhac/NHAC-005…xe05.wav` + `NHAC-055…xe05.wav` luân phiên loop
  crossfade + SFX kế thừa xe05 (SFX-017 mở màn kính lúp soi xe, SFX-018 luật
  kích hoạt, SFX-019 rắc rối leo thang, SFX-020 chốt hài) + nhạc chuyển
  NCH-023 + SFX synth (còi bíp cao/yếu khi xe bé bằng hạt đỗ, trầm dần khi xe
  to như xe thật; pop phóng to/thu nhỏ đúng từng nhịp "bé tí"/khoe vừa; hơi
  thì thầm, vải lều rách, mái lều sụp, thud đáp mũ, bước chân Bà, trượt nhỏ
  lại cuối tập) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại
  audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/173s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe hạt đỗ → hồi tưởng khoe to nhỏ dần → bảng luật → chê "bé tí" xe lớn từng nhịp xuyên mái lều → khoe vừa đủ thu về cỡ mũ, đáp xuống → Bà khen "to rồi" → Tú nhỏ lại trong quần |
| Nhân vật Tú/Na/Bắp/Bà | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + chỏm tóc, không che mặt); Na kính lúp/bảng luật/thước đo, Bắp ôm bánh, Bà búi tóc bạc + kính + túi xách đi qua cổng. Cảnh 18 Tú bé bị Na/Bắp che một phần, chỉ mũ/chỏm/xe thò rõ trên quần |
| Gag cỡ xe theo luật | 8.0/10 | Rig tách Tú/mũ/xe, xe scale 0.10× (hạt đỗ, có hạt đỗ thật so cỡ + vòng kính lúp phóng to vẫy gương) → 0.20/0.36/0.62/1.05/1.45/1.85/2.25/2.60/2.95/3.10× xuyên lều → thu dần 2.55→1.00× đáp gọn lên mũ; pop + vòng sáng + bíp đổi cao độ theo cỡ từng nhịp |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): xe nảy pop từng nhịp luật, Tú loạng choạng ôm xe to, lều rách flap bay rồi sụp, xe lơ lửng nín thở rồi đáp, Tú thu nhỏ trong quần, Bắp/Bà đi vào có bước chân, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Sân nhà (nhà mái ngói, hàng rào, cây, chậu hoa), lều vải sọc cảnh 7–12 rách/sụp đúng action, cổng "SÂN NHÀ TÚ" cảnh 13–18. Biển cổng đôi lúc bị badge che một phần; lều cảnh 7 bị xe to che đỉnh |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÀ HÀNG XÓM), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-005/055 loop + SFX đúng hành động, bíp theo cỡ xe. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "XE BÉ BẰNG HẠT ĐỖ! / KHOE TO LÀ NHỎ LẠI?", Tú ngạc xe hạt đỗ phát sáng trên mũ + hạt đỗ so cỡ, kính lúp phóng to xe, Na chỉ tay, badge XE05, dòng "CHÊ NHỎ THÌ XE TO GẤP ĐÔI!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE05.mp4`: 1080×1920 dọc, H.264, 30fps, 5.190 khung, 173.000s,
  68.525.448 byte (~66 MB; vẽ 540×960 @15fps = 2.595 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,02 LUFS**
  integrated, true peak −1,24 dBTP, LRA 3,4 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE05.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE05.jpg`: 1080×1920. `XE05-seo.json`: từ seo/XE05.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe05.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm rig Tú/mũ/xe tách scale theo luật + kính lúp/hạt đỗ/
  bảng luật/lều rách-sụp/thước đo/Bà hàng xóm/quần khổng lồ cuối tập.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Glow xe vẽ alpha không blend thành đĩa vàng đặc che xe → vẽ overlay
   alpha_composite, thu nhỏ vòng sáng.
2. Badge cảnh 8–10/12–14 bị xe to che → dời badge lên trên xe; xe hạ thấp
   gần mũ hơn (bớt lift).
3. Bong bóng hồi tưởng cảnh 3: xe/chữ chồng nhau, chữ đáy bị cắt → giãn
   khoảng, tăng cỡ xe, rút "TO NHẤT!" thành "TO!".
4. Bảng luật cảnh 4 bị bubble bíp + đầu Tú che chữ → dời bảng/bubble.
5. Mái lều sụp cảnh 11 che nửa khung + badge → drape nông lại, badge dời lên.
6. Cảnh 18 Tú bị quần khổng lồ + Na/Bắp che kín → nâng Tú, thu quần, dời
   Na/Bắp ra hai bên, bubble cao hơn; mũ/chỏm/xe thò rõ.
7. Thumbnail chữ chồng dấu hai dòng đầu + xe kính lúp chìm trên cây → giãn
   dòng, thêm đĩa kính sáng sau xe.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Xe hạt đỗ cảnh 1–4 rất nhỏ trên mũ (đúng gag) — phải nhìn vòng sáng/hạt đỗ
  so cỡ/kính lúp mới rõ; nhãn "hạt đỗ" cảnh 2 sát tóc Na.
- Biển "SÂN NHÀ TÚ" cảnh 13–18 bị badge/arch che một phần chữ đầu.
- File MP4 66 MB (crf 17); muốn nhẹ hơn nén lại crf 19–20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE05-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (7 câu), Na=Ngọc Huyền (7), Bắp=Thái Sơn (3), Bà hàng xóm=Quỳnh Anh (1;
  Nữ·Bắc·đọc truyện, thử đối chứng cảnh 17 Whisper 1,000 > Đoan Trang 0,800 > Ngọc Linh
  0,700; tuổi giọng chưa nghe; wav đối chứng `assets/tts-thu/giong/thu-vai-phu/`). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe04_xe05.py`, wav từng câu
  `assets/tts-thu/giong/XE05-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn 0s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe04_xe05.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE05.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.10 LUFS** integrated, true peak -1.44 dBTP,
  LRA 4.60 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps, 5.190 khung,
  173,000s, AAC 48kHz stereo, 68,525,346 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.767** (giữ dấu) / 0.843 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe04_xe05.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Xe trên mũ của mình đâu mất rồi?! | Ơ, xe trên mũ của mình đã mất rồi | 0.889 |
| 4 | Na | Luật rõ rồi: mỗi lần khoe xe to, xe nhỏ đi một nửa. Chê nhỏ thì ngược lại. | Lượt gió rồi, mỗi lần khuê xe to, xe nhỏ đi một nửa. Che nhỏ thì ngược lại. | 0.778 |
| 7 | Bắp | Wow, xe lớn nhanh như bánh nở trong lò vậy! | Sợ lớn nhanh như bánh nở trong lo vệ | 0.632 |
| 13 | Tú | Xe mình xinh xắn, chạy êm, ai nhìn cũng thích. | Xe mình sinh sắn, chạy em, ai nhìn cũng thích. | 0.7 |
| 17 | Bà hàng xóm | Thằng Tú này to rồi nhỉ, lớn tướng rồi đấy! | Thằng tú này to rồi nhỉ, lợn tướng rồi đấy. | 0.9 |
| 18 | Na | Bà khen cậu to... luật lại chạy rồi Tú ơi! | Bà khênh cậu to, luất lại chạy rồi tụi ơi. | 0.7 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE05-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
