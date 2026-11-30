# Kịch bản quay video demo HW05, workflow "Account & Orders" (≥ 6 phút, dự kiến khoảng 14 phút)

> **Yêu cầu của đề:** YouTube **unlisted**, **≥ 6 phút tổng** (được chia thành nhiều clip, mỗi kịch bản một clip), **giọng tiếng Việt của chính bạn**, **công cụ (JMeter) và resource monitor cùng khung hình**.
> File này là **video liền một mạch**. Nếu muốn quay từng clip ngắn, dùng [`VIDEO_SCRIPT_CLIPS.md`](VIDEO_SCRIPT_CLIPS.md). Video Agent Skill: [`VIDEO_SCRIPT_SKILL.md`](VIDEO_SCRIPT_SKILL.md).
> Phần "Lời gợi ý" chỉ là **ý chính**. Hãy nói bằng lời của bạn, đừng đọc nguyên văn.
> Video chạy lại **bản rút gọn** của từng kịch bản (2,5–3 phút) để thấy tool và monitor hoạt động. Số liệu chính thức lấy từ các lần chạy non-GUI đầy đủ trong `results/` và được trình bày ở cảnh 7.

---

## 0. Chuẩn bị (không quay)

### Phần mềm quay
- **OBS Studio**: Source = *Display Capture* (cả màn hình) + *Audio Input Capture* (micro); 1920×1080, 30 fps, mp4. Quay thử 10 giây để kiểm tra tiếng.
- ⚠ **Không dùng Xbox Game Bar (Win+Alt+R)**: nó chỉ quay một cửa sổ.

### Máy
- **Tắt mọi thứ chiếm port 3000** (dự án Next.js, `pnpm dev`…) và ứng dụng nặng: Chrome, Discord, Zalo, Slack, SQL Server nếu không cần.
- **RAM trống ≥ 5 GB** (Task Manager > Performance > Memory). Tắt thông báo. Chữ trong PowerShell để to.

### Bố cục màn hình (giữ suốt cảnh 3–6)

```
┌──────────────────────────────────────┬───────────────────────────┐
│                                      │  Task Manager > Details   │
│   JMeter GUI                         │  (node.exe, java.exe:     │
│   (listener đang chạy)               │   CPU, Memory, PID)       │
│                                      ├───────────────────────────┤
│            ~60% màn hình             │  PowerShell:              │
│                                      │  monitor_node.ps1         │
└──────────────────────────────────────┴───────────────────────────┘
```

- **Task Manager:** tab *Details*, bật các cột **CPU**, **Memory (active private working set)**, **PID**.
- **Monitor console** (mở lại sau mỗi lần reset, vì PID đổi):
  ```powershell
  cd "D:\Kiểm thử phần mềm\HW5"
  powershell -ExecutionPolicy Bypass -File scripts\monitor_node.ps1 -Out results\demo_node.csv -IntervalSec 5
  ```

### Lệnh dùng nhiều lần (để sẵn trong Notepad)

```powershell
# (A) Reset SUT: restart server (DB tự reset) + seed 1.700 user + in "orders = 0 | users = 1707 | dang bi khoa = 0" và PID node
cd "D:\Kiểm thử phần mềm\HW5"
powershell -ExecutionPolicy Bypass -File scripts\demo_reset.ps1

# (B) Mở JMeter GUI với một plan. Luôn cd vào test-plans, dùng đường dẫn tương đối, và đặt mỗi tham số -J trong ngoặc đơn
cd "D:\Kiểm thử phần mềm\HW5\test-plans"
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t <plan>.jmx -q hw05.properties '<-J…>' '<-J…>'
```

Tập dượt toàn bộ một lần trước khi quay thật.

---

## 1. Mở đầu (0:00–0:40)

**Màn hình:** README trên GitHub (`https://github.com/nhantrong0464/23120382-HW05-Performance-Testing`).

**Lời gợi ý:**
- Họ tên, MSSV, bài HW05 kiểm thử hiệu năng có AI hỗ trợ.
- SUT: backend EShop (Node.js + Express + SQLite). Công cụ: JMeter 5.6.3; AI: Claude Code.
- Nội dung: workflow → chạy trực tiếp Load, Stress, Spike, Soak với JMeter và monitor cùng khung → kết quả chính thức → AI (Task 2), CPT (Task 3), bug.

## 2. Workflow và môi trường (0:40–2:30)

**Màn hình:**
1. `docs/02_workflow_design.md`: sơ đồ luồng và bảng §2 so sánh với workflow của bạn cùng nhóm.
2. `evidence/hardware/DxDiag.txt`: dòng **Machine name: DESKTOP-H61AH5R**.
3. Chạy lệnh **(A)**. Cửa sổ node hiện log server; console in `orders = 0 | users = 1707 | dang bi khoa = 0`.
4. Mở `monitor_node.ps1` ở góc phải dưới.

**Lời gợi ý:**
- Workflow mô phỏng **khách quen quản lý tài khoản và đơn hàng**:
  - đăng nhập (mỗi 3 vòng), xem hồ sơ, xem danh mục, duyệt sản phẩm theo danh mục, mua ngay, xem chi tiết đơn;
  - khoảng 1/3 số vòng thì hủy đơn rồi kiểm tra đã hủy;
  - mỗi 5 vòng thì cập nhật địa chỉ.
- Phủ đủ 3 nhóm: auth (login, hồ sơ), read (danh mục, sản phẩm, chi tiết đơn), transactional (mua, hủy, sửa hồ sơ).
- Không trùng với bạn cùng nhóm: bạn ấy đi Search → Detail → giỏ hàng; hai luồng chỉ chung Login và Checkout.
- Hostname trùng với các bài HW trước. JMeter và server chạy chung máy, nên theo dõi cả `node.exe` lẫn `java.exe`.
- Server **tự xóa và tạo lại DB** khi khởi động. Seed tài khoản test, **mỗi người dùng ảo một tài khoản**. Cơ chế khóa: sai 2 lần là khóa 180 giây, nên trước mỗi kịch bản đều kiểm tra 0 tài khoản bị khóa.

## 3. LOAD, chạy trực tiếp (2:30–5:00)

**Lệnh** (sau (A)):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Load_20261130.jmx -q hw05.properties '-Jthreads=50' '-Jrampup=30' '-Jduration=150'
```

**Màn hình:**
1. Bấm lần lượt trong cây plan:
   - `TG_Account_Orders_Load` (50 thread);
   - `00_Once_Per_VU` → CSV `users.csv`;
   - If Controller của login;
   - `04_Browse_Products` → **JSR223 PostProcessor** (Groovy chọn sản phẩm theo danh mục, tính `total`);
   - `06_Order_Detail` → các assertion `status == pending`, `total_amount`, `user_id`;
   - If Controller của `07_Cancel_Order` và `09_Update_Profile`.
2. Bấm **Summary Report**, rồi ▶ Start.
3. Trong khoảng 2,5 phút: chỉ vào cột #Samples, Error % = 0, Throughput khoảng 50; Task Manager (`node.exe` CPU gần 0–2%, RAM khoảng 50–90 MB); console monitor.

**Lời gợi ý:**
- Think-time 1–3 s. Mỗi người dùng ảo tạo khoảng 1,08 request/s, nên 50 VU cho khoảng 54 req/s.
- Đọc sau ghi: mỗi đơn vừa mua đều được đọc lại để kiểm tra trạng thái, tổng tiền và chủ đơn.
- Đang chạy GUI chỉ để minh họa. Số liệu chính thức chạy non-GUI 10 phút: **0 lỗi**, 54,1 req/s, p95 4 ms. Ba bước ghi DB (mua, hủy, sửa hồ sơ) chậm hơn bước đọc 3–8 lần.

## 4. STRESS, chạy trực tiếp bản rút gọn (5:00–8:00)

**Lệnh** (chạy (A) trước, mở lại monitor):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Stress_20261130.jmx -q hw05.properties '-Jtarget=840' '-Jsteps=4' '-Jrampup=120' '-Jhold=30' '-Jstep_unit=S' '-Jprobe_delay=20' '-Jprobe_duration=170'
```
(4 bậc × 30 s: 210 → 420 → 630 → 840 VU, giữ 30 s; khoảng 2,5 phút. Nếu GUI giật ở 840 thread, dùng `-Jtarget=630 -Jsteps=3 -Jrampup=90`.)

**Màn hình:**
1. Bấm `TG_Account_Orders_Stress` (**Concurrency Thread Group**), chỉ vào Target / Steps / Hold. Bấm `LP_Lockout_Probe` (200 → 401 → 401 → 403).
2. Bấm **Aggregate Report**, rồi ▶ Start.
3. Mỗi bậc (30 s): chỉ vào cột 95% Line của Aggregate Report, dòng `07_Cancel_Order`, và **CPU `node.exe`**.

**Lời gợi ý:**
- Bản chính thức: 210 → 1.680 VU, 8 bậc × 2 phút. Lượt đầu chỉ tới 560 VU **chưa gãy**, nên phải mở rộng.
- Probe kiểm tra cơ chế khóa **vẫn đúng khi hệ thống chịu tải**. Assertion so đúng mã 401/403 mong đợi.
- Quan sát: p95 tăng nhanh nhưng **CPU node vẫn dưới 50% một core**. Nút cổ chai không phải CPU.
- Kết quả chính thức:
  - throughput tăng tới khoảng **1.650 req/s ở 1.260 VU** rồi **đi ngang**: đó là điểm gãy;
  - mức ổn định tối đa (mọi bước p95 < 500 ms) là **840 VU**;
  - **0 lỗi** trên 1,46 triệu request: hệ thống xếp hàng chứ không sập.
- Nguyên nhân: SQLite chỉ có một kết nối và fsync mỗi lần ghi. Bước chậm nhất luôn là **hủy đơn** (đọc rồi ghi).
- Sau bài, số đơn trong DB **khớp đúng** số lần mua thành công: 235.773 đơn.

## 5. SPIKE, chạy trực tiếp bản rút gọn (8:00–10:00)

**Lệnh** (chạy (A) trước, mở lại monitor):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Spike_20261130.jmx -q hw05.properties '-Jbase_hold=150' '-Jspike_delay=50' '-Jspike_hold=40'
```
(Nền 20 VU; giây 50 thêm 280 VU trong 10 s, giữ 40 s rồi tắt. Khoảng 3 phút.)

**Màn hình:**
1. `TG_Account_Orders_Spike` (**Ultimate Thread Group**): bảng 2 dòng và đồ thị số thread dự kiến.
2. **View Results Tree** (chế độ *Errors only*), rồi ▶ Start.
3. Lúc spike (khoảng giây 50–100): CPU node tăng vọt rồi giảm; View Results Tree **vẫn trống**.

**Lời gợi ý:**
- Mô phỏng flash sale: tải tăng **15 lần trong 10 giây**.
- Chính thức: lúc đỉnh 300 VU, throughput 636 req/s (98% mô hình), p95 từ 5 lên 9 ms, **hồi phục trong 10–20 giây**. 300 VU vẫn còn xa mức ổn định tối đa 840 VU.
- Ba plan dùng **cùng một workflow**, mỗi plan một listener khác nhau: Summary Report, Aggregate Report, View Results Tree.

## 6. SOAK, chạy trực tiếp bản rút gọn (10:00–11:30)

**Lệnh** (chạy (A) trước; Soak dùng plan Load):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Load_20261130.jmx -q hw05.properties '-Jthreads=630' '-Jrampup=30' '-Jduration=120' '-Jthink_offset=500' '-Jthink_random=1000'
```

**Màn hình:** Summary Report (Throughput đứng khoảng 1.200–1.300) và cột RAM của `node.exe` trong Task Manager / monitor (đứng ở khoảng 120–130 MB).

**Lời gợi ý:**
- Soak = 75% mức ổn định tối đa = 630 VU, chính thức chạy 12 phút.
- **Endurance threshold:** **1.296 req/s** ổn định, **p95 119 ms** đi ngang suốt bài, **RAM node tối đa 128 MB**, **0 lỗi**, không suy giảm, không rò rỉ đáng kể.
- Hạn chế: 12 phút là ngắn. Bảng đơn hàng tăng khoảng 12.000 dòng mỗi phút.

## 7. Kết quả chính thức (11:30–12:30)

**Màn hình:**
1. `results/stress/html-report/index.html` → *Charts → Throughput → Transactions per Second* (đi ngang từ 1.260 VU) và *Response Times Over Time*.
2. `analysis/stress_result.md` §2 (bảng theo bậc) và `analysis/soak_result.md` §3.

**Lời gợi ý:** nhắc lại 4 con số chính: điểm gãy 1.260 VU (khoảng 1.650 req/s), ổn định tối đa 840 VU, Soak 1.296 req/s / p95 119 ms / RAM 128 MB, và 0 lỗi kèm DB khớp từng đơn.

## 8. AI, bug, CPT (12:30–14:00)

**Màn hình:** `analysis/human-review/misinterpretations.md`; GitHub Issues (danh sách, mở #1 và #5); `cpt-proposal/CPT_PROPOSAL.md` (xem flowchart trên GitHub).

**Lời gợi ý:**
- **Task 2:**
  - Lần phân tích đầu, AI chép sai percentile vì dashboard JMeter mặc định chỉ tính **20.000 mẫu cuối**; mình đã sửa cấu hình.
  - Lần này AI chép đúng số, nhưng suy diễn sai: đoán điểm gãy ở 840–1.050 VU bằng mô hình, trong khi đếm thật là 1.260 VU.
  - AI cho rằng "0% lỗi có thể che lỗi" vì không biết plan có assertion nội dung.
- **Bug:** nặng nhất là mã giảm giá phần trăm khiến khách trả gấp 10 lần (#5); SQLite là nút cổ chai (#1).
- **Task 3:** mô hình CPT tự chọn bỏ qua, chạy smoke hay chạy full theo file thay đổi; so p95 với baseline theo ngưỡng +20% và +2 ms. Đo nhiễu thật cho 0 báo động giả.
- Kết: link repo; video Agent Skill quay riêng.

---

## Sau khi quay

1. Cắt bỏ đoạn chờ thừa nhưng **giữ tổng ≥ 6 phút**, và giữ các cảnh có JMeter và monitor cùng khung.
2. Upload YouTube ở chế độ **Unlisted**, tiêu đề gợi ý `23120382 HW05 Performance Testing EShop`. Dán link vào `README.md` (2 chỗ) và vào báo cáo.
3. **Cắt ảnh từ video** (JMeter + Task Manager) cho từng kịch bản, lưu vào `evidence/resource-monitor/` (`load_…png`, `stress_…png`, `spike_…png`, `soak_…png`).
4. Xóa `results/demo_node.csv` nếu không dùng.
