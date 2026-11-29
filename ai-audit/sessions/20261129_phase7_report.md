# Phiên AI: Giai đoạn 7, báo cáo và chuẩn bị nộp

- **Tool:** Claude Code (VS Code extension), model Claude Sonnet 5.5
- **Thời gian:** 2026-11-29 ~17:00–17:20 (giờ máy)

## Prompt (nguyên văn)

```
làm tiếp giai đoạn 7 báo cáo
```

## Output của AI

1. `report/23120382_HW05_Report.md` + `.pdf`: 12 mục theo khung P7.1. Mọi số liệu lấy từ `analysis/*.md` (đã tính từ .jtl thô). Các chỗ cần ảnh hoặc nhận xét cá nhân được đánh dấu **[SV]**.
2. `bugs/BUG_REPORT.md`: 4 perf issue và 10 bug, viết sẵn dạng GitHub Issue (bước tái hiện, mong đợi / thực tế, bằng chứng).
3. `ai-audit/AI_AUDIT_REPORT.md` + `.pdf`: 21 dòng, mở đầu bằng câu bắt buộc, kèm bảng thống kê lỗi AI. Bổ sung file phiên còn thiếu `20261126_P0_requirement_analysis_smoke.md`.
4. `ai-audit/AI_CRITIQUE.md`: **AI không viết bài.** Chỉ để lại hướng dẫn và bảng dữ kiện (có nguồn) để sinh viên tự viết.
5. `README.md`: test summary (endurance threshold bằng số, số bug, kịch bản, nhóm endpoint). Cột tự chấm điểm để trống.
6. `scripts/md2pdf.py` (python-markdown + Chrome headless); `cpt-proposal/CPT_PROPOSAL.pdf`.

## Lỗi của AI trong phiên

- Bản PDF đầu không hiển thị danh sách gạch đầu dòng (python-markdown cần dòng trống trước danh sách). Đã sửa trong `md2pdf.py` mà không đổi nội dung MD.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai:
