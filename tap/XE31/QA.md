# QA — XE31 "Vá lốp trên Mặt Trăng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/25/44/63/82/110/129/156s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Không dùng giọng beep/formant giả thoại. Bản này có nhạc + tiếng động
  (xem mục Âm thanh) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu.
- Khi có TTS: thu 18 câu theo `XE31.srt` (mốc start+0,25s từng cảnh),
  mux lại audio (duck nhạc/SFX dưới thoại, loudnorm lại −14 LUFS),
  không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối + stills 18 cảnh)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/161s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chốt hóa đơn "phòng cửa sổ" cảnh 11–13 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt) |
| Na / Bắp / Chủ trạm trăng | 7.5/10 | Na kính tròn + nơ hồng gỡ rối, nảy ý cửa sổ; Bắp áo cam ôm hộp bánh; chủ trạm bộ bạc, vòng mũ bảo hiểm trong, râu bạc, gậy chống, huy hiệu trăng |
| Lỗ thủng bóc dán chuyền tay | 8.0/10 | Đĩa đen viền trắng mép bóc cong, sao trong lỗ: lốp→mũ (1) trượt vành mũ (2) nhảy ngực áo (3) túi quần đồ trôi ra (4) trôi tới hộp bánh (5) va bánh tung tóe (6) |
| Dán tường làm cửa sổ sao | 8.0/10 | Ấn phẳng thành cửa sổ khung xanh ngọc/vàng đinh tán, sao lấp lánh + Trái Đất xanh qua lỗ (8–10), biển "PHÒNG CỬA SỔ" (13–14) |
| Bánh trôi không trọng lực | 7.5/10 | Bánh trôi khắp trạm, chủ trạm vớt cắn, Bắp tung bánh vòng qua cửa sổ, bánh bay vào miệng Bắp/Tú (14–16) |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): nhân vật nhún trôi, sao nhấp nháy, bụi trăng, lỗ/bánh/đồ trôi có vệt, Tú nhảy chụp, đoàn xe lăn bánh vệt trên bụi, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh trạm trăng | 7.5/10 | Vòm trạm panel đinh tán, biển "TRẠM MẶT TRĂNG", cửa airlock, trời sao + Trái Đất, sàn hố thiên thạch; cảnh 17–18 ngoài bề mặt trăng |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (TÚ/NA/BẮP/CHỦ TRẠM TRĂNG), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc sẵn có NHAC-031 (lặp crossfade, duck cảnh 5/8) + SFX-121/122/123/124 đúng beat + synth póc bóc dán/whoosh trôi/leng keng đồ túi/nhai bánh/đóng dấu cộp/còi bip/máy xe/hum trạm. Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng, Tú ngạc nhiên lỗ thủng trên mũ, Bắp hộp bánh, Na, chủ trạm, cửa sổ sao Trái Đất sau lưng; xe trên mũ bị lỗ che một phần |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE31.mp4`: 1080×1920 dọc, H.264, 30fps, 4.830 khung, 161.000s, 88.983.897 byte
  (vẽ 540×960 @15fps khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−13.99 LUFS** integrated,
  true peak −0.67 dBTP (AAC vượt trần −1,5 đặt khi loudnorm), LRA 7.0 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản thu nhỏ 270×480:
  không khung đen, không đóng băng.
- `XE31.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE31.jpg`: 1080×1920. `XE31-seo.json`: từ seo/XE31.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe31.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py + Stage của render_xe21.py, thêm trạm trăng/chủ trạm/lỗ thủng
  bóc dán/cửa sổ sao/hóa đơn/biển phòng cửa sổ/bánh trôi.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Vòng mũ bảo hiểm chủ trạm vẽ fill alpha trên layer RGBA thành đục che kín mặt
   → bỏ fill, chỉ viền trong suốt + vệt sáng.
2. Bong bóng thoại che biển "TRẠM MẶT TRĂNG" → hạ bong bóng xuống dưới biển.
3. Hóa đơn tràn chữ mép phải → rút dòng ("Phòng trạm", "+ Cửa sổ sao") + giảm cỡ chữ.
4. Lỗ thủng cảnh 5 bay xuyên qua mũ Tú → đổi quỹ đạo trôi từ trên cao xuống hộp bánh;
   lỗ đen trên quần tối khó thấy → thêm viền trắng quanh lỗ.
5. Tiền trả cảnh 13 che mặt chủ trạm → hạ tay + tiền xuống ngang hóa đơn;
   biển "PHÒNG CỬA SỔ" bị tay Bắp che → dời phải; bánh thumbnail dính má Tú → bỏ.
6. Render đoạn cuối vỡ ở cảnh 18 (xe trên mũ quá nhỏ, radius âm trong tu.py
   draw_scooter) → lượng tử hoá cỡ xe đoàn xe theo bước 8, render lại 120,75–161s.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Đồ rơi từ túi quần cảnh 4 hơi nhỏ; cảnh 6 bánh bay một phần sau nhân vật;
  cảnh 17–18 đoàn xe chồng nhau kiểu đoàn phượt, biển trạm ngoài trời bị cắt mép trái khi zoom.
- True peak −0,67 dBTP cao hơn trần −1,5 do AAC; khi mux TTS loudnorm lại nên đặt TP −2.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (30/12/2026) — `XE31-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Chủ trạm trăng=Thiền Tâm Đức. Bảng giọng `assets/tts-thu/bang-giong.md`;
  script `cong-cu-am-vfx/thu_giong_xe31_xe36_xe41.py`, wav từng câu
  `assets/tts-thu/giong/XE31-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; không câu nào phải tăng tốc (tempo=1,0, tràn 0s)
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe31_xe36_xe41.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE31.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.00 LUFS** integrated, true peak -1.43 dBTP,
  LRA 4.90 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps,
  AAC 48kHz stereo.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.825** (giữ dấu) / 0.91 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe31_xe36_xe41.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ! Lỗ thủng bay khỏi lốp, dính lên mũ mình rồi! | À, lẫu thùng bay khỏi lốc, dính lên mũ mình rồi. | 0.636 |
| 2 | Chủ trạm trăng | Ở trên này lỗ thủng bóc ra như miếng dán vậy đó cháu. Cẩn thận, đừng để nó dính lung tung. | Ở trên này lỗ thủng bốc ra như miếng gián vậy đó cháu. Cẩn thận, đừng để nó dính lung tung. | 0.905 |
| 4 | Na | Đừng phủi nữa! Càng chuyền tay, nó càng dính sang chỗ khác. | Đừng phổi nữa, càng chuyên tay nó càng dính sang chỗ khác. | 0.833 |
| 5 | Bắp | Khoan khoan, đừng để nó dính vào hộp bánh của mình! | Khoan khoan, đừng để nó dính vào hợp bánh của mình. | 0.909 |
| 11 | Chủ trạm trăng | Cửa sổ đẹp đấy. Nhưng phòng có cửa sổ thì giá khác nhé các cháu. | Cửa sổ đẹp đấy, nhưng phòng có cửa sổ thì giá khác nhé các châu. | 0.933 |
| 17 | Tú | Vá lốp trên mặt trăng xong! Lỗ thủng thành cửa sổ, xe chạy tiếp thôi! | và log trên mặt trang xong, lỗ thủng thành cửa sổ, xe chạy tiếp hôi. | 0.733 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE31-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA lại giọng trên bản mix + bản upload (31/12/2026, lệnh Tu 04:52)
- Mục giọng 30/12 ở trên đã có (Whisper trên wav rời). Lần này kiểm phần
  còn thiếu: ffprobe + loudnorm đo lại + volumedetect cả `-giong.mp4` và
  `-upload.mp4`, Whisper small (faster-whisper CPU int8, vi, beam 5) nghe
  lại 6 câu trích trực tiếp từ bản mix `-giong.mp4` đúng mốc cảnh, tràn
  cảnh theo mix-log. Đây là QA máy, **chưa có người nghe duyệt**.
- `-giong.mp4`: 1080×1920 H.264 30fps 161,000s, 88.979.733 byte, video
  ~4.221kbps, AAC 48kHz stereo ~192kbps, loudnorm **-14,00 LUFS**,
  true peak -1,43 dBTP, LRA 4,90, volumedetect mean -16,6 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- `-upload.mp4`: 720×1280 H.264 30fps 161,000s, 17.865.406 byte, video
  ~751kbps, AAC 48kHz stereo ~128kbps, loudnorm **-14,02 LUFS**,
  true peak -1,41 dBTP, LRA 4,90, volumedetect mean -16,6 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- Tràn cảnh: 0s cả 18 câu (dư tối thiểu 0,236s, tempo 1,0 cả 18 câu).
- Whisper bản mix 6 câu: khớp trung bình **0,825** (giữ dấu) /
  **0,912** (bỏ dấu), lang_prob 1,0 mọi câu, không câu nào bỏ dấu
  <0,5 → **không thu lại câu nào, không sửa file**.

| Cảnh | Vai | Whisper nghe (bản mix) | Khớp giữ/bỏ dấu |
|---:|---|---|---:|
| 1 | Tú | À, lớc thùng bay khỏi lớp, dính lên mũ mình rồi! | 0,636/0,818 |
| 2 | Chủ trạm trăng | Ở trên này lỗ thủng bốc ra như miếng gián vậy đó cháu. Cẩn thận, đừng để nó dính lung tung. | 0,905/0,952 |
| 4 | Na | Đừng phủy nữa, càng truyền tay nó càng dính sang chỗ khác. | 0,833/0,833 |
| 5 | Bắp | Khoan khoan, đừng để nó dính vào hợp bánh của mình. | 0,909/1,000 |
| 11 | Chủ trạm trăng | Cửa sổ đẹp đấy, nhưng phòng có cửa sổ thì giá khác nhé các châu. | 0,933/1,000 |
| 17 | Tú | và log trên mặt trang xong, lỗ thủng thành cửa sổ, xe chạy tiếp hôi. | 0,733/0,867 |
- Câu thấp nhất cảnh 1 (bỏ dấu 0,818): đủ chữ, lệch dấu/phụ âm cuối do Whisper, không thiếu/méo rõ.
- ⚠️ Chưa người nghe: chất giọng/cảm xúc/độ rõ thật vẫn chờ Tu nghe
  duyệt; điểm giọng chưa chấm PASS người.
