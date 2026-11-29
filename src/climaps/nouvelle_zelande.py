"""Carte climat : Nouvelle-Zélande."""
from climap_core import Map, rings

NZ = 'New Zealand'


def outline(m, focus):
    """Redraw the coastline over the climate zones (the zones are drawn over the sea too)."""
    for f in m.countries['features']:
        if f['properties'].get('ADMIN') in focus:
            for r in rings(f['geometry']):
                if len(r) > 3 and m.near(r):
                    m.parts.append(f'<path class="mf" style="fill:none" d="{m.d(r, True)}"/>')


# ranges drawn by hand (schematic)
RANGES = [
    [(173.15, -41.5), (173.45, -41.33), (173.8, -41.18), (173.92, -41.28), (173.55, -41.5), (173.25, -41.72)],   # Richmond
    [(173.2, -41.98), (173.75, -41.8), (174.15, -41.82), (174.0, -42.25), (173.2, -42.25)],                      # Kaikoura (intérieur)
    [(174.95, -41.4), (175.15, -41.1), (175.4, -40.75), (175.65, -40.5), (175.85, -40.5), (175.55, -40.9), (175.3, -41.2),
     (175.15, -41.45)],                                                                                         # Rimutaka, Tararua
    [(175.75, -40.4), (176.0, -40.1), (176.3, -39.6), (176.45, -39.2), (176.65, -39.2), (176.3, -39.95), (176.0, -40.35)],  # Ruahine
]
ZOOM = (172.7, 176.2, -42.2, -40.1)


def nz_overview():
    m = Map('cm-nz-o', (166.0, 179.0, -47.0, -34.2), 194, fs=9.2, detail=50)
    m.land({NZ})
    m.poly([(173.0, -41.4), (174.5, -41.3), (173.6, -42.5), (172.9, -43.5), (171.6, -44.5), (170.9, -45.5), (169.5, -45.7),
            (168.8, -45.3), (169.3, -44.3), (170.3, -43.5), (171.6, -42.8), (172.6, -42.0)], 'cz dry')
    m.poly([(175.3, -41.3), (175.85, -40.6), (176.1, -40.9), (175.7, -41.45)], 'cz dry')
    m.poly([(176.4, -39.25), (177.1, -39.25), (177.1, -39.9), (176.6, -39.98), (176.3, -39.75)], 'cz warm')
    m.poly([(177.6, -38.4), (178.3, -38.4), (178.2, -38.9), (177.7, -38.9)], 'cz warm')
    m.poly([(168.9, -44.6), (169.7, -44.6), (169.8, -45.3), (169.0, -45.35)], 'cz alt')
    m.region('SOUTHERN ALPS', 'cmt')
    for pts in RANGES[2:]:
        m.mountains(pts)
    outline(m, {NZ})
    lo0, lo1, la0, la1 = ZOOM
    m.poly([(lo0, la1), (lo1, la1), (lo1, la0), (lo0, la0)], 'czoom')
    m.text(lo0 - 0.15, -41.2, 'zoom', 'crg', anchor='end', size=0.8)
    m.arrow([(166.4, -42.6), (169.6, -43.2)], 'cold')
    m.text(166.3, -41.6, 'vents d\'ouest :\npluie', 'cwt', anchor='start', size=0.85)
    m.text(168.75, -43.95, 'ALPES DU SUD', 'crg', rot=-38, size=0.8)
    m.text(172.1, -43.9, 'ombre pluvio-\nmétrique', 'cht', size=0.85)
    m.text(168.0, -38.5, 'MER DE\nTASMAN', 'mw', size=0.85)
    m.text(176.6, -44.6, 'PACIFIQUE', 'mw', size=0.85)
    m.dot(169.2, -45.0, 'Central Otago', '45° S', 5, 3, below=True)
    m.soil(169.5, -46.15, 'loess, graviers, schiste')
    m.dot(172.7, -43.1, 'Canterbury', '', 5, 3)
    m.dot(176.75, -39.62, 'Hawke\'s Bay', '', -6, -10, 'end')
    m.soil(176.55, -39.67, 'graviers', anchor='end')
    m.dot(177.98, -38.66, 'Gisborne', '', -5, -4, 'end')
    return m.svg('Vue d\'ensemble (zones schématiques)')


def nz_zoom():
    m = Map('cm-nz-z', ZOOM, 316, fs=9.2, detail=10)
    m.land({NZ})
    m.poly([(173.45, -41.72), (173.95, -41.38), (174.35, -41.38), (174.35, -41.95), (173.8, -41.85)], 'cz dry')
    m.poly([(175.35, -41.3), (175.55, -40.92), (175.85, -40.62), (176.3, -40.62), (176.15, -40.92), (175.75, -41.2), (175.42, -41.45)], 'cz dry')
    for pts in RANGES:
        m.mountains(pts)
    outline(m, {NZ})
    m.rivers({'Wairau', 'Awatere'})
    m.arrow([(172.8, -40.38), (174.55, -40.38)], 'cold')
    m.text(172.8, -40.25, 'vents d\'ouest humides', 'cwt', anchor='start', size=0.85)
    m.arrow([(174.55, -41.62), (175.2, -41.47)], 'cold')
    m.soil(173.6, -41.68, 'graviers,\nlimons alluviaux')
    m.soil(175.42, -40.98, 'terrasses\nde graviers')
    m.text(174.45, -41.82, 'vents froids (détroit de Cook)', 'cwt', anchor='start', size=0.85)
    m.text(173.9, -41.88, 'ombre pluviométrique :\nensoleillé, sec', 'cht', size=0.85)
    m.text(175.7, -41.97, 'PACIFIQUE', 'mw', size=0.85)
    m.text(173.4, -40.65, 'MER DE TASMAN', 'mw', size=0.85)
    m.text(175.7, -40.2, 'ÎLE DU NORD', 'crg', size=0.85)
    m.text(172.75, -41.62, 'ÎLE\nDU SUD', 'crg', anchor='start', size=0.8)
    m.dot(174.78, -41.29, 'Wellington', city=True, dx=-5, dy=-4, anchor='end')
    m.dot(173.85, -41.52, 'Marlborough', '', 5, 4)
    m.dot(173.1, -41.33, 'Nelson', 'plus humide', 5, 3, below=True)
    m.dot(175.46, -41.22, 'Martinborough', '(Wairarapa)', 0, 13, 'middle', below=True)
    return m.svg('Zoom : de chaque côté du détroit de Cook')


SHEET = {'id': 'c-nz', 'after': 'f16', 'order': 3, 'title': 'Carte · Nouvelle-Zélande', 'maps': [nz_overview, nz_zoom],
     'cols': 'minmax(0,38fr) minmax(0,62fr)',
     'lede': 'Un pays <b>océanique frais</b> : aucun vignoble n\'est à plus de 120 km de la mer. Les montagnes font la différence : '
             'à l\'est des <b>Alpes du Sud</b> et des chaînes de l\'île du Nord, les vignobles sont à l\'abri de la pluie et très ensoleillés.',
     'legend': [('dry', 'À l\'abri des montagnes : ensoleillé, sec'), ('warm', 'Plus chaud'), ('alt', 'Continental, altitude'), ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Île du Sud : à l\'abri des Alpes du Sud', 'rows': [
             ['Marlborough', 'Nord-est, à l\'abri des montagnes : très ensoleillé, sec ; nuits fraîches, saison longue ; graviers, limons alluviaux',
              'sauvignon blanc d\'intensité prononcée, acidité élevée : groseille à maquereau, fruit de la passion, herbe coupée', ''],
             ['Central Otago', 'La plus au sud (~45° S), entourée de montagnes : continental, étés courts, chauds, secs, gel ; loess, graviers, schiste',
              'pinot noir d\'intensité prononcée, couleur plus intense, acidité élevée, tannins moyens(–)', ''],
             ['Nelson', 'À l\'ouest de Marlborough : plus humide', 'sauvignon blanc, cépages aromatiques, pinot noir', ''],
             ['Canterbury', 'Sec, collines qui protègent de l\'océan ; vent chaud nor\'wester', 'riesling, pinot noir', ''],
         ]},
         {'h': 'Île du Nord : plus chaud, plus humide', 'rows': [
             ['Hawke\'s Bay', 'Chaud, ensoleillé, abrité par les montagnes à l\'ouest ; Gimblett Gravels : graviers chauds et drainants',
              'merlot, cabernet sauvignon, syrah (poivre noir) ; chardonnay', ''],
             ['Martinborough (Wairarapa)', 'Sud de l\'île : frais, sec, très venteux ; vents froids à la floraison → rendements faibles ; terrasses de graviers',
              'pinot noir concentré ; sauvignon blanc', ''],
             ['Gisborne', 'Côte est : chaud et humide', 'chardonnay fruité (fruits exotiques), volumes', ''],
         ]},
     ],}
