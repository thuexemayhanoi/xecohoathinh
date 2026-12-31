# QA — XE26 "Cây xăng bán ngày hôm qua" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: nhân vật chồng
đầu nhau → thu nhỏ + giãn khoảng cách; bảng tính cảnh 9/hoá đơn cảnh
14–17/bảng kiểm tra cảnh 12 bị nhân vật che → đổi thứ tự vẽ, dời vị trí,
thu nhỏ; đồng hồ hôm qua đè badge/cột bơm → dời xuống, thu nhỏ; bánh bao
thumbnail che má Tú + đồng hồ che màn hình cột bơm → dời cả hai; biển số
XE26 bị chân Tú che → dời xe), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/18/36.5/54.5/72.5/90.5/117.5/153.5s) mở xem,
mở xem thumbnail cuối, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-026…xe26.wav` (loop crossfade, gain theo đoạn) + nhạc
  kết `assets/nhac-chuyen/NCH-026…xe26.wav` + SFX synth (bơm xăng rì rì +
  tích tích số lít, bụng réo ọt ọt trầm, đồng hồ quay ngược tích tắc hạ
  dần, xì hơi lốp, ăn bánh bao nhồm nhoàm, giấy hoá đơn, ting trả tiền,
  máy xe, bíp bíp, bước chân dắt xe) + SFX kế thừa xe26 (SFX-101 mở màn
  cột bơm quá khứ, SFX-102 luật kích hoạt, SFX-103 rắc rối lốp xẹp,
  SFX-104 chốt nhắc nợ) + phụ đề đốt theo thoại kèm tên người nói + SRT
  riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo
  SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/158s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xe sạch bụng đói → ăn lại đói → lốp vá mờ dần xẹp → nửa lít về trưa hôm qua → hoá đơn chưa trả → trả nợ |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh); Na tính toán/kiểm tra, Bắp đưa khay bánh bao |
| Bác bán xăng + bác thợ vá lốp | 7.5/10 | Bác xăng áo xanh dương, mũ đỏ chữ XĂNG, ria bạc; bác thợ áo nâu cam, tạp dề VÁ LỐP, khăn rằn, cầm hoá đơn đòi nợ |
| Gag xăng ngày hôm qua | 8.0/10 | Đồng hồ quay ngược, vệt sáng xoáy quanh xe, bụng réo vòng sóng, bụi hôm qua bay khỏi xe, vết vá mờ dần + lốp xẹp/xì hơi, bơm đúng 0,5 lít lốp căng lại, hoá đơn CHƯA TRẢ → ĐÃ TRẢ |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): bụng rung, đồng hồ quay, lốp xẹp/căng dần, dắt xe/chạy xe, tiền bay, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: trạm xăng (mái che BÁN NGÀY HÔM QUA, cột giá, nhà nhỏ), đường về tiệm vá (biển chỉ đường hai chiều HÔM QUA), tiệm vá lốp (chồng lốp, lốp treo, hoàng hôn cảnh kết) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm BÁC BÁN XĂNG, BÁC THỢ VÁ LỐP), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-026 loop + NCH-026 kết + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "CÂY XĂNG BÁN NGÀY HÔM QUA?! BƠM XONG BỤNG RÉO ẦM", Tú ngạc ôm bụng + bánh bao + cột bơm 0,5 lít + đồng hồ HÔM QUA, badge XE26, dòng "MỖI LÍT XĂNG = VỀ SÁNG HÔM TRƯỚC!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE26.mp4`: 1080×1920 dọc, H.264, 30fps, 4.740 khung, 158.000s,
  45.041.439 byte (~43 MB; vẽ 540×960 @15fps = 2.370 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −1,50 dBTP, LRA 2,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 3 đoạn
  540×960: không khung đen, không đóng băng.
- `XE26.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE26.jpg`: 1080×1920. `XE26-seo.json`: từ seo/XE26.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe26.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig bác bán xăng/
  bác thợ vá lốp, cột bơm số lít phát sáng, đồng hồ hôm qua, lốp xẹp/vết
  vá, bánh bao/khay, hoá đơn, tiền bay, bảng tính của Na.
  Đoạn render + audio gốc ở `hidden_files/xe26-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật chồng đầu nhau gần như mọi cảnh (h~440, khoảng cách ~200) →
   thu nhỏ h~390–428, giãn vị trí từng cảnh.
2. Bảng tính cảnh 9 bị Tú/Na che chữ, bảng kiểm tra cảnh 12 bị che hai
   mép, hoá đơn cảnh 14–17 đè mặt nhân vật/bị cắt mép → vẽ đạo cụ chính
   sau nhân vật, dời/thu nhỏ, Na vẽ sau bảng cảnh 9.
3. Đồng hồ HÔM QUA cảnh 2/3/8/12 đè badge và cột bơm, nhãn bị cắt →
   dời xuống dưới, thu nhỏ s=54–56.
4. Thumbnail: bánh bao che má Tú, đồng hồ che màn hình cột bơm, biển số
   bị chân Tú che → dời bánh bao/đồng hồ, vẽ biển số sau Tú.
5. Chữ cột bơm "1 LÍT =" thiếu dòng dưới → bổ sung "HÔM QUA".

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Biển số XE26 bị chân Tú che một phần ở vài cảnh (thấy "E26"/"26").
- Cảnh 9 hai dòng chữ nhỏ trên bảng tính bị đầu Na che một phần; cảnh 18
  Bắp và Tú còn chạm đầu nhau khi chạy; cảnh 10 màn hình cột bơm bị đầu
  xe che một phần.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE26-giong.mp4` + `XE26-upload.mp4`
- Tiếp nối worker trước bị restart/OOM: kiểm tra thấy 0 wav XE26 lúc bắt đầu
  (script + đối chứng vai phụ còn nguyên), thu mới đủ 18 câu, tuần tự từng tập.
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (3), Bác bán xăng=Phạm Tuyên (2; Nam·Bắc·tự nhiên, thử đối chứng cảnh 2 Whisper 0,875 > Minh Đức = Thanh Bình 0,812), Bác thợ vá lốp=Quốc Tuấn (2; Nam·Bắc·tự nhiên, thử đối chứng cảnh 17 Whisper 0,900 > Xuân Vĩnh 0,800 > Thiện Minh 0,700; khác preset Bác bán xăng). Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe24_xe25_xe26.py` (+ đối chứng
  `thu_vai_phu_xe24_xe25_xe26.py`/`whisper_vai_phu_xe24_xe25_xe26.py`, wav thử
  `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu `assets/tts-thu/giong/XE26-NN.wav`.
- Căn thoại start+0,15s từng cảnh; cảnh 1 tempo 1,106, còn lại 1,0, tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe24_xe25_xe26.py`).
  Hình copy stream, bản gốc `XE26.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại `XE26-giong.mp4` **-14.05 LUFS** integrated, true peak -1.47 dBTP,
  LRA 3.50; ffprobe 1080×1920 H.264 30/1, 4740 khung, 158.000s,
  AAC 48kHz stereo 192kbps, 45,039,255 byte. Volumedetect max -1.5 dB,
  histogram_0db không có (0 mẫu clipping).
- `XE26-upload.mp4`: 720×1280 H.264 750kbps + AAC 128kbps faststart, 17,890,677 byte,
  158.000s, đo lại -14.06 LUFS, true peak -1.40 dBTP, max -1.4 dB, không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.769** (giữ dấu) / 0.858 (bỏ dấu),
  thấp nhất bỏ dấu 0.700. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json` (script `cong-cu-am-vfx/whisper_qa_xe24_xe25_xe26.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---|---|---|---|---|
| 1 | Tú | Ơ? Bơm xong xe sạch bong, bụng mình réo ầm kìa! | Ơ, bấm xong xe sạch bông, bụng mình giáo ấm kia. | 0.545/0.818 |
| 2 | Bác bán xăng | Trạm này bán xăng ngày hôm qua, bơm vào là về trạng thái sáng hôm trước. | Trạm này bán sang ngày hôm qua, bôm vào là về trạng thái sáng hôm trước. | 0.875/0.938 |
| 3 | Na | Mỗi lít xăng đưa xe và người về trạng thái sáng hôm trước. | Mỗi lít sang đưa xe và người về trạng thai sáng hôm trước. | 0.846/0.923 |
| 5 | Bắp | Ăn xong lại đói nữa kìa, xăng ngày hôm qua mạnh thật. | Ăn xong lại đói nữa kìa, sang ngày hôm qua mạnh thật. | 0.917/0.917 |
| 14 | Bác thợ vá lốp | Tú ơi, dừng lại, bác có chuyện này! | Tu ơi, dừng lại, mắc có chuyện này. | 0.750/0.875 |
| 17 | Bác thợ vá lốp | Đúng lúc cháu chưa trả tiền, trả bác đi nào! | đúng lúc cháu chưa chặt tiền, chả bắt đi nào. | 0.700/0.700 |
| 18 | Bắp | Xăng ngày hôm qua nhắc nợ giỏi hơn cả sổ sách luôn. | Hôm nay, hôm qua nhắc nợ giỏi hơn cả số sách luôn. | 0.750/0.833 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — đây là QA máy (Whisper/ffprobe/loudnorm),
  chưa chấm PASS chất giọng; chờ Tu nghe duyệt trước khi đăng. Chưa commit/push/đăng.
