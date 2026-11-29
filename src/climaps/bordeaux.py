"""Carte climat : Bordeaux."""
from climap_core import Map, rings


def clip_open(m, names):
    """Start a group clipped to the named countries (so that hand-drawn zones stop at the coast). Close with clip_close."""
    cid = m.key + '-clip'
    d = ''.join(m.d(r, True) for f in m.countries['features'] if (f['properties'].get('ADMIN') in names)
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">')


def clip_close(m):
    m.parts.append('</g>')


def river(m, pts):
    m.parts.append(f'<path class="mr" d="{m.d(pts, False)}"/>')


def bordeaux_map():
    m = Map('cm-bdx-z', (-1.75, 0.75, 44.47, 45.39), 520, fs=9.2, detail=10)
    m.land({'France'})
    clip_open(m, {'France'})
    # forêt des Landes (pins) : coastal strip of the Médoc and the Landes south-west of Bordeaux
    m.poly([(-1.4, 45.7), (-0.98, 45.7), (-1.0, 45.45), (-0.98, 45.2), (-0.86, 45.0), (-0.78, 44.86), (-0.68, 44.7),
            (-0.55, 44.55), (-0.42, 44.3), (-1.6, 44.3)], 'cz alt')
    # rive gauche : graves (Médoc along the estuary, Graves, Sauternais along the Garonne)
    m.poly([(-0.84, 45.35), (-0.76, 45.35), (-0.71, 45.25), (-0.66, 45.12), (-0.6, 45.02), (-0.55, 44.92), (-0.52, 44.84),
            (-0.47, 44.75), (-0.38, 44.67), (-0.28, 44.58), (-0.2, 44.52), (-0.3, 44.48), (-0.4, 44.5), (-0.5, 44.6),
            (-0.62, 44.7), (-0.7, 44.8), (-0.74, 44.9), (-0.78, 45.02), (-0.84, 45.15), (-0.88, 45.27)], 'cz warm')
    # rive droite : argiles et calcaires (Blaye, Bourg, Libournais)
    m.poly([(-0.72, 45.35), (-0.6, 45.38), (-0.45, 45.3), (-0.45, 45.1), (-0.3, 45.0), (-0.05, 44.97), (0.1, 44.9),
            (0.08, 44.82), (-0.08, 44.84), (-0.22, 44.88), (-0.35, 44.95), (-0.5, 45.0), (-0.57, 45.06), (-0.64, 45.18)], 'cz cool')
    clip_close(m)
    m.rivers({'Garonne', 'Dordogne'})
    # Ciron (absent from Natural Earth): from the Landes to the Garonne at Barsac
    river(m, [(-0.12, 44.27), (-0.26, 44.36), (-0.34, 44.42), (-0.37, 44.47), (-0.37, 44.52), (-0.34, 44.57), (-0.3, 44.605)])
    # sea: westerlies and rain, Gulf Stream
    m.arrow([(-1.68, 44.55), (-1.66, 44.95), (-1.64, 45.33)], 'hot')
    m.text(-1.62, 44.53, 'Gulf Stream :\nhivers doux', 'cht', anchor='start', size=0.9)
    for la in (45.2, 44.98):
        m.arrow([(-1.58, la), (-1.27, la)], 'cold')
    m.text(-1.43, 45.1, 'vents d\'ouest,\npluie', 'cwt', size=0.9)
    m.text(-1.45, 45.32, 'ATLANTIQUE', 'mw', size=0.95)
    m.text(-1.0, 44.57, 'FORÊT DES LANDES', 'crg', size=0.85)
    m.text(-1.0, 44.53, 'abri des vents d\'ouest', 'cwt', size=0.85)
    m.text(-0.95, 45.33, 'MÉDOC', 'crg', size=0.85)
    m.text(-0.93, 45.08, 'HAUT-MÉDOC', 'crg', size=0.85)
    m.text(0.15, 44.8, 'Dordogne', 'cwt', size=0.9)
    m.soil(-0.62, 44.95, 'graves', anchor='end')
    m.soil(-0.27, 44.99, 'argile')
    m.soil(0.02, 44.95, 'calcaire')
    m.text(0.02, 44.5, 'Garonne', 'cwt', anchor='start', size=0.9)
    m.text(-0.52, 45.36, 'Gironde', 'cwt', size=0.95)
    m.text(-0.43, 45.2, 'BOURG, BLAYE', 'crg', anchor='start', size=0.8)
    m.text(-0.2, 44.76, 'ENTRE-DEUX-MERS', 'crg', anchor='start', size=0.8)
    m.text(-0.12, 44.66, 'Ciron froid + Garonne plus chaude :\nbrumes le matin, soleil l\'après-midi\n→ botrytis', 'cwt', anchor='start', size=0.86)
    m.dot(-0.58, 44.84, 'Bordeaux', city=True, dx=-5, dy=3, anchor='end')
    m.dot(-0.77, 45.26, 'Saint-Estèphe', '', -5, 3, 'end')
    m.dot(-0.745, 45.2, 'Pauillac', '', -5, 3, 'end')
    m.dot(-0.74, 45.15, 'Saint-Julien', '', -5, 3, 'end')
    m.dot(-0.67, 45.04, 'Margaux', '', -5, 3, 'end')
    m.dot(-0.62, 44.75, 'Pessac-Léognan', '', -5, 3, 'end')
    m.dot(-0.42, 44.69, 'Graves', '', -5, 3, 'end')
    m.dot(-0.315, 44.605, 'Barsac', '', 5, -2)
    m.dot(-0.345, 44.535, 'Sauternes', '', -5, 3, 'end')
    m.dot(-0.2, 44.93, 'Pomerol', '', 0, -6, 'middle')
    m.dot(-0.155, 44.894, 'Saint-Émilion', '', 5, 3)
    m.dot(0.48, 44.85, 'Bergerac', '', 0, -8, 'middle')
    return m.svg('Bordeaux (zones schématiques)')


SHEET = {'id': 'c-bordeaux', 'after': 'f08', 'order': 1, 'title': 'Carte · Bordeaux', 'maps': [bordeaux_map],
     'lede': 'Climat <b>océanique</b> : hivers doux, mais pluie toute l\'année → millésimes variables. '
             'Le <b>sol</b> choisit le cépage : graves chaudes de la rive gauche → cabernet sauvignon ; argile et calcaire '
             'froids de la rive droite → merlot.',
     'legend': [('warm', 'Graves chaudes (rive gauche)'), ('cool', 'Argile, calcaire : plus froids (rive droite)'),
                ('alt', 'Forêt des Landes : abri du vent'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Rive gauche : graves chaudes → cabernet sauvignon', 'rows': [
             ['Haut-Médoc', 'Croupes de graves (galets) le long de l\'estuaire : chaudes, drainantes ; les meilleurs crus',
              'cabernet sauvignon dominant : cassis, cèdre, tannins puissants, longue garde', 'Pauillac, Saint-Julien'],
             ['Nord / sud du Haut-Médoc', 'Saint-Estèphe : plus d\'argile. Margaux : graves plus fines, sols plus pauvres',
              'Saint-Estèphe : plus austère jeune, plus de merlot ; Margaux : intensité prononcée', 'Saint-Estèphe, Margaux'],
             ['Graves, Pessac-Léognan', 'Graves (galets, graviers) au sud de la ville ; Pessac-Léognan : les meilleurs sites',
              'rouges de cabernet ; blancs sauvignon-sémillon en fût : agrumes, pain grillé', 'Pessac-Léognan, Graves'],
             ['Sauternes, Barsac', 'Le Ciron, froid, rejoint la Garonne : brumes le matin, soleil l\'après-midi → pourriture noble',
              'sémillon botrytisé : liquoreux, abricot, miel, marmelade, acidité qui équilibre', 'Sauternes, Barsac'],
         ]},
         {'h': 'Rive droite et Entre-Deux-Mers : argile froide → merlot', 'rows': [
             ['Saint-Émilion', 'Plateau calcaire et côtes argilo-calcaires (meilleurs vins) ; sables en pied de côte (plus simples)',
              'merlot + cabernet franc : prune, tannins plus souples', 'Saint-Émilion (Grand Cru)'],
             ['Pomerol', 'Plateau d\'argile (argile bleue) et de graves : sol froid qui retient l\'eau',
              'merlot dominant : corps puissant, tannins moyens, prune bleue, chocolat', 'Pomerol'],
             ['Entre-Deux-Mers', 'Entre Garonne et Dordogne', 'blancs secs sauvignon-sémillon en inox : frais, fruités ; rouges en Bordeaux AOC',
              'Entre-Deux-Mers'],
         ]},
     ],}
