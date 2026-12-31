# QA — XE20 "Mặt trời mắc vào gương" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.8/28/48/68/98/118/147/165s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe20-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe20
  `assets/nhac/NHAC-020…xe20.wav` loop crossfade + SFX kế thừa xe20 (SFX-077
  mở màn, SFX-078 luật cảnh 4, SFX-079 rắc rối cảnh 7, SFX-080 chốt cảnh 18)
  + SFX synth (sóng biển rì rào suốt tập, hải âu, gương gập/mở cọt kẹt + click,
  mặt trời ngáp, tia nắng leng keng, bánh xèo xèo, kem nhỏ giọt, đám đông xì
  xào, máy xe chạy dọc bãi, gương hải đăng xoay, mặt trời bay vút, té nước tắm
  biển, dừa tươi, trăng leng keng) + phụ đề đốt theo thoại kèm tên người nói +
  SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo
  SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/170s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; gập gương tối om → mở gương nắng tràn, hồi tưởng bình minh, bảng luật → bánh giòn/cả bãi phơi đồ/kem chảy súp → chạy xe tới hải đăng, xoay gương trả mặt trời về trời → tắm biển, dừa tươi, chốt mặt trăng xếp hàng trong gương |
| Nhân vật Tú/Na/Bắp/Chủ bãi biển | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam, Chủ bãi biển mũ rơm + ria. Cảnh đông người hơi chen, Bắp bơi cảnh 16 bị Na che một phần |
| Gag gương giữ mặt trời | 8.5/10 | Mặt trời mini có mặt (ngáp/ngủ/cười/lo, tia xoay, má hồng) nằm trong gương xe phóng to; gập gương bãi biển tối om sao hiện, mở gương nón nắng + hạt bụi nắng quét theo hướng gương, chỗ ngoài nón tối; mặt trời bám chặt mép gương cảnh 10, trượt qua gương hải đăng bay về trời cảnh 14, 3 mặt trăng lưỡi liềm đánh số xếp hàng trong gương cảnh 18 |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): gương gập/mở, nón nắng quét qua lại cảnh 7, mặt trời trượt vào gương hồi tưởng, bánh cong + bốc hơi, kem nhỏ giọt, Tú chạy xe dọc bãi cát tung + đồ phơi khô dần, gương hải đăng xoay, mặt trời bay lên trời, Bắp đạp nước té tung, sóng vỗ bờ + hải âu + dừa/cọ đung đưa, camera zoom/pan từng cảnh + máy rung cảnh 1/7, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 5 biến thể: bờ biển bình minh (trời hồng cam, vệt nắng trên biển, bảng BÃI BIỂN, cọ, ô dù), bãi biển ngày, chân hải đăng sọc đỏ trắng + đá, hoàng hôn, đêm trăng sao. Gương hải đăng đôi lúc trông như biển báo tròn |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-020 loop + sóng biển/hải âu/gương/mặt trời ngáp/bánh xèo/kem giọt/máy xe/té nước đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "MẶT TRỜI / MẮC VÀO GƯƠNG! / GẬP GƯƠNG LÀ TỐI OM?!", Tú ngạc nhiên + xe trên mũ, Na chỉ gương mặt trời ngáp, bãi biển bình minh, badge XE20, dòng "NẮNG THEO TÚ — CẢ BÃI BIỂN RẮC RỐI!" |
| **Tổng (chưa tính giọng)** | **7.9/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE20.mp4`: 1080×1920 dọc, H.264, 30fps, 5.100 khung, 170.000s,
  73.175.464 byte (~70 MB; vẽ 540×960 @15fps = 2.552 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 170s).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass + bù gain 0,5dB: đo lại
  **−14,04 LUFS** integrated, true peak −0,42 dBTP, LRA 7,4 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE20.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE20.jpg`: 1080×1920. `XE20-seo.json`: từ seo/XE20.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe20.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm gương xe chứa mặt trời
  mini + nón nắng/lớp tối khoét nón + sóng biển/hải âu/cọ + bánh phơi/thùng kem/
  dây phơi/gương hải đăng xoay/Bắp bơi/ô biển/dừa/mặt trăng xếp hàng + 5 bối cảnh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Na/Tú/Bắp che mặt nhau nhiều cảnh, nhãn gương bị Tú che, bảng luật tràn chữ
   → giãn người, thu nhỏ nhân vật, bỏ nhãn thừa, rút ngắn chữ bảng luật.
2. Mặt trời trong gương che mặt Na (cảnh 8) và Chủ bãi biển (cảnh 13), bánh
   phơi bị Tú che, dừa che mặt Na → dời xe/người/đạo cụ.
3. Cảnh 15 mặt trời bị mũ Tú che, Bắp bơi bị xe/đám đông che; cảnh 16 Bắp bơi
   + ô biển khuất sau Na/Tú; cảnh 18 gương trăng bị cắt mép phải → dựng lại
   bố cục 3 cảnh, ô biển cao hơn, trăng lưỡi liềm rõ hơn.
4. Thumbnail Na che gương mặt trời + nhãn bị cắt → dời Na/xe, bỏ nhãn, vẽ gương sau cùng.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (6/7/17) nhân vật chen; Bắp bơi cảnh 16 còn bị che một phần;
  gương hải đăng trông hơi giống biển báo; bong bóng thoại chữ nhỏ ở khung thu nhỏ.
- File MP4 70 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE20-giong.mp4` (bản cũ `XE20.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps, 5.100 khung,
  170s, 73,174,316 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE20-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 170s, 18,809,497 byte (ffprobe);
  loudnorm đo lại **-14,13 LUFS**, true peak -1,41 dBTP, LRA 6,90.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chủ bãi biển=Thiện Minh (thử đối chứng cảnh 6: Whisper 0,917, bỏ dấu 1,000 > Phạm Tuyên 0,833 > Thanh Bình 0,667).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE20.json`
  (`assets/tts-thu/giong/XE20-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe20_xe22_xe23.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 2,133–3,207s,
  tempo=1,0 mọi câu; tràn 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe20_xe22_xe23.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại file giong **-14,12 LUFS** integrated,
  true peak -1,42 dBTP, LRA 6,90.
  volumedetect max -1,4 dB (giong+upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 6 câu phủ mọi vai, khớp từ trung bình
  **0,826** (giữ dấu) / 0,888 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe20_xe22_xe23.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Mình gập gương lại, bãi biển tối om kìa! | Ờ, mình gặp gương lại bãi biển tối ông kia. | 0,6 | 0,9 |
| 2 | Na | Mở gương ra ngay, mặt trời đang ở trong gương của cậu. | Mùa hương ra ngay, mặt rồi đang ở trong gương của cậu. | 0,75 | 0,75 |
| 5 | Bắp | Vậy Tú đi đâu nắng theo đó, mình phơi bánh khô giòn luôn. | Vậy tui đi đầu nắng theo đó, mình phơi bánh khô dọn luôn. | 0,769 | 0,846 |
| 6 | Chủ bãi biển | Cháu đứng yên một chỗ cho cả bãi phơi đồ nhờ nhé! | Rồi đứng yên một chỗ cho cả bãi phơi đồ nhờ nhé. | 0,917 | 0,917 |
| 13 | Chủ bãi biển | Nắng tới hải đăng rồi, xoay gương ra biển đi cháu! | Nắng tới hải đăng rồi, xoay gương ra biển đi cháu. | 1,0 | 1,0 |
| 18 | Na | Tối rồi mà gương cậu vẫn sáng kìa Tú, soi thử xem. | Tối rồi mà gương cậu vẫn sáng kịt tú, soi thử xem. | 0,917 | 0,917 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE20-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
