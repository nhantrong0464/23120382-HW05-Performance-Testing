# Bug & performance issue: EShop SUT (HW05, MSSV 23120382)

> Mỗi mục dưới đây viết sẵn theo dạng GitHub Issue: tiêu đề, môi trường, bước tái hiện, kết quả mong đợi / thực tế, bằng chứng.
> Đã tạo GitHub Issues #1–#10 (2026-11-29). **[SV]** Chụp ảnh từng issue, lưu vào `bugs/screenshots/<mã>.png`.
> Môi trường chung: EShop backend commit `85af3ba` (eshop-sut), Node v22.23.2, Windows 11, http://localhost:3000, DB reset (restart server).

| Mã | Tiêu đề issue | Loại | Mức độ | Link issue |
|---|---|---|---|---|
| P1 | Throughput bão hòa ở ~630 req/s (420 VU) do SQLite một kết nối, không bật WAL | performance | Cao | [#1](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/1) |
| P2 | `/api/orders/my-orders` không phân trang, không có index `user_id`: độ trễ tăng theo số đơn | performance | Trung bình | [#2](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/2) |
| P3 | Giỏ hàng không bị xóa sau checkout: RAM và response `/api/cart` tăng không giới hạn | bug + performance | Trung bình | [#3](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/3) |
| P4 | Login thành công nào cũng UPDATE `users` (ghi thừa, tranh khóa với checkout) | performance | Thấp | [#4](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/4) |
| C1 | Coupon loại phần trăm cho giảm giá âm: khách phải trả gấp 10 lần | bug nghiệp vụ | **Nghiêm trọng** | [#5](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/5) |
| C2 | Coupon: đơn đúng bằng giá trị tối thiểu bị từ chối (`>` thay vì `>=`) | bug | Trung bình | [#6](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/6) |
| B1 | Lockout cộng 2 mỗi lần sai, khóa 180 s (spec: 3 lần, 30 s) | bug | Trung bình | [#7](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/7) |
| B2 | Response login trả về mật khẩu plaintext | security | Cao | [#8](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/8) |
| B6 | SQL injection ở `GET /api/products?search=` | security | Cao | [#9](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/9) |
| C3 | `GET /api/coupons` (spec: chỉ Admin) cho mọi user đã đăng nhập | security | Trung bình | [#10](https://github.com/nhantrong0464/23120382-HW05-Performance-Testing/issues/10) |

---

## P1. Throughput bão hòa ở ~630 req/s do SQLite một kết nối, không WAL

- **Bước:** chạy `test-plans/23120382_Stress_20261127.jmx` (70 → 560 VU, 8 bậc × 2 phút, think 0,5–1,5 s).
- **Mong đợi:** throughput tăng theo số VU cho đến khi CPU hoặc mạng bão hòa.
- **Thực tế:** throughput 628 req/s ở 350 VU, **giữ nguyên** 628 req/s ở 420 VU, rồi giảm (563 ở 560 VU). p95 từ 96 ms lên 1.861 ms. CPU node chỉ tối đa 46% một core.
- **Phân tích:** `database.js:5` mở một kết nối `sqlite3`, không có `PRAGMA` nào (journal DELETE, `synchronous=FULL`). Label không chạm DB có p95 thấp hơn 3–5 lần label có DB.
- **Đề xuất:** `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;`
- **Bằng chứng:** `analysis/stress_result.md` §2–4, `results/stress/`.

## P2. `/my-orders` không phân trang, không có index

- **Bước:** Soak 260 VU, 12 phút (`analysis/soak_result.md`).
- **Thực tế:** response `07_My_Orders` từ 2,6 KB lên 30,6 KB; p95 từ 5 lên 40 ms; CPU node cho mỗi request tăng khoảng 3,9 lần.
- **Code:** `server.js:311-318` chạy `SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC` (không LIMIT); `database.js:74-81` không có index.
- **Đề xuất:** `LIMIT/OFFSET` + `CREATE INDEX idx_orders_user ON orders(user_id, id DESC)`.

## P3. Giỏ hàng không bị xóa sau checkout

- **Bước:** login → `POST /api/cart` → `POST /api/checkout` → `GET /api/cart`.
- **Mong đợi:** giỏ rỗng sau checkout.
- **Thực tế:** giỏ vẫn giữ mọi sản phẩm cũ. Ở Soak, response trung bình tăng từ 1,2 lên 12,9 KB và RAM node tăng khoảng +1,8 MB/phút.
- **Code:** `server.js:14` (`userCarts = {}`), `:297-309` (không reset).

## P4. Login thành công nào cũng ghi DB

- **Code:** `server.js:47-50` UPDATE `login_attempts = 0` cả khi giá trị đã bằng 0. Ở Stress có khoảng 25 login/s, tức khoảng 25 lệnh ghi thừa mỗi giây.

## C1. Coupon phần trăm cho giảm giá âm (khách trả gấp 10 lần)

```powershell
Invoke-RestMethod -Method Post http://localhost:3000/api/apply-coupon -ContentType 'application/json' `
  -Body '{"code":"SAVE10","total_amount":500000}'
```

- **Mong đợi:** `discount_amount = 50000`, `final_amount = 450000`.
- **Thực tế:** `discount_amount = -4500000`, `final_amount = 5000000`.
- **Code:** `server.js` (nhánh `type === "percent"`): `Math.floor(total_amount * (1 - coupon.discount_value))` với `discount_value = 10`.
- **Bằng chứng:** `agent-skill/demo-coupon/REPORT_DATA.md`. Case `percent_ok` sai 100% số lần (Stress: 3.837 mẫu).

## C2. Đơn bằng đúng giá trị tối thiểu bị từ chối

- **Body:** `{"code":"BIGBUY","total_amount":500000}` (min 500.000) → **400** "chưa đủ giá trị tối thiểu". Mong đợi 200.
- **Code:** `if (total_amount > coupon.min_order_amount)`.

## B1. Lockout sai spec

Sai 2 lần là đã bị khóa, thời gian khóa 180 s. Sau khi hết khóa, chỉ cần sai 1 lần là bị khóa lại, vì bộ đếm không reset. Chi tiết: `docs/03b_lockout_assertions.md`.

## B2 / B6 / C3. Bảo mật

- **B2:** `POST /api/login` trả `user.password`.
- **B6:** `search` được nối thẳng vào chuỗi SQL (`server.js:144`). Từ khóa chứa `'` trả lỗi 500 dạng HTML.
- **C3:** `GET /api/coupons` chỉ có `authenticateToken`; user thường (`cpn_u*`) nhận đủ danh sách mã.
