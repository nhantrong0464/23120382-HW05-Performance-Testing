# Task 3: Đề xuất Continuous Performance Testing (CPT) cho `eshop-sut`

> MSSV 23120382 · 2026-11-29, cập nhật 2026-11-30 cho workflow v2 (Account & Orders)
> Thành phần đi kèm (chạy được, đã thử trên máy local):
> - `scripts/perf_gate.py`: bộ quyết định có chạy test hay không, và chạy mức nào
> - `scripts/compare_p95.py`: so sánh p95 với baseline
> - `scripts/cpt_noise_runs.ps1`: đo độ nhiễu giữa các lần chạy
> - `cpt-proposal/perf-regression.yml`: GitHub Actions mẫu, **chưa chạy thử trên GitHub**

## 1. Mục tiêu và nguyên tắc

Phát hiện **regression hiệu năng** do một commit gây ra trước khi merge, **không** tốn CI cho những commit không thể ảnh hưởng hiệu năng, và **ít báo động giả**.

Các con số trong tài liệu lấy từ kết quả HW05 (workflow v2) của chính SUT này:
- Load 50 VU: p95 4 ms.
- Stress: bão hòa ở 1.260 VU (khoảng 1.650 req/s), mức ổn định tối đa 840 VU.
- Soak 630 VU: ổn định 12 phút, p95 khoảng 118 ms.
- Trong quá trình làm bài đã phát hiện HTML report mặc định của JMeter chỉ tính percentile trên 20.000 mẫu cuối (`statistic_window`). Vì vậy so sánh p95 phải tính từ .jtl thô.

## 2. Luồng xử lý

```mermaid
flowchart TD
    A([Sự kiện: PR mở/cập nhật · push main · nightly 02:00 · chạy tay]) --> B[Job gate: lấy danh sách file thay đổi<br/>git diff origin/main...HEAD]
    B --> C{perf_gate.py}
    C -->|nightly / chạy tay /<br/>label perf-full| F[Mức FULL<br/>Load 50 VU · 10 phút · 1 lần]
    C -->|commit có '[skip perf]'<br/>và không phải main| S0([SKIP: ghi lý do vào log])
    C -->|server.js · database.js ·<br/>package*.json · backend/** · perf/**| SM[Mức SMOKE<br/>100 VU · 90 s · lặp k = 3 lần]
    C -->|chỉ frontend-*, docs, *.md, ảnh| S0
    SM --> R[Mỗi lần: restart server → DB reset → seed 600 user → JMeter non-GUI]
    F --> R
    R --> CMP[compare_p95.py<br/>p95 từng label = median của k lần<br/>so với baseline cùng mức]
    CMP --> D{p95 tăng > 20%<br/>VÀ > 2 ms?<br/>hoặc error tăng > 1 pp?}
    D -->|Không| P[PASS: comment bảng kết quả lên PR · check xanh]
    D -->|Có| Q{Sự kiện?}
    Q -->|PR| PF[FAIL check + comment bảng có label vi phạm<br/>+ đính kèm .jtl làm artifact]
    Q -->|nightly| NI[Tạo GitHub Issue 'Perf regression' + label performance]
    PF --> H{Dev xem: regression thật?}
    H -->|Thật| FIX[Sửa code → push → chạy lại]
    H -->|Nghi nhiễu| RR[Re-run job / thêm label perf-full để chạy lâu hơn]
    P --> NB{Nightly trên main PASS?}
    NB -->|Có| BL[Mở PR cập nhật baseline_smoke/full.json<br/>người review duyệt]
    NB -->|Không| END([Giữ baseline cũ])
```

## 3. Bộ quyết định: chạy hay không (`perf_gate.py`)

Áp dụng quy tắc đầu tiên khớp:

| # | Điều kiện | Mức | Lý do |
|---|---|---|---|
| 1 | Nightly (`schedule`) hoặc chạy tay | **full** | Bắt regression tích lũy mà các smoke ngắn bỏ sót (ví dụ suy giảm theo dữ liệu kiểu Soak) |
| 2 | PR có label `perf-full` | **full** | Dev chủ động yêu cầu, ví dụ khi đổi schema hoặc thư viện DB |
| 3 | Commit message có `[skip perf]`, không phải push lên `main` | **skip** | Lối thoát cho commit chắc chắn vô hại. Không áp dụng cho `main`, vì baseline phải luôn được kiểm |
| 4 | Sửa `backend/server.js`, `backend/database.js`, `backend/package*.json` | **smoke** | Mọi truy vấn, schema, middleware và dependency nằm ở đây. Ví dụ: commit thêm `PRAGMA` hay index sẽ đổi hiệu năng |
| 5 | Sửa file khác trong `backend/**` hoặc `perf/**` (trừ `*.md`) | **smoke** | `perf/**` thay đổi nghĩa là plan hoặc data đổi, nên baseline có thể không còn so sánh được và cần xem lại |
| 6 | Chỉ sửa `frontend-*/**`, `docs`, `*.md`, ảnh | **skip** | Không đi qua backend. Đây là phần lớn commit của repo nhiều frontend này |
| – | Không xác định được file thay đổi | **smoke** | Chạy cho an toàn |

Đã kiểm thử bằng 10 tình huống (PR sửa `server.js` cho ra smoke; PR chỉ sửa `frontend-web` cho ra skip; `backend/README.md` cho ra skip; `[skip perf]` cho ra skip; label `perf-full` cho ra full; nightly cho ra full…). Ví dụ trên chính repo SUT: commit `85af3ba first upload` (66 file) cho ra **smoke** vì có `backend/database.js`.

## 4. Mức test và so sánh với baseline

| | Smoke (PR) | Full (nightly) |
|---|---|---|
| Plan | **Cùng** `23120382_Load_20261130.jmx` (cùng workflow auth → read → transactional) với tham số khác | Như Load chính thức |
| Tải | 100 VU, ramp 10 s, 90 s, think 0,5–1,5 s (khoảng 205 req/s, khoảng 12% capacity) | 50 VU, ramp 60 s, 600 s, think 1–3 s |
| Lặp | **k = 3**, mỗi lần restart server (DB reset) và seed lại | 1 |
| Thời gian | khoảng 6–7 phút gồm setup | khoảng 13 phút |
| Baseline | `perf/baseline_smoke.json` | `perf/baseline_full.json` |

**Quy tắc so sánh** (`compare_p95.py`):
1. p95 mỗi lần chạy tính bằng **nearest-rank từ .jtl thô**, bỏ ramp-up (`--skip-first`). **Không** dùng `statistics.json` của HTML report: với cấu hình mặc định, nó chỉ tính 20.000 mẫu cuối.
2. Giá trị của một label = **median của p95 qua k lần**. Một lần chạy bị nhiễu không làm hỏng kết quả.
3. Regression khi **đồng thời**: p95 > baseline × 1,20 **và** p95 − baseline > **2 ms** (runner chuyên dụng; runner dùng chung: +30% và +5 ms, xem §5). Cần ngưỡng tuyệt đối vì p95 của SUT chỉ vài ms: 2 → 3 ms đã là +50% nhưng vô nghĩa.
4. Error tăng > 1 điểm phần trăm thì cũng là regression. Label có ít hơn 200 mẫu thì không kết luận.
5. Mỗi mức có **baseline riêng**. Smoke và full có tải khác nhau nên không so sánh chéo được.

**Quản lý baseline:** lưu trong repo (`perf/baseline_*.json`, gồm commit sha, ngày, số lần chạy và p95 từng lần) ⇒ có lịch sử git. **Không tự động ghi đè.** Nightly trên `main`, nếu PASS, sẽ **mở PR** cập nhật baseline để người duyệt. Cách này chống "baseline trôi dần": nhiều regression nhỏ dưới ngưỡng cộng dồn, mỗi lần đều được chấp nhận làm baseline mới.

## 5. Độ nhiễu đo thực tế và lựa chọn ngưỡng

> Đo bằng `scripts/cpt_noise_runs.ps1` (2026-11-30, 20:23–20:31): chạy **5 lần smoke trên cùng một commit** (không có regression). Mỗi lần restart server, DB reset, seed 600 user, 100 VU × 90 s. Máy local (Ryzen 7 7840H, JMeter chung máy).
> Dữ liệu thô: `results/cpt-noise/smoke_{1..5}.jtl` (khoảng 18.300 mẫu mỗi lần; throughput 204,9–206,6 req/s, lệch < 1%; 0 lỗi). Mọi cảnh báo xuất hiện ở đây đều là **báo động giả**.

**p95 (ms) mỗi lần chạy, bỏ 10 s đầu:**

| Label | Lần 1 | Lần 2 | Lần 3 | Lần 4 | Lần 5 |
|---|---|---|---|---|---|
| 01_Login | 4 | 4 | 4 | 4 | 4 |
| 02_View_Profile | 2 | 3 | 3 | 3 | 3 |
| 03_List_Categories | 2 | 2 | 2 | 2 | 2 |
| 04_Browse_Products | 3 | 3 | 3 | 3 | 3 |
| 05_Buy_Now | 5 | 5 | 5 | 5 | 5 |
| 06_Order_Detail | 3 | 3 | 3 | 3 | 3 |
| 07_Cancel_Order | 6 | 6 | 7 | 7 | 6 |
| 08_Verify_Canceled | 3 | 3 | 3 | 3 | 3 |
| 09_Update_Profile | 5 | 5 | 5 | 5 | 5 |
| TOTAL | 4 | 4 | 4 | 4 | 4 |

**Tỉ lệ báo động giả** (lấy 3 lần làm baseline, so với các lần còn lại; mọi tổ hợp của 5 lần chạy, 10 label):

| Ngưỡng | k = 1 (so 1 lần) | k = 2 (median 2 lần) |
|---|---|---|
| +10%, không có ngưỡng tuyệt đối | 8/20 phép so sánh FAIL | 1/10 FAIL |
| +20%, không có ngưỡng tuyệt đối | 0/20 | 0/10 |
| **+20% và +2 ms (đề xuất, runner chuyên dụng)** | **0/20** | **0/10** |
| +20% và +5 ms | 0/20 | 0/10 |

**Độ nhạy: regression nhỏ nhất phát hiện được** (bơm regression giả vào `elapsed` của lần 4–5, baseline là median của lần 1–3):

| Label (p95 baseline) | Ngưỡng +20% & +2 ms | Ngưỡng +20% & +5 ms |
|---|---|---|
| 05_Buy_Now (5 ms) | từ **+2 ms** / **×1,5** | từ +5 ms / ×2 |
| 07_Cancel_Order (6 ms) | từ **+2 ms** / **×1,25** | từ +5 ms / ×2 |
| 06_Order_Detail (3 ms) | từ +3 ms / ×2 | từ +6 ms / ×3 |
| 02_View_Profile (3 ms) | từ +3 ms / ×2 | từ +6 ms / ×3 |
| 03_List_Categories (2 ms) | từ +3 ms / ×2,5 | từ +6 ms / ×4 |

⇒ Trên máy riêng, nhiễu của smoke v2 rất thấp: p95 lệch tối đa 1 ms giữa các lần. Với ngưỡng **+20% và +2 ms**, không có báo động giả nào, và bắt được regression từ **+2–3 ms**, tức nhạy gấp khoảng 2 lần so với ngưỡng +5 ms.
- **Vẫn giữ ngưỡng tuyệt đối:** nếu chỉ dùng %, 2 → 3 ms đã là +50%. Ở ngưỡng +10% không có ngưỡng tuyệt đối, đã có 8/20 báo động giả.
- **Trên runner dùng chung** (không đo được ở đây): khuyến nghị **+30% và +5 ms**, k = 5, và chỉ cảnh báo, không fail check. Trong quá trình làm bài, đã có lần một tiến trình khác chiếm RAM khiến máy phải paging và số liệu bị nhiễu rõ rệt. Runner dùng chung có thể gặp tình huống tương tự.
- **Mục tiêu của smoke:** chặn regression **vài ms trở lên** ở PR. Regression chỉ lộ ra gần điểm bão hòa (hàng đợi SQLite) thì smoke ở 12% capacity không thấy được; cần **full nightly** và một smoke gần knee (khoảng 630 VU) chạy theo label.

**Giới hạn của phép đo:** chỉ có 5 lần chạy trên một máy, trong một buổi. Trên runner thật cần thu số liệu ít nhất 2 tuần (§7) trước khi chốt ngưỡng.

## 6. Trade-off

| Vấn đề | Lựa chọn trong đề xuất | Đánh đổi / rủi ro |
|---|---|---|
| **Chi phí CI** | Gate bỏ qua commit chỉ sửa frontend/docs. Smoke khoảng 7 phút thay vì Load 13 phút | Smoke ngắn **không** phát hiện được suy giảm tích lũy (Soak cần ≥ 12 phút mới thấy p95 tăng). Bù bằng full nightly, chấp nhận phát hiện trễ tối đa 1 ngày |
| **Runner dùng chung vs chuyên dụng** | Đề xuất **self-hosted runner chuyên dụng** (label `perf`) | Runner chung của GitHub đổi phần cứng giữa các lần chạy và có "hàng xóm ồn". Trong bài này, khi một tiến trình khác chiếm RAM khiến máy phải paging, p95 ở tải cao tăng rõ rệt. Runner chuyên dụng tốn tiền và công bảo trì, nhưng là cách duy nhất để ngưỡng ±20% có ý nghĩa. Nếu bắt buộc dùng runner chung: k = 5, ngưỡng 30%, và chỉ cảnh báo (không fail check) |
| **Ngưỡng %** | +20% **và** +2 ms (runner chuyên dụng) | Ngưỡng thấp: nhiều báo động giả, dev mất niềm tin và bỏ qua check. Ngưỡng cao: lọt regression nhỏ. Với ngưỡng 2 ms, smoke vẫn **mù** với regression < 2–3 ms ở tải nhẹ (xem §5). Đây là lý do vẫn cần nightly full và Stress định kỳ |
| **Số lần lặp k** | k = 3, lấy median | k lớn giảm nhiễu nhưng thời gian CI tăng tuyến tính. Median của 3 lần chịu được 1 lần chạy lỗi. k = 1 thì một lần GC pause có thể làm fail |
| **Mức tải smoke** | 100 VU (~12% capacity) | Tải thấp: ít nhiễu nhưng **kém nhạy**, vì regression về hàng đợi chỉ lộ ra gần điểm bão hòa (Stress: p95 8 ms ở 210 VU → 169 ms ở 630 VU). Tải gần knee (khoảng 630 VU): nhạy hơn nhiều nhưng nhiễu cũng lớn hơn nhiều. Có thể thêm smoke thứ hai ở ~300 VU chạy theo label |
| **Trạng thái dữ liệu** | Mỗi lần chạy restart server (DB reset) + seed | Đảm bảo các lần chạy so sánh được với nhau (bảng `orders` tăng khoảng 12.000 dòng mỗi phút ở Soak; endpoint nào phụ thuộc số dòng sẽ chậm dần). Đánh đổi: không phát hiện regression chỉ xuất hiện khi DB lớn. Có thể thêm một nightly chạy với DB đã seed sẵn nhiều đơn |
| **Khi nào bỏ qua** | Theo đường dẫn file + `[skip perf]` | Rủi ro: một thay đổi ở `frontend-web` gọi API nhiều hơn (N+1 request) sẽ **không** bị phát hiện, vì perf test chỉ đo backend với workflow cố định. Chấp nhận được; phần đó thuộc kiểm thử hiệu năng frontend |
| **Hành động khi fail** | PR: fail check + comment. Nightly: tạo issue | Fail check cứng có thể chặn merge vì nhiễu. Cho phép override bằng re-run hoặc label `perf-full` (chạy lâu hơn, ít nhiễu hơn), nhưng **không** cho bỏ check trên `main` |

## 7. Lộ trình triển khai đề xuất

1. Copy `test-plans`, `data`, `scripts/{seed_data.js, perf_gate.py, compare_p95.py}` vào `eshop-sut/perf/`. Thêm workflow ở **chế độ chỉ cảnh báo** (không fail check) trong 2 tuần để thu số liệu nhiễu trên runner thật.
2. Hiệu chỉnh `--rel`/`--abs-ms` theo phân phối nhiễu đo được, rồi bật fail check.
3. Thêm smoke gần knee (theo label) và nightly với DB lớn khi đã ổn định.
