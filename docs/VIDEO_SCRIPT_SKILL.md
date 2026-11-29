# Kịch bản quay video demo Agent Skill `perf-test-skill` (dự kiến khoảng 11 phút)

> **Yêu cầu của đề:** nộp skill + **video YouTube** demo **end-to-end trên một nhóm endpoint hoàn chỉnh**. Nhóm được chọn là **Coupon**, khác với workflow chính giỏ hàng/checkout.
> Giọng tiếng Việt của bạn. Phần "Lời gợi ý" là **ý chính**, đừng đọc nguyên văn.
> Video dùng **thư mục làm việc mới** `agent-skill/demo-coupon-video/` để không ghi đè kết quả demo đã commit (`agent-skill/demo-coupon/`).
> Video chạy **bản rút gọn** của 3 kịch bản (tổng khoảng 6 phút). Kết quả đầy đủ đã có ở `agent-skill/demo-coupon/REPORT.md`.

Có **hai cách quay**. Chọn một:
- **Cách A (khuyên dùng, đúng tinh thần "Agent Skill"):** Claude Code **tự đọc SKILL.md và làm theo từng bước**. Bạn đóng vai người duyệt ở 3 checkpoint.
- **Cách B (dự phòng, chắc chắn chạy được):** bạn tự gõ lệnh theo SKILL.md. Dùng khi agent làm khác kịch bản hoặc mất quá nhiều thời gian.

---

## 0. Chuẩn bị (không quay)

1. **OBS Studio** quay cả màn hình + micro (không dùng Xbox Game Bar). Đóng ứng dụng nặng, RAM trống ≥ 4 GB, tắt thông báo.
2. **Bố cục:** VS Code (Claude Code hoặc terminal) khoảng 60% bên trái; **Task Manager > Details** (`node.exe`, `java.exe`) bên phải.
3. Reset SUT:
   ```powershell
   cd "D:\Kiểm thử phần mềm\HW5"
   powershell -ExecutionPolicy Bypass -File scripts\demo_reset.ps1
   ```
4. Tạo thư mục làm việc mới, chỉ chép **sẵn** `workflow.json` và `coupon_cases.csv`. Đây là output bước 1 đã được duyệt; ở Cách A agent sẽ tự viết lại hoặc đối chiếu.
   ```powershell
   $D = "agent-skill\demo-coupon-video"
   New-Item -ItemType Directory -Force "$D\data" | Out-Null
   Copy-Item agent-skill\demo-coupon\workflow.json $D\
   Copy-Item agent-skill\demo-coupon\data\coupon_cases.csv "$D\data\"
   ```
5. **Chỉ cho Cách A:** cài skill vào project để Claude Code nhận diện:
   ```powershell
   New-Item -ItemType Directory -Force .claude\skills | Out-Null
   Copy-Item -Recurse agent-skill\perf-test-skill .claude\skills\
   ```
   Mở lại Claude Code, gõ `/skills` (hoặc hỏi "bạn có skill nào?") để kiểm tra `perf-test-skill` có trong danh sách.
6. Tập dượt một lần. Sau khi tập, xóa `agent-skill\demo-coupon-video\results` để quay lại từ đầu.

---

## 1. Mở đầu (0:00–0:40)

**Màn hình:** cây thư mục `agent-skill/perf-test-skill/` trong VS Code.

**Lời gợi ý:**
- Skill đóng gói toàn bộ quy trình HW05 để dùng lại cho bất kỳ nhóm endpoint nào: đọc spec → sinh dữ liệu và 3 test plan → chạy JMeter → phân tích → báo cáo → ghi AI audit.
- Demo trên nhóm Coupon: `GET /api/coupons`, `POST /api/apply-coupon`, `POST /api/coupon-usage`.

## 2. Giới thiệu skill (0:40–2:00)

**Màn hình:** mở `SKILL.md`, cuộn chậm qua từng phần.

**Lời gợi ý:**
- **Frontmatter** `name` + `description`: agent dựa vào phần này để quyết định khi nào dùng skill.
- **5 bước** và **3 checkpoint người duyệt** (biểu tượng 🛑): duyệt workflow và mã mong đợi; duyệt kết quả smoke; duyệt mọi con số trong báo cáo.
- **6 script**, chỉ dùng thư viện chuẩn của Python. Nhấn mạnh `run_jmeter.py` tự đặt `statistic_window=-1`, rút từ bài học Task 2: HTML report mặc định chỉ tính percentile trên 20.000 mẫu cuối.
- Mục "Quy tắc đã học": các lỗi thật của HW05 được biến thành quy tắc cho lần sau.

## 3. Bước 1: đọc spec và code → `workflow.json` (2:00–3:30) · 🛑 CHECKPOINT 1

**Cách A:** gõ prompt (tự viết lại theo cách của bạn):
```
Dùng perf-test-skill cho nhóm endpoint Coupon của EShop (POST /api/apply-coupon, GET /api/coupons, POST /api/coupon-usage).
Thư mục làm việc: agent-skill/demo-coupon-video. Đã có sẵn workflow.json và data/coupon_cases.csv, hãy đối chiếu với
api_specification.md và server.js, báo cho tôi điểm nào cần sửa, rồi dừng ở CHECKPOINT 1 để tôi duyệt.
```

**Cách B:** mở `workflow.json`, `data/coupon_cases.csv` và `api_specification.md` mục 5.

**Màn hình:** `workflow.json` (4 bước, `expect: "${expect}"`, khối `groovy`, `slo`) và `coupon_cases.csv` (8 case).

**Lời gợi ý (vai người duyệt):**
- Cột `expect` lấy theo **spec**, không theo code hiện tại. Ví dụ: đơn đúng bằng mức tối thiểu 500.000 phải được áp mã (mong đợi 200). Nếu lấy theo code thì test sẽ không bao giờ bắt được bug.
- Case lỗi mong đợi (400/404) được assertion so **đúng mã**, nên không tính là lỗi.
- Assertion nghiệp vụ Groovy: `final = total − discount`, `0 ≤ final ≤ total`.
- Ngưỡng SLO đề xuất: auth/read p95 ≤ 100 ms, transactional ≤ 200 ms. Tôi duyệt, tiếp tục.

## 4. Bước 2: seed và sinh 3 test plan (3:30–4:30)

**Cách A:** "Duyệt, làm tiếp bước 2." Agent sẽ chạy các lệnh dưới đây.
**Cách B:** tự gõ:
```powershell
$S = "agent-skill\perf-test-skill\scripts"; $D = "agent-skill\demo-coupon-video"
python $S\seed_users.py --n 320 --prefix cpn_u --out $D\data\users.csv
python $S\gen_jmx.py --workflow $D\workflow.json --mssv 23120382 --date <YYYYMMDD hôm quay> --out $D\test-plans
```

**Màn hình:** 3 file `23120382_{Load,Stress,Spike}_<ngày>.jmx` vừa sinh. (Tùy chọn) mở nhanh một file trong JMeter GUI để thấy cây phần tử: CSV trong Once Only Controller, If Controller, JSR223 Assertion.

**Lời gợi ý:** cả 3 plan sinh từ **một** workflow, chỉ khác Thread Group (Thread Group / Concurrency / Ultimate) và listener (Summary / Aggregate / View Results Tree). Tên file theo quy tắc `{MSSV}_{Scenario}_{YYYYMMDD}`.

## 5. Bước 3: smoke (4:30–5:30) · 🛑 CHECKPOINT 2

```powershell
$env:SKILL_SAMPLE_VARS = "email,case"
python $S\run_jmeter.py --jmeter-home D:\tools\apache-jmeter-5.6.3 --plan $D\test-plans\23120382_Load_<ngày>.jmx --results $D\results --tag smoke --no-report -- -Jthreads=3 -Jrampup=1 -Jduration=25
python $S\analyze_jtl.py $D\results\Load\23120382_Load_<ngày>_smoke.jtl
```

**Màn hình:** bảng "Mau loi" và "failureMessage pho bien" trong output.

**Lời gợi ý (điểm nhấn của video):**
- Smoke đã ra lỗi, và đây là **bug thật của SUT**, không phải lỗi plan:
  - `BUSINESS: case=percent_ok code=SAVE10 total=500000 discount=-4500000 final=5000000`: mã giảm 10% khiến khách **trả gấp 10 lần**;
  - `boundary_eq_min`: nhận 400 thay vì 200, vì code dùng `>` thay cho `>=`.
- Checkpoint 2: phân biệt lỗi do plan sai (phải sửa plan) với bug SUT (giữ nguyên, ghi vào báo cáo). Tôi duyệt, chạy 3 kịch bản.

## 6. Bước 4: chạy 3 kịch bản rút gọn (5:30–9:30)

Reset SUT trước mỗi kịch bản bằng `scripts\demo_reset.ps1`. Khi quay có thể chỉ reset trước Stress để tiết kiệm thời gian, nhưng phải nói rõ điều này.

```powershell
# Load: 30 VU, 60 s
python $S\run_jmeter.py --jmeter-home D:\tools\apache-jmeter-5.6.3 --plan $D\test-plans\23120382_Load_<ngày>.jmx --results $D\results -- -Jthreads=30 -Jrampup=10 -Jduration=60
# Stress: 50 -> 200 VU, 4 bậc x 30 s, giữ 30 s
python $S\run_jmeter.py --jmeter-home D:\tools\apache-jmeter-5.6.3 --plan $D\test-plans\23120382_Stress_<ngày>.jmx --results $D\results -- -Jtarget=200 -Jsteps=4 -Jrampup=120 -Jhold=30 -Jstep_unit=S
# Spike: nền 10 VU; giây 30 thêm 190 VU trong 5 s, giữ 30 s
python $S\run_jmeter.py --jmeter-home D:\tools\apache-jmeter-5.6.3 --plan $D\test-plans\23120382_Spike_<ngày>.jmx --results $D\results -- -Jbase_hold=100 -Jspike_delay=30 -Jspike_hold=30
```

**Màn hình:** terminal (dòng `[cwd test-plans] -n -t …` rồi `summary = …`) và **Task Manager**: `java.exe` tăng khi chạy, CPU của `node.exe` nhảy lên ở Stress và lúc spike.

**Lời gợi ý (nói trong lúc chờ):**
- `run_jmeter.py` chạy non-GUI, luôn dùng đường dẫn tương đối, vì JMeter trên Windows lỗi khi đường dẫn có tiếng Việt.
- Theo dõi tài nguyên song song với chạy test: CPU node thấp, nhóm Coupon nhẹ hơn nhiều so với giỏ hàng/checkout (2 trên 4 bước chỉ đọc bảng 4 dòng).
- Kết quả bản đầy đủ: Stress 300 VU đạt 360 req/s, p95 9 ms, 0 lỗi hạ tầng, chưa có điểm gãy.

## 7. Bước 5: báo cáo + audit (9:30–10:45) · 🛑 CHECKPOINT 3

```powershell
python $S\make_report.py --workflow $D\workflow.json --jtl $D\results\Load\23120382_Load_<ngày>.jtl --jtl $D\results\Stress\23120382_Stress_<ngày>.jtl --jtl $D\results\Spike\23120382_Spike_<ngày>.jtl --skip-first 10 --bucket 30 --out $D\REPORT_DATA.md
python $S\audit_log.py --log $D\AI_AUDIT_LOG.md --tool "Claude Code" --step "Demo video" --prompt "<prompt bạn đã gõ>" --output "<tóm tắt>"
```

**Màn hình:**
1. `REPORT_DATA.md`: bảng theo label, **bảng phân loại lỗi** (vi phạm nghiệp vụ / sai mã phản hồi, có cột *Case CSV*), **bảng đối chiếu SLO** (cột *Err hạ tầng* và *Lỗi chức năng* tách riêng).
2. `AI_AUDIT_LOG.md`: mục vừa ghi.
3. (Tùy chọn) `results/Stress/html-report/index.html`.

**Lời gợi ý:**
- Báo cáo tách **lỗi hạ tầng** (5xx, timeout, dùng để so với SLO hiệu năng) khỏi **lỗi chức năng** (bug của SUT, báo cáo riêng). Bản đầu của skill gộp hai loại này, khiến bảng SLO báo "không đạt" sai. Đã sửa, và đây là một ví dụ về checkpoint 3.
- Mọi số liệu tính từ .jtl thô, không lấy từ `statistics.json`.
- Skill tự ghi AI audit sau mỗi bước, phục vụ yêu cầu minh bạch về việc dùng AI.

## 8. Kết (10:45–11:15)

**Màn hình:** `agent-skill/demo-coupon/REPORT.md` (kết quả bản đầy đủ) và GitHub Issue **#5** (bug C1).

**Lời gợi ý:**
- Tóm tắt: SLO hiệu năng đạt ở cả 3 kịch bản; tìm ra 4 bug chức năng, nghiêm trọng nhất là mã giảm phần trăm khiến khách trả gấp 10 lần.
- Áp dụng cho nhóm endpoint khác chỉ cần viết `workflow.json` và CSV case mới. Phần còn lại skill tự làm.

---

## Sau khi quay

1. Upload YouTube ở chế độ **Unlisted**. Dán link vào `README.md` (mục "Video Agent Skill") và vào báo cáo §12.
2. Thư mục `agent-skill/demo-coupon-video/`: hoặc **commit** (làm bằng chứng của buổi quay), hoặc xóa đi. Nếu commit, kiểm tra kích thước các file .jtl (bản rút gọn chỉ vài MB).
3. Nếu đã cài skill vào `.claude/skills/` (Cách A), quyết định có commit thư mục đó không. Bản gốc của skill vẫn nằm ở `agent-skill/perf-test-skill/`.
4. Ghi phiên quay vào `ai-audit/` nếu dùng Cách A (prompt bạn gõ, output của agent).
