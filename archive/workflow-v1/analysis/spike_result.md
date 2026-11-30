# Kết quả SPIKE chính thức: `23120382_Spike_20261127.jmx`

> Chạy 2026-11-29, 15:35:47–15:41:55 (giờ máy), non-GUI, `scripts/run_scenario.ps1 -Scenario Spike`, `HEAP=-Xms512m -Xmx1536m`.
> Trạng thái trước khi chạy: server khởi động lại (DB tự reset), seed 600 + 5 user, 0 đơn, 0 tài khoản bị khóa. Đã tắt tiến trình `fczf` (nguyên nhân paging ở Stress). RAM trống khoảng 3,1 GB (Chrome vẫn mở).
> Dữ liệu thô: `results/spike/23120382_Spike_20261127.jtl` (48.674 mẫu), `results/spike/html-report/`, `results/spike/system_resources.csv` (toàn máy, mỗi 5 s), `results/spike/jmeter.log`.
> ⚠️ `results/spike/node_resources.csv` **rỗng** (chỉ có header), xem §6.
> Số liệu tính bằng `scripts/analyze_jtl.py --buckets 10` và `--window` (ground truth: `analysis/ground_truth_spike.md`).

## 1. Cấu hình

Ultimate Thread Group: baseline **20 VU** suốt bài (ramp 20 s, giữ 340 s) + spike **+280 VU** (đỉnh **300**) bắt đầu ở giây 120, ramp **10 s**, giữ 60 s, tắt 5 s. Think 0,5–1,5 s. Listener: View Results Tree (chỉ log lỗi).

## 2. Kết quả theo pha

| Pha | Giây | VU | req/s | Avg | p95 | p99 | Max | p95 Checkout | Err |
|---|---|---|---|---|---|---|---|---|---|
| Trước spike (baseline) | 0–120 | 20 | 35,9 | 1,8 | **5** | 8 | 46 | 9 | 0% |
| Đang tăng (ramp 10 s) | 120–130 | 20 → 300 | 387,5 | 3,9 | 11 | 24 | 114 | 17 | 0% |
| **Đỉnh spike** | 130–190 | 300 | **558,8** | 4,9 | **11** | **96** | 369 | 18 | 0% |
| Tắt spike | 190–200 | 300 → 20 | 79,8 | 2,5 | 4 | 43 | 130 | 7 | 0% |
| Sau spike (hồi phục) | 200–260 | 20 | 37,9 | 1,9 | **5** | 8 | 33 | 8 | 0% |
| Cuối bài | 260–370 | 20 | 36,5 | 1,5 | 4 | 7 | 21 | 7 | 0% |

Toàn bài: 48.674 mẫu, **0 lỗi**, p95 10 ms, max 369 ms.

## 3. Đánh giá theo chỉ số quan tâm (P1.4 §4.3)

| Chỉ số | Kết quả | Kết luận |
|---|---|---|
| Error trong cửa sổ spike | **0 / 37.394** | ✔ không có request nào bị từ chối |
| p95 trong cửa sổ spike | 11 ms (baseline 5 ms, gấp khoảng 2,2 lần) | ✔ vẫn rất xa ngưỡng 500 ms |
| Throughput lúc đỉnh | 558,8 req/s = **99%** mô hình (300 × 1,876 = 563) | ✔ SUT **hấp thụ trọn** đợt tăng 15 lần, không bão hòa |
| **Thời gian hồi phục** (từ lúc tắt spike đến khi p95 về baseline ±20%, tức ≤ 6 ms) | Ngay trong cửa sổ 10 s đầu tiên sau khi tắt (190–200 s: p95 4 ms) | ✔ **≤ 10 s** (giới hạn bởi độ phân giải cửa sổ) |
| Request bị treo | Max 369 ms, không có timeout | ✔ |

## 4. Quan sát chi tiết (chuỗi 10 s)

- **Đuôi phân phối tăng trong 30 s đầu của đỉnh:** p99 từ 8 ms (baseline) lên **105–127 ms** ở 130–160 s, rồi giảm dần còn **17 ms** ở 170–180 s dù vẫn 300 VU. p95 cũng giảm từ 15 → 6 ms. Như vậy có một **giai đoạn chuyển tiếp khoảng 30–40 s**: hàng đợi SQLite dồn lên khi 280 VU cùng bắt đầu vòng đầu tiên (cùng login, cùng checkout gần như cùng lúc), sau đó think-time ngẫu nhiên làm các VU lệch pha và tải dàn đều ra. *Giả thuyết, chưa kiểm chứng:* có thể còn do JIT/GC của Node khi lượng request tăng đột ngột. Không có số liệu CPU/RAM node để xác nhận (§6).
- **Cửa sổ 180–190 s:** p99 lại tăng lên 136 ms, p95 Checkout 66 ms. **Chưa giải thích được** từ số liệu hiện có; cửa sổ này ngay trước lúc tắt spike.
- So với Stress: ở bậc 280 VU, Stress có p95 20 ms, còn Spike ở 300 VU chỉ có p95 11 ms. Khác biệt hợp lý vì Stress đã chạy 6–8 phút trước bậc đó, nên giỏ hàng và lịch sử đơn đã tích lũy lớn hơn. Spike khớp với kết luận Stress: **300 VU nằm dưới điểm bão hòa 420 VU**.

## 5. Toàn vẹn dữ liệu

| Kiểm tra | Kết quả |
|---|---|
| 300 thread ↔ 300 email khác nhau | ✔ |
| `01_Login` trả 403 | 0 ✔ |
| **Số đơn trong DB = số checkout thành công** | **7.557 = 7.557** ✔ |
| jmeter.log có ERROR / OutOfMemory | 0 ✔ |

## 6. Hạn chế của lần chạy

1. **Thiếu số liệu tài nguyên của node.** `node_resources.csv` chỉ có header. Lỗi do AI chạy `run_scenario.ps1` từ shell Bash ở chế độ nền (khác cách chạy Stress), nên cửa sổ con của `monitor_node.ps1` bị đóng ngay sau khi ghi header. Script vẫn chạy đúng khi gọi trực tiếp (đã kiểm tra lại). **Đã sửa:** `run_scenario.ps1` giờ tự kiểm tra sau 7 s, nếu monitor không ghi được dòng dữ liệu nào thì dừng bài ngay. Nếu cần CPU/RAM node cho báo cáo hoặc video Spike, **chạy lại Spike (khoảng 7 phút)** từ cửa sổ PowerShell.
2. Số liệu toàn máy vẫn đủ (`system_resources.csv`): CPU toàn máy avg 3,8% / 5,6% / 4,0% (trước / đỉnh / sau), max 11,6%. RAM trống **không dưới 2,66 GB**. Pages/s ≤ 791 trong lúc spike (max 9.409 ở pha sau, khi p95 vẫn 4–5 ms). Java tối đa 612 MB ⇒ **lần chạy này không bị paging làm nhiễu**, khác với Stress.
3. Cửa sổ 10 s là độ phân giải nhỏ nhất có ý nghĩa thống kê (khoảng 380 mẫu ở baseline). Thời gian hồi phục thật có thể ngắn hơn 10 s.

## 7. Kết luận Spike

- **ĐẠT**: SUT hấp thụ đợt tăng đột ngột 20 → 300 VU trong 10 s mà **không có lỗi**. p95 chỉ tăng từ 5 lên 11 ms, throughput đạt 99% mô hình, và **hồi phục về baseline trong ≤ 10 s** sau khi tắt spike.
- Điểm cần lưu ý: **đuôi p99 tăng khoảng 13 lần** (8 → 96 ms) trong 30–40 s đầu của spike, do tải dồn cùng pha. Ở mức tải này chưa ảnh hưởng người dùng, nhưng nếu đỉnh spike vượt 420 VU (điểm bão hòa của Stress), hàng đợi SQLite sẽ dồn nhanh hơn nhiều.
- Đề xuất kịch bản bổ sung (nếu còn thời gian): spike lên **500 VU** (vượt điểm bão hòa) để đo hồi phục **sau khi** hệ thống bị quá tải thật.

## 8. Bằng chứng còn thiếu (sinh viên)

- [ ] (Tùy chọn) Chạy lại Spike từ PowerShell để có `node_resources.csv`, đồng thời quay video có JMeter + Task Manager cùng khung
- [ ] Ảnh HTML dashboard `results/spike/html-report/index.html`: Active Threads Over Time + Response Times Over Time + Transactions per Second (thấy rõ đỉnh và lúc hồi phục)
