# Định dạng `workflow.json`

```jsonc
{
  "group": "Coupon",                          // tên nhóm endpoint (dùng trong tên Thread Group, báo cáo)
  "description": "…",                         // 1–2 câu, xuất hiện trong comment của TestPlan
  "base": { "host": "localhost", "port": 3000 },
  "data_dir": "../data",                      // tương đối với thư mục test-plans
  "relogin_every": 3,                         // bước có "login": true chạy khi iter % N == 0 hoặc token == NOT_FOUND
  "think_ms": {                               // Uniform Random Timer: offset + random(0..random)
    "default": { "offset": 1000, "random": 2000 },
    "stress":  { "offset": 500,  "random": 1000 },
    "spike":   { "offset": 500,  "random": 1000 }
  },
  "csv": [
    // per_vu = true: mỗi VU lấy 1 dòng (Once Only Controller), hết dòng thì thread dừng (recycle=false, stopThread=true)
    { "file": "users.csv", "vars": "email,password", "per_vu": true, "quoted": false },
    // còn lại: dùng chung mọi thread, xoay vòng
    { "file": "coupon_cases.csv", "vars": "case,code,total,expect", "quoted": false }
  ],
  "steps": [
    {
      "label": "01_Login",                    // tên sampler = label trong .jtl
      "method": "POST", "path": "/api/login",
      "body": { "email": "${email}", "password": "${password}" },   // object → JSON, hoặc chuỗi raw
      "login": true,                          // bọc If Controller relogin + Start Next Thread Loop nếu lỗi
      "think": true,                          // think-time trước bước này (mặc định true)
      "expect": "200",                        // mã mong đợi; có thể là biến CSV: "${expect}"
      "extract": { "token": "$.token" },      // JSON Extractor, mặc định NOT_FOUND
      "json_asserts": [["$.token"], ["$.user.email", "${email}"]],   // [path] = tồn tại; [path, giá trị] = bằng
      "slo_group": "auth"                     // auth | read | transactional → đối chiếu SLO trong báo cáo
    },
    {
      "label": "04_Record_Usage", "method": "POST", "path": "/api/coupon-usage",
      "auth": true,                           // thêm header Authorization: Bearer ${token}
      "when": "\"${couponId}\" != \"NOT_FOUND\"",   // điều kiện JEXL → If Controller
      "groovy": "…",                          // JSR223 Assertion (Groovy): đặt AssertionResult.setFailure(true) khi sai nghiệp vụ;
                                              // thông điệp nên bắt đầu bằng "BUSINESS:" để make_report.py tách khỏi lỗi hiệu năng
      "slo_group": "transactional"
    }
  ],
  "scenarios": {
    "load":   { "threads": 30, "rampup": 30, "duration": 180 },
    "stress": { "target": 300, "rampup": 10, "steps": 5, "hold": 1, "unit": "M" },  // Concurrency TG, xem ghi chú bên dưới
    "spike":  { "base": 10, "base_hold": 240, "spike": 190, "spike_delay": 60, "spike_ramp": 5, "spike_hold": 45 }
  },
  "slo": {
    "auth":          { "p95_ms": 100, "error_pct": 0.1 },
    "read":          { "p95_ms": 100, "error_pct": 0.1 },
    "transactional": { "p95_ms": 200, "error_pct": 0.5 }
  }
}
```

## Ghi chú về Concurrency Thread Group (Stress)

`target`, `rampup`, `steps`, `hold` tính theo `unit` (M = phút, S = giây):
- `rampup` là **tổng thời gian tăng** qua `steps` bậc, nên mỗi bậc kéo dài `rampup / steps`.
- `hold` là thời gian **giữ ở mức cao nhất** sau bậc cuối.

Ví dụ `target 300, rampup 10, steps 5, hold 1, unit M`: 60 → 120 → 180 → 240 → 300 VU, mỗi bậc 2 phút, rồi giữ 300 VU thêm 1 phút (bậc cuối thực tế khoảng 3 phút). Tổng khoảng 11 phút.

## Ghi chú về Ultimate Thread Group (Spike)

Hai dòng:
- **baseline:** `base` VU, bắt đầu ở 0 s, ramp `base_ramp` (mặc định 10 s), giữ `base_hold` s.
- **spike:** thêm `spike` VU, bắt đầu ở `spike_delay` s, ramp `spike_ramp` s, giữ `spike_hold` s.

Mọi giá trị đều override được bằng `-J<tên>`.
