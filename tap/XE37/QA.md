# QA — XE37 "Quán phở đổ vào bình xăng" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (3 vòng sửa bố cục), trích
8 khung từ MP4 cuối (`QA-contact8.jpg`, t=1.8/28/58/77.5/95.5/113.5/140.5/
158.5s) mở xem, ffprobe đếm khung, loudnorm đo lại trên file cuối,
blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.
Scratch ở `hidden_files/xe37-work/` (không dùng /tmp).

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa xe37
  `assets/nhac/NHAC-037…xe37.wav` loop crossfade + SFX kế thừa xe37 (SFX-145
  mở màn, SFX-146 luật cảnh 2, SFX-147 rắc rối cảnh 9, SFX-148 chốt cảnh 18)
  + SFX synth (ống pô phun phở, máy rống như bò, máy gáy như gà, máy êm xì
  xụp, rót nước dùng, húp phở, chợ đêm, cửa cuốn đóng, bụng réo, dế mèn,
  rừng tre xào xạc, măng pop) + phụ đề đốt theo thoại kèm tên người nói +
  SRT riêng, nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu
  theo SRT, mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/163s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; ống pô phun phở → luật nước dùng/topping → bò tái rống, hàng quán đóng cửa, biển cấm ồn → gà gáy giữa đêm, dân phố mời ra cổng → phở chay êm ru qua phố đêm → ăn phở thật → vườn tre, măng đồng loạt kêu "măng đây" |
| Nhân vật Tú/Na/Bắp/Chủ quán | 7.5/10 | Tú đúng thiết kế chốt (áo vàng, khăn xanh ngọc, quần xám, mũ xanh ngọc chỉ vàng + xe vàng trên mũ + chỏm tóc, không che mặt); Na kính + nơ hồng, Bắp áo cam, Chủ quán khăn trắng + tạp dề kem + muôi canh. Cảnh đông (9/14/18) còn chen nhẹ |
| Gag phở/topping | 8.0/10 | Hai sợi phở dài phun từ ống pô tiền cảnh mọi cảnh, bảng TOPPING = TIẾNG MÁY (bò tái→rống/gà→gáy/chay→êm ru), xe mọc sừng+tai+mũi bò / mào+mỏ+cánh gà / mầm lá chay, rót nước dùng vào bình xăng trên yên, biển PHỐ ĐÊM CẤM ỒN + đồng hồ đo ồn, mặt trời giả "SÁNG RỒI?", măng non nhú + bong bóng MĂNG ĐÂY! |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): sợi phở uốn lượn, xe rung khi rống/gáy, cánh gà flap, hơi nước dùng, đèn lồng/đom đóm/lá tre rơi, tre rung cảnh 17, măng nhú dần, đoàn chạy bộ, camera zoom/pan từng cảnh + máy rung cảnh 4/9, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | 3 biến thể đêm: chợ đêm quán phở (gian hàng mái sọc, bát phở trên quầy, dây đèn lồng, trăng sao), phố đêm nhà dân (cửa sổ sáng, dân mở cửa sổ giận/vẫy tay, cổng phố, đèn đường), vườn tre cuối phố (tre + trăng + đom đóm + đường mòn). Lá tre hơi giống chong chóng ở khung nhỏ |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu, đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-037 loop + phun phở/rống/gáy/xì xụp/rót nước dùng/húp phở/bụng réo/dế mèn/rừng tre đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn "ỐNG PÔ / PHUN PHỞ?! / BÒ RỐNG • GÀ GÁY • CHAY ÊM", Tú ngạc nhiên + xe trên mũ, xe bò sừng + sợi phở phun, bát phở lớn, badge XE37, dòng "QUÁN PHỞ ĐỔ VÀO BÌNH XĂNG!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE37.mp4`: 1080×1920 dọc, H.264, 30fps, 4.890 khung, 163.000s,
  67.513.660 byte (~64 MB; vẽ 540×960 @15fps = 2.445 khung duy nhất, scale
  lanczos, nhân đôi khung lên 30fps, cắt đúng 163s, crf 18).
- Âm thanh AAC 48kHz stereo 192kbps. Loudnorm đo pass 1 trên bản mix:
  −15,86 LUFS / TP −0,88 dBTP; chỉnh gain +1,86 dB + limiter 0,891
  (level=false) theo số đo, đo lại trên MP4 cuối: **−14,04 LUFS**
  integrated, true peak −0,59 dBTP, LRA 2,7 (mục tiêu −14 LUFS đạt).
  Bản mux đầu bị alimiter tự bù level (−13,04 LUFS / TP +0,31) đã phát
  hiện khi đo lại và mux lại audio, hình copy nguyên.
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen,
  không đóng băng.
- `XE37.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE37.jpg`: 1080×1920. `XE37-seo.json`: từ seo/XE37.json, chapters đủ
  18 cảnh, ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe37.py` (stills/segment/audio/thumb/srt/seo), kế
  thừa Stage/sprites từ render_xe14.py (tu.py/chars.py), thêm xe phở
  bò/gà/chay, sợi phở ống pô tiền cảnh, bát phở topping, bảng topping,
  biển cấm ồn, chủ quán phở đêm, dân phố cửa sổ, măng non + 3 bối cảnh đêm.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Sợi phở ống pô bị nhân vật che khuất thấp, biển CHỢ ĐÊM/PHỐ ĐÊM/VƯỜN TRE
   bị badge/bảng topping che, xe sát mép phải bị camera cắt, cổng phố tràn
   khung → sợi phở vẽ tiền cảnh bay cao, dời biển lên trên, thu xe/dời trái,
   kéo cổng vào khung, giãn nhân vật cảnh 2/3/5/6/9/17.
2. Sợi phở gắp trong bát dài vô hạn lên trời (k nguyên thay vì k/8), bát rót
   nước dùng che mặt/cap Tú cảnh 4/7/10, bàn ăn + bát cảnh 14 bị nhân vật
   che, măng/bong bóng cảnh 18 khuất sau đầu → sửa k/8, bát+ dòng rót vẽ sau
   nhân vật và nâng cao, bàn ăn tiền cảnh, măng tiền cảnh hai góc + bong
   bóng nâng lên.
3. Thumbnail Tú bị cắt trái, Bắp che thân xe → dời Tú vào khung, bỏ Bắp khỏi
   thumbnail. Loudness bản mux đầu −13,04 LUFS/TP +0,31 → mux lại −14,04.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất
  (gấp đôi thời gian vẽ).
- Sừng/tai/mào xe nhỏ ở khung nhỏ; sợi phở tiền cảnh đôi lúc vắt qua thân
  nhân vật; cảnh đông người (9/14/18) nhân vật còn chen nhẹ, xe cảnh 13/14
  bị chủ quán/Bắp che một phần; lá tre hơi giống chong chóng.
- File MP4 64 MB (crf 18, cảnh đêm nhiều chi tiết); muốn nhẹ hơn nén lại crf 20.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.

## Giọng thoại — ĐÃ THU + MUX (31/12/2026, thay mục HOLD ở trên)
- Tiếp nối sau restart/OOM: 0/18 wav chính có sẵn (chỉ có 3 wav thử vai phụ), thu mới đủ 18 câu; chạy tuần tự nhẹ CPU
  (2 thread, nice) tránh OOM. File mới: `XE37-giong.mp4` (bản cũ `XE37.mp4`
  giữ nguyên). Hình copy nguyên (không render lại), 1080×1920 H.264 30fps,
  163s, 67,510,451 byte; audio AAC 48kHz stereo 192kbps (ffprobe).
- Bản upload: `XE37-upload.mp4` 720×1280 H.264 30fps ~750kbps + AAC 128kbps
  48kHz stereo, faststart (moov trước mdat), 163s, 18,277,687 byte
  (ffprobe); loudnorm đo lại **-14.11 LUFS**, true peak
  -1.44 dBTP, LRA 4.10.
- Giọng VieNeu-TTS v3 Turbo CPU (.venv-tts), preset Apache-2.0 (không 6 giọng
  v2 CC BY-NC): Tú=Hải Đăng, Na=Ngọc Huyền, Bắp=Thái Sơn,
  Chủ quán phở đêm=Thiền Tâm Đức (thử đối chứng cảnh 6 Whisper 1,000 > Thanh Bình 0,750 > Minh Triết 0,500; cùng preset Chủ trạm trăng XE31/Chủ tiệm XE07–XE09; tuổi giọng chưa nghe).
  Bảng giọng: `assets/tts-thu/bang-giong.md`.
- 18 câu thu từng câu nguyên văn `kich-ban/XE37.json`
  (`assets/tts-thu/giong/XE37-NN.wav`, script
  `cong-cu-am-vfx/thu_giong_xe35_xe37_xe38.py`), đặt start+0,15s từng cảnh;
  thoại đặt dài 2,081–4,394s,
  tempo=1,0 mọi câu; tràn cảnh 0s — log `assets/tts-thu/giong/mix-log.json`,
  script `cong-cu-am-vfx/mux_giong_xe35_xe37_xe38.py`.
- Nhạc/SFX gốc hạ −5 dB + sidechaincompress ducking theo thoại; loudnorm 2-pass
  −14 LUFS: bản `-giong` đo lại **-14.09 LUFS**, true peak
  -1.38 dBTP, LRA 4.10. Volumedetect:
  max -1.4 dB (`-giong`) / -1.4 dB (`-upload`), không
  histogram_0db → không clipping.
- Whisper small (faster-whisper CPU int8, vi) nghe lại mẫu 7 câu phủ mọi vai,
  khớp từ trung bình **0,755** (giữ dấu) /
  0,845 (bỏ dấu), lang_prob 1,0 mọi câu; không câu nào
  bỏ dấu <0,5 nên không thu lại. Chi tiết
  `assets/tts-thu/giong/whisper-qa.json`
  (script `cong-cu-am-vfx/whisper_qa_xe35_xe37_xe38.py`):

| Cảnh | Vai | Kịch bản | Whisper nghe | Khớp giữ dấu | Khớp bỏ dấu |
|---:|---|---|---|---:|---:|
| 1 | Tú | Ơ? Ống pô phun ra hai sợi phở dài kìa! | Ừ, ấm bốc phun ra hai sợi phở giải kia. | 0,500 | 0,600 |
| 2 | Chủ quán phở đêm | Xe ở phố này chạy bằng nước dùng, topping quyết định tiếng máy. | Xe ở phố này chạy bằng nước dùng, tố piên quyết định tiến máy. | 0,815 | 0,815 |
| 3 | Na | Đổ phở bò vào bình, tiếng máy sẽ khác phở gà. | Độ phở bò vào bình, tiếng máy sẽ khắc phở gà. | 0,818 | 1,000 |
| 5 | Bắp | Xe rống to quá, hàng quán đóng cửa hết rồi kìa. | Để rấm to quá, hàng quán đống cửa hết rồi kìa. | 0,727 | 0,818 |
| 10 | Chủ quán phở đêm | Gọi phở chay đi cháu, xe chạy êm như ru. | Gọi phở chay đi cháu, xe chạy êm như rù. | 0,900 | 1,000 |
| 14 | Chủ quán phở đêm | Ăn phở thật ở quán, đổ phở chay vào xe, nhớ nhé các cháu. | Anh phở thật ở quán, độ phở chay vào xe, nhớ nhé các cháu. | 0,857 | 0,929 |
| 18 | Na | Xe lăn qua vườn tre, đồng loạt kêu măng đây luôn rồi. | sẽ lăn qua vườn chê, đồng loạt cứu mang đây luôn rồi. | 0,667 | 0,750 |

- ⚠️ **CHƯA CÓ NGƯỜI NGHE DUYỆT**: chất giọng (trẻ/vui/trầm/tuổi vai phụ), cảm
  xúc và độ rõ thật chưa được tai người xác nhận; điểm giọng chưa chấm PASS.
  Cần Tu nghe `XE37-giong.mp4` trước khi khóa giọng/đăng. Khi đăng: ghi công
  "Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0" + nhãn nội dung
  tổng hợp (quyết định khai báo của Tu). Chưa commit/push/đăng.
