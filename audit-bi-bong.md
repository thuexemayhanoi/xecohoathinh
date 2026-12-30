# Audit 2 repo nguồn cho Xe Cộ Hoạt Hình: bi-video + bong

> Chỉ đọc, không sửa repo nguồn. Kiểm ngày 30/12/2026 qua GitHub MCP (`get_file_contents`, `list_branches`, `list_commits`).
> Số liệu dưới đây phân biệt **đếm thật trên main** (liệt kê thư mục / đếm dòng CSV, JSON) với **số repo tự khai trong README/AGENTS**.
> MP4 không nằm trong repo nào (nặng) — "đã dựng xong" là theo README/AGENTS + lịch đăng, không kiểm được file MP4 trong repo.

## 1. Tổng quan nhanh

| | `thuexemayhanoi/bi-video` (Bi Đến Rồi) | `thuexemayhanoi/bong` (Bông Đại Tỷ / Bống Đến Đây) |
|---|---|---|
| main | `ce065d89` (30/12/2026) | `db39abe4` (30/12/2026) |
| Nhánh | **10**: `main`, `lo-1`, `lo-2`, `giong-mc-bi`, `tai-san-bi`, `phim-thu`, `voice-library-xalo2097`, `matrix-social-921-930`, `social-bdr-20`, `readme-y-tuong-phong-cach` | **5**: `main`, `dung-phim`, `dung-phim-dai`, `tai-san-v1`, `thu-may` |
| AGENTS.md | **Không có** trên main (luật nằm rải ở `xuong/README.md`, `tai-san/README.md`) | **Có**, 9.623 byte, cập nhật 30/12/2026: trạng thái, giọng khóa, nhịp, luật dựng/đăng |
| README gốc | 181 byte, rất sơ sài ("Roblox phong cách… video 2.30–2.55") | 1.240 byte, chỉ mục đầy đủ tới Matrix/kho/xưởng/lịch |
| Tập ngắn đếm thật | **100** thư mục `phim/tap-001…100` + 1 phim thử `phim/ngu-gat-la-bay/`; `phim/lich-dang.csv` 100 dòng | **200** thư mục `phim/tap-001…200`; lịch 100 dòng (`kenh/lich-dang.csv`) + 100 dòng mùa 2 kênh Bi (`kenh/lich-dang-bidenroi.csv`) |
| Phim dài đếm thật | **0 thư mục phim dài**; mới có Matrix 100 phim (`phim-dai/`) + kho tài sản phim dài đang dựng | **60** thư mục `phim/dai-051…110` (16:9, 10–15 phút); `kenh/lich-dang-phim-dai.csv` 60 dòng |
| Mỗi tập trong repo | 4 file: `kich-ban.txt`, `phu-de.srt`, `thumbnail.jpg`, `seo.json` (kiểm tap-001, tap-100) | 4 file: `kich-ban.txt`, `phu-de.srt`, `anh-bia.jpg`, `seo.json` (kiểm tap-001, tap-200, dai-051, dai-110) |
| Tài sản đếm thật | `tai-san/danh-muc.json` **1.014 mục**, `qa.csv` **1.013 dòng ĐẠT, min 7.0**; kho phim dài `danh-muc-dai.json` **1.768 mục**, `qa-dai.csv` **1.434 dòng ĐẠT, min 7.0** (chênh 334 mục chưa có dòng QA — chưa đối chiếu được lý do) | `danh-muc.json` **700**, `danh-muc-phim.json` **1.020**, `danh-muc-phim-2.json` **1.282** (tổng 3.002 mục danh mục; QA khớp từng bảng: 700/1.020/1.282 dòng, min 7.0) + `danh-muc-mua-2.json` 237 đạo cụ mùa 2 |
| Workflow Actions | 1: `.github/workflows/quay-phim.yml` | 2: `.github/workflows/dung-phim.yml`, `dung-phim-dai.yml` |
| LICENSE gốc | **Không có** | **Không có** |

## 2. bi-video — chi tiết

### Cấu trúc
- `xuong/` (19 file): `dich.py` (28,1 KB, dịch kịch bản), `dien.js` (59,2 KB, dàn cảnh/diễn), `may-nhanh.js` (16,7 KB, renderer nhanh), `quay.mjs`+`quay.html`, `doc.py`, `am.py`, `chu.mjs`+`chu.html` (chữ chạy/bìa), `ghep.py`, `gan-nut.py`+`nut-dang-ky.mjs` (nút đăng ký động), `kiem.sh`, `lam-mot.sh`, `do-may.*`, `bang.py`, `hang-doi.txt`, `README.md` (9,4 KB — tài liệu xưởng rất kỹ).
- `tai-san/kho/` (17 file JS + `dai/` 22 file): `nguoi.js`, `nhan-vat.js`, `dan-vai.js`, `boi-canh.js` (65,8 KB), `do-vat-1/2.js` (83,7 + 108,3 KB), `con-vat.js`, `hieu-ung.js`, `canh-quay.js`, `bo-khung.js`, `vatlieu.js`, `troi.js`, `loi.js`, `cay-nha.js`, `package.json`. Tài sản là **mã JS sinh hình khối**, không phải file model/ảnh rời.
- `cong-cu/` (9 mục): `qa.py`, `qa_dai.py`, `cham-mat.py`, `cham-mat-dai.py`, `chup.mjs`, `doc-giong-mc.py`, `ghep-phim.mjs`, `quay-phim.mjs`, `vieneu/`.
- `phim-dai/`: `BI_DEN_ROI_100_PHIM_DAI.xlsx` (210 KB) + `nguon/` 12 file (`m1/m2.txt` 100 cốt truyện, `t1–t4.txt` tài sản từng phim, `chung.txt`, `lam-excel.py` dựng lại Excel, `ket-qua.json`).
- Không có thư mục `kenh/`, `docs/` như bong; SEO nằm trong từng `seo.json` + `phim/lich-dang.csv`.

### Kịch bản / Matrix
- 1 tập = 1 `kich-ban.txt`: đầu file khóa `tap/ten/tieude/mota/tukhoa/hashtag/ghim/bia/bia_canh/bia_luc/bia_nang`, đoạn `# mo/vd/bi/rac/khung/lang/nghi/giai/ket` (đổi nhạc theo đoạn), mỗi cảnh 1 dòng 3 phần `bối cảnh+máy quay | người/đồ | lời đọc`, cú pháp `^thuộc tính`, `!!CHỮ TO`, `*từ khóa*`, `~AT048@0.2:-3` chèn tiếng, `+.5s` nghỉ. Mẫu tap-001: 98 dòng, ~8.066 ký tự; chuẩn repo khai 730–770 chữ, 65–80 cảnh, 2:30–2:55 dọc 1080×1920.
- Công thức kể: luật lạ → ví dụ buồn cười → chỗ dở của Bi → rắc rối → nguy → chỗ dở hóa cách giải → kết ấm/bất ngờ (`xuong/README.md`).

### Công nghệ dựng
- **Three.js 0.187.0** (`tai-san/kho/package.json`, kèm font Baloo 2 + Be Vietnam Pro qua @fontsource) chạy trong **Chrome headless (Playwright, SwiftShader, không GPU)**: `xuong/quay.mjs` mở `quay.html`, gọi `window.khung(...)` chụp từng khung JPG 720×1280, **15 fps nhân vật**; `ghep.py` (OpenCV `cv2` + numpy) nâng lên 1080×1920, máy quay/chữ mượt **30 fps**, ghép qua **ffmpeg**. Chạy lại là quay tiếp khung còn thiếu; chia máy bằng `--phan i/n`.
- `may-nhanh.js`: nền tĩnh vẽ 1 lần/cảnh + shadow-map để tô lại ô bị che — repo khai ~0,35 giây/khung trên máy 2 nhân (bản cũ 0,6), lệch vài điểm ảnh >8/255.
- **PIL chỉ ở khâu QA/bảng ảnh** (`cong-cu/qa.py` dùng `PIL.Image/ImageDraw`), không dựng hình phim bằng PIL. Âm thanh: numpy/soundfile/scipy, trộn `xuong/am.py` ra **−14 LUFS**, nhạc ráp theo đoạn từ `tai-san/am-chung/phoi-nhac.py`.
- Tốc độ repo khai: 1 tập 35–90 phút trên GitHub, ~17 phút máy Intel 2 nhân.

### TTS
- **VieNeu-TTS** đóng gói sẵn `cong-cu/vieneu/scripts/` (`vieneu_tts.py`, `textproc.py`, `audio_qa.py`, `install.sh`, `requirements.lock` — giống hệt bong). Giọng MC Bi khóa trong `tai-san/giong-bi/giong-mc.json` + mẫu `mau-goc-mc.flac`; nhánh riêng `giong-mc-bi`.
- `cong-cu/doc-giong-mc.py`: đọc lại từng câu tới khi đúng lời/cao độ/giống mẫu (ASR nghe lại), `xuong/doc.py` cache cụm theo md5 chữ (`cum/<hash>.npy`) nên sửa kịch bản chỉ đọc lại cụm đổi.

### QA
- Tài sản: máy đo (dựng không lỗi, số không hỏng, ảnh không trống) + điểm mắt trên bảng ảnh (`cham-mat.py`) cho hình; tiếng 5 điểm kỹ thuật + 5 điểm mô hình nhận dạng; nhạc trần 8/10; **chưa có người nghe**. Ngưỡng đạt 7/10, bảng hiện 1.013/1.013 ĐẠT.
- Tập: `xuong/kiem.sh` — ffprobe, ebur128 LUFS/peak, `blackdetect`/`freezedetect`, kiểm phụ đề (số câu, chồng lấn, câu cuối), bảng 47 khung + bìa (`kiem.jpg`).

### GitHub Actions
- `quay-phim.yml`: push `xuong/hang-doi.txt` trên nhánh `lo-1`/`lo-2` → matrix mỗi tập 1 máy `ubuntu-24.04`, tối đa **10 song song**, timeout 120 phút, `permissions: contents: read`, artifact giữ **7 ngày**. Cài ffmpeg, numpy/scipy/soundfile/opencv, three@0.187.0, Playwright 1.63.0, cache `~/.vieneu-tts`. `000` = lượt đo tốc độ máy. Action được ghim SHA (checkout/setup-node/cache/upload-artifact bản mới).

## 3. bong — chi tiết

### Cấu trúc
- `xuong/` (8 file, gọn hơn bi): `dich.py` (30,5 KB), `san.js` (13,4 KB, sân khấu), `quay.html` (7,3 KB, gồm phụ đề/nhãn vẽ bằng Canvas 2D đè lên khung Three.js), `quay.mjs`, `doc.py`, `am.py`, `lam.sh`, `README.md` (13,2 KB).
- `tai-san/kho/` (**48 file**): họ `boi-canh*.js` (5), `co-che*.js` (5, cơ chế "luật kỳ lạ"), `do-vat*.js` (9), `dan-vai*.js` (3), `dong-tac-2/3.js`, `hieu-ung*.js` (3), `khung-2/3.js`, `khuon-*.js`, `nguoi*.js`, `trang-phuc-2/3.js`, `con-vat*.js`, `pho-xa.js` (4 cảnh phố/làng Việt), `kho.js` (12,9 KB, nạp kho), `package.json`+lock.
- `tai-san/`: `am/` (mã sinh tiếng `lam-am*.py`, `tep/`, `thu/` **179 file OGG** tiếng thu thật, `thu.json` ghi nguồn/giấy phép từng tiếng), `nhac/` (`soan.py`, `bai*.py`, `tep/` — **182 bài NBG-001…182** tự soạn bằng mã), `giong/` (`giong.json`, `mau/`, `xalo/` 25 giọng từ xalo2097), `bang/` bảng ảnh, các `danh-muc*.json`, `qa*.csv`, `asset-plan.*`, `episode-assets.json`.
- `cong-cu/` (16 mục): `giong.py`, `giong_xalo/`, `qa.py`, `qa_phim.py`, `bang*.py`, `chup.mjs`, `clip.mjs`, `tron-am.py`, `nghe-thu*.py`, `dang-youtube/`, `vieneu/`.
- `kenh/`: lịch đăng 3 file CSV, `seo/` (`YOUTUBE_SEO_MASTER_MATRIX.xlsx` 167 KB, 17 sheet + `CHECKPOINT.md`, `CHANGELOG.json`), avatar/banner/watermark + mã vẽ lại `ve.mjs`.
- `docs/ASSET_PLAN.md`: kế hoạch 700 mã, phân đợt, tiêu chí QA — mẫu tài liệu kế hoạch tài sản rất đáng học.

### Kịch bản / Matrix
- Cùng họ cú pháp 3 phần/cảnh như bi nhưng mã hóa theo ID: bối cảnh `BBC-001…349`/`PX-1…4`, người `BONG/BI/ME…` hoặc `N21`, trang phục `BONG:005`, đồ `=BDC-022`, cơ chế `&1(0>.6)`, hiệu ứng `*36`, vai phụ nói `{BI} câu` (giọng riêng từng vai), thẻ phim dài `[[luat:…]]`, `[[so:…/Nguồn:…]]`, `[[tuong:…]]`, `== TÊN CHƯƠNG` (tự sinh mục lục vào mô tả). Chuẩn: Shorts 750–870 chữ, hook 3 giây đầu; phim dài ngang `khung: ngang` + `phim: N`, 600–900 giây, ~2.950 chữ, 115–120 cảnh.
- Matrix: `BONG_DAI_TY_100_Y_TUONG.xlsx` (1,40 MB, 100 ý tưởng), `BONG_DAI_TY_60_PHIM_DAI.xlsx` (218 KB, phim 51–110), SEO Master Matrix 17 sheet, `phim/y-tuong.json` (bản máy đọc của Excel), `tai-san/episode-assets.json` (100 tập ↔ mã tài sản).
- Đếm thật: 200 tập ngắn (100 mùa 1 + 100 mùa 2) + 60 phim dài 51–110 + 4 thư mục thử (`thu`, `thu-ngang`, `thu-ngang-2/3`). AGENTS khai 200/200 tập và 60/60 phim dài đã dựng + hẹn giờ YouTube; giọng/nhạc/tiếng **chưa có người nghe duyệt**.

### Công nghệ dựng
- **Three.js 0.187.0** (font Mali + Paytone One), Playwright + Chromium SwiftShader chụp khung JPG **24 fps**, render 720×1280 (dọc) / 1280×720 (ngang) rồi ffmpeg nâng 1080×1920 / 1920×1080, `libx264 crf 21`, AAC 192k, faststart, metadata ghi giọng AI (`xuong/lam.sh` 1 lệnh trọn tập). Phụ đề/nhãn/chữ vẽ Canvas 2D ngay trong `quay.html` (không bước chữ riêng như bi).
- `xuong/quay.mjs`: `--xem 1` chụp 1 khung giữa mỗi cảnh để soi trước, `--giay`, `--bia`, `--phan i/n`, `--khung` quay đoạn; chạy lại quay tiếp khung thiếu. Repo khai máy 2 nhân không GPU ~3–5 khung/giây.
- Âm: `xuong/am.py` numpy/scipy + ffmpeg, nhạc 2 lớp (bản nhẹ bỏ giai điệu dưới lời), ra **−14 LUFS**. Không thấy PIL trong đường dựng chính; bảng ảnh do `cong-cu/bang*.py` + ffmpeg tile.

### TTS
- **VieNeu-TTS v3 Turbo** (cùng bộ `cong-cu/vieneu/` như bi). Giọng chính Trúc Ly `BGI-001` khóa trong `tai-san/giong/giong.json` (tốc độ 1.155, cao độ 1.02, mẫu `giong/mau/bong-truc-ly-chot.mp3`); vai phụ `BGI-004…022` + 25 giọng xalo. `cong-cu/giong.py`: mỗi câu đọc vài seed, ASR nghe lại chọn bản đúng lời nhất, rồi chỉnh cao/nhanh/độ lớn; cache cụm md5 như bi; `--phan i/5` chia 5 máy cùng đọc cho phim dài.

### QA
- `cong-cu/qa.py`/`qa_phim.py` lập `qa*.csv` từ số đo thật: hình (số tam giác, lỗi NaN, cơ chế chạy về trạng thái đầu), tiếng (máy xếp hạng so mô tả), giọng (ASR sai % chữ, f0). Trạng thái trung thực: `ĐẠT HÌNH` / `CHỜ NGƯỜI NGHE` (165 + 195 mục) / `NÊN NGHE TRƯỚC` (5) — không ghi "đạt" cho âm thanh chưa ai nghe. Điểm hình do AI nhìn bảng ảnh tự chấm, min 7.0 cả 3 bảng.
- Tập: kiểm thời lượng, −14 LUFS, `bang.jpg` (ffmpeg tile 12×5), `cong-cu/bang-tap.py` cập nhật bảng tập.

### GitHub Actions
- `dung-phim.yml`: push nhánh `dung-phim` (hoặc chạy tay nhập số tập) → matrix mỗi tập 1 máy **`ubuntu-24.04-arm`**, tối đa **20 song song**, timeout 90 phút, artifact 5 ngày (MP4 + SRT + bìa + SEO + `giong.json` + `bang.jpg` + nhật ký); repo khai ~35 phút/tập trên ARM. 20 suất dùng chung mọi repo cùng tài khoản.
- `dung-phim-dai.yml`: phim dài chia **5 máy đọc giọng → 1 máy trộn tiếng → 10 máy quay mỗi máy 1/10 → 1 máy ghép** (kiểm tổng khung khớp `phim.json` trước khi ghép), artifact 5 ngày. Đây là mẫu chia việc phim dài hoàn chỉnh nhất trong 2 repo.
- Cả hai: `permissions: contents: read`, không ghi repo, không đăng YouTube; action dùng tag `@v4` (chưa ghim SHA như bi).

## 4. Kế thừa được gì cho xecohoathinh

Nguyên tắc: **kế thừa kiến trúc/quy trình, không chép nhận diện**. Cả hai repo không có LICENSE gốc nên mã/hình/tiếng trong repo là của chủ dự án — dùng lại nội bộ cần chủ kênh duyệt từng phần; giấy phép bên thứ ba ghi ở mục 4.4. Lưu ý riêng: `bong/AGENTS.md` cấm dùng giọng MC của kênh Bi, nhạc chỉ dùng nhạc riêng của Bông, kho Bông "không chép mã, hình hay tiếng nào từ kho Bi" — tức mỗi kênh một kho/nhận diện riêng; Xe Cộ Hoạt Hình nên theo đúng lệ này (kho xe riêng, giọng riêng, nhạc riêng), chỉ mượn khung máy.

### 4.1. Lấy khung xưởng của bong làm nền (mới hơn, đủ dọc + ngang + nhiều giọng)
| Hạng mục | File nguồn (repo bong) | Cách dùng cho Xe Cộ |
|---|---|---|
| Dịch kịch bản 1 dòng/cảnh, báo lỗi theo dòng, canh cảnh theo giọng thật, sinh SRT + seo.json | `xuong/dich.py`, cú pháp ở `xuong/README.md` | Giữ cú pháp 3 phần; thay mã bối cảnh/đồ bằng mã xe (VD `XE-…`, `DUONG-…`); giữ thẻ `[[so:…/Nguồn:…]]` cho số liệu giao thông thật, `[[luat:…]]` cho "luật đường" mỗi tập |
| Quay khung Three.js + phụ đề Canvas + bìa | `xuong/quay.mjs`, `xuong/quay.html`, `xuong/san.js` | Giữ `--xem 1` soi khung trước khi quay cả tập, `--phan` chia máy, quay tiếp khung thiếu; đổi sân khấu/màu/font theo nhận diện xe |
| Trộn tiếng −14 LUFS, nhạc nhẹ dưới lời | `xuong/am.py` | Dùng nguyên cơ chế; thay kho tiếng/nhạc bằng tiếng xe (mục 4.3) |
| 1 lệnh trọn tập + ffmpeg đóng gói | `xuong/lam.sh` | Mẫu `lam.sh` cho xeco; giữ metadata khai giọng AI |
| Đọc giọng nhiều vai + cache cụm + chia máy | `xuong/doc.py`, `cong-cu/giong.py`, `tai-san/giong/giong.json` | Khóa 1 giọng MC riêng cho Xe Cộ (không dùng Trúc Ly BGI-001, không dùng giọng Bi); vai phụ lấy từ 25 giọng xalo nếu chủ kênh duyệt |
| Bộ VieNeu đóng gói | `cong-cu/vieneu/scripts/*` (giống hệt ở bi-video) | Chép nguyên bộ cài; giấy phép Apache-2.0 (mục 4.4) |
| Actions tập ngắn 20 máy ARM | `.github/workflows/dung-phim.yml` + `phim/hang-doi.txt` | Đổi tên nhánh hàng đợi riêng; nhớ 20 suất ARM dùng chung mọi repo — xếp lịch tránh đụng bong/bi |
| Actions phim dài 5 đọc + 10 quay + ghép | `.github/workflows/dung-phim-dai.yml` + `phim/hang-doi-dai.txt` | Dùng khi làm phim dài xe cộ 16:9; giữ bước kiểm tổng khung trước ghép |
| AGENTS.md mẫu | `AGENTS.md` | Viết AGENTS riêng cho xeco theo cùng khung: trạng thái ở đầu, giọng khóa, nhịp/thời lượng, luật không đổi lịch đăng, quy trình dựng trên Actions |
| Kế hoạch + danh mục + QA tài sản | `docs/ASSET_PLAN.md`, `tai-san/asset-plan.csv/json`, `tai-san/danh-muc*.json`, `tai-san/qa*.csv`, `cong-cu/qa.py`, `cong-cu/qa_phim.py`, `cong-cu/chup.mjs`, `cong-cu/bang.py` | Mẫu phân mã theo họ, phân đợt theo tập đầu xuất hiện, QA 7/10 + trạng thái `CHỜ NGƯỜI NGHE` trung thực |
| Matrix ý tưởng + SEO | `BONG_DAI_TY_100_Y_TUONG.xlsx`, `BONG_DAI_TY_60_PHIM_DAI.xlsx`, `kenh/seo/YOUTUBE_SEO_MASTER_MATRIX.xlsx`, `phim/y-tuong.json`, `tai-san/episode-assets.json` | Mẫu cấu trúc Matrix tập/phim dài/SEO 17 sheet và nối tập↔tài sản; nội dung viết mới cho xe cộ |
| Lịch đăng + hồ sơ kênh | `kenh/lich-dang*.csv`, `kenh/README.md`, `kenh/ve.mjs` | Mẫu bảng lịch và vẽ avatar/banner bằng mã |

### 4.2. Mượn thêm của bi-video (những chỗ bi mạnh hơn)
| Hạng mục | File nguồn (repo bi-video) | Ghi chú |
|---|---|---|
| Renderer nhanh nền tĩnh | `xuong/may-nhanh.js`, `xuong/dien.js`, `xuong/quay.html` | Cảnh đường phố nền tĩnh nhiều → đáng thử; bi khai 0,35 s/khung, nhân vật 15 fps + máy quay/chữ 30 fps ở `xuong/ghep.py` (OpenCV) |
| Kiểm tập tự động | `xuong/kiem.sh` | ffprobe + LUFS/peak + black/freeze detect + kiểm SRT + bảng 47 khung — bong chưa có bản tương đương gọn thế này |
| Nút đăng ký động | `xuong/nut-dang-ky.mjs`, `xuong/gan-nut.py` | Gắn cuối phim, tự tránh cảnh cận mặt, chỉ nén lại đoạn có nút |
| QA tài sản chấm điểm 10 | `cong-cu/qa.py`, `cong-cu/cham-mat.py`, `tai-san/qa.csv` | Hình: máy đo + điểm mắt; tiếng: 5 kỹ thuật + 5 nhận dạng; PIL dựng bảng ảnh |
| Matrix phim dài từ file text | `phim-dai/nguon/m1.txt, m2.txt, t1–t4.txt, chung.txt`, `phim-dai/nguon/lam-excel.py` | Cách viết 100 cốt truyện + tài sản từng phim bằng text rồi sinh Excel — dễ cho agent viết hàng loạt |
| Actions ghim SHA + đo máy | `.github/workflows/quay-phim.yml`, `xuong/do-may.sh`, `xuong/lam-mot.sh` | Chuẩn bảo mật/tái lập tốt hơn bong (`@v4`); lượt `000` đo tốc độ máy trước khi chạy loạt |
| Giọng MC khóa + đọc tới khi đúng | `cong-cu/doc-giong-mc.py`, `tai-san/giong-bi/giong-mc.json` | Mẫu khóa giọng + ASR kiểm từng câu (áp cho giọng MC xe riêng) |

### 4.3. Tài sản xe cộ có sẵn để tham khảo/tham chiếu chức năng (không chép nguyên hình)
Đếm theo tên trong các `danh-muc*.json`: bi-video 25/1.014 mục kho ngắn + 27/1.768 kho phim dài liên quan xe/đường; bong 7/700 + 19/1.020 + 5/1.282 + 3/237. Đáng chú ý nhất:
- **bi-video**: `DO005 Xe máy`, `DO006 Ô tô`, `DO078 Xe buýt`, `DO086 Đèn giao thông`, `DO073 Biển báo giao thông`, `DC149 Mũ bảo hiểm`, `DC160 Xe tải chuyển nhà`, `BC048 Ngã tư đông xe`, `BC058 Tiệm sửa xe của bố`, `BC085 Trong xe buýt`, `NV036 Bác xe ôm`, `BK109 Động tác: lái xe máy`, tiếng `AT155 còi xe máy`, `AT156 xe máy nổ máy`, `AT157 xe buýt`, `AT026/049/117` nền ngã tư/tiệm sửa xe/trong xe buýt; kho dài: `DC294 Năm xe máy tách rời có mặt`, `DC287 Bộ đồ nghề sửa xe`, `BC164 Hội thi sửa xe toàn quốc`, `NV256 Chưởng môn phái Sửa Xe`. Mã hình nằm trong `tai-san/kho/do-vat-1.js`, `do-vat-2.js`, `boi-canh.js`, `dan-vai.js`; tiếng ở `tai-san/am/tep/`.
- **bong**: `BDC-239/245/251 Xe máy của bố`, `BDC-246 Ô tô con`, `BDC-247 Xe buýt`, `BBC-129 Ngã tư lớn có đảo tròn`, `BBC-130 Trong hộp đèn giao thông`, `BBC-131 Cây xăng kiên nhẫn`, `BNV-124 Đèn giao thông có mặt`, `BNV-040 Chú xe ôm công nghệ`, `BTR-092 Mũ bảo hiểm và áo gió`, `PX-1…4` phố nhà ống/phố đêm/làng quê (`tai-san/kho/pho-xa.js`); tiếng thu thật `tai-san/am/thu/TT-009` còi hơi, `TT-028/029` cửa xe mở/đóng (179 file, nguồn từng tiếng ở `tai-san/am/thu.json`).
- Cách dùng đúng lệ 2 repo: chỉ đối chiếu chức năng/tỷ lệ, **vẽ lại kho xe riêng** (xe máy số/tay ga/50cc/điện, mũ bảo hiểm, biển báo, ngã tư Hà Nội…) theo nhận diện Xe Cộ; tiếng xe tự tổng hợp bằng mã theo mẫu `bong/tai-san/am/lam-am.py` / `bi-video/tai-san/am/cong-cu/lam-am.py`, hoặc dùng tiếng thu CC0 có ghi nguồn như `thu.json`.

### 4.4. Giấy phép
- **Repo**: cả hai **không có file LICENSE** ở gốc; `tai-san/kho/package.json` ghi `"private": true`. Mã/hình/nhạc tự làm thuộc chủ dự án — kế thừa nội bộ do chủ kênh quyết, không tự coi là mã nguồn mở.
- **Bên thứ ba (repo tự khai)**: Three.js **MIT**; font Baloo 2, Be Vietnam Pro, Mali, Paytone One **SIL OFL**; **VieNeu-TTS Apache-2.0** (giọng dựng sẵn pha lại, không nhân bản người thật; đăng video bật nhãn nội dung AI); tiếng thu thật của bong **CC0 1.0 từng bản thu** (Freesound qua FSD50K, ghi rõ trong `tai-san/am/thu.json`), phần dựng thuộc chủ dự án. Nhạc/tiếng còn lại tự soạn/tổng hợp bằng mã (`bong/tai-san/nhac/README.md`, `tai-san/README.md` hai repo).
- Nhân vật Bi/Bông là khối tự thiết kế (bi khai rõ "không phải nhân vật Roblox" dù README gốc ghi "Roblox phong cách") — Xe Cộ cũng giữ thiết kế gốc, không dùng tên/hình franchise.

### 4.5. Cảnh báo khi kế thừa
1. **Âm thanh chưa ai nghe duyệt** ở cả hai repo (giọng/nhạc/tiếng mới qua máy đo) — Xe Cộ nên có vòng nghe người thật ngay từ tập mẫu, đừng nhân bản tồn đọng này.
2. Điểm QA hình là AI tự chấm trên bảng ảnh tĩnh, chưa phải điểm trong phim chuyển động; bi kho phim dài còn chênh 334 mục danh mục chưa có dòng QA.
3. 20 suất GitHub Actions ARM dùng chung mọi repo cùng tài khoản (bong AGENTS mục 5) + bi tối đa 10 máy x86 — chạy loạt Xe Cộ phải xếp hàng đợi, tránh giành máy với bong/bi.
4. Artifact chỉ giữ 5 ngày (bong) / 7 ngày (bi) và repo công khai thì artifact công khai — tải MP4 về ngay sau khi dựng.
5. Không đổi lịch/tiêu đề các tập đã hẹn giờ của Bi/Bông khi mượn quy trình; mỗi kênh Matrix/lịch/giọng/nhạc tách riêng.

## 5. Kết luận 1 dòng
Bong là nền hoàn chỉnh nhất để kế thừa (200 tập ngắn + 60 phim dài, xưởng dọc/ngang, nhiều giọng, Actions chia máy, AGENTS/Matrix/QA mẫu); bi-video bổ sung renderer nhanh, kiểm tập tự động, nút đăng ký và kho tham chiếu xe/đường phong phú hơn — Xe Cộ Hoạt Hình nên dựng kho xe + giọng + nhạc riêng trên khung máy của bong, mượn các module mạnh của bi, và viết AGENTS.md riêng ngay từ đầu.
