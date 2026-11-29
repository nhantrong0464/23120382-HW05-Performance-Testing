# Phiên AI: Chạy LOAD chính thức + phân tích

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-27 19:13–19:30 (giờ máy)

## Prompt (nguyên văn)

```
chạy luôn kịch bản Load chính thức
```
```
phân tích kết quả Load khi chạy xong
```
(Giữa hai prompt, sinh viên gửi 2 ảnh Task Manager; AI đối chiếu với node_resources.csv và lưu vào evidence/resource-monitor/.)

## Output của AI

1. Khởi động lại server (PID 114160), seed 600 + 5 user, xác nhận 0 đơn / 0 khóa / RAM trống 5,2 GB.
2. `run_scenario.ps1 -Scenario Load` (non-GUI, 10 phút): 27.071 mẫu, 0 lỗi.
3. `analyze_jtl.py` → `analysis/ground_truth_load.md`; phân tích → `analysis/load_result.md`.
4. Kiểm tra toàn vẹn: số đơn trong DB = số checkout thành công (4.250).

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
