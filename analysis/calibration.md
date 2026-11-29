# Hiệu chuẩn (P1.4 §3): kết quả và điều chỉnh tham số Stress

> Ngày 2026-11-27, máy DESKTOP-H61AH5R, RAM trống trước khi chạy: 5,1 GB. Mỗi lần chạy đều bắt đầu từ DB sạch: khởi động lại `node server.js` (server **tự reset DB khi khởi động**), sau đó `seed_data.js`.
> Dữ liệu thô: `results/load/23120382_Load_20261127_calib1.jtl`, `..._calib20.jtl`, `node_resources_calib*.csv`. Số liệu chi tiết: `analysis/calibration_calib1.md`, `analysis/calibration_calib20.md` (sinh bằng `scripts/analyze_jtl.py`).

## 1. Hai lần chạy

| Lần | Cấu hình | Mẫu | Lỗi | Throughput (0–20/30 s đầu → cuối) | Avg toàn bài | p95 toàn bài | CPU node (% một core) | RAM node |
|---|---|---|---|---|---|---|---|---|
| calib1 | 1 VU, think 0, 120 s | 35.543 | 0 | 452 → 197 req/s | 3,0 ms | 15 ms | ≤ 25% | 70 → 108 MB |
| calib20 | 20 VU, think 0, 120 s | 118.960 | 0 | **1.460** → 755 req/s | 19,9 ms | 52 ms | **18–33%** | 95 → 140 MB |

## 2. Phát hiện

### 2.1 Hiệu năng suy giảm theo lượng dữ liệu tích lũy (phát hiện hiệu năng thật)

Chạy calib1 với **1 VU, tải không đổi**, nhưng throughput vẫn giảm 56% trong 2 phút. Avg theo từng cửa sổ 30 s:

| Label | 0–30 s | 30–60 s | 60–90 s | 90–120 s | Nguyên nhân |
|---|---|---|---|---|---|
| `07_My_Orders` | 5,7 ms / **171 KB** | 11,3 ms / 461 KB | 17,2 ms / 664 KB | 19,8 ms / **823 KB** | Trả **toàn bộ** lịch sử đơn, không phân trang. `orders.user_id` không có index nên mỗi lần gọi phải quét toàn bảng |
| `05_View_Cart` | 1,0 ms / 73 KB | 1,7 ms / 195 KB | 2,5 ms / 281 KB | 2,8 ms / **348 KB** | Giỏ hàng trong RAM không bao giờ được xóa (B3) |
| `06_Checkout` | 3,0 ms | 2,7 ms | 2,9 ms | 2,9 ms | Ổn định: INSERT không phụ thuộc kích thước bảng |
| `03`, `04` | ~0,5 ms | ~0,45 | ~0,46 | ~0,43 | Ổn định |

⇒ Đề xuất cho Task 2: thêm index `orders(user_id)` và phân trang cho `/api/orders/my-orders`. Đây là các tối ưu **feasible** có số liệu chứng minh.

⚠ Calib1 **phóng đại** mức tích lũy trên mỗi user: một user chạy 5.612 vòng trong 2 phút. Trong Load thật (think 1–3 s), mỗi user chỉ chạy khoảng 95 vòng trong 10 phút.

### 2.2 Nút cổ chai **không phải CPU của node**

- Giả định ở P1.4 §1: node một luồng, nên CPU là trần. **Sai.** Ở calib20, node chỉ dùng 18–33% của một core trong khi latency tăng gấp khoảng 7 lần so với calib1.
- Các bước có **ghi** DB chậm nhất: `01_Login` 32,6 ms và `06_Checkout` 32,7 ms (so với 1,8 ms và 2,9 ms khi chỉ có 1 VU). Ở 20 VU có khoảng 52 login/s cộng 157 checkout/s, tức **khoảng 209 lệnh ghi/s**, tất cả đi qua **một connection SQLite** ở chế độ rollback journal (mỗi lần commit phải fsync). Các lệnh đọc (`03_Product_Detail` tăng từ 0,5 lên 12 ms) cũng phải xếp hàng sau.
- ⇒ Giả thuyết [S, cần thêm bằng chứng ở Stress]: **trần thông lượng bị giới hạn bởi ghi tuần tự vào SQLite**. Đây là cơ sở để thử **WAL** ở Task 2.
- ⇒ Công thức `X_max ≈ X₂₀ / %CPU` ở P1.4 §3 **không dùng được**. Thay bằng throughput đo trực tiếp: **~1.460 req/s khi dữ liệu sạch, ~750 req/s sau khoảng 19.000 đơn**.
- Giới hạn: chưa đo CPU của JMeter. Một phần độ trễ có thể đến từ phía client. Đây là vòng lặp đóng (closed-loop): 20 VU ≈ 1.000 req/s × 20 ms (định luật Little), khớp với số đo.

## 3. Tính lại mức VU làm SUT bão hòa cho Stress

Think-time của Stress là 0,5–1,5 s (trung bình 1 s), với 3 điểm think mỗi vòng cộng 1/3 think trước login, tức khoảng **3,33 s/vòng**. Mỗi vòng có 6,33 request, nên mỗi VU tạo **khoảng 1,9 req/s**.

| Trần throughput giả định | VU_sat ≈ X / 1,9 |
|---|---|
| 1.460 req/s (dữ liệu sạch) | ~770 VU |
| 750 req/s (sau ~19.000 đơn) | ~395 VU |

Trong Stress, bảng `orders` sẽ tăng lên vài chục nghìn dòng, nên trần thực tế sẽ ở **mức thấp**, khoảng 350–450 VU.

**Kế hoạch cũ** (đỉnh 350 VU ≈ 665 req/s) **có nguy cơ không chạm tới điểm gãy**.

## 4. Điều chỉnh (áp dụng vào `scripts/derive_jmx.py` → sinh lại plan Stress)

| Tham số | Cũ | **Mới** | Lý do |
|---|---|---|---|
| Target | 350 | **560** | Để VU_sat ước tính (~395) rơi vào **bậc 5–6/8**, có cả vùng trước và sau điểm gãy |
| Steps | 7 (mỗi bậc 50 VU) | **8 (mỗi bậc 70 VU)** | |
| Ramp-up | 14 phút | **16 phút** (2 phút/bậc) | Giữ 2 phút mỗi bậc để mỗi bậc có đủ mẫu tính p95 |
| Hold | 2 phút | 2 phút | 560 VU chạy từ phút 14 đến 18 |
| Tổng thời gian | ~16 phút | **~18 phút** | |
| Tải lý thuyết ở đỉnh | ~665 req/s | **~1.060 req/s** | |
| `probe_duration` | 900 s | **1.020 s** (60 s trễ + 1.020 = 1.080 s = 18 phút) | Khớp tổng thời gian |
| `users.csv` | 400 | **600** (`seed_data.js --n 600`) | ≥ 560 thread |

Tất cả vẫn đổi được bằng `-Jtarget= -Jsteps= -Jrampup= -Jhold=` nếu cần chỉnh tiếp sau lần chạy Stress đầu tiên.
