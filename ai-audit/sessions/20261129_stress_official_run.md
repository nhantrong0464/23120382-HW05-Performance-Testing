# Phiên AI: Chạy STRESS chính thức + phân tích

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-29 15:00–15:35 (giờ máy)

## Prompt (nguyên văn)

```
hãy chạy cho tôi
```
```
xong
```
(Prompt đầu: AI kiểm tra thấy chỉ 1,3 GB RAM trống nên dừng lại, đề nghị tắt WSL/Zalo/Discord/Slack. Prompt sau: sinh viên báo đã tắt.)

## Output của AI

1. Kiểm tra RAM: 2,9 GB trống (vẫn dưới tiêu chí 5 GB). Phát hiện tiến trình lạ `fczf` 2,6 GB WS / 5,9 GB private. AI **không** tắt tiến trình này. AI quyết định chạy với heap JMeter 1,5 GB và viết thêm `scripts/monitor_system.ps1` để ghi RAM/paging toàn máy làm bằng chứng.
2. Khởi động server (DB tự reset), seed 600 + 5 user, xác nhận 0 đơn / 0 khóa.
3. `run_scenario.ps1 -Scenario Stress` (non-GUI, 18 phút): 516.194 mẫu, 0 lỗi.
4. `analyze_jtl.py --buckets 120` → `analysis/ground_truth_stress.md`; phân tích → `analysis/stress_result.md`.
5. Kết quả: bão hòa ở 420 VU (khoảng 630 req/s), mức ổn định tối đa 350 VU, không có lỗi, probe khóa 25/25 đúng, DB 81.365 đơn = 81.365 checkout.
6. Tự phát hiện yếu tố gây nhiễu: paging (Available xuống 336 MB). Tính tương quan pages/s và p95 (r = 0,68 khi giữ 560 VU) và ghi rõ phần số liệu nào có thể bị phóng đại.

## Quyết định AI tự đưa ra (sinh viên cần xem lại)

- Chạy dù RAM trống < 5 GB (vi phạm tiêu chí của chính P1.4), bù lại bằng việc đo paging.
- Chọn "throughput không tăng" làm tiêu chí xác định điểm gãy, vì hai tiêu chí kia không bị vi phạm.
- Đề xuất Soak 260 VU (75% × 350).

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
