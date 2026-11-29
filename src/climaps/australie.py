"""Carte climat : Australie."""
from climap_core import Map, rings

AU = 'Australia'


def outline(m, focus):
    """Redraw the coastline over the climate zones (the zones are drawn over the sea too)."""
    for f in m.countries['features']:
        if f['properties'].get('ADMIN') in focus:
            for r in rings(f['geometry']):
                if len(r) > 3 and m.near(r):
                    m.parts.append(f'<path class="mf" style="fill:none" d="{m.d(r, True)}"/>')


def au_overview():
    m = Map('cm-aus-o', (112.8, 155.0, -44.2, -22.0), 326, fs=9.2, detail=50)
    m.land({AU})
    m.poly([(118.0, -21.5), (151.5, -21.5), (149.5, -30.0), (147.5, -34.5), (145.0, -36.3), (141.5, -36.2), (139.6, -35.0),
            (138.3, -33.0), (135.0, -32.0), (125.0, -31.0), (118.5, -30.5)], 'cz dry')
    m.poly([(113.0, -32.6), (116.0, -32.6), (116.3, -34.2), (118.5, -34.6), (118.5, -36.0), (113.0, -36.0)], 'cz cool')
    m.poly([(139.6, -36.3), (141.5, -36.6), (145.0, -37.2), (147.5, -37.6), (148.5, -38.0), (148.5, -44.5), (139.6, -44.5)], 'cz cool')
    m.region('GREAT DIVIDING RANGE', 'cmt')
    outline(m, {AU})
    m.rivers({'Murray', 'Darling'})
    m.poly([(137.5, -33.0), (140.85, -33.0), (140.85, -36.1), (137.5, -36.1)], 'czoom')
    m.text(139.2, -32.4, 'zoom', 'crg', size=0.8)
    for lo in (141.3, 145.6):
        m.arrow([(lo, -41.0), (lo, -38.8)], 'cold')
    m.text(128.5, -41.6, 'SOUTHERN OCEAN :\ncourants froids', 'cwt', size=0.9)
    m.arrow([(113.6, -34.0), (114.7, -34.0)], 'cold')
    m.text(116.5, -37.3, 'OCÉAN\nINDIEN', 'mw', size=0.85)
    m.text(130.0, -28.8, 'intérieur chaud et sec :\nirrigation (Murray)', 'cht', size=0.88)
    m.text(150.9, -28.0, 'subtropical\nhumide', 'cht', anchor='middle', size=0.85)
    m.dot(115.1, -33.95, 'Margaret River', '', 5, -5)
    m.dot(140.83, -37.28, 'Coonawarra', '', -5, 3, 'end')
    m.soil(140.5, -39.1, 'terra rossa\nsur calcaire', anchor='end')
    m.dot(145.5, -37.7, 'Yarra Valley', '', 5, -4)
    m.dot(146.05, -34.3, 'Riverina', '', 5, 3)
    m.dot(151.2, -32.75, 'Hunter', '', -5, -4, 'end')
    m.dot(147.1, -41.6, 'Tasmanie', '', -5, 3, 'end')
    return m.svg('Vue d\'ensemble (zones schématiques)')


# lower Murray, from Morgan to lake Alexandrina (missing from Natural Earth's centrelines)
LOWER_MURRAY = [(139.67, -34.03), (139.6, -34.25), (139.62, -34.4), (139.45, -34.65), (139.3, -34.92), (139.27, -35.12), (139.38, -35.3),
                (139.3, -35.42)]


def au_zoom():
    m = Map('cm-aus-z', (137.5, 140.85, -36.1, -33.0), 184, fs=9.2, detail=10)
    m.land({AU})
    m.poly([(139.3, -32.9), (141.0, -32.9), (141.0, -36.2), (139.45, -36.2), (139.3, -35.0)], 'cz dry')
    m.poly([(137.45, -34.55), (138.48, -34.55), (138.6, -35.0), (138.58, -35.3), (138.95, -35.75), (139.5, -36.2), (137.45, -36.2)], 'cz cool')
    m.poly([(138.84, -34.38), (139.0, -34.38), (138.98, -34.66), (138.82, -34.62)], 'cz warm')
    for pts in ([(138.5, -32.9), (138.8, -32.9), (138.82, -34.2), (138.62, -34.2)],
                [(139.0, -34.32), (139.25, -34.32), (139.22, -34.85), (138.98, -34.85)],
                [(138.66, -34.72), (138.97, -34.86), (138.97, -35.2), (138.72, -35.26), (138.62, -35.0)]):
        m.poly(pts, 'cz alt')
        m.mountains(pts)
    m.mountains([(138.58, -35.3), (138.82, -35.3), (138.42, -35.65), (138.1, -35.65)])
    outline(m, {AU})
    m.rivers({'Murray'})
    m.parts.append(f'<path class="mr" d="{m.d(LOWER_MURRAY, False)}"/>')
    m.arrow([(137.75, -35.4), (138.45, -35.25)], 'cold')
    m.arrow([(137.95, -34.05), (138.5, -33.9)], 'cold')
    m.text(137.55, -34.25, 'brises de\nl\'après-midi', 'cwt', anchor='start', size=0.85)
    m.text(137.55, -34.6, 'golfe\nSaint-Vincent', 'mw', anchor='start', size=0.85)
    m.text(140.25, -33.85, 'Murray', 'cwt', size=0.85)
    m.dot(138.6, -34.93, 'Adelaide', city=True, dx=-5, dy=3, anchor='end')
    m.dot(138.6, -33.85, 'Clare Valley', '400-500 m', 7, 3, below=True)
    m.dot(138.95, -34.53, 'Barossa', 'chaud', 5, -5)
    m.dot(139.1, -34.62, 'Eden Valley', '380-550 m', 6, 7, below=True)
    m.dot(138.82, -35.02, 'Adelaide Hills', '400-600 m', 6, 3, below=True)
    m.dot(138.55, -35.22, 'McLaren Vale', '', 5, 12)
    m.dot(140.6, -34.2, 'Riverland', 'chaud, sec, irrigué', -5, -5, 'end', below=True)
    return m.svg('Zoom : autour d\'Adélaïde')


SHEET = {'id': 'c-australie', 'after': 'f16', 'order': 2, 'title': 'Carte · Australie', 'maps': [au_overview, au_zoom],
     'cols': 'minmax(0,64fr) minmax(0,36fr)',
     'lede': 'Un pays <b>majoritairement chaud et sec</b> : les régions fraîches doivent leur fraîcheur à <b>l\'altitude</b>, à <b>l\'océan</b> '
             'ou à <b>la latitude</b>. Dans l\'intérieur, l\'eau du bassin du Murray irrigue les vins de volume.',
     'legend': [('cool', 'Influence de l\'océan : frais'), ('alt', 'Altitude : frais'), ('warm', 'Vallée chaude'),
                ('dry', 'Intérieur chaud et sec : irrigation'), ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Australie-Méridionale : chaleur, altitude, océan', 'rows': [
             ['Barossa Valley', 'Vallée large, assez plate : chaude et sèche ; très vieilles vignes franches de pied',
              'shiraz corps puissant, fort en alcool, fruits noirs cuits, chocolat ; GSM', ''],
             ['Eden Valley, Clare Valley', 'Collines (380-550 m ; 400-500 m) : nuits fraîches ; Clare : continental, brises de l\'après-midi',
              'riesling sec, citron vert, acidité élevée ; pain grillé, kérosène avec l\'âge', ''],
             ['Adelaide Hills', 'Monts Lofty, 400-600 m : frais', 'sauvignon blanc, chardonnay fin, pinot noir, mousseux', ''],
             ['McLaren Vale', 'Brises du golfe Saint-Vincent', 'shiraz plus souple que la Barossa (chocolat), grenache de vieilles vignes', ''],
             ['Coonawarra', 'Plat, frais : Southern Ocean ; terra rossa sur calcaire, drainante', 'cabernet sauvignon : cassis, menthe, eucalyptus, acidité moyenne(+)', ''],
         ]},
         {'h': 'Ailleurs : océan, latitude, humidité, irrigation', 'rows': [
             ['Yarra Valley (Victoria)', 'Près de Melbourne, frais, altitudes variées', 'chardonnay moderne (vendange précoce, peu de bois neuf), pinot noir, mousseux', ''],
             ['Tasmanie', 'Île au sud (41-43° S) : la région la plus fraîche, longue saison', 'mousseux méthode traditionnelle, pinot noir, riesling', ''],
             ['Hunter Valley (Nouvelle-Galles du Sud)', 'Subtropical chaud et humide ; nuages l\'après-midi ; pluie aux vendanges, maladies',
              'sémillon vendangé tôt (~10-11 % vol.), acidité élevée ; pain grillé, miel avec l\'âge', ''],
             ['Margaret River (Australie-Occ.)', 'Océan Indien sur trois côtés : méditerranéen très régulier ; vents forts au printemps',
              'cabernet sauvignon élégant, chardonnay concentré, sémillon-sauvignon', ''],
             ['Riverland, Riverina', 'Intérieur très chaud, irrigué (Murray)', 'volumes, prix bas ; sémillon botrytisé (Riverina)', ''],
         ]},
     ],}
