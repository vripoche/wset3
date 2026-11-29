"""Carte climat : Rhône et Sud de la France."""
from climap_core import Map, rings


def clip_open(m, names):
    """Start a group clipped to the named countries (hand-drawn zones stop at the coast). Close with clip_close."""
    cid = m.key + '-clip'
    d = ''.join(m.d(r, True) for f in m.countries['features'] if (f['properties'].get('ADMIN') in names)
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">')


def clip_close(m):
    m.parts.append('</g>')


RHONE_N = [(4.802, 45.593), (4.839, 45.573), (4.87, 45.55), (4.855, 45.515), (4.786, 45.473), (4.76, 45.444), (4.755, 45.402),
           (4.773, 45.357), (4.783, 45.325), (4.799, 45.313), (4.812, 45.299), (4.813, 45.26), (4.812, 45.229), (4.814, 45.197),
           (4.827, 45.158), (4.822, 45.133), (4.826, 45.111), (4.836, 45.1), (4.838, 45.085), (4.841, 45.074), (4.847, 45.064),
           (4.851, 45.05), (4.851, 45.022), (4.857, 45.002), (4.886, 44.967), (4.889, 44.95), (4.883, 44.932), (4.869, 44.885),
           (4.836, 44.854)]


def rhone_nord():
    m = Map('cm-rh-n', (4.47, 5.15, 44.9, 45.53), 170, fs=9.2, detail=10)
    m.land({'France'})
    # right bank: steep granite slopes, edge of the Massif Central (schematic)
    m.mountains([(4.4, 45.6), (4.8, 45.6), (4.8, 45.5), (4.76, 45.44), (4.79, 45.3), (4.8, 45.15), (4.82, 45.05), (4.83, 44.95),
                 (4.84, 44.85), (4.4, 44.85)])
    # Rhône from Natural Earth, nudged west at Tain/Tournon (the 1:10m line puts it ~1 km too far east there)
    m.parts.append(f'<path class="mr" d="{m.d(RHONE_N, False)}"/>')
    m.arrow([(5.09, 45.52), (5.09, 45.3), (5.07, 45.12)], 'air')
    m.text(5.12, 45.4, 'Mistral', 'cat', rot=90, size=0.9)
    m.soil(4.49, 45.36, 'granite')
    m.soil(4.83, 45.49, 'schiste')
    m.text(4.49, 45.31, 'coteaux très\nraides, en\nterrasses', 'cat', anchor='start', size=0.84)
    m.dot(4.8, 45.49, 'Côte-Rôtie', '', -5, -2, 'end')
    m.dot(4.77, 45.46, 'Condrieu', '', -5, 8, 'end')
    m.dot(4.848, 45.078, 'Hermitage', '', 5, -4)
    m.dot(4.9, 45.06, '', '', 0, 0)
    m.text(4.925, 45.045, 'Crozes-\nHermitage', 'mt', anchor='start')
    m.dot(4.81, 45.08, 'Saint-Joseph', '', -5, 4, 'end')
    m.soil(4.93, 44.99, 'alluvions,\ngalets')
    m.dot(4.848, 44.963, 'Cornas', '', -5, 3, 'end')
    m.text(4.83, 44.935, 'abri du Mistral', 'cht', anchor='end', size=0.82)
    m.dot(4.905, 44.933, 'Valence', city=True, dx=5, dy=6)
    return m.svg('Rhône nord : semi-continental')


def rhone_sud():
    m = Map('cm-rh-s', (2.4, 6.8, 42.45, 44.5), 340, fs=9.2, detail=10)
    m.land({'France', 'Spain', 'Andorra'})
    clip_open(m, {'France'})
    m.poly([(2.0, 45.0), (7.5, 45.0), (7.5, 42.0), (2.0, 42.0)], 'cz warm')
    # cooler: altitude and distance from the sea (Languedoc hinterland), Dentelles de Montmirail
    m.poly([(2.3, 43.62), (3.3, 43.72), (3.9, 43.92), (4.2, 44.2), (4.2, 44.7), (2.3, 44.7)], 'cz alt')
    m.poly([(4.97, 44.23), (5.12, 44.23), (5.12, 44.11), (4.97, 44.11)], 'cz alt')
    clip_close(m)
    m.region('Massif Central', 'cmt')
    m.region('PYRENEES', 'cmt')
    m.mountains([(5.6, 44.55), (6.9, 44.55), (6.9, 43.9), (6.2, 43.95), (5.8, 44.2)])
    m.rivers({'Rhône'})
    m.arrow([(4.62, 44.48), (4.62, 44.24)], 'air')
    m.text(4.57, 44.4, 'Mistral', 'cat', anchor='end', size=0.9)
    m.text(4.57, 44.31, '(froid, sec)', 'cat', anchor='end', size=0.86)
    m.arrow([(3.05, 43.58), (3.27, 43.17)], 'air')
    m.text(3.1, 43.66, 'Tramontane', 'cat', anchor='start', size=0.9)
    for lo, la in ((5.75, 42.85), (3.5, 43.12)):
        m.arrow([(lo, la), (lo, la + 0.2)], 'cold')
    m.text(5.83, 42.88, 'brises marines', 'cwt', anchor='start', size=0.86)
    m.text(4.4, 42.82, 'MÉDITERRANÉE', 'mw', size=1.0)
    m.text(5.25, 44.42, 'RHÔNE SUD', 'crg', anchor='start', size=0.8)
    m.text(6.4, 44.28, 'ALPES', 'crg', size=0.8)
    m.text(3.6, 43.85, 'LANGUEDOC', 'crg', size=0.8)
    m.text(2.45, 42.55, 'ROUSSILLON', 'crg', anchor='start', size=0.8)
    m.text(2.45, 42.48, 'le + chaud, le + sec', 'cht', anchor='start', size=0.84)
    m.text(6.1, 43.62, 'PROVENCE', 'crg', size=0.8)
    m.dot(4.81, 43.95, 'Avignon', city=True, dx=5, dy=3)
    m.dot(4.36, 43.84, 'Nîmes', city=True, dx=-4, dy=7, anchor='end')
    m.dot(5.37, 43.3, 'Marseille', city=True, dx=-5, dy=3, anchor='end')
    m.dot(2.9, 42.7, 'Perpignan', city=True, dx=5, dy=3)
    m.dot(4.86, 44.06, 'Châteauneuf-du-Pape', '', -4, -6, 'end')
    m.dot(5.0, 44.16, 'Gigondas', '', 5, -3)
    m.dot(4.7, 44.01, 'Tavel', '', -5, 6, 'end')
    m.dot(3.48, 43.4, 'Picpoul de Pinet', '', 5, 3)
    m.dot(2.75, 43.3, 'Minervois', '', 0, -6, 'middle')
    m.dot(2.68, 43.03, 'Corbières', '', 5, 3)
    m.dot(5.75, 43.14, 'Bandol', '', 5, -3)
    m.dot(6.3, 43.4, 'Côtes de Provence', '', 4, -7, 'end')
    m.soil(4.95, 43.8, 'galets roulés')
    m.text(4.95, 43.7, 'chaleur rendue la nuit', 'cht', anchor='start', size=0.84)
    m.soil(5.06, 44.1, 'calcaire')
    m.soil(2.85, 43.77, 'schiste, calcaire')
    m.text(5.1, 44.27, 'Dentelles : altitude', 'cat', anchor='start', size=0.84)
    return m.svg('Rhône sud et arc méditerranéen (zones schématiques)')


SHEET = {'id': 'c-rhone', 'after': 'f11', 'order': 1, 'title': 'Carte · Rhône et Sud de la France',
     'maps': [rhone_nord, rhone_sud], 'cols': 'minmax(0,33fr) minmax(0,67fr)',
     'lede': 'Un fleuve, deux climats. Au <b>nord</b>, semi-continental : la syrah mûrit sur des coteaux de granite très raides. '
             'Au <b>sud</b> et sur l\'arc méditerranéen : chaleur, sécheresse et vents (Mistral, Tramontane) ; grenache et assemblages forts en alcool.',
     'legend': [('warm', 'Méditerranéen : chaud, sec'), ('alt', 'Altitude, loin de la mer : plus frais'), ('mnt', 'Montagne, coteaux de granite'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Rhône : nord semi-continental, sud méditerranéen', 'rows': [
             ['Rhône nord', 'Semi-continental ; coteaux de granite très raides, en terrasses, exposés sud et sud-est ; Mistral',
              'syrah, seul cépage noir : poivre noir, mûre, violette, tannins moyens(+) ; prix élevés', 'Saint-Joseph'],
             ['Côte-Rôtie, Condrieu', 'Le plus au nord : schistes très pentus (Côte-Rôtie), granite (Condrieu)',
              'syrah + un peu de viognier : élégant, floral ; Condrieu : viognier, abricot, acidité faible', 'Côte-Rôtie, Condrieu'],
             ['Hermitage, Crozes, Cornas', 'Hermitage : colline plein sud, granite ; Crozes : plaine (alluvions, galets), mécanisable ; Cornas : abrité, plus chaud',
              'Hermitage, Cornas : corps puissant, garde ; Crozes : plus léger, fruité', 'Hermitage, Crozes-Hermitage, Cornas'],
             ['Rhône sud', 'Méditerranéen : chaud, sec ; Mistral (peu de maladies) ; galets qui rendent la chaleur la nuit ; gobelet',
              'grenache très mûr en assemblage : fort en alcool, fruits rouges cuits, poivre blanc', 'Côtes du Rhône, Châteauneuf-du-Pape'],
             ['Dentelles de Montmirail', 'Plus d\'altitude, calcaire : nuits plus fraîches', 'vins plus structurés', 'Gigondas, Vacqueyras'],
         ]},
         {'h': 'Sud de la France : chaud, sec, venté ; et le Sud-Ouest', 'rows': [
             ['Languedoc', 'Chaud, sec ; Tramontane ; l\'altitude et l\'éloignement de la mer rafraîchissent ; schistes, calcaires',
              'assemblages grenache, syrah, carignan ; IGP Pays d\'Oc : vins de cépage, volume', 'Corbières, Minervois'],
             ['Roussillon', 'Le plus chaud, le plus sec, le plus ensoleillé de France ; Tramontane forte',
              'rouges d\'assemblage : grenache, carignan', 'Côtes du Roussillon'],
             ['Provence', 'Mistral, brises marines ; Bandol : terrasses face à la mer (chaleur + brise)',
              'rosés pâles (pressurage direct) ; Bandol : mourvèdre, tannins puissants', 'Côtes de Provence, Bandol'],
             ['Sud-Ouest (hors carte)', 'Océanique près de Bordeaux, plus chaud et plus sec vers l\'intérieur ; Jurançon au pied des Pyrénées',
              'Cahors : malbec, couleur intense, tannins puissants ; Madiran : tannat ; Jurançon : passerillage', 'Cahors, Madiran, Jurançon'],
         ]},
     ],}
