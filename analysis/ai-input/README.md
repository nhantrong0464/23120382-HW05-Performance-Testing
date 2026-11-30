# Gói dữ liệu đưa cho AI phân tích (Task 2, P4.2): workflow v2

Đây là **toàn bộ** những gì AI phân tích được thấy. AI **không** được xem `analysis/*_result.md`, `analysis/ground_truth_*.md` hay thư mục `results/`, vì đó là đáp án để đối chiếu.

| File | Nội dung |
|---|---|
| `{load,stress,spike,soak}_statistics.json` | Bảng Statistics của JMeter HTML dashboard (`results/<sc>/html-report/statistics.json`). Tính trên **toàn bộ** bài chạy, **gồm cả ramp-up**; bài Stress còn có label `LP_*` của lockout probe |
| `{...}_sample_rows.csv` | Mẫu dòng .jtl thô: 30 dòng đầu, 200 dòng ngẫu nhiên (seed = MSSV), 20 dòng cuối. Cột đầu `is_head_or_tail` = `head` / `random` / `tail` cho biết dòng thuộc phần nào; **mẫu không liên tục**. File .jtl đầy đủ quá lớn để đưa vào chat (Stress 1,46 triệu dòng) |

## Bối cảnh cung cấp kèm

- Máy: AMD Ryzen 7 7840H (8 nhân / 16 luồng), 15,2 GB RAM, NVMe SSD, Windows 11. JMeter 5.6.3 và SUT chạy **chung một máy**.
- SUT: backend EShop, Node.js + Express + SQLite (một file, thư viện `sqlite3`).
- Workflow mỗi vòng: `01_Login` (mỗi 3 vòng) → `02_View_Profile` (GET /api/users/me) → `03_List_Categories` → `04_Browse_Products` (GET /api/products) → `05_Buy_Now` (POST /api/checkout) → `06_Order_Detail` (GET /api/orders/:id) → [khoảng 1/3 số vòng] `07_Cancel_Order` (PUT /api/orders/:id/cancel) + `08_Verify_Canceled` → [mỗi 5 vòng] `09_Update_Profile` (PUT /api/users/me).
- Assertion theo mã mong đợi. Lockout probe (chỉ ở Stress) **cố ý** nhận 401/403; assertion của nó so đúng mã 401/403 mong đợi.

| Kịch bản | Cấu hình |
|---|---|
| Load | 50 VU, ramp-up 60 s, 600 s, think 1–3 s |
| Stress | Concurrency Thread Group 210 → 1.680 VU, 8 bậc × 2 phút (bậc cuối giữ thêm 2 phút), think 0,5–1,5 s, + 1 VU lockout probe |
| Spike | Nền 20 VU; từ giây 120 thêm 280 VU trong 10 s, giữ 60 s; think 0,5–1,5 s |
| Soak | 630 VU, ramp-up 60 s, 720 s, think 0,5–1,5 s |

## Prompt (bản nháp, **sinh viên phải tự viết lại hoặc cá nhân hóa** vì đề cấm dùng chung prompt)

```
Tôi là sinh viên kiểm thử hiệu năng backend EShop (Node.js + Express + SQLite một file)
trên laptop Ryzen 7 7840H / 15 GB RAM, JMeter và server chạy chung máy.
Đính kèm: statistics.json (bảng Statistics của JMeter HTML report) và mẫu dòng .jtl thô
của 4 kịch bản Load / Stress / Spike / Soak, cấu hình như bảng trên.
1. Phân tích throughput, thời gian phản hồi (avg, p90, p95, p99) và error rate cho từng endpoint, trong từng kịch bản.
2. Xác định bottleneck và endpoint chậm nhất; ở Stress, hệ thống bắt đầu gãy ở bao nhiêu VU?
3. Đề xuất ngưỡng hiệu năng (SLO: p95, error rate, throughput) cho từng nhóm endpoint: auth, read, transactional.
4. So sánh 4 kịch bản và nhận định hệ thống chịu tải thế nào; Soak có dấu hiệu suy giảm không?
Ghi rõ mỗi con số lấy từ file nào, trường nào.
```
