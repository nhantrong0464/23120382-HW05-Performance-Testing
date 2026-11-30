#!/usr/bin/env python3
"""
Sinh 3 test plan cua WORKFLOW V2 (Account & Orders) tu test-plans/workflow_v2.json:
  - dung gen_jmx.py cua perf-test-skill (cung workflow cho Load/Stress/Spike, khac Thread Group + listener)
  - gan them Thread Group LP_Lockout_Probe (lay tu scripts/derive_jmx.py) vao plan Stress

  python scripts/build_plans_v2.py --mssv 23120382 --date 20261130
"""
import argparse
import importlib.util
import sys
import xml.dom.minidom as md
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--mssv", required=True)
    ap.add_argument("--date", required=True)
    a = ap.parse_args()
    gen = load("gen_jmx", ROOT / "agent-skill/perf-test-skill/scripts/gen_jmx.py")
    der = load("derive_jmx", ROOT / "scripts/derive_jmx.py")
    import json
    wf = json.loads((ROOT / "test-plans/workflow_v2.json").read_text(encoding="utf-8"))
    tail = "</hashTree>\n</hashTree>\n</jmeterTestPlan>\n"
    for sc in ("Load", "Stress", "Spike"):
        name = f"{a.mssv}_{sc}_{a.date}"
        xml = gen.build(wf, sc, name)
        if sc == "Stress":
            if not xml.endswith(tail):
                sys.exit("Cau truc cuoi plan khac du kien, khong gan duoc probe")
            xml = xml[: -len(tail)] + der.PROBE_TG + "\n" + tail
        md.parseString(xml.encode("utf-8"))
        out = ROOT / "test-plans" / f"{name}.jmx"
        out.write_text(xml, encoding="utf-8")
        print(f"-> {out.relative_to(ROOT)} (XML hop le{', co LP_Lockout_Probe' if sc == 'Stress' else ''})")


if __name__ == "__main__":
    main()
