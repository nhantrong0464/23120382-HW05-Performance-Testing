# Task 2: Phân loại đề xuất tối ưu của AI (P4.4)

> **AI được đối chiếu:** `analysis/ai-raw-output/P4.4_ai_optimizations.md` (agent đã đọc `server.js` và `database.js`).
> **Tiêu chí:**
> - **Feasible**: làm được với code và thư viện hiện tại, **và** nhắm đúng nút cổ chai đã đo.
> - **Feasible có điều kiện**: làm được nhưng cần thay đổi khác đi kèm, hoặc lợi ích không chắc.
> - **Hallucinated / không phù hợp**: dựa trên giả định sai về code, hoặc không có tác dụng với workload này.
> Số kỳ vọng của AI (ví dụ "knee lên 450–500 VU") **đều chưa đo**, nên được đánh giá riêng ở cột cuối.

## 1. Bảng phân loại

| # | Đề xuất của AI | Phân loại | Lý do (dựa trên code thật và số liệu đo) | Số kỳ vọng của AI |
|---|---|---|---|---|
| Đ1 | `PRAGMA journal_mode=WAL` + `synchronous=NORMAL` (+ `busy_timeout`, `cache_size`, `temp_store`) trong `database.js` | **Feasible**, ưu tiên 1 | `database.js:5` mở một kết nối `sqlite3`, không có PRAGMA nào, nên đang dùng journal DELETE với `synchronous=FULL`: mỗi INSERT autocommit gây nhiều lần fsync. Stress cho thấy cả label **chỉ đọc** (Search, Product_Detail) cũng chậm gần bằng Checkout ⇒ đọc phải chờ ghi. WAL tách được đọc khỏi ghi. Lưu ý: vẫn chỉ có **một kết nối** nên các câu lệnh vẫn tuần tự trên kết nối đó; lợi ích chính đến từ việc giảm fsync. `cache_size`/`temp_store` gần như vô tác dụng với DB 7 MB | "Checkout 4 → 1–1,5 ms", "trần +20–40%": **hợp lý về hướng, độ lớn chưa kiểm chứng** ⇒ đo ở P4.5 |
| Đ2a | Index `orders(user_id, id DESC)` | **Feasible** | `server.js:313` có `WHERE user_id = ? ORDER BY id DESC`; `database.js:74-81` không có index nào ngoài PK. Cuối Stress bảng có 81.365 dòng, nên mỗi request My_Orders quét toàn bảng. Index ghép còn bỏ được bước sort | "My_Orders p95 Soak 30 → ≤ 10 ms": số gốc **30 ms là số bị cắt cửa sổ** (M5), số đúng là 22 ms. Hướng thì hợp lý |
| Đ2b | `UNIQUE INDEX users(email)` | **Feasible có điều kiện** | Đúng là login quét bảng users (`server.js:35`), nhưng bảng chỉ có **607 dòng** ⇒ lợi ích hiệu năng rất nhỏ (AI cũng thừa nhận). `UNIQUE` thay đổi nghiệp vụ: `/api/register` hiện cho phép email trùng, nên phải kiểm tra dữ liệu trùng trước khi tạo index, nếu không lệnh sẽ lỗi | – |
| Đ3 | Phân trang `/my-orders` (`LIMIT/OFFSET`) + chỉ chọn cột cần thiết | **Feasible** | Payload đo được tăng tuyến tính (Soak trung bình 2,6 → 30,6 KB). Soak cho thấy CPU mỗi request của node tăng khoảng 3,9 lần ở cùng throughput: chi phí `JSON.stringify` tăng theo dữ liệu, đúng như AI lập luận. **Đánh đổi:** thay đổi hợp đồng API, frontend và assertion "đơn vừa tạo có trong lịch sử" của plan vẫn đúng vì đơn mới nằm ở trang 1 (`ORDER BY id DESC`) | "receivedKB/s 1.899 → ~700": tính toán từ số toàn bài, hợp lý |
| Đ4 | Xóa giỏ sau checkout + gộp item + giới hạn 50 item | **Feasible**, ưu tiên 1 | `server.js:14` (`userCarts = {}`), `:290-295` chỉ `push`, `:297-309` không xóa ⇒ bug B3. Khớp số đo: View_Cart 1,2 → 12,9 KB, RAM node +1,8 MB/phút ở Soak. Gọi đây là "rò rỉ bộ nhớ" là **đúng một phần**: bộ nhớ tăng không giới hạn do dữ liệu nghiệp vụ, chứ không phải đối tượng bị bỏ quên | "Heap không còn tăng": hợp lý |
| Đ5a | Chỉ UPDATE `login_attempts` khi khác 0 | **Feasible** | `server.js:47-50` ghi DB ở **mọi** lần login thành công. Đo ở Stress: khoảng 25 login/s ⇒ khoảng 25 lệnh ghi thừa mỗi giây, cạnh tranh với khoảng 75 checkout/s. Đây là phát hiện tốt mà review thủ công trước đó đã bỏ sót | "giảm 25% transaction ghi": đúng số học (25 / (25 + 75)) |
| Đ5b | Không trả `password` trong response login | **Feasible** (bảo mật, không phải hiệu năng) | Đúng, xem bug đã ghi ở P1.1 | – |
| Đ5c | "`login_attempts + 2` ⇒ khóa sau 2 lần sai" | **Đúng** (bug chức năng) | Khớp thực nghiệm P1.5: sai 2 lần thì lần login tiếp theo bị 403 | – |
| Đ6a | Prepared statement / tham số hóa cho Search | **Feasible** (bảo mật) / **gần như không có lợi ích hiệu năng** | Sửa SQL injection ở `server.js:144` là cần thiết. Nhưng "biên dịch một lần, nhanh hơn 5–15%" với bảng 5 dòng là không đáng kể. Với `LIKE '%kw%'`, index trên `name` **không** dùng được dù có prepared statement; AI nhận ra đúng điều này và đề xuất FTS5 cho catalog lớn | "5–15%": không có cơ sở đo |
| Đ6b | Cache `/api/products` và `/:id` trong RAM (TTL 30–60 s) | **Feasible** | Dữ liệu sản phẩm gần như tĩnh; bỏ được 2/7 truy vấn mỗi vòng khỏi hàng đợi SQLite. Cần invalidate khi admin sửa sản phẩm (`PUT/DELETE /api/products`) | "p95 giảm 40–60% ở 560 VU": chưa kiểm chứng |
| Đ7 | Cluster / PM2 nhiều worker | **Feasible có điều kiện, lợi ích không chắc** | AI nêu đúng các điều kiện bắt buộc: chuyển giỏ ra khỏi RAM (Đ4), bật WAL + `busy_timeout`, và `initDatabase()` **DROP toàn bộ bảng mỗi lần khởi động** (`database.js:15-20, 117`) nên N worker sẽ xóa DB của nhau. Tuy nhiên số đo cho thấy nút cổ chai **không phải CPU** (node max 46% một core ở Stress). SQLite chỉ có một writer, nên checkout (khoảng 75 ghi/s) vẫn tuần tự. Lợi ích chỉ có ở phần đọc, sau khi đã bật WAL | "throughput ×1,5–2, knee ≥ 600 VU": **không có cơ sở**. Trên máy dùng chung JMeter, cluster còn tranh CPU/RAM với load generator |
| Đ8a | `express.json({limit})` thay `body-parser` | Feasible, **không phải tối ưu hiệu năng** | Hardening | – |
| Đ8b | `compression` middleware | **Không phù hợp với kịch bản này** | AI tự ghi chú "không nên dùng khi client và server cùng máy". Với localhost, nén chỉ tốn thêm CPU trên event loop, đúng là tài nguyên đang chịu tải | – |
| Đ8c | Thêm `if (err)` cho các callback `db.*` | **Feasible** | Đúng là `server.js:316` (my-orders) không kiểm tra `err`. Nếu gặp `SQLITE_BUSY`, server trả `res.json(undefined)` với mã 200 ⇒ JMeter chỉ bắt được nhờ assertion nội dung. Plan hiện có assertion "đơn vừa tạo có trong lịch sử" nên vẫn bắt được | – |
| Đ8d | Không DROP bảng khi khởi động, "vì Stress bắt đầu với `orderId` ~1.615" | **Lý do hallucinated**, đề xuất thì hợp lý | Xem M10: `orderId` đầu tiên ở Stress là **1**. Bỏ DROP để dữ liệu không mất là ý tốt cho production, **nhưng** trong bài này việc reset DB khi khởi động là **có chủ đích** để các lần chạy so sánh được với nhau. Bỏ nó đi sẽ làm ngược mục tiêu AI nêu ra | – |

## 2. Tổng kết

| Loại | Số đề xuất |
|---|---|
| Feasible, nhắm đúng nút cổ chai đo được | Đ1, Đ2a, Đ3, Đ4, Đ5a, Đ6b (6) |
| Feasible nhưng không phải hiệu năng, hoặc lợi ích không đáng kể | Đ2b, Đ5b, Đ6a, Đ8a, Đ8c (5) |
| Có điều kiện / lợi ích không có cơ sở | Đ7 |
| Không phù hợp hoặc dựa trên lý do bịa | Đ8b, lý do của Đ8d |

- **Điểm mạnh của AI ở P4.4:** đọc code rất chính xác (số dòng đúng, phát hiện lệnh UPDATE thừa ở login, phát hiện `initDatabase()` DROP bảng sẽ phá cluster). Lần này AI **không** mắc lỗi kinh điển "đề xuất connection pool cho SQLite" hay "index cho `LIKE '%kw%'`".
- **Điểm yếu:**
  1. Mọi con số kỳ vọng đều là ước lượng chưa đo, nhưng được trình bày bằng bảng có số cụ thể ("knee ≥ 600 VU"), dễ bị trích dẫn như sự thật.
  2. Một số số "hiện tại" lấy từ percentile bị cắt cửa sổ (M5).
  3. Đ7 bỏ qua bằng chứng CPU không phải nút cổ chai, vì AI không có số liệu tài nguyên.
- **Kiểm chứng tiếp (P4.5, bonus):** bật Đ1 (WAL) rồi chạy lại **Stress** với cùng seed, so sánh throughput bão hòa (628 req/s) và p95 từng bậc. Stress phù hợp hơn Load, vì ở Load hệ thống chưa bão hòa nên không thấy khác biệt.
