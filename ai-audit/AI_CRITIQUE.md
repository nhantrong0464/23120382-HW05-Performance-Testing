# AI Critique (200–300 từ)

<!-- [SV] TỰ VIẾT phần này (đề yêu cầu bài viết của chính sinh viên; AI chỉ được góp ý theo prompt P7.2).
Trả lời đủ 3 câu:
(1) AI sai / thiên lệch / thiếu ở đâu (dẫn ví dụ cụ thể có số liệu từ .jtl);
(2) Vì sao AI không tự phát hiện;
(3) Nguyên tắc rút ra khi cộng tác với AI.
Viết xong thì xóa khối comment này và khối "Tư liệu" bên dưới. -->

(bài viết của sinh viên)

---

### Tư liệu để tham khảo khi viết (chỉ là dữ kiện, KHÔNG phải bài viết; xóa trước khi nộp)

| Dữ kiện | Nguồn |
|---|---|
| AI giả định SUT bị giới hạn bởi CPU; hiệu chuẩn cho thấy node chỉ dùng 18–33% một core | `analysis/calibration.md`, phiên #6 và #13 |
| Plan Load do AI sinh tự gây vòng lặp nóng: 8.534 request 403 trong 8 s với 1 VU | `evidence/smoke-p1.6/03_negative_v2_bug_hot_loop.jtl` |
| Agent Task 2 đọc p95 Checkout ở Stress là 1.795 ms; số đúng là 1.168 ms (`statistic_window` 20.000) | `analysis/human-review/misinterpretations.md` M2 |
| Agent giải thích median > mean bằng "phân phối hai đỉnh" thay vì nghi ngờ nguồn số | M4 |
| Agent kết luận probe lockout "không chứng minh gì", trong khi kết quả đúng 25/25 | M7 |
| AI đề xuất Soak 260 VU = 75% năng lực, nhưng với think-time của Load thì chỉ khoảng 38% | phiên #17 |
| Lỗi chỉ lộ ra nhờ: smoke với dữ liệu sai, tự tính lại từ .jtl thô, đối chiếu định luật Little | các phiên |
