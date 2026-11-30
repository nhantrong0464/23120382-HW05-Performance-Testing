# Bug & performance issue: EShop SUT (HW05, MSSV 23120382)

> Mỗi mục là một GitHub Issue trên repo này (#1–#10). Ảnh chụp từng issue: `bugs/screenshots/issue_<số>.png`, danh sách: `bugs/screenshots/issues_list.png`.
> Môi trường: EShop backend commit `85af3ba` (eshop-sut), Node v22.23.2, Windows 11 (`DESKTOP-H61AH5R`), http://localhost:3000, DB reset trước mỗi lần chạy.
> Số liệu hiệu năng lấy từ **workflow v2** (Account & Orders, `test-plans/*_20261130.jmx`).

| Mã | Tiêu đề issue | Loại | Mức độ | Issue |
|---|---|---|---|---|
| P1 | Throughput bão hòa ~1.650 req/s (1.260 VU) do SQLite một kết nối, không bật WAL | performance | Cao | [#1](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/1) |
| P2 | `/api/orders/my-orders` không phân trang, không có index `user_id` | performance (rủi ro, từ code) | Trung bình | [#2](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/2) |
| P3 | Giỏ hàng không bị xóa sau checkout: RAM và response `/api/cart` tăng không giới hạn | bug + performance | Trung bình | [#3](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/3) |
| P4 | Mỗi lần login thành công đều UPDATE `users` (ghi thừa) | performance | Thấp | [#4](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/4) |
| C1 | Coupon loại phần trăm cho giảm giá âm: khách trả gấp 10 lần | bug nghiệp vụ | **Nghiêm trọng** | [#5](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/5) |
| C2 | Coupon: đơn đúng bằng giá trị tối thiểu bị từ chối (`>` thay vì `>=`) | bug | Trung bình | [#6](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/6) |
| B1 | Lockout cộng 2 mỗi lần sai, khóa 180 s (spec: 3 lần, 30 s) | bug | Trung bình | [#7](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/7) |
| B2 | Login và `GET /api/users/me` trả về mật khẩu plaintext | security | Cao | [#8](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/8) |
| B6 | SQL injection ở `GET /api/products?search=` | security | Cao | [#9](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/9) |
| C3 | `GET /api/coupons` (spec: chỉ Admin) cho mọi user đã đăng nhập | security | Trung bình | [#10](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/10) |

Bug khác tìm thấy khi đọc code (chưa tạo issue riêng): `PUT /api/users/me` cho phép tự nâng quyền bằng trường `role`; `GET /api/orders/:id` không cần token; `PUT /orders/:id/cancel` cho hủy cả đơn đang giao. Chi tiết: `docs/02_workflow_design.md` §5.

---

## P1. Throughput bão hòa ~1.650 req/s do SQLite một kết nối, không WAL

- **Bước:** chạy `test-plans/23120382_Stress_20261130.jmx` (210 → 1.680 VU, 8 bậc × 2 phút, think 0,5–1,5 s).
- **Mong đợi:** throughput tăng theo số VU cho đến khi CPU hoặc mạng bão hòa.
- **Thực tế:** 1.481 req/s ở 840 VU → 1.618 ở 1.050 → **1.650 ở 1.260 VU (+2% cho +20% VU)** → đi ngang rồi giảm (1.603 req/s khi giữ 1.680 VU). p95 từ 293 ms (840 VU) lên 918 ms. **CPU node chỉ 38–45% một core.** 0 lỗi, nghĩa là hệ thống xếp hàng.
- **Phân tích:** `database.js:5` mở **một** kết nối `sqlite3`, không có PRAGMA (journal DELETE, `synchronous=FULL`), nên mọi lệnh đọc và ghi đều tuần tự. Bước chậm nhất luôn là `07_Cancel_Order` (SELECT + UPDATE + fsync). Các bước chỉ đọc cũng lên p95 khoảng 700 ms vì phải chờ cùng hàng đợi.
- **Đề xuất:** `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;`
- **Bằng chứng:** `analysis/stress_result.md`, `results/stress/`.

## P2. `/my-orders` không phân trang, không có index

- **Code:** `server.js:311-318` chạy `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC`, không có LIMIT. `database.js:74-81` không tạo index nào trên `orders`.
- **Hệ quả dự kiến:** mỗi request phải quét toàn bảng `orders`, và response tăng tuyến tính theo số đơn của user. Sau bài Stress v2, bảng `orders` có **235.773 dòng**.
- **Ghi chú:** workflow v2 không gọi endpoint này (xem đơn bằng `GET /api/orders/:id`, là khóa chính). Rủi ro này được nêu từ đọc code và từ một lần chạy thăm dò ban đầu.
- **Đề xuất:** `LIMIT/OFFSET` + `CREATE INDEX idx_orders_user ON orders(user_id, id DESC)`.

## P3. Giỏ hàng không bị xóa sau checkout

- **Bước:** login → `POST /api/cart` → `POST /api/checkout` → `GET /api/cart`.
- **Mong đợi:** giỏ rỗng sau checkout. **Thực tế:** giỏ vẫn giữ mọi sản phẩm cũ.
- **Code:** `server.js:14` (`userCarts = {}` nằm trong RAM), `:297-309` (checkout không xóa giỏ).
- **Hệ quả:** RAM tiến trình node và kích thước response `/api/cart` tăng không giới hạn theo số lần mua.

## P4. Login thành công nào cũng ghi DB

- **Code:** `server.js:47-50` chạy `UPDATE users SET login_attempts = 0` cả khi giá trị đã bằng 0.
- **Số liệu v2:** Stress có khoảng 73 login/s, tức khoảng 73 lệnh ghi thừa mỗi giây, tranh hàng đợi với checkout (khoảng 219/s), hủy đơn và cập nhật hồ sơ.

## C1. Coupon phần trăm cho giảm giá âm (khách trả gấp 10 lần)

```powershell
Invoke-RestMethod -Method Post http://localhost:3000/api/apply-coupon -ContentType 'application/json' `
  -Body '{"code":"SAVE10","total_amount":500000}'
```
- **Mong đợi:** `discount_amount = 50000`, `final_amount = 450000`. **Thực tế:** `discount_amount = -4500000`, `final_amount = 5000000`.
- **Code:** nhánh `type === "percent"`: `Math.floor(total_amount * (1 - coupon.discount_value))`, với `discount_value = 10`.
- **Bằng chứng:** `agent-skill/demo-coupon/REPORT_DATA.md`. Case `percent_ok` sai 100% số lần.

## C2. Đơn bằng đúng giá trị tối thiểu bị từ chối

- `{"code":"BIGBUY","total_amount":500000}` (min 500.000) trả **400** "chưa đủ giá trị tối thiểu". Mong đợi 200. Code: `if (total_amount > coupon.min_order_amount)`.

## B1. Lockout sai spec

- Sai 2 lần là bị khóa, khóa 180 s. Sau khi hết khóa, chỉ cần sai 1 lần là bị khóa lại, vì bộ đếm không được reset. Chi tiết: `docs/03b_lockout_assertions.md`.
- Smoke v2 (`evidence/smoke-v2/02_negative_wrong_password_2VU.jtl`): 401 → 403 ngay sau lần sai thứ 2.

## B2 / B6 / C3. Bảo mật

- **B2:** `POST /api/login` và `GET /api/users/me` trả `password` dạng plaintext. Workflow v2 gọi `GET /api/users/me` mỗi vòng, nên mật khẩu bị gửi trên mạng hàng trăm nghìn lần trong một bài Stress.
- **B6:** `search` được nối thẳng vào chuỗi SQL (`server.js:144`). Từ khóa chứa `'` trả lỗi 500 dạng HTML.
- **C3:** `GET /api/coupons` chỉ có `authenticateToken`; user thường nhận đủ danh sách mã.
