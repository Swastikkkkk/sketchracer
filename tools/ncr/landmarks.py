# Delhi's landmarks, modelled from published dimensions on their real footprints. usage: python3 tools/ncr/landmarks.py [id...]
# Reads the Overture extracts in /home/claude/ncr, writes public/ncr/lm/<id>.bin (two levels of detail, gzip) and index.json
import sys, os, json, numpy as np, duckdb, shapely; from shapely import wkb; from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from lmkit import *
D = '/home/claude/ncr/'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/ncr/lm/'); T_ = Transformer.from_crs(4326, 32643, always_xy=True); OX, OY = T_.transform(77.229510, 28.612912); con = duckdb.connect(); con.execute('load spatial')
loc = lambda g: shapely.transform(g, lambda a: np.column_stack([T_.transform(a[:, 0], a[:, 1])[0] - OX, OY - T_.transform(a[:, 0], a[:, 1])[1]]))
def ids(t, *pre): r = {i[:8]: loc(wkb.loads(bytes(g))) for i, g in con.sql(f"select id, st_aswkb(geometry) from '{D}{t}.parquet' where " + ' or '.join(f"id like '{p}%'" for p in pre)).fetchall()}; return [r[p] for p in pre]
def near(t, x, z, r, where='true', cols='id, name, class'): # features whose centroid lies within r of a local point
    I = Transformer.from_crs(32643, 4326, always_xy=True); lo, la = I.transform(x + OX, OY - z); q = f"select {cols}, st_aswkb(geometry) from '{D}{t}.parquet' where st_xmin(geometry) between {lo - r / 95000} and {lo + r / 95000} and st_ymin(geometry) between {la - r / 105000} and {la + r / 105000} and {where}"; o = [(*a[:-1], loc(wkb.loads(bytes(a[-1])))) for a in con.sql(q).fetchall()]; return [a for a in o if np.hypot(a[-1].centroid.x - x, a[-1].centroid.y - z) < r]
dm = np.load(D + 'dem.npz'); DH, dx0, dz0 = dm['H'], float(dm['x0']), float(dm['z0'])
def dem(x, z): i, j = (z - dz0) / 64, (x - dx0) / 64; a, b = int(i), int(j); u, v = i - a, j - b; return float((DH[a, b] * (1 - v) + DH[a, b + 1] * v) * (1 - u) + (DH[a + 1, b] * (1 - v) + DH[a + 1, b + 1] * v) * u)
ring = lambda g: np.array((g if g.geom_type == 'Polygon' else max(g.geoms, key=lambda q: q.area)).exterior.coords)[:-1]
class Site: # local frame of a landmark; axis: compass-like angle of the model's +z in the world, atan2(dx, dz) in degrees
    def __init__(s, x, z, axis): s.x, s.z, s.r = x, z, axis; s.c, s.s = np.cos(np.radians(axis)), np.sin(np.radians(axis))
    def to(s, P): P = np.asarray(P, float) - [s.x, s.z]; return np.stack([P[..., 0] * s.c - P[..., 1] * s.s, P[..., 0] * s.s + P[..., 1] * s.c], -1)
    def world(s, P): P = np.asarray(P, float); return np.stack([s.x + P[..., 0] * s.c + P[..., 1] * s.s, s.z - P[..., 0] * s.s + P[..., 1] * s.c], -1)
sq = lambda w, d=None, x=0, z=0: np.array([(x - w / 2, z - (d or w) / 2), (x + w / 2, z - (d or w) / 2), (x + w / 2, z + (d or w) / 2), (x - w / 2, z + (d or w) / 2)]); ngon = lambda r, n, x=0, z=0, a0=0: np.array([(x + r * np.sin(a0 + i * 2 * np.pi / n), z + r * np.cos(a0 + i * 2 * np.pi / n)) for i in range(n)]); cham = lambda w, c: np.array([(-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c)])
def walls(b, R, y0, y1, mat, col=None, holes=(), bay=5, win=(1.3, 2.4), floors=1, base=None, bh=1.5, eave=1.2, par=1.0, arch_=False, sur=None, skip=()): # dressed masonry block on any footprint: plinth, windows with surrounds, eave, parapet
    b.prism(R, y0, y1, mat, col, holes); base is not None and b.prism(grow(R, .35), y0, y0 + bh, base); cornice(b, R, y1 - 1.0, .8, eave, mat, col) if eave else None
    if par: b.prism(grow(R, .1), y1, y1 + par, mat, col, [grow(R, -.5)] if not b.lod else ())
    y = y0 + (bh if base is not None else 0); H = (y1 - 1.2 - y) / floors
    for e, l in enumerate(edges(b, R)):
        n = int((l - 1.2) / bay)
        if n < 1 or e in skip: continue
        for f in range(floors):
            for i in range(n):
                x, w, h = l * (i + .5) / n, win[0], min(win[1], H * .72); v = y + f * H + (H - h) * .42
                if b.lod: b.quad((x - w / 2, v, .06), (x + w / 2, v, .06), (x + w / 2, v + h, .06), (x - w / 2, v + h, .06), DARK); continue
                if arch_: panel(b, w * 1.7, h * 1.28, w, h * .72, h * .30, .22, mat if sur is None else sur, None if sur is not None else col, x, v - .1, .24, n=6)
                else: b.quad((x - w / 2, v, .05), (x + w / 2, v, .05), (x + w / 2, v + h, .05), (x - w / 2, v + h, .05), DARK); b.box(w * 1.45, .22, .5, x, v + h, .2, mat, col); b.box(w * 1.3, .16, .36, x, v - .16, .16, mat, col); [b.box(.18, h, .24, x + q * (w / 2 + .09), v, .12, mat, col) for q in (-1, 1)]
def colonnade(b, L, h, y, n, r, mat, col=None, z=0, ent=1.6, dep=3.0, back=True, sq_=False): # free columns along x in front of a shadowed loggia
    if back: b.quad((0, y, z + .05), (L, y, z + .05), (L, y + h, z + .05), (0, y + h, z + .05), DARK, (.10, .08, .06))
    for i in range(n):
        x = L * (i + .5) / n
        if b.lod: b.box(r * 1.8, h, r * 1.8, x, y, z + dep, mat, col, top=False); continue
        b.box(r * 2.7, h * .05, r * 2.7, x, y, z + dep, mat, col); b.box(r * 2, h * .95, r * 2, x, y, z + dep, mat, col, top=False) if sq_ else b.cyl(r, h * .87, x, y + h * .05, z + dep, mat, col, 10, r * .86, cap=False); b.box(r * 2.7, h * .08, r * 2.7, x, y + h * .92, z + dep, mat, col, bottom=True)
    b.box(L + r * 3, ent, dep + r * 1.6, L / 2, y + h, z + (dep + r * 1.6) / 2, mat, col, bottom=True); b.box(L + r * 3 + .8, .35, dep + r * 1.6 + .5, L / 2, y + h + ent, z + (dep + r * 1.6) / 2 + .1, mat, col, bottom=True); b.box(L + r * 3, .4, dep + r * 1.6, L / 2, y - .4, z + (dep + r * 1.6) / 2, mat, col)
def text(b, s, h, x, y, z, mat, col=None): # block capitals
    G = {'I': [(0, 0, 0, 1)], 'N': [(0, 0, 0, 1), (.62, 0, .62, 1), (0, 1, .62, 0)], 'D': [(0, 0, 0, 1), (0, 1, .42, 1), (0, 0, .42, 0), (.42, 1, .62, .75), (.62, .75, .62, .25), (.62, .25, .42, 0)], 'A': [(0, 0, .33, 1), (.33, 1, .66, 0), (.14, .36, .52, .36)]}; w = sum(.35 if c == 'I' else 1.0 for c in s) * h; X = x - w / 2
    for c in s: [b.bar((X + a * h, y + q * h, z), (X + e * h, y + f * h, z), h * .17, mat, col) for a, q, e, f in G[c]]; X += (.35 if c == 'I' else 1.0) * h
LM = {}
def lm(id, name, reach=2600, ground=True): return lambda f: LM.__setitem__(id, (name, f, reach))
PALE = (.60, .44, .27); DR = (.40, .155, .095); BUFF = (.62, .50, .34)

@lm('india_gate', 'India Gate', 4200)
def india_gate(b):
    S = Site(-1.9, -2.2, 88.8); k = 42 / 45.; W, Dp = 27.4, 15.6; sp, ri = 16.4, 6.2; aw = 9.2; H = 27.2
    b.prism(sq(34, 22), 0, .5, CREAM, (.50, .36, .25)); b.prism(sq(31.5, 19.8), .5, 1.1, CREAM, (.50, .36, .25)); pw = (W - aw) / 2
    with b.at(0, 1.1, 0):
        for f in (0, 180):
            with b.at(0, 0, 0, f): panel(b, W, H, aw, sp, ri, Dp if f == 0 else 0, CREAM, PALE, 0, 0, Dp / 2, back=None, kind='round', n=20)
        if not b.lod:
            for f in (0, 180): # archivolt, keystone, impost and coffers
                with b.at(0, 0, 0, f): A = arch(aw + 1.5, ri + .75, 20, 'round') + [0, sp]; I = arch(aw, ri, 20, 'round') + [0, sp]; z = Dp / 2 + .28; g = lambda P, z: np.c_[P, np.full(len(P), z)]; b.grid(np.stack([g(I, z), g(A, z)]), CREAM, PALE); b.grid(np.stack([g(A, z), g(A, z - .28)]), CREAM, PALE); b.box(1.5, 2.2, .7, 0, sp + ri - .3, Dp / 2 + .25, CREAM, PALE); [b.box(pw + .3, .8, .5, q * (W / 2 - pw / 2), sp - .9, Dp / 2 + .1, CREAM, PALE) for q in (-1, 1)]; [b.lathe([(1.0, 0), (1.0, .2), (.75, .3)], 16, CREAM, PALE, 0, 0) for _ in ()]
        for f in (90, -90): # narrow arches in the flanks
            with b.at(0, 0, 0, f): panel(b, Dp, H, 5.2, 12.2, 3.0, 3.4, CREAM, PALE, 0, 0, W / 2, back=DARK, bcol=(.20, .14, .09), kind='round', n=12); b.box(6.8, .6, .6, 0, 11.6, W / 2 + .1, CREAM, PALE) if not b.lod else 0
        for x in (-1, 1):
            for z in (-1, 1): X = x * (W / 2 - pw / 2); b.box(pw + .9, 1.6, Dp + .9, X, 0, 0, CREAM, PALE) if z > 0 else 0
        b.box(W + .7, .5, Dp + .7, 0, sp + ri + 1.7, 0, CREAM, PALE, bottom=True) if False else None
        for y, h, o in ((H, .5, .5), (H + .5, .5, 1.1), (H + 1.0, .45, 1.7)): b.box(W + o * 2, h, Dp + o * 2, 0, y, 0, CREAM, PALE, bottom=True)
        if not b.lod: n = 22; [b.box(.5, .5, 1.0, -W / 2 + W * (i + .5) / n, H - .5, q * (Dp / 2 + .5), CREAM, PALE, bottom=True) for i in range(n) for q in (-1, 1)]
        y = H + 1.45; b.box(W - .4, 6.8, Dp - .4, 0, y, 0, CREAM, PALE); b.box(W + 1, .55, Dp + 1, 0, y + 6.8, 0, CREAM, PALE, bottom=True); b.box(W - 1, .6, Dp - 1, 0, y + 7.35, 0, CREAM, PALE); b.box(23.2, 1.9, 13.0, 0, y + 7.95, 0, CREAM, PALE); b.box(18.4, 1.7, 10.4, 0, y + 9.85, 0, CREAM, PALE); b.lathe([(4.4, y + 11.5), (4.6, y + 12.2), (4.1, y + 12.3), (3.4, y + 11.9), (.1, y + 11.7)], 24, CREAM, PALE)
        for q in (0, 180):
            with b.at(0, 0, 0, q): text(b, 'INDIA', 2.0, 0, y + 3.6, Dp / 2 - .15, DARK, (.12, .08, .05)); [b.box(5.2, 3.9, .3, x, y + 1.3, Dp / 2 - .15, CREAM, (.55, .40, .24)) for x in (-9.6, 9.6)]; [b.box(.12, .12, .05, 0, 0, 0) for _ in ()]
    b.solids += [S.world(sq(pw + 1.2, Dp + 1.2, x * (W / 2 - pw / 2))) for x in (-1, 1)]
    # Amar Jawan plinth under the arch, chain posts around
    b.box(2.6, 1.3, 2.6, 0, 1.1, 0, DARK, (.03, .03, .032)); b.box(1.2, .9, 1.2, 0, 2.4, 0, DARK, (.03, .03, .032))
    if not b.lod:
        for i in range(56): a = i / 56 * 4; s, t = int(a), a % 1; p = [(-26 + 52 * t, 16), (26, 16 - 32 * t), (26 - 52 * t, -16), (-26, -16 + 32 * t)][s]; b.cyl(.13, .9, p[0], 0, p[1], CREAM, (.5, .38, .27), 5)
    return S
@lm('canopy', 'Canopy, India Gate', 1800)
def canopy(b):
    S = Site(148, 2.9, 88.8); c = PALE; b.prism(ngon(17, 40), 0, .35, WATER); b.prism(ngon(17.8, 40), 0, .5, CREAM, c, [ngon(17, 40)]); b.box(15, 1.2, 15, 0, 0, 0, CREAM, c); b.box(12.5, 1.3, 12.5, 0, 1.2, 0, CREAM, c); b.box(10.4, 1.4, 10.4, 0, 2.5, 0, CREAM, c)
    for x in (-1, 1):
        for z in (-1, 1): b.box(2.6, .9, 2.6, x * 3.5, 3.9, z * 3.5, CREAM, c); [b.cyl(.36, 7.4, x * 3.5 + u * .75, 4.8, z * 3.5 + v * .75, CREAM, c, 10, .31, cap=False) for u in (-1, 1) for v in (-1, 1)]; b.box(2.7, .7, 2.7, x * 3.5, 12.2, z * 3.5, CREAM, c, bottom=True)
    y = 12.9
    for f in range(4):
        with b.at(0, 0, 0, f * 90): panel(b, 9.6, 3.4, 4.8, 0, 2.3, 1.6, CREAM, c, 0, y - .7, 4.8, back=None, kind='round', n=12)
    b.box(10.8, .5, 10.8, 0, y + 2.7, 0, CREAM, c, bottom=True); b.box(8.6, 1.5, 8.6, 0, y + 3.2, 0, CREAM, c); b.box(9.3, .4, 9.3, 0, y + 4.7, 0, CREAM, c, bottom=True); b.lathe([(3.6, y + 5.1), (3.6, y + 6.2), (3.1, y + 7.2), (2.0, y + 8.2), (.8, y + 8.7), (.5, y + 9.0)], 24, CREAM, c); b.lathe([(.4, y + 9), (.7, y + 9.4), (.2, y + 9.9)], 8, CREAM, c)
    b.box(2.8, 1.4, 2.8, 0, 3.9, 0, DARK, (.03, .03, .032)); g = (.035, .036, .038); m = STEEL; Y = 5.3 # saluting figure in black granite, 8.5 m
    for x in (-.42, .42): b.lathe([(.34, Y), (.38, Y + .5), (.34, Y + 1.6), (.44, Y + 3.0)], 10, DARK, g, x, 0)
    b.lathe([(.86, Y + 2.7), (.92, Y + 3.2), (.80, Y + 4.2), (.98, Y + 5.4), (.9, Y + 5.9), (.3, Y + 6.15)], 14, DARK, g); b.lathe([(.28, Y + 6.0), (.40, Y + 6.4), (.42, Y + 6.8), (.30, Y + 7.15), (.02, Y + 7.25)], 12, DARK, g); b.box(1.0, .16, 1.0, 0, Y + 6.95, .1, DARK, g); b.bar((.95, Y + 5.7, 0), (1.5, Y + 5.9, .45), .42, DARK, g, 6); b.bar((1.5, Y + 5.9, .45), (.45, Y + 6.8, .45), .34, DARK, g, 6); b.bar((-.95, Y + 5.7, 0), (-1.1, Y + 3.1, .15), .42, DARK, g, 6)
    b.solids.append(S.world(ngon(17.8, 16))); return S
def palace(b, S, R, H, holes=(), two=RED, hb=6.2, col=BUFF, floors=2, bay=5.6, win=(1.5, 2.9)): # Lutyens and Baker: red base, cream above, deep shadowed eave
    b.prism(grow(R, .5), 0, 1.2, RED, DR); walls(b, grow(R, .25), 0, hb, RED, DR, (), bay, (1.2, 1.9), 1, eave=0, par=0); b.prism(grow(R, .45), hb, hb + .45, CREAM, col); walls(b, R, hb, H, CREAM, col, holes, bay, win, floors, eave=2.3, par=1.9); b.solids.append(S.world(R))
@lm('rashtrapati', 'Rashtrapati Bhavan', 5200)
def rashtrapati(b):
    g, = ids('bld', '5bca54c9'); S = Site(-2924.3, -98.2, 87.6); R = S.to(ring(g)); palace(b, S, R, 19.5); c = BUFF
    # east front: colonnade between the wings, steps, cascade urns
    zf = max(p[1] for p in R if abs(p[0]) < 60 and p[1] < 40); L = 104
    with b.at(-L / 2, 0, zf): b.box(L + 8, 6.2, 11, L / 2, 0, 5.5, RED, DR); colonnade(b, L, 10.4, 6.2, 20, .78, CREAM, c, 0, 2.2, 6.5)
    b.box(34, 6.2, 9, 0, 0, zf + 13, RED, DR); stairs(b, 30, 6.2, 17, 0, 0, zf + 16, CREAM, (.50, .36, .25), 14)
    with b.at(-15, 0, zf + 5.5): colonnade(b, 30, 10.4, 6.2, 8, .82, CREAM, c, 0, 2.2, 6.0, back=False)
    b.box(33, 3.2, 14, 0, 18.8, zf + 6, CREAM, c)
    # dome: square base with corner turrets, Sanchi railing drum, copper bowl
    b.box(33, 7.5, 32, 0, 19.5, 0, CREAM, c); b.box(35, .7, 34, 0, 27, 0, CREAM, c, bottom=True); [chhatri(b, 2.1, 4.2, x * 14, 27.7, z * 13.6, 4, CREAM, c, CREAM, c, HEMI, .8) for x in (-1, 1) for z in (-1, 1)]
    b.prism(ngon(14, 8, a0=np.pi / 8), 27.7, 30, CREAM, c); b.lathe([(12.6, 30), (12.6, 34)], 40, RED, DR); b.lathe([(13.2, 34), (13.2, 34.6), (12.7, 34.6)], 40, CREAM, c); n = 32 if not b.lod else 12
    for i in range(n): a = i / n * 2 * np.pi; b.cyl(.38, 5.2, 12.1 * np.sin(a), 34.6, 12.1 * np.cos(a), CREAM, c, 6, cap=False)
    b.lathe([(10.8, 34.6), (10.8, 39.8)], 32, DARK, (.12, .09, .06)); b.lathe([(12.0, 39.8), (13.1, 40.2), (13.1, 40.9), (12.0, 41.0), (11.6, 42.2), (11.9, 42.3)], 40, CREAM, c)
    b.lathe([(11.7 * np.cos(t), 42.3 + 11.2 * np.sin(t)) for t in np.linspace(0, 1.52, 12)], 48, COPPER); b.lathe([(1.3, 53.3), (1.5, 53.8), (.2, 54.2)], 12, COPPER); b.cyl(.09, 9, 0, 54, 0, STEEL); flag(b, .1, 60.6, 0, 3.6)
    for x in (-1, 1):
        for z in (20, -45): b.lathe([(4.2, 21.4), (4.4, 22.2), (2.2, 22.4), (1.6, 23), (3.6, 24.6), (3.8, 24.9), (.1, 24.7)], 20, CREAM, c, x * 38, z)
    # Jaipur Column in the forecourt: sandstone shaft, bronze lotus, glass star
    u, v = S.to((-2712.7, -97.9)); y = dem(-2712.7, -97.9) - dem(S.x, S.z)
    with b.at(u, y, v): b.box(9, 1, 9, 0, -.6, 0, RED, DR); b.box(6.4, 6.5, 6.4, 0, .4, 0, CREAM, c); b.box(7.2, .6, 7.2, 0, 6.9, 0, CREAM, c, bottom=True); b.lathe([(2.5, 7.5), (2.5, 8), (2.05, 8.6), (1.95, 20), (1.65, 36.5)], 24, CREAM, c); b.lathe([(1.65, 36.5), (2.5, 37), (2.5, 37.5), (1.2, 37.8)], 24, CREAM, c); b.lathe([(1.0, 37.8), (.9, 38.6), (1.9, 39.8), (1.5, 40.6), (.5, 40.9)], 12, GOLD, (.36, .24, .09), rib=.12, ribn=8); [b.bar((0, 42.4, 0), (1.7 * np.cos(q), 42.4 + 1.7 * np.sin(q), 0), .42, GLASS, (.5, .62, .66)) for q in np.arange(0, 6.2, np.pi / 3)]
    b.solids.append(S.world(sq(9, 9, u, v))); return S
def secretariat(b, bid, dc, tower, turrets, axis, front):
    g, = ids('bld', bid); p = shapely.simplify(g, .8); S = Site(dc[0], dc[1], axis); R = S.to(ring(p)); H = [S.to(np.array(h.coords)[:-1]) for h in p.interiors if shapely.Polygon(h).area > 90]; palace(b, S, R, 21.5, H, floors=2); c = BUFF
    b.prism(sq(29), 21.5, 28.5, CREAM, c); b.prism(sq(30.6), 28.5, 29.3, CREAM, c); b.lathe([(12.6, 29.3), (12.6, 32)], 40, CREAM, c); n = 24 if not b.lod else 10
    for i in range(n): a = (i + .5) / n * 2 * np.pi; b.cyl(.5, 6.4, 11.4 * np.sin(a), 32, 11.4 * np.cos(a), CREAM, c, 7, cap=False)
    b.lathe([(9.8, 32), (9.8, 38.4)], 32, DARK, (.13, .10, .07)); b.lathe([(11.4, 38.4), (12.6, 38.7), (12.6, 39.5), (11.2, 39.6), (10.6, 41.8)], 40, CREAM, c); b.lathe([(10.6 * np.cos(t), 41.8 + 11.6 * np.sin(t)) for t in np.linspace(0, 1.40, 11)], 40, CREAM, (.50, .40, .27), rib=.03, ribn=24)
    for i in range(8 if not b.lod else 0): a = i * np.pi / 4; b.bar((1.5 * np.sin(a), 53, 1.5 * np.cos(a)), (1.5 * np.sin(a), 56, 1.5 * np.cos(a)), .35, CREAM, c)
    b.lathe([(2.2, 52.8), (2.2, 53.3), (2.0, 56), (2.3, 56.4), (1.4, 57.8), (.3, 58.6), (.05, 60)], 16, CREAM, c)
    for t in [tower]: x, z = S.to(t); b.box(8.6, 34, 8.6, x, 0, z, CREAM, c); b.box(9.8, .8, 9.8, x, 34, z, CREAM, c, bottom=True); b.prism(ngon(3.9, 8, x, z, np.pi / 8), 34.8, 46, CREAM, c); chhatri(b, 3.2, 7, x, 46, z, 8, CREAM, c, CREAM, c, HEMI, 1.1)
    for t in turrets: x, z = S.to(t); b.box(6, 3, 6, x, 21.5, z, CREAM, c); chhatri(b, 2.4, 5.4, x, 24.5, z, 8, CREAM, c, CREAM, c, HEMI, .95)
    # porticoes on the long fronts
    for e, l in enumerate(edges(b, R, 24)):
        if l > 26: L = min(l * .6, 34); n = max(4, int(L / 4.2)); b.box(L + 3, 6.2, 6.4, l / 2, 0, 3.2, RED, DR); 
        if l > 26:
            with b.at((l - L) / 2, 0, 0): colonnade(b, L, 11.5, 6.2, n, .62, CREAM, c, 0, 1.6, 4.8)
    return S
@lm('north_block', 'North Block', 3800)
def north_block(b): return secretariat(b, '35433e47', (-2305.6, -202.2), (-2163.8, -169.4), [(-2360.8, -135.3), (-2269.2, -134.8)], 1.6, 0)
@lm('south_block', 'South Block', 3800)
def south_block(b): return secretariat(b, '01cba4ea', (-2318.4, 40.9), (-2166.5, 13.5), [(-2365.7, -30.9), (-2274.1, -30.4)], 181.9, 0)
@lm('samvidhan_sadan', 'Old Parliament House', 3600)
def old_parliament(b):
    S = Site(-2097.9, -432.3, 88.2); c = BUFF; R = 86.8; n = 144 if not b.lod else 48; A = lambda r, m=96: ngon(r, m)
    b.prism(A(R + 1.2), 0, 1, RED, DR); b.prism(A(R), 0, 6.0, RED, DR); b.prism(A(R + .4), 6.0, 6.5, CREAM, c); b.prism(A(R - 4.2), 6.5, 15.5, CREAM, (.46, .36, .24), top=False)
    for i in range(n): a = (i + .5) / n * 2 * np.pi; s, k = np.sin(a), np.cos(a); b.cyl(.46, 8.0, (R - .9) * s, 6.5, (R - .9) * k, CREAM, c, 7, .40, cap=False)
    for i in range(n // 3):
        a = (i + .5) / (n // 3) * 2 * np.pi
        with b.at((R + .02) * np.sin(a), 0, (R + .02) * np.cos(a), np.degrees(a)): b.quad((-.8, 2, .05), (.8, 2, .05), (.8, 4.4, .05), (-.8, 4.4, .05), DARK)
        with b.at((R - 4.18) * np.sin(a), 0, (R - 4.18) * np.cos(a), np.degrees(a)): b.quad((-.9, 7, .05), (.9, 7, .05), (.9, 11.4, .05), (-.9, 11.4, .05), DARK)
    b.prism(A(R + .1), 14.5, 16.1, CREAM, c); b.prism(A(R + .1), 14.5, 14.52, CREAM, c); b.lathe([(R + .1, 16.1), (R + 1.5, 16.5), (R + 1.5, 16.9), (R - .4, 17.0), (R - .4, 18.2), (R - 1.2, 18.2), (R - 1.2, 17.1)], 96, CREAM, c, smooth=False); b.prism(A(R - 1.3), 16.9, 17.1, CREAM, (.42, .36, .28)); b.lathe([(R - 9, 17), (R - 9, 21.2), (R - 8, 21.4), (R - 8, 22), (R - 9.6, 22)], 96, CREAM, c, smooth=False); b.prism(A(R - 9.6), 21.9, 22, CREAM, (.42, .36, .28))
    b.prism(A(24, 40), 22, 25, CREAM, c); b.lathe([(20, 25), (20, 28), (21, 28.4), (21, 29), (19, 29.2)] + [(19 * np.cos(t), 29.2 + 7.5 * np.sin(t)) for t in np.linspace(.1, 1.5, 8)], 40, CREAM, (.52, .43, .31)); b.lathe([(2, 36.4), (2, 38.6), (2.6, 38.8), (.2, 40)], 12, CREAM, c)
    for a in (88.2 - 88.2, 90 + 32, -90 + 0, 90 - 32, 180 + 30): # carriage porches
        with b.at((R + 4) * np.sin(np.radians(a)), 0, (R + 4) * np.cos(np.radians(a)), a): b.box(17, 6.2, 12, 0, 0, 0, RED, DR); b.quad((-3, 0, 6.05), (3, 0, 6.05), (3, 4.8, 6.05), (-3, 4.8, 6.05), DARK); b.box(18.4, .6, 13.4, 0, 6.2, 0, CREAM, c, bottom=True); [b.box(1.1, .9, 1.1, x, 6.8, 5.8, CREAM, c) for x in (-8, 8)]
    b.solids.append(S.world(ngon(R + 1, 40))); return S
@lm('parliament', 'Parliament House', 3600)
def new_parliament(b):
    g, = ids('bld', '5c9eb785'); R0 = shapely.simplify(shapely.Polygon(ring(g)), 1.2); c0 = R0.centroid; S = Site(c0.x, c0.y, 58.3); R = S.to(np.array(R0.exterior.coords)[:-1]); c = (.60, .47, .33); b.prism(grow(R, 1), 0, .8, RED, DR); b.prism(grow(R, .2), .8, 5.2, RED, DR); b.prism(R, 5.2, 19, CREAM, c)
    for l in edges(b, R, 9):
        n = max(2, int(l / 4.6)); 
        for i in range(n): # tall paired fins with carved screens between
            x = l * (i + .5) / n; w = l / n; b.quad((x - w * .3, 6, .06), (x + w * .3, 6, .06), (x + w * .3, 16.4, .06), (x - w * .3, 16.4, .06), DARK, (.16, .11, .07)); b.box(w * .16, 12.4, 1.0, x - w * .42, 5.2, .5, CREAM, c); b.box(w * .16, 12.4, 1.0, x + w * .42, 5.2, .5, CREAM, c); not b.lod and [b.box(w * .6, .3, .3, x, y, .2, CREAM, c) for y in (8.6, 11.2, 13.8)]
        b.box(l, .8, 1.5, l / 2, 17.4, .75, CREAM, c, bottom=True)
    cornice(b, R, 18.4, .9, 2.0, CREAM, c); b.prism(grow(R, .1), 19.2, 20.6, RED, DR, [grow(R, -.8)]); P = shapely.Polygon(R)
    ls = ids('bld', '62ee3eb8', 'b9d4d5fd', '78c61a6a')
    for q, h in zip(ls, (29, 27, 25)): r = S.to(ring(shapely.simplify(q, 1.))); b.prism(r, 19, h, CREAM, c); cornice(b, r, h - .4, .8, 1.5, CREAM, c); b.prism(grow(r, -3), h, h + 2.6, CREAM, c); b.prism(grow(r, -6), h + 2.6, h + 4, GLASS)
    x, z = S.to((-1908.5, -429.7)); b.prism(ngon(14, 6, x, z), 25, 31, RED, DR); b.prism(ngon(12, 6, x, z), 31, 33.4, CREAM, c); br = (.36, .22, .08) # national emblem in bronze, 6.5 m
    b.lathe([(2.4, 33.4), (2.4, 34.4), (1.7, 34.6)], 20, GOLD, br, x, z); [b.lathe([(.8, 34.5), (.95, 35.6), (1.05, 36.9), (.95, 38.0), (.55, 38.9), (.05, 39.3)], 9, GOLD, br, x + u * .95, z + v * .95) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]; b.solids.append(S.world(R)); return S
def octo_tower(b, r, h, x, z, mat, col, fl=3, dmat=MARBLE, ch=(1.0, 3.6)): # engaged corner tower with a kiosk
    R = ngon(r, 8, x, z, np.pi / 8); b.prism(R, 0, h, mat, col)
    for i in range(1, fl + 1): b.prism(grow(R, .28), h * i / fl - .5, h * i / fl, mat, col)
    for l in edges(b, R, .6):
        if not b.lod: [panel(b, l * .8, h / fl * .72, l * .5, h / fl * .36, h / fl * .16, .02, mat, np.array(COL[mat] if col is None else col) * 1.08, l / 2, h / fl * (i + .1), .06, n=6) for i in range(fl)]
        merlons(b, l, h, -.2, mat, col, .8, 1.1, .3)
    chhatri(b, r * .80, ch[1], x, h, z, 8, mat, col, dmat, None, ONION, ch[0])
def rampart(b, P, h, y, mat, col, bast=58, rb=6.5, t=3.4, S=None, kiosk=True): # fortress wall along a line, outside on the left. y: ground height at each point
    P = np.asarray(P, float); d0 = 0
    for i in range(len(P) - 1):
        a, c = P[i], P[i + 1]; e = c - a; l = np.hypot(*e)
        if l < 1: continue
        m = max(1, int(np.ceil(l / 40))); ang = np.degrees(np.arctan2(-e[1], e[0]))
        for j in range(m):
            q = a + e * j / m; L = l / m; g = (y[i] + (y[i + 1] - y[i]) * j / m, y[i] + (y[i + 1] - y[i]) * (j + 1) / m); g0 = min(g) - 1.5
            with b.at(q[0], g0, q[1], ang): H = h + 1.5 + (max(g) - min(g)) / 2; b.box(L, H * .30, t + 1.6, L / 2, 0, 0, mat, col, taper=0); b.box(L, H * .70, t, L / 2, H * .30, 0, mat, col); b.box(L, .4, t + .5, L / 2, H * .60, 0, mat, np.array(col) * 1.12); b.box(L, .5, t + .8, L / 2, H - .5, 0, mat, np.array(col) * 1.12, bottom=True); merlons(b, L, H, t / 2 - .2, mat, col, 1.7, 2.1, .6); not b.lod and [b.quad((x, H * .72, t / 2 + .04), (x + .5, H * .72, t / 2 + .04), (x + .5, H * .72 + 1.3, t / 2 + .04), (x, H * .72 + 1.3, t / 2 + .04), DARK) for x in np.arange(4, L - 2, 6.5)]
            if S is not None: n = np.array([-e[1], e[0]]) / l * t / 2; p2 = q + e / m; b.solids.append(S.world([q + n, p2 + n, p2 - n, q - n]))
        for k in np.arange(bast - d0 % bast if d0 % bast else 0, l, bast):
            q = a + e * k / l; g = y[i] + (y[i + 1] - y[i]) * k / l - 1.5
            with b.at(q[0], g, q[1]):
                R = rb; b.lathe([(R + .9, 0), (R, h * .32), (R, h + 1.2), (R + .35, h + 1.3), (R + .35, h + 1.9), (R, h + 1.9)], 16, mat, col); b.disc(R, 0, h + 1.9, 0, mat, col); not b.lod and b.lathe([(R + .02, h * .62), (R + .3, h * .63), (R + .3, h * .66), (R + .02, h * .67)], 16, mat, np.array(col) * 1.12)
                kiosk and chhatri(b, R * .46, 3.4, 0, h + 1.9, 0, 6, mat, col, mat, np.array(col) * 1.05, ONION[::2]); [b.box(1.0, 1.8, .6, (R - .3) * np.sin(w), h + 1.9, (R - .3) * np.cos(w), mat, col) for w in np.arange(0, 6.28, .42 if not b.lod else 2)]
            if S is not None: b.solids.append(S.world(ngon(R + .4, 8, *q)))
        d0 += l
def gate(b, w, d, h, aw, ah, tr, mat, col, chh=7, marble=True, trim=None): # Mughal fort gate, front +z
    b.box(w, h, d, 0, 0, -.8, mat, col); trim = MARBLE if marble else mat; panel(b, w * .56, h + 3.4, aw * 1.25, ah * .72, ah * .36, 2.6, mat, col, 0, 0, d / 2 + 1.2, back=mat, bcol=np.array(col) * .85); b.box(w * .56, h + 3.4, 1.6, 0, 0, d / 2 - 1.6, mat, col); panel(b, aw * 1.24, ah * 1.05, aw * .74, ah * .56, ah * .25, 2.2, mat, col, 0, 0, d / 2 - 1.3, back=DARK, n=10)
    A = arch(aw * 1.25, ah * .36, 10) + [0, ah * .72]; g = lambda k, z: np.c_[A[:, 0] * k, ah * .72 + (A[:, 1] - ah * .72) * k, np.full(len(A), z)]; b.lod or b.grid(np.stack([g(1, d / 2 + 1.26), g(1.08, d / 2 + 1.26)]), trim)
    for s in (-1, 1):
        for i in range(2 if not b.lod else 1): X = s * w * .355; panel(b, w * .13, h * .42, w * .085, h * .22, h * .09, .8, mat, col, X, h * (.04 + i * .5), d / 2 - .78, back=mat, bcol=np.array(col) * .55, n=6)
        octo_tower(b, tr, h + 1.5, s * (w / 2), d / 2 - tr * .4, mat, col, 3, mat, ch=(.95, 3.8))
        octo_tower(b, tr * .8, h, s * (w / 2), -d / 2, mat, col, 3, mat) if not b.lod else None
    y = h + 3.4; n = chh; W = w * .54
    if n: b.box(W, .5, 2.2, 0, y, d / 2 - .4, mat, col); [chhatri(b, W / n * .36, 2.2, -W / 2 + W * (i + .5) / n, y + .5, d / 2 - .4, 4, mat, col, trim, None, ONION, .9) for i in range(n)]; [(b.lathe([(.75, y - 2), (.6, y + 5.2), (.85, y + 5.4), (.85, y + 5.8)], 8, mat, col, s * (W / 2 + 1.0), d / 2 - .4), chhatri(b, .55, 1.3, s * (W / 2 + 1.0), y + 5.8, d / 2 - .4, 6, mat, col, trim, None, ONION, .9)) for s in (-1, 1)]
    for f in (0, 180):
        with b.at(-w / 2, 0, 0 if f == 0 else 0, 0): merlons(b, w, h, -d / 2 - .6, mat, col, 1.0, 1.4, .4)
WR = (.40, .15, .088)
@lm('red_fort', 'Red Fort', 4200)
def red_fort(b): return fort(b, 0)
@lm('delhi_gate', 'Red Fort, Delhi Gate', 3000)
def red_fort2(b): return fort(b, 1)
def fort(b, part):
    S = Site(812, -4780.8, 271.4) if not part else Site(960.4, -4377.1, 271.4); y0 = dem(S.x, S.z); gy = lambda P: [dem(*S.world(p)) - y0 for p in P]; part or front(b, S)
    # the walls: surveyed line in the north and along the old river front, building outlines in the south west
    n, r = ids('infra', '0f7ea5fb', 'add899dd'); N = np.array(shapely.simplify(n, 2).coords); E = np.array(shapely.simplify(r, 3).coords); N = N if N[0][1] < N[-1][1] else N[::-1]; w, = ids('bld', '95d7f53e'); w = ring(w); M = [(812, -4756)] + [(x, z) for x, z in WSW] + [(944, -4381)]; W2 = [(1001, -4404), (1060, -4412), (1130, -4418), (1270, -4416)]
    c0 = np.array((1040, -4860)) # walls are drawn with the inside of the fort on their right
    T_x = lambda P, a, b_: np.array([p for p in P if a <= p[1] < b_]); cut = -4600.; M = np.array(M, float); k = next(i for i in range(len(M)) if M[i][1] > cut)
    for P, br in (((N, 62), (M[:k + 1], 62)) if not part else ((E, 74), (M[k:], 62), (np.array(W2, float), 60))):
        P = np.asarray(P, float); m = P[len(P) // 2 - 1]; e = P[len(P) // 2] - m; P = P if np.dot([-e[1], e[0]], c0 - m) < 0 else P[::-1]; Q = shapely.difference(shapely.LineString(P), shapely.union_all([shapely.Point(1057, -5298).buffer(27), shapely.Point(1118, -4417).buffer(20)])) # Mahatma Gandhi Marg goes through the wall
        for q in (Q.geoms if Q.geom_type != 'LineString' else [Q]): L = S.to(np.array(q.coords)); rampart(b, L, 18 if br != 74 else 15, gy(L), RED, WR, br, 7, S=S)
    if not part: return S
    with b.at(*np.insert(S.to((960.4, -4377.1)), 1, dem(960, -4377) - y0), -271.4): gate(b, 34, 15, 18, 10, 13, 4.8, RED, WR, 7)
    b.solids.append(np.array(sq(40, 17, 960.4, -4377.1))); return S
def front(b, S):
    gate(b, 41, 17, 19.5, 11, 14.5, 5.4, RED, WR)
    b.solids += [S.world(sq(18, 17, s * 14.2)) for s in (-1, 1)]
    # barbican built by Aurangzeb in front of the gate, entered from the north side
    g, = ids('bld', 'd8805303'); Q = S.to(shapely.simplify(shapely.Polygon(ring(g)), .6).exterior.coords)[:-1]; 
    for bx, bz in (S.to((756, -4817)), S.to((756, -4750.5))): octo_tower(b, 4.0, 10.6, bx, bz, RED, WR, 2, RED)
    zf = S.to((755, -4783))[1]; a, c = S.to((755.5, -4817))[0], S.to((755.5, -4750))[0]; a, c = min(a, c), max(a, c)
    with b.at(a, 0, zf - 1.4): b.box(c - a, 9.2, 2.8, (c - a) / 2, 0, 0, RED, WR); merlons(b, c - a, 9.2, 1.0, RED, WR, 1.5, 1.5, .5); b.box(c - a, .4, 3.3, (c - a) / 2, 7.2, 0, RED, WR); [panel(b, 4.6, 5.8, 2.9, 3.0, 1.6, .3, RED, WR, x, .8, 1.45, back=RED, bcol=(.27, .10, .06)) for x in np.arange(5, c - a - 3, 6.2)]
    for x, open_ in ((a, 0), (c, 1)):
        with b.at(x, 0, zf - 1, 90 if x == a else 90):
            for u0, u1 in ([(0, 47)] if not open_ else [(0, 18), (28, 47)]): b.box(u1 - u0, 9.2, 2.6, (u0 + u1) / 2, 0, 0, RED, WR); [merlons(q, u1 - u0, 9.2, .8, RED, WR, 1.5, 1.5, .5) for q in [b] if [setattr(b, '_', 0)]] if u0 == 0 else None
            if open_: panel(b, 10, 12.0, 6.0, 5.8, 2.8, 3, RED, WR, 23, 0, 1.4, back=None); b.box(10, 1, 3, 23, 11.2, 0, RED, WR); [chhatri(b, .9, 2, 23 + i * 3, 12.2, 0, 4, RED, WR) for i in (-1, 0, 1)]
    b.solids += [S.world([(a, zf - 2.8), (c, zf - 2.8), (c, zf), (a, zf)]), S.world([(a - 1.3, zf - 46), (a + 1.3, zf - 46), (a + 1.3, zf), (a - 1.3, zf)])]
    b.cyl(.14, 13, 0, 24, 5, STEEL, (.7, .7, .7), 6, .08); flag(b, .15, 33.6, 5, 5.0)
WSW = [(815, -4700), (818, -4620), (824, -4560), (842, -4480), (890, -4420)]
@lm('jama_masjid', 'Jama Masjid', 4200)
def jama_masjid(b):
    g, = ids('bld', '965853a0'); S = Site(300.3, -4193.9, 94.8); c = (.42, .165, .105); R = S.to(shapely.simplify(shapely.Polygon(ring(g)), 1.).exterior.coords)[:-1]; I = S.to(np.array(shapely.simplify(shapely.Polygon(list(g.interiors[0].coords)), 1.).exterior.coords))[:-1]; W = (.66, .62, .56)
    b.prism(grow(R, .4), 0, .8, RED, c); b.prism(R, 0, 9, RED, c, [I]); b.prism(I, 8.9, 9.0, RED, (.45, .22, .16), wall=False); b.prism(grow(R, .5), 8.4, 9, RED, c, [I])
    for l in edges(b, R, 6): # arched cells in the podium
        n = max(1, int(l / 6.5)); [panel(b, 4.6, 6.2, 3.0, 3.2, 1.6, .5, RED, c, l * (i + .5) / n, 1.2, .1 if b.lod else .55, back=DARK, n=6) for i in range(n)]
    # open cloister round the court
    b.prism(R, 14.6, 15.4, RED, c, [I]); b.prism(grow(R, .9), 14.4, 14.7, RED, c, [grow(I, -.9)]); b.prism(R, 14.55, 14.6, RED, (.25, .1, .06), [I])
    for Q in (R, orient(I, 1)):
        for l in edges(b, Q, 5): 
            n = max(1, int(l / 5.2)); w = l / n
            for i in range(n): panel(b, w, 5.6, w * .74, 3.2, 1.5, .7, RED, c, w * (i + .5), 9, 0, back=None, kind='cusp', n=6)
            merlons(b, l, 15.4, -.2, RED, c, 1.2, 1.2, .3)
    for x, z in [(p[0], p[1]) for p in S.to(np.array(shapely.Polygon(ring(g)).minimum_rotated_rectangle.exterior.coords)[:-1])]: b.prism(ngon(4.2, 8, x * .965, z * .965, np.pi / 8), 0, 15.6, RED, c); chhatri(b, 3.2, 4.4, x * .965, 15.6, z * .965, 8, RED, c, MARBLE)
    hx = max(abs(R[:, 0])); hz = max(R[:, 1])
    for ry, off, w, h in ((0, hz - 4, 22, 19), (90, hx - 4, 19, 16.5), (-90, hx - 4, 19, 16.5)): # three gates with their flights of steps
        with b.at(0, 0, 0, ry):
            b.box(w, 9, 11, 0, 0, off, RED, c); b.box(w, h - 9, 9, 0, 9, off - 1, RED, c); panel(b, w * .62, h - 7, w * .34, 5.4, 3.0, 2.4, RED, c, 0, 9, off + 5.6, back=RED, bcol=(.3, .12, .075)); panel(b, w * .3, 6, w * .17, 3, 1.4, 1, RED, c, 0, 9, off + 3.6, back=DARK); [panel(b, w * .16, 4.4, w * .1, 2.2, 1, .6, RED, c, s * w * .4, 9.4 + k * 4.6, off + 3.6, back=DARK, n=6) for s in (-1, 1) for k in (0,)]
            b.box(w * .62, .5, 3, 0, h + 2, off + 4.2, RED, c); [chhatri(b, .62, 1.7, -w * .31 + w * .62 * (i + .5) / 9, h + 2.5, off + 4.2, 4, RED, c, MARBLE) for i in range(9 if not b.lod else 3)]; [chhatri(b, 1.4, 3, s * w * .44, h, off + 2, 8, RED, c, MARBLE) for s in (-1, 1)]; k = 27 if ry == 0 else 22; stairs(b, w * 1.5, 9, k, 0, 0, off + 5.5, RED, c, 26); b.solids.append(S.world(np.array([[p[0] * np.cos(np.radians(ry)) + p[1] * np.sin(np.radians(ry)), -p[0] * np.sin(np.radians(ry)) + p[1] * np.cos(np.radians(ry))] for p in sq(w * 1.5, k, 0, off + 5.5 + k / 2)])))
    # prayer hall on the west: great arch, five cusped arches a side, minarets, three striped domes
    d = S.to([(259.4, -4190.9), (256.9, -4213.0), (260.8, -4169.6), (267.1, -4229.0)]); cz = d[0][1]; cx = d[0][0]; HW = abs(d[3][0] - cx); zf = d[3][1] + 1.5; dp = 24; b.box(HW * 2, 1.4, dp + 5, cx, 9, zf - dp / 2 + 1, RED, c); b.box(HW * 2, 11.5, dp, cx, 10.4, zf - dp / 2 - 3, RED, c)
    for s in (-1, 1):
        w = (HW - 9.5) / 5
        for i in range(5): panel(b, w, 11.5, w * .72, 5.2, 2.4, 3, MARBLE, W, cx + s * (8.6 + w * (i + .5)), 10.4, zf, back=DARK, bcol=(.09, .045, .03), kind='cusp', n=9, inner=RED, icol=c); b.lod or b.box(w * .6, 1.3, .1, cx + s * (8.6 + w * (i + .5)), 19.6, zf + .03, RED, c)
        b.box(HW - 8.6, .5, 4.4, cx + s * (HW + 8.6) / 2, 21.9, zf - 1.4, RED, c, bottom=True)
        with b.at(cx + (8.6 if s > 0 else -HW), 0, 0): merlons(b, HW - 8.6, 22.4, zf - .4, RED, c, 1.3, 1.5, .35)
    panel(b, 17.2, 19.5, 10.4, 10.2, 5.0, 3.4, RED, c, cx, 10.4, zf + 1.6, back=RED, bcol=(.33, .13, .085), n=14, inner=MARBLE, icol=W); b.box(17.2, 19.5, 4, cx, 10.4, zf - 3.8, RED, c); panel(b, 10, 13, 5.6, 7, 2.8, 2, MARBLE, W, cx, 10.4, zf - 1.7, back=DARK, kind='cusp', n=12)
    A = arch(10.4, 5.0, 14) + [cx, 0]; q = lambda k, z: np.c_[cx + (A[:, 0] - cx) * k, 20.6 + A[:, 1] * k, np.full(len(A), z)]; b.grid(np.stack([q(1, zf + 1.66), q(1.12, zf + 1.66)]), MARBLE, W)
    for s in (-1, 1): b.cyl(.55, 25, cx + s * 8.7, 10.4, zf + 1.4, MARBLE, W, 10, .4); chhatri(b, .7, 1.7, cx + s * 8.7, 35.4, zf + 1.4, 6, MARBLE, W, MARBLE)
    with b.at(cx - 8.6, 0, 0): merlons(b, 17.2, 29.9, zf + 1.3, MARBLE, W, 1.1, 1.3, .3)
    for (x, z), r, y in zip(d[:3], (9.0, 6.4, 6.4), (30.0, 25.5, 25.5)): b.lathe([(r * 1.0, 21.8), (r * 1.0, y), (r * 1.06, y + .3), (r * 1.06, y + .9), (r, y + 1)], 32, MARBLE, W, x, z); dome(b, r * .97, y + 1, ONION, MARBLE, W, x, z, 48, 1.02, stripe=(6, (.06, .06, .065)))
    for x in (cx - HW, cx + HW): # 40 m minarets striped in marble and sandstone
        ys = [10, 19.5, 28.5, 37.5]; r = [2.5, 2.25, 2.0, 1.7]
        for i in range(3): b.lathe([(r[i], ys[i]), (r[i + 1] * 1.02, ys[i + 1])], 24, RED, c, x, zf - 1.5, stripe=(4, W)); b.lathe([(r[i + 1], ys[i + 1] - .9), (r[i + 1] * 1.55, ys[i + 1]), (r[i + 1] * 1.55, ys[i + 1] + .9), (r[i + 1] * 1.45, ys[i + 1] + .9), (r[i + 1] * 1.45, ys[i + 1] + .1), (.2, ys[i + 1] + .1)], 16, RED, c, x, zf - 1.5)
        b.lathe([(2.6, 0), (2.5, 10)], 24, RED, c, x, zf - 1.5); chhatri(b, 1.6, 3.6, x, 37.5, zf - 1.5, 12, MARBLE, W, MARBLE, W)
    b.box(15, .7, 13, cx * 0, 9, 3, MARBLE, W); b.box(12, .1, 10, 0, 9.65, 3, WATER); b.solids.append(S.world(R)); return S
@lm('qutub_minar', 'Qutub Minar', 5200)
def qutub(b):
    S = Site(-4130.1, 9887.3, 0); c = (.46, .215, .13); lv = [(0, 28.9, 7.16, 4.95), (28.9, 44.5, 4.65, 3.9), (44.5, 56.9, 3.65, 3.0), (56.9, 65.0, 2.75, 2.25), (65.0, 71.4, 2.1, 1.38)]; M_ = 96 if not b.lod else 32
    a = np.arange(M_ + 1) / M_ * 2 * np.pi; ph = a * 24 / (2 * np.pi) % 1
    rnd, ang = .055 * np.sqrt(np.maximum(0, 1 - (2 * ph - 1) ** 2)), .060 * (1 - np.abs(2 * ph - 1)); alt = np.where((a * 12 / (2 * np.pi) % 1) < .5, rnd, ang); fl = [alt, rnd, ang, rnd * 0, rnd * .3]
    for i, (y0, y1, r0, r1) in enumerate(lv):
        h = y1 - y0; rows = [(0, 0), (.03, 0)] + [v for q in ((.14, .2), (.33, .39), (.52, .58), (.70, .76)) for v in ((q[0], 0), (q[0] + .001, 1), (q[1], 1), (q[1] + .001, 0))] + [(.92, 0)] if i < 3 and not b.lod else [(0, 0), (.5, 0), (.92, 0)]; Y = np.array([y0 + h * v[0] for v in rows]); rr = r0 + (r1 - r0) * np.array([v[0] for v in rows]); R = rr[:, None] * (.95 + fl[i][None] * 1.0 + .012 * np.array([v[1] for v in rows])[:, None]); P = np.stack([R * np.sin(a), np.repeat(Y[:, None], M_ + 1, 1), R * np.cos(a)], 2); base = np.array(c) if i < 3 else np.array((.64, .55, .46)); col = np.repeat((base[None] * np.array([1.0 if v[1] == 0 else 1.28 for v in rows])[:-1, None])[:, None], M_, 1); b.grid(P, RED if i < 3 else MARBLE, col)
        if i == 3: [b.lathe([(r0 * .955, y0 + h * k), (r0 * .955, y0 + h * k + .9)], 32, RED, c) for k in (.2, .6)]
        # honeycomb corbels under each balcony
        t = y0 + h * .92; b.lathe([(r1 * .98, t - .02), (r1 * 1.05, t), (r1 * 1.12, t + h * .02), (r1 * 1.16, t + h * .025), (r1 * 1.24, t + h * .045), (r1 * 1.27, t + h * .05), (r1 * 1.34, t + h * .07), (r1 * 1.34, y1 - .1), (r1 * 1.36, y1 - .1), (r1 * 1.36, y1), (.1, y1)], 48, RED if i < 3 else MARBLE, np.array(c) * 1.15 if i < 3 else (.62, .52, .42), smooth=False); n = 40 if not b.lod else 10
        for j in range(n if i < 4 else 24): w = j / (n if i < 4 else 24) * 2 * np.pi; b.box(.09, 1.0, .09, r1 * 1.31 * np.sin(w), y1, r1 * 1.31 * np.cos(w), STEEL, (.12, .10, .09))
        b.lathe([(r1 * 1.31, y1 + .95), (r1 * 1.33, y1 + 1.0), (r1 * 1.29, y1 + 1.05)], 32, STEEL, (.12, .10, .09))
        if i < 4:
            with b.at(0, 0, 0, 40 + i * 25): b.box(1.5, 2.5, .7, 0, y1 + .1, lv[i + 1][2] * .97, RED, c); b.quad((-.45, y1 + .1, lv[i + 1][2] * .97 + .37), (.45, y1 + .1, lv[i + 1][2] * .97 + .37), (.45, y1 + 2.1, lv[i + 1][2] * .97 + .37), (-.45, y1 + 2.1, lv[i + 1][2] * .97 + .37), DARK)
    b.lathe([(1.5, 71.4), (1.45, 72.3), (.3, 72.5)], 16, MARBLE); b.lathe([(8.2, 0), (8.2, .6), (7.5, .6), (7.5, 1.1), (7.1, 1.1)], 48, RED, c, smooth=False)
    with b.at(0, 0, 0, 0): panel(b, 3.4, 5.2, 1.7, 2.6, 1.1, 1.0, MARBLE, (.62, .54, .45), 0, 0, 7.6, back=DARK); b.box(3.4, 5.2, 1.4, 0, 0, 6.6, MARBLE, (.62, .54, .45))
    # great screen and cloister of the Quwwat-ul-Islam mosque, iron pillar, Alai Minar stump
    g, = ids('bld', 'e5e9175b'); q = S.to(np.array(g.minimum_rotated_rectangle.centroid.coords))[0]; gc = (.42, .27, .185)
    with b.at(q[0], 0, q[1], 90 + 6.8):
        z0 = -22; [panel(b, w, h, a, s, r, 2.6, RED, gc, x, 0, z0 + 1.3, back=None, n=12) for x, w, h, a, s, r in ((0, 11, 19, 6.7, 10.5, 5.6), (-9.2, 7.4, 11.5, 3.9, 5.6, 2.7), (9.2, 7.4, 9.0, 3.9, 5.6, 2.7), (16, 6.2, 10.4, 3.9, 5.6, 2.7), (-16, 6.2, 8.8, 3.9, 5.2, 2.5))]
        with b.at(0, 0, 0, 180): [panel(b, w, h, a, s, r, 0, RED, gc, -x, 0, -z0 + 1.3, back=None, n=12) for x, w, h, a, s, r in ((0, 11, 19, 6.7, 10.5, 5.6), (-9.2, 7.4, 11.5, 3.9, 5.6, 2.7), (9.2, 7.4, 9.0, 3.9, 5.6, 2.7), (16, 6.2, 10.4, 3.9, 5.6, 2.7), (-16, 6.2, 8.8, 3.9, 5.2, 2.5))]
        b.cyl(.21, 7.2, 0, 0, -9, STEEL, (.07, .055, .05), 12, .16); b.lathe([(.16, 6.1), (.33, 6.4), (.2, 6.6), (.34, 6.9), (.1, 7.3)], 12, STEEL, (.07, .055, .05), 0, -9)
        for s in (-1, 1):
            b.box(2.2, .6, 46, s * 24, 4.2, 0, RED, gc, bottom=True); b.box(.6, 4.8, 46, s * 25.8, 0, 0, RED, gc); [b.cyl(.28, 4.2, s * 23.2, 0, -20 + i * 3.4, RED, gc, 6) for i in range(13)]; b.box(20, .6, 2.4, s * 14, 4.2, 23, RED, gc, bottom=True); b.box(20, 4.8, .6, s * 14, 0, 24.6, RED, gc); [b.cyl(.28, 4.2, s * (5 + i * 3.4), 0, 22, RED, gc, 6) for i in range(6)]
    x, z = S.to((-4135.7, 9763.7)); b.lathe([(12.4, 0), (12, 5), (11.2, 14), (10.2, 21), (9.4, 24), (8.4, 23.4), (6, 24.6), (.1, 23.5)], 32, RED, (.33, .19, .13), x, z, rib=.05, ribn=32); b.solids += [S.world(ngon(8.2, 16)), S.world(ngon(12.6, 14, x, z))]; r = np.radians(96.8); m = lambda P: [(q[0] + u * np.cos(r) + v * np.sin(r), q[1] - u * np.sin(r) + v * np.cos(r)) for u, v in P]; b.solids += [S.world(m(sq(.8, 47, s * 25.6))) for s in (-1, 1)] + [S.world(m(sq(4, 3, x, -22))) for x in (-5.4, 5.4, 12.6, -12.6)]; alai(b, S); return S
def leaf(b, phi, rf, yf, hw, mat, col, nu=5, nv=11, curl=0, fold=.10, back=True): # one marble petal: rf, yf give radius and height along its spine, hw the half width in metres
    nu, nv = (4, 7) if b.lod else (nu, nv); v = np.linspace(0, 1, nv + 1); u = np.linspace(-1, 1, 2 * nu + 1); P = np.zeros((nv + 1, 2 * nu + 1, 3)); W = hw(v); R, Y = rf(v), yf(v)
    for j, q in enumerate(u): x = W * q; r = R - np.abs(q) ** 1.6 * W * fold * 2.2 - curl * q * q * W; P[:, j] = np.stack([r * np.sin(phi) + x * np.cos(phi), Y, r * np.cos(phi) - x * np.sin(phi)], 1)
    b.grid(P, mat, col, flip=False); K = P.copy(); K[..., 0] -= .35 * np.sin(phi); K[..., 2] -= .35 * np.cos(phi); back and b.grid(K[::(1 if b.lod else 2)] if len(K) % 2 else K, mat, np.array(COL[mat]) * .8, flip=True)
def hood(b, phi, W, n=12): # entrance leaf: a folded petal over the doorway, 18 m wide on the podium, its point 7.8 m up and leaning far out
    n = 6 if b.lod else n; u = np.linspace(-1, 1, 2 * n + 1); a = np.abs(u); F = np.stack([9.0 * u, 2.4 + 7.8 * (1 - a ** 1.15), 27.0 + 8.5 * (1 - a) ** 1.2], 1); K = np.stack([8.2 * u, 2.4 + 12.5 * (1 - a ** 1.6), 22.5 + 1.5 * (1 - a)], 1); s, c = np.sin(phi), np.cos(phi); P = np.stack([F + (K - F) * t + [0, 1.1 * np.sin(np.pi * t), 0] * (1 - a)[:, None] for t in np.linspace(0, 1, 5)]); Q = np.stack([P[..., 2] * s + P[..., 0] * c, P[..., 1], P[..., 2] * c - P[..., 0] * s], -1); b.grid(Q, MARBLE, W); b.grid(Q - [0, .3, 0], MARBLE, np.array(W) * .75, flip=True)
@lm('lotus_temple', 'Lotus Temple', 4200)
def lotus(b):
    S = Site(2971.9, 6546.3, 0); W = (.80, .79, .76); off = np.radians(90 - (-4)); st = 2 * np.pi / 9
    b.lathe([(56, 0), (56, .5), (37, .5)], 72, CONC, (.50, .33, .27), smooth=False); b.lathe([(37, .5), (37, 2.4), (.1, 2.4)], 72, CONC, (.52, .47, .42), smooth=False); b.prism(ngon(17.5, 36), 2.4, 14, GLASS, top=False)
    for k in range(9):
        a = off + k * st
        # entrance leaves: a pair opening outwards over every doorway
        hood(b, a, W)
        leaf(b, a + st / 2, lambda v: 25.4 + 2.6 * np.sin(np.pi * v * .9) - 9.0 * v ** 2.0, lambda v: 2.4 + 20.8 * v ** .97, lambda v: 7.9 * np.where(v < .40, .16 + .84 * np.sin(np.minimum(v / .40, 1) * np.pi / 2), 1 - (np.maximum(v - .40, 0) / .60) ** 1.45) + .03, MARBLE, W, nv=15, fold=.26)
        leaf(b, a, lambda v: 18.8 + 3.4 * np.sin(np.pi * v * .85) - 14.8 * v ** 2.3, lambda v: 3 + 31.3 * v ** .95, lambda v: 7.4 * np.where(v < .45, .45 + .55 * np.sin(np.minimum(v / .45, 1) * np.pi / 2), 1 - (np.maximum(v - .45, 0) / .55) ** 1.5) + .03, MARBLE, W, nv=15, fold=.22)
        with b.at(0, 0, 0, np.degrees(a)): stairs(b, 9, 2, 7, 0, .5, 36.5, CONC, (.52, .47, .42), 5)
        w = a + st / 2; t = np.linspace(-1, 1, 13); O = np.r_[[(np.sin(w + q * .30) * 38.5, np.cos(w + q * .30) * 38.5) for q in t], [(np.sin(w + q * .29) * (53 - 5 * q * q), np.cos(w + q * .29) * (53 - 5 * q * q)) for q in t[::-1]]]; b.prism(grow(O, .6), 0, .95, MARBLE, (.62, .58, .54), [O]); b.prism(O, .6, .8, WATER, (.035, .24, .26), wall=False)
    b.lathe([(37, 2.4), (37, 3.35), (36.7, 3.35), (36.7, 2.4)], 72, CONC, (.60, .57, .53), smooth=False); b.lathe([(5.5, 27), (3.0, 31), (.1, 32)], 18, GLASS); b.solids += [S.world(ngon(37, 36))]; return S
def mausoleum(b, S, w, ch, y0, h, iw, ih, dr, dh, drum, mat, col, corner, prof=PERS, trim=MARBLE, dmat=MARBLE, piers=1.2): # square tomb with chamfered corners, tall iwan on each side
    R = cham(w / 2, ch); b.prism(R, y0, y0 + h, mat, col); b.prism(grow(R, .3), y0 + h - .8, y0 + h - .2, trim); T = np.array(col) * .55; bw = (w - 2 * ch - iw * 1.45) / 2
    for f in range(4):
        with b.at(0, 0, 0, f * 90):
            z = w / 2; panel(b, iw * 1.45, ih, iw, ih * .52, ih * .27, iw * .36, mat, col, 0, y0, z + 1.1, back=mat, bcol=np.array(col) * .8, n=14); b.box(iw * 1.45, ih, 1.6, 0, y0, z - 1.6, mat, col); panel(b, iw * .96, ih * .72, iw * .42, ih * .20, ih * .11, .9, mat, col, 0, y0, z + 1.12 - iw * .34, back=DARK, n=8)
            A = arch(iw, ih * .27, 14) + [0, ih * .52]; q = lambda k, zz: np.c_[A[:, 0] * k, y0 + ih * .52 + (A[:, 1] - ih * .52) * k, np.full(len(A), zz)]; b.grid(np.stack([q(1.0, z + 1.15), q(1.08, z + 1.15)]), trim); [b.box(.35, ih, .12, s * iw * .70, y0, z + 1.12, trim) for s in (-1, 1)]; b.box(iw * 1.45, .4, .12, 0, y0 + ih * .90, z + 1.12, trim); [b.cyl(.32, ih + 2.6, s * iw * .72, y0, z + 1.0, trim, None, 6, .22) for s in (-1, 1)]
            for s in (-1, 1):
                X = s * (iw * .725 + bw / 2)
                for k in range(2): panel(b, bw * .92, h * .44, bw * .56, h * .20, h * .11, .06 if b.lod else 1.0, mat, col, X, y0 + h * (.02 + .47 * k), z + .08, back=mat, bcol=T, n=8); b.lod or b.box(bw * .3, h * .16, .1, X, y0 + h * (.05 + .47 * k), z - .84, DARK)
            with b.at(0, 0, 0, 45): c = (w - ch) / np.sqrt(2); [panel(b, ch * 1.3, h * .44, ch * .8, h * .20, h * .11, .06 if b.lod else .9, mat, col, 0, y0 + h * (.02 + .47 * k), c + .08, back=mat, bcol=T, n=8) for k in range(2)]
    corner(b, y0 + h); b.lathe([(dr, y0 + h), (dr, y0 + h + drum), (dr * 1.07, y0 + h + drum + .3), (dr * 1.07, y0 + h + drum + .9), (dr, y0 + h + drum + 1)], 40, mat, col); n = 16
    for i in range(n if not b.lod else 0):
        with b.at(0, y0 + h, 0, i * 360 / n): panel(b, dr * .36, drum * .82, dr * .22, drum * .4, drum * .2, .02, trim, None, 0, drum * .08, dr * 1.0 + .06, back=mat, bcol=T, n=6)
    dome(b, dr * .98, y0 + h + drum + 1, prof, dmat, None, 0, 0, 40, dh)
def arcade(b, R, h, bay, mat, col, y=0, rec=1.2, aw=.62, back=None, par=0): # terrace whose faces are rows of arched cells
    b.prism(R, y, y + h, mat, col); b.prism(grow(R, .35), y + h - .5, y + h, mat, col)
    for l in edges(b, R, bay * .8):
        n = max(1, int(l / bay)); w = l / n; [panel(b, w * .92, h * .86, w * aw, h * .42, h * .24, rec if not b.lod else 0, mat, col, w * (i + .5), y, rec + .02 if not b.lod else .06, back=DARK if back is None else back, n=6 if not b.lod else 4) for i in range(n)]
@lm('humayun_tomb', "Humayun's Tomb", 4200)
def humayun(b):
    S = Site(2108.1, 2136.2, 2.3); c = (.42, .165, .095); g, = ids('part', 'b1523f77'); b.prism(sq(98.5, 96.5), 0, 1.2, RED, c); R = cham(46.6, 4); arcade(b, grow(R, -1.2), 6.6, 5.3, RED, c, 0, 1.2); b.prism(R, 6.4, 6.9, RED, c)
    for l in edges(b, R, 2): b.box(l, .8, .2, l / 2, 6.9, -.3, RED, c)
    for f in range(4):
        with b.at(0, 0, 0, f * 90): b.box(7, 6.9, 5, 0, 0, 47.6, RED, c); panel(b, 7, 6.9, 3.4, 3.2, 1.6, 2, RED, c, 0, 0, 50.2, back=DARK)
    def corner(b, y):
        for x in (-1, 1):
            for z in (-1, 1): chhatri(b, 3.4, 4.2, x * 17.6, y, z * 17.6, 8, RED, c, MARBLE, None, PERS, .95); chhatri(b, 1.3, 2.4, x * 10.5, y + 4, z * 21.8, 4, RED, c, MARBLE); chhatri(b, 1.3, 2.4, x * 21.8, y + 4, z * 10.5, 4, RED, c, MARBLE)
    mausoleum(b, S, 47, 5.2, 6.9, 15.2, 11.5, 19.6, 10.4, 1.02, 7.2, RED, c, corner); b.solids.append(S.world(sq(98, 96))); return S
@lm('safdarjung_tomb', "Safdarjung's Tomb", 3000)
def safdarjung(b):
    S = Site(-1800.7, 2658.3, 94.2); c = (.46, .22, .14); b.prism(sq(54.8, 54.1), 0, .5, RED, c); arcade(b, sq(33.6), 3.6, 3.7, RED, c, .5, .8); [b.box(a, .7, .2, x, 4.1, z, RED, c) for a, x, z in ((33.6, 0, 16.6), (33.6, 0, -16.6))]
    for f in range(4):
        with b.at(0, 0, 0, f * 90): stairs(b, 4, 3.6, 5, 0, .5, 16.8, RED, c, 9)
    def corner(b, y):
        for x in (-1, 1):
            for z in (-1, 1): X, Z = x * 10.4, z * 10.4; b.prism(ngon(2.7, 8, X, Z, np.pi / 8), 4.1, y + .2, RED, c); [b.prism(ngon(2.95, 8, X, Z, np.pi / 8), t, t + .4, MARBLE) for t in (8.4, 12.6, y - .2)]; chhatri(b, 2.0, 3.0, X, y + .2, Z, 8, RED, c, MARBLE)
            [chhatri(b, .8, 1.7, x * q, y + 2.2, s * 10.2, 4, RED, c, MARBLE) for q in (3.6,) for s in (-1, 1)]
    mausoleum(b, S, 20.6, 1.2, 4.1, 12.6, 5.6, 14.8, 5.6, 1.08, 3.4, RED, c, corner, ONION); b.solids.append(S.world(sq(34))); return S
def pq_gate(b, w, d, h, aw, ah, bast, c, marble=True): # Purana Qila: double storey red gate between fat rubble bastions
    q = (.40, .31, .22); b.box(w, h, d, 0, 0, 0, RED, c); panel(b, w * .62, h + 1, aw * 1.35, ah * .66, ah * .32, 1.8, RED, c, 0, 0, d / 2 + 1.0, back=RED, bcol=np.array(c) * .8, n=12); panel(b, aw * 1.3, ah * .9, aw * .8, ah * .44, ah * .22, 2, RED, c, 0, 0, d / 2 - .75, back=DARK, n=10); [b.box(1.6, 2.4, 1.6, s * aw * .95, h * .62, d / 2 + 1.5, RED, c, bottom=True) for s in (-1, 1)]; [chhatri(b, .9, 1.9, s * aw * .95, h * .62 + 2.4, d / 2 + 1.6, 4, RED, c, RED, c) for s in (-1, 1)]
    for s in (-1, 1): X = s * (w / 2 + bast * .72); b.lathe([(bast * 1.12, -1), (bast, h * .45), (bast * .96, h * .96), (bast, h * .97), (bast, h * 1.02)], 22, CREAM, q, X, d * .12); b.disc(bast, X, h * 1.02, d * .12, CREAM, q); [b.box(1.3, 1.6, .7, X + (bast - .4) * np.sin(t), h * 1.02, d * .12 + (bast - .4) * np.cos(t), CREAM, q) for t in np.arange(0, 6.28, .36 if not b.lod else 1.5)]; panel(b, 2.6, 3.4, 1.6, 1.8, .8, .3, RED, c, X, h * .62, d * .12 + bast + .1, back=DARK, n=6)
    with b.at(-w / 2, 0, 0): merlons(b, w, h, d / 2 - .4, RED, c, 1.3, 1.6, .5)
    [chhatri(b, 2.0, 3.2, s * w * .30, h, 0, 8, RED, c, RED if not marble else CREAM, c if not marble else (.45, .40, .33), PERS, .8) for s in (-1, 1)]
@lm('purana_qila', 'Purana Qila', 3600)
def purana(b):
    S = Site(1422, 381, 0); y0 = dem(1422, 381); g, = ids('infra', 'bb75bbf4'); P = np.array(shapely.simplify(shapely.Polygon(ring(g)), 4).exterior.coords); G = [((1190, 109.6), 300, 13, 20), ((1259.3, 426.5), 230, 15, 19), ((1572.2, 639.5), 150, 13, 18)]; P = orient(P, 1); P = np.r_[P, P[:1]]; q = (.38, .29, .205); gp = [shapely.Point(a).buffer(17) for a, *_ in G]; L = shapely.difference(shapely.LineString(P), shapely.union_all(gp)); gy = lambda p: dem(*S.world(p)) - y0
    for l in (L.geoms if L.geom_type != 'LineString' else [L]): p = S.to(np.array(l.coords)); rampart(b, p, 15.5, [gy(v) for v in p], CREAM, q, 52, 7.5, 4, S, kiosk=0)
    for (x, z), ax, w, h in G:
        e = min((shapely.LineString([P[i], P[i + 1]]) for i in range(len(P) - 1) if np.hypot(*(P[i + 1] - P[i])) > 8), key=lambda s: s.distance(shapely.Point(x, z))); e = np.diff(np.array(e.coords), axis=0)[0]; n = np.array([-e[1], e[0]]) / np.hypot(*e); ax = np.degrees(np.arctan2(n[0], n[1])); u, v = S.to((x, z))
        with b.at(u, gy((u, v)), v, ax): pq_gate(b, w + 2, 14, h, 6.4, 13.5, 6.4, (.42, .19, .12)); 
        s, k = np.sin(np.radians(ax)), np.cos(np.radians(ax)); b.solids.append(np.array([(x + a * k + c * s, z - a * s + c * k) for a, c in sq(w + 22, 14)]))
    m, = ids('bld', '1ca2dd1c'); T = Site(m.centroid.x, m.centroid.y, 90); u, v = S.to((T.x, T.z)) # Qila-i-Kuhna mosque
    with b.at(u, gy((u, v)), v, 89.4): c = (.44, .22, .14); b.box(51, 13, 15, 0, 0, 0, RED, c); [panel(b, w, h, w * .68, h * .42, h * .24, 2, RED, c, x, 0, 8.4, back=DARK, n=10) for x, w, h in ((0, 11, 17), (-10, 8.4, 13.4), (10, 8.4, 13.4), (-20, 9, 12.4), (20, 9, 12.4))]; b.box(11, 17, 1.2, 0, 0, 7.4, RED, c); dome(b, 7, 14.2, PERS, CREAM, (.44, .36, .28), 0, 0, 28, .85); b.lathe([(7.2, 13), (7.2, 14.2)], 28, RED, c)
    t = S.to((1498, 398)); y = gy(t); c = (.42, .18, .11) # Sher Mandal
    b.prism(ngon(6.6, 8, *t, np.pi / 8), y - .5, y + 11, RED, c); [b.prism(ngon(6.9, 8, *t, np.pi / 8), y + k, y + k + .4, RED, c) for k in (5.3, 10.8)]; chhatri(b, 3.2, 4, t[0], y + 11.2, t[1], 8, RED, c, CREAM, (.45, .38, .3)); b.solids.append(S.world(ngon(7, 8, *t))); b.solids.append(T.world(sq(51, 16))); return S
def shikhara(b, w, h, x, y, z, mat, col, n=12, lob=1): # curvilinear temple spire on a stepped square plan
    n = n if not b.lod else 5; pl = np.array([(-1, -.45), (-.76, -.45), (-.76, -.76), (-.45, -.76), (-.45, -1), (.45, -1), (.45, -.76), (.76, -.76), (.76, -.45), (1, -.45), (1, .45), (.76, .45), (.76, .76), (.45, .76), (.45, 1), (-.45, 1), (-.45, .76), (-.76, .76), (-.76, .45), (-1, .45)]) if not b.lod else np.array([(-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9)])
    for i in range(n):
        t = i / n; k = w / 2 * (1 - t ** 1.7 * .78); y0, y1 = y + h * t, y + h * (i + 1) / n; b.prism(pl * k + [x, z], y0, y1 - h / n * .22, mat, col, top=True); b.prism(pl * k * 1.05 + [x, z], y1 - h / n * .22, y1, mat, np.array(col) * 1.1)
    r = w * .16; b.lathe([(r * .7, y + h), (r * 1.25, y + h + r * .35), (r * 1.25, y + h + r * .7), (r * .6, y + h + r)], 16, mat, col, x, z, rib=.12, ribn=12); b.lathe([(r * .3, y + h + r), (r * .55, y + h + r * 1.5), (r * .2, y + h + r * 2), (r * .3, y + h + r * 2.3), (.02, y + h + r * 3.2)], 8, GOLD, None, x, z)
@lm('akshardham', 'Swaminarayan Akshardham', 4600)
def akshardham(b):
    g, = ids('bld', '4ca4bc14'); S = Site(4678.3, -45.7, 30.4); R = S.to(ring(g)); c = (.60, .33, .235); m = (.70, .60, .52); b.prism(grow(R, 9), 0, 1.0, CREAM, c); b.prism(grow(R, 2.6), 1.0, 2.2, CREAM, c); b.prism(grow(R, 1.6), 2.2, 4.4, CREAM, np.array(c) * .85); b.prism(grow(R, 2.4), 4.4, 5.0, CREAM, c)
    for l in edges(b, grow(R, 1.6), 3): # elephant plinth as rhythm of bosses
        n = int(l / 2.2) if not b.lod else 0; [b.lathe([(.02, 2.5), (.55, 2.7), (.62, 3.3), (.45, 3.9), (.02, 4.1)], 7, CREAM, c, l * (i + .5) / n, .15) for i in range(n)]
    b.prism(R, 5, 13.8, CREAM, np.array(c) * .75); b.prism(grow(R, -4), 13.8, 19, CREAM, c)
    for l in edges(b, R, 2.5):
        n = max(1, int(l / 2.9)); w = l / n
        for i in range(n): x = w * (i + .5); b.quad((x - w * .34, 5.2, .06), (x + w * .34, 5.2, .06), (x + w * .34, 11.8, .06), (x - w * .34, 11.8, .06), DARK, (.07, .035, .025)); b.lod or panel(b, w * .7, 2.6, w * .62, .2, 1.2, .1, CREAM, c, x, 9.8, .5, back=None, kind='cusp', n=8)
        for i in range(n + 1): b.lathe([(.55, 5), (.38, 5.8), (.42, 7.6), (.33, 9.5), (.72, 12.2)], 6 if not b.lod else 8, CREAM, c, w * i, .75)
        b.box(l + .8, .5, 1.7, l / 2, 12.2, .8, CREAM, c, bottom=True); b.box(l + 1.6, .35, 2.4, l / 2, 12.9, 1.0, CREAM, np.array(c) * 1.1, bottom=True); n2 = max(1, int(l / 2.4)); [b.lathe([(.7, 13.3), (.72, 13.8), (.12, 14.7), (.02, 15.4)], 6, CREAM, c, l * (i + .5) / n2, .9) for i in range(n2)]
    # nine domes: great one in the middle, eight around, small spires between them
    b.prism(ngon(13.5, 16), 19, 22, CREAM, c); b.lathe([(11.6, 22), (11.6, 25), (12.2, 25.3), (12.2, 26), (11.4, 26.2)], 40, CREAM, c); dome(b, 11.2, 26, [(p, q * .92) for p, q in PERS], CREAM, m, 0, 0, 48, .98)
    for i in range(24 if not b.lod else 8): a = i / (24 if not b.lod else 8) * 2 * np.pi; b.cyl(.35, 3, 11.9 * np.sin(a), 22, 11.9 * np.cos(a), CREAM, c, 6, cap=False)
    for i in range(8):
        a = i * np.pi / 4; r = 21 if i % 2 == 0 else 24; x, z = r * np.sin(a), r * np.cos(a); q = 5.4 if i % 2 == 0 else 4.6; b.prism(ngon(q * 1.15, 12, x, z), 17, 20.5, CREAM, c); b.lathe([(q, 20.5), (q, 22.3), (q * 1.08, 22.5), (q * 1.08, 23)], 24, CREAM, c, x, z); dome(b, q * .96, 23, PERS, CREAM, m, x, z, 24, .95)
    for i in range(16): a = (i + .5) * np.pi / 8; r = 27 if i % 4 in (1, 2) else 17; shikhara(b, 3.2, 6.8, r * np.sin(a), 16 if r > 20 else 20, r * np.cos(a), CREAM, c, 6)
    for f in range(4):
        with b.at(0, 0, 0, f * 90): stairs(b, 9, 5, 8, 0, 0, max(R[:, 1]) - 1, CREAM, c, 11); [shikhara(b, 4.4, 9, s * 7.2, 13.5, max(R[:, 1]) - 7, CREAM, c, 8) for s in (-1, 1)]; chhatri(b, 3.4, 4.6, 0, 13.4, max(R[:, 1]) - 4.5, 8, CREAM, c, CREAM, m, PERS)
    b.solids.append(S.world(grow(R, 2.4))); return S
CPC = (-1003, -2133); CPB = '5f6574a0 05756e18 e882e170 9a6513c5 31ffef3b 8db4cda4 7d7eac3e 5d8c2cd5 f3580dd5 b91d6b52 cb3071cd e28627b4 53ada15a 2fbc4b2a 359abf99 8b582c42 0775052d'.split()
[lm('connaught_place' + '_' * (q > 0) + 'bcd'[q - 1] * (q > 0), 'Connaught Place', 3000)(lambda b, q=q: connaught(b, q)) for q in range(4)]
def connaught(b, part): # white colonnaded blocks of the inner and outer circle, a quarter at a time
    S = Site(*CPC, 0); w = (.72, .70, .65); y0 = dem(*CPC)
    for g in ids('bld', *CPB):
        if (g.centroid.x > CPC[0]) + 2 * (g.centroid.y > CPC[1]) != part: continue
        g = shapely.simplify(max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g, 1.4); R = S.to(ring(g)); c = g.centroid; gy = dem(c.x, c.y) - y0; D_ = 3.6
        with b.at(0, gy, 0):
            I = grow(R, -D_); b.prism(I, 0, 9.4, PLASTER, w); b.prism(R, 8.0, 10.3, PLASTER, w); b.prism(R, 7.95, 8.0, PLASTER, (.4, .38, .34)); b.prism(grow(R, .45), 9.9, 10.35, PLASTER, w); b.prism(grow(R, -.1), 10.3, 11.3, PLASTER, w, [grow(R, -.55)]); b.prism(R, 0, .35, CONC, (.42, .30, .26)); I2 = grow(R, -9); len(I2) > 2 and shapely.Polygon(I2).area > 60 and b.prism(I2, 10.3, 13.2, PLASTER, (.60, .57, .52))
            for l in edges(b, R, 3.2):
                M0 = b.M[:3, 2]; mid = (b.M @ [l / 2, 0, 0, 1])[[0, 2]]; rad = mid / np.hypot(*mid); f = abs(np.dot(rad, M0[[0, 2]])); n = max(1, int(round(l / (4.3 if f > .5 else 6.5))))
                for i in range(n):
                    x = l * (i + .5) / n; b.cyl(.44, 7.15, x, .35, -.75, PLASTER, w, 7, .37, cap=False) if not b.lod else b.box(.75, 7.2, .75, x, .35, -.75, PLASTER, w, top=False); b.lod or b.box(1.15, .45, 1.15, x, 7.5, -.75, PLASTER, w, bottom=True)
                    b.quad((x - 1.45, .35, -D_ + .06), (x + 1.45, .35, -D_ + .06), (x + 1.45, 3.5, -D_ + .06), (x - 1.45, 3.5, -D_ + .06), GLASS, [(.10, .09, .08), (.13, .10, .06), (.06, .08, .10)][i % 3]); b.lod or b.box(2.9, .75, .25, x, 3.6, -D_ + .12, PLASTER, top=False, col=[(.30, .05, .04), (.06, .13, .28), (.08, .20, .12), (.45, .32, .06), (.10, .10, .11)][(i * 7 + int(l)) % 5]); b.quad((x - .8, 5.0, -D_ + .06), (x + .8, 5.0, -D_ + .06), (x + .8, 7.0, -D_ + .06), (x - .8, 7.0, -D_ + .06), DARK, (.06, .07, .08))
            b.solids.append(S.world(I))
    if part: return S
    # Central Park: lawn rings, the great flag
    b.lathe([(62, .0), (62, .35), (.1, .35)], 64, GRASS, None, 0, 0, smooth=False); b.lathe([(64, 0), (64, .4), (62, .4)], 64, CONC, smooth=False); b.lathe([(20, .35), (20, .6), (.1, .6)], 48, CONC, (.46, .32, .26), smooth=False); b.cyl(.45, 63, 0, .6, -30, STEEL, (.6, .6, .6), 12, .18)
    for q in (0, 1):
        for k, c in enumerate(((.75, .28, .03), (.78, .78, .76), (.02, .22, .06))): y = 57 - k * 6; X = np.linspace(0, 27, 10); Z = -30 + np.sin(X * .5) * .9; P = np.stack([np.c_[X, np.full(10, y), Z], np.c_[X, np.full(10, y + 6), Z]]); b.grid(P, PLASTER, c, flip=bool(q))
    return S
@lm('hanuman', 'Hanuman statue, Jhandewalan', 3600)
def hanuman(b): # 33 m figure from a smooth blend of ellipsoids and capsules
    from skimage.measure import marching_cubes; import fast_simplification
    S = Site(-3143, -3487, 70); s = .30 if not b.lod else .55; X, Y, Z = np.meshgrid(np.arange(-9, 9, s), np.arange(-.6, 31, s), np.arange(-6, 6.6, s), indexing='ij'); f = np.full(X.shape, 9.); mat = np.zeros(X.shape + (3,)); org = np.array((.55, .115, .03)); gold = np.array((.62, .40, .10)); red = np.array((.45, .03, .03))
    def add(d, c, k=.7):
        nonlocal f, mat; h = np.clip(.5 + .5 * (f - d) / k, 0, 1); mat = mat * (1 - h[..., None]) + np.asarray(c) * h[..., None]; f = f * (1 - h) + d * h - k * h * (1 - h)
    def ell(x, y, z, a, c, e, col, k=.7): q = np.sqrt(((X - x) / a) ** 2 + ((Y - y) / c) ** 2 + ((Z - z) / e) ** 2); add((q - 1) * min(a, c, e), col, k)
    def cap(p, q, r0, r1, col, k=.6): p, q = np.array(p, float), np.array(q, float); d = q - p; t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1] + (Z - p[2]) * d[2]) / (d @ d), 0, 1); add(np.sqrt((X - p[0] - d[0] * t) ** 2 + (Y - p[1] - d[1] * t) ** 2 + (Z - p[2] - d[2] * t) ** 2) - (r0 + (r1 - r0) * t), col, k)
    for q in (-1, 1): cap((q * 2.0, 9.6, 0), (q * 2.2, 5.0, .4), 1.75, 1.25, org); cap((q * 2.2, 5.0, .4), (q * 2.3, 1.0, 0), 1.3, .85, org); ell(q * 2.4, .5, 1.0, 1.05, .7, 1.9, org); ell(q * 2.3, 1.5, 0, 1.15, .35, 1.15, gold, .15); cap((q * 3.6, 19.4, 0), (q * 5.3, 15.6, .3), 1.25, 1.0, org); cap((q * 5.3, 15.6, .3), (q * 1.5, 16.8, 3.1), 1.0, .62, org); ell(q * 1.0, 16.9, 3.3, .8, .75, .6, org); ell(q * 4.5, 17.5, .15, 1.25, .35, 1.25, gold, .15); ell(q * 1.9, 24.0, .2, .3, .8, .7, org); ell(q * 1.95, 23.0, .2, .3, .45, .3, gold, .1)
    ell(0, 10.0, 0, 3.4, 2.5, 2.3, red); ell(0, 8.2, .7, 1.5, 2.6, 1.7, red); ell(0, 13.6, 0, 2.5, 3.0, 1.8, org); ell(0, 17.4, .1, 3.7, 3.2, 2.2, org); ell(0, 11.8, 0, 2.95, .45, 2.2, gold, .15); ell(0, 20.6, .2, 1.4, 1.4, 1.3, org); ell(0, 23.4, .3, 1.75, 2.1, 1.75, org); ell(0, 22.6, 1.7, 1.05, .85, .85, org, .5); ell(0, 25.2, .1, 1.9, .5, 1.8, gold, .2); cap((0, 25.3, 0), (0, 28.8, 0), 1.55, .25, gold, .4); ell(0, 29.3, 0, .4, .6, .4, gold, .2); ell(0, 19.9, .7, 2.3, .4, 1.9, gold, .2)
    pts = [(0, 9.0, -1.8), (2.4, 7.4, -3.2), (5.4, 9.6, -3.4), (6.6, 14.4, -3.0), (6.0, 19.4, -2.6), (7.0, 22.6, -2.4)]; [cap(pts[i], pts[i + 1], .55, .5, org, .3) for i in range(5)]; cap((6.4, .4, 1.0), (6.2, 10.0, .8), .28, .28, gold, .1); ell(6.4, 1.6, 1.0, 1.35, 1.5, 1.35, gold, .2)
    V, T, _, _ = marching_cubes(f, 0); C = np.clip(np.rint(V).astype(int), 0, np.array(f.shape) - 1); V2, T2 = fast_simplification.simplify(V.astype(np.float32), T.astype(np.int64), target_count=11000 if not b.lod else 2200); C = np.clip(np.rint(V2).astype(int), 0, np.array(f.shape) - 1); col = mat[C[:, 0], C[:, 1], C[:, 2]]; W = V2 * s + [-9, -.6, -6]; g = np.stack(np.gradient(f), -1)[C[:, 0], C[:, 1], C[:, 2]]; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    P = W[T2]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fl = (n * g[T2].mean(1)).sum(1) < 0; T2[fl] = T2[fl][:, ::-1]
    with b.at(0, 3.6, 0): b.tri(W[T2], PLASTER, col[T2].mean(1), g[T2])
    c = (.50, .16, .07); b.box(17, 3.6, 13.5, 0, 0, 0, PLASTER, (.62, .30, .16)); b.box(18, .4, 14.5, 0, 3.3, 0, PLASTER, (.70, .55, .2)); panel(b, 7, 3.3, 4.2, 1.4, 1.3, 1.2, PLASTER, (.68, .10, .05), 0, 0, 7.0, back=DARK); b.solids.append(S.world(sq(17, 13.5))); return S
@lm('signature_bridge', 'Signature Bridge', 8200)
def signature(b): # 154 m steel pylon bent like joined hands, leaning away from the 251 m main span
    a = np.degrees(np.arctan2(-np.cos(np.radians(17.9)), -np.sin(np.radians(17.9)))); x0 = 250; S = Site(x0, -10257.9 + (x0 - 215.4) * .3229, a); dk = 6.6; st = (.52, .53, .53) # +z points along the main span towards the west
    path = [(0, 0, 18.4, 5.6, 7.5), (0, dk, 18.2, 5.4, 7.2), (-13, 40, 13.2, 5.2, 6.6), (-24, 74, 6.4, 5.0, 6.4), (-26, 96, 3.6, 4.6, 6.0), (-24, 125, 3.3, 4.2, 5.4), (-20.5, 154, 3.1, 3.8, 4.4)]
    for q in (-1, 1):
        for (z0, y0, x0_, w0, d0), (z1, y1, x1, w1, d1) in zip(path[:-1], path[1:]):
            L = lambda z, y, x, w, d: np.array([(q * x - w / 2, y, z + d / 2), (q * x + w / 2, y, z + d / 2), (q * x + w / 2, y, z - d / 2), (q * x - w / 2, y, z - d / 2)]); A, C = L(z0, y0, x0_, w0, d0), L(z1, y1, x1, w1, d1); m = 1 if b.lod else 3
            for i in range(m):
                P, Q = A + (C - A) * i / m, A + (C - A) * (i + 1) / m; [b.quad(P[k], P[(k + 1) % 4], Q[(k + 1) % 4], Q[k], STEEL, st) for k in range(4)]
                if not b.lod: E = (Q - Q.mean(0)) * 1.012 + Q.mean(0); F = E - [0, .35, 0]; [b.quad(F[k], F[(k + 1) % 4], E[(k + 1) % 4], E[k], STEEL, (.42, .43, .43)) for k in range(4)]
        b.solids.append(S.world(sq(6.5, 8.5, q * 18.3, 0)))
    b.box(9.8, .8, 5, 0, 153.6, -20.5, STEEL, st); b.box(9.0, 15, 4.9, 0, 138.5, -22.2, GLASS); [b.box(9.4, .5, 5.3, 0, 138.5 + 3 * i, -22.2 + (i - 2.5) * .35, STEEL, st) for i in range(6)]; [b.box(8, 2.2, 4, 0, y, z, STEEL, st, bottom=True) for y, z in ((74, -24), (96, -26), (116, -25))]
    for q in (-1, 1):
        for i in range(15): t = i / 14; y = 100 + 48 * t; z = -25.6 + 4.2 * t; b.bar((q * 3.6, y, z), (q * 17.6, dk + .6, 38 + 205 * t), .20 if not b.lod else .3, STEEL, (.62, .62, .60), 4)
        for i in range(4): t = i / 3; b.bar((q * 3.6, 122 + 26 * t, -25 + 3 * t), (q * 17.6, dk + .6, -58 - 11 * i), .34, STEEL, (.62, .62, .60), 4)
        for z0, z1 in ((-100, 262),): b.box(.5, .9, z1 - z0, q * 18.6, dk, (z0 + z1) / 2, STEEL, (.35, .36, .37)); b.box(1.2, 2.2, z1 - z0, q * 17.6, dk - 2.6, (z0 + z1) / 2, STEEL, (.36, .36, .36), bottom=True)
    return S
LINE = (.86, .72, .10)
def metro_station(b, ent=True): # elevated station: rail level 11.5 m, two side platforms, concourse below, folded steel roof. Trains run along z
    c = (.58, .57, .54); L = 142; ry = 11.5; bl = (.02, .10, .34)
    for i in range(9 if not b.lod else 5): z = -L / 2 + 6 + (L - 12) * i / (8 if not b.lod else 4); b.box(2.2, 5, 2.4, 0, 0, z, CONC, c); b.box(20, 1.2, 2.2, 0, 4.8, z, CONC, c, bottom=True, taper=0)
    b.box(20.5, .5, L * .62, 0, 6.0, 0, CONC, c, bottom=True); b.box(20, 3.6, L * .60, 0, 6.5, 0, GLASS, (.10, .14, .16)); [b.box(.18, 3.6, .25, s * 10.05, 6.5, z, STEEL) for s in (-1, 1) for z in np.arange(-L * .3, L * .3, 3 if not b.lod else 9)]; b.box(21.4, .9, L, 0, 10.1, 0, CONC, c, bottom=True)
    for s in (-1, 1):
        b.box(4.8, 1.05, L, s * 7.6, 11.0, 0, CONC, (.50, .48, .45)); b.box(.35, .02, L, s * 5.5, 12.06, 0, PLASTER, (.75, .55, .04)); b.box(.16, 1.5, L, s * 10.1, 12, 0, CONC, c); b.box(.10, 1.1, L, s * 10.1, 13.5, 0, GLASS, (.16, .22, .25)); b.box(.12, .9, L * .5, s * 10.28, 10.2, 0, PLASTER, bl) # line colour band
        for z in np.arange(-L / 2 + 4, L / 2, 11.5 if not b.lod else 34): b.bar((s * 9.9, 12, z), (s * 9.9, 17.0, z), .32, STEEL, (.62, .63, .64)); b.bar((s * 9.9, 16.4, z), (s * 3.4, 19.4, z), .24, STEEL, (.62, .63, .64))
        if not b.lod: [b.box(.12, 1.6, 4.2, s * 9.8, 12.6 + 1.0, z, PLASTER, bl) for z in (-42, 0, 42)]; [b.box(.5, .45, 2.2, s * 8.6, 12.05, z, STEEL) for z in np.arange(-60, 61, 17)]
        # entrances: enclosed stairs coming down to the footpath
        for e in ((-1, 1) if ent else ()): z = e * L * .20; b.box(4.2, 3.2, 9, s * 13.8, 0, z + e * 4, CONC, c); b.quad(*[(s * 13.8 - 1.6 * e, 0, z + e * 8.56), (s * 13.8 + 1.6 * e, 0, z + e * 8.56), (s * 13.8 + 1.6 * e, 2.6, z + e * 8.56), (s * 13.8 - 1.6 * e, 2.6, z + e * 8.56)], DARK); b.box(4.6, .3, 9.6, s * 13.8, 3.2, z + e * 4, STEEL); b.box(4.0, 1.0, .2, s * 13.8, 3.5, z + e * 8.7, PLASTER, bl); b.box(4.2, 7.2, 4.4, s * 12.3, 2.4, z - e * 1.6, GLASS, (.10, .14, .16)); b.box(4.6, .3, 5, s * 12.3, 9.6, z - e * 1.6, STEEL)
    x = np.linspace(-1, 1, 13 if not b.lod else 7); P = np.array([(q * 11.6, 17.2 + 3.4 * (1 - q * q)) for q in x]); lo = lambda z, d=0: np.c_[P[:, 0], P[:, 1] - d, np.full(len(P), z)]; b.grid(np.stack([lo(L / 2 + 2), lo(-L / 2 - 2)]), STEEL, (.60, .62, .63)); b.grid(np.stack([lo(L / 2 + 2, .22), lo(-L / 2 - 2, .22)]), STEEL, (.40, .41, .42), flip=True); [b.grid(np.stack([lo(e * (L / 2 + 2), .22), lo(e * (L / 2 + 2))]), STEEL, None, flip=e < 0) for e in (1, -1)]; [b.box(.08, .16, .08, 0, 0, 0) for _ in ()]
    b.solids += [sq(2.2, 2.4, 0, z) for z in np.linspace(-L / 2 + 6, L / 2 - 6, 9)] + [sq(4.4, 11, s * 13.4, e * (L * .20 + 2.5)) for s in (-1, 1) for e in (-1, 1)]
def metro_train(b, cars=6): # broad gauge stock, 3.2 m wide, rail level at 0, front towards +z. The stripe is LINE and gets the line's colour at run time
    c = (.55, .56, .58); Lc = 21.6; pit = 22.3
    for k in range(cars):
        z0 = (cars / 2 - .5 - k) * pit; end = 1 if k == 0 else -1 if k == cars - 1 else 0; prof = [(-1.45, 1.05), (-1.6, 1.5), (-1.6, 3.0), (-1.5, 3.55), (-1.1, 3.95), (0, 4.08), (1.1, 3.95), (1.5, 3.55), (1.6, 3.0), (1.6, 1.5), (1.45, 1.05)]; zs = [(-Lc / 2, 1), (Lc / 2, 1)]
        if end: zs = [(-Lc / 2, 1), (Lc / 2 - 1.6, 1), (Lc / 2 - .5, .94), (Lc / 2 + .1, .82)]; zs = zs if end > 0 else [(-z, s) for z, s in zs[::-1]]
        rows = [np.array([(x * s, 1.05 + (y - 1.05) * (s * .5 + .5), z0 + z) for x, y in prof]) for z, s in zs]; G = np.stack(rows); b.grid(G, STEEL, c, flip=False)
        for r, e in ((rows[0], -1), (rows[-1], 1)): m = r.mean(0); b.tri([(m, r[i], r[(i + 1) % len(r)])[::1 if e < 0 else -1] for i in range(len(r))], STEEL, (.10, .11, .12) if (end == 0 or e != end) else c)
        b.box(2.9, .1, Lc - .4, 0, 1.0, z0, DARK, bottom=True); lc = Lc - (3.4 if end else 1.0); zc = z0 - end * 1.0
        for s in (-1, 1):
            b.quad(*[(s * 1.612, 2.05, zc + s * lc / 2), (s * 1.612, 2.05, zc - s * lc / 2), (s * 1.612, 2.95, zc - s * lc / 2), (s * 1.612, 2.95, zc + s * lc / 2)], GLASS, (.03, .04, .05)); b.quad(*[(s * 1.615, 1.55, z0 + s * Lc / 2 * .97), (s * 1.615, 1.55, z0 - s * Lc / 2 * .97), (s * 1.615, 1.85, z0 - s * Lc / 2 * .97), (s * 1.615, 1.85, z0 + s * Lc / 2 * .97)], PLASTER, LINE)
            for i in range(4): z = zc + lc * ((i + .5) / 4 - .5); b.box(.05, 2.05, 1.45, s * 1.61, 1.12, z, STEEL, (.62, .63, .65)); [b.quad(*[(s * 1.645, 1.95, z + s * (q + .27)), (s * 1.645, 1.95, z + s * (q - .27)), (s * 1.645, 2.9, z + s * (q - .27)), (s * 1.645, 2.9, z + s * (q + .27))], GLASS, (.02, .03, .04)) for q in (-.35, .35)]
        for z in (-7.2, 7.2):
            b.box(2.5, .55, 3.3, 0, .35, z0 + z, DARK); b.lod or [b.lathe([(.43, -.07), (.43, .07)], 10, STEEL, (.2, .2, .2)) for _ in ()]; b.lod or [b.box(.14, .8, .8, s * .85, 0, z0 + z + q, STEEL, (.16, .16, .17)) for s in (-1, 1) for q in (-1.15, 1.15)]
        [b.box(1.7, .32, 3.6, 0, 4.0, z0 + z, STEEL, (.40, .41, .42)) for z in (-5, 5)]
        if end: z = z0 + end * (Lc / 2 + .02); sg = end; b.quad(*[(-1.05 * sg, 2.1, z), (1.05 * sg, 2.1, z), (.98 * sg, 3.35, z + .0), (-.98 * sg, 3.35, z)], GLASS, (.02, .025, .03)); b.box(2.3, .28, .1, 0, 1.6, z, PLASTER, LINE); [b.box(.34, .2, .12, x, 1.25, z, PLASTER, (.95, .93, .85)) for x in (-.9, .9)]; b.box(1.3, .3, .06, 0, 3.42, z - end * .1, GOLD, (.9, .4, .02))
def stations(): # elevated stations with the direction of their track and the line colour
    I = Transformer.from_crs(32643, 4326, always_xy=True); rail = con.sql(f"select class, level_rules, name, st_aswkb(geometry) from '{D}seg.parquet' where subtype='rail' and class in ('subway','light_rail','monorail')").fetchall(); el = [(n or '', loc(wkb.loads(bytes(g)))) for c, lv, n, g in rail if any((r['value'] or 0) > 0 for r in lv or [])]; T = shapely.STRtree([g for _, g in el]); out = []
    for n, g in con.sql(f"select name, st_aswkb(geometry) from '{D}infra.parquet' where class='subway_station' and name is not null").fetchall():
        p = loc(wkb.loads(bytes(g))).centroid; k = T.query(p, 'dwithin', 45)
        if not len(k): continue
        L = [el[i] for i in k]; L.sort(key=lambda q: q[1].distance(p)); ln = L[0][1]; s = ln.project(p); a, c = ln.interpolate(max(0, s - 20)), ln.interpolate(s + 20); q = ln.interpolate(s); e = np.array([c.x - a.x, c.y - a.y]); l = np.hypot(*e)
        if l < 5 or any(np.hypot(o[1] - q.x, o[2] - q.y) < 170 for o in out): continue
        n1 = np.array([-e[1], e[0]]) / l; o = 0 # centre between the two tracks
        for _, h in L[1:]:
            v = h.interpolate(h.project(shapely.Point(q.x, q.y))); d = np.dot([v.x - q.x, v.y - q.y], n1)
            if 2.5 < abs(d) < 9: o = d / 2; break
        out.append([n.split(' (')[0], round(q.x + n1[0] * o, 1), round(q.y + n1[1] * o, 1), round(float(np.degrees(np.arctan2(e[0], e[1]))), 1), L[0][0]])
    return out
def on_road(S, solids): # which pieces of every station would stand on a carriageway: 1 = in the way
    con.sql('create or replace temp table st as select * from (values ' + ','.join(f'({i},{x},{z})' for i, x, z in [(i, *Transformer.from_crs(32643, 4326, always_xy=True).transform(s[1] + OX, OY - s[2])) for i, s in enumerate(S)]) + ') t(i, lo, la)'); R = con.sql(f"select st.i, r.class, st_aswkb(r.geometry) from '{D}seg.parquet' r join st on st_xmin(r.geometry) < st.lo + .001 and st_xmax(r.geometry) > st.lo - .001 and st_ymin(r.geometry) < st.la + .001 and st_ymax(r.geometry) > st.la - .001 where r.subtype = 'road' and r.class in ('motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service')").fetchall(); W = {'motorway': 7, 'trunk': 6, 'primary': 5.5, 'secondary': 5, 'tertiary': 4, 'service': 2.2}; G = {}
    for i, c, g in R: G.setdefault(i, []).append(loc(wkb.loads(bytes(g))).buffer(W.get(c, 3)))
    out = []
    for i, s in enumerate(S): T = Site(s[1], s[2], s[3]); U_ = shapely.union_all(G.get(i, [shapely.Point(1e9, 0)])); out.append([int(shapely.Polygon(T.world(np.array(q))).intersects(U_)) for q in solids])
    return out
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'famous.py')).read())
def main():
    J = json.load(open(OUT + 'index.json')) if os.path.exists(OUT + 'index.json') else {'lm': {}}; want = sys.argv[1:]
    for id, (name, f, reach) in LM.items():
        if want and id not in want: continue
        L = []; 
        for lod in (0, 1): b = B(lod); S = f(b); L.append(finish(b, 48 if lod == 0 else 24, 16)); lod == 0 and (sol := b.solids)
        tri, kb = pack(OUT + id + '.bin', L, None); P = L[0][0]; w = S.world(P[:, [0, 2]]); pts = shapely.points(w); top = lambda s: round(float(np.percentile(np.r_[P[shapely.contains(s.buffer(.5), pts), 1], 3.], 80)), 1); r = float(np.hypot(P[:, 0], P[:, 2]).max()); sp = [shapely.Polygon(s) for s in sol if len(s) > 2]; sp = [s if s.is_valid else s.buffer(0) for s in sp]; U_ = shapely.union_all(sp); hide = []
        for t in ('bld', 'part'):
            for a in near(t, S.x, S.z, r + 60, 'true', 'id'): 
                g = a[-1] if a[-1].is_valid else a[-1].buffer(0); q = g.representative_point()
                if g.area > 0 and (shapely.intersection(g, U_.buffer(1)).area > .35 * g.area or a[0][:8] in CPB and id.startswith('connaught')): hide.append([round(q.x, 1), round(q.y, 1)])
        if id == 'connaught_place': hide.append([round(v, 1) for v in ids('bld', 'ab2bc8a7')[0].representative_point().coords[0]])
        if id == 'qutub_minar': hide += [[round(v, 1) for v in g.representative_point().coords[0]] for g in ids('bld', 'e5e9175b')]
        if id in ('hanuman', 'safdarjung_tomb'): hide = [[round(v, 1) for v in a[-1].representative_point().coords[0]] for t in ('bld', 'part') for a in near(t, S.x, S.z, 60, 'true', 'id') if a[-1].area > 0 and a[-1].distance(shapely.box(S.x - 14, S.z - 14, S.x + 14, S.z + 14)) < 1]
        if id == 'purana_qila': hide += [[round(v, 1) for v in g.representative_point().coords[0]] for g in ids('bld', '3febe315', '7d37217b', '913ee2c2')]
        if id == 'rashtrapati': hide += [[-2712.7, -97.9]]
        if id == 'red_fort': hide += [[round(v, 1) for v in g.representative_point().coords[0]] for g in ids('bld', '8fae9a14', '95d7f53e', 'd8805303', '5acd104a')]
        J['lm'][id] = dict(name=name, x=S.x, z=S.z, y=round(dem(S.x, S.z), 2), ry=round(float(S.r), 3), r=round(r, 1), h=round(float(P[:, 1].max()), 1), far=reach, solids=[[[round(float(v), 1) for v in p] for p in s.simplify(.3).exterior.coords[:-1]] for s in sp if s.geom_type == 'Polygon'], tops=[top(s) for s in sp if s.geom_type == 'Polygon'], hide=hide + HIDE.get(id, []), **({'near': NEAR[id]} if id in NEAR else {})); print(id, 'tris', tri, kb // 1024, 'KB', 'r', round(r), 'h', round(float(P[:, 1].max()), 1), 'solids', len(sp), 'hide', len(hide), flush=True)
    for id, f in (('metro_station', metro_station), ('metro_station_b', lambda b: metro_station(b, False)), ('metro_train', metro_train)):
        if want and id not in want: continue
        L = []; 
        for lod in (0, 1): b = B(lod); f(b); L.append(finish(b, 40, 10, id != 'metro_train')); lod == 0 and (sol := b.solids)
        tri, kb = pack(OUT + id + '.bin', L, None); print(id, tri, kb // 1024, 'KB')
        if id == 'metro_station': J['station'] = [[[round(float(v), 1) for v in p] for p in s] for s in sol]; J['stations'] = [s[:4] + [round(dem(s[1], s[2]), 2), s[4]] for s in stations()]; J['stations'] = [s + [o] for s, o in zip(J['stations'], on_road(J['stations'], J['station']))]; print('blocked entrances', sum(any(s[6][9:]) for s in J['stations'])); print('stations', len(J['stations']), sorted({s[5] for s in J['stations']}))
    json.dump(J, open(OUT + 'index.json', 'w'), separators=(',', ':'), ensure_ascii=False)
if __name__ == '__main__': main()
