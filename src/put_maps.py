"""Insert the maps produced by maps.py into the Emergency Kit page (region sheets 12-20), replacing any previous ones.
Usage: put_maps.py <emergency.html> <maps.json>   (edits emergency.html in place)"""
import json
import re
import sys

page, maps = sys.argv[1:3]
s = open(page, encoding='utf-8').read()
s, removed = re.subn(r'\n<div class="maps( one)?">.*?</figure></div>', '', s, flags=re.S)
M = json.load(open(maps, encoding='utf-8'))
for sid, figs in M.items():
    a = s.index(f'<section class="fiche reg" id="{sid}">')
    b = s.index('</div>', s.index('<div class="clegend">', a)) + 6  # right after the climate legend
    cls = 'maps one' if len(figs) == 1 else 'maps'
    s = s[:b] + f'\n<div class="{cls}">' + ''.join(figs) + '</div>' + s[b:]
open(page, 'w', encoding='utf-8').write(s)
print(f'maps: removed {removed}, inserted {len(M)}')
