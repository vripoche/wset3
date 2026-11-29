#!/bin/zsh
# Rebuild the deliverables in ../ from the sources in this folder, then run the layout checks.
# Usage: src/build.sh [atlas|emergency|questions|mock|all]      (default: all)
# Needs: python3 with beautifulsoup4 + genanki (set PYTHON=... to use a venv), Google Chrome, swift (macOS, for PDF checks).
set -euo pipefail
SRC=${0:A:h}; ROOT=${SRC:h}; B="$SRC/.build"; mkdir -p "$B"
PY=${PYTHON:-python3}
CHROME=${CHROME:-"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"}
pdf() {  # pdf <out.pdf> <in.html> — headless Chrome, killed after 180 s if it hangs
  perl -e 'alarm shift; exec @ARGV' 180 "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
    --virtual-time-budget=8000 --user-data-dir="$B/chrome-$RANDOM" --print-to-pdf="$1" "file://$2" 2>/dev/null || true
}
wrap() {  # wrap <page body> <out.html> [fav] — artifact page body -> standalone document
  { printf '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    [[ "${3:-}" == fav ]] && cat "$SRC/favicon_links.html"
    cat "$1"; printf '</html>'; } > "$2"
}
what=${1:-all}

if [[ $what == atlas || $what == all ]]; then
  echo "== Atlas"
  $PY "$SRC/annotate.py" "$SRC/atlas.html" "$SRC/annotations.txt" "$SRC/glossary.txt" "$B/atlas-page.html" "$SRC/grapes.txt" | grep -E "missing|lowercased"
  $PY "$SRC/build_print.py" "$B/atlas-page.html" "$SRC/print.css" "$B/atlas-print.html" --split
  $PY "$SRC/build_print.py" "$B/atlas-page.html" "$SRC/print.css" "$ROOT/wset3-atlas.html"
  $PY "$SRC/embed_fonts.py" "$ROOT/wset3-atlas.html"
  pdf "$ROOT/wset3-atlas.pdf" "$B/atlas-print.html"
  $PY "$SRC/make_anki.py" "$B/atlas-page.html" "$ROOT/wset3-atlas.apkg"
  echo "-- cut check (a 'head?'/'tail?' line is a text-extraction miss, confirmed below with pair.swift)"
  $PY "$SRC/tools/pdf_markers.py" atlas "$B/atlas-print.html" > "$B/atlas-cards.tsv"
  out=$(swift "$SRC/tools/check_cuts.swift" "$ROOT/wset3-atlas.pdf" "$B/atlas-cards.tsv" 2>/dev/null | grep -E "^(CUT|pages|head\?|tail\?)" || true)
  print -r -- "$out"
  ids=(${(f)"$(print -r -- "$out" | grep -E '^(head|tail)\?' | awk '{print $2}')"})
  if (( ${#ids} )); then eval swift "$SRC/tools/pair.swift" "$ROOT/wset3-atlas.pdf" $($PY "$SRC/tools/pdf_markers.py" pairs "$B/atlas-print.html" $ids) 2>/dev/null | grep "début"; fi
fi

if [[ $what == emergency || $what == all ]]; then
  echo "== Emergency Kit"
  $PY "$SRC/maps.py" "$B/maps.json" | tail -1
  $PY "$SRC/put_maps.py" "$SRC/emergency.html" "$B/maps.json"
  $PY "$SRC/inject_qa.py" "$SRC/emergency.html" "$SRC/questions.json"
  $PY "$SRC/memo.py" "$SRC/emergency.html"
  $PY "$SRC/climaps.py" "$SRC/emergency.html"
  wrap "$SRC/emergency.html" "$B/emergency-print.html"
  wrap "$SRC/emergency.html" "$ROOT/wset3-emergency.html" fav
  $PY "$SRC/embed_fonts.py" "$ROOT/wset3-emergency.html"
  pdf "$ROOT/wset3-emergency.pdf" "$B/emergency-print.html"
  echo "-- must be one page per sheet (count the sections below), every sheet ending on its own page"
  echo "sheets: $(grep -c '<section class="fiche' "$SRC/emergency.html")"
  swift "$SRC/tools/pdf_pages.swift" "$ROOT/wset3-emergency.pdf" 2>/dev/null | head -1
  $PY "$SRC/tools/pdf_markers.py" emergency "$SRC/emergency.html" > "$B/emergency-ends.tsv"
  swift "$SRC/tools/pdf_ends.swift" "$ROOT/wset3-emergency.pdf" "$B/emergency-ends.tsv" 2>/dev/null | grep -E "END|missing" || true
fi
if [[ $what == questions || $what == all ]]; then
  echo "== Questions courtes"
  $PY "$SRC/saq.py" "$SRC/questions.html" "$SRC/saq.json"
  wrap "$SRC/questions.html" "$B/questions-print.html"
  wrap "$SRC/questions.html" "$ROOT/wset3-questions.html" fav
  $PY "$SRC/embed_fonts.py" "$ROOT/wset3-questions.html"
  pdf "$ROOT/wset3-questions.pdf" "$B/questions-print.html"
  swift "$SRC/tools/pdf_pages.swift" "$ROOT/wset3-questions.pdf" 2>/dev/null | head -1
fi
if [[ $what == mock || $what == all ]]; then
  echo "== Examens blancs"
  if ls "$SRC"/mock/exam*.json >/dev/null 2>&1; then
    $PY "$SRC/mock.py" "$SRC/questions.html" "$SRC/mock" "$B"
    for f in "$B"/mock-*.html; do
      n=${f:t:r}; n=${n#mock-}; out="$ROOT/wset3-mock-exam-$n"
      wrap "$f" "$B/print-mock-$n.html"
      wrap "$f" "$out.html" fav
      $PY "$SRC/embed_fonts.py" "$out.html"
      pdf "$out.pdf" "$B/print-mock-$n.html"
      print -n "${out:t}.pdf "; swift "$SRC/tools/pdf_pages.swift" "$out.pdf" 2>/dev/null | head -1
    done
  fi
fi
echo "Done. Artifact pages to republish: src/.build/atlas-page.html (atlas), src/emergency.html (Emergency Kit), src/questions.html (Questions courtes)."
