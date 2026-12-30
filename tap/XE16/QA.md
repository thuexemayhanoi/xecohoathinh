# QA — XE16 "Săn mây bị mây săn" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 19 cảnh trước render (3 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/24/42/69/87/104/123/158s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (đã gỡ 30/12/2026, xem mục cuối file)
- Cùng tình trạng XE01/XE12: không có TTS Việt local dùng được trên máy.
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền + tiếng động synth
  (flash/máy ảnh tách tách đúng mốc chớp hình, gió núi, đàn mây xì xào, loa mây bíp,
  hộp bánh lăn, giấy ảnh sột soạt, còi bip xe trên mũ) + phụ đề đốt theo thoại kèm
  tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Bong bóng thoại
  "TÁCH! TÁCH!" / "ĐỨNG YÊN NÀO!" / "CHỤP TẬP THỂ!" / "CHỈ THẤY MŨ?!" giúp đọc gag
  khi chưa có giọng. Khi có TTS: thu 19 câu theo SRT, mux lại audio, không cần
  render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 19 cảnh/162s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chốt "chỉ chụp mũ" cảnh 15–19 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt) |
| Na / Bắp | 7.5/10 | Na kính tròn + nơ hồng leo đá xếp hàng; Bắp áo cam ôm hộp bánh, mò bánh trong tối. Vài khung nhóm đứng sát nhau |
| Mây nhiếp ảnh / trợ lý / đàn mây | 8.0/10 | Mây trắng băng đỏ sao vàng giơ máy đuổi + lượn vòng chụp lia lịa; trợ lý nơ hồng cầm bảng "HẮT SÁNG" chỉ áo vàng; đàn 10 mây cầm máy chen che mặt trời rồi xếp hai hàng |
| Gag che nắng + xếp hàng + ảnh mũ | 8.0/10 | Trời tối sầm khi đàn mây phủ kín (cảnh 6–10), tia nắng lọt khe giữa hai hàng (11–12), flash tập thể đếm 3-2-1 (13), ảnh rửa hiện dần chỉ thấy 10 mũ + mũ xe của Tú ở giữa (14–15) |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): Tú chạy né flash, mây lượn vòng/bay đuổi, đàn mây kéo tới–xếp hàng–bay xa, hộp bánh lăn, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh đỉnh núi bình minh | 8.0/10 | Trời tím–hồng–cam, mặt trời mọc, biển mây dưới đỉnh, núi tuyết xa, thông, biển "SĂN MÂY"; tối/ sáng theo đàn mây che–mở nắng |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm MÂY NHIẾP ẢNH, MÂY TRỢ LÝ), đọc rõ; SRT 19 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc synth vòng C–G–Am–F đổi tempo/tâm trạng 8 đoạn (ruột đuổi → tối căng → nắng ấm) + SFX đúng hành động, shutter khớp flash hình. Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng, Tú + Na ngạc nhiên, mây nhiếp ảnh giơ máy flash, trợ lý bảng hắt sáng; máy ảnh hơi sát đầu Na |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE16.mp4`: 1080×1920 dọc, H.264, 30fps, 4.860 khung, 162.000s, 118.4 MB
  (vẽ 540×960 @15fps = 2.430 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo, loudnorm 2-pass: đo lại **−14.12 LUFS** integrated,
  true peak −1.41 dBTP, LRA 3.5 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE16.srt`: 19 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE16.jpg`: 1080×1920. `XE16-seo.json`: từ seo/XE16.json, chapters đủ 19 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe16.py` (stills/segment/audio/thumb/srt), dùng tu.py/chars.py,
  thêm nhân vật mây nhiếp ảnh/trợ lý/đàn mây, máy ảnh + flash, bảng hắt sáng,
  loa mây, tấm ảnh chỉ-thấy-mũ, trạng thái trời tối–nắng lọt theo thời gian.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Tay mây thành thanh trắng đè ống kính máy ảnh → bỏ vẽ lại tay sau máy ảnh, hạ tay bảng hắt sáng.
2. Zoom camera cắt mép nhân vật/bong bóng/biển "SĂN MÂY" → giảm zoom, giãn vị trí nhân vật, dời biển/bong bóng vào trong.
3. Mây nhiếp ảnh đứng giữa che mặt trời + tia nắng cảnh 11 → đưa lên cao, tăng độ đậm tia nắng, trời tối tan sớm hơn.
4. Hộp bánh cảnh 12 và tấm ảnh cảnh 14 bị nhân vật vẽ sau che mất → đổi thứ tự vẽ, ảnh vẽ sau cùng.
5. Tấm ảnh rửa hiện dần thành trắng xóa (PIL thay alpha khi vẽ trực tiếp lên RGBA) → alpha_composite đúng; caption co theo khổ ảnh.
6. PIL lỗi rounded_rectangle với toạ độ float ở hộp nhỏ (đèn flash máy ảnh đàn mây) → helper `rr()` làm tròn + kẹp radius, quét 810 khung kiểm chứng.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Mũ trong tấm ảnh tập thể nhìn hơi giống vòng tròn màu; nhờ mũ xe của Tú ở giữa + caption + bong bóng "CHỈ THẤY MŨ?!" nên gag vẫn đọc được.
- Biển "SĂN MÂY" đôi lúc bị tay Tú che một phần chữ ở cảnh 1/4.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE16-giong.mp4` (bản cũ `XE16.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps 162s,
  audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Mây nhiếp ảnh=Adam bựa, Mây trợ lý=Đoan Trang (+ nâng cao độ ×1,06, giọng mây nhỏ lanh lảnh). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 19 câu thu từng câu theo `kich-ban/XE16.json`
  (`assets/tts-thu/giong/XE16-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe06_xe16.py`),
  đặt start+0,15s từng cảnh; mọi câu ngắn hơn cửa sổ cảnh nên **không câu nào
  phải tăng tốc** (tempo=1,0, tràn 0s, thoại dài 2,48–3,86s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe06_xe16.py`).
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.03 LUFS** integrated, true peak -1.42 dBTP,
  LRA 4.50 (mục tiêu −14 LUFS đạt). volumedetect max −1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.834** (giữ dấu) / 0.907 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe06_xe16.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Đám mây kia đang giơ máy ảnh đuổi theo mình! | Ờ, đám mây kia đang dưa máy ảnh đuổi theo mình. | 0.818 |
| 2 | Mây nhiếp ảnh | Đứng yên nào phượt thủ! Bình minh đẹp thế này không chụp là phí! | Đừng yên nào phở thủ, bình minh đẹp thế này không chụp là phí. | 0.857 |
| 4 | Na | Luật ở đây ngược đời lắm: mây cũng đi săn ảnh phượt thủ lúc bình minh. | Bột ở đây ngược đời lắm, may cũng đi xanh ảnh phụt thủ lúc đình mình. | 0.625 |
| 5 | Mây trợ lý | Anh ơi, phượt thủ áo vàng kia kìa! Chụp nhanh kẻo nắng lên! | Anh ơi! Phụt thủ áo vàng kia kìa! Chụp nhanh kèo nắng lên! | 0.846 |
| 7 | Bắp | Tối thế này sao ăn sáng ngắm bình minh được nữa? Bánh của mình đâu rồi? | Tối thế này sao ăn sáng ngắm bình minh được nữa, bánh của mình đâu rồi? | 1.000 |
| 19 | Mây nhiếp ảnh | Mai lại lên nhé! Nhớ đội mũ đẹp, tụi này chỉ chụp mũ thôi! | Mai lại lên nhá, nhớ đợi mũ đẹp, tụi này chỉ chụp mũ thôi! | 0.857 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE16-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
