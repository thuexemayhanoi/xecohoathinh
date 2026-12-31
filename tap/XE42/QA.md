# QA — XE42 "Túi ngủ chở khách đi lạc" (bản dựng trọn tập, 31/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa: biển RỪNG THÔNG
bị badge che chữ → dời biển lên cao/nới rộng; đầu nhân vật trùng trong túi
ngủ ở cảnh 2/4/5/12/14 khi nhân vật đang đứng → bỏ đầu trong túi; cảnh 13
đầu Tú bị túi Bắp che + quầng sáng gara quá lớn → đổi thứ tự/vị trí túi, thu
quầng sáng; cảnh 8 túi bị cắt mép hai phía, cảnh 10 cọc bật không thấy,
cảnh 11 chữ BRỪM đè người, cảnh 16 tay em út cắt khung + cửa cuốn che biển
GARA, cảnh 17 xe đồ chơi che miệng em út, thumbnail chìa khóa che mặt Bắp +
badge XE42 che biển → giãn/kéo vào trong khung, hạ xe xuống tay ôm, dời
badge), trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/68/85.5/112.5/139.5/157.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại (tiếng nổ máy cảnh 11–13 và bíp
  xe chào buổi sáng cảnh 18 là tiếng động theo kịch bản, không phải giả
  thoại). Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-042…rung-thong-cam-trai-xe42.wav` (loop crossfade, gain
  theo đoạn) + nền rừng thông (gió lá thông, chim sáng, dế/cú đêm) + SFX
  synth (khóa kéo túi ngủ, ngáp, ngáy, lều căng kẽo kẹt, cọc bật, túi ngủ
  trượt, nổ máy xe, cửa gara rattle, bíp chào) + SFX kế thừa xe42
  (SFX-165 mở màn túi ngủ móc chìa, SFX-166 luật mơ đâu đi đó, SFX-167 rắc
  rối lều kéo hai phía, SFX-168 chốt gara đồ chơi cũng tính) + sting
  NCH-014 cảnh 16 + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  banner "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/162s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; thức dậy xếp hàng bến xe → luật móc chìa → tháo móc cất hộp → đêm Na mơ biển/Bắp mơ núi ăn bánh, lều kéo hai phía, cọc bật → nổ máy quen thuộc cùng mơ về gara → trượt qua rừng thông → sáng ở gara đồ chơi của em út, xe thật bíp chào |
| Nhân vật Tú/Na/Bắp/em út | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); Na kính/nơ hồng gỡ rối, Bắp mê bánh, em út to hơn hẳn đoàn trong gara đồ chơi bán gag tỉ lệ |
| Gag túi ngủ móc chìa | 8.0/10 | Túi ngủ 3 màu theo nhân vật có đầu ló/Zzz/khóa kéo/vòng móc, chìa khóa remote phát sáng + dây móc vàng nối túi–chìa, dấu X khi chưa móc, hộp chìa riêng, bong bóng mơ bến xe/bánh/biển/núi bánh/gara, vệt sáng đường mơ, lều căng rung/cọc bật, túi trượt cùng hướng |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): nhân vật nhún/đổi pose theo nhịp thoại, túi ngủ lắc/trượt, lều rung/căng lệch, thông trượt ngược cảnh 13, cửa gara mở dần, lều thu nhỏ dần cảnh 18, đom đóm/sao nhấp nháy, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Rừng thông bình minh/ngày/chiều/đêm (biển RỪNG THÔNG, lều, lửa trại, trăng sao), gara đồ chơi đêm/sáng (biển GARA ĐỒ CHƠI, cửa cuốn, kệ xe đồ chơi, cửa sổ, nhà/xe đồ chơi cao bằng đầu gối) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (kể cả "EM ÚT CỦA TÚ"), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-042 loop + nền rừng + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "TÚI NGỦ CHỞ KHÁCH ĐI LẠC! MƠ ĐÂU ĐI ĐÓ", Tú ngạc + xe vàng trên mũ, túi ngủ + chìa móc sáng, Bắp ngủ trong túi, bong bóng mơ gara, badge XE42, dòng "MÓC CHÌA XE LÀ ĐI THEO MƠ!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE42.mp4`: 1080×1920 dọc, H.264, 30fps, 4.860 khung, 162.000s,
  62,0 MB (61.989.294 byte; vẽ 540×960 @15fps = 2.430 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −2,16 dBTP, LRA 1,5
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE42.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE42.jpg`: 1080×1920. `XE42-seo.json`: từ seo/XE42.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe42.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig túi ngủ 3 màu
  có đầu ló, chìa khóa remote + dây móc, lều căng/rung, bong bóng giấc mơ
  5 loại, gara đồ chơi. Đoạn render + audio gốc ở
  `hidden_files/xe42-work/` (không để /tmp).
- Không commit/push/đăng theo lệnh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Biển RỪNG THÔNG bị badge cảnh che chữ và chữ tràn biển → dời biển lên
   cao, nới rộng biển.
2. Đầu nhân vật trùng: túi ngủ có đầu ló trong khi nhân vật đang đứng ở
   cảnh 2/4/5/12/14 → bỏ đầu trong túi ở các cảnh đó.
3. Cảnh 13 đầu Tú bị túi Bắp che kín, quầng sáng cửa gara phình như quả
   trứng cắt khung → đổi thứ tự vẽ/vị trí hai túi, thu quầng sáng.
4. Cảnh 8 túi ngủ cắt mép trái/phải, nhãn BIỂN/NÚI sát mép; cảnh 10 cọc
   bật bay khuất; cảnh 11 chữ BRỪM đè lên Tú; cảnh 16 cửa cuốn che biển
   GARA và tay em út cắt khung; cảnh 17 xe đồ chơi che miệng em út;
   thumbnail chìa khóa che mặt Bắp, badge XE42 che biển → kéo vào trong,
   giãn vị trí, hạ xe xuống tay ôm, dời badge sang phải.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ). File cuối 62 MB hơi lớn do preset faster/crf16.
- Cảnh 16 Bắp bị em út/Tú che một phần (vẫn thấy đầu); cảnh 18 xe thật +
  chữ BÍP! BÍP! nhỏ sát mép phải; thumbnail chìa khóa còn chạm má Bắp
  (mặt vẫn rõ); bong bóng mơ bến xe cảnh 1 hơi chồng biển BẾN XE.
- Dấu tiếng Việt trên biển/badge bằng DejaVu Sans Bold có chỗ lệch nhẹ
  (cùng hệ font các tập trước).
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE42-giong.mp4` + `XE42-upload.mp4` (bản cũ `XE42.mp4` giữ nguyên, md5 không đổi).
  Hình copy stream nguyên (không render lại), 1080×1920 H.264 30fps, 4860 khung,
  162s, 61,987,524 byte; audio AAC 48kHz stereo ~192kbps (ffprobe).
  Bản upload: 720×1280 H.264 30fps ~744kbps (mục tiêu 750kbps) + AAC 128k,
  17,843,818 byte, faststart (moov trước mdat).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Em út của Tú=Trúc Ly + nâng cao độ ×1,06 khi trộn (thử đối chứng cảnh 17: Whisper 0,759 giữ dấu/0,828 bỏ dấu, hoà Đoan Trang/Mai Anh, chọn phong cách tự nhiên). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE42.json`
  (`assets/tts-thu/giong/XE42-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe39_xe40_xe42.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 2,3–3,573s,
  tempo=1,0 mọi câu (không atempo, không cắt chữ), tràn cảnh 0s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe39_xe40_xe42.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,09 LUFS**, true peak -1,41 dBTP,
  LRA 4,40; bản upload **-14,10 LUFS**, true peak -1,40 dBTP.
  volumedetect max -1,4 dB (giong) / -1,4 dB (upload) → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,774** (giữ dấu) / 0,839 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe39_xe40_xe42.py`). Câu Em út cảnh 17 Whisper nghe trên bản đã nâng cao độ ×1,06 (`XE42-17-out.wav`).

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Mình ngủ dậy thấy mình xếp hàng ở bến xe kìa! | Ờ, mình ngủ dạy thấy mình xếp hàng ở bên xe kìa. | 0,75 / 1,0 |
| 2 | Na | Túi ngủ đi theo nơi chủ mơ thấy nếu móc vào chìa xe. | Tuấn ngủ đi theo nơi chủ mơ thấy nếu móc vào chiếc xe. | 0,846 / 0,846 |
| 4 | Bắp | Mình mơ đi ăn tiệc, sao túi ngủ không chở mình tới bàn tiệc? | Nhanh mơ đi ăn tiệt, sao tuối ngủ không trở mình tới bàn tiệt. | 0,643 / 0,643 |
| 8 | Na | Túi ngủ của mình kéo về phía biển, của Bắp kéo lên núi! | tuối ngủ của mình kéo về phía biển của bắp kéo lên núi. | 0,923 / 0,923 |
| 13 | Bắp | Gara trong mơ có mùi bánh nướng, mình thích giấc mơ này. | Rồi ra trong mơ có mùi bánh nướng, mình thích giấc mơ này | 0,88 / 0,88 |
| 17 | Em út của Tú | Anh Tú cắm trại trong gara đồ chơi của em từ lúc nào vậy? | Anh tụ cám chạy trong gà ra đồ chơi của em từ lúc nào vậy? | 0,69 / 0,828 |
| 18 | Na | Mơ về gara mà gara đồ chơi cũng tính, luật túi ngủ thật thà quá. | Mơ về gà ram mà gà ra đủ chơi cũng tính, luật túi ngủ thật thả quá. | 0,688 / 0,75 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi/giới vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE42-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Không commit/push/đăng ở lô này.
