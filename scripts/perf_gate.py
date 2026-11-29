#!/usr/bin/env python3
"""
Bo quyet dinh CPT: voi 1 su kien CI (PR / push / nightly), co chay perf test khong, muc nao?
Output: skip | smoke | full  (in ra stdout; neu co $GITHUB_OUTPUT thi ghi them level=... va reason=...).

  git diff --name-only origin/main...HEAD > changed.txt
  python scripts/perf_gate.py --event pull_request --changed changed.txt --labels "perf-full" --message "$(git log -1 --pretty=%B)"

Quy tac (thu tu uu tien, dung o quy tac dau tien khop) - giai thich trong cpt-proposal/CPT_PROPOSAL.md §3:
  1. event = schedule / workflow_dispatch          -> full
  2. label "perf-full" tren PR                    -> full
  3. commit message co "[skip perf]" (khong ap dung cho push len main) -> skip
  4. co file thay doi khop HOT_PATHS               -> smoke
  5. co file thay doi khop BACKEND_PATHS (tru docs) -> smoke
  6. con lai (frontend-*, docs, *.md, anh...)      -> skip
"""
import argparse
import fnmatch
import os
import sys

# Thay doi o day gan nhu chac chan anh huong hieu nang (truy van, schema, middleware, dependency)
HOT_PATHS = ["backend/server.js", "backend/database.js", "backend/package.json", "backend/package-lock.json"]
# Moi thu khac trong backend + chinh bo test perf (plan/data/script thay doi -> baseline co the khong con so sanh duoc)
BACKEND_PATHS = ["backend/*", "perf/*"]
IGNORE = ["*.md", "*.txt", "docs/*", "*.png", "*.jpg", "*.svg"]


def match(path, patterns):
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def decide(event, changed, labels, message, ref):
    if event in ("schedule", "workflow_dispatch"):
        return "full", f"su kien {event}"
    if "perf-full" in labels:
        return "full", "PR co label perf-full"
    if "[skip perf]" in message.lower() and ref != "refs/heads/main":
        return "skip", "commit message co [skip perf]"
    relevant = [f for f in changed if not match(f, IGNORE)]
    hot = [f for f in relevant if match(f, HOT_PATHS)]
    if hot:
        return "smoke", "thay doi file nong: " + ", ".join(hot[:5])
    be = [f for f in relevant if match(f, BACKEND_PATHS)]
    if be:
        note = " (bo test perf thay doi -> can xem lai baseline)" if any(f.startswith("perf/") for f in be) else ""
        return "smoke", "thay doi backend/perf: " + ", ".join(be[:5]) + note
    if not changed:
        return "smoke", "khong xac dinh duoc file thay doi -> chay cho an toan"
    return "skip", f"chi thay doi file khong anh huong hieu nang ({len(changed)} file, vd {changed[0]})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--event", default=os.environ.get("GITHUB_EVENT_NAME", "pull_request"))
    ap.add_argument("--changed", help="file chua danh sach path thay doi, moi dong 1 path")
    ap.add_argument("--labels", default="", help="cac label cua PR, phan cach dau phay")
    ap.add_argument("--message", default="", help="commit message gan nhat")
    ap.add_argument("--ref", default=os.environ.get("GITHUB_REF", ""))
    a = ap.parse_args()
    changed = []
    if a.changed:
        with open(a.changed, encoding="utf-8") as f:
            changed = [l.strip().replace("\\", "/") for l in f if l.strip()]
    labels = [x.strip() for x in a.labels.split(",") if x.strip()]
    level, reason = decide(a.event, changed, labels, a.message, a.ref)
    print(f"{level}\t{reason}")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"level={level}\nreason={reason}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
