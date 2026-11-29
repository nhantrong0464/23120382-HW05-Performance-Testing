# Phiên AI: Giai đoạn 0, phân tích đề + smoke API (P0.1)

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-26 (theo thời điểm tạo khung thư mục) **[SV: bổ sung giờ nếu còn nhớ hoặc có lịch sử chat]**
- File log này được tạo bổ sung ở giai đoạn 7, nội dung lấy từ lịch sử hội thoại.

## Prompt (nguyên văn)

```
Phân tích chi tiết yêu cầu bài tập này tao khung fouder và lập cho tôi file task kèm danh sách promt cho từng phần từng giai đoạn
```
```
Tôi đang chạy backend EShop (Node.js + Express + SQLite) ở http://localhost:3000. Đây là API spec: D:\Kiểm thử phần mềm\eshop-sut\api_specification.md Hãy viết cho tôi chuỗi lệnh curl (cú pháp PowerShell trên Windows) để kiểm tra lần lượt: login bằng test@eshop.com, lấy token, GET /api/products, GET /api/products/1, POST /api/cart và POST /api/checkout. Giải thích kết quả mong đợi của từng lệnh.
```
```
đã chạy smoke_api.ps1
```

## Output của AI

1. `docs/00_PHAN_TICH_YEU_CAU.md` (phân tích đề, endpoint, thang điểm, tham số ban đầu), `docs/TASKS.md` (8 giai đoạn), `docs/PROMPTS.md` (prompt mẫu P0.1–P7.4), `README.md`, `ai-audit/` mẫu, khung thư mục.
2. `scripts/smoke_api.ps1`: smoke 6 endpoint bằng `Invoke-RestMethod`.

## Lỗi của AI

- PowerShell 5.1: `ConvertTo-Json` bọc mảng thành `{value, Count}`. Đã sửa bằng `ConvertTo-Json -InputObject @($cart)`.
- Port 3000 lúc đầu bị một project khác chiếm. AI báo lại cho sinh viên, không tự tắt tiến trình.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai:
