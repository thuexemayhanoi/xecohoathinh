# QA — XE48 "Bưu thiếp gửi cả người" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa: nhân vật quá
to chồng đầu/che bưu thiếp → thu chiều cao, giãn vị trí, nâng bưu thiếp;
bụi phủi cảnh 12 che mặt Tú → dời sang bên; nhãn thùng thư tràn khung →
thu chữ; xe kẹt góc tem bị cắt mép thẻ → dời vào trong; chữ HOÀN HÀNG
bị tem/đầu nhân vật che → thu chữ, dời tâm; badge đè biển NHÀ TÚ →
hạ badge; thumbnail bưu thiếp khuất sau nhân vật → nâng thẻ lên giữa),
trích 8 khung từ MP4 cuối (`QA-contact8.jpg`,
t=1.8/28/48/68/88/118/145.5/163.5s) mở xem, mở xem thumbnail cuối,
ffprobe, loudnorm đo lại trên file cuối, blackdetect + freezedetect
toàn bộ bản 540×960. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-048…buu-dien-pho-xe48.wav` (loop crossfade) + SFX
  synth (đóng dấu thump, bíp xe kẹt, chuông cửa, giấy soạt, nắp thùng
  thư kim loại, pop bật ra, whoosh bưu thiếp bay, bước chạy) + SFX kế
  thừa xe48 (SFX-189 mở màn bưu thiếp, SFX-190 luật kích hoạt,
  SFX-191 rắc rối leo thang, SFX-192 chốt hài) + phụ đề đốt theo thoại
  kèm tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu.
  Khi có TTS: thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/168s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; mặt dẹt trong bưu thiếp → bị gửi về nhà → xe kẹt góc tem → dán tem hành lý xe bật ra → quên quà → mẹ đóng dấu hoàn hàng |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc + xe vàng trên đỉnh, không che mặt); Tú dẹt trong ảnh vẫn đủ áo/khăn/quần/mũ/xe; Na kéo Tú khỏi khe thư, Bắp giữ bưu thiếp/ôm ba lô |
| Mẹ của Tú + nhân viên bưu điện | 7.5/10 | Nhân viên áo xanh chỉ bưu thiếp nói luật; mẹ ra sân hỏi quà, cầm con dấu đóng HOÀN HÀNG |
| Gag bưu thiếp/tem | 8.0/10 | Bưu thiếp trượt vào thùng thư theo chu kỳ, túi thư bay qua phố, Tú bật ra nguyên vẹn từ khe thư, xe rung kẹt răng tem kêu bíp, tem hành lý bay tới dán, xe + ba lô bật ra đáp sân, dấu đỏ HOÀN HÀNG |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): tay vẫy trong ảnh, mắt chớp, thẻ lắc/trượt, Na chạy, xe rung/bật cung, con dấu dập, bong bóng thư bay, camera zoom/pan từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 4 bối cảnh: bưu điện (biển BƯU ĐIỆN, kệ bưu phẩm, quầy, poster tem), phố nhà bay thư, mặt tiền nhà Tú có khe thư, sân nhà Tú (hàng rào, cây, đường mòn) |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm MẸ CỦA TÚ, NHÂN VIÊN BƯU ĐIỆN), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-048 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng "BƯU THIẾP GỬI CẢ NGƯỜI DẸT LÉP?!", Tú dẹt + xe trong thẻ giữa khung, Tú thật ngạc + Na, con dấu, badge XE48, dòng "DÁN TEM LÀ BỊ GỬI VỀ NHÀ!" |
| **Tổng (chưa tính giọng)** | **7.6/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE48.mp4`: 1080×1920 dọc, H.264, 30fps, 5.040 khung, 168.000s,
  56.947.712 byte (~54 MB; vẽ 540×960 @15fps = 2.520 khung duy nhất,
  scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại
  **−14,01 LUFS** integrated, true peak −1,49 dBTP, LRA 1,2
  (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên toàn bộ bản
  540×960 (2.520 khung đoạn ghép): không khung đen, không đóng băng.
- `XE48.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE48.jpg`: 1080×1920. `XE48-seo.json`: từ seo/XE48.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null
  chờ Tu.
- Engine: `engine/render_xe48.py` (stills/segment/audio/thumb/srt/seo),
  dùng tu.py/chars.py + Stage của render_xe03.py, thêm rig nhân viên
  bưu điện/mẹ, bưu thiếp + Tú dẹt + tem/thùng thư/khe thư, con dấu
  HOÀN HÀNG, ba lô, túi thư. Đoạn render + audio gốc ở
  `hidden_files/xe48-work/` (không để /tmp).

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Nhân vật h≈440 chồng đầu nhau, bưu thiếp khuất sau đầu cảnh
   2/3/8/9/10/13/16/18 → thu h 356–416, giãn vị trí, nâng thẻ.
2. Bụi phủi cảnh 12 vẽ ngay mặt Tú; nhãn "BƯU THIẾP VÀO ĐÂY" tràn
   khung thùng thư → dời bụi, thu chữ nhãn.
3. Xe kẹt góc tem cắt mép thẻ cảnh 8/9/10; chữ HOÀN HÀNG bị tem và
   đầu nhân vật che cảnh 17/18 → dời xe vào trong thẻ, thu chữ dấu.
4. Badge đè biển NHÀ TÚ/BƯU ĐIỆN nhiều cảnh; chữ BÍP BÍP sau badge
   cảnh 8 → hạ/dời badge và chữ.
5. Thumbnail: bưu thiếp + Tú dẹt khuất sau Tú/Na → nâng thẻ lên giữa,
   con dấu thu nhỏ; quần áo trong ba lô cảnh 14 khó thấy → nâng to hơn.
6. Đoạn render 42–84s lỗi `bad image size` (tem nhỏ nhãn rỗng) →
   bỏ vẽ nhãn rỗng, render lại đoạn, đủ 2.520 khung.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Cảnh 13 bưu thiếp nhỏ ở góc phải, bị đầu Na che một phần; cảnh 18
  bốn nhân vật đứng sát, xe vàng trước chân bị che một phần.
- Cảnh 10 xe nhích ra khỏi góc tem bay hơi cao so với thẻ; cảnh 16
  bưu thiếp sau lưng nhóm, dấu đỏ chỉ rõ ở nửa sau cảnh.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau
  theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- File mới: `XE48-giong.mp4` (bản cũ `XE48.mp4` giữ nguyên, md5 `e621e631f04bc986a01f652f67e56db0` không đổi).
  Hình copy nguyên stream (không render lại; bitrate hình khớp bản gốc), 1080×1920 H.264 30fps, 5.040 khung,
  168s, 56.945.192 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản nén upload: `XE48-upload.mp4` 720×1280 H.264 (đích 750kbps, thực đo ~763kbps) 30fps, 5.040 khung,
  168s, 18.891.659 byte; AAC 48kHz stereo 128kbps, faststart (ffprobe).
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Nhân viên bưu điện=Mai Anh (thử đối chứng cảnh 2: Whisper 0,857 bỏ dấu 0,929 = Quỳnh Anh = Ngọc Linh, chọn chất tin tức quầy bưu điện; giới tính vai không ghi trong kịch bản), Mẹ của Tú=Quỳnh Anh (thử đối chứng cảnh 17: Whisper 0,933 = Thục Đoan 0,933 > Ngọc Linh 0,733, chọn Quỳnh Anh vì mô tả đã rõ). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE48.json`
  (`assets/tts-thu/giong/XE48-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe46_xe48_xe49.py`),
  đặt start+0,15s từng cảnh (đúng mốc cảnh/SRT); thoại đặt dài 2,294–3,685s,
  tempo=1,0 toàn bộ; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe46_xe48_xe49.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: đo lại bản giong **-14,06 LUFS** integrated,
  true peak -1,46 dBTP, LRA 4,00;
  bản upload **-14,06 LUFS**, true peak -1,40 dBTP.
  volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db=0 → không clipping.
- Whisper small (faster-whisper CPU int8, vi; venv oddstick vì .venv-tts không có
  faster-whisper) nghe lại mẫu 7 câu phủ mọi vai, khớp từ trung bình
  **0,829** (giữ dấu) / 0,888 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe46_xe48_xe49.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Mặt mình dẹt lép trong tấm bưu thiếp kìa! | Ờ, mặt mình jetlap trong tấm view thiếp kìa. | 0,632 | 0,737 |
| 2 | Nhân viên bưu điện | Ai ngồi trên xe lọt vào ảnh có dán tem sẽ được gửi kèm. | Anh bồi trên xe lọt vào ảnh có dáng tem sẽ được cười kèm. | 0,714 | 0,714 |
| 3 | Na | Cậu chụp ảnh ngồi trên xe, dán tem là bị gửi đi theo bưu thiếp. | Cậu chụp ảnh ngồi trên xe, rắn têm là bị gửi đi theo bưu thiếp. | 0,867 | 0,933 |
| 5 | Bắp | Gửi người qua bưu điện tiết kiệm tiền xe, nhưng dẹt quá. | Gửi người qua bưu điện tiết kiệm tiền xe nhưng dạy quá. | 0,917 | 0,917 |
| 13 | Mẹ của Tú | Tú về rồi à, quà du lịch của mẹ đâu con? | Tú về rồi à? Qua du lịch của mẹ đâu con? | 0,909 | 1,000 |
| 17 | Mẹ của Tú | Chưa mua quà thì mẹ đóng dấu hoàn hàng, gửi trả lại nơi du lịch. | Chưa mua qua thì mẹ đóng dấu hoàn hàng, gửi trả lại nơi du lịch. | 0,933 | 1,000 |
| 18 | Na | Tú chưa mua quà nên bị mẹ hoàn hàng luôn rồi kìa. | Tố chưa mua qua nên bị mẹ hoàn hàng luôn rồi kìa. | 0,833 | 0,917 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc
  và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE48-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA xác minh độc lập bản giọng (31/12/2026)
- Không thu/mux/nén lại: file đạt nên giữ nguyên. ffprobe đo lại:
  `XE48-giong.mp4` 1080×1920 H.264 30fps, 5.040 khung, 168,000s
  (khớp `kich-ban/XE48.json` duration_sec=168), AAC 48kHz stereo ~192kbps;
  `XE48-upload.mp4` 720×1280 H.264 30fps, 5.040 khung, 168,000s,
  AAC 48kHz stereo ~128kbps, faststart (moov trước mdat, kiểm byte offset).
- Loudnorm đo lại: giong **-14,060 LUFS**, true peak -1,460 dBTP,
  LRA 4,000; upload **-14,060 LUFS**, true peak -1,400 dBTP.
  Volumedetect max −1,5 dB (giong) / −1,4 dB (upload), histogram_0db không xuất hiện
  (=0 mẫu ở 0dB) → không clipping.
- Tràn cảnh: tính lại từ 54 wav (18/tập) + log `mix-log.json` (trim im lặng
  ngưỡng 0,01, pad 0,03s; đặt start+0,15s; thoại đặt 2,294–3,685s, tempo ×1,0 toàn bộ)
  → tràn cảnh tối đa **0,000s**.
- Whisper small (faster-whisper CPU int8, vi) nghe lại 7 câu trích trực tiếp từ
  `XE48-giong.mp4` đúng mốc cảnh start–end (khác lần trước nghe wav rời),
  lang_prob 1,0 mọi câu; khớp trung bình **0,797** giữ dấu /
  **0,858** bỏ dấu (≥0,75):

| Cảnh (mốc) | Vai | Kịch bản | Whisper nghe bản mix | Khớp giữ dấu | Khớp bỏ dấu |
|---|---|---|---|---:|---:|
| 1 (0–3s) | Tú | Ơ? Mặt mình dẹt lép trong tấm bưu thiếp kìa! | Ờ, mặt mình Z-Lap trong tầm đu thiếp kìa | 0,500 | 0,700 |
| 2 (3–13s) | Nhân viên bưu điện | Ai ngồi trên xe lọt vào ảnh có dán tem sẽ được gửi kèm. | Anh bồi trên xe lọt vào ảnh có dáng tem sẽ được cười kèm. | 0,714 | 0,714 |
| 3 (13–23s) | Na | Cậu chụp ảnh ngồi trên xe, dán tem là bị gửi đi theo bưu thiếp. | Cậu chụp ảnh ngồi trên xe, rắn têm là bị gửi đi theo bưu thiếp. | 0,867 | 0,933 |
| 5 (33–43s) | Bắp | Gửi người qua bưu điện tiết kiệm tiền xe, nhưng dẹt quá. | Gửi người qua bưu điện tuyết kiệm tiền xe nhưng dạy quá | 0,833 | 0,833 |
| 13 (113–123s) | Mẹ của Tú | Tú về rồi à, quà du lịch của mẹ đâu con? | Tố về rồi à, qua du lịch của mẹ đâu con? | 0,818 | 0,909 |
| 17 (150–159s) | Mẹ của Tú | Chưa mua quà thì mẹ đóng dấu hoàn hàng, gửi trả lại nơi du lịch. | Chưa mua qua thì mẹ đóng dấu hoàn hàng, gửi trả lại nơi du lịch. | 0,933 | 1,000 |
| 18 (159–168s) | Na | Tú chưa mua quà nên bị mẹ hoàn hàng luôn rồi kìa. | Tú chưa mua quán nên bị mẹ hoàn hàng luôn rồi kìa. | 0,917 | 0,917 |

- Kết luận máy: ĐẠT (LUFS quanh −14, không clipping, Whisper bỏ dấu TB ≥0,75),
  không sửa file. ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT** — chưa khóa giọng, chưa đăng.
