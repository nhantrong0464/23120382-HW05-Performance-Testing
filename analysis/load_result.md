# Kết quả LOAD chính thức, workflow v2: `23120382_Load_20261130.jmx`

> Chạy 2026-11-30, 19:13–19:23 (giờ máy), non-GUI, `scripts/run_all_v2.ps1` → `run_scenario.ps1 -Scenario Load`.
> Trạng thái trước khi chạy: server khởi động lại (DB tự reset, journal DELETE), seed 600 + 5 user, **0 đơn, 0 tài khoản bị khóa**, RAM trống 7.271 MB.
> Dữ liệu thô: `results/load/23120382_Load_20261130.jtl` (29.042 mẫu), `results/load/html-report/`, `results/load/node_resources.csv`, `results/load/system_resources.csv`, `results/load/jmeter.log`.
> Số liệu: `scripts/analyze_jtl.py --skip-first 60` → `analysis/ground_truth_load.md`.

## 1. Cấu hình

50 VU · ramp-up 60 s · 600 s · think 1–3 s (trước Login, Browse, Buy Now, Cancel, Update) · login lại mỗi 3 vòng · listener **Summary Report**.

## 2. Kết quả tổng (toàn bài; bỏ 60 s đầu thì số gần như không đổi)

| Chỉ số | Giá trị | Tiêu chí | Đạt? |
|---|---|---|---|
| Số mẫu / lỗi | 29.042 / **0** | < 1% | ✔ |
| **Throughput** (ổn định, 120–600 s) | **54,1–54,2 req/s** | mô hình 50 × 1,08 = 54 req/s | ✔ khớp |
| p95 / p99 tổng | **4 / 7 ms** | p95 < 500 ms | ✔ |
| p95 cao nhất theo label | `07_Cancel_Order` **7 ms**; `05_Buy_Now` 6 ms | < 500 ms | ✔ |
| Max | 197 ms (`05_Buy_Now`) | | |

## 3. Theo label

| Label | Nhóm | N | Avg | p95 | p99 | Max | KB/resp |
|---|---|---|---|---|---|---|---|
| 01_Login | auth | 1.559 | 1,5 | 2 | 5 | 42 | 0,68 |
| 02_View_Profile | auth | 4.680 | 0,7 | 1 | 3 | 6 | 0,50 |
| 03_List_Categories | read | 4.680 | 0,5 | 1 | 2 | 4 | 0,35 |
| 04_Browse_Products | read | 4.690 | 1,2 | 2 | 3 | 173 | 1,21 |
| **05_Buy_Now** | transactional | 4.687 | **3,9** | 6 | 11 | 197 | 0,31 |
| 06_Order_Detail | read | 4.687 | 0,7 | 2 | 3 | 11 | 0,42 |
| **07_Cancel_Order** | transactional | 1.561 | **4,0** | **7** | 19 | 85 | 0,30 |
| 08_Verify_Canceled | read | 1.561 | 0,7 | 1 | 3 | 6 | 0,42 |
| **09_Update_Profile** | transactional | 937 | **3,8** | 6 | 9 | 89 | 0,29 |

- Ba bước **ghi DB** (Buy Now, Cancel, Update Profile) có avg khoảng 4 ms, chậm **3–8 lần** các bước đọc (0,5–1,5 ms). Lý do: mỗi lệnh INSERT/UPDATE tự commit và fsync file journal.
- Tần suất các nhánh khớp thiết kế: Login = 1/3 số vòng (1.559 / 4.680); hủy đơn = 0,332 số đơn; cập nhật hồ sơ = 1/5 (937).
- **Kích thước response không tăng theo thời gian.** Luồng không dùng giỏ hàng (vốn không bao giờ bị xóa, bug P3); xem đơn theo id (khóa chính) nên không phụ thuộc số đơn tích lũy. p95 ổn định 4 ms ở mọi cửa sổ 120 s.

## 4. Tài nguyên

| Chỉ số | Giá trị |
|---|---|
| CPU node (% **một** core) | avg **0,72%**, max 2,8% |
| RAM node (WorkingSet) | 47 → max **88 MB** (cuối bài 87 MB) |
| Toàn máy | RAM trống tối thiểu 6.165 MB, CPU tối đa 15% |

## 5. Tính toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| 50 VU ↔ 50 user khác nhau | ✔ |
| Login 403 (khóa ngoài ý muốn) | 0 ✔ |
| **Mỗi đơn vừa tạo đều đọc lại được đúng** (`06_Order_Detail`: status pending, total_amount, user_id) | **4.957 / 4.957** ✔ |
| Mỗi đơn hủy đều chuyển sang `canceled` (`08_Verify_Canceled`) | 1.645 / 1.645 ✔ |
| Đối chiếu tổng số đơn trong DB sau bài | ✘ **Không đo được**: lệnh đếm của `run_all_v2.ps1` lỗi dấu nháy trong PowerShell, và DB đã reset khi bài Stress bắt đầu. Kiểm tra theo từng đơn ở 2 dòng trên thay thế cho phép đối chiếu này |

## 6. Kết luận Load

**ĐẠT**: 0% lỗi, p95 4 ms, throughput khớp mô hình. Ở 50 VU, SUT dùng dưới 3% một core và dưới 90 MB RAM. Các bước ghi DB đắt hơn đọc 3–8 lần, nên dự kiến Stress sẽ gãy do hàng đợi ghi SQLite. Workflow có khoảng 1,87 lệnh ghi mỗi vòng.

**[SV]** Ảnh JMeter + Task Manager cùng khung (lấy từ video), ảnh HTML dashboard.
