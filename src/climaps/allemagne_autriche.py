"""Carte climat : Allemagne, Autriche, Hongrie (et Grèce en encart)."""
from climap_core import Map

RHINE = {'Rhine', 'Rhin', 'Rhein', 'Mosel', 'Main'}


def river(m, pts):
    """Small river Natural Earth lacks, drawn by hand."""
    m.parts.append(f'<path class="mr" d="{m.d(pts, False)}"/>')


def lake(m, pts):
    m.parts.append(f'<path class="msea" style="stroke:var(--cool);stroke-width:.5" d="{m.d(pts, True)}"/>')


def de_map():
    m = Map('cm-germ-o', (6.0, 9.4, 47.75, 50.9), 230, fs=9.2, detail=10)
    m.land({'Germany'})
    # zones (schematic)
    m.poly([(6.3, 49.55), (6.75, 49.5), (7.25, 49.75), (7.75, 50.2), (7.6, 50.72), (6.85, 50.72), (6.6, 50.3), (6.3, 49.9)], 'cz cool')
    m.poly([(7.95, 49.68), (8.32, 49.68), (8.3, 49.3), (8.22, 49.0), (7.95, 48.9), (7.75, 48.6), (7.6, 48.2), (7.45, 47.85),
            (7.25, 47.85), (7.3, 48.3), (7.55, 48.85), (7.9, 49.1)], 'cz dry')
    m.poly([(8.3, 48.95), (8.05, 48.55), (7.92, 48.15), (7.8, 47.75), (7.55, 47.65), (7.55, 47.95), (7.62, 48.3), (7.85, 48.65),
            (8.12, 48.98)], 'cz warm')
    # relief (hand-drawn: Natural Earth lacks these small ranges)
    m.mountains([(7.85, 50.1), (8.1, 50.12), (8.35, 50.17), (8.65, 50.29), (8.78, 50.38), (8.6, 50.45), (8.25, 50.33), (7.95, 50.25),
                 (7.78, 50.18)])
    m.mountains([(7.6, 49.6), (8.0, 49.6), (8.05, 49.4), (8.02, 49.15), (7.95, 49.05), (7.55, 49.05), (7.45, 49.3)])
    m.mountains([(8.35, 48.95), (8.7, 48.9), (8.62, 48.4), (8.5, 47.75), (7.75, 47.7), (7.95, 48.05), (8.05, 48.4), (8.2, 48.7)])
    m.region('Vosges', 'cmt')
    m.rivers(RHINE)
    river(m, [(7.31, 49.71), (7.46, 49.79), (7.65, 49.79), (7.8, 49.8), (7.87, 49.84), (7.9, 49.96)])  # Nahe
    river(m, [(6.95, 50.5), (7.02, 50.52), (7.1, 50.54), (7.2, 50.55), (7.27, 50.56)])  # Ahr
    for x0, x1 in ((6.0, 6.16), (9.24, 9.4)):
        m.parts.append(f'<path class="czoom" d="{m.d([(x0, 50.0), (x1, 50.0)], False)}"/>')
    m.text(6.2, 50.03, '50° N', 'crg', anchor='start', size=0.75)
    # winds, labels
    m.arrow([(6.55, 49.25), (7.4, 49.25)], 'cold')
    m.text(6.6, 49.13, 'pluie', 'cwt', anchor='start', size=0.85)
    m.text(8.95, 49.3, 'ombre\npluvio-\nmétrique', 'cht', size=0.85)
    m.text(8.4, 50.47, 'TAUNUS', 'crg', size=0.72, rot=-22)
    m.text(7.72, 49.4, 'HAARDT', 'crg', rot=-80, size=0.72)
    m.text(8.42, 48.3, 'FORÊT-NOIRE', 'crg', rot=-80, size=0.72)
    m.text(7.05, 48.35, 'VOSGES', 'crg', rot=-65, size=0.72)
    m.text(8.6, 49.62, 'Rhin', 'cwt', size=0.85)
    m.soil(6.12, 49.66, 'ardoise')
    m.soil(6.25, 50.38, 'ardoise')
    m.dot(7.07, 49.92, 'Mosel', 'pentes sud', -5, 3, 'end', below=True)
    m.dot(8.0, 50.01, 'Rheingau', '', -4, -5, 'middle')
    m.dot(7.8, 49.81, 'Nahe', '', -5, 4, 'end')
    m.dot(8.2, 49.8, 'Rheinhessen', '', 5, 4)
    m.dot(8.18, 49.42, 'Pfalz', '', 5, 3)
    m.dot(7.68, 48.1, 'Baden', 'le plus chaud', 5, 3, below=True)
    m.dot(7.1, 50.54, 'Ahr', '', -5, -3, 'end')
    m.dot(8.68, 50.11, 'Francfort', city=True, dx=4, dy=-5)
    m.dot(7.75, 48.58, 'Strasbourg', city=True, dx=-5, dy=3, anchor='end')
    return m.svg('Allemagne (zones schématiques)')


def gr_inset(outer, lon, lat, w):
    """Greece drawn as an inset (own projection) in the empty south-east corner of the Austria map."""
    g = Map(outer.key, (21.35, 25.85, 36.15, 40.95), w, fs=outer.fs * 0.92, detail=50)
    g.land({'Greece'})
    g.dot(22.07, 40.63, 'Naoussa', '', 5, 4)
    g.dot(22.66, 37.82, 'Nemea', '', 5, 4)
    g.dot(25.43, 36.42, 'Santorin', '', -5, -4, 'end')
    g.text(24.7, 38.9, 'mer\nÉgée', 'mw', size=0.95)
    g.text(21.5, 40.73, 'GRÈCE', 'crg', anchor='start', size=0.8)
    g.text(22.2, 40.25, 'altitude', 'cat', anchor='start', size=0.85)
    g.text(23.2, 37.4, 'altitude', 'cat', anchor='start', size=0.85)
    g.soil(25.75, 38.2, 'volcanique', anchor='end', size=0.95)
    g.text(25.7, 36.8, 'vent, sec', 'cht', anchor='end', size=0.85)
    x, y = outer.xy(lon, lat)
    cid = f'{outer.key}-gclip'
    outer.parts.append(f'<g transform="translate({x:.1f} {y:.1f})"><clipPath id="{cid}"><rect width="{g.w:.0f}" height="{g.h:.0f}"/></clipPath>'
                       f'<g clip-path="url(#{cid})"><rect class="msea" width="{g.w:.0f}" height="{g.h:.0f}"/>{"".join(g.parts)}</g>'
                       f'<rect width="{g.w:.0f}" height="{g.h:.0f}" style="fill:none;stroke:var(--muted);stroke-width:.8"/></g>')


def at_map():
    m = Map('cm-germ-z', (14.3, 22.0, 45.6, 49.05), 340, fs=9.2, detail=10)
    m.land({'Austria', 'Hungary'})
    m.poly([(16.3, 48.25), (17.1, 48.2), (18.2, 47.95), (19.6, 47.75), (19.6, 46.6), (18.0, 46.2), (16.9, 46.75), (16.3, 47.3)], 'cz warm')
    m.region('ALPS', 'cmt')
    m.mountains([(14.4, 48.5), (15.35, 48.42), (15.6, 48.55), (15.75, 48.8), (15.6, 49.0), (14.4, 49.0)])
    m.mountains([(21.15, 48.2), (21.45, 48.18), (21.75, 48.42), (21.65, 48.62), (21.3, 48.55), (21.12, 48.35)])
    m.rivers({'Donau', 'Danube'})
    river(m, [(22.15, 48.4), (21.9, 48.25), (21.65, 48.17), (21.41, 48.12), (21.38, 48.02), (21.08, 47.93), (20.8, 47.62),
              (20.6, 47.35), (20.2, 47.18), (20.1, 46.9), (20.15, 46.3)])  # Tisza
    river(m, [(21.66, 48.4), (21.57, 48.32), (21.43, 48.25), (21.36, 48.16), (21.41, 48.12)])  # Bodrog
    lake(m, [(16.76, 47.96), (16.85, 47.94), (16.85, 47.85), (16.81, 47.75), (16.83, 47.68), (16.78, 47.63), (16.7, 47.67),
             (16.68, 47.76), (16.7, 47.86)])
    m.arrow([(15.62, 49.0), (15.45, 48.52)], 'air')
    m.text(14.36, 48.93, 'air froid de\nla forêt de\nBohême (nuit)', 'cat', anchor='start', size=0.85)
    m.arrow([(17.9, 47.97), (17.0, 47.97)], 'hot')
    m.text(17.95, 48.07, 'air chaud\npannonien', 'cht', anchor='start', size=0.85)
    m.text(16.76, 47.45, 'brumes → botrytis', 'cwt', size=0.85)
    m.text(20.95, 48.5, 'brumes\n(Bodrog, Tisza)', 'cwt', anchor='end', size=0.85)
    m.text(15.5, 47.4, 'ALPES', 'crg', size=0.85)
    m.text(17.75, 47.78, 'Danube', 'cwt', size=0.85)
    m.text(14.95, 47.72, 'AUTRICHE', 'crg', size=0.72)
    m.text(17.9, 46.45, 'HONGRIE', 'crg', size=0.72)
    m.soil(14.35, 48.2, 'gneiss, granite\nloess (bas)')
    m.soil(21.35, 47.95, 'volcanique', anchor='end')
    m.dot(15.42, 48.37, 'Wachau', '', -5, -2, 'end')
    m.dot(16.35, 48.62, 'Weinviertel', '', 5, 3)
    m.dot(16.37, 48.21, 'Wien', '', 5, 8)
    m.dot(16.67, 47.8, 'Burgenland', '', -6, 3, 'end')
    m.dot(15.55, 46.7, 'Steiermark', '', 5, 3)
    m.dot(21.41, 48.12, 'Tokaj', '', -5, -3, 'end')
    m.dot(19.04, 47.5, 'Budapest', city=True, dx=-5, dy=-4, anchor='end')
    gr_inset(m, 19.6, 47.78, 100)
    return m.svg('Autriche, Tokaj ; encart : Grèce')


SHEET = {'id': 'c-germ', 'after': 'f12', 'order': 1, 'title': 'Carte · Allemagne, Autriche, Hongrie', 'maps': [de_map, at_map],
         'lede': 'À la limite nord de la vigne (50° N), l\'Allemagne va chercher <b>la chaleur</b> : pentes raides exposées sud, rivière qui '
                 'réfléchit la lumière, ardoise qui chauffe. Plus à l\'est, le climat devient continental : en Autriche et à Tokaj, '
                 '<b>l\'eau et les vents</b> font le style (fraîcheur nocturne du Danube, brumes et botrytis).',
         'legend': [('cool', 'Frais : à la limite de maturité'), ('warm', 'Plus chaud : Bade, Pannonie'),
                    ('dry', 'Ombre pluviométrique'), ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
         'blocks': [
             {'h': 'Allemagne : gagner de la chaleur à la limite nord', 'rows': [
                 ['Mosel, Ahr', 'Frais, limite de maturité ; pentes très raides exposées sud, rivière qui réfléchit, ardoise qui chauffe',
                  'Mosel : riesling léger, faible en alcool, acidité élevée, souvent demi-sec. Ahr : spätburgunder léger, acidité élevée', ''],
                 ['Rheingau, Nahe', 'Le Rhin coule d\'est en ouest : coteaux plein sud ; le Taunus coupe les vents froids du nord',
                  'riesling plus mûr qu\'en Mosel (pêche, agrumes), plus de corps, plus souvent sec ; Nahe : entre les deux', ''],
                 ['Pfalz (Palatinat rhénan)', 'À l\'abri de la Haardt (suite des Vosges) : ombre pluviométrique, ensoleillé, chaud, sec',
                  'riesling plus riche, souvent sec ; spätburgunder', ''],
                 ['Baden (Pays de Bade)', 'La région la plus méridionale et la plus chaude',
                  'spätburgunder au corps puissant, souvent élevé en fût ; vins secs', ''],
             ]},
             {'h': 'Autriche, Hongrie, Grèce : l\'eau et l\'air font le style', 'rows': [
                 ['Niederösterreich', 'Wachau : terrasses de gneiss et granite, loess en bas ; air froid de Bohême la nuit, pannonien le jour. Weinviertel : nord-est',
                  'arômes gardés : grüner veltliner (poivre blanc) et riesling secs ; Weinviertel : grüner veltliner poivré', 'Wachau DAC, Weinviertel DAC'],
                 ['Burgenland', 'Pannonien, plus chaud ; le lac de Neusiedl, peu profond, crée des brumes → botrytis',
                  'rouges de blaufränkisch (cerise noire, poivre noir) ; liquoreux botrytisés (welschriesling)', ''],
                 ['Steiermark, Wien', 'Steiermark au sud ; Wien : vignobles dans la capitale',
                  'Steiermark : sauvignon blanc à l\'acidité élevée ; Wien : surtout des blancs', ''],
                 ['Tokaj (Hongrie)', 'Confluent du Bodrog et de la Tisza : brumes matinales, automnes longs et chauds → botrytis ; sols volcaniques',
                  'furmint botrytisé : très doux, acidité élevée, abricot, marmelade, miel', 'Tokaji Aszú, Eszencia'],
                 ['Grèce (encart)', 'Méditerranéen chaud : l\'altitude (Naoussa, Nemea) et la mer rafraîchissent ; Santorin : sable volcanique, vent, sec',
                  'xinomavro et assyrtiko : acidité élevée malgré la chaleur ; agiorgitiko fruité', 'Naoussa, Nemea, Santorin'],
             ]},
         ],}
