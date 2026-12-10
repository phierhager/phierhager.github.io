#!/usr/bin/env python3
"""Weekly publication monitor for phierhager.github.io (standard library only).

Compares arXiv (the authoritative machine-readable source) with
_bibliography/papers.bib and prepares website updates for human review.

What it does
  * Queries the arXiv API for papers with an author named "Philip Hierhager".
  * Verifies identity: the exact name must match AND at least one independent
    signal must hold: the work is listed on ORCID 0009-0009-9503-509X, or the
    paper shares a coauthor with an existing entry in papers.bib.
    Name-only matches are reported as "needs manual verification" and never
    written to the bibliography.
  * For each verified new paper: inserts a bibliography entry (no `selected`,
    no venue) and a News entry ("New preprint: ...").
  * For papers already in papers.bib: reports new arXiv versions, title
    changes, and DOI / journal-ref metadata that may indicate publication.
    It never writes venue or acceptance information itself.
  * Writes a Markdown report (used as PR/issue body).

Usage
  python3 scripts/check_arxiv.py --report report.md          # apply changes
  python3 scripts/check_arxiv.py --report report.md --dry-run

Outputs (when $GITHUB_OUTPUT is set): changes=true|false, report=true|false.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIB = ROOT / "_bibliography" / "papers.bib"
NEWS = ROOT / "_news"
STATE = ROOT / ".github" / "publication-monitor" / "arxiv-state.json"

OWNER_FIRST, OWNER_LAST = "Philip", "Hierhager"
ORCID = "0009-0009-9503-509X"
ARXIV_API = "https://export.arxiv.org/api/query"
ORCID_API = f"https://pub.orcid.org/v3.0/{ORCID}/works"
USER_AGENT = "phierhager.github.io-publication-monitor/1.0"
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}


# ----------------------------------------------------------------------------- helpers
def fetch(url: str, accept: str = "*/*", tries: int = 3) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": accept})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:  # noqa: BLE001 - network errors: retry with backoff
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def norm(text: str) -> str:
    """Lower-case ASCII with single spaces; strips LaTeX accents and braces."""
    text = re.sub(r"\\[\"'`^~=.uvHc]\{?(\w)\}?", r"\1", text)  # {\"o} -> o
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[{}\\$]", "", text)
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def is_owner(name: str) -> bool:
    n = norm(name).split()
    return len(n) >= 2 and n[-1] == norm(OWNER_LAST) and n[0] in (norm(OWNER_FIRST), "p")


def split_id(arxiv_id: str) -> tuple[str, int]:
    m = re.match(r"(.+?)v(\d+)$", arxiv_id)
    return (m.group(1), int(m.group(2))) if m else (arxiv_id, 1)


# ----------------------------------------------------------------------------- bibtex
def parse_bib(text: str) -> list[dict]:
    """Minimal brace-aware BibTeX parser (enough for papers.bib)."""
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        i, depth, fields = m.end(), 1, {}
        body_start = i
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[body_start : i - 1]
        for fm in re.finditer(r"(\w+)\s*=\s*\{", body):
            j, d = fm.end(), 1
            while j < len(body) and d:
                d += {"{": 1, "}": -1}.get(body[j], 0)
                j += 1
            fields.setdefault(fm.group(1).lower(), body[fm.end() : j - 1])
        entries.append({"type": m.group(1).lower(), "key": m.group(2), **fields})
    return entries


def bib_authors(entry: dict) -> list[str]:
    out = []
    for a in re.split(r"\s+and\s+", entry.get("author", "")):
        if "," in a:
            last, first = (s.strip() for s in a.split(",", 1))
            a = f"{first} {last}"
        out.append(a.strip())
    return out


def tex_escape(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"(?<!\\)%", r"\\%", text)
    # arXiv inline math $...$ -> \(...\) (preserved by _plugins/bibtex-math.rb, rendered by MathJax)
    return re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", r"\\(\1\\)", text)


def make_key(paper: dict, existing: set[str]) -> str:
    last = norm(paper["authors"][0]).split()[-1]
    stop = {"a", "an", "the", "on", "of", "in", "for", "and", "to", "with", "would", "how", "do", "does"}
    word = next((w for w in norm(paper["title"]).split() if w not in stop), "paper")
    key = f"{last}{paper['published'][:4]}{word}"
    k, n = key, 2
    while k in existing:
        k, n = f"{key}{n}", n + 1
    return k


def bib_entry(paper: dict, key: str) -> str:
    def person(name: str) -> str:
        parts = name.split()
        return f"{parts[-1]}, {' '.join(parts[:-1])}" if len(parts) > 1 else name

    aid = paper["id"]
    lines = [
        f"@misc{{{key},",
        "  version_label={arXiv preprint},",
        "  abbr={arXiv},",
        f"  title={{{tex_escape(paper['title'])}}},",
        f"  author={{{' and '.join(person(a) for a in paper['authors'])}}},",
        f"  year={{{paper['published'][:4]}}},",
        f"  eprint={{{aid}}},",
        f"  arxiv={{{aid}}},",
        "  archivePrefix={arXiv},",
        f"  primaryClass={{{paper['primary']}}},",
        f"  url={{https://arxiv.org/abs/{aid}}},",
        f"  pdf={{https://arxiv.org/pdf/{aid}}},",
    ]
    if paper.get("doi"):
        lines.append(f"  doi={{{paper['doi']}}},")
    lines.append(f"  abstract={{{tex_escape(paper['abstract'])}}}")
    return "\n".join(lines) + "\n}\n"


def news_entry(paper: dict) -> tuple[Path, str]:
    date = paper["published"][:10]
    coauthors = [a for a in paper["authors"] if not is_owner(a)]
    title = re.sub(r"([_*\[\]])", r"\\\1", re.sub(r"\s+", " ", paper["title"]).strip())
    line = f"New preprint: [_{title}_](https://arxiv.org/abs/{paper['id']})"
    if coauthors:
        names = coauthors[0] if len(coauthors) == 1 else (
            " and ".join(coauthors) if len(coauthors) == 2 else ", ".join(coauthors[:-1]) + ", and " + coauthors[-1]
        )
        line += f", with {names}"
    body = f"---\nlayout: post\ndate: {date} 12:00:00+0000\ninline: true\nrelated_posts: false\n---\n\n{line}.\n"
    return NEWS / f"{date}-arxiv-{paper['id'].replace('/', '-')}.md", body


# ----------------------------------------------------------------------------- sources
def arxiv_papers() -> list[dict]:
    q = urllib.parse.urlencode(
        {"search_query": f'au:"{OWNER_FIRST} {OWNER_LAST}" OR au:{OWNER_LAST}', "max_results": 200,
         "sortBy": "submittedDate", "sortOrder": "descending"}
    )
    root = ET.fromstring(fetch(f"{ARXIV_API}?{q}", "application/atom+xml"))
    papers = []
    for e in root.findall("a:entry", NS):
        full_id = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
        base, version = split_id(full_id)
        get = lambda tag, ns="a": (e.find(f"{ns}:{tag}", NS).text or "").strip() if e.find(f"{ns}:{tag}", NS) is not None else ""
        prim = e.find("x:primary_category", NS)
        papers.append({
            "id": base, "version": version,
            "title": re.sub(r"\s+", " ", get("title")),
            "abstract": get("summary"),
            "authors": [a.find("a:name", NS).text.strip() for a in e.findall("a:author", NS)],
            "published": get("published"), "updated": get("updated"),
            "primary": prim.get("term") if prim is not None else "",
            "categories": [c.get("term") for c in e.findall("a:category", NS)],
            "doi": get("doi", "x"), "journal_ref": get("journal_ref", "x"), "comment": get("comment", "x"),
        })
    return papers


def orcid_works() -> tuple[set[str], set[str], str | None]:
    """Returns (normalized titles, arXiv ids) listed on ORCID, or an error string."""
    try:
        data = json.loads(fetch(ORCID_API, "application/json"))
    except Exception as exc:  # noqa: BLE001
        return set(), set(), f"ORCID could not be queried ({exc}); identity checks used coauthors only."
    titles, ids = set(), set()
    for group in data.get("group", []):
        for s in group.get("work-summary", []):
            t = ((s.get("title") or {}).get("title") or {}).get("value")
            if t:
                titles.add(norm(t))
            for x in (s.get("external-ids") or {}).get("external-id", []):
                if x.get("external-id-type") == "arxiv":
                    ids.add(split_id(x.get("external-id-value", "").removeprefix("arXiv:"))[0])
    return titles, ids, None


# ----------------------------------------------------------------------------- main
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="publication-report.md")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    bib_text = BIB.read_text(encoding="utf-8")
    entries = parse_bib(bib_text)
    by_arxiv = {split_id(e.get("arxiv") or e.get("eprint", ""))[0]: e for e in entries if e.get("arxiv") or e.get("eprint")}
    bib_titles = {norm(e.get("title", "")): e for e in entries}
    known_coauthors = {norm(a) for e in entries for a in bib_authors(e) if not is_owner(a)}
    state = json.loads(STATE.read_text()) if STATE.exists() else {}

    papers = [p for p in arxiv_papers() if any(is_owner(a) for a in p["authors"])]
    orcid_titles, orcid_ids, orcid_err = orcid_works()

    added, unverified, updates = [], [], []
    new_state = dict(state)
    existing_keys = {e["key"] for e in entries}
    new_bib_blocks = []

    for p in papers:
        entry = by_arxiv.get(p["id"]) or bib_titles.get(norm(p["title"]))
        if entry:
            notes = []
            if norm(entry.get("title", "")) != norm(p["title"]):
                notes.append(f"title on arXiv is now: _{p['title']}_")
            if p["doi"] and p["doi"].lower() not in entry.get("doi", "").lower():
                notes.append(f"arXiv lists DOI `{p['doi']}`; verify at https://doi.org/{p['doi']} before adding venue/DOI")
            if p["journal_ref"] and p["journal_ref"] not in entry.get("journal", "") + entry.get("booktitle", ""):
                notes.append(f"arXiv journal-ref: {p['journal_ref']} (verify with the publisher)")
            previous = state.get(p["id"])
            if previous is not None and p["version"] > previous:
                notes.append(f"new arXiv version v{p['version']} (updated {p['updated'][:10]}); "
                             "add a News item only if the revision is scientifically substantial")
            new_state[p["id"]] = p["version"]
            if notes:
                updates.append((entry["key"], p, notes))
            continue

        evidence = []
        if p["id"] in orcid_ids or norm(p["title"]) in orcid_titles:
            evidence.append("listed on ORCID")
        shared = [a for a in p["authors"] if not is_owner(a) and norm(a) in known_coauthors]
        if shared:
            evidence.append("known coauthor(s): " + ", ".join(shared))
        if not evidence:
            unverified.append(p)
            continue

        key = make_key(p, existing_keys)
        existing_keys.add(key)
        new_bib_blocks.append(bib_entry(p, key))
        news_path, news_body = news_entry(p)
        added.append((key, p, evidence, news_path))
        new_state[p["id"]] = p["version"]
        if not args.dry_run:
            news_path.write_text(news_body, encoding="utf-8")

    if new_bib_blocks and not args.dry_run:
        head, sep, rest = bib_text.partition("---\n---\n")
        BIB.write_text(head + sep + "\n" + "\n".join(new_bib_blocks) + rest, encoding="utf-8")
    state_changed = new_state != state
    if state_changed and not args.dry_run:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(dict(sorted(new_state.items())), indent=2) + "\n", encoding="utf-8")

    # ------------------------------------------------------------------ report
    today = dt.date.today().isoformat()
    out = [f"# Publication monitor report ({today})", "",
           f"Source: arXiv API (`au:\"{OWNER_FIRST} {OWNER_LAST}\"`), cross-checked with ORCID {ORCID} "
           "and coauthors already in `_bibliography/papers.bib`.", ""]
    if orcid_err:
        out += [f"> Note: {orcid_err}", ""]
    if added:
        out += ["## New papers added (verify before merging)", ""]
        for key, p, ev, news_path in added:
            out += [f"- **{p['title']}** — arXiv:{p['id']}v{p['version']} ({p['published'][:10]}, {p['primary']})",
                    f"  - authors (from arXiv): {', '.join(p['authors'])}",
                    f"  - identity evidence: {'; '.join(ev)}",
                    f"  - files: `_bibliography/papers.bib` (key `{key}`), `{news_path.relative_to(ROOT)}`",
                    "  - uncertain / manual: `selected`, `project` (research-theme page), code/slides links; "
                    "arXiv comment: " + (p["comment"] or "none")]
        out.append("")
    if unverified:
        out += ["## Needs manual verification (NOT added)", "",
                "Name matches but no independent identity signal (ORCID listing or known coauthor).", ""]
        out += [f"- {p['title']} — https://arxiv.org/abs/{p['id']} — {', '.join(p['authors'])}" for p in unverified]
        out.append("")
    if updates:
        out += ["## Updates to existing entries (not applied automatically)", ""]
        for key, p, notes in updates:
            out.append(f"- `{key}` (arXiv:{p['id']}):")
            out += [f"  - {n}" for n in notes]
        out.append("")
    if not (added or unverified or updates):
        out += ["No new or changed papers found.", ""]
    out += ["## Review checklist", "",
            "- [ ] Authors, title and abstract match the arXiv record",
            "- [ ] No venue, acceptance or award information was inferred",
            "- [ ] Selected publications (~3) and research-theme pages reviewed (see AGENTS.md)",
            "- [ ] Site builds (`bundle exec jekyll build`)", ""]
    Path(args.report).write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))

    changes = bool(added) or state_changed
    has_report = bool(added or unverified or updates)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as fh:
            fh.write(f"changes={'true' if changes and not args.dry_run else 'false'}\n")
            fh.write(f"report={'true' if has_report else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
