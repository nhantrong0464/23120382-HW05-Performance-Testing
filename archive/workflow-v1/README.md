# Workflow v1 (đã thay thế, 2026-11-30)

Luồng cũ `Login → Search → Product Detail → Add to Cart → View Cart → Checkout → My Orders` **trùng gần hết** với workflow của một thành viên khác trong nhóm (`Login → Search → Detail → Add to Cart → Checkout`). Đề yêu cầu "no two members may test the same workflow", nên bài đã đổi sang **workflow v2** (Account & Orders, `test-plans/workflow_v2.json`).

Thư mục này giữ nguyên toàn bộ bằng chứng của v1 (chạy 2026-11-27 → 29) để minh bạch:

- `test-plans/`: 3 plan v1 (`23120382_{Load,Stress,Spike}_20261127.jmx`)
- `results/`: .jtl thô, HTML report, tài nguyên của Load / Stress / Spike / Soak và thí nghiệm WAL (P4.5)
- `analysis/`: kết quả, số liệu chuẩn, hiệu chuẩn, thí nghiệm WAL
- `evidence/`: smoke của review plan v1, ảnh Task Manager
- `docs/`: thiết kế workflow v1 và human review plan v1

Các phát hiện của v1 vẫn có giá trị (lỗi `statistic_window` của JMeter, lỗi cạn cổng TCP, hiệu quả của WAL) và được nhắc lại trong báo cáo chính.
