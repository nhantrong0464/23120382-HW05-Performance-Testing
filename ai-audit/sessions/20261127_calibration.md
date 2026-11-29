# Phiên AI: Hiệu chuẩn (P1.4 §3) + điều chỉnh plan Stress

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-27 ~19:03–19:15 (giờ máy)

## Prompt (nguyên văn)

```
sẵn sàng
```

## Output của AI

1. Kiểm tra: RAM trống 5,1 GB (đạt). **Phát hiện server CHƯA được khởi động lại** (PID 10172 từ 18:08; DB còn 614 đơn; giỏ của u001 có 162 dòng) → AI tự dừng server, `node database.js`, khởi động server chạy nền, seed lại.
2. Phát hiện: `server.js` **tự reset DB mỗi khi khởi động** (`require('./database')` gọi init/seed).
3. calib1 (1 VU, think 0, 120 s): 35.543 mẫu, 0 lỗi; throughput giảm 452 → 197 req/s; `07_My_Orders` 171 → 823 KB/response, `05_View_Cart` 73 → 348 KB (suy giảm theo dữ liệu tích lũy).
4. Khởi động lại server (DB sạch), seed; calib20 (20 VU, think 0, 120 s): 118.960 mẫu, 0 lỗi; 1.460 → 755 req/s; node chỉ dùng 18–33% một core.
5. **AI tự sửa giả định sai ở P1.4**: nút cổ chai không phải CPU node mà (giả thuyết) là ghi tuần tự vào SQLite; công thức VU_sat theo %CPU không dùng được.
6. Nâng Stress: 50→350/7 bậc **→ 70→560/8 bậc (~18 phút)**, `probe_duration` 1.020 s, seed 600 user; sinh lại plan Stress.
7. Ghi `analysis/calibration.md`, `analysis/calibration_calib1.md`, `analysis/calibration_calib20.md`; cập nhật docs 03, 03b, data/README.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
