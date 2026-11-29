# Kịch bản quay video demo HW05 (≥ 6 phút, dự kiến khoảng 13 phút)

> **Yêu cầu của đề:** YouTube **unlisted**, **≥ 6 phút**, **giọng tiếng Việt của chính bạn**, **công cụ (JMeter) và resource monitor cùng khung hình**.
> Phần "Lời gợi ý" chỉ là **ý chính**. Hãy nói bằng lời của bạn, đừng đọc nguyên văn: đề chấm giọng thật và sự hiểu bài.
> Video này **chạy lại phiên bản rút gọn** của 3 kịch bản (khoảng 3 phút mỗi kịch bản) để thấy tool và monitor hoạt động trực tiếp. Số liệu chính thức lấy từ các lần chạy non-GUI đầy đủ (`results/`) và được trình bày ở cảnh 6.

---

## 0. Chuẩn bị (không quay)

### Phần mềm quay
- **OBS Studio** (khuyên dùng): Source = *Display Capture* (cả màn hình) + *Audio Input Capture* (micro). 1920×1080, 30 fps, định dạng mp4.
- ⚠ **Không dùng Xbox Game Bar (Win+Alt+R)**: nó chỉ quay **một cửa sổ**, không quay được JMeter và Task Manager cùng lúc.
- Quay thử 10 giây để kiểm tra tiếng.

### Máy
- Đóng Chrome, Discord, Zalo, Slack và các ứng dụng nặng khác. **RAM trống ≥ 4 GB** (Task Manager > Performance > Memory). RAM thiếu sẽ làm sai số liệu, như đã thấy ở bài Stress.
- Tắt thông báo (Focus Assist / Do not disturb).
- Cửa sổ PowerShell: chữ to (Ctrl + lăn chuột), để người xem đọc được.

### Bố cục màn hình (giữ suốt các cảnh 3–5)

```
┌──────────────────────────────────────┬───────────────────────────┐
│                                      │  Task Manager > Details   │
│   JMeter GUI                         │  (node.exe, java.exe:     │
│   (listener đang chạy:               │   CPU, Memory, PID)       │
│    Summary / Aggregate /             ├───────────────────────────┤
│    View Results Tree)                │  PowerShell:              │
│            ~60% màn hình             │  monitor_node.ps1         │
│                                      │  (CPU 1 core %, RAM MB)   │
└──────────────────────────────────────┴───────────────────────────┘
```

- **Task Manager:** tab *Details* → chuột phải tiêu đề cột → *Select columns*: bật **CPU**, **Memory (active private working set)**, **PID**. Sắp xếp theo tên để `node.exe` và `java.exe` nằm gần nhau.
- **Monitor console** (góc phải dưới), mở **sau** khi server đã chạy:
  ```powershell
  cd "D:\Kiểm thử phần mềm\HW5"
  powershell -ExecutionPolicy Bypass -File scripts\monitor_node.ps1 -Out results\demo_node.csv -IntervalSec 5
  ```
  Script in mỗi 5 giây: `CPU 1 core x% (may y%) RAM z MB`. Mỗi lần reset server phải mở lại, vì PID đổi.

### Lệnh dùng nhiều lần (để sẵn trong Notepad)

```powershell
# (A) Reset SUT: restart server (DB tự reset) + seed 600 user + kiểm tra 0 đơn / 0 khóa
cd "D:\Kiểm thử phần mềm\HW5"
powershell -ExecutionPolicy Bypass -File scripts\demo_reset.ps1

# (B) Mở JMeter GUI với một plan. Luôn cd vào test-plans và dùng đường dẫn tương đối (jmeter.bat lỗi với đường dẫn tiếng Việt tuyệt đối)
cd "D:\Kiểm thử phần mềm\HW5\test-plans"
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t <plan>.jmx -q hw05.properties <tham số -J…>
```

Tập dượt toàn bộ một lần trước khi quay thật.

---

## 1. Mở đầu (0:00–0:40)

**Màn hình:** README trên GitHub (`https://github.com/nhantrong0464/23120382-HW05-Performance-Testing`).

**Lời gợi ý:**
- Họ tên, MSSV 23120382, bài HW05 kiểm thử hiệu năng có AI hỗ trợ.
- SUT: backend EShop (Node.js + Express + SQLite). Công cụ: JMeter 5.6.3; AI: Claude Code.
- Nội dung video: môi trường → chạy trực tiếp Load, Stress, Spike với JMeter và monitor trên cùng màn hình → kết quả chính thức → phần AI (Task 2) và CPT (Task 3).

## 2. Môi trường và reset dữ liệu (0:40–2:00)

**Màn hình:**
1. Mở `evidence/hardware/DxDiag.txt` (hoặc chạy `dxdiag`), chỉ vào dòng **Machine name: DESKTOP-H61AH5R**, CPU Ryzen 7 7840H 16 luồng, RAM 16 GB.
2. Chạy lệnh **(A)**. Một cửa sổ "EShop server" bật lên, trong console hiện `orders = 0 | users = 607 | dang bi khoa = 0`.
3. Mở `monitor_node.ps1` ở góc phải dưới.

**Lời gợi ý:**
- Hostname trùng với các HW trước.
- JMeter và server chạy chung một máy, nên phải theo dõi cả `node.exe` lẫn `java.exe`.
- Server **tự xóa và tạo lại DB** khi khởi động. Seed 600 tài khoản test, **mỗi người dùng ảo một tài khoản**, để không ai bị khóa và giỏ hàng không bị dùng chung.
- Lockout của SUT: sai 2 lần là khóa 180 giây. Vì vậy trước mỗi kịch bản đều reset và kiểm tra 0 tài khoản bị khóa.

## 3. LOAD, chạy trực tiếp (2:00–5:00)

**Lệnh** (sau (A)):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Load_20261127.jmx -q hw05.properties -Jthreads=50 -Jrampup=30 -Jduration=150
```

**Màn hình (tuần tự):**
1. Trong cây plan, bấm lần lượt cho người xem thấy:
   - `TG_Load_Workflow` (50 thread);
   - `00_Once_Per_VU` → CSV `users.csv` (*All threads*, *Stop thread on EOF*);
   - If Controller `iter % RELOGIN_EVERY == 0 || token == NOT_FOUND`;
   - các sampler `01_Login … 07_My_Orders`;
   - một **Uniform Random Timer** (think-time 1–3 s);
   - assertion "đơn vừa tạo có trong lịch sử".
2. Bấm vào **Summary Report**, rồi bấm ▶ Start (Ctrl+R).
3. Trong khoảng 2,5 phút chạy: chỉ vào Summary Report (cột #Samples, Average, Error % = 0, Throughput) và **Task Manager** (`node.exe` CPU gần 0–1%, RAM khoảng 60–100 MB; `java.exe`), cùng console monitor.

**Lời gợi ý:**
- Workflow mỗi vòng: đăng nhập (mỗi 3 vòng), tìm kiếm, xem sản phẩm, thêm vào giỏ, xem giỏ, thanh toán, xem lịch sử đơn. Phủ đủ 3 nhóm: auth, read, transactional.
- Think-time 1–3 s mô phỏng người dùng thật. Mỗi người dùng ảo tạo khoảng 0,95 request/s, nên 50 người dùng ảo cho khoảng 47 req/s.
- Đang chạy ở chế độ GUI chỉ để minh họa. Số liệu chính thức chạy non-GUI 10 phút: 27.071 request, **0 lỗi**, p95 4 ms, checkout chậm nhất p95 8 ms.
- Trên Task Manager, node chỉ dùng chưa tới 2% một core. Ở mức tải này SUT còn dư rất nhiều năng lực.
- (Khi Average tăng nhẹ về cuối) Giỏ hàng và lịch sử đơn **lớn dần** theo thời gian vì giỏ không bị xóa sau thanh toán (bug B3).

Chạy xong: đóng JMeter (không lưu thay đổi).

## 4. STRESS, chạy trực tiếp bản rút gọn (5:00–8:00)

**Lệnh** (chạy (A) trước, mở lại monitor):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Stress_20261127.jmx -q hw05.properties -Jtarget=350 -Jsteps=5 -Jrampup=150 -Jhold=30 -Junit=S -Jprobe_delay=20 -Jprobe_duration=170
```
(5 bậc × 30 s: 70 → 140 → 210 → 280 → 350 VU, giữ thêm 30 s. Tổng khoảng 3 phút.)

**Màn hình:**
1. Bấm vào `TG_Stress_Workflow` (**Concurrency Thread Group**, plugin), chỉ vào tham số bậc. Bấm `LP_Lockout_Probe`: 4 bước 200 → 401 → 401 → 403.
2. Bấm vào **Aggregate Report**, rồi ▶ Start.
3. Mỗi khi lên bậc (30 s một lần), chỉ vào cột **90% / 95% Line** của Aggregate Report và **CPU node.exe** trong Task Manager và monitor.

**Lời gợi ý:**
- Stress tăng theo bậc để tìm điểm gãy. Bản chính thức: 70 → 560 VU, 8 bậc × 2 phút, think-time 0,5–1,5 s.
- Thread group phụ (lockout probe) cố ý đăng nhập sai để kiểm tra cơ chế khóa **vẫn đúng khi hệ thống chịu tải**. Assertion so **đúng mã** 401/403 mong đợi, nên các mã này không bị tính là lỗi.
- Quan sát: khi số người dùng ảo tăng, p95 tăng nhanh nhưng **CPU node vẫn thấp**. Nút cổ chai không phải CPU.
- Kết quả chính thức: throughput tăng tuyến tính tới 350 VU (khoảng 628 req/s). **Ở 420 VU throughput đứng yên**: đó là điểm gãy. Từ 490 VU throughput còn giảm. **0 lỗi**: hệ thống không sập mà xếp hàng, p95 lên tới khoảng 1,9 s.
- Nguyên nhân: SQLite chỉ có một kết nối, mỗi lần ghi phải fsync. Hai bước không chạm DB (giỏ hàng nằm trong RAM) nhanh hơn 3–5 lần các bước có truy vấn DB.

## 5. SPIKE, chạy trực tiếp bản rút gọn (8:00–10:30)

**Lệnh** (chạy (A) trước, mở lại monitor):
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Spike_20261127.jmx -q hw05.properties -Jbase_hold=150 -Jspike_delay=50 -Jspike_hold=40
```
(Nền 20 VU; ở giây 50 thêm 280 VU trong 10 s, giữ 40 s rồi tắt. Tổng khoảng 3 phút.)

**Màn hình:**
1. Bấm vào `TG_Spike_Workflow` (**Ultimate Thread Group**), chỉ vào bảng 2 dòng (nền + spike) và đồ thị số thread dự kiến.
2. Bấm vào **View Results Tree** (chế độ *Errors only*), rồi ▶ Start.
3. Lúc spike (khoảng giây 50–100): chỉ vào Task Manager (CPU node tăng vọt rồi giảm), monitor console, và View Results Tree **vẫn trống** (không có lỗi).

**Lời gợi ý:**
- Spike mô phỏng flash sale: tải tăng **15 lần trong 10 giây**.
- View Results Tree ở chế độ chỉ hiện lỗi để không tốn RAM. Danh sách trống nghĩa là không có request nào lỗi.
- Kết quả chính thức: lúc đỉnh 300 VU, throughput 559 req/s (99% mô hình), p95 chỉ từ 5 lên 11 ms. **Hồi phục trong ≤ 10 giây** sau khi tắt spike. Đỉnh 300 VU vẫn dưới điểm gãy 420 VU nên hệ thống hấp thụ trọn.
- Ba plan dùng **cùng một workflow**, mỗi plan một listener khác nhau: Summary Report, Aggregate Report, View Results Tree.

## 6. Kết quả chính thức và Soak (10:30–12:00)

**Màn hình:**
1. Mở `results/stress/html-report/index.html`. Vào *Charts → Throughput → Transactions per Second* (đường đi ngang sau 420 VU) và *Response Times Over Time*.
2. Mở `analysis/stress_result.md`, bảng §2 (theo bậc).
3. Mở `analysis/soak_result.md`, bảng §3 (suy giảm theo thời gian) và §4 (RAM node).
4. (Tùy chọn) `analysis/optimization_experiment.md`, bảng so sánh WAL.

**Lời gợi ý:**
- **Endurance threshold (Soak 260 VU, 12 phút):** 487,5 req/s ổn định, 0 lỗi, nhưng p95 tăng từ 4 lên 40 ms, CPU cho mỗi request tăng khoảng 4 lần, RAM node tối đa 104 MB. Nguyên nhân: dữ liệu tích lũy không giới hạn (giỏ không xóa, lịch sử đơn không phân trang).
- Bonus: bật SQLite WAL làm p95 giảm 36–66% và nâng mức ổn định từ 420 lên 490 VU.

## 7. AI, Task 2 và Task 3 (12:00–13:00)

**Màn hình:**
- `analysis/human-review/misinterpretations.md` (bảng M1–M12).
- `cpt-proposal/CPT_PROPOSAL.md` (flowchart; xem trên GitHub để thấy hình Mermaid).
- GitHub Issues #1–#10.

**Lời gợi ý:**
- Một agent AI không có ngữ cảnh đọc `statistics.json` mặc định của JMeter và báo p95 Checkout ở Stress là 1.795 ms. Tính lại từ .jtl thô ra 1.168 ms. Nguyên nhân: dashboard mặc định chỉ tính percentile trên **20.000 mẫu cuối**. Đây là phát hiện quan trọng nhất của Task 2.
- Task 3: mô hình CPT tự quyết chạy smoke hay bỏ qua theo file thay đổi, rồi so p95 với baseline. Đo nhiễu thật: chỉ dùng ngưỡng % thì 50–70% số lần báo động giả, nên phải kèm ngưỡng tuyệt đối 5 ms.
- Kết: link repo; video Agent Skill quay riêng.

---

## Sau khi quay

1. Cắt bỏ đoạn chờ thừa, nhưng **giữ tổng ≥ 6 phút** và đừng cắt mất cảnh có JMeter và monitor cùng khung.
2. Upload YouTube → Visibility: **Unlisted**. Tiêu đề gợi ý: `23120382 HW05 Performance Testing EShop`.
3. Dán link vào `README.md` (2 chỗ: dòng "Video demo" và bảng Test summary) và vào báo cáo.
4. Chụp màn hình từ video (JMeter + Task Manager) cho từng kịch bản, lưu vào `evidence/resource-monitor/` (`load_…png`, `stress_…png`, `spike_…png`). Việc này cũng đáp ứng yêu cầu ảnh resource monitor cho mỗi lần chạy.
5. Xóa file tạm `results/demo_node.csv` nếu không dùng.
