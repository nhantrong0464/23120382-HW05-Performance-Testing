# AI Audit Report: HW05 (MSSV 23120382)

I use AI tools for the following tasks,

- **AI tool:** Claude Code (VS Code extension). Model **Claude Opus 5.5** từ đầu đến hết Task 2; **Claude Sonnet 5.5** từ giữa Task 2 (sinh viên đổi bằng `/model sonnet`). Riêng Task 2, phần "AI phân tích" do **một agent Claude mới, không có ngữ cảnh** thực hiện.
- Bản đầy đủ của từng phiên (prompt nguyên văn, output, lỗi của AI, human review) nằm trong `ai-audit/sessions/`.
- Cột "Chấp nhận / sửa" ghi các lỗi AI đã được phát hiện và sửa. **[SV]** bổ sung nhận xét của bạn trong mục "Human review" của từng file phiên.

> **Lưu ý về workflow (2026-11-30):** các dòng #3–#18 và #22 được thực hiện trên **workflow ban đầu** (`Login → Search → Detail → Add to Cart → View Cart → Checkout → My Orders`). Workflow này sau đó bị thay vì trùng với thành viên khác trong nhóm (dòng #24–#25); plan, kết quả và thí nghiệm của nó **đã bị xóa khỏi repo** (vẫn còn trong lịch sử git). Log các phiên đó được **giữ nguyên** để AI Audit đầy đủ và trung thực. Kết quả nộp bài là của workflow v2.

| # | Ngày giờ | Giai đoạn / Task | Prompt (rút gọn) → bản đầy đủ | Output (tóm tắt) | Chấp nhận / sửa |
|---|---|---|---|---|---|
| 1 | 2026-11-26 **[SV: giờ]** | P0: phân tích đề | "Phân tích chi tiết yêu cầu bài tập này, tạo khung folder và lập file task kèm danh sách prompt…" → [file](sessions/20261126_P0_requirement_analysis_smoke.md) | `docs/00_PHAN_TICH_YEU_CAU.md`, `docs/TASKS.md`, `docs/PROMPTS.md`, khung thư mục | Chấp nhận; prompt mẫu phải được cá nhân hóa |
| 2 | 2026-11-26/27 **[SV]** | P0.1: smoke API | "…viết chuỗi lệnh curl (PowerShell) kiểm tra login, products, cart, checkout…" → [file](sessions/20261126_P0_requirement_analysis_smoke.md) | `scripts/smoke_api.ps1` | Sửa lỗi ConvertTo-Json của PS 5.1 khi bọc mảng |
| 3 | 2026-11-27 | P1.1: nhóm endpoint | "làm tiếp P1.1 phân loại endpoint vào 3 nhóm" → [file](sessions/20261127_P1.1_endpoint_mapping.md) | `docs/01_endpoint_mapping.md`, bug B1–B9 | Chấp nhận |
| 4 | 2026-11-27 | P1.2: workflow | "làm tiếp P1.2, login lại mỗi N vòng" → [file](sessions/20261127_P1.2_workflow_design.md) | `docs/02_workflow_design.md` | SV chọn phương án login lại mỗi N vòng |
| 5 | 2026-11-27 | P1.3: dữ liệu CSV | Prompt P1.3 (CSV + script seed) → [file](sessions/20261127_P1.3_test_data.md) | `scripts/seed_data.js`, `data/*.csv`, `data/README.md` | N tăng từ 400 lên 600 sau hiệu chuẩn |
| 6 | 2026-11-27 | P1.4: tham số | "làm tiếp P1.4, tự đọc cấu hình máy bằng systeminfo" → [file](sessions/20261127_P1.4_test_parameters.md) | `docs/03_test_parameters.md`, hardware spec | **Sai:** giả định CPU-bound; sửa sau hiệu chuẩn (#11) |
| 7 | 2026-11-27 | P1.5: lockout, assertion | "tiếp tục" → [file](sessions/20261127_P1.5_lockout_assertions.md) | `docs/03b_lockout_assertions.md`, `scripts/reset_lockout.js` | Chấp nhận (đã kiểm chứng bằng thực nghiệm) |
| 8 | 2026-11-27 18:35 | P1.6: plan Load | "tiếp tục P1.6, MSSV là 23120382" → [file](sessions/20261127_P1.6_load_testplan.md) | `23120382_Load_20261127.jmx` | **Sửa A1** (token NOT_FOUND) và **A2** (vòng lặp nóng) nhờ smoke âm |
| 9 | 2026-11-27 18:45 | P1.7: plan Stress | "đồng ý, tiếp tục P1.7" → [file](sessions/20261127_P1.7_stress_testplan.md) | `23120382_Stress_20261127.jmx` + probe lockout, `scripts/derive_jmx.py` | Sửa tài liệu "hold" (thực tế 4 phút) |
| 10 | 2026-11-27 18:51 | P1.8: plan Spike | "tiếp tục P1.8" → [file](sessions/20261127_P1.8_spike_testplan.md) | `23120382_Spike_20261127.jmx` | Chấp nhận |
| 11 | 2026-11-27 18:55 | P1.9: Soak, runner | "đồng ý dùng plan Load cho Soak, tiếp tục" → [file](sessions/20261127_P1.9_soak_and_runner.md) | `scripts/run_scenario.ps1`, `monitor_node.ps1` | SV quyết định: Soak dùng plan Load |
| 12 | 2026-11-27 19:00 | Công cụ | "đồng ý, copy JMeter sang D:\tools và tiếp tục" → [file](sessions/20261127_tools_jmeter_install_analyzer.md) | JMeter ở đường dẫn ASCII, `scripts/analyze_jtl.py` | Chấp nhận |
| 13 | 2026-11-27 19:03 | Hiệu chuẩn | "sẵn sàng" → [file](sessions/20261127_calibration.md) | `analysis/calibration*.md`; nâng Stress lên 70 → 560 | **AI tự bác bỏ giả định của #6** |
| 14 | 2026-11-27 19:13 | Chạy Load | "chạy luôn kịch bản Load chính thức" / "phân tích kết quả Load khi chạy xong" → [file](sessions/20261127_load_official_run.md) | `results/load/`, `analysis/load_result.md` | Chấp nhận |
| 15 | 2026-11-29 15:00 | Chạy Stress | "hãy chạy cho tôi" / "xong" → [file](sessions/20261129_stress_official_run.md) | `results/stress/`, `analysis/stress_result.md`, `scripts/monitor_system.ps1` | AI chạy dù RAM < 5 GB, bù bằng đo paging; ghi rõ hạn chế |
| 16 | 2026-11-29 15:30 | Chạy Spike | "đồng ý Soak 260 VU, chạy tiếp Spike" / "xong" / "phân tích…" → [file](sessions/20261129_spike_official_run.md) | `results/spike/`, `analysis/spike_result.md` | **Lỗi AI:** mất `node_resources.csv`; đã thêm bước tự kiểm tra |
| 17 | 2026-11-29 15:44 | Chạy Soak | "chạy tiếp Soak 260 VU" / "phân tích…" → [file](sessions/20261129_soak_official_run.md) | `results/soak/`, `analysis/soak_result.md` | **Lỗi AI:** think-time (đã sửa trước khi chạy), bước kiểm tra chặn oan |
| 18 | 2026-11-29 16:00 | Task 2 | "làm tiếp Task 2…" / "đối chiếu kết quả AI…" → [file](sessions/20261129_task2_ai_analysis.md) | `analysis/ai-input/`, `ai-raw-output/`, `human-review/` (12 lỗi M1–M12, phân loại Đ1–Đ8) | Phát hiện `statistic_window`; sửa properties, tạo lại report |
| 19 | 2026-11-29 16:15 | Task 3 | "…làm tiếp Task 3 CPT" → [file](sessions/20261129_task3_cpt.md) | `cpt-proposal/`, `scripts/{perf_gate,compare_p95}.py`, đo nhiễu | Sửa baseline smoke/full bị so chéo |
| 20 | 2026-11-29 16:28 | Agent Skill | "làm tiếp Agent Skill" → [file](sessions/20261129_agent_skill.md) | `agent-skill/perf-test-skill/`, `demo-coupon/` | Sửa bảng SLO tách lỗi chức năng/hạ tầng; lỗi encoding |
| 21 | 2026-11-29 17:00 | Giai đoạn 7 | "làm tiếp giai đoạn 7 báo cáo" → [file](sessions/20261129_phase7_report.md) | Báo cáo chính, `bugs/BUG_REPORT.md`, bảng audit này, README, PDF | AI **không** viết AI Critique (SV tự viết) |
| 22 | 2026-11-29 18:20 | Bonus P4.5: WAL | "làm bonus P4.5 bật WAL rồi chạy lại Stress" / "phân tích kết quả WAL khi chạy xong" → [file](sessions/20261129_P4.5_wal_experiment.md) | `analysis/optimization_experiment.md`, `wal_experiment.patch`, `scripts/wal_experiment.ps1`, 2 lượt Stress | Phát hiện BindException (máy tạo tải); chạy lại lượt gốc để so sánh công bằng |
| 23 | 2026-11-29 | AI Critique (P7.2) | Sinh viên gửi 4 đoạn nháp để góp ý; sau đó "sửa lại bản rút gọn" | AI góp ý (rõ ràng, đủ 3 câu hỏi, độ dài); khi được yêu cầu, AI **rút gọn** bản 542 từ của sinh viên còn khoảng 300 từ: cắt ý lặp, bỏ 1 câu sai sự thật, không thêm ý mới | Nội dung và lập luận là của sinh viên; sinh viên cần đọc lại và chỉnh theo giọng văn của mình |
| 24 | 2026-11-30 18:50 | Kiểm tra trùng workflow, đề xuất v2 | "luồng của tôi là gì" / "(ảnh luồng của bạn) … có bị trùng không" / "đề xuất luồng mới không trùng" → [file](sessions/20261130_workflow_v2.md) | Đối chiếu quy định của đề; đề xuất workflow Account & Orders (chỉ chung Login, Checkout) | SV duyệt với nhóm rồi chọn "làm theo luồng mới" |
| 25 | 2026-11-30 19:00 | Làm lại Task 1 (v2) | "làm theo luồng mới" / "tiếp tục" / "Tiếp tục hoàn thành tới giai đoạn như luồng lúc trước" → [file](sessions/20261130_workflow_v2.md) | 3 plan `*_20261130.jmx`, smoke, Load / Stress (mở rộng 1.680 VU) / Spike / Soak 630 VU, phân tích | **Lỗi AI:** Stress ban đầu không đủ tải để gãy, phải chạy lại; monitor node dừng sớm (đã sửa) |
| 26 | 2026-11-30 20:25 | Task 2 + Task 3 (v2) | (cùng phiên) → [file](sessions/20261130_workflow_v2.md) | Agent mới phân tích dữ liệu v2; 9 lỗi N1–N9; đo nhiễu CPT lại, ngưỡng 2 ms | **Lỗi AI (phiên chính):** README đầu vào thiếu mô tả assertion nội dung, gây lỗi N6 |
| 27 | 2026-11-30 20:45 | Bỏ luồng cũ, issue, báo cáo | "trước khi push lên nhớ bỏ luồng cũ điền Ảnh GitHub Issues …" → [file](sessions/20261130_workflow_v2.md) | Xóa luồng cũ khỏi repo, cập nhật bug report và Issues #1–#10, chụp ảnh issue, viết lại báo cáo | Giữ log phiên cũ (AI Audit phải đầy đủ) |

## Thống kê lỗi của AI được phát hiện

| Nhóm | Số lần | Ví dụ |
|---|---|---|
| Giả định không đo | 3 | CPU-bound (#6), Soak 260 VU "= 75%" (#17), capacity theo mô hình (Task 2 M8) |
| Thiếu kiểm tra đường lỗi | 2 | A1 token NOT_FOUND, A2 vòng lặp nóng (#8) |
| Hiểu sai công cụ | 3 | Concurrency TG hold (#9), `statistic_window` (#18), monitor chạy từ shell nền (#16) |
| Diễn giải sai số liệu (agent Task 2) | 12 | M1–M12 |
| Lỗi script / encoding | 3 | PS 5.1 JSON, cp1252, heredoc (#2, #20) |
