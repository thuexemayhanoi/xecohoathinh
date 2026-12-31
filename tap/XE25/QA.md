# QA — XE25 "Bản đồ kho báu trên lốp" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.8/28/48/68/88/118/146.5/165s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10. Scratch ở `hidden_files/xe25-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe25
  `assets/nhac/NHAC-025…xe25.wav` loop crossfade + SFX kế thừa xe25 (SFX-097
  mở màn, SFX-098 luật cảnh 2, SFX-099 rắc rối cảnh 4, SFX-100 chốt cảnh 18)
  + SFX synth (sóng biển rì rào suốt tập, hải âu, bánh lăn trên cát, đào cát,
  xẻng chạm rương, rương mở kẽo kẹt, giấy nhắn sột soạt, bơm hơi xì theo nhịp,
  còi xe trên mũ kêu yếu cảnh 12 theo kịch bản, máy xe chạy dọc bãi, gió cát,
  chuông leng keng dấu X) + phụ đề đốt theo thoại kèm tên người nói + SRT
  riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo
  SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/169s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; dấu X hiện trên vệt bánh → bảng luật một vòng = một bản đồ → lăn quá đà hàng trăm dấu X → chấm sơn van, in riêng một vòng trên cát ẩm → bản đồ tới cây dừa nghiêng → đào rương, kho báu là bơm + giấy "lốp non đấy" → bơm căng, chôn lại rương + thêm giấy bánh → vệt bánh in dấu X cuối chào đảo Cát |
| Nhân vật Tú/Na/Bắp/Bác ngư dân | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam, Bác mũ rơm + ria + lưới cá. Cảnh đông người (4/8) còn chen nhẹ |
| Gag bản đồ trên lốp | 8.0/10 | Vệt bánh + dấu X phát sáng, lốp phóng to hoa văn quay + van chấm sơn đỏ, vòng cung "ĐÚNG 1 VÒNG" quanh bánh trước, bản đồ in trên cát (đường đứt nét, dừa, dấu X, la bàn), bãi dấu X chồng chéo, rương gỗ mở ra bơm + giấy nhắn, lốp xẹp vành chạm cát rồi bơm căng tròn |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): xe lăn/chạy dọc bãi tung cát, dấu X hiện dần, gió thổi mờ dấu X cũ, cọ sơn chấm van, van đỏ quay đúng một vòng, Bắp đào cát + cát bay, rương trồi lên/mở nắp, giấy nhắn bay, tay bơm nhấp + ống hơi + lốp phồng dần, chôn lại rương, sóng vỗ bờ + hải âu + dừa đung đưa + cua giật mình, camera zoom/pan từng cảnh + máy rung cảnh 3/8, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 biến thể: đảo Cát ngày (bảng ĐẢO CÁT, cờ tam giác, thuyền, đảo xa), bãi cát ẩm + dừa nghiêng, chỗ rương nắng vàng; vỏ sò/sao biển/cua. Đảo xa xanh đôi lúc trông như bụi cây sau đầu nhân vật |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-025 loop + sóng biển/hải âu/bánh lăn cát/đào cát/rương/giấy/bơm hơi/máy xe đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "BẢN ĐỒ KHO BÁU / TRÊN LỐP XE! / 1 VÒNG BÁNH = 1 BẢN ĐỒ?!", Tú ngạc nhiên + xe trên mũ, Na chỉ tay, dấu X đỏ + vệt bánh + rương + bơm, badge XE25, dòng "DẤU X TRÊN CÁT — KHO BÁU LÀ CÁI BƠM?!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE25.mp4`: 1080×1920 dọc, H.264, 30fps, 5.070 khung, 169.000s,
  64.828.894 byte (~62 MB; vẽ 540×960 @15fps = 2.535 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 169s).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass linear: đo lại
  **−14,02 LUFS** integrated, true peak −1,03 dBTP, LRA 2,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE25.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE25.jpg`: 1080×1920. `XE25-seo.json`: từ seo/XE25.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe25.py` (stills/segment/audio/thumb/srt/seo), kế thừa
  Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm vệt bánh/dấu X, lốp
  hoa văn + van sơn, bản đồ in trên cát, bảng luật, rương kho báu, bơm xe +
  ống hơi, xẻng đào, giấy nhắn, bác ngư dân, cua, thuyền + 3 bối cảnh đảo.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Bảng luật bị đầu Tú che + chữ tràn panel, bản đồ in trên cát bị hộp phụ đề
   che mất nửa dưới (cảnh 7/13), giấy nhắn khuất sau đầu (cảnh 11) → dời
   panel/bản đồ/giấy, thu nhỏ chữ, giãn nhân vật.
2. Chữ "LỐP NON ĐẤY!" tràn giấy nhắn, dải "BÃI CÁT ẨM PHẲNG" tràn mép, lá dừa
   zigzag như núi → chữ tự co theo bề ngang giấy, vẽ lá dừa cong mềm.
3. Cảnh 4/8/15/16 nhân vật chen che mặt nhau, Bắp bị cắt mép phải (cảnh 12),
   bơm/bản đồ bị Na che (cảnh 13), thumbnail Na che dấu X/rương → giãn người,
   thu nhỏ, dời đạo cụ.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (4/8) nhân vật còn chen nhẹ; dải chữ bãi cát ẩm cảnh 6 bị
  chân nhân vật che một phần; đường đứt nét trên bản đồ in hơi mờ ở khung nhỏ;
  bảng ĐẢO CÁT đôi lúc bị đầu nhân vật che một phần.
- File MP4 62 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE25-giong.mp4` + `XE25-upload.mp4`
- Tiếp nối worker trước bị restart/OOM: kiểm tra thấy 0 wav XE25 lúc bắt đầu
  (script + đối chứng vai phụ còn nguyên), thu mới đủ 18 câu, tuần tự từng tập.
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (4), Bác ngư dân=Thiền Tâm Đức (3; Nam·Bắc·kể chuyện, thử đối chứng cảnh 5 Whisper 0,933/bỏ dấu 1,000 > Thiện Minh 0,600 > Thanh Bình 0,533; tuổi giọng chưa nghe). Bảng giọng `assets/tts-thu/bang-giong.md`; script
  `cong-cu-am-vfx/thu_giong_xe24_xe25_xe26.py` (+ đối chứng
  `thu_vai_phu_xe24_xe25_xe26.py`/`whisper_vai_phu_xe24_xe25_xe26.py`, wav thử
  `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu `assets/tts-thu/giong/XE25-NN.wav`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe24_xe25_xe26.py`).
  Hình copy stream, bản gốc `XE25.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại `XE25-giong.mp4` **-14.09 LUFS** integrated, true peak -1.46 dBTP,
  LRA 3.40; ffprobe 1080×1920 H.264 30/1, 5070 khung, 169.000s,
  AAC 48kHz stereo 192kbps, 64,827,820 byte. Volumedetect max -1.5 dB,
  histogram_0db không có (0 mẫu clipping).
- `XE25-upload.mp4`: 720×1280 H.264 750kbps + AAC 128kbps faststart, 18,904,009 byte,
  169.000s, đo lại -14.10 LUFS, true peak -1.38 dBTP, max -1.4 dB, không clipping.
- Cảnh 4 (Bắp) lần 1 Whisper bỏ dấu 0,455 (<0,5) → thu lại 1 lần, bản mới khớp 0,636/0,727; bản cũ giữ ở `assets/tts-thu/giong/thu-vai-phu/XE25-04-lan1.wav`. Chữ "X" Whisper nghe thành "ít" cả 2 lần.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.704** (giữ dấu) / 0.809 (bỏ dấu),
  thấp nhất bỏ dấu 0.600. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json` (script `cong-cu-am-vfx/whisper_qa_xe24_xe25_xe26.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---|---|---|---|---|
| 1 | Tú | Ơ? Vệt bánh trên cát hiện một dấu X kìa! | Ờ, về bánh trên các hiện một giấu ích kia. | 0.400/0.600 |
| 2 | Na | Hoa lốp chỉ in bản đồ đầy đủ khi bánh quay đúng một vòng. | Hòa lốt chỉ in bản đồ đầy đủ khi bánh quay đúng một phòng. | 0.786/0.857 |
| 4 | Bắp | Hàng trăm dấu X rồi, kho báu ở dấu nào đây? | Ăn trăm dấu ít rồi, khò bão ở dấu nào đây? | 0.636/0.727 |
| 5 | Bác ngư dân | Lăn quá đà thì bản đồ rối tung, đảo này ai cũng mắc lỗi đó. | Lần quá đà thì bản đồ rối tung, đảo này ai cũng bắt lỗi đó. | 0.867/0.933 |
| 11 | Bác ngư dân | Đọc lời nhắn đi cháu, đảo Cát gửi cho người tìm kho báu đấy. | Đọc lời nhắn đi cháu, đạo các gửi cho người tìm kho báo đây. | 0.714/0.857 |
| 16 | Na | Để lại bơm và lời nhắn cho người tìm kho báu tiếp theo nhé. | Để lại bơm vào lời nhắn cho người tìm kho báo tiếp theo nhé. | 0.857/0.857 |
| 18 | Tú | Về thôi, lốp căng, bản đồ rõ, kho báu đã tìm thấy! | Về thôi, lúc càng bản đồ rõ khó bao đã tìm thấy. | 0.667/0.833 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — đây là QA máy (Whisper/ffprobe/loudnorm),
  chưa chấm PASS chất giọng; chờ Tu nghe duyệt trước khi đăng. Chưa commit/push/đăng.
