"""Render the climate-map sheets (climaps/*.py, one SHEET dict each) into the Emergency Kit page.
Each sheet goes right after the region sheet named in SHEET["after"] (several after the same one: by SHEET["order"]),
between <!-- climaps:<id> --> and <!-- climaps:end -->. Sheets are numbered C1, C2… in page order.
Usage: climaps.py <emergency.html>                  render all sheets into the page (idempotent)
       climaps.py <emergency.html> --preview <id> <out.html>   write a page holding only that sheet (for tools/climap_preview.sh)"""
import glob
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from climap_core import CSS, sheet  # noqa: E402


def load(tolerant=False):
    """tolerant (preview): skip a module that fails to load, so that one sheet being written does not block the others"""
    out = []
    for p in sorted(glob.glob(os.path.join(HERE, 'climaps', '*.py'))):
        spec = importlib.util.spec_from_file_location('climap_' + os.path.basename(p)[:-3], p)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
            out.append(mod.SHEET)
        except Exception as x:
            if not tolerant:
                raise
            print(f'skipped {os.path.basename(p)}: {x!r}', file=sys.stderr)
    return out


def main():
    page = sys.argv[1]
    t = open(page, encoding='utf-8').read()
    t = re.sub(r'\n<!-- climaps:[a-z0-9-]+ -->\n.*?<!-- climaps:end -->\n', '\n', t, flags=re.S)
    if '/* climaps:css */' in t:
        t = re.sub(r'\n/\* climaps:css \*/.*?/\* climaps:css-end \*/\n', lambda m: CSS, t, flags=re.S)
    else:
        t = t.replace('\n/* memo:css */', CSS + '\n/* memo:css */', 1)
    preview = len(sys.argv) > 2 and sys.argv[2] == '--preview'
    sheets = load(tolerant=preview)
    order = re.findall(r'<section class="fiche[^"]*" id="(f\d+)"', t)
    sheets.sort(key=lambda s: (order.index(s['after']), s.get('order', 0)))
    for k, s in enumerate(sheets, 1):
        s['n'] = f'C{k}'
    if preview:
        sid, out = sys.argv[3], sys.argv[4]
        s = next(x for x in sheets if x['id'] == sid)
        i = t.index('<section class="fiche')
        j = t.rindex('</section>') + len('</section>')
        open(out, 'w', encoding='utf-8').write(t[:i] + sheet(s) + t[j:])
        print('preview', sid, '->', out)
        return
    for s in reversed(sheets):  # each goes right after its region sheet; inserting from the last keeps C1, C2… in order
        a = t.index(f'id="{s["after"]}">')
        j = t.index('</section>', a) + len('</section>\n')
        t = t[:j] + f'\n<!-- climaps:{s["id"]} -->\n' + sheet(s) + '<!-- climaps:end -->\n' + t[j:]
    # nav: one « Cartes » link to the first climate sheet, after the region links
    nav = f'<!-- climaps:nav --><a class="c" href="#{sheets[0]["id"]}">Cartes</a><!-- climaps:nav-end -->' if sheets else ''
    t = re.sub(r'<!-- climaps:nav -->.*?<!-- climaps:nav-end -->', '', t)
    t = t.replace('<a class="r" href="#f16">16</a>', '<a class="r" href="#f16">16</a>' + nav, 1)
    # lede: total sheet count and one sentence on the climate maps
    total = len(re.findall(r'<section class="fiche[ "]', t))
    t = re.sub(r'(<p class="lede">)\d+ fiches\.', lambda m: f'{m.group(1)}{total} fiches.', t, count=1)
    t = re.sub(r' ?<!-- climaps:lede -->.*?<!-- climaps:lede-end -->', '', t)
    if sheets:
        sent = (f' <!-- climaps:lede -->Après chaque fiche région, une <b>carte climat</b> (C1 à C{len(sheets)}) montre courants, vents, '
                f'relief et appellations, et pourquoi chaque zone donne son vin.<!-- climaps:lede-end -->')
        t = re.sub(r'(appellations sur lesquelles on ne fait pas l\'impasse\.)', lambda m: m.group(1) + sent, t, count=1)
    open(page, 'w', encoding='utf-8').write(t)
    print(f'climaps: {len(sheets)} sheets ' + ' '.join(f'{s["n"]}={s["id"]}' for s in sheets))


if __name__ == '__main__':
    main()
