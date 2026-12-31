# QA — XE08 "Cọc một tiếng ngáy" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa bố cục), trích 8 khung
từ MP4 cuối (`QA-contact8.jpg`, t=1.6/27/45/54/81/99/117/155s) mở xem,
ffprobe đếm khung, loudnorm đo lại trên file cuối, blackdetect + freezedetect.
Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe08
  `assets/nhac/NHAC-008…xe08.wav` + `NHAC-058…xe08.wav` luân phiên loop
  crossfade + SFX kế thừa xe08 (SFX-029 mở màn lọ ngáy, SFX-030 luật kích
  hoạt, SFX-031 rắc rối leo thang, SFX-032 chốt hài) + nhạc chuyển NCH-002
  (lọ thủy tinh đựng tiếng) + SFX synth (ngáy khò khò khác cao độ từng lọ/khách,
  nắp lọ tách, kính rung, cưa kéo, pô xe nổ putt-putt + rev, chìa khóa leng
  keng, chim sáng, ngáp, bíp xe trên mũ, dán nhãn) + phụ đề đốt theo thoại kèm
  tên người nói + SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS:
  thu 18 câu theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/158s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; hứng ngáy vào lọ → nội quy cọc ngáy → Tú gửi ngáy nhận xe → sáng trả xe nhận nhầm lọ khách phòng cuối rung cửa kính → phát thử từng lọ (thợ mộc kéo cưa, Bắp mùi bánh nướng) → hai lọ cuối → lọ chủ tiệm là tiếng pô cất nhầm → dán nhãn → Bắp mượn lọ pô làm báo thức |
| Nhân vật Tú/Na/Bắp/Chủ tiệm | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe trên mũ + chỏm tóc, không che mặt); Chủ tiệm tóc bạc + ria + tạp dề, Na kính + nơ hồng, Bắp ôm lọ. Cảnh đông người (1/6/9) nhân vật hơi chen nhau |
| Gag lọ tiếng ngáy | 8.0/10 | Lọ thủy tinh rung theo nhịp, sóng âm + Zzz trong lọ, nhãn dán tên/phòng, phễu hứng ngáy, lọ pô khói xám + chữ PÔ, lọ cưa sóng răng cưa, lọ bánh nướng có bánh + mùi thơm; mở nắp bật tung đúng khoảnh khắc |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): lọ rung lắc liên tục, Zzz bay lên, Tú/Chủ dắt xe đi có bước chân, xếp hàng nghe thử gật/lắc, dán nhãn từng lọ, hồi tưởng xe đêm chạy, camera zoom/pan từng cảnh + máy rung cảnh 7, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Nhà nghỉ đêm (trăng sao, đèn treo ấm, kệ lọ, quầy "GỬI NGÁY — NHẬN CHÌA"), quầy gửi ngáy buổi sáng, sân nhà nghỉ cảnh 13–18. Biển hiệu đôi lúc bị badge/overlay che một phần chữ đầu |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm CHỦ TIỆM), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-008/058 loop + ngáy/pô/cưa/kính rung đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "CỌC MỘT / TIẾNG NGÁY! / THUÊ XE ĐÊM PHẢI GỬI NGÁY?", Tú ngạc nhiên + xe trên mũ, lọ NGÁY phát sóng, kệ lọ dán nhãn, Chủ tiệm vẫy, badge XE08, dòng "TRẢ XE… NHẬN NHẦM LỌ PÔ!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE08.mp4`: 1080×1920 dọc, H.264, 30fps, 4.740 khung, 158.000s,
  56.156.209 byte (~54 MB; vẽ 540×960 @15fps = 2.370 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,10 LUFS**
  integrated, true peak −1,33 dBTP, LRA 4,1 (mục tiêu −14 LUFS đạt).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE08.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE08.jpg`: 1080×1920. `XE08-seo.json`: từ seo/XE08.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe08.py` (stills/segment/audio/thumb/srt/seo), dùng
  tu.py/chars.py, thêm lọ ngáy/pô/cưa/bánh + phễu + kệ lọ + bảng nội quy +
  chìa khóa + cưa + đồng hồ báo thức + hồi tưởng xe đêm.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Cảnh 1 khách ngủ bị Tú che, phễu đè mặt Tú → giãn 4 nhân vật, dời phễu/lọ.
2. Cảnh 4 phễu che mặt Tú, lọ che Chủ tiệm → dời phễu sang phải, thu lọ, Chủ ra mép.
3. Cảnh 5/6 xe dắt bị cắt mép phải → rút đường đi + thu cỡ xe.
4. Cảnh 9 hàng khách chen kín, dấu ✓/✗ trên đầu lẫn nhau → thu khách, giãn hàng, hạ dấu.
5. Cảnh 10 cưa nằm trên đầu thợ mộc như vương miện → hạ cưa xuống trước bụng.
6. Cảnh 11/18 lọ ôm che mặt Bắp → hạ lọ, tăng chiều cao Bắp.
7. Cảnh 12 hai lọ + dấu ? chồng đầu nhân vật → nâng lọ lên cao hơn.
8. Cảnh 16 bong bóng hồi tưởng che badge/chữ "ĐÊM QUA" → hạ bong bóng, thu xe mini.
9. Cảnh 17 hàng lọ dán nhãn bị đầu nhân vật che → đưa lọ lên hai hàng trên tường.
10. Thumbnail phễu bị lọ che, mặt Chủ tiệm bị lọ đè → bỏ phễu, dời lọ/Zzz.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- Cảnh đông người (1/6/9) nhân vật vẫn hơi chen, chữ quầy "GỬI NGÁY — NHẬN CHÌA"
  bị nhân vật che một phần; biển hiệu bị overlay/badge che chữ đầu ở vài cảnh.
- Tóc anh thợ mộc dựng nhọn hơi giống vương miện ở cảnh 10.
- File MP4 54 MB (crf 18); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## ✅ ĐÃ THU GIỌNG + MUX (31/12/2026) — `XE08-giong.mp4`
- 18 câu VieNeu-TTS v3 Turbo (preset Apache-2.0, không dùng 6 giọng v2 CC BY-NC):
  Tú=Hải Đăng (6 câu), Na=Ngọc Huyền (5), Bắp=Thái Sơn (2), Chủ tiệm=Thiền Tâm Đức (5; Nam·Bắc·kể chuyện, thử đối chứng cảnh 2 Whisper bỏ dấu 1,000/giữ dấu 0,846 > Thiện Minh bỏ dấu 0,923 > Thanh Bình 0,769; cùng preset Chủ trạm trăng XE31, kỳ vọng chững chạc chưa nghe). Bảng giọng
  `assets/tts-thu/bang-giong.md`; script `cong-cu-am-vfx/thu_giong_xe07_xe08.py` (+ đối chứng
  `thu_vai_phu_xe07_xe08.py`, wav `assets/tts-thu/giong/thu-vai-phu/`), wav từng câu
  `assets/tts-thu/giong/XE08-NN.wav`, log `assets/tts-thu/giong/log-thu.json`.
- Căn thoại start+0,15s từng cảnh; cả 18 câu tempo=1,0 (không tăng tốc), tràn tối đa 0.000s
  (log `assets/tts-thu/giong/mix-log.json`, script `cong-cu-am-vfx/mux_giong_xe07_xe08.py`).
  Hình giữ nguyên (copy stream), bản gốc `XE08.mp4` không đổi.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass:
  đo lại file cuối **-14.06 LUFS** integrated, true peak -1.42 dBTP,
  LRA 4.00 (mục tiêu −14 LUFS đạt). ffprobe: 1080×1920, H.264 30/1, 4,740 khung,
  158.000s, AAC 48kHz stereo, 56,153,692 byte.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 6 câu phủ mọi vai,
  khớp từ trung bình **0.783** (giữ dấu) / 0.829 (bỏ dấu),
  lang_prob 1.000–1.000. Chi tiết `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe07_xe08.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp |
|---:|---|---|---|---:|
| 1 | Tú | Ơ? Chủ tiệm đang kéo tiếng ngáy vào lọ kìa! | Ư, chủ tiệm đang kéo tiến ngấy vào lo kìa. | 0.600 |
| 2 | Chủ tiệm | Muốn thuê xe đêm ở đây phải gửi lại tiếng ngáy làm cọc. | muốn thuê xe đêm ở đây, phải gửi lại tiếng ngấy làm cọc. | 0.923 |
| 3 | Na | Cọc tiếng ngáy để khách không chạy xe xuyên đêm không ngủ. | Cọc tương ánh để khách không chạy xe xuyên đêm không ngủ. | 0.833 |
| 7 | Tú | Sao tiếng ngáy này rung cả cửa kính thế này? | Sao kính nay này, dung cả cửa kính thế này? | 0.700 |
| 11 | Bắp | Lọ này ngáy mùi bánh nướng, chắc của mình! | Và này ngáy mùi bánh nướng chắc của mình | 0.889 |
| 18 | Bắp | Còn lọ tiếng pô thì cho mình mượn, sáng mai khỏi cần đồng hồ báo thức! | Bọn là tiến phô, thì cho mình mượn sáng mai khỏi cần đồng hồ báo thức. | 0.750 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm xúc và độ rõ thật
  chưa được tai người xác nhận; điểm giọng chưa chấm PASS. Cần Tu nghe
  `XE08-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu).
