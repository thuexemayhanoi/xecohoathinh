# QA — XE29 "Tour ngắm khủng long bằng gương hậu" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: nhân vật mép
trái/phải bị cắt → kéo vào trong; khủng long con/mẹ trong gương quá nhỏ,
mờ → phóng to + bóng mẹ đậm màu có mắt/bụng sáng; sổ tay cảnh 16 che mặt
Na, lá địa chỉ cảnh 18 bị Tú/Na che chữ → dời/rút chữ/bỏ Na thừa cảnh cuối;
badge cảnh 12 bị cắt mép, bong bóng BÍP BÍP bị badge đè → căn giữa/dời xuống;
biển RỪNG CỔ/ĐƯỜNG MÒN/CỔNG GƯƠNG bị camera cắt → lùi biển vào trong),
trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.6/28/48/66.5/84.5/111.5/138.5/156.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại (bíp bíp là còi xe vàng mini trên
  mũ theo đúng kịch bản cảnh 11–13, không phải giả thoại). Bản này có nhạc
  nền kế thừa `assets/nhac/NHAC-029…xe29.wav` (loop crossfade, gain theo
  đoạn) + nền rừng liên tục (lá xào, chim hót rải rác) + SFX synth (lưỡi
  liếm gương, khủng long con chít chít, bước chân khổng lồ + rung đất, gương
  rung/chime quá khứ, pop chui qua gương, bíp bíp xe trên mũ, gập gương,
  tim đập thình thịch, mẹ khủng long gầm trầm) + SFX kế thừa xe29 (SFX-113
  mở màn lưỡi liếm gương, SFX-114 luật chạm mặt kính, SFX-115 rắc rối đàn
  con chui ra, SFX-116 chốt mẹ xin địa chỉ mũ) + phụ đề đốt theo thoại kèm
  tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có
  TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/161s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; lưỡi liếm gương → gương hiện quá khứ → con chạm kính chui ra bám xe vàng tưởng là mẹ → dụ về bằng xe mini trên mũ bíp bíp → gập gương → mẹ thò đầu xin địa chỉ mua mũ |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh không che mặt); Na cảnh báo/ghi sổ, Bắp ôm ngực tim đập |
| Gag gương quá khứ + khủng long | 8.0/10 | Gương hậu oval lớn có vệt sáng quét/bong bóng thời gian, lưỡi hồng khổng lồ liếm sạch bụi, đàn con vàng-xanh mắt tròn xoe chạy/xếp hàng/vẫy đuôi qua gương, bóng mẹ cổ dài tiến sát kính rồi thò đầu chỉ mũ, lá dương xỉ viết địa chỉ |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): gương rung/ripple, đàn con chạy bước chân + vẫy đuôi, mặt đất rung khi mẹ tới, lá bay, xe chạy chậm tour, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 bối cảnh: rừng cổ, đường mòn rừng cổ, cổng gương quá khứ (dương xỉ khổng lồ, cây cổ thụ, núi lửa xa, biển gỗ từng khu) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-029 loop + nền rừng + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "TOUR NGẮM KHỦNG LONG BẰNG GƯƠNG HẬU!", Tú ngạc + xe vàng trên mũ, gương đàn con + lưỡi hồng, badge XE29, dòng "LƯỠI KHỔNG LỒ LIẾM GƯƠNG!" |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE29.mp4`: 1080×1920 dọc, H.264, 30fps, 4.830 khung, 161.000s,
  83,7 MB (87.802.310 byte; vẽ 540×960 @15fps = 2.415 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,05 LUFS** integrated, true peak −2,08 dBTP, LRA 1,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản 540×960:
  không khung đen, không đóng băng.
- `XE29.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE29.jpg`: 1080×1920. `XE29-seo.json`: từ seo/XE29.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe29.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig gương hậu cổng
  quá khứ, khủng long con vàng-xanh, mẹ khủng long (bóng trong gương +
  thò đầu chỉ mũ), lưỡi khổng lồ, sổ tay Na, lá địa chỉ.
  Đoạn render + audio gốc ở `hidden_files/xe29-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật ở x≈130–150/632–648 bị cắt nửa mặt ở mép khung nhiều cảnh →
   kéo vào x≈146–182/606–620, hạ nhân vật "bay" cảnh 7/10/13 xuống gần đất.
2. Khủng long trong gương quá nhỏ, bóng mẹ là mảng xanh mờ không đọc được
   → phóng đàn con trong gương ~1,5×, bóng mẹ đậm màu + bụng sáng + mắt to.
3. Sổ tay cảnh 16 che kín mặt Na, tim che miệng Bắp; lá địa chỉ cảnh 18 bị
   Tú/Na che chữ, đầu mẹ bị badge/bong bóng đè → dời sổ sang cạnh, tim sang
   bên ngực, rút chữ lá, vẽ lá sau Tú, bỏ Na thừa cảnh cuối, mẹ phóng to.
4. Badge cảnh 12 lệch phải bị cắt, bong bóng BÍP BÍP nằm dưới badge; biển
   gỗ bị camera zoom cắt chữ → badge căn giữa, bong bóng dời xuống, biển
   lùi vào trong.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Bóng mẹ trong gương cảnh 8/9/17 vẫn là silhouette đơn giản, đọc được nhờ
  mắt/bụng sáng nhưng chưa chi tiết; biển gỗ vài cảnh vẫn bị lá cây/camera
  che nhẹ một chữ.
- Cảnh 6/7/10 đàn con tụm quanh xe hơi chồng nhau; chữ "NHÉ!" trên lá
  cảnh 18 bị khủng long con che một phần.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE29-giong.mp4` (bản cũ `XE29.mp4` giữ nguyên, md5 không đổi) +
  `XE29-upload.mp4` nén từ bản giong. Hình bản giong copy nguyên stream
  (không render lại), 1080×1920 H.264 30fps, 4.830 khung, 161s,
  87.801.532 byte; audio AAC 48kHz stereo 192kbps (ffprobe đếm khung).
  Bản upload 720×1280 H.264 ~739kbps (mục tiêu 750k) + AAC 128k,
  17.618.916 byte, faststart (moov trước mdat, kiểm byte đầu file).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, không vai phụ (chỉ Tú/Na/Bắp).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE29.json`
  (`assets/tts-thu/giong/XE29-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe27_xe29_xe30.py`),
  đặt start+0,15s từng cảnh; thoại đặt dài 1,992–3,335s, tempo=1,0 cả 18 câu;
  tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe27_xe29_xe30.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,11 LUFS** integrated, true peak
  -1,42 dBTP, LRA 3,6; bản upload -14,12 LUFS, true peak
  -1,35 dBTP. volumedetect max −1,5 dB (giong) / −1,4 dB (upload),
  histogram_0db không có → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,777** (giữ dấu) / 0,810 (bỏ dấu), lang_prob 1,0
  mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe27_xe29_xe30.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ/bỏ dấu |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Cái lưỡi khổng lồ liếm sạch gương hậu kìa! | Ơ, cái lưỡi khổng lồ liếm sạch cơm hậu kìa. | 0,900 / 0,900 |
| 2 | Na | Gương hậu của cậu đang hiện quá khứ: rừng cổ thời khủng long. | Hương hậu của cậu đang hiện quá khứ, dừng cổ thời khủng lòng. | 0,769 / 0,846 |
| 4 | Bắp | Khủng long con trong gương dễ thương quá, nó nhìn mình kìa. | Cũng là một con trong gương dễ thương quá. Nó nhìn mình kìa. | 0,800 / 0,800 |
| 8 | Na | Phải dụ cả đàn trở lại rừng cổ qua gương, trước khi mẹ chúng tìm tới. | phải dụ cả đan trở lại dừng cổ qua gương trước khi mệnh chúng tỉnh tới. | 0,750 / 0,812 |
| 9 | Tú | Mẹ khủng long sắp bước qua gương rồi, nhanh lên Na! | Mẹ Khủng Long sắp bước qua gương rồi, nhanh lên à! | 0,909 / 0,909 |
| 16 | Bắp | Tour khủng long kết thúc, tim mình vẫn đập thình thịch. | Từ khủng lòng kết thúc, tim mình vẫn đặt thành thịt. | 0,545 / 0,636 |
| 18 | Tú | Khủng long mẹ thò đầu ra xin địa chỉ mua mũ luôn rồi! | Cũng lắm mẹ thò đầu ra xin để chỉ mua mũ luôn rồi. | 0,769 / 0,769 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE29-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
