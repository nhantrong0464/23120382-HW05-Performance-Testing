# P1.2 — Thiết kế workflow end-to-end (dùng chung cho Load / Stress / Spike / Soak)

> Đầu vào: [01_endpoint_mapping.md](01_endpoint_mapping.md).
> Quyết định của sinh viên (2026-11-27): **mỗi VU đăng nhập lại sau mỗi N vòng**, để nhóm auth-heavy chịu tải thật.
> Ký hiệu: **[C]** = khẳng định từ code/tài liệu JMeter · **[S]** = cần xác minh ở smoke run (P2.2).

---

## 1. Kịch bản người dùng mô phỏng

Một khách hàng đăng nhập, tìm sản phẩm theo từ khóa, xem chi tiết, thêm vào giỏ, xem giỏ, thanh toán, rồi xem lịch sử đơn hàng. Sau một số lượt mua (N vòng), phiên làm việc được coi như kết thúc và khách **đăng nhập lại**, giống như người dùng quay lại website ở một phiên mới.

## 2. Sơ đồ luồng

```mermaid
flowchart TD
    S([Bắt đầu VU]) --> U["0. Gán tài khoản cho VU<br/>(users.csv, 1 lần/VU)"]
    U --> C["Counter iter = 0,1,2,... (riêng từng VU)"]
    C --> Q{"iter % RELOGIN_EVERY == 0 ?"}
    Q -- Có --> L["1. POST /api/login<br/>→ token"]
    L --> LOK{"200 + có token?"}
    LOK -- Không (401/403) --> NX([Bỏ vòng này → vòng sau])
    LOK -- Có --> R
    Q -- Không --> R["2. GET /api/products?search=${keyword}"]
    R --> T1((think))
    T1 --> D["3. GET /api/products/${productId}<br/>→ name, price"]
    D --> T2((think))
    T2 --> A["4. POST /api/cart"]
    A --> G["5. GET /api/cart"]
    G --> T3((think))
    T3 --> K["6. POST /api/checkout → orderId"]
    K --> H["7. GET /api/orders/my-orders"]
    H --> C
```

## 3. Đặc tả từng bước

| # | Sampler (label trong JMeter) | Request | Dữ liệu vào | Trích xuất | Assertion chính (chi tiết ở P1.5) | Nhóm |
|---|---|---|---|---|---|---|
| 0 | `00_Load_User` (JSR223/Flow Control, **1 lần/VU**) | – | `users.csv` | `email`, `password` | – | – |
| 1 | `01_Login` (**chỉ khi `iter % N == 0`**) | `POST /api/login` `{"email":"${email}","password":"${password}"}` | email, password | `token` ← `$.token` (default `NOT_FOUND`) | code 200, `$.token` tồn tại | **Auth** |
| 2 | `02_Search_Products` | `GET /api/products?search=${keyword}` | `keywords.csv` | – | code 200, body là mảng JSON | **Read** |
| 3 | `03_Product_Detail` | `GET /api/products/${productId}` | `products.csv` | `prodName` ← `$.name`, `prodPrice` ← `$.price` | code 200, **`$.id` == `${productId}`** (vì id không tồn tại vẫn trả 200 `{}`) | **Read** |
| 4 | `04_Add_To_Cart` | `POST /api/cart` `{"id":${productId},"name":"${prodName}","price":${prodPrice},"quantity":${qty}}` | qty (Random 1–3) | – | code 200, `$.message` == `Added to cart` | **Transactional** |
| 5 | `05_View_Cart` | `GET /api/cart` | – | – | code 200, mảng không rỗng | **Transactional (đọc)** |
| 6 | `06_Checkout` | `POST /api/checkout` `{"total_amount":${total},"shipping_address":"${address}"}` | `addresses.csv`, `total = prodPrice × qty` | `orderId` ← `$.orderId` | code 200, `$.orderId` > 0 | **Transactional (ghi)** |
| 7 | `07_My_Orders` | `GET /api/orders/my-orders` | – | – | code 200, mảng chứa `${orderId}` | **Read** |

Mọi request từ bước 4 đến bước 7 dùng header `Authorization: Bearer ${token}` (HTTP Header Manager đặt trong Simple Controller "Authenticated"). Bước 2 và 3 không cần token nhưng gửi kèm cũng vô hại.

## 4. Cơ chế "login lại mỗi N vòng"

| Thành phần JMeter | Cấu hình | Lý do |
|---|---|---|
| Thuộc tính `RELOGIN_EVERY` | `${__P(RELOGIN_EVERY,3)}`, đổi qua CLI `-JRELOGIN_EVERY=5` | Không phải sửa .jmx khi tinh chỉnh |
| **Counter** `iter` | Start 0, Increment 1, **"Track counter independently for each user" = bật** | Mỗi VU đếm vòng riêng [C] |
| **If Controller** quanh `01_Login` | `${__groovy(vars.get("iter").toInteger() % ${RELOGIN_EVERY} == 0)}`, bật "Interpret condition as variable expression" | Vòng 0, N, 2N... sẽ login. Vòng đầu luôn login [C] |
| Xử lý login thất bại | Result Status Action Handler sau `01_Login`: **"Start Next Thread Loop"** khi lỗi | Không gửi tiếp cart/checkout với token rỗng hoặc token cũ, tránh tạo lỗi dây chuyền làm nhiễu số liệu |

**Lưu ý:** JWT của SUT **không có `exp`** [C], nên về mặt kỹ thuật token cũ vẫn dùng được. Việc login lại là **mô phỏng hành vi người dùng có phiên mới**, không phải do token hết hạn. Điều này cần ghi rõ trong báo cáo để tránh bị hỏi khi vấn đáp.

### Chọn N

Mỗi vòng có 6 request cố định, cộng 1 login sau mỗi N vòng:

| N | Request login / tổng request | Một VU login lại sau khoảng (think-time ≈ 2s × 3 điểm, request ≈ 50ms) |
|---|---|---|
| 1 | 1/7 ≈ **14,3%** | mỗi ~6,5s (quá dày, giống tấn công brute-force hơn người dùng thật) |
| **3** (đề xuất) | 1/19 ≈ **5,3%** | ~20s |
| 5 | 1/31 ≈ **3,2%** | ~33s |

**Đề xuất N = 3**: nhóm auth chiếm khoảng 5% request. Ở 100 VU, mức này tương đương khoảng 5 login/s, đủ để đo được p95 của login và quan sát việc login ghi DB tranh chấp với checkout, mà không biến kịch bản thành tấn công đăng nhập. Muốn nhấn mạnh auth trong Stress thì chạy với `-JRELOGIN_EVERY=1` và ghi rõ trong báo cáo.

## 5. Gán tài khoản: mỗi VU một user cố định

**Vấn đề:** CSV Data Set Config đọc **một dòng mới mỗi vòng lặp** [C]. Nếu dùng thẳng cho `users.csv` thì mỗi lần login lại, VU sẽ đổi sang user khác, và hai VU có thể dùng chung một user (giỏ hàng chung trong RAM, số liệu cart bị lẫn).

**Giải pháp (cập nhật ở P1.3, xem [data/README.md](../data/README.md)):** đặt CSV Data Set Config của `users.csv` **bên trong Once Only Controller**, với Sharing = All threads, Recycle = False, Stop thread on EOF = True. JMeter đảm bảo mỗi thread lấy một dòng khác nhau. Once Only khiến mỗi VU chỉ đọc một lần. Cách này dễ chấm hơn vì người chấm thấy rõ CSV Data Set Config.

**Phương án dự phòng** (dùng nếu P2.2 cho thấy CSV vẫn đọc dòng mới mỗi vòng): JSR223 PreProcessor (Groovy) đọc `users.csv` một lần, cache vào `props`, rồi lấy dòng thứ `ctx.getThreadNum()`.

| Ràng buộc | Hệ quả |
|---|---|
| `users.csv` phải có **≥ số VU tối đa** (Stress đỉnh, VD 300 → seed 350) | Seed ở P1.3 |
| Thiếu dòng, tức `threadNum` ≥ số dòng | JSR223 dừng thread (`ctx.getThread().stop()`) và ghi log rõ ràng, không lặp lại user |
| [S] `ctx.getThreadNum()` với Concurrency/Ultimate Thread Group | Phải xác minh ở P2.2 rằng số thread không bị trùng khi plugin tạo lại thread |


## 6. Các file dữ liệu CSV (chi tiết ở P1.3)

| File | Cột | Cách đọc | Ghi chú |
|---|---|---|---|
| `users.csv` | `email,password` | 1 dòng/VU (mục 5) | Seed qua `POST /api/register`, email dạng `perf_u001@eshop.test`. **Không dùng `test@eshop.com`** để tránh khóa tài khoản dùng cho demo |
| `products.csv` | `productId` | CSV Data Set, All threads, recycle | Chỉ có 5 sản phẩm thật (id 1–5). Có cả id chẵn để kiểm tra trường hợp `price` trả về dạng string |
| `keywords.csv` | `keyword` | CSV Data Set, All threads, recycle | Lấy từ tên thật (`iPhone`, `Samsung`, `MacBook`…) cộng 1–2 từ khóa không có kết quả. **Không chứa dấu `'`** (gây lỗi SQL 500), URL-encode nếu có dấu cách |
| `addresses.csv` | `address` | CSV Data Set, All threads, recycle | Địa chỉ tiếng Việt, file lưu UTF-8 |

## 7. Think-time

Đặt Uniform Random Timer **trước** các bước 3, 4 và 6 (sau khi xem kết quả tìm kiếm, sau khi xem chi tiết, trước khi thanh toán). Login và các request "nối tiếp tự động" (bước 5 sau 4, bước 7 sau 6) không có think-time, vì frontend gọi chúng ngay. Giá trị cụ thể của từng kịch bản sẽ quyết định ở **P1.4**.

## 8. Biện luận độ phủ 3 nhóm endpoint

| Nhóm | Bước | Vì sao đại diện |
|---|---|---|
| **Auth-heavy** | 1 (khoảng 5% request khi N=3) | `POST /api/login` là cửa vào bắt buộc. Trong SUT, login **vừa đọc vừa ghi DB** (`UPDATE login_attempts`) [C]. Việc login lại theo chu kỳ tạo **luồng login liên tục** trong suốt thời gian chạy chứ không chỉ một đợt lúc ramp-up. Cơ chế lockout được tính đến: dùng đúng mật khẩu, mỗi VU một tài khoản riêng, xử lý 401/403 (chi tiết ở P1.5) |
| **Read-heavy** | 2, 3, 7 (3/6 request mỗi vòng) | Tìm kiếm (`LIKE` full scan), xem chi tiết (tra theo khóa chính) và lịch sử đơn hàng (full scan + sort, **chậm dần khi bảng orders lớn lên**). Đây là các thao tác đọc phổ biến nhất của một website thương mại điện tử |
| **Transactional** | 4, 5, 6 | Thêm vào giỏ (ghi vào RAM), xem giỏ, checkout (`INSERT` SQLite, có fsync). Bao phủ cả hai kiểu trạng thái của SUT: **RAM** (cart) và **đĩa** (orders) |

**Tỉ lệ đọc/ghi:** mỗi vòng có 4 request đọc (2, 3, 5, 7) và 2 request ghi (4, 6), cộng 1/N lần login (đọc + ghi). Tỉ lệ ghi này **cao hơn website thương mại điện tử thật** (thường ≥ 90% là đọc, tỉ lệ chuyển đổi khoảng 1–3%) [S, theo kinh nghiệm ngành]. Đây là chủ ý, để mọi vòng đều đi qua cả 3 nhóm như đề yêu cầu, và phải nêu rõ là giới hạn trong báo cáo. Phương án làm thực tế hơn (tùy chọn): bọc bước 4–6 trong **Throughput Controller 30%** để chỉ khoảng 30% số vòng có mua hàng. Đổi lại thì checkout có ít mẫu hơn trong .jtl.

## 9. Tác động dự kiến lên kết quả (để đối chiếu sau khi chạy, chưa phải kết luận)

1. `05_View_Cart` sẽ có **bytes và latency tăng dần** theo số vòng, do giỏ không bị xóa [C → hệ quả S].
2. `07_My_Orders` sẽ **chậm dần** theo tổng số đơn của user [S].
3. RAM của `node.exe` sẽ tăng đơn điệu trong Soak [S].
4. `06_Checkout` và `01_Login` (cùng ghi SQLite) sẽ có p95 cao nhất khi Stress [S].

→ Cần **reset DB và khởi động lại server trước mỗi kịch bản** để các lần chạy so sánh được với nhau.

## 10. Câu hỏi mở chuyển sang các bước sau

| Câu hỏi | Bước |
|---|---|
| Think-time, số VU, ramp-up, thời lượng của từng kịch bản | P1.4 |
| Có thêm thread group nhỏ "lockout probe" (1 VU cố ý sai mật khẩu trên tài khoản riêng) để kiểm tra lockout khi có tải không | P1.5 |
| Có dùng Throughput Controller 30% cho phần mua hàng không | P1.4 |
