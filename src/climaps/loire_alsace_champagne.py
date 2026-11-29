"""Carte climat : Loire, Alsace, Champagne (les vignobles frais du nord)."""
from climap_core import Map, rings


def clip_open(m, names):
    """Start a group clipped to the named countries (hand-drawn zones stop at the coast). Close with clip_close."""
    cid = m.key + '-clip'
    d = ''.join(m.d(r, True) for f in m.countries['features'] if (f['properties'].get('ADMIN') in names)
                for r in rings(f['geometry']) if len(r) > 3 and m.near(r))
    m.parts.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">')


def clip_close(m):
    m.parts.append('</g>')


def span_all(fig):
    """Make a figure span the whole map grid (first row), so that the wide Loire map sits above the two others."""
    return fig.replace('<figure class="cmap">', '<figure class="cmap" style="grid-column:1/-1">', 1)


def loire_map():
    m = Map('cm-nord-l', (-2.55, 3.15, 46.93, 47.93), 520, fs=9.2, detail=10)
    m.land({'France'})
    clip_open(m, {'France'})
    m.poly([(-3.0, 48.3), (-0.25, 48.3), (-0.25, 46.3), (-3.0, 46.3)], 'cz cool')
    clip_close(m)
    m.mountains([(-1.25, 47.18), (-0.88, 47.18), (-0.82, 47.02), (-0.92, 46.95), (-1.2, 46.96)])
    m.rivers({'Loire', 'Vienne'})
    m.arrow([(-2.5, 47.83), (0.6, 47.83)], 'cold')
    m.text(-2.45, 47.865, 'Atlantique : l\'influence océanique s\'estompe vers l\'est', 'cwt', anchor='start', size=0.92)
    m.text(3.1, 47.82, 'continental : hivers froids,', 'cht', anchor='end', size=0.9)
    m.text(3.1, 47.76, 'étés courts, gel de printemps', 'cht', anchor='end', size=0.9)
    m.text(-2.5, 47.0, 'ATLANTIQUE', 'mw', anchor='start', size=0.9)
    m.text(-1.75, 47.55, 'PAYS NANTAIS', 'crg', size=0.8)
    m.text(-0.45, 47.6, 'ANJOU-SAUMUR', 'crg', size=0.8)
    m.text(0.55, 47.6, 'TOURAINE', 'crg', size=0.8)
    m.text(2.55, 47.55, 'CENTRE', 'crg', size=0.8)
    m.soil(-2.2, 47.47, 'granite, schiste')
    m.soil(-0.85, 47.5, 'schiste')
    m.soil(-0.25, 47.5, 'tuffeau')
    m.soil(2.2, 47.47, 'silex, calcaire')
    m.text(-1.04, 47.07, 'MAUGES', 'crg', size=0.72)
    m.text(-1.04, 47.0, '(abri)', 'crg', size=0.72)
    m.text(-0.5, 47.05, 'brumes → botrytis', 'cwt', anchor='start', size=0.86)
    m.dot(-1.55, 47.22, 'Nantes', city=True, dx=-3, dy=-5, anchor='end')
    m.dot(-1.3, 47.14, 'Muscadet', '', -5, 3, 'end')
    m.dot(-0.66, 47.38, 'Savennières', '', -4, -5, 'end')
    m.dot(-0.57, 47.29, '', '', 0, 0)
    m.text(-0.526, 47.201, 'Coteaux\ndu Layon', 'mt', anchor='start')
    m.dot(-0.08, 47.26, 'Saumur', '', 0, -7, 'middle')
    m.dot(0.17, 47.28, 'Bourgueil', '', 3, -8, 'start')
    m.dot(0.24, 47.17, 'Chinon', '', 6, 4, 'start')
    m.dot(0.8, 47.41, 'Vouvray', '', 5, 4)
    m.dot(2.49, 47.23, 'Menetou-Salon', '', -5, -6, 'end')
    m.dot(2.84, 47.33, 'Sancerre', '', -5, -3, 'end')
    m.dot(2.95, 47.28, 'Pouilly-Fumé', '', 0, 14, 'end')
    return span_all(m.svg('Val de Loire, d\'ouest en est (zones schématiques)'))


def champagne_map():
    m = Map('cm-nord-c', (3.25, 4.7, 48.86, 49.31), 260, fs=9.2, detail=10)
    m.land({'France'})
    m.mountains([(3.85, 49.2), (4.2, 49.215), (4.3, 49.15), (4.12, 49.1), (3.9, 49.11)])
    m.rivers({'Marne'})
    m.soil(3.28, 49.285, 'craie')
    m.text(3.28, 49.25, 'draine, garde l\'eau,\nréfléchit la chaleur', 'cht', anchor='start', size=0.86)
    m.arrow([(3.28, 49.11), (3.6, 49.11)], 'cold')
    m.text(3.28, 49.13, 'influence océanique', 'cwt', anchor='start', size=0.86)
    m.text(4.08, 49.172, 'MONTAGNE DE REIMS', 'crg', size=0.78)
    m.text(4.08, 49.135, 'pinot noir', 'crg', size=0.78)
    m.text(3.63, 49.0, 'VALLÉE DE LA MARNE', 'crg', size=0.78)
    m.text(3.63, 48.963, 'meunier', 'crg', size=0.78)
    m.text(4.06, 48.96, 'CÔTE DES', 'crg', anchor='start', size=0.78)
    m.text(4.06, 48.928, 'BLANCS', 'crg', anchor='start', size=0.78)
    m.text(4.06, 48.893, 'chardonnay', 'crg', anchor='start', size=0.78)
    m.dot(4.03, 49.26, 'Reims', city=True, dx=5, dy=3)
    m.dot(3.955, 49.04, 'Épernay', city=True, dx=5, dy=3)
    m.text(4.67, 49.285, '49° N : limite', 'cht', anchor='end', size=0.86)
    m.text(4.67, 49.25, 'de maturité', 'cht', anchor='end', size=0.86)
    return m.svg('Champagne')


def alsace_map():
    m = Map('cm-nord-a', (6.0, 8.4, 47.9, 48.62), 260, fs=9.2, detail=10)
    m.land({'France', 'Germany'})
    crest = [(7.2, 48.75), (7.25, 48.45), (7.12, 48.2), (7.02, 48.04), (7.08, 47.9), (6.95, 47.75)]
    foot = [(7.5, 48.75), (7.47, 48.5), (7.42, 48.3), (7.3, 48.15), (7.29, 47.98), (7.18, 47.85), (7.1, 47.75)]
    clip_open(m, {'France'})
    m.band(crest, [(8.4, 48.75), (8.4, 47.75)], 'cz dry')
    m.band([(lo - 0.07, la) for lo, la in foot], [(lo + 0.025, la) for lo, la in foot], 'cz warm')
    clip_close(m)
    m.mountains([(6.75, 48.75), (6.95, 48.5), (6.8, 48.2), (6.72, 47.9), (6.75, 47.75)] + [(lo - 0.05, la) for lo, la in foot[::-1]])
    m.rivers({'Rhin'})
    for la in (48.5, 48.05):
        m.arrow([(6.05, la), (6.7, la)], 'cold')
    m.text(6.05, 48.36, 'vents d\'ouest :', 'cwt', anchor='start', size=0.86)
    m.text(6.05, 48.31, 'pluie à l\'ouest', 'cwt', anchor='start', size=0.86)
    m.text(6.05, 48.26, 'des Vosges', 'cwt', anchor='start', size=0.86)
    m.text(6.98, 48.3, 'VOSGES', 'crg', rot=-75, size=0.85)
    m.text(7.6, 48.4, 'ombre\npluvio-\nmétrique :\nsec, très\nensoleillé', 'cht', size=0.86)
    m.text(7.56, 48.5, 'BAS-RHIN', 'crg', anchor='start', size=0.72)
    m.text(7.4, 47.94, 'HAUT-RHIN', 'crg', anchor='start', size=0.72)
    m.text(8.0, 48.05, 'ALLEMAGNE', 'crg', size=0.72)
    m.dot(7.75, 48.58, 'Strasbourg', city=True, dx=5, dy=3)
    m.dot(7.36, 48.08, 'Colmar', city=True, dx=5, dy=3)
    m.text(7.42, 48.0, 'très sec', 'cht', anchor='start', size=0.84)
    m.soil(6.98, 47.99, 'sols très variés', anchor='end')
    m.text(6.98, 47.94, 'coteaux exposés est', 'cht', anchor='end', size=0.84)
    return m.svg('Alsace')


SHEET = {'id': 'c-nord', 'after': 'f10', 'order': 1, 'title': 'Carte · Loire, Alsace, Champagne',
     'maps': [loire_map, champagne_map, alsace_map],
     'cols': 'minmax(0,1fr) minmax(0,1fr)',
     'lede': 'Trois vignobles du nord, <b>frais</b>, où chaque degré de maturité compte. La Loire passe de l\'<b>océanique</b> (Nantes) au '
             '<b>continental</b> (Sancerre) ; l\'Alsace mûrit à l\'<b>abri des Vosges</b> ; la Champagne, à la limite nord, fait de son acidité une force.',
     'legend': [('cool', 'Loire : influence océanique'), ('warm', 'Alsace : coteaux exposés est'),
                ('dry', 'Alsace : ombre pluviométrique (sec)'), ('mnt', 'Collines, montagne'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Val de Loire : de l\'océanique au continental', 'rows': [
             ['Pays nantais', 'Océanique : doux, humide, nuageux ; granite, schiste',
              'melon blanc sur lie : corps léger, acidité élevée, citron, pomme', 'Muscadet'],
             ['Anjou-Saumur', 'Océanique modéré, abrité par les Mauges ; brumes du Layon → botrytis ; schiste, tuffeau',
              'chenin : sec (Savennières) ou liquoreux (Coteaux du Layon) ; cabernet franc', 'Savennières, Coteaux du Layon'],
             ['Touraine', 'Transition : l\'influence océanique s\'estompe ; tuffeau, graviers près des rivières',
              'Vouvray : sec à moelleux selon l\'année ; cabernet franc : framboise', 'Vouvray, Chinon, Bourgueil'],
             ['Centre', 'Continental : hivers froids, étés chauds mais courts, gel ; silex, calcaire',
              'sauvignon blanc : acidité élevée, groseille à maquereau, herbe coupée', 'Sancerre, Pouilly-Fumé'],
         ]},
         {'h': 'Alsace et Champagne : le nord-est', 'rows': [
             ['Alsace', 'Les Vosges arrêtent les vents d\'ouest pluvieux : sec, très ensoleillé ; automnes longs et secs',
              'blancs mûrs malgré 48° N, corps moyen à puissant ; surmaturation : VT, SGN', 'Alsace, VT, SGN'],
             ['Alsace : coteaux / plaine', 'Coteaux 200-400 m exposés est et sud-est ; sols très variés (granite, calcaire, grès…) ; plaine fertile',
              'coteaux : Grands Crus concentrés ; plaine : vins de volume', 'Alsace Grand Cru'],
             ['Champagne', '49° N, limite de maturité ; gel, grêle ; craie : draine, garde l\'eau, réfléchit la chaleur',
              'raisins juste mûrs : acidité élevée, alcool potentiel bas → vin de base idéal', 'Champagne'],
             ['Champagne : cépages', 'le meunier débourre tard, donc moins sensible au gel (Vallée de la Marne)',
              'pinot noir : structure ; chardonnay : finesse, acidité ; meunier : fruit', ''],
         ]},
     ],}
