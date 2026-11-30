# Kịch bản quay theo CLIP ngắn (tách từ video demo chính)

> Đề cho phép *"you may split it into one clip per scenario"*. Bộ clip này giúp quay lại từng phần dễ hơn: lỗi ở clip nào thì chỉ quay lại clip đó.
> **Tổng tối thiểu 6 phút cho phần demo kịch bản** (clip 1–5). Clip 6–7 là tùy chọn, nhưng giúp phần Task 2, Task 3 và bug có bằng chứng bằng hình.
> Chuẩn bị, bố cục màn hình và lệnh (A)/(B) **giống** [`VIDEO_SCRIPT.md`](VIDEO_SCRIPT.md) §0. Mỗi clip đều có **JMeter + Task Manager + monitor cùng khung** (trừ clip 6–7).
> Nói bằng lời của bạn; các gạch đầu dòng chỉ là ý chính.

| Clip | Nội dung | Thời lượng | JMeter + monitor? |
|---|---|---|---|
| 1 | Giới thiệu, workflow, môi trường, reset | 2 phút | Monitor (chưa chạy JMeter) |
| 2 | Load | 3 phút | ✔ |
| 3 | Stress | 3,5 phút | ✔ |
| 4 | Spike | 3 phút | ✔ |
| 5 | Soak + endurance threshold | 2,5 phút | ✔ |
| 6 | (tùy chọn) Task 2: AI phân tích và săn lỗi | 2 phút | – |
| 7 | (tùy chọn) Bug, GitHub Issues, Task 3 CPT | 2 phút | – |

Đặt tên file khi upload: `23120382 HW05 - Clip 1 Gioi thieu`, …, hoặc ghép thành một playlist unlisted.

---

## Clip 1: Giới thiệu, workflow, môi trường (khoảng 2 phút)

**Làm:**
1. Mở README trên GitHub.
2. Mở `docs/02_workflow_design.md` (sơ đồ luồng, bảng §2).
3. Mở `evidence/hardware/DxDiag.txt` (Machine name).
4. Chạy `scripts\demo_reset.ps1` và chỉ vào dòng `orders = 0 | users = 1707 | dang bi khoa = 0`.
5. Mở Task Manager tab Details, tìm đúng **PID node** mà script in ra.

**Nói:**
- Giới thiệu bản thân, MSSV, SUT, JMeter và Claude Code.
- Workflow "Account & Orders" gồm 9 bước. Giải thích vì sao **không trùng** với bạn cùng nhóm (chỉ chung Login và Checkout).
- Ba nhóm endpoint, dữ liệu CSV (mỗi người dùng ảo một tài khoản), assertion đọc sau ghi.
- Vì sao phải reset DB và kiểm tra 0 tài khoản bị khóa trước mỗi kịch bản (khóa 180 giây sau 2 lần sai).

## Clip 2: LOAD (khoảng 3 phút)

**Lệnh:** (A), mở monitor, rồi:
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Load_20261130.jmx -q hw05.properties '-Jthreads=50' '-Jrampup=30' '-Jduration=150'
```

**Làm:**
1. Bấm qua cây plan: Thread Group 50, CSV, If login, Groovy ở `04_Browse_Products`, assertion ở `06_Order_Detail`.
2. Bấm **Summary Report**, Start, rồi chờ hết 150 s.
3. Khi chạy xong, mở `results/load/html-report/index.html` (bản chính thức) → Statistics.

**Nói:**
- Think-time 1–3 s; mô hình 54 req/s.
- Error 0%; node dưới 3% một core.
- Bản chính thức (10 phút): 29.042 mẫu, 54,1 req/s, p95 4 ms. Bước ghi chậm hơn bước đọc 3–8 lần, dấu hiệu sớm của nút cổ chai ghi.

## Clip 3: STRESS (khoảng 3,5 phút)

**Lệnh:** (A), mở monitor, rồi:
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Stress_20261130.jmx -q hw05.properties '-Jtarget=840' '-Jsteps=4' '-Jrampup=120' '-Jhold=30' '-Jstep_unit=S' '-Jprobe_delay=20' '-Jprobe_duration=170'
```

**Làm:**
1. Bấm Concurrency Thread Group và `LP_Lockout_Probe`.
2. Bấm **Aggregate Report**, Start. Mỗi 30 s nói số VU hiện tại (cột Active trên thanh JMeter), chỉ 95% Line của `07_Cancel_Order` và CPU node.
3. Khi chạy xong, mở `results/stress/html-report` → *Transactions per Second* (bản chính thức, đường đi ngang).

**Nói:**
- Mục tiêu: tìm điểm gãy. Lượt đầu tới 560 VU chưa gãy nên phải mở rộng lên 1.680 VU.
- **Điểm gãy 1.260 VU** (khoảng 1.650 req/s); **ổn định tối đa 840 VU**; 0 lỗi; probe khóa tài khoản đúng 25/25.
- Nút cổ chai là SQLite (CPU node dưới 50% một core); bước hủy đơn chậm nhất.
- Toàn vẹn: 235.773 đơn trong DB, bằng đúng số lần mua thành công.

## Clip 4: SPIKE (khoảng 3 phút)

**Lệnh:** (A), mở monitor, rồi:
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Spike_20261130.jmx -q hw05.properties '-Jbase_hold=150' '-Jspike_delay=50' '-Jspike_hold=40'
```

**Làm:**
1. Bấm Ultimate Thread Group (bảng 2 dòng + đồ thị).
2. Bấm **View Results Tree** (Errors only), Start.
3. Khoảng giây 50: nói "spike bắt đầu", chỉ vào CPU node tăng vọt. Khoảng giây 100: nói "tắt spike", chỉ vào CPU giảm. View Results Tree vẫn trống.
4. Khi chạy xong: `results/spike/html-report` → *Active Threads Over Time* và *Response Times Over Time*.

**Nói:**
- Tải tăng 15 lần trong 10 giây (flash sale).
- Chính thức: đỉnh 636 req/s (98% mô hình); p95 5 → 9 → 4 ms; hồi phục ≤ 10–20 s; DB khớp 8.888 đơn.

## Clip 5: SOAK và endurance threshold (khoảng 2,5 phút)

**Lệnh:** (A), mở monitor, rồi:
```powershell
& "D:\tools\apache-jmeter-5.6.3\bin\jmeter.bat" -t 23120382_Load_20261130.jmx -q hw05.properties '-Jthreads=630' '-Jrampup=30' '-Jduration=120' '-Jthink_offset=500' '-Jthink_random=1000'
```

**Làm:**
1. Summary Report: Throughput đứng yên.
2. RAM `node.exe` trong Task Manager và monitor console: đi ngang.
3. Mở `analysis/soak_result.md` §3 (bảng theo phút) và §6 (endurance threshold).

**Nói:**
- 630 VU = 75% của 840 (mức ổn định tối đa).
- **Max stable RPS 1.296**, **p95 119 ms ổn định**, **RAM tối đa 128 MB**, 0 lỗi, không suy giảm trong 12 phút.
- Hạn chế: soak thật nên chạy ≥ 1 giờ.

## Clip 6 (tùy chọn): Task 2, AI phân tích và săn lỗi (khoảng 2 phút)

**Làm:**
1. Mở `analysis/ai-input/README.md` (AI chỉ được xem gì).
2. Mở `analysis/ai-raw-output/P4.2_ai_analysis.md` §2.3 (AI đoán điểm gãy).
3. Mở `analysis/human-review/misinterpretations.md` (bảng N1–N9).

**Nói:**
- Cho một agent AI **không có ngữ cảnh** phân tích, để kết quả không bị thiên lệch bởi những gì mình đã biết.
- Phát hiện lớn nhất của cả quá trình: dashboard JMeter mặc định chỉ tính percentile trên **20.000 mẫu cuối**, khiến lần phân tích đầu chép sai hàng loạt. Sau khi sửa cấu hình, AI chép đúng.
- Lỗi còn lại là lỗi suy diễn:
  - N1: đoán điểm gãy bằng mô hình (840–1.050 VU), trong khi đếm thật ra 1.260 VU;
  - N6: cho rằng "0% lỗi có thể che lỗi", trong khi plan có assertion nội dung và DB khớp từng đơn.
- Đề xuất tối ưu có giá trị nhất: **gộp hủy đơn thành một câu UPDATE** (vừa nhanh hơn vừa sửa bug). Cluster thì không có cơ sở vì CPU không phải nút cổ chai.

## Clip 7 (tùy chọn): Bug, GitHub Issues, Task 3 (khoảng 2 phút)

**Làm:**
1. Mở GitHub Issues: danh sách, rồi mở **#5** (coupon, chạy lại lệnh PowerShell trong issue để thấy `final_amount = 5000000`) và **#1** (SQLite).
2. Mở `cpt-proposal/CPT_PROPOSAL.md` trên GitHub (flowchart Mermaid) và §5 (bảng nhiễu).
3. (Tùy chọn) Chạy thử bộ quyết định:
   ```powershell
   "backend/server.js" | Out-File -Encoding ascii $env:TEMP\ch.txt; python scripts\perf_gate.py --event pull_request --changed $env:TEMP\ch.txt
   "frontend-web/src/App.js" | Out-File -Encoding ascii $env:TEMP\ch.txt; python scripts\perf_gate.py --event pull_request --changed $env:TEMP\ch.txt
   ```
   (ra `smoke` rồi `skip`).

**Nói:**
- Bug nặng nhất là mã giảm phần trăm khiến khách trả gấp 10 lần. Về hiệu năng, SQLite một kết nối là nút cổ chai.
- CPT: tự chọn bỏ qua, chạy smoke hay chạy full; so p95 từ .jtl thô với baseline theo ngưỡng +20% và +2 ms. Đo nhiễu thật: 5 lần chạy cùng commit cho 0 báo động giả. Trade-off: runner riêng hay dùng chung, số lần lặp, ngưỡng.

---

## Checklist sau khi quay

- [ ] Tổng clip 1–5 ≥ 6 phút; mỗi clip kịch bản có JMeter + Task Manager cùng khung; giọng tiếng Việt của bạn
- [ ] Upload **Unlisted**; dán link (hoặc link playlist) vào `README.md` và báo cáo
- [ ] Cắt ảnh từ clip 2–5 vào `evidence/resource-monitor/`
- [ ] Video Agent Skill quay riêng theo `VIDEO_SCRIPT_SKILL.md`
