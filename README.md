# HW05: Performance Testing (EShop SUT)

- **Sinh viên:** {Họ tên} – 23120382
- **Công cụ:** Apache JMeter 5.6.3 (+ jpgc-casutg 2.10) · AI: Claude Code (Claude Opus 5.5, Claude Sonnet 5.5) · Task Manager + `scripts/monitor_node.ps1` / `monitor_system.ps1`
- **GitHub repo:** https://github.com/nhantrong0464/23120382-HW05-Performance-Testing
- **Video demo:** {link YouTube unlisted} · **Video Agent Skill:** {link}
- **Báo cáo chính:** [`report/23120382_HW05_Report.md`](report/23120382_HW05_Report.md) (+ PDF)

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `docs/` | Phân tích đề, TASKS, PROMPTS, thiết kế endpoint/workflow/tham số/lockout, human review test plan |
| `test-plans/` | `23120382_{Load,Stress,Spike}_20261130.jmx` (Soak = plan Load + `-J`), nguồn `workflow_v2.json`, `hw05.properties` |
| `data/` | CSV data-driven (`users.csv` tới 1.700 user, `order_cases.csv`, `addresses.csv`, `lockout_users.csv`) |
| `scripts/` | Sinh plan (`build_plans_v2.py`), seed, chạy kịch bản (`run_all_v2.ps1`, `run_scenario.ps1`), monitor, `analyze_jtl.py`, `perf_gate.py`, `compare_p95.py`, `md2pdf.py` |
| `results/{load,stress,spike,soak}/` | `.jtl` thô + `html-report/` + tài nguyên node / toàn máy; `results/cpt-noise/` |
| `evidence/` | Hardware (dxdiag), ảnh resource monitor, .jtl smoke kiểm chứng plan (`smoke-v2/`) |
| `analysis/` | Kết quả từng kịch bản, ground truth, gói đầu vào AI, output thô của AI, human review (Task 2) |
| `cpt-proposal/` | Đề xuất CPT + flowchart + workflow GitHub Actions mẫu (Task 3) |
| `agent-skill/` | `perf-test-skill/` + demo trên nhóm Coupon |
| `bugs/` | Bug report (+ ảnh GitHub Issues) |
| `report/` | Báo cáo chính (MD + PDF) |
| `ai-audit/` | AI Audit Report, AI Critique, log từng phiên |
| `git-log/` | `git_commit_log.txt` |

## Test summary

| Hạng mục | Giá trị |
|---|---|
| Workflow | **Account & Orders**: Login → Profile → Categories → Browse → Buy Now → Order Detail → (Cancel → Verify) → (Update Profile) |
| Kịch bản đã chạy | Load (50 VU, 10 phút) · Stress (210 → 1.680 VU, 18 phút; thăm dò 70 → 560 VU) · Spike (20 → 300 → 20 VU) · Soak (630 VU, 12 phút) · Agent Skill: Load/Stress/Spike nhóm Coupon |
| Nhóm endpoint | Auth (`POST /api/login`, `GET /api/users/me`) · Read (`GET /api/categories`, `/api/products`, `/api/orders/:id`) · Transactional (`POST /api/checkout`, `PUT /api/orders/:id/cancel`, `PUT /api/users/me`) |
| Load | 0 lỗi / 29.042 · 54,1 req/s · p95 4 ms (chậm nhất Cancel 7 ms) |
| Stress | 0 lỗi / 1.462.229 · **điểm gãy 1.260 VU** (throughput đi ngang ~1.650 req/s) · mức ổn định tối đa 840 VU · DB khớp 235.773 đơn |
| Spike | 0 lỗi / 55.594 · p95 5 → 9 → 4 ms · đỉnh 636 req/s (98% mô hình) · hồi phục ≤ 10–20 s |
| **Endurance threshold** | **Max stable RPS = 1.296 req/s** (Soak 630 VU, 12 phút, không suy giảm; Stress: 1.481 req/s ở 840 VU) · **p95 = 119 ms** (ổn định 110–126 ms) · **Memory ceiling = 128 MB WS / 138 MB private** (node) · **Error = 0%** |
| Số bug / perf issue | 6 bug có issue (C1, C2, B1, B2, B6, C3) + các bug khác từ đọc code (B4, B5, B7, B8, C4, nâng quyền qua `role`) / 4 perf issue (P1–P4); GitHub Issues #1–#10, xem `bugs/BUG_REPORT.md` |
| Video demo | {link} |

## Bảng tự đánh giá

| No. | Criteria | Grade | Self-Assessed |
|---|---|---|---|
| 1 | Task 1 — Load testing | 30 | |
| 2 | Task 1 — Stress testing | 20 | |
| 3 | Task 1 — Spike testing | 20 | |
| 4 | Task 2 — AI analysis + misinterpretation hunt | 10 | |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | |
| 6 | Agent Skills | 10 | |
| | **Total** | **100** | |
