# Kết quả SOAK chính thức: plan `23120382_Load_20261127.jmx` (chế độ Soak)

> Chạy 2026-11-29, 15:47:53–15:59:55 (giờ máy), non-GUI, `scripts/run_scenario.ps1 -Scenario Soak`, `HEAP=-Xms512m -Xmx1536m`.
> Tham số: `-Jthreads=260 -Jduration=720 -Jthink_offset=500 -Jthink_random=1000` (ramp-up 60 s mặc định của plan Load).
> Trạng thái trước khi chạy: server khởi động lại (DB tự reset), seed 600 + 5 user, 0 đơn, 0 tài khoản bị khóa, RAM trống khoảng 3,5 GB (`fczf` đã tắt, Chrome vẫn mở).
> Dữ liệu thô: `results/soak/23120382_Load_20261127_Soak.jtl` (336.320 mẫu), `results/soak/html-report/`, `results/soak/node_resources.csv` (node, mỗi 5 s), `results/soak/system_resources.csv` (toàn máy), `results/soak/jmeter.log`.
> Số liệu tính bằng `scripts/analyze_jtl.py --skip-first 60 --buckets 60` (ground truth: `analysis/ground_truth_soak.md`).

## 1. Vì sao 260 VU và think 0,5–1,5 s

- 260 VU = 75% × 350 VU, là mức ổn định tối đa đo ở Stress (P1.4 §4.4).
- Phải dùng **cùng think-time với Stress** (0,5–1,5 s). Nếu dùng think 1–3 s của plan Load, 260 VU chỉ tạo khoảng 247 req/s, tức khoảng 38% năng lực. AI phát hiện điểm này trước khi chạy; sinh viên chọn đổi think-time.
- Tải lý thuyết: 260 × 1,876 ≈ **488 req/s** (khoảng 75% của 650 req/s ở mức ổn định tối đa). Đo được **487,5 req/s** ✔.

## 2. Kết quả tổng (60–720 s, đã bỏ ramp-up)

| Chỉ số | Giá trị | Tiêu chí | Đạt? |
|---|---|---|---|
| Số mẫu | 321.218 (toàn bài 336.320) | – | |
| **Error** | **0 / 336.320** | < 1% | ✔ |
| Throughput | **487,5 req/s**, ổn định 485–491 req/s ở mọi phút trừ phút cuối | ≈ 488 | ✔ |
| p95 / p99 tổng | 17 / 51 ms | p95 < 500 ms | ✔ |
| p95 cao nhất theo label | `06_Checkout` 24 ms | < 500 ms | ✔ |
| Max | 445 ms | – | |

## 3. Suy giảm theo thời gian (nội dung chính của Soak)

Throughput **không đổi**, nhưng **thời gian phản hồi tăng dần** theo lượng dữ liệu tích lũy.

Avg / p95 (ms) và kích thước response theo cửa sổ 2 phút:

| Label | 0–2' | 2–4' | 4–6' | 6–8' | 8–10' | 10–12' | Tăng |
|---|---|---|---|---|---|---|---|
| 07_My_Orders | 1,9 / 5 · **2,6 KB** | 2,7 / 6 · 7,5 KB | 5,7 / 15 · 13,3 KB | 10,1 / 25 · 19,1 KB | 8,2 / 20 · 24,9 KB | 13,8 / 40 · **30,6 KB** | p95 **×8**, KB ×12 |
| 05_View_Cart | 0,5 / 1 · 1,2 KB | 0,5 / 1 · 3,3 KB | 1,3 / 3 · 5,7 KB | 1,8 / 5 · 8,1 KB | 1,1 / 3 · 10,5 KB | 2,0 / 7 · **12,9 KB** | p95 ×7, KB ×11 |
| 06_Checkout | 7,0 / 7 | 5,5 / 7 | 8,1 / 16 | 10,5 / 26 | 7,2 / 19 | 12,0 / 40 | p95 ×6 |
| 02_Search_Products | 1,1 / 3 | 1,3 / 4 | 3,3 / 11 | 6,4 / 20 | 4,3 / 15 | 8,9 / 34 | p95 ×11 |
| 01_Login | 4,9 / 5 | 3,2 / 5 | 6,1 / 14 | 8,8 / 24 | 5,3 / 17 | 11,0 / 41 | p95 ×8 |

p95 tổng theo phút: 4 → 5 → 5 → 8 → 15 → 19 → 21 → 15 → 14 → 16 → **40** ms.

Nhận xét:
- Kích thước response của `07_My_Orders` và `05_View_Cart` **tăng tuyến tính**, khoảng +2,9 KB/phút và +1,2 KB/phút. Mỗi user checkout khoảng 204 lần trong 12 phút. Giỏ hàng trong RAM **không bao giờ bị xóa** sau checkout (bug B3), và lịch sử đơn **không phân trang** (`SELECT *` không có index `orders(user_id)`).
- Các label **không** trả về nhiều dữ liệu (Search, Login, Product_Detail) **cũng chậm dần** như vậy. Lý do: tất cả dùng chung một event loop Node và một kết nối SQLite. Mỗi lần serialize JSON lớn hoặc quét bảng `orders` (52.990 dòng cuối bài) làm các request khác phải xếp hàng lâu hơn.
- Suy giảm **không đơn điệu**: phút 8–10 tốt hơn phút 6–8. *Giả thuyết chưa kiểm chứng:* GC của V8 hoặc checkpoint của SQLite; cần log GC (`node --trace-gc`) để xác nhận.
- Phút cuối (660–720 s) có throughput 472 req/s, một phần do JMeter dừng thread khi hết `duration` (giống Load). Nhưng p95 40 ms là **tăng thật**, vì trùng xu hướng tăng KB.

## 4. Tài nguyên backend (`node_resources.csv`)

| Cửa sổ | CPU node (% một core) avg / max | WorkingSet avg / max (MB) | Private max (MB) |
|---|---|---|---|
| 0–2' | 2,9 / 5,3 | 81 / 87 | 103 |
| 2–4' | 6,0 / 11,4 | 93 / 96 | 112 |
| 4–6' | 6,4 / 9,3 | 96 / 98 | 113 |
| 6–8' | 7,9 / 12,4 | 99 / 101 | 116 |
| 8–10' | 9,2 / 12,7 | 102 / 103 | 117 |
| 10–12' | **11,2** / 14,9 | **103** / 104 | **118** |

- **CPU tăng khoảng 3,9 lần ở cùng throughput** (2,9% → 11,2% một core). Tức là **chi phí CPU cho mỗi request tăng theo dữ liệu tích lũy**: serialize JSON của giỏ hàng và lịch sử đơn ngày càng lớn. Đây là dấu hiệu suy giảm rõ nhất.
- **RAM tăng chậm và đều**: WorkingSet 81 → 103 MB (khoảng **+1,8 MB/phút**), Private 103 → 118 MB (khoảng +1,3 MB/phút). Phần tăng khớp với giỏ hàng trong RAM: 50.724 dòng giỏ hàng sau 12 phút. **Memory ceiling trong 12 phút: 104 MB WS / 118 MB private.** Chưa có dấu hiệu rò rỉ ngoài phần dữ liệu giỏ hàng; handles ổn định ở 494.
- File `database.sqlite` cuối bài: 6,7 MB.

Toàn máy (`system_resources.csv`): CPU avg 4,3%, max 11,4%; RAM trống **không dưới 2,7 GB**; Pages/s max 4.616; java tối đa 567 MB ⇒ **không bị paging làm nhiễu**.

## 5. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| 260 VU ↔ 260 email khác nhau | ✔ |
| `01_Login` trả 403 | 0 ✔ |
| **Số đơn trong DB = số checkout thành công** | **52.990 = 52.990** ✔ |
| Assertion đọc-sau-ghi (`07_My_Orders`) | 0 lỗi ✔ |
| jmeter.log có ERROR / OutOfMemory | 0 ✔ |

## 6. Ngưỡng chịu đựng (endurance threshold)

- **Trong 12 phút ở 75% năng lực: chưa chạm ngưỡng.** Không lỗi, p95 tối đa 40 ms, còn cách rất xa 500 ms.
- **Nhưng có xu hướng suy giảm rõ ràng và chưa bão hòa**: p95 tăng khoảng 10 lần, CPU cho mỗi request tăng khoảng 4 lần, kích thước response tăng tuyến tính. Nguyên nhân là **dữ liệu tích lũy không giới hạn** (giỏ hàng không bị xóa, đơn hàng không phân trang), không phải rò rỉ bộ nhớ.
- **Không ngoại suy chính xác được thời điểm gãy** từ 12 phút dữ liệu, vì suy giảm không đơn điệu. Ước lượng thô: nếu CPU mỗi request tiếp tục tăng tuyến tính khoảng 0,7 điểm %/phút, node vẫn còn xa mức bão hòa một core sau 1–2 giờ. Tuy nhiên Stress cho thấy nút cổ chai thật là hàng đợi SQLite, nên điểm gãy có thể đến sớm hơn nhiều. ⇒ **Muốn tìm ngưỡng thật cần Soak dài hơn (≥ 60 phút).** Giới hạn 12 phút là do thời gian làm bài.
- Kết quả này nối tiếp quan sát từ Load: ở 50 VU, `07_My_Orders` lên 12,6 KB sau 10 phút. Ở 260 VU với think ngắn hơn, nó lên 30,6 KB sau 12 phút.

## 7. Đề xuất (đưa vào Task 2 / tối ưu)

1. Xóa giỏ hàng sau checkout thành công (sửa bug B3). Đây là nguyên nhân chính khiến `05_View_Cart` phình to và RAM tăng đều.
2. Phân trang `/api/orders/my-orders` (`LIMIT/OFFSET`) + index `orders(user_id)`.
3. `PRAGMA journal_mode=WAL` để lệnh đọc không phải chờ lệnh ghi.
4. Chạy lại Soak sau khi sửa và so sánh độ dốc p95 / CPU mỗi request.

## 8. Bằng chứng còn thiếu (sinh viên)

- [ ] Ảnh HTML dashboard `results/soak/html-report/index.html`: Response Times Over Time (thấy rõ xu hướng tăng), Transactions per Second (đường phẳng)
- [ ] Biểu đồ RAM/CPU node theo thời gian từ `node_resources.csv` (memory ceiling)
- [ ] Ảnh hoặc video có JMeter + resource monitor cùng khung
