"""Carte climat : Italie."""
from climap_core import Map, rings


def land_clip(m, names, start):
    """Clip the zone polygons drawn since parts[start] to the land of the named countries (no tint over the sea)."""
    zones = m.parts[start:]
    del m.parts[start:]
    d = ''.join(m.d(r, True) for f in m.countries['features'] if f['properties'].get('ADMIN') in names
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    cid = f'{m.key}-lc'
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">{"".join(zones)}</g>')


def river(m, pts):
    """Small river Natural Earth lacks, drawn by hand."""
    m.parts.append(f'<path class="mr" d="{m.d(pts, False)}"/>')


def lake(m, pts):
    m.parts.append(f'<path class="msea" style="stroke:var(--cool);stroke-width:.5" d="{m.d(pts, True)}"/>')


GARDA = [(10.87, 45.87), (10.82, 45.76), (10.76, 45.66), (10.72, 45.57), (10.72, 45.5), (10.69, 45.44), (10.62, 45.45), (10.54, 45.46),
         (10.5, 45.53), (10.52, 45.6), (10.6, 45.66), (10.71, 45.77), (10.81, 45.87)]


def it_overview():
    m = Map('cm-ital-o', (6.6, 18.6, 36.6, 47.1), 230, fs=9.2, detail=50)
    m.land({'Italy'})
    k = len(m.parts)
    m.poly([(13.4, 41.5), (13.4, 41.0), (14.0, 40.5), (15.0, 39.8), (15.5, 38.0), (16.5, 37.8), (17.5, 38.9), (18.8, 39.6), (18.8, 40.4),
            (17.0, 41.4), (16.2, 42.1), (15.0, 42.05), (14.0, 41.75)], 'cz warm')
    m.poly([(12.2, 38.3), (15.4, 38.4), (15.4, 36.5), (12.2, 36.5)], 'cz warm')
    land_clip(m, {'Italy'}, k)
    m.region('ALPS', 'cmt')
    m.region('APPENNINI', 'cmt')
    m.poly([(7.3, 46.0), (12.8, 46.0), (12.8, 42.88), (7.3, 42.88)], 'czoom')
    m.text(7.4, 42.5, 'zoom', 'crg', anchor='start', size=0.8)
    m.text(10.2, 46.65, 'ALPES', 'crg', size=0.8)
    m.text(13.05, 42.3, 'APENNINS', 'crg', rot=-48, size=0.75)
    m.text(10.9, 40.2, 'mer\nTyrrhénienne', 'mw', size=0.9)
    m.text(16.1, 43.45, 'Adriatique', 'mw', rot=-35, size=0.9)
    m.text(17.0, 38.75, 'Sud : chaud,\nsec', 'cht', size=0.85)
    m.arrow([(11.6, 38.9), (12.6, 38.25)], 'cold')
    m.text(11.4, 39.1, 'brises', 'cwt', size=0.85)
    m.dot(14.96, 41.01, 'Taurasi', '400-700 m', -5, -4, 'end')
    m.soil(14.83, 40.76, 'volcanique', anchor='end')
    m.dot(14.99, 37.75, 'Etna', '400-1 000 m+', 5, 3, below=True)
    m.soil(15.05, 36.86, 'volcanique')
    m.dot(17.63, 40.4, 'Primitivo', '', 2, 13, 'end')
    m.text(13.6, 37.35, 'SICILE', 'crg', size=0.72)
    m.text(16.4, 41.55, 'POUILLES', 'crg', size=0.72, rot=-30)
    return m.svg('Vue d\'ensemble (zones schématiques)')


def it_zoom():
    m = Map('cm-ital-z', (7.3, 12.8, 42.88, 46.0), 340, fs=9.2, detail=10)
    m.land({'Italy', 'San Marino'})
    k = len(m.parts)  # zones (schematic)
    m.poly([(10.35, 45.95), (11.0, 45.95), (10.95, 45.5), (10.85, 45.35), (10.4, 45.35), (10.3, 45.6)], 'cz cool')
    for pts in ([(7.78, 44.72), (8.0, 44.8), (8.05, 44.98), (8.35, 45.15), (8.7, 45.1), (8.7, 44.85), (8.35, 44.68), (8.22, 44.45), (7.95, 44.4)],
                [(10.8, 45.65), (11.45, 45.6), (11.4, 45.38), (10.85, 45.45)],
                [(11.9, 45.98), (12.4, 45.98), (12.4, 45.83), (11.9, 45.83)],
                [(11.12, 43.7), (11.5, 43.7), (11.55, 43.32), (11.15, 43.32)]):
        m.poly(pts, 'cz alt')
    m.poly([(10.3, 43.42), (10.72, 43.4), (10.9, 43.1), (11.1, 42.88), (10.3, 42.88)], 'cz warm')
    m.poly([(11.35, 43.15), (11.7, 43.15), (11.7, 42.88), (11.35, 42.88)], 'cz warm')
    land_clip(m, {'Italy', 'San Marino'}, k)
    m.region('ALPS', 'cmt')
    m.region('APPENNINI', 'cmt')
    m.rivers({'Po', 'Adige', 'Ticino', 'Mincio'})
    river(m, [(8.03, 44.38), (7.98, 44.45), (7.86, 44.65), (7.9, 44.69), (8.03, 44.7), (8.1, 44.74), (8.2, 44.89), (8.45, 44.9),
              (8.62, 44.91), (8.75, 45.01)])  # Tanaro
    river(m, [(11.44, 43.77), (11.25, 43.77), (10.95, 43.72), (10.65, 43.69), (10.4, 43.71), (10.28, 43.68)])  # Arno
    lake(m, GARDA)
    m.text(8.4, 45.88, 'ALPES', 'crg', size=0.85)
    m.text(9.3, 45.85, 'abri des\nvents du nord', 'cat', size=0.85)
    m.text(9.9, 44.5, 'APENNINS', 'crg', rot=-12, size=0.8)
    m.text(7.35, 44.27, 'brouillard d\'automne (nebbia)', 'cwt', anchor='start', size=0.85)
    m.text(10.27, 45.66, 'lac de\nGarde', 'cwt', anchor='end', size=0.85)
    m.text(8.9, 43.75, 'MER LIGURE', 'mw', size=0.9)
    m.text(8.55, 45.45, 'PIÉMONT', 'crg', size=0.75)
    m.text(11.75, 45.12, 'VÉNÉTIE', 'crg', size=0.75)
    m.text(10.6, 43.98, 'TOSCANE', 'crg', size=0.75)
    m.text(12.65, 44.35, 'ADRIATIQUE', 'mw', rot=-90, size=0.9)
    m.arrow([(9.85, 43.08), (10.48, 43.08)], 'cold')
    m.text(9.8, 42.96, 'brises marines', 'cwt', anchor='start', size=0.85)
    m.dot(7.69, 45.07, 'Turin', city=True, dx=0, dy=-5, anchor='middle')
    m.dot(9.19, 45.46, 'Milan', city=True, dx=5, dy=3)
    m.dot(12.33, 45.44, 'Venise', city=True, dx=0, dy=11, anchor='middle')
    m.dot(11.25, 43.77, 'Florence', city=True, dx=5, dy=3)
    m.soil(7.35, 44.47, 'marnes calcaires')
    m.soil(11.2, 45.3, 'volcanique', anchor='end')
    m.soil(11.45, 43.5, 'galestro,\nalberese')
    m.dot(7.94, 44.61, 'Barolo', '', -5, 3, 'end')
    m.dot(8.08, 44.73, 'Barbaresco', '', 5, 4)
    m.dot(8.21, 44.9, 'Barbera d\'Asti, Asti', '', 5, 2)
    m.dot(10.9, 45.55, 'Valpolicella', 'Amarone', 5, -2)
    m.dot(11.25, 45.42, 'Soave', '', 5, 6)
    m.dot(12.15, 45.9, 'Prosecco', '', -5, 3, 'end')
    m.dot(11.35, 43.5, 'Chianti Classico', '', -5, 4, 'end')
    m.dot(10.61, 43.23, 'Bolgheri', '', -6, 4, 'end')
    m.dot(11.49, 43.06, 'Montalcino', 'Brunello', 5, -1, below=True)
    return m.svg('Zoom : Piémont, Vénétie, Toscane')


SHEET = {'id': 'c-italie', 'after': 'f13', 'order': 1, 'title': 'Carte · Italie', 'maps': [it_overview, it_zoom],
         'lede': 'Un pays chaud, partout <b>tempéré par le relief et la mer</b> : les Alpes abritent le nord, les collines des Apennins '
                 'apportent des nuits fraîches, la mer rafraîchit les côtes. La qualité vient des <b>coteaux et de l\'altitude</b>, le volume des plaines.',
         'legend': [('cool', 'Lac de Garde : adoucit'), ('alt', 'Collines : nuits fraîches'), ('warm', 'Chaud : côte toscane, Sud'),
                    ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
         'blocks': [
             {'h': 'Italie du Nord : abri des Alpes, coteaux et lacs', 'rows': [
                 ['Piémont : Langhe', 'Continental, brouillard d\'automne (nebbia), grêle ; coteaux exposés sud ; marnes calcaires',
                  'nebbiolo très tardif : couleur pâle, tannins puissants, acidité élevée, rose, goudron', 'Barolo, Barbaresco'],
                 ['Barbaresco vs Barolo', 'Barbaresco : plus bas, plus près du Tanaro, un peu plus chaud',
                  'nebbiolo mûr plus tôt : tannins un peu moins puissants, accessible plus tôt', ''],
                 ['Piémont : autour d\'Asti', 'Collines du Monferrato', 'barbera : acidité élevée, tannins faibles ; muscat : Asti doux, mousseux',
                  'Barbera d\'Asti, Asti'],
                 ['Vénétie', 'Semi-continental ; le lac de Garde et les collines adoucissent ; Soave Classico : collines volcaniques et calcaires',
                  'corvina séchée → Amarone fort en alcool ; Soave Classico (collines) : amande, pomme ; Prosecco : glera, cuve close',
                  'Amarone, Soave Classico, Prosecco'],
             ]},
             {'h': 'Centre et Sud : la chaleur, tempérée par l\'altitude et la mer', 'rows': [
                 ['Toscane : Chianti Classico', 'Méditerranéen chaud ; collines jusqu\'à 500-600 m : nuits fraîches ; galestro, alberese (calcaire)',
                  'sangiovese tardif qui garde son acidité : acidité élevée, cerise rouge, herbes', 'Chianti Classico'],
                 ['Toscane : Montalcino', 'Au sud, plus chaud et plus sec (le mont Amiata protège des orages)',
                  'sangiovese seul : corps puissant, tannins puissants, garde', 'Brunello di Montalcino'],
                 ['Toscane : côte', 'Plus chaude, rafraîchie par les brises marines', 'cabernet sauvignon, merlot en barriques : style bordelais très mûr',
                  'Bolgheri, IGT Toscana'],
                 ['Sud : Campanie, Etna', 'Chaud et sec ; fraîcheur par l\'altitude : Taurasi 400-700 m, Etna 400-1 000 m+ ; sols volcaniques',
                  'aglianico : tannins puissants, acidité élevée ; Etna : rouges et blancs à l\'acidité élevée', 'Taurasi, Etna'],
                 ['Pouilles, Sicile', 'Pouilles plates et très chaudes ; Sicile chaude, sèche, venteuse : peu de maladies',
                  'fort en alcool, fruits noirs mûrs (primitivo, nero d\'avola) ; volumes', 'Primitivo, Sicilia'],
             ]},
         ],}
