#!/usr/bin/env python3
"""
Tinh "ground truth" tu file .jtl THO cua JMeter (chi dung thu vien chuan, khong can pandas).
Dung cho: hieu chuan (P1.4 §3), tim diem gay Stress, endurance threshold, va doi chieu so lieu AI (Task 2).

  python scripts/analyze_jtl.py results/load/23120382_Load_20261127.jtl
  python scripts/analyze_jtl.py X.jtl --skip-first 60 --md analysis/ground_truth_load.md
  python scripts/analyze_jtl.py X.jtl --buckets 120          # chuoi thoi gian theo cua so 120 s (bac Stress)
  python scripts/analyze_jtl.py X.jtl --window 120 190       # chi xet giay 120..190 (cua so spike)
  python scripts/analyze_jtl.py X.jtl --include-probe        # tinh ca label LP_* (mac dinh loai)

Quy uoc (ghi ro de doi chieu voi JMeter / AI):
  * Thoi gian = cot `elapsed` (ms) = toan bo request, KHONG phai `Latency` (time-to-first-byte).
  * Phan vi "nearest-rank" = cach JMeter Aggregate Report/Summary tinh: phan tu thu ceil(p*n) cua mang da sap xep.
    Kem them "linear" (noi suy, giong numpy mac dinh / Excel PERCENTILE.INC) de thay chenh lech.
  * Throughput = so mau / (max(timeStamp+elapsed) - min(timeStamp)) tinh bang GIAY -> req/s.
  * Error% = ty le success=false. Cac label LP_* (lockout probe, 401/403 MONG DOI) bi loai theo mac dinh.
  * --skip-first N: bo N giay dau (ramp-up) tinh tu mau dau tien.
"""
import argparse
import csv
import gzip
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path


def pct_nearest(sorted_vals, p):
    if not sorted_vals:
        return float("nan")
    k = max(1, math.ceil(p / 100 * len(sorted_vals)))
    return sorted_vals[k - 1]


def pct_linear(sorted_vals, p):
    if not sorted_vals:
        return float("nan")
    pos = (len(sorted_vals) - 1) * p / 100
    lo, hi = math.floor(pos), math.ceil(pos)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def load(paths, include_probe):
    rows = []
    for p in paths:
        # ho tro .jtl.gz (cac file .jtl lon duoc nen gzip khi dua len GitHub)
        opener = gzip.open if str(p).endswith(".gz") else open
        with opener(p, "rt", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                if not include_probe and r["label"].startswith("LP_"):
                    continue
                rows.append({
                    "ts": int(r["timeStamp"]), "el": int(r["elapsed"]), "label": r["label"],
                    "code": r["responseCode"], "ok": r["success"] == "true",
                    "lat": int(r.get("Latency") or 0), "conn": int(r.get("Connect") or 0),
                    "bytes": int(r.get("bytes") or 0), "threads": int(r.get("allThreads") or 0),
                    "msg": r.get("failureMessage", ""),
                })
    return rows


def stats(rows):
    el = sorted(r["el"] for r in rows)
    n = len(el)
    if n == 0:
        return None
    start = min(r["ts"] for r in rows)
    end = max(r["ts"] + r["el"] for r in rows)
    span = max((end - start) / 1000, 1e-9)
    err = sum(not r["ok"] for r in rows)
    return {
        "n": n, "err": err, "err_pct": 100 * err / n,
        "avg": sum(el) / n, "min": el[0], "max": el[-1],
        "med": pct_nearest(el, 50), "p90": pct_nearest(el, 90), "p95": pct_nearest(el, 95), "p99": pct_nearest(el, 99),
        "p95_lin": pct_linear(el, 95),
        "lat": sum(r["lat"] for r in rows) / n, "conn": sum(r["conn"] for r in rows) / n,
        "kb": sum(r["bytes"] for r in rows) / n / 1024,
        "tps": n / span, "span": span, "vu_max": max(r["threads"] for r in rows),
    }


def fmt_table(header, lines):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in lines]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jtl", nargs="+")
    ap.add_argument("--skip-first", type=float, default=0, help="bo N giay dau (ramp-up)")
    ap.add_argument("--window", type=float, nargs=2, metavar=("FROM", "TO"), help="chi xet [FROM, TO) giay")
    ap.add_argument("--buckets", type=float, default=0, help="chuoi thoi gian theo cua so N giay")
    ap.add_argument("--include-probe", action="store_true")
    ap.add_argument("--md", help="ghi ket qua ra file Markdown")
    a = ap.parse_args()

    rows = load(a.jtl, a.include_probe)
    if not rows:
        sys.exit("Khong co mau nao")
    t0 = min(r["ts"] for r in rows)
    lo = a.skip_first
    hi = math.inf
    if a.window:
        lo, hi = a.window
    sel = [r for r in rows if lo <= (r["ts"] - t0) / 1000 < hi]

    out = []
    out.append(f"# Ground truth tu .jtl tho\n")
    out.append(f"- File: {', '.join(Path(p).name for p in a.jtl)}")
    out.append(f"- Tong mau trong file: {len(rows)} | Mau duoc xet: {len(sel)} "
               f"(cua so [{lo:g}s, {'het' if hi == math.inf else f'{hi:g}s'}) tinh tu mau dau tien"
               f"{'; da LOAI label LP_*' if not a.include_probe else ''})")
    out.append("- Don vi: ms (cot `elapsed`), throughput = req/s; phan vi = nearest-rank (nhu JMeter)\n")

    by = defaultdict(list)
    for r in sel:
        by[r["label"]].append(r)
    lines = []
    for label in sorted(by) + ["TOTAL"]:
        s = stats(sel if label == "TOTAL" else by[label])
        lines.append([f"**{label}**" if label == "TOTAL" else label, s["n"], s["err"], f"{s['err_pct']:.2f}%",
                      f"{s['avg']:.1f}", s["min"], s["med"], s["p90"], s["p95"], f"{s['p95_lin']:.1f}", s["p99"],
                      s["max"], f"{s['lat']:.1f}", f"{s['conn']:.2f}", f"{s['tps']:.2f}", f"{s['kb']:.2f}"])
    out.append("## Theo label\n")
    out.append(fmt_table(["Label", "N", "Err", "Err%", "Avg", "Min", "Med", "p90", "p95", "p95 (linear)", "p99",
                          "Max", "Latency avg", "Connect avg", "req/s", "KB/resp"], lines))

    codes = Counter((r["label"], r["code"]) for r in sel if not r["ok"])
    if codes:
        out.append("\n## Mau loi (label, responseCode)\n")
        out.append(fmt_table(["Label", "Code", "So mau"], [[l, c, n] for (l, c), n in codes.most_common(20)]))
        msgs = Counter(r["msg"][:120] for r in sel if not r["ok"])
        out.append("\nfailureMessage pho bien:\n")
        out += [f"- ({n}) `{m}`" for m, n in msgs.most_common(5)]

    if a.buckets:
        bk = defaultdict(list)
        for r in sel:
            bk[int(((r["ts"] - t0) / 1000) // a.buckets)].append(r)
        blines = []
        for k in sorted(bk):
            s = stats(bk[k])
            co = stats([r for r in bk[k] if r["label"] in ("06_Checkout", "05_Buy_Now")])
            blines.append([f"{k * a.buckets:g}-{(k + 1) * a.buckets:g}", s["vu_max"], s["n"], f"{s['n'] / a.buckets:.1f}",
                           f"{s['err_pct']:.2f}%", f"{s['avg']:.1f}", s["p95"], s["p99"], s["max"],
                           co["p95"] if co else "-"])
        out.append(f"\n## Chuoi thoi gian (cua so {a.buckets:g} s)\n")
        out.append(fmt_table(["Giay", "allThreads max (ca probe)", "N", "req/s", "Err%", "Avg", "p95", "p99", "Max", "p95 Checkout"], blines))

    text = "\n".join(out) + "\n"
    print(text)
    if a.md:
        Path(a.md).parent.mkdir(parents=True, exist_ok=True)
        Path(a.md).write_text(text, encoding="utf-8")
        print(f"-> da ghi {a.md}")


if __name__ == "__main__":
    main()
