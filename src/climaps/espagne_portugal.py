"""Carte climat : Espagne et Portugal."""
from climap_core import Map, rings


def land_clip(m, names, start):
    """Clip the zone polygons drawn since parts[start] to the land of the named countries (no tint over the sea)."""
    zones = m.parts[start:]
    del m.parts[start:]
    d = ''.join(m.d(r, True) for f in m.countries['features'] if f['properties'].get('ADMIN') in names
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    cid = f'{m.key}-lc'
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{"".join(zones)}</g>')


def ib_overview():
    m = Map('cm-iber-o', (-9.7, 3.4, 35.9, 43.85), 300, fs=9.2, detail=50)
    m.land({'Spain', 'Portugal'})
    k = len(m.parts)  # zones (schematic)
    m.poly([(-9.4, 43.4), (-7.6, 43.75), (-7.3, 43.0), (-7.6, 42.2), (-8.0, 41.3), (-8.3, 40.3), (-8.95, 40.3), (-8.95, 41.5), (-9.3, 42.6)],
           'cz cool')
    m.poly([(-6.9, 42.75), (-4.6, 42.75), (-3.3, 42.4), (-2.9, 41.6), (-1.9, 40.9), (-1.6, 39.6), (-2.3, 38.6), (-4.2, 38.55),
            (-5.6, 39.1), (-6.9, 40.1), (-6.75, 41.4)], 'cz alt')
    m.poly([(0.2, 40.6), (0.9, 40.6), (1.6, 41.1), (2.5, 41.4), (3.2, 41.85), (3.1, 42.3), (2.3, 42.3), (1.2, 41.75), (0.6, 41.3)], 'cz warm')
    m.poly([(-0.2, 39.8), (-0.3, 39.2), (0.1, 38.75), (-0.8, 37.6), (-2.1, 36.7), (-4.4, 36.65), (-5.6, 36.0), (-6.4, 36.75),
            (-7.4, 37.2), (-8.8, 37.0), (-8.8, 38.2), (-8.3, 39.1), (-7.1, 39.1), (-6.0, 38.4), (-4.0, 38.0), (-2.2, 38.2), (-1.4, 39.4)],
           'cz warm')
    land_clip(m, {'Spain', 'Portugal'}, k)
    m.region('Cord. Cantábrica', 'cmt')
    m.region('PYRENEES', 'cmt')
    m.region('S. Nevada', 'cmt')
    m.region('Sierra Morena', 'cmt')
    m.mountains([(-2.95, 42.62), (-2.4, 42.6), (-2.15, 42.66), (-2.45, 42.73), (-2.95, 42.7)])  # Sierra de Cantabria
    m.rivers({'Ebro', 'Duero', 'Tajo', 'Tejo', 'Guadalquivir'})
    m.poly([(-9.15, 42.6), (-6.6, 42.6), (-6.6, 40.3), (-9.15, 40.3)], 'czoom')
    m.text(-6.5, 40.4, 'zoom', 'crg', anchor='start', size=0.8)
    # influences
    m.arrow([(-4.7, 43.05), (-3.1, 42.7)], 'cold')
    m.text(-4.8, 43.22, 'air atlantique', 'cwt', anchor='start', size=0.85)
    m.arrow([(-0.6, 41.95), (-2.05, 42.3)], 'hot')
    m.text(-0.75, 42.12, 'air méditerranéen', 'cht', anchor='start', size=0.85)
    m.arrow([(-7.6, 36.2), (-6.45, 36.6)], 'cold')
    m.text(-8.0, 35.98, 'poniente (humide)', 'cwt', anchor='start', size=0.85)
    m.arrow([(-4.7, 37.2), (-5.85, 36.85)], 'hot')
    m.text(-4.6, 37.25, 'levante (chaud, sec)', 'cht', anchor='start', size=0.85)
    m.text(-3.6, 40.0, 'MESETA', 'crg', size=0.85)
    m.text(-3.6, 39.72, '600-900 m', 'cat', size=0.85)
    m.text(1.7, 38.7, 'Méditerranée', 'mw', size=0.9)
    m.text(-9.35, 38.6, 'ATLANTIQUE', 'mw', rot=-90, size=0.85)
    # appellations
    m.soil(-3.85, 41.22, 'calcaire, argile')
    m.soil(0.85, 40.95, 'schiste')
    m.soil(-5.9, 36.45, 'albariza')
    m.soil(-1.25, 38.02, 'sable')
    m.dot(-2.55, 42.45, 'Rioja', '', -5, 3, 'end')
    m.dot(-1.65, 42.5, 'Navarra', '', 0, -6, 'middle')
    m.dot(-3.9, 41.65, 'Ribera del Duero', '', 5, 3)
    m.dot(-5.0, 41.41, 'Rueda', '', 0, 12, 'middle')
    m.dot(-5.4, 41.52, 'Toro', '', -5, 2, 'end')
    m.dot(0.8, 41.2, 'Priorat', '', -5, 6, 'end')
    m.dot(1.7, 41.35, 'Penedès (Cava)', '', 0, -6, 'middle')
    m.dot(-3.1, 39.3, 'La Mancha', '', 5, 3)
    m.dot(-1.33, 38.47, 'Jumilla', '', 5, 3)
    m.dot(-6.14, 36.69, 'Jerez', '', -5, -4, 'end')
    m.dot(-7.8, 38.5, 'Alentejo', 'chaud, sec', 5, 3, below=True)
    m.dot(-3.7, 40.42, 'Madrid', city=True, dx=5, dy=-3)
    return m.svg('Vue d\'ensemble (zones schématiques)')


def pt_zoom():
    m = Map('cm-iber-z', (-9.15, -6.6, 40.3, 42.6), 215, fs=9.2, detail=10)
    m.land({'Spain', 'Portugal'})
    k = len(m.parts)
    m.poly([(-9.15, 42.6), (-8.2, 42.6), (-8.0, 42.0), (-8.05, 41.6), (-8.12, 41.05), (-8.3, 40.75), (-8.45, 40.3), (-9.15, 40.3)], 'cz cool')
    m.poly([(-7.85, 41.55), (-6.6, 41.55), (-6.6, 40.95), (-7.85, 40.95), (-7.75, 41.25)], 'cz dry')
    m.poly([(-8.1, 40.85), (-7.55, 40.85), (-7.5, 40.45), (-8.05, 40.4)], 'cz alt')
    land_clip(m, {'Spain', 'Portugal'}, k)
    m.mountains([(-8.05, 41.05), (-7.9, 41.05), (-7.78, 41.35), (-7.75, 41.6), (-7.88, 41.62), (-7.98, 41.35)])  # Serra do Marão
    m.mountains([(-8.25, 40.42), (-8.1, 40.42), (-8.08, 40.75), (-8.2, 40.75)])  # Caramulo
    m.mountains([(-7.85, 40.3), (-7.4, 40.3), (-7.35, 40.42), (-7.6, 40.46), (-7.8, 40.4)])  # Estrela
    m.rivers({'Duero', 'Minho', 'Mio'})
    m.arrow([(-9.12, 42.0), (-8.88, 42.0)], 'cold')
    m.arrow([(-9.1, 41.35), (-8.12, 41.35)], 'cold')
    m.text(-9.1, 41.43, 'pluie atlantique', 'cwt', anchor='start', size=0.85)
    m.text(-7.86, 41.32, 'SERRA DO MARÃO', 'crg', rot=-72, size=0.72)
    m.text(-7.05, 41.45, 'abri :\nchaud, sec', 'cht', size=0.85)
    m.text(-9.07, 40.85, 'ATLANTIQUE', 'mw', rot=-90, size=0.85)
    m.text(-7.15, 40.75, 'PORTUGAL', 'crg', size=0.75)
    m.text(-7.25, 42.25, 'ESPAGNE', 'crg', size=0.75)
    m.soil(-8.62, 42.15, 'granite')
    m.soil(-8.45, 41.53, 'granite')
    m.soil(-7.5, 41.08, 'schiste')
    m.soil(-7.6, 40.58, 'granite')
    m.soil(-8.38, 40.38, 'argiles calcaires')
    m.dot(-8.7, 42.3, 'Rías Baixas', '', 5, 3)
    m.dot(-8.45, 41.65, 'Vinho Verde', '', 5, 3)
    m.dot(-7.55, 41.19, 'Douro', '', 5, 3)
    m.dot(-7.9, 40.55, 'Dão', '', 5, 3)
    m.dot(-8.43, 40.44, 'Bairrada', '', -5, 3, 'end')
    m.dot(-8.61, 41.15, 'Porto', city=True, dx=-5, dy=3, anchor='end')
    return m.svg('Zoom : nord du Portugal et Galice')


SHEET = {'id': 'c-iberie', 'after': 'f14', 'order': 1, 'title': 'Carte · Espagne et Portugal', 'maps': [ib_overview, pt_zoom],
         'cols': 'minmax(0,58fr) minmax(0,42fr)',
         'lede': 'Trois influences : l\'<b>Atlantique</b> au nord-ouest (frais, pluvieux), la <b>Meseta</b> au centre (plateau continental, '
                 'nuits fraîches), la <b>Méditerranée</b> à l\'est et au sud (chaud, sec). Au Portugal, la Serra do Marão abrite le Douro.',
         'legend': [('cool', 'Océanique : pluie atlantique'), ('alt', 'Plateau : Meseta, Dão'), ('warm', 'Méditerranéen chaud'),
                    ('dry', 'Abri de la Serra do Marão'), ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
         'blocks': [
             {'h': 'Espagne : Atlantique, Meseta, Méditerranée', 'rows': [
                 ['Haut-Èbre', 'Sierra de Cantabria : abri des vents froids et humides. Rioja : océanique à l\'ouest, méditerranéen à l\'est',
                  'tempranillo : fraise, cerise rouge ; garnacha (plus à l\'est) pour le corps et l\'alcool', 'Rioja, Navarra'],
                 ['Vallée du Duero', 'Meseta 750-850 m, continental extrême : nuits très fraîches, gel ; calcaire, argile ; Toro plus bas, plus chaud, sable',
                  'Ribera : couleur intense, corps puissant ; Toro : fort en alcool ; Rueda : verdejo', 'Ribera del Duero, Toro, Rueda'],
                 ['Catalogne', 'Méditerranéen ; Priorat : montagne, schiste pauvre en pentes, nuits plus fraîches',
                  'Priorat : garnacha, cariñena concentrées, fort en alcool ; Cava : pomme, citron', 'Priorat, Penedès, Cava'],
                 ['Nord-Ouest', 'Océanique : pluie, humidité, maladies ; granite sableux ; pergolas hautes, aérées', 'albariño à peau épaisse : acidité élevée, pêche, pamplemousse',
                  'Rías Baixas'],
                 ['Levant, Castille-La Manche', 'Levant : méditerranéen chaud, Jumilla sur sable. La Mancha : Meseta 600-700 m, très chaud, très peu de pluie',
                  'monastrell : corps puissant, fort en alcool ; La Mancha : airén, tempranillo, volumes', 'Jumilla, La Mancha'],
                 ['Andalousie', 'Chaud, très sec en été ; poniente humide, levante chaud et sec ; albariza : garde la pluie d\'hiver',
                  'palomino neutre → Xérès (Sherry) ; humidité de la côte : flor plus épaisse (Manzanilla)', 'Jerez'],
             ]},
             {'h': 'Portugal : la Serra do Marão coupe la pluie', 'rows': [
                 ['Vinho Verde', 'Océanique, très pluvieux (plus de 1 200 mm) ; granite ; vignes hautes, aérées',
                  'blanc léger, faible en alcool, acidité élevée, citron ; alvarinho plus de corps', 'Vinho Verde'],
                 ['Douro', 'Derrière la Serra do Marão : abri des pluies, continental chaud ; schiste en terrasses, racines profondes',
                  'touriga nacional, touriga franca : rouges secs puissants, Porto', 'Douro, Porto'],
                 ['Dão, Bairrada', 'Dão : plateau granitique abrité par des montagnes. Bairrada : près de la côte, océanique, argiles calcaires',
                  'Dão : corps moyen, acidité moyenne(+) ; Bairrada : baga, tannins puissants', 'Dão, Bairrada'],
                 ['Alentejo', 'Sud : plaines chaudes et sèches, irrigation', 'rouges mûrs, ronds, fruités (aragonês)', 'Alentejo'],
             ]},
         ],}
