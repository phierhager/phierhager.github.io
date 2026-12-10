#!/usr/bin/env bash
# Print the built /cv/ page to PDF with headless Chrome (see AGENTS.md §9).
#
# Usage: bash scripts/build_cv_pdf.sh [_site]
# Run after `bundle exec jekyll build`. Writes <site>/assets/pdf/<cv_pdf from _pages/cv.md>.
# The PDF is a build artifact: it is generated in CI on every build and never committed.
# Set CHROME=/path/to/chrome to override browser detection.
set -euo pipefail

SITE="${1:-_site}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT="${CV_PDF_PORT:-4567}"
NAME="$(sed -n 's/^cv_pdf:[[:space:]]*//p' "$ROOT/_pages/cv.md" | head -1)"
NAME="${NAME:-cv.pdf}"
OUT="$SITE/assets/pdf/$NAME"

if [ -z "${CHROME:-}" ]; then
  for c in google-chrome google-chrome-stable chromium chromium-browser /opt/pw-browsers/chromium-*/chrome-linux*/chrome; do
    if command -v "$c" >/dev/null 2>&1; then CHROME="$(command -v "$c")"; break; fi
  done
fi
[ -n "${CHROME:-}" ] || { echo "No Chrome/Chromium found; set CHROME=..." >&2; exit 1; }
[ -f "$SITE/cv/index.html" ] || { echo "$SITE/cv/index.html not found; build the site first." >&2; exit 1; }

python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$SITE" >/dev/null 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT
for _ in $(seq 1 50); do
  curl -fs -o /dev/null "http://127.0.0.1:$PORT/cv/" && break
  sleep 0.2
done

mkdir -p "$(dirname "$OUT")"
"$CHROME" --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
  --no-pdf-header-footer --virtual-time-budget=10000 \
  --print-to-pdf="$OUT" "http://127.0.0.1:$PORT/cv/" 2>/dev/null

[ -s "$OUT" ] || { echo "PDF generation failed" >&2; exit 1; }
echo "Wrote $OUT ($(wc -c <"$OUT") bytes)"
