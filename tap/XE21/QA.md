# QA — XE21 "Đảo chạy trốn khách du lịch" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=2/25/44/63/82/110/129/156s) mở xem, ffprobe,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT
- Không dùng giọng beep/formant giả thoại. Bản này có nhạc + tiếng động
  (xem mục Âm thanh) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu.
- Khi có TTS: thu 18 câu theo `XE21.srt` (mốc start+0,25s từng cảnh),
  mux lại audio (duck nhạc/SFX dưới thoại, loudnorm lại −14 LUFS),
  không cần render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối + stills 18 cảnh)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/160s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; chốt "tắt máy trước, chải tóc sau" cảnh 16–18 |
| Nhân vật Tú | 8.0/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt) |
| Na / Bắp / Thuyền trưởng | 7.5/10 | Na kính tròn + nơ hồng gỡ rối; Bắp áo cam ôm hộp bánh, bụng kêu; Thuyền trưởng mũ kep trắng mỏ neo vàng, râu bạc, áo navy, dụi mắt cảnh 9 |
| Đảo tóc dừa | 7.5/10 | Thân đá có mặt/má hồng, tay đá, 2 chân đá chạy bắn nước + vệt sóng, tóc cụm dừa rối → mượt dần khi chải (cảnh 8) → nửa rối cảnh 13 → hai bím lá dừa cài hoa cảnh 14–18. Chân đảo ở vài cảnh xa bị phà/bến che một phần |
| Gag sợ tông đơ / tắt máy | 8.0/10 | Bong bóng nghĩ tông đơ gạch chéo cảnh 2, phà tiến đảo lùi giữ khoảng cách cảnh 4, huy hiệu TẮT MÁY + khói tắt dần cảnh 6, đảo dừng tò mò |
| Chải tóc / tết bím / gương | 7.5/10 | Lược hồng lớn quệt qua lại, tóc mượt theo tiến trình, tim/lấp lánh; gương cảnh 12 + phản chiếu tán dừa mặt nước; bím dài dần cảnh 14, Bắp cài hoa |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đảo chạy nhấc chân/vung tay, phà nhấp nhô + khói + vệt sóng, sóng biển/mây/chim trôi, lược chải, dừa rơi nảy, zoom-pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh bến phà/biển đảo | 8.0/10 | Biển gradient + sóng chạy, bến phà biển "BẾN PHÀ RA ĐẢO", phà "PHÀ RA ĐẢO" có cabin/phao/cầu dẫn, bờ cát vỏ sò, nắng chiều cảnh 18 |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (TÚ/NA/BẮP/THUYỀN TRƯỞNG), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc sẵn có NHAC-021 (lặp crossfade, hạ ở đoạn tắt máy) + mở đầu NCH-011 + SFX-081/082/083/084 đúng beat + synth sóng biển/máy phà/còi phà/chân đá bắn nước/tông đơ tưởng tượng/lá dừa xào xạc/chim hót/bụng kêu/dừa rơi bút ghi. Chưa có giọng thoại (HOLD ở trên) |
| Thumbnail 1080×1920 | 7.5/10 | Chữ lớn 3 dòng, Tú ngạc nhiên + lược hồng, Na, đảo tóc dừa hai bím phía sau; lược che một phần mắt đảo |
| **Tổng (chưa tính giọng)** | **7.7/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE21.mp4`: 1080×1920 dọc, H.264, 30fps, 4.800 khung, 160.000s, 100.858.072 byte
  (vẽ 540×960 @15fps = 2.400 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14.10 LUFS** integrated,
  true peak −1.25 dBTP, LRA 6.5 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s) trên bản thu nhỏ 270×480:
  không khung đen, không đóng băng.
- `XE21.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE21.jpg`: 1080×1920. `XE21-seo.json`: từ seo/XE21.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe21.py` (stills/segment/audio/thumb/srt), dùng tu.py/chars.py,
  thêm đảo tóc dừa có chân + phà/bến phà/bờ đảo + thuyền trưởng + lược/gương/sổ tay/
  bong bóng tông đơ/huy hiệu tắt máy.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Tán dừa vẽ nét mảnh giống cành thông, rối/mượt không phân biệt → vẽ phiến lá đầy
   cong rủ, rối thì lệch hướng + zigzag mạnh hơn.
2. Thảm cỏ/cát che nửa mặt đảo, chân đảo khuất sau thân → cỏ/cát nông lại, thân đảo
   nâng cao khỏi mặt nước, mặt hạ xuống.
3. Bím tóc nhỏ, bị Tú/Na che → bím to/dài hơn, dời đảo và nhân vật giãn ra cảnh 14.
4. Camera zoom sâu cắt mép đảo/nhân vật nhiều cảnh → giảm zoom tối đa ~1.08,
   kéo đảo vào trong khung cảnh 1/3/4.
5. Sổ tay cảnh 16 bị Na che chữ + sổ thuyền trưởng cắt mép phải → dời bố cục.
6. Thumbnail lược che mắt Tú → dời lược lên cao; cảnh 5 hộp bánh che thân Bắp → hạ thấp.
7. Synth audio convolve trực tiếp quá chậm (sóng biển 160s) → moving-average cumsum
   + vector hoá noise sweep, audio xong ~12s.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Chân đảo ở cảnh xa (1/4) bị bến/phà che một phần; rõ nhất cảnh 3/7/12/15.
- Tay đá giơ lên của đảo trông hơi giống ống ở vài khung; cảnh 9 thuyền trưởng + xe lên bờ hơi đông.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux theo SRT.

## Giọng thoại — ĐÃ THU + MUX (30/12/2026, thay mục HOLD ở trên)
- File mới: `XE21-giong.mp4` (bản cũ `XE21.mp4` giữ nguyên, md5 không đổi).
  Hình copy nguyên (không render lại), 1080×1920 H.264 30fps 160s,
  audio AAC 48kHz stereo 192kbps.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không giọng
  CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn, Thuyền trưởng=Thanh Bình
  (Nam·Bắc·kể chuyện; thử đối chứng cảnh 2 Whisper khớp 0,927 > Thiền Tâm Đức
  0,850 > Thiện Minh 0,750). Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu theo `kich-ban/XE21.json`
  (`assets/tts-thu/giong/XE21-NN.wav`, script `cong-cu-am-vfx/thu_giong_xe21_xe28.py`),
  đặt start+0,15s từng cảnh; mọi câu ngắn hơn cửa sổ cảnh nên **không câu nào
  phải tăng tốc** (tempo=1,0, tràn 0s, thoại dài 2,04–4,70s — log
  `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe21_xe28.py`).
- Thu lại 3 câu Whisper khớp thấp (5/8/18): giữ bản mới cảnh 8 (0,615→0,692) và
  18 (0,615→0,692), khôi phục bản đầu cảnh 5 (bản mới 0,636 < 0,727), mux lại.
  Từ "đảo/chải/phượt" Whisper small vẫn hay nghe lệch dấu (đạo/trải/phần) —
  giới hạn máy, chưa kết luận phát âm sai.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.04 LUFS** integrated, true peak -1.45 dBTP,
  LRA 5.80 (mục tiêu −14 LUFS đạt). volumedetect max −1,5 dB → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.792** (giữ dấu) / 0.860 (bỏ dấu),
  lang_prob 1,0 mọi câu. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe21_xe28.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 2 | Thuyền trưởng | Đảo này nhát lắm cháu ơi. Thấy đoàn xe là nó tưởng người ta mang tông đơ tới cắt cây. | Đạo này nhát lắm cháu ơi. Thấy đoàn xe là nó tưởng người ta mang tông đo tới cách cây. | 0.850 |
| 4 | Na | Nó sợ tiếng máy. Mỗi lần phà nổ máy cập gần là nó lại lùi ra xa. | Nó sợ tiếng máy, mỗi lần phà nổ máy cập gần là nó lại lùi ra xa. | 1.000 |
| 5 | Bắp | Đảo chạy nhanh vậy, bánh của mình nguội hết rồi nè! | Bảo trả nhanh vậy, bánh của mình ngụi hết rồi nè. | 0.727 |
| 8 | Tú | Đảo ơi, mình không cắt cây đâu! Mình chải tóc cho đảo nhé? | Đạo ơi, mình không cắt cây đâu, mình chảy tóc cho đạo nha! | 0.692 |
| 16 | Na | Nhớ nhé Tú, lần sau gặp đảo nhát, tắt máy trước, chải tóc sau, đừng rồ ga dọa nó. | Nếu nhé tú, lần sau gặp đảo nhát, tắt máy trước, trải tóc sau, đừng dồ ca dọa nó. | 0.789 |
| 18 | Tú | Đi phượt nhớ nhé: gặp đảo nhát, đừng nổ máy, hãy chải tóc! | Đi phần nhớ nhé, gặp đảo nhát, đừng nổ máy hay trải tốc. | 0.692 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE21-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).

## QA lại giọng trên bản mix — cảnh 8 + 18 (31/12/2026, lệnh Tu 04:52)
- Phương pháp: trích audio trực tiếp từ `XE21-giong.mp4` đúng mốc cảnh
  (cảnh 8: 58–68s, cảnh 18: 152–160s, Tú/Hải Đăng), Whisper small
  (faster-whisper CPU int8, vi, beam 5) nghe lại; đối chiếu thêm wav gốc
  `assets/tts-thu/giong/XE21-08.wav` / `XE21-18.wav`. Đây là QA máy,
  **chưa có người nghe duyệt**.

| Cảnh | Kịch bản | Whisper nghe (bản mix) | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---:|---:|
| 8 | Đảo ơi, mình không cắt cây đâu! Mình chải tóc cho đảo nhé? | Đạo ơi! Mình không cắt cây đâu! Mình chảy tóc cho đạo nha! | 0,692 | 0,846 |
| 18 | Đi phượt nhớ nhé: gặp đảo nhát, đừng nổ máy, hãy chải tóc! | Đi phần nhớ nhé, gặp đảo nhát, đừng nổ máy hay chạy tóc. | 0,769 | 0,846 |

- Wav gốc nghe ra cùng nội dung (cảnh 8: 0,692/0,846; cảnh 18: 0,692/0,846
  "Đi phần nhớ nhé, gặp đảo nhát, đừng nổ máy hay trải tốc") → nhạc/SFX
  không che thoại; sai lệch chỉ ở dấu thanh Whisper small hay nghe lệch
  (đảo→đạo, chải→chảy/chạy, phượt→phần), đủ chữ, không thiếu/méo/cắt câu,
  lang_prob 1,0 cả hai. Hai câu này đã thu lại 1 lần 30/12 (0,615→0,692).
- **Kết luận: KHÔNG thu lại, KHÔNG sửa file** (`XE21-giong.mp4` /
  `XE21-upload.mp4` giữ nguyên bản 30/12). Tràn cảnh 0s (18/18 câu,
  tempo 1,0, dư tối thiểu 0,809s — mix-log).
- Đo lại 31/12: `XE21-giong.mp4` 1080×1920 H.264 30fps 160,000s
  100.854.288 byte, AAC 48kHz stereo ~192kbps, loudnorm **-14,04 LUFS**,
  true peak -1,45 dBTP, LRA 5,80, volumedetect mean -16,5 / max -1,5 dB,
  histogram_0db=0 (không clipping). `XE21-upload.mp4` 720×1280 160,000s
  17.729.275 byte, video ~750kbps + AAC ~128kbps, **-14,06 LUFS**,
  true peak -1,11 dBTP (AAC 128k nén lại vượt trần -1,5 một chút),
  LRA 5,90, max -1,1 dB, histogram_0db=0 (không clipping).
- ⚠️ Chưa người nghe: chất giọng/cảm xúc/độ rõ thật của cảnh 8/18 (và cả
  tập) vẫn chờ Tu nghe duyệt; điểm giọng chưa chấm PASS người.
