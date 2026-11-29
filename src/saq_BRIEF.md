# Brief: short-answer practice questions (WSET Level 3, French)

You write DATA only: questions with their model answers, as JSON. A script (`src/saq.py`) renders them in the module
« Questions courtes » (`src/questions.html`). The reader is a French candidate preparing the WSET Level 3 theory exam,
paper 2 (questions à réponse courte). Quality over quantity: each question must be one an examiner could really set.

## Sources and rules (read first)
- `/Volumes/Workspace/wset3/README.md`, section "Content rules": follow it strictly (French only, SAT vocabulary,
  « fort en alcool », tannins « puissants », climate words océanique / continental / semi-continental / méditerranéen,
  cool = « frais » never « froid », FML, grape names lowercase in running text, appellations keep capitals, book scope:
  « Comprendre le vin : expliquer le style et la qualité »).
- `/Volumes/Workspace/wset3/src/atlas.html` (reviewed atlas, primary source of facts) and
  `/Volumes/Workspace/wset3/src/emergency.html` (method sheet f00, toolkit sheets f01–f07: the cause → grape → wine chain, how to answer
  « expliquez »; region sheets f08–f16) plus `/Volumes/Workspace/wset3/src/questions.json` (the kit's 180 drill
  questions: do not duplicate them, go one level up: full exam questions).
- Do not copy the WSET student guide's text or model answers: write your own wording.

## Exam format to imitate
- One question = 25 points, split in 2–4 parts (« Partie 1 », « Partie 2 a/b/c »), sometimes with a short context
  paragraph and sometimes a wine label. Typical splits: 10 + 15, 6 + 7 + 7 + 5, 5 + 5 + 5 + 10.
- Command words decide the answer: « Citez / Identifiez / Nommez » = the fact only; « Décrivez » = characteristics;
  « Expliquez » = cause → effect on the grape → effect on the wine (SAT words); « Comparez » = both sides, point by
  point. A part worth n points needs n distinct correct ideas.
- Mix in every question: natural factor or vineyard practice + winemaking + resulting style, as the real paper does.

## JSON schema
```json
{"questions": [{
  "id": "q01",                       // q01, q02… in the order given in your task
  "title": "Moselle : les meilleurs sites",   // ≤ 60 chars, names the topic
  "themes": ["eu", "viti"],          // 1–3 of: viti, vini, fr, eu, nm, eff, doux, serv
  "freq": 2,                         // 1 = sujet type publié par le WSET, 2 = tombe souvent (evidence), 3 = classique
  "source": "Signalé dans … (forums, rapports d'examinateurs)",  // ≤ 120 chars, honest; "" for freq 3
  "intro": "",                       // optional context paragraph, ≤ 300 chars
  "labels": [],                      // optional, 0-2 wine labels shown beside the question, e.g.
                                     //   [{"cap": "Vin A", "l1": "Riesling", "l2": ["Spätlese", "Mosel"], "l3": ["2019", "8 % vol"]}]
                                     //   plain text only: never a real producer name, brand or logo
  "parts": [{
    "n": "1",                        // "1", "2 a", "2 b"…
    "q": "Expliquez comment …",      // the question as printed, with its command word
    "pts": 5,
    "a": ["… one line per mark …"],  // exactly pts lines, or more when several answers are valid (the page then shows
                                     //   "5 idées parmi 8"); each line = ONE markable idea, ≤ 140 chars, linked to the
                                     //   question (« donc », « → »); for « expliquez », chain cause → raisin → vin
    "alt": "",                       // optional: other acceptable answers, ≤ 200 chars
    "tip": ""                        // optional: what loses points on this part, ≤ 160 chars
  }]
}]}
```
Formatting inside strings: `<b>…</b>` and `<i>…</i>` allowed, nothing else. Totals must be 25 points per question.

## Output
Write valid JSON (UTF-8) to the file named in your task. Then reply with: the list of questions (id, title, split),
and anything you are unsure of (facts not in the atlas). Do not edit any other file.
