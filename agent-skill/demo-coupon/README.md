# Demo perf-test-skill: nhóm endpoint **Coupon** (EShop)

| Endpoint | Nhóm | Ghi chú khi đọc code (`server.js`) |
|---|---|---|
| `POST /api/login` | auth | Cần token cho 2 endpoint coupon có auth |
| `GET /api/coupons` | read | Spec ghi "Dành cho Admin", nhưng code chỉ có `authenticateToken`, **không kiểm tra role** ⇒ user thường cũng xem được mọi mã |
| `POST /api/apply-coupon` | read (SELECT, không ghi) | **Không cần auth**. Percent: `discount = floor(total * (1 - discount_value))`, mà `discount_value` lưu dạng số nguyên (10 = 10%) ⇒ discount **âm**. Điều kiện `total_amount > min_order_amount` dùng `>` thay vì `>=` |
| `POST /api/coupon-usage` | transactional (INSERT) | Không kiểm tra `coupon_id` có tồn tại, không kiểm tra giới hạn số lần dùng |

**Case dữ liệu** (`data/coupon_cases.csv`, cột `expect` lấy theo **spec / ý nghĩa nghiệp vụ**, không theo code hiện tại):

| case | code | total | expect | Lý do |
|---|---|---|---|---|
| fixed_ok, fixed_ok_2 | BIGBUY (−50k, min 500k) | 600k / 900k | 200 | hợp lệ |
| vip_ok | VIP100 (−100k, min 300k) | 400k | 200 | hợp lệ |
| percent_ok | SAVE10 (10%, min 300k) | 500k | 200 | hợp lệ. Assertion nghiệp vụ kiểm tra `final = total − discount`, `0 ≤ final ≤ total` |
| below_min | SAVE10 | 100k | 400 | chưa đủ tối thiểu |
| expired | EXPIRED | 200k | 400 | mã hết hạn (2020) |
| unknown_code | NOPE99 | 300k | 404 | mã không tồn tại |
| boundary_eq_min | BIGBUY | **500k = min** | 200 | "tối thiểu 500k" nghĩa là ≥ 500k phải được áp dụng |

Chạy lại toàn bộ demo: xem `RUN_LOG.md`.
