#!/usr/bin/env python3
"""Check internal links and assets in a built Jekyll site (default: _site/).

Offline, standard library only. Every href/src that points inside the site must
resolve to a generated file; fragment links (#id) on the same page must exist.

Usage:  python3 scripts/check_internal_links.py [_site] [--site-url https://phierhager.github.io]
Exit code 1 if broken links are found.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ATTR_RE = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
ID_RE = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""", re.I)
SKIP_SCHEMES = ("mailto:", "tel:", "javascript:", "data:")


def resolve(site: Path, path: str) -> Path | None:
    target = site / unquote(path).lstrip("/")
    candidates = [target]
    if path.endswith("/") or target.is_dir():
        candidates = [target / "index.html"]
    else:
        candidates.append(target.with_name(target.name + ".html"))
    for c in candidates:
        if c.is_file():
            return c
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("site", nargs="?", default="_site")
    ap.add_argument("--site-url", default="https://phierhager.github.io")
    args = ap.parse_args()
    site = Path(args.site)
    if not site.is_dir():
        print(f"{site} does not exist; build the site first (bundle exec jekyll build).")
        return 2

    site_url = args.site_url.rstrip("/")
    broken: list[tuple[str, str]] = []
    checked = 0
    for page in sorted(site.rglob("*.html")):
        rel = page.relative_to(site)
        if rel.parts and rel.parts[0] == "assets":
            continue  # third-party bundles
        text = page.read_text(encoding="utf-8", errors="ignore")
        ids = set(ID_RE.findall(text))
        for raw in ATTR_RE.findall(text):
            url = html.unescape(raw.strip())
            if not url or url.startswith(SKIP_SCHEMES) or "{{" in url or "{%" in url:
                continue
            if url.startswith(site_url):
                url = url[len(site_url):] or "/"
            parts = urlsplit(url)
            if parts.scheme or url.startswith("//"):
                continue  # external
            checked += 1
            if not parts.path:
                if parts.fragment and parts.fragment not in ids:
                    broken.append((str(rel), url))
                continue
            path = parts.path
            if not path.startswith("/"):
                path = "/" + str((rel.parent / path).as_posix())
            if resolve(site, path) is None:
                broken.append((str(rel), url))

    for page, url in broken:
        print(f"BROKEN  {page}: {url}")
    print(f"Checked {checked} internal links; {len(broken)} broken.")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
