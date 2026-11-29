# Phiên AI: Chạy SOAK chính thức + phân tích

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-29 15:44–16:05 (giờ máy)

## Prompt (nguyên văn)

```
chạy tiếp Soak 260 VU
```
```
phân tích kết quả Soak khi chạy xong
```
(Giữa hai prompt: AI hỏi think-time, sinh viên chọn "Think 0,5–1,5 s (Recommended)".)

## Output của AI

1. Trước khi chạy, AI phát hiện **lỗi trong đề xuất của chính nó** ở phiên Stress: 260 VU = 75% × 350 VU chỉ đúng khi dùng cùng think-time với Stress. Với think 1–3 s của plan Load, tải chỉ khoảng 38% năng lực. AI hỏi sinh viên; sinh viên chọn think 0,5–1,5 s. AI ghi quyết định vào `docs/03_test_parameters.md` §4.4 và giá trị mặc định trong `run_scenario.ps1`.
2. Lần khởi chạy đầu bị **bước tự kiểm tra monitor (AI thêm ở phiên Spike) chặn oan**: chỉ đợi cố định 7 s, trong khi monitor cần khoảng 8–10 s mới ghi được dòng đầu. JMeter chưa chạy nên DB không bị ảnh hưởng. Đã sửa thành chờ tối đa 30 s, rồi chạy lại.
3. Soak 12 phút: 336.320 mẫu, 0 lỗi, 487,5 req/s (khớp mô hình 488 req/s).
4. Phân tích → `analysis/soak_result.md`, `analysis/ground_truth_soak.md`. Phát hiện chính: p95 tăng khoảng 10 lần (4 → 40 ms), CPU node cho mỗi request tăng khoảng 4 lần ở cùng throughput, response My_Orders / View_Cart tăng tuyến tính (30,6 / 12,9 KB). RAM node +1,8 MB/phút, ceiling 104 MB WS. DB 52.990 đơn = 52.990 checkout.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
