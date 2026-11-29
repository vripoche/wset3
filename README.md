# WSET 3 revision kit

Revision material for a French-speaking candidate preparing the **WSET Level 3 Award in Wines** written exam,
built from the official French study book *Comprendre le vin : expliquer le style et la qualité*.

> **All deliverables are written in French and must stay in French.** Only this README, file names and code are in English;
> the content of the source data files (atlas, annotations, grapes, glossary, questions) is French too.
> Keep the French wording, the French SAT (Approche systématique de la dégustation) vocabulary and the
> rules below when you edit anything.

## Deliverables (this folder)

| File | What it is |
|---|---|
| `wset3-atlas.html` | The full atlas: 81 region cards (soils, climate, relief, grapes, vineyard and winery choices, wine style, key appellations with their official status). Standalone, works offline (fonts embedded), search (accent-insensitive, highlights matches in the cards), zone filter, blur-to-revise mode. |
| `wset3-atlas.pdf` | Print version of the atlas, A4, 47 pages. **No card is ever split across two pages.** |
| `wset3-atlas.apkg` | Anki deck generated from the atlas (555 notes, decks `WSET 3 Atlas::<zone>::<country>`). Stable GUIDs: re-importing updates notes instead of duplicating them. |
| `wset3-emergency.html` | "Emergency Kit": 30 one-page sheets for the open questions (11 toolkit sheets cause → effect, 9 region sheets with maps, 10 memo tables: 6 terroir sheets and 4 grape sheets), plus 200 exam-style questions (10 per sheet, carousel with ‹ / Suivante ›, "Cacher les réponses" mode). Standalone, offline. |
| `wset3-emergency.pdf` | Print version of the Emergency Kit: exactly 30 pages, one sheet per page, **no questions** (the question boxes are hidden in print on purpose). |
| `wset3-questions.html` | "Questions courtes": 30 full exam questions of 25 points (paper-2 short-answer format, 2–5 parts, wine labels), each with a point-by-point model answer, blurred by default (click to reveal, toggle button), theme filters. Order: 7 « sujets types » modelled on WSET's published examples, then « récurrents », then « classiques ». Standalone, offline. |
| `wset3-questions.pdf` | Print version of the questions, answers shown, each question starting on a new page (~61 pages). |

Three private claude.ai artifacts mirror the HTML pages (owner: the user):
atlas `https://claude.ai/artifact/LqhjDnZuUHT3VXPuHtSuuK`, Emergency Kit `https://claude.ai/artifact/UPobZ2MTH9fybmgwFu6CpU`,
Questions courtes `https://claude.ai/artifact/FQjRNF4WZ5zZZ3gU3C1QjW` (publish `src/.build/questions-print.html`: the template plus a doctype).
Republish them with the page files named at the end of the build (see below) if you have artifact access in your session.

## Layout

```
wset3/
  wset3-*.html|pdf|apkg   deliverables (generated, do not edit by hand)
  src/
    atlas.html            atlas SOURCE (raw cards, before annotation)  ← edit content here
    annotations.txt       status badges, key items (★), bold zones, country boxes  ← edit here
    grapes.txt            main grapes per card (made bold)
    glossary.txt          French translations of foreign terms, inserted after first use
    annotate.py           source + annotations/grapes/glossary → annotated atlas page
    build_print.py        atlas page → offline HTML / print HTML (--split: Bordeaux split in 3 for the PDF)
    print.css             print rules for the atlas PDF (system fonts so PDF text stays copyable)
    make_anki.py          atlas page → .apkg
    emergency.html        Emergency Kit page (edited directly; maps and questions are injected into it)
    questions.json        the 180 extra questions {sheet_id: [{q, pts, a:[…]}]} (question 1 of each sheet lives in emergency.html)
    maps.py               Emergency Kit maps (Natural Earth borders/rivers + hand-placed labels) → maps.json
    put_maps.py           inject maps.json into emergency.html
    inject_qa.py          inject questions.json into emergency.html
    memo.py               render memo/*.json into emergency.html as sheets 21-30 (terroir and grape tables, icons, CSS)
    memo/                 fr.json, eu.json, nm.json (terroir rows), grapes.json (grape rows); BRIEF.md = the data schema
    questions.html        Questions courtes page template (cards generated between <!-- saq:start --> and <!-- saq:end -->)
    saq.py                render saq.json into questions.html (cards, nav, theme chips, lede)
    saq.json              the 30 questions (merged from saq/partA-C.json); saq_BRIEF.md = schema and writing rules
    embed_fonts.py        inline Google Fonts (woff2, latin + latin-ext, variable) → fully offline HTML
    favicon_links.html    base64 favicon (wine glass) added to the offline HTML files
    build.sh              rebuilds everything and runs the layout checks
    tools/                PDF checks (Swift/PDFKit, macOS), card measuring, page rendering
    .geo/  .build/        downloaded map data and build intermediates (disposable)
```

## Build

Requirements: macOS, Google Chrome, `swift` (Xcode command line tools), Python 3 with `beautifulsoup4` and `genanki`.

```bash
pip install beautifulsoup4 genanki          # or use a venv and pass PYTHON=/path/to/venv/bin/python
src/build.sh            # all
src/build.sh atlas      # atlas only
src/build.sh emergency  # Emergency Kit only
src/build.sh questions  # Questions courtes only
```

The script rewrites the deliverables in place and prints the checks:
- Atlas: `missing: []` from annotate (every annotations.txt line applied), `pages: 47 cut: 0`. Lines `head?` / `tail?` are
  text-extraction misses, not cuts; the script confirms each with `pair.swift` (`début [n] fin [n] OK`).
- Emergency Kit: `pages` equal to `sheets` (30) and `missing ends: 0`. Known false positives: sheet `05` (arrows added by
  CSS on its last line) and sometimes a memo sheet whose last words are inside a tag (25). Check the page if anything else shows up.
- `tools/measure.sh src/.build/atlas-print.html src/print.css` lists card heights; a card must stay under ~1017 px.
- `swift src/tools/render.swift <pdf> <outdir> <page…>` renders PDF pages to PNG for a visual check.

Headless Chrome sometimes hangs on print; `build.sh` kills it after 180 s (re-run if a PDF is missing).

## How to change things

- **Atlas text**: edit `src/atlas.html` (cards are `<article class="reg" id="…" data-zone="fr|eu|nm">` with a `<dl>` of facts
  and `<ul class="aoc">` lists). Then `src/build.sh atlas`.
- **Status badges / ★ key items / country boxes**: `src/annotations.txt`:
  `## section-id` then `= html` lines replace the country intro; `@card-id | badge` sets the card header badge;
  `Name | badge | *` sets the badge of the list item whose first `<b>` is `Name` (`*` = ★ key item);
  `~ text` bolds a key zone; `+ Label | html` adds a fact line; `& card-id | text | status` adds an inline status.
- **Bold main grapes**: `src/grapes.txt` (`card-id | grape ; grape`). **Translations**: `src/glossary.txt`
  (`[section(#card)] term => « traduction »`, `!` forces insertion).
- **Emergency Kit sheets**: edit `src/emergency.html` directly (sections `#f01`…`#f20`; region sheets 12-20 are
  `section.fiche.reg`). Keep each sheet within one A4 page and re-check with the build.
- **Questions**: edit `src/questions.json`, then `src/build.sh emergency`.
- **Questions courtes**: edit `src/saq.json` (schema and rules in `src/saq_BRIEF.md`: 25 points per question, one answer
  line per mark, `freq` 1 = modelled on a WSET-published example, 2 = recurrent in prep banks, 3 = classic), then
  `src/build.sh questions`. WSET publishes no past papers: keep the sources honest.
- **Memo sheets 21-30**: edit `src/memo/*.json` (schema in `src/memo/BRIEF.md`), never the generated HTML between
  `<!-- memo:start -->` and `<!-- memo:end -->`. One row = one zone or one grape; `star` = ★ key item, `top` = gold crown
  (zones of the greatest wines, major grapes). Sheets print on a tighter page (`@page memo`, 6-7 mm margins) and must
  each fit one A4 page: if a sheet spills, merge or shorten rows. A grape list longer than 26 rows is split A–M / N–Z.
- **Maps**: edit coordinates/labels in `src/maps.py` (`m.dot(lon, lat, name, status, dx, dy, anchor)`), rebuild, and look
  at the rendered pages: labels must not overlap or be clipped. Maps stay minimal and consistent with each other
  (country outline, rivers, at most one reference town, book regions as small caps labels, ★ appellations with status).

## Content rules (agreed with the user — follow them strictly)

**Scope**
- Only what the WSET 3 book covers, organised by **the book's regions** (e.g. Spain: Haut-Èbre, Catalogne, Vallée du Duero,
  Nord-Ouest, Levant, Castille-La Manche; Austria: Niederösterreich, Burgenland, Steiermark, Wien). Main appellations only.
- The book's index (pp. 197-200) is a guide, **not an exhaustive list**: a word missing from the index can still be in the
  book (e.g. courant de Humboldt, Benguela, El Niño/La Niña, lac de Neusiedl, Ahr). Do not delete a term on index absence alone;
  ask the user. Terms the user confirmed out of scope: saignée, Madère, Angleterre, Lombardie, Vinea Wachau classification.
- Efficiency first: no detail the candidate will not be examined on.

**Vocabulary (SAT grid and WSET lexicon, French edition)**
- Acidity: faible / moyenne(–) / moyenne / moyenne(+) / élevée. Tannins: faibles … **puissants** (never "tannins élevés").
- Alcohol: faible / moyen / fort, always written **« fort en alcool »** (never "alcool élevé", and not "alcool fort", which
  also means spirits in French). Body: léger … puissant. Intensity: légère … prononcée; colour intensity: pâle / moyenne / intense.
- Quality: défectueux / médiocre / acceptable / bon / très bon / **excellent**. Ageing: trop jeune / peut être bu maintenant,
  mais bon potentiel de garde / à boire, ne gagnerait pas à vieillir davantage / trop vieux.
- Descriptors from the lexicon only (pain grillé, kérosène, pierres mouillées, herbe coupée, groseille à maquereau,
  fruits exotiques, bonbon anglais, cerise rouge, prune rouge/bleue…). No "épices", "minéralité", "salin", "pétrole".
- Book terms: **FML** (not MFL/malo), liqueur d'expédition, vin de glace, amplitude thermique diurne, grands fûts anciens,
  cuves rotatives, muscats fortifiés, Palatinat rhénan, Pays de Bade, pinot meunier, passito / séchage des raisins.
- Climate types: océanique (not "maritime", not "atlantique" for the climate type), continental, **semi-continental**,
  méditerranéen; cool climates are **« frais »** (never "froid"; "froid" only for winters, wind, cold maceration).
- Grape names always lowercase (chardonnay, cabernet sauvignon), even at the start of a line; appellation and style names keep
  their capitals (Cabernet d'Anjou, Barbera d'Asti, Pedro Ximénez (PX)). Book spellings: sárga muskotály, melon blanc, aragonês.

**Structure and graphics**
- Card titles: « Région du livre — sous-région / appellation » (e.g. « Haut-Èbre — Rioja », « Île du Sud — Marlborough »).
- One status badge grammar everywhere: **terme du pays · niveau (précision courte)** — `AOC · communale`, `DOCG`,
  `DO · sous-région`, `GI · région`, `WO · district`; « + » joins two statuses (`DOC + IGT`, `Comté + AVA`);
  `Style`, `Mention`, `Région` for what is not an appellation. A name never repeats its status (« Barolo » `DOCG`).
- ★ = to know first, always shown with its status. Sparkling sugar scale (g/L) appears in the atlas Champagne card and
  Emergency sheets 09/14, with Brut Nature, Brut and Demi-sec highlighted.
- Climate chips (filled, rounded): blue océanique, purple continental, orange méditerranéen, green altitude / brises.
  Technique chips (outlined, square): blue Réductif, green Biologique, amber Oxydatif, violet Raisins séchés — used to
  separate techniques (numbered steps) from styles (cards) for Sherry, Port and fortified Muscats.
- Renowned villages (e.g. Germany) always go in a `<h4>Villages</h4>` list (`<li><b>Bernkastel, Piesport, Wehlen</b> — …`,
  badge `Communes`), never inline (« villages réputés : … »).
- Line breaks for clarity (one idea per line). **No card or sheet may be split across PDF pages.**
- Every change must be applied to **all** supports: artifact pages, offline HTML, PDF, Anki.
