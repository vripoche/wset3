"""Carte climat : Californie, Oregon, Washington (et Okanagan, Canada)."""
from climap_core import Map, rings

US = 'United States of America'


def outline(m, focus):
    """Redraw the coastline of the focus countries over the climate zones (the zones are drawn over the sea too)."""
    for f in m.countries['features']:
        if f['properties'].get('ADMIN') in focus:
            for r in rings(f['geometry']):
                if len(r) > 3 and m.near(r):
                    m.parts.append(f'<path class="mf" style="fill:none" d="{m.d(r, True)}"/>')


def usa_overview():
    m = Map('cm-usa-o', (-128.0, -114.3, 34.3, 50.3), 230, fs=9.2, detail=50)
    m.land({US, 'Canada'})
    # schematic zones
    m.poly([(-121.0, 50.5), (-114.2, 50.5), (-114.2, 44.6), (-121.3, 44.6), (-121.35, 46.5), (-120.9, 48.6)], 'cz dry')
    m.poly([(-128.1, 50.5), (-121.6, 50.5), (-121.45, 48.6), (-121.75, 46.5), (-121.9, 44.0), (-122.6, 42.0), (-123.3, 40.2),
            (-122.6, 38.6), (-121.9, 37.8), (-121.25, 36.5), (-120.35, 35.3), (-119.4, 34.4), (-119.2, 33.9), (-128.1, 33.9)], 'cz cool')
    m.region('Central Valley', 'cz warm')
    m.region('CASCADE RANGE', 'cmt')
    m.region('COAST RANGES', 'cmt')
    m.region('SIERRA NEVADA', 'cmt')
    outline(m, {US, 'Canada', 'Mexico'})
    m.rivers({'Columbia', 'Willamette'})
    m.poly([(-124.25, 39.2), (-119.4, 39.2), (-119.4, 36.25), (-124.25, 36.25)], 'czoom')
    m.text(-119.3, 36.45, 'zoom', 'crg', anchor='start', size=0.8)
    m.arrow([(-127.2, 49.8), (-127.0, 42.0), (-125.6, 34.6)], 'cold')
    m.text(-127.55, 44.0, 'courant de Californie (froid)', 'cwt', rot=-90)
    m.text(-126.3, 47.75, 'pluie', 'cwt', size=0.85)
    m.arrow([(-126.6, 47.3), (-124.6, 47.3)], 'cold')
    m.text(-115.6, 47.0, 'ombre\npluvio-\nmétrique', 'cht', size=0.88)
    m.soil(-119.9, 45.9, 'sable, loess')
    m.soil(-123.2, 43.75, 'volcanique,\nloess', anchor='end')
    m.text(-121.35, 44.2, 'CASCADES', 'crg', rot=-82, size=0.85)
    m.dot(-122.68, 45.52, 'Portland', city=True, dx=-4, dy=-3, anchor='end')
    m.dot(-122.33, 47.6, 'Seattle', city=True, dx=-4, dy=-3, anchor='end')
    m.dot(-123.05, 44.95, 'Willamette', '', -5, 10, 'end')
    m.dot(-119.55, 49.45, 'Okanagan', '(Canada)', 5, -2, below=True)
    m.dot(-120.25, 46.4, 'Yakima', '', -5, 10, 'end')
    m.dot(-119.1, 46.6, 'Columbia Valley', '', -4, -6, 'middle')
    m.dot(-120.69, 35.63, 'Paso Robles', '', 5, 3)
    m.dot(-120.35, 34.93, 'Santa Maria', '', 5, 4)
    return m.svg('Vue d\'ensemble (zones schématiques)')


# Coast Ranges drawn by hand (schematic): Natural Earth's polygon also covers the valleys
RANGES = [
    [(-123.75, 39.25), (-123.35, 39.25), (-123.1, 38.95), (-122.95, 38.88), (-123.15, 38.85), (-123.5, 39.05)],
    [(-123.0, 39.25), (-122.7, 39.25), (-122.6, 38.9), (-122.85, 38.92)],
    [(-122.78, 38.83), (-122.62, 38.8), (-122.42, 38.5), (-122.38, 38.36), (-122.48, 38.36), (-122.6, 38.55), (-122.75, 38.72)],
    [(-122.55, 38.85), (-122.32, 38.85), (-122.15, 38.42), (-122.2, 38.3), (-122.3, 38.42), (-122.45, 38.68)],
    [(-122.45, 37.6), (-122.25, 37.55), (-121.75, 37.03), (-121.95, 36.98), (-122.4, 37.35)],
    [(-122.0, 37.92), (-121.7, 37.88), (-121.3, 37.2), (-120.7, 36.45), (-120.95, 36.25), (-121.45, 36.85), (-121.85, 37.45)],
    [(-121.95, 36.48), (-121.7, 36.45), (-121.25, 36.25), (-121.45, 36.2)],
]


def usa_zoom():
    m = Map('cm-usa-z', (-124.25, -119.4, 36.25, 39.2), 340, fs=9.2, detail=10)
    m.land({US})
    m.poly([(-124.3, 39.3), (-123.3, 39.3), (-123.2, 39.0), (-123.05, 38.8), (-122.95, 38.6), (-122.75, 38.42), (-122.5, 38.3),
            (-122.25, 38.2), (-122.05, 38.12), (-122.0, 37.85), (-122.0, 37.5), (-121.85, 37.2), (-121.65, 36.9), (-121.4, 36.65),
            (-121.1, 36.4), (-120.9, 36.15), (-124.3, 36.15)], 'cz cool')
    m.region('Central Valley', 'cz warm')
    m.poly([(-122.62, 38.62), (-122.5, 38.66), (-122.3, 38.45), (-122.38, 38.36), (-122.48, 38.42)], 'cz warm')
    m.poly([(-122.98, 38.82), (-122.8, 38.86), (-122.7, 38.66), (-122.86, 38.62)], 'cz warm')
    for pts in RANGES:
        m.mountains(pts)
    m.region('SIERRA NEVADA', 'cmt')
    outline(m, {US})
    m.rivers({'Sacramento', 'San Joaquin'})
    m.arrow([(-124.05, 39.1), (-124.0, 37.6), (-123.75, 36.4)], 'cold')
    m.text(-123.88, 36.9, 'courant de\nCalifornie', 'cwt', anchor='start', size=0.88)
    m.arrow([(-123.35, 37.78), (-122.5, 37.81), (-122.38, 38.0), (-122.36, 38.18)], 'cold')
    m.arrow([(-122.25, 38.03), (-121.85, 38.03), (-121.42, 38.1)], 'cold')
    m.arrow([(-123.6, 38.42), (-123.0, 38.47)], 'cold')
    m.arrow([(-122.55, 36.75), (-121.9, 36.75), (-121.45, 36.48)], 'cold')
    m.text(-123.45, 37.98, 'brouillard par\nles brèches', 'cwt', anchor='start', size=0.88)
    m.text(-121.95, 37.9, 'brises du delta', 'cwt', anchor='start', size=0.85)
    m.text(-122.6, 36.55, 'vents froids\nde la baie', 'cwt', anchor='end', size=0.85)
    m.text(-120.75, 37.55, 'CENTRAL VALLEY :\ntrès chaud, irrigué,\nvolumes', 'cht', size=0.88)
    m.text(-119.75, 38.4, 'SIERRA NEVADA', 'crg', rot=60, size=0.85)
    m.text(-123.75, 38.85, 'PACIFIQUE', 'mw', size=0.85)
    m.dot(-122.42, 37.77, 'San Francisco', city=True, dx=-5, dy=12, anchor='end')
    m.soil(-122.18, 38.6, 'volcanique en montagne')
    m.dot(-123.45, 39.05, 'Mendocino', '(Anderson Valley)', 5, 3)
    m.dot(-122.85, 38.72, 'Alexander Valley', 'chaud', 5, -3)
    m.dot(-123.12, 38.55, 'Sonoma Coast', '', -5, 3, 'end')
    m.dot(-122.86, 38.46, 'Russian River', '', -5, 12, 'end')
    m.dot(-122.42, 38.45, 'Napa Valley', '', 5, 3)
    m.dot(-122.33, 38.25, 'Los Carneros', 'frais', 5, 4)
    m.dot(-121.27, 38.13, 'Lodi', '', 5, 4)
    m.dot(-122.05, 37.15, 'Santa Cruz Mtns', 'altitude', 5, 3, below=True)
    m.dot(-121.32, 36.38, 'Monterey', '', 5, 3)
    return m.svg('Zoom : baie de San Francisco, North Coast')


SHEET = {'id': 'c-usa', 'after': 'f15', 'order': 1, 'title': 'Carte · Californie, Oregon, Washington', 'maps': [usa_overview, usa_zoom],
     'lede': 'Sur la côte ouest, tout dépend de la <b>distance à la mer froide</b> : le brouillard du Pacifique rafraîchit les vallées ouvertes '
             'sur l\'océan, l\'intérieur reste chaud. Au nord, <b>les Cascades</b> séparent l\'Oregon frais du Washington désertique.',
     'legend': [('cool', 'Influence du Pacifique : frais'), ('warm', 'Intérieur abrité : chaud'), ('dry', 'Ombre pluviométrique : désert'),
                ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Californie : la mer froide contre la chaleur de l\'intérieur', 'rows': [
             ['Côte et brèches', 'Courant froid : brouillard entré par les brèches (Golden Gate, baie de San Pablo), vents frais',
              'maturation lente → acidité élevée : pinot noir, chardonnay ; mousseux (Los Carneros)',
              'Sonoma Coast, Russian River Valley, Los Carneros'],
             ['Napa Valley', 'Fond : brouillard le matin, après-midi chauds ; alluvions, « benches » (cônes drainants). Montagne : au-dessus du brouillard, sols volcaniques pauvres',
              'cabernet sauvignon très mûr, fort en alcool, tannins mûrs ; plus puissants en montagne',
              'Oakville, Rutherford, Howell Mountain'],
             ['Intérieur de Sonoma', 'Loin de la mer, à l\'abri des collines : chaud', 'cabernet sauvignon, merlot ; zinfandel (Dry Creek)',
              'Alexander Valley, Dry Creek Valley'],
             ['Central Coast', 'Vallées est-ouest ouvertes sur le Pacifique, vents froids de la baie ; Paso Robles : nuits fraîches',
              'pinot noir, chardonnay à l\'acidité élevée ; Paso Robles : cépages rhodaniens, zinfandel',
              'Santa Maria Valley, Monterey, Paso Robles'],
             ['Central Valley', 'Plate, très chaude, irriguée ; Lodi : brises du delta',
              'fruit mûr, fort en alcool, entrée de gamme (~70 % des volumes) ; zinfandel (Lodi)', 'Lodi'],
         ]},
         {'h': 'Nord-ouest : les Cascades coupent le climat en deux', 'rows': [
             ['Oregon', 'Océanique tempéré, à l\'abri de la chaîne côtière ; pluie possible aux vendanges ; volcanique, loess',
              'pinot noir corps léger à moyen, acidité élevée, fruits rouges', 'Willamette Valley'],
             ['Washington', 'Ombre pluviométrique des Cascades, irrigation ; 46° N : longues journées, nuits fraîches ; sable, loess',
              'fruit mûr, acidité moyenne(+) : cabernet sauvignon, merlot, syrah, riesling', 'Columbia Valley, Yakima Valley'],
             ['Canada', 'Okanagan : semi-aride, à l\'abri des pluies, lac modérateur ; Niagara : lac Ontario',
              'Okanagan : merlot, cabernet au sud ; Niagara : vin de glace', 'Okanagan Valley, Niagara Peninsula'],
         ]},
     ],}
