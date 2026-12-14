"""Generate carbonate_system_schematic.svg (16:9, for slides).
Run: python3 make_carbonate_schematic.py
Chemical formulas are written as CO_2, HCO_3^-, CO_3^2-, Ca^2+ ... and converted to SVG sub/superscripts.
"""
import math, os, re

W, H = 1600, 900
FONT = "Arial, Helvetica, sans-serif"
C = dict(ink='#1d2b33', muted='#5a6770', core='#2a78d6', core_fill='#e3eefb', y='#d9541e', y_fill='#fdeee6',
         gray='#7d8a93', gray_fill='#f3f5f6', water='#eaf3fb', water_edge='#7fb2e5', air='#ffffff', x='#2a78d6')
out = []


def chem(text, size):
    """Convert mini-markup to <tspan>s. _x = subscript, ^x = superscript (x: digits then optional sign/degree)."""
    parts, i, base = [], 0, 0.0
    sub, sup = 0.32*size, 0.38*size
    small = round(size*0.68, 1)
    pat = re.compile(r'_(\d+|[A-Z])|\^(\d*[+\-−°]?)')
    pos = 0
    for m in pat.finditer(text):
        if m.start() > pos:
            parts.append(('n', text[pos:m.start()]))
        if m.group(1) is not None: parts.append(('sub', m.group(1)))
        else: parts.append(('sup', m.group(2).replace('-', '−')))
        pos = m.end()
    if pos < len(text): parts.append(('n', text[pos:]))
    s, cur = '', 0.0
    for kind, t in parts:
        t = t.replace('&', '&amp;').replace('<', '&lt;')
        target = {'n': 0.0, 'sub': sub, 'sup': -sup}[kind]
        dy = target - cur; cur = target
        fs = '' if kind == 'n' else f' font-size="{small}"'
        s += f'<tspan dy="{dy:.1f}"{fs}>{t}</tspan>'
    if cur: s += f'<tspan dy="{-cur:.1f}"></tspan>'
    return s


def text(x, y, t, size=24, anchor='middle', weight='normal', fill=None, style=''):
    out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
               f'font-weight="{weight}" fill="{fill or C["ink"]}"{style}>{chem(t, size)}</text>')


def box(x, y, w, h, stroke, fill, dashed=False, r=14, sw=2.5):
    da = ' stroke-dasharray="9 7"' if dashed else ''
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')


def arrow(x1, y1, x2, y2, color, width=3, dashed=False, head='end'):
    da = ' stroke-dasharray="9 7"' if dashed else ''
    mid = {'end': f' marker-end="url(#h-{color[1:]})"', 'both': f' marker-start="url(#t-{color[1:]})" marker-end="url(#h-{color[1:]})"'}[head]
    out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{da}{mid}/>')


def equilibrium(x1, x2, y, color):
    """Two half-arrows (forward on top, backward below) = reversible reaction."""
    arrow(x1, y-7, x2, y-7, color, 3); arrow(x2, y+7, x1, y+7, color, 3)


colors = {C['core'], C['y'], C['gray'], C['ink']}
defs = ''.join(
    f'<marker id="h-{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
    f'<marker id="t-{c[1:]}" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M10,0 L0,5 L10,10 z" fill="{c}"/></marker>'
    for c in colors)

# ---------------- background: air and water ----------------
surf = 205
wave = ' '.join(f'L{x},{surf + 9*math.sin(x/38):.1f}' for x in range(0, W+1, 8))
out.append(f'<rect width="{W}" height="{H}" fill="{C["air"]}"/>')
out.append(f'<path d="M0,{surf} {wave} L{W},{H} L0,{H} Z" fill="{C["water"]}"/>')
out.append(f'<path d="M0,{surf} {wave}" fill="none" stroke="{C["water_edge"]}" stroke-width="3"/>')
text(34, 58, 'Atmosphere', 26, 'start', 'bold', C['muted'])
text(34, 262, 'Lake water', 26, 'start', 'bold', C['muted'])

# ---------------- gas phase ----------------
gx, gw = 330, 220
box(gx, 70, gw, 84, C['core'], '#ffffff')
text(gx+gw/2, 125, 'CO_2(g)', 40, weight='bold')

# ---------------- core carbonate chain ----------------
cy, bh, bw = 330, 96, 230
xs = [320, 790, 1260]
labels = ['CO_2(aq)', 'HCO_3^-', 'CO_3^2-']
for x, l in zip(xs, labels):
    box(x, cy, bw, bh, C['core'], C['core_fill'])
    text(x+bw/2, cy+63, l, 44, weight='bold')
# gas exchange
gxm = gx+gw/2
arrow(gxm-12, 160, gxm-12, cy-8, C['core'], 3); arrow(gxm+12, cy-8, gxm+12, 160, C['core'], 3)
text(gxm+34, 262, 'Gas exchange', 23, 'start', fill=C['core'])
text(gxm+34, 290, '[CO_2(aq)] = K_H · pCO_2', 21, 'start', fill=C['muted'])
# acid–base steps
for (a, b), pk in zip(((xs[0]+bw, xs[1]), (xs[1]+bw, xs[2])), ('pK_1 ≈ 6.35', 'pK_2 ≈ 10.33')):
    equilibrium(a+14, b-14, cy+bh/2, C['core'])
    text((a+b)/2, cy+bh/2-24, 'releases H^+', 22, fill=C['core'], weight='bold')
    text((a+b)/2, cy+bh/2+48, pk, 22, fill=C['muted'])
# DIC / alkalinity bracket
by = cy+bh+44
out.append(f'<path d="M{xs[0]},{by-14} L{xs[0]},{by} L{xs[2]+bw},{by} L{xs[2]+bw},{by-14}" fill="none" stroke="{C["muted"]}" stroke-width="2"/>')
text((xs[0]+xs[2]+bw)/2, by+34, 'DIC = CO_2(aq) + HCO_3^- + CO_3^2-   ·   Alkalinity ≈ HCO_3^- + 2 CO_3^2- + OH^- − H^+', 23, fill=C['ink'])
# Model X note (temperature & activity)
text(xs[2]+bw, 262, 'Model X: K values shift with', 21, 'end', fill=C['x'], style=' font-style="italic"')
text(xs[2]+bw, 289, 'temperature and ionic strength', 21, 'end', fill=C['x'], style=' font-style="italic"')

# ---------------- Model Y additions ----------------
py = 640
box(1010, py, 520, 128, C['y'], C['y_fill'])
text(1270, py+40, 'Ca^2+ / Mg^2+ ion pairs', 27, weight='bold', fill=C['y'])
text(1270, py+78, 'CaCO_3^°, MgCO_3^°, CaHCO_3^+, MgHCO_3^+', 23)
text(1270, py+110, 'bind carbonate, still counted in DIC & alkalinity', 20, fill=C['muted'])
arrow(xs[2]+bw/2, cy+bh+92, 1310, py-8, C['y'], 3, head='both')
arrow(xs[1]+bw-10, cy+bh+92, 1150, py-8, C['y'], 3, head='both')

box(520, py, 440, 128, C['y'], C['y_fill'])
text(740, py+40, 'Non-carbonate alkalinity', 27, weight='bold', fill=C['y'])
text(740, py+78, 'silicate (H_3SiO_4^-), NH_3,', 23)
text(740, py+110, 'organic acids from DOC', 23)

# ---------------- processes not modelled (enter through measured inputs) ----------------
box(40, py, 430, 128, C['gray'], C['gray_fill'], dashed=True)
text(255, py+40, 'Photosynthesis / respiration', 25, weight='bold', fill=C['gray'])
text(255, py+78, 'uptake of CO_2 → pH ↑ (blooms: pH > 9)', 21)
text(255, py+110, 'release of CO_2 → pH ↓', 21)
arrow(330, py-8, xs[0]+60, cy+bh+92, C['gray'], 3, dashed=True, head='both')

box(1010, 800, 520, 70, C['gray'], C['gray_fill'], dashed=True)
text(1270, 845, 'CaCO_3(s) precipitation ("whiting")', 23, fill=C['ink'])
arrow(1270, py+128+6, 1270, 794, C['gray'], 3, dashed=True)

# river input
arrow(18, 520, 300, 520, C['gray'], 4, dashed=True)
text(24, 498, 'River input', 23, 'start', 'bold', C['gray'])
text(24, 560, 'DIC, alkalinity,', 20, 'start', fill=C['ink'])
text(24, 586, 'Ca^2+, DOC', 20, 'start', fill=C['ink'])

# ---------------- legend ----------------
lx, ly = 760, 52
items = [(C['core'], C['core_fill'], False, 'Core carbonate system (M0, Model X)'),
         (C['y'], C['y_fill'], False, 'Added in Model Y'),
         (C['gray'], C['gray_fill'], True, 'Not modelled: enters through measured inputs')]
for i, (s, f, d, lab) in enumerate(items):
    yy = ly + i*44
    box(lx, yy, 34, 26, s, f, dashed=d, r=6, sw=2.5)
    text(lx+50, yy+21, lab, 22, 'start')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       f'<title>Carbonate system in lake water and the processes that move pH</title><defs>{defs}</defs>'
       + ''.join(out) + '</svg>')
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carbonate_system_schematic.svg')
open(path, 'w', encoding='utf-8').write(svg)
print('wrote', path)
