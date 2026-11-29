"""Make an HTML file fully offline: replace the Google Fonts <link> tags with inline @font-face rules
(woff2 as base64, latin + latin-ext subsets only, enough for French, Spanish, German and Hungarian names).
Usage: embed_fonts.py <in.html> [<out.html>]   (in place when out is omitted)"""
import base64
import re
import sys
import urllib.request

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
CACHE = {}


def get(url, binary=False):
    if url not in CACHE:
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=60) as r:
            CACHE[url] = r.read()
    return CACHE[url] if binary else CACHE[url].decode('utf-8')


def inline_css(css_url):
    css = get(css_url)
    out = []
    # Google returns one @font-face block per subset, each preceded by a /* subset */ comment
    for subset, block in re.findall(r'/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]*\})', css):
        if subset not in ('latin', 'latin-ext'):
            continue
        url = re.search(r'url\((https://[^)]+)\)', block).group(1)
        data = base64.b64encode(get(url, binary=True)).decode('ascii')
        out.append(block.replace(url, f'data:font/woff2;base64,{data}'))
    return '\n'.join(out)


src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else src
html = open(src, encoding='utf-8').read()
links = re.findall(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/css2[^"]+)">', html)
if not links:
    print('no Google Fonts link found'); sys.exit(0)
for href in links:
    q = href.replace('&amp;', '&')
    # variable versions: one file per subset instead of one per weight
    q = re.sub(r'family=Inter:wght@[\d;]+', 'family=Inter:wght@400..700', q)
    q = re.sub(r'family=JetBrains\+Mono:wght@[\d;]+', 'family=JetBrains+Mono:wght@500..600', q)
    faces = inline_css(q)
    html = html.replace(f'<link rel="stylesheet" href="{href}">', f'<style>/* polices intégrées (hors ligne) */\n{faces}\n</style>')
html = re.sub(r'<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"( crossorigin)?>\n?', '', html)
open(dst, 'w', encoding='utf-8').write(html)
print(f'{dst}: {len(html) // 1024} KB, faces: {html.count("@font-face")}')
