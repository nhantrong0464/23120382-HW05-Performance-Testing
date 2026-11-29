# AI Audit Log (perf-test-skill)

I use AI tools for the following tasks:

## 0. Tao skill perf-test-skill

- **Tool:** Claude Code (VS Code), Claude Sonnet 5.5
- **Thoi gian:** 2026-11-29 16:35:42

**Prompt:**

```
làm tiếp Agent Skill
```

**Output:** AI viet SKILL.md (frontmatter, 5 buoc, 3 checkpoint nguoi duyet), templates/workflow.schema.md va 6 script: gen_jmx.py, seed_users.py, run_jmeter.py, analyze_jtl.py (copy tu HW05), make_report.py, audit_log.py. Chon nhom endpoint Coupon de demo vi khac workflow chinh (Load/Stress/Spike HW05 dung nhom gio hang/checkout).

**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …

## 1. Doc spec + code nhom Coupon, viet workflow.json + coupon_cases.csv

- **Tool:** Claude Code (VS Code), Claude Sonnet 5.5
- **Thoi gian:** 2026-11-29 16:35:42

**Prompt:**

```
(cung prompt) - AI tu thuc hien buoc 1 cua skill
```

**Output:** Doc api_specification.md muc 5 va server.js:351-490. Phat hien: GET /api/coupons khong kiem tra role admin; apply-coupon khong can auth, discount percent tinh sai (total*(1-discount_value) voi discount_value=10), dieu kien > thay vi >=; coupon-usage khong kiem tra gioi han. Viet workflow.json (4 buoc, think-time, SLO de xuat auth/read 100 ms, transactional 200 ms) va 8 case CSV voi expect theo SPEC. README.md demo-coupon.

**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …

## 2-3. Seed, sinh 3 .jmx, smoke 3 VU x 25 s

- **Tool:** Claude Code (VS Code), Claude Sonnet 5.5
- **Thoi gian:** 2026-11-29 16:35:42

**Prompt:**

```
(cung prompt)
```

**Output:** seed 320 user cpn_u*; gen_jmx.py -> 23120382_{Load,Stress,Spike}_20261129.jmx; smoke: 41 mau, 3 loi deu la BUG SUT that (percent_ok: discount=-4.500.000, final=5.000.000 cho total 500.000; boundary_eq_min: 400 thay vi 200). Ma 400/404 mong doi duoc tinh success. Sua run_jmeter.py loi UnicodeEncodeError khi in duong dan tieng Viet (console cp1252).

**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …

## 4. Chay 3 kich ban

- **Tool:** Claude Code (VS Code), Claude Sonnet 5.5
- **Thoi gian:** 2026-11-29 16:50:30

**Prompt:**

```
(cung prompt)
```

**Output:** run_all.ps1: Load 3.004 mau 18,3 req/s; Stress 87.201 mau, 360,5 req/s o 300 VU, p95 tang 6->25 ms khi giu 300 VU; Spike 14.214 mau, dinh 200 VU p95 6 ms. 0 loi ha tang. DB coupon_usage = so Record_Usage thanh cong (Spike: 2.482 = 2.482).

**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …

## 5. Bao cao

- **Tool:** Claude Code (VS Code), Claude Sonnet 5.5
- **Thoi gian:** 2026-11-29 16:50:30

**Prompt:**

```
(cung prompt)
```

**Output:** make_report.py -> REPORT_DATA.md. Lan dau bang SLO tinh nham loi boundary (sai ma so voi spec) la loi hieu nang -> AI sua make_report.py tach loi ha tang (5xx/timeout) vs loi chuc nang. REPORT.md: SLO dat ca 3 kich ban; 4 bug C1-C4 (C1 ma phan tram khien khach tra gap 10 lan).

**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …
