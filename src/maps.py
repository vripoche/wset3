"""Small schematic maps for the Emergency Kit region sheets: real borders and rivers (Natural Earth),
book regions as area labels, key appellations as dots placed at their coordinates, with their status.
Usage: maps.py [out.json]  -> writes {sheet_id: [figure html, ...]} (default src/.geo/maps.json)."""
import json
import math

import os
import sys
import urllib.request

# Natural Earth public-domain data, downloaded once into src/.geo (not part of the deliverables)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.geo') + os.sep
NE = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'
FILES = {'countries10.geojson': 'ne_10m_admin_0_countries.geojson', 'countries50.geojson': 'ne_50m_admin_0_countries.geojson',
         'rivers10.geojson': 'ne_10m_rivers_lake_centerlines.geojson', 'admin1_50.geojson': 'ne_50m_admin_1_states_provinces_lakes.geojson'}
os.makedirs(D, exist_ok=True)
for local, remote in FILES.items():
    if not os.path.exists(D + local):
        print('downloading', remote)
        urllib.request.urlretrieve(NE + remote, D + local)
OUT = sys.argv[1] if len(sys.argv) > 1 else D + 'maps.json'
C10 = json.load(open(D + 'countries10.geojson'))
C50 = json.load(open(D + 'countries50.geojson'))
RIV = json.load(open(D + 'rivers10.geojson'))
ADM = json.load(open(D + 'admin1_50.geojson'))


def rings(geom):
    if geom['type'] == 'Polygon':
        return geom['coordinates']
    if geom['type'] == 'MultiPolygon':
        return [r for p in geom['coordinates'] for r in p]
    return []


def lines(geom):
    if geom['type'] == 'LineString':
        return [geom['coordinates']]
    if geom['type'] == 'MultiLineString':
        return geom['coordinates']
    return []


class Map:
    def __init__(self, title, lon0, lon1, lat0, lat1, width=300, detail=10, fs=None):
        self.title, self.b = title, (lon0, lon1, lat0, lat1)
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        self.w = width
        self.h = width * (lat1 - lat0) / ((lon1 - lon0) * self.k)
        self.src = C10 if detail == 10 else C50
        self.fs = fs or max(9.5, self.h / 25)
        self.u = self.fs / 9.5
        self.parts = []

    def xy(self, lon, lat):
        lon0, lon1, lat0, lat1 = self.b
        return ((lon - lon0) / (lon1 - lon0) * self.w, (lat1 - lat) / (lat1 - lat0) * self.h)

    def near(self, pts, pad=1.0):
        lon0, lon1, lat0, lat1 = self.b
        return any(lon0 - pad <= p[0] <= lon1 + pad and lat0 - pad <= p[1] <= lat1 + pad for p in pts)

    def path(self, pts, close):
        d, last = [], None
        xs, ys = [], []
        for lon, lat in pts:
            x, y = self.xy(lon, lat)
            xs.append(x); ys.append(y)
            q = (round(x * 2) / 2, round(y * 2) / 2)
            if last and abs(q[0] - last[0]) + abs(q[1] - last[1]) < 1.2:
                continue
            d.append(('M' if not d else 'L') + f'{q[0]:g} {q[1]:g}')
            last = q
        if close and (max(xs) - min(xs) < 2.5 and max(ys) - min(ys) < 2.5):
            return ''
        return ''.join(d) + ('Z' if close else '')

    def land(self, focus):
        for f in self.src['features']:
            name = f['properties'].get('ADMIN') or f['properties'].get('NAME')
            for r in rings(f['geometry']):
                if len(r) < 4 or not self.near(r):
                    continue
                cls = 'mf' if name in focus else 'mo'
                d = self.path(r, True)
                if d:
                    self.parts.append(f'<path class="{cls}" d="{d}"/>')

    def admin1(self, country, names=None):
        for f in ADM['features']:
            p = f['properties']
            if p.get('admin') != country:
                continue
            if names and p.get('name') not in names:
                continue
            for r in rings(f['geometry']):
                if self.near(r):
                    d = self.path(r, True)
                    if d:
                        self.parts.append(f'<path class="ma" d="{d}"/>')

    def rivers(self, names):
        for f in RIV['features']:
            n = f['properties'].get('name')
            if n not in names:
                continue
            for l in lines(f['geometry']):
                if self.near(l, 0.2):
                    self.parts.append(f'<path class="mr" d="{self.path(l, False)}"/>')

    def zone(self, pts, half):
        """Schematic vineyard band along a line (half-width in px)."""
        P = [self.xy(*p) for p in pts]
        L, R = [], []
        for i, (x, y) in enumerate(P):
            a = P[max(i - 1, 0)]; b = P[min(i + 1, len(P) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            n = math.hypot(dx, dy) or 1
            nx, ny = -dy / n * half, dx / n * half
            L.append((x + nx, y + ny)); R.append((x - nx, y - ny))
        ring = L + R[::-1]
        d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in ring) + 'Z'
        self.parts.append(f'<path class="mz" d="{d}"/>')

    def blob(self, lon, lat, r):
        x, y = self.xy(lon, lat)
        self.parts.append(f'<circle class="mz" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>')

    def line(self, pts):
        self.parts.append(f'<path class="mr" d="{self.path(pts, False)}"/>')

    def area(self, lon, lat, text, anchor='middle'):
        x, y = self.xy(lon, lat)
        self.parts.append(f'<text class="mrg" x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" style="font-size:{self.fs*0.84:.1f}px">{text}</text>')

    def water(self, lon, lat, text, anchor='middle'):
        x, y = self.xy(lon, lat)
        self.parts.append(f'<text class="mw" x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" style="font-size:{self.fs*0.9:.1f}px">{text}</text>')

    def dot(self, lon, lat, name, status='', dx=5, dy=4, anchor='start', key=True, city=False):
        x, y = self.xy(lon, lat)
        u, fs = self.u, self.fs
        dx, dy = dx * u, dy * u
        if city:
            self.parts.append(f'<rect class="mc" x="{x-2.5*u:.1f}" y="{y-2.5*u:.1f}" width="{5*u:.1f}" height="{5*u:.1f}"/>')
            self.parts.append(f'<text class="mct" x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anchor}" style="font-size:{fs*0.9:.1f}px">{name}</text>')
            return
        self.parts.append(f'<circle class="{"md" if key else "md2"}" cx="{x:.1f}" cy="{y:.1f}" r="{(3.6 if key else 2.8)*u:.1f}"/>')
        st = f'<tspan class="mst" style="font-size:{fs*0.8:.1f}px"> {status}</tspan>' if status else ''
        self.parts.append(f'<text class="mt" x="{x+dx:.0f}" y="{y+dy:.0f}" text-anchor="{anchor}" style="font-size:{fs:.1f}px">{name}{st}</text>')

    def svg(self):
        return (f'<figure class="map"><svg viewBox="0 0 {self.w:.0f} {self.h:.0f}" role="img" aria-label="{self.title}">'
                f'<rect class="msea" x="0" y="0" width="{self.w:.0f}" height="{self.h:.0f}"/>'
                + ''.join(self.parts) + f'</svg><figcaption>{self.title}</figcaption></figure>')


M = {}

# ---- 12 Bordeaux
m = Map('Bordeaux · AOC', -1.75, 0.75, 44.42, 45.62, 330)
m.land({'France'})
m.rivers({'Garonne', 'Dordogne'})
m.line([(-0.55, 45.03), (-0.70, 45.20), (-0.80, 45.33), (-0.97, 45.50), (-1.05, 45.57)])
m.water(-0.93, 45.40, 'Gironde', 'end')
m.water(-0.30, 44.60, 'Garonne', 'start')
m.water(0.30, 45.00, 'Dordogne', 'start')
m.area(-1.12, 44.98, 'RIVE GAUCHE')
m.area(0.25, 45.10, 'RIVE DROITE')
m.area(-0.25, 44.70, 'ENTRE-DEUX-MERS')
m.dot(-0.58, 44.84, 'Bordeaux', city=True, dx=6, dy=4)
m.dot(-0.75, 45.20, 'Pauillac', 'AOC', -7, 4, 'end')
m.dot(-0.67, 45.04, 'Margaux', 'AOC', -7, 4, 'end')
m.dot(-0.63, 44.78, 'Pessac-Léognan', 'AOC', -7, 8, 'end')
m.dot(-0.34, 44.53, 'Sauternes', 'AOC', 7, 4)
m.dot(-0.16, 44.89, 'Saint-Émilion', 'AOC', 7, 10)
m.dot(-0.20, 44.93, 'Pomerol', 'AOC', 7, -4)
M['f08'] = [m.svg()]

# ---- 13 Bourgogne, Beaujolais
m = Map('Bourgogne et Beaujolais · AOC', 2.9, 6.5, 45.80, 47.98, 300)
m.land({'France'})
m.rivers({'Sane', 'Saône', 'Yonne', 'Rhône', 'Rhne'})
m.water(5.05, 46.62, 'Saône', 'start')
m.water(3.55, 47.62, 'Yonne', 'end')
m.area(4.02, 47.66, 'CHABLIS', 'start')
m.area(5.20, 47.10, 'CÔTE D\'OR', 'start')
m.area(5.05, 46.86, 'CÔTE CHALONNAISE', 'start')
m.area(5.05, 46.45, 'MÂCONNAIS', 'start')
m.area(4.40, 45.90, 'BEAUJOLAIS', 'end')
m.dot(3.80, 47.81, 'Chablis', 'AOC', 7, 4)
m.dot(5.04, 47.32, 'Dijon', city=True, dx=7, dy=4)
m.dot(4.97, 47.23, 'Gevrey-Chambertin', 'AOC', -7, 0, 'end')
m.dot(4.95, 47.16, 'Vosne-Romanée', 'AOC', -7, 10, 'end')
m.dot(4.77, 46.98, 'Meursault', 'AOC', -7, 6, 'end')
m.dot(4.75, 46.29, 'Pouilly-Fuissé', 'AOC', -7, 0, 'end')
m.dot(4.72, 46.21, 'Moulin-à-Vent', 'AOC', -7, 6, 'end')
m.dot(4.67, 46.16, 'Morgon', 'AOC', -7, 14, 'end')
M['f09'] = [m.svg()]

# ---- 14 Alsace, Loire, Champagne (France scale)
m = Map('Alsace, Val de Loire, Champagne · AOC', -6.6, 8.4, 42.2, 51.2, 300, detail=50)
m.land({'France'})
m.rivers({'Loire', 'Rhein', 'Rhine'})
m.dot(-1.55, 47.22, 'Muscadet', 'AOC', -6, 14, 'end')
m.dot(-0.55, 47.40, 'Savennières', 'AOC', -4, -10, 'end')
m.dot(0.82, 47.40, 'Vouvray', 'AOC', 4, -8, 'start')
m.dot(0.24, 47.17, 'Chinon', 'AOC', 0, 16, 'middle')
m.dot(2.84, 47.33, 'Sancerre', 'AOC', 6, 4)
m.dot(7.35, 48.08, 'Alsace', 'AOC', -6, 4, 'end')
m.dot(4.03, 49.05, 'Champagne', 'AOC', 6, -4)
m.dot(2.35, 48.86, 'Paris', city=True, dx=-6, dy=4, anchor='end')
M['f10'] = [m.svg()]

# ---- 15 Rhône and South of France
m = Map('Rhône et Sud de la France · AOC, IGP', 2.0, 7.8, 42.35, 45.75, 320)
m.land({'France'})
m.rivers({'Rhône'})
m.area(5.55, 45.25, 'RHÔNE SEPT.', 'start')
m.area(5.35, 44.40, 'RHÔNE MÉRID.', 'start')
m.area(2.9, 43.62, 'LANGUEDOC')
m.area(6.4, 43.75, 'PROVENCE')
m.area(2.75, 42.95, 'ROUSSILLON')
m.dot(4.78, 45.49, 'Côte-Rôtie', 'AOC', -6, 0, 'end')
m.dot(4.77, 45.42, 'Condrieu', 'AOC', -6, 10, 'end')
m.dot(4.84, 45.07, 'Hermitage', 'AOC', 6, 4)
m.dot(4.83, 44.06, 'Châteauneuf-du-Pape', 'AOC', 6, -2)
m.dot(4.70, 43.98, 'Tavel', 'AOC', -7, 12, 'end')
m.dot(5.95, 43.40, 'Côtes de Provence', 'AOC', 0, 14, 'middle')
m.dot(3.30, 43.45, 'Pays d\'Oc', 'IGP', 0, 16, 'middle', key=False)
M['f11'] = [m.svg()]

# ---- 16 Germany, Austria, Tokaj + Greece
m = Map('Allemagne, Autriche, Hongrie', 4.4, 22.8, 46.4, 51.2, 360, detail=50)
m.land({'Germany', 'Austria', 'Hungary'})
m.rivers({'Rhein', 'Rhine', 'Mosel', 'Danube', 'Donau'})
m.dot(7.05, 49.92, 'Mosel', '', -7, 4, 'end')
m.dot(8.05, 50.02, 'Rheingau', '', 6, -5)
m.dot(8.15, 49.35, 'Pfalz', '', 6, 10)
m.dot(15.42, 48.37, 'Wachau', 'DAC', -7, 4, 'end')
m.dot(16.4, 48.65, 'Weinviertel', 'DAC', 6, -6)
m.dot(16.75, 47.85, 'lac de Neusiedl', '', 6, 5, key=False)
m.area(16.45, 47.30, 'BURGENLAND', 'end')
m.area(16.40, 47.86, 'NIEDERÖSTERREICH', 'end')
m.dot(21.4, 48.12, 'Tokaj', 'OEM', -6, -7, 'middle')
g = Map('Grèce · POP', 19.8, 27.2, 35.2, 41.6, 170, detail=50)
g.land({'Greece'})
g.dot(22.07, 40.63, 'Naoussa', 'POP', 6, 4)
g.dot(22.66, 37.82, 'Nemea', 'POP', -6, -6, 'end')
g.dot(25.43, 36.40, 'Santorin', 'POP', -6, 12, 'middle')
M['f12'] = [m.svg(), g.svg()]

# ---- 17 Italy (north and centre: the regions of sheet 17)
m = Map('Italie du Nord et centrale · DOCG, DOC', 6.6, 13.9, 42.2, 46.9, 300, detail=50)
m.land({'Italy'})
m.rivers({'Po'})
m.area(7.75, 45.75, 'PIÉMONT', 'middle')
m.area(12.2, 46.55, 'VÉNÉTIE', 'middle')
m.area(11.9, 42.55, 'TOSCANE', 'middle')
m.dot(7.94, 44.61, 'Barolo', 'DOCG', 0, 16, 'middle')
m.dot(8.08, 44.73, 'Barbaresco', 'DOCG', 7, 6)
m.dot(8.20, 44.90, 'Asti', 'DOCG', 7, -4)
m.dot(10.90, 45.53, 'Amarone', 'DOCG', -7, -2, 'end')
m.dot(11.25, 45.42, 'Soave', 'DOC', 7, 12)
m.dot(12.10, 45.88, 'Prosecco', 'DOC', -7, -6, 'end')
m.dot(11.30, 43.50, 'Chianti Classico', 'DOCG', -7, -4, 'end')
m.dot(11.49, 43.06, 'Brunello', 'DOCG', 7, 8)
m.dot(10.60, 43.23, 'Bolgheri', 'DOC', -7, 10, 'end')
M['f13'] = [m.svg()]

# ---- 18 Spain, Portugal
m = Map('Espagne et Portugal · DOCa, DO, DOC', -12.6, 4.2, 35.8, 44.1, 340, detail=50)
m.land({'Spain', 'Portugal'})
m.rivers({'Duero', 'Ebro'})
m.area(-2.3, 42.95, 'HAUT-ÈBRE', 'middle')
m.area(1.2, 41.75, 'CATALOGNE', 'middle')
m.area(-4.5, 42.30, 'VALLÉE DU DUERO', 'middle')
m.area(-7.6, 43.35, 'NORD-OUEST', 'middle')
m.dot(-2.45, 42.45, 'Rioja', 'DOCa', 6, 4)
m.dot(-3.70, 41.65, 'Ribera del Duero', 'DO', 0, 16, 'middle')
m.dot(0.80, 41.20, 'Priorat', 'DOCa', 7, 12)
m.dot(-8.70, 42.40, 'Rías Baixas', 'DO', -7, 4, 'end')
m.dot(-6.13, 36.68, 'Jerez', 'DO', 6, 4)
m.dot(-7.55, 41.17, 'Douro', 'DOC', 0, 16, 'middle')
m.dot(-8.40, 41.75, 'Vinho Verde', 'DOC', -7, 4, 'end')
M['f14'] = [m.svg()]

# ---- 19 Americas
u = Map('Californie, Oregon, Washington · AVA', -127.5, -113.5, 37.0, 48.6, 210, detail=50, fs=13)
u.land({'United States of America', 'Canada'})
u.admin1('United States of America', {'California', 'Oregon', 'Washington'})
u.rivers({'Columbia'})
u.dot(-122.30, 38.50, 'Napa Valley', 'AVA', 7, 2)
u.dot(-122.86, 38.50, 'Sonoma', 'AVA', 7, -12)
u.dot(-122.35, 38.25, 'Los Carneros', 'AVA', 7, 14)
u.dot(-123.0, 45.0, 'Willamette', 'AVA', 6, 4)
u.dot(-119.3, 46.3, 'Columbia Valley', 'AVA', 0, -8, 'middle')
n = Map('Ontario, New York · VQA, AVA', -81.2, -74.8, 41.4, 45.0, 165, detail=50)
n.land({'United States of America', 'Canada'})
n.dot(-79.30, 43.15, 'Niagara', 'VQA', 6, -5)
n.dot(-76.90, 42.60, 'Finger Lakes', 'AVA', -6, 14, 'middle')
s = Map('Chili, Argentine · DO, IG', -81.0, -63.0, -36.0, -24.0, 220, detail=50, fs=11.5)
s.land({'Chile', 'Argentina'})
s.dot(-71.40, -33.30, 'Casablanca', 'DO', -6, -4, 'end')
s.dot(-70.70, -33.70, 'Maipo', 'DO', -6, 8, 'end')
s.dot(-71.30, -34.60, 'Colchagua', 'DO', -6, 10, 'end')
s.dot(-68.85, -32.90, 'Mendoza', 'IG', 0, -9, 'middle')
s.dot(-69.20, -33.60, 'Valle de Uco', 'IG', 6, 10)
s.dot(-65.98, -26.07, 'Salta', 'IG', -6, 4, 'end')
M['f15'] = [u.svg(), n.svg(), s.svg()]

# ---- 20 South Africa, Australia, New Zealand
a = Map('Afrique du Sud · WO', 17.6, 20.6, -34.95, -32.6, 165)
a.land({'South Africa'})
a.dot(18.42, -33.92, 'Le Cap', city=True, dx=-5, dy=4, anchor='end')
a.dot(18.86, -33.93, 'Stellenbosch', 'WO', 6, 4)
a.dot(18.75, -33.40, 'Swartland', 'WO', 6, 0)
a.dot(19.05, -34.15, 'Elgin', 'WO', 6, 4)
a.dot(19.25, -34.40, 'Walker Bay', 'WO', 6, 8)
o = Map('Australie · GI', 112.5, 154.5, -44.0, -24.0, 200, detail=50)
o.land({'Australia'})
o.admin1('Australia')
o.dot(138.95, -34.53, 'Barossa', 'GI', 7, 12)
o.dot(138.60, -33.83, 'Clare', 'GI', -7, -6, 'end')
o.dot(140.83, -37.29, 'Coonawarra', 'GI', -6, 12, 'end')
o.dot(151.30, -32.75, 'Hunter', 'GI', -6, -4, 'end')
o.dot(115.07, -33.95, 'Margaret River', 'GI', 4, 16)
o.dot(145.50, -37.70, 'Yarra', 'GI', 4, 12)
z = Map('Nouvelle-Zélande · GI', 166.0, 179.0, -47.5, -34.2, 130, detail=50)
z.land({'New Zealand'})
z.dot(173.95, -41.50, 'Marlborough', 'GI', -7, 4, 'end')
z.dot(169.20, -45.03, 'Central Otago', 'GI', 6, 4)
z.dot(176.80, -39.60, "Hawke's Bay", 'GI', -6, -6, 'end')
M['f16'] = [a.svg(), o.svg(), z.svg()]

json.dump(M, open(OUT, 'w'), ensure_ascii=False)
print({k: sum(len(x) for x in v) for k, v in M.items()})
