"""Build the print/offline HTML from the atlas source.
Usage: build_print.py <atlas source> <print.css> <out.html> [--split]
--split applies the thematic splits defined in SPLITS (PDF version only)."""
import sys
import os
import copy
from bs4 import BeautifulSoup

src, css_path, out = sys.argv[1:4]
do_split = "--split" in sys.argv
raw = open(src, encoding="utf-8").read()
head, body = raw.split("</style>", 1)
head += "</style>"
css = open(css_path, encoding="utf-8").read()

soup = BeautifulSoup(body, "html.parser")

# Thematic splits: article id -> list of (title suffix, selector of blocks to move to a continuation card)
# A continuation card keeps the same chips and carries "(suite)" context in its title.
SPLITS = {
    "bordeaux": [
        ("rive gauche", ["Rive gauche (Médoc, Graves)"]),
        ("rive droite et appellations régionales", ["Rive droite (Libournais)", "Entre-Deux-Mers et appellations régionales"]),
    ],
}


def split_article(art, parts):
    """Move whole region groups (h4 + its list) of a card into continuation cards."""
    exam = art.select_one("p.exam")
    title = art.h3.get_text(strip=True)
    anchor = art
    for i, (suffix, groups) in enumerate(parts, 1):
        new = soup.new_tag("article", attrs={"class": "reg", "id": f"{art['id']}-{i}", "data-zone": art["data-zone"]})
        hdr = copy.copy(art.header)
        hdr.h3.string = f"{title} — {suffix}"
        new.append(hdr)
        for h4 in list(art.find_all("h4")):
            if h4.get_text(strip=True) in groups:
                ul = h4.find_next_sibling("ul")
                new.append(h4.extract()); new.append(ul.extract())
        anchor.insert_after(new)
        anchor = new
    # Overview card keeps the facts; the exam tip moves to the last card (it is about the left/right bank contrast)
    if exam:
        anchor.append(exam.extract())


if do_split:
    for aid, parts in SPLITS.items():
        art = soup.find("article", id=aid)
        if art:
            split_article(art, parts)
            art.h3.string = art.h3.get_text(strip=True) + " — vue d'ensemble"

# Short lists read better on one column
for ul in soup.select("ul.aoc"):
    if len(ul.find_all("li", recursive=False)) <= 2:
        ul["class"] = ul.get("class", []) + ["one"]

# Print-only cover table of contents
zones = {"fr": "France", "eu": "Europe", "nm": "Nouveau Monde"}
toc = soup.new_tag("nav", attrs={"class": "print-toc print-only"})
last = None
grp = None
for sec in soup.select("section.country"):
    z = sec["data-zone"]
    grp = soup.new_tag("div", attrs={"class": "grp"})
    if z != last:
        pz = soup.new_tag("div", attrs={"class": "pz"}); pz.string = zones[z]; grp.append(pz); last = z
    pc = soup.new_tag("div", attrs={"class": "pc"}); pc.string = sec["data-name"]; grp.append(pc)
    ul = soup.new_tag("ul")
    for a in sec.select("article.reg"):
        t = a.h3.get_text(strip=True).replace(" — vue d'ensemble", "")
        li = soup.new_tag("li"); li.string = t; ul.append(li)
    grp.append(ul)
    toc.append(grp)
soup.select_one("header.top").append(toc)

doc = ('<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
       '<style>[hidden]{display:none!important}body{margin:0}img{max-width:100%}</style>\n'
       + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'favicon_links.html'), encoding='utf-8').read()
       + head + "\n" + css + "\n</head>\n<body>\n" + str(soup) + "\n</body>\n</html>\n")
open(out, "w", encoding="utf-8").write(doc)
print("ok", out)
