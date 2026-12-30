# QA — XE36 "GPS mê ăn vặt" (bản dựng trọn tập, 30/12/2026)

Kiểm thật: mở xem stills 18 cảnh trước render (2 vòng sửa), trích 8 khung từ MP4 cuối
(`QA-contact8.jpg`, t=1.6/17/36/46/66/84/121/160.5s) mở xem, ffprobe đếm khung,
loudnorm đo lại trên file cuối, blackdetect + freezedetect. Ngưỡng PASS ≥ 7/10.

## ⚠️ GIỌNG THOẠI: HOLD — CHỜ TTS TIẾNG VIỆT (mux sau)
- KHÔNG dùng giọng beep/formant giả thoại. Bản này có nhạc nền kế thừa
  `assets/nhac/NHAC-036…xe36.wav` (loop crossfade, gain theo đoạn) + SFX synth
  (bụng GPS ọc ọc điện tử, beep GPS, máy xe/phanh/gió, túi bánh sột soạt,
  chuông hàng bánh, nhai bánh, ting buồn 1 sao, đập tay, tích tắc đồng hồ,
  ting 5 sao, còi xe trên mũ) + SFX/NCH kế thừa xe36 (SFX-141 mở màn,
  SFX-142 luật bản đồ mùi, SFX-143 rắc rối vòng tròn, SFX-144 chốt hài 5 sao,
  NCH-006 kết tập) + phụ đề đốt theo thoại kèm tên người nói + SRT riêng,
  nhãn "bản chờ giọng TTS" 5 giây đầu. Khi có TTS: thu 18 câu theo SRT,
  mux lại audio, không render lại hình.

## Điểm (chấm trên khung trích từ MP4 cuối)
| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Kịch bản đủ 18 cảnh/162s | 8.0/10 | Đúng mốc JSON từng cảnh, thoại nguyên văn; GPS bụng đói → bản đồ món ăn → vòng quanh phố cổ đếm VÒNG 1–4 → treo túi bánh xe dẫn đoàn → GPS khóa mùi → tới điểm hẹn → chấm 1 sao → mời bánh đổi 5 sao |
| Nhân vật Tú/Na/Bắp | 7.5/10 | Đúng thiết kế chốt (áo vàng, khăn xanh ngọc, mũ chỉ vàng + xe tay ga 2 gương/2 bánh trên mũ, không che mặt); Na kính tròn gỡ rối treo bánh, Bắp mê ăn ôm túi bánh/đập tay GPS. Thân người lái hơi bị xe che khi ngồi |
| GPS háu ăn + cô bán bánh | 8.0/10 | GPS nhiều mặt: bụng ọc ọc, mũi tên uốn éo ngửi mùi, bản đồ BÁNH/PHỞ/CHÈ/BÁNH MÌ, đường vòng tròn, khóa mùi bánh, thè lưỡi thèm, trái tim, 1 sao to, bàn tay đập tay, mặt nghiêm túc đúng giờ, 5 sao lấp lánh. Cô bán bánh nón lá + tạp dề vẫy tay, hàng bánh rong mái sọc tủ kính |
| Gag mùi bánh + túi bánh | 8.0/10 | Đường mùi thơm trái tim bay từ hàng bánh/túi bánh vào GPS, túi bánh treo đung đưa ở xe dẫn đoàn suốt cảnh 8–10, cổng "RA KHỎI PHỐ CỔ", biển ĐIỂM HẸN lớn dần |
| Chuyển động + camera | 7.5/10 | Vẽ 15fps duy nhất (nhân đôi 30fps): đoàn xe nhún lệch pha, bánh xe quay, khói xả, nền phố cổ cuộn khi chạy, hàng bánh lướt qua, Bắp nhảy/ăn nhai, túi bánh bay lên treo + lắc, sao đầy dần, camera zoom/pan thật từng cảnh, không slideshow tĩnh. Nhịp 15fps hơi giật nhẹ |
| Bối cảnh | 7.5/10 | Nhà phố cổ mái ngói cửa chớp xanh, biển BÁNH/PHỞ/CHÈ/PHỐ CỔ, đèn lồng, cổng ra phố cổ, điểm hẹn cây xanh; camera zoom đôi lúc cắt mép GPS cảnh 8 |
| Phụ đề đốt + SRT | 8.5/10 | Đốt chữ + pill tên người nói đổi màu (gồm GPS HÁU ĂN, CÔ BÁN BÁNH RONG), đọc rõ; SRT 18 câu khớp mốc cảnh |
| Nhạc + tiếng động | 7.5/10 | Nhạc NHAC-036 loop + SFX đúng hành động từng cảnh. Chưa có giọng thoại (HOLD ở trên); chưa có người nghe kiểm chất nhạc/SFX |
| Thumbnail 1080×1920 | 8.0/10 | Chữ lớn 3 dòng "GPS MÊ ĂN VẶT! 1 SAO?!", GPS bụng đói + Tú đội mũ xe rõ, badge XE36, dòng "BẢN ĐỒ CHỌN ĐƯỜNG THEO MÙI BÁNH!" |
| **Tổng (chưa tính giọng)** | **7.8/10 — PASS phần hình/nhạc/SRT; GIỌNG HOLD** | |

## Thông số (ffprobe file cuối)
- `XE36.mp4`: 1080×1920 dọc, H.264, 30fps, 4.860 khung, 162.000s, 63,7 MB
  (vẽ 540×960 @15fps = 2.430 khung duy nhất, scale lanczos, nhân đôi khung lên 30fps).
- Âm thanh AAC 48kHz stereo 192kbps, loudnorm 2-pass: đo lại **−14,00 LUFS**
  integrated, true peak −1,54 dBTP, LRA 3,6 (mục tiêu −14 LUFS đạt đúng).
- blackdetect (d=0.5) + freezedetect (n=−60dB, d=2s): không khung đen, không đóng băng.
- `XE36.srt`: 18 câu, mốc start+0.25 → end−0.30 từng cảnh.
- `XE36.jpg`: 1080×1920. `XE36-seo.json`: từ seo/XE36.json, chapters đủ 18 cảnh,
  ghi rõ voice_status HOLD, khai báo made-for-kids/AI vẫn null chờ Tu.
- Engine: `engine/render_xe36.py` (stills/segment/audio/thumb/srt/seo), dùng tu.py/chars.py,
  thêm nhân vật Cô bán bánh rong + GPS háu ăn nhiều mặt + hàng bánh rong + túi bánh.

## Lỗi đã phát hiện khi mở xem và đã sửa
1. Badge tiêu đề cảnh tràn hai mép khung → badge tự thu nhỏ chữ vừa 556px + giảm zoom camera.
2. Người lái bị xe che hết thân, chỉ còn đầu → nâng người lên khỏi yên xe.
3. Cảnh 6 Bắp + túi bánh che mặt/thân, hàng bánh bị che → bố cục lại stall/Tú/cô/Bắp.
4. Cảnh 8 túi bánh treo tràn mép phải, cảnh 18 Bắp bị cắt → kéo đoàn/túi vào trong.
5. Cảnh 13 Na bị túi bánh + GPS che mặt → GPS nhỏ và cao hơn, túi thấp hơn.
6. Cảnh 14 chữ "1 SAO" bị đầu nhân vật che → nâng GPS lên; cảnh 15/16 GPS/Tú chồng nhau → tách vị trí.
7. Icon bản đồ cảnh 3/7 tràn mép màn hình GPS, chữ VÒNG bị icon giữa che → thu icon vào trong, bỏ icon giữa ở mode vòng tròn.

## Lỗi còn lại (nhẹ, chấp nhận)
- Chuyển động 15fps duy nhất; muốn mượt hơn render lại 30fps duy nhất (gấp đôi thời gian vẽ).
- GPS cảnh 8 sát mép trái bị camera cắt nhẹ chữ "ĐÃ KHÓA MÙI BÁNH", nhãn "BÁNH MÌ"
  trên bản đồ sát mép màn hình GPS, Bắp cảnh 6 sát mép phải.
- Chưa có giọng thoại — mục HOLD lớn nhất, chờ TTS tiếng Việt mux sau theo SRT.
