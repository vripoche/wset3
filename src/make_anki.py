"""Build an Anki deck (.apkg) from the WSET 3 atlas HTML page."""
import sys
import re
import genanki
from bs4 import BeautifulSoup

src, out = sys.argv[1], sys.argv[2]
soup = BeautifulSoup(open(src, encoding="utf-8").read(), "html.parser")

ZONES = {"fr": "France", "eu": "Europe", "nm": "Nouveau Monde"}
ROOT = "WSET 3 Atlas"

CSS = """
.card{font-family:-apple-system,"Inter","Segoe UI",sans-serif;font-size:18px;line-height:1.5;
  color:#1D1E22;background:#F4F5F2;text-align:left;padding:8px 14px}
.ctx{font-family:ui-monospace,Menlo,monospace;font-size:12px;letter-spacing:.05em;text-transform:uppercase;color:#7A1E3B;margin-bottom:10px}
.q{font-size:22px;font-weight:700;line-height:1.25}
.a{margin-top:6px}
.a b{font-weight:600}
hr#answer{border:0;border-top:1px solid #D6D7D1;margin:16px 0}
.nightMode.card,.night_mode .card{color:#ECECEF;background:#1C1D23}
.nightMode .ctx,.night_mode .ctx{color:#E38AA4}
.nightMode hr#answer,.night_mode hr#answer{border-top-color:#2D2F37}
.lvl{font-family:ui-monospace,Menlo,monospace;font-size:13px;padding:1px 7px;border:1px solid #9A9CA3;border-radius:4px;white-space:nowrap}
.tr{font-style:italic;font-weight:400;opacity:.75}
.kz{font-weight:700;color:#7A1E3B}
.nightMode .kz,.night_mode .kz{color:#E38AA4}
"""

model = genanki.Model(
    1607392319,
    "WSET 3 Atlas",
    fields=[{"name": "Question"}, {"name": "Reponse"}, {"name": "Contexte"}, {"name": "Region"}, {"name": "Pays"}],
    templates=[{
        "name": "Carte",
        "qfmt": '<div class="ctx">{{Contexte}}</div><div class="q">{{Question}}</div>',
        "afmt": '<div class="ctx">{{Contexte}}</div><div class="q">{{Question}}</div><hr id="answer"><div class="a">{{Reponse}}</div>',
    }],
    css=CSS,
)

decks = {}
deck_ids = iter(range(2059400100, 2059400999))


def deck_for(zone, country):
    name = f"{ROOT}::France" if zone == "fr" else f"{ROOT}::{ZONES[zone]}::{country}"
    if name not in decks:
        decks[name] = genanki.Deck(next(deck_ids), name)
    return decks[name]


def inner(tag):
    return tag.decode_contents().strip()


def tagify(s):
    return re.sub(r"[^\w-]+", "_", s.lower()).strip("_")


count = {"champ": 0, "aoc": 0, "liste": 0, "examen": 0}
for sec in soup.select("section.country"):
    zone, country = sec["data-zone"], sec["data-name"]
    deck = deck_for(zone, country)
    for art in sec.select("article.reg"):
        region = art.h3.get_text(" ", strip=True)
        short = region.replace(" — vue d'ensemble", "")
        climates = [c.get_text(strip=True) for c in art.select(".cl")]
        lvl = art.select_one("header > .lvl")
        ctx = " · ".join([short, country] + ([lvl.get_text(strip=True)] if lvl else []) + climates[:2])
        tags = [tagify(ZONES[zone]), tagify(country), tagify(art["id"])]

        def add(kind, key, q, a, extra=()):
            deck.add_note(genanki.Note(
                model=model,
                fields=[q, a, ctx, short, country],
                tags=tags + [kind] + list(extra),
                guid=genanki.guid_for(art["id"], kind, key),
            ))
            count[kind] += 1

        # One card per fact line (Climat, Sols, Cépages…)
        for dt in art.select("dl > dt"):
            dd = dt.find_next_sibling("dd")
            label = dt.get_text(" ", strip=True)
            add("champ", label, f"{short} : {label.lower()} ?", inner(dd))

        # One card per appellation, or one per list when items have no "name — text" shape
        for ul in art.select("ul.aoc"):
            h4 = ul.find_previous_sibling("h4")
            listname = h4.get_text(" ", strip=True) if h4 else "Appellations"
            loose = []
            for li in ul.find_all("li", recursive=False):
                status = li.select_one(".lvl")
                status_html = f"<span class='lvl'>{status.get_text(strip=True)}</span><br>" if status else ""
                if status:
                    status.extract()
                html = inner(li)
                extra = ["cle"] if "key" in (li.get("class") or []) else []
                if " — " in html:
                    name_html, text = html.split(" — ", 1)
                    nsoup = BeautifulSoup(name_html, "html.parser")
                    shown = nsoup.get_text(" ", strip=True)
                    for t in nsoup.select(".tr"):
                        t.decompose()
                    name = nsoup.get_text(" ", strip=True)  # stable id: name without translation
                    star = "★ " if extra else ""
                    add("aoc", name, f"{star}{shown}<br><span style='font-size:16px;font-weight:400'>Statut et spécificités ?</span>", status_html + text, extra)
                else:
                    loose.append(f"<li>{status_html}{html}</li>")
            if loose:
                add("liste", listname, f"{short} : {listname.lower()} ?", "<ul>" + "".join(loose) + "</ul>")

        exam = art.select_one("p.exam")
        if exam:
            add("examen", "exam", f"{short} : quel raisonnement faut-il savoir expliquer ?", inner(exam))

pkg = genanki.Package(list(decks.values()))
pkg.write_to_file(out)
print("decks:", len(decks), "| notes:", sum(count.values()), count)
