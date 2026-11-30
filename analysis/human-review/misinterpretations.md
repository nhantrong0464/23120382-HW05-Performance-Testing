# Task 2: Săn lỗi diễn giải số liệu của AI (P4.3), workflow v2

> **AI được đối chiếu:** `analysis/ai-raw-output/P4.2_ai_analysis.md`. Đây là output của một agent Claude mới, không có ngữ cảnh, chỉ đọc gói `analysis/ai-input/` (`statistics.json` + 250 dòng .jtl mẫu mỗi kịch bản).
> **Giá trị đúng:** tự tính từ .jtl thô bằng `scripts/analyze_jtl.py`. Tổng hợp ở `analysis/human-review/ground_truth_reference.md`; theo bậc và theo pha ở `analysis/ground_truth_<sc>.md`; tài nguyên ở `results/<sc>/{node,system}_resources.csv`.
> Ký hiệu nguồn: `St.jtl` = `results/stress/23120382_Stress_20261130.jtl`; tương tự cho `So`, `Sp`, `L`.

## 0. Bối cảnh: vì sao lần này AI ít lỗi hơn

Lần phân tích đầu tiên (trên dữ liệu thăm dò ban đầu, đã thay bằng workflow v2; ghi lại trong `ai-audit/sessions/20261129_task2_ai_analysis.md`) cho thấy AI mắc lỗi hàng loạt. Gốc rễ là một **cấu hình mặc định của JMeter**: HTML report chỉ tính percentile trên 20.000 mẫu cuối (`jmeter.reportgenerator.statistic_window`). Từ phát hiện đó, gói đầu vào lần này được sửa ở 3 điểm:

1. `statistic_window=-1` ⇒ `statistics.json` **khớp chính xác** với .jtl thô (ground truth §1).
2. Mẫu .jtl có cột `is_head_or_tail`, để AI biết dòng nào là đầu bài, ngẫu nhiên hay cuối bài.
3. README nói rõ probe cố ý nhận 401/403 và assertion so **đúng** mã mong đợi.

⇒ Các lỗi chép số liệu và đọc sai cấu trúc mẫu **không còn xuất hiện**. Các lỗi còn lại nằm ở **suy diễn**: mô hình thay cho đo đạc, số gộp toàn bài, và kết luận vượt quá dữ liệu.

## 1. Bảng misinterpretation

| # | AI nói (vị trí trong P4.2 / P4.4) | Giá trị đúng (file, cột) | Loại lỗi | Giải thích |
|---|---|---|---|---|
| N1 | §2.3: Stress **gãy ở khoảng 840–1.050 VU**, "throughput gần như ngừng tăng: khoảng 1.460 → 1.530 req/s, +5% cho +25% VU" | `St.jtl` đếm theo cửa sổ 120 s: 840 VU **1.481**, 1.050 VU **1.618** (**+9%**), **1.260 VU 1.650 (+2%)**, 1.470 VU 1.647. Bão hòa thật ở **1.260 VU** | Suy diễn từ mô hình thay vì đo → điểm gãy **sớm một bậc** | Throughput mỗi bậc được AI **ước lượng** bằng định luật Little, không đếm trực tiếp. Sai số theo bậc từ −7% đến +1% (ví dụ 1.050 VU: 1.530 so với 1.618 thật). Sai số đủ để dời "điểm ngừng tăng" xuống một bậc. AI có ghi "ước lượng", nhưng phần kết luận vẫn nêu một con số VU cụ thể |
| N2 | §2.3 chú thích: think-time hiệu chỉnh **Z ≈ 2,99 s/vòng** "từ Soak: 630 VU / 201,28 vòng/s" | Theo thiết kế: 2,87 điểm think × 1,0 s = **2,87 s/vòng**. Throughput Buy_Now của Soak khi ổn định (bỏ ramp-up) là **209,0/s**, không phải 201,28 | Tham số mô hình lấy từ số gồm cả ramp-up | `statistics.json › throughput` tính trên toàn bài, gồm cả 60 s ramp-up. AI có biết điều này (đã ghi ở §0 của chính output) nhưng vẫn dùng số đó để hiệu chỉnh ⇒ Z bị đánh giá cao, nên toàn bộ throughput ước lượng bị **thấp đi khoảng 4–5%** (gốc của N1) |
| N3 | §3: "Giới hạn vận hành an toàn **≤ 630–700 VU** (dưới điểm gãy khoảng 840 VU ít nhất 20%)" | Mức ổn định tối đa đo được (mọi label p95 < 500 ms) là **840 VU** (`St.jtl`, `07_Cancel_Order` p95 449 ms); bão hòa ở 1.260 VU | Kết luận dựa trên N1 | Giới hạn an toàn bị đặt thấp khoảng 20–25%. Đây là hậu quả dây chuyền của N1 + N2 |
| N4 | §1.4, §3: Soak "**bền vững khoảng 1.245 req/s**"; SLO "≥ 1.200 req/s bền vững ở 630 VU"; checkout "đo 201,28 đơn/s" | `So.jtl` bỏ 60 s ramp-up: **1.296 req/s** (mọi phút trong 1.282–1.300); Buy_Now **209,0/s** | Số toàn bài gồm cả ramp-up bị dùng như số ổn định | Thấp hơn thật khoảng 4%. SLO "≥ 1.200" vẫn đạt, nhưng mốc tham chiếu không đúng |
| N5 | §4: "Stress 1.680 VU chỉ đạt throughput trung bình **cao hơn Soak 630 VU khoảng 8,6%** (1.352,73 so với 1.245,49)" ⇒ ngụ ý thêm VU gần như không tăng năng lực | Capacity Stress (bão hòa) khoảng **1.650 req/s** so với Soak ổn định 1.296 req/s ⇒ **+27%** | So sánh hai số trung bình không cùng bản chất | Throughput trung bình của Stress gộp cả 8 bậc tải (từ 210 VU), không phải năng lực ở 1.680 VU; của Soak thì gồm ramp-up. Đem hai số đó so với nhau thì không ra được kết luận về khả năng mở rộng |
| N6 | P4.4 Đề xuất 8: "**error rate 0% có thể đang che giấu lỗi thật**", vì assertion trong JMeter chỉ kiểm tra theo mã trạng thái | Plan có assertion **nội dung** ở mọi bước (`$.user.email`, `$.email`, `$[0].name`, Groovy chọn sản phẩm, `orderId` là số, `$.status`, `$.total_amount`, `$.user_id`, `$.message`) cùng assertion Content-Type JSON. Đối chiếu DB sau bài: **số đơn = số mua thành công** (Stress 235.773, Soak 144.343, Spike 8.888) và **số đơn canceled = số hủy thành công** | Kết luận vượt dữ liệu (một phần do prompt) | Phát hiện ở code là **đúng** (callback bỏ qua `err`, `res.json(undefined)` vẫn trả 200). Nhưng kết luận rằng 0% lỗi *của bài test này* có thể sai là **không đúng**. README đầu vào chỉ ghi "Assertion theo mã mong đợi", không liệt kê assertion nội dung, nên AI không biết. **Lỗi mô tả đầu vào của người làm**, lặp lại kiểu lỗi M7 của lần đầu |
| N7 | §2.2 và P4.2 kết luận: bottleneck là SQLite **"kết hợp event loop đơn luồng"** | `results/stress/node_resources.csv`: CPU node khi bão hòa **38–45% một core** (max 51%) | Giả thuyết không kiểm chứng được nhưng được đưa vào kết luận | Event loop **chưa bão hòa**: còn hơn 50% thời gian rảnh. Nút cổ chai là hàng đợi truy cập SQLite (một kết nối, journal DELETE). AI không có dữ liệu CPU, lẽ ra chỉ nên nêu là giả thuyết |
| N8 | §2.2 điểm 5 và P4.4 Đề xuất 10: ở 1.680 VU "JMeter cũng tiêu tốn đáng kể CPU, một phần độ trễ có thể do client" | `results/stress/system_resources.csv`: CPU toàn máy **≤ 13%**, RAM trống ≥ 4.149 MB, paging ≤ 806 pages/s | Hướng đúng (nêu rủi ro), nhưng không có trong dữ liệu | Rủi ro hợp lý khi JMeter chạy chung máy, nhưng số đo cho thấy máy tạo tải **không** là yếu tố giới hạn trong lần chạy này. AI đã ghi "không tách được", nên đây là thiếu dữ liệu, không phải bịa |
| N9 | §3: "Stress ở bậc ≥ 1.050 VU **không đạt p95 tải cao** (**median** đã khoảng 190–520 ms)" | p95 theo bậc: 1.050 VU **348 ms**, 1.260 VU 526 ms… (`St.jtl`) | Dùng sai chỉ số làm bằng chứng | Kết luận "không đạt SLO p95 ≤ 200 ms" vẫn đúng, nhưng bằng chứng lại là **median ước lượng từ 36 mẫu**, không phải p95. Lần này AI đúng một cách tình cờ |

## 2. Những điểm AI làm **đúng** (đánh giá công bằng)

| Điểm | Đối chiếu |
|---|---|
| Chép đúng mọi số của `statistics.json` (N, avg, p90, p95, p99, max, error, throughput) | ✔ khớp ground truth §1 |
| Hiểu `LP_*` có `errorPct = 0` nghĩa là 401/403 mong đợi **đúng**, tức lockout hoạt động dưới tải | ✔ (25/25 chu kỳ) |
| Nhận ra p95 Stress 756 ms là số **gộp các bậc**, không đại diện cho bậc nào | ✔ |
| `07_Cancel_Order` chậm nhất ở cả 4 kịch bản, vì có 2 lượt truy vấn (SELECT rồi UPDATE) | ✔ khớp code `server.js:321-340` |
| Bước ghi đắt hơn đọc 3–8 lần ở Load | ✔ |
| Spike: p99 tăng khoảng 10 lần, hồi phục ngay sau khi rút tải | ✔ (đỉnh p99 92 ms; sau spike p95 4 ms) |
| Soak **không** suy giảm, có kèm cảnh báo về độ dài và cỡ mẫu | ✔ (p95 đi ngang 110–126 ms) |
| 1,87 lệnh ghi mỗi vòng (P4.4 §0) | ✔ trùng mô hình trong `docs/02_workflow_design.md` §4 |
| Đánh dấu mọi số suy ra từ mẫu là "ước lượng" | ✔ thận trọng đúng mức |

## 3. Vì sao AI sai: phân loại nguyên nhân

| Nguyên nhân | Lỗi | Bài học |
|---|---|---|
| **Mô hình thay cho đo đạc** khi thiếu dữ liệu theo thời gian | N1, N3 | Định luật Little dùng để kiểm tra chéo; kết luận "gãy ở bao nhiêu VU" phải lấy từ throughput đếm theo bậc. Nên đưa cho AI bảng throughput theo cửa sổ thời gian (HTML report có `Transactions per Second`) |
| **Dùng số gồm ramp-up dù biết** | N2, N4, N5 | AI ghi đúng quy ước ở đầu output, nhưng không áp dụng nó khi tính toán. Prompt nên yêu cầu: "chỉ dùng giai đoạn ổn định để hiệu chỉnh hoặc so sánh" |
| **Thiếu ngữ cảnh về test plan** (do người làm mô tả chưa đủ) | N6 | README phải liệt kê assertion nội dung và các kiểm tra toàn vẹn. Lần đầu đã mắc lỗi y hệt (probe); lần này sửa phần probe nhưng lại quên phần assertion nội dung |
| **Không có số liệu tài nguyên** | N7, N8 | Nên kèm `node_resources.csv` / `system_resources.csv`. Nếu không có, AI phải gắn nhãn "giả thuyết" chứ không đưa vào kết luận |
| **Dùng sai chỉ số làm bằng chứng** | N9 | Đối chiếu từng con số với đúng chỉ số mà SLO đặt ra (p95), không lấy median thay thế |

## 4. Prompt phản biện (tùy chọn, sinh viên tự gửi)

```
Bạn ước lượng throughput ở 1.050 VU là khoảng 1.530 req/s và kết luận Stress gãy ở 840–1.050 VU.
Đếm trực tiếp từ .jtl thô theo cửa sổ 120 s: 840 VU = 1.481, 1.050 VU = 1.618, 1.260 VU = 1.650, 1.470 VU = 1.647 req/s.
Tham số Z của bạn lấy từ throughput Soak gồm cả ramp-up. Hãy tính lại và cho biết điểm gãy và giới hạn vận hành an toàn thay đổi thế nào.
```
