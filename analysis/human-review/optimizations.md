# Task 2: Phân loại đề xuất tối ưu của AI (P4.4), workflow v2

> **AI được đối chiếu:** `analysis/ai-raw-output/P4.4_ai_optimizations.md` (agent đọc `server.js` và `database.js`).
> **Tiêu chí:**
> - **Feasible**: làm được với code hiện tại **và** nhắm đúng nút cổ chai đã đo.
> - **Có điều kiện**: cần thay đổi khác đi kèm, hoặc lợi ích không chắc.
> - **Không phù hợp / hallucinated**: dựa trên giả định sai, hoặc không tác động tới workload đã đo.
>
> Mọi con số "kỳ vọng" của AI đều **chưa được đo** trên workflow v2.

## 1. Bảng phân loại

| # | Đề xuất của AI | Phân loại | Lý do (code thật và số đo) | Số kỳ vọng của AI |
|---|---|---|---|---|
| 1 | WAL + `synchronous=NORMAL` + `busy_timeout` làm mặc định (`database.js`) | **Feasible**, ưu tiên 1 | Nhắm đúng nút cổ chai: một kết nối, journal DELETE, fsync mỗi lệnh ghi. Workflow v2 có khoảng 1,87 lệnh ghi mỗi vòng. AI đọc đúng code hiện tại, kể cả khối `SQLITE_WAL` thêm vào cho thí nghiệm. Lưu ý: vẫn chỉ có **một kết nối**, nên các câu lệnh vẫn tuần tự trên kết nối đó; lợi ích chính là giảm fsync | "Trần +20–40%, điểm gãy lên 1.200–1.400 VU": hướng hợp lý, **chưa đo trên v2**. Một thí nghiệm WAL trên dữ liệu thăm dò ban đầu cho mức tăng throughput **thấp hơn** khoảng đó |
| 2 | Tách kết nối đọc (`OPEN_READONLY`) và kết nối ghi; `UV_THREADPOOL_SIZE=8` | **Có điều kiện** | Đúng là `node-sqlite3` tuần tự hóa câu lệnh trên một đối tượng `Database`. Có thêm kết nối đọc thì, **với WAL**, đọc mới chạy song song được với ghi. Phải có Đề xuất 1 trước. Kết nối đọc mở sau `initDatabase()`, mà `initDatabase()` lại DROP và tạo lại bảng khi khởi động, nên cần đảm bảo thứ tự khởi tạo | "Soak p95 đọc −50%": chưa có cơ sở đo |
| 3 | Gộp Cancel thành **một** `UPDATE … WHERE id = ? AND user_id = ? AND status IN ('pending','confirmed')`, dùng `this.changes` | **Feasible**, ưu tiên 1 | Nhắm đúng bước chậm nhất ở **mọi** kịch bản (`07_Cancel_Order`, Stress p95 1.115 ms toàn bài). Bỏ một lượt vào hàng đợi DB, **sửa luôn bug nghiệp vụ** (đang cho hủy đơn `shipping`) và race condition đọc-rồi-ghi. Câu SQL đúng với schema (`orders.status`, `user_id`) | "Stress avg 454 → khoảng 300 ms": hợp lý về hướng (đưa Cancel về mức của Buy_Now) |
| 4 | Chỉ UPDATE `login_attempts` khi khác 0 | **Feasible** | `server.js:47-50`: UPDATE chạy mỗi lần login đúng, kiểu fire-and-forget (không có callback, không được chờ trước `res.json`); AI đọc đúng chi tiết này. Ở Stress có khoảng 73 lệnh ghi thừa mỗi giây | "−18% lệnh ghi" (1,87 → 1,53): **đúng số học** |
| 5a | `UNIQUE INDEX users(email)` | **Có điều kiện**, lợi ích nhỏ | Login quét bảng 1.707 dòng, tốn khoảng vài chục µs; AI cũng tự nhận lợi ích nhỏ. `UNIQUE` sẽ **lỗi** nếu DB có email trùng, mà `/api/register` hiện cho phép trùng (B7) | Đúng là nhỏ |
| 5b | `INDEX orders(user_id)` "quan trọng cho soak dài" | **Không tác động tới workload đã đo** | Workflow v2 **không gọi** `/api/orders/my-orders`; xem đơn bằng `GET /api/orders/:id` (khóa chính). Index đúng cho `/my-orders` (bug P2), nhưng không cải thiện bất kỳ số liệu nào trong bài | – |
| 6 | Cache `categories` / `products` trong RAM, invalidate khi ghi | **Feasible** | 2 trên khoảng 6,2 request mỗi vòng truy vấn bảng 3 và 5 dòng, gần như tĩnh. Bỏ khỏi hàng đợi SQLite thì giải phóng chỗ cho các lệnh ghi. Cần invalidate ở `POST/PUT/DELETE /api/products` và `categories` (AI có nêu) | "−32% truy vấn DB": gần đúng (2 / 6,2; nếu tính Cancel có 2 truy vấn thì khoảng −30%) |
| 7 | Chỉ SELECT cột cần, không trả `password` (`/login`, `/users/me`) | **Feasible** (bảo mật) / lợi ích hiệu năng nhỏ | Đúng lỗi B2. Workflow v2 gọi `/users/me` mỗi vòng, nên mật khẩu bị gửi khoảng 236.000 lần trong bài Stress | "−15–25% bytes": nhỏ, đúng hướng |
| 8 | Thêm `if (err)` → 503 cho mọi callback | **Feasible** (độ tin cậy), **lý do kèm theo thì sai** | Phát hiện ở code là đúng: `server.js:113-115` (`/users/me`), `:336-338` (cancel báo thành công dù UPDATE lỗi). Nhưng kết luận "error rate 0% của bài này có thể che lỗi" thì **sai**: plan có assertion nội dung ở mọi bước và DB khớp từng đơn (`misinterpretations.md` N6) | – |
| 9 | Prepared statement dùng lại | **Có điều kiện**, lợi ích rất nhỏ | Chi phí parse SQL vài chục µs so với thời gian chờ hàng đợi hàng trăm ms ở tải cao | "−5–10% CPU DB": không có cơ sở đo; CPU không phải nút cổ chai |
| 10 | Cluster / PM2 4–6 worker; tách JMeter sang máy khác | Cluster: **không có cơ sở**. Tách JMeter: hợp lý nhưng **không cấp thiết** ở lần đo này | CPU node khi bão hòa chỉ 38–45% một core; SQLite chỉ có một writer, và **`initDatabase()` DROP toàn bộ bảng mỗi khi một process khởi động**, nên N worker sẽ xóa DB của nhau. AI có nêu điều kiện chuyển `userCarts` nhưng **bỏ sót** điều kiện này. Máy tạo tải: CPU máy ≤ 13%, không paging | "×1,5–2": không có cơ sở |

## 2. Tổng kết

| Loại | Đề xuất |
|---|---|
| Feasible, nhắm đúng nút cổ chai đo được | **1 (WAL), 3 (Cancel một câu UPDATE), 4 (bỏ UPDATE login), 6 (cache)** |
| Feasible nhưng là bảo mật / độ tin cậy, hoặc lợi ích nhỏ | 5a, 7, 8 (phần sửa code), 9 |
| Có điều kiện | 2 (cần WAL, đúng thứ tự khởi tạo) |
| Không tác động tới workload đo / không có cơ sở | 5b (index `orders.user_id` cho v2), 10 (cluster), lý do của 8 |

- **Tiến bộ so với lần phân tích đầu:** AI **đọc đúng code hiện tại**, kể cả chi tiết UPDATE fire-and-forget ở login và lỗi nghiệp vụ hủy đơn `shipping`. **Đề xuất 3 là đề xuất có giá trị nhất**: vừa tối ưu đúng bước chậm nhất, vừa sửa bug và race condition. Review thủ công trước đó chưa nêu ra.
- **Điểm yếu lặp lại:**
  1. Mọi mức cải thiện đều là ước lượng, nhưng được trình bày bằng bảng số cụ thể.
  2. Cluster được đề xuất mà bỏ qua bằng chứng CPU không phải nút cổ chai (AI không có số liệu tài nguyên), và bỏ sót việc `initDatabase()` xóa bảng khi khởi động.
  3. Một đề xuất (5b) không liên quan tới workload đang đo.
- **Kiểm chứng tiếp (P4.5):** áp dụng Đề xuất 1 rồi Đề xuất 3, mỗi lần chạy lại Stress v2 với cùng seed. Đo bậc mà throughput ngừng tăng (hiện là 1.260 VU) và p95 của `07_Cancel_Order`.
