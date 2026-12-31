# QA — XE43 "Bếp dã ngoại nấu ra phụ tùng" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: biển khu vực
tràn chữ → rút ngắn/thu font; chữ "XE THIẾU BUGI"/biển cảnh báo/sổ cắm
trại/kính lúp hạt cơm rộng hơn hộp và bị tay nhân vật đè → vẽ đạo cụ chữ
sau nhân vật + thu font/nới hộp; bóng đèn cảnh 4 bị tay Bắp che → dời nồi;
dây ga cảnh 5 + phụ tùng cảnh 6 bị Tú che → vẽ nồi tiền cảnh sau Tú; cảnh
8 rối lớp đẩy xe/xe Na/nồi → tách lớp sau-trước + pill chữ vẽ cuối; biển
"THIẾU MỘT BỮA TỐI NGON" cảnh 9 khuất sau chân Tú → nâng biển + vẽ xe đồ
chơi sau Tú; bao gạo cảnh 10 sau Tú → vẽ sau + dời phải; xô nước cảnh 16
khuất sau bác kiểm lâm → vẽ sau nhân vật; hạt cơm trong kính lúp mờ →
tăng tương phản + chữ trong tròng kính; thumbnail tay Tú che bugi → đổi
pose cheer, thu độ lệch nắp nồi), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/28/48/68/88/108/138/164.5s) mở xem, mở xem
thumbnail cuối, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-043…xe43.wav` (loop crossfade, gain theo đoạn) + nền
  suối chảy liên tục + chim hót rải rác + SFX synth (lửa bếp reo, nồi sôi
  ùng ục, bugi kim loại clank/ting, nổ máy xe, biến hình pop, bụng réo,
  đẩy xe whoosh, ăn cơm, bút ghi sổ, dội nước dập lửa xì hơi) + SFX kế
  thừa xe43 (SFX-169 mở màn nồi nấu bugi, SFX-170 luật kích hoạt, SFX-171
  rắc rối cả đoàn đói, SFX-172 chốt cơm tí hon) + phụ đề đốt theo thoại
  kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu.
  Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/169s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; gắp bugi trong nồi → luật xe gần nhất → trứng ra bóng đèn, mì ra dây ga → đoàn đói → bác kiểm lâm chỉ biển → đẩy xe thật ra xa dính xe Na thiếu gương → xe đồ chơi thiếu bữa tối → cơm thật → ăn cùng bác → ghi sổ quy tắc → bugi dự phòng → dập lửa → hạt cơm bé tí đúng cỡ xe đồ chơi |
| Nhân vật Tú/Na/Bắp/Bác kiểm lâm | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); bác kiểm lâm áo xanh lá/mũ vành rộng/huy hiệu lá chỉ biển/dập lửa nhắc; Na gỡ rối đặt xe đồ chơi/ghi sổ, Bắp mê ăn ôm bụng/cầm bát/gắp cơm bằng tăm |
| Gag bếp nấu phụ tùng | 8.0/10 | Nồi bếp dã ngoại lửa reo, bugi/bóng đèn/dây ga/gương/cơm/cơm tí hon nhô lên từ nồi có hơi nước + tia sáng, biển xe đồ chơi "THIẾU MỘT BỮA TỐI NGON!", kính lúp phóng hạt cơm bé tí |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): suối chảy, lá rơi, chim bay, lửa nhảy, nồi sôi bọt, hơi nước, trứng rơi/bugi bay lắp xe, Bắp đẩy xe ngang khung, khói xả, mùi cơm tim bay, nước dội dập lửa, camera zoom từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: bờ suối cắm trại, bãi trại bờ suối (lều, dây cờ), góc bếp dã ngoại chiều ấm (núi, thông, suối ngang, biển khu vực) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (kể cả Bác kiểm lâm), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-043 loop + nền suối/chim + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "BẾP DÃ NGOẠI NẤU RA PHỤ TÙNG!", Tú ngạc + xe vàng trên mũ, nồi bugi phát sáng + bóng đèn + xe đồ chơi, badge XE43, dòng "BUGI TRONG NỒI CƠM?!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE43.mp4`: 1080×1920 dọc, H.264, 30fps, 5.070 khung, 169.000s,
  57.191.199 byte (~54,5 MB; vẽ 540×960 @15fps = 2.535 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,04 LUFS** integrated, true peak −1,53 dBTP, LRA 1,3
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE43.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE43.jpg`: 1080×1920. `XE43-seo.json`: từ seo/XE43.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe43.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig bờ suối/bãi
  trại, bếp nồi biến hình, bugi/bóng đèn/dây ga/gương, xe đồ chơi + biển
  thiếu bữa tối, bác kiểm lâm, biển cảnh báo, sổ cắm trại, kính lúp hạt
  cơm tí hon.
  Đoạn render + audio gốc ở `hidden_files/xe43-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Biển "BỜ SUỐI • KHU CẮM TRẠI" tràn hộp bị thông/mặt trời che; chữ
   "XE THIẾU BUGI", biển cảnh báo, sổ cắm trại, "HẠT CƠM BÉ TÍ!" rộng hơn
   hộp, bị tay/mặt nhân vật đè → rút ngắn/thu font/nới hộp, vẽ đạo cụ chữ
   sau nhân vật.
2. Bóng đèn cảnh 4 bị tay Bắp che; dây ga cảnh 5 và phụ tùng cảnh 6 bị
   Tú che gần hết; cảnh 8 ba lớp xe/nồi chồng nhau rối → dời nồi, vẽ nồi
   tiền cảnh sau Tú, tách lớp sau (xe Na thiếu gương) / trước (Bắp đẩy
   xe) và vẽ pill chữ cuối.
3. Biển xe đồ chơi cảnh 9 khuất sau chân Tú; bao gạo cảnh 10 sau đầu Tú;
   xô nước cảnh 16 khuất sau bác kiểm lâm; hạt cơm trong kính lúp cảnh
   17 mờ trắng trên nền nhạt → nâng biển + vẽ sau nhân vật, tăng tương
   phản hạt cơm, đưa chữ vào trong tròng kính.
4. Thumbnail tay Tú giơ che bugi, nắp nồi lệch xa như đĩa bay → đổi pose
   cheer, dời nồi phải, thu độ lệch nắp.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Khung hình khá đông: pill "XE NA THIẾU GƯƠNG" cảnh 8 mép phải chạm tóc
  Na nhưng đọc rõ; trứng rơi cảnh 4 có khoảnh khắc che bóng đèn; badge
  cảnh vài lúc chạm xe trên mũ Tú; nắp nồi mở lệch vẫn hơi giống đĩa bay
  ở thumbnail.
- Lều trại phần lớn bị thông/nhân vật che, chỉ lộ mái và dây cờ.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, tiếp nối sau restart/OOM; thay mục HOLD ở trên)
- Kiểm wav trước khi thu: `assets/tts-thu/giong/XE43-NN.wav` có 0/18 file
  (worker trước lỗi restart drain/OOM trước khi thu) nên thu mới đủ 18 câu;
  6 wav thử vai phụ có sẵn được dùng lại để chốt preset (không thu lại).
  Chạy tuần tự nhẹ CPU (nice/taskset 2 core), không chạm tập khác.
- File mới: `XE43-giong.mp4` (bản cũ `XE43.mp4` giữ nguyên, md5 không đổi) +
  `XE43-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 5,070 khung, 169s,
  57,190,437 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
  Bản upload 720×1280 H.264 ~749kbps (mục tiêu 750k) + AAC 128k,
  18,710,917 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác kiểm lâm=Thiện Minh (thử đối chứng cảnh 7: Whisper 0,846/0,846 > Thiền Tâm Đức 0,769/0,846 > Thanh Bình 0,692/0,769).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE43.json`
  (`assets/tts-thu/giong/XE43-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe43_xe44_xe45.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2.256–4.083s, tempo=1,0 cả 18 câu;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log-xe43-xe45.json`,
  script `cong-cu-am-vfx/mux_giong_xe43_xe44_xe45.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,09 LUFS** integrated, true peak
  -1,43 dBTP, LRA 3,9; bản upload -14,11 LUFS, true peak
  -1,20 dBTP. volumedetect max -1,4 dB (giong) / -1,3 dB (upload),
  không histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.790** (giữ dấu) / 0.824 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa-xe43-xe45.json`
  (script `cong-cu-am-vfx/whisper_qa_xe43_xe44_xe45.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Na gắp được một chiếc bugi trong nồi kìa! | Ờ, Na khắp được một chiếc bú xong rồi kìa, | 0,500 / 0,600 |
| 2 | Na | Bếp này biến nguyên liệu thành món đồ mà xe gần nhất đang thiếu, | Bếp này biến nguyên liệu thành món đồ mà xe gần nhất đang thiếu, | 1,000 / 1,000 |
| 4 | Bắp | Vậy nấu trứng là ra bóng đèn, nấu mì là ra dây ga à? | Tại nấu trứng này ra bóng đèn, Nấu mì là gà dây gà hả? | 0,643 / 0,714 |
| 7 | Bác kiểm lâm | Bếp dã ngoại bờ suối này nổi tiếng nấu phụ tùng đấy cháu, | Bếp ra ngoại bờ suối này người kiến nấu phụ tùng để cháu, | 0,692 / 0,692 |
| 12 | Bác kiểm lâm | Cách hay đấy, bếp nấu theo nhu cầu của xe gần nhất mà, | Cái khai đấy, bếp nấu theo nhu cầu của xe gần nhất mà, | 0,846 / 0,846 |
| 16 | Bác kiểm lâm | Nhớ dập lửa bếp trước khi rời bờ suối nhé các cháu, | Nửa dập lửa bếp trước khi rời bờ suối nhé các cháu, | 0,917 / 0,917 |
| 18 | Tú | Xe đồ chơi thiếu bữa tối cỡ của nó, bếp nấu đúng cỡ luôn rồi, | Xe đồ chơi thiếu bựa tối cỡ của nó, bếp nấu đúng cỡ luôn rồi, | 0,933 / 1,000 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE43-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
