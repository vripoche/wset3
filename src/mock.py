"""Render the mock exams (mock/exam1.json…) into two pages each: the paper (sujet) and the marking key (corrigé).
mock/examN.json: {"exam": N, "questions": [4 questions, same schema as saq.json (see saq_BRIEF.md)]}
  each part may carry "lines": number of answer lines printed on paper (default from its points).
Pages reuse the look of questions.html (tokens, cards, labels, answer boxes) through saq.py.
Usage: mock.py <questions.html> <mock dir> <out dir>   → <out dir>/mock-N.html and mock-N-answers.html (page bodies)"""
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from saq import FREQ, FTIP, THEMES, labels, part, rich  # noqa: E402

e = html.escape
DUR = 90  # minutes
CSS = '''
/* mock exam */
.mock .rules{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:8px 18px;background:var(--surface);border:1px solid var(--line);
  border-radius:12px;padding:12px 16px;margin:14px 0 6px;font-size:13.5px}
.mock .rules b{color:var(--accent)}
.mock .rules p{margin:0}
.clock{flex-wrap:wrap;position:sticky;top:env(safe-area-inset-top,0px);z-index:5;display:flex;gap:10px;align-items:center;background:var(--bg);border-bottom:1px solid var(--line);
  padding:8px 0;margin:10px 0 18px}
.clock .t{font-family:var(--f-mono);font-weight:600;font-size:20px;font-variant-numeric:tabular-nums;min-width:5.2em}
.clock .t.low{color:var(--warm)}.clock .t.end{color:var(--accent)}
.clock button,.clock a{font:inherit;font-size:13px;border:1px solid var(--accent);background:var(--surface);color:var(--accent);border-radius:999px;padding:5px 12px;
  cursor:pointer;text-decoration:none;white-space:nowrap}
.clock button[aria-pressed=true]{background:var(--accent);color:var(--surface)}
.clock .sp{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.clock .hint{font-size:12px;color:var(--muted)}
.exq .fh h2{font-size:24px}
textarea.rep{display:block;width:calc(100% - 3.2em);margin:6px 0 4px 3.2em;min-height:5.5em;font:inherit;font-size:14px;line-height:1.5;color:var(--fg);
  background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;resize:vertical}
textarea.rep:focus{outline:2px solid var(--accent);outline-offset:1px}
.lines{display:none}
.score{width:100%;border-collapse:collapse;margin:12px 0 4px;font-size:13.5px;background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.score th,.score td{border-bottom:1px solid var(--line);padding:6px 10px;text-align:left}
.score th{font-family:var(--f-mono);font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
.score input{width:4.5em;font:inherit;padding:2px 6px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}
.score .tt td{font-weight:700}
.grade{font-family:var(--f-mono);font-weight:600}
.why{font-size:12.5px;color:var(--muted);margin:-4px 0 8px}
.qrep{margin:0 0 4px 3.2em;color:var(--muted);font-size:13px}
@media (max-width:720px){textarea.rep{width:100%;margin-left:0}.qrep{margin-left:0}.clock .sp{margin-left:0}}
@media print{
  .clock,textarea.rep,.score input{display:none!important}
  .lines{display:block;margin:2px 0 2px 3.2em}
  .lines i{display:block;height:7.6mm;border-bottom:.6pt solid #aab2bb}
  .mock .fiche:first-of-type{break-before:auto;margin-top:6mm}
  .exq .part{break-inside:auto}
  .exq .pq{break-after:avoid}
  .mock .part,.mock .ans{break-inside:auto}
  .mock .ans li,.mock .ans .tip{break-inside:avoid}
  .mock .pq{break-after:avoid}
  .mock .rules{border:1px solid #ccc}
}
'''

TIMER_JS = '''<script>
(function(){
  var K='%(key)s', D=%(dur)d*60, t=document.getElementById('t'), go=document.getElementById('go'), rs=document.getElementById('rs');
  function st(){try{return JSON.parse(localStorage.getItem(K+'-clock'))||{}}catch(e){return {}}}
  function save(s){try{localStorage.setItem(K+'-clock',JSON.stringify(s))}catch(e){}}
  function left(s){var used=(s.used||0)+(s.run?(Date.now()-s.run)/1000:0);return Math.max(0,D-used)}
  function fmt(x){x=Math.ceil(x);var h=Math.floor(x/3600),m=Math.floor(x%%3600/60),s=x%%60;return h+':'+(m<10?'0':'')+m+':'+(s<10?'0':'')+s}
  function draw(){var s=st(),l=left(s);t.textContent=l>0?fmt(l):'Temps écoulé';t.className='t'+(l<=0?' end':l<600?' low':'');
    go.textContent=s.run?'Pause':(s.used?'Reprendre':'Démarrer');go.setAttribute('aria-pressed',s.run?'true':'false')}
  go.addEventListener('click',function(){var s=st();if(s.run){s.used=(s.used||0)+(Date.now()-s.run)/1000;s.run=0}else{s.run=Date.now()}save(s);draw()});
  rs.addEventListener('click',function(){if(confirm('Remettre le chrono à 1 h 30 ?')){save({});draw()}});
  setInterval(draw,1000);draw();
  document.querySelectorAll('textarea.rep').forEach(function(a){var k=K+'-'+a.id;try{a.value=localStorage.getItem(k)||''}catch(e){}
    a.addEventListener('input',function(){try{localStorage.setItem(k,a.value)}catch(e){}})});
  document.getElementById('clr').addEventListener('click',function(){if(confirm('Effacer toutes vos réponses ?')){
    document.querySelectorAll('textarea.rep').forEach(function(a){a.value='';try{localStorage.removeItem(K+'-'+a.id)}catch(e){}})}});
  document.getElementById('dl').addEventListener('click',function(){
    var s=st(),used=Math.round(((s.used||0)+(s.run?(Date.now()-s.run)/1000:0))/60),d=new Date(),
      out=['WSET 3 · Examen blanc %(n)d · mes réponses','Exporté le '+d.toLocaleString('fr-FR')+(used?' · temps passé au chrono : '+used+' min':''),''];
    document.querySelectorAll('section.exq').forEach(function(sec){
      out.push('=== '+sec.querySelector('h2').textContent+' ===');
      sec.querySelectorAll('.part').forEach(function(pt){
        var a=pt.querySelector('textarea.rep');
        out.push('','['+pt.querySelector('.pn').textContent+'] '+pt.querySelector('.tx').textContent.trim()+' ('+pt.querySelector('.pts').textContent+')');
        out.push(a.value.trim()||'(pas de réponse)')});
      out.push('')});
    var b=new Blob([out.join('\\n')],{type:'text/plain;charset=utf-8'}),u=URL.createObjectURL(b),l=document.createElement('a');
    l.href=u;l.download='wset3-mock-exam-%(n)d-my-answers.txt';document.body.appendChild(l);l.click();l.remove();setTimeout(function(){URL.revokeObjectURL(u)},1000)});
})();
</script>'''

SCORE_JS = '''<script>
(function(){
  var ins=document.querySelectorAll('.score input'), tot=document.getElementById('tot'), gr=document.getElementById('gr'), K='%(key)s';
  function upd(){var s=0,n=0;ins.forEach(function(i){var v=parseFloat(i.value);if(!isNaN(v)){s+=Math.min(25,Math.max(0,v));n++}
      try{localStorage.setItem(K+'-'+i.id,i.value)}catch(e){}});
    tot.textContent=n?s+' / 100':'—';
    gr.textContent=n<4?'':s>=80?'niveau distinction (≥ 80)':s>=65?'niveau mérite (65-79)':s>=55?'réussite (55-64)':'sous le seuil de 55';}
  ins.forEach(function(i){try{i.value=localStorage.getItem(K+'-'+i.id)||''}catch(e){}i.addEventListener('input',upd)});upd();
})();
</script>'''


def nb(t):
    """French spacing: no line break inside « … » or before : ; ? !"""
    t = re.sub(r'« ', '«\u00a0', t)
    t = re.sub(r' (»|:|;|\?|!)(?=[\s<]|$)', '\u00a0\\1', t)
    return t


def head(tpl, title):
    """<title>, fonts and the questions.html stylesheet, plus the mock CSS"""
    h = tpl[:tpl.index('<div class="wrap">')]
    h = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', h, count=1)
    return h.replace('</style>', CSS + '</style>', 1)


def nlines(p):
    return p.get('lines') or max(4, round(p['pts'] * 1.5))


def paper(x, tpl):
    n, qs = x['exam'], x['questions']
    secs = ''
    for k, q in enumerate(qs, 1):
        intro = f'<p class="intro">{rich(q["intro"])}</p>' if q.get('intro') else ''
        parts = ''
        for j, p in enumerate(q['parts']):
            pid = f'q{k}p{j + 1}'
            parts += (f'<div class="part"><div class="pq"><span class="pn">{e(p["n"])}</span><span class="tx">{rich(p["q"])}</span>'
                      f'<span class="pts">{p["pts"]} pts</span></div>'
                      f'<textarea class="rep" id="{pid}" aria-label="Réponse {k}, partie {e(p["n"])}" placeholder="Votre réponse : une idée par point."></textarea>'
                      f'<div class="lines">{"<i></i>" * nlines(p)}</div></div>')
        tot = sum(p['pts'] for p in q['parts'])
        secs += (f'<section class="fiche exq" id="q{k}">\n<div class="fh"><span class="n">Q{k}</span><h2>Question {k}</h2>'
                 f'<span class="meta"><span class="tot">{tot} pts</span></span></div>\n{labels(q)}{intro}{parts}\n</section>\n')
    key = f'wset3-mock{n}'
    body = (f'<div class="wrap mock"><header class="top"><div class="kicker">WSET Level 3 · examen blanc · questions à réponse courte</div>'
            f'<h1>Examen blanc <span>{n}</span></h1>'
            f'<div class="rules"><p><b>Durée : 1 h 30.</b> 4 questions obligatoires de 25 points, 100 points en tout.</p>'
            f'<p><b>Temps :</b> environ 22 minutes par question, soit à peu près 50 secondes par point. Gardez 5 minutes pour relire.</p>'
            f'<p><b>Un point = une idée</b> juste et reliée à la question. Le nombre de points d\'une partie dit combien d\'idées sont attendues.</p>'
            f'<p><b>Consignes :</b> « citez » = le fait ; « décrivez » = les caractéristiques ; « expliquez » = cause → raisin → vin ; « comparez » = les deux côtés.</p>'
            f'<p><b>Réussite :</b> 55 points ; mérite : 65 ; distinction : 80 (seuils indicatifs de l\'épreuve écrite).</p>'
            f'<p><b>Corrigé :</b> dans le fichier <a href="wset3-mock-exam-{n}-answers.html">wset3-mock-exam-{n}-answers.html</a>, à ouvrir après l\'épreuve.</p></div>'
            f'</header>\n<div class="clock"><span class="t" id="t">1:30:00</span><button type="button" id="go" aria-pressed="false">Démarrer</button>'
            f'<span class="sp"><button type="button" id="rs">Remettre à zéro</button><button type="button" id="dl">Télécharger mes réponses</button><button type="button" id="clr">Effacer mes réponses</button></span></div>\n'
            f'{secs}<p class="foot">Vos réponses restent dans ce navigateur ; « Télécharger mes réponses » les enregistre dans un fichier texte (à faire corriger, ou à garder). Pour l\'épreuve sur papier, imprimez la page : chaque question a ses lignes.</p></div>\n'
            + TIMER_JS % {'key': key, 'dur': DUR, 'n': n})
    return head(tpl, f'WSET 3 Examen blanc {n}') + nb(body)


def key_page(x, tpl):
    n, qs = x['exam'], x['questions']
    rows = ''.join(f'<tr><td>Question {k} · {rich(q["title"])}</td><td><input type="number" min="0" max="25" step="0.5" id="s{k}" aria-label="Note question {k}"> / 25</td></tr>'
                   for k, q in enumerate(qs, 1))
    secs = ''
    for k, q in enumerate(qs, 1):
        fc, fl = FREQ[q['freq']]
        th = ''.join(f'<span class="th">{THEMES[t]}</span>' for t in q['themes'])
        tot = sum(p['pts'] for p in q['parts'])
        src = f'<p class="why">{rich(q["source"])}</p>' if q.get('source') else ''
        intro = f'<p class="intro">{rich(q["intro"])}</p>' if q.get('intro') else ''
        secs += (f'<section class="fiche saq" id="q{k}">\n<div class="fh"><span class="n">Q{k}</span><h2>{rich(q["title"])}</h2>'
                 f'<span class="meta"><span class="fq {fc}" title="{e(FTIP[q["freq"]])}">{fl}</span>{th}<span class="tot">{tot} pts</span></span></div>\n'
                 f'{src}{labels(q)}{intro}{"".join(part(p) for p in q["parts"])}\n</section>\n')
    body = (f'<div class="wrap mock"><header class="top"><div class="kicker">WSET Level 3 · examen blanc · corrigé</div>'
            f'<h1>Examen blanc {n} · <span>corrigé</span></h1>'
            f'<div class="rules"><p><b>Notez-vous honnêtement :</b> un point par idée juste, précise et reliée à la question. Une idée répétée ne compte qu\'une fois.</p>'
            f'<p><b>Plafond :</b> jamais plus de points que la partie n\'en vaut, même avec plus d\'idées.</p>'
            f'<p><b>« Expliquez » :</b> un fait sans son effet sur le raisin ou le vin vaut rarement le point.</p>'
            f'<p><b>Plusieurs réponses possibles :</b> « 5 idées parmi 8 » veut dire que 5 idées justes de la liste suffisent.</p></div>'
            f'<table class="score"><thead><tr><th>Question</th><th>Votre note</th></tr></thead><tbody>{rows}'
            f'<tr class="tt"><td>Total</td><td><span id="tot">—</span> <span class="grade" id="gr"></span></td></tr></tbody></table>'
            f'</header>\n{secs}</div>\n' + SCORE_JS % {'key': f'wset3-mock{n}-key'})
    return head(tpl, f'WSET 3 Examen blanc {n} · corrigé') + nb(body)


def main():
    tpl = open(sys.argv[1], encoding='utf-8').read()
    out = sys.argv[3]
    for f in sorted(glob.glob(os.path.join(sys.argv[2], 'exam*.json'))):
        x = json.load(open(f, encoding='utf-8'))
        assert len(x['questions']) == 4, f
        for q in x['questions']:
            assert sum(p['pts'] for p in q['parts']) == 25, (f, q['title'])
        n = x['exam']
        open(os.path.join(out, f'mock-{n}.html'), 'w', encoding='utf-8').write(paper(x, tpl))
        open(os.path.join(out, f'mock-{n}-answers.html'), 'w', encoding='utf-8').write(key_page(x, tpl))
        print(f'mock {n}: ' + ' | '.join(f'{q["title"]} ({"+".join(str(p["pts"]) for p in q["parts"])})' for q in x['questions']))


if __name__ == '__main__':
    main()
