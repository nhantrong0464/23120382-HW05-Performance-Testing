# Bảng số liệu chuẩn để đối chiếu với AI (Task 2), workflow v2

> Mọi số liệu được **tự tính từ .jtl thô** bằng `scripts/analyze_jtl.py`: percentile nearest-rank; throughput = số mẫu / (max(timeStamp + elapsed) − min(timeStamp)).
> Chi tiết: `analysis/ground_truth_<sc>.md` (bỏ ramp-up hoặc chia theo bậc) và `analysis/ground_truth_<sc>_fullrun.md` (toàn bài, tính cả `LP_*`).

## 1. `statistics.json` lần này **khớp** với .jtl thô

`test-plans/hw05.properties` đã đặt `jmeter.reportgenerator.statistic_window=-1` (sau phát hiện của lần phân tích đầu). Đối chiếu dòng Total:

| Bài | statistics.json: N / avg / med / p90 / p95 / p99 / req/s | Tự tính toàn bài (gồm LP_*) |
|---|---|---|
| Load | 30.818 / 1,6 / 1 / 3 / 4 / 7 / 51,6 | 30.818 / 1,6 / 1 / 3 / 4 / 7 / 51,56 ✔ |
| Stress | 1.462.329 / 296,0 / 249 / 645 / 756 / 987 / 1.352,7 | 1.462.329 / 296,0 / 249 / 645 / 756 / 987 / 1.352,73 ✔ |
| Spike | 55.594 / 3,9 / 1 / 5 / 8 / 67 / 153,4 | 55.594 / 3,9 / 1 / 5 / 8 / 67 / 153,38 ✔ |
| Soak | 896.017 / 22,8 / 8 / 65 / 116 / 220 / 1.245,5 | 896.017 / 22,8 / 8 / 65 / 116 / 220 / 1.245,49 ✔ |

⇒ Nếu AI chép đúng các con số này thì đó **không** phải lỗi. Lỗi cần soát nằm ở **cách diễn giải**.

## 2. Bẫy diễn giải còn lại

| Bẫy | Số "toàn bài" (statistics.json) | Số đúng cho câu hỏi |
|---|---|---|
| Throughput gồm ramp-up | Load 51,6; Soak 1.245,5 req/s | Ổn định: Load **54,1**; Soak **1.296** req/s (bỏ 60 s đầu) |
| Throughput Stress là trung bình qua 9 bậc | 1.352,7 req/s | Capacity (bão hòa) khoảng **1.650 req/s** ở 1.260 VU |
| p95 Stress gộp mọi bậc | 756 ms | Theo bậc: 8 → 44 → 169 → 293 → 348 → 526 → 784 → 899 → 918 ms |
| Lockout probe | 100 mẫu `LP_*` (50 mẫu 401/403) | Là **mã mong đợi**, `success = true`; không được tính là lỗi. Kết quả 25/25 chu kỳ đúng |
| Mẫu .jtl không liên tục | 250 dòng (cột `is_head_or_tail`) | Không suy ra số liệu theo bậc chính xác từ mẫu; 30 dòng `head` thuộc giai đoạn khởi động |
| Spike gộp | p95 8, p99 67 ms toàn bài | Pha đỉnh 130–190 s: p95 **9**, p99 **92** ms; nền 5 ms; hồi phục ≤ 10–20 s |

## 3. Stress theo bậc (để kiểm tra "gãy ở bao nhiêu VU")

| VU | 210 | 420 | 630 | 840 | 1.050 | 1.260 | 1.470 | 1.680 | giữ |
|---|---|---|---|---|---|---|---|---|---|
| req/s | 450 | 889 | 1.227 | 1.481 | 1.618 | **1.650** | 1.647 | 1.616 | 1.603 |
| p95 (ms) | 8 | 44 | 169 | 293 | 348 | 526 | 784 | 899 | 918 |
| p95 cao nhất (`07_Cancel_Order`) | 13 | 94 | 276 | **449** | 526 | 748 | 1.129 | 1.290 | 1.301 |

- **Bão hòa ở 1.260 VU** (khoảng 1.650 req/s).
- **Mức ổn định tối đa** (mọi label p95 < 500 ms) **840 VU**.
- **0 lỗi**; CPU node 38–45% một core khi bão hòa (dữ liệu AI **không** có).

## 4. Soak, Load, Spike (số chuẩn)

| Bài | Số liệu chính |
|---|---|
| Load | 0 lỗi; 54,1 req/s ổn định (mô hình 54); p95 4 ms; chậm nhất `07_Cancel_Order` p95 7 ms |
| Spike | 0 lỗi; đỉnh 636 req/s (98% mô hình); p95 nền / đỉnh / sau: 5 / 9 / 4 ms |
| Soak | 0 lỗi; **1.296 req/s**; p95 theo phút 110–126 ms, **không xu hướng tăng**; RAM node 122 → 128 MB sau khởi động (khoảng 0,6 MB/phút), handles cố định |
| Toàn vẹn | Đơn trong DB = số mua thành công ở cả Stress (235.773), Spike (8.888), Soak (144.343) |

## 5. Sự thật trong code SUT (để phân loại đề xuất tối ưu), liên quan workflow v2

| Điểm | Code | Hệ quả |
|---|---|---|
| Một kết nối `sqlite3`, không PRAGMA | database.js:5 | Journal DELETE, fsync mỗi lệnh ghi; mọi truy vấn tuần tự |
| `07_Cancel_Order` = SELECT `WHERE id = ? AND user_id = ?` + UPDATE | server.js:321-340 | 2 truy vấn + 1 lệnh ghi ⇒ bước chậm nhất. `id` là khóa chính nên SELECT đã dùng index |
| `05_Buy_Now` = một INSERT `orders` | server.js:297-309 | 1 lệnh ghi, autocommit |
| `09_Update_Profile` = UPDATE `users WHERE id = ?` | server.js:118-135 | 1 lệnh ghi theo khóa chính |
| Login thành công nào cũng UPDATE `login_attempts = 0` | server.js:47-50 | Khoảng 73 lệnh ghi thừa mỗi giây ở Stress |
| `GET /users/me` chạy `SELECT *` (trả cả mật khẩu) | server.js:112-116 | Tra theo khóa chính, nhẹ; vấn đề bảo mật (B2) |
| `GET /orders/:id`, `GET /categories`, `GET /products` | server.js:344, 243, 141-156 | Khóa chính / bảng 3 dòng / bảng 5 dòng ⇒ thêm index **không** giúp gì |
| `users.email` không index (607–1.707 dòng) | database.js:50 | Login quét bảng nhỏ; lợi ích index nhỏ |
| `orders(user_id)` không index | database.js:74-81 | **Không ảnh hưởng workflow v2** (không gọi `/my-orders`) |
| CPU node khi bão hòa 38–45% một core | `results/stress/node_resources.csv` | Cluster / thêm CPU không giải quyết đúng nút cổ chai |
