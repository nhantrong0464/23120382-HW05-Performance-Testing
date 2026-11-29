#!/usr/bin/env python3
"""
So sanh p95 (va error%) cua k lan chay smoke-perf voi baseline -> phat hien regression (Task 3 / CPT).
Chi dung thu vien chuan.

Tao baseline tu k lan chay (thuong tren nhanh main, nightly):
  python scripts/compare_p95.py --write-baseline cpt-proposal/baseline.json run1.jtl run2.jtl run3.jtl --commit <sha>

So sanh k lan chay cua PR voi baseline:
  python scripts/compare_p95.py --baseline cpt-proposal/baseline.json pr1.jtl pr2.jtl pr3.jtl --md report.md
  -> exit 1 neu co regression, 0 neu dat, 2 neu loi du lieu.

Quy tac (giai thich trong cpt-proposal/CPT_PROPOSAL.md):
  * p95 moi lan chay tinh theo nearest-rank (giong JMeter, analyze_jtl.py), bo --skip-first giay dau (ramp-up).
  * Gia tri "hien tai" cua 1 label = MEDIAN cua p95 qua k lan chay (chong 1 lan chay bi nhieu).
  * Regression p95 khi DONG THOI: cur > base*(1+rel)  VA  cur - base > abs_ms.
    Nguong tuyet doi can thiet vi p95 o muc vai ms: 4 -> 5 ms da la +25%.
  * Regression error khi err% hien tai > err% baseline + err_pp (diem phan tram).
  * Label co < min_samples mau moi lan chay -> bao "khong du mau", khong ket luan.
  * Mac dinh loai cac label LP_* (lockout probe, 401/403 mong doi).
"""
import argparse
import csv
import json
import math
import statistics
import sys
from datetime import datetime, timezone


def p95(values):
    a = sorted(values)
    return a[max(0, math.ceil(0.95 * len(a)) - 1)]


def per_run_stats(path, skip_first, exclude_prefix):
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if exclude_prefix and r["label"].startswith(exclude_prefix):
                continue
            rows.append((int(r["timeStamp"]), int(r["elapsed"]), r["label"], r["success"] == "true"))
    if not rows:
        raise ValueError(f"{path}: khong co mau nao")
    t0 = min(r[0] for r in rows) + skip_first * 1000
    by = {}
    for ts, el, lab, ok in rows:
        if ts < t0:
            continue
        for key in (lab, "TOTAL"):
            d = by.setdefault(key, {"el": [], "err": 0})
            d["el"].append(el)
            d["err"] += 0 if ok else 1
    return {k: {"n": len(v["el"]), "p95": p95(v["el"]), "err_pct": 100.0 * v["err"] / len(v["el"])}
            for k, v in by.items()}


def aggregate(paths, skip_first, exclude_prefix):
    runs = [per_run_stats(p, skip_first, exclude_prefix) for p in paths]
    labels = sorted(set().union(*runs), key=lambda x: (x == "TOTAL", x))
    out = {}
    for lab in labels:
        rs = [r[lab] for r in runs if lab in r]
        out[lab] = {
            "p95_runs": [r["p95"] for r in rs],
            "p95": statistics.median(r["p95"] for r in rs),
            "err_pct": statistics.median(r["err_pct"] for r in rs),
            "n_min": min(r["n"] for r in rs),
        }
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl", nargs="+", help="k file .jtl cua k lan chay")
    ap.add_argument("--baseline", help="baseline.json de so sanh")
    ap.add_argument("--write-baseline", help="ghi baseline moi ra file nay (khong so sanh)")
    ap.add_argument("--commit", default="", help="commit sha gan vao baseline")
    ap.add_argument("--rel", type=float, default=0.20, help="nguong tuong doi (0.20 = +20%%)")
    ap.add_argument("--abs-ms", type=float, default=5.0, help="nguong tuyet doi toi thieu (ms)")
    ap.add_argument("--err-pp", type=float, default=1.0, help="nguong tang error (diem %%)")
    ap.add_argument("--min-samples", type=int, default=200)
    ap.add_argument("--skip-first", type=int, default=10, help="bo N giay dau (ramp-up)")
    ap.add_argument("--exclude-prefix", default="LP_")
    ap.add_argument("--md", help="ghi bang ket qua Markdown (de comment len PR)")
    a = ap.parse_args()

    try:
        cur = aggregate(a.jtl, a.skip_first, a.exclude_prefix)
    except (OSError, ValueError, KeyError) as e:
        print(f"LOI du lieu: {e}", file=sys.stderr)
        return 2

    if a.write_baseline:
        doc = {"created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "commit": a.commit, "runs": len(a.jtl), "skip_first": a.skip_first, "labels": cur}
        with open(a.write_baseline, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2, ensure_ascii=False)
        print(f"Da ghi baseline ({len(a.jtl)} lan chay, {len(cur)} label) -> {a.write_baseline}")
        return 0

    if not a.baseline:
        ap.error("can --baseline hoac --write-baseline")
    with open(a.baseline, encoding="utf-8") as f:
        base = json.load(f)["labels"]

    lines = [f"### Perf regression check ({len(a.jtl)} lan chay, nguong p95: +{a.rel:.0%} va +{a.abs_ms:g} ms; error: +{a.err_pp:g} pp)",
             "", "| Label | p95 baseline (ms) | p95 hien tai (median) | p95 tung lan | Thay doi | Error % | Ket qua |",
             "|---|---|---|---|---|---|---|"]
    regress = 0
    for lab, c in cur.items():
        b = base.get(lab)
        if b is None:
            lines.append(f"| {lab} | – | {c['p95']:g} | {c['p95_runs']} | – | {c['err_pct']:.2f} | label moi, chua co baseline |")
            continue
        delta = c["p95"] - b["p95"]
        rel = delta / b["p95"] if b["p95"] else float("inf") if delta > 0 else 0.0
        if c["n_min"] < a.min_samples:
            verdict = f"khong du mau (n={c['n_min']})"
        else:
            bad_p95 = rel > a.rel and delta > a.abs_ms
            bad_err = c["err_pct"] > b["err_pct"] + a.err_pp
            verdict = "REGRESSION p95" if bad_p95 else ""
            if bad_err:
                verdict = (verdict + " + " if verdict else "") + "REGRESSION error"
            if bad_p95 or bad_err:
                regress += 1
            else:
                verdict = "dat"
        lines.append(f"| {lab} | {b['p95']:g} | {c['p95']:g} | {c['p95_runs']} | {delta:+g} ms ({rel:+.0%}) | {c['err_pct']:.2f} | {verdict} |")
    for lab in base:
        if lab not in cur:
            lines.append(f"| {lab} | {base[lab]['p95']:g} | – | – | – | – | label bi mat trong lan chay moi |")
    lines += ["", f"**{'FAIL' if regress else 'PASS'}**: {regress} label regression."]
    text = "\n".join(lines)
    print(text)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    return 1 if regress else 0


if __name__ == "__main__":
    sys.exit(main())
