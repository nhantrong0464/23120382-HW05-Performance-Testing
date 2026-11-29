# Kết quả STRESS chính thức: `23120382_Stress_20261127.jmx`

> Chạy 2026-11-29, 15:05:33–15:23:35 (giờ máy), non-GUI, `scripts/run_scenario.ps1 -Scenario Stress` với `HEAP=-Xms512m -Xmx1536m` (giảm từ 2 GB vì RAM trống trước khi chạy chỉ có 2,9 GB, xem §7).
> Trạng thái trước khi chạy: server khởi động lại (DB tự reset), seed 600 + 5 user (607 user), 0 đơn, 0 tài khoản bị khóa.
> Dữ liệu thô: `results/stress/23120382_Stress_20261127.jtl` (516.194 mẫu, 105,5 MB), `results/stress/html-report/`, `results/stress/node_resources.csv` (tiến trình node, mỗi 5 s), `results/stress/system_resources.csv` (**toàn máy**: CPU, Available MB, Pages/s, RAM của java, mỗi 5 s; script mới `scripts/monitor_system.ps1`), `results/stress/jmeter.log`.
> Số liệu tính bằng `scripts/analyze_jtl.py --buckets 120` (ground truth: `analysis/ground_truth_stress.md`).

## 1. Cấu hình

Concurrency Thread Group: 70 → **560 VU**, 8 bậc × 2 phút (bậc cuối giữ 4 phút: 2 phút của bậc + 2 phút hold), think 0,5–1,5 s, login lại mỗi 3 vòng, listener Aggregate Report. Cộng thêm 1 VU **Lockout Probe** chạy song song.

## 2. Kết quả theo bậc (mỗi bậc là một cửa sổ 120 s)

Mô hình (Little): tại bậc 70 VU đo được 1,876 req/s mỗi VU. Nếu SUT không giới hạn, throughput phải bằng 1,876 × VU.

| Bậc | VU | req/s đo | req/s mô hình | Đo / mô hình | Avg (ms) | p95 | p99 | Max | p95 Checkout | Err |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 70 | 131,3 | 131 | 100% | 2,2 | 6 | 11 | 171 | 9 | 0% |
| 2 | 140 | 263,6 | 263 | 100% | 2,9 | 7 | 16 | 327 | 11 | 0% |
| 3 | 210 | 392,5 | 394 | 100% | 4,7 | 11 | 40 | 338 | 16 | 0% |
| 4 | 280 | 520,7 | 525 | 99% | 7,2 | 20 | 76 | 379 | 29 | 0% |
| 5 | **350** | 627,8 | 657 | **96%** | 26,8 | **96** | 187 | 454 | 118 | 0% |
| 6 | **420** | **627,8** | 788 | **80%** | 138,1 | **469** | 668 | 1.086 | **534** | 0% |
| 7 | 490 | 669,1 (đỉnh) | 919 | 73% | 206,5 | 621 | 1.060 | 1.745 | 712 | 0% |
| 8 | 560 | 562,7 | 1.051 | 54% | 466,7 | 1.516 | 1.897 | 2.551 | 1.624 | 0% |
| hold | 560 | 503,9 | 1.051 | 48% | 585,2 | 1.861 | 2.571 | 3.618 | 1.926 | 0% |

Toàn bài: 516.094 mẫu (không tính probe), **0 lỗi**, 477 req/s, p95 1.005 ms, max 3.618 ms.

## 3. Điểm gãy (theo định nghĩa ở P1.4 §4.2)

| Tiêu chí | Bậc đầu tiên vi phạm | Ghi chú |
|---|---|---|
| Error > 5% | **không có** | 0 lỗi suốt bài, kể cả ở 560 VU. Timeout response 30 s không bị chạm (max 3,6 s) |
| p95 > 2.000 ms (theo bậc) | **không có** | Cao nhất 1.861 ms (hold). Các cửa sổ 15 s có p95 > 2 s đều trùng đợt paging của máy (§7) |
| **Throughput không tăng nữa** | **bậc 6 (420 VU)** | 350 → 420 VU (+20%) nhưng throughput giữ nguyên 627,8 req/s. Từ 490 VU trở đi throughput **giảm** (669 → 563 → 504) |

**Kết luận:**
- **Năng lực tối đa (capacity) ≈ 630–670 req/s**, tương đương khoảng 100–106 checkout/s.
- **Điểm gãy = 420 VU** (bão hòa). Vùng **suy giảm** bắt đầu từ 490–560 VU: nhiều VU hơn nhưng phục vụ được ít request hơn.
- **Mức ổn định tối đa** (error < 1% **và** p95 < 500 ms cho **mọi** label) = **350 VU**. Ở 420 VU, p95 tổng vẫn 469 ms nhưng `06_Checkout` lên 534 ms, nên không đạt.
- Kiểu gãy: **suy giảm từ từ, không sập**. SUT không trả lỗi mà xếp hàng: thời gian phản hồi tăng khoảng 20 lần (26 → 585 ms) trong khi throughput giảm. Với người dùng thật, đây là "hệ thống chậm" chứ không phải "hệ thống lỗi". Vì thế ngưỡng p95 quan trọng hơn ngưỡng error.

## 4. Nút cổ chai ở đâu?

| Bằng chứng | Giá trị | Suy ra |
|---|---|---|
| CPU node (% **một** core) khi bão hòa | avg 16–28%, max 46% | **Không** bị giới hạn bởi CPU (event loop Node chạy một luồng; nếu CPU là nút cổ chai thì phải chạm khoảng 100%) |
| CPU toàn máy | avg ≤ 17%, max 34% | Load generator (JMeter) không làm máy bão hòa |
| Phân vị theo label (cả bài) | Login p95 1.340, My_Orders 1.399, Search 1.240, Checkout 1.168, Product_Detail 799 · **Add_To_Cart 313, View_Cart 258** | Hai label **không chạm SQLite** (giỏ hàng nằm trong RAM) nhanh hơn 3–5 lần các label có truy vấn DB |
| Đọc cũng chậm như ghi | Search/Product_Detail (chỉ SELECT) chậm gần bằng Checkout (INSERT) | Mọi truy vấn đi qua **một kết nối sqlite3 duy nhất**, chạy tuần tự, không WAL. Lệnh đọc phải xếp hàng sau lệnh ghi có fsync |
| `07_My_Orders` | 15,4 KB/response trung bình, chậm nhất | Không phân trang, không có index `orders(user_id)`, và số đơn tăng liên tục (81.365 đơn cuối bài) |

⇒ Kết quả **xác nhận giả thuyết từ hiệu chuẩn**: nút cổ chai là **hàng đợi truy cập SQLite tuần tự (một kết nối, ghi có fsync)**, không phải CPU hay mạng. Đề xuất tối ưu cho Task 2: bật `PRAGMA journal_mode=WAL` + `synchronous=NORMAL`, thêm index `orders(user_id)`, phân trang `/orders/my-orders`, gom nhiều INSERT vào một transaction.

## 5. Lockout Probe (chạy song song với tải)

| Bước | Kỳ vọng | Kết quả |
|---|---|---|
| LP_1_Login_OK | 200 | 25/25 ✔ |
| LP_2_Wrong_1 | 401 | 25/25 ✔ |
| LP_3_Wrong_2 | 401 | 25/25 ✔ |
| LP_4_Login_Locked | 403 + "bị khóa" | 25/25 ✔ |

⇒ Cơ chế khóa tài khoản (FR-01) **vẫn đúng ngay cả khi SUT bão hòa**: không có lần khóa nào bị bỏ sót do race condition giữa các lệnh UPDATE `login_attempts`. Thời gian phản hồi của probe cũng tăng theo tải (LP_1 p95 1,4 s).

## 6. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| 560 VU ↔ 560 email khác nhau | ✔ |
| `01_Login` trả 403 (khóa ngoài ý muốn) | 0 ✔ ; user `perf_u*` bị khóa sau bài: 0 ✔ |
| **Số đơn trong DB = số checkout thành công** | **81.365 = 81.365** ✔ không mất lệnh ghi dù tải quá điểm gãy |
| Assertion đọc-sau-ghi (`07_My_Orders` chứa đơn vừa tạo) | 0 lỗi ✔ |

## 7. Hạn chế của lần chạy (ghi trung thực vào báo cáo)

1. **Máy thiếu RAM do một tiến trình ngoài bài test.** Trước khi chạy chỉ có 2,9 GB trống (tiêu chí P1.4: ≥ 5 GB). Tiến trình `fczf` (PID 50232, không có đường dẫn hay mô tả) giữ **5,9 GB private memory**, và Chrome được mở thêm trong lúc chạy. Trong bài, Available MB có lúc xuống **336–419 MB**, Pages/s có lúc lên **46.000–69.000**. JMeter (java) chỉ dùng tối đa **745 MB**, node tối đa **161 MB**, nên thiếu RAM **không phải do bài test**.
2. **Mức độ ảnh hưởng (đã kiểm tra, không đoán):**
   - Ở tải thấp (45–120 s), paging 19.000–47.000 pages/s nhưng p95 chỉ 4–10 ms ⇒ **không ảnh hưởng**.
   - Khi giữ 560 VU (840–1.080 s), p95 theo cửa sổ 15 s tương quan **r = 0,68** với pages/s. Các cửa sổ không có paging có p95 khoảng 1,1–1,2 s; cửa sổ có paging (960–1.005 s) có p95 1,8–2,6 s. Vì SQLite fsync dùng chung đĩa với pagefile, paging **làm nặng thêm** đúng nút cổ chai I/O.
   - ⇒ **Điểm bão hòa (420 VU, khoảng 630 req/s) và mức ổn định (350 VU) đáng tin**: chúng xảy ra trước các đợt paging nặng và lặp lại nhất quán qua các bậc. **Các con số ở bậc 8 và hold (p95 1,5–1,9 s, throughput giảm còn khoảng 504) có thể bị phóng đại** bởi paging.
   - Khuyến nghị: nếu còn thời gian, đóng `fczf` và Chrome rồi chạy lại để xác nhận bậc 8/hold.
3. JMeter và SUT chạy trên **cùng một máy** (giống Load). CPU toàn máy ≤ 34% nên không tranh chấp CPU đáng kể, nhưng có tranh chấp RAM và đĩa (mục 1–2).
4. Heap JMeter 1,5 GB thay vì 2 GB như P1.4. Java dùng tối đa 745 MB, nên không bị giới hạn bởi heap (jmeter.log không có OutOfMemory).

## 8. Hệ quả cho các kịch bản sau

- **Soak:** theo P1.4 §4.4, số VU = 75% × mức ổn định tối đa = 0,75 × 350 ≈ **260 VU** (giá trị khởi điểm cũ là 150 VU). Cần cân nhắc: dữ liệu tích lũy (giỏ hàng, lịch sử đơn) tăng nhanh hơn khi VU nhiều hơn, nên 260 VU trong 12 phút có thể chạm điểm gãy **do tích lũy dữ liệu** chứ không do tải. Đó chính là thứ Soak cần phát hiện. Quyết định cuối cùng: sinh viên.
- **Spike:** đỉnh 300 VU (20 + 280) nằm **dưới** điểm bão hòa 420 VU. Spike sẽ kiểm tra khả năng **hấp thụ tăng đột ngột** (300 VU xuất hiện trong 10 s), không phải vượt năng lực ổn định.

## 9. Bằng chứng còn thiếu (sinh viên)

- [ ] Ảnh hoặc video có **JMeter + resource monitor cùng khung** (lần chạy này AI chạy ẩn nên không có cửa sổ JMeter)
- [ ] Ảnh HTML dashboard `results/stress/html-report/index.html`: Response Times Over Time, Transactions per Second, Active Threads Over Time (thấy rõ đoạn đi ngang sau 420 VU)
- [ ] Kiểm tra `fczf` là tiến trình gì (nếu không rõ nguồn gốc, nên quét virus)
