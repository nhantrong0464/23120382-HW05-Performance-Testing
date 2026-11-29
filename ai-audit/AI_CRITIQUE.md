# AI Critique

<!-- Nội dung: sinh viên tự viết (4 đoạn nháp, 542 từ, 2026-11-29). Theo yêu cầu của sinh viên, AI (Claude Sonnet 5.5) chỉ RÚT GỌN
còn khoảng 300 từ: cắt ý lặp, bỏ câu sai sự thật ("Add_To_Cart và View_Cart vượt ngưỡng 500 ms"), sửa vài từ cho chính xác
("cấu hình của bài này" -> "theo mặc định", "token rỗng" -> "thiếu token"). Không thêm ý mới. Đã khai báo trong AI Audit (#23).
Sinh viên đọc lại, chỉnh theo giọng văn của mình rồi xóa comment này trước khi nộp. -->

### (1) AI sai, thiên lệch hoặc thiếu ở đâu

Trong bài Stress, AI báo p95 của 06_Checkout là 1.795 ms, nhưng khi tính lại từ 81.365 mẫu trong .jtl, p95 của toàn bài là 1.168 ms. AI coi mọi chỉ số trong statistics.json là của toàn bài, trong khi theo mặc định, JMeter chỉ tính p95 trên dashboard từ 20.000 mẫu cuối. Test plan Load thì lặp lại đăng nhập thất bại mà không có thời gian chờ: negative smoke test cho thấy một người dùng ảo tạo 8.534 phản hồi 403 trong 8 giây.

### (2) Vì sao AI không tự phát hiện

AI có thấy dấu hiệu bất thường: My_Orders có median 827 ms và mean 293 ms. Nó suy ra phân phối hai đỉnh mà không kiểm tra hai chỉ số có được tính trên cùng tập mẫu hay không; median toàn bài thực ra là 62 ms. Không có .jtl đầy đủ, AI lẽ ra phải đánh dấu kết luận là tạm thời và yêu cầu thêm dữ liệu.

Ở test plan Load, AI chỉ thiết kế cho luồng đăng nhập thành công. Khi sửa lỗi thiếu token, AI thêm điều kiện đăng nhập lại ở vòng sau nhưng chưa rà xem nhánh thất bại có đi qua timer nào hay không.

### (3) Bài học khi cộng tác với AI

**Kiểm tra phạm vi của số liệu trước khi kết luận:** với chỉ số dùng để đánh giá ngưỡng, tôi sẽ kiểm tra cấu hình tổng hợp và tính lại từ .jtl thô.

**Dùng dấu hiệu bất thường để đặt câu hỏi kiểm chứng:** khi median cao hơn mean, tôi sẽ yêu cầu AI kiểm tra hai chỉ số có cùng tập mẫu hay không trước khi giải thích phân phối.

**Kiểm tra nhánh thất bại sau mỗi lần sửa test plan:** tôi sẽ lần theo luồng qua hai vòng lặp và chạy smoke test với thông tin đăng nhập sai.
