"""Carte climat : Bourgogne et Beaujolais."""
from climap_core import Map, rings


def clip_open(m, names):
    """Start a group clipped to the named countries (hand-drawn zones stop at the border). Close with clip_close."""
    cid = m.key + '-clip'
    d = ''.join(m.d(r, True) for f in m.countries['features'] if (f['properties'].get('ADMIN') in names)
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">')


def clip_close(m):
    m.parts.append('</g>')


def river(m, pts):
    m.parts.append(f'<path class="mr" d="{m.d(pts, False)}"/>')


SAONE = [(5.42, 47.21), (5.3, 47.11), (5.2, 47.04), (5.15, 47.0), (5.05, 46.92), (4.98, 46.87), (4.88, 46.8), (4.85, 46.75),
         (4.9, 46.6), (4.92, 46.45), (4.85, 46.3), (4.8, 46.1), (4.82, 45.9), (4.83, 45.76)]


def bourgogne_overview():
    m = Map('cm-bgo', (3.35, 5.65, 45.66, 47.95), 230, fs=9.2, detail=10)
    m.land({'France'})
    # Chablis (cool, north) ; Mâconnais and Beaujolais (warmer, south)
    m.poly([(3.55, 47.95), (4.1, 47.95), (4.1, 47.62), (3.55, 47.62)], 'cz cool')
    m.poly([(4.55, 46.42), (4.9, 46.42), (4.9, 45.85), (4.55, 45.85)], 'cz warm')
    m.mountains([(3.85, 47.45), (4.45, 47.45), (4.6, 47.25), (4.55, 46.95), (4.4, 46.75), (3.9, 46.8), (3.7, 47.1)])
    m.mountains([(4.25, 46.4), (4.55, 46.4), (4.58, 46.1), (4.5, 45.85), (4.3, 45.8), (4.2, 46.1)])
    m.rivers({'Sane', 'Yonne'})
    river(m, SAONE[:9])
    m.poly([(4.62, 46.88), (5.12, 46.88), (5.12, 47.36), (4.62, 47.36)], 'czoom')
    m.arrow([(3.4, 47.2), (3.78, 47.2)], 'cold')
    m.text(3.4, 47.33, 'vents d\'ouest\nhumides', 'cwt', anchor='start', size=0.82)
    m.text(4.12, 47.1, 'COLLINES', 'crg', size=0.75)
    m.dot(3.8, 47.81, 'Chablis', '', 5, 3)
    m.dot(5.04, 47.32, 'Dijon', city=True, dx=5, dy=-4)
    m.text(5.15, 47.2, 'CÔTE DE\nNUITS', 'crg', anchor='start', size=0.72)
    m.text(5.15, 46.98, 'CÔTE DE\nBEAUNE', 'crg', anchor='start', size=0.72)
    m.text(4.62, 46.83, 'zoom', 'crg', anchor='start', size=0.7)
    m.dot(4.72, 46.84, 'Mercurey', '', -5, 3, 'end')
    m.text(4.95, 46.73, 'CÔTE\nCHALONNAISE', 'crg', anchor='start', size=0.72)
    m.dot(4.83, 46.31, 'Mâcon', city=True, dx=5, dy=3)
    m.dot(4.75, 46.28, 'Pouilly-Fuissé', '', -5, -2, 'end')
    m.dot(4.73, 46.18, 'Moulin-à-Vent', '', -5, 0, 'end')
    m.dot(4.66, 46.1, 'Brouilly', '', -5, 6, 'end')
    m.text(4.95, 46.42, 'MÂCONNAIS', 'crg', anchor='start', size=0.72)
    m.text(4.88, 46.1, 'BEAUJOLAIS', 'crg', anchor='start', size=0.72)
    m.soil(4.88, 46.03, 'granite (crus)')
    m.soil(4.6, 45.88, 'argilo-calcaire (sud)', anchor='end')
    m.soil(4.95, 46.36, 'calcaire')
    m.soil(3.86, 47.74, 'kimméridgien')
    m.dot(4.83, 45.76, 'Lyon', city=True, dx=5, dy=3)
    return m.svg('Vue d\'ensemble (zones schématiques)')


def cote_or_zoom():
    m = Map('cm-bgz', (4.45, 5.29, 46.905, 47.345), 340, fs=9.2, detail=10)
    m.land({'France'})
    clip_open(m, {'France'})
    # the côte (schematic): east edge runs just east of the villages, Dijon -> Santenay
    cote = [(5.06, 47.36), (5.045, 47.32), (4.977, 47.225), (4.967, 47.17), (4.957, 47.137), (4.873, 47.065), (4.848, 47.025),
            (4.778, 46.98), (4.742, 46.935), (4.705, 46.912), (4.68, 46.89)]
    west = [(lo - 0.04, la) for lo, la in cote]
    m.band([(lo - 0.9, la) for lo, la in cote], west, 'cz alt')
    m.band(west, cote, 'cz warm')
    clip_close(m)
    m.text(4.6, 47.322, 'HAUTES-CÔTES', 'crg', size=0.85)
    m.text(4.6, 47.297, 'plus haut, plus frais', 'cat', size=0.86)
    m.arrow([(4.46, 47.245), (4.6, 47.245)], 'cold')
    m.text(4.465, 47.225, 'collines : abri des\nvents d\'ouest humides', 'cwt', anchor='start', size=0.82)
    m.text(4.62, 47.16, 'CÔTE DE NUITS', 'crg', size=0.8)
    m.text(4.57, 47.035, 'CÔTE DE BEAUNE', 'crg', size=0.8)
    m.arrow([(5.27, 47.27), (5.11, 47.27)], 'hot')
    m.text(5.27, 47.285, 'soleil du matin', 'cht', anchor='end', size=0.86)
    m.text(4.995, 47.1, 'MI-PENTE : GRANDS CRUS', 'crg', anchor='start', size=0.78)
    m.text(4.995, 47.083, 'expo est, sol mince et\ndrainant, moins de gel', 'cht', anchor='start', size=0.84)
    m.arrow([(4.985, 47.155), (5.1, 47.14)], 'air')
    m.arrow([(4.885, 47.05), (5.0, 47.03)], 'air')
    m.text(5.005, 47.0, 'la nuit, l\'air froid descend :\ngel en bas de pente', 'cat', anchor='start', size=0.84)
    m.text(5.13, 46.94, 'PLAINE DE LA SAÔNE', 'crg', size=0.75)
    m.soil(5.05, 46.92, 'argile : fertile')
    m.soil(4.95, 47.275, 'calcaires, marnes', anchor='end')
    m.dot(5.04, 47.32, 'Dijon', city=True, dx=5, dy=3)
    m.dot(4.97, 47.225, 'Gevrey-Chambertin', '', -5, 3, 'end')
    m.dot(4.955, 47.16, 'Vosne-Romanée', '', -5, 2, 'end')
    m.dot(4.95, 47.137, 'Nuits-Saint-Georges', '', -5, 6, 'end')
    m.dot(4.865, 47.065, 'Aloxe-Corton', '', -5, 3, 'end')
    m.dot(4.84, 47.025, 'Beaune', '', -5, 2, 'end')
    m.dot(4.78, 46.995, 'Volnay', '', -5, 4, 'end')
    m.dot(4.77, 46.98, 'Meursault', '', 5, 5)
    m.dot(4.75, 46.945, 'Puligny-Montrachet', '', 5, 5)
    return m.svg('Zoom : Côte d\'Or, coteau exposé est')


SHEET = {'id': 'c-bourgogne', 'after': 'f09', 'order': 1, 'title': 'Carte · Bourgogne et Beaujolais',
     'maps': [bourgogne_overview, cote_or_zoom],
     'lede': 'Climat <b>continental</b> : du nord (Chablis, le plus frais) au sud (Mâconnais, Beaujolais, plus chauds), les raisins sont '
             'de plus en plus mûrs. Sur la Côte d\'Or, c\'est <b>la pente</b> qui fait la hiérarchie : la mi-pente, exposée à l\'est, donne les grands crus.',
     'legend': [('cool', 'Le plus frais (Chablis)'), ('warm', 'Plus chaud : coteau exposé est, sud de la région'),
                ('alt', 'Hautes-Côtes : plus haut, plus frais'), ('mnt', 'Collines'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Du nord au sud : du plus frais au plus chaud', 'rows': [
             ['Chablis', 'Le plus au nord ; gel de printemps ; kimméridgien ; Grands Crus exposés sud-ouest',
              'chardonnay : acidité élevée, citron, pomme, pierres mouillées ; peu de bois neuf', 'Chablis, Chablis Grand Cru'],
             ['Côte de Nuits', 'Bande très étroite ; coteau exposé est et sud-est ; calcaires et marnes',
              'pinot noir structuré ; la plupart des Grands Crus rouges', 'Gevrey-Chambertin'],
             ['Côte de Beaune', 'Plus large, pentes plus douces',
              'grands chardonnays (Meursault : beurre, noisette) ; rouges plus souples (Volnay)', 'Meursault, Puligny-Montrachet'],
             ['Côte Chalonnaise', 'Un peu plus frais : plus haut, sites moins abrités → maturité plus tardive',
              'corps plus léger, acidité plus élevée ; crémant', 'Mercurey, Givry, Rully, Montagny'],
             ['Mâconnais', 'Plus chaud, plus ensoleillé ; calcaires (roches de Solutré)',
              'chardonnay plus mûr : melon, pêche, acidité moyenne', 'Mâcon-Villages, Pouilly-Fuissé'],
             ['Beaujolais', 'Plus chaud. Nord : granite et schiste (crus). Sud : argilo-calcaire, plus plat',
              'gamay : framboise, cerise rouge, tannins faibles ; crus plus structurés', 'Moulin-à-Vent, Morgon, Fleurie'],
         ]},
         {'h': 'Côte d\'Or : la pente fait la hiérarchie', 'rows': [
             ['Hautes-Côtes (régionales)', 'Plateaux à l\'ouest, plus hauts, plus frais', 'vins plus légers (profitent du réchauffement)', ''],
             ['Mi-pente (Grands et Premiers Crus)', 'Soleil du matin, sol mince et drainant, moins de gel', 'raisins plus mûrs, concentrés', ''],
             ['Bas de pente (villages, régionales)', 'Argile plus épaisse et fertile ; l\'air froid descend : gel', 'vins plus simples', ''],
         ]},
     ],}
