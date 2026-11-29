# P1.5 — Cơ chế lockout, chiến lược assertion, quy trình reset

> Đầu vào: `server.js:32–66` (route `/api/login`), đặc tả FR-02, [02_workflow_design.md](02_workflow_design.md), [03_test_parameters.md](03_test_parameters.md).
> Phần 1 được **kiểm chứng bằng thực nghiệm** ngày 2026-11-27 trên `perf_lock001@eshop.test`, có đọc trạng thái trực tiếp từ DB sau mỗi request.

---

## 1. Cơ chế lockout thực tế so với đặc tả

### 1.1 Đọc code (`server.js`)

```js
if (user.locked_until && new Date() < new Date(user.locked_until)) return 403;   // (a) kiểm tra khóa TRƯỚC khi so mật khẩu
if (user.password === password) { UPDATE login_attempts=0, locked_until=NULL } // (b) đúng → reset bộ đếm
else { newAttempts = login_attempts + 2;                                         // (c) +2 thay vì +1
       if (newAttempts >= 3) lockedUntil = now + 180000;                         // (d) 180 s thay vì 30 s
       UPDATE ...; return 401; }
```

### 1.2 Kết quả thực nghiệm

| # | Thao tác | HTTP | `login_attempts` | `locked_until` | Nhận xét |
|---|---|---|---|---|---|
| 1 | Mật khẩu đúng | **200** | 0 | null | |
| 2 | Sai lần 1 | **401** | **2** | null | Tăng 2 |
| 3 | Sai lần 2 | **401** | 4 | 11:37:26 (**+180 s**) | **Bị khóa sau 2 lần sai**. Response lần này vẫn là 401 chứ không phải 403 |
| 4 | Mật khẩu **đúng** khi đang khóa | **403** | 4 | không đổi | Kiểm tra khóa diễn ra trước khi so mật khẩu |
| 5 | Sai khi đang khóa | **403** | 4 | không đổi | Bộ đếm không tăng, thời gian khóa không bị kéo dài |
| 6 | (giả lập hết hạn khóa) sai **1 lần** | **401** | **6** | +180 s | ⚠ **Bị khóa lại ngay sau 1 lần sai**: bộ đếm không tự về 0 khi hết hạn |
| 7 | (giả lập hết hạn khóa) mật khẩu đúng | **200** | **0** | null | Chỉ đăng nhập thành công mới reset bộ đếm |

Cách giả lập hết hạn: `UPDATE users SET locked_until='2000-01-01...'` thay vì chờ 180 giây. Thao tác này không đổi `login_attempts`, nên kết quả tương đương với việc hết hạn tự nhiên.

### 1.3 So với FR-02 (đưa vào bug report, B1)

| | FR-02 | Thực tế |
|---|---|---|
| Bước tăng bộ đếm | +1 | **+2** |
| Số lần sai để bị khóa | 3 | **2** |
| Thời gian khóa | 30 s | **180 s** |
| Sau khi hết khóa | (ngầm hiểu) bắt đầu đếm lại | **Sai 1 lần là khóa lại** |
| Thông báo | Không lộ nguyên nhân | 403 với nội dung "Tài khoản đã bị khóa", **lộ trạng thái tài khoản** (cho biết email tồn tại) |

Ngoài ra còn rủi ro race condition [S]: thao tác đọc rồi ghi `login_attempts` không nguyên tử. Khi nhiều request sai mật khẩu đồng thời cho cùng một user, có thể mất lượt đếm. Workflow không dùng chung user nên không bị ảnh hưởng. Chỉ nêu trong báo cáo, không kiểm thử.

---

## 2. Chiến lược tránh khóa ngoài ý muốn trong workflow chính

| Biện pháp | Lý do |
|---|---|
| Mỗi VU dùng **một user riêng** (`users.csv`, Sharing = All threads, không recycle) | Không có hai VU đăng nhập cùng tài khoản |
| Workflow chính **luôn dùng đúng mật khẩu** | Mỗi lần login đúng còn reset bộ đếm về 0, nên một lỗi lẻ (nếu có) không bị cộng dồn |
| **Không dùng** `test@eshop.com`/`admin@eshop.com` trong test | Để tài khoản demo và admin luôn dùng được khi quay video |
| Login thất bại thì **Start Next Thread Loop** (Result Status Action Handler) | Không gửi cart/checkout với token rỗng |
| Đếm 403 ở `01_Login` như một **chỉ báo**: phải bằng 0 | Nếu có 403 trong workflow chính, nghĩa là dữ liệu bị trộn hoặc lỡ chạy song song hai plan. Run đó phải chạy lại |
| **Reset lockout trước mỗi run** (§5) | Trạng thái còn sót từ run trước (đặc biệt từ probe) không ảnh hưởng run sau |

**Vì sao Stress/Spike vẫn có thể gây khóa?** Workflow chính không nhập sai mật khẩu, nên chỉ có **thread group probe** (§3) chủ động gây khóa. Một rủi ro ít gặp [S]: khi DB quá tải, nếu `UPDATE login_attempts=0` thất bại (SQLITE_BUSY) thì server **không kiểm tra lỗi** của lệnh này (`db.run` không có callback) nhưng vẫn trả 200. Trường hợp này không gây khóa, chỉ để lại bộ đếm cũ.

---

## 3. Thread group "Lockout Probe" (chỉ dùng trong plan Stress)

Mục đích: chứng minh cơ chế lockout **vẫn hoạt động đúng như quan sát ở §1.2 khi hệ thống chịu tải cao**, và tách các response 401/403 *mong đợi* ra khỏi số liệu lỗi.

| Cấu hình | Giá trị |
|---|---|
| Thread Group | `LP_Lockout_Probe`, Standard, **1 VU**, Loop = Infinite, Scheduler bằng tổng thời gian Stress (~16 phút), khởi động trễ 60 s |
| Dữ liệu | `lockout_users.csv`: biến `lockEmail,lockPassword`, Recycle = True, Sharing = Current thread group |
| Nhịp | Constant Timer **40 s** cuối mỗi vòng. Với 5 user × khoảng 40 s, probe quay lại user 1 sau khoảng 200 s, khi đó **> 180 s** nên user 1 đã hết khóa |

| Bước | Label | Request | Kỳ vọng | Assertion |
|---|---|---|---|---|
| 1 | `LP_1_Login_OK` | login đúng | **200** | code = 200. Bước này đưa bộ đếm về 0 (bắt buộc, xem §1.2 #6–7) |
| 2 | `LP_2_Wrong_1` | mật khẩu `${lockPassword}x` | **401** | **Ignore Status** + code = 401 |
| 3 | `LP_3_Wrong_2` | sai lần 2 | **401** (tài khoản bị khóa ngay sau request này) | Ignore Status + code = 401 |
| 4 | `LP_4_Login_Locked` | mật khẩu **đúng** | **403** | Ignore Status + code = 403 + body chứa `bị khóa` |

- **Ignore Status** là bắt buộc. Mặc định JMeter coi mọi mã 4xx là lỗi. Nếu không bật, .jtl sẽ ghi các request 401/403 mong đợi là `success=false`, làm tăng error% giả (đây là lỗi hay gặp ở plan do AI sinh).
- Tiền tố `LP_` giúp `analyze_jtl.py` **loại các request probe** khi tính error% và p95 của workflow. Probe chỉ tạo khoảng 0,1 req/s, không đáng kể so với tải.
- Nếu `LP_4` trả 200 dưới tải, tức lockout **không kích hoạt** (ví dụ lệnh UPDATE bị mất vì race hoặc SQLITE_BUSY), thì đó là một phát hiện hiệu năng/bảo mật đáng ghi vào báo cáo.

---

## 4. Assertion cho workflow chính

### 4.1 Nguyên tắc

1. **Mọi sampler phải kiểm tra nội dung**, không chỉ mã 200. SUT trả 200 cho cả các response sai (`/products/999` trả `{}`), và trả lỗi 500 dạng HTML.
2. **Không dùng Duration Assertion.** Nếu dùng, request chậm sẽ bị tính là lỗi, làm trộn "lỗi chức năng" với "vi phạm SLA", và khi phân tích không tách được error% thật với latency. SLA được đánh giá khi phân tích (p95 so với ngưỡng) và qua APDEX của HTML report: `jmeter.reportgenerator.apdex_satisfied_threshold=500`, `apdex_tolerated_threshold=1500`.
3. Kiểm tra **tính nhất quán đọc-sau-ghi** ở bước cuối (đơn vừa tạo phải xuất hiện trong lịch sử). Kiểu lỗi dữ liệu dưới tải này chỉ phát hiện được bằng assertion nội dung.
4. Mỗi JSON Extractor đặt Default Value = `NOT_FOUND`, để lỗi trích xuất lộ rõ trong request kế tiếp.

### 4.2 Bảng assertion

| Label | Response Assertion | JSON Assertion / Extractor | Bắt được lỗi gì |
|---|---|---|---|
| *(cấp Thread Group, áp dụng mọi sampler)* | Response Headers **chứa** `application/json` | – | Trang lỗi 500 dạng HTML (B6) |
| `01_Login` | code = 200 | `$.token` tồn tại. **`$.user.email` == `${email}`**. Extractor `token` ← `$.token` | Token rỗng. **Gán sai user** (cũng dùng để xác minh CSV ở P2.2) |
| `02_Search_Products` | code = 200. Body khớp regex `(?s)^\[.*\]$` | – | Body không phải mảng. Mảng rỗng (từ khóa `Nokia`, `XYZ123`) là **hợp lệ** |
| `03_Product_Detail` | code = 200 | **`$.id` == `${productId}`**. Extractor `prodName` ← `$.name`, `prodPrice` ← `$.price` | Response `{}` khi id không tồn tại. Lưu ý `price` của id chẵn là string, nhưng khi chèn `${prodPrice}` vào JSON không có dấu nháy thì vẫn thành số |
| `04_Add_To_Cart` | code = 200 | `$.message` == `Added to cart` | |
| `05_View_Cart` | code = 200 | `$[0].id` tồn tại | Giỏ rỗng, mất trạng thái trong RAM (VD server khởi động lại giữa run) |
| `06_Checkout` | code = 200 | `$.orderId` khớp regex `\d+`. Extractor `orderId` | 500 do SQLITE_BUSY dưới tải |
| `07_My_Orders` | code = 200 | **`$[?(@.id == ${orderId})]` tồn tại** | Đơn vừa tạo không xuất hiện (nhất quán đọc-sau-ghi) |

Cấu hình xử lý lỗi: Thread Group **Action after sampler error = Continue**. Riêng `01_Login` có Result Status Action Handler = **Start Next Thread Loop**.

---

## 5. Quy trình reset (ghi lại và chụp ảnh làm bằng chứng, `evidence/lockout-reset/`)

### 5.1 Giữa các run *cùng dữ liệu* (VD chạy lại Stress, hoặc sau Stress chuyển sang Spike)

```powershell
node scripts\reset_lockout.js --dry-run    # 1. chụp ảnh: trạng thái TRƯỚC (số user đang bị khóa)
node scripts\reset_lockout.js              # 2. chụp ảnh: UPDATE N dòng + trạng thái SAU = 0
```

Script dùng module `node:sqlite` có sẵn trong Node 22, không cần cài sqlite3 CLI. Chạy được cả khi server đang chạy, vì server đọc trạng thái khóa từ DB ở mỗi request. Đã kiểm chứng: khóa `perf_lock002`, chạy reset, login lại được 200.

### 5.2 Trước mỗi kịch bản chính thức (khuyến nghị, để các run so sánh được với nhau)

```powershell
# Dừng server (Ctrl+C), xóa toàn bộ giỏ hàng trong RAM
cd "D:\Kiểm thử phần mềm\eshop-sut\backend"
node server.js                                         # cửa sổ riêng. ⚠ server.js TỰ reset DB khi khởi động
                                                       # (log: "Database initialized and seeded"), không cần chạy node database.js
cd "D:\Kiểm thử phần mềm\HW5"
node scripts\seed_data.js --n 600                     # tạo lại 600 + 5 user (Stress cần 560)
node scripts\reset_lockout.js --dry-run                # xác nhận 0 user bị khóa
```

### 5.3 Phương án C (không cần script)
Chờ hết 180 giây rồi đăng nhập **đúng** một lần (§1.2 #7). Chỉ hợp lý khi có vài tài khoản bị khóa.

---

## 6. Điểm cần xác minh ở P2.2 (smoke run)

1. Probe chạy 1 vòng cho ra đúng chuỗi 200 → 401 → 401 → 403, và .jtl ghi `success=true` cho cả 4 bước.
2. Assertion `$.user.email == ${email}` đạt cho 3 VU × 4 vòng, chứng tỏ CSV gán user đúng.
3. JSON Assertion có filter `$[?(@.id == ${orderId})]` hoạt động đúng với bản JMeter đã cài.
