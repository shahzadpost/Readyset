"""Draw an SVG for every question with a 'Diagram needed' note.
Each drawing is built from the numbers in the question's own text, so the picture always matches.
Usage: python3 -I diagrams.py numeracy.json   (adds q['svg'] in place)"""
import json, re, sys, math, random

INK = '#1f3433'; TEAL = '#0b7472'; TL = '#cfeae7'; YL = '#f6c445'; YLL = '#fdf1c8'; GRID = '#9fb6b4'
FONT = "font-family=\"Lexend,Arial,sans-serif\""

def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" role="img" '
            f'aria-label="{esc(label)}" style="max-width:100%;height:auto">{body}</svg>')

def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def text(x, y, s, size=16, anchor='middle', weight=400, fill=INK):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}" {FONT}>{esc(s)}</text>'

def line(x1, y1, x2, y2, c=INK, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d} stroke-linecap="round"/>'

def poly(pts, fill='none', c=INK, w=2):
    p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'

def rect(x, y, w, h, fill='none', c=INK, sw=2, rx=0):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>'

def num(pat, t, n=1, f=int):
    m = re.search(pat, t)
    if not m: raise ValueError(f'no match {pat!r} in {t!r}')
    return [f(m.group(i)) for i in range(1, n + 1)] if n > 1 else f(m.group(1))

# ---------- grids and maps ----------
def map_grid(q):
    t = q['t']
    place, cell = num(r'The ([\w ]+?) (?:is|are) at ([A-E][1-5])', t, 2, str)
    S, ox, oy = 56, 40, 12
    b = []
    for i in range(5):
        for j in range(5):
            b.append(rect(ox + i * S, oy + j * S, S, S, '#fff', GRID, 1.5))
    for i, L in enumerate('ABCDE'):
        b.append(text(ox + i * S + S / 2, oy + 5 * S + 24, L, 17, weight=700))
    for j in range(5):
        b.append(text(ox - 16, oy + (4 - j) * S + S / 2 + 6, str(j + 1), 17, weight=700))
    c, r = 'ABCDE'.index(cell[0]), int(cell[1]) - 1
    cx, cy = ox + c * S + S / 2, oy + (4 - r) * S + S / 2
    b.append(f'<circle cx="{cx}" cy="{cy}" r="17" fill="{YL}" stroke="{INK}" stroke-width="2"/>')
    b.append(text(cx, cy + 5, place[:1].upper(), 15, weight=700))
    b.append(text(ox + 5 * S + 14, oy + 22, f'{place[:1].upper()} = {place}', 15, 'start'))
    return svg(ox + 5 * S + 150, oy + 5 * S + 36, ''.join(b), f'5 by 5 map grid, {place} marked at {cell}')

def square_grid(cols, rows, shade=None, label='', cut=None, rug=False):
    S = 34 if max(cols, rows) <= 6 else 28
    ox = oy = 10
    b = []
    gc, gr = cols + 2, rows + 2
    off = 1
    for i in range(gc):
        for j in range(gr):
            b.append(rect(ox + i * S, oy + j * S, S, S, '#fff', GRID, 1))
    if rug:
        x0, y0 = ox + S, oy + S
        b.append(rect(x0, y0, cols * S, rows * S, 'rgba(246,196,69,.75)', INK, 3, 4))
        # tile lines show through faintly so the tiles can be counted
        for i in range(1, cols):
            b.append(line(x0 + i * S, y0, x0 + i * S, y0 + rows * S, INK, 1, '3 3'))
        for j in range(1, rows):
            b.append(line(x0, y0 + j * S, x0 + cols * S, y0 + j * S, INK, 1, '3 3'))
    elif cut:
        cw, ch = cut
        x0, y0 = ox + off * S, oy + off * S
        pts = [(x0, y0), (x0 + (cols - cw) * S, y0), (x0 + (cols - cw) * S, y0 + ch * S), (x0 + cols * S, y0 + ch * S),
               (x0 + cols * S, y0 + rows * S), (x0, y0 + rows * S)]
        b.append(poly(pts, 'rgba(11,116,114,.28)', TEAL, 3))
    else:
        b.append(rect(ox + off * S, oy + off * S, cols * S, rows * S, 'rgba(11,116,114,.28)', TEAL, 3))
    return svg(ox * 2 + gc * S, oy * 2 + gr * S, ''.join(b), label)

def rect_grid(q):
    a, w = num(r'(\d+) squares long and (\d+) squares wide', q['t'], 2)
    return square_grid(a, w, label=f'{a} by {w} rectangle on a square grid')

def rug(q):
    r, c = num(r'covers (\d+) rows of (\d+) floor tiles', q['t'], 2)
    return square_grid(c, r, rug=True, label=f'Rug covering {r} rows of {c} tiles')

def l_grid(q):
    w, h, cw, ch = num(r'a (\d+) by (\d+) rectangle has a (\d+) by (\d+) corner cut out', q['t'], 4)
    return square_grid(w, h, cut=(cw, ch), label=f'L shape on grid paper: {w} by {h} with a {cw} by {ch} corner cut out')

# ---------- measurement ----------
def ruler(q):
    obj, a, b2 = num(r'An? ([\w ]+?) lies along a ruler\. One end is at the (\d+) cm mark and the other end is at the (\d+) cm mark', q['t'], 3, str)
    a, b2 = int(a), int(b2)
    U, ox = 34, 24
    b = []
    # object
    x1, x2 = ox + a * U, ox + b2 * U
    b.append(f'<rect x="{x1}" y="14" width="{x2-x1}" height="34" rx="10" fill="{YL}" stroke="{INK}" stroke-width="2"/>')
    b.append(text((x1 + x2) / 2, 37, obj, 15, weight=700))
    b.append(line(x1, 48, x1, 66, INK, 1.5, '3 3') + line(x2, 48, x2, 66, INK, 1.5, '3 3'))
    b.append(rect(ox - 14, 66, 15 * U + 28, 62, '#fff7dd', INK, 2, 6))
    for i in range(0, 151):
        x = ox + i * U / 10
        h = 22 if i % 10 == 0 else 15 if i % 5 == 0 else 9
        b.append(line(x, 66, x, 66 + h, INK, 1.4 if i % 10 == 0 else 1))
        if i % 10 == 0:
            b.append(text(x, 110, str(i // 10), 14))
    b.append(text(ox + 15 * U + 2, 123, 'cm', 12, 'end'))
    return svg(ox * 2 + 15 * U, 136, ''.join(b), f'{obj} on a ruler from {a} cm to {b2} cm')

def scale(q):
    top, unit, sp, k = num(r'from 0 to (\d+) (\w+), with (\d+) equal spaces.*?on the (\d+)\w\w mark', q['t'], 4, str)
    top, sp, k = int(top), int(sp), int(k)
    W, ox, y = 440, 40, 70
    b = [line(ox, y, ox + W, y, INK, 3)]
    for i in range(sp + 1):
        x = ox + i * W / sp
        b.append(line(x, y - 16, x, y + 16, INK, 2))
    b.append(text(ox, y + 40, f'0 {unit}', 16, weight=700))
    b.append(text(ox + W, y + 40, f'{top} {unit}', 16, weight=700))
    x = ox + k * W / sp
    b.append(poly([(x, y - 18), (x - 11, y - 44), (x + 11, y - 44)], '#e0533d', INK, 2))
    return svg(W + ox * 2, 124, ''.join(b), f'Scale from 0 to {top} {unit} with {sp} equal spaces, pointer on a mark')

def number_line(q):
    a, b2, sp, k = num(r'from (\d+) to (\d+) is split into (\d+) equal spaces\. An arrow points to the (\d+)\w\w mark', q['t'], 4)
    W, ox, y = 460, 36, 64
    b = [line(ox - 14, y, ox + W + 14, y, INK, 3)]
    for i in range(sp + 1):
        x = ox + i * W / sp
        big = i in (0, sp)
        b.append(line(x, y - (16 if big else 11), x, y + (16 if big else 11), INK, 2.5 if big else 2))
    b.append(text(ox, y + 40, str(a), 18, weight=700))
    b.append(text(ox + W, y + 40, str(b2), 18, weight=700))
    x = ox + k * W / sp
    b.append(line(x, y - 52, x, y - 16, '#e0533d', 4))
    b.append(poly([(x, y - 14), (x - 9, y - 28), (x + 9, y - 28)], '#e0533d', '#e0533d', 2))
    return svg(W + ox * 2, 116, ''.join(b), f'Number line from {a} to {b2} split into {sp} equal spaces with an arrow')

def clock(q):
    d = q['dg']
    m = re.search(r"showing (quarter past|half past|quarter to)? ?(\d+)(?: o'clock)?", d)
    kind, hr = m.group(1), int(m.group(2))
    mins = {'quarter past': 15, 'half past': 30, 'quarter to': 45, None: 0}[kind]
    H = (hr - 1) % 12 if kind == 'quarter to' else hr % 12
    cx = cy = 110; R = 96
    b = [f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#fff" stroke="{INK}" stroke-width="4"/>']
    for i in range(60):
        a = math.radians(i * 6)
        r1 = R - (12 if i % 5 == 0 else 6)
        b.append(line(cx + r1 * math.sin(a), cy - r1 * math.cos(a), cx + (R - 3) * math.sin(a), cy - (R - 3) * math.cos(a), INK, 2.5 if i % 5 == 0 else 1))
    for n in range(1, 13):
        a = math.radians(n * 30)
        b.append(text(cx + (R - 28) * math.sin(a), cy - (R - 28) * math.cos(a) + 7, str(n), 20, weight=700))
    ha = math.radians((H + mins / 60) * 30); ma = math.radians(mins * 6)
    b.append(line(cx, cy, cx + 40 * math.sin(ha), cy - 40 * math.cos(ha), INK, 8))
    b.append(line(cx, cy, cx + 58 * math.sin(ma), cy - 58 * math.cos(ma), TEAL, 5))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{INK}"/>')
    return svg(220, 220, ''.join(b), 'Analog clock')

# ---------- area / perimeter ----------
def l_two_rects(q):
    a, b_, c, d = num(r'one is (\d+) m by (\d+) m, the other is (\d+) m by (\d+) m', q['t'], 4)
    S = 26 if max(a, b_ + c, d) <= 10 else 18
    ox, oy = 50, 20
    # big rect a (long, horizontal) x b_ (tall); small rect c x d sits on top-left, joined along its c side
    W1, H1 = a * S, b_ * S
    W2, H2 = c * S, d * S
    y1 = oy + H2
    bd = [rect(ox, y1, W1, H1, 'rgba(11,116,114,.22)', TEAL, 3), rect(ox, oy, W2, H2, YLL, INK, 3)]
    bd.append(text(ox + W1 / 2, y1 + H1 + 22, f'{a} m', 16, weight=700))
    bd.append(text(ox + W1 + 8, y1 + H1 / 2 + 6, f'{b_} m', 16, 'start', 700))
    bd.append(text(ox + W2 / 2, oy - 6, f'{c} m', 16, weight=700))
    bd.append(text(ox - 8, oy + H2 / 2 + 6, f'{d} m', 16, 'end', 700))
    return svg(ox + W1 + 60, y1 + H1 + 34, ''.join(bd), f'L-shape made of a {a} m by {b_} m rectangle and a {c} m by {d} m rectangle')

def l_garden(q):
    W, H, cw, ch = num(r'A (\d+) m by (\d+) m garden has a (\d+) m by (\d+) m corner removed', q['t'], 4)
    S = 18; ox, oy = 50, 24
    x0, y0 = ox, oy
    pts = [(x0, y0), (x0 + (W - cw) * S, y0), (x0 + (W - cw) * S, y0 + ch * S), (x0 + W * S, y0 + ch * S), (x0 + W * S, y0 + H * S), (x0, y0 + H * S)]
    b = [poly(pts, 'rgba(11,116,114,.22)', TEAL, 3)]
    b.append(f'<rect x="{x0+(W-cw)*S}" y="{y0}" width="{cw*S}" height="{ch*S}" fill="none" stroke="{GRID}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    b.append(text(x0 + W * S / 2, y0 + H * S + 24, f'{W} m', 16, weight=700))
    b.append(text(x0 - 8, y0 + H * S / 2 + 6, f'{H} m', 16, 'end', 700))
    b.append(text(x0 + (W - cw / 2) * S, y0 + ch * S / 2 + 6, f'{cw} m by {ch} m', 14, fill='#5a706e'))
    b.append(text(x0 + (W - cw / 2) * S, y0 - 8, 'removed', 13, fill='#5a706e'))
    return svg(ox + W * S + 30, oy + H * S + 36, ''.join(b), f'L-shaped garden, {W} m by {H} m with a {cw} m by {ch} m corner removed')

# ---------- 3D ----------
def cuboid_cubes(l, w, h):
    s = 36; dx, dy = s * .55, s * .38
    ox, oy = 14, 14 + w * dy
    b = []
    tops = '#e9f6f4'; fronts = '#9fd6d0'; sides = '#5eb5ad'
    # draw back to front: depth j from w-1..0, height k 0..h-1, x i 0..l-1
    for j in range(w - 1, -1, -1):
        for k in range(h):
            for i in range(l):
                x = ox + i * s + j * dx; y = oy + (h - 1 - k) * s - j * dy
                b.append(poly([(x, y), (x + s, y), (x + s, y + s), (x, y + s)], fronts, INK, 1.4))
                b.append(poly([(x, y), (x + dx, y - dy), (x + s + dx, y - dy), (x + s, y)], tops, INK, 1.4))
                b.append(poly([(x + s, y), (x + s + dx, y - dy), (x + s + dx, y + s - dy), (x + s, y + s)], sides, INK, 1.4))
    W = ox * 2 + l * s + w * dx; H = oy + h * s + 14
    return svg(W, H, ''.join(b), f'Solid block of cubes, {l} long, {w} wide and {h} high')

def cubes_q(q):
    l, w, h = num(r'(\d+) cubes long, (\d+) cubes wide and (\d+) cubes high', q['t'], 3)
    return cuboid_cubes(l, w, h)

def hull(pts):
    P = sorted(set(pts))
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def solid(kind, n=4, label=''):
    """Oblique drawings of prisms and pyramids with hidden edges dashed."""
    cx, cy = 150, 170
    if kind == 'box':
        a, b_, d = 170, 110, 70  # width, height, depth
        dx, dy = d * .7, -d * .5
        x0, y0 = 40, 60 - dy
        F = [(x0, y0), (x0 + a, y0), (x0 + a, y0 + b_), (x0, y0 + b_)]
        Bk = [(x + dx, y + dy) for x, y in F]
        out = [poly([F[0], F[1], Bk[1], Bk[0]], '#e9f6f4'), poly([F[1], Bk[1], Bk[2], F[2]], '#7cc4bd'), poly(F, '#b9e2dd')]
        out += [line(*Bk[3], *Bk[0], INK, 1.6, '6 5'), line(*Bk[3], *Bk[2], INK, 1.6, '6 5'), line(*Bk[3], *F[3], INK, 1.6, '6 5')]
        return svg(300, 260, ''.join(out), label)
    if kind == 'prism':
        dx, dy = (80, -50) if n == 3 else (95, -30)
        if n == 3:
            base = [(30, 230), (180, 230), (105, 100)]
        else:
            base = [(105 + 75 * math.cos(math.radians(-90 + 360 * i / n)), 160 + 75 * math.sin(math.radians(-90 + 360 * i / n))) for i in range(n)]
        back = [(x + dx, y + dy) for x, y in base]
        hv = hull(base + back)
        hset = set(range(len(hv)))
        allp = base + back
        onhull = {k for k, pt in enumerate(allp) if pt in hv}
        hedges = {frozenset((hv[k], hv[(k + 1) % len(hv)])) for k in range(len(hv))}
        out = [poly(hv, '#8fcfc8'), poly(base, '#c4e7e3')]
        for i in range(n):
            j = (i + 1) % n
            vis = frozenset((back[i], back[j])) in hedges
            out.append(line(*back[i], *back[j], INK, 2 if vis else 1.6, None if vis else '6 5'))
            visl = (n + i) in onhull
            out.append(line(*base[i], *back[i], INK, 2 if visl else 1.6, None if visl else '6 5'))
        out.append(poly(base, 'none'))
        xs = [p[0] for p in allp]; ys = [p[1] for p in allp]
        return svg(int(max(xs)) + 30, int(max(ys)) + 30, ''.join(out), label)
    if kind == 'pyramid':
        r = 105
        base = [(cx + r * math.cos(math.radians(-100 + 360 * i / n)), 215 + r * .38 * math.sin(math.radians(-100 + 360 * i / n))) for i in range(n)]
        apex = (cx + 6, 30)
        out = []
        front = [i for i in range(n) if (base[i][1] + base[(i + 1) % n][1]) / 2 > 215 - 1]
        for i in front:
            j = (i + 1) % n
            out.append(poly([base[i], base[j], apex], '#a9dcd6' if i % 2 else '#c4e7e3'))
        for i in range(n):
            j = (i + 1) % n
            if i not in front:
                out.append(line(*base[i], *base[j], INK, 1.6, '6 5'))
        fv = set(front) | {(i + 1) % n for i in front}
        for i in range(n):
            if i not in fv:
                out.append(line(*base[i], *apex, INK, 1.6, '6 5'))
        return svg(300, 270, ''.join(out), label)

def solid_q(q):
    d = q['dg'].lower()
    if 'cube' in d and 'cubes' not in d:
        return solid_cube(d)
    if 'rectangular prism' in d: return solid('box', label='Rectangular prism (cereal box)')
    if 'triangular prism' in d: return solid('prism', 3, 'Triangular prism')
    if 'pentagonal prism' in d: return solid('prism', 5, 'Pentagonal prism')
    if 'square pyramid' in d: return solid('pyramid', 4, 'Square pyramid')
    if 'triangular pyramid' in d: return solid('pyramid', 3, 'Triangular pyramid')
    if 'hexagonal pyramid' in d: return solid('pyramid', 6, 'Hexagonal pyramid')
    raise ValueError(d)

def solid_cube(d):
    a = 140; dx, dy = 62, -46
    x0, y0 = 30, 30 - dy
    F = [(x0, y0), (x0 + a, y0), (x0 + a, y0 + a), (x0, y0 + a)]
    Bk = [(x + dx, y + dy) for x, y in F]
    out = [poly([F[0], F[1], Bk[1], Bk[0]], '#e9f6f4'), poly([F[1], Bk[1], Bk[2], F[2]], '#7cc4bd'), poly(F, '#fff' if 'dice' in d else '#b9e2dd')]
    if 'dice' in d:
        for px, py in [(.25, .25), (.75, .75), (.5, .5), (.25, .75), (.75, .25)]:
            out.append(f'<circle cx="{x0+a*px}" cy="{y0+a*py}" r="10" fill="{INK}"/>')
    out += [line(*Bk[3], *Bk[0], INK, 1.6, '6 5'), line(*Bk[3], *Bk[2], INK, 1.6, '6 5'), line(*Bk[3], *F[3], INK, 1.6, '6 5')]
    return svg(260, 250, ''.join(out), 'Dice shaped like a cube' if 'dice' in d else 'Cube')

# ---------- nets ----------
def tri(x, y, s, up=True):
    h = s * math.sqrt(3) / 2
    return [(x, y), (x + s, y), (x + s / 2, y - h if up else y + h)]

def net_q(q):
    d = q['dg'].lower(); s = 60; out = []
    F1, F2 = '#c4e7e3', YLL
    if 'cube' in d:
        cells = [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)]
        for c, r in cells: out.append(rect(20 + c * s, 20 + r * s, s, s, F1, INK, 2))
        return svg(40 + 4 * s, 40 + 3 * s, ''.join(out), 'Net of a cube: 6 squares')
    if 'triangular prism' in d:
        x0, y0 = 20, 20 + s * .87
        for i in range(3): out.append(rect(x0 + i * s, y0, s, s * 1.6, F1, INK, 2))
        out.append(poly(tri(x0 + s, y0, s, True), F2))
        out.append(poly(tri(x0 + s, y0 + s * 1.6, s, False), F2))
        return svg(40 + 3 * s, int(y0 + s * 1.6 + s * .87 + 20), ''.join(out), 'Net: 2 triangles and 3 rectangles')
    if 'triangular pyramid' in d:
        S2 = 2 * s; x0, y0 = 20, 20 + S2 * .87
        big = tri(x0, y0, S2, True)
        out.append(poly(big, F1))
        m = [((big[0][0] + big[1][0]) / 2, y0), ((big[1][0] + big[2][0]) / 2, (big[1][1] + big[2][1]) / 2), ((big[0][0] + big[2][0]) / 2, (big[0][1] + big[2][1]) / 2)]
        out.append(poly(m, F2))
        return svg(int(40 + S2), int(y0 + 20), ''.join(out), 'Net: 4 triangles')
    if 'hexagonal prism' in d:
        w = 42; hgt = 90; x0, y0 = 20, 20 + w * .9
        for i in range(6): out.append(rect(x0 + i * w, y0, w, hgt, F1, INK, 2))
        def hexa(cx, cy, r):
            return [(cx + r * math.cos(math.radians(60 * k)), cy + r * math.sin(math.radians(60 * k))) for k in range(6)]
        r = w
        out.append(poly(hexa(x0 + w * 1.5, y0 - r * .866, r), F2))
        out.append(poly(hexa(x0 + w * 1.5, y0 + hgt + r * .866, r), F2))
        return svg(int(40 + 6 * w), int(y0 + hgt + 2 * r * .866 + 20), ''.join(out), 'Net: 2 hexagons and 6 rectangles')
    raise ValueError(d)

# ---------- 2D shapes ----------
def shape_q(q):
    d = q['dg'].lower(); c = (130, 120); out = []
    def reg(n, r, rot=-90):
        return [(c[0] + r * math.cos(math.radians(rot + 360 * k / n)), c[1] + r * math.sin(math.radians(rot + 360 * k / n))) for k in range(n)]
    if 'square' in d and 'not' not in d: P = [(55, 45), (205, 45), (205, 195), (55, 195)]
    elif 'rectangle' in d: P = [(20, 60), (240, 60), (240, 180), (20, 180)]
    elif 'equilateral' in d: P = reg(3, 105, -90); P = [(x, y + 18) for x, y in P]
    elif 'isosceles' in d: P = [(130, 20), (200, 210), (60, 210)]
    elif 'rhombus' in d: P = [(130, 15), (215, 120), (130, 225), (45, 120)]
    elif 'pentagon' in d: P = reg(5, 105)
    elif 'hexagon' in d: P = reg(6, 105, 0)
    else: raise ValueError(d)
    out.append(poly(P, '#c4e7e3', INK, 3))
    return svg(260, 240, ''.join(out), q['dg'])

# ---------- data ----------
PAW = ('<g transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="5" rx="7" ry="6" fill="{f}"/>'
       '<circle cx="-7" cy="-4" r="3" fill="{f}"/><circle cx="-2.5" cy="-8" r="3" fill="{f}"/>'
       '<circle cx="2.5" cy="-8" r="3" fill="{f}"/><circle cx="7" cy="-4" r="3" fill="{f}"/></g>')
STAR = lambda x, y, r, f: poly([(x + (r if k % 2 == 0 else r * .45) * math.cos(math.radians(-90 + 36 * k)), y + (r if k % 2 == 0 else r * .45) * math.sin(math.radians(-90 + 36 * k))) for k in range(10)], f, INK, 1.5)
APPLE = lambda x, y, r, f: f'<circle cx="{x}" cy="{y+2}" r="{r}" fill="{f}" stroke="{INK}" stroke-width="1.5"/><line x1="{x}" y1="{y-r+2}" x2="{x+3}" y2="{y-r-6}" stroke="{INK}" stroke-width="2"/>'

def pic_graph(rows, icon, key_value, key_name, title):
    rh, iw, lx = 46, 40, 110
    maxn = max(math.ceil(n) for _, n in rows)
    W = lx + max(maxn, 6) * iw + 30
    b = [text(W / 2, 24, title, 17, weight=700)]
    y = 46
    def draw(x, yy, half=False):
        if icon == 'paw': g = PAW.format(x=x, y=yy, s=1.25, f=TEAL)
        elif icon == 'star': g = STAR(x, yy, 15, YL)
        else: g = APPLE(x, yy, 13, '#e0533d')
        if half:
            cid = f'h{x:.0f}{yy:.0f}'
            return f'<clipPath id="{cid}"><rect x="{x-20}" y="{yy-22}" width="20" height="44"/></clipPath><g clip-path="url(#{cid})">{g}</g>'
        return g
    for name, n in rows:
        b.append(line(10, y, W - 10, y, GRID, 1))
        b.append(text(lx - 14, y + rh / 2 + 6, name, 16, 'end', 700))
        whole = int(n)
        for i in range(whole): b.append(draw(lx + i * iw + iw / 2, y + rh / 2))
        if n - whole > 0: b.append(draw(lx + whole * iw + iw / 2, y + rh / 2, True))
        y += rh
    b.append(line(10, y, W - 10, y, GRID, 1))
    b.append(rect(10, y + 12, W - 20, 44, YLL, INK, 1.5, 10))
    b.append(draw(40, y + 34))
    b.append(text(64, y + 40, f'= {key_value} {key_name}', 16, 'start', 700))
    return svg(W, y + 66, ''.join(b), f'{title}; key: each picture = {key_value} {key_name}')

def pic_q(q):
    t = q['t']
    if 'paw picture' in t:
        k = num(r'each paw picture = (\d+) pets', t)
        rows = [(m.group(1).capitalize(), int(m.group(2))) for m in re.finditer(r'(\w+): (\d+) paw pictures?', t)]
        return pic_graph(rows, 'paw', k, 'pets', 'Pets in our class')
    if 'star' in t:
        k = num(r'each star = (\d+) books', t)
        n = num(r'shows (\d+) whole stars and a half star', t) + .5
        return pic_graph([('Mia', n)], 'star', k, 'books', 'Books read')
    if 'apple' in t:
        k = num(r'each apple = (\d+)', t)
        rows = []
        for m in re.finditer(r'(Monday|Tuesday|Wednesday|Thursday|Friday) shows (\d+)( and a half)? apples', t):
            rows.append((m.group(1), int(m.group(2)) + (.5 if m.group(3) else 0)))
        return pic_graph(rows, 'apple', k, 'apples picked', 'Apples picked')
    raise ValueError(t)

def column_q(q):
    t = q['t']
    k = num(r'each gridline is worth (\d+)', t)
    m = re.search(r"The ([\w ]+?)' column reaches the (\d+)\w\w gridline", t) or re.search(r"A column reaches the (\d+)\w\w gridline", t)
    team, n = (m.group(1), int(m.group(2))) if m.lastindex == 2 else ('', int(m.group(1)))
    G = max(n + 2, 8); gh = 26; ox, oy = 60, 30
    b = []
    for i in range(G + 1):
        y = oy + (G - i) * gh
        b.append(line(ox, y, ox + 220, y, GRID if i else INK, 1 if i else 2.5))
    b.append(line(ox, oy - 6, ox, oy + G * gh, INK, 2.5))
    b.append(rect(ox + 70, oy + (G - n) * gh, 80, n * gh, TEAL, INK, 2))
    b.append(text(ox + 110, oy + G * gh + 24, team or 'Column', 16, weight=700))
    b.append(text(ox - 8, oy + G * gh + 5, '0', 15, 'end'))
    b.append(rect(ox + 236, oy, 150, 52, YLL, INK, 1.5, 10))
    b.append(text(ox + 311, oy + 22, 'Each gridline', 14))
    b.append(text(ox + 311, oy + 42, f'= {k}' + (' runs' if 'runs' in t else ''), 15, weight=700))
    title = 'Cricket runs' if 'cricket' in t else ''
    if title: b.append(text(ox + 110, 18, title, 16, weight=700))
    return svg(ox + 400, oy + G * gh + 36, ''.join(b), f'Column graph, each gridline worth {k}')

def distance_q(q):
    pairs = re.findall(r'(\w+)–(\w+) (\d+) km', q['t'])
    towns = []
    for a, b2, _ in pairs:
        for x in (a, b2):
            if x not in towns: towns.append(x)
    dist = {frozenset((a, b2)): v for a, b2, v in pairs}
    cw, ch, lw = 84, 40, 90
    n = len(towns)
    b = [text(10, 22, 'Distances in kilometres', 15, 'start', 700)]
    oy = 34
    # staircase table: row i lists distances from towns[i] to towns[0..i-1]
    for i in range(n):
        y = oy + i * ch
        b.append(rect(10, y, lw, ch, TL, INK, 1.5))
        b.append(text(10 + lw / 2, y + 26, towns[i], 15, weight=700))
        for j in range(i):
            b.append(rect(10 + lw + j * cw, y, cw, ch, '#fff', INK, 1.5))
            b.append(text(10 + lw + j * cw + cw / 2, y + 26, dist[frozenset((towns[i], towns[j]))], 16))
    for j in range(n - 1):
        b.append(text(10 + lw + j * cw + cw / 2, oy + n * ch + 22, towns[j], 15, weight=700))
    return svg(20 + lw + (n - 1) * cw, oy + n * ch + 34, ''.join(b), 'Distance table between ' + ', '.join(towns))

def linegraph_q(q):
    pts = re.findall(r'(\d+ [ap]m): (\d+)°C', q['t'])
    vals = [int(v) for _, v in pts]
    lo, hi = 0, max(30, math.ceil(max(vals) / 5) * 5)
    ox, oy, W, H = 56, 30, 400, 220
    X = lambda i: ox + 30 + i * (W - 60) / (len(pts) - 1)
    Y = lambda v: oy + H - (v - lo) * H / (hi - lo)
    b = [text(ox + W / 2, 18, 'Temperature', 16, weight=700)]
    for v in range(lo, hi + 1, 5):
        b.append(line(ox, Y(v), ox + W, Y(v), GRID if v else INK, 1 if v else 2.5))
        b.append(text(ox - 8, Y(v) + 5, f'{v}°C', 13, 'end'))
    b.append(line(ox, oy, ox, oy + H, INK, 2.5))
    b.append(f'<polyline fill="none" stroke="{TEAL}" stroke-width="4" stroke-linejoin="round" points="' + ' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(vals)) + '"/>')
    for i, (tm, v) in enumerate(pts):
        b.append(f'<circle cx="{X(i):.1f}" cy="{Y(int(v)):.1f}" r="6" fill="{YL}" stroke="{INK}" stroke-width="2"/>')
        b.append(text(X(i), oy + H + 24, tm, 14))
    return svg(ox + W + 16, oy + H + 36, ''.join(b), 'Line graph of temperature from ' + pts[0][0] + ' to ' + pts[-1][0])

COL = {'red': '#e0533d', 'blue': '#3b7dd8', 'green': '#3fa45b', 'yellow': '#f6c445', 'purple': '#8e5bd1', 'orange': '#f08c2e'}
def spinner_q(q):
    parts = re.findall(r'(\d+) (red|blue|green|yellow|purple|orange)', q['t'])
    secs = []
    for n, c in parts: secs += [c] * int(n)
    random.Random(q['id']).shuffle(secs)
    cx = cy = 130; R = 115; n = len(secs)
    b = []
    for i, c in enumerate(secs):
        a1, a2 = math.radians(-90 + 360 * i / n), math.radians(-90 + 360 * (i + 1) / n)
        b.append(f'<path d="M{cx},{cy} L{cx+R*math.cos(a1):.1f},{cy+R*math.sin(a1):.1f} A{R},{R} 0 0 1 {cx+R*math.cos(a2):.1f},{cy+R*math.sin(a2):.1f} Z" fill="{COL[c]}" stroke="#fff" stroke-width="2"/>')
        am = (a1 + a2) / 2
        b.append(text(cx + R * .72 * math.cos(am), cy + R * .72 * math.sin(am) + 5, c[0].upper(), 13, weight=700, fill='#fff' if c != 'yellow' else INK))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="3"/>')
    b.append(poly([(cx - 7, cy), (cx + 7, cy), (cx + 2, cy - 78), (cx - 2, cy - 78)], INK, INK, 1))
    b.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>')
    return svg(260, 260, ''.join(b), 'Spinner with ' + ', '.join(f'{n} {c}' for n, c in parts) + ' sections')

def route(q):
    d = q['dg']
    if 'map grid' in d: return map_grid(q)
    if 'rectangle on a square grid' in d: return rect_grid(q)
    if 'rug on tiles' in d: return rug(q)
    if d == 'L shape on grid paper': return l_grid(q)
    if d.startswith('Ruler'): return ruler(q)
    if d.startswith('Scale'): return scale(q)
    if d.startswith('Number line'): return number_line(q)
    if d.startswith('Analog clock'): return clock(q)
    if d.startswith('L-shape made'): return l_two_rects(q)
    if d.startswith('L-shaped garden'): return l_garden(q)
    if d in ('Stack of cubes', 'Block of cubes'): return cubes_q(q)
    if d.startswith('Picture of'): return solid_q(q)
    if d.startswith('Net of'): return net_q(q)
    if d.startswith('A '): return shape_q(q)
    if d.startswith('Picture graph'): return pic_q(q)
    if d.startswith('Column graph'): return column_q(q)
    if d == 'Distance table': return distance_q(q)
    if d.startswith('Line graph'): return linegraph_q(q)
    if d.startswith('Spinner'): return spinner_q(q)
    raise ValueError('no drawer for ' + d)

if __name__ == '__main__':
    p = sys.argv[1]
    data = json.load(open(p))
    ok = fail = 0
    for q in data['questions']:
        if not q['dg']: continue
        if q['y'] in (7, 9): continue  # Years 7 and 9 draw their own pictures in gen79.py
        try:
            q['svg'] = route(q); ok += 1
        except Exception as e:
            fail += 1; print('FAIL', q['id'], q['dg'], e)
    json.dump(data, open(p, 'w'), separators=(',', ':'), ensure_ascii=False)
    print('drawn', ok, 'failed', fail)
