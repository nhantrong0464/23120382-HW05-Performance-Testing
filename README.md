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
| `test-plans/` | `23120382_{Load,Stress,Spike}_20261127.jmx` (Soak = plan Load + `-J`), `hw05.properties` |
| `data/` | CSV data-driven (`users.csv` 600 user, products, keywords, addresses, lockout_users) |
| `scripts/` | Seed, reset lockout, chạy kịch bản, monitor, `analyze_jtl.py`, `perf_gate.py`, `compare_p95.py` |
| `results/{load,stress,spike,soak}/` | `.jtl` thô + `html-report/` + tài nguyên node / toàn máy; `results/cpt-noise/` |
| `evidence/` | Hardware, ảnh resource monitor, .jtl smoke của review plan |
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
| Kịch bản đã chạy | Load (50 VU, 10 phút) · Stress (70 → 560 VU, 18 phút) · Spike (20 → 300 → 20 VU) · Soak (260 VU, 12 phút) · Agent Skill: Load/Stress/Spike nhóm Coupon |
| Nhóm endpoint | Auth (`POST /api/login`) · Read (`GET /api/products`, `/api/products/:id`, `/api/cart`, `/api/orders/my-orders`) · Transactional (`POST /api/cart`, `POST /api/checkout`) |
| Load | 0 lỗi / 27.071 · 47,6 req/s · p95 4 ms (Checkout 8 ms) |
| Stress | 0 lỗi / 516.194 · **điểm gãy 420 VU** (throughput đi ngang ~628 req/s) · mức ổn định tối đa 350 VU |
| Spike | 0 lỗi / 48.674 · p95 5 → 11 → 5 ms · hồi phục ≤ 10 s |
| **Endurance threshold** | **Max stable RPS = 487,5 req/s** (Soak 12 phút; Stress: ~628 req/s ở 350 VU) · **p95 = 17 ms** (tăng 4 → 40 ms trong bài) · **Memory ceiling = 104 MB WS / 118 MB private** (node) · **Error = 0%** |
| Số bug / perf issue | 10 bug (B1, B2, B4, B5, B6, C1, C2, C3/B8, C4, B7) / 4 perf issue (P1–P4); xem `bugs/BUG_REPORT.md` |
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
