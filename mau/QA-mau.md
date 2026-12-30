# QA mẫu — Xe Cộ Hoạt Hình: Tú + clip thử XE01 (30/12/2026)

Kiểm thật: mở xem contact sheet mẫu, trích 6–8 khung hình từ MP4 xem trực tiếp,
ffprobe + blackdetect/freezedetect + đo loudnorm. Ngưỡng PASS ≥ 7/10.

## Điểm

| Hạng mục | Điểm | Ghi chú |
|---|---:|---|
| Nhân vật Tú (thiết kế chốt) | 8.0/10 | Đủ: tóc đen chỏm dựng, mày linh hoạt, cười tinh nghịch, áo khoác vàng, áo trong trắng, khăn xanh ngọc, quần túi hộp xám than, giày xanh trắng, khối bo góc đủ tay chân |
| Mũ + xe trên mũ | 7.5/10 | Mũ xanh ngọc chỉ vàng, lưỡi trai đúng theo góc; xe vàng kem yên đen 2 gương 2 bánh, dài 134px ≈ 55% bề ngang đầu (245px), không che mặt. Gương còn nhỏ ở cỡ xe trên mũ |
| Rig tách Tú/mũ/xe | 8.0/10 | Tháo/nhấc/cầm mũ, xe rời mũ, bánh quay theo quãng đường + rú ga, nhún squash, biểu cảm cười/ngạc nhiên/lo/tít mắt, chớp mắt, mắt nhìn theo xe |
| Bối cảnh sân tiệm XE01 | 8.0/10 | Cổng, tiệm cắt tóc + biển hiệu, mái hiên, cột barber, ghế cắt tóc, khách tóc dựng choàng khăn, chổi, sân gạch |
| Clip thử 10s (chuyển động) | 7.5/10 | Đúng nhịp 0–3 nhấc mũ xe phóng ra cổng, 3–7 quay đầu + nhảy qua đầu khách, 7–10 vuốt chỏm tóc xe đáp chổi thăng bằng + bíp còi |
| Tiếng động + SRT | 7.5/10 | Tổng hợp numpy: bước chân, pop/boing, đề máy rú ga, còi bíp bíp, whoosh, phanh, tiếp đất, gõ cán chổi, chuông kết. Chưa có giọng thoại (SRT kèm, không đốt chữ) |
| **Tổng** | **7.8/10 — PASS** | |

## Thông số video (ffprobe)

- `XE01-thu-10s.mp4`: 1080×1920 dọc, H.264, 30fps, 300 khung, 10.000s, 2.94 MB
  (vẽ 720×1280 rồi scale lanczos).
- Âm thanh AAC 48kHz stereo, đo loudnorm: −14.99 LUFS integrated, true peak −1.36 dBTP.
- blackdetect + freezedetect: không khung đen, không đóng băng.
- `XE01-thu-10s.srt`: 7 câu thoại, khớp mốc hành động.
- `tu-nhieu-goc.jpg`: 1320×1348, 6 ô có nhãn (trước / 3-4 / bên / nhấc mũ / tháo mũ / cầm mũ).

## Lỗi đã phát hiện khi mở xem và đã sửa

1. Mũ quá cao/to như mũ bảo hiểm, lưỡi trai mặt trước chĩa sang phải → hạ chỏm mũ,
   lưỡi trai theo góc nhìn (trước/3-4/bên), chỉ vàng chia múi vẽ lại.
2. Tú + khách quá lớn che cổng/chổi, biển hiệu chồng chữ, cột barber sọc tràn viền,
   dải trời xanh cụt → thu nhỏ nhân vật, sửa biển/cột/gradient.
3. Mũ nhấc bị cắt mép khung, mũ cầm tay như tấm khiên → nới canvas, giảm góc nghiêng.
4. Góc bên: tai trông như mắt thứ hai, mũi nhọn → tai bỏ viền, mũi bo tròn.
5. Render crash ở vài kích thước xe (bán kính bo góc = nửa chiều cao hộp, làm tròn
   lên gây `y1 < y0`) → kẹp bán kính trong `Ctx.rrect`.
6. Tay rời vành mũ lúc xe phóng (2.4s) → tay bám vành mũ tới khi trao tay trái, sửa dấu góc xoay.
7. Xe bị cắt mép phải ở cổng (3.2s) và cổng vàng trùng màu xe vàng → dời điểm cổng
   vào khung, cổng đổi đỏ san hô cho xe nổi.
8. Xe đáp chổi bị mũ cầm tay + chậu cây + bụi che, chồng mặt Tú (9.3s) → dời chổi
   sang trái/hạ thấp, Tú dịch phải, bỏ chậu cây trái, bỏ bụi ở chổi, mũ cầm hạ thấp.
9. Tay vuốt chỏm tóc che mắt → khuỷu tay giơ cao đẩy ra ngoài.
10. Bóng xe quá đậm như lỗ đen, sọc khăn choàng khách tràn mép, nhãn/footer contact
    sheet tràn khung → làm nhạt bóng, thu sọc, rút ngắn chữ.

## Lỗi còn lại (chưa sửa, mức nhẹ)

- Gương xe ở cỡ trên mũ còn nhỏ, nhìn kỹ mới thấy đủ 2 gương; khi xe bay/lớn thì rõ.
- Mũ cầm bên hông hơi giống khiên do góc nghiêng 80°; chấp nhận được ở bản mẫu.
- Khăn choàng khách dạng thang đơn giản; tay vuốt tóc hơi dài. Chưa có giọng thoại TTS
  trong clip thử (theo nhiệm vụ: tiếng động + SRT).
