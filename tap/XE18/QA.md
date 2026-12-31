# QA — XE18 "Gió có số lùi" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/26/45/63/90/117/144/153s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe18-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 31/12/2026, xem mục cuối file)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe18
  `assets/nhac/NHAC-018…xe18.wav` loop crossfade + SFX kế thừa xe18 (SFX-069
  mở màn, SFX-070 luật cảnh 4, SFX-071 rắc rối cảnh 7, SFX-072 chốt cảnh 18)
  + SFX synth (gió ngược vù vù cao độ hạ dần, quạt quay, diều phành phạch,
  lá khô xào xạc, chổi quét, gió hút lá vào bao, bíp xe trên mũ, pop tóc giả)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ
  giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio,
  không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/156s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; khăn bay ngược/diều rơi → luật quạt lưu gió (bảng sơ đồ cảnh 4) → quay xuôi trả gió, lá bay ngược về sân → xả gió vào bao lá, sân sạch → chốt tóc giả của bác trong bao, tắt quạt |
| Nhân vật Tú/Na/Bắp/Bác | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc bay theo chiều gió, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Bác mũ bảo hiểm đỏ, cảnh 17–18 bỏ mũ đội tóc giả xám; Na kính + nơ hồng, Bắp áo cam, lũ trẻ thả diều. Cảnh đông người (17/18) hơi chen, Na bị Tú che một phần |
| Gag quạt gió có số lùi | 8.0/10 | Quạt mini gắn cạnh mũ quay ngược (cánh cam) / xuôi (cánh xanh ngọc) có vòng gió + nhãn QUAY NGƯỢC/QUAY XUÔI + thanh GIÓ LƯU cạn dần theo cảnh; khăn bay ngược về phía trước, diều rơi/lên theo chiều gió, lá khô bay ngược phủ sân, nón gió hút lá chui vào bao phồng dần, sân bóng loáng, tóc giả lôi từ bao đội lại cho bác |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): quạt quay đổi chiều giữa cảnh 6, diều rơi/bay lên, lá bay theo dòng + chui vào bao, đống lá lớn dần rồi biến mất, bao phồng, tóc giả bay đội lên đầu bác, khăn phấp phới, camera zoom/pan từng cảnh + máy rung cảnh 1/7, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 biến thể: đồng cỏ thả diều (đồi, cây, đường mòn, hoa), sân vừa quét (nhà mái ngói, hàng rào, vết chổi trên bê tông), góc sân có bao lá. Đống lá đôi lúc trông như ổ bánh mì nâu |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-018 loop + gió ngược/quạt/diều/lá/chổi/hút bao/bíp đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "GIÓ CÓ / SỐ LÙI! / QUẠT TRÊN MŨ PHÁT NGƯỢC?!", Tú ngạc nhiên + xe trên mũ + quạt quay ngược có nhãn, Na chỉ quạt, diều rơi, lá bay, badge XE18, dòng "DIỀU RƠI — LÁ BAY NGƯỢC VỀ SÂN!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE18.mp4`: 1080×1920 dọc, H.264, 30fps, 4.680 khung, 156.000s,
  64.830.839 byte (~62 MB; vẽ 540×960 @15fps = 2.340 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,04 LUFS**
  integrated, true peak −0,92 dBTP, LRA 2,8 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE18.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE18.jpg`: 1080×1920. `XE18-seo.json`: từ seo/XE18.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe18.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm quạt trên mũ đổi chiều
  + thanh gió lưu + khăn bay theo gió + diều/lá/bao lá/tóc giả + 3 bối cảnh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Đuôi khăn bay che mặt Tú, nhãn quạt + thanh GIÓ LƯU đè mắt → hạ khăn xuống
   ngực, đưa nhãn/gauge lên trên quạt.
2. Bảng luật cảnh 4 bị Tú/quạt che, chữ tràn mép phải khi camera zoom →
   thu bảng, dời Tú/Na, rút ngắn chữ.
3. Lũ trẻ + diều rơi cảnh 5 bị Bắp/Tú che; đống lá bẹp như đĩa; miệng bao lá
   không thấy → giãn người, diều rơi vẽ tiền cảnh, đống lá thành mô hai lớp,
   miệng bao to + lá thò ra.
4. Cảnh 13 bác bị bao che mặt, cảnh 15 trẻ bị che, cảnh 11 nón gió mờ,
   bong bóng thoại đè nhãn quạt cảnh 9/14 → thu/dời bao, giảm còn 2 trẻ,
   nón gió đậm, dời bong bóng.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Thanh GIÓ LƯU nhỏ, chữ chỉ đọc được ở khung đầy đủ; cảnh 17/18 nhân vật chen,
  Na bị che một phần; đống lá cảnh 8/9 hơi giống ổ bánh mì; bao lá trông như thùng xanh.
- File MP4 62 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE18-giong.mp4` (bản cũ `XE18.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 4.680 khung,
  156s, 64.830.071 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác trưởng đoàn=Thiền Tâm Đức (đã chốt XE11). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE18.json`
  (`assets/tts-thu/giong/XE18-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe17_xe18_xe19.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 1,743–4,186s,
  cửa sổ cảnh nên **không câu nào phải tăng tốc** (tempo=1,0, tràn 0s) — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe17_xe18_xe19.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file cuối **-14,08 LUFS** integrated,
  true peak -1,46 dBTP, LRA 3,90.
  volumedetect max -1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,871** (giữ dấu) / 0,921 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe17_xe18_xe19.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Khăn mình bay ngược, kéo đàn diều xuống đất kìa! | Ơ, khăn mình bay ngược kéo đàn diều xuống đất kìa. | 1,000 |
| 2 | Na | Quạt trên mũ của cậu đang quay ngược chiều. | quạt trên ngũ của cậu đang quay ngược chiều. | 0,889 |
| 5 | Bắp | Diều của lũ trẻ rơi hết rồi, chúng nó đang khóc kìa. | Điều của lũ trẻ rồi hết rồi. Chúng nó đang khóc kìa. | 0,833 |
| 8 | Bác trưởng đoàn | Sân bác vừa quét xong, lá lại về đầy sân rồi! | Sơn bác vừa quét xong, lá lại về đây sơn rồi. | 0,727 |
| 13 | Bác trưởng đoàn | Sân sạch hơn cả lúc bác quét, giỏi lắm các cháu. | Sần sạch hơn cả lúc bác quét, dõi lắm cắt cháu. | 0,727 |
| 17 | Bác trưởng đoàn | Ấy, tóc giả của bác! Gió ngược thổi bay lúc nào không biết. | ấy, cóc giả của bác, gió ngược thổi bay lúc nào không biết. | 0,923 |
| 18 | Na | Gió có số lùi, nhưng tóc giả thì không có số lùi đâu bác. | Gió có số lùi, nhưng tóc giả thì không có số lùi đâu bác. | 1,000 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE18-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
