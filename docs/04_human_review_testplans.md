# Review test plan do AI sinh: workflow v2 (2026-11-30)

> Plan: `test-plans/23120382_{Load,Stress,Spike}_20261130.jmx`, sinh từ `test-plans/workflow_v2.json` bằng `scripts/build_plans_v2.py`.
> Smoke: `evidence/smoke-v2/`.

## A. Kiểm chứng bằng smoke (AI thực hiện, JMeter 5.6.3 + jpgc-casutg 2.10)

| # | Kiểm tra | Bằng chứng | Kết quả |
|---|---|---|---|
| A1 | Luồng đúng thứ tự, mỗi VU một user | `01_positive_3VU.jtl` (3 VU, 45 s): 144 mẫu, 0 lỗi. Thread 1-1, 1-2, 1-3 dùng 3 user khác nhau; login ở vòng 0, 3, 6 | ✔ |
| A2 | Tần suất nhánh có điều kiện | Cùng file: hủy đơn 7/22 vòng (thiết kế 1/3), cập nhật hồ sơ 3 lần (mỗi 5 vòng) | ✔ |
| A3 | Đọc sau ghi | `06_Order_Detail` khớp `status`, `total_amount = price × qty`, `user_id`; `08_Verify_Canceled` thấy `canceled` | ✔ 0 lỗi |
| A4 | **Nhánh lỗi không tạo vòng lặp nóng** (bài học từ bản plan đầu tiên do AI sinh: khi login lỗi, plan lặp login liên tục không có think-time) | `02_negative_wrong_password_2VU.jtl` (mật khẩu sai): 29 request trong 30 s cho 2 VU, tức khoảng 0,5 req/s mỗi VU. Login 401 → 403 (bị khóa); không bước mua hàng nào chạy khi chưa có token | ✔ Bản plan đầu tiên (trước khi sửa) tạo khoảng 1.067 req/s chỉ với 1 VU |
| A5 | Không lỗi dây chuyền khi thiếu dữ liệu (bài học từ một lần chạy thăm dò: khi một bước đọc lỗi, bước sau gửi body `"price":NOT_FOUND`) | Bước `04_Browse_Products` và `05_Buy_Now` có "lỗi → Start Next Thread Loop"; Groovy đặt `prodId = NOT_FOUND` trước khi xử lý | ✔ Theo thiết kế; chưa gặp lỗi thật để kiểm chứng |
| A6 | Probe khóa tài khoản (Stress) | `03_stress_scaled_12VU_probe.jtl`: 5/5 chu kỳ đúng 200 → 401 → 401 → 403; 12 VU dùng 12 user | ✔ |
| A7 | Đường cong tải của Spike | `04_spike_scaled_2to8VU.jtl`: số thread theo cửa sổ 4 s là 2, 2, 8, 8, 8, 8, 3, 2… | ✔ |
| A8 | Ba plan dùng cùng một workflow | Cả ba sinh từ cùng `workflow_v2.json`; chỉ khác Thread Group (Thread Group / Concurrency / Ultimate) và listener | ✔ |

### Lỗi AI gặp trong quá trình làm v2

| # | Lỗi | Sửa | Vì sao |
|---|---|---|---|
| V1 | Lần chạy smoke âm đầu tiên dùng `-Jdata_dir=../…` trong PowerShell, khiến JMeter **xóa** thuộc tính (`Removing JMeter property: data_dir`), không chạy gì | Đặt tham số `-J…` trong ngoặc đơn | PowerShell tách tham số chứa `=` và `/`; đây là lỗi môi trường, không phải lỗi plan |
| V2 | (Thiết kế) Nếu dùng hai JSON Extractor riêng cho `id` và `price` với match ngẫu nhiên, hai giá trị có thể thuộc **hai sản phẩm khác nhau** | Dùng một JSR223 PostProcessor (Groovy) chọn một sản phẩm rồi lấy cả `id` lẫn `price` | AI phát hiện trước khi sinh plan; chưa từng xảy ra trong số liệu |
| V3 | Plan đầu tiên dự kiến dùng `apply-coupon` trong luồng | Bỏ, để nhóm Coupon chỉ dùng cho demo Agent Skill | Tránh trùng nhóm endpoint giữa luồng chính và demo skill |

## B. Human review của sinh viên (TỰ ĐIỀN: mở từng .jmx bằng JMeter GUI)

| # | Phần tử / vấn đề | Nhận xét của tôi | Sửa gì (nếu có) | Vì sao AI sai / bỏ sót |
|---|---|---|---|---|
| B1 | | | | |
| B2 | | | | |
| B3 | | | | |

Gợi ý điểm nên soi:
- Think-time có hợp lý cho "khách quen" không?
- Tỉ lệ hủy đơn 1/3 có quá cao so với thực tế không?
- `09_Update_Profile` ghi đè `name` thành "Perf User N": có ảnh hưởng gì không?
- Assertion `total_amount == ${total}`: SUT tin `total` của client (B4), nên assertion này chỉ chứng minh dữ liệu được lưu đúng, không chứng minh giá đúng.

## 3 report view (không lặp lại)

| Plan | Listener |
|---|---|
| `23120382_Load_20261130.jmx` | Summary Report |
| `23120382_Stress_20261130.jmx` | Aggregate Report |
| `23120382_Spike_20261130.jmx` | View Results Tree (Log/Display Only: Errors) |
