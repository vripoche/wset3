"""Render the short-answer practice questions (saq.json) into questions.html, idempotently.
saq.json: {"questions": [{id, title, themes:[code], freq:1|2|3, source, intro, label, parts:[{n, q, pts, a:[...], alt, tip}]}]}
  freq 1 = modelled on a sample paper published by WSET, 2 = repeated across prep question banks, 3 = programme classic.
  a = one line per mark (1 point = 1 idée) ; when len(a) > pts, the candidate needs any pts of them.
  labels (optional) = plain text wine labels [{cap, l1, l2:[lines], l3:[left, right]}] — no producer names or logos.
Usage: saq.py <questions.html> <saq.json>"""
import html
import json
import re
import sys

e = html.escape
THEMES = {'viti': 'Viticulture', 'vini': 'Vinification', 'fr': 'France', 'eu': 'Europe', 'nm': 'Nouveau Monde',
          'eff': 'Effervescents', 'doux': 'Liquoreux et mutés', 'serv': 'Étiquette et service'}
FREQ = {1: ('f1', 'Officielle WSET'), 2: ('f2', 'Récurrente'), 3: ('f3', 'Classique')}
FTIP = {1: 'Reprise d\'un exemple de question publié par le WSET', 2: 'Non officielle : thème qui revient dans les banques d\'entraînement',
        3: 'Non officielle : classique du programme'}
FCHIP = {1: 'Officielles WSET', 2: 'Récurrentes', 3: 'Classiques'}


def rich(t):
    """escape, but keep <b>, <i> and <br> written in the JSON"""
    t = e(t)
    return re.sub(r'&lt;(/?)(b|i|br)&gt;', r'<\1\2>', t)


def label(lb):
    l2 = ''.join(f'<div class="l2">{rich(x)}</div>' for x in lb.get('l2', []))
    l3 = ''.join(f'<span>{rich(x)}</span>' for x in lb.get('l3', []))
    cap = f'<figcaption>{rich(lb["cap"])}</figcaption>' if lb.get('cap') else ''
    return (f'<figure class="lab">{cap}<div class="label" role="img" aria-label="Étiquette">'
            f'<div class="l1">{rich(lb["l1"])}</div>{l2}<div class="l3">{l3}</div></div></figure>')


def labels(q):
    ls = q.get('labels') or ([q['label']] if q.get('label') else [])
    return f'<div class="labels">{"".join(label(x) for x in ls)}</div>' if ls else ''


def part(p):
    n, pts, a = p['n'], p['pts'], p['a']
    head = f'Corrigé · {pts} point{"s" if pts > 1 else ""}' + (f' · {pts} idées parmi {len(a)}' if len(a) > pts else '')
    alt = f'<p class="alt">{rich(p["alt"])}</p>' if p.get('alt') else ''
    tip = f'<p class="tip"><b>Ce qui fait perdre des points :</b> {rich(p["tip"])}</p>' if p.get('tip') else ''
    lis = ''.join(f'<li>{rich(x)}</li>' for x in a)
    return (f'<div class="part"><div class="pq"><span class="pn">{e(n)}</span><span class="tx">{rich(p["q"])}</span>'
            f'<span class="pts">{pts} pts</span></div>'
            f'<div class="ans"><div class="ah">{head}</div><ol>{lis}</ol>{alt}{tip}</div></div>')


def card(k, q):
    fc, fl = FREQ[q['freq']]
    th = ''.join(f'<span class="th">{THEMES[t]}</span>' for t in q['themes'])
    total = sum(p['pts'] for p in q['parts'])
    src = f'<p class="src">{rich(q["source"])}</p>' if q.get('source') else ''
    intro = f'<p class="intro">{rich(q["intro"])}</p>' if q.get('intro') else ''
    return (f'<section class="fiche saq" id="{q["id"]}" data-t="{" ".join(q["themes"])}" data-f="{q["freq"]}">\n'
            f'<div class="fh"><span class="n">{k:02d}</span><h2>{rich(q["title"])}</h2>'
            f'<span class="meta"><span class="fq {fc}" title="{e(FTIP[q["freq"]])}">{fl}</span>{th}<span class="tot">{total} pts</span></span></div>\n'
            f'{src}{labels(q)}{intro}{"".join(part(p) for p in q["parts"])}\n</section>\n')


def main():
    page, data = sys.argv[1:3]
    t = open(page, encoding='utf-8').read()
    qs = json.load(open(data, encoding='utf-8'))['questions']
    cards = ''.join(card(k, q) for k, q in enumerate(qs, 1))
    t = re.sub(r'<!-- saq:start -->.*?<!-- saq:end -->', lambda m: '<!-- saq:start -->\n' + cards + '<!-- saq:end -->', t, flags=re.S)
    nav = ''.join(f'<a class="{FREQ[q["freq"]][0]}" href="#{q["id"]}">{k:02d}</a>' for k, q in enumerate(qs, 1))
    t = re.sub(r'<!-- saq:nav -->.*?(?=</div>)', lambda m: '<!-- saq:nav -->' + nav, t, count=1, flags=re.S)
    used = [k for k in THEMES if any(k in q['themes'] for q in qs)]
    chips = ('<span class="lbl">Thème</span><button type="button" class="chip" data-t="all" aria-pressed="true">Tous</button>' +
             ''.join(f'<button type="button" class="chip" data-t="{k}" aria-pressed="false">{THEMES[k]}</button>' for k in used))
    t = re.sub(r'<!-- saq:chips -->.*?(?=<button type="button" class="tog")', lambda m: '<!-- saq:chips -->' + chips, t, count=1, flags=re.S)
    n1 = sum(q['freq'] == 1 for q in qs)
    fchips = ('<span class="lbl">Origine</span><button type="button" class="chip" data-f="all" aria-pressed="true">Toutes</button>' +
              ''.join(f'<button type="button" class="chip fc{k}" data-f="{k}" aria-pressed="false" title="{e(FTIP[k])}">{FCHIP[k]} ({sum(q["freq"] == k for q in qs)})</button>'
                      for k in (1, 2, 3) if any(q['freq'] == k for q in qs)))
    t = re.sub(r'<!-- saq:freq -->.*?(?=</div>)', lambda m: '<!-- saq:freq -->' + fchips, t, count=1, flags=re.S)
    lede = (f'{len(qs)} questions d\'examen de 25 points, en plusieurs parties comme le jour J, avec le corrigé point par point. '
            f'En tête, les <b>{n1} questions officielles WSET</b> : reprises, traduites et reformulées, des exemples de questions publiés par le WSET '
            f'(épreuve type, spécification du niveau 3, guide d\'étude). Puis les questions <b>récurrentes</b> des banques d\'entraînement et les '
            f'<b>classiques</b> du programme, non officielles (le WSET ne publie pas ses annales). Le filtre « Officielles WSET » ne garde que les premières. '
            f'Le corrigé est flou : écrivez votre réponse, puis cliquez dessus pour la vérifier. Un point par idée juste et reliée à la question.')
    t = re.sub(r'<!-- saq:lede -->.*?(?=</p>)', lambda m: '<!-- saq:lede -->' + lede, t, count=1, flags=re.S)
    open(page, 'w', encoding='utf-8').write(t)
    print(f'saq: {len(qs)} questions, {sum(sum(p["pts"] for p in q["parts"]) for q in qs)} points')


if __name__ == '__main__':
    main()
