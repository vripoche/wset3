# Brief: memo data for the WSET 3 Emergency Kit (terroirs + grapes)

You write DATA only (a JSON file). A script renders it as dense one-page revision sheets with icons and colour codes,
added to the Emergency Kit (`src/emergency.html`, sheets 17+). Each sheet must fit on ONE A4 portrait page, so every
field is short. No prose, no "blabla": keywords, cause → effect.

## Sources and rules (read first)
- `/Volumes/Workspace/wset3/README.md`, section "Content rules": follow it strictly (French only, SAT vocabulary,
  « fort en alcool », tannins « puissants », climate words océanique / continental / semi-continental / méditerranéen,
  cool = « frais » never « froid », FML, grape names ALWAYS lowercase, appellation names keep capitals, book scope only).
- `/Volumes/Workspace/wset3/src/atlas.html`: the reviewed atlas. It is the primary source of facts. Take climate,
  soils, relief, grapes, vineyard/winery practices and style from the matching cards. Do not contradict it.
- `/Volumes/Workspace/wset3/src/annotations.txt`: official status badges (`Name | badge | *`, `*` = key item ★). Reuse
  the exact badge text for `status` and `*` for `star`.
- `/Volumes/Workspace/wset3/src/emergency.html` sheets f08-f16: the existing region sheets (style of the kit).
- Standard WSET Level 3 knowledge is allowed only to fill gaps the atlas leaves (e.g. budbreak timing of a grape).
  When you are not sure a fact is in the WSET 3 book, put it in `doute` (string) instead of asserting it.

## Terroir row schema (files fr.json, eu.json, nm.json)
JSON object: `{"sheets": [{"id": "f17", "title": "...", "rows": [ROW, ...]}, ...]}`. Rows in book order.
ROW:
```json
{
  "group": "Bordeaux",                    // book region shown as a group header (repeat on each row of the group)
  "name": "Médoc · Haut-Médoc",           // sub-region / appellation(s); join close ones with " · "
  "status": "AOC · sous-régionales",      // exact badge style; "" if none
  "star": true,                           // ★ = must know
  "climate": "oce",                       // one of: oce | semi | cont | med
  "climate_label": "océanique",           // ≤ 22 chars, e.g. "continental frais", "méditerranéen chaud"
  "mods": ["fleuve"],                     // climate modifiers, 0-3, codes below
  "relief": ["croupes"],                  // 1-2 codes below
  "soils": ["graves"],                    // 1-3 codes below, most important first
  "grapes": [["cabernet sauvignon","n"],["merlot","n"]], // 1-4, main first; "n" noir, "b" blanc; lowercase
  "vigne": ["vendange manuelle"],         // 0-2 tags, ≤ 3 words each (conduite, irrigation, protection gel…)
  "chai": ["fût neuf 225 L"],             // 0-2 tags, ≤ 3 words each
  "style": "rouge corps puissant, tannins puissants, cassis, cèdre ; garde",  // ≤ 75 chars, SAT words
  "atlas": "bordeaux",                    // id of the atlas card it comes from
  "doute": "",                            // optional: anything you are unsure of
  "top": false                            // gold crown: zone of the greatest wines (set by hand after review)
}
```
Codes (use ONLY these; if none fits, use the closest and explain in `doute`):
- `mods`: `alt` altitude, `mer` océan/brises marines, `courant` courant froid (Humboldt, Benguela, Californie),
  `brouillard` brouillard/brumes, `fleuve` fleuve/estuaire/rivière, `lac` lac, `vent` vent (mistral, tramontane,
  vents d'Antarctique), `ombre` ombre pluviométrique, `diurne` forte amplitude thermique diurne, `sec` sécheresse /
  irrigation nécessaire, `pluie` pluies abondantes / humidité.
- `relief`: `plaine`, `croupes` (croupes de graves), `coteaux`, `pentes` (pentes raides), `terrasses`, `plateau`,
  `vallee`, `montagne`, `ile`.
- `soils`: `graves`, `galets`, `calcaire`, `craie`, `tuffeau`, `kimmeridgien`, `marnes`, `argile`, `argilo-calcaire`,
  `schiste`, `ardoise`, `granite`, `sable`, `volcanique`, `alluvions`, `loess`, `silex`, `terra-rossa`, `albariza`,
  `licorella`, `gres`, `quartz`, `fertile` (sols fertiles en plaine).

Granularity: one row per area the book's maps name, merging areas that share climate, soils and style. Target
18-24 rows per sheet (it must fit one page). Skip "vue d'ensemble" or legal cards except as needed for the rows.

## Grape row schema (file grapes.json)
`{"sheets": [{"id": "f27", "title": "Cépages noirs", "rows": [...]}, {"id": "f28", "title": "Cépages blancs", "rows": [...]}]}`
Rows sorted alphabetically. Merge synonyms into one row (`aka`).
```json
{
  "name": "cabernet sauvignon",
  "aka": "",                              // synonyms, e.g. for tempranillo: "tinta roriz, aragonês"
  "color": "n",                           // n | b
  "debourrement": "tardif",               // précoce | moyen | tardif | "" (kept in the data, not shown on the sheets)
  "maturite": "tardive",                  // précoce | moyenne | tardive
  "climat": "modéré à chaud",             // frais | frais à modéré | modéré | modéré à chaud | chaud
  "peau": "épaisse",                      // fine | épaisse | ""
  "risques": ["oidium"],                  // codes: gel, coulure, millerandage, oidium, mildiou, pourriture,
                                          //   botrytis (noble rot used for sweet wines), secheresse, maladies-bois
  "acid": "élevée", "tannins": "puissants", "corps": "moyen à puissant",  // SAT; tannins "" for white grapes
  "aromes": "cassis, cerise noire, menthe, cèdre ; poivron vert si peu mûr",  // ≤ 60 chars, lexicon words
  "styles": ["sec", "assemblage", "garde"],  // from: sec, demi-sec, liquoreux, effervescent, muté, rosé,
                                             //   assemblage, garde, boisé, botrytisé
  "regions": "Bordeaux rive gauche, Napa, Coonawarra, Maipo",  // ≤ 55 chars, key places in the book
  "memo": "peau épaisse, mûrit tard → climat chaud, sols chauds",  // ≤ 55 chars, the one thing to remember
  "doute": "",
  "top": true                             // gold crown: major grape (international, most planted)
}
```
Grape list: every grape in `/Volumes/Workspace/wset3/src/grapes.txt` (lowercased, synonyms merged:
grenache/garnacha, syrah/shiraz, tempranillo/tinta roriz/aragonês, pinot noir/spätburgunder, carignan/cariñena,
mourvèdre/monastrell, primitivo/zinfandel, pinot gris/pinot grigio, albariño/alvarinho, viura/macabeo,
moscato bianco/muscat, sauvignon/sauvignon blanc). Add a grape not in that list only if the atlas gives it a real role
(e.g. petit manseng, roussanne, grenache blanc, ugni blanc); keep each list ≤ 38 rows (memo.py splits a list longer than 26 rows into two sheets, A–M / N–Z).

## Output
Write valid JSON (UTF-8, no comments) to the file named in your task. Then reply with: the number of rows per sheet,
and every `doute` you raised. Do not edit any other file.
