#!/usr/bin/env python3
"""
Sinh bao cao Markdown tu cac file .jtl tho + workflow.json: bang tong hop, theo label, chuoi thoi gian,
phan loai loi (ha tang / sai ma / vi pham nghiep vu), va bang doi chieu nguong SLO theo nhom endpoint.

  python make_report.py --workflow workflow.json --jtl results/Load/x.jtl [--jtl results/Stress/y.jtl ...] \
      --skip-first 30 --bucket 60 --out report.md

Quy uoc (giong analyze_jtl.py): thoi gian = cot elapsed; percentile nearest-rank (nhu JMeter);
throughput = so mau / (max(timeStamp+elapsed) - min(timeStamp)); error = success=false.
Moi so lieu duoc tinh tu .jtl THO, KHONG dung statistics.json cua HTML report.
"""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path


def pct(sorted_vals, p):
    return sorted_vals[max(0, math.ceil(p * len(sorted_vals)) - 1)] if sorted_vals else 0


def summarize(rows):
    el = sorted(int(r["elapsed"]) for r in rows)
    n = len(el)
    t0 = min(int(r["timeStamp"]) for r in rows)
    t1 = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    err = sum(1 for r in rows if r["success"] != "true")
    return {"n": n, "err": err, "err_pct": 100 * err / n, "avg": sum(el) / n, "p50": pct(el, .5), "p90": pct(el, .9),
            "p95": pct(el, .95), "p99": pct(el, .99), "max": el[-1], "rps": n / max((t1 - t0) / 1000, 1e-9),
            "kb": sum(int(r["bytes"]) for r in rows) / n / 1024}


def classify(r):
    msg = r.get("failureMessage", "") or ""
    code = r.get("responseCode", "")
    if not code.isdigit():
        return f"ha tang: {code or 'khong co ma'} {r.get('responseMessage', '')[:60]}"
    if code.startswith("5"):
        return f"ha tang: HTTP {code}"
    if "Business" in msg or "BUSINESS" in msg:
        return "vi pham nghiep vu (assertion Groovy)"
    if "Ma phan hoi khac" in msg:
        return f"sai ma phan hoi: nhan {code}"
    return f"assertion khac: {msg[:80]}"


def section(path, wf, skip_first, bucket):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return f"## {Path(path).name}\n\n(khong co mau)\n", {}
    t0 = min(int(r["timeStamp"]) for r in rows)
    steady = [r for r in rows if int(r["timeStamp"]) >= t0 + skip_first * 1000] or rows
    by = defaultdict(list)
    for r in steady:
        by[r["label"]].append(r)
    order = [s["label"] for s in wf["steps"] if s["label"] in by] + sorted(set(by) - {s["label"] for s in wf["steps"]})
    out = [f"## {Path(path).stem}", "",
           f"Tong so mau: {len(rows)} (bo {skip_first} s dau -> xet {len(steady)}). VU toi da: {max(int(r.get('allThreads', 0) or 0) for r in rows)}.", "",
           "| Label | N | Err % | Avg | p50 | p90 | p95 | p99 | Max | req/s | KB/resp |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    stats = {}
    for lab in order + ["TOTAL"]:
        rs = steady if lab == "TOTAL" else by[lab]
        s = summarize(rs)
        # tach loi: ha tang (5xx/timeout/khong phan hoi) = loi hieu nang; con lai = loi chuc nang (sai ma so voi spec, vi pham nghiep vu)
        s["err_infra"] = sum(1 for r in rs if r["success"] != "true" and classify(r).startswith("ha tang"))
        s["err_func"] = s["err"] - s["err_infra"]
        stats[lab] = s
        b = "**" if lab == "TOTAL" else ""
        out.append(f"| {b}{lab}{b} | {s['n']} | {s['err_pct']:.2f} | {s['avg']:.1f} | {s['p50']} | {s['p90']} | {s['p95']} | {s['p99']} | {s['max']} | {s['rps']:.1f} | {s['kb']:.2f} |")
    # chuoi thoi gian
    buckets = defaultdict(list)
    for r in rows:
        buckets[(int(r["timeStamp"]) - t0) // 1000 // bucket].append(r)
    out += ["", f"Chuoi thoi gian (cua so {bucket} s, toan bai):", "",
            "| Giay | VU max | N | req/s | Err % | Avg | p95 | p99 |", "|---|---|---|---|---|---|---|---|"]
    for k in sorted(buckets):
        bs = buckets[k]
        el = sorted(int(r["elapsed"]) for r in bs)
        e = sum(1 for r in bs if r["success"] != "true")
        out.append(f"| {k * bucket}-{(k + 1) * bucket} | {max(int(r.get('allThreads', 0) or 0) for r in bs)} | {len(bs)} | {len(bs) / bucket:.1f} | "
                   f"{100 * e / len(bs):.2f} | {sum(el) / len(el):.1f} | {pct(el, .95)} | {pct(el, .99)} |")
    # phan loai loi
    fails = [r for r in rows if r["success"] != "true"]
    out += ["", f"Phan loai loi (toan bai): {len(fails)} mau loi.", ""]
    if fails:
        has_case = "case" in rows[0]
        cnt = Counter((r["label"], classify(r), r.get("case", "") if has_case else "") for r in fails)
        out += ["| Label | Loai | Case (CSV) | So mau |", "|---|---|---|---|"]
        out += [f"| {l} | {c} | {cs} | {n} |" for (l, c, cs), n in cnt.most_common(20)]
        samples = {}
        for r in fails:
            samples.setdefault(classify(r), r.get("failureMessage", "")[:160])
        out += ["", "Vi du thong diep loi:", ""] + [f"- *{k}*: `{v}`" for k, v in samples.items()]
    return "\n".join(out) + "\n", stats


def slo_table(wf, all_stats):
    slo = wf.get("slo", {})
    if not slo:
        return ""
    out = ["## Doi chieu nguong SLO (de xuat trong workflow.json, NGUOI phai duyet lai)", "",
           "Err ha tang = 5xx / timeout / khong phan hoi (loi hieu nang, so voi nguong). "
           "Loi chuc nang = sai ma so voi spec hoac vi pham nghiep vu: BUG cua SUT, bao cao rieng, KHONG dung de danh gia SLO hieu nang.", "",
           "| Kich ban | Nhom | Label | p95 (ms) | Nguong p95 | Err ha tang % | Nguong err | Loi chuc nang % | Ket qua hieu nang |",
           "|---|---|---|---|---|---|---|---|---|"]
    for sc, stats in all_stats.items():
        for st in wf["steps"]:
            g = st.get("slo_group")
            if not g or g not in slo or st["label"] not in stats:
                continue
            s = stats[st["label"]]
            infra = 100 * s["err_infra"] / s["n"]
            func = 100 * s["err_func"] / s["n"]
            ok = s["p95"] <= slo[g]["p95_ms"] and infra <= slo[g]["error_pct"]
            out.append(f"| {sc} | {g} | {st['label']} | {s['p95']} | {slo[g]['p95_ms']} | {infra:.2f} | {slo[g]['error_pct']} | {func:.2f} | {'DAT' if ok else 'KHONG DAT'} |")
    return "\n".join(out) + "\n"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows cp1252 + duong dan tieng Viet
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--jtl", action="append", required=True)
    ap.add_argument("--skip-first", type=int, default=30)
    ap.add_argument("--bucket", type=int, default=60)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wf = json.loads(Path(a.workflow).read_text(encoding="utf-8"))
    parts = [f"# Bao cao hieu nang nhom endpoint: {wf['group']}", "",
             f"> Sinh tu dong boi perf-test-skill/make_report.py tu .jtl tho. {wf.get('description', '')}",
             "> Moi so lieu la DO DAC; phan nhan dinh/ket luan phai do nguoi viet va duyet.", ""]
    all_stats = {}
    for p in a.jtl:
        text, stats = section(p, wf, a.skip_first, a.bucket)
        parts.append(text)
        all_stats[Path(p).stem] = stats
    parts.append(slo_table(wf, all_stats))
    Path(a.out).write_text("\n".join(parts), encoding="utf-8")
    print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
