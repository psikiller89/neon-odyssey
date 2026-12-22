"""Generate one invented-script font per Neon Odyssey language (fonts/*.ttf).

Every font maps a-z, A-Z (same glyphs) and 0-9 to its own glyphs, so typing plain
text in LibreOffice or Foundry with the font selected shows that language's script.
"""
import math, random, os, sys
import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

OUT = os.path.join(os.path.dirname(__file__), "..", "fonts")
ADV = 640
X0, X1, Y0, Y1 = 90, 550, 0, 700
XM, YM = (X0 + X1) / 2, (Y0 + Y1) / 2
CAP = {"round": pathops.LineCap.ROUND_CAP, "butt": pathops.LineCap.BUTT_CAP, "square": pathops.LineCap.SQUARE_CAP}
JOIN = {"round": pathops.LineJoin.ROUND_JOIN, "miter": pathops.LineJoin.MITER_JOIN, "bevel": pathops.LineJoin.BEVEL_JOIN}
K = 0.5523


class G:
    """Glyph under construction: a list of filled pathops paths plus a point transform."""
    def __init__(s, shear=0.0, w=60, cap="round", join="round"):
        s.parts, s.cut, s.shear, s.w, s.cap, s.join = [], [], shear, w, cap, join

    def T(s, x, y):
        return (x + s.shear * (y - YM), y)

    def line(s, pts, w=None, cap=None, join=None, closed=False):
        p = pathops.Path(); p.moveTo(*s.T(*pts[0]))
        for q in pts[1:]: p.lineTo(*s.T(*q))
        if closed: p.close()
        p.stroke(w or s.w, CAP[cap or s.cap], JOIN[join or s.join], 4)
        s.parts.append(p)

    def curve(s, pts, w=None, cap=None):
        p = pathops.Path(); p.moveTo(*s.T(*pts[0]))
        for i in range(1, len(pts) - 2, 3):
            p.cubicTo(*s.T(*pts[i]), *s.T(*pts[i + 1]), *s.T(*pts[i + 2]))
        p.stroke(w or s.w, CAP[cap or s.cap], JOIN["round"], 4)
        s.parts.append(p)

    def poly(s, pts, cut=False):
        p = pathops.Path(); p.moveTo(*s.T(*pts[0]))
        for q in pts[1:]: p.lineTo(*s.T(*q))
        p.close(); (s.cut if cut else s.parts).append(p)

    def ellipse(s, cx, cy, rx, ry=None, rot=0, cut=False, ring=None):
        ry = ry or rx
        c, sn = math.cos(rot), math.sin(rot)
        R = lambda x, y: s.T(cx + x * c - y * sn, cy + x * sn + y * c)
        p = pathops.Path(); p.moveTo(*R(rx, 0))
        for (a, b, d) in [((rx, K * ry), (K * rx, ry), (0, ry)), ((-K * rx, ry), (-rx, K * ry), (-rx, 0)),
                          ((-rx, -K * ry), (-K * rx, -ry), (0, -ry)), ((K * rx, -ry), (rx, -K * ry), (rx, 0))]:
            p.cubicTo(*R(*a), *R(*b), *R(*d))
        p.close()
        if ring:
            p.stroke(ring, CAP["round"], JOIN["round"], 4)
        (s.cut if cut else s.parts).append(p)

    def circle(s, cx, cy, r, **kw): s.ellipse(cx, cy, r, r, **kw)

    def arc(s, cx, cy, rx, ry, a0, a1, w=None, n=28, cap=None):
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
        s.line(pts, w, cap, "round")

    def taper(s, pts, w0, w1):
        """Brush stroke: polyline whose width goes from w0 to w1."""
        n = len(pts); L, R = [], []
        for i, (x, y) in enumerate(pts):
            a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
            w = (w0 + (w1 - w0) * i / (n - 1)) / 2
            L.append((x - dy / d * w, y + dx / d * w)); R.append((x + dy / d * w, y - dx / d * w))
        s.poly(L + R[::-1])
        s.circle(pts[0][0], pts[0][1], w0 / 2)

    def path(s):
        out = pathops.Path()
        for p in s.parts + s.cut: p.convertConicsToQuads()
        for p in s.parts: out = pathops.op(out, p, pathops.PathOp.UNION)
        for p in s.cut: out = pathops.op(out, p, pathops.PathOp.DIFFERENCE)
        out.simplify(clockwise=True)
        return out


def bez(p0, p3, rng, amt=150):
    """Cubic control points for a gently bent curve from p0 to p3."""
    j = lambda: rng.uniform(-amt, amt)
    return [p0, (p0[0] + (p3[0] - p0[0]) / 3 + j(), p0[1] + (p3[1] - p0[1]) / 3 + j()),
            (p0[0] + 2 * (p3[0] - p0[0]) / 3 + j(), p0[1] + 2 * (p3[1] - p0[1]) / 3 + j()), p3]


def lattice(nx, ny, x0=X0, x1=X1, y0=Y0, y1=Y1):
    return [[(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1)) for j in range(ny)] for i in range(nx)]


def lat_segments(nx, ny, diag=True):
    segs = []
    for i in range(nx):
        for j in range(ny):
            for di, dj in ([(1, 0), (0, 1), (1, 1), (1, -1)] if diag else [(1, 0), (0, 1)]):
                if 0 <= i + di < nx and 0 <= j + dj < ny: segs.append(((i, j), (i + di, j + dj)))
    return segs


# ---------------------------------------------------------------- styles
def s_common(rng, g):
    g.w = 64; L = lattice(3, 3); segs = lat_segments(3, 3)
    pick = rng.sample(segs, rng.randint(2, 4))
    for a, b in pick: g.line([L[a[0]][a[1]], L[b[0]][b[1]]])
    if rng.random() < .3: i, j = rng.randrange(3), rng.randrange(3); g.circle(*L[i][j], 48)
    return pick

def s_sign(rng, g):
    g.w = 30; cells = [(x, y) for x in (190, 450) for y in (110, 350, 590)]
    while True:
        on = [c for c in cells if rng.random() < .5]
        if on: break
    for c in on: g.circle(*c, 62)
    for c in cells:
        if c not in on: g.circle(*c, 30, ring=16)
    g.line([(X0 - 20, 760), (X1 + 20, 760)], 28, "butt")
    return sorted(on)

def s_slang(rng, g):
    g.shear, g.w, g.cap = .32, 42, "butt"; sig = []
    for _ in range(rng.randint(3, 4)):
        x, y = rng.uniform(X0, X1 - 100), rng.uniform(Y0, Y1 - 150)
        kind = rng.choice("/|-\\")
        d = {"/": (160, 300), "|": (0, 340), "-": (260, 0), "\\": (-160, 300)}[kind]
        g.line([(x, y), (x + d[0] * rng.uniform(.6, 1), y + d[1] * rng.uniform(.6, 1))]); sig.append(kind)
    g.line([(X0 - 30, 330), (X1 + 30, 370)], 26, "butt")
    return sig + [rng.random()]

def s_hadalic(rng, g):
    g.w = 52
    ph = rng.uniform(0, 6.28)
    g.line([(X0 - 40 + i * 25, 70 + 45 * math.sin(i * .55 + ph)) for i in range(23)], 40)
    for _ in range(rng.randint(1, 2)):
        x = rng.uniform(X0 + 40, X1 - 40); top = rng.uniform(450, 700); d = rng.choice([-1, 1])
        g.curve([(x, 110), (x + d * 120, 280), (x - d * 120, top - 120), (x, top)])
        g.arc(x + d * 60, top, 60, 60, math.pi if d > 0 else 0, (math.pi if d > 0 else 0) - d * 3.4, 40)
    if rng.random() < .6: g.circle(rng.uniform(X0, X1), rng.uniform(250, 600), 40)
    return [rng.random()]

def s_sideric(rng, g):
    g.w = 36; L = lattice(3, 3); segs = lat_segments(3, 3)
    pick = rng.sample(segs, rng.randint(2, 3)); ends = set()
    for a, b in pick: g.line([L[a[0]][a[1]], L[b[0]][b[1]]]); ends |= {a, b}
    for e in ends:
        x, y = L[e[0]][e[1]]
        if rng.random() < .5: g.circle(x, y, 52, ring=26)
        else: g.circle(x, y, 40)
    if rng.random() < .5:
        x, y = rng.choice([(XM, 800), (X0, 780), (X1, 780)]); r, q = 85, 22
        g.poly([(x + (r if k % 2 == 0 else q) * math.cos(k * math.pi / 4), y + (r if k % 2 == 0 else q) * math.sin(k * math.pi / 4)) for k in range(8)])
    return pick

def s_pixlish(rng, g):
    px = 92; bits = set()
    while len(bits) < 7:
        bits = set()
        for i in range(3):
            for j in range(7):
                if rng.random() < .42: bits |= {(i, j), (4 - i, j)}
        for j in range(7):
            if rng.random() < .25: bits.add((rng.randrange(5), j))
    for i, j in bits: g.poly([(X0 + i * px, j * px + 30), (X0 + (i + 1) * px, j * px + 30), (X0 + (i + 1) * px, (j + 1) * px + 30), (X0 + i * px, (j + 1) * px + 30)])
    return sorted(bits)

def s_dissonant(rng, g):
    g.w, g.cap, g.join = 52, "butt", "miter"
    for _ in range(rng.randint(1, 2)):
        n = rng.randint(3, 6); vert = rng.random() < .5
        if vert: pts = [(XM + rng.choice([-1, 1]) * rng.uniform(80, 220) * (-1) ** k, Y1 - k * (Y1 / (n - 1))) for k in range(n)]
        else: pts = [(X0 + k * ((X1 - X0) / (n - 1)), YM + rng.uniform(100, 300) * (-1) ** k) for k in range(n)]
        g.line(pts)
    for _ in range(rng.randint(0, 2)):
        x, y = rng.uniform(X0, X1), rng.choice([Y0 - 40, Y1 + 40]); d = 1 if y < YM else -1
        g.poly([(x - 45, y), (x + 45, y), (x + rng.uniform(-60, 60), y + d * 190)])
    return [rng.random()]

def s_ryliath(rng, g):
    g.w = 40; cy = rng.choice([200, 350, 500]); r = rng.uniform(130, 220)
    g.circle(XM, cy, r, ring=40)
    k = rng.randrange(3)
    if k == 0: g.circle(XM, cy, r * .3)
    elif k == 1:
        g.arc(XM, cy - r * .3, r * .7, r * .55, .35, math.pi - .35, 30); g.arc(XM, cy + r * .3, r * .7, r * .55, math.pi + .35, 2 * math.pi - .35, 30); g.circle(XM, cy, r * .18)
    else: g.circle(XM, cy, r * .55, ring=28)
    for _ in range(rng.randint(1, 3)):
        a = rng.uniform(0, 6.28); ln = rng.uniform(100, 230)
        p0 = (XM + r * math.cos(a), cy + r * math.sin(a)); p3 = (p0[0] + ln * math.cos(a), p0[1] + ln * math.sin(a))
        g.curve(bez(p0, p3, rng, 60), 34)
    return [rng.random()]

def s_lyric(rng, g):
    g.w = 34; g.line([(0, 120), (ADV, 120)], 22, "butt")
    notes = rng.randint(1, 2); xs = [XM] if notes == 1 else [X0 + 90, X1 - 90]
    heads = []
    for x in xs:
        y = rng.choice([120, 200, 280, 360]); filled = rng.random() < .65
        if filled: g.ellipse(x, y, 85, 60, rot=.4)
        else: g.ellipse(x, y, 85, 60, rot=.4, ring=30)
        up = rng.random() < .75; sx = x + 72 if up else x - 72; ey = y + 420 if up else y - 330
        g.line([(sx, y), (sx, ey)], 30, "butt"); heads.append((sx, ey, up))
    if notes == 2 and rng.random() < .6 and heads[0][2] == heads[1][2]:
        g.line([(heads[0][0], heads[0][1]), (heads[1][0], heads[1][1])], 60, "butt")
    else:
        for sx, ey, up in heads:
            if rng.random() < .6: g.curve([(sx, ey), (sx + 40, ey - 60 * (1 if up else -1)), (sx + 130, ey - 120 * (1 if up else -1)), (sx + 90, ey - 260 * (1 if up else -1))], 30)
    return [rng.random()]

def s_signal(rng, g):
    g.w, g.cap, g.join = 46, "butt", "miter"; L = lattice(4, 5)
    for _ in range(rng.randint(1, 2)):
        i, j = rng.randrange(4), rng.randrange(5); pts = [L[i][j]]
        for _ in range(rng.randint(2, 4)):
            di, dj = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)])
            if 0 <= i + di < 4 and 0 <= j + dj < 5: i, j = i + di, j + dj; pts.append(L[i][j])
        if len(pts) < 2: pts.append(L[(i + 1) % 4][j])
        g.line(pts)
        for e in (pts[0], pts[-1]):
            if rng.random() < .5: g.poly([(e[0] - 45, e[1] - 45), (e[0] + 45, e[1] - 45), (e[0] + 45, e[1] + 45), (e[0] - 45, e[1] + 45)])
            else: g.circle(*e, 48, ring=24)
    return [rng.random()]

def s_clysmic(rng, g):
    g.w, g.join = 48, "miter"; up = rng.random() < .5; cy = rng.choice([200, 350, 480])
    h = rng.uniform(260, 380); top, bot = (cy + h / 2, cy - h / 2) if up else (cy - h / 2, cy + h / 2)
    g.line([(XM, top), (XM - h * .6, bot), (XM + h * .6, bot)], closed=True)
    k = rng.randrange(5)
    if k == 0: g.line([(XM - h * .45, cy), (XM + h * .45, cy)])
    elif k == 1: g.circle(XM, cy - (h * .1 if up else -h * .1), 42)
    elif k == 2: g.line([(XM - 200 + i * 20, (bot - 110 if up else bot + 110) + 35 * math.sin(i * .7)) for i in range(21)], 36)
    elif k == 3: g.line([(XM, top), (XM, top + (150 if up else -150))])
    if rng.random() < .45: g.circle(XM, 760 if up else -60, 60, ring=30)
    return [rng.random()]

def s_promean(rng, g):
    g.w, g.cap, g.join = 78, "square", "miter"; L = lattice(3, 4, X0 + 20, X1 - 20, 40, 660)
    g.line([L[0][0], L[0][3]]); segs = [s for s in lat_segments(3, 4, False) if s[0][0] > 0 or s[1][0] > 0]
    pick = rng.sample(segs, rng.randint(2, 3))
    for a, b in pick: g.line([L[a[0]][a[1]], L[b[0]][b[1]]])
    c = rng.choice([(X1 - 20, 660), (X1 - 20, 40), (X0 + 20, 660)]); d = 90
    g.poly([(c[0] - d, c[1]), (c[0] + 80, c[1]), (c[0] + 80, c[1] - 80 if c[1] > YM else c[1] + 80)] if c[1] > YM else [(c[0] - d, c[1]), (c[0] + 80, c[1]), (c[0] + 80, c[1] + 80)], cut=True)
    return pick

def s_astronian(rng, g):
    rot = rng.uniform(-.8, .8); rx, ry = rng.uniform(190, 260), rng.uniform(70, 150); cy = rng.choice([250, 350, 450])
    g.ellipse(XM, cy, rx, ry, rot=rot, ring=26)
    for _ in range(rng.randint(1, 3)):
        a = rng.uniform(0, 6.28); x, y = rx * math.cos(a), ry * math.sin(a)
        g.circle(XM + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot), rng.uniform(32, 70))
    if rng.random() < .5: g.circle(XM, cy, rng.uniform(25, 55), ring=22)
    if rng.random() < .4: g.ellipse(XM, cy, rx * .55, ry * 1.6, rot=-rot, ring=20)
    return [rng.random()]

def wedge(g, x, y, ang, ln, hw):
    c, s = math.cos(ang), math.sin(ang)
    g.poly([(x - s * hw, y + c * hw), (x + c * hw * 1.4, y + s * hw * 1.4), (x + s * hw, y - c * hw), (x + c * ln, y + s * ln)][::1] and
           [(x - s * hw, y + c * hw), (x - c * hw * .5, y - s * hw * .5), (x + s * hw, y - c * hw), (x + c * ln, y + s * ln)])

def s_boru(rng, g):
    sig = []
    for _ in range(rng.randint(2, 4)):
        ang = rng.choice([0, -math.pi / 2, -math.pi / 4, math.pi / 4]); ln = rng.uniform(220, 400)
        x = rng.uniform(X0, X1 - (ln * math.cos(ang) if ang == 0 else 100)); y = rng.uniform(250, 680) if ang != math.pi / 4 else rng.uniform(40, 300)
        wedge(g, x, y, ang, ln, 70); g.line([(x, y), (x + math.cos(ang) * ln, y + math.sin(ang) * ln)], 26, "butt"); sig.append(ang)
    return sig + [rng.random()]

def s_magmari(rng, g):
    g.line([(X0 - 30, 640), (X1 + 30, 640)], 96, "round"); sig = []
    for _ in range(rng.randint(1, 3)):
        x = rng.uniform(X0 + 20, X1 - 20); bot = rng.uniform(80, 480)
        g.line([(x, 640), (x, bot + 60)], rng.uniform(40, 70)); g.ellipse(x, bot, 58, 75); sig.append(int(bot / 50))
    if rng.random() < .4: g.circle(rng.uniform(X0, X1), 790, 45)
    return sig + [rng.random()]

def spiral(g, cx, cy, r, turns, d, w, a0=0):
    n = int(40 * turns); g.line([(cx + r * (1 - i / n * .85) * math.cos(a0 + d * i / n * turns * 6.283), cy + r * (1 - i / n * .85) * math.sin(a0 + d * i / n * turns * 6.283)) for i in range(n + 1)], w)

def s_typhan(rng, g):
    sp = rng.randint(1, 2)
    for k in range(sp):
        cy = 350 if sp == 1 else (180 + 340 * k); r = rng.uniform(150, 220) if sp == 1 else rng.uniform(110, 150)
        spiral(g, XM + rng.uniform(-60, 60), cy, r, rng.uniform(1.2, 2), rng.choice([1, -1]), 38, rng.uniform(0, 6.28))
    if rng.random() < .55:
        x = rng.uniform(X0, X1); g.line([(x, 800), (x - 70, 620), (x + 30, 600), (x - 50, 430)], 36, "butt", "miter")
    return [rng.random()]

def s_selash(rng, g):
    sig = []
    for _ in range(rng.randint(2, 3)):
        k = rng.randrange(3); x, y = rng.uniform(X0 + 60, X1 - 60), rng.uniform(120, 520); sig.append(k)
        if k == 0:
            r = rng.uniform(80, 115); g.circle(x, y, r); g.poly([(x - r * .95, y + r * .3), (x, y + r * 2.6), (x + r * .95, y + r * .3)])
        elif k == 1:
            r = rng.uniform(110, 170); g.circle(x, y, r); a = rng.uniform(0, 6.28); g.circle(x + r * .45 * math.cos(a), y + r * .45 * math.sin(a), r * .9, cut=True)
        else: g.line([(X0 - 20 + i * 24, y + 50 * math.sin(i * .63)) for i in range(21)], 48)
    return sig + [rng.random()]

def s_zoic(rng, g):
    g.w = 40; p0 = (rng.uniform(X0, X1), 0); p3 = (rng.uniform(X0, X1), 700)
    c = bez(p0, p3, rng, 260); g.curve(c)
    for _ in range(rng.randint(1, 3)):
        t = rng.uniform(.2, .9); u = 1 - t
        x = u ** 3 * c[0][0] + 3 * u * u * t * c[1][0] + 3 * u * t * t * c[2][0] + t ** 3 * c[3][0]
        y = u ** 3 * c[0][1] + 3 * u * u * t * c[1][1] + 3 * u * t * t * c[2][1] + t ** 3 * c[3][1]
        d = rng.choice([-1, 1]); g.ellipse(x + d * 95, y + 55, 110, 42, rot=d * .55)
    if rng.random() < .4: g.circle(p3[0], p3[1], 55, ring=26)
    return [rng.random()]

def s_rosidian(rng, g):
    g.w = 40; g.line([(X0 - 40, 660), (X1 + 40, 660)], 36, "butt")
    p0 = (rng.uniform(X0, X1), 660); p3 = (rng.uniform(X0 + 60, X1 - 60), rng.uniform(60, 300))
    g.curve(bez(p0, p3, rng, 200))
    spiral(g, p3[0] + rng.choice([-1, 1]) * 70, p3[1], 70, 1.3, rng.choice([1, -1]), 32, rng.uniform(0, 6.28))
    if rng.random() < .55:
        x = rng.uniform(X0, X1); y = rng.uniform(320, 560); spiral(g, x, y, 60, 1.1, rng.choice([1, -1]), 30)
    if rng.random() < .3: g.circle(rng.uniform(X0, X1), 790, 34)
    return [rng.random()]

def s_morlith(rng, g):
    bx = rng.uniform(XM - 80, XM + 80); sig = []
    for _ in range(rng.randint(2, 4)):
        a = math.radians(rng.uniform(45, 135)); ln = rng.uniform(280, 680); w = rng.uniform(45, 85)
        x0 = bx + rng.uniform(-90, 90); tx, ty = x0 + ln * math.cos(a), 30 + ln * math.sin(a)
        nx, ny = -math.sin(a) * w, math.cos(a) * w; k = .75
        g.poly([(x0 + nx * .6, 30 + ny * .6), (x0 + (tx - x0) * k + nx, 30 + (ty - 30) * k + ny), (tx, ty),
                (x0 + (tx - x0) * k - nx, 30 + (ty - 30) * k - ny), (x0 - nx * .6, 30 - ny * .6)]); sig.append(round(a, 1))
    if rng.random() < .4: g.poly([(X0 - 10, 20), (X1 + 10, 20), (X1 - 40, -30), (X0 + 30, -30)])
    return sig + [rng.random()]

def rhomb(g, x, y, r, fill):
    pts = [(x, y + r * 1.3), (x + r, y), (x, y - r * 1.3), (x - r, y)]
    if fill: g.poly(pts)
    else: g.line(pts, 32, "butt", "miter", closed=True)

def s_chroma(rng, g):
    spots = [(XM, 520), (XM, 180), (X0 + 60, 350), (X1 - 60, 350), (XM, 350)]
    pick = rng.sample(range(5), rng.randint(2, 3)); fills = [rng.random() < .5 for _ in pick]
    for k, f in zip(pick, fills): rhomb(g, *spots[k], 120 if k != 4 else 75, f)
    if rng.random() < .4: g.line([spots[pick[0]], spots[pick[1]]], 24, "butt")
    return sorted(zip(pick, fills))

def s_phytoss(rng, g):
    g.w = 44; x = rng.uniform(XM - 80, XM + 80); top = rng.uniform(560, 720); split = rng.uniform(300, 480)
    g.line([(x, top), (x, split)]); g.circle(x, top, 55)
    def branch(px, py, depth):
        for d in rng.sample([-1, 1], rng.randint(1, 2)):
            nx, ny = px + d * rng.uniform(80, 160), py - rng.uniform(110, 190)
            g.curve([(px, py), (px, py - 50), (nx, ny + 60), (nx, max(ny, -30))], max(18, 44 - 12 * depth))
            if depth < 2 and rng.random() < .6: branch(nx, ny, depth + 1)
    branch(x, split, 0)
    if rng.random() < .4: g.line([(x - 90, top - 110), (x + 90, top - 110)], 30)
    return [rng.random()]

def s_shensi(rng, g):
    sig = []
    for _ in range(rng.randint(2, 4)):
        k = rng.randrange(4); sig.append(k); x, y = rng.uniform(X0 + 40, X1 - 40), rng.uniform(80, 640)
        if k == 0: g.taper([(X0 + rng.uniform(0, 80) + i * 30, y + 25 * math.sin(i / 3)) for i in range(int(rng.uniform(9, 15)))], 80, 25)
        elif k == 1: g.taper([(x + 15 * math.sin(i / 3), 680 - i * 50) for i in range(int(rng.uniform(8, 13)))], 85, 30)
        elif k == 2: g.taper([(x + i * 22, y - i * 24 - i * i * 1.5) for i in range(10)], 75, 15)
        else: g.taper([(x, y), (x + 30, y - 40), (x + 50, y - 90)], 90, 30)
    return sig + [rng.random()]

def s_sleemese(rng, g):
    x, y = rng.uniform(XM - 60, XM + 60), rng.uniform(260, 460)
    for _ in range(rng.randint(2, 4)):
        r = rng.uniform(100, 170); g.circle(x, y, r); a = rng.uniform(0, 6.28); x, y = x + r * .9 * math.cos(a), max(80, min(640, y + r * .9 * math.sin(a)))
    if rng.random() < .6: g.circle(x + rng.uniform(-40, 40), y + rng.uniform(-40, 40), rng.uniform(25, 45), cut=True)
    if rng.random() < .5: dx = rng.uniform(X0 + 40, X1 - 40); g.line([(dx, YM), (dx, rng.uniform(-40, 120))], 46); g.circle(dx, -40 if rng.random() < .5 else 0, 50)
    return [rng.random()]

def s_nimboo(rng, g):
    g.w = 38; y = rng.choice([200, 330, 460]); n = rng.randint(2, 4); bw = (X1 - X0 + 60) / n
    g.line([(X0 - 30, y), (X1 + 30, y)])
    rs = [rng.uniform(.7, 1.15) for _ in range(n)]
    for k in range(n): g.arc(X0 - 30 + bw * (k + .5), y, bw / 2, bw / 2 * rs[k] * 1.2, 0, math.pi, 38)
    for _ in range(rng.randint(0, 3)):
        x = rng.uniform(X0, X1); g.line([(x, y - 90), (x - 30, y - rng.uniform(170, 300))], 30)
    return [n] + rs

def s_khora(rng, g):
    g.w, g.cap, g.join = 108, "butt", "miter"; L = lattice(2, 3, X0 + 30, X1 - 30, 50, 650)
    segs = lat_segments(2, 3); pick = rng.sample(segs, rng.randint(2, 3))
    for a, b in pick: g.line([L[a[0]][a[1]], L[b[0]][b[1]]], cap="square")
    for _ in range(rng.randint(1, 2)):
        x, y = rng.choice([p for col in L for p in col]); g.poly([(x - 20, y - 70), (x + 20, y - 70), (x + 20, y + 70), (x - 20, y + 70)], cut=True)
    return pick

def s_ossik(rng, g):
    n = rng.randint(2, 4); vert = rng.random() < .6; sig = [n, vert]
    for k in range(n):
        if vert: x, y, rx, ry = XM, 80 + k * (560 / (n - 1)), rng.uniform(70, 120), rng.uniform(55, 80)
        else: x, y, rx, ry = X0 + 30 + k * ((X1 - X0 - 60) / (n - 1)), YM + rng.uniform(-80, 80), rng.uniform(55, 80), rng.uniform(80, 130)
        g.ellipse(x, y, rx, ry)
        if rng.random() < .55:
            d = rng.choice([-1, 1]); sx = x + d * rx * (1 if vert else .2); sig.append(k)
            g.line([(sx, y), (sx + d * 110, y + 70), (sx + d * 160, y - 30)], 26, "round", "miter")
    if vert: g.line([(XM, 80), (XM, 80 + 560)], 30)
    else: g.line([(X0 + 30, YM), (X1 - 30, YM)], 30)
    return sig + [rng.random()]


# key -> (internal family, display name, generator, Polyglot size %)
LANGS = {
    "common": ("NeonCommon", "Neon Common", s_common, 100),
    "sign": ("NeonSign", "Neon Sign", s_sign, 100),
    "smugglersslang": ("NeonSmugglersSlang", "Neon Smugglers Slang", s_slang, 110),
    "hadalic": ("NeonHadalic", "Neon Hadalic", s_hadalic, 110),
    "sideric": ("NeonSideric", "Neon Sideric", s_sideric, 105),
    "pixlish": ("NeonPixlish", "Neon Pixlish", s_pixlish, 100),
    "dissonant": ("NeonDissonant", "Neon Dissonant", s_dissonant, 105),
    "ryliath": ("NeonRyliath", "Neon Ryliath", s_ryliath, 110),
    "lyric": ("NeonLyric", "Neon Lyric", s_lyric, 110),
    "signal": ("NeonSIGNAL", "Neon SIGNAL", s_signal, 100),
    "clysmic": ("NeonClysmic", "Neon Clysmic", s_clysmic, 105),
    "promean": ("NeonPromean", "Neon Promean", s_promean, 100),
    "astronian": ("NeonAstronian", "Neon Astronian", s_astronian, 110),
    "boru": ("NeonBoru", "Neon Boru", s_boru, 105),
    "magmari": ("NeonMagmari", "Neon Magmari", s_magmari, 105),
    "typhan": ("NeonTyphan", "Neon Typhan", s_typhan, 110),
    "selash": ("NeonSelash", "Neon Selash", s_selash, 105),
    "zoic": ("NeonZoic", "Neon Zoic", s_zoic, 110),
    "rosidian": ("NeonRosidian", "Neon Rosidian", s_rosidian, 110),
    "morlith": ("NeonMorlith", "Neon Morlith", s_morlith, 105),
    "chroma": ("NeonChroma", "Neon Chroma", s_chroma, 105),
    "phytoss": ("NeonPhytoss", "Neon Phytoss", s_phytoss, 110),
    "shensi": ("NeonShensi", "Neon Shensi", s_shensi, 105),
    "sleemese": ("NeonSleemese", "Neon Sleemese", s_sleemese, 105),
    "nimboo": ("NeonNimboo", "Neon Nimboo", s_nimboo, 105),
    "khora": ("NeonKhora", "Neon Khora", s_khora, 100),
    "ossik": ("NeonOssik", "Neon Ossik", s_ossik, 105),
}

CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"
PUNCT = {"period": ".", "comma": ",", "colon": ":", "semicolon": ";", "exclam": "!", "question": "?", "hyphen": "-",
         "quotesingle": "'", "quotedbl": '"', "parenleft": "(", "parenright": ")", "quoteright": "\u2019",
         "quoteleft": "\u2018", "quotedblleft": "\u201c", "quotedblright": "\u201d", "endash": "\u2013", "emdash": "\u2014"}


def punct(name, w):
    g = G(w=w); d = lambda x, y: g.circle(x, y, w * .9)
    if name == "period": d(160, 50)
    elif name == "comma": d(160, 60); g.line([(170, 60), (120, -110)], w * .8)
    elif name == "colon": d(160, 50); d(160, 400)
    elif name == "semicolon": d(160, 400); d(160, 60); g.line([(170, 60), (120, -110)], w * .8)
    elif name == "exclam": d(160, 50); g.line([(160, 220), (160, 700)])
    elif name == "question": d(250, 50); g.arc(250, 520, 150, 150, math.pi, -1.4); g.line([(250, 370), (250, 220)])
    elif name in ("hyphen", "endash", "emdash"): g.line([(60, 320), ({"hyphen": 300, "endash": 460, "emdash": 900}[name], 320)])
    elif name in ("quotesingle", "quoteright", "quoteleft"): g.line([(130, 720), (110, 560)])
    elif name in ("quotedbl", "quotedblleft", "quotedblright"): g.line([(110, 720), (100, 560)]); g.line([(230, 720), (220, 560)])
    elif name == "parenleft": g.arc(330, 330, 200, 460, math.pi * .62, math.pi * 1.38)
    elif name == "parenright": g.arc(30, 330, 200, 460, -math.pi * .38, math.pi * .38)
    adv = {"emdash": 960, "endash": 520, "hyphen": 360, "question": 480, "parenleft": 360, "parenright": 360}.get(name, 320)
    return g.path(), adv


def to_glyph(path):
    pen = TTGlyphPen(None); path.draw(Cu2QuPen(pen, 1.0, reverse_direction=True)); return pen.glyph()


def build(key, bump=()):
    fam, disp, gen, _ = LANGS[key]
    rng = random.Random("neon-odyssey:" + key)
    glyphs, seen = {}, set()
    for ch in CHARS:
        if ch in bump: gen(rng, G())
        for _ in range(200):
            g = G(); sig = repr(gen(rng, g)); p = g.path()
            shape = repr([(v, [(round(x / 60), round(y / 60)) for x, y in pts]) for v, pts in p])
            if sig not in seen and shape not in seen: break
        seen.update((sig, shape)); glyphs[ch] = p
    order = [".notdef", "space"] + [f"g_{c}" for c in CHARS] + list(PUNCT)
    gl, met, cmap = {}, {}, {32: "space", 0xA0: "space"}
    nd = G(w=40); nd.line([(80, 0), (480, 0), (480, 700), (80, 700)], closed=True)
    gl[".notdef"] = to_glyph(nd.path()); met[".notdef"] = (560, 60)
    gl["space"] = TTGlyphPen(None).glyph(); met["space"] = (360, 0)
    for c in CHARS:
        p = glyphs[c]; gl[f"g_{c}"] = to_glyph(p)
        b = p.bounds; lsb = int(b[0]) if b else 0
        adv = max(ADV, int(b[2]) + 70) if b else ADV
        if b and b[0] < 30:  # keep every glyph clear of its left neighbour
            shift = 30 - b[0]; p2 = pathops.Path(p); p2.transform(1, 0, 0, 1, shift, 0); gl[f"g_{c}"] = to_glyph(p2); lsb = 30; adv += int(shift)
        met[f"g_{c}"] = (adv, lsb)
        cmap[ord(c)] = f"g_{c}"
        if c.isalpha(): cmap[ord(c.upper())] = f"g_{c}"
    for n, ch in PUNCT.items():
        p, adv = punct(n, 46); gl[n] = to_glyph(p); b = p.bounds; met[n] = (adv, int(b[0]) if b else 0); cmap[ord(ch)] = n
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(gl); fb.setupHorizontalMetrics(met)
    fb.setupHorizontalHeader(ascent=900, descent=-250)
    fb.setupNameTable({"familyName": disp, "styleName": "Regular", "uniqueFontIdentifier": f"NeonOdyssey:{fam}",
                       "fullName": disp, "psName": fam, "version": "Version 1.000",
                       "copyright": "Neon Odyssey invented scripts for the neon-odyssey Foundry module",
                       "licenseDescription": "Free to use for Neon Odyssey games and documents."})
    fb.setupOS2(sTypoAscender=900, sTypoDescender=-250, sTypoLineGap=100, usWinAscent=1000, usWinDescent=300,
                sxHeight=700, sCapHeight=700, achVendID="NEON", fsType=0)
    fb.setupPost(); fb.setupHead(unitsPerEm=1000)
    os.makedirs(OUT, exist_ok=True); fb.save(os.path.join(OUT, fam + ".ttf"))


def look_alikes(path, limit=.1):
    """Pairs of letters whose rendered glyphs differ in less than `limit` of their pixels."""
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    font, bm = ImageFont.truetype(path, 64), {}
    for c in CHARS:
        im = Image.new("L", (140, 110)); ImageDraw.Draw(im).text((10, 5), c, font=font, fill=255); bm[c] = np.array(im) > 128
    return [(a, b) for i, a in enumerate(CHARS) for b in CHARS[i + 1:]
            if (bm[a] | bm[b]).sum() and (bm[a] ^ bm[b]).sum() / (bm[a] | bm[b]).sum() < limit]


if __name__ == "__main__":
    for k in (sys.argv[1:] or LANGS):
        bump = set()
        for _ in range(20):
            build(k, bump); pairs = look_alikes(os.path.join(OUT, LANGS[k][0] + ".ttf"), .1 if k == "sign" else .2)
            if not pairs: break
            bump |= {b for a, b in pairs}
        print("built", LANGS[k][0], "look-alikes:", pairs or "none")
