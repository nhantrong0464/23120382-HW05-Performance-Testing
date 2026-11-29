#!/usr/bin/env python3
"""
Markdown -> PDF (cho bao cao nop bai): python-markdown -> HTML (CSS A4) -> Chrome/Edge headless --print-to-pdf.
Mermaid giu nguyen dang khoi code (xem ban MD tren GitHub de thay so do).

  python scripts/md2pdf.py report/23120382_HW05_Report.md ai-audit/AI_AUDIT_REPORT.md
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

CSS = """
@page { size: A4; margin: 16mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
h1 { font-size: 18pt; border-bottom: 2px solid #333; padding-bottom: 4px; }
h2 { font-size: 14pt; margin-top: 18px; border-bottom: 1px solid #aaa; }
h3 { font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9pt; page-break-inside: auto; }
th, td { border: 1px solid #999; padding: 3px 5px; vertical-align: top; }
th { background: #eee; }
tr { page-break-inside: avoid; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #f3f3f3; padding: 0 2px; }
pre { background: #f6f6f6; border: 1px solid #ddd; padding: 6px; white-space: pre-wrap; font-size: 8.5pt; }
blockquote { border-left: 3px solid #999; margin: 6px 0; padding: 2px 10px; color: #444; background: #fafafa; }
"""

BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "google-chrome", "chromium", "msedge"]


def browser():
    for b in BROWSERS:
        if os.path.isfile(b) or shutil.which(b):
            return b
    sys.exit("Khong tim thay Chrome/Edge")


LIST_RE = re.compile(r"^\s*([-*+]|\d+\.)\s")


def fix_lists(text: str) -> str:
    """python-markdown can 1 dong trong truoc danh sach (GitHub thi khong) -> chen them khi can."""
    out, prev, in_code = [], "", False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if (not in_code and LIST_RE.match(line) and prev.strip() and not LIST_RE.match(prev)
                and not prev.lstrip().startswith("|")):
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def convert(md_path: Path):
    html_body = markdown.markdown(fix_lists(md_path.read_text(encoding="utf-8")), extensions=["tables", "fenced_code", "sane_lists"])
    html = f'<!doctype html><html><head><meta charset="utf-8"><title>{md_path.stem}</title><style>{CSS}</style></head><body>{html_body}</body></html>'
    with tempfile.TemporaryDirectory() as td:  # duong dan ASCII cho Chrome
        h, p = Path(td) / "doc.html", Path(td) / "doc.pdf"
        h.write_text(html, encoding="utf-8")
        subprocess.run([browser(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={p}", h.as_uri()], check=True, capture_output=True, timeout=120)
        out = md_path.with_suffix(".pdf")
        shutil.copyfile(p, out)
    print(f"-> {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for a in sys.argv[1:]:
        convert(Path(a))
