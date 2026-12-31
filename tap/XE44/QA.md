# QA — XE44 "Đàn muỗi mê xe điện" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (4 vòng sửa bố cục), trích
8 khung từ MP4 cuối (`QA-contact8.jpg`, t=1.8/27.5/45.5/63.5/81.5/99.5/
126.5/156.5s) mở xem, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.
Scratch ở `hidden_files/xe44-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe44
  `assets/nhac/NHAC-044…xe44.wav` loop crossfade + SFX kế thừa xe44 (SFX-173
  mở màn, SFX-174 luật cảnh 2, SFX-175 rắc rối cảnh 6, SFX-176 chốt cảnh 18)
  + SFX synth (muỗi vo ve, dế mèn/rừng đêm, đèn nhấp nháy click, ổ sạc hum +
  bíp, kéo khóa lều, bước chân cỏ, lửa trại nổ lép bép, ngáp slide, hắt xì)
  + phụ đề đốt theo thoại kèm tên người nói + SRT riêng, nhãn
  "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT, mux lại
  audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/158s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; muỗi cắm vòi ổ sạc → luật hút điện phát sáng vàng → lều Tú sáng như đèn lồng → đèn mini cạnh biển chỉ lối, muỗi thành đèn đường lối mòn → tự duy trì nạp sạc → chốt muỗi pin yếu đậu mũi Tú, hắt xì |
| Nhân vật Tú/Na/Bắp/Bác kiểm lâm | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam ôm gối, Bác kiểm lâm mũ rộng vành + gile xanh + sổ tay. Cảnh đông (5/13/15) nhân vật còn chen nhẹ |
| Gag muỗi điện | 7.5/10 | Hàng muỗi cắm vòi vào 4 ổ sạc + hàng chờ, bụng phát sáng vàng theo đèn xe, đàn bay vòng quanh đèn nhấp nháy/lều/biển chỉ lối, lều sáng rực bóng muỗi bên trong, muỗi xếp hàng dọc lối mòn, vòng đời mờ dần về ổ sạc–sáng lên thay chỗ, muỗi nhấp nháy trên mũi Tú. Muỗi ở khung nhỏ hơi giống ong |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): cánh muỗi đập, đàn orbit/stream theo vệt sáng, Bắp chạy ôm gối, đoàn đi bộ lối mòn, đèn nhấp nháy, lửa trại, Zzz, hắt xì + tia bắn, camera zoom/pan từng cảnh + máy rung cảnh 6/7, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 biến thể đêm: bìa rừng ổ sạc, bãi trại (lều xa, dây đèn, lửa trại), lối mòn trong rừng (đường mòn giữa thông); trăng sao, đom đóm, biển tên bối cảnh. Quầng sáng lều cảnh 6/7/8 còn thành đĩa olive rõ |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-044 loop + vo ve/dế mèn/đèn click/ổ sạc/khóa lều/bước chân/hắt xì đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "ĐÀN MUỖI / MÊ XE ĐIỆN?! / HÚT ĐIỆN = PHÁT SÁNG VÀNG", Tú ngạc nhiên + xe trên mũ, đàn muỗi sáng + hàng cắm vòi ổ sạc 88%, badge XE44, dòng "MUỖI THÀNH ĐÈN ĐƯỜNG LỐI MÒN!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE44.mp4`: 1080×1920 dọc, H.264, 30fps, 4.740 khung, 158.000s,
  56.951.032 byte (~54 MB; vẽ 540×960 @15fps = 2.370 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 158s, crf 18).
- Âm thanh AAC 48kHz stereo 192kbps. Loudnorm đo pass 1 trên bản mix:
  −17,63 LUFS / TP −1,00 dBTP; chỉnh gain +3,65 dB + limiter 0,891
  (level=false) theo số đo, đo lại trên MP4 cuối: **−14,04 LUFS**
  integrated, true peak −0,68 dBTP, LRA 2,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen,
  không đóng băng.
- `XE44.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE44.jpg`: 1080×1920. `XE44-seo.json`: từ seo/XE44.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe44.py` (stills/segment/audio/thumb/srt/seo), kế
  thừa Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm muỗi phát sáng,
  ổ sạc xe điện, xe điện đèn pha nhấp nháy + dây sạc, lều đèn lồng, biển chỉ
  lối + đèn mini, bác kiểm lâm, lửa trại + 3 bối cảnh rừng đêm.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Alpha vẽ Stage không blend (PIL thay alpha) → quầng sáng thành đĩa vàng
   đặc che cảnh: trộn màu glow thủ công với nền đêm (`blend()`), halo lều chỉ
   khi sáng mạnh; cánh muỗi ellipse ngang giống tai ong → cánh chéo trong,
   bụng thon dài phát sáng, chân que dài.
2. Nhân vật che/khuất nhau và cắt khung: Tú/Na/Bắp/bác kiểm lâm/biển chỉ lối/
   ổ sạc tràn mép hoặc chồng mặt ở cảnh 1/2/4/5/7/8/11/12/13/15/16 → giãn
   khoảng cách, thu nhỏ, biển ≤596, vẽ Tú sau Na cảnh 5, bỏ biển cảnh 2 và
   ổ sạc cảnh 8; ổ cắm nâng lên giữa thân ổ sạc để hàng muỗi cắm vòi nhìn rõ;
   nhãn "LỀU TÚ" đưa vào trong lều; chữ "SẠC XE ĐIỆN" thu vừa màn hình;
   lửa trại bị quầng sáng đè → vẽ quầng trước ngọn lửa; muỗi trên mũi Tú hạ
   xuống đúng mũi, thu nhỏ.
3. Thumbnail quầng lều thành đĩa olive lớn, muỗi to giống củ cà rốt → giảm
   glow lều, bụng muỗi tròn/ngắn hơn, thu nhỏ đàn muỗi. Mux đầu bị gián đoạn
   (moov atom not found, file dở 1,3 MB) đã phát hiện và mux lại trọn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Muỗi khung nhỏ hơi giống ong; quầng sáng lều cảnh 6/7/8 còn đĩa olive;
  sổ tay bác kiểm lâm cảnh 12 bị Tú che một phần; cảnh đông (5/13/15) nhân
  vật chen nhẹ, biển chỉ lối đôi lúc bị nhân vật che một phần chữ.
- File MP4 54 MB (crf 18, cảnh đêm nhiều chi tiết); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, tiếp nối sau restart/OOM; thay mục HOLD ở trên)
- Kiểm wav trước khi thu: `assets/tts-thu/giong/XE44-NN.wav` có 0/18 file
  (worker trước lỗi restart drain/OOM trước khi thu) nên thu mới đủ 18 câu;
  6 wav thử vai phụ có sẵn được dùng lại để chốt preset (không thu lại).
  Chạy tuần tự nhẹ CPU (nice/taskset 2 core), không chạm tập khác.
- File mới: `XE44-giong.mp4` (bản cũ `XE44.mp4` giữ nguyên, md5 không đổi) +
  `XE44-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 4,740 khung, 158s,
  56,950,283 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
  Bản upload 720×1280 H.264 ~745kbps (mục tiêu 750k) + AAC 128k,
  17,423,307 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Bác kiểm lâm=Thiện Minh (cùng preset XE43, đối chứng cảnh 7 XE43: 0,846/0,846).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE44.json`
  (`assets/tts-thu/giong/XE44-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe43_xe44_xe45.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 1.901–3.776s, tempo=1,0 cả 18 câu;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log-xe43-xe45.json`,
  script `cong-cu-am-vfx/mux_giong_xe43_xe44_xe45.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,07 LUFS** integrated, true peak
  -1,42 dBTP, LRA 4,1; bản upload -14,08 LUFS, true peak
  -1,42 dBTP. volumedetect max -1,4 dB (giong) / -1,4 dB (upload),
  không histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0.782** (giữ dấu) / 0.845 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa-xe43-xe45.json`
  (script `cong-cu-am-vfx/whisper_qa_xe43_xe44_xe45.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Đàn muỗi cắm vòi thành hàng vào ổ sạc kìa! | Ừ, đàn mũi cấm voi thành hàng vào ổ sạc kia, | 0,545 / 0,818 |
| 2 | Na | Muỗi hút điện sẽ phát sáng theo màu đèn xe, | mũi hút điện sẽ phát sáng theo màu đèn xe, | 0,900 / 0,900 |
| 4 | Bắp | Muỗi no điện rồi có đốt người nữa không, mình sợ ngứa lắm, | Ngũi nà điện, rồi có đốt người nữa không? Mình sợ ngứa lắm, | 0,846 / 0,846 |
| 8 | Bác kiểm lâm | Muỗi điện vào lều là không ngủ được đâu cháu, sáng chói mắt, | Mối điện vào lều là không ngủ được đâu cháu, sáng chói mắt, | 0,923 / 0,923 |
| 12 | Bác kiểm lâm | Đèn đường muỗi điện này tiết kiệm điện nhất bìa rừng, | Đèn đường nguối điện này kết kiệm điện nhất bia dừng, | 0,636 / 0,727 |
| 16 | Na | Muỗi hết điện sẽ về ổ sạc nạp tiếp, đèn đường tự duy trì, | Mỗi hết điện sẽ về ổ xác nạp tiếp, đèn đường tự duy trì, | 0,857 / 0,857 |
| 18 | Bác kiểm lâm | Một con muỗi bay về đậu trên mũi Tú báo pin yếu kìa, | Một con muối bay về đậu trên muối tú báo piên yếu kìa, | 0,769 / 0,846 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE44-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
