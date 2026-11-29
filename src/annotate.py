"""Apply status badges, key items, country systems and translations to the atlas source.
Usage: annotate.py <in.html> <annotations.txt> <glossary.txt> <out.html> [grapes.txt]"""
import sys
import re
from bs4 import BeautifulSoup, NavigableString

src, annot_path, gloss_path, out = sys.argv[1:5]
cep_path = sys.argv[5] if len(sys.argv) > 5 else None
raw = open(src, encoding="utf-8").read()
head, body = raw.split("</style>", 1)

# Prädikat line rewritten by hand: each level with its translation
OLD_PRAD = ("Kabinett (léger, souvent avec un peu de sucre) · Spätlese (vendange tardive) · Auslese (grappes sélectionnées, parfois botrytisées) · "
            "Beerenauslese (BA, baies botrytisées) · Trockenbeerenauslese (TBA, baies botrytisées et ratatinées) · Eiswein (raisins gelés sur pied, pressés gelés).")
NEW_PRAD = ('Kabinett <span class="tr">(« cabinet »)</span> : le plus léger, souvent avec un peu de sucre · '
            'Spätlese <span class="tr">(« vendange tardive »)</span> · '
            'Auslese <span class="tr">(« sélection »)</span> : grappes choisies, parfois botrytisées · '
            'Beerenauslese, BA <span class="tr">(« sélection de baies »)</span> : baies botrytisées · '
            'Trockenbeerenauslese, TBA <span class="tr">(« sélection de baies desséchées »)</span> : baies botrytisées et ratatinées · '
            'Eiswein <span class="tr">(« vin de glace »)</span> : raisins gelés sur pied, pressés gelés.')
body = body.replace(OLD_PRAD, NEW_PRAD)

soup = BeautifulSoup(body, "html.parser")
missing = []


def frag(html):
    return BeautifulSoup(html, "html.parser")


# ---------- annotations ----------
sec = art = None
intros = {}
for line in open(annot_path, encoding="utf-8"):
    line = line.rstrip("\n")
    if not line.strip() or line.startswith("# "):
        continue
    if line.startswith("## "):
        sec = soup.find("section", id=line[3:].strip())
        assert sec, line
        intros[sec["id"]] = []
        continue
    if line.startswith("= "):
        intros[sec["id"]].append(line[2:])
        continue
    if line.startswith("@"):
        aid, badge = [x.strip() for x in line[1:].split("|", 1)]
        art = soup.find("article", id=aid)
        assert art, aid
        span = soup.new_tag("span", attrs={"class": "lvl"}); span.string = badge
        art.header.h3.insert_after(span)
        continue
    if line.startswith("& "):
        aid2, text, badge = [x.strip() for x in line[2:].split("|")]
        a2 = soup.find("article", id=aid2)
        assert a2, aid2
        done = False
        for node in a2.find_all(string=True):
            if node.find_parent(["h3", "dt", "h4"]) or node.find_parent(class_=["lvl", "cl", "tr"]):
                continue
            i = str(node).find(text)
            if i < 0:
                continue
            span = soup.new_tag("span", attrs={"class": "lvl"}); span.string = badge
            t = str(node)
            if node.parent.name in ("b", "strong") and i + len(text) == len(t):
                node.parent.insert_after(span); node.parent.insert_after(" ")
            else:
                node.replace_with(NavigableString(t[:i + len(text)]), " ", span, NavigableString(t[i + len(text):]))
            done = True
            break
        if not done:
            missing.append(("&", aid2, text))
        continue
    if line.startswith("~ "):
        text = line[2:].strip()
        done = False
        for node in art.find_all(string=True):
            if done or node.find_parent(["h3", "dt", "h4"]) or node.find_parent(class_=["lvl", "cl", "tr", "kz"]):
                continue
            i = node.find(text)
            if i < 0:
                continue
            before, after = node[:i], node[i + len(text):]
            strong = soup.new_tag("strong", attrs={"class": "kz"}); strong.string = text
            node.replace_with(before, strong, after) if hasattr(node, "replace_with") else None
            done = True
        if not done:
            missing.append(("~", art["id"], text))
        continue
    if line.startswith("+ "):
        label, html = [x.strip() for x in line[2:].split("|", 1)]
        dl = art.find("dl")
        if dl is None:
            dl = soup.new_tag("dl"); art.header.insert_after(dl)
        dt = soup.new_tag("dt"); dt.string = label
        dd = soup.new_tag("dd"); dd.append(frag(html))
        dl.append(dt); dl.append(dd)
        art["class"] = art.get("class", []) + []
        continue
    # list item
    parts = [x.strip() for x in line.split("|")]
    name, badge = parts[0], parts[1]
    key = len(parts) > 2 and parts[2] == "*"
    li = next((l for l in art.select("ul.aoc > li") if l.b and l.b.get_text(strip=True) == name), None)
    if li is None:
        missing.append(("li", art["id"], name)); continue
    span = soup.new_tag("span", attrs={"class": "lvl"}); span.string = badge
    li.b.insert_after(span)
    li.b.insert_after(" ")
    if key:
        li["class"] = li.get("class", []) + ["key"]

# Replace section intros
for sid, paras in intros.items():
    if not paras:
        continue
    s = soup.find("section", id=sid)
    for p in s.select(":scope > p.intro"):
        p.decompose()
    anchor = s.h2
    for i, html in enumerate(paras):
        p = soup.new_tag("p", attrs={"class": "intro sys" if "Système" in html or "Vieillissement" in html or "appellations du programme" in html else "intro"})
        p.append(frag(html))
        anchor.insert_after(p); anchor = p

# ---------- main grape varieties in bold ----------
cep_missing = []
if cep_path:
    for line in open(cep_path, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        aid, grapes = [x.strip() for x in line.split("|", 1)]
        a = soup.find("article", id=aid)
        assert a, aid
        cep_dd = [dt.find_next_sibling("dd") for dt in a.select("dl > dt") if dt.get_text(strip=True).lower().startswith("cépage")]
        for g in [x.strip() for x in grapes.split(";")]:
            pat = re.compile(rf"(?<![\w]){re.escape(g)}(?![\w])")
            done = False
            for scope in cep_dd + [a]:
                for node in list(scope.find_all(string=True)):
                    if node.find_parent(["h3", "dt", "h4"]) or node.find_parent(class_=["lvl", "cl", "tr", "cep"]):
                        continue
                    m = pat.search(str(node))
                    if m:
                        t = str(node)
                        st = soup.new_tag("strong", attrs={"class": "cep"}); st.string = m.group(0)
                        node.replace_with(NavigableString(t[:m.start()]), st, NavigableString(t[m.end():]))
                        done = True; break
                if done:
                    break
            if not done:
                cep_missing.append((aid, g))
print("cépages missing:", cep_missing)

# ---------- glossary ----------
gloss = []
for line in open(gloss_path, encoding="utf-8"):
    m = re.match(r"\[([\w#-]+)\]\s+(!?)(.+?)\s+=>\s+(.+)$", line.strip())
    if m:
        gloss.append((m.group(1), m.group(2) == "!", m.group(3), m.group(4)))

LETTER = r"A-Za-zÀ-ÖØ-öø-ÿŐőŰű'"
inserted = 0
unused = []


def plain(t):
    return re.sub(r"[«»]", "", t).split(",")[0].split(":")[0].strip().lower()


for sid, force, term, tr in gloss:
    sid, _, only = sid.partition("#")
    s = soup.find("section", id=sid)
    pat = re.compile(rf"(?<![{LETTER}]){re.escape(term)}(?![{LETTER}])")
    used = False
    for a in s.select("article.reg"):
        if only and a["id"] != only:
            continue
        done = False
        for node in list(a.find_all(string=True)):
            if done:
                break
            if node.find_parent(["h3", "dt", "h4"]) or node.find_parent(class_=["lvl", "cl", "tr"]):
                continue
            txt = str(node)
            for m in pat.finditer(txt):
                before, rest = txt[:m.end()], txt[m.end():]
                prev = txt[:m.start()].rstrip()[-1:]
                nxt = node.next_sibling
                if nxt is None and node.parent is not None and node.parent.name in ("strong", "b"):
                    nxt = node.parent.next_sibling  # term closes a bold element: look just after it
                if not rest.strip() and nxt is not None and getattr(nxt, "get", None) and "tr" in (nxt.get("class") or []):
                    done = True; break          # already translated by hand
                if prev in ("«", "«"):
                    done = True; break          # quoted term: explained in the text
                if not rest.strip() and isinstance(nxt, NavigableString) and str(nxt).lstrip().startswith("("):
                    # term ends its element (ex. bold grape) and a parenthesis follows: merge into it
                    inner = str(nxt).lstrip()[1:]
                    if plain(tr) and plain(tr) in inner.split(")")[0].lower():
                        done = True; break
                    span = soup.new_tag("span", attrs={"class": "tr"}); span.string = tr
                    nxt.replace_with(NavigableString(" ("), span, NavigableString(" ; " + inner))
                    inserted += 1; done = True; used = True
                    break
                span = soup.new_tag("span", attrs={"class": "tr"})
                if prev == "(":                 # term opens a parenthesis: "(term = « tr »"
                    span.string = f"= {tr}"
                    node.replace_with(NavigableString(before), " ", span, NavigableString(rest))
                elif rest.lstrip().startswith("("):   # merge into the existing parenthesis
                    inner = rest.lstrip()[1:]
                    if plain(tr) and plain(tr) in inner.split(")")[0].lower():
                        done = True; break      # parenthesis already gives the translation
                    span.string = tr
                    node.replace_with(NavigableString(before + " ("), span, NavigableString(" ; " + inner))
                else:
                    span.string = f"({tr})"
                    node.replace_with(NavigableString(before), " ", span, NavigableString(rest))
                inserted += 1; done = True; used = True
                break
    if not used:
        # name only in a card title: show the translation next to the title
        for a in s.select("article.reg"):
            if pat.search(a.h3.get_text()):
                span = soup.new_tag("span", attrs={"class": "tr"}); span.string = f"({tr})"
                a.h3.insert_after(span); used = True
                break
    if not used:
        unused.append(term)
print("unused:", unused)

# ---------- one sentence per line ----------
# Break after ". " when a new sentence starts (capital letter), except after abbreviations.
SENT = re.compile(r"(?<!\bex)(?<!\bSt)(?<!\bSta)(?<!\bvol)(?<!\benv)(?<!\bcf)(?<!\bMt)\. (?=[A-ZÀ-ÖØ-Þ«])")
breaks = 0
for el in soup.select("main dd, ul.aoc > li, article.reg dd li"):
    for node in list(el.find_all(string=True, recursive=False)):
        t = str(node)
        parts = SENT.split(t)
        if len(parts) < 2:
            continue
        new = []
        for k, part in enumerate(parts):
            if k < len(parts) - 1:
                new.append(NavigableString(part + "."))
                new.append(soup.new_tag("br"))
                breaks += 1
            else:
                new.append(NavigableString(part))
        node.replace_with(*new)
print("line breaks:", breaks)

# ---------- grape names in lowercase, as in the WSET book ----------
GRAPES = ["Cabernets", "Pinots", "Muscats", "Cabernet Sauvignon", "Cabernet Franc", "Sauvignon blanc", "Chenin blanc", "Pinot noir", "Pinot gris", "Pinot grigio", "Pinot nero",
          "Pinot blanc", "Grenache blanc", "Chenin", "Grüner Veltliner", "Touriga Nacional", "Touriga Franca", "Tinta Roriz", "Tinta Barroca", "Tinto Cão",
          "Alicante Bouschet", "Petit Verdot", "Petit Manseng", "Gros Manseng", "Ugni blanc", "Melon blanc", "Muscat Ottonel", "Sárga muskotály",
          "Pedro Ximénez", "Nero d'Avola", "Müller-Thurgau", "Saint-Laurent", "Xarel·lo",
          "Cabernet", "Sauvignon", "Merlot", "Malbec", "Côt", "Carmenère", "Muscadelle", "Sémillon", "Chardonnay", "Riesling", "Gewurztraminer",
          "Sylvaner", "Silvaner", "Muscat", "Auxerrois", "Gamay", "Aligoté", "Syrah", "Shiraz", "Viognier", "Marsanne", "Roussanne", "Grenache",
          "Mourvèdre", "Cinsault", "Carignan", "Clairette", "Bourboulenc", "Picpoul", "Grolleau", "Tannat", "Colombard", "Spätburgunder", "Dornfelder",
          "Welschriesling", "Zweigelt", "Blaufränkisch", "Furmint", "Hárslevelű", "Xinomavro", "Agiorgitiko", "Assyrtiko", "Glera", "Garganega",
          "Corvina", "Trebbiano", "Malvasia", "Grechetto", "Verdicchio", "Montepulciano", "Sangiovese", "Nebbiolo", "Barbera", "Dolcetto", "Cortese",
          "Moscato", "Aglianico", "Fiano", "Greco", "Primitivo", "Negroamaro", "Tempranillo", "Garnacha", "Graciano", "Mazuelo", "Viura", "Macabeo",
          "Parellada", "Verdejo", "Mencía", "Albariño", "Airén", "Monastrell", "Palomino", "Moscatel", "Alvarinho", "Loureiro", "Arinto", "Baga",
          "Alfrocheiro", "Jaen", "Aragonês", "Trincadeira", "Zinfandel", "Bonarda", "Torrontés Riojano", "Torrontés", "Pinotage", "Vidal", "Cariñena", "Melon"]
GPAT = re.compile(r"(?<![\w'])(" + "|".join(re.escape(g) for g in sorted(GRAPES, key=len, reverse=True)) + r")(?![\w])")
# only a real place name (capital) after the linking word: "Muscat de Beaumes-de-Venise" stays, "chardonnay de style bourguignon" is lowered
APPELLATION_AFTER = re.compile(r"^ ((d'|d’|di |del |delle |dei |de )[A-ZÀ-Ý]|\(Aragon\))")
lowered = 0


def sentence_start(node, start):
    """True when the match begins a sentence: block start, after a <br>, or after . ! ?"""
    before = str(node)[:start]
    if before.strip():
        return before.rstrip()[-1:] in ".!?"
    el = node
    while el is not None:
        prev = el.previous_sibling
        while prev is not None:
            if getattr(prev, "name", None) == "br":
                return True
            txt = prev.get_text() if hasattr(prev, "get_text") else str(prev)
            if txt.strip():
                return txt.rstrip()[-1:] in ".!?"
            prev = prev.previous_sibling
        el = el.parent
        if el is None or el.name in ("dd", "li", "p", "td", "article", "section"):
            return True
    return True


for node in list(soup.select_one("body") .find_all(string=True) if soup.select_one("body") else soup.find_all(string=True)):
    if node.find_parent(["h1", "h2", "h3", "h4", "th", "script", "style", "title"]) or node.find_parent(class_=["lvl", "cl"]):
        continue
    if not node.find_parent("main") and not node.find_parent("article"):
        continue
    nb = node.find_parent("b")
    if nb is not None and nb.parent is not None and nb.parent.name == "li" and nb.parent.parent is not None and "aoc" in (nb.parent.parent.get("class") or []):
        continue  # list item names are appellation or style names (Verdicchio dei Castelli di Jesi, Pedro Ximénez)
    t = str(node)
    buf, last, changed = [], 0, False
    for m in GPAT.finditer(t):
        g = m.group(1)
        rest = t[m.end():]
        if APPELLATION_AFTER.match(rest):
            continue
        if t[max(0, m.start() - 3):m.start()] == "di ":
            continue
        if g == "Cariñena" and (t[max(0, m.start() - 11):m.start()] == "Calatayud, " or
                                (node.find_parent("article") is not None and node.find_parent("article").get("id") == "navarre-aragon")):
            continue  # the DO, not the grape
        low = g.lower()
        # grape names always in lowercase, as in the book, even at the start of a line
        buf.append(t[last:m.start()]); buf.append(low); last = m.end(); changed = True; lowered += 1
    if changed:
        buf.append(t[last:])
        node.replace_with(NavigableString("".join(buf)))
print("grapes lowercased:", lowered)

# ---------- styles ----------
EXTRA = """
.lvl{font-family:var(--f-mono);font-size:10.5px;letter-spacing:.03em;padding:1px 7px;border:1px solid var(--line);border-radius:4px;color:var(--muted);white-space:nowrap;vertical-align:1px}
article.reg>header .lvl{color:var(--ink);border-color:var(--muted)}
ul.aoc .lvl{white-space:normal;-webkit-box-decoration-break:clone;box-decoration-break:clone}
ul.aoc li>b{font-weight:500}
ol.steps{margin:4px 0 6px;padding-left:22px;display:grid;gap:3px}
ul.aoc li.key{border-left-color:var(--wine)}
ul.aoc li.key>b{font-weight:750;color:var(--wine)}
ul.aoc li.key>b::before{content:"★ ";font-size:.85em}
strong.kz{font-weight:700;color:var(--wine)}
strong.cep{font-weight:700;color:var(--ink)}
.tk{font-family:var(--f-mono);font-size:10.5px;font-weight:600;letter-spacing:.02em;padding:0 6px;border:1.5px solid currentColor;border-radius:3px;white-space:nowrap;display:inline-block;line-height:1.5}
.tk.red{color:var(--mar)} .tk.bio{color:var(--alt)} .tk.oxy{color:var(--med)} .tk.sec{color:var(--cont)}
.col{display:inline-flex;align-items:center;gap:5px;font-size:12.5px;color:var(--muted);white-space:nowrap}
.col::before{content:"";width:11px;height:11px;border-radius:50%;background:var(--wc);border:1px solid var(--line);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.tr{font-style:italic;font-weight:400;color:var(--muted)}
section.primer{margin-bottom:34px}
section.primer>h2{font-family:var(--f-head);font-stretch:80%;font-weight:800;font-size:30px;margin:10px 0 6px}
section.primer>p.intro{color:var(--muted);max-width:80ch;margin:0 0 10px}
.tablewrap{overflow-x:auto;margin-top:12px}
table.sys{border-collapse:collapse;width:100%;min-width:640px;font-size:14px;background:var(--surface);border:1px solid var(--line)}
table.sys th,table.sys td{text-align:left;vertical-align:top;padding:7px 10px;border-bottom:1px solid var(--line)}
table.sys th{font-family:var(--f-mono);font-size:11px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:500}
table.sys td:first-child{font-weight:600;white-space:nowrap}
table.sys tr.grp td{font-family:var(--f-mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--wine);background:var(--wine-soft);font-weight:500}
p.intro.sys{color:var(--ink);background:var(--surface);border:1px dashed var(--line);border-radius:8px;padding:8px 12px}
"""
head = head + EXTRA + "</style>"
# legend: explain the new marks
legend_old = '<span>· Le mode révision floute les réponses : cliquez pour les révéler.</span>'
legend_new = ('<span><b style="color:var(--wine)">★ Gras bordeaux</b> = zone ou appellation clé · '
              '<b>Gras noir</b> = cépage principal · <span class="lvl">AOC · communale</span> = statut officiel (terme du pays · niveau) (en France, AOC = AOP) · <span class="tr">(« traduction »)</span> · Élevage : <span class="tk red">Réductif</span> <span class="tk bio">Biologique</span> <span class="tk oxy">Oxydatif</span> <span class="tk sec">Raisins séchés</span></span>'
              + legend_old)
html = str(soup).replace(legend_old, legend_new, 1)
open(out, "w", encoding="utf-8").write(head + html)
print("glossary insertions:", inserted)
print("missing:", missing)
