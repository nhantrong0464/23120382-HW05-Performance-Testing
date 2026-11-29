# Phiên AI: Cài JMeter cố định + script phân tích .jtl (chuẩn bị hiệu chuẩn & Task 2)

- **Tool:** Claude Code (VS Code extension), model Claude Opus 5.5
- **Thời gian:** 2026-11-27 ~19:00–19:05 (giờ máy)

## Prompt (nguyên văn)

```
đồng ý, copy JMeter sang D:\tools và tiếp tục
```

## Output của AI

1. Copy JMeter 5.6.3 + jpgc-casutg 2.10 → `D:\tools\apache-jmeter-5.6.3`; đặt biến môi trường User `JMETER_HOME`.
2. `scripts/run_scenario.ps1`: đặt `HEAP=-Xms1g -Xmx2g` nếu chưa có (jmeter.bat mặc định chỉ 1g).
3. `scripts/analyze_jtl.py` (chỉ dùng thư viện chuẩn): thống kê theo label, phân vị nearest-rank (như JMeter) **và** linear, throughput, lỗi theo mã, chuỗi thời gian theo cửa sổ; mặc định loại label `LP_*`.
4. Thử trên smoke Stress: khớp với số liệu summariser của JMeter (948 mẫu, 0 lỗi).
5. Đo RAM trống: 2,6 GB < 5 GB yêu cầu → chưa hiệu chuẩn, chờ sinh viên đóng ứng dụng.

## Human review (tự điền)

- Đúng:
- Sai / thiếu:
- Đã sửa:
- Vì sao AI sai (prompt / giới hạn model / đặc thù endpoint):
