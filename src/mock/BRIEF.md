# Brief: mock exams (examens blancs), WSET Level 3 short written answers, French

Four mock papers, each = 4 compulsory questions × 25 points = 100 points, to be sat in 1 h 30. One JSON file per paper
(`src/mock/exam1.json` …), rendered by `src/mock.py` into a paper (sujet) and a marking key (corrigé).

## Read first
- `/Volumes/Workspace/wset3/src/saq_BRIEF.md`: question schema, exam format, command words, one line per mark, content
  rules. **Everything in it applies**, except the output file (see below).
- `/Volumes/Workspace/wset3/README.md`, section "Content rules" (French only, SAT vocabulary, « fort en alcool », tannins
  « puissants », « frais » not « froid » for climate, FML, grape names lowercase, appellations keep capitals, book scope).
- Facts: `src/atlas.html` (primary), `src/emergency.html` (method sheet f00, toolkit sheets f01-f07, region sheets f08-f16, climate maps
  C1-C12), `src/memo/*.json`. Do not use facts outside the book's scope.
- Do **not** duplicate the kit's 30 practice questions (`src/saq.json`) nor the official WSET items: same topic is fine,
  same angle and wording is not. The official items to avoid copying: Rhône sud rosés/semi-carbonique/assemblage; pinot
  grigio vs pinot gris d'Alsace with two labels, large old oak, storage under cork; pinot noir in cool climates, Carneros
  and Central Otago, Hunter sémillon, FML in Russian River chardonnay; traditional method low-sugar grapes, autolysis, two
  ways to sweeten, two fortified muscats, decanting vintage port; cool vs warm Australian chardonnay, VSP, buttery/toasty
  techniques, premium French chardonnay + temperature, preserving an opened bottle.

## WSET's own blueprint (specification, Issue 2) — follow it
The specification's learning outcomes: LO1 vineyard and winery factors; LO2 still wines; LO3 sparkling; LO4 fortified;
LO5 advising customers, of which **only range 1** is tested in this section: selection/recommendation (style, quality,
customer preference, price, occasion, alternatives), storage (conditions, effects of poor storage), service (order,
temperatures, opening, decanting, glassware, preserving opened wine). **No faults, food pairing or health questions.**
- **Question 1 and Question 2:** still wines (LO2) with vineyard/winery factors (LO1).
- **Question 3:** still wines (LO1 + LO2) **plus** one service/recommendation part (LO5 range 1), about 5 points.
- **Question 4:** sparkling **and** fortified wines (LO3 + LO4) with LO1, **plus** one service part (LO5 range 1).

## Patterns that recur (use several in each paper)
- « Expliquez comment les facteurs naturels influencent le style / la qualité de … » (cause → raisin → vin).
- « Identifiez deux techniques … et la caractéristique que chacune donne au vin ».
- « Décrivez le vin sous les rubriques : douceur, corps, arômes, qualité attendue, aptitude au vieillissement », led by
  1-2 plain-text labels (`labels`). **At least one label-led question per paper.**
- Comparisons of two regions or two styles (say clearly which is wine A and which is wine B).
- « Pourquoi un producteur choisirait-il … ? » (training system, a winemaking step, blending).
- Grape-led questions across several regions.
- Price / value: « Expliquez pourquoi … est cher / bon marché » (site, yields, labour, oak, ageing, scale).
- Recommendation: « Recommandez une alternative de [pays] à [vin] et justifiez » ; serving temperature, decanting,
  glass, storage, preserving an opened bottle.
- Parts of 2-12 points, 3-5 parts per question, totals exactly 25.

## Fields
Same as saq.json, plus at file level `{"exam": N, "questions": [4 questions]}`. Ids `e{N}q1` … `e{N}q4`.
`freq`: 1 only for an item modelled on an official WSET example (avoid here); 2 = recurrent (evidence: candidate reports
or several prep banks); 3 = programme classic. `source`: one honest line on why this topic is in the paper (e.g.
« Thème récurrent : l'Italie revient dans les rapports de candidats ; plan de l'épreuve WSET : question 1 = vins
tranquilles »). The paper hides titles and sources; the marking key shows them.
Optional per part: `"lines"` = answer lines printed on paper (default ≈ 1.5 × points).

## Check before you reply
`cd /Volumes/Workspace/wset3/src && python3 mock.py questions.html mock <your scratch dir>` must print your paper's line
(it asserts 4 questions and 25 points each). Re-read every answer line against the atlas. Write only your own file.
Reply: the 4 questions (title, split, blueprint slot), facts you used that are not in the atlas, doubts.
