"""Carte climat : Chili et Argentine."""
from climap_core import Map


def cl_bands(m, la0, la1):
    """Chile's three official east-west bands (Costa, Entre Cordilleras, Andes), schematic, between two latitudes."""
    coast = [(-71.5, -32.2), (-71.6, -32.8), (-71.65, -33.0), (-71.75, -33.6), (-72.0, -34.2), (-72.15, -35.0), (-72.6, -35.8),
             (-72.95, -36.6), (-73.2, -37.3), (-73.45, -38.3)]
    front = [(-70.85, -32.2), (-70.6, -32.8), (-70.5, -33.0), (-70.45, -33.6), (-70.55, -34.2), (-70.75, -35.0), (-71.05, -35.8),
             (-71.3, -36.6), (-71.5, -37.3), (-71.75, -38.3)]
    cut = lambda pts: [p for p in pts if la1 <= p[1] <= la0]
    coast, front = cut(coast), cut(front)
    sh = lambda pts, d: [(lo + d, la) for lo, la in pts]
    m.band(coast, sh(coast, 0.55), 'cz cool')
    m.band(sh(coast, 0.55), front, 'cz warm')
    m.band(front, sh(front, 0.5), 'cz alt')


def chile_overview():
    m = Map('cm-clo', (-75.4, -63.6, -40.2, -24.3), 230, fs=9.2, detail=50)
    m.land({'Chile', 'Argentina'})
    m.poly([(-69.4, -24.2), (-65.2, -24.2), (-65.4, -31.0), (-66.8, -35.5), (-68.2, -40.0), (-70.6, -40.0), (-70.0, -35.0),
            (-69.6, -31.0)], 'cz dry')
    m.region('ANDES', 'cmt')
    m.region('DESIERTO DE ATACAMA', 'cds')
    cl_bands(m, -32.2, -38.3)
    m.poly([(-72.9, -32.5), (-67.9, -32.5), (-67.9, -36.0), (-72.9, -36.0)], 'czoom')
    m.arrow([(-74.6, -40.0), (-74.4, -32.0), (-74.1, -24.6)], 'cold')
    m.text(-74.95, -31.6, 'courant de Humboldt (froid)', 'cwt', rot=-90)
    m.text(-69.0, -26.0, 'ATACAMA', 'crg', size=0.85)
    m.text(-70.05, -30.0, 'ANDES', 'crg', rot=-82, size=0.95)
    m.text(-66.2, -38.3, 'ombre\npluvio-\nmétrique', 'cht', size=0.88)
    m.text(-73.7, -38.95, 'pluie', 'cwt', size=0.85)
    m.arrow([(-74.0, -39.4), (-72.4, -39.4)], 'cold')
    m.dot(-71.2, -30.6, 'Limarí', '', -5, 3, 'end')
    m.soil(-71.45, -31.2, 'calcaire', 'end')
    m.dot(-72.4, -36.6, 'Itata', '', -5, 3, 'end')
    m.dot(-72.35, -37.95, 'Malleco', '', -5, 3, 'end')
    m.dot(-65.98, -26.07, 'Salta', '', -5, -4, 'end')
    m.dot(-68.52, -31.55, 'San Juan', '', 5, 3)
    m.dot(-68.1, -38.95, 'Patagonie', '', -5, -5, 'middle')
    m.text(-67.6, -32.9, 'zoom', 'crg', anchor='start', size=0.8)
    return m.svg('Vue d\'ensemble (zones schématiques)')


def chile_zoom():
    m = Map('cm-clz', (-72.95, -67.15, -35.8, -32.55), 340, fs=9.2, detail=10)
    m.land({'Chile', 'Argentina'})
    m.poly([(-69.3, -32.4), (-67.8, -32.4), (-67.8, -36.1), (-70.1, -36.1), (-69.85, -35.4), (-69.55, -34.5), (-69.35, -33.6),
            (-69.2, -33.0)], 'cz dry')
    cl_bands(m, -32.55, -35.8)
    m.parts.append(f'<path class="cmt" fill="url(#hatch)" d="{m.d([(-70.1, -32.5), (-69.25, -32.5), (-69.2, -33.0), (-69.35, -33.6), (-69.55, -34.5), (-69.85, -35.4), (-70.1, -36.1), (-71.2, -36.1), (-71.05, -35.8), (-70.75, -35.0), (-70.6, -34.5), (-70.5, -34.2), (-70.4, -33.6), (-70.45, -33.0), (-70.55, -32.8), (-70.85, -32.4)], True)}"/>')
    m.text(-71.45, -32.7, 'COSTA', 'crg cz1', size=0.78)
    m.text(-70.95, -32.7, 'ENTRE CORD.', 'crg cz2', anchor='start', size=0.78)
    m.arrow([(-72.75, -35.65), (-72.75, -34.75)], 'cold')
    m.text(-72.62, -35.7, 'Humboldt', 'cwt', anchor='start', size=0.9)
    for la in (-33.05, -34.15):
        m.arrow([(-72.85, la), (-72.0, la)], 'cold')
    m.text(-72.85, -34.45, 'brouillard le matin,\nbrises l\'après-midi', 'cwt', anchor='start', size=0.88)
    for la in (-34.35, -34.85):
        m.arrow([(-69.75, la), (-70.55, la - 0.04)], 'air')
    m.text(-70.5, -35.2, 'air froid des\nAndes la nuit', 'cat', anchor='start', size=0.88)
    m.text(-68.35, -34.55, 'ombre pluviométrique :\ndésert, irrigation ;\ngrêle, vent chaud\nau printemps', 'cht', size=0.86)
    m.text(-69.85, -33.25, 'ANDES', 'crg', rot=-75, size=0.95)
    m.text(-72.2, -32.68, 'PACIFIQUE', 'mw', size=0.85)
    m.dot(-70.65, -33.45, 'Santiago', city=True, dx=5, dy=2)
    m.dot(-68.84, -32.89, 'Mendoza', city=True, dx=5, dy=-2)
    m.dot(-70.7, -32.85, 'Aconcagua', 'chaud', 5, 3)
    m.dot(-71.4, -33.3, 'Casablanca', '', -5, 3, 'end')
    m.dot(-71.55, -33.68, 'San Antonio', '(Leyda)', -5, 3, 'end', below=True)
    m.dot(-70.72, -33.75, 'Maipo', '', 5, 7)
    m.dot(-71.3, -34.62, 'Colchagua', '', 5, 3)
    m.dot(-71.25, -35.0, 'Curicó', '', 5, 4)
    m.dot(-71.65, -35.55, 'Maule', '', 5, 3)
    m.dot(-68.88, -33.12, 'Luján de Cuyo', '800-1 100 m', 6, 4, below=True)
    m.dot(-69.2, -33.65, 'Valle de Uco', '900-1 500 m+', 6, 4, below=True)
    return m.svg('Zoom : Chili central et Mendoza')


SHEET = {'id': 'c-chili', 'after': 'f15', 'order': 2, 'title': 'Carte · Chili et Argentine', 'maps': [chile_overview, chile_zoom],
     'lede': 'Deux pays, deux logiques. Au Chili, les écarts <b>d\'ouest en est</b> comptent plus que la latitude : la mer froide rafraîchit la côte, '
             'les Andes rafraîchissent le piémont la nuit. En Argentine, <b>l\'altitude</b> remplace la latitude, dans un désert à l\'abri des Andes.',
     'legend': [('cool', 'Costa : côte fraîche'), ('warm', 'Entre Cordilleras : vallée chaude'), ('alt', 'Andes : piémont frais la nuit'),
                ('dry', 'Ombre pluviométrique'), ('sol', 'Sol dominant'), ('mnt', 'Montagne'), ('des', 'Désert')],
     'blocks': [
         {'h': 'Chili : trois bandes d\'ouest en est', 'rows': [
             ['Costa', 'Courant de Humboldt : brouillard le matin, brises l\'après-midi ; gel de printemps (Casablanca)',
              'maturation lente → acidité élevée : sauvignon blanc (agrumes, herbe coupée), chardonnay, pinot noir', 'Casablanca, San Antonio (Leyda), Limarí'],
             ['Entre Cordilleras', 'Vallée centrale à l\'abri de la cordillère de la Côte : chaude, sèche, irriguée (eau de fonte des Andes)',
              'maturité facile : cabernet, carmenère, syrah ; fruits noirs mûrs, corps puissant ; volumes', 'Colchagua, Curicó, Maule'],
             ['Andes', 'Piémont : l\'air froid descend la nuit → amplitude thermique diurne',
              'acidité et arômes gardés : cabernet élégant, cassis, menthe', 'Maipo (piémont)'],
             ['Nord et sud', 'Nord : frais grâce à la côte ; Limarí : rares sols calcaires. Sud : plus frais, plus pluvieux',
              'Limarí : chardonnay tendu ; sud : pinot noir, chardonnay ; vieilles vignes non irriguées (Maule, Itata)', 'Limarí, Itata, Malleco'],
         ]},
         {'h': 'Argentine : l\'altitude remplace la latitude', 'rows': [
             ['Salta (Cafayate)', '1 700 à plus de 3 000 m : nuits très fraîches, UV très forts',
              'torrontés aromatique (rose, pêche), fort en alcool ; malbec intense, couleur profonde', ''],
             ['Mendoza : Luján de Cuyo, Maipú', '800-1 100 m ; Maipú plus bas et plus chaud',
              'malbec : fruits noirs mûrs, prune, tannins mûrs ; vieilles vignes à Luján', ''],
             ['Mendoza : Valle de Uco', '900 à plus de 1 500 m : plus frais',
              'malbec plus floral (violette), acidité plus élevée ; chardonnay, pinot noir', ''],
             ['San Juan, est de Mendoza', 'Plus bas, plus chaud, plat', 'volumes ; syrah (San Juan)', ''],
             ['Patagonie', 'Plus au sud, basse altitude, frais et très venteux', 'pinot noir, malbec élégant, acidité élevée', ''],
         ]},
     ],}
