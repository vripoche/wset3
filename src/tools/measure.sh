#!/bin/zsh
# Card heights (px) of the atlas at A4 printable width. A card must stay under ~1017 px to fit one page.
# Usage: tools/measure.sh <atlas-print.html> <print.css>
set -e
T=${0:A:h}/../.build; mkdir -p "$T"
IN=$1; CSS=$2
python3 -I - "$CSS" "$T/measure_style.html" <<'PY'
import sys,re
s=open(sys.argv[1]).read()
inner=s.split('@media print{',1)[1].rsplit('}',1)[0]
inner=re.sub(r'@page\{[^}]*\}','',inner)
open(sys.argv[2],'w').write('<style>'+inner+'\nbody{width:703px;margin:0!important}</style>')
PY
python3 -I - "$IN" "$T/measure_style.html" "$T/measure.html" <<'PY'
import sys
h=open(sys.argv[1]).read(); st=open(sys.argv[2]).read()
js="""<script>window.addEventListener('load',function(){setTimeout(function(){
var r=[].map.call(document.querySelectorAll('article.reg'),function(a){return a.id+'\\t'+Math.round(a.getBoundingClientRect().height)});
var p=document.createElement('pre');p.id='out';p.textContent=r.join('\\n');document.body.appendChild(p);},300)});</script>"""
h=h.replace('</head>',st+'</head>').replace('</body>',js+'</body>')
open(sys.argv[3],'w').write(h)
PY
"${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" --headless=new --disable-gpu --virtual-time-budget=6000 --user-data-dir="$T/chrome-measure" --dump-dom "file://$T/measure.html" 2>/dev/null \
 | python3 -I -c "import sys,re,html;m=re.search(r'<pre id=\"out\">(.*?)</pre>',sys.stdin.read(),re.S);print(html.unescape(m.group(1)))" | sort -t$'\t' -k2 -n
