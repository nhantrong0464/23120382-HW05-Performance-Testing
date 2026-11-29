---
name: perf-test-skill
description: Kiểm thử hiệu năng REST API bằng JMeter từ đầu đến cuối - đọc API spec và code, phân nhóm endpoint, viết workflow.json, sinh dữ liệu CSV và 3 test plan Load/Stress/Spike đặt tên {MSSV}_{Scenario}_{YYYYMMDD}, chạy JMeter non-GUI, tính số liệu từ .jtl thô, viết báo cáo kèm bảng ngưỡng SLO và ghi AI audit log. Dùng khi người dùng muốn load test, stress test, spike test hay đo hiệu năng một nhóm endpoint HTTP/JSON.
---

# perf-test-skill

Quy trình đúc kết từ HW05 (EShop, Node.js + SQLite). Mục tiêu: **mọi con số đều tính từ .jtl thô**, **mọi quyết định thiết kế đều qua người duyệt**, và **mọi lần dùng AI đều được ghi log**.

## Thư mục

```
perf-test-skill/
├── SKILL.md                     ← file này
├── scripts/
│   ├── gen_jmx.py               workflow.json → 3 file .jmx (cùng workflow, khác Thread Group + listener)
│   ├── seed_users.py            đăng ký N user qua API → users.csv (idempotent)
│   ├── run_jmeter.py            chạy non-GUI + HTML report (an toàn với đường dẫn tiếng Việt, statistic_window=-1)
│   ├── analyze_jtl.py           số liệu chuẩn theo label / cửa sổ thời gian từ .jtl thô
│   ├── make_report.py           báo cáo Markdown: bảng, chuỗi thời gian, phân loại lỗi, đối chiếu SLO
│   └── audit_log.py             ghi 1 mục AI audit (tool, thời gian, prompt, output)
└── templates/
    └── workflow.schema.md       định dạng workflow.json + ví dụ
```

Đầu ra của mỗi lần dùng nằm trong **một thư mục làm việc** (ví dụ `demo-<nhóm>/`): `workflow.json`, `data/*.csv`, `test-plans/*.jmx`, `results/<Scenario>/…`, `REPORT.md`, `AI_AUDIT_LOG.md`.

## Yêu cầu

- Python ≥ 3.9 (chỉ thư viện chuẩn), Java 17, JMeter 5.6.x cài ở **đường dẫn ASCII**, plugin `jpgc-casutg` (Concurrency/Ultimate Thread Group) cho Stress/Spike.
- SUT đang chạy và có thể **reset dữ liệu** giữa các lần chạy (ghi cách reset vào báo cáo).

## Các bước

Sau **mỗi bước có dùng AI**, chạy `audit_log.py` với prompt nguyên văn và tóm tắt output.

### Bước 1. Hiểu SUT và chọn nhóm endpoint

1. Đọc API spec **và code** của các endpoint trong nhóm. Spec thường thiếu: auth thật sự, truy vấn DB, dữ liệu nằm trong RAM, ràng buộc nghiệp vụ.
2. Phân loại mỗi endpoint: **auth / read / transactional (ghi)**. Ghi lại rủi ro hiệu năng (truy vấn không index, response tăng theo dữ liệu, khóa tài khoản…) và các bug quan sát được khi đọc code.
3. Viết `workflow.json` theo `templates/workflow.schema.md`:
   - chuỗi bước mô phỏng người dùng thật, có think-time;
   - dữ liệu theo CSV, gồm cả case lỗi **mong đợi** (400/404) với cột `expect`;
   - assertion theo mã mong đợi, assertion JSON, và assertion nghiệp vụ (Groovy) nếu có quy tắc tính toán;
   - tham số 3 kịch bản và ngưỡng SLO đề xuất cho từng nhóm.

> 🛑 **CHECKPOINT 1 (người duyệt):** workflow có giống hành vi thật không? Mã mong đợi của từng case lấy theo **spec** hay theo **code hiện tại**? (Nếu theo code thì không bắt được bug.) Có endpoint nào làm khóa tài khoản hoặc làm bẩn dữ liệu không? Ngưỡng SLO có cơ sở không?

### Bước 2. Dữ liệu và test plan

```
python scripts/seed_users.py --base-url http://localhost:3000 --n <≥ số thread lớn nhất> --prefix <nhóm>_u --out <dir>/data/users.csv
# viết thêm các CSV case vào <dir>/data/ (UTF-8 không BOM)
python scripts/gen_jmx.py --workflow <dir>/workflow.json --mssv <MSSV> --date <YYYYMMDD> --out <dir>/test-plans
```

`gen_jmx.py` kiểm tra XML hợp lệ trước khi ghi. Cả 3 plan dùng **cùng** workflow. Listener khác nhau: Summary Report / Aggregate Report / View Results Tree (chỉ lỗi).

### Bước 3. Smoke trước khi chạy thật

```
python scripts/run_jmeter.py --plan <dir>/test-plans/<MSSV>_Load_<DATE>.jmx --results <dir>/results --tag smoke --no-report -- -Jthreads=2 -Jrampup=1 -Jduration=20
python scripts/analyze_jtl.py <dir>/results/Load/<MSSV>_Load_<DATE>_smoke.jtl
```

> 🛑 **CHECKPOINT 2 (người duyệt):** mỗi label đều có mẫu chưa? Lỗi nào là do **plan sai** (sửa plan) và lỗi nào là **bug của SUT** (giữ nguyên, ghi vào báo cáo)? Đặt biến môi trường `SKILL_SAMPLE_VARS` (ví dụ `email,case`) để .jtl có cột biến phục vụ phân tích lỗi.

### Bước 4. Chạy 3 kịch bản (reset dữ liệu SUT trước mỗi kịch bản)

```
python scripts/run_jmeter.py --plan <dir>/test-plans/<MSSV>_Load_<DATE>.jmx   --results <dir>/results
python scripts/run_jmeter.py --plan <dir>/test-plans/<MSSV>_Stress_<DATE>.jmx --results <dir>/results
python scripts/run_jmeter.py --plan <dir>/test-plans/<MSSV>_Spike_<DATE>.jmx  --results <dir>/results
```

Trong lúc chạy: theo dõi tài nguyên SUT (Task Manager / `monitor_node.ps1` / `top`). Máy tạo tải không được thiếu RAM: paging làm sai lệch p95.

### Bước 5. Phân tích và báo cáo

```
python scripts/analyze_jtl.py <jtl> --skip-first <ramp-up> --buckets <độ dài bậc>   # số chuẩn
python scripts/make_report.py --workflow <dir>/workflow.json --jtl <Load.jtl> --jtl <Stress.jtl> --jtl <Spike.jtl> --skip-first <ramp> --bucket <s> --out <dir>/REPORT_DATA.md
```

Sau đó người (hoặc AI, nhưng người duyệt) viết `REPORT.md`: kết luận theo kịch bản, điểm gãy (bậc đầu tiên mà throughput ngừng tăng, hoặc p95 vượt ngưỡng, hoặc lỗi > 5%), bug tìm được, và hạn chế.

> 🛑 **CHECKPOINT 3 (người duyệt):** mỗi con số trong kết luận phải truy được về `REPORT_DATA.md`. **Không** lấy percentile từ `statistics.json` của HTML report mặc định. `make_report.py` chỉ so **lỗi hạ tầng** (5xx / timeout / không phản hồi) với ngưỡng SLO. **Lỗi chức năng** (mã khác spec, vi phạm nghiệp vụ Groovy) là bug của SUT và được báo cáo riêng. Người duyệt phải xác nhận cách phân loại này đúng với từng lỗi.

## Quy tắc đã học (đừng lặp lại lỗi của HW05)

1. HTML report mặc định chỉ tính percentile trên **20.000 mẫu cuối** (`jmeter.reportgenerator.statistic_window`). `run_jmeter.py` đặt `-1`.
2. Hai điều làm hỏng số liệu khi chạy trên laptop: think-time quá ngắn (vòng lặp nóng) và RAM trống ít. Kiểm tra RAM trống trước mỗi lần chạy.
3. Tính tải lý thuyết bằng định luật Little (req/s ≈ VU × số request mỗi vòng / thời gian một vòng) và đối chiếu với số đo. Lệch nhiều thì có gì đó sai.
4. Ở Stress, "gãy" thường là **throughput đi ngang** chứ không phải lỗi. Cắt số liệu theo từng bậc, không dùng số gộp toàn bài.
5. Case lỗi mong đợi (400/404/401/403) phải dùng assertion **so đúng mã** (Ignore Status). Đừng tính chúng là lỗi, và cũng đừng bỏ qua mọi mã lỗi.
6. Dữ liệu tích lũy (giỏ hàng, lịch sử đơn) làm p95 tăng theo thời gian. Reset SUT trước mỗi kịch bản và ghi rõ trong báo cáo.
