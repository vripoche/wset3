"""Carte climat : Afrique du Sud (Western Cape)."""
from climap_core import Map, rings

ZA = 'South Africa'


def outline(m, focus):
    """Redraw the coastline over the climate zones (the zones are drawn over the sea too)."""
    for f in m.countries['features']:
        if f['properties'].get('ADMIN') in focus:
            for r in rings(f['geometry']):
                if len(r) > 3 and m.near(r):
                    m.parts.append(f'<path class="mf" style="fill:none" d="{m.d(r, True)}"/>')


# Cape Fold mountains, drawn by hand (schematic)
RANGES = [
    [(18.37, -33.93), (18.44, -33.95), (18.46, -34.1), (18.42, -34.25), (18.36, -34.12)],                       # péninsule du Cap
    [(19.1, -32.75), (19.4, -32.75), (19.35, -33.5), (19.25, -33.75), (19.15, -33.98), (19.05, -34.1), (18.9, -34.08),
     (18.97, -33.88), (19.05, -33.6), (19.0, -33.2)],                                                          # Drakenstein, Hottentots-Holland
    [(19.3, -33.97), (20.0, -34.0), (20.45, -34.06), (20.45, -34.14), (19.95, -34.12), (19.3, -34.07)],          # Riviersonderend
    [(20.05, -33.7), (20.6, -33.78), (21.35, -33.82), (21.35, -33.94), (20.6, -33.9), (20.05, -33.79)],          # Langeberg
]
BREEDE = [(19.3, -33.38), (19.4, -33.6), (19.55, -33.7), (19.85, -33.84), (20.1, -33.94), (20.45, -34.03), (20.7, -34.22), (20.86, -34.4)]


def za_map():
    m = Map('cm-afs', (17.25, 21.3, -34.9, -32.8), 520, fs=9.2, detail=10)
    m.land({ZA})
    m.poly([(17.2, -32.75), (18.2, -32.75), (18.3, -32.9), (18.45, -33.45), (18.7, -33.72), (18.78, -33.97), (18.95, -34.12), (19.2, -34.25),
            (19.5, -34.35), (19.9, -34.48), (20.4, -34.55), (21.35, -34.3), (21.35, -35.0), (17.2, -35.0)], 'cz cool')
    m.poly([(18.2, -32.75), (19.05, -32.75), (19.0, -33.6), (18.92, -33.85), (18.78, -33.97), (18.7, -33.72), (18.45, -33.45)], 'cz warm')
    m.poly([(18.95, -34.1), (19.25, -34.06), (19.32, -34.22), (19.0, -34.25)], 'cz alt')
    m.poly([(19.25, -33.3), (19.45, -33.4), (19.7, -33.6), (20.1, -33.78), (21.35, -33.95), (21.35, -34.1), (20.5, -34.08),
            (19.9, -33.98), (19.4, -33.85), (19.25, -33.6)], 'cz dry')
    for pts in RANGES:
        m.mountains(pts)
    outline(m, {ZA})
    m.parts.append(f'<path class="mr" d="{m.d(BREEDE, False)}"/>')
    # sea and winds
    m.arrow([(17.55, -34.2), (17.55, -32.85)], 'cold')
    m.text(17.42, -33.52, 'courant de Benguela (froid)', 'cwt', rot=-90, size=0.9)
    m.text(17.95, -34.45, 'ATLANTIQUE', 'mw', size=0.85)
    m.text(20.75, -34.75, 'OCÉAN INDIEN', 'mw', size=0.85)
    m.text(18.72, -34.27, 'False Bay', 'mw', size=0.8)
    m.arrow([(17.85, -33.62), (18.33, -33.62)], 'cold')
    for a, b in (((19.0, -34.62), (18.74, -34.17)), ((18.78, -34.6), (18.48, -34.27))):
        m.arrow([a, b], 'cold')
    m.text(18.92, -34.73, 'vent du sud-est (« Cape Doctor ») :\nsec, limite les maladies', 'cwt', anchor='end', size=0.88)
    m.text(20.65, -33.52, 'intérieur abrité :\nchaud, sec, irrigation', 'cht', size=0.88)
    m.text(20.55, -34.2, 'Breede', 'cwt', anchor='start', size=0.8)
    m.dot(20.0, -34.83, 'cap des Aiguilles', city=True, dx=5, dy=3)
    m.dot(18.42, -33.92, 'Le Cap', city=True, dx=-5, dy=3, anchor='end')
    m.dot(18.73, -33.4, 'Swartland', 'chaud, sec', 5, 3)
    m.dot(18.65, -33.83, 'Durbanville', '', -5, -4, 'end')
    m.dot(18.43, -34.03, 'Constantia', '', -5, 6, 'end')
    m.dot(18.86, -33.93, 'Stellenbosch', '', -4, 13, 'middle')
    m.dot(18.97, -33.73, 'Paarl', 'plus chaud', 5, 3)
    m.dot(19.06, -34.17, 'Elgin', 'altitude', 5, 3)
    m.dot(19.27, -34.38, 'Walker Bay', '(Hemel-en-Aarde)', 5, 3, below=True)
    m.dot(19.75, -34.6, 'Elim', 'très venteux', 5, 3)
    m.dot(19.45, -33.65, 'Worcester', '', -5, -4, 'end')
    m.dot(19.88, -33.8, 'Robertson', '', 5, -4)
    m.soil(20.0, -33.92, 'calcaire')
    m.soil(18.92, -33.85, 'granite (pentes),\nsable (bas)')
    return m.svg('Western Cape (zones et reliefs schématiques)')


SHEET = {'id': 'c-afsud', 'after': 'f16', 'order': 1, 'title': 'Carte · Afrique du Sud', 'maps': [za_map],
     'lede': 'Un climat <b>méditerranéen chaud</b>, rafraîchi par <b>deux océans</b> : le courant froid de Benguela à l\'ouest, les brises et le '
             'vent du sud-est au sud. Plus on s\'éloigne de la mer, plus il fait chaud ; derrière les montagnes, il faut irriguer.',
     'legend': [('cool', 'Influence de l\'océan : frais'), ('alt', 'Altitude : frais'), ('warm', 'Intérieur : chaud'),
                ('dry', 'Derrière les montagnes : chaud, sec, irrigué'), ('mnt', 'Montagne'), ('sol', 'Sol dominant')],
     'blocks': [
         {'h': 'Coastal Region : l\'océan, les brises et les coteaux', 'rows': [
             ['Stellenbosch', 'Montagnes : granite en pente, sols plus sableux en bas ; brises fraîches de False Bay',
              'cabernet sauvignon, assemblages bordelais, pinotage, chenin blanc : maturité avec fraîcheur', ''],
             ['Paarl', 'Plus à l\'intérieur, moins de brises : plus chaud', 'shiraz, chenin blanc, pinotage plus mûrs', ''],
             ['Swartland', 'Chaud et sec ; vieux gobelets cultivés sans irrigation : rendements faibles',
              'chenin blanc, grenache, syrah concentrés ; assemblages de style rhodanien', ''],
             ['Constantia, Durbanville', 'Près du Cap, influence de l\'océan : frais', 'sauvignon blanc à l\'acidité élevée', ''],
         ]},
         {'h': 'Cape South Coast et Breede River Valley', 'rows': [
             ['Elgin', 'Plateau en altitude, frais (vergers de pommes)', 'sauvignon blanc, chardonnay, pinot noir à l\'acidité élevée', ''],
             ['Walker Bay (Hemel-en-Aarde)', 'Au bord de l\'océan : océanique frais', 'pinot noir et chardonnay de style bourguignon', ''],
             ['Elim', 'Près du cap des Aiguilles : très frais, très venteux', 'sauvignon blanc, acidité élevée', ''],
             ['Robertson, Worcester', 'Intérieur, derrière les montagnes : chaud, sec, irrigué (Breede) ; sols calcaires à Robertson',
              'Robertson : chardonnay, mousseux, shiraz ; Worcester : volumes, eaux-de-vie', ''],
         ]},
     ],}
