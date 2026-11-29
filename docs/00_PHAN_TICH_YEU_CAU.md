# HW05 – Performance Testing: Phân tích chi tiết yêu cầu

> Nguồn: `2026.HW05.Performance Testing_En.pdf` + repo SUT https://github.com/ttbhanh/eshop-sut
> Hình thức: **cá nhân** · Thời lượng ước tính: **10 giờ** · Nộp: Moodle (.zip) · **Không nhận nộp trễ** · **Thiếu bất kỳ tài liệu bắt buộc nào → 0 điểm**

---

## 1. Tóm tắt một câu

Dùng **JMeter (hoặc k6 – bonus)**, được **AI dẫn dắt từng bước**, thiết kế và chạy **3 kịch bản Load / Stress / Spike** + **1 soak test ngắn** trên **cùng một workflow end-to-end** (login → duyệt/tìm sản phẩm → thêm giỏ → checkout) của backend EShop; sau đó **cho AI phân tích .jtl rồi bắt lỗi AI**, **đề xuất pipeline kiểm thử hiệu năng liên tục**, đóng gói thành **Agent Skill**, kèm **AI Audit Report, AI Critique, video, git log**.

---

## 2. Thông tin SUT (đã kiểm tra từ repo)

| Thành phần | Công nghệ | URL |
|---|---|---|
| Backend API | Node.js + Express 5 + **SQLite** (`sqlite3`) + JWT | `http://localhost:3000` |
| Frontend Web | React + Vite | `http://localhost:5173` |
| Web Admin | React + Vite | `http://localhost:5174` |

Khởi chạy backend: `cd backend && npm install && node database.js` (seed/reset DB) `&& node server.js`

Tài khoản mặc định: `test@eshop.com / Test1234!`, `admin@eshop.com / Admin123!` (setup_guide ghi `admin123` → cần kiểm chứng).

### 2.1 Endpoint liên quan đến 3 nhóm

| Nhóm | Endpoint | Ghi chú |
|---|---|---|
| **Auth-heavy** | `POST /api/login` `{email,password}` → `token` | Có cơ chế khóa tài khoản |
| | `POST /api/register` (dùng để tạo dữ liệu user cho CSV) | |
| **Read-heavy** | `GET /api/products`, `GET /api/products?search=kw` | |
| | `GET /api/products/:id`, `GET /api/categories` | |
| **Transactional** | `POST /api/cart` (Bearer) body `{id,name,price,quantity}` | |
| | `GET /api/cart`, `POST /api/checkout` `{total_amount, shipping_address}` | |
| | `GET /api/orders/my-orders`, (tùy chọn) `POST /api/apply-coupon` | |

### 2.2 Các đặc điểm code ảnh hưởng trực tiếp đến performance test (phát hiện khi đọc `server.js`)

| # | Quan sát | Hệ quả khi test |
|---|---|---|
| 1 | Login sai: `login_attempts + 2` (không phải +1) và khóa **180 giây** (spec: 30 giây) | Chỉ **2 lần sai** đã bị khóa ≥3 → Stress/Spike rất dễ kích hoạt lockout. Đây cũng là **bug** nên log lên GitHub Issues. |
| 2 | Khóa trả **HTTP 403**, sai mật khẩu trả **401** | Assertion phải phân biệt 401/403; cần bước **reset lockout** giữa các lần chạy. |
| 3 | Giỏ hàng lưu **in-memory** (`userCarts[userId].push(...)`) và **không bị xóa sau checkout** | Bộ nhớ process Node **tăng dần** → rất đáng quan sát trong **soak test** (memory ceiling / leak). |
| 4 | Checkout tin `total_amount` client gửi lên | Bug logic (FR-08) — có thể log thêm. |
| 5 | SQLite một file, mỗi checkout là một `INSERT` | Ghi đồng thời → khả năng `SQLITE_BUSY`/latency tăng khi stress → liên quan đề xuất **WAL** ở Task 2. |
| 6 | Mật khẩu so sánh plaintext, không bcrypt | Login rất nhẹ CPU → AI có thể "đoán" login là bottleneck sai. |

Cách reset lockout giữa các lần chạy (ghi lại vào báo cáo, chụp ảnh vào `evidence/lockout-reset/`):
- Cách A: `UPDATE users SET login_attempts=0, locked_until=NULL;` trên `backend/database.sqlite` (sqlite3 CLI / DB Browser).
- Cách B: chạy lại `node database.js` (reset toàn bộ seed).
- Cách C: chờ hết thời gian khóa (180s) rồi đăng nhập đúng 1 lần.

---

## 3. Phân rã yêu cầu theo từng Task

### Task 1 — Thiết kế & thực thi test có AI hỗ trợ (70 điểm: Load 30 · Stress 20 · Spike 20)

| Hạng mục | Yêu cầu cụ thể | Bằng chứng nộp |
|---|---|---|
| Thiết kế bằng AI **từng bước** | Không dùng 1 prompt chung chung. Dẫn AI qua: hiểu SUT → chọn endpoint → workflow → tham số → sinh .jmx → review | Log prompt trong AI Audit |
| 3 test plan cùng 1 workflow | Load, Stress, Spike phải dùng **cùng** workflow phủ **auth + read + transactional** | 3 file `.jmx` |
| Tham số thực tế | think-time, ramp-up, số thread/VU, duration cho từng kịch bản + **giải thích** | Bảng tham số trong report |
| Data-driven | ≥1 file **CSV** (credentials, product IDs, payload) dùng CSV Data Set Config | `data/*.csv` |
| **3 report view khác nhau** | Mỗi plan 1 listener khác loại, không trùng (VD: Load = Summary Report, Stress = Aggregate Report, Spike = View Results Tree / Response Time Graph) | Ảnh chụp listener |
| Đặt tên | `{StudentID}_{ScenarioType}_{YYYYMMDD}` (VD `22120xxx_Load_20261126.jmx`) | Tên file (**TA kiểm tra, không được giả**) |
| Human review | Liệt kê lỗi AI (ramp-up phi thực tế, think-time, thread sai, assertion yếu, thiếu xử lý lockout…) + **giải thích tại sao AI sai** (prompt, giới hạn model, đặc thù endpoint) | Bảng "AI sai gì / sửa thế nào / vì sao" |
| Chạy + bằng chứng | Mỗi run: ảnh **JMeter + Task Manager (process node)** cùng khung hình; **hardware report** (dxdiag + bảng spec); doc các bước reset lockout | `evidence/` |
| Kết quả thô | 3 file `.jtl` **đầy đủ** + 3 thư mục HTML report (`jmeter -g ... -o ...`) | `results/` |
| Endurance threshold | Soak 10–15 phút ở tải ổn định → số liệu cụ thể: **max stable RPS**, **memory ceiling**, p95 | `results/soak/` + bảng |
| Video demo | YouTube **unlisted**, **≥ 6 phút** tổng, tool + resource monitor **cùng khung**, **giọng nói tiếng Việt của chính mình** | Link |
| Bug report | Log bug thật / performance issue lên **GitHub Issues** có ảnh | Link + ảnh `bugs/` |

### Task 2 — AI phân tích & săn lỗi diễn giải (10 điểm)

1. Đưa `.jtl` (hoặc bản tóm tắt + mẫu dòng) cho AI → yêu cầu phân tích và **đề xuất ngưỡng hiệu năng** (p95, error rate, throughput).
2. **Human review**: tìm chỗ AI **đọc sai số liệu** — với mỗi lỗi, **trích giá trị đúng từ .jtl thô** (tự tính lại bằng script/Excel) và giải thích.
   - Lỗi điển hình cần soi: nhầm average với p95/p90; nhầm `elapsed` với `Latency`/`Connect`; tính throughput sai đơn vị (req/s vs req/min); tính error rate gộp cả request lockout 403 "mong đợi"; bỏ qua giai đoạn ramp-up; gộp các sampler khác nhau.
3. Bắt AI **đề xuất tối ưu** (DB index, connection pool, SQLite WAL, caching…) → phân loại **feasible / hallucinated** có lý do (VD: "connection pool" cho sqlite3 single-file là gần như hallucinated; WAL là feasible; index trên `products.name` không giúp `LIKE '%kw%'`…).

### Task 3 — Đề xuất Continuous Performance Testing (G9.6 Disrupt, 10 điểm)

- Mô hình **theo dõi commit** của SUT → **quyết định có chạy perf test hay không** (VD dựa vào file thay đổi: `backend/**` → chạy; chỉ `frontend-*`/docs → bỏ qua) → chạy smoke-perf → **so p95 với baseline** → cảnh báo regression.
- Bắt buộc: **flow chart** (Mermaid) + thảo luận **trade-off** (chi phí CI, false alarm do nhiễu, ngưỡng %, số lần lặp, runner chuyên dụng vs shared).

### Agent Skill (10 điểm)

- Xây skill tái sử dụng workflow: đọc API spec → sinh .jmx + CSV → chạy JMeter CLI → phân tích .jtl → báo cáo.
- Nộp skill + **video YouTube** demo end-to-end trên **một endpoint group hoàn chỉnh**.

### Phần bắt buộc khác (thiếu = 0 điểm)

| Mục | Nội dung |
|---|---|
| AI Audit Report (MD + PDF) | Câu khai báo *"I use AI tools for the following tasks,"* + mỗi lần tương tác: tên tool, ngày giờ, prompt, output |
| AI Critique (200–300 từ) | AI sai/thiên lệch/thiếu ở đâu? Vì sao không tự phát hiện? Bài học khi cộng tác với AI |
| Git commit log | 1 commit/bước (mỗi test plan, AI analysis, CPT proposal…) → xuất `git log` ra file text |
| README.md | Bảng tự chấm + test summary: kịch bản đã chạy, nhóm endpoint, endurance threshold (số), số bug/perf issue, link video |
| Main report (MD + PDF) | Báo cáo hiệu năng + AI-analysis critique |
| GitHub repo public | Chứa test plans + data files |

### Ràng buộc chống gian lận (TA kiểm tra)

- Tên test plan đúng format · `.jtl` thô **đầy đủ** · video có tool + monitor cùng khung + **giọng thật** · **hostname** trong hardware report **trùng** với các bài HW trước.
- **Không sao chép prompt** giữa sinh viên (0 điểm cả hai) → phải tự viết lại / cá nhân hóa các prompt mẫu trong `docs/PROMPTS.md`.
- Không trùng workflow với thành viên khác trong nhóm → chốt workflow với nhóm trước khi làm.

---

## 4. Bảng điểm & ưu tiên

| # | Tiêu chí | Điểm | Ưu tiên |
|---|---|---|---|
| 1 | Task 1 – Load | 30 | ★★★ |
| 2 | Task 1 – Stress | 20 | ★★★ |
| 3 | Task 1 – Spike | 20 | ★★★ |
| 4 | Task 2 – AI analysis + misinterpretation | 10 | ★★ |
| 5 | Task 3 – CPT proposal | 10 | ★★ |
| 6 | Agent Skill | 10 | ★ |
| | **Tổng** | **100** | |

Tên file nộp: `<StudentID>_HW05_AI_Performance_<Điểm3Số>.zip` (VD `22120xxx_HW05_AI_Performance_090.zip`).

---

## 5. Đề xuất tham số ban đầu (để review lại với AI, không phải đáp án cuối)

| Kịch bản | Threads/VU | Ramp-up | Duration | Think-time | Listener đề xuất |
|---|---|---|---|---|---|
| Load | 20–50 (tải "bình thường") | 60s | 5–10 phút | 1–3s (Uniform Random Timer) | **Summary Report** |
| Stress | tăng bậc 50 → 100 → 200 → 300+ (Concurrency/Stepping Thread Group hoặc nhiều Thread Group) | theo bậc 60s | đến khi error rate > 5% hoặc p95 vượt ngưỡng | 0.5–1s | **Aggregate Report** |
| Spike | baseline 10 → bật **200+ trong 5–10s** → về baseline | ~5s cho spike | 3–5 phút | 0.5–1s | **View Results Tree** (chỉ lỗi) hoặc Response Time Graph |
| Soak | ~70–80% mức ổn định tìm ở Stress | 60s | **10–15 phút** | như Load | Backend Listener/ Simple Data Writer + HTML report |

Lưu ý thiết kế:
- Mỗi VU dùng **một user riêng** từ `users.csv` (tránh nhiều VU cùng 1 tài khoản → khóa dây chuyền; và vì cart in-memory theo userId).
- Đăng nhập **1 lần/VU** (Once Only Controller) rồi lặp phần browse + cart + checkout — trừ khi muốn đo auth-heavy riêng.
- Trích token bằng **JSON Extractor** `$.token` → **HTTP Header Manager** `Authorization: Bearer ${token}`.
- Assertion: Response Code + JSON Assertion (`$.token` tồn tại, `$.orderId` tồn tại), Duration Assertion theo ngưỡng.
- Chạy **non-GUI**: `jmeter -n -t plan.jmx -l result.jtl -e -o html-report/` (GUI chỉ để demo/chụp ảnh).
