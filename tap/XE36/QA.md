# QA — XE36 "GPS mê ăn vặt" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/17/36/46/66/84/121/160.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-036…xe36.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (bụng GPS ọc ọc điện tử, beep GPS, máy xe/phanh/gió, túi bánh sột soạt,
  chuông hàng bánh, nhai bánh, ting buồn 1 sao, đập tay, tích tắc đồng hồ,
  ting 5 sao, còi xe trên mũ) + SFX/NCH kế thừa xe36 (SFX-141 mở màn,
  SFX-142 luật bản đồ mùi, SFX-143 rắc rối vòng tròn, SFX-144 chốt hài 5 sao,
  NCH-006 kết tập) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/162s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; GPS bụng đói → bản đồ món ăn → vòng quanh phố cổ đếm VÒNG 1–4 → treo túi bánh xe dẫn đoàn → GPS khóa mùi → tới điểm hẹn → chấm 1 sao → mời bánh đổi 5 sao |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); Na kính tròn gỡ rối treo bánh, Bắp mê ăn ôm túi bánh/đập tay GPS. Thân người lái hơi bị xe che khi ngồi |
| GPS háu ăn + cô bán bánh | 8.0/10 | GPS nhiều mặt: bụng ọc ọc, mũi tên uốn éo ngửi mùi, bản đồ BÁNH/PHỞ/CHÈ/BÁNH MÌ, đường vòng tròn, khóa mùi bánh, thè lưỡi thèm, trái tim, 1 sao to, bàn tay đập tay, mặt nghiêm túc đúng giờ, 5 sao lấp lánh. Cô bán bánh nón lá + tạp dề vẫy tay, hàng bánh rong mái sọc tủ kính |
| Gag mùi bánh + túi bánh | 8.0/10 | Đường mùi thơm trái tim bay từ hàng bánh/túi bánh vào GPS, túi bánh treo đung đưa ở xe dẫn đoàn suốt cảnh 8–10, cổng "RA KHỎI PHỐ CỔ", biển ĐIỂM HẸN lớn dần |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đoàn xe nhún lệch pha, bánh xe quay, khói xả, nền phố cổ cuộn khi chạy, hàng bánh lướt qua, Bắp nhảy/ăn nhai, túi bánh bay lên treo + lắc, sao đầy dần, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Nhà phố cổ mái ngói cửa chớp xanh, biển BÁNH/PHỞ/CHÈ/PHỐ CỔ, đèn lồng, cổng ra phố cổ, điểm hẹn cây xanh; camera zoom đôi lúc cắt mép GPS cảnh 8 |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm GPS HÁU ĂN, CÔ BÁN BÁNH RONG), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-036 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "GPS MÊ ĂN VẶT! 1 SAO?!", GPS bụng đói + Tú đội mũ xe rõ, badge XE36, dòng "BẢN ĐỒ CHỌN ĐƯỜNG THEO MÙI BÁNH!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE36.mp4`: 1080×1920 dọc, H.264, 30fps, 4.860 khung, 162.000s, 63,7 MB
  (vẽ 540×960 @15fps = 2.430 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,00 LUFS**
  integrated, true peak −1,54 dBTP, LRA 3,6 (mục tiêu −14 LUFS đạt đúng).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE36.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE36.jpg`: 1080×1920. `XE36-seo.json`: từ seo/XE36.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe36.py` (stills/segment/audio/thumb/srt/seo), dùng tu.py/chars.py,
  thêm nhân vật Cô bán bánh rong + GPS háu ăn nhiều mặt + hàng bánh rong + túi bánh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Badge tiêu đề cảnh tràn hai mép khung → badge tự thu nhỏ chữ vừa 556px + giảm zoom camera.
2. Người lái bị xe che hết thân, chỉ còn đầu → nâng người lên khỏi yên xe.
3. Cảnh 6 Bắp + túi bánh che mặt/thân, hàng bánh bị che → bố cục lại stall/Tú/cô/Bắp.
4. Cảnh 8 túi bánh treo tràn mép phải, cảnh 18 Bắp bị cắt → kéo đoàn/túi vào trong.
5. Cảnh 13 Na bị túi bánh + GPS che mặt → GPS nhỏ và cao hơn, túi thấp hơn.
6. Cảnh 14 chữ "1 SAO" bị đầu nhân vật che → nâng GPS lên; cảnh 15/16 GPS/Tú chồng nhau → tách vị trí.
7. Icon bản đồ cảnh 3/7 tràn mép màn hình GPS, chữ VÒNG bị icon giữa che → thu icon vào trong, bỏ icon giữa ở mode vòng tròn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- GPS cảnh 8 sát mép trái bị camera cắt nhẹ chữ "ĐÃ KHÓA MÙI BÁNH", nhãn "BÁNH MÌ"
  trên bản đồ sát mép màn hình GPS, Bắp cảnh 6 sát mép phải.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (30/12/2026) — `XE36-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, GPS háu ăn=Minh Đức (+EQ loa GPS highpass 250 Hz/lowpass 3,8 kHz), Cô bán bánh rong=Ngọc Linh. Bảng giọng `assets/tts-thu/bang-giong.md`;
  script `cong-cu-am-vfx/thu_giong_xe31_xe36_xe41.py`, wav từng câu
  `assets/tts-thu/giong/XE36-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; không câu nào phải tăng tốc (tempo=1,0, tràn 0s)
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe31_xe36_xe41.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE36.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.06 LUFS** integrated, true peak -1.46 dBTP,
  LRA 5.20 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30fps,
  AAC 48kHz stereo.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.837** (giữ dấu) / 0.861 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe31_xe36_xe41.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Màn hình chỉ đường hiện một cái bụng đói là sao vậy trời? | mà anh hình chỉ đường hiện một cái bụt đói là sao vậy trời? | 0.815 |
| 2 | GPS háu ăn | Rẽ trái sau ba mươi mét. Có hàng bánh thơm lắm, tin tôi đi! | Rẽ trái sau 30 m, có hàng bánh thơm lắm, tin tôi đi. | 0.815 |
| 3 | Na | GPS này lạ lắm. Bản đồ của nó chọn đường theo món nó ngửi thấy. | CPS ngày lạ lắm, bản đô của nó chọn đường theo món nó người thấy. | 0.733 |
| 4 | Bắp | GPS mê ăn giống mình ghê! Đi theo nó là không bao giờ đói! | GPS mê ăn giống mình ghê. Đi theo nó là không bao chờ đổi. | 0.857 |
| 6 | Cô bán bánh rong | Các cháu đi ngang hàng cô bốn lần rồi đó! Mua bánh ủng hộ cô đi! | Tát cháu đi ngang hàng cô 4 lần rồi đó, mua bánh ủng hộ cô đi. | 0.875 |
| 14 | GPS háu ăn | Đánh giá chuyến đi: một sao. Tài xế không mời tôi ăn miếng nào! | Đánh giá chuyến đi một xào. Tài xế không mời tôi ăn miếng nào. | 0.929 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE36-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA lại giọng trên bản mix + bản upload (31/12/2026, lệnh Tu 04:52)
- Mục giọng 30/12 ở trên đã có (Whisper trên wav rời). Lần này kiểm phần
  còn thiếu: ffprobe + loudnorm đo lại + volumedetect cả `-giong.mp4` và
  `-upload.mp4`, Whisper small (faster-whisper CPU int8, vi, beam 5) nghe
  lại 6 câu trích trực tiếp từ bản mix `-giong.mp4` đúng mốc cảnh, tràn
  cảnh theo mix-log. Đây là QA máy, **chưa có người nghe duyệt**.
- `-giong.mp4`: 1080×1920 H.264 30fps 162,000s, 66.753.618 byte, video
  ~3.096kbps, AAC 48kHz stereo ~192kbps, loudnorm **-14,06 LUFS**,
  true peak -1,46 dBTP, LRA 5,20, volumedetect mean -17,0 /
  max -1,5 dB, histogram_0db=0 (không clipping).
- `-upload.mp4`: 720×1280 H.264 30fps 162,000s, 17.876.941 byte, video
  ~746kbps, AAC 48kHz stereo ~128kbps, loudnorm **-14,07 LUFS**,
  true peak -1,44 dBTP, LRA 5,20, volumedetect mean -17,0 /
  max -1,4 dB, histogram_0db=0 (không clipping).
- Tràn cảnh: 0s cả 18 câu (dư tối thiểu 0,320s, tempo 1,0 cả 18 câu).
- Whisper bản mix 6 câu: khớp trung bình **0,891** (giữ dấu) /
  **0,914** (bỏ dấu), lang_prob 1,0 mọi câu, không câu nào bỏ dấu
  <0,5 → **không thu lại câu nào, không sửa file**.

| Cảnh | Vai | Whisper nghe (bản mix) | Khớp giữ/bỏ dấu |
|---:|---|---|---:|
| 1 | Tú | Màn hình chỉ đường hiện một cái bụng đói là sao vậy trời? | 1,000/1,000 |
| 2 | GPS háu ăn | Rẽ trái sau 30 m, có hàng bánh thơm lắm, tin tôi đi! | 0,815/0,815 |
| 3 | Na | GPS này lạ lắm. Bản đô của nó chọn đường theo món nó người thấy. | 0,867/0,933 |
| 4 | Bắp | DPS mê ăn giống mình ghê. Đi theo nó là không bao giờ đổi. | 0,857/0,929 |
| 6 | Cô bán bánh rong | Tát cháu đi ngang hàng cô bốn lần dài đó, mua bánh ủng hộ cô đi. | 0,875/0,875 |
| 14 | GPS háu ăn | Đánh giá chuyến đi một xào. Tài xế không mời tôi ăn miếng nào. | 0,929/0,929 |
- Cảnh 2 điểm bị kéo xuống vì Whisper viết số "30 m" thay "ba mươi mét" — nghe đúng nội dung. EQ loa GPS không làm mất chữ.
- ⚠️ Chưa người nghe: chất giọng/cảm xúc/độ rõ thật vẫn chờ Tu nghe
  duyệt; điểm giọng chưa chấm PASS người.
