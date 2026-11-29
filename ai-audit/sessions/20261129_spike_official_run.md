# Phiên AI: Chạy SPIKE chính thức + phân tích

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-29 15:30–15:50 (giờ máy)

## Prompt (nguyên văn)

```
đồng ý Soak 260 VU, chạy tiếp Spike
```
```
xong
```
```
phân tích kết quả Spike khi chạy xong
```
(Sau prompt đầu, AI thấy RAM trống chỉ khoảng 1 GB nên đề nghị đóng Chrome và kiểm tra `fczf`. Sinh viên tắt `fczf`, Chrome vẫn mở.)

## Output của AI

1. Chốt Soak 260 VU: sửa `docs/03_test_parameters.md` §4.4 và giá trị mặc định trong `scripts/run_scenario.ps1`.
2. Khởi động lại server, seed, xác nhận 0 đơn / 0 khóa, rồi chạy Spike (6 phút) → 48.674 mẫu, 0 lỗi.
3. Phân tích → `analysis/spike_result.md`, `analysis/ground_truth_spike.md`. Kết quả: p95 5 → 11 ms lúc đỉnh, throughput 99% mô hình, hồi phục ≤ 10 s, DB 7.557 đơn = 7.557 checkout.

## Lỗi của AI trong phiên này

- AI chạy `run_scenario.ps1` từ Bash ở chế độ nền nên **mất `node_resources.csv`**: monitor bị đóng ngay sau header. AI chỉ phát hiện khi phân tích xong. Đã sửa `run_scenario.ps1` để tự kiểm tra monitor sau 7 s và dừng bài nếu monitor không ghi được dữ liệu.
- Hai hiện tượng (p99 tăng ở 30 s đầu spike, p99 tăng ở 180–190 s) được ghi là giả thuyết hoặc chưa giải thích được, vì thiếu số liệu node để kiểm chứng.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
