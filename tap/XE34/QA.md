# QA — XE34 "Bảo hiểm thiên thạch" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: quầng sáng
đá/đèn vẽ alpha không blend thành đĩa vàng đặc che mặt → vẽ lớp alpha
thật + thu nhỏ đàn đá/giới hạn quỹ đạo; quả cầu bị đàn đá quay quanh
đèn trên đỉnh che kín → đổi quỹ đạo quanh tâm quả cầu ở cảnh
13/15/17/18; chữ hợp đồng tràn khung → thu nhỏ + rút gọn điều khoản;
nhân vật chồng đạo cụ → giãn ra hai mép; biển số "DỰ PHÒNG" bị tay Na
che → đổi "XE NHẸ"; đàn đá bay tới đè mặt Bắp → nâng đường bay),
trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.8/28/47.5/65.5/83.5/110.5/137.5/155.5s) mở xem, mở xem thumbnail
cuối, ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect +
freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-034…xe34.wav` (loop crossfade, gain theo đoạn) + SFX
  synth (đá kêu lách cách, twinkle + hum quỹ đạo vệ tinh, tách đèn pha,
  giấy hợp đồng, đóng dấu ký, sàn rắc/xe lún, gió xoáy, máy xe bay lên,
  pop/boing biển cấm đỗ) + SFX kế thừa xe34 (SFX-133 mở màn đá đòi đền,
  SFX-134 luật hành tinh mẹ, SFX-135 rắc rối xe nặng lún, SFX-136 chốt
  cấm đỗ vệ tinh) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/160s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; đá bé xíu đòi đền → đàn đá quay quanh đèn pha → xe nặng lún → tắt đèn vẫn quay → gắn đèn lên quả cầu → ký chuyển nhượng → biển cấm đỗ vệ tinh |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh); Na gỡ rối chỉ quả cầu, Bắp báo đàn đá + đọc biển |
| Nhân viên bảo hiểm | 7.5/10 | Vest navy, cà vạt đỏ, kính, thẻ tên BẢO HIỂM; mở hợp đồng, ký chuyển nhượng, vẫy tay hẹn gặp lại |
| Gag hành tinh mẹ | 8.0/10 | Xe tay ga vàng nhìn thẳng, đèn pha tròn phát sáng, đàn đá có mặt quay quanh đèn/quả cầu theo lớp trước-sau như vệ tinh, biển ĐỀN! bé xíu, hợp đồng điều khoản HÀNH TINH MẸ + chữ ký + dấu ĐÃ KÝ, quả cầu trưng bày có đèn trên đỉnh, biển CẤM ĐỖ VỆ TINH |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đá bay tới xếp quỹ đạo, quay nhanh dần làm xe lún + gió xoáy, đèn pha bay sang quả cầu, xe bay lên, đá nhấp nháy tạm biệt, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: gara quỹ đạo (biển GARA QUỸ ĐẠO, cửa sổ tròn nhìn Trái Đất, kệ mũ, bảng điều khoản), sân gara vũ trụ (vòm trạm, Trái Đất lớn, cột đèn), khu trưng bày hành tinh (đèn chiếu, bệ hành tinh hai bên) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm NHÂN VIÊN BẢO HIỂM VŨ TRỤ), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-034 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "BẢO HIỂM THIÊN THẠCH / XE = HÀNH TINH MẸ?!", Tú ngạc chỉ xe + đàn đá quay quanh đèn pha + biển ĐỀN!, badge XE34, dòng "ĐÀN ĐÁ QUAY QUANH ĐÈN PHA NHƯ VỆ TINH!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE34.mp4`: 1080×1920 dọc, H.264, 30fps, 4.800 khung, 160.000s,
  38.066.241 byte (~36 MB; vẽ 540×960 @15fps = 2.400 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −1,96 dBTP, LRA 1,6
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 4 đoạn
  540×960 (seg1–4, mỗi đoạn 600 khung): không khung đen, không đóng băng.
- `XE34.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE34.jpg`: 1080×1920. `XE34-seo.json`: từ seo/XE34.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe34.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig nhân viên
  bảo hiểm, xe tay ga nhìn thẳng + đèn pha, viên/đàn thiên thạch quay
  quỹ đạo, quả cầu trưng bày, hợp đồng + dấu ký, biển cấm đỗ vệ tinh.
  Đoạn render + audio gốc ở `hidden_files/xe34-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Quầng sáng đá/đèn pha vẽ alpha trực tiếp trên RGBA thành đĩa vàng
   đặc che mặt nhân vật ở gần như mọi cảnh đàn đá → vẽ lớp alpha blend
   thật, thu nhỏ quầng + đá, giới hạn bán kính quỹ đạo.
2. Quả cầu cảnh 13/15/17/18 bị đàn đá quay quanh đèn trên đỉnh che kín
   → đổi quỹ đạo quanh tâm quả cầu, quả cầu hiện rõ giữa vòng vệ tinh.
3. Chữ điều khoản hợp đồng tràn khung, biển số bị tay che, đàn đá bay
   tới đè mặt Bắp, nhân vật chồng đạo cụ chính → thu chữ, đổi biển số,
   nâng đường bay, giãn nhân vật ra hai mép.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 10 mũi tên đứt nét từ đèn xe lên quả cầu bị thân Tú/quả cầu che
  phần lớn, chỉ thấy mờ; quả cầu cảnh 13/17 còn bị tay giơ cao của
  Bắp/Na che một phần hai bên.
- Thẻ tên BẢO HIỂM của nhân viên bị tay chỉ che một phần ở vài cảnh;
  tóc nhân viên còn hơi dựng nhọn.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại VieNeu-TTS (31/12/2026) — ĐÃ THU + MUX, CHƯA NGƯỜI NGHE DUYỆT
- Tiếp nối sau lỗi restart/OOM của worker trước: thu mới 18/18 câu. Engine
  VieNeu-TTS v3 Turbo CPU ONNX (`.venv-tts`), preset v3 Apache-2.0,
  không dùng 6 giọng v2 CC BY-NC. Giọng: Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Nhân viên bảo hiểm vũ trụ=Minh Đức.
  Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe32_xe33_xe34.py`, wav từng câu
  `assets/tts-thu/giong/XE34-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Mux (`cong-cu-am-vfx/mux_giong_xe32_xe33_xe34.py`, log
  `assets/tts-thu/giong/mix-log.json`): thoại đặt start+0,15s từng cảnh,
  tăng tốc atempo cảnh 1 ×1.184, còn lại tempo 1,0, tràn cảnh 0s cả 18 câu. Hình copy stream từ `XE34.mp4`
  (bản gốc không đổi). Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking
  theo thoại, loudnorm 2-pass mục tiêu −14 LUFS / TP −1,5.
- `XE34-giong.mp4`: 1080x1920 h264 30fps 1702kbps, 160.000s, 38.064.977 byte,
  aac 48000Hz 2ch 192kbps, loudnorm đo lại **-14.06 LUFS**, true peak
  -1.45 dBTP, LRA 4.3; volumedetect mean/max
  -17.0/-1.5 dB, không histogram_0db
  (không clipping).
- `XE34-upload.mp4`: 720x1280 h264 30fps 768kbps (nén từ bản giong, mục tiêu video 750kbps),
  160.000s, 18.112.420 byte, aac 48000Hz 2ch 127kbps, loudnorm đo lại
  **-14.07 LUFS**, true peak -1.39 dBTP, LRA 4.3;
  volumedetect mean/max -17.0/-1.5 dB,
  không histogram_0db (không clipping).
- Whisper small (faster-whisper CPU int8, vi, beam 5) nghe lại mẫu
  7 câu phủ mọi vai trên wav câu (cảnh tăng tốc nghe bản đã atempo),
  khớp từ trung bình **0.772** (giữ dấu) /
  **0.878** (bỏ dấu), lang_prob 1,0 mọi câu.
  Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe32_xe33_xe34.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Viên đá bé bằng hạt gạo đeo bám xe đòi đền kìa! | Ừ, phiên đã bế bằng hạch gạo đeo bám xe đầu đến kia. | 0.385/0.692 |
| 2 | Nhân viên bảo hiểm vũ trụ | Thiên thạch rơi trúng xe nào thì xe đó thành hành tinh mẹ. | thiên thạch, rời chúng xe nào thì xe đó thành hành tinh mẹ. | 0.846/0.923 |
| 3 | Na | Viên đá coi xe của cậu là hành tinh mẹ, nó sẽ quay quanh xe mãi. | Viên đã coi xe của cậu là hành tinh mẹ, nó sẽ quay quênh xe máy. | 0.812/0.875 |
| 5 | Bắp | Đá con gọi họ hàng đến kìa, cả đàn đang bay tới. | Tại hát con gọi họ hàng đến kìa, các đàn đang bay tới. | 0.800/0.800 |
| 12 | Nhân viên bảo hiểm vũ trụ | Hợp đồng chuyển nhượng hành tinh mẹ hoàn tất, ký tên nào. | Hợp đông chuyển nhượng hành tinh mẹ hoàn tất, ký tên nào. | 0.917/1.000 |
| 16 | Nhân viên bảo hiểm vũ trụ | Bảo hiểm thiên thạch lần sau nhớ mua gói hành tinh mẹ nhé. | bảo hiểm thiên thạch lần sau nhớ mua gói hành tinh mẹ nhé. | 1.000/1.000 |
| 18 | Na | Biển ghi: cấm đỗ vệ tinh. Đàn đá biết giữ trật tự rồi đấy. | Viền ghi cầm đổ vệ tình, đàn đá biết sự trật tự rồi đấy. | 0.643/0.857 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng/cảm xúc/độ rõ thật chưa
  được tai người xác nhận; điểm giọng chưa chấm PASS người. Cần Tu nghe
  `XE34-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội
  dung tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
