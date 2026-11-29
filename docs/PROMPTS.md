# HW05 – Danh sách prompt theo giai đoạn

> ⚠️ **Đề bài cấm sao chép prompt giữa sinh viên (0 điểm cả hai).** Đây là **khung prompt** — bạn phải viết lại bằng lời của mình, điền số liệu/ngữ cảnh thật của máy bạn, và lưu **nguyên văn prompt đã dùng + output** vào `ai-audit/sessions/`.
>
> Nguyên tắc: **mỗi prompt một bước** (AI-first, không dùng 1 prompt "chạy load test giùm"). Luôn dán ngữ cảnh thật (API spec, đoạn code, số liệu) thay vì để AI đoán. Kết thúc mỗi prompt bằng yêu cầu AI **nêu giả định và điều nó không chắc chắn** — đó là nguyên liệu cho phần human review.
>
> Biến: `{MSSV}`, `{DATE}`, `{CPU}`, `{RAM}`, `{N}`…

---

## Giai đoạn 0 — Chuẩn bị

**P0.1 – Kiểm tra SUT chạy được**

```
Tôi đang chạy backend EShop (Node.js + Express + SQLite) ở http://localhost:3000.
Đây là API spec: <dán api_specification.md>.
Hãy viết cho tôi chuỗi lệnh curl (cú pháp PowerShell trên Windows) để kiểm tra lần lượt:
login bằng test@eshop.com, lấy token, GET /api/products, GET /api/products/1,
POST /api/cart và POST /api/checkout. Giải thích kết quả mong đợi của từng lệnh.
```

**P0.2 – Cài JMeter và plugin**

```
Tôi dùng Windows 11, {RAM} RAM. Liệt kê các bước cài Apache JMeter bản mới nhất,
Java phù hợp, Plugins Manager và plugin Custom Thread Groups (Concurrency/Ultimate
Thread Group). Đề xuất cấu hình heap (HEAP trong jmeter.bat) hợp lý cho máy tôi
khi chạy tối đa ~300 thread ở chế độ non-GUI.
```

**P0.3 – Hardware report**

```
Tôi cần một bảng spec phần cứng cho báo cáo kiểm thử hiệu năng. Đây là output dxdiag
và systeminfo của tôi: <dán>. Hãy trích ra bảng Markdown gồm: hostname, OS, CPU (số
core/thread, xung), RAM, ổ đĩa, phiên bản Node.js, Java, JMeter. Không bịa thông tin
không có trong output — nếu thiếu hãy ghi "chưa có".
```

---

## Giai đoạn 1 — Thiết kế test (Task 1)

**P1.1 – Ánh xạ endpoint vào 3 nhóm**

```
Bối cảnh: tôi làm performance test cho backend EShop. Đây là API spec <dán> và các
route trong server.js <dán đoạn /api/login, /api/products, /api/cart, /api/checkout>.
Hãy phân loại endpoint vào 3 nhóm: auth-heavy, read-heavy, transactional.
Với mỗi endpoint: method, path, có cần token không, body mẫu, thao tác DB (đọc/ghi,
in-memory hay SQLite), và rủi ro hiệu năng dự đoán. Chỉ ra những gì bạn suy luận
mà không thấy trực tiếp trong code.
```

**P1.2 – Thiết kế workflow E2E**

```
Dựa trên bảng phân loại ở trên, hãy thiết kế MỘT workflow end-to-end cho virtual
user dùng chung cho Load/Stress/Spike, phủ cả 3 nhóm. Gợi ý: login → list/search
products → product detail → add to cart → view cart → checkout → my-orders.
Yêu cầu:
1. Liệt kê từng bước, sampler, biến trích xuất (token, productId, price), biến dùng lại.
2. Bước nào chạy 1 lần/VU, bước nào lặp.
3. Giải thích ngắn gọn vì sao workflow này đại diện cho từng nhóm endpoint.
4. Tỉ lệ đọc/ghi thực tế của một website TMĐT và workflow có phản ánh đúng không.
```

**P1.3 – Dữ liệu CSV**

```
Workflow cần data-driven. Hãy thiết kế các file CSV:
- users.csv (email,password) — mỗi VU một tài khoản riêng, đủ cho tối đa {N} VU
- products.csv (id,name,price) lấy từ GET /api/products
- addresses.csv (shipping_address)
Viết script Node.js (hoặc Python) để: (a) đăng ký {N} user qua POST /api/register
với mật khẩu hợp lệ theo FR-01, (b) gọi GET /api/products rồi xuất products.csv.
Giải thích cấu hình CSV Data Set Config (sharing mode, recycle on EOF, stop thread
on EOF) phù hợp cho từng file và lý do.
```

**P1.4 – Chọn tham số kịch bản**

```
Máy chạy cả JMeter và backend: {CPU}, {RAM}. Backend là Node.js single-process +
SQLite single-file. Hãy đề xuất tham số cho 4 kịch bản Load, Stress, Spike, Soak:
số thread/VU, ramp-up, duration, think-time (loại timer + khoảng), loop/scheduler,
loại Thread Group. Với mỗi tham số giải thích lý do. Lưu ý:
- Spike phải có đoạn tăng đột ngột rồi giảm.
- Stress phải tăng theo bậc để tìm breaking point.
- Soak 10–15 phút ở tải ổn định.
Nêu rõ giả định và rủi ro khi chạy JMeter cùng máy với SUT.
```

**P1.5 – Lockout & assertion**

```
Đây là code login: <dán đoạn /api/login>. Phân tích chính xác cơ chế khoá tài khoản
(bộ đếm tăng bao nhiêu mỗi lần sai, ngưỡng, thời gian khoá, mã HTTP trả về).
So sánh với đặc tả FR-02 <dán>. Sau đó đề xuất:
1. Cách thiết kế test để không bị khoá tài khoản ngoài ý muốn khi Stress/Spike.
2. Assertion cho từng sampler (response code, JSON path, duration).
3. Quy trình reset lockout giữa các lần chạy.
```

**P1.6 – Sinh test plan Load**

```
Sinh file JMeter .jmx (JMeter 5.6) tên {MSSV}_Load_{DATE}.jmx với:
- User Defined Variables: HOST=localhost, PORT=3000
- CSV Data Set Config cho users.csv, products.csv, addresses.csv (đường dẫn tương đối ../data/)
- HTTP Request Defaults, HTTP Header Manager (Content-Type: application/json)
- Once Only Controller: POST /api/login + JSON Extractor $.token
- Header Manager Authorization: Bearer ${token} cho các request cần xác thực
- Các bước workflow đã chốt ở P1.2 với tham số Load ở P1.4
- Uniform Random Timer làm think-time
- Assertion như P1.5
- Listener: CHỈ Summary Report (không dùng listener khác)
Xuất toàn bộ XML hợp lệ. Sau đó liệt kê các điểm bạn không chắc chắn.
```

**P1.7 – Sinh test plan Stress**

```
Dựa trên plan Load đã duyệt (dán .jmx đã sửa), tạo {MSSV}_Stress_{DATE}.jmx:
giữ nguyên workflow và CSV, thay Thread Group bằng tải tăng theo bậc
(vd 50→100→200→300 VU, mỗi bậc giữ {X} phút). Listener: CHỈ Aggregate Report.
Thêm cơ chế để run dừng/ghi nhận khi error rate vượt ngưỡng. Liệt kê điểm khác so với Load.
```

**P1.8 – Sinh test plan Spike**

```
Tạo {MSSV}_Spike_{DATE}.jmx cùng workflow: baseline {B} VU trong 1 phút → tăng
lên {S} VU trong ≤10 giây, giữ 1–2 phút → giảm về baseline, giữ 1 phút.
Dùng Ultimate Thread Group (hoặc giải pháp thuần JMeter nếu không có plugin).
Listener: CHỈ View Results Tree (bật "Errors only" để không tốn RAM)
— hoặc Response Time Graph. Giải thích lựa chọn.
```

**P1.9 – Soak/Endurance**

```
Tạo plan Soak từ plan Load: tải cố định ở {R}% mức ổn định tôi đo được ở Stress
(max stable = {Y} VU), chạy 12 phút. Đề xuất cách theo dõi RAM/CPU của process
node.exe theo thời gian trên Windows (PowerShell Get-Process ghi ra CSV mỗi 5s)
và viết script đó.
```

---

## Giai đoạn 2 — Review test plan

**P2.1 – AI tự review (để so với review của bạn)**

```
Đóng vai senior performance engineer. Review .jmx sau <dán> theo checklist:
ramp-up có thực tế không, think-time, số thread so với phần cứng, assertion có đủ
mạnh không, xử lý token hết hạn/lockout, CSV sharing mode, listener có làm nặng
JMeter không, cookie/header, biến có bị dùng chung giữa thread không.
Liệt kê lỗi theo mức độ nghiêm trọng.
```

> Sau đó **tự review**, ghi vào `docs/04_human_review_testplans.md` bảng:
> | # | AI đã sinh gì | Vấn đề | Đã sửa thành | Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint) |

**P2.2 – Debug smoke run**

```
Smoke run 1 VU bị lỗi sau: <dán response/log jmeter.log>. Request/response:
<dán>. Hãy chẩn đoán nguyên nhân và cách sửa trong .jmx (chỉ ra phần tử cụ thể).
```

---

## Giai đoạn 3 — Thực thi

**P3.1 – Lệnh chạy non-GUI**

```
Viết lệnh PowerShell chạy JMeter non-GUI cho plan {file}.jmx, xuất .jtl dạng CSV
có đủ cột (timeStamp, elapsed, label, responseCode, success, bytes, Latency,
Connect, allThreads...) vào results/{scenario}/ và sinh HTML dashboard vào
results/{scenario}/html-report. Giải thích các thuộc tính
jmeter.save.saveservice.* cần bật.
```

**P3.2 – Thủ tục reset lockout**

```
Viết script (PowerShell + sqlite3 CLI hoặc Node.js) reset login_attempts và
locked_until cho toàn bộ user trong backend/database.sqlite, kèm lệnh kiểm tra
trước/sau. Nhắc tôi những gì cần chụp màn hình để làm bằng chứng.
```

**P3.3 – Giám sát tài nguyên**

```
Viết script PowerShell ghi mỗi 5 giây: timestamp, CPU%, WorkingSet (MB),
PrivateMemory (MB), Handles của process node.exe đang chạy server.js, ra file
CSV. Script phải tự dừng khi tôi nhấn Ctrl+C và không làm nặng máy.
```

**P3.4 – Xác định endurance threshold**

```
Đây là số liệu thô của tôi: tóm tắt Stress theo từng bậc <dán bảng tôi tự tính:
VU, throughput, p95, error%> và memory.csv của Soak <dán>. Hãy giúp tôi xác định
"max stable RPS" (định nghĩa: error < 1% và p95 < {ngưỡng} ms), memory ceiling
và xu hướng RAM (có rò rỉ không). Trình bày cách tính để tôi tự kiểm lại.
```

**P3.5 – Dàn ý lời thoại video (tiếng Việt)**

```
Lập dàn ý lời thoại tiếng Việt cho video demo ≥6 phút: giới thiệu SUT & phần cứng,
workflow, chạy từng kịch bản (Load/Stress/Spike) với JMeter + Task Manager cùng
khung hình, giải thích chỉ số đang thấy, reset lockout, kết luận. Chỉ dàn ý gạch
đầu dòng — tôi sẽ tự nói bằng lời của mình.
```

**P3.6 – Viết bug report**

```
Tôi quan sát được: <mô tả + số liệu + ảnh>. Viết GitHub Issue theo mẫu: Title,
Environment, Steps to reproduce, Expected (trích FR), Actual, Evidence, Severity,
Ghi chú hiệu năng. Không phóng đại; chỉ dùng dữ kiện tôi cung cấp.
```

---

## Giai đoạn 4 — AI phân tích & săn lỗi (Task 2)

**P4.1 – Script ground truth (bạn chạy, không để AI "tính nhẩm")**

```
Viết script Python (pandas) đọc file .jtl CSV của JMeter và in theo từng label và
TOTAL: số mẫu, avg, min, max, median, p90, p95, p99 của elapsed; avg Latency,
avg Connect; error% (success=false); throughput (req/s) tính theo
(max(timeStamp+elapsed) - min(timeStamp)); phân bố responseCode.
Có tuỳ chọn bỏ qua giai đoạn ramp-up N giây đầu. Xuất Markdown.
```

**P4.2 – Cho AI phân tích (đây là "output của AI" cần phê bình)**

```
Đây là kết quả JMeter của 3 kịch bản Load/Stress/Spike trên backend EShop
(Node.js + SQLite) chạy trên {CPU}/{RAM}: <đính kèm .jtl hoặc mẫu + HTML statistics.json>.
1. Phân tích throughput, latency (avg/p90/p95/p99), error rate theo từng endpoint.
2. Xác định bottleneck và endpoint chậm nhất.
3. Đề xuất ngưỡng hiệu năng (SLO) hợp lý cho từng nhóm endpoint.
4. So sánh 3 kịch bản và nhận định hệ thống chịu tải ra sao.
```

**P4.3 – (Tự làm) Bảng misinterpretation**

> Đối chiếu từng con số AI đưa ra với `analysis/ground_truth.md`. Ghi:
> | # | AI nói | Giá trị đúng từ .jtl (file, label, cột) | Loại lỗi | Giải thích |
> Các lỗi hay gặp: avg↔p95, elapsed↔Latency, req/s↔req/min, tính cả ramp-up, coi 401/403 lockout là lỗi hệ thống, gộp các label, bịa số không có trong log.

Prompt phản biện (tùy chọn, để xem AI có tự nhận sai không):

```
Bạn nói p95 của POST /api/checkout là {x} ms. Tôi tính từ .jtl được {y} ms
(script đính kèm). Hãy giải thích vì sao có chênh lệch.
```

**P4.4 – Đề xuất tối ưu**

```
Dựa trên phân tích, đề xuất các tối ưu cụ thể cho backend này (đây là server.js
và database.js <dán>). Mỗi đề xuất: thay đổi gì, ở dòng nào, kỳ vọng cải thiện
chỉ số nào, bao nhiêu.
```

> Tự phân loại trong `analysis/human-review/optimizations.md`:
> | Đề xuất | Feasible / Hallucinated | Lý do (dựa vào code thật: sqlite3 không có connection pool thực sự, LIKE '%kw%' không dùng index, cart in-memory, v.v.) |

**P4.5 – Thực nghiệm kiểm chứng (bonus)**

```
Hướng dẫn bật SQLite WAL (PRAGMA journal_mode=WAL) trong database.js/server.js
với thư viện sqlite3, và cách tôi đo trước/sau bằng cùng plan Load để so sánh công bằng.
```

---

## Giai đoạn 5 — Continuous Performance Testing (Task 3)

**P5.1 – Thiết kế mô hình**

```
Đề xuất mô hình continuous performance testing cho repo eshop-sut:
- Trigger: theo dõi commit/PR
- Bộ quyết định: có chạy perf test không (dựa trên path thay đổi, loại commit,
  label, lịch nightly)
- Mức test: smoke-perf ngắn cho PR, full Load nightly
- So sánh p95 với baseline (lưu ở đâu, cập nhật thế nào), ngưỡng regression
- Hành động: comment PR, fail check, tạo issue
Vẽ flow chart bằng Mermaid.
```

**P5.2 – CI mẫu**

```
Viết GitHub Actions workflow mẫu: cài Node + JMeter, khởi động backend, chạy plan
smoke-perf, chạy scripts/compare_p95.py so với baseline.json, fail nếu p95 tăng
> {X}% ở bất kỳ endpoint nào trong {k} lần chạy lặp. Viết luôn compare_p95.py.
```

**P5.3 – Trade-off**

```
Phân tích trade-off của mô hình trên: chi phí runner/thời gian CI, nhiễu trên
shared runner gây false alarm, chọn ngưỡng % và số lần lặp, baseline trôi dần,
khi nào bỏ qua test. Đề xuất cách giảm false alarm (lặp nhiều lần, dùng median
của p95, ngưỡng thống kê, runner chuyên dụng).
```

---

## Giai đoạn 6 — Agent Skill

**P6.1 – Viết skill**

```
Tôi muốn tạo một Agent Skill (SKILL.md theo chuẩn Claude Agent Skills) tên
perf-test-skill để tái sử dụng quy trình: (1) đọc API spec, phân nhóm endpoint,
(2) sinh CSV + .jmx theo kịch bản Load/Stress/Spike với quy tắc đặt tên
{MSSV}_{Scenario}_{DATE}, (3) chạy JMeter non-GUI, (4) chạy analyze_jtl.py,
(5) sinh báo cáo + bảng ngưỡng, (6) tự ghi AI audit log (tool, thời gian, prompt,
output). Viết SKILL.md với frontmatter, các bước, checkpoint bắt buộc con người
review, và cấu trúc thư mục scripts/templates.
```

**P6.2 – Demo trên endpoint group mới**

```
Dùng perf-test-skill cho nhóm endpoint <VD: coupon — POST /api/apply-coupon,
GET /api/coupons> từ đầu đến cuối.
```

---

## Giai đoạn 7 — Báo cáo

**P7.1 – Khung báo cáo chính**

```
Dựa trên các file docs/*.md, analysis/*.md, results/*, hãy lập khung báo cáo chính
(Markdown) gồm: 1. Giới thiệu & phạm vi, 2. Môi trường & phần cứng, 3. Workflow &
dữ liệu, 4. Thiết kế 3 kịch bản (+ bảng tham số), 5. Review test plan AI, 6. Kết quả
từng kịch bản (bảng + ảnh), 7. Endurance threshold, 8. Bug/perf issues,
9. Task 2 – AI analysis & misinterpretation, 10. Task 3 – CPT proposal,
11. Kết luận. Chỉ dùng số liệu có trong file, không tự bịa.
```

**P7.2 – Góp ý AI Critique (bạn tự viết bản nháp trước)**

```
Đây là bản nháp AI Critique của tôi (200–300 từ): <dán>. Chỉ góp ý về độ rõ ràng
và việc trả lời đủ 3 câu hỏi (AI sai/thiên lệch ở đâu, vì sao không phát hiện,
bài học cộng tác). Không viết lại hộ.
```

**P7.3 – Tổng hợp AI Audit**

```
Từ các file log phiên AI trong ai-audit/sessions/, tổng hợp thành bảng: STT, tên
tool, ngày giờ, giai đoạn, prompt (rút gọn + link bản đầy đủ), tóm tắt output,
tôi đã chấp nhận/sửa gì. Mở đầu bằng câu "I use AI tools for the following tasks,".
```

**P7.4 – Kiểm tra trước khi nộp**

```
Đây là cây thư mục bài nộp <dán tree> và checklist trong docs/TASKS.md. Đối chiếu
và liệt kê mục còn thiếu hoặc sai quy tắc đặt tên.
```
