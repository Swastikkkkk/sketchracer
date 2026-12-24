# More famous places, run inside landmarks.py (it shares its names). Footprints: tools/ncr/osm.json, rings of OpenStreetMap ways in metres from India Gate (c OpenStreetMap contributors, ODbL). Heights and dimensions: published figures, given with each model
OSM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'osm.json'))); osm = lambda i: orient(OSM[i], 1) if OSM[i][0] == OSM[i][-1] else np.array(OSM[i])
NEAR = dict(red_fort=700, delhi_gate=650, purana_qila=620, kartavya=900, hauz_khas=460, bharat_mandapam=520, national_war_memorial=420) # metres at which the full model comes in, where 2.6 radii is not right
HIDE = {} # points inside plain footprints that a model replaces, beside those it covers
def flag(b, x, y, z, w=4.2, mat=PLASTER, cols=((.75, .28, .03), (.78, .78, .76), (.02, .22, .06))): # the tricolour, y: lower edge
    h = w * 2 / 3
    for k, c in enumerate(cols):
        X = np.linspace(0, w, 5); Z = z + np.sin(X * 6 / w) * w * .04; Y = y + h - h * (k + 1) / len(cols); P = np.stack([np.c_[x + X, np.full(5, Y), Z], np.c_[x + X, np.full(5, Y + h / len(cols)), Z]]); b.grid(P, mat, c); b.grid(P, mat, c, flip=True)
def capsule(b, p, q, r0, r1, mat, col, n=7): # limb
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); w = np.arange(n + 1) / n * 2 * np.pi; o = np.cos(w)[:, None] * u + np.sin(w)[:, None] * v; b.grid(np.stack([p - d * r0 * .6 + o * r0 * .5, p + o * r0, q + o * r1, q + d * r1 * .7 + o * r1 * .4]), mat, col)
def windows(b, R, y, h, bay, w, mat=DARK, col=None, out=.06, minl=2.5): # plain openings along every wall of a ring
    for l in edges(b, R, minl):
        n = max(1, int(l / bay)); [b.quad((x - w / 2, y, out), (x + w / 2, y, out), (x + w / 2, y + h, out), (x - w / 2, y + h, out), mat, col) for x in l * (np.arange(n) + .5) / n]

# ---- Hauz Khas: Firoz Shah's madrasa of 1352 on two storeys along the tank, his tomb (13.5 m square) where the wings meet. All outlines surveyed
RUB = (.35, .285, .215); PLA = (.50, .43, .35); GREYD = (.33, .29, .245)
def wing(b, S, ring, side, domes, pav): # ring: outline; side: the lake front, +1 or -1 on the local x axis, in a frame whose z runs along the wing
    x0, x1, z0, z1 = ring; L = z1 - z0; f = 4.3; H = 8.4
    b.box(x1 - x0, .5, L, (x0 + x1) / 2, 0, (z0 + z1) / 2, CREAM, RUB); X = x1 if side > 0 else x0; B = x0 if side > 0 else x1
    b.prism([(B, z0), (B + side * 1.0, z0), (B + side * 1.0, z1), (B, z1)], 0, H + .9, CREAM, RUB); b.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], H, H + .5, CREAM, RUB); b.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], f, f + .35, CREAM, RUB); [b.box(x1 - x0, H, 1.0, (x0 + x1) / 2, 0, z, CREAM, RUB) for z in (z0 + .5, z1 - .5)]
    M = (X + B) / 2; b.box(.7, H, L, M, 0, (z0 + z1) / 2, CREAM, np.array(RUB) * .75)
    with b.at(X, 0, z1 if side > 0 else z0, 90 * side):
        n = int(L / 3.7); w = L / n
        for i in range(n): # deep arches below, stone posts and lintels above
            u = w * (i + .5); panel(b, w, f, w * .62, 1.7, 1.25, 1.1, CREAM, RUB, u, 0, 0, back=None, n=6)
            if not b.lod: [b.box(.42, 3.1, .5, u + k * w / 3, f + .35, -.5, CREAM, PLA, top=False) for k in (-1, 0, 1)]; b.box(w, .4, .9, u, f + 3.4, -.45, CREAM, PLA, bottom=True)
            else: b.box(w * .3, 3.5, .5, u, f + .35, -.5, CREAM, PLA, top=False)
        b.box(L, .22, 1.5, L / 2, f + 3.75, .35, CREAM, np.array(RUB) * .8, bottom=True); b.box(L, .6, .7, L / 2, f + 3.95, -.35, CREAM, RUB); merlons(b, L, H + .5, -.35, CREAM, RUB, 1.0, .8, .35)
        for u in pav: # projecting domed balconies
            b.box(3.2, 1.0, 1.7, u, f - .6, .85, CREAM, RUB, bottom=True); [b.box(.35, 2.9, .35, u + a, f + .4, 1.5, CREAM, PLA, top=False) for a in (-1.35, 0, 1.35)]; b.box(4.0, .25, 2.5, u, f + 3.3, .9, CREAM, np.array(RUB) * .8, bottom=True); b.box(3.2, .6, 1.7, u, f + 3.5, .85, CREAM, RUB); b.lod or b.lathe([(1.4 * np.cos(t), f + 4.1 + 1.3 * np.sin(t)) for t in np.linspace(0, 1.5, 5)], 10, PLASTER, GREYD, u, .6)
    with b.at(B, 0, z0 if side > 0 else z1, -90 * side): n = int(L / 6.2); [(panel(b, 2.6, 3.4, 1.5, 1.7, .8, .12, CREAM, PLA, L * (i + .5) / n, .5, .14, back=DARK, n=6), b.quad((L * (i + .5) / n - .5, 5.6, .05), (L * (i + .5) / n + .5, 5.6, .05), (L * (i + .5) / n + .5, 6.9, .05), (L * (i + .5) / n - .5, 6.9, .05), DARK)) for i in range(n)]; b.box(L, .4, .5, L / 2, H - .4, .2, CREAM, np.array(RUB) * .85, bottom=True) # the garden side
    for z, r in domes: q = min(r, (x1 - x0) / 2 - .3); b.prism(ngon(q * 1.12, 8, M, z, np.pi / 8), H + .5, H + 1.9, CREAM, RUB); b.lathe([(q * np.cos(t), H + 1.9 + q * .86 * np.sin(t)) for t in np.linspace(0, 1.5, 7)] + [(q * .1, H + 2.1 + q * .86), (q * .14, H + 2.6 + q * .86), (.05, H + 3.0 + q * .86)], 20, PLASTER, GREYD, M, z)
def domed(b, x, z, w, h, r, sides, col=PLA, y=0): # little open pavilion
    R = ngon(w / 2, sides, x, z, np.pi / sides); b.prism(grow(R, .7), y, y + .8, CREAM, RUB); [b.box(.42, h, .42, p[0], y + .8, p[1], CREAM, col, top=False) for p in R]; b.prism(grow(R, .5), y + h + .8, y + h + 1.1, CREAM, np.array(col) * .8); b.prism(grow(R, .1), y + h + 1.1, y + h + 1.9, CREAM, col); b.prism(R, y + h + .75, y + h + .8, CREAM, np.array(col) * .5); b.lathe([(r * np.cos(t), y + h + 1.9 + r * .9 * np.sin(t)) for t in np.linspace(0, 1.5, 7)] + [(.2, y + h + 2.2 + r * .9), (.04, y + h + 2.8 + r * .9)], 16, PLASTER, (.44, .30, .23), x, z)
@lm('hauz_khas', 'Hauz Khas Madrasa', 2200)
def hauz_khas(b):
    S = Site(-3405.5, 6703.0, -17.8); y0 = dem(S.x, S.z); box = lambda i: (lambda p: (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))(S.to(osm(i))); nx0, nx1, nz0, nz1 = box('w88213597'); wx0, wx1, wz0, wz1 = box('w88213593'); nz1 = -6.9
    wing(b, S, (nx0, nx1, nz0, nz1), -1, [(nz0 + 4.5, 4.2), (nz0 + 33, 4.2), (nz0 + 62, 4.2)], [8, 22, 36, 50, 64, 78]); b.solids.append(S.world([(nx0, nz0), (nx1, nz0), (nx1, nz1), (nx0, nz1)]))
    # west wing: the same hall turned a quarter, front to the north
    with b.at(0, 0, 0, 90): wing(b, S, (-wz1, -wz0, wx0, wx1 - 1), 1, [(wx0 + 6, 5.0), (wx0 + 38, 4.4)], [10, 26, 44, 60])
    b.solids.append(S.world([(wx0, wz0), (wx1, wz0), (wx1, wz1), (wx0, wz1)]))
    # the tomb: battered plastered walls, red sandstone door and railing, octagon drum, 8.8 m dome
    w, T = 13.5, (.58, .52, .44); b.prism(sq(w), 0, 10.2, PLASTER, T); b.box(w + .7, 1.4, w + .7, 0, 0, 0, CREAM, RUB); b.box(w + .5, .4, w + .5, 0, 9.4, 0, RED, (.42, .20, .13), bottom=True)
    for f in range(4):
        with b.at(0, 0, 0, f * 90): panel(b, 6.0, 8.8, 4.2, 4.2, 2.4, .7, PLASTER, T, 0, 0, w / 2 + .55, back=PLASTER, bcol=np.array(T) * .85, n=12); b.box(6.0, 8.8, .6, 0, 0, w / 2 - .1 - .35, PLASTER, T); panel(b, 3.0, 5.2, 1.5, 2.3, .7, .15, RED, (.40, .19, .12), 0, 0, w / 2 + .05, back=DARK, n=6); b.quad((-.6, 6.2, w / 2 - .1), (.6, 6.2, w / 2 - .1), (.6, 7.4, w / 2 - .1), (-.6, 7.4, w / 2 - .1), DARK)
    for l in edges(b, sq(w)): merlons(b, l, 10.2, -.2, PLASTER, T, 1.0, 1.0, .3)
    b.prism(ngon(5.6, 8, a0=np.pi / 8), 10.2, 12.0, PLASTER, T); b.lathe([(5.5, 11.6), (5.6, 12), (5.5, 12.5)], 32, RED, (.42, .20, .13)); b.lathe([(5.15 * np.cos(t), 12.4 + 4.3 * np.sin(t)) for t in np.linspace(0, 1.5, 9)] + [(.6, 16.8), (.75, 17.3), (.1, 17.9)], 32, PLASTER, (.55, .49, .41)); b.solids.append(S.world(sq(w + .7)))
    with b.at(0, 0, 0): [b.box(.25, 1.1, .25, x, 0, z, RED, (.42, .20, .13)) for x in np.arange(-9, 9.1, 1.5) for z in (12,)]; [b.box(18, .2, .14, 0, y, 12, RED, (.42, .20, .13)) for y in (.45, .9)]
    for (x, z), wd, h, r, n in (((-3384, 6721), 7.6, 2.9, 3.3, 8), ((-3377, 6728.5), 5.2, 2.6, 2.4, 4), ((-3359, 6689), 8.0, 3.0, 3.4, 8), ((-3360, 6673), 6.0, 2.7, 2.6, 6), ((-3371, 6704), 6.0, 2.7, 2.6, 6)): u, v = S.to((x, z)); domed(b, u, v, wd, h, r, n, y=dem(x, z) - y0); b.solids.append(np.array(ngon(wd / 2 + .5, 8, x, z)))
    # small mosque at the north end, its prayer wall with five niches over the water
    m = S.to(osm('w1303131414')); b.prism(m, 0, 5.4, CREAM, RUB); [panel(b, 4.0, 4.6, 2.4, 2.2, 1.2, .3, CREAM, PLA, l * (i + .5) / max(1, int(l / 4.6)), .3, .35, back=DARK, n=6) for l in edges(b, m, 12) for i in range(max(1, int(l / 4.6)))]; q = m.mean(0); [b.lathe([(2.6 * np.cos(t), 5.4 + 2.2 * np.sin(t)) for t in np.linspace(0, 1.5, 6)], 16, PLASTER, GREYD, q[0] + k * 7, q[1]) for k in (-1, 1)]; b.solids.append(S.world(m))
    # the tank: level water, a stone walk with an iron railing round it
    P = osm('w28211959'); wl = 12.75 - y0; I = osm('w164801126'); b.prism(S.to(grow(P, 1.5)), wl - .05, wl, WATER, (.045, .125, .055), [S.to(I)], wall=False); Q = S.to(shapely.simplify(shapely.Polygon(grow(P, 3)), .5).exterior.coords)[:-1]; gy = lambda p: max(dem(*S.world(p)), 12.7) - y0
    for i in range(len(Q)):
        a, c = Q[i], Q[(i + 1) % len(Q)]; n = max(1, int(np.hypot(*(c - a)) / (3.2 if not b.lod else 40)))
        for k in range(n):
            u, v = a + (c - a) * k / n, a + (c - a) * (k + 1) / n; s, t = (u[0], gy(u), u[1]), (v[0], gy(v), v[1]); up = lambda p, h: (p[0], p[1] + h, p[2]); b.bar(up(s, .1), up(t, .1), .34, CREAM, PLA)
            if not b.lod: b.bar(s, up(s, 1.15), .07, STEEL, (.05, .10, .07)); [b.bar(up(s, h), up(t, h), .045, STEEL, (.05, .10, .07)) for h in (.6, 1.12)]
    return S

# ---- National War Memorial (2019): rings of memorial walls surveyed one by one, the Amar Chakra obelisk 15.5 m
@lm('national_war_memorial', 'National War Memorial', 1600)
def nwm(b):
    S = Site(346.8, 11.6, 90); g = (.50, .44, .38); rd = (.36, .16, .115); disc = lambda r0, r1, y, m, c: b.lathe([(r1, 0), (r1, y), (max(r0, .05), y)] + ([(r0, 0)] if r0 > .1 else []), 72 if not b.lod else 36, m, c, smooth=False)
    disc(0, 9, .75, RED, rd); disc(9, 14, .5, CREAM, g); disc(14, 24, .3, RED, rd); disc(24, 31, .22, CREAM, g); disc(31, 43, .10, GRASS, (.085, .13, .035)); disc(43, 45.4, .2, CREAM, g); disc(58, 60.3, .2, CREAM, g); disc(64.6, 66.8, .2, CREAM, g)
    for i in OSM:
        if i[:6] in ('w10269', 'w10352'): p = S.to(osm(i)); b.prism(p, 0, 1.75, CREAM, (.52, .46, .40)); b.prism(grow(p, .12), 1.75, 1.9, CREAM, (.42, .37, .32)); b.solids.append(S.world(p))
    # the covered gallery of bronze murals round the court, and the flame at the foot of the shaft
    for i in range(72 if not b.lod else 24):
        a = (i + .5) / (72 if not b.lod else 24) * 2 * np.pi
        if abs(np.sin(a * 2)) > .22: b.box(.55, 2.7, .55, 23.4 * np.sin(a), .3, 23.4 * np.cos(a), CREAM, g, top=False)
    for q in range(4): t = np.radians(np.linspace(7, 83, 14) + 90 * q); O = np.r_[np.c_[np.sin(t) * 24, np.cos(t) * 24], np.c_[np.sin(t[::-1]) * 21, np.cos(t[::-1]) * 21]]; b.prism(O, 3.0, 3.35, CREAM, g); b.prism(O, 2.98, 3.0, CREAM, np.array(g) * .5); W = np.r_[np.c_[np.sin(t) * 21.4, np.cos(t) * 21.4], np.c_[np.sin(t[::-1]) * 21, np.cos(t[::-1]) * 21]]; b.prism(W, .3, 3.0, RED, rd); b.solids.append(S.world(O))
    b.box(4.6, .6, 4.6, 0, .75, 0, RED, rd); b.box(3.2, 1.6, 3.2, 0, 1.35, 0, CREAM, g); b.box(2.05, 10.4, 2.05, 0, 2.95, 0, RED, (.40, .19, .13), taper=.22); b.box(1.9, .5, 1.9, 0, 13.35, 0, CREAM, g, bottom=True); br = (.30, .19, .07); b.lathe([(.8, 13.8), (.8, 14.1), (.5, 14.2)], 12, GOLD, br); [b.lathe([(.26, 14.1), (.36, 14.7), (.3, 15.2), (.1, 15.5)], 7, GOLD, br, u * .34, v * .34) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))]; b.lathe([(.9, .75), (1.0, 1.1), (.55, 1.2)], 14, DARK, (.03, .03, .03), 0, 4.2); b.solids.append(S.world(ngon(3.4, 12)))
    for i in ('w1024439082', 'w1024439083', 'w1024439084', 'w1024439085'): p = S.to(osm(i)); b.prism(grow(p, .4), 0, .45, CREAM, g, [p]); b.prism(p, .3, .32, WATER, (.03, .15, .17), wall=False)
    # Param Yodha Sthal is a garden of busts beyond the trees and left out
    return S

# ---- Bharat Mandapam (2023): elliptical hall leaning outwards, 31.5 m, on a podium. Plans surveyed
@lm('bharat_mandapam', 'Bharat Mandapam', 3000)
def bharat(b):
    S = Site(1258.6, -765.0, -30.7); R = S.to(shapely.simplify(shapely.Polygon(osm('w1248079204')), .7).exterior.coords)[:-1]; red = (.41, .155, .10); gl = (.05, .065, .075); wh = (.70, .69, .66); rb = np.array([R[:, 0].min(), R[:, 1].min()]), np.array([R[:, 0].max(), R[:, 1].max()]); c = (rb[0] + rb[1]) / 2; hx, hz = (rb[1] - rb[0]) / 2; n = 96 if not b.lod else 40; a = np.arange(n + 1) / n * 2 * np.pi
    E = lambda k, y: np.stack([c[0] + hx * k * np.sin(a), np.full(n + 1, y), c[1] + hz * k * np.cos(a)], 1); ring = lambda k0, y0_, k1, y1, m, q=None: b.grid(np.stack([E(k0, y0_), E(k1, y1)]), m, q); flat = lambda k0, k1, y, m, q=None, up=True: b.grid(np.stack([E(k1, y), E(k0, y)] if up else [E(k0, y), E(k1, y)]), m, q)
    pod = 6.0; B_ = S.to(shapely.simplify(shapely.Polygon(osm('w1248079205')).buffer(-1), 1.2).exterior.coords)[:-1]; b.prism(B_, 0, pod, CREAM, (.44, .36, .29), topcol=(.46, .40, .34)); b.solids.append(S.world(B_)); windows(b, B_, .5, 2.9, 4.6, 3.0, GLASS, gl); b.prism(grow(B_, .5), 5.2, 6.05, RED, red, [grow(B_, -.6)])
    ring(.74, pod, .78, 13.2, GLASS, gl); flat(.70, .965, 13.2, CREAM, (.30, .22, .18), up=False); ring(.955, 13.2, .975, 17.0, RED, red); ring(.975, 17.0, .955, 17.1, RED, red); ring(.945, 17.0, .965, 22.6, GLASS, gl); flat(.94, 1.0, 22.6, CREAM, (.30, .2, .16), up=False); ring(.985, 22.6, 1.0, 28.8, RED, red); flat(.93, 1.0, 28.8, CREAM, wh); ring(.93, 28.8, .925, 28.0, CREAM, wh); flat(.0, .93, 28.2, CREAM, wh)
    if not b.lod:
        for i in range(48): # raking columns under the rim, and the mullions of the long window
            t = i / 48 * 2 * np.pi; p = lambda k, y, s=0: (c[0] + hx * k * np.sin(t + s), y, c[1] + hz * k * np.cos(t + s)); i % 2 or b.bar(p(.84, pod), p(.94, 13.2, .05), .85, CREAM, wh); i % 2 or b.bar(p(.84, pod), p(.94, 13.2, -.05), .85, CREAM, wh); b.bar(p(.95, 17), p(.97, 22.6, .035), .30, STEEL, (.55, .54, .52)); [b.bar(p(k0, y), p(k0, y, 2 * np.pi / 48), .22, RED, np.array(red) * .7) for k0, y in ((1.0, 24.7), (1.003, 26.8), (.975, 15.1))]
    for i in ('w1248079201', 'w1248079202', 'w1248079203'): q = S.to(osm(i)); m = q.mean(0); r = 19.5; b.lathe([(r, 28.2), (r, 29.2), (r * .82, 30.6), (r * .5, 31.3), (.1, 31.5)], 32, STEEL, (.60, .61, .62), m[0], m[1])
    # wide steps, the cascade and the 8.5 m bronze Nataraja in front
    zf = B_[:, 1].max(); p = S.to(osm('w1248079200')); s = S.to(osm('w1248079199')); f = S.to(osm('w1248079198')); [(b.prism(grow(q, .5), 0, h, CREAM, (.46, .38, .31), [q]), b.prism(q, h - .25, h - .2, WATER, (.03, .14, .17), wall=False)) for q, h in ((p, pod + .8), (s, pod + .5), (f, .6))]; b.solids += [S.world(p), S.world(s)]
    m = p.mean(0); br = (.36, .235, .075); 
    with b.at(m[0], pod + .5, m[1], 0):
        b.lathe([(2.5, 0), (2.5, .5), (1.9, .7), (2.1, 1.3), (1.7, 1.7)], 24, GOLD, br); rr = 3.15; cy = 5.2; tt = np.linspace(.0, 1, 41) * 2 * np.pi; O = np.stack([np.c_[(rr + dr) * np.sin(tt), cy + (rr + dr) * np.cos(tt), np.full(41, dz)] for dr, dz in ((-.16, .12), (.16, .12), (.16, -.12), (-.16, -.12), (-.16, .12))]); b.grid(O, GOLD, br, flip=True)
        if not b.lod: [b.bar(((rr + .1) * np.sin(t), cy + (rr + .1) * np.cos(t), 0), ((rr + .55) * np.sin(t), cy + (rr + .55) * np.cos(t), 0), .2, GOLD, br) for t in np.linspace(.35, 2 * np.pi - .35, 27) if abs(np.cos(t) + 1) > .06]
        capsule(b, (.1, 2.0, .1), (-.35, 3.3, .3), .22, .3, GOLD, br); capsule(b, (-.35, 3.3, .3), (0, 4.3, 0), .32, .4, GOLD, br); capsule(b, (0, 4.3, 0), (1.0, 4.1, .55), .38, .28, GOLD, br); capsule(b, (1.0, 4.1, .55), (-.2, 3.5, .8), .27, .16, GOLD, br); capsule(b, (0, 4.3, 0), (0, 5.7, 0), .42, .56, GOLD, br); b.lathe([(.12, 6.0), (.34, 6.25), (.36, 6.6), (.26, 6.95), (.2, 7.4), (.03, 7.7)], 9, GOLD, br)
        for q in (-1, 1): capsule(b, (q * .45, 5.8, 0), (q * 1.5, 5.5, .1), .2, .16, GOLD, br); capsule(b, (q * 1.5, 5.5, .1), (q * 2.2, 6.4, .1), .16, .1, GOLD, br); capsule(b, (q * .4, 5.7, .1), (q * 1.0, 4.9, .45), .2, .15, GOLD, br)
        capsule(b, (-1.0, 4.9, .45), (-.3, 5.3, .7), .15, .1, GOLD, br); capsule(b, (1.0, 4.9, .45), (-.1, 4.9, .8), .15, .1, GOLD, br)
    return S

# ---- Gurudwara Bangla Sahib: marble hall with a gilded dome over a 71 x 68 m pool in cloisters. Plans surveyed, heights from photographs against the plan
MB = (.76, .74, .69)
def gold_kiosk(b, x, y, z, r, h): chhatri(b, r, h, x, y, z, 8, MARBLE, MB, GOLD, None, ONION, .95)
@lm('bangla_sahib', 'Gurudwara Bangla Sahib', 3200)
def bangla(b):
    S = Site(-2025.5, -1447.6, -30.9); R = S.to(osm('w111695183')); g = GOLD; b.prism(grow(R, 6), 0, .9, MARBLE, (.62, .58, .54)); b.prism(grow(R, 1.2), .9, 1.6, MARBLE, MB); I = R; b.prism(I, 1.6, 13.4, MARBLE, MB); cornice(b, I, 6.6, .7, 1.5, MARBLE, MB); cornice(b, I, 12.6, .8, 1.7, MARBLE, MB); b.prism(grow(I, .1), 13.4, 14.4, MARBLE, MB, [grow(I, -.4)])
    for l in edges(b, I, 3):
        n = max(1, int(l / 4.4)); w = l / n
        for i in range(n):
            for y, h in ((1.6, 4.8), (7.6, 4.8)): panel(b, w * .86, h, w * .54, h * .46, h * .28, .04 if b.lod else .22, MARBLE, MB, w * (i + .5), y, .26, back=GLASS, bcol=(.16, .10, .05), kind='cusp', n=8)
    x0, x1, z0, z1 = I[:, 0].min(), I[:, 0].max(), I[:, 1].min(), I[:, 1].max(); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; [gold_kiosk(b, x, 14.4, z, 1.9, 3.2) for x in (x0 + 2.6, x1 - 2.6) for z in (z0 + 7, z1 - 2.6)]
    # the tower over the sanctum
    b.box(15, 5.2, 15, cx, 13.4, cz, MARBLE, MB); b.box(16.4, .5, 16.4, cx, 18.2, cz, MARBLE, MB, bottom=True); b.box(11, 5.6, 11, cx, 18.7, cz, MARBLE, MB); b.box(12.6, .5, 12.6, cx, 23.8, cz, MARBLE, MB, bottom=True); [gold_kiosk(b, cx + u * 6.4, 18.7, cz + v * 6.4, .95, 2.0) for u in (-1, 1) for v in (-1, 1)]
    for f in range(4):
        with b.at(cx, 0, cz, 90 * f): [panel(b, 3.0, 4.2, 1.9, 2.0, 1.0, .1, MARBLE, MB, x, 19.0, 5.62, back=GLASS, bcol=(.16, .10, .05), kind='cusp', n=6) for x in (-3.4, 0, 3.4)]; [panel(b, 3.6, 4.2, 2.2, 1.9, 1.0, .1, MARBLE, MB, x, 13.8, 7.62, back=GLASS, bcol=(.16, .10, .05), kind='cusp', n=6) for x in (-5, 0, 5)]
    b.lathe([(4.7, 24.3), (4.7, 25.8), (5.0, 26.0), (4.6, 26.2)], 28, MARBLE, MB, cx, cz); dome(b, 4.55, 26.1, ONION, GOLD, None, cx, cz, 32, .98)
    with b.at((x0 + x1) / 2, 0, z1): # canopied gold porch over the entrance steps
        [b.box(.6, 6, .6, x, 1.6, 5.4, MARBLE, MB) for x in (-6, -2, 2, 6)]; b.box(14, .5, 6.4, 0, 7.4, 3.0, MARBLE, MB, bottom=True); X = np.linspace(-1, 1, 11); P = np.stack([np.c_[X * 6.4, 7.9 + 2.8 * np.sqrt(np.maximum(0, 1 - X * X)), np.full(11, z)] for z in (5.8, .2)]); b.grid(P, GOLD); b.tri([[(0, 7.9, 5.8), P[0][i + 1], P[0][i]] for i in range(10)], GOLD); stairs(b, 12, 1.6, 4, 0, 0, 6, MARBLE, (.62, .58, .54), 6)
    # pool in its arcade
    Q = S.to(osm('w111695184')); O = grow(Q, 9.5); b.prism(O, 0, 1.0, MARBLE, (.64, .60, .56), [Q]); b.prism(Q, .72, .75, WATER, (.03, .15, .14), wall=False); K = grow(Q, 5); b.prism(O, 5.2, 5.7, MARBLE, MB, [K]); b.prism(O, 5.15, 5.2, MARBLE, np.array(MB) * .55, [K]); b.prism(O, 1.0, 5.2, MARBLE, MB, [grow(Q, 9.1)], top=False); b.prism(grow(O, .1), 5.7, 6.5, MARBLE, MB, [grow(O, -.35)])
    for l in edges(b, O, 5): n = int(l / 4.2); w = l / n; [panel(b, w * .9, 4.0, w * .6, 1.9, 1.1, .05 if b.lod else .2, MARBLE, MB, w * (i + .5), 1.0, .22, back=MARBLE, bcol=np.array(MB) * .62, kind='cusp', n=6) for i in range(n)]
    k = orient(K, -1)
    for i in range(len(k)): # arches open to the water
        a, c = k[i], k[(i + 1) % len(k)]; e = c - a; l = np.hypot(*e); n = int(l / 3.6); w = l / n
        with b.at(a[0], 0, a[1], np.degrees(np.arctan2(-e[1], e[0]))): [panel(b, w, 4.2, w * .74, 2.4, 1.2, .3, MARBLE, MB, w * (j + .5), 1.0, 0, back=None, kind='cusp', n=6) for j in range(n)]
    [gold_kiosk(b, p[0], 5.7, p[1], 1.5, 2.6) for p in grow(Q, 7.2)]; b.solids += [S.world(O), S.world(grow(R, 1.2))]
    fx, fz = x1 + 9, z1 - 4; b.cyl(.35, 30, fx, 0, fz, PLASTER, (.75, .30, .03), 10, .16); b.lathe([(.3, 30), (.6, 30.5), (.1, 31.4)], 8, GOLD, None, fx, fz); b.quad((fx, 26, fz), (fx + 4.4, 27.6, fz), (fx, 29.2, fz), (fx, 29.2, fz), PLASTER, (.78, .30, .03)); b.quad((fx, 29.2, fz), (fx + 4.4, 27.6, fz), (fx, 26, fz), (fx, 26, fz), PLASTER, (.78, .30, .03)); return S

# ---- Laxminarayan (Birla) Mandir, 1939: maroon spires with cream ribs, the middle one 160 ft as published counts from the street
def spire(b, w, h, x, y, z, col, rib, n=11, mat=PLASTER): # curved nagara spire: eight ribs, bands, gold finial
    n = n if not b.lod else 5; t = np.linspace(0, 1, n); k = w / 2 * (1 - .80 * t ** 2.4); m = 32 if not b.lod else 16; a = (np.arange(m + 1) - .5) / m * 2 * np.pi; sq_ = 1 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** .72; off = np.where(np.arange(m + 1) % (m // 8) < m // 16, 1.0, .93); P = np.stack([np.stack([x + K * sq_ * off * np.sin(a), np.full(m + 1, y + h * T), z + K * sq_ * off * np.cos(a)], 1) for K, T in zip(k, t)]); C = np.broadcast_to(np.where((np.arange(m) % (m // 8) == 0)[None, :, None], np.array(rib), np.array(col)), (n - 1, m, 3)); b.grid(P, mat, C)
    r = k[-1]; b.lathe([(r * 1.0, y + h), (r * 1.5, y + h + r * .45), (r * 1.5, y + h + r * 1.0), (r * .9, y + h + r * 1.6)], 16, mat, rib, x, z, rib=.12, ribn=12); b.lathe([(r * .4, y + h + r * 1.6), (r * .8, y + h + r * 2.2), (r * .25, y + h + r * 2.9), (r * .4, y + h + r * 3.3), (.03, y + h + r * 5)], 8, GOLD, None, x, z)
MAR = (.36, .055, .045); CRM = (.66, .50, .26)
@lm('birla_mandir', 'Laxminarayan Temple', 2600)
def birla(b):
    g, = ids('bld', 'abc55fbb'); r = ring(g); S = Site(-3021, -2154, 60); R = S.to(r); y1 = 8.2; b.prism(grow(R, .4), 0, 1.6, RED, DR); b.prism(R, 1.6, y1, PLASTER, CRM); b.prism(grow(R, .1), y1, y1 + 1.0, PLASTER, MAR, [grow(R, -.4)]); cornice(b, R, y1 - 1.1, .7, 1.2, PLASTER, CRM)
    for l in edges(b, R, 5): n = max(1, int(l / 4.6)); w = l / n; [panel(b, w * .84, 5.0, w * .56, 2.6, 1.3, .06 if b.lod else .5, PLASTER, MAR if i % 2 else CRM, w * (i + .5), 1.7, .55, back=DARK, bcol=(.07, .03, .02), kind='cusp', n=6) for i in range(n)]
    zf = max(p[1] for p in R if abs(p[0]) < 12) if any(abs(p[0]) < 12 for p in R) else R[:, 1].max(); q = shapely.Polygon(R).intersection(shapely.LineString([(0, -90), (0, 90)])).bounds[3]
    # the temple proper on the terrace: porch towards the street, three spires in a row
    b.box(30, 6.4, 20, 0, y1, q - 17, PLASTER, CRM); b.box(31.5, .6, 21.5, 0, y1 + 6.0, q - 17, PLASTER, MAR, bottom=True); b.box(12, 9.4, 7, 0, y1, q - 5.4, PLASTER, CRM); b.box(13.4, .6, 8.4, 0, y1 + 9.2, q - 5.4, PLASTER, MAR, bottom=True)
    with b.at(0, y1, q - 1.86): panel(b, 11.6, 9.0, 6.4, 4.2, 2.6, 1.6, PLASTER, CRM, 0, 0, 0, back=DARK, bcol=(.08, .04, .025), kind='cusp', n=12); [b.cyl(.42, 6.2, x, 0, .5, PLASTER, MAR, 8) for x in (-5, -3.9, 3.9, 5)]
    [panel(b, 5.6, 5.4, 3.4, 2.6, 1.4, .5, PLASTER, CRM, x, y1 + .2, q - 6.4, back=DARK, bcol=(.08, .04, .025), kind='cusp', n=8) for x in (-10.8, 10.8)]
    spire(b, 11.5, 27, 0, y1 + 6.6, q - 18, MAR, CRM, 14); [spire(b, 7.6, 17.5, s * 11.2, y1 + 6.6, q - 15, MAR, CRM) for s in (-1, 1)]; [spire(b, 3.4, 6.6, s * 6.4, y1 + 6.6, q - 10.5, MAR, CRM, 7) for s in (-1, 1)]; dome(b, 3.6, y1 + 9.8, PERS, PLASTER, CRM, 0, q - 5.4, 20, .8); [chhatri(b, 1.5, 2.6, s * 13.6, y1 + 6.6, q - 8.6, 8, PLASTER, CRM, PLASTER, MAR, PERS, .9) for s in (-1, 1)]
    P = shapely.Polygon(R).buffer(-2.6); [chhatri(b, 1.7, 3.0, p[0], y1 + 1, p[1], 8, PLASTER, CRM, PLASTER, CRM, PERS, .9) for p in np.array(P.exterior.coords)[:-1] if np.hypot(p[0], p[1] - q + 17) > 20]; stairs(b, 11, 3.2, 6, 0, 0, q + .2, RED, DR, 9); b.solids.append(S.world(R)); return S

# ---- Jantar Mantar, 1724: Samrat Yantra (gnomon 34.7 m long, 3.2 m thick, 21.3 m of which 4.6 m below ground), Ram, Jai Prakash and Misra Yantra on surveyed plans
OCH = (.47, .115, .055)
@lm('jantar_mantar', 'Jantar Mantar', 1200)
def jantar(b):
    S = Site(-1291, -1541.3, 180); w = 3.2; H = 16.7; z0, z1 = -17, 17; cr = (.62, .57, .48) # +z is north, the high end
    for s in (-1, 1): x = s * w / 2; T = [[(x, 0, z0), (x, 0, z1), (x, H, z1)]]; b.tri(T if s < 0 else [t[::-1] for t in T], PLASTER, OCH)
    b.quad((w / 2, 0, z1), (-w / 2, 0, z1), (-w / 2, H, z1), (w / 2, H, z1), PLASTER, OCH); n = 40 if not b.lod else 12
    for i in range(n): t = i / n; b.box(w * .5, H / n, (z1 - z0) / n, 0, H * t, z0 + (z1 - z0) * (t + .5 / n), PLASTER, np.array(OCH) * .8)
    for s in (-1, 1):
        b.quad(*[(s * w / 2 + a, y, z) for a, y, z in ((-.35, .5, z0), (.35, .5, z0), (.35, H + .5, z1), (-.35, H + .5, z1))][::1], PLASTER, cr); [b.quad((s * (w / 2 + .03), y, z), (s * (w / 2 + .03), y, z - s * 1.3), (s * (w / 2 + .03), y + 2.0, z - s * 1.3), (s * (w / 2 + .03), y + 2.0, z), DARK) for z, y in ((14, 2), (14, 6), (14, 10), (9, 2), (9, 6), (4, 2))]
        # the quadrants: a dial 3 m wide curving up on either side
        a = np.linspace(0, 1.25, 14 if not b.lod else 7); r = 15.2; c = np.stack([s * (w / 2 + r * np.sin(a)), r * (1 - np.cos(a)) * .92, 4.5 * np.cos(a) - 2.0], 1); u = np.array([0, 0, 1.6]); A, D_ = c - u, c + u; f = s < 0; b.grid(np.stack([A, D_]), PLASTER, cr, flip=f); b.grid(np.stack([A * [1, 0, 1], A]), PLASTER, OCH, flip=f); b.grid(np.stack([D_, D_ * [1, 0, 1]]), PLASTER, OCH, flip=f); b.quad(*([D_[-1] * [1, 0, 1], A[-1] * [1, 0, 1], A[-1], D_[-1]][::1 if s > 0 else -1]), PLASTER, OCH)
        b.lod or [b.box(1.5, y1, .5, s * (w / 2 + r * np.sin(q) + .3), 0, 4.5 * np.cos(q) - 4.4, PLASTER, OCH) for q in np.linspace(.35, 1.2, 9) for y1 in [r * (1 - np.cos(q)) * .92]]
    b.lathe([(.9, H), (.9, H + 1.2), (.1, H + 1.2)], 14, PLASTER, OCH, 0, z1 - 1.2); b.solids += [S.world(sq(w, 34)), *[S.world([(s * w / 2, -3), (s * (w / 2 + 9), -4), (s * (w / 2 + 15), -2.5), (s * (w / 2 + 15), 1.8), (s * (w / 2 + 9), 3.6), (s * w / 2, 4.5)]) for s in (-1, 1)]]
    for i in ('w500413797', 'w500413800'): # Ram Yantra: roofless round halls, three tiers of openings, a pillar in the middle
        x, z = S.to(osm(i)).mean(0); R = 8.75; h = 7.4; n = 30 if not b.lod else 15
        for k in range(n):
            with b.at(x, 0, z, 360 * k / n): W = 2 * R * np.tan(np.pi / n); [(panel(b, W, h / 3, W * .52, h / 3 * .5, h / 3 * .22, .7, PLASTER, OCH, 0, j * h / 3, R, back=None, n=6), b.quad((W / 2, j * h / 3, R - .7), (-W / 2, j * h / 3, R - .7), (-W / 2, j * h / 3 + .7, R - .7), (W / 2, j * h / 3 + .7, R - .7), PLASTER, OCH)) for j in range(3)]; b.box(W, .5, .9, 0, h, R - .4, PLASTER, np.array(OCH) * .8, bottom=True)
        b.cyl(.82, h, x, 0, z, PLASTER, cr, 16); b.solids.append(S.world(ngon(R + .1, 14, x, z)))
    for i in ('w1137558567', 'w1137558568'): x, z = S.to(osm(i)).mean(0); b.lathe([(4.9, 0), (4.9, 1.1), (4.2, 1.1), (3, .55), (1.4, .2), (.1, .1)], 28, PLASTER, OCH, x, z, smooth=False); b.solids.append(S.world(ngon(4.9, 12, x, z)))
    x, z = S.to((-1314.8, -1603)); # Misra Yantra: stepped spine between two white rimmed semicircles, front to the south
    with b.at(x, 0, z, 180):
        n = 16; [b.box(1.3, 7.6 * (i + 1) / n, 10 / n, 0, 0, 5 - 10 * (i + .5) / n, PLASTER, OCH) for i in range(n)]
        for s in (-1, 1):
            pr = np.array([(s * .65, 6.0), (s * 3.2, 7.0), (s * 5.4, 6.2), (s * 7.2, 3.6), (s * 8.4, 0), (s * .65, 0)]); f = s < 0; T = [[(pr[-1][0], 0, 1.6 + .0), (pr[i][0], pr[i][1], 1.6), (pr[i + 1][0], pr[i + 1][1], 1.6)] for i in range(4)]; b.tri([t[::1 if f else -1] for t in T], PLASTER, OCH); b.tri([[(q[0], q[1], -4.5) for q in t][::-1 if f else 1] for t in T], PLASTER, OCH); top = np.stack([np.c_[pr[:5], np.full(5, 1.6)], np.c_[pr[:5], np.full(5, -4.5)]]); b.grid(top, PLASTER, np.array(OCH) * .85, flip=not f)
            for r in (2.5, 1.55): t = np.linspace(0, np.pi, 15); cc = lambda q, z: np.c_[s * (3.5) + q * np.cos(t), 2.6 + q * np.sin(t) * 1.25, np.full(15, z)]; b.grid(np.stack([cc(r, 1.72), cc(r + .38, 1.72)]), PLASTER, cr, flip=False); b.grid(np.stack([cc(r + .38, 1.72), cc(r, 1.72)]), PLASTER, cr)
            b.quad((s * 3.5 - .6, 0, 1.68), (s * 3.5 + .6, 0, 1.68), (s * 3.5 + .6, 1.9, 1.68), (s * 3.5 - .6, 1.9, 1.68), DARK)
        b.solids.append(S.world(sq(16, 10, x, z)))
    return S

# ---- Digambar Jain Lal Mandir and the white Gauri Shankar temple, at the head of Chandni Chowk facing the Red Fort. Plot surveyed, heights from photographs
@lm('lal_mandir', 'Digambar Jain Lal Mandir', 1800)
def lal(b):
    S = Site(557.7, -4758, 91.5); r = (.44, .05, .035); d = (.34, .035, .03); wh = (.70, .67, .62); R = S.to(grow(osm('w265824666'), -1.5)); b.prism(grow(R, .4), 0, 1.3, RED, DR); b.prism(R, 1.3, 9.4, PLASTER, r); cornice(b, R, 4.9, .5, 1.3, PLASTER, r); cornice(b, R, 8.7, .6, 1.5, PLASTER, r); b.prism(grow(R, .1), 9.4, 10.3, PLASTER, d, [grow(R, -.3)])
    for l in edges(b, R, 5):
        n = max(1, int(l / 3.4)); w = l / n
        for i in range(n): panel(b, w * .9, 3.4, w * .62, 1.8, .9, .05 if b.lod else .4, PLASTER, r, w * (i + .5), 1.4, .45, back=DARK, bcol=(.10, .03, .02), kind='cusp', n=6); panel(b, w * .9, 3.2, w * .62, 1.7, .9, .05 if b.lod else .4, PLASTER, r, w * (i + .5), 5.5, .45, back=DARK, bcol=(.10, .03, .02), kind='cusp', n=6)
    spire(b, 8.6, 17, 0, 9.4, -2, r, d, 13); [spire(b, 7.0, 13.5, s * 10.4, 9.4, -2, r, d) for s in (-1, 1)]; [spire(b, 2.8, 5, s * 5.2, 9.4, 4.4, r, d, 6) for s in (-1, 1)]; [chhatri(b, 1.9, 3.0, x, 9.6, 12.4, 8, PLASTER, r, PLASTER, wh, ONION, .9) for x in (-15.5, 0, 15.5)]
    b.box(3, 1.2, 3, 0, 0, 21, MARBLE, wh); b.box(1.2, 9, 1.2, 0, 1.2, 21, MARBLE, wh, taper=.15); chhatri(b, .8, 1.5, 0, 10.2, 21, 4, MARBLE, wh, MARBLE, wh) # manastambha, the pillar of honour
    b.solids += [S.world(R), S.world(sq(3, 3, 0, 21))]
    x, z = S.to((519.5, -4767.5)); 
    with b.at(x, 0, z, 0): b.box(27, 8.6, 15, 0, 0, 0, MARBLE, wh); b.box(28.4, .6, 16.4, 0, 8.2, 0, MARBLE, wh, bottom=True); [panel(b, 3.0, 5.0, 1.9, 2.4, 1.1, .3, MARBLE, wh, u, .5, 7.86, back=DARK, bcol=(.12, .06, .03), kind='cusp', n=6) for u in (-10.5, -7, -3.5, 0, 3.5, 7, 10.5)]; spire(b, 8.4, 17, 0, 8.6, 0, wh, (.62, .56, .46), 13, MARBLE); [spire(b, 3.4, 7, s * 8.4, 8.6, 2, wh, (.62, .56, .46), 7, MARBLE) for s in (-1, 1)]
    b.solids.append(S.world(sq(27, 15, x, z))); return S

# ---- DLF Gateway Tower, Gurugram: ship shaped, 60 m to the roof on its surveyed plan; the prow leans out as it rises, stone steps up the glass, a crown and a mast
@lm('gateway_tower', 'DLF Gateway Tower', 4200)
def gateway(b):
    S = Site(-13401.2, 12962.0, 8); R = S.to(osm('w121362984')); gl = (.045, .17, .165); st = (.50, .40, .29); H = 56; n = len(R); m = 14 if not b.lod else 5; zz = R[:, 1]; zn = (zz - zz.min()) / np.ptp(zz) # 0 stern (north), 1 prow (south)
    Y = np.linspace(0, 1, m + 1); lean = lambda t: np.c_[R[:, 0] * (1 + .04 * t), R[:, 1] + (zn ** 1.5) * 9.0 * t]; top = lambda t: H * t * (.90 + .10 * zn)
    P = np.stack([np.stack([lean(t)[:, 0], top(t), lean(t)[:, 1]], 1) for t in Y]); P = np.concatenate([P, P[:, :1]], 1); mid = (zn + np.roll(zn, -1)) / 2; C = np.empty((m, n, 3)); 
    for i in range(m): C[i] = np.where((Y[i] < .72 - .95 * mid)[:, None], st, gl)
    glass = np.all(C == np.array(gl), 2)
    for k, mm in ((True, GLASS), (False, CREAM)):
        for i in range(m):
            for j in range(n):
                if glass[i, j] == k: q = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]; b.quad(*q, mm, tuple(C[i, j]))
                if glass[i, j] == k and not k and not b.lod: # square windows in the stone
                    e = q[1] - q[0]; u = q[3] - q[0]; o = np.cross(e, u); o = o / np.linalg.norm(o) * .05; nn = max(1, int(np.linalg.norm(e) / 2.4)); [b.quad(*[q[0] + e * (a + f) / nn + u * g + o for f, g in ((.24, .3), (.76, .3), (.76, .8), (.24, .8))], GLASS, (.03, .09, .09)) for a in range(nn)]
    if not b.lod: [b.bar(P[i, j], P[i, j + 1], .22, STEEL, (.40, .50, .50)) for i in range(1, m) for j in range(n) if glass[min(i, m - 1), j]]
    U = P[-1][:-1]; b.tri([[U.mean(0), U[(i + 1) % n], U[i]][::-1] for i in range(n)], CONC, (.36, .35, .33)); w = [u * [1.06, 1, 1.04] + [0, 4.6, 0] for u in U]; [b.bar(U[i], w[i], .4, STEEL, (.14, .15, .16)) for i in range(n)]; [b.bar(w[i], w[(i + 1) % n], .9, STEEL, (.14, .15, .16)) for i in range(n)]
    c = U.mean(0); b.box(7, 4, 9, c[0], H * .93, c[2], STEEL, (.42, .44, .45)); b.cyl(.55, 9, c[0], H * .95 + 3, c[2], STEEL, (.5, .5, .5), 8, .4); b.cyl(.28, 12, c[0], H * .95 + 12, c[2], STEEL, (.6, .6, .6), 6, .08); b.prism(grow(R, 4), 0, .8, CONC, (.42, .39, .35)); b.solids.append(S.world(grow(R, .5))); return S

# ---- Kartavya Path: the walks of red granite, chain posts, black lamp standards along the road and stone edges on the canals. Canal outlines and road line from the map, lamps at their usual 30 m
@lm('kartavya', 'Kartavya Path', 1500)
def kartavya(b):
    S = Site(-900, -26.6, 87.7); y0 = dem(S.x, S.z); g = (.40, .20, .15); st = (.48, .40, .33); gy = lambda x, z: dem(x, z) - y0; L0, L1 = -720, 700 # along the avenue, + towards India Gate
    ln = lambda u: np.array((-900 + u * np.cos(np.radians(2.05)), -26.6 + u * np.sin(np.radians(2.05)))); nr = np.array((-np.sin(np.radians(2.05)), np.cos(np.radians(2.05)))); X = [(-452, 16), (-1000, 12), (-1360, 14), (-1520, 14)]
    clear = lambda p: all(abs(p[0] - a) > r for a, r in X)
    for s in (-1, 1):
        us = np.arange(L0, L1, 12.0 if not b.lod else 48)
        for a in us:
            u1 = min(a + (12 if not b.lod else 48), L1); p, q = ln(a), ln(u1)
            if not (clear(p) and clear(q)): continue
            o = [S.to(v + nr * s * w) for v, w in ((p, 10.5), (q, 10.5), (q, 15.0), (p, 15.0))]; h = [gy(*(v + nr * s * w)) + .10 for v, w in ((p, 10.5), (q, 10.5), (q, 15.0), (p, 15.0))]; V = [(c[0], y, c[1]) for c, y in zip(o, h)]; b.quad(*(V if s < 0 else V[::-1]), RED, g) if False else b.quad(*(V[::-1] if s < 0 else V[::-1]) if s > 0 else V, RED, g)
        for a in np.arange(L0 + 8, L1, 30):
            p = ln(a) + nr * s * 16.2
            if not clear(p): continue
            x, z = S.to(p); y = gy(*p); k = (.03, .035, .033)
            if b.lod: b.bar((x, y, z), (x, y + 6.4, z), .2, STEEL, k); continue
            b.lathe([(.34, y), (.34, y + .5), (.17, y + .8), (.10, y + 1.3), (.08, y + 4.9), (.16, y + 5.1), (.05, y + 5.3)], 8, STEEL, k, x, z); b.lathe([(.16, y + 5.25), (.30, y + 5.95)], 6, GLASS, (.75, .70, .55), x, z); b.lathe([(.36, y + 5.95), (.22, y + 6.25), (.04, y + 6.6)], 6, STEEL, k, x, z)
        if not b.lod:
            for a in np.arange(L0, L1, 4.0):
                p = ln(a) + nr * s * 10.2
                if clear(p): x, z = S.to(p); y = gy(*p); b.box(.26, .75, .26, x, y, z, CREAM, st)
    for p in CANALS: # coping
        e = np.array(p); n = len(e)
        for i in range(n):
            a, c = e[i], e[(i + 1) % n]; m = max(1, int(np.hypot(*(c - a)) / 45))
            for k in range(m): u, v = a + (c - a) * k / m, a + (c - a) * (k + 1) / m; pu, pv = S.to(u), S.to(v); b.bar((pu[0], gy(*u) + .12, pu[1]), (pv[0], gy(*v) + .12, pv[1]), .75, CREAM, st)
    return S
CANALS = [[tuple(p) for p in np.array(shapely.simplify(g, 1.5).exterior.coords)[:-1]] for *_, g in near('water', -750, -20, 900) if g.geom_type == 'Polygon' and g.area > 1500 and abs(abs(g.centroid.y + 20 + (g.centroid.x + 900) * -.036) - 85) < 45]

# ---- added to the Qutub model: Alai Darwaza (1311, 17.2 m square, red stone banded with marble), the tombs of Imam Zamin and Iltutmish. Plans surveyed
def alai(b, S):
    c = (.43, .165, .105); u, v = S.to(osm('w476004361').mean(0)); y = dem(-4107, 9908) - dem(S.x, S.z)
    with b.at(u, y, v, 7.7):
        w = 17.2; b.box(w + 1.4, 3.1, w + 1.4, 0, -1.2, 0, RED, c); b.box(w, 9.6, w, 0, 1.4, 0, RED, c); b.box(w + .3, .5, w + .3, 0, 10.6, 0, MARBLE); b.prism(sq(w + .1), 11.0, 11.9, RED, c, [sq(w - .8)]); b.prism(ngon(7.2, 8, a0=np.pi / 8), 11.0, 12.2, CREAM, PLA); b.lathe([(6.5 * np.cos(t), 12.2 + 3.7 * np.sin(t)) for t in np.linspace(0, 1.5, 9)] + [(.7, 16.1), (.9, 16.6), (.1, 17.1)], 32, PLASTER, (.50, .42, .33))
        for f in range(4):
            with b.at(0, 0, 0, 90 * f):
                panel(b, 7.0, 9.6, 3.7, 4.0, 2.4, 1.3, RED, c, 0, 1.4, w / 2 + .35, back=DARK, n=12); A = arch(3.7, 2.4, 12) + [0, 5.4]; q = lambda k, z: np.c_[A[:, 0] * k, 5.4 + (A[:, 1] - 5.4) * k, np.full(len(A), z)]; b.grid(np.stack([q(1.05, w / 2 + .39), q(1.22, w / 2 + .39)]), MARBLE); [b.box(.22, 9.0, .08, s * x, 1.6, w / 2 + .38, MARBLE) for s in (-1, 1) for x in (2.5, 3.4)]; stairs(b, 4, 2.4, 2.6, 0, -1, w / 2 + .6, RED, c, 5)
                for s in (-1, 1):
                    for k in range(2): [panel(b, 2.2, 3.9, 1.3, 1.9, .8, .3 if not b.lod else .04, RED, c, s * (4.9 + 2.3 * i), 2.0 + 4.5 * k, w / 2 + .32, back=RED if k else DARK, bcol=np.array(c) * .5, n=6) for i in range(2)]
                for h in (1.5, 6.1, 10.2): [b.box(4.9, .22, .1, s * 6.05, h, w / 2 + .06, MARBLE) for s in (-1, 1)]
    u, v = S.to(osm('w1267633676').mean(0)); y2 = dem(-4087, 9911) - dem(S.x, S.z)
    with b.at(u, y2, v, 7.7): w = 7.3; b.box(w + 1, 1, w + 1, 0, -.6, 0, RED, c); b.box(w, 5.4, w, 0, .4, 0, RED, (.46, .23, .15)); b.box(w + .9, .35, w + .9, 0, 5.2, 0, RED, c, bottom=True); b.prism(ngon(3.5, 8, a0=np.pi / 8), 5.8, 7.4, RED, c); b.lathe([(3.1 * np.cos(t), 7.4 + 2.6 * np.sin(t)) for t in np.linspace(0, 1.5, 7)] + [(.05, 10.9)], 20, MARBLE); [(b.quad((x - .9, .8, w / 2 + .03), (x + .9, .8, w / 2 + .03), (x + .9, 4.4, w / 2 + .03), (x - .9, 4.4, w / 2 + .03), DARK), 0) for f in range(1) for x in (-2.2, 0, 2.2)]
    p = S.to(osm('w1267633674')); b.prism(p, -1, 6.6, RED, (.40, .20, .135), [grow(p, -1.7)]); b.solids += [S.world(p), S.world(grow(S.to(osm('w476004361')), .3)), S.world(S.to(osm('w1267633676')))]
