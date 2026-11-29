# Brief: climate-map sheets (« Carte climat », WSET Level 3, French)

One sheet = one A4 page in the Emergency Kit (`src/emergency.html`), placed right after the region sheet it illustrates.
It explains **why** each zone of a region gives the wine it gives: climate influences (sea currents, winds, fog, rivers,
lakes), relief (altitude, slopes, rain shadow, valleys open to the sea) and the main appellations, with their differences.
The reader is a French candidate who must answer « expliquez » questions: cause → effect on the vine/grape → effect in the
glass (SAT words).

**Reference sheet (approved by the user, copy its style and density):** `src/climaps/chili_argentine.py`, render it with
`tools/climap_preview.sh c-chili <out dir>` and look at the PNG first.

## What you may touch
- Write **only your own module files** `src/climaps/<name>.py` (named in your task). Each defines one `SHEET` dict.
- Do **not** edit `climap_core.py`, `climaps.py`, `emergency.html`, `build.sh`, the README or another agent's module, and do
  not run `build.sh`. If you need a drawing feature the core lacks, write a small helper in your module (append SVG to
  `m.parts`, use `m.xy()` / `m.d()`), and mention it in your reply.
- Scratch files go in your own scratch directory, outside the repository.

## Sources and content rules (read first)
- `/Volumes/Workspace/wset3/README.md`, section "Content rules": follow it strictly. French only, SAT vocabulary,
  « fort en alcool », tannins « puissants », climate types océanique / continental / semi-continental / méditerranéen, cool =
  « frais » (« froid » only for winters, winds, cold currents, cold air at night), FML, grape names lowercase, appellations
  keep capitals, book scope (« Comprendre le vin : expliquer le style et la qualité »), main appellations only.
- Facts: `src/atlas.html` (reviewed atlas, primary source) and the region sheets f08–f16 in `src/emergency.html`, plus the
  toolkit sheets f01–f07 for the cause → effect wording. Do not add an appellation, grape or fact that is not in the atlas or
  the region sheet; if a famous climate fact is missing there (a wind, a current), you may use it only if it is standard WSET 3
  knowledge, and list it in your reply as "not in the atlas".
- Everything drawn by hand (climate bands, zones, arrows) is **schematic**: say so once on the sheet, in the figcaption of the
  map that has them (e.g. « Vue d'ensemble (zones schématiques) »).
- Dots must be at their real position (lat/lon of the town or the centre of the appellation, from your knowledge; be careful,
  a wrong position is a factual error on a map).

## SHEET schema
```python
SHEET = {
  'id': 'c-bordeaux',              # given in your task; also the HTML id
  'after': 'f08',                  # region sheet it follows
  'order': 1,                      # several sheets after the same region sheet: by order
  'title': 'Carte · Bordeaux',      # « Carte · <zone> »
  'maps': [overview, zoom],        # 1 or 2 functions returning Map(...).svg(caption)
  'cols': None,                    # optional CSS grid-template-columns for the maps; default 33fr/67fr for 2 maps, 1fr for 1
  'lede': '…',                     # 1-2 sentences, the region's logic in one idea; <b> allowed
  'legend': [('cool', '…'), ('warm', '…'), ('alt', '…'), ('dry', '…'), ('mnt', 'Montagne'), ('des', 'Désert')],
                                   # only the keys you use; text says what the colour means ON THIS MAP
  'blocks': [{'h': 'Rive gauche : …', 'rows': [[zone, climat_relief, dans_le_verre, do_ig], …]}],
                                   # 1-3 tables; the DO/IG column disappears when all its cells are ''
}
```
Strings accept `<b>`, `<i>`, `<br>` only.

## Map API (`climap_core.Map`)
`m = Map(key, (lon0, lon1, lat0, lat1), width, fs=9.2, detail=10|50)` — equirectangular, scaled by cos(latitude). `key` must
be unique on the whole page: use `cm-<your sheet short name>-o` / `-z`. `detail=50` for wide views (lighter), 10 for zooms.
- `m.land({'France', 'Spain'})` — countries (Natural Earth `ADMIN` names); those named are drawn as the focus land.
- `m.region('ANDES', 'cmt')` hatched mountains, `m.region('DESIERTO DE ATACAMA', 'cds')` desert dots: Natural Earth geography
  regions, property `NAME` (case-insensitive). Often too coarse at zoom level: then use `m.mountains(pts)` (hand-drawn,
  hatched) or `m.desert(pts)`. List the names in your area with:
  `python3 -c "import json;d=json.load(open('src/.geo/regions10.geojson'));print(sorted({f['properties']['NAME'] for f in d['features'] if f['properties']['FEATURECLA'] in ('Range/mtn','Plateau','Desert','Valley','Plain','Basin','Lowland')}))"`
- `m.rivers({'Garonne', 'Dordogne'})` — Natural Earth river centrelines, property `name` (check the exact spelling in
  `src/.geo/rivers10.geojson`; small rivers may be missing: then draw a path with class `mr` yourself).
- `m.band(west, east, 'cz cool')` area between two north→south lines; `m.poly(pts, 'cz warm')` any polygon. Zone classes:
  `cz cool` (frais, sea influence), `cz warm` (chaud), `cz alt` (altitude / cold night air), `cz dry` (rain shadow, dry).
  `m.poly(pts, 'czoom')` dashed rectangle showing where the zoom is.
- `m.arrow(pts, 'cold' | 'hot' | 'air')` — cold current/sea air (blue), warm current/hot wind (red), mountain or night air (purple dashed).
- `m.text(lon, lat, 'line 1\nline 2', cls, anchor='middle'|'start'|'end', rot=0, size=1.0)` — classes: `cwt` blue italic
  (sea, cool influences), `cat` purple italic (mountain air), `cht` brown italic (heat, dryness, rain shadow), `crg` mono caps
  (range / region names), `mw` (sea names).
- `m.dot(lon, lat, 'Name', 'note', dx, dy, anchor, below=False)` — appellation / IG; `city=True` for a city (square, no note).
  `below=True` puts the note on a second line.
- `m.soil(lon, lat, 'galets roulés', anchor='start'|'end', size=1.0)` — **soil label** (small brown swatch + mono text;
  `\n` for a 2nd line). Put it right next to the zone or appellation it describes. Legend key `('sol', 'Sol dominant')`.
- `m.svg('Caption')` returns the figure.

## Soils (requested by the user)
Show the soil types on the map wherever the atlas or the region sheet names them and they explain the wine (granite,
schiste/ardoise, calcaire, craie, argile, graves/graviers, galets, sable, alluvions, volcanique, terra rossa, albariza…):
one short `m.soil()` label per zone (1-3 words), no collision. Add the 'sol' legend key, and mention the soil in the table's
2nd column (now headed « Climat, relief, sol ») (the cause → raisin → vin chains live on the region sheet, not on the map sheet). Do not invent a soil the sources do not give.

## Layout and size
- One A4 page, no more. Typical: an overview (left, narrow, tall) + a zoom (right, wide), like Chile. One wide map is fine
  when the region is compact (e.g. Bordeaux, Bourgogne); two zooms side by side are fine too (set `cols`).
- Keep the text size consistent with the reference: viewBox `width` ≈ 5.1 × the column share in % (≈ 230 for a 33 % column,
  ≈ 340 for 67 %, ≈ 520 for a full-width map), with `fs` ≈ 9.2.
- The map row is the space hog: keep it no taller than the reference (overview height/width ≈ 1.6 at 33 %; a full-width map
  ≈ 0.6 or less). Tables: 3-6 rows each, short cells (≤ ~110 chars).
- Labels: no label over another label, a dot or an arrow; nothing clipped at the map edge; text must stay readable over
  hatching. Put long explanations in the tables, not on the map (map notes ≤ 4 short lines).

## Check (mandatory, before you reply)
```
cd /Volumes/Workspace/wset3/src && tools/climap_preview.sh <id> <your scratch dir>
```
It must print `pages: 1`. Then **open the PNG it names with the Read tool and look at it**: fix collisions, clipping, empty
or overfull areas, then run again. Iterate until it is clean. Also check the narrow screen once:
```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
  --window-size=390,2600 --screenshot=<scratch>/<id>-mobile.png file://<scratch>/<id>.html
```
(the maps stack in one column; only check that nothing breaks).

## Reply
For each sheet: id, file, what the maps show (one line), the result of the last check (`pages: 1`), facts you used that are
not in the atlas or the region sheet, and anything you are unsure of.
