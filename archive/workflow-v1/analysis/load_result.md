# Kết quả LOAD chính thức: `23120382_Load_20261127.jmx`

> Chạy 2026-11-27, 19:14–19:24 (giờ máy), non-GUI, `scripts/run_scenario.ps1 -Scenario Load`.
> Trạng thái trước khi chạy: server khởi động lại (PID 114160, DB tự reset), seed 600 + 5 user, 0 đơn hàng, 0 tài khoản bị khóa, RAM trống 5,2 GB.
> Dữ liệu thô: `results/load/23120382_Load_20261127.jtl` (27.071 mẫu, 4,07 MB), `results/load/html-report/`, `results/load/node_resources.csv` (120 mẫu, mỗi 5 s), `results/load/jmeter.log`.
> Số liệu tính bằng `scripts/analyze_jtl.py` (ground truth: `analysis/ground_truth_load.md`, đã bỏ 60 s ramp-up).

## 1. Cấu hình

50 VU · ramp-up 60 s · 600 s · think 1–3 s (4 điểm, gồm cả trước login) · login lại mỗi 3 vòng · listener Summary Report.

## 2. Kết quả tổng (giai đoạn ổn định 60–600 s)

| Chỉ số | Giá trị | Tiêu chí (P1.4) | Đạt? |
|---|---|---|---|
| Số mẫu | 25.575 (toàn bài 27.071) | – | |
| **Error** | **0 / 27.071 (0,00%)** | < 1% | ✔ |
| **Throughput** | **47,6 req/s** (toàn bài 45,3 req/s) | lý thuyết 47–53 req/s | ✔ khớp mô hình (§4) |
| Avg / Median | 1,3 ms / 1 ms | – | |
| **p95 / p99 (TOTAL)** | **4 ms / 7 ms** | p95 < 500 ms | ✔ |
| Max | 72 ms (1 mẫu `06_Checkout` ở phút thứ 2) | – | |
| p95 cao nhất theo label | `06_Checkout` = **8 ms** | < 500 ms | ✔ |

## 3. Theo label (60–600 s)

| Label | N | Avg | p90 | p95 | p99 | Max | KB/resp | Nhận xét |
|---|---|---|---|---|---|---|---|---|
| 01_Login | 1.346 | 1,4 | 2 | 2 | 4 | 64 | 0,63 | ≈ 1/3 số vòng, đúng thiết kế login lại mỗi 3 vòng |
| 02_Search_Products | 4.036 | 0,5 | 1 | 1 | 2 | 21 | 0,40 | |
| 03_Product_Detail | 4.037 | 1,0 | 2 | 2 | 3 | 10 | 0,45 | |
| 04_Add_To_Cart | 4.042 | 0,9 | 1 | 2 | 2 | 3 | 0,29 | |
| 05_View_Cart | 4.042 | 0,4 | 1 | 1 | 1 | 2 | 3,34 | Kích thước tăng dần (§5) |
| **06_Checkout** | 4.036 | **4,0** | 7 | **8** | 10 | **72** | 0,31 | **Chậm nhất**: bước duy nhất có INSERT + fsync mỗi vòng |
| 07_My_Orders | 4.036 | 1,1 | 2 | 2 | 3 | 5 | 7,51 | Kích thước tăng dần (§5) |

Chuỗi thời gian 60 s: throughput 47,2–48,1 req/s, p95 = 4 ms ở mọi cửa sổ ⇒ **ổn định suốt bài**. Cửa sổ cuối (540–600 s) 45,4 req/s là do JMeter dừng thread khi hết `duration` (vòng dở dang bị cắt), **không phải** suy giảm.

## 4. Đối chiếu với mô hình tải (P1.4 §2, đã điều chỉnh sau lỗi A2)

Một vòng ≈ 3 × 2 s think + (1/3) × 2 s think trước login ≈ 6,67 s, với 6,33 request ⇒ ≈ 0,95 req/s mỗi VU. 50 VU × 0,95 ≈ **47,5 req/s**. Đo được **47,6 req/s**: mô hình đúng, SUT **không** là yếu tố giới hạn (định luật Little: thời gian phản hồi ~1 ms là không đáng kể so với think-time).

## 5. Quan sát hiệu năng (dữ liệu tích lũy)

Avg và KB/response theo cửa sổ 2 phút (toàn bài):

| Label | 0–2' | 2–4' | 4–6' | 6–8' | 8–10' |
|---|---|---|---|---|---|
| 05_View_Cart | 0,5 ms / 0,8 KB | 0,4 / 1,8 | 0,4 / 3,1 | 0,4 / 4,3 | 0,4 ms / **5,5 KB** |
| 07_My_Orders | 1,0 ms / 1,4 KB | 1,0 / 3,9 | 1,1 / 6,8 | 1,2 / 9,7 | 1,2 ms / **12,6 KB** |

- Kích thước response **tăng tuyến tính** theo số vòng: giỏ không bị xóa (B3) và lịch sử đơn không phân trang. Ở mức Load, latency **chưa** bị ảnh hưởng (0,4 và 1,2 ms). Hiệu chuẩn cho thấy khi tích lũy nhiều (823 KB) thì `07_My_Orders` lên tới 20 ms ⇒ đây là **rủi ro cho Soak** (12 phút, 150 VU).
- Mỗi user checkout 80–92 lần (median 85) trong 10 phút ⇒ giỏ có khoảng 85 dòng, khoảng 85 đơn.

## 6. Tài nguyên backend (`node_resources.csv`)

| Chỉ số | Giá trị |
|---|---|
| CPU node (% **một** core) | avg **0,67%**, max **1,9%** (Task Manager hiện "00") |
| CPU node (% toàn máy, 16 luồng) | avg ≈ 0,04% |
| WorkingSet | 55 MB lúc khởi động → ~91 MB sau ramp-up → **max 97,2 MB** → 78 MB cuối bài (GC) |
| Private bytes max | 107 MB |
| Handles / Threads | 283 / 12–14 (ổn định) |

## 7. Kiểm tra tính toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| 50 VU ↔ 50 user khác nhau, không VU nào đổi user | ✔ |
| `01_Login` có 403 (bị khóa ngoài ý muốn) | 0 ✔ |
| **Số đơn trong DB sau khi chạy = số checkout thành công trong .jtl** | **4.250 = 4.250** ✔ không mất lệnh ghi |
| Assertion đọc-sau-ghi (`07_My_Orders` chứa đơn vừa tạo) | 0 lỗi ✔ |

## 8. Kết luận Load

- **ĐẠT**: 0% lỗi, p95 tổng 4 ms, p95 cao nhất (checkout) 8 ms, throughput khớp mô hình. Tại 50 VU, SUT dùng **< 2% của một core** và khoảng 100 MB RAM ⇒ còn rất nhiều dư địa. Load **không** phải nơi tìm giới hạn; việc đó dành cho Stress.
- Phát hiện cần theo dõi: kích thước response của `05_View_Cart` / `07_My_Orders` tăng tuyến tính theo thời gian sử dụng (liên quan bug B3 và thiếu phân trang).

## 9. Bằng chứng còn thiếu (sinh viên)

- [ ] Ảnh có **JMeter + resource monitor cùng khung** (đã có `load_01`, `load_02` nhưng chưa có JMeter trong khung)
- [ ] Ảnh HTML dashboard (`results/load/html-report/index.html`): Statistics, Response Times Over Time
- [ ] dxdiag
