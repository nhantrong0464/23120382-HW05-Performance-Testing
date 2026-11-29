# Phiên AI: Agent Skill `perf-test-skill` + demo nhóm Coupon

- **Tool:** Claude Code (VS Code extension), model Claude Sonnet 5.5
- **Thời gian:** 2026-11-29 16:28–16:55 (giờ máy)

## Prompt (nguyên văn)

```
làm tiếp Agent Skill
```

## Output của AI

1. `agent-skill/perf-test-skill/`:
   - `SKILL.md`: frontmatter `name`/`description`, 5 bước, 3 checkpoint người duyệt, 6 quy tắc rút ra từ HW05.
   - `templates/workflow.schema.md`.
   - 6 script, chỉ dùng thư viện chuẩn của Python: `gen_jmx.py`, `seed_users.py`, `run_jmeter.py` (an toàn với đường dẫn tiếng Việt, `statistic_window=-1`), `analyze_jtl.py`, `make_report.py` (tách lỗi hạ tầng và lỗi chức năng, đối chiếu SLO), `audit_log.py`.
2. Demo end-to-end trên **nhóm Coupon** (khác workflow chính): `agent-skill/demo-coupon/`.
   - workflow 4 bước, 8 case CSV đặt `expect` theo spec, 3 file .jmx `23120382_{Load,Stress,Spike}_20261129.jmx`;
   - chạy smoke rồi 3 kịch bản (khoảng 14 phút), sinh `REPORT_DATA.md`, `REPORT.md`, `AI_AUDIT_LOG.md` (ghi bằng `audit_log.py`), `RUN_LOG.md` (lệnh tái lập và gợi ý quay video).
3. Kết quả demo:
   - SLO hiệu năng đạt ở cả 3 kịch bản, 0 lỗi hạ tầng. Stress 300 VU đạt 360 req/s, khớp mô hình, chưa gãy; p95 tăng 6 → 25 ms khi giữ 300 VU.
   - **4 bug chức năng**. Nặng nhất là C1: mã phần trăm khiến khách phải trả **gấp 10 lần** (`discount = -4.500.000`).

## Lỗi của AI trong phiên (đã sửa)

- `run_jmeter.py` bị lỗi `UnicodeEncodeError` khi in đường dẫn tiếng Việt ra console cp1252. Đã thêm `sys.stdout.reconfigure(utf-8)` cho mọi script.
- Bản đầu của `gen_jmx.py` có đoạn sinh hàng của Ultimate Thread Group viết rối và dễ sai. Đã viết lại rõ ràng trước khi chạy.
- `make_report.py` lần đầu tính lỗi ranh giới (SUT trả mã khác spec) là **lỗi hiệu năng**, khiến bảng SLO báo "KHÔNG ĐẠT" sai. Đã tách lỗi hạ tầng và lỗi chức năng. Bản đầu còn có số đếm lỗi lấy trên toàn bài trong khi p95 tính sau ramp-up; đã thống nhất cùng phạm vi.
- Khi sửa `make_report.py` bằng heredoc, AI làm hỏng chuỗi `"\n"` (lỗi cú pháp). Đã sửa và kiểm tra cú pháp toàn bộ script.

## Việc của sinh viên

- Quay video demo skill (gợi ý ở `agent-skill/demo-coupon/RUN_LOG.md`), có tool và monitor trong cùng khung hình, giọng nói của chính mình.
- Duyệt 3 checkpoint, đặc biệt cột `expect` theo spec và ngưỡng SLO. Điền phần Human review trong `agent-skill/demo-coupon/AI_AUDIT_LOG.md`.
- Có thể log bug C1–C3 lên GitHub Issues (Task 1, mục bug report).

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
