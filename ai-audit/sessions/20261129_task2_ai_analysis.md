# Phiên AI: Task 2, AI phân tích kết quả và săn lỗi diễn giải

- **Tool:** Claude Code (VS Code extension). Phiên chính: Claude Opus 5.5, sau đó Claude Sonnet 5.5 (sinh viên đổi model bằng `/model sonnet` giữa phiên). Agent phân tích: một subagent Claude mới, không có ngữ cảnh.
- **Thời gian:** 2026-11-29 16:00–16:40 (giờ máy)

## Prompt của sinh viên (nguyên văn)

```
làm tiếp Task 2 phân tích kết quả bằng AI
```
```
đối chiếu kết quả AI khi agent chạy xong
```
```
Tiếp tục làm tiếp khi nào có thì đối chiếu lại
```
(AI hỏi nguồn phân tích; sinh viên chọn "Subagent mới (Recommended)".)

## Prompt gửi cho AI phân tích

Nguyên văn ở `analysis/ai-input/README.md` (P4.2) và trong `analysis/ai-raw-output/P4.4_ai_optimizations.md` §đầu (P4.4). Agent bị giới hạn: chỉ đọc `analysis/ai-input/` (P4.2) và thêm `server.js`, `database.js` (P4.4). Không được thấy ground truth.
⚠️ Prompt P4.2 là bản do AI phiên chính soạn. **Sinh viên cần tự viết lại hoặc cá nhân hóa** trước khi nộp (đề cấm dùng chung prompt).

## Output

1. Gói đầu vào `analysis/ai-input/`: `statistics.json` của 4 bài, 250 dòng mẫu mỗi bài (seed = MSSV), README bối cảnh.
2. Output AI: `analysis/ai-raw-output/P4.2_ai_analysis.md`, `P4.4_ai_optimizations.md`.
3. Phiên chính phát hiện: HTML report mặc định chỉ tính percentile trên **20.000 mẫu cuối** (`statistic_window`). Đã kiểm chứng bằng cách tự tính, thêm `statistic_window=-1` vào `test-plans/hw05.properties`, và tạo lại 4 report (bản cũ giữ ở `results/*/html-report_statwindow20000/`).
4. Đối chiếu: `analysis/human-review/ground_truth_reference.md`, `misinterpretations.md` (12 lỗi M1–M12, kèm các điểm AI làm đúng), `optimizations.md` (phân loại Đ1–Đ8).

## Lỗi của phiên chính (AI) trong phiên này

- Lúc đầu nói "Load có 27.071 mẫu nên không bị ảnh hưởng bởi cửa sổ 20.000". Sai: dòng Total của Load cũng bị cắt cửa sổ, chỉ tình cờ trùng giá trị. Đã tự đính chính.
- README đầu vào mô tả probe là "cố ý nhận 401/403" mà không nói assertion kiểm tra đúng mã. Mô tả này góp phần gây lỗi M7 của AI phân tích.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
