"""Text markers used by the Swift PDF checks.
  pdf_markers.py atlas <print.html>      -> TSV for check_cuts.swift: id, title, last words, first header badge
  pdf_markers.py pairs <print.html> id…  -> shell-quoted args for pair.swift: id, first words of first fact, last words
  pdf_markers.py emergency <page.html>   -> TSV for pdf_ends.swift: sheet number, last words (question boxes excluded:
                                            they are hidden in print)"""
import shlex
import sys
from bs4 import BeautifulSoup

mode, path = sys.argv[1:3]
s = BeautifulSoup(open(path, encoding='utf-8').read(), 'html.parser')
if mode == 'atlas':
    for a in s.select('article.reg'):
        lv = a.header.select_one('.lvl')
        w = a.get_text(' ', strip=True).split()
        print('\t'.join([a['id'], a.h3.get_text(' ', strip=True), ' '.join(w[-2:]), lv.get_text(' ', strip=True) if lv else '']))
elif mode == 'pairs':
    out = []
    for k in sys.argv[3:]:
        a = s.find('article', id=k)
        first = ' '.join(a.select_one('dd').get_text(' ', strip=True).split()[:4])
        last = ' '.join(a.select('dd, ul.aoc > li')[-1].get_text(' ', strip=True).split()[-3:])
        out += [k, first, last]
    print(' '.join(shlex.quote(x) for x in out))
elif mode == 'emergency':
    for f in s.select('section.fiche'):
        for q in f.select('.q'):
            q.decompose()
        w = f.get_text(' ', strip=True).split()
        print(f['id'][1:] + '\t' + ' '.join(w[-3:]))
