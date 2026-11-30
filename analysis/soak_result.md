# Kết quả SOAK chính thức, workflow v2: plan `23120382_Load_20261130.jmx` (chế độ Soak)

> Chạy 2026-11-30, 20:09–20:22 (giờ máy), `scripts/run_all_v2.ps1 -Scenarios Soak -SoakThreads 630 -SeedN 1700`.
> Tham số: `-Jthreads=630 -Jduration=720 -Jthink_offset=500 -Jthink_random=1000` (ramp-up 60 s).
> Trạng thái trước khi chạy: DB reset, seed 1.700 + 5 user, 0 đơn, 0 tài khoản bị khóa, RAM trống 6.138 MB.
> Dữ liệu thô: `results/soak/23120382_Load_20261130_Soak.jtl` (854.598 mẫu sau ramp-up), `html-report/`, `node_resources.csv` (148 mẫu), `system_resources.csv`.
> Số liệu: `scripts/analyze_jtl.py --skip-first 60 --buckets 60` → `analysis/ground_truth_soak.md`.

## 1. Vì sao 630 VU

630 = 75% × **840 VU**, là mức ổn định tối đa của Stress v2 (`analysis/stress_result.md` §3). Think-time 0,5–1,5 s, giống Stress. Ở Stress, bậc 630 VU cho 1.227 req/s (90% mô hình).

## 2. Kết quả tổng (60–720 s)

| Chỉ số | Giá trị | Tiêu chí | Đạt? |
|---|---|---|---|
| Mẫu / lỗi | 854.598 / **0** | < 1% | ✔ |
| **Throughput** | **1.296 req/s**; mọi phút nằm trong 1.282–1.300 | ổn định | ✔ |
| p95 / p99 tổng | **119 / 222 ms** | p95 < 500 ms | ✔ |
| p95 cao nhất | `07_Cancel_Order` 213 ms | < 500 ms | ✔ |
| Max | 696 ms | | |

## 3. Có suy giảm theo thời gian không? **Không.**

| Phút | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| req/s | 1.298 | 1.299 | 1.293 | 1.298 | 1.297 | 1.299 | 1.300 | 1.291 | 1.296 | 1.292 | 1.282 |
| p95 (ms) | 120 | 110 | 126 | 117 | 120 | 115 | 113 | 122 | 114 | 126 | 114 |
| p95 Buy_Now | 146 | 136 | 153 | 145 | 147 | 148 | 143 | 151 | 147 | 155 | 133 |

- p95 dao động quanh **khoảng 118 ms ± 8** suốt 11 phút, **không có xu hướng tăng**. Throughput không đổi (phút cuối thấp hơn khoảng 1% vì JMeter dừng thread khi hết `duration`).
- Kích thước response **không đổi** (KB/resp như ở Load). Workflow v2 không đọc dữ liệu tích lũy theo user: xem đơn theo khóa chính, không dùng giỏ hàng.
- Bảng `orders` tăng lên **144.343 dòng** cuối bài mà `GET /api/orders/:id` vẫn không chậm đi, vì tra theo khóa chính.

## 4. Tài nguyên backend (`node_resources.csv`)

| Cửa sổ | CPU node (% 1 core) avg / max | WorkingSet avg / max (MB) | Private max (MB) | Handles |
|---|---|---|---|---|
| 0–2' | 11,9 / 21,5 | 102 / 121 | 133 | 843 |
| 2–4' | 17,4 / 24,3 | 122 / 124 | 134 | 843 |
| 4–6' | 17,3 / 23,0 | 123 / 126 | 137 | 843 |
| 6–8' | 17,7 / 22,4 | 125 / 126 | 138 | 844 |
| 8–10' | 18,1 / 25,2 | 126 / 127 | 138 | 843 |
| 10–12' | 19,4 / 23,3 | 127 / **128** | **138** | 843 |

- **Memory ceiling: 128 MB WorkingSet / 138 MB private.** Sau khi khởi động xong (từ phút 2), WorkingSet chỉ tăng khoảng **0,6 MB/phút** (122 → 127 MB trong 8 phút), private tăng khoảng 0,5 MB/phút. Handles cố định ở 843. ⇒ **Không có dấu hiệu rò rỉ đáng kể** trong 12 phút.
- CPU node khoảng 17–19% một core ở 1.296 req/s. Toàn máy: RAM trống ≥ 4.828 MB, paging ≤ 259 pages/s, CPU máy ≤ 13% ⇒ **lần đo sạch**.

## 5. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| **Số đơn trong DB = số lần mua thành công** | **144.343 = 144.343** ✔ |
| **Số đơn `canceled` = số lần hủy thành công** | **48.045 = 48.045** ✔ |
| 630 VU ↔ 630 user, không bị khóa | ✔ (`locked=0` sau bài) |

## 6. Ngưỡng chịu đựng (endurance threshold)

| Chỉ số | Giá trị |
|---|---|
| **Max stable RPS** (Soak 12 phút, 0 lỗi, không suy giảm) | **1.296 req/s** ở 630 VU |
| Max stable RPS (Stress, mọi label p95 < 500 ms) | 1.481 req/s ở 840 VU |
| Capacity (Stress, bão hòa) | khoảng 1.650 req/s ở 1.260 VU |
| **p95** | **119 ms** (ổn định 110–126 ms) |
| **Memory ceiling (node)** | **128 MB WS / 138 MB private** |
| **Error** | **0%** |

**Kết luận:** ở 75% mức ổn định tối đa, hệ thống **chịu đựng ổn định trong 12 phút**, không suy giảm và không rò rỉ đáng kể. **Hạn chế:** 12 phút là ngắn so với soak thực tế (≥ 1 giờ). Bảng `orders` tăng khoảng 12.000 dòng/phút, nên một bài soak dài hơn cần theo dõi kích thước file DB và thời gian checkpoint của SQLite.

**[SV]** Ảnh HTML: Response Times Over Time (đường phẳng), Transactions per Second; biểu đồ RAM node.
