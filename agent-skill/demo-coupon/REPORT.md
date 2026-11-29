# Demo perf-test-skill: nhóm endpoint Coupon, kết quả

> Chạy 2026-11-29, 16:35–16:49 (giờ máy) bằng `run_all.ps1`. Mỗi kịch bản: restart server (DB tự reset), seed 320 user `cpn_u*`, JMeter non-GUI, monitor node mỗi 5 s.
> Số liệu: `REPORT_DATA.md` (sinh bởi `make_report.py` từ .jtl thô). Dữ liệu thô: `results/{Load,Stress,Spike}/`.
> RAM trống trước khi chạy khoảng 2,3 GB, thấp hơn mức khuyến nghị (§5).

## 1. Cấu hình (`workflow.json`)

Workflow: `01_Login` (mỗi 3 vòng) → `02_List_Coupons` → `03_Apply_Coupon` (8 case CSV) → `04_Record_Usage` (chỉ khi áp mã thành công).

| Kịch bản | Tải | Think | Thời gian |
|---|---|---|---|
| Load | 30 VU, ramp 30 s | 1–3 s | 180 s |
| Stress | Concurrency 60 → 300 VU, 5 bậc × 1 phút, giữ thêm 1 phút | 0,5–1,5 s | 6 phút |
| Spike | baseline 10 VU; giây 60 thêm 190 VU trong 5 s, giữ 45 s | 0,5–1,5 s | khoảng 4,5 phút |

## 2. Kết quả hiệu năng

| Kịch bản | Throughput (sau ramp) | p95 tổng | p95 cao nhất (label) | Lỗi hạ tầng | Đối chiếu mô hình (Little) |
|---|---|---|---|---|---|
| Load | 18,3 req/s | 7 ms | Record_Usage 8 ms | **0** | Mô hình khoảng 19 req/s ✔ |
| Stress | **360,5 req/s ở 300 VU** | 9 ms (toàn bài) | Login 11 ms | **0** | Mô hình khoảng 380 req/s (95%) ✔ |
| Spike | 198,9 req/s lúc đỉnh 200 VU | 6 ms | Record_Usage 8 ms | **0** | – |

- **Stress, chưa tìm thấy điểm gãy đến 300 VU:** throughput tăng tuyến tính theo từng bậc (72,7 → 145,2 → 218,2 → 290,9 → 360,6 req/s). Tuy vậy **p95 tăng dần ở 2 phút cuối khi giữ 300 VU** (cửa sổ 60 s: 6 → 12 → 19 → 25 ms), trong khi throughput đi ngang ở 360 req/s đúng như mô hình. Đây là dấu hiệu sớm của hàng đợi: nhóm Coupon có một lệnh INSERT (`coupon_usage`, khoảng 45 lần ghi/s) chạy trên cùng một kết nối SQLite. *Nguyên nhân chưa được kiểm chứng.* Muốn tìm điểm gãy cần target ≥ 500 VU (seed ≥ 520 user).
- **Spike:** đỉnh 200 VU không làm p95 tăng (6 ms so với baseline 7 ms). Hệ thống hồi phục ngay.
- **Tài nguyên node** (`results/*/node_resources.csv`): CPU tối đa 8% một core (Stress), WorkingSet tối đa 94 MB. Không phải nút cổ chai.
- **So với workflow chính của HW05** (giỏ hàng/checkout bão hòa ở 420 VU, khoảng 630 req/s): nhóm Coupon nhẹ hơn nhiều, vì 2/4 bước chỉ SELECT trên bảng 4 dòng và response nhỏ (0,3–0,9 KB) không tăng theo thời gian.

## 3. Bug tìm được (lỗi chức năng, tách khỏi SLO hiệu năng)

| # | Bug | Bằng chứng | Mức độ |
|---|---|---|---|
| C1 | Mã **phần trăm** tính sai: `discount = floor(total × (1 − discount_value))` với `discount_value = 10` (nghĩa là 10%) ⇒ discount **âm** | Case `percent_ok`, 100% số lần (Load 132, Stress 3.837, Spike 623 mẫu): `total=500000 discount=-4500000 final=5000000`. Khách phải trả **gấp 10 lần** | **Nghiêm trọng** (tiền) |
| C2 | Điều kiện tối thiểu dùng `>` thay vì `>=` | Case `boundary_eq_min` (BIGBUY, đơn đúng 500.000 = mức tối thiểu): nhận **400** thay vì 200 ở 100% số lần | Trung bình |
| C3 | `GET /api/coupons` ghi "Dành cho Admin" nhưng **không kiểm tra role** | `02_List_Coupons` gọi bằng user thường (`cpn_u*`) trả **200** cùng toàn bộ mã (assertion `$[0].code` đạt 100%) | Trung bình (lộ thông tin) |
| C4 | `POST /api/apply-coupon` không cần đăng nhập; `POST /api/coupon-usage` không kiểm tra `coupon_id` tồn tại hay giới hạn số lần dùng | Đọc code `server.js:363`, `:444-455` (plan không kiểm thử trực tiếp) | Thấp–trung bình |

Assertion được đặt theo **spec / ý nghĩa nghiệp vụ** (`coupon_cases.csv`, cột `expect`), không theo hành vi hiện tại của code. Vì vậy C1 và C2 lộ ra ngay từ bước smoke (CHECKPOINT 2).

## 4. SLO

Ngưỡng đề xuất trong `workflow.json` (auth/read p95 ≤ 100 ms, transactional ≤ 200 ms; lỗi hạ tầng ≤ 0,1% / 0,5%): **ĐẠT ở cả 3 kịch bản, mọi label** (bảng cuối `REPORT_DATA.md`). `03_Apply_Coupon` có khoảng 25% lỗi chức năng, gồm 2/8 case (C1, C2), báo cáo riêng.

## 5. Hạn chế

1. RAM trống khoảng 2,3 GB khi chạy (khuyến nghị ≥ 5 GB). Không quan sát thấy lỗi hay độ trễ bất thường, nhưng không có số liệu paging cho lần chạy này.
2. Stress chỉ đến 300 VU, giới hạn bởi số user seed và thời gian demo. Chưa xác định được capacity của nhóm Coupon.
3. `apply-coupon` không gửi `user_id`, nên nhánh đếm `coupon_usage` (truy vấn `COUNT(*)` **không có index**, bảng tăng theo số lần ghi) **không được kiểm thử**. Nhánh này có khả năng chậm dần theo thời gian, giống `/my-orders` ở HW05. Nên bổ sung case có `user_id` với dữ liệu reset theo từng VU.
4. JMeter và SUT chạy chung một máy.
