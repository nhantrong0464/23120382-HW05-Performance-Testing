# P1.3 — Dữ liệu test (data-driven) & cấu hình CSV Data Set Config

## 0. File thực sự dùng trong workflow "Account & Orders" (2026-11-30)

| File | Cột | Dùng ở bước | Cấu hình |
|---|---|---|---|
| `users.csv` | `email,password` | `01_Login`, assertion `02_View_Profile` | Trong Once Only Controller, All threads, recycle = false, stop thread = true. Seed **600** (Load, Spike) hoặc **1.700** (Stress 1.680 VU, Soak 630 VU) bằng `node scripts/seed_data.js --n <N>` |
| `order_cases.csv` | `qty,cancelFlag` | `04_Browse_Products` (`total = price × qty`), If của `07_Cancel_Order` / `08_Verify_Canceled` | All threads, recycle; 15 dòng, 5 dòng hủy (khoảng 1/3) |
| `addresses.csv` | `address` | `05_Buy_Now`, `09_Update_Profile` | All threads, recycle, quoted, UTF-8 |
| `lockout_users.csv` | `lockEmail,lockPassword` | Lockout probe (Stress) | Current thread group, recycle |

`products.csv` và `keywords.csv` vẫn được `seed_data.js` sinh ra nhưng **không** dùng trong workflow hiện tại: sản phẩm được chọn trực tiếp từ response `GET /api/products` theo danh mục. Các mục dưới đây là thiết kế ban đầu; lập luận về `users.csv` và cấu hình CSV vẫn áp dụng.

---

> Sinh bằng [`scripts/seed_data.js`](../scripts/seed_data.js). Lần chạy đầu: 2026-11-27, N=400, probe=5, mất khoảng 1,4 giây.
> **`node database.js` xóa toàn bộ users**, nên sau mỗi lần reset DB phải chạy lại `node scripts/seed_data.js`. Script idempotent: user đã login được thì bỏ qua, không đăng ký trùng.

## 1. Các file

| File | Cột | Số dòng | Nguồn | Dùng ở bước |
|---|---|---|---|---|
| `users.csv` | `email,password` | 400 | Đăng ký qua `POST /api/register`, đã xác minh login 200 | `01_Login` |
| `lockout_users.csv` | `email,password` | 5 | Như trên, **tách riêng** khỏi users.csv | Thread group "lockout probe" (P1.5) |
| `products.csv` | `id,name,price` | 5 | `GET /api/products` | `03_Product_Detail` |
| `keywords.csv` | `keyword` | 7 | 5 từ đầu của tên sản phẩm (`iPhone`, `Samsung`, `MacBook`, `Tai`, …) và 2 từ khóa không có kết quả (`Nokia`, `XYZ123`) | `02_Search_Products` |
| `addresses.csv` | `address` | 50 | Sinh từ danh sách đường/quận ở TP.HCM, có dấu tiếng Việt | `06_Checkout` |

### Quy ước đảm bảo dữ liệu hợp lệ
- **Mật khẩu đạt FR-01**: `Perf@<số 3 chữ số>Ab` (VD `Perf@001Ab`). Có chữ hoa, chữ thường, số, ký tự `@`, dài 10 ký tự. Script kiểm tra bằng regex trước khi đăng ký. Mỗi user có một mật khẩu riêng.
- Email dạng `perf_uNNN@eshop.test`. **Không dùng `test@eshop.com`**, để tài khoản demo không bị khóa giữa chừng.
- **UTF-8 không BOM.** Nếu có BOM, JMeter sẽ đọc tên cột đầu thành `﻿email`.
- Từ khóa chỉ gồm một từ, không có dấu cách và dấu `'`. Dấu `'` làm hỏng câu SQL ghép chuỗi ở `/api/products?search=` và trả về lỗi 500 dạng HTML (bug B6).
- Địa chỉ có dấu phẩy nên được đặt trong `"..."`. Địa chỉ không chứa `"` hoặc `\`, vì giá trị được chèn thẳng vào body JSON.

### Vì sao N = 400? (đã nâng lên **600** sau hiệu chuẩn, vì Stress cần 560 thread, xem analysis/calibration.md)
Số dòng `users.csv` phải **≥ tổng số thread JMeter khởi tạo trong một lần chạy**, chứ không chỉ bằng số VU đồng thời lúc đỉnh. Ultimate/Concurrency Thread Group có thể tạo thread mới ở mỗi bậc hoặc mỗi đợt spike, và mỗi thread mới sẽ lấy một dòng mới. Dự kiến đỉnh Stress khoảng 300 VU, cộng thêm 33% dự phòng. Nếu P1.4 chọn tải cao hơn thì chạy `node scripts/seed_data.js --n 600`.

## 2. Cấu hình CSV Data Set Config

Đường dẫn file **tương đối với thư mục chứa .jmx** (`test-plans/`), tức `../data/xxx.csv`.

| Thuộc tính | `users.csv` | `lockout_users.csv` | `products.csv` | `keywords.csv` | `addresses.csv` |
|---|---|---|---|---|---|
| Vị trí trong cây | **Bên trong Once Only Controller** (cùng `00_Load_User`) | Trong Thread Group "Lockout Probe" | Cấp Thread Group | Cấp Thread Group | Cấp Thread Group |
| File encoding | **UTF-8** | UTF-8 | UTF-8 | UTF-8 | **UTF-8 (bắt buộc)** |
| Variable Names | `email,password` | `lockEmail,lockPassword` | `productId,csvProdName,csvProdPrice` | `keyword` | `address` |
| Ignore first line | True | True | True | True | True |
| Delimiter | `,` | `,` | `,` | `,` | `,` |
| Allow quoted data | False | False | True | False | **True** |
| **Recycle on EOF** | **False** | **True** | **True** | **True** | **True** |
| **Stop thread on EOF** | **True** | False | False | False | False |
| **Sharing mode** | **All threads** | Current thread group | **All threads** | All threads | All threads |

### Lý do từng lựa chọn

**`users.csv`: mỗi VU một tài khoản riêng, không bao giờ dùng chung**
- *Sharing = All threads*: tất cả thread dùng chung một con trỏ đọc file, nên thread thứ k lấy dòng thứ k và **không có hai VU trùng user**. Nếu chọn "Current thread", mọi thread đều bắt đầu từ dòng 1, tức tất cả dùng `perf_u001`. Hệ quả: giỏ hàng trong RAM bị dùng chung, và số liệu cart/checkout sai.
- *Recycle = False, Stop thread = True*: khi hết user, thread **dừng hẳn** chứ không quay lại dùng user đã có người dùng. Một thread dừng sớm dễ phát hiện hơn nhiều so với lỗi dữ liệu âm thầm.
- *Nằm trong Once Only Controller*: user được đọc **một lần cho mỗi VU**. Các lần login lại sau mỗi N vòng (P1.2) vẫn dùng đúng user đó. Biến `email`/`password` vẫn giữ giá trị ở các vòng sau.
- [S] **Cần xác minh ở P2.2**: chạy 3 VU × 4 vòng với View Results Tree, kiểm tra thread k luôn gửi `perf_u00k`. Nếu CSV vẫn đọc dòng mới mỗi vòng thì chuyển sang phương án dự phòng: JSR223 lấy dòng thứ `ctx.getThreadNum()` (xem [02_workflow_design.md §5](../docs/02_workflow_design.md)).
- Ví dụ mật khẩu sai: xem P1.5. Không bao giờ dùng file này để thử mật khẩu sai.

**`lockout_users.csv`: chủ ý xoay vòng để tránh khóa vĩnh viễn**
- Dùng cho 1 VU "probe": đăng nhập đúng (đưa bộ đếm về 0), rồi sai mật khẩu, nhận 401, rồi sai lần nữa, nhận **403**.
- *Recycle = True* với 5 user: lockout của SUT kéo dài **180 giây** [code server.js:57]. Nếu probe mất khoảng 40 giây mỗi vòng, nó quay lại user 1 sau khoảng 200 giây, tức sau khi user 1 đã hết bị khóa.
- *Sharing = Current thread group*: chỉ thread group probe đọc file này.
- ⚠️ Điều tôi phát hiện khi đọc code: khi hết thời gian khóa, `login_attempts` **không tự về 0**. Bộ đếm chỉ reset khi đăng nhập thành công. Vì vậy chỉ **một lần sai** sau khi hết khóa đã khóa lại ngay (+2 ≥ 3). Đây là lý do probe phải **đăng nhập đúng trước** mỗi chu kỳ. Chi tiết thiết kế ở P1.5.

**`products.csv`, `keywords.csv`, `addresses.csv`: dữ liệu tham chiếu, được phép lặp lại**
- *Recycle = True, Stop = False*: chỉ có 5 sản phẩm và 7 từ khóa, nên bắt buộc phải xoay vòng. Hết file thì quay lại đầu.
- *Sharing = All threads*: các VU **trải đều** trên các sản phẩm. Nếu chọn "Current thread", mọi VU cùng bắt đầu từ sản phẩm 1, tạo "hot row" không thực tế.
- Đặt tên biến **có tiền tố** (`productId`, `csvProdName`): tránh trùng với tên biến chung chung như `id`/`name`/`price` và với các biến JSON Extractor trích ra (`prodName`, `prodPrice`).
- Workflow **chỉ dùng `productId`** từ CSV. `name`/`price` cho bước thêm vào giỏ được **trích từ response của `03_Product_Detail`**, giống frontend thật và kiểm tra luôn dữ liệu trả về. Hai cột `csvProdName`/`csvProdPrice` dùng để đối chiếu trong assertion hoặc làm dự phòng.
- *Allow quoted data = True* cho `addresses.csv` (có dấu phẩy) và `products.csv` (phòng trường hợp tên sau này có dấu phẩy).
- *File encoding = UTF-8* **bắt buộc** với `addresses.csv`. Nếu để trống, JMeter dùng encoding mặc định của hệ điều hành (Windows thường là Cp1252), làm hỏng chữ tiếng Việt khi gửi lên.
- Từ khóa trong URL: bật **URL Encode** ở tab Parameters của HTTP Request, hoặc dùng `${__urlencode(${keyword})}`.

## 3. Giới hạn của bộ dữ liệu (ghi vào báo cáo)

1. **Chỉ có 5 sản phẩm**, nên đọc cực kỳ nhanh và có thể bị cache ở mức OS. Kết quả Read-heavy **không ngoại suy được** cho catalog lớn. Tùy chọn: dùng `POST /api/admin/import-products` để thêm khoảng 1.000 sản phẩm, rồi so sánh với kết quả khi chỉ có 5 sản phẩm.
2. Bảng users có khoảng 407 dòng và không có index trên `email`, nên login quét toàn bảng. Đây là chi phí thật, nhưng vẫn nhỏ hơn nhiều so với hệ thống có hàng triệu user.
3. Dữ liệu tăng dần trong lúc chạy (orders, cart trong RAM), nên **phải reset DB, khởi động lại server rồi seed lại** trước mỗi kịch bản.
