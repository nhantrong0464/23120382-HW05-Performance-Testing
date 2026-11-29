# Các lệnh đã chạy (để quay video và tái lập)

Thư mục làm việc: `HW5/agent-skill/`. JMeter: `D:\tools\apache-jmeter-5.6.3` (có plugin casutg). SUT: `eshop-sut/backend` đang chạy ở port 3000.

```bash
S=perf-test-skill/scripts; D=demo-coupon

# Bước 1 (AI + người duyệt): đọc api_specification.md §5 + server.js → viết $D/workflow.json, $D/data/coupon_cases.csv

# Bước 2: dữ liệu + test plan
python $S/seed_users.py --n 320 --prefix cpn_u --out $D/data/users.csv
python $S/gen_jmx.py --workflow $D/workflow.json --mssv 23120382 --date 20261129 --out $D/test-plans

# Bước 3: smoke (3 VU × 25 s), kiểm tra từng label và từng lỗi
SKILL_SAMPLE_VARS=email,case python $S/run_jmeter.py --jmeter-home 'D:\tools\apache-jmeter-5.6.3' \
  --plan $D/test-plans/23120382_Load_20261129.jmx --results $D/results --tag smoke --no-report -- -Jthreads=3 -Jrampup=1 -Jduration=25
python $S/analyze_jtl.py $D/results/Load/23120382_Load_20261129_smoke.jtl

# Bước 4: 3 kịch bản (mỗi kịch bản restart server + seed + monitor node)
powershell -ExecutionPolicy Bypass -File $D/run_all.ps1

# Bước 5: báo cáo số liệu
python $S/make_report.py --workflow $D/workflow.json \
  --jtl $D/results/Load/23120382_Load_20261129.jtl --jtl $D/results/Stress/23120382_Stress_20261129.jtl \
  --jtl $D/results/Spike/23120382_Spike_20261129.jtl --skip-first 30 --bucket 60 --out $D/REPORT_DATA.md

# Sau mỗi bước có AI: ghi audit
python $S/audit_log.py --log $D/AI_AUDIT_LOG.md --tool "..." --step "..." --prompt "..." --output "..."
```

Thời gian thực tế (2026-11-29): seed 320 user 8 s · smoke 25 s · Load 184 s · Stress 368 s · Spike 259 s · báo cáo vài giây.

**Gợi ý quay video (≥ 6 phút tổng cùng các phần khác):** chia màn hình gồm terminal (chạy `run_all.ps1` hoặc từng lệnh) và Task Manager (tab Details, `node.exe` + `java.exe`). Mở `REPORT_DATA.md` và HTML report `results/Stress/html-report/index.html`. Nói tiếng Việt giải thích từng checkpoint và 2 bug C1, C2.
