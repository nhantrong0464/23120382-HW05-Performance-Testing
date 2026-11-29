#!/usr/bin/env python3
"""
Chay 1 test plan JMeter o che do non-GUI + tao HTML report, an toan voi duong dan co dau (tieng Viet).

  python run_jmeter.py --jmeter-home D:/tools/apache-jmeter-5.6.3 --plan <dir>/23120382_Load_20261129.jmx \
      --results <dir>/results [--tag smoke] [-- -Jthreads=2 -Jduration=20]

- cwd = thu muc chua .jmx; moi duong dan truyen cho JMeter deu TUONG DOI + ASCII
  (jmeter.bat tren Windows hong khi duong dan tuyet doi co ky tu Unicode).
- Ghi: results/<Scenario>/<plan>[_tag].jtl, html-report[_tag]/, jmeter[_tag].log. File cu bi doi ten *_bak_<time>.
- Luon dat jmeter.reportgenerator.statistic_window=-1: percentile trong HTML report tinh tren TOAN BO mau
  (mac dinh JMeter chi lay 20.000 mau cuoi -> sai voi bai dai, da phat hien o HW05 Task 2).
- In tom tat cuoi cung (summariser) va tra ve exit code cua JMeter.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

CSV_PROPS = [
    "jmeter.save.saveservice.output_format=csv", "jmeter.save.saveservice.print_field_names=true",
    "jmeter.save.saveservice.assertion_results_failure_message=true", "jmeter.save.saveservice.thread_counts=true",
    "jmeter.save.saveservice.latency=true", "jmeter.save.saveservice.connect_time=true", "jmeter.save.saveservice.bytes=true",
    "jmeter.save.saveservice.sent_bytes=true", "jmeter.save.saveservice.url=true", "jmeter.save.saveservice.idle_time=true",
    "jmeter.reportgenerator.statistic_window=-1", "jmeter.reportgenerator.overall_granularity=5000",
    "summariser.interval=30",
]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows cp1252 + duong dan tieng Viet
    argv = sys.argv[1:]
    extra = []
    if "--" in argv:
        i = argv.index("--")
        argv, extra = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jmeter-home", default=os.environ.get("JMETER_HOME"))
    ap.add_argument("--plan", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--tag", default="")
    ap.add_argument("--no-report", action="store_true")
    a = ap.parse_args(argv)
    if not a.jmeter_home:
        ap.error("can --jmeter-home hoac bien moi truong JMETER_HOME")
    if any(ord(ch) > 127 for ch in a.jmeter_home):
        ap.error("JMeter phai cai o duong dan ASCII (vd D:/tools/apache-jmeter-5.6.3)")

    plan = Path(a.plan).resolve()
    scenario = plan.stem.split("_")[1] if plan.stem.count("_") >= 2 else "Run"
    out = Path(a.results).resolve() / scenario
    out.mkdir(parents=True, exist_ok=True)
    sfx = f"_{a.tag}" if a.tag else ""
    jtl, html, log = out / f"{plan.stem}{sfx}.jtl", out / f"html-report{sfx}", out / f"jmeter{sfx}.log"
    stamp = time.strftime("%Y%m%d_%H%M%S")
    for p in (jtl, html, log):
        if p.exists():
            p.rename(p.with_name(f"{p.stem}_bak_{stamp}{p.suffix}"))

    props = plan.parent / "skill_run.properties"
    props.write_text("\n".join(CSV_PROPS) + "\nsample_variables=" + os.environ.get("SKILL_SAMPLE_VARS", "") + "\n", encoding="ascii")
    rel = lambda p: os.path.relpath(p, plan.parent)
    exe = Path(a.jmeter_home) / "bin" / ("jmeter.bat" if os.name == "nt" else "jmeter")
    cmd = [str(exe), "-n", "-t", plan.name, "-q", props.name, "-l", rel(jtl), "-j", rel(log)]
    if not a.no_report:
        cmd += ["-e", "-o", rel(html)]
    cmd += extra
    env = dict(os.environ)
    env.setdefault("HEAP", "-Xms512m -Xmx1536m")
    print("[cwd " + plan.parent.name + "] " + " ".join(cmd[1:]), flush=True)
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=plan.parent, env=env, capture_output=True, text=True, errors="replace")
    summary = [l for l in proc.stdout.splitlines() if l.startswith("summary =")]
    print(summary[-1] if summary else proc.stdout[-2000:])
    if proc.returncode:
        print(proc.stderr[-2000:], file=sys.stderr)
    print(f"Xong sau {time.time() - t0:.0f} s, exit {proc.returncode}\n  JTL : {jtl}\n  HTML: {html if not a.no_report else '(khong tao)'}\n  LOG : {log}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
