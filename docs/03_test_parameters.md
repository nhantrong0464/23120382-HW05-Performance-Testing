# P1.4 — Tham số cho các kịch bản Load / Stress / Spike / Soak

## 0. Tham số CHỐT cho workflow v2 (2026-11-30), áp dụng cho các lần chạy chính thức

> Phần §1–§6 bên dưới là lập luận gốc (soạn trước khi chốt workflow). Phần lớn vẫn áp dụng: think-time, ramp-up, cách chọn listener, định nghĩa điểm gãy, công thức Soak. Bảng này ghi các giá trị thực tế đã dùng cho v2 và lý do thay đổi.

| Kịch bản | Plan | Thread Group | VU | Ramp-up / thời lượng | Think | Listener | Ghi chú |
|---|---|---|---|---|---|---|---|
| Load | `23120382_Load_20261130.jmx` | Thread Group | 50 | 60 s / 600 s | 1–3 s | Summary Report | Mô hình 50 × 1,08 = 54 req/s (đo được 54,1) |
| Stress | `23120382_Stress_20261130.jmx` | Concurrency TG + LP probe | **210 → 1.680** (8 bậc × 2 phút, giữ thêm 2 phút) | 16 phút tăng + 2 phút giữ | 0,5–1,5 s | Aggregate Report | Lượt đầu 70 → 560 VU **chưa gãy** (96% mô hình ở 560 VU), nên tăng `target` lên 1.680 và seed 1.700 user |
| Spike | `23120382_Spike_20261130.jmx` | Ultimate TG | nền 20; +280 ở giây 120 trong 10 s, giữ 60 s | khoảng 6 phút | 0,5–1,5 s | View Results Tree (Errors only) | Giữ nguyên như thiết kế ở §4.3 |
| Soak | plan Load + `-J` | Thread Group | **630** = 75% × 840 (mức ổn định tối đa của Stress v2) | 60 s / 720 s | 0,5–1,5 s | (HTML report) | Cùng think-time với Stress, để đúng 75% năng lực |

Thay đổi cấu hình JMeter cho v2 (`test-plans/hw05.properties`):
- `httpclient.reset_state_on_thread_group_iteration=false`: giữ kết nối qua các vòng lặp, tránh cạn cổng TCP tạm ở tải cao.
- `jmeter.reportgenerator.statistic_window=-1`: percentile trong HTML report tính trên toàn bộ mẫu.
- `sample_variables` thêm `qty`, `cancelFlag`, `total`.

---

> Đầu vào: [02_workflow_design.md](02_workflow_design.md), [data/README.md](../data/README.md), [hardware_spec.md](../evidence/hardware/hardware_spec.md).
> Ký hiệu: **[C]** = từ code hoặc số đo · **[GĐ]** = giả định do thiếu dữ liệu nghiệp vụ, phải nêu trong báo cáo · **[S]** = ước tính, cần xác nhận bằng bước hiệu chuẩn (§3).

---

## 1. Ràng buộc từ phần cứng và kiến trúc

| Ràng buộc | Hệ quả cho thiết kế |
|---|---|
| Backend là **Node.js một luồng** cho JS [C] | Backend chỉ dùng được **khoảng 1/16 CPU** của máy (1 trong 16 luồng). Trong Task Manager (tab Details, cột CPU tính theo % toàn máy), node chạy hết một luồng chỉ hiện khoảng **6,25%**. ⚠ **Đây là chỗ AI và người đọc dễ hiểu sai** ("CPU mới 6%, còn dư nhiều"). Cần dùng Resource Monitor hoặc đồ thị theo từng luồng để thấy một luồng đang chạy 100% |
| SQLite một connection, không bật WAL, mỗi lần ghi phải fsync [C] | Các lệnh ghi (checkout, login) **xếp hàng tuần tự**. NVMe giúp fsync nhanh, nhưng vẫn có trần thông lượng ghi [S] |
| JMeter và SUT chạy **chung máy** | JMeter tranh CPU và RAM với SUT. Nhờ có 16 luồng nên tranh chấp CPU không nghiêm trọng, nhưng RAM thì có (xem dòng dưới). Phải nêu là giới hạn trong báo cáo |
| **RAM trống chỉ 0,6 GB** lúc đo [C] | ⚠ Nếu chạy nguyên trạng, Windows sẽ đẩy bộ nhớ ra pagefile, làm latency tăng **không phải do SUT**. **Bắt buộc**: đóng Chrome, Zalo, Slack, Discord, các project node khác, và tắt WSL (`wsl --shutdown`). Mục tiêu còn **≥ 5 GB trống** trước mỗi lần chạy, chụp Task Manager làm bằng chứng |
| `users.csv` có 400 dòng | Tổng số thread JMeter tạo ra trong một lần chạy phải ≤ 400, nếu không thì phải seed lại với `--n 600` |

### Cấu hình JMeter
- Heap: sửa `bin/jmeter.bat`: `set HEAP=-Xms1g -Xmx2g -XX:MaxMetaspaceSize=256m`. 300–400 thread HTTP nhẹ cần khoảng 1 GB. Để 2 GB là có dư mà không lấn RAM của SUT.
- **Chạy non-GUI** cho mọi lần đo: `jmeter -n -t ... -l ... -e -o ...`. Chế độ GUI chỉ để quay video và chụp ảnh listener.
- Bật đủ cột trong .jtl: `jmeter.save.saveservice.output_format=csv`, cùng với `latency`, `connect_time`, `thread_counts`, `bytes`, `sent_bytes`, `label`, `response_code`, `successful` (chi tiết ở P3.1).

---

## 2. Mô hình tải: một vòng workflow sinh bao nhiêu request?

Mỗi vòng có 6 request, cộng 1 login sau mỗi N=3 vòng, trung bình **6,33 request/vòng**. Think-time đặt ở 3 vị trí, trước bước 3, 4 và 6 (P1.2 §7).

Thời gian một vòng ≈ **3 × think_avg + 6,33 × R**, với R là thời gian phản hồi trung bình. Khi tải thấp, R chỉ vài ms (đo ở §3).

Theo **định luật Little**: Throughput X ≈ VU × 6,33 / (3 × think_avg + 6,33 × R)

| Mức think-time | think_avg | Request/s mỗi VU (khi R ≈ 0) | Checkout/s mỗi VU |
|---|---|---|---|
| Thực tế (Load, Soak) | 2,0 s | ≈ 1,05 | ≈ 0,17 |
| Rút ngắn (Stress, Spike) | 1,0 s | ≈ 2,1 | ≈ 0,33 |

---

## 3. Bước 0: Hiệu chuẩn (bắt buộc làm trước Stress)

Chưa có số đo năng lực của SUT trên máy này, nên **mọi mức VU của Stress là ước tính [S]**. Trước khi chạy chính thức:

1. Reset DB, seed lại, khởi động lại server.
2. Chạy plan Load với `-Jthreads=1 -Jthink_offset=0 -Jthink_random=0` trong 2 phút. Ghi R trung bình của từng label, nhất là `06_Checkout` và `01_Login` (hai bước có ghi DB).
3. Chạy tiếp với `-Jthreads=20` và think = 0 trong 2 phút. Ghi throughput tối đa X₂₀ và %CPU của **một luồng** node.
4. Ước tính trần: `X_max ≈ X₂₀ / (%CPU một luồng)`. Từ đó suy ra số VU dự kiến làm SUT bão hòa: `VU_sat ≈ X_max / (request/s mỗi VU ở mức think-time của Stress)`.
5. **Điều chỉnh bậc Stress** để `VU_sat` rơi vào **bậc thứ 3–4** (giữa kịch bản). Ghi lại phép tính này vào báo cáo, vì đây là bằng chứng tham số được chọn dựa trên đo đạc chứ không phải đoán.

Các số ở §4 là **giá trị khởi điểm** cho trường hợp chưa hiệu chuẩn.

---

## 4. Tham số từng kịch bản

Mọi tham số đều truyền qua property (`${__P(threads,50)}`...) để đổi bằng `-J` khi chạy, không phải sửa .jmx.

### 4.1 LOAD: tải bình thường kỳ vọng

| Tham số | Giá trị | Lý do |
|---|---|---|
| Thread Group | **Thread Group chuẩn**, Loop = Infinite, Scheduler bật | Tải ổn định, không cần plugin |
| Số VU | **50** | [GĐ] Không có số liệu truy cập thật. Giả định "giờ cao điểm của một shop nhỏ" có 50 người dùng đồng thời. Ước tính ~53 request/s và ~8,4 checkout/s, đã cao hơn thực tế của một shop nhỏ (khoảng 30.000 đơn/giờ). Đây là mức an toàn để đo baseline |
| Ramp-up | **60 s** (~0,83 VU/s) | Đủ chậm để không tự tạo spike, đủ nhanh để không tốn thời gian. Quy tắc tham khảo: ramp-up ≥ số VU × thời gian một vòng / 5 |
| Duration | **600 s** (10 phút: 1 phút ramp, 9 phút ổn định) | Có hơn 3.000 vòng, tức hơn 3.000 mẫu cho mỗi label, đủ để p95 ổn định |
| Think-time | **Uniform Random Timer**: offset 1000 ms + random 2000 ms (từ 1–3 s, trung bình 2 s) | Mô phỏng người dùng đọc kết quả, xem sản phẩm, điền form |
| RELOGIN_EVERY | 3 | P1.2 |
| Listener | **Summary Report** (chỉ một listener) | Yêu cầu 3 listener khác loại |
| Tiêu chí đạt (đề xuất ban đầu, chốt ở P1.5/Task 2) | error < 1%, p95 < 500 ms cho mọi label | [GĐ] Ngưỡng phổ biến cho API web |

### 4.2 STRESS: tăng theo bậc để tìm điểm gãy

> ⚠ **Đã điều chỉnh sau hiệu chuẩn** ([analysis/calibration.md](../analysis/calibration.md)): **70 → 560 VU, 8 bậc × 2 phút + giữ 2 phút (~18 phút)**, seed 600 user. Bảng dưới là **bản thiết kế ban đầu**, giữ lại để đối chiếu. Hiệu chuẩn cũng cho thấy nút cổ chai **không phải CPU của node** (chỉ 18–33% một core) mà là ghi tuần tự vào SQLite.

| Tham số | Giá trị | Lý do |
|---|---|---|
| Thread Group | **Concurrency Thread Group** (plugin `bzm`) | Tăng tải theo bậc, giữ đúng số VU đồng thời |
| Target concurrency | **350** | Không vượt 400 dòng `users.csv` (thread không bị tạo lại trong Concurrency TG [S], phải xác minh ở P2.2) |
| Ramp-up / Steps | Ramp-up 14 phút, **7 bậc**: 50 → 100 → … → 350 VU, mỗi bậc 50 VU | Mỗi bậc có đủ mẫu để tính p95 riêng |
| Hold target | 2 phút | Quan sát hành vi ở mức tối đa. *(Đính chính sau smoke P1.7: Concurrency TG đạt 350 VU ngay khi bắt đầu bậc cuối, nên 350 VU thực tế được giữ **4 phút**, từ phút 12 đến 16.)* |
| Tổng thời gian | **~16 phút** | |
| Think-time | Uniform Random: offset 500 + random 1000 ms (0,5–1,5 s) | Mỗi VU tạo tải nhiều gấp đôi. Đạt tới mức tải cao với ít thread hơn, giảm RAM cho JMeter. Đánh đổi: người dùng "vội" hơn thực tế, cần ghi rõ |
| Tải lý thuyết | 50 VU ≈ 105 req/s; **350 VU ≈ 740 req/s** (≈ 155 lệnh ghi SQLite/s) [S] | Nếu bước hiệu chuẩn cho thấy SUT vẫn chưa gãy ở 740 req/s: giảm think-time về 0–0,5 s, hoặc seed 600 user và đặt target 550 |
| Lockout probe | **Thêm** một thread group 1 VU dùng `lockout_users.csv` (P1.5) | Chứng minh plan có tính đến cơ chế lockout khi có tải |
| Listener | **Aggregate Report** | Có sẵn cột p90/p95/p99 cho từng label |
| Định nghĩa "gãy" | Bậc đầu tiên có **error > 5%** HOẶC **p95 > 2.000 ms** HOẶC throughput **không tăng nữa** dù VU tăng (đã bão hòa) | Xác định sau khi chạy bằng `analyze_jtl.py`, cắt theo khung thời gian của từng bậc. Không dùng AutoStop, để chạy đủ các bậc và thấy cả vùng sau điểm gãy |

### 4.3 SPIKE: tăng đột ngột rồi giảm, quan sát khả năng hồi phục

| Tham số | Giá trị | Lý do |
|---|---|---|
| Thread Group | **Ultimate Thread Group** (plugin `kg.apc`), 2 dòng cấu hình | Điều khiển chính xác thời điểm và tốc độ spike |
| Dòng 1: baseline | 20 VU, bắt đầu 0 s, ramp 20 s, giữ **340 s**, tắt 10 s | Tải nền chạy suốt bài |
| Dòng 2: spike | **+280 VU** (đỉnh 300), bắt đầu sau **120 s**, ramp **10 s**, giữ **60 s**, tắt **5 s** | Tăng 15 lần trong 10 giây, mô phỏng flash sale hoặc khi gửi thông báo đẩy. Sau khi tắt spike còn khoảng 2,5 phút chỉ có baseline để **đo thời gian hồi phục** |
| Tổng số thread tạo ra | 300 | ≤ 400 dòng users.csv |
| Tổng thời gian | **~6 phút** | |
| Think-time | 0,5–1,5 s (như Stress) | Người dùng đổ xô vào trong flash sale, thao tác nhanh |
| Listener | **View Results Tree**, bật **"Log/Display Only: Errors"** | Ghi chi tiết request lỗi lúc spike (mã lỗi, body). Chỉ log lỗi để GUI không ngốn RAM. *Phương án thay thế:* Response Time Graph |
| Chỉ số quan tâm | p95 và error trong cửa sổ spike, **thời gian hồi phục** (từ lúc tắt spike đến khi p95 về mức baseline ±20%), có request nào bị treo hay không | |

### 4.4 SOAK / ENDURANCE: tìm ngưỡng chịu đựng của máy

> **Quyết định P1.9 (sinh viên, 2026-11-27):** **không tạo file .jmx riêng**. Soak chạy **chính plan Load** với `-Jthreads=<X> -Jduration=720`. Lý do: workflow giống hệt Load, bớt một file phải bảo trì, và đề chỉ yêu cầu 3 plan Load/Stress/Spike. Lệnh chạy: `scripts\run_scenario.ps1 -Scenario Soak -Extra "-Jthreads=<X>"`. Kết quả lưu ở `results\soak\23120382_Load_20261127_Soak.jtl`.

| Tham số | Giá trị | Lý do |
|---|---|---|
| Thread Group | Thread Group chuẩn (**chính plan Load**) | |
| Số VU | **≈ 75% mức "ổn định tối đa"** tìm được ở Stress (bậc cuối cùng còn error < 1% và p95 < 500 ms). Giá trị khởi điểm nếu chưa có: **150 VU** [S]. **Chốt (sinh viên, 2026-11-29): 260 VU** = 0,75 × 350 VU (mức ổn định tối đa của Stress, xem analysis/stress_result.md §3). **Think-time 0,5–1,5 s như Stress** (`-Jthink_offset=500 -Jthink_random=1000`), vì 350 VU đo ở think này; với think 1–3 s thì 260 VU chỉ ≈ 38% năng lực (sinh viên chốt 2026-11-29) | Đủ cao để lộ rò rỉ hoặc suy giảm, nhưng không gãy ngay |
| Ramp-up | 60 s | |
| Duration | **12 phút** (đề yêu cầu 10–15 phút) | |
| Think-time | Như Load (1–3 s) | |
| Giám sát bổ sung | `scripts/monitor_node.ps1` ghi CPU/RAM của node mỗi 5 giây ra `results/soak/memory.csv` (P3.3) | Lấy **memory ceiling** và độ dốc tăng RAM (MB/phút) do giỏ hàng trong RAM không bao giờ bị xóa |
| Kết quả cần báo cáo | max stable RPS, p95 đầu/cuối bài, RAM đầu/đỉnh/độ dốc, error% | Yêu cầu "endurance threshold" của đề |

---

## 5. Bảng tóm tắt

| | Load | Stress | Spike | Soak |
|---|---|---|---|---|
| Thread Group | Standard | Concurrency (bzm) | Ultimate (kg.apc) | Standard |
| VU | 50 | 50→350 (7 bậc) | 20 → 300 → 20 | ~75% mức ổn định (khởi điểm 150) |
| Ramp-up | 60 s | 2 phút/bậc | spike 10 s | 60 s |
| Thời lượng | 10 phút | ~16 phút | ~6 phút | 12 phút |
| Think-time | 1–3 s | 0,5–1,5 s | 0,5–1,5 s | 1–3 s |
| RELOGIN_EVERY | 3 | 3 | 3 | 3 |
| Lockout probe | – | ✔ (1 VU) | – | – |
| Listener | Summary Report | Aggregate Report | View Results Tree (Errors only) | (không có, chỉ dùng .jtl + HTML) |
| Tải lý thuyết ở đỉnh | ~53 req/s | ~740 req/s | ~630 req/s | ~160 req/s |

**Tổng thời gian chạy** ≈ 10 + 16 + 6 + 12 phút, cộng khoảng 4 × 3 phút cho reset/seed/khởi động lại, cộng hiệu chuẩn khoảng 5 phút ⇒ **khoảng 1 giờ 5 phút**.

## 6. Quy trình trước mỗi lần chạy

1. Đóng ứng dụng nền, `wsl --shutdown`, kiểm tra RAM trống ≥ 5 GB (chụp ảnh).
2. `cd eshop-sut/backend && node database.js`, sau đó `node server.js`.
3. `node scripts/seed_data.js` (vì reset DB xóa hết user).
4. Mở Task Manager hoặc Resource Monitor đặt cạnh JMeter, chạy `monitor_node.ps1`.
5. Chạy JMeter non-GUI. Xong thì lưu .jtl, HTML report và ảnh chụp.

## 7. Giả định cần nêu trong báo cáo (để phần human review có chỗ phản biện)

1. [GĐ] Mức Load 50 VU không dựa trên số liệu thật.
2. Think-time ở Stress và Spike được rút ngắn để tăng tải trên mỗi VU, nên người dùng "vội" hơn thực tế.
3. Mỗi vòng đều checkout, nên tỉ lệ ghi cao hơn website thật (P1.2 §8).
4. JMeter chạy chung máy với SUT.
5. Chỉ có 5 sản phẩm, nên kết quả Read-heavy không ngoại suy được cho catalog lớn.
