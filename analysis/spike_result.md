# Kết quả SPIKE chính thức, workflow v2: `23120382_Spike_20261130.jmx`

> Chạy 2026-11-30, 19:42–19:48 (giờ máy), non-GUI, `scripts/run_all_v2.ps1`.
> Trạng thái trước khi chạy: DB reset (journal DELETE), seed 600 + 5 user, 0 đơn, 0 tài khoản bị khóa, RAM trống 6.852 MB.
> Dữ liệu thô: `results/spike/23120382_Spike_20261130.jtl` (55.594 mẫu), `results/spike/html-report/`, `results/spike/node_resources.csv` (đủ 75 mẫu), `results/spike/system_resources.csv`.
> Số liệu: `scripts/analyze_jtl.py --buckets 10` và `--window` → `analysis/ground_truth_spike.md`.

## 1. Cấu hình

Ultimate Thread Group: nền **20 VU** (ramp 20 s, giữ 340 s) + spike **+280 VU** (đỉnh **300**) bắt đầu ở giây 120, ramp **10 s**, giữ 60 s, tắt 5 s. Think 0,5–1,5 s. Listener **View Results Tree** (chỉ lỗi).

## 2. Kết quả theo pha

| Pha | Giây | VU | req/s | Mô hình (2,16 × VU) | Avg | p95 | p99 | p95 Buy_Now | Lỗi |
|---|---|---|---|---|---|---|---|---|---|
| Trước spike | 0–120 | 20 | 41,1 (ổn định 42–44) | 43 | 1,8 | **5** | 10 | 9 | 0 |
| Đang tăng | 120–130 | 20 → 300 | 468,6 | – | 2,7 | 6 | 28 | 7 | 0 |
| **Đỉnh** | 130–190 | 300 | **636,3** | 648 (**98%**) | 4,7 | **9** | **92** | 11 | 0 |
| Tắt spike | 190–200 | 300 → 20 | 85,5 | – | 3,2 | 6 | 78 | 8 | 0 |
| Sau spike | 200–260 | 20 | 43,7 | 43 | 1,5 | **4** | 7 | 7 | 0 |
| Cuối bài | 260–380 | 20 | 42,3 | 43 | 1,5 | 4 | 7 | 7 | 0 |

Toàn bài: **55.594 mẫu, 0 lỗi**, p95 8 ms, max 368 ms.

## 3. Đánh giá

| Chỉ số | Kết quả |
|---|---|
| Lỗi trong cửa sổ spike | **0** ✔ |
| p95 lúc đỉnh | 9 ms (nền 5 ms, gấp khoảng 1,8 lần) ✔ |
| Throughput lúc đỉnh | 98% mô hình ⇒ SUT **hấp thụ trọn** đợt tăng 15 lần ✔ |
| **Thời gian hồi phục** (p95 về mức nền ±20%) | Cửa sổ 10 s đầu sau khi tắt spike: p95 6 ms; từ giây 200: 4 ms ⇒ **≤ 10–20 s** ✔ |
| Đuôi phân phối | p99 lên 65–93 ms trong khi giữ đỉnh; riêng cửa sổ 180–190 s có p95 26 ms, p99 159 ms (ngay trước khi tắt) |
| Tài nguyên | CPU node tối đa **11,5% một core**, RAM node tối đa 93 MB; RAM trống của máy ≥ 5.559 MB |

## 4. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| **Số đơn trong DB = số lần mua thành công** | **8.888 = 8.888** ✔ |
| **Số đơn `canceled` trong DB = số lần hủy thành công** | **2.933 = 2.933** ✔ |
| Đọc sau ghi (`06_Order_Detail`, `08_Verify_Canceled`) | 0 lỗi ✔ |

## 5. Kết luận

**ĐẠT**: SUT chịu được tăng tải đột ngột 20 → 300 VU trong 10 s, không lỗi, p95 chỉ từ 5 lên 9 ms, hồi phục trong ≤ 10–20 s. Ở workflow v2, 300 VU chỉ dùng khoảng 11% một core, còn rất xa điểm bão hòa (xem Stress).

**[SV]** Ảnh View Results Tree (trống, vì không có lỗi) + Active Threads / Response Times Over Time; ảnh JMeter + Task Manager từ video.
