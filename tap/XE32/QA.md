# QA — XE32 "Khách sao Hỏa trả bằng trọng lực" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: mũ kính khách
sao Hỏa đục + quá to che mặt/quầy/xu → thu nhỏ + vẽ lớp alpha trong thật;
mũi tên trọng lực của túi tiền đè mặt Tú → tắt ở cảnh ôm túi; xu cảnh 1 /
túi cảnh 2 / hóa đơn cảnh 10 / bảng nội quy cảnh 12 bị tay nhân vật che →
đổi thứ tự vẽ; túi cảnh 13 đè mặt Tú → hạ xuống mặt quầy; nhân vật chồng
đầu cảnh 5/6/16/18 → thu nhỏ + giãn khoảng cách; khung tranh sao Hỏa
cảnh 9 đè nhân vật → vẽ sau lưng nhân vật), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.8/28/48/68/87.5/114.5/141.5/159.5s) mở xem,
mở xem thumbnail cuối, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-032…xe32.wav` (loop crossfade, gain theo đoạn) + SFX
  synth (xu kêu keng, quầy/sàn rắc, thud nặng, giày dính sàn kin kít, gồng
  nhấc, quạt gió, boing nhảy, hum bay lên/xuống, bíp xe trên mũ, giấy tờ,
  thở phì phò) + SFX kế thừa xe32 (SFX-125 mở màn đồng xu trọng lực,
  SFX-126 luật kích hoạt, SFX-127 rắc rối dính sàn, SFX-128 chốt cân bằng)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn "bản chờ
  giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại audio,
  không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/164s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; xu làm quầy lún → Tú dính sàn → chia nhỏ chặn giấy → rút bớt trọng lực bay lên mái hiên → trả góp cân bằng hạ xuống |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh); Na gỡ rối chia xu, Bắp kéo củ cải + ôm túi không nổi |
| Khách sao Hỏa + chủ tiệm | 7.5/10 | Khách da xanh, mũ kính trong, râu sao nhấp nháy, mắt thứ ba, đèn ngực; chủ tiệm kính + ria bạc + tạp dề CHỦ TIỆM |
| Gag tiền trọng lực | 8.0/10 | Quầy võng lún + sàn nứt, mũi tên trọng lực tím, giày dính keo tím, xu lớn chia thành xu nhỏ chặn giấy/hóa đơn, quạt thổi giấy vẫn yên, khung tranh nhà sao Hỏa, hạt trọng lực rút/trả, Tú bay bám đèn |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): xu rơi, quầy lún dần, kéo qua lại, chia xu, quạt quay, nhảy, bay lên/hạ xuống, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: trong tiệm (biển TIỆM THUÊ XE, cửa sổ sao Hỏa, kệ mũ), quầy tiệm (bảng giấy tờ/hóa đơn), sân tiệm (mặt tiền, mái hiên, đèn treo, sao Hỏa trên trời) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm KHÁCH SAO HỎA, CHỦ TIỆM), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-032 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "KHÁCH SAO HỎA TRẢ BẰNG TRỌNG LỰC?!", Tú ngạc ôm túi tiền dính sàn + khách sao Hỏa + xu lớn trên quầy lún, badge XE32, dòng "MỘT ĐỒNG XU LÀM QUẦY LÚN XUỐNG SÀN!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE32.mp4`: 1080×1920 dọc, H.264, 30fps, 4.920 khung, 164.000s,
  48.028.693 byte (~46 MB; vẽ 540×960 @15fps = 2.460 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −2,05 dBTP, LRA 1,7
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên 3 đoạn
  540×960 (seg1/2/4, mỗi đoạn 615 khung): không khung đen, không đóng băng.
- `XE32.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE32.jpg`: 1080×1920. `XE32-seo.json`: từ seo/XE32.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe32.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig khách sao Hỏa/
  chủ tiệm, xu/túi tiền trọng lực, quầy võng lún, keo dính giày, quạt,
  đĩa bay sao Hỏa, khung tranh nhà sao Hỏa, bảng nội quy, đèn mái hiên.
  Đoạn render + audio gốc ở `hidden_files/xe32-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Mũ kính khách sao Hỏa đục đặc + quá to, che mặt khách và đạo cụ chính
   ở gần như mọi cảnh có khách → thu nhỏ, vẽ lớp alpha trong thật.
2. Mũi tên trọng lực của túi tiền đè mặt Tú ở cảnh ôm túi → tắt mũi tên
   khi túi được ôm, chỉ giữ khi túi đặt trên quầy.
3. Xu cảnh 1, túi cảnh 2, chồng hóa đơn cảnh 10, bảng nội quy cảnh 12 bị
   tay/đầu nhân vật che chữ → vẽ đạo cụ chính sau nhân vật.
4. Túi tiền cảnh 13 đè mặt Tú, khung tranh sao Hỏa cảnh 9 đè hai nhân
   vật, nhân vật chồng đầu cảnh 5/6/16/18 → hạ túi xuống mặt quầy, vẽ
   khung tranh sau lưng, thu nhỏ + giãn khoảng cách.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Thumbnail: chữ "SAO HỎA" trên xu bị tay Tú che một phần (thấy "AO HỎA");
  cổ túi tiền chạm gần miệng Tú.
- Cảnh 11 nhãn quầy bị Na che một phần; cảnh 9 xe trên mũ Tú chạm mép
  khung tranh sao Hỏa; cảnh 15 túi tiền còn chạm chân Tú/Bắp.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại VieNeu-TTS (31/12/2026) — ĐÃ THU + MUX, CHƯA NGƯỜI NGHE DUYỆT
- Tiếp nối sau lỗi restart/OOM của worker trước: dùng lại 18/18 wav đã thu trước, thu mới 0. Engine
  VieNeu-TTS v3 Turbo CPU ONNX (`.venv-tts`), preset v3 Apache-2.0,
  không dùng 6 giọng v2 CC BY-NC. Giọng: Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Khách sao Hỏa=Adam bựa, Chủ tiệm=Thiền Tâm Đức.
  Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe32_xe33_xe34.py`, wav từng câu
  `assets/tts-thu/giong/XE32-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Mux (`cong-cu-am-vfx/mux_giong_xe32_xe33_xe34.py`, log
  `assets/tts-thu/giong/mix-log.json`): thoại đặt start+0,15s từng cảnh,
  không câu nào tăng tốc (tempo 1,0 cả 18 câu), tràn cảnh 0s cả 18 câu. Hình copy stream từ `XE32.mp4`
  (bản gốc không đổi). Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking
  theo thoại, loudnorm 2-pass mục tiêu −14 LUFS / TP −1,5.
- `XE32-giong.mp4`: 1080x1920 h264 30fps 2141kbps, 164.000s, 48.022.900 byte,
  aac 48000Hz 2ch 192kbps, loudnorm đo lại **-14.05 LUFS**, true peak
  -1.46 dBTP, LRA 3.3; volumedetect mean/max
  -17.0/-1.5 dB, không histogram_0db
  (không clipping).
- `XE32-upload.mp4`: 720x1280 h264 30fps 782kbps (nén từ bản giong, mục tiêu video 750kbps),
  164.000s, 18.842.982 byte, aac 48000Hz 2ch 128kbps, loudnorm đo lại
  **-14.06 LUFS**, true peak -1.27 dBTP, LRA 3.3;
  volumedetect mean/max -17.0/-1.5 dB,
  không histogram_0db (không clipping).
- Whisper small (faster-whisper CPU int8, vi, beam 5) nghe lại mẫu
  7 câu phủ mọi vai trên wav câu (cảnh tăng tốc nghe bản đã atempo),
  khớp từ trung bình **0.801** (giữ dấu) /
  **0.872** (bỏ dấu), lang_prob 1,0 mọi câu.
  Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe32_xe33_xe34.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Một đồng xu làm cả quầy lún xuống sàn kìa! | ớt, một đồng su làm cả quay lún xuống sang kia. | 0.545/0.727 |
| 2 | Khách sao Hỏa | Tiền quê tôi chứa trọng lực, càng nhiều càng nặng. | tiền quê tôi chứa trọng lực, càng nhiều càng nặng. | 1.000/1.000 |
| 3 | Na | Tiền ngoài hành tinh chứa trọng lực, nhận bao nhiêu là nặng bấy nhiêu. | viên ngoài hành tinh chứa trọng lực, nhận bao nhiêu là nặng bấy nhiều. | 0.857/0.929 |
| 5 | Chủ tiệm | Nhận tiền boa nữa là cháu dính luôn xuống đất đấy. | nhận tiền bo nữa là cháu dính luôn xuống đất đấy. | 0.909/0.909 |
| 6 | Bắp | Tú dính sàn rồi, mình kéo cậu lên như kéo củ cải nhé! | Tụ dính nó sàng rồi. Mình kéo cậu lên như kéo củ kải nhé. | 0.741/0.815 |
| 13 | Khách sao Hỏa | Tôi thuê xe thêm một tuần, trả bằng tiền trọng lực nhé. | Tôi thuê xe thêm 1 tuần, chả băng tiên trọng lực nhé! | 0.667/0.833 |
| 17 | Tú | Ơ, mình nhẹ quá, mình bay lên rồi này! | Ừ mình nhẹ quá mình bay lên rồi này | 0.889/0.889 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng/cảm xúc/độ rõ thật chưa
  được tai người xác nhận; điểm giọng chưa chấm PASS người. Cần Tu nghe
  `XE32-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội
  dung tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
