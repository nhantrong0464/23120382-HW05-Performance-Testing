# Kết quả STRESS chính thức, workflow v2: `23120382_Stress_20261130.jmx`

> **Lượt chính thức (mở rộng):** 2026-11-30, 19:49–20:08 (giờ máy), `scripts/run_all_v2.ps1 -Scenarios Stress -SeedN 1700`, heap JMeter 2,5 GB.
> Trạng thái trước khi chạy: DB reset (journal DELETE), seed **1.700** + 5 user, 0 đơn, 0 tài khoản bị khóa, RAM trống 6.345 MB.
> Dữ liệu thô: `results/stress/23120382_Stress_20261130.jtl` (1.462.329 mẫu), `html-report/`, `node_resources.csv` (đủ 222 mẫu), `system_resources.csv`, `jmeter.log`.
> **Lượt thăm dò trước đó** (19:23–19:42, đỉnh 560 VU): `results/stress/*_560VU.*`. Lượt này không tìm thấy điểm gãy, nên phải mở rộng (§1).
> Số liệu: `scripts/analyze_jtl.py --buckets 120` → `analysis/ground_truth_stress.md`.

## 1. Vì sao phải mở rộng lên 1.680 VU

Plan ban đầu dùng tham số thiết kế ở P1.4 (70 → 560 VU, 8 bậc × 2 phút). Kết quả lượt 560 VU: throughput tăng gần tuyến tính đến **1.167 req/s (96% mô hình)**, p95 chỉ 83–98 ms, 0 lỗi, tức **chưa gãy**. Nguyên nhân là workflow v2 tương đối nhẹ:
- không có giỏ hàng và lịch sử đơn phình to;
- xem đơn theo khóa chính;
- kết nối HTTP được giữ qua các vòng (`httpclient.reset_state_on_thread_group_iteration=false`).

⇒ Tăng `target` lên **1.680 VU** (8 bậc × 210 VU, mỗi bậc 2 phút, giữ thêm 2 phút), giữ nguyên think-time 0,5–1,5 s. Plan được sinh lại từ `workflow_v2.json` với giá trị mặc định mới.

## 2. Kết quả theo bậc (cửa sổ 120 s)

Mô hình (Little): 2,16 req/s mỗi VU (`docs/02_workflow_design.md` §4).

| VU | req/s đo | Mô hình | Đo / mô hình | Avg (ms) | p95 | p99 | p95 cao nhất (label) | CPU node (% 1 core, avg) | Lỗi |
|---|---|---|---|---|---|---|---|---|---|
| 210 | 450,3 | 454 | 99% | 4,1 | 8 | 70 | Cancel 13 | 7 | 0 |
| 420 | 888,6 | 907 | 98% | 10,2 | 44 | 142 | Cancel 94 | 13 | 0 |
| 630 | 1.227,3 | 1.361 | **90%** | 50,2 | 169 | 260 | Cancel 276 | 19 | 0 |
| **840** | 1.481,1 | 1.814 | 82% | 104,4 | **293** | 500 | Cancel **449** | 24 | 0 |
| 1.050 | 1.617,9 | 2.268 | 71% | 187,6 | 348 | 477 | Cancel **526** | 30 | 0 |
| **1.260** | **1.649,8** | 2.722 | 61% | 301,0 | 526 | 698 | Cancel 748 | 38 | 0 |
| 1.470 | 1.647,1 | 3.175 | 52% | 430,0 | 784 | 1.045 | Cancel 1.129 | 40 | 0 |
| 1.680 | 1.616,3 | 3.629 | 45% | 577,6 | 899 | 1.122 | Cancel 1.290 | 45 | 0 |
| 1.680 (giữ) | 1.602,8 | 3.629 | 44% | 584,8 | 918 | 1.160 | Cancel 1.301 | 44 | 0 |

Toàn bài: **1.462.229 mẫu workflow, 0 lỗi**, throughput trung bình 1.352,6 req/s, p95 756 ms, max 1.772 ms.

## 3. Điểm gãy

| Tiêu chí (P1.4) | Bậc đầu tiên vi phạm |
|---|---|
| Lỗi > 5% | Không có (0 lỗi đến 1.680 VU) |
| p95 > 2.000 ms | Không có (cao nhất 1.301 ms, ở `07_Cancel_Order`) |
| **Throughput ngừng tăng** | **1.260 VU**: 1.050 → 1.260 VU (+20%) nhưng throughput chỉ +2% (1.618 → 1.650). Từ 1.470 VU đi ngang rồi **giảm** (1.616 → 1.603) |

**Kết luận:**
- **Capacity khoảng 1.650 req/s.** Điểm gãy (bão hòa) ở **1.260 VU**.
- **Mức ổn định tối đa** (mọi label p95 < 500 ms) = **840 VU** (khoảng 1.481 req/s). Ở 1.050 VU, `07_Cancel_Order` lên 526 ms.
- **Điểm "knee"** (throughput bắt đầu dưới 90% mô hình): khoảng 630–840 VU.
- **Kiểu gãy:** suy giảm từ từ, không lỗi. SUT xếp hàng thay vì từ chối request.

## 4. Nút cổ chai

| Bằng chứng | Giá trị | Suy ra |
|---|---|---|
| CPU node khi bão hòa | 38–45% một core (max 51%) | **Không** phải CPU |
| Bước chậm nhất ở mọi bậc | `07_Cancel_Order` (SELECT + UPDATE + fsync), p95 cao hơn các bước khác khoảng 1,5 lần | Bước có **2 truy vấn**, trong đó một lệnh ghi |
| Các bước chỉ đọc (Categories, Order Detail) | Cũng lên p95 663–744 ms khi bão hòa | Đọc phải **xếp hàng chung** với ghi trên một kết nối SQLite |
| RAM node | 91 → 191 MB, tăng theo số kết nối đồng thời | Không có dấu hiệu rò rỉ (xem Soak) |
| Toàn máy | RAM trống ≥ 4.149 MB, paging tối đa 806 pages/s, CPU máy ≤ 13% | **Lần đo sạch**, không bị nhiễu bởi máy |

⇒ Nút cổ chai là **hàng đợi truy cập SQLite tuần tự**: một kết nối, journal DELETE, fsync ở mỗi lệnh ghi. Workflow có khoảng 1,87 lệnh ghi mỗi vòng và không đọc dữ liệu tích lũy theo user, nên capacity đạt khoảng 1.650 req/s.

## 5. Lockout probe

| Bước | Kỳ vọng | Kết quả |
|---|---|---|
| LP_1 → LP_4 | 200 → 401 → 401 → 403 + "bị khóa" | **25/25** chu kỳ đúng, ngay cả khi SUT bão hòa |

Sau bài có `locked=5` trong DB: đó là 5 tài khoản probe bị khóa ở chu kỳ cuối, đúng thiết kế.

## 6. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| **Số đơn trong DB = số lần mua thành công** | **235.773 = 235.773** ✔ |
| **Số đơn `canceled` = số lần hủy thành công** | **78.371 = 78.371** ✔ |
| Đọc sau ghi (`06_Order_Detail`, `08_Verify_Canceled`) | 0 lỗi ✔ |
| Mỗi VU một user (1.680 VU) | ✔ không có login 403 ngoài probe |

## 7. Lượt thăm dò 70 → 560 VU (để tham khảo)

| VU | 70 | 140 | 210 | 280 | 350 | 420 | 490 | 560 | giữ |
|---|---|---|---|---|---|---|---|---|---|
| req/s | 150 | 300 | 452 | 596 | 727 | 896 | 1.035 | 1.168 | 1.165 |
| p95 (ms) | 7 | 5 | 6 | 19 | 52 | 23 | 48 | 83 | 98 |

0 lỗi / 779.005 mẫu; probe 26/26. Ở cùng mức VU, kết quả khớp với lượt mở rộng (ví dụ 420 VU: 896 so với 889 req/s).

**[SV]** Ảnh Aggregate Report + Task Manager (từ video); HTML: Transactions per Second (đi ngang từ 1.260 VU), Response Times Over Time.
