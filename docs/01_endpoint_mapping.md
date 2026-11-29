# P1.1 — Ánh xạ endpoint EShop vào 3 nhóm hiệu năng

> Nguồn: `eshop-sut/backend/server.js` (573 dòng), `database.js`, `api_specification.md` (bản local).
> Smoke test xác nhận ngày 2026-11-27 bằng `scripts/smoke_api.ps1`: cả 6 bước đều trả 200.
> Ký hiệu độ tin cậy: **[C]** = thấy trực tiếp trong code · **[S]** = suy luận, cần kiểm chứng bằng đo đạc.

---

## 1. Bối cảnh kiến trúc (ảnh hưởng đến mọi endpoint)

| Đặc điểm | Chi tiết | Nguồn |
|---|---|---|
| Runtime | Node.js một process, event loop đơn luồng, Express 5 | [C] |
| DB | SQLite một file `database.sqlite`, **một connection duy nhất** (`new sqlite3.Database`), không có pool | [C] database.js:5 |
| Journal mode | Mặc định (rollback journal, **không WAL**), không có `PRAGMA`/`busy_timeout` | [C] grep không thấy PRAGMA |
| Index | **Không có index phụ nào**, chỉ có PRIMARY KEY `id`. `users.email` **không UNIQUE**, `orders.user_id` không có index | [C] database.js:50–82 |
| Xác thực | JWT HS256, **không có `exp`**, verify đồng bộ trong `authenticateToken` | [C] server.js:51, 100–110 |
| State in-memory | `userCarts = {}`, tồn tại suốt vòng đời process, **không bao giờ bị xóa** | [C] server.js:14 |
| Phân quyền admin | Các route `/api/admin/*` chỉ kiểm tra token, **không kiểm tra `role`**. CRUD `/api/products` **không yêu cầu token** | [C] |

---

## 2. Nhóm AUTH-HEAVY

| Endpoint | Token | Body mẫu | Thao tác DB | Response | Rủi ro hiệu năng |
|---|---|---|---|---|---|
| **`POST /api/login`** ⭐ | Không | `{"email":"u1@test.com","password":"Test1234!"}` | 1× `SELECT * FROM users WHERE email=?` (**full scan**, không có index) + 1× `UPDATE users` (**ghi ở cả nhánh thành công lẫn thất bại**) | 200 `{token,user}` · 401 sai mật khẩu/không có user · **403 đang bị khóa** | (1) Mỗi lần login là một lần **ghi** DB, nên login thực chất là đọc + ghi chứ không chỉ đọc [C]. (2) Thời gian SELECT tăng theo số user, vì sẽ seed hàng trăm user cho CSV [S]. (3) `jwt.sign` HS256 rất nhẹ CPU, so sánh mật khẩu plaintext không dùng bcrypt, nên login **không** nặng CPU như các hệ thống thật [C]. (4) Lockout: mỗi lần sai `+2`, ≥3 thì khóa **180 giây** [C]. |
| `POST /api/register` | Không | `{"name","email","password"}` | 1× `INSERT users` | 200 `{id}` | Không kiểm tra email trùng, nên **đăng ký lặp sẽ tạo user trùng email** [C]. Chỉ dùng để **seed dữ liệu**, không đưa vào workflow tải. |
| `GET /api/users/me` | Có | – | `SELECT * FROM users WHERE id=?` (theo PK) | 200 user (kèm password) | Nhẹ. Có thể dùng làm bước "xác minh token" [S]. |
| `POST /api/forgot-password`, `POST /api/reset-password` | Không | – | SELECT + UPDATE | – | **Loại khỏi workflow**: làm đổi mật khẩu, phá dữ liệu CSV. |

**Endpoint đại diện chọn cho workflow:** `POST /api/login`.

---

## 3. Nhóm READ-HEAVY

| Endpoint | Token | Tham số | Thao tác DB | Response | Rủi ro hiệu năng |
|---|---|---|---|---|---|
| **`GET /api/products`** ⭐ | Không | – | `SELECT * FROM products` (5 dòng) | 200 mảng | Tập dữ liệu rất nhỏ nên sẽ rất nhanh. Kết quả **không phản ánh** catalog thật [S]. Không có phân trang. |
| **`GET /api/products?search=kw`** ⭐ | Không | `search` (lấy từ CSV) | `LIKE '%kw%'` **ghép chuỗi trực tiếp** vào SQL, full scan | 200 mảng · 500 **trả về HTML** khi lỗi SQL | SQL injection [C]. Từ khóa chứa `'` sẽ gây 500, nên CSV keyword **phải tránh dấu nháy đơn** hoặc dùng URL-encode. `LIKE '%..%'` không dùng được index kể cả khi có index [C]. |
| **`GET /api/products/:id`** ⭐ | Không | `id` từ CSV | `SELECT ... WHERE id=?` (PK) | 200 object · **200 `{}` khi không tồn tại** | Assertion chỉ kiểm tra mã 200 là **không đủ**, phải có JSON Assertion `$.id`. Id chẵn trả `price` dạng **string** [C]. |
| `GET /api/categories` | Không | – | `SELECT * FROM categories` | 200 mảng | Rất nhẹ. Có thể thêm để mô phỏng trang chủ. |
| `GET /api/orders/my-orders` | Có | – | `SELECT ... WHERE user_id=? ORDER BY id DESC` (**full scan + sort**, không có index `user_id`) | 200 mảng | **Chậm dần theo số đơn hàng**: mỗi lần checkout trong lúc test thêm 1 dòng vào `orders`. Đây là ứng viên tốt để quan sát **suy giảm theo thời gian trong soak** [S]. |
| `GET /api/orders/:id` | **Không** (lỗi phân quyền/IDOR) | `id` | PK lookup | 200/404 | Nhẹ. Không đưa vào workflow. |

**Endpoint đại diện chọn cho workflow:** `GET /api/products?search=` → `GET /api/products/:id` (và `GET /api/orders/my-orders` ở cuối luồng).

---

## 4. Nhóm TRANSACTIONAL

| Endpoint | Token | Body mẫu | Thao tác | Response | Rủi ro hiệu năng |
|---|---|---|---|---|---|
| **`POST /api/cart`** ⭐ | Có | `{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}` | **Chỉ in-memory**: `userCarts[uid].push(body)`, **không chạm DB** | 200 `{"message":"Added to cart"}` | (1) Rất nhanh nhưng **RAM tăng không giới hạn**: không gộp dòng trùng, không xóa sau checkout [C]. (2) Không validate body, nên payload lớn sẽ tăng RAM nhanh hơn [S]. |
| `GET /api/cart` | Có | – | Đọc mảng in-memory, serialize JSON | 200 mảng | **Kích thước response tăng dần** theo số lần lặp của VU, nên latency và bytes tăng theo thời gian. Rất dễ thấy trong soak [S]. |
| **`POST /api/checkout`** ⭐ | Có | `{"total_amount":30000000,"shipping_address":"..."}` | 1× `INSERT orders` (**ghi SQLite**, mỗi lần ghi là một transaction fsync vì không có WAL) | 200 `{orderId}` · 500 nếu lỗi DB | **Điểm nghẽn ghi chính** [S]: với một connection và rollback journal, các lệnh ghi đồng thời bị xếp hàng. Khi stress dự kiến p95 tăng mạnh nhất ở đây và có thể gặp `SQLITE_BUSY` thành 500 [S]. Server tin `total_amount` của client [C]. |
| `POST /api/apply-coupon` | **Không** | `{"code":"VIP100","total_amount":500000,"user_id":2}` | 1–2× SELECT | 200/400/404 | Công thức percent sai (`total*(1-value)`) [C]. Tùy chọn, có thể đưa vào workflow nếu muốn bước checkout phong phú hơn. |
| `POST /api/coupon-usage` | Có | `{"coupon_id":3}` | INSERT | 200 | Chỉ dùng kèm coupon. |
| `PUT /api/orders/:id/cancel` | Có | – | SELECT + UPDATE | 200/400/404 | Không cần cho workflow chính. |

**Endpoint đại diện chọn cho workflow:** `POST /api/cart` → `GET /api/cart` → `POST /api/checkout`.

---

## 5. Ngoài phạm vi (Pool C – Admin)

`/api/admin/*`, `POST|PUT|DELETE /api/products|categories`, `/api/admin/coupons`: là thao tác quản trị tần suất thấp, ghi phá dữ liệu seed, nên **không đưa vào tải**. Có thể dùng **một nhóm trong số này để demo Agent Skill** (yêu cầu mục 7), ví dụ nhóm Coupon hoặc `GET /api/admin/orders` (JOIN, full scan).

---

## 6. Tổng hợp: workflow đề xuất (đầu vào cho P1.2)

| Bước | Sampler | Nhóm | Lặp? |
|---|---|---|---|
| 1 | `POST /api/login` → trích `$.token` | Auth | 1 lần/VU (Once Only) |
| 2 | `GET /api/products?search=${keyword}` | Read | mỗi vòng |
| 3 | `GET /api/products/${productId}` → trích `name`, `price` | Read | mỗi vòng |
| 4 | `POST /api/cart` | Transactional | mỗi vòng |
| 5 | `GET /api/cart` | Transactional (read) | mỗi vòng |
| 6 | `POST /api/checkout` | Transactional (write) | mỗi vòng |
| 7 | `GET /api/orders/my-orders` | Read | mỗi vòng |

Tỉ lệ đọc/ghi mỗi vòng xấp xỉ **4 đọc : 2 ghi** (cart in-memory + insert order), cộng thêm 1 lần login (đọc + ghi). Câu hỏi để chốt ở P1.2: có muốn login lại theo chu kỳ (VD mỗi N vòng) để nhóm auth chịu tải thực sự hay không, vì nếu chỉ login 1 lần/VU thì auth gần như không bị tải.

---

## 7. Điểm cần kiểm chứng bằng đo đạc (không được ghi là kết luận khi chưa đo)

1. Checkout có thật sự là endpoint có p95 cao nhất khi stress không? Có xuất hiện `SQLITE_BUSY`/500 không? [S]
2. Latency của `GET /api/cart` và `GET /api/orders/my-orders` có tăng tuyến tính theo thời gian trong soak không? [S]
3. RAM của `node.exe` có tăng đơn điệu trong soak không (do `userCarts`)? [S]
4. Số lượng user seed (VD 300) có làm `POST /api/login` chậm đi đo được không? [S]
5. Ghi DB ở mỗi lần login có làm login tranh chấp khóa với checkout không? [S]

## 8. Bug phát hiện khi phân tích (chuyển sang `bugs/BUG_REPORT.md`)

| # | Bug | Vị trí |
|---|---|---|
| B1 | Lockout tăng +2/lần, khóa 180 giây (spec: +1, ≥3 lần, 30 giây) | server.js:54–57 |
| B2 | Login và `/users/me` trả về cả `password` plaintext, `reset_token` | server.js:52, 114 |
| B3 | Thêm trùng sản phẩm tạo dòng mới trong giỏ, giỏ không bị xóa sau checkout (memory growth) | server.js:290–309 |
| B4 | Checkout dùng `total_amount` của client | server.js:299–303 |
| B5 | `GET /api/products/:id` không tồn tại trả 200 `{}`. Id chẵn trả `price` dạng string | server.js:161–162 |
| B6 | SQL injection ở `search`, lỗi trả HTML 500 | server.js:144–149 |
| B7 | `users.email` không UNIQUE, register cho phép email trùng | database.js:50, server.js:20 |
| B8 | `/api/admin/*` không kiểm tra role. CRUD products không cần token. `GET /api/orders/:id` không cần token | nhiều chỗ |
| B9 | Coupon percent tính sai `total*(1-value)` | server.js:399–401 |
