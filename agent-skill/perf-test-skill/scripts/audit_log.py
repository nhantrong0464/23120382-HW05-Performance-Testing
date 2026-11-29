#!/usr/bin/env python3
"""
Ghi 1 muc AI audit (tool, thoi gian, prompt, output) vao file Markdown - goi sau MOI buoc skill co dung AI.

  python audit_log.py --log <demo>/AI_AUDIT_LOG.md --tool "Claude Code (Sonnet 5.5)" --step "2. Sinh .jmx" \
      --prompt "nguyen van prompt" --output "tom tat output + file da sinh"

Moi muc co san muc "Human review (tu dien)" - skill KHONG tu dien muc nay.
"""
import sys
import argparse
from datetime import datetime
from pathlib import Path


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows cp1252 + duong dan tieng Viet
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--tool", required=True)
    ap.add_argument("--step", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    p = Path(a.log)
    if not p.exists():
        p.write_text("# AI Audit Log (perf-test-skill)\n\nI use AI tools for the following tasks:\n", encoding="utf-8")
    entry = (f"\n## {a.step}\n\n- **Tool:** {a.tool}\n- **Thoi gian:** {datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
             f"**Prompt:**\n\n```\n{a.prompt}\n```\n\n**Output:** {a.output}\n\n"
             "**Human review (tu dien):** Dung: … · Sai/thieu: … · Da sua: …\n")
    with p.open("a", encoding="utf-8") as f:
        f.write(entry)
    print(f"-> them muc '{a.step}' vao {p}")


if __name__ == "__main__":
    main()
