# P4.5 (bonus): Kiểm chứng tối ưu Đ1, bật SQLite WAL

> Chạy 2026-11-29, 18:32–19:10 (giờ máy) bằng `scripts/wal_experiment.ps1`.
> **Cùng máy, cùng plan** `23120382_Stress_20261127.jmx` (70 → 560 VU, 8 bậc × 2 phút + 2 phút giữ, think 0,5–1,5 s), cùng seed 600 user. Hai lượt chạy **liền nhau**: lượt **WAL** trước, lượt **gốc** (journal DELETE) sau.
> Thay đổi SUT: [`analysis/wal_experiment.patch`](wal_experiment.patch). `database.js` chạy `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL` khi `SQLITE_WAL=1`. Trước mỗi lượt, script xác nhận chế độ journal đọc từ file DB (`wal` / `delete`) và DB có **0 đơn**.
> Dữ liệu thô: `results/stress/23120382_Stress_20261127_{wal,baseline}.jtl`, `html-report_{wal,baseline}/`, `system_resources_{wal,baseline}.csv`, `node_resources_{wal,baseline}.csv`. Số liệu chuẩn: `analysis/ground_truth_stress_{wal,baseline}.md`.

## 1. Vì sao chạy lại cả lượt gốc

Bài Stress chính thức (15:05) bị paging do một tiến trình ngoài chiếm RAM. So WAL với bài đó sẽ lẫn cả tác động của paging. Chạy lại lượt gốc trong cùng điều kiện cho thấy **chính phép đo cũng dao động**: lượt gốc chạy lại bão hòa ở **khoảng 699 req/s**, bài 15:05 ở **khoảng 628–669 req/s**. Mọi so sánh dưới đây dùng **lượt gốc chạy lại**.

## 2. Kết quả theo bậc (cửa sổ 120 s, từ .jtl thô)

| VU | Mô hình (req/s) | **WAL** req/s | **Gốc** req/s | **WAL** p95 (ms) | **Gốc** p95 (ms) | Thay đổi p95 | p95 Checkout WAL / gốc |
|---|---|---|---|---|---|---|---|
| 70 | 131 | 132,6 | 132,5 | 2 | 4 | −50% | 2 / 6 |
| 140 | 263 | 264,9 | 263,8 | 2 | 7 | −71% | 2 / 10 |
| 210 | 394 | 396,0 | 397,9 | 4 | 4 | 0 | 5 / 6 |
| 280 | 525 | 525,7 | 523,1 | 8 | 14 | −43% | 8 / 17 |
| 350 | 657 | **654,6** | 642,9 | **21** | 61 | **−66%** | 22 / 77 |
| 420 | 788 | **738,9** | 699,0 | **136** | 226 | **−40%** | 147 / 239 |
| 490 | 919 | **789,3** | 661,0 ↓ | **346** | 543 | **−36%** | 390 / 554 |
| 560 | 1.051 | 847,3 ⚠ | 648,4 | 307 ⚠ | 972 | (không so được) | 344 ⚠ / 958 |
| 560 (giữ) | 1.051 | **725,3** | 605,0 | **463** | 1.198 | **−61%** | 485 / 1.227 |

⚠ Cửa sổ 840–960 s của lượt WAL có **13,8% lỗi `java.net.BindException`**, là lỗi phía máy tạo tải (§4). Cửa sổ này bị loại khỏi kết luận.

| Chỉ số | **WAL** | **Gốc (chạy lại)** | Chênh lệch |
|---|---|---|---|
| Throughput cao nhất (cửa sổ sạch) | **789 req/s** (490 VU) | 699 req/s (420 VU) | **+13%** |
| Bậc throughput bắt đầu **giảm** | không giảm đến 490 VU | 490 VU (699 → 661) | điểm gãy dịch lên ≥ 1 bậc |
| Mức ổn định tối đa (mọi label p95 < 500 ms) | **490 VU** (p95 cao nhất: Login 404 ms) | 420 VU (Search 255 ms; ở 490 VU Search lên 608) | **+70 VU (+17%)** |
| Ở 560 VU (giữ): throughput / p95 | 725 req/s / 463 ms | 605 req/s / 1.198 ms | +20% / −61% |
| Lỗi SUT (5xx, sai dữ liệu) | 0 | 0 | |
| Probe lockout | 26/26 chu kỳ đúng | 26/26 | WAL không ảnh hưởng logic khóa |

## 3. Diễn giải

- **WAL đúng là nhắm vào nút cổ chai.** Ngay ở tải thấp (70–140 VU), p95 của Checkout giảm từ 6–10 ms xuống 2 ms: mỗi lệnh INSERT không còn phải fsync file journal (`synchronous=NORMAL` trong WAL chỉ fsync khi checkpoint). Khi tải cao, lệnh đọc không còn bị chặn bởi lệnh ghi, nên p95 của **mọi** label giảm, kể cả Search và Product_Detail (chỉ đọc).
- **Kỳ vọng của AI (P4.4 Đ1) so với thực tế:**
  - AI dự đoán throughput trần tăng **20–40%** (lên 700–800 req/s); đo được **+13%** so với lượt gốc chạy lại (789 so với 699), hoặc +18–26% nếu so với bài 15:05 bị paging.
  - AI dự đoán knee lên **450–500 VU**; mức ổn định tối đa đo được là **490 VU** ✔.
  - AI dự đoán Checkout ở tải thấp từ 4 ms xuống **1–1,5 ms**; đo được p95 2 ms ở 70–140 VU, cùng hướng.

  ⇒ Hướng đúng, độ lớn throughput **được ước lượng hơi cao**. Ngay cả khi có WAL, SQLite vẫn chỉ có **một kết nối và một writer**, nên mọi câu lệnh vẫn tuần tự trên kết nối đó. Đây đúng là điều đã lưu ý khi phân loại Đ1 trong `human-review/optimizations.md`.
- WAL **không** giải quyết dữ liệu tích lũy (P2, P3): response My_Orders vẫn tăng (WAL 16,99 KB/resp, gốc 16,07 KB/resp trung bình cả bài).

## 4. Sự cố: cạn cổng TCP tạm trên máy tạo tải (BindException)

- **11.256 mẫu** `Non HTTP response message: Address already in use: getsockopt`, tất cả trong 840–960 s (mẫu đầu tiên ở giây 872). Các lỗi kéo theo (`Response was null`, Checkout 400, "đơn NOT_FOUND không có trong lịch sử") đều là hệ quả.
- **Nguyên nhân:** JMeter 5.x mặc định **đóng kết nối HTTP sau mỗi vòng lặp** (`httpclient.reset_state_on_thread_group_iteration=true`), nên cả hai lượt đều mở **khoảng 90 kết nối mới mỗi giây**. Mỗi kết nối đóng lại giữ một cổng ở trạng thái TIME_WAIT. Lượt WAL nhanh hơn nên tạo nhiều kết nối hơn; đến khoảng giây 870 thì chạm giới hạn cổng tạm của Windows. Sau đó lỗi tự làm tăng số kết nối mới (12.513/phút), và hết lỗi ở 960–1.080 s. Lượt gốc chậm hơn nên không chạm giới hạn.
- `results/stress/server_wal.err` có 1.725 lỗi `SyntaxError ... "price":NOT_FOUND ... is not valid JSON` từ body-parser. Đây là **lỗi dây chuyền**: `03_Product_Detail` bị BindException, nên JSON Extractor gán `price=NOT_FOUND`, rồi `04_Add_To_Cart` gửi body JSON không hợp lệ và server trả 400 dạng HTML (khớp 1.725 mẫu "Response không phải JSON"). Điều này lộ ra **một điểm yếu của plan**: không có điều kiện bỏ qua bước sau khi bước trích dữ liệu thất bại. Plan nên thêm If Controller `"${prodPrice}" != "NOT_FOUND"` hoặc Result Status Action Handler "Start Next Thread Loop" cho các bước đọc.
- ⇒ Đây là **giới hạn của máy tạo tải**, không phải của SUT. Plan cần sửa trước khi đo ở mức > 800 req/s:
  - đặt `httpclient.reset_state_on_thread_group_iteration=false` (giữ kết nối qua các vòng), **hoặc**
  - mở rộng dải cổng tạm (`netsh int ipv4 set dynamicport tcp start=10000 num=55000`, cần quyền admin), **hoặc**
  - tách máy tạo tải.

## 5. Hạn chế của thí nghiệm

1. **Mỗi cấu hình chỉ chạy 1 lần, theo thứ tự cố định** (WAL trước). Hai lượt gốc (15:05 và 18:51) đã chênh nhau khoảng 10% throughput bão hòa ⇒ các chênh lệch dưới khoảng 10% không đáng tin. Các chênh lệch p95 lớn (−36% đến −66%) và +70 VU mức ổn định thì vượt xa mức dao động đó.
2. **RAM:** lượt gốc bắt đầu với 3.486 MB trống (lượt WAL 5.055 MB). Ở bậc 490 VU, RAM trống của lượt gốc xuống 527 MB (paging tối đa 32.805 pages/s) ⇒ số liệu lượt gốc ở 490–560 VU **có thể bị phóng đại một phần**. Ở các bậc ≤ 420 VU, cả hai lượt không bị paging đáng kể, và WAL vẫn tốt hơn rõ (p95 −40% đến −66%).
3. `node_resources_wal.csv` chỉ ghi được 165 s đầu (monitor dừng sớm, chưa rõ nguyên nhân) ⇒ **không so được CPU node** giữa hai lượt. Lượt gốc: node tối đa 57% một core.
4. Không đối chiếu được số đơn trong DB với số checkout, vì DB đã bị reset khi lượt sau khởi động.

## 6. Kết luận

Bật WAL + `synchronous=NORMAL` (thay đổi 2 dòng, không đổi logic) giúp:
- **giảm p95 36–66%** ở mọi bậc từ 280 VU trở lên;
- **nâng mức ổn định tối đa từ 420 lên 490 VU**;
- **tăng throughput cao nhất khoảng 13%**;
- không phát sinh lỗi SUT nào.

Đề xuất Đ1 của AI được xếp **Feasible** là đúng. Mức tăng throughput nhỏ hơn AI dự đoán vì kết nối SQLite duy nhất vẫn là giới hạn.

Bước tiếp theo nếu muốn tăng thêm năng lực: index `orders(user_id)` + phân trang (Đ2a, Đ3) để giảm chi phí mỗi truy vấn đọc. Trước đó cần sửa giới hạn cổng của máy tạo tải (§4).
