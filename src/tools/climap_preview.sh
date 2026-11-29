#!/bin/zsh
# Preview one climate-map sheet alone: tools/climap_preview.sh <sheet id> <out dir>
# Writes <out dir>/<id>.html (open it in a browser) and <out dir>/<id>.pdf + <id>-p1.png (A4 print; must be exactly 1 page).
# Does not touch emergency.html. Needs Google Chrome and swift (macOS).
set -euo pipefail
SRC=${0:A:h:h}; id=$1; out=${2:A}; mkdir -p "$out"
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
python3 "$SRC/climaps.py" "$SRC/emergency.html" --preview "$id" "$out/$id.body.html" >/dev/null
{ printf '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  cat "$out/$id.body.html"; printf '</html>'; } > "$out/$id.html"
rm -f "$out/$id.body.html" "$out/$id.pdf"
perl -e 'alarm shift; exec @ARGV' 120 "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=6000 \
  --user-data-dir="$out/.chrome-$RANDOM" --print-to-pdf="$out/$id.pdf" "file://$out/$id.html" 2>/dev/null || true
rm -rf "$out"/.chrome-*
swift "$SRC/tools/pdf_pages.swift" "$out/$id.pdf" 2>/dev/null | head -1
swift "$SRC/tools/render.swift" "$out/$id.pdf" "$out" 1 >/dev/null 2>&1 && mv -f "$out/p1.png" "$out/$id-p1.png"
echo "png: $out/$id-p1.png"
