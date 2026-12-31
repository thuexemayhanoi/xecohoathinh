# Kho tài sản Xe Cộ Hoạt Hình — 2.500 ID
- 1.609 gốc (asset-matrix.csv) + 891 mở rộng = 2.500. Mỗi ID một JSON trong assets/kho/<loại>/<ID>.json: parts geometry Blocky 3D bo góc, palette, rig bones/IK, animation keyframes 30fps, camera/lighting, synth recipe (audio/giọng).
- Binary gốc: SFX 200 + nhạc 60 + nhạc chuyển 30 WAV, VFX 150 PNG/WEBM/JSON; mở rộng audio 145 WAV ở assets/kho-audio/. Binary đóng gói handoff-binary/ zip ≤6,5MB + SHA256 (manifest-binary.csv), trạng thái CHỜ FILE tới khi xác nhận trên GitHub/LFS/Release.
- QA máy reopen từng file: ASSET-MATRIX-2500.csv (ID, đường dẫn thực, trạng thái, QA, SHA256). Chưa người duyệt hình/giọng.
- Dùng lại: `python3 assets/kho/loader.py assets/kho/nhan-vat/NV-001.json out.png`; Three.js đọc parts/rig/animation.
- Sinh lại: cong-cu-am-vfx/sinh_kho_2500.py; QA: cong-cu-am-vfx/qa_kho_2500.py.
