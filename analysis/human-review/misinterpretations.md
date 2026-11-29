# Task 2: Săn lỗi diễn giải số liệu của AI (P4.3)

> **AI được đối chiếu:** `analysis/ai-raw-output/P4.2_ai_analysis.md`. Đây là output của một agent Claude mới, không có ngữ cảnh phiên làm việc, chỉ đọc gói `analysis/ai-input/` (gồm `statistics.json` mặc định của JMeter và khoảng 250 dòng .jtl mẫu mỗi kịch bản).
> **Giá trị đúng:** tự tính từ .jtl thô bằng `scripts/analyze_jtl.py`. Tổng hợp ở `analysis/human-review/ground_truth_reference.md`; chi tiết ở `analysis/ground_truth_<sc>[_fullrun].md`.
> Ký hiệu nguồn: `St.jtl` = `results/stress/23120382_Stress_20261127.jtl`; tương tự `L`, `Sp`, `So`.

## 1. Bảng misinterpretation

| # | AI nói (vị trí trong P4.2) | Giá trị đúng từ .jtl thô (file, label, cột) | Loại lỗi | Giải thích |
|---|---|---|---|---|
| M1 | §0: `statistics.json` "tính trên **toàn bộ** bài chạy" | Chỉ avg/min/max/error/throughput tính trên toàn bài. **median/p90/p95/p99 chỉ tính trên 20.000 mẫu cuối mỗi label** (`jmeter.reportgenerator.statistic_window=20000`, mặc định của JMeter 5.6.3). Đã kiểm chứng: tự tính trên 20.000 dòng cuối của `St.jtl` ra đúng 190/1.004/1.131/1.358 | Hiểu sai nguồn dữ liệu (tool default) | Đây là gốc của M2–M5. AI đọc tên trường nhưng không biết cấu hình sinh ra trường đó. Sinh viên cũng không biết cho đến khi đối chiếu |
| M2 | §1.2 Stress p95: Login **1.515,9**, Search **1.885**, Product_Detail **1.384**, Add_To_Cart **524**, View_Cart **449**, Checkout **1.795**, My_Orders **1.924**, Total **1.131** ms | `St.jtl` toàn bài, cột `elapsed`, nearest-rank: Login **1.340**, Search **1.240**, Product_Detail **799**, Add_To_Cart **313**, View_Cart **258**, Checkout **1.168**, My_Orders **1.399**, Total **1.006** ms | Phân vị sai phạm vi (mỗi label chỉ tính 20.000 mẫu cuối, khoảng 4,4 phút cuối, gần như toàn bộ ở 560 VU; dòng Total chỉ khoảng 40 s cuối) | Số của AI phóng đại p95 **toàn bài** thêm 12–73% tùy label. *(Đính chính 2026-11-29: bản trước ghi AI kết luận "Add_To_Cart/View_Cart vi phạm p95 500 ms". Câu đó sai, AI không nói vậy. Câu gốc ở P4.2 §3: "ở 560 VU mọi nhóm đều vi phạm SLO p95 (p95 từ 449 đến 1.924 ms)", so với SLO do AI tự đặt: read ≤ 100, transactional ≤ 200 ms. Vì 20.000 mẫu cuối gần như nằm trọn ở 560 VU, kết luận "ở 560 VU vi phạm" lại **tình cờ đúng**. Lỗi nằm ở chỗ AI ghi nguồn số là "toàn bộ bài chạy".)* |
| M3 | §1.2 Stress Total **p99 = 1.358** ms | `St.jtl` toàn bài, Total p99 = **1.785** ms | Như M2, nhưng sai theo chiều **ngược lại** | 20.000 mẫu cuối có phân bố hẹp hơn toàn bài, nên p99 lại **thấp hơn** số thật. Lỗi cửa sổ không chỉ làm số "xấu hơn" mà còn làm sai hướng |
| M4 | §1.2: "median > mean (My_Orders 827 > 293) ⇒ phân phối **hai đỉnh**" | Toàn bài: My_Orders median **62** < mean 293,2; Total median **31** < mean 187,5. Phân phối **lệch phải** bình thường | **Giải thích sai một bất thường thật** | AI phát hiện đúng là có bất thường (median > mean là bất khả thi với phân bố này), nhưng tự dựng một giả thuyết hợp lý về mặt thống kê thay vì nghi ngờ nguồn số. Đây là kiểu lỗi nguy hiểm nhất: nghe thuyết phục và có lý luận |
| M5 | §1.4 Soak: "percentile Total cao hơn p95 mọi endpoint… là **sai lệch của cách JMeter tính percentile cho dòng Total**; nên dùng số theo endpoint". Sau đó dùng Checkout p95 **31**, My_Orders **30**, Product_Detail **29**, Search **24** làm "số đo tham chiếu" cho SLO (§3) | `So.jtl` toàn bài: Checkout **24**, My_Orders **22**, Product_Detail **22**, Search **17**, Total **17** ms | Chẩn đoán sai cơ chế ⇒ sửa sai chỗ | Mỗi label của Soak cũng có > 20.000 mẫu (khoảng 53k) nên **cũng bị cắt cửa sổ**. AI tin số theo endpoint là đúng, nên SLO ở §3 dựa trên các số bị phóng đại 30–40% |
| M6 | §4 so sánh: Spike Total p95 **5**, p99 **36**; Soak Total p95 **43** | `Sp.jtl`: p95 **10**, p99 **55**; `So.jtl`: p95 **17** | Như M1 | Spike Total (48.674 mẫu) và Soak Total cũng bị cắt cửa sổ. Bảng so sánh 4 kịch bản vì thế sai ở cột p95/p99 của 3 trên 4 kịch bản |
| M7 | §1.2 + §4: probe có errorPct = 0 ⇒ "assertion **coi 401/403 là thành công**, nên 0% lỗi **không chứng minh được gì** về lockout" | Assertion của từng bước probe kiểm tra **đúng mã mong đợi** (`LP_2/LP_3`: 401; `LP_4`: 403 **và** body chứa "bị khóa"; `Ignore Status` chỉ bỏ qua đánh giá mặc định của JMeter). `St.jtl` cột `responseCode`: LP_1 200 ×25, LP_2 401 ×25, LP_3 401 ×25, LP_4 403 ×25 ⇒ lockout đúng **25/25** | Kết luận vượt quá dữ liệu | AI không có file .jmx nên không biết assertion so khớp mã cụ thể. Đúng ra phải nói "không xác định được", không phải "không chứng minh được gì". README đầu vào ("cố ý nhận 401/403") cũng mơ hồ, nên **một phần lỗi do prompt** |
| M8 | §2.3: throughput theo bậc **ước lượng** bằng định luật Little; **trần khoảng 550–600 req/s**; ở 420 VU khoảng 548 req/s | Đếm trực tiếp `St.jtl` theo cửa sổ 120 s: 350 VU **628**, 420 VU **628**, 490 VU **669**, 560 VU **563**, hold **504** req/s. Trần thật **khoảng 630–670 req/s** | Suy diễn từ mô hình thay vì đo; tham số mô hình lệch | Z = 0,555 s được hiệu chỉnh từ throughput **toàn bài** của Soak (467,86, gồm cả ramp-up). Throughput ổn định thật là 487,5 ⇒ Z ≈ 0,533 s. Kết quả: trần bị đánh giá **thấp khoảng 10%**. AI có ghi "ước lượng từ mẫu", nhưng ở §3 lại dùng con số này làm capacity "công bố" (~550 req/s) |
| M9 | §2.3 bảng bậc 1 (70 VU): avg **18,9** ms, p90 **53** ms "do 70 Login đồng thời lúc khởi động" | `St.jtl` 0–120 s: avg **2,2** ms, p95 **6** ms | Kết luận từ mẫu quá nhỏ (n = 34, gồm 30 dòng đầu không ngẫu nhiên) | 30 dòng đầu của gói mẫu được chọn **cố ý** là 30 dòng đầu bài (nêu trong README), nên không đại diện cho cả bậc. AI gộp chúng với mẫu ngẫu nhiên rồi tính thống kê |
| M10 | P4.4 Đ8: "Stress bắt đầu với `orderId` khoảng **1.615** (`St.csv`) trong khi các bài khác bắt đầu từ 1 ⇒ DB không được reset" | `St.jtl`: checkout đầu tiên (dòng 228) có `orderId` = **1**. Dòng có 1.615 là **dòng mẫu ngẫu nhiên đầu tiên**, nằm giữa bài. DB được reset (0 đơn trước khi chạy, xem `analysis/stress_result.md`) | Đọc sai cấu trúc mẫu ⇒ bịa ra một vấn đề | Ở Stress, 30 dòng đầu chưa có checkout nào (70 VU mới đang login), nên `orderId` đầu tiên AI thấy thuộc phần mẫu ngẫu nhiên. AI quên rằng mẫu không liên tục, dù README đã ghi rõ |
| M11 | §2.2: "các thao tác ghi (Login, **Add_To_Cart**, Checkout) tranh khóa ghi SQLite" | `server.js:290-295`: Add_To_Cart chỉ `push` vào `userCarts` trong RAM, **không** chạm SQLite. Ở Stress, Add_To_Cart có p95 **313** ms, thấp hơn 3–4 lần các label có truy vấn DB | Giả định sai về hành vi endpoint | P4.4 (sau khi đọc code) có nêu đúng là giỏ hàng nằm trong RAM, nhưng **không quay lại sửa** câu này ở P4.2. Hiệu năng khác biệt giữa label có và không có DB chính là bằng chứng mạnh nhất cho nút cổ chai SQLite, và AI đã bỏ qua nó |
| M12 | §2.2: JMeter chạy chung máy nên "**một phần độ trễ đo được có thể do phía máy tạo tải**" (ngầm hiểu CPU) | `results/stress/system_resources.csv`: CPU toàn máy max **34%**; node max **46% một core**. Yếu tố máy thật sự là **paging RAM** do tiến trình ngoài (Available xuống 336 MB, r = 0,68 với p95 ở 560 VU) | Hướng đúng, cơ chế sai (thiếu dữ liệu) | AI không có số liệu tài nguyên nên nêu đúng loại rủi ro nhưng không định lượng được. Ghi nhận là "hợp lý nhưng chưa kiểm chứng" |

## 2. Những điểm AI làm **đúng** (để đánh giá công bằng)

| Điểm | Đối chiếu |
|---|---|
| Error 0% ở mọi kịch bản, không có nhầm 401/403 thành lỗi | ✔ đúng (`errorPct`, `success`) |
| Đơn vị throughput req/s; avg/throughput/max của Load, Spike, Soak, Stress | ✔ khớp ground truth (các trường này không bị cắt cửa sổ) |
| Stress: hệ thống "chậm dần, không từ chối request" | ✔ |
| Bão hòa từ 420 VU, knee khoảng 350 VU | ✔ trùng kết luận `analysis/stress_result.md` (dù số throughput sai, M8) |
| Soak có suy giảm theo thời gian, gắn với payload My_Orders/View_Cart tăng tuyến tính | ✔ (AI: 3 → 34 KB từng dòng; ground truth trung bình 2 phút: 2,6 → 30,6 KB) |
| Spike hồi phục ngay sau đỉnh; đỉnh 300 VU dưới knee | ✔ |
| Nêu rõ giới hạn: mẫu nhỏ, Soak 12 phút là ngắn, thiếu số liệu RAM/CPU | ✔ thận trọng đúng mức |
| Không nhầm `elapsed` với `Latency`/`Connect`; không tính ramp-up vào throughput "ổn định" mà ghi rõ "avg toàn bài" | ✔ |

## 3. Vì sao AI sai: phân loại nguyên nhân

| Nguyên nhân | Lỗi | Bài học |
|---|---|---|
| **Cấu hình mặc định của tool** mà cả AI lẫn người đều không biết (`statistic_window`) | M1–M6 | Không tin số tổng hợp chỉ vì nó do tool sinh ra. Phải tính lại ít nhất 1–2 số từ dữ liệu thô. Lỗi này chỉ lộ ra nhờ có ground truth độc lập |
| **Hợp lý hóa bất thường** thay vì nghi ngờ dữ liệu | M4, M5 | Khi thấy điều "bất khả thi" (median > mean), mô hình ngôn ngữ có xu hướng dựng một câu chuyện hợp lý. Prompt nên yêu cầu: "nếu số liệu mâu thuẫn, hãy nêu mâu thuẫn và đề xuất cách kiểm chứng trước khi giải thích" |
| **Thiếu ngữ cảnh** (không có .jmx, không có số liệu tài nguyên) | M7, M12 | Do cách đóng gói đầu vào (prompt). AI đúng ra nên nói "không xác định" thay vì kết luận phủ định |
| **Mẫu không đại diện, AI quên cấu trúc mẫu** | M9, M10 | README đã mô tả cách lấy mẫu, nhưng AI vẫn xử lý mẫu như dữ liệu liên tục. Không nên đưa mẫu có phần đầu chọn cố ý trộn với mẫu ngẫu nhiên, hoặc phải gắn cờ `is_head` cho từng dòng |
| **Suy diễn mô hình thay cho đo đạc** | M8 | Định luật Little là công cụ kiểm tra chéo tốt, nhưng không thay được việc đếm số mẫu theo cửa sổ thời gian. Tham số hiệu chỉnh lại lấy từ số toàn bài (gồm ramp-up) |
| **Không sửa lại kết luận cũ khi có thông tin mới** | M11 | Ở P4.4 AI biết giỏ hàng nằm trong RAM nhưng không quay lại sửa P4.2. Người review phải đọc chéo hai output |

## 4. Prompt phản biện (tùy chọn, sinh viên tự gửi để xem AI có tự nhận sai không)

```
Bạn nói p95 của 06_Checkout ở Stress là 1.795 ms (statistics.json, pct2ResTime).
Tôi tính từ .jtl thô (81.365 mẫu, nearest-rank) được 1.168 ms. Tính trên 20.000 mẫu cuối thì ra đúng 1.795.
Hãy giải thích chênh lệch, và cho biết những kết luận nào trong phân tích của bạn cần sửa.
```
