"""Generate carbonate_system_simple.svg: a minimal carbonate-system sketch for the Motivation slide (16:9).
Run: python3 make_carbonate_simple.py
"""
import math, os, re

W, H = 1600, 900
FONT = "Arial, Helvetica, sans-serif"
INK, MUTED, BLUE, BLUE_FILL, ARROW = '#1d2b33', '#5a6770', '#2a78d6', '#e3eefb', '#6b7780'
WATER, WATER_EDGE = '#eaf3fb', '#7fb2e5'
out = []


def chem(t, size):
    """CO_2 -> CO2 with subscript, Ca^2+ -> superscript."""
    pat = re.compile(r'_(\d+)|\^(\d*[+\-°]?)')
    s, cur, pos, small = '', 0.0, 0, round(size*0.68, 1)
    def add(kind, txt):
        nonlocal s, cur
        target = {'n': 0.0, 'sub': 0.32*size, 'sup': -0.38*size}[kind]
        fs = '' if kind == 'n' else f' font-size="{small}"'
        s += f'<tspan dy="{target-cur:.1f}"{fs}>{txt}</tspan>'; cur = target
    for m in pat.finditer(t):
        if m.start() > pos: add('n', t[pos:m.start()])
        add('sub', m.group(1)) if m.group(1) else add('sup', m.group(2).replace('-', '−'))
        pos = m.end()
    if pos < len(t): add('n', t[pos:])
    if cur: s += f'<tspan dy="{-cur:.1f}"></tspan>'
    return s


def text(x, y, t, size=28, anchor='middle', weight='normal', fill=INK):
    out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
               f'font-weight="{weight}" fill="{fill}">{chem(t, size)}</text>')


def box(x, y, w, h, stroke=BLUE, fill=BLUE_FILL):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')


def line(x1, y1, x2, y2, color, both=False, width=3.5):
    m = f' marker-end="url(#h{color[1:]})"' + (f' marker-start="url(#t{color[1:]})"' if both else '')
    out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{m}/>')


def eq(x1, x2, y, color=BLUE):
    line(x1, y-8, x2, y-8, color); line(x2, y+8, x1, y+8, color)


defs = ''.join(f'<marker id="h{c[1:]}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
               f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
               f'<marker id="t{c[1:]}" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="5" markerHeight="5" orient="auto">'
               f'<path d="M10,0 L0,5 L10,10 z" fill="{c}"/></marker>' for c in (BLUE, ARROW))

# air / water
surf = 230
wave = ' '.join(f'L{x},{surf + 10*math.sin(x/40):.1f}' for x in range(0, W+1, 8))
out.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
out.append(f'<path d="M0,{surf} {wave} L{W},{H} L0,{H} Z" fill="{WATER}"/>')
out.append(f'<path d="M0,{surf} {wave}" fill="none" stroke="{WATER_EDGE}" stroke-width="3"/>')
text(40, 70, 'Atmosphere', 30, 'start', 'bold', MUTED)
text(40, 295, 'Lake water', 30, 'start', 'bold', MUTED)

# gas phase and the carbonate chain
bw, bh, cy = 250, 104, 335
xs = [300, 675, 1050]
box(xs[0], 70, bw, 92, fill='#ffffff')
text(xs[0]+bw/2, 133, 'CO_2(g)', 44, weight='bold')
for x, lab in zip(xs, ['CO_2(aq)', 'HCO_3^-', 'CO_3^2-']):
    box(x, cy, bw, bh)
    text(x+bw/2, cy+68, lab, 48, weight='bold')
gx = xs[0]+bw/2
line(gx-13, 170, gx-13, cy-10, BLUE); line(gx+13, cy-10, gx+13, 170, BLUE)
for a, b in ((xs[0]+bw, xs[1]), (xs[1]+bw, xs[2])):
    eq(a+16, b-16, cy+bh/2)

# processes that act on the carbonate system as a whole (short labels only, one style)
iy, ih, iw, gap = 590, 104, 262, 42
GREY, GREY_FILL = ARROW, '#ffffff'
def factor(x, y, w, lines):
    box(x, y, w, ih, stroke=GREY, fill=GREY_FILL)
    for i, t in enumerate(lines):
        text(x+w/2, y+44+i*36, t, 27, weight='bold')
labels = [['Photosynthesis /', 'respiration'], ['River', 'input'], ['Non-carbonate', 'alkalinity'],
          ['Ca^2+ / Mg^2+', 'ion pairs'], ['CaCO_3(s)', 'precipitation']]
x0 = (W - (len(labels)*iw + (len(labels)-1)*gap))/2
for i, lab in enumerate(labels):
    factor(x0 + i*(iw+gap), iy, iw, lab)
# small arrow: ion pairs -> precipitation
xa = x0 + 4*(iw+gap)
line(xa-gap+6, iy+ih/2, xa-6, iy+ih/2, GREY, width=3)
# one bracket over all factors and one large arrow up to the carbonate system
xl, xr, yb = x0, x0 + len(labels)*iw + (len(labels)-1)*gap, iy-22
out.append(f'<path d="M{xl},{yb+14} L{xl},{yb} L{xr},{yb} L{xr},{yb+14}" fill="none" stroke="{GREY}" stroke-width="3"/>')
yt = cy+bh+20
out.append(f'<path d="M{xs[0]},{yt-12} L{xs[0]},{yt} L{xs[2]+bw},{yt} L{xs[2]+bw},{yt-12}" fill="none" stroke="{GREY}" stroke-width="3"/>')
cx, top, sw, hw = W/2, yt+6, 34, 70
pts = [(cx-sw, yb), (cx-sw, top+58), (cx-hw, top+58), (cx, top), (cx+hw, top+58), (cx+sw, top+58), (cx+sw, yb)]
out.append('<polygon points="' + ' '.join(f'{a:.0f},{b:.0f}' for a, b in pts) + f'" fill="{GREY}"/>')

# pH direction along the chain
ay = 845
out.append(f'<line x1="{xs[0]}" y1="{ay}" x2="{xs[2]+bw}" y2="{ay}" stroke="{MUTED}" stroke-width="3" marker-end="url(#h{ARROW[1:]})"/>')
text(xs[0], ay-14, 'lower pH', 26, 'start', fill=MUTED)
text(xs[2]+bw-24, ay-14, 'higher pH', 26, 'end', fill=MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
       f'<title>Carbonate system in lake water</title><defs>{defs}</defs>' + ''.join(out) + '</svg>')
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carbonate_system_simple.svg')
open(p, 'w', encoding='utf-8').write(svg)
print('wrote', p)
