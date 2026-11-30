# Thiết kế workflow E2E: **v2 "Account & Orders"** (2026-11-30)

> **Lựa chọn workflow:** đề yêu cầu *"no two members may test the same workflow"*. Workflow này được chọn sau khi đối chiếu với workflow của thành viên khác trong nhóm (`Login → Search → Detail → Add to Cart → Checkout`), xem §2.
> **Nguồn sinh plan:** `test-plans/workflow_v2.json` → `scripts/build_plans_v2.py` (dùng `gen_jmx.py` của Agent Skill và gắn probe khóa tài khoản từ `scripts/derive_jmx.py`).

## 1. Luồng

```
(Login* -> Profile -> Categories -> Browse -> Buy Now -> Order Detail -> Cancel Order** -> Verify Canceled** -> Update Profile***)
```
\* mỗi 3 vòng hoặc khi chưa có token · \*\* khoảng 1/3 số vòng (cờ `cancelFlag` trong CSV) · \*\*\* mỗi 5 vòng (`iter % 5 == 4`)

| # | Label | Endpoint | Nhóm | Think trước bước | Trích xuất / assertion |
|---|---|---|---|---|---|
| 0 | `00_Load_User` | (1 lần/VU) | – | – | Lấy 1 dòng `users.csv` (Once Only, All threads, dừng thread khi hết dòng) |
| 1 | `01_Login` | `POST /api/login` | auth | ✔ (chống vòng lặp nóng) | `token`, `userId`; 200, `$.token` tồn tại, `$.user.email == ${email}`; lỗi → **Start Next Thread Loop** |
| 2 | `02_View_Profile` | `GET /api/users/me` | auth | – | 200, `$.email == ${email}` (xác thực token tương ứng đúng người) |
| 3 | `03_List_Categories` | `GET /api/categories` | read | – | `categoryId` = id **ngẫu nhiên** (`$[*].id`, match 0); `$[0].name` tồn tại |
| 4 | `04_Browse_Products` | `GET /api/products` | read | ✔ | Groovy: chọn ngẫu nhiên một sản phẩm thuộc `categoryId`, `total = price × qty`. Không chọn được → lỗi → vòng sau |
| 5 | `05_Buy_Now` | `POST /api/checkout` | transactional | ✔ | Body `{total_amount, shipping_address}`; `orderId` phải là số; lỗi → vòng sau |
| 6 | `06_Order_Detail` | `GET /api/orders/${orderId}` | read | – | **Đọc sau ghi:** `status == pending`, `total_amount == ${total}`, `user_id == ${userId}` |
| 7 | `07_Cancel_Order` | `PUT /api/orders/${orderId}/cancel` | transactional | ✔ | Chỉ khi `cancelFlag == 1`; `$.message` đúng |
| 8 | `08_Verify_Canceled` | `GET /api/orders/${orderId}` | read | – | Chỉ khi `cancelFlag == 1`; `status == canceled` |
| 9 | `09_Update_Profile` | `PUT /api/users/me` | transactional | ✔ | Mỗi 5 vòng; body đủ `name`, `shipping_address`, `phone`; **không gửi `role`**; `$.message == Profile updated` |

Assertion chung cho mọi request: `Content-Type` chứa `application/json`. Một trang lỗi HTML 500 sẽ bị bắt ngay.

## 2. So sánh với workflow của thành viên khác

| | Thành viên khác | v2 (bài này) |
|---|---|---|
| Endpoint chung | Login, Checkout | Login, Checkout |
| Endpoint chỉ có ở bên này | – | `users/me` (GET, PUT), `categories`, `orders/:id`, `orders/:id/cancel` |
| Endpoint chỉ có ở bên kia | Search, Product Detail, Add to Cart | – |
| Hành vi mô phỏng | Tìm sản phẩm → giỏ hàng → thanh toán | Khách quen: hồ sơ → duyệt danh mục → mua ngay → theo dõi / hủy đơn → sửa hồ sơ |

## 3. Dữ liệu

| File | Cột | Cấu hình CSV Data Set | Ghi chú |
|---|---|---|---|
| `users.csv` | `email,password` | Trong Once Only Controller, All threads, recycle = false, stop thread = true | 600 user, mỗi VU một tài khoản |
| `order_cases.csv` | `qty,cancelFlag` | All threads, recycle | 15 dòng: qty 1–3, 5/15 dòng hủy đơn (1/3) |
| `addresses.csv` | `address` | All threads, recycle, quoted, UTF-8 | Địa chỉ tiếng Việt, dùng cho checkout và cập nhật hồ sơ |
| `lockout_users.csv` | `lockEmail,lockPassword` | Chỉ thread group probe (Stress) | 5 tài khoản riêng |

## 4. Mô hình tải (định luật Little)

Mỗi vòng:
- **Số request:** 1/3 (login) + 1 + 1 + 1 + 1 + 1 + 2 × 1/3 (hủy + xác nhận) + 1/5 (cập nhật) ≈ **6,20**.
- **Số điểm think:** 1/3 + 1 (browse) + 1 (buy) + 1/3 (cancel) + 1/5 (update) ≈ **2,87**.

| Think-time | Thời gian một vòng | req/s mỗi VU |
|---|---|---|
| 1–3 s (Load, trung bình 2 s) | khoảng 5,73 s | **khoảng 1,08** |
| 0,5–1,5 s (Stress, Spike, Soak; trung bình 1 s) | khoảng 2,87 s | **khoảng 2,16** |

⇒ Load 50 VU ≈ **54 req/s**; Stress 70 VU ≈ 151 req/s → 560 VU ≈ 1.210 req/s (nếu SUT không giới hạn).

**Lệnh ghi mỗi vòng:** 1 checkout + 1/3 hủy đơn + 1/5 cập nhật hồ sơ + 1/3 UPDATE khi login ≈ **1,87**. Vì nút cổ chai dự kiến là lệnh ghi SQLite, đây là yếu tố quyết định điểm bão hòa.

## 5. Bug / rủi ro biết trước (đọc code, không đưa vào assertion để tránh nhiễu số liệu)

- `PUT /api/users/me` cho phép gửi `role` để **tự nâng quyền admin**; trường bị bỏ trống được ghi NULL.
- `GET /api/orders/:id` **không cần token**: ai cũng xem được đơn của người khác (B8).
- `PUT /orders/:id/cancel` cho hủy cả đơn đang `shipping` (comment trong code thừa nhận). Không xảy ra trong luồng này vì đơn luôn ở trạng thái `pending`.
- Checkout tin `total_amount` do client gửi (B4).
- `GET /api/users/me` trả cả mật khẩu plaintext (B2).
