# QA — XE06 "Khách thuê xe là một cái bóng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 20 cảnh trước render (2 vòng, sửa lỗi giữa 2 vòng),
trích 8 khung từ MP4 cuối (`QA-contact8.jpg`, t=2/26/52/77/94/111/137/160s)
mở xem, mở xem thumbnail, ffprobe, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10. Engine riêng
`engine/render_xe06.py` tái dùng `tu.py` (Tú+mũ+xe) và `chars.py` (Na/Bắp);
khách bóng/bóng xe/gà trống/dãy ô/quầy thuê xe vẽ riêng trong engine XE06.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Kiểm nhanh 30/12/2026: không có TTS Việt local trên máy —
  espeak-ng/espeak/piper/festival/flite đều không có binary;
  torch/onnxruntime/piper/edge-tts/TTS/vieneu đều không có module.
  Không cài lớn theo chỉ đạo (XE01 đã thử edge-tts free, bị proxy chặn SSL).
- Không dùng giọng beep/formant giả thoại. Bản này có nhạc nền + tiếng động
  synth + phụ đề đốt theo thoại (kèm tên người nói) + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 20 câu theo SRT,
  mux lại audio, không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối + stills 20 cảnh)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 20 cảnh/164s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; luật "xe chỉ chạy vùng tối nối liền" thể hiện bằng mảng tối/dải tối phát sáng viền, nắng chia mảng cảnh 6, cầu ô cảnh 10–14, chốt ghi sổ + xe trên mũ bíp cảnh 20 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt, đội mũ xanh ngọc + xe tay ga trên đỉnh mũ suốt tập, không che mặt |
| Na / Bắp | 7.5/10 | Na kính tròn + nơ hồng, ghi sổ/nghiêng ô/kéo Bắp; Bắp áo cam chìa bánh cảnh 17–18 |
| Khách bóng + bóng xe | 8.0/10 | Silhouette đen mũ quả dưa + nơ trắng, mắt/miệng trắng đổi biểu cảm; bóng xe viền xanh ngọc, trục bánh quay, co ro/rung khi kẹt nắng, cuộn thảm cảnh 15, tan vào góc tối cảnh 19 |
| Gà trống + bóng gà | 7.5/10 | Gà đi/mổ/ưỡn ngực/gáy "Ò Ó O!", bóng gà trên mặt đường che đường tối cảnh 11–13; bóng gà chưa thật nổi trên dải tối |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): chạy/vẫy/co ro/bung ô từng chiếc/phóng xe lia máy/zoom-pan thật từng cảnh, mặt trời dịch theo giờ, vệt nắng bò. Nhịp 15fps hơi giật nhẹ ở cú phóng nhanh |
| Bối cảnh quầy thuê xe | 8.0/10 | Biển "CHO THUÊ XE MÁY", mái hiên sọc tạo mảng tối, khe cửa, quầy + sổ, xe thật đậu sân/phơi nắng cảnh 16, giá ô góc quầy |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (khách bóng xanh ngọc), đọc rõ; SRT 20 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc synth đổi tâm trạng 10 đoạn (rờn rợn vui mở đầu, dồn khi phóng xe, căng khi kẹt nắng, xiếc đoạn gà) + SFX đúng hành động (tiền sột soạt, ve trưa, phanh két, ô bung phành phạch, gà cục tác/gáy, máy bóng trầm, tay xuyên bóng "phụt", còi bíp). Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn, Tú ngạc nhiên cầm tiền, khách bóng + bóng xe rõ, gà trống góc dưới, không che mặt |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE06.mp4`: 1080×1920 dọc, H.264, 30fps, 4.920 khung, 164.000s, 65 MB
  (vẽ 540×960 @15fps = 2.460 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14.01 LUFS**
  integrated, true peak −1.34 dBTP, LRA 5.3 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE06.srt`: 20 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE06.jpg`: 1080×1920. `XE06-seo.json`: từ seo/XE06.json, chapters đủ 20 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.

## Lỗi đã phát hiện khi mở xem stills và đã sửa
1. Tán ô vẽ thành múi mỏng như nan hoa → vẽ lại tán vòm đầy múi xen màu + gân ô.
2. Sổ thuê xe + tờ tiền gấp đôi cỡ (layer supersample chưa thu nhỏ) → thu nhỏ nửa.
3. Mặt trời trưa chói thành bóng vàng khổng lồ → giảm quầng sáng + bán kính.
4. Cảnh 3/7/15/19 nhân vật chồng nhau/cắt mép khung → dời vị trí + camera.
5. Mảng tối mái hiên/đường tối quá nhạt trên nền sân → tăng đậm bóng + viền sáng.
6. Thumbnail: tiền cắt mép trái, ô bị khách bóng che → dời tiền vào trong, ô sang phải.

## Lỗi còn lại (nhẹ, chấp nhận)
- Cảnh 10 giữa lúc bung ô, tán ô sau lưng Tú/Na hơi khuất; cầu ô rõ từ cảnh 11.
- Bóng gà trên đường tối chưa thật tách khỏi dải tối (đã tăng đậm, vẫn cùng tông).
- Bóng bánh trên kính cảnh 17 hơi giống vệt đen; hình bánh đọc được nhờ bánh thật bên dưới.
- Chuyển động 15fps; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE06-giong.mp4` (bản cũ `XE06.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps 164s,
  audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Khách bóng=Thiện Minh (+ vang nhẹ aecho 55ms/0,22 theo sfx "giọng vang nhẹ như trong hang"). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 20 câu thu từng câu theo `kich-ban/XE06.json`
  (`assets/tts-thu/giong/XE06-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe06_xe16.py`),
  đặt start+0,15s từng cảnh; mọi câu ngắn hơn cửa sổ cảnh nên **không câu nào
  phải tăng tốc** (tempo=1,0, tràn 0s, thoại dài 1,86–4,99s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe06_xe16.py`).
- Preset Khách bóng thử đầu Quang Sơn (Nam·Trung) bị Whisper nghe sai nặng
  (mẫu cảnh 2/11 khớp 0,571/0,308; bản thô 0,429/0,385) nên đã đổi Thiện Minh
  (Nam·Bắc·kể chuyện; thử cảnh 2/11 khớp 0,857/0,846, vang nhẹ không làm giảm
  khớp) và thu lại 6 câu Khách bóng + mux lại. Quốc Tuấn thử đối chứng: 0,786/0,769.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.03 LUFS** integrated, true peak -1.45 dBTP,
  LRA 5.20 (mục tiêu −14 LUFS đạt). volumedetect max −1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.853** (giữ dấu) / 0.864 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe06_xe16.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ai... ai đang dúi tiền qua khe cửa vậy? | Ai? Ai đang dũ tiền qua khét cửa vậy? | 0.778 |
| 2 | Khách bóng | Cho tôi thuê một chiếc xe. Nhanh nhé, nắng sắp tới chân tôi rồi. | Cho tôi thuê một chiếc xe, nhanh nhé, nắng sắt tứ trên tôi rồi. | 0.786 |
| 4 | Na | Đừng hỏi nhiều. Khách là khách. Nhưng nhớ luật của bóng: xe của bóng chỉ chạy trên vùng tối nối liền nhau. | Đừng hỏi nhiều, khách là khách, nhưng nhớ luật của bóng xe của bóng chỉ chạy trên vùng tối nối liền nhau. | 1.000 |
| 11 | Khách bóng | Tốt quá! Tôi chạy đây... ủa, sao đường tối lại bé thế này? | Tốt quá, tôi chạy đây, ủi, sau đường tối lại bé thế này. | 0.846 |
| 17 | Bắp | Khách bóng thuê xe, vậy mình bán bánh cho bóng thì bóng ăn kiểu gì ta? | Khách bóng thuê xe. Vậy mình bán bánh cho bóng thì bóng ăn kiểu gì ta? | 1.000 |
| 20 | Tú | Ghi sổ: khách bóng, thuê xe bằng bóng, trả xe bằng bóng. Lãi mỗi cái ô! | Vy sổ, khách bóng, thơi xe bằng bóng, trả xe bằng bóng, lại mỗi cao. | 0.710 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE06-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
