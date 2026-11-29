"""Core of the climate maps: Map drawing helpers, sheet HTML and CSS. The sheets themselves are in climaps/*.py.
See climaps.py (renders them into emergency.html) and climaps/BRIEF.md (how to write a sheet)."""
import html
import json
import math
import os
import re
import sys
import urllib.request

e = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '.geo') + os.sep
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
FILES = {'countries10.geojson': 'ne_10m_admin_0_countries.geojson', 'countries50.geojson': 'ne_50m_admin_0_countries.geojson',
         'regions10.geojson': 'ne_10m_geography_regions_polys.geojson', 'rivers10.geojson': 'ne_10m_rivers_lake_centerlines.geojson'}
for local, remote in FILES.items():
    if not os.path.exists(D + local):
        print('downloading', remote)
        urllib.request.urlretrieve(NE + remote, D + local)
GEO = {}


def geo(name):
    if name not in GEO:
        GEO[name] = json.load(open(D + name, encoding='utf-8'))
    return GEO[name]


def rings(g):
    if g['type'] == 'Polygon':
        return g['coordinates']
    if g['type'] == 'MultiPolygon':
        return [r for p in g['coordinates'] for r in p]
    return []


def lines(g):
    if g['type'] == 'LineString':
        return [g['coordinates']]
    if g['type'] == 'MultiLineString':
        return g['coordinates']
    return []


def rich(t):
    return re.sub(r'&lt;(/?)(b|i|br)&gt;', r'<\1\2>', e(t))


class Map:
    """Equirectangular map scaled by cos(mid-latitude). Coordinates are (lon, lat)."""

    def __init__(self, key, b, width, fs=9.5, detail=10):
        self.key, self.b, self.w, self.fs = key, b, width, fs
        lon0, lon1, lat0, lat1 = b
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        self.h = width * (lat1 - lat0) / ((lon1 - lon0) * self.k)
        self.countries = geo('countries10.geojson' if detail == 10 else 'countries50.geojson')
        self.parts = []

    def xy(self, lon, lat):
        lon0, lon1, lat0, lat1 = self.b
        return (lon - lon0) / (lon1 - lon0) * self.w, (lat1 - lat) / (lat1 - lat0) * self.h

    def near(self, pts, pad=1.5):
        lon0, lon1, lat0, lat1 = self.b
        return any(lon0 - pad <= p[0] <= lon1 + pad and lat0 - pad <= p[1] <= lat1 + pad for p in pts)

    def d(self, pts, close):
        out, last = [], None
        for lon, lat in pts:
            x, y = self.xy(lon, lat)
            q = (round(x * 2) / 2, round(y * 2) / 2)
            if last and abs(q[0] - last[0]) + abs(q[1] - last[1]) < 1.0:
                continue
            out.append(('M' if not out else 'L') + f'{q[0]:g} {q[1]:g}')
            last = q
        return ''.join(out) + ('Z' if close and len(out) > 2 else '')

    def land(self, focus):
        for f in self.countries['features']:
            name = f['properties'].get('ADMIN') or f['properties'].get('NAME')
            for r in rings(f['geometry']):
                if len(r) > 3 and self.near(r):
                    self.parts.append(f'<path class="{"mf" if name in focus else "mo"}" d="{self.d(r, True)}"/>')

    def region(self, name, cls):
        """A Natural Earth geography region (mountain range, desert, plateau, valley) drawn with a class."""
        for f in geo('regions10.geojson')['features']:
            if (f['properties'].get('NAME') or '').upper() == name.upper():
                fill = {'cmt': ' fill="url(#hatch)"', 'cds': ' fill="url(#sand)"'}.get(cls, '')
                for r in rings(f['geometry']):
                    if self.near(r):
                        self.parts.append(f'<path class="{cls}"{fill} d="{self.d(r, True)}"/>')

    def rivers(self, names):
        for f in geo('rivers10.geojson')['features']:
            if f['properties'].get('name') in names:
                for l in lines(f['geometry']):
                    if self.near(l, 0.2):
                        self.parts.append(f'<path class="mr" d="{self.d(l, False)}"/>')

    def band(self, west, east, cls):
        """Area between two lines given as [(lon, lat)...] from north to south."""
        self.parts.append(f'<path class="{cls}" d="{self.d(list(west) + list(east)[::-1], True)}"/>')

    def poly(self, pts, cls):
        self.parts.append(f'<path class="{cls}" d="{self.d(pts, True)}"/>')

    def mountains(self, pts):
        """Hand-drawn mountain area (hatched), for ranges Natural Earth does not have or draws too coarsely."""
        self.parts.append(f'<path class="cmt" fill="url(#hatch)" d="{self.d(pts, True)}"/>')

    def desert(self, pts):
        self.parts.append(f'<path class="cds" fill="url(#sand)" d="{self.d(pts, True)}"/>')

    def arrow(self, pts, cls):
        P = [self.xy(*p) for p in pts]
        dd = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P)
        self.parts.append(f'<path class="ca {cls}" d="{dd}" marker-end="url(#{self.key}-{cls})"/>')

    def text(self, lon, lat, t, cls, anchor='middle', rot=0, size=1.0):
        x, y = self.xy(lon, lat)
        tr = f' transform="rotate({rot} {x:.0f} {y:.0f})"' if rot else ''
        lines_ = t.split('\n')
        fs = self.fs * size
        tsp = ''.join(f'<tspan x="{x:.0f}" dy="{0 if i == 0 else fs * 1.15:.1f}">{rich(s)}</tspan>' for i, s in enumerate(lines_))
        self.parts.append(f'<text class="{cls}" x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" style="font-size:{fs:.1f}px"{tr}>{tsp}</text>')

    def dot(self, lon, lat, name, note='', dx=5, dy=3, anchor='start', city=False, below=False):
        x, y = self.xy(lon, lat)
        fs = self.fs
        if city:
            self.parts.append(f'<rect class="mc" x="{x-2.3:.1f}" y="{y-2.3:.1f}" width="4.6" height="4.6"/>')
            self.parts.append(f'<text class="mct" x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anchor}" style="font-size:{fs*0.9:.1f}px">{e(name)}</text>')
            return
        self.parts.append(f'<circle class="md" cx="{x:.1f}" cy="{y:.1f}" r="3.2"/>')
        if note and below:
            nt = f'<tspan class="mst" x="{x+dx:.0f}" dy="{fs*1.05:.1f}" style="font-size:{fs*0.78:.1f}px">{e(note)}</tspan>'
        else:
            nt = f'<tspan class="mst" style="font-size:{fs*0.78:.1f}px"> {e(note)}</tspan>' if note else ''
        self.parts.append(f'<text class="mt" x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anchor}" style="font-size:{fs:.1f}px">{e(name)}{nt}</text>')

    def soil(self, lon, lat, t, anchor='start', size=1.0):
        """Soil label: a small brown swatch at (lon, lat), then the text (\n for a 2nd line) to its right
        (anchor='start') or to its left (anchor='end'). Legend key: 'sol'."""
        x, y = self.xy(lon, lat)
        fs = self.fs * 0.8 * size
        w, h = fs * 0.95, fs * 0.62
        rx = x if anchor == 'start' else x - w
        tx = x + w + fs * 0.35 if anchor == 'start' else x - w - fs * 0.35
        self.parts.append(f'<rect class="cslw" x="{rx:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1"/>')
        tsp = ''.join(f'<tspan x="{tx:.0f}" dy="{0 if i == 0 else fs * 1.15:.1f}">{rich(s)}</tspan>' for i, s in enumerate(t.split('\n')))
        self.parts.append(f'<text class="csl" x="{tx:.0f}" y="{y:.0f}" text-anchor="{anchor}" style="font-size:{fs:.1f}px">{tsp}</text>')

    def svg(self, title):
        k = self.key
        mk = ''.join(f'<marker id="{k}-{c}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
                     f'<path class="cm {c}" d="M0 0L10 5L0 10z"/></marker>' for c in ('cold', 'hot', 'air'))
        defs = (f'<defs><pattern id="{k}-hatch" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                f'<line class="chl" x1="0" y1="0" x2="0" y2="5"/></pattern>'
                f'<pattern id="{k}-sand" width="6" height="6" patternUnits="userSpaceOnUse"><circle class="csd" cx="1.5" cy="1.5" r=".9"/>'
                f'<circle class="csd" cx="4.5" cy="4.5" r=".9"/></pattern>{mk}</defs>')
        body = ''.join(self.parts).replace('url(#hatch)', f'url(#{k}-hatch)').replace('url(#sand)', f'url(#{k}-sand)')
        return (f'<figure class="cmap"><svg viewBox="0 0 {self.w:.0f} {self.h:.0f}" role="img" aria-label="{e(title)}">{defs}'
                f'<rect class="msea" x="0" y="0" width="{self.w:.0f}" height="{self.h:.0f}"/>{body}</svg>'
                f'<figcaption>{e(title)}</figcaption></figure>')


# ---------------------------------------------------------------- sheets

CSS = '''
/* climaps:css */
.fiche.clim .fh .n{background:var(--cool)}
.bar a.c{color:var(--cool);font-weight:600}
.cmaps{display:grid;gap:10px;align-items:end}\n.cch{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 14px}.cch p{margin:2px 0}\n.czoom{fill:none;stroke:var(--fg);stroke-width:1;stroke-dasharray:3 2}
.cmap{margin:0}.cmap svg{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:8px}
.cmap figcaption{font-family:var(--f-mono);font-size:10px;color:var(--muted);margin-top:3px;text-align:center}
.cleg{display:flex;flex-wrap:wrap;gap:4px 10px;font-size:11.5px;color:var(--muted);margin:6px 0 2px}
.cleg i{display:inline-block;width:14px;height:10px;border-radius:2px;vertical-align:-1px;margin-right:4px;border:1px solid var(--line)}
.cleg i.cool{background:var(--cool-bg)}.cleg i.warm{background:var(--warm-bg)}.cleg i.alt{background:var(--alt-bg)}.cleg i.dry{background:var(--med-bg)}
.cleg i.mnt{background:repeating-linear-gradient(45deg,var(--land),var(--land) 2px,var(--muted) 2px,var(--muted) 3px)}
.cleg i.sol{background:var(--med);width:11px;height:7px;vertical-align:0}
.cleg i.des{background:radial-gradient(circle,var(--med) 1px,transparent 1.3px) 0 0/4px 4px,var(--land)}
table.ce.ctab td{font-size:12.5px}table.ce.ctab td:first-child{width:16%}table.ce.ctab.do td:last-child{width:16%;color:var(--muted);font-size:11.5px}table.ce.ctab td:nth-child(2){width:38%}
.cz{stroke:none}.cz.cool{fill:var(--cool-bg)}.cz.warm{fill:var(--warm-bg)}.cz.alt{fill:var(--alt-bg)}.cz.dry{fill:var(--med-bg);opacity:.6}
.cmt{stroke:none}.chl{stroke:var(--muted);stroke-width:.9;opacity:.55}
.cds{stroke:none}.csd{fill:var(--med);opacity:.8}
.ca{fill:none;stroke-width:1.6;stroke-linecap:round}.ca.cold{stroke:var(--cool)}.ca.hot{stroke:var(--warm)}.ca.air{stroke:var(--cont);stroke-dasharray:3 2}
.cm.cold{fill:var(--cool)}.cm.hot{fill:var(--warm)}.cm.air{fill:var(--cont)}
.csl{font:600 8px var(--f-mono);fill:var(--fg)}.cslw{fill:var(--med)}
.cwt,.cat,.cht,.crg,.csl{paint-order:stroke;stroke:var(--land);stroke-width:2.6px;stroke-linejoin:round}
.cwt{font:italic 600 8px var(--f-body);fill:var(--cool)}.cat{font:italic 600 8px var(--f-body);fill:var(--cont)}
.cht{font:italic 600 8px var(--f-body);fill:var(--med)}.crg{font:600 8px var(--f-mono);letter-spacing:.08em;fill:var(--muted)}
@media (max-width:720px){.cmaps,.cch{grid-template-columns:1fr!important}}
@media print{.fiche.clim .cmap svg{max-height:none}table.ce.ctab td{font-size:7.6pt;padding:2px 5px}.fiche.clim h4{margin:6px 0 3px}.fiche.clim .ch>*{font-size:7.6pt}
  .cz,.cmt,.cds,.ca,.cm,.cslw,.cleg i{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
/* climaps:css-end */
'''


def sheet(s):
    leg = ''.join(f'<span><i class="{k}"></i>{e(t)}</span>' for k, t in s['legend'])
    blocks = ''
    for b in s['blocks']:
        do = any(r[3] for r in b['rows'])
        rows = ''.join(f'<tr><td>{rich(r[0])}</td><td>{rich(r[1])}</td><td class="v">{rich(r[2])}</td>' + (f'<td>{rich(r[3])}</td>' if do else '') + '</tr>'
                       for r in b['rows'])
        blocks += (f'<h4>{rich(b["h"])}</h4><div class="tw"><table class="ce ctab{" do" if do else ""}"><thead><tr><th>Zone</th><th>Climat, relief, sol</th>'
                   f'<th>Dans le verre</th>' + ('<th>DO, IG</th>' if do else '') + f'</tr></thead><tbody>{rows}</tbody></table></div>')
    maps = ''.join(f() for f in s['maps'])
    return (f'<section class="fiche clim" id="{s["id"]}">\n<div class="fh"><span class="n">{s["n"]}</span><h2>{rich(s["title"])}</h2>'
            f'<span class="tag">Carte climat</span></div>\n<p>{s["lede"]}</p>\n'
            f'<div class="cmaps" style="grid-template-columns:{s.get("cols") or ("minmax(0,33fr) minmax(0,67fr)" if len(s["maps"]) == 2 else "minmax(0,1fr)")}">{maps}</div><div class="cleg">{leg}</div>\n{blocks}\n</section>\n')


