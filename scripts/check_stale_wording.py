#!/usr/bin/env python3
"""Flag time-dependent or promotional wording in site content (standard library only).

Scans _news/, _pages/, _publications/ and _bibliography/ for:
  * future-tense event wording ("I will present", "upcoming", ...), marked STALE
    when the file mentions a date that has already passed;
  * hype words that the style policy in AGENTS.md forbids.

Usage: python3 scripts/check_stale_wording.py [--today YYYY-MM-DD] [--report out.md]
Exit code 1 if anything is flagged.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIRS = ["_news", "_pages", "_publications", "_bibliography"]
FUTURE = re.compile(
    r"\b(I|we) will (present|attend|give|speak|participate|talk|organi[sz]e|visit|join|teach)\b"
    r"|\b(I am|we are|I'm) (presenting|attending|giving|speaking|visiting)\b"
    r"|\bwill be (presented|held|presenting|attending|giving)\b"
    r"|\bupcoming\b|\bforthcoming\b|\bnext (week|month)\b|\bsoon\b|\bstay tuned\b",
    re.I,
)
HYPE = re.compile(
    r"\b(excited|thrilled|delighted|honou?red|proud) to\b|\bgroundbreaking\b|\brevolutionary\b"
    r"|\bgame[- ]chang\w*|\bcutting[- ]edge\b|\bworld[- ]class\b",
    re.I,
)
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RE = re.compile(rf"\b({MONTHS})\s+(\d{{1,2}})(?:\s*[–-]\s*(\d{{1,2}}))?,\s*(\d{{4}})\b")


def last_mentioned_date(text: str) -> dt.date | None:
    dates = []
    for month, d1, d2, year in DATE_RE.findall(text):
        m = MONTHS.split("|").index(month) + 1
        try:
            dates.append(dt.date(int(year), m, int(d2 or d1)))
        except ValueError:
            pass
    return max(dates) if dates else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today", default=dt.date.today().isoformat())
    ap.add_argument("--report")
    args = ap.parse_args()
    today = dt.date.fromisoformat(args.today)

    findings = []
    for d in DIRS:
        for path in sorted((ROOT / d).glob("*")):
            if path.suffix not in (".md", ".bib", ".liquid", ".html"):
                continue
            text = path.read_text(encoding="utf-8")
            event_date = last_mentioned_date(text)
            for lineno, line in enumerate(text.splitlines(), 1):
                if path.suffix == ".bib" and line.lstrip().startswith("abstract="):
                    continue  # abstracts are quoted from the paper
                for m in FUTURE.finditer(line):
                    tag = "STALE" if event_date and event_date < today else "TIME-DEPENDENT"
                    findings.append(f"{tag}: {path.relative_to(ROOT)}:{lineno}: \"{m.group(0)}\"")
                for m in HYPE.finditer(line):
                    findings.append(f"STYLE: {path.relative_to(ROOT)}:{lineno}: \"{m.group(0)}\"")

    out = ["## Wording check", ""]
    if findings:
        out += ["Rewrite in timeless, factual form (see AGENTS.md, News rules):", ""] + [f"- {f}" for f in findings]
    else:
        out.append("No stale future tense or promotional wording found.")
    text = "\n".join(out) + "\n"
    print(text)
    if args.report:
        with open(args.report, "a", encoding="utf-8") as fh:
            fh.write("\n" + text)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
