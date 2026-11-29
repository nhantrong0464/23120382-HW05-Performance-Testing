# HW05 – Danh sách công việc theo giai đoạn

> Đánh dấu `[x]` khi xong. Cột **Prompt** trỏ tới mục tương ứng trong [PROMPTS.md](PROMPTS.md).
> Cột **Commit** là message gợi ý — **mỗi bước 1 commit** (yêu cầu mục 12 của đề).
> Thay `{MSSV}` = mã số sinh viên, `{DATE}` = ngày chạy `YYYYMMDD`.

---

## Giai đoạn 0 — Chuẩn bị môi trường (≈ 1h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 0.1 | Chốt workflow với nhóm (không trùng với thành viên khác) | – | ghi vào `docs/00_PHAN_TICH_YEU_CAU.md` | – |
| [ ] 0.2 | `git init`, tạo repo GitHub **public**, push khung thư mục | – | repo URL | `chore: init HW05 project skeleton` |
| [ ] 0.3 | Clone `eshop-sut`, `npm install`, `node database.js`, `node server.js`; kiểm tra bằng curl/Postman | P0.1 | ảnh chụp server chạy | – |
| [ ] 0.4 | Cài JMeter (+ Java), plugin **Custom Thread Groups** (cho Stress/Spike) qua Plugins Manager | P0.2 | – | – |
| [ ] 0.5 | Hardware report: `dxdiag` (lưu .txt + ảnh), `hostname`, bảng spec CPU/RAM/OS/ổ đĩa → kiểm tra **hostname trùng HW trước** | P0.3 | `evidence/hardware/` | `docs: add hardware report` |
| [ ] 0.6 | Bắt đầu ghi AI Audit ngay từ prompt đầu tiên (tên tool, ngày giờ, prompt, output) | – | `ai-audit/sessions/*.md` | – |

## Giai đoạn 1 — Thiết kế test với AI (Task 1, ≈ 2h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 1.1 | Cho AI đọc API spec + server.js → xác định endpoint cho 3 nhóm | P1.1 | `docs/01_endpoint_mapping.md` | `docs: endpoint mapping for 3 groups` |
| [ ] 1.2 | Thiết kế workflow E2E + giải thích phủ 3 nhóm | P1.2 | `docs/02_workflow_design.md` | `docs: e2e workflow design` |
| [ ] 1.3 | Thiết kế dữ liệu CSV (users, products, addresses) + script sinh/đăng ký user | P1.3 | `data/users.csv`, `data/products.csv`, `scripts/seed_users.*` | `test: add CSV test data and seed script` |
| [ ] 1.4 | Chọn tham số cho Load/Stress/Spike/Soak (+ lý do) | P1.4 | `docs/03_test_parameters.md` | `docs: scenario parameters` |
| [ ] 1.5 | Thiết kế chiến lược xử lý lockout + assertion | P1.5 | `docs/03b_lockout_assertions.md`, `scripts/reset_lockout.js` | `docs: lockout handling, assertions, reset script` |
| [ ] 1.6 | Sinh test plan **Load** (listener: Summary Report) | P1.6 | `test-plans/{MSSV}_Load_{DATE}.jmx` | `test: add Load test plan (AI draft)` |
| [ ] 1.7 | Sinh test plan **Stress** (listener: Aggregate Report) | P1.7 | `test-plans/{MSSV}_Stress_{DATE}.jmx` | `test: add Stress test plan (AI draft)` |
| [ ] 1.8 | Sinh test plan **Spike** (listener: View Results Tree / Response Time Graph) | P1.8 | `test-plans/{MSSV}_Spike_{DATE}.jmx` | `test: add Spike test plan (AI draft)` |
| [ ] 1.9 | Sinh plan **Soak** (endurance 10–15 phút) | P1.9 | `test-plans/{MSSV}_Soak_{DATE}.jmx` | `test: add Soak test plan` |

## Giai đoạn 2 — Human review test plan (Task 1, ≈ 1h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 2.1 | Nhờ AI tự review chéo plan của nó (để có thêm dữ liệu so sánh) | P2.1 | ghi vào audit | – |
| [ ] 2.2 | **Tự** review từng .jmx: ramp-up, think-time, thread count, assertion, lockout, CSV sharing mode, extractor token, header | – | `docs/04_human_review_testplans.md` (bảng *AI sai gì / sửa gì / vì sao AI sai*) | `review: fix AI-generated test plans` |
| [ ] 2.3 | Smoke run 1–2 VU mỗi plan, kiểm tra không lỗi cấu hình | P2.2 | ảnh View Results Tree | `test: smoke-verify plans` |

## Giai đoạn 3 — Thực thi & thu bằng chứng (Task 1, ≈ 2.5h)

Trước **mỗi** run: reset DB/lockout (chụp ảnh các bước → `evidence/lockout-reset/`), khởi động lại `node server.js`, mở Task Manager (tab Details → `node.exe`) cạnh JMeter.

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 3.1 | Chạy **Load** (CLI ra .jtl + HTML; GUI để chụp ảnh/quay) | P3.1 | `results/load/*.jtl`, `results/load/html-report/`, ảnh | `results: Load run` |
| [ ] 3.2 | Chạy **Stress** → ghi nhận điểm gãy (breaking point) | P3.1 | `results/stress/...` | `results: Stress run` |
| [ ] 3.3 | Reset lockout, ghi lại các bước | P3.2 | `docs/05_lockout_reset.md` | `docs: lockout reset procedure` |
| [ ] 3.4 | Chạy **Spike** | P3.1 | `results/spike/...` | `results: Spike run` |
| [ ] 3.5 | Chạy **Soak 10–15 phút** + ghi RAM node theo thời gian (script `scripts/monitor_node.ps1`) | P3.3 | `results/soak/...`, `results/soak/memory.csv` | `results: Soak/endurance run` |
| [ ] 3.6 | Tính **endurance threshold**: max stable RPS, p95, memory ceiling, error rate | P3.4 | `docs/06_endurance_threshold.md` | `docs: endurance threshold` |
| [ ] 3.7 | Quay video (≥ 6 phút, tiếng Việt, JMeter + Task Manager cùng khung) → upload YouTube **unlisted** | P3.5 (kịch bản lời thoại) | link | – |
| [ ] 3.8 | Log bug/perf issue lên GitHub Issues (lockout +2, khóa 180s, cart không xóa/memory, checkout tin total client…) | P3.6 | `bugs/BUG_REPORT.md` + `bugs/screenshots/` | `docs: bug report` |

## Giai đoạn 4 — AI phân tích & săn lỗi (Task 2, ≈ 1.5h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 4.1 | **Tự tính số liệu chuẩn** từ .jtl bằng script (avg, p50/p90/p95/p99, throughput, error% theo label) — làm "ground truth" | P4.1 | `scripts/analyze_jtl.py`, `analysis/ground_truth.md` | `analysis: ground-truth metrics from raw jtl` |
| [ ] 4.2 | Cho AI phân tích .jtl + đề xuất ngưỡng | P4.2 | `analysis/ai-raw-output/*.md` | `analysis: AI analysis of results` |
| [ ] 4.3 | Đối chiếu → bảng misinterpretation (AI nói / giá trị đúng từ .jtl / giải thích) | P4.3 | `analysis/human-review/misinterpretations.md` | `review: AI misinterpretation hunt` |
| [ ] 4.4 | Bắt AI đề xuất tối ưu → phân loại feasible / hallucinated | P4.4 | `analysis/human-review/optimizations.md` | `review: classify AI optimizations` |
| [ ] 4.5 | (Bonus) Thử 1 tối ưu feasible (VD bật WAL) → chạy lại Load, so sánh | P4.5 | `analysis/optimization_experiment.md` | `exp: verify WAL optimization` |

## Giai đoạn 5 — Continuous Performance Testing (Task 3, ≈ 1h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 5.1 | Thiết kế mô hình CPT + flow chart Mermaid | P5.1 | `cpt-proposal/CPT_PROPOSAL.md` | `docs: continuous perf testing proposal` |
| [ ] 5.2 | (Tùy chọn) Workflow GitHub Actions mẫu + script so p95 với baseline | P5.2 | `cpt-proposal/perf-regression.yml`, `scripts/compare_p95.py` | `ci: sample perf regression workflow` |
| [ ] 5.3 | Thảo luận trade-off (cost, false alarm) | P5.3 | mục trong CPT_PROPOSAL.md | – |

## Giai đoạn 6 — Agent Skill (≈ 1h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 6.1 | Viết `SKILL.md` + script hỗ trợ (sinh plan, chạy, phân tích) | P6.1 | `agent-skill/perf-test-skill/` | `feat: perf-testing agent skill` |
| [ ] 6.2 | Demo skill trên **1 endpoint group hoàn chỉnh** (VD Pool C admin hoặc coupon) → quay video | P6.2 | link YouTube | `docs: skill demo` |

## Giai đoạn 7 — Báo cáo & nộp bài (≈ 1h)

| # | Việc | Prompt | Output | Commit |
|---|---|---|---|---|
| [ ] 7.1 | Main report (MD → PDF) | P7.1 | `report/{MSSV}_HW05_Report.md/.pdf` | `docs: main report` |
| [ ] 7.2 | AI Critique 200–300 từ (**tự viết**, AI chỉ góp ý) | P7.2 | `ai-audit/AI_CRITIQUE.md/.pdf` | `docs: AI critique` |
| [ ] 7.3 | Hoàn thiện AI Audit Report (MD → PDF) | P7.3 | `ai-audit/AI_AUDIT_REPORT.md/.pdf` | `docs: AI audit report` |
| [ ] 7.4 | README: bảng tự chấm + test summary | – | `README.md` | `docs: README summary` |
| [ ] 7.5 | Xuất git log: `git log --stat > git-log/git_commit_log.txt` | – | `git-log/` | `chore: export git log` |
| [ ] 7.6 | Checklist nộp bài (bên dưới), nén `{MSSV}_HW05_AI_Performance_{Điểm}.zip` | P7.4 | `submission/` | – |

---

## Checklist nộp bài (thiếu 1 mục = 0 điểm)

- [ ] Main report (Markdown + PDF) có performance report + AI-analysis critique
- [ ] Link GitHub repo **public** (test plans + data)
- [ ] 3 test plan đúng tên `{MSSV}_{Load|Stress|Spike}_{YYYYMMDD}.jmx`
- [ ] 3 file `.jtl` **thô, đầy đủ** + 3 thư mục HTML report
- [ ] Ảnh resource monitor (mỗi run) + hardware spec (dxdiag + bảng, hostname trùng HW trước)
- [ ] Link YouTube unlisted (≥ 6 phút, tiếng Việt, tool + monitor cùng khung)
- [ ] AI Critique + AI Audit Report (Markdown + PDF)
- [ ] Git commit log (.txt)
- [ ] Bug report + ảnh GitHub Issues (nếu có)
- [ ] README.md: bảng tự chấm + scenarios + endpoint groups + endurance threshold (số) + số bug + link video
- [ ] Agent Skill + link video demo skill
- [ ] Tài liệu bổ trợ khác (endurance, lockout reset, CPT proposal)
