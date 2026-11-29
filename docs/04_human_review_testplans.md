# Review test plan do AI sinh

> Mỗi plan có 2 phần:
> **A.** Lỗi mà AI **tự phát hiện** khi smoke-run bản nháp của nó (ghi lại trung thực; đây vẫn là output của AI).
> **B.** **Human review của sinh viên**. Bắt buộc theo đề: *AI sai/thiếu gì, đã sửa thế nào, vì sao AI sai (prompt / giới hạn model / đặc thù endpoint)*.

---

## Plan LOAD: `test-plans/23120382_Load_20261127.jmx`

### A. Lỗi phát hiện qua smoke run (2026-11-27, JMeter 5.6.3)

Bằng chứng: `evidence/smoke-p1.6/*.jtl` (chạy với `-Jsample_variables=email,iter` để ghi kèm user và số vòng).

| # | Bản nháp AI (v1) | Vấn đề | Bằng chứng | Đã sửa thành (v3) | Vì sao AI sai |
|---|---|---|---|---|---|
| A1 | If Controller login: `iter % RELOGIN_EVERY == 0` | Login lỗi ở vòng 0 thì vòng 1 và 2 vẫn chạy shopping với `token=NOT_FOUND`, nhận **403/400 dây chuyền**, làm error% bị đội lên giả | `02_negative_v1_bug_no_token.jtl`: u005 có `iter 1: 05_View_Cart 403, 06_Checkout 400` | Điều kiện `iter % N == 0 \|\| "${token}" == "NOT_FOUND"` | AI chỉ nghĩ đến "đường thành công" khi thiết kế (P1.2). Result Status Action Handler chỉ bỏ qua **vòng hiện tại**, AI không suy ra hệ quả ở các vòng sau |
| A2 | Sau khi sửa A1, không có think-time trước login | VU login lỗi lặp không nghỉ, khoảng **1.067 login/s** chỉ với 1 VU. Plan **tự gây quá tải** cho SUT, và mỗi lần đều ghi DB | `03_negative_v2_bug_hot_loop.jtl`: 8.534 request 403 trong 8 giây | Thêm Uniform Random Timer làm con của `01_Login` (mô phỏng thời gian nhập form) | Sửa A1 nhưng không kiểm tra hệ quả phụ. Lỗi chỉ lộ ra khi **chạy thật với dữ liệu sai** |
| A3 | (đã đúng từ đầu) CSV `users.csv` trong Once Only Controller | Đã kiểm chứng: thread 1-1/1-2/1-3 luôn dùng u001/u002/u003, login ở các vòng 0, 3, 6, …, 39 | `01_positive_v1_3VU.jtl` | – | Xác minh giả định [S] ở P1.3 |
| A4 | (đã đúng từ đầu) Assertion nội dung | Bắt được `{}` của sản phẩm 999 (`No results for path: $['id']`), body JSON hỏng, đơn hàng `NOT_FOUND` không có trong lịch sử | `02_negative_*.jtl` | – | – |

**Hệ quả của A2 lên mô hình tải (P1.4 §2):** vòng có login giờ có **4 điểm think-time** thay vì 3. Với N=3, think trung bình mỗi vòng tăng từ 3 lên 3,33 × think_avg, nên request/s mỗi VU **giảm khoảng 10%** (Load: ~0,95 thay vì 1,05). Cần cập nhật trong báo cáo.

### B. Human review của sinh viên (TỰ ĐIỀN, mở .jmx bằng JMeter GUI để soi từng phần tử)

Checklist gợi ý (đề bài nêu: *ramp-up/think-time không thực tế, sai số thread, assertion yếu, thiếu xử lý lockout*):

- [ ] Ramp-up 60 s cho 50 VU có hợp lý với máy mình không?
- [ ] Think-time 1–3 s có phản ánh hành vi người dùng thật không? Có ở đúng vị trí không?
- [ ] Số thread 50: có cơ sở không, hay chỉ là giả định?
- [ ] Assertion: còn lỗ hổng nào không (VD `02_Search` không kiểm tra kết quả có chứa từ khóa)?
- [ ] Lockout: Load không có probe, đã đủ chưa?
- [ ] `HTTP Request Defaults` timeout 5 s / 30 s có phù hợp không?
- [ ] Header `Authorization` đặt ở Simple Controller nên **cũng gửi cho cả `02`/`03`** (không cần token). Có ảnh hưởng gì không?
- [ ] Total checkout = `prodPrice × qty` chỉ đúng với **1 món** trong giỏ, nhưng giỏ thực tế tích lũy nhiều món (bug B3). Có cần tính lại không?

| # | Phần tử | Vấn đề tôi thấy | Sửa | Vì sao AI sai |
|---|---|---|---|---|
| B1 | | | | |

---

## Plan STRESS: `test-plans/23120382_Stress_20261127.jmx`

Sinh **tự động từ plan Load** bằng `scripts/derive_jmx.py --scenario stress`. Script chỉ thay Thread Group, listener (Aggregate Report), think-time mặc định (0,5–1,5 s), và thêm `LP_Lockout_Probe`. Đã kiểm tra 7 sampler `01`–`07` **giống hệt** plan Load. ⇒ Mọi sửa đổi workflow phải làm trên plan Load rồi sinh lại, **không sửa tay** plan Stress.

### A. Kết quả smoke run (2026-11-27, JMeter 5.6.3 + jpgc-casutg 2.10)

Lệnh thu nhỏ: `-Junit=S -Jtarget=6 -Jrampup=30 -Jsteps=3 -Jhold=10 -Jprobe_pace=2000 -Jprobe_duration=12`. Bằng chứng: `evidence/smoke-p1.7/01_stress_scaled_6VU_probe_pace2s.jtl`.

| # | Kiểm tra | Kết quả |
|---|---|---|
| A1 | Concurrency TG chia bậc | Số thread theo từng 5 giây: 2, 4, 4, 6, 6, … ✔. **Lưu ý:** mức tối đa đạt được ngay khi **bắt đầu bậc cuối**. Với tham số thật, 350 VU được giữ **4 phút** (phút 12–16): 2 phút của bậc cuối cộng 2 phút hold. P1.4 ghi "hold 2 phút" là chưa chính xác |
| A2 | Mỗi VU một user | 6 VU dùng u001–u006, không trùng ✔. Thứ tự gán **không** theo số thread (VU 1-1 nhận u002, VU 1-2 nhận u001), vì CSV All-threads cấp dòng theo thứ tự thread nào chạy trước. Chỉ cần không trùng là đạt |
| A3 | Probe | 5 chu kỳ đầu (lock001–005) đều đúng chuỗi **200 → 401 → 401 → 403**, `success=true` ✔ |
| A4 | Probe quay lại tài khoản còn đang khóa | Ở chu kỳ 6 (lock001 sau 10 s) có `LP_1` 403, `LP_2`/`LP_3` 403 nhưng mong đợi 401, nên tạo ra **3 lỗi**. Đây là lỗi **có chủ đích** do smoke dùng nhịp 2 s. Thông báo gài sẵn hiển thị đúng. Với nhịp thật 40 s: 5 × ~40 s ≈ 200 s > 180 s khóa (dư 20 s; khi SUT chậm thì chu kỳ còn dài hơn, càng an toàn) |
| A5 | Thiết kế có chủ ý **không** thêm "LP_1 lỗi → Start Next Thread Loop" | Nếu thêm, vòng lặp sẽ bỏ qua cả `LP_Pace` và sinh ra **vòng lặp nóng** giống lỗi A2 của plan Load. Giữ nguyên thì tối đa 3 lỗi mỗi chu kỳ, dễ nhận ra, và mọi label `LP_*` đều bị loại khi phân tích workflow |

### B. Human review của sinh viên (TỰ ĐIỀN)

Gợi ý thêm cho Stress:
- [ ] Bậc 50 VU và đỉnh 350 VU đã được hiệu chỉnh theo bước hiệu chuẩn (P1.4 §3) chưa, hay vẫn là ước tính?
- [ ] Think-time 0,5–1,5 s: thực tế hay chỉ để "ép tải"?
- [ ] Aggregate Report trong GUI có tốn RAM khi chạy 16 phút không? (Đo chính thức nên chạy non-GUI.)
- [ ] Probe chỉ chạy 1 VU: có đủ để kết luận "lockout vẫn hoạt động đúng dưới tải" không?

| # | Phần tử | Vấn đề tôi thấy | Sửa | Vì sao AI sai |
|---|---|---|---|---|
| B1 | | | | |

---

## Plan SPIKE: `test-plans/23120382_Spike_20261127.jmx`

Sinh từ plan Load bằng `scripts/derive_jmx.py --scenario spike`. 7 sampler workflow giống hệt Load. Phần thay đổi: **Ultimate Thread Group** (nền 20 VU suốt bài; +280 VU sau 120 s, ramp 10 s, giữ 60 s, tắt 5 s), listener **View Results Tree** với *Log/Display Only: Errors* bật, think-time 0,5–1,5 s.

### A. Kết quả smoke run (2026-11-27)

Lệnh thu nhỏ: `-Jbase_threads=2 -Jbase_hold=28 -Jspike_threads=6 -Jspike_delay=10 -Jspike_ramp=2 -Jspike_hold=8`. Bằng chứng: `evidence/smoke-p1.8/01_spike_scaled_2to8VU.jtl`.

| # | Kiểm tra | Kết quả |
|---|---|---|
| A1 | Hàm `${__P()}` bên trong bảng dữ liệu Ultimate TG có được thay giá trị không | ✔ Có. JMeter tạo đúng 2 + 6 = 8 thread, thời gian giữ khớp với giá trị truyền bằng `-J` |
| A2 | Đường cong tải | Số thread theo từng 2 s: 7–8 (spike) → 5 → 3 → 2 (giữ nền đến ~44 s) → 1 → 0. 784 mẫu, **0 lỗi** |
| A3 | Mỗi VU một user | 8 thread dùng 8 user khác nhau ✔. Tổng số thread của plan thật là 300, nhỏ hơn 400 user |
| A4 | Thời điểm khởi động thread nền | Ultimate TG khởi động thread nền thứ *i* ở thời điểm `i × ramp / số_thread`. Trong smoke (2 thread, ramp 20 s), thread đầu tiên khởi động ở giây 10, trùng lúc spike bắt đầu, nên trên đồ thị spike có vẻ ở "đầu bài". Với tham số thật (20 thread, ramp 20 s, spike ở giây 120), có **~100 s nền ổn định trước spike**. Đây là điều kiện cần để so sánh p95 trước, trong và sau spike |
| A5 | Listener "Errors only" | Chỉ có tác dụng trong GUI. Chạy non-GUI với `-l` thì file .jtl vẫn ghi **mọi** mẫu, nên không mất dữ liệu cho phân tích |

### B. Human review của sinh viên (TỰ ĐIỀN)

Gợi ý:
- [ ] Spike tăng 15 lần trong 10 s có phản ánh kịch bản thật nào không (flash sale, thông báo đẩy)?
- [ ] Giữ 60 s có đủ để thấy SUT bão hòa, hay cần lâu hơn?
- [ ] Sau spike còn ~2,5 phút nền: có đủ để đo **thời gian hồi phục** không?
- [ ] Tắt spike trong 5 s: các request đang chạy khi thread bị dừng có bị ghi thành lỗi giả không? Cần soi trong .jtl thật.

| # | Phần tử | Vấn đề tôi thấy | Sửa | Vì sao AI sai |
|---|---|---|---|---|
| B1 | | | | |

---

## Tổng hợp 3 report view (yêu cầu: 3 loại listener khác nhau, không lặp lại)

| Plan | Listener | Lý do chọn |
|---|---|---|
| Load | **Summary Report** | Tổng quan throughput, avg, error% cho tải ổn định |
| Stress | **Aggregate Report** | Có cột p90/p95/p99 theo label, cần để tìm bậc gãy |
| Spike | **View Results Tree (Errors only)** | Xem chi tiết từng request lỗi (mã, body) trong lúc spike, không tốn RAM cho request thành công |

Ngoài ra, cả 3 plan đều sinh **HTML Dashboard** (`-e -o`). Đây là output chung, không tính là "listener" trong plan.
