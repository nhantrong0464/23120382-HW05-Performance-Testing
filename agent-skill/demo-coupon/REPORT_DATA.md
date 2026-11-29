# Bao cao hieu nang nhom endpoint: Coupon

> Sinh tu dong boi perf-test-skill/make_report.py tu .jtl tho. Nhom ma giam gia: user dang nhap -> xem danh sach ma (GET /api/coupons) -> ap ma cho gio hang (POST /api/apply-coupon, nhieu case hop le/khong hop le) -> neu ap thanh cong thi ghi nhan luot dung (POST /api/coupon-usage).
> Moi so lieu la DO DAC; phan nhan dinh/ket luan phai do nguoi viet va duyet.

## 23120382_Load_20261129

Tong so mau: 3004 (bo 30 s dau -> xet 2696). VU toi da: 30.

| Label | N | Err % | Avg | p50 | p90 | p95 | p99 | Max | req/s | KB/resp |
|---|---|---|---|---|---|---|---|---|---|---|
| 01_Login | 318 | 0.00 | 1.7 | 2 | 2 | 3 | 4 | 19 | 2.2 | 0.63 |
| 02_List_Coupons | 950 | 0.00 | 1.5 | 1 | 2 | 2 | 3 | 8 | 6.5 | 0.85 |
| 03_Apply_Coupon | 951 | 24.92 | 1.4 | 1 | 2 | 2 | 3 | 4 | 6.5 | 0.37 |
| 04_Record_Usage | 477 | 0.00 | 4.6 | 4 | 7 | 8 | 8 | 22 | 3.2 | 0.29 |
| **TOTAL** | 2696 | 8.79 | 2.0 | 2 | 4 | 7 | 8 | 22 | 18.3 | 0.56 |

Chuoi thoi gian (cua so 60 s, toan bai):

| Giay | VU max | N | req/s | Err % | Avg | p95 | p99 |
|---|---|---|---|---|---|---|---|
| 0-60 | 30 | 853 | 14.2 | 8.32 | 2.2 | 7 | 8 |
| 60-120 | 30 | 1088 | 18.1 | 8.92 | 2.0 | 7 | 8 |
| 120-180 | 30 | 1063 | 17.7 | 8.94 | 2.0 | 7 | 8 |

Phan loai loi (toan bai): 263 mau loi.

| Label | Loai | Case (CSV) | So mau |
|---|---|---|---|
| 03_Apply_Coupon | vi pham nghiep vu (assertion Groovy) | percent_ok | 132 |
| 03_Apply_Coupon | sai ma phan hoi: nhan 400 | boundary_eq_min | 131 |

Vi du thong diep loi:

- *vi pham nghiep vu (assertion Groovy)*: `BUSINESS: case=percent_ok code=SAVE10 total=500000 discount=-4500000 final=5000000`
- *sai ma phan hoi: nhan 400*: `Ma phan hoi khac 200`

## 23120382_Stress_20261129

Tong so mau: 87201 (bo 30 s dau -> xet 85021). VU toi da: 300.

| Label | N | Err % | Avg | p50 | p90 | p95 | p99 | Max | req/s | KB/resp |
|---|---|---|---|---|---|---|---|---|---|---|
| 01_Login | 10125 | 0.00 | 4.2 | 2 | 7 | 11 | 34 | 296 | 30.6 | 0.64 |
| 02_List_Coupons | 30035 | 0.00 | 3.7 | 2 | 6 | 10 | 33 | 297 | 90.6 | 0.85 |
| 03_Apply_Coupon | 29952 | 25.00 | 2.7 | 1 | 4 | 7 | 27 | 282 | 90.4 | 0.37 |
| 04_Record_Usage | 14909 | 0.00 | 4.4 | 3 | 7 | 10 | 25 | 291 | 45.2 | 0.29 |
| **TOTAL** | 85021 | 8.81 | 3.5 | 2 | 6 | 9 | 30 | 297 | 256.5 | 0.56 |

Chuoi thoi gian (cua so 60 s, toan bai):

| Giay | VU max | N | req/s | Err % | Avg | p95 | p99 |
|---|---|---|---|---|---|---|---|
| 0-60 | 120 | 4360 | 72.7 | 8.76 | 2.3 | 4 | 10 |
| 60-120 | 180 | 8712 | 145.2 | 8.69 | 2.3 | 4 | 8 |
| 120-180 | 240 | 13090 | 218.2 | 8.80 | 1.8 | 3 | 5 |
| 180-240 | 300 | 17453 | 290.9 | 8.81 | 2.5 | 6 | 13 |
| 240-300 | 300 | 21636 | 360.6 | 8.75 | 4.4 | 12 | 31 |
| 300-360 | 300 | 21631 | 360.5 | 8.88 | 5.1 | 19 | 52 |
| 360-420 | 300 | 319 | 5.3 | 10.66 | 6.0 | 25 | 65 |

Phan loai loi (toan bai): 7676 mau loi.

| Label | Loai | Case (CSV) | So mau |
|---|---|---|---|
| 03_Apply_Coupon | sai ma phan hoi: nhan 400 | boundary_eq_min | 3839 |
| 03_Apply_Coupon | vi pham nghiep vu (assertion Groovy) | percent_ok | 3837 |

Vi du thong diep loi:

- *sai ma phan hoi: nhan 400*: `Ma phan hoi khac 200`
- *vi pham nghiep vu (assertion Groovy)*: `BUSINESS: case=percent_ok code=SAVE10 total=500000 discount=-4500000 final=5000000`

## 23120382_Spike_20261129

Tong so mau: 14214 (bo 30 s dau -> xet 13905). VU toi da: 200.

| Label | N | Err % | Avg | p50 | p90 | p95 | p99 | Max | req/s | KB/resp |
|---|---|---|---|---|---|---|---|---|---|---|
| 01_Login | 1711 | 0.00 | 3.3 | 3 | 5 | 5 | 7 | 31 | 7.8 | 0.64 |
| 02_List_Coupons | 4916 | 0.00 | 2.9 | 3 | 4 | 5 | 7 | 61 | 22.1 | 0.85 |
| 03_Apply_Coupon | 4850 | 24.97 | 2.5 | 2 | 4 | 4 | 6 | 59 | 21.9 | 0.37 |
| 04_Record_Usage | 2428 | 0.00 | 4.3 | 3 | 7 | 8 | 11 | 42 | 11.0 | 0.29 |
| **TOTAL** | 13905 | 8.71 | 3.1 | 3 | 5 | 6 | 9 | 61 | 62.6 | 0.56 |

Chuoi thoi gian (cua so 60 s, toan bai):

| Giay | VU max | N | req/s | Err % | Avg | p95 | p99 |
|---|---|---|---|---|---|---|---|
| 0-60 | 88 | 708 | 11.8 | 8.19 | 3.1 | 7 | 11 |
| 60-120 | 200 | 11934 | 198.9 | 8.72 | 3.2 | 6 | 9 |
| 120-180 | 10 | 713 | 11.9 | 8.98 | 2.4 | 7 | 9 |
| 180-240 | 10 | 722 | 12.0 | 8.73 | 2.4 | 7 | 9 |
| 240-300 | 10 | 137 | 2.3 | 8.03 | 2.4 | 7 | 8 |

Phan loai loi (toan bai): 1237 mau loi.

| Label | Loai | Case (CSV) | So mau |
|---|---|---|---|
| 03_Apply_Coupon | vi pham nghiep vu (assertion Groovy) | percent_ok | 623 |
| 03_Apply_Coupon | sai ma phan hoi: nhan 400 | boundary_eq_min | 614 |

Vi du thong diep loi:

- *vi pham nghiep vu (assertion Groovy)*: `BUSINESS: case=percent_ok code=SAVE10 total=500000 discount=-4500000 final=5000000`
- *sai ma phan hoi: nhan 400*: `Ma phan hoi khac 200`

## Doi chieu nguong SLO (de xuat trong workflow.json, NGUOI phai duyet lai)

Err ha tang = 5xx / timeout / khong phan hoi (loi hieu nang, so voi nguong). Loi chuc nang = sai ma so voi spec hoac vi pham nghiep vu: BUG cua SUT, bao cao rieng, KHONG dung de danh gia SLO hieu nang.

| Kich ban | Nhom | Label | p95 (ms) | Nguong p95 | Err ha tang % | Nguong err | Loi chuc nang % | Ket qua hieu nang |
|---|---|---|---|---|---|---|---|---|
| 23120382_Load_20261129 | auth | 01_Login | 3 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Load_20261129 | read | 02_List_Coupons | 2 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Load_20261129 | read | 03_Apply_Coupon | 2 | 100 | 0.00 | 0.1 | 24.92 | DAT |
| 23120382_Load_20261129 | transactional | 04_Record_Usage | 8 | 200 | 0.00 | 0.5 | 0.00 | DAT |
| 23120382_Stress_20261129 | auth | 01_Login | 11 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Stress_20261129 | read | 02_List_Coupons | 10 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Stress_20261129 | read | 03_Apply_Coupon | 7 | 100 | 0.00 | 0.1 | 25.00 | DAT |
| 23120382_Stress_20261129 | transactional | 04_Record_Usage | 10 | 200 | 0.00 | 0.5 | 0.00 | DAT |
| 23120382_Spike_20261129 | auth | 01_Login | 5 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Spike_20261129 | read | 02_List_Coupons | 5 | 100 | 0.00 | 0.1 | 0.00 | DAT |
| 23120382_Spike_20261129 | read | 03_Apply_Coupon | 4 | 100 | 0.00 | 0.1 | 24.97 | DAT |
| 23120382_Spike_20261129 | transactional | 04_Record_Usage | 8 | 200 | 0.00 | 0.5 | 0.00 | DAT |
