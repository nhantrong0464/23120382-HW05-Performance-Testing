# Bảng số liệu chuẩn để đối chiếu với AI (Task 2)

> Mọi số ở đây được **tự tính từ .jtl thô** bằng `scripts/analyze_jtl.py`, không lấy từ AI. Phân vị dùng phương pháp nearest-rank, giống JMeter. Throughput = số mẫu / (max(timeStamp+elapsed) − min(timeStamp)).
> Hai nguồn chi tiết: `analysis/ground_truth_<sc>.md` (đã bỏ ramp-up hoặc chia theo bậc) và `analysis/ground_truth_<sc>_fullrun.md` (toàn bài, tính cả label probe `LP_*`).

## 1. Phát hiện về chính dữ liệu đầu vào: `statistics.json` mặc định của JMeter **không** tính trên toàn bài

JMeter 5.6.3 mặc định `jmeter.reportgenerator.statistic_window = 20000`, nghĩa là median/p90/p95/p99 trong HTML report chỉ tính trên **20.000 mẫu cuối của mỗi label** (và của dòng Total). Avg, min, max, error% và throughput vẫn tính trên toàn bài.

Kiểm chứng: tôi tự tính phân vị trên 20.000 mẫu cuối trong .jtl và ra **trùng khớp từng con số** với `statistics.json` cũ (ví dụ Stress Total 190/1004/1131/1358, Stress Checkout 655/1486/1795). Gói `analysis/ai-input/` đưa cho AI chính là bản mặc định này.

| Bài | Label | `statistics.json` mặc định (20k cuối) med / p90 / p95 / p99 | **Toàn bài** med / p90 / p95 / p99 | Ghi chú |
|---|---|---|---|---|
| Load | Total (27.071) | 1 / 3 / 4 / 7 | 1 / 3 / 4 / 7 | Total > 20k mẫu nhưng tải ổn định nên **trùng giá trị** |
| Stress | **Total** | 190 / 1.004 / 1.131 / 1.358 | **31 / 579 / 1.006 / 1.785** | 20k mẫu cuối nằm trọn trong pha giữ 560 VU (khoảng 40 s cuối) |
| Stress | 06_Checkout | 655 / 1.486 / 1.795 / 2.270 | **63 / 829 / 1.168 / 1.836** | |
| Stress | 07_My_Orders | 827 / 1.750 / 1.924 / 2.589 | **62 / 1.015 / 1.399 / 1.985** | |
| Stress | 02_Search_Products | 663 / 1.615 / 1.885 / 2.517 | **55 / 885 / 1.240 / 1.943** | |
| Stress | 01_Login | 144 / 1.137 / 1.516 / 2.237 | **55 / 943 / 1.340 / 2.141** | |
| Stress | 03_Product_Detail | 190 / 1.087 / 1.384 / 2.022 | **35 / 477 / 799 / 1.493** | |
| Stress | 04_Add_To_Cart | 106 / 413 / 524 / 862 | **14 / 198 / 313 / 580** | |
| Stress | 05_View_Cart | 82 / 344 / 449 / 686 | **11 / 160 / 258 / 486** | |
| Spike | Total | 1 / 4 / 5 / 36 | **2 / 6 / 10 / 55** | 20k mẫu cuối gồm phần cuối spike và pha hồi phục |
| Soak | Total | 7 / 31 / 43 / 71 | **2 / 10 / 17 / 50** | 20k mẫu cuối = phút cuối, lúc chậm nhất |
| Soak | 06_Checkout | 5 / 18 / 31 / 79 | **4 / 14 / 24 / 87** | |

⇒ Đây **không phải lỗi của AI**, mà là một bẫy trong dữ liệu đầu vào. AI chỉ có lỗi nếu **diễn giải** các con số này là "p95 của toàn bài" mà không nhận ra Stress có mean 187 ms nhưng median 190 ms (vô lý với phân phối lệch phải: median phải nhỏ hơn mean nhiều).
Đã sửa: `test-plans/hw05.properties` thêm `jmeter.reportgenerator.statistic_window=-1` và tạo lại 4 HTML report. Bản cũ giữ ở `results/*/html-report_statwindow20000/`.

## 2. Số tổng hợp chuẩn (toàn bài, không tính `LP_*` trừ khi ghi rõ)

| Bài | N | Err | Throughput | Avg | p95 | p99 | Max | p95 cao nhất (label) |
|---|---|---|---|---|---|---|---|---|
| Load | 27.071 | 0 | 45,29 req/s (bỏ ramp-up: **47,6**) | 1,4 | 4 | 7 | 72 | Checkout 8 |
| Stress | 516.094 (+100 LP) | 0 | 477,3 req/s | 187,5 | 1.005 | 1.785 | 3.618 | My_Orders 1.399 |
| Spike | 48.674 | 0 | 132,5 req/s | 4,1 | 10 | 55 | 369 | Checkout 15 |
| Soak | 336.320 | 0 | 467,9 req/s (bỏ ramp-up: **487,5**) | 5,0 | 17 | 50 | 445 | Checkout 24 |

- Đơn vị throughput: **req/s**. `statistics.json` cũng dùng req/s (Load 45,29 = 27.071 / 597,7 s).
- `Latency` ≈ `elapsed` (response nhỏ, chênh lệch < 0,1 ms); `Connect` avg 0,01–0,16 ms (keep-alive) ⇒ AI không thể kết luận "chậm do mạng / kết nối".
- Error 0% ở **mọi** bài. Ở Stress, 25 mẫu `LP_2/LP_3` (401) và 25 mẫu `LP_4` (403) là **401/403 mong đợi**: assertion đánh dấu success=true. Nếu AI cộng chúng thành lỗi là sai.

## 3. Stress theo bậc (dùng để kiểm tra kết luận "gãy ở bao nhiêu VU")

| VU | 70 | 140 | 210 | 280 | 350 | 420 | 490 | 560 | 560 (hold) |
|---|---|---|---|---|---|---|---|---|---|
| req/s | 131 | 264 | 393 | 521 | 628 | **628** | 669 | 563 | 504 |
| p95 (ms) | 6 | 7 | 11 | 20 | 96 | 469 | 621 | 1.516 | 1.861 |

Bão hòa ở **420 VU**; mức ổn định tối đa (mọi label p95 < 500 ms) là **350 VU**; capacity khoảng 630–670 req/s; không bậc nào có lỗi hoặc p95 > 2 s. **Chỉ có `statistics.json` + 250 dòng mẫu thì không thể xác định được bậc gãy**, vì `statistics.json` gộp toàn bài. Nếu AI nêu một con số VU cụ thể, phải hỏi nó lấy từ đâu.

## 4. Sự thật trong code SUT (để phân loại đề xuất tối ưu)

| Điểm | Code | Hệ quả |
|---|---|---|
| Một kết nối `new sqlite3.Database(...)` duy nhất | database.js:5 | Mọi truy vấn tuần tự trên một connection; journal mặc định (DELETE), mỗi INSERT autocommit có fsync |
| Không có `PRAGMA` nào | toàn bộ | WAL chưa bật |
| `orders` không có index `user_id` | database.js:74–81 | `/my-orders` quét toàn bảng (81.365 dòng ở cuối Stress) |
| `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC`, không LIMIT | server.js:311–318 | Response tăng tuyến tính (Soak 30,6 KB) |
| Giỏ hàng `const userCarts = {}` trong RAM, **không xóa** sau checkout | server.js:14, 290–295, 297–309 | View_Cart phình to, RAM node tăng đều |
| Search: `` `... LIKE '%${searchQuery}%'` `` nối chuỗi | server.js:144 | SQL injection; index trên `name` **không** giúp được `LIKE '%kw%'` |
| Product detail theo `id` (PRIMARY KEY) | server.js:160 | Đã có index, không cần thêm |
| Login `SELECT * FROM users WHERE email = ?`, không có index email, bảng chỉ có 607 dòng | server.js:35 | Index email chỉ giúp rất ít ở quy mô này |
| Mật khẩu so sánh plaintext, không bcrypt | server.js:32–66 | Login **không** tốn CPU ⇒ không phải bottleneck CPU |
| Checkout tin `total_amount` từ client | server.js:299 | Lỗi nghiệp vụ / bảo mật, không phải hiệu năng |
| CPU node khi bão hòa: max 46% một core | `results/stress/node_resources.csv` | "Tăng CPU / cluster mode" không giải quyết đúng nút cổ chai (SQLite tuần tự) |
