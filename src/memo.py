"""Render the memo sheets (terroirs + cépages) into the Emergency Kit.
Reads src/memo/{fr,eu,nm,grapes}.json (schema: src/memo/BRIEF.md) and writes, idempotently, into emergency.html:
  - the CSS between /* memo:css */ markers,
  - the sheets between <!-- memo:start --> / <!-- memo:end --> (after sheet 20),
  - the nav links between <!-- memo:nav --> markers.
Usage: memo.py <emergency.html>"""
import html
import json
import os
import re
import sys

GRAPE_MAX = 26  # rows that fit one A4 grape sheet; longer lists are split in two
D = os.environ.get('MEMO_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'memo')
e = html.escape

# ---------- icons (16x16, stroke = currentColor) ----------
SYM = {
    'alt': '<path d="M1 14 6 5l3 5 2-3 4 7Z" fill="currentColor" fill-opacity=".18"/><path d="M1 14 6 5l3 5 2-3 4 7Z"/><path d="m4.6 7.5 1.4 1 1.3-1"/>',
    'mer': '<path d="M1 6c2-2 3 2 5 0s3 2 5 0 3 2 4 0M1 10c2-2 3 2 5 0s3 2 5 0 3 2 4 0"/>',
    'courant': '<path d="M1 9c2-2 3 2 5 0s3 2 5 0"/><path d="M10 4h5m-2-2 2 2-2 2"/><path d="M3 2v4M1.3 3l3.4 2M1.3 5l3.4-2"/>',
    'brouillard': '<path d="M2 5h9M5 8h9M2 11h10M6 14h6"/>',
    'fleuve': '<path d="M4 1c4 3-3 6 1 9s-1 5 1 5M9 1c4 3-3 6 1 9s-1 5 1 5"/>',
    'lac': '<ellipse cx="8" cy="9" rx="6.5" ry="4" fill="currentColor" fill-opacity=".18"/><path d="M4.5 9h3m1 1.5h3"/>',
    'vent': '<path d="M1 6h9a2 2 0 1 0-2-2M1 9.5h12a2 2 0 1 1-2 2M1 13h6"/>',
    'ombre': '<path d="M7 15 11 7l4 8Z" fill="currentColor" fill-opacity=".18"/><path d="M7 15 11 7l4 8"/><path d="M2.5 8a2 2 0 0 1 1-3.7 2.6 2.6 0 0 1 5 .6 1.6 1.6 0 0 1-.3 3.1Z"/><path d="M3 11v2m2.5-2v2" stroke-dasharray="1 1.4"/>',
    'diurne': '<circle cx="5.5" cy="8" r="3"/><path d="M5.5 1.5v1.5M5.5 13v1.5M0.8 8h1.2M2.2 4.7l.9.9M2.2 11.3l.9-.9"/><path d="M12.5 4.5a3.6 3.6 0 1 0 2.5 6.3 3 3 0 0 1-2.5-6.3Z" fill="currentColor" fill-opacity=".25"/>',
    'sec': '<circle cx="8" cy="8" r="3.2" fill="currentColor" fill-opacity=".2"/><path d="M8 1v2m0 10v2M1 8h2m10 0h2M3 3l1.4 1.4m7.2 7.2L13 13M3 13l1.4-1.4m7.2-7.2L13 3"/>',
    'pluie': '<path d="M4 9a2.6 2.6 0 0 1 .5-5.1 3.4 3.4 0 0 1 6.5.8A2.2 2.2 0 0 1 11.5 9Z"/><path d="m5 11-1 3m4-3-1 3m4-3-1 3"/>',
    'cru': '<path d="M2.5 12 1.5 4.5l3.8 2.8L8 2.5l2.7 4.8 3.8-2.8-1 7.5Z" fill="currentColor" fill-opacity=".35"/><path d="M2.5 12 1.5 4.5l3.8 2.8L8 2.5l2.7 4.8 3.8-2.8-1 7.5Z"/><path d="M2.5 14.2h11"/>',
    # relief, 24x14 viewBox handled separately
}
REL = {
    'plaine': '<path d="M1 11h22"/><path d="M1 11h22v2H1Z" fill="currentColor" fill-opacity=".15" stroke="none"/>',
    'croupes': '<path d="M1 11c3-4 5-4 7 0 2-4 4-4 6 0 2-4 5-4 8 0" fill="currentColor" fill-opacity=".15"/>',
    'coteaux': '<path d="M1 12C8 12 12 4 23 3v9Z" fill="currentColor" fill-opacity=".15"/><path d="M1 12C8 12 12 4 23 3"/>',
    'pentes': '<path d="M3 13 14 1h9v12Z" fill="currentColor" fill-opacity=".15"/><path d="M3 13 14 1h9"/>',
    'terrasses': '<path d="M1 13h5v-3h5V7h5V4h5V1" /><path d="M1 13h5v-3h5V7h5V4h5V1h2v12Z" fill="currentColor" fill-opacity=".15" stroke="none"/>',
    'plateau': '<path d="M1 13 6 4h17v9Z" fill="currentColor" fill-opacity=".15"/><path d="M1 13 6 4h17"/>',
    'vallee': '<path d="M1 2c5 0 7 10 11 10S18 2 23 2" /><path d="M1 2c5 0 7 10 11 10S18 2 23 2v11H1Z" fill="currentColor" fill-opacity=".15" stroke="none"/>',
    'montagne': '<path d="M1 13 7 3l4 6 3-4 9 8Z" fill="currentColor" fill-opacity=".15"/><path d="M1 13 7 3l4 6 3-4 9 8"/>',
    'ile': '<path d="M5 9c2-5 12-5 14 0Z" fill="currentColor" fill-opacity=".2"/><path d="M5 9c2-5 12-5 14 0M1 11c2-1.5 3 1.5 5 0s3 1.5 5 0 3 1.5 5 0 3 1.5 5 0"/>',
}
MOD_LABEL = {'alt': 'altitude', 'mer': 'océan', 'courant': 'courant froid', 'brouillard': 'brouillard',
             'fleuve': 'fleuve', 'lac': 'lac', 'vent': 'vent', 'ombre': 'ombre pluvio.',
             'diurne': 'amplitude diurne', 'sec': 'sec / irrigation', 'pluie': 'pluie'}
MOD_CLASS = {'alt': 'ia', 'mer': 'iw', 'courant': 'iw', 'fleuve': 'iw', 'lac': 'iw', 'pluie': 'iw', 'sec': 'is', 'diurne': 'is'}
REL_LABEL = {'plaine': 'plaine', 'croupes': 'croupes', 'coteaux': 'coteaux', 'pentes': 'pentes raides', 'terrasses': 'terrasses',
             'plateau': 'plateau', 'vallee': 'vallée', 'montagne': 'montagne', 'ile': 'île'}
SOIL = {  # code: (label, css class)
    'graves': ('graves', 'grav'), 'galets': ('galets', 'gal'), 'calcaire': ('calcaire', 'lime'), 'craie': ('craie', 'craie'),
    'tuffeau': ('tuffeau', 'tuf'), 'kimmeridgien': ('kimméridgien', 'kim'), 'marnes': ('marnes', 'marne'), 'argile': ('argile', 'clay'),
    'argilo-calcaire': ('argilo-calcaire', 'aclime'), 'schiste': ('schiste', 'slate'), 'ardoise': ('ardoise', 'ard'),
    'granite': ('granite', 'gran'), 'sable': ('sable', 'sand'), 'volcanique': ('volcanique', 'volc'), 'alluvions': ('alluvions', 'allu'),
    'loess': ('loess', 'loess'), 'silex': ('silex', 'silex'), 'terra-rossa': ('terra rossa', 'tr'), 'albariza': ('albariza', 'alb'),
    'licorella': ('licorella', 'lic'), 'gres': ('grès', 'gres'), 'quartz': ('quartz', 'qz'), 'fertile': ('sols fertiles', 'fert'),
}
CLIM = {'oce': ('cool', 'océanique'), 'semi': ('cont semi', 'semi-continental'), 'cont': ('cont', 'continental'), 'med': ('med', 'méditerranéen')}
RISK = {'gel': 'gel', 'coulure': 'coulure', 'millerandage': 'millerandage', 'oidium': 'oïdium', 'mildiou': 'mildiou',
        'pourriture': 'pourriture grise', 'botrytis': 'botrytis noble', 'secheresse': 'sécheresse', 'maladies-bois': 'maladies du bois'}
LEVEL = {'faible': 1, 'faibles': 1, 'léger': 1, 'légère': 1, 'moyen(-)': 2, 'moyenne(-)': 2, 'moyens(-)': 2, 'moyen(–)': 2, 'moyenne(–)': 2,
         'moyens(–)': 2, 'moyen': 3, 'moyenne': 3, 'moyens': 3, 'moyen(+)': 4, 'moyenne(+)': 4, 'moyens(+)': 4, 'élevée': 5,
         'élevé': 5, 'puissant': 5, 'puissants': 5}


def level(v):
    """'moyen à puissant' -> (3,5); 'élevée' -> (5,5); '' -> None"""
    v = (v or '').strip().lower()
    if not v:
        return None
    parts = [p.strip() for p in re.split(r'\s+à\s+', v)]
    nums = [LEVEL.get(p) for p in parts]
    nums = [n for n in nums if n]
    if not nums:
        return None
    return (min(nums), max(nums))


def gauge(letter, v, title):
    lv = level(v)
    if not lv:
        return f'<span class="gg na" title="{e(title)} : —"><i>{letter}</i><span></span></span>'
    lo, hi = lv
    cells = ''.join(f'<b class="{"on" if k <= lo else "on lo" if k <= hi else ""}"></b>' for k in range(1, 6))
    return f'<span class="gg" title="{e(title)} : {e(v)}"><i>{letter}</i><span>{cells}</span></span>'


CRU = '<svg class="cru" viewBox="0 0 16 16" aria-hidden="true"><use href="#mi-cru"/></svg>'


def icon(code):
    return f'<svg class="ic {MOD_CLASS.get(code, "")}" viewBox="0 0 16 16" aria-hidden="true"><use href="#mi-{code}"/></svg>'


def ricon(code):
    return f'<svg class="ri" viewBox="0 0 24 14" aria-hidden="true"><use href="#mr-{code}"/></svg>'


def symbols():
    s = ['<svg class="memo-sym" width="0" height="0" aria-hidden="true" style="position:absolute">']
    for k, v in SYM.items():
        s.append(f'<symbol id="mi-{k}" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>')
    for k, v in REL.items():
        s.append(f'<symbol id="mr-{k}" viewBox="0 0 24 14" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">{v}</symbol>')
    s.append('</svg>')
    return ''.join(s)


def grape(name, col, main):
    return f'<span class="gp {"gn" if col == "n" else "gb"}{" m" if main else ""}">{e(name)}</span>'


def soil(code):
    lab, cls = SOIL.get(code, (code, 'unk'))
    return f'<span class="so"><i class="sw {cls}"></i>{e(lab)}</span>'


def legend_terroir():
    mods = ''.join(f'<span>{icon(k)}{e(v)}</span>' for k, v in MOD_LABEL.items())
    rel = ''.join(f'<span>{ricon(k)}{e(v)}</span>' for k, v in REL_LABEL.items())
    cl = ''.join(f'<span class="c {c}">{l}</span>' for c, l in CLIM.values())
    return (f'<div class="mlg"><div><b>Climat</b>{cl}<span class="gp gn">cépage noir</span><span class="gp gb">cépage blanc</span>'
            f'<span class="tg v">vigne</span><span class="tg w">chai</span><span class="mstar">★ à connaître</span></div>'
            f'<div><b>Influences</b>{mods}</div><div><b>Relief</b>{rel}<span class="mtop">{CRU}plus grands vins</span></div></div>')


def terroir_sheet(sh):
    rows, group = [], None
    for r in sh['rows']:
        if r['group'] != group:
            group = r['group']
            rows.append(f'<div class="mgr">{e(group)}</div>')
        cls, _ = CLIM.get(r['climate'], ('cont', ''))
        star = r.get('star')
        top = r.get('top')
        name = f'<b class="{"k" if star else ""}">{CRU if top else ""}{"★ " if star else ""}{e(r["name"])}</b>'
        st = f'<span class="st">{e(r["status"])}</span>' if r.get('status') else ''
        mods = ''.join(f'<span title="{e(MOD_LABEL.get(m, m))}">{icon(m)}</span>' for m in r.get('mods', []))
        rel = ''.join(f'<span title="{e(REL_LABEL.get(x, x))}">{ricon(x)}</span>' for x in r.get('relief', []))
        rel_t = ', '.join(REL_LABEL.get(x, x) for x in r.get('relief', []))
        soils = ''.join(soil(s) for s in r.get('soils', []))
        grapes = ''.join(grape(g[0], g[1], i == 0) for i, g in enumerate(r.get('grapes', [])))
        tags = ''.join(f'<span class="tg v">{e(t)}</span>' for t in r.get('vigne', [])) + \
            ''.join(f'<span class="tg w">{e(t)}</span>' for t in r.get('chai', []))
        rows.append(
            f'<div class="mrow{" star" if star else ""}{" top" if top else ""}">'
            f'<div class="mzone">{name}{st}</div>'
            f'<div class="mgp">{grapes}</div>'
            f'<div class="mclim"><span class="c {cls}">{e(r.get("climate_label") or CLIM[r["climate"]][1])}</span><span class="mods">{mods}</span></div>'
            f'<div class="mrel"><span class="rics" title="{e(rel_t)}">{rel}</span>{soils}</div>'
            f'<div class="msty"><span class="mstx">{e(r.get("style", ""))}</span>{tags}</div>'
            f'</div>')
    head = ('<div class="mh"><span>Zone</span><span>Cépages principaux</span><span>Climat · influences</span><span>Relief · sols</span>'
            '<span>Style · vigne · chai</span></div>')
    return (f'<section class="fiche memo" id="{sh["id"]}">\n<div class="fh"><span class="n">{sh["id"][1:]}</span><h2>{e(sh["title"])}</h2>'
            f'<span class="tag">Mémo · terroirs</span></div>\n{legend_terroir()}\n<div class="mtab">{head}{"".join(rows)}</div>\n</section>\n')


def scale3(v, words):
    """position of v on a 3-step scale; words = (early, mid, late)"""
    v = (v or '').lower()
    pos = [i for i, w in enumerate(words) if w in v]
    if not pos:
        return '<span class="s3 na"><b></b><b></b><b></b></span>'
    lo, hi = min(pos), max(pos)
    return '<span class="s3">' + ''.join(f'<b class="{"on" if lo <= i <= hi else ""}"></b>' for i in range(3)) + '</span>'


def clim_chip(v):
    v = (v or '').lower()
    cls = 'cool' if v.startswith('frais') and 'modéré' not in v else 'warm' if v == 'chaud' or v.endswith('chaud') and 'modéré' not in v else \
        'tmix' if 'à' in v else 'tmod'
    if v == 'modéré à chaud':
        cls = 'tmw'
    if v == 'frais à modéré':
        cls = 'tmc'
    return f'<span class="c {cls}">{e(v)}</span>'


def phase(letter, v):
    """'D', 'précoce' -> labelled coloured word; unknown -> dash"""
    v = (v or '').strip()
    k = 'ep' if v.startswith('préco') else 'el' if v.startswith('tardi') else 'em' if v.startswith('moyen') else 'en'
    lab = f'<i>{letter}</i>' if letter else ''
    return f'<span class="ph">{lab}<b class="{k}">{e(v) if v else "—"}</b></span>'


def legend_grape():
    risks = ''.join(f'<span class="rk {k}">{e(v)}</span>' for k, v in RISK.items())
    return (f'<div class="mlg"><div><b>Maturité</b>'
            f'<span class="ph"><b class="ep">précoce</b></span><span class="ph"><b class="em">moyen</b></span><span class="ph"><b class="el">tardif</b></span>'
            f'<span>Structure : A acidité · T tannins · C corps (1 → 5)</span></div>'
            f'<div><b>Climat</b><span class="c cool">frais</span><span class="c tmc">frais à modéré</span><span class="c tmod">modéré</span>'
            f'<span class="c tmw">modéré à chaud</span><span class="c warm">chaud</span></div>'
            f'<div><b>Risques</b>{risks}<span class="mtop">{CRU}cépage majeur : international, le plus planté</span></div></div>')


def grape_sheet(sh):
    rows = []
    for g in sh['rows']:
        aka = f'<span class="aka">= {e(g["aka"])}</span>' if g.get('aka') else ''
        peau = f'<span class="pe">peau {e(g["peau"])}</span>' if g.get('peau') else ''
        risks = ''.join(f'<span class="rk {k}">{e(RISK.get(k, k))}</span>' for k in g.get('risques', []))
        struct = gauge('A', g.get('acid'), 'acidité') + (gauge('T', g.get('tannins'), 'tannins') if g.get('color') == 'n' else '') + \
            gauge('C', g.get('corps'), 'corps')
        styles = ''.join(f'<span class="sy">{e(s)}</span>' for s in g.get('styles', []))
        rows.append(
            f'<div class="gr{" top" if g.get("top") else ""}">'
            f'<div class="gz"><span>{CRU if g.get("top") else ""}{grape(g["name"], g["color"], True)}</span>{aka}</div>'
            f'<div class="gph">{phase("", g.get("maturite"))}</div>'
            f'<div class="gcy">{clim_chip(g.get("climat"))}{peau}{risks}</div>'
            f'<div class="gst">{struct}</div>'
            f'<div class="gar">{e(g.get("aromes", ""))}<span class="sys">{styles}</span></div>'
            f'<div class="grg">{e(g.get("regions", ""))}</div>'
            f'<div class="gm">{e(g.get("memo", ""))}</div>'
            f'</div>')
    head = ('<div class="gh"><span>Cépage</span><span>Maturité</span><span>Climat · peau · risques</span><span>Structure</span>'
            '<span>Arômes · styles</span><span>Régions</span><span>À retenir</span></div>')
    return (f'<section class="fiche memo grapes" id="{sh["id"]}">\n<div class="fh"><span class="n">{sh["id"][1:]}</span><h2>{e(sh["title"])}</h2>'
            f'<span class="tag">Mémo · cépages</span></div>\n{legend_grape()}\n<div class="gt">{head}{"".join(rows)}</div>\n</section>\n')


CSS = r"""
/* memo:css */
/* Mémos terroirs et cépages : une ligne = une zone ou un cépage, colonnes fixes, icônes constantes */
.memo .mlg{display:flex;flex-direction:column;gap:2px;font-size:11.5px;color:var(--muted);margin:0 0 8px;border:1px dashed var(--line);border-radius:8px;padding:5px 8px}
.memo .mlg>div{display:flex;flex-wrap:wrap;gap:3px 10px;align-items:center}
.memo .mlg>div>b{font-family:var(--f-mono);font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--fg);min-width:72px}
.memo .mlg span{display:inline-flex;align-items:center;gap:3px}
.memo .mlg .c{font-size:9.5px;padding:1px 6px}
.memo .ic{width:15px;height:15px;color:var(--muted);flex:none}
.memo .ic.iw{color:var(--cool)} .memo .ic.is{color:var(--warm)} .memo .ic.ia{color:var(--alt)}
.memo .ri{width:24px;height:14px;color:var(--fg);flex:none}
.mtab,.gt{display:grid;font-size:12px;line-height:1.3}
.mtab{grid-template-columns:minmax(0,1.3fr) minmax(0,1.5fr) minmax(0,1.02fr) minmax(0,1.08fr) minmax(0,2.45fr)}
.cru{width:13px;height:13px;color:var(--signal);flex:none;vertical-align:-2px;margin-right:3px}
.mrow.top>.mzone,.gr.top>.gz{background:var(--signal-soft);box-shadow:inset 3px 0 0 var(--signal);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.mtop{color:var(--signal);font-weight:650}
.gr.top .gz .gp{font-weight:800}
.mh,.mrow,.gh,.gr{display:contents}
.mh>span,.gh>span{font-family:var(--f-mono);font-size:10px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);font-weight:600;padding:3px 5px;border-bottom:1.5px solid var(--fg)}
.mrow>div,.gr>div{padding:3px 5px;border-bottom:1px solid var(--line);min-width:0;display:flex;flex-wrap:wrap;gap:2px 4px;align-content:flex-start;align-items:center}
.mgr{grid-column:1/-1;font-family:var(--f-mono);font-size:10.5px;font-weight:600;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);padding:5px 5px 1px;border-bottom:1px solid var(--accent)}
.mzone b{font-weight:650}
.mzone b.k{color:var(--accent)}
.mzone .st{font-size:9.5px;padding:0 4px;white-space:normal;max-width:100%}

.mclim .c{font-size:10.5px;padding:0 5px;white-space:nowrap;text-transform:none;font-family:inherit;letter-spacing:0;font-weight:600}
.mgp,.msty{display:block!important}
.mgp .gp{display:inline;margin-right:5px}
.mgp .gp::before{display:inline-block;margin-right:3px;vertical-align:.05em}
.msty .mstx{margin-right:4px}
.msty .tg{display:inline-block;margin:1px 3px 0 0;vertical-align:1px}
.mclim .mods{display:inline-flex;gap:1px}
.mrel .rics{display:inline-flex;gap:2px;margin-right:2px}
.so{display:inline-flex;align-items:center;gap:3px;white-space:nowrap;font-size:11.5px}
.so .sw{display:inline-block;width:11px;height:11px;border-radius:2px;border:1px solid rgba(0,0,0,.25);flex:none;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sw.gal{background:radial-gradient(circle at 35% 40%,#7d838b 3px,transparent 3.5px) 0 0/8px 8px,#d7d2c6}
.sw.craie,.sw.alb{background:#f7f6f0} .sw.tuf{background:#efe6cc} .sw.kim{background:radial-gradient(circle,#8d877a 1px,transparent 1.5px) 0 0/4px 4px,#e6e1d2}
.sw.marne{background:repeating-linear-gradient(0deg,#cfc6b4 0 2px,#b7ad99 2px 4px)} .sw.aclime{background:linear-gradient(135deg,#9a6a4b 50%,#e6e2d6 50%)}
.sw.ard{background:repeating-linear-gradient(160deg,#2c333c 0 2px,#4a525d 2px 4px)} .sw.gran{background:radial-gradient(circle,#5b5560 1px,transparent 1.4px) 0 0/3px 3px,#d8b9b0}
.sw.sand{background:radial-gradient(circle,#b8962e .8px,transparent 1.2px) 0 0/3px 3px,#ead58f} .sw.loess{background:#c9a15a}
.sw.silex{background:radial-gradient(circle,#f2f2f2 1px,transparent 1.5px) 0 0/5px 5px,#4b4f55} .sw.tr{background:#b5482f}
.sw.lic{background:repeating-linear-gradient(160deg,#3a2e2a 0 2px,#6b5146 2px 4px)} .sw.gres{background:#d49a7a} .sw.qz{background:linear-gradient(135deg,#fff 40%,#d9dde3 60%)}
.sw.fert{background:#5d7a3a} .sw.unk{background:var(--line)}
.gp{display:inline-flex;align-items:center;gap:3px;font-size:11.5px;white-space:nowrap}
.gp::before{content:"";width:8px;height:8px;border-radius:50%;flex:none;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.gp.gn::before{background:var(--gn,#6b1631)}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--gn:#d2557a}}
:root[data-theme="dark"]{--gn:#d2557a} .gp.gb::before{background:#e0b83a}
.gp.m{font-weight:700}
.tg{font-family:var(--f-mono);font-size:9.5px;padding:0 4px;border:1.2px solid currentColor;border-radius:3px;white-space:nowrap;line-height:1.45}
.tg.v{color:var(--alt)} .tg.w{color:var(--accent)}
.msty{font-size:11.5px}
.mstar{color:var(--accent);font-weight:650}
/* cépages */
.gt{grid-template-columns:minmax(0,1fr) minmax(0,.62fr) minmax(0,1.1fr) minmax(0,.5fr) minmax(0,1.85fr) minmax(0,1.1fr) minmax(0,1.3fr)}
.gph{flex-direction:column;align-items:flex-start!important;gap:1px!important}
.ph{display:inline-flex;align-items:center;gap:3px}
.ph i{font-style:normal;font-family:var(--f-mono);font-size:9.5px;color:var(--muted);width:8px}
.ph b{font-family:var(--f-mono);font-size:9.5px;font-weight:700;text-transform:uppercase;letter-spacing:.03em;padding:0 4px;border-radius:3px;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.ph b.ep{color:var(--alt);background:var(--alt-bg)} .ph b.el{color:var(--warm);background:var(--warm-bg)}
.ph b.em{color:var(--fg);background:var(--link1)} .ph b.en{color:var(--muted);font-weight:400}
.gar{display:block!important} .gar .sys{display:inline;margin-left:3px} .gar .sy{display:inline-block;margin:1px 2px 0 0}
.gz{flex-direction:column;align-items:flex-start!important}
.gz .gp{font-size:12.5px;white-space:normal}
.aka{font-size:10.5px;color:var(--muted)}
.cy{display:inline-flex;align-items:center;gap:2px;font-family:var(--f-mono);font-size:9.5px;color:var(--muted)}
.cy i{font-style:normal}
.s3{display:inline-flex;gap:1px;vertical-align:middle}
.s3 b{width:7px;height:7px;border-radius:1px;background:var(--line);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.s3 b.on{background:var(--fg)}
.gcy .c{font-size:9px;padding:0 5px}
.c.tmod{color:#4d6b55;background:#e3eee5} .c.tmc{color:#2f6680;background:#dceef2} .c.tmw{color:#9a5a1d;background:#f7e8d6} .c.tmix{color:var(--muted);background:var(--link1)}
.pe{font-size:10px;color:var(--muted)}
.rk{font-family:var(--f-mono);font-size:9px;padding:0 4px;border-radius:3px;background:var(--link1);color:var(--fg);white-space:nowrap;line-height:1.5}
.rk.gel{background:var(--cool-bg);color:var(--cool)} .rk.botrytis{background:var(--signal-soft);color:var(--signal);font-weight:700;outline:1px solid var(--signal)}
.rk.oidium,.rk.mildiou,.rk.pourriture{background:var(--alt-bg);color:var(--alt)} .rk.secheresse{background:var(--warm-bg);color:var(--warm)}
.rk.coulure,.rk.millerandage{background:var(--cont-bg);color:var(--cont)}
.gst{flex-direction:column;align-items:flex-start!important;gap:1px!important}
.gg{display:inline-flex;align-items:center;gap:3px;font-family:var(--f-mono);font-size:9px;color:var(--muted)}
.gg i{font-style:normal;width:7px}
.gg>span{display:inline-flex;gap:1px}
.gg b{width:6px;height:6px;border-radius:1px;background:var(--line);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.gg b.on{background:var(--accent)} .gg b.on.lo{opacity:.45}
.gar{font-size:11.5px}
.sys{display:inline-flex;flex-wrap:wrap;gap:2px;width:100%}
.sy{font-family:var(--f-mono);font-size:9px;color:var(--muted);border:1px solid var(--line);border-radius:3px;padding:0 3px}
.grg{font-size:11px;color:var(--muted)}
.gm{font-size:11.5px;font-weight:600;color:var(--accent)}
@media (max-width:720px){
  .mtab,.gt{grid-template-columns:repeat(2,minmax(0,1fr))}
  .mh,.gh{display:none}
  .mzone,.msty,.gz,.gm,.gar{grid-column:1/-1}
  .mgp{grid-column:1/-1}
  .mrow>div,.gr>div{border-bottom:0}
  .msty,.gm{border-bottom:1px solid var(--line)!important;padding-bottom:6px!important}
}
@media print{
  .memo .mlg{font-size:6.8pt;padding:2px 5px;margin-bottom:4px;gap:1px}
  .memo .mlg>div>b{font-size:6.2pt;min-width:56px}
  .memo .ic,.cru{width:10px;height:10px} .memo .ri{width:17px;height:10px}
  @page memo{size:A4;margin:6mm 7mm}
  .fiche.memo{page:memo}
  .mtab,.gt{font-size:6.6pt;line-height:1.15}
  .mh>span,.gh>span{font-size:6pt;padding:1px 3px}
  .mrow>div,.gr>div{padding:1.2px 3px;gap:1px 3px}
  .mgr{font-size:6.6pt;padding:2px 3px 0}
  .mzone .st,.tg,.rk,.sy,.gcy .c,.memo .mlg .c{font-size:5.6pt}
  .so,.gp,.msty,.gar,.gm{font-size:6.5pt} .gz .gp{font-size:7.2pt}
  .mclim .c{font-size:5.9pt}
  .memo.grapes .gt{font-size:7.5pt;line-height:1.22} .memo.grapes .gar,.memo.grapes .gm{font-size:7.4pt} .memo.grapes .gz .gp{font-size:8.2pt}
  .memo.grapes .grg,.memo.grapes .aka{font-size:6.5pt} .memo.grapes .gr>div{padding:2.6px 3px} .memo.grapes .rk,.memo.grapes .sy,.memo.grapes .gcy .c,.memo.grapes .ph b,.memo.grapes .ph i{font-size:6.2pt}
  .grg,.aka,.pe,.cy,.gg{font-size:6pt}
  .so .sw{width:7px;height:7px} .gp::before{width:6px;height:6px}
  .s3 b{width:5px;height:5px} .gg b{width:4.5px;height:4.5px}
  .memo .fh{margin-bottom:5px}
}
/* memo:css-end */
"""


def main():
    path = sys.argv[1]
    t = open(path, encoding='utf-8').read()
    sheets = []
    for f in ('fr', 'eu', 'nm'):
        p = os.path.join(D, f + '.json')
        if os.path.exists(p):
            sheets += [terroir_sheet(s) for s in json.load(open(p, encoding='utf-8'))['sheets']]
    p = os.path.join(D, 'grapes.json')
    if os.path.exists(p):
        for s in json.load(open(p, encoding='utf-8'))['sheets']:
            rows = s['rows']
            if len(rows) <= GRAPE_MAX:
                sheets.append(grape_sheet(s))
                continue
            h = (len(rows) + 1) // 2  # two sheets, alphabetical halves
            for part in (rows[:h], rows[h:]):
                a, z = (part[0]['name'][0], part[-1]['name'][0])
                sheets.append(grape_sheet({**s, 'rows': part, 'title': f'{s["title"]} ({a.upper()}–{z.upper()})'}))
    n = 21  # memo sheets follow sheet 20: number them in order, whatever the ids in the JSON
    for k, sh in enumerate(sheets):
        sheets[k] = re.sub(r'id="f\d+">\n<div class="fh"><span class="n">\d+', f'id="f{n + k}">\n<div class="fh"><span class="n">{n + k}', sh, count=1)
    ids = re.findall(r'<section class="fiche memo[^"]*" id="(f\d+)"', ''.join(sheets))
    block = '<!-- memo:start -->\n' + symbols() + '\n' + ''.join(sheets) + '<!-- memo:end -->'
    # sheets
    if '<!-- memo:start -->' in t:
        t = re.sub(r'<!-- memo:start -->.*?<!-- memo:end -->', lambda m: block, t, flags=re.S)
    else:
        i = t.find('<section class="fiche reg" id="f20">')
        j = t.find('</section>', i) + len('</section>')
        t = t[:j] + '\n\n' + block + t[j:]
    # css
    if '/* memo:css */' in t:
        t = re.sub(r'\n/\* memo:css \*/.*?/\* memo:css-end \*/\n', lambda m: CSS, t, flags=re.S)
    else:
        t = t.replace('\n@media print{\n  @page', CSS + '\n@media print{\n  @page', 1)
    # nav
    nav = '<!-- memo:nav -->' + ''.join(f'<a class="m" href="#{i}">{i[1:]}</a>' for i in ids) + '<!-- memo:nav-end -->'
    if '<!-- memo:nav -->' in t:
        t = re.sub(r'<!-- memo:nav -->.*?<!-- memo:nav-end -->', lambda m: nav, t, flags=re.S)
    else:
        t = t.replace('<a class="r" href="#f20">20</a>', '<a class="r" href="#f20">20</a>\n' + nav, 1)
    if '.bar a.m{' not in t:
        t = t.replace('.bar a.r{color:var(--accent)}', '.bar a.r{color:var(--accent)}\n.bar a.m{color:var(--alt)}', 1)
    open(path, 'w', encoding='utf-8').write(t)
    print(f'memo: {len(ids)} sheets {ids}')


if __name__ == '__main__':
    main()
