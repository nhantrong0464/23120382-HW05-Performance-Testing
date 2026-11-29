# Ground truth tu .jtl tho

- File: 23120382_Stress_20261127_wal.jtl
- Tong mau trong file: 609126 | Mau duoc xet: 609126 (cua so [0s, het) tinh tu mau dau tien; da LOAI label LP_*)
- Don vi: ms (cot `elapsed`), throughput = req/s; phan vi = nearest-rank (nhu JMeter)

## Theo label

| Label | N | Err | Err% | Avg | Min | Med | p90 | p95 | p95 (linear) | p99 | Max | Latency avg | Connect avg | req/s | KB/resp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01_Login | 36855 | 4151 | 11.26% | 92.0 | 0 | 22 | 297 | 379 | 379.0 | 512 | 798 | 89.6 | 4.46 | 34.10 | 0.82 |
| 02_Search_Products | 95605 | 2793 | 2.92% | 95.0 | 0 | 20 | 310 | 385 | 385.0 | 516 | 812 | 94.4 | 1.29 | 88.56 | 0.45 |
| 03_Product_Detail | 95574 | 1565 | 1.64% | 90.6 | 0 | 19 | 295 | 370 | 370.0 | 499 | 788 | 90.2 | 0.48 | 88.48 | 0.48 |
| 04_Add_To_Cart | 95411 | 1565 | 1.64% | 36.1 | 0 | 7 | 116 | 160 | 160.0 | 247 | 497 | 35.9 | 0.28 | 88.37 | 0.31 |
| 05_View_Cart | 95281 | 845 | 0.89% | 26.3 | 0 | 5 | 81 | 122 | 122.0 | 203 | 372 | 26.1 | 0.19 | 88.37 | 7.22 |
| 06_Checkout | 95272 | 1565 | 1.64% | 91.3 | 0 | 19 | 296 | 370 | 370.0 | 500 | 789 | 91.2 | 0.16 | 88.33 | 0.33 |
| 07_My_Orders | 95128 | 1565 | 1.65% | 98.1 | 0 | 25 | 309 | 378 | 378.0 | 509 | 783 | 98.0 | 0.12 | 88.29 | 16.99 |
| **TOTAL** | 609126 | 14049 | 2.31% | 74.1 | 0 | 14 | 256 | 338 | 338.0 | 475 | 812 | 73.7 | 0.67 | 563.55 | 4.08 |

## Mau loi (label, responseCode)

| Label | Code | So mau |
|---|---|---|
| 01_Login | Non HTTP response code: java.net.BindException | 4151 |
| 02_Search_Products | Non HTTP response code: java.net.BindException | 2793 |
| 03_Product_Detail | Non HTTP response code: java.net.BindException | 1565 |
| 07_My_Orders | 200 | 1068 |
| 06_Checkout | 400 | 1048 |
| 04_Add_To_Cart | Non HTTP response code: java.net.BindException | 888 |
| 05_View_Cart | Non HTTP response code: java.net.BindException | 845 |
| 04_Add_To_Cart | 400 | 677 |
| 06_Checkout | Non HTTP response code: java.net.BindException | 517 |
| 07_My_Orders | Non HTTP response code: java.net.BindException | 497 |

failureMessage pho bien:

- (11256) `Response was null`
- (1725) `Response khong phai JSON (co the la trang loi HTML 500)`
- (1068) `Don NOT_FOUND vua checkout khong xuat hien trong /api/orders/my-orders (read-after-write)`

## Chuoi thoi gian (cua so 120 s)

| Giay | allThreads max (ca probe) | N | req/s | Err% | Avg | p95 | p99 | Max | p95 Checkout |
|---|---|---|---|---|---|---|---|---|---|
| 0-120 | 141 | 15911 | 132.6 | 0.00% | 0.9 | 2 | 3 | 34 | 2 |
| 120-240 | 211 | 31792 | 264.9 | 0.00% | 0.9 | 2 | 2 | 9 | 2 |
| 240-360 | 281 | 47520 | 396.0 | 0.00% | 1.6 | 4 | 7 | 37 | 5 |
| 360-480 | 351 | 63080 | 525.7 | 0.00% | 3.2 | 8 | 15 | 59 | 8 |
| 480-600 | 351 | 78549 | 654.6 | 0.00% | 5.9 | 21 | 49 | 118 | 22 |
| 600-720 | 491 | 88662 | 738.9 | 0.00% | 37.6 | 136 | 214 | 578 | 147 |
| 720-840 | 561 | 94711 | 789.3 | 0.00% | 91.9 | 346 | 520 | 812 | 390 |
| 840-960 | 561 | 101681 | 847.3 | 13.82% | 109.4 | 307 | 433 | 698 | 344 |
| 960-1080 | 561 | 87037 | 725.3 | 0.00% | 243.4 | 463 | 576 | 798 | 485 |
| 1080-1200 | 183 | 183 | 1.5 | 0.00% | 4.4 | 15 | 97 | 109 | 14 |
