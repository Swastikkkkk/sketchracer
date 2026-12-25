# Dhora 4x4: our own design, modelled here from flat plates, no source model. Used by bake_cars.py.
# Metres, x left, y up, z forward; y 0 is the ground, the front axle is at FZ and the rear one at RZ.
import numpy as np, shapely, shapely.geometry as G
FZ, RZ, WR = 1.20, -1.25, .395
def build(B):
    M, cat, smooth, box, liner, seat = B['M'], B['cat'], B['smooth'], B['box'], B['liner'], B['seat']; out = []
    FR = dict(side=lambda u, v, w: np.stack([w, v, u], -1), face=lambda u, v, w: np.stack([u, v, w], -1), top=lambda u, v, w: np.stack([u, w, v], -1))
    def bend(P): # one shape for all parts: tumblehome, barrel sides, plan taper, roof and bonnet crown
        P = P.copy(); x, y, z = P[..., 0], P[..., 1], P[..., 2]; k = np.clip((y - 1.13) / .68, 0, 1.1); f = 1 - .125 * k - .055 * np.clip((z - .75) / 1.1, 0, 1.2) ** 2 - .03 * np.clip((-z - .9) / .95, 0, 1.1) ** 2
        f = f - .018 * np.clip((.72 - y) / .3, 0, 1.2) ** 2; P[..., 1] = y - np.where(y > 1.02, .030 * (x / .7) ** 2, 0) * np.where(y > 1.5, 1.2, np.clip((z - .5) / .15, 0, 1)) + np.where(y > 1.6, -.028 * ((z + .65) / 1.05) ** 2, 0); P[..., 0] = x * f; return P
    def rnd(p, r, q=5): return p.buffer(-r, quad_segs=q).buffer(2 * r, quad_segs=q).buffer(-r, quad_segs=q) if r else p
    def ring(c, cw, L=.09):
        p = np.array(c.coords)[:-1]; a2 = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p[::-1] if (a2 < 0) != cw else p; o = []
        for a, b in zip(p, np.roll(p, -1, 0)):
            n = max(1, int(np.ceil(np.hypot(*(b - a)) / L))); o += [a + (b - a) * i / n for i in range(n)]
        p = np.array(o); d = np.roll(p, -1, 0) - p; k = np.hypot(*d.T) > 1e-5; p = p[k]; d = np.roll(p, -1, 0) - p; d /= np.hypot(*d.T)[:, None]; e = np.roll(d, 1, 0); n = np.stack([-(d[:, 1] + e[:, 1]), d[:, 0] + e[:, 0]], 1); n /= np.maximum(np.sum(n * np.stack([-d[:, 1], d[:, 0]], 1), 1), .45 * np.hypot(*n.T))[:, None]; return p, n
    def turn(T, d): f = np.einsum('ij,ij->i', np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), d) < 0; T = T.copy(); T[f] = T[f][:, ::-1]; return T
    def plate(p, fr, w0, w1, mat, b=.012, mir=False, ang=38, flat=False, rounds=0, back=False): # extruded outline with a rounded outer edge
        p = rnd(p if isinstance(p, shapely.Geometry) else G.Polygon(p), rounds); s = 1 if w1 > w0 else -1; T = []
        for q in (p.geoms if hasattr(p, 'geoms') else [p]):
            R = [ring(q.exterior, False)] + [ring(c, True) for c in q.interiors]; ins = []
            for P, n in R:
                pr = [(0, w0)] + [(b * (1 - np.cos(t)), w1 - s * b * (1 - np.sin(t))) for t in np.linspace(0, np.pi / 2, 4)]; Q = np.stack([np.concatenate([P + n * d, np.full((len(P), 1), w)], 1) for d, w in pr], 1); a, bb, c, d = Q[:, :-1], np.roll(Q, -1, 0)[:, :-1], np.roll(Q, -1, 0)[:, 1:], Q[:, 1:]; t = np.concatenate([np.stack([a, bb, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]); T.append(turn(t, np.concatenate([np.stack([np.broadcast_to(np.append(-k, .3 * s), a.shape[1:]) for k in n]).reshape(-1, 3)] * 2))); ins.append(P + n * b)
            c = G.Polygon(ins[0], ins[1:]); c = c if c.is_valid else c.buffer(0); t = [np.array(g.exterior.coords)[:3] for g in shapely.constrained_delaunay_triangles(c).geoms]
            for w, e in [(w1, s)] + ([(w0, -s)] if back else []): q3 = np.array([np.concatenate([x, np.full((3, 1), w)], 1) for x in t]); T.append(turn(q3, np.tile([0., 0, e], (len(q3), 1))))
        T = np.concatenate(T)
        for _ in range(5): # split long edges so that the panels can bend
            e = np.linalg.norm(T - np.roll(T, -1, 1), axis=2); big = e > .14
            if not big.any(): break
            k = e.argmax(1); r = np.arange(len(T)); A, Bb, C = T[r, k], T[r, (k + 1) % 3], T[r, (k + 2) % 3]; m = (A + Bb) / 2; g = e.max(1) > .14; T = np.concatenate([T[~g], np.stack([A, m, C], 1)[g], np.stack([m, Bb, C], 1)[g]])
        X = FR[fr](T[..., 0], T[..., 1], T[..., 2]); X = X if fr == 'face' else X[:, ::-1]; add(X if flat else bend(X), mat, mir, ang)
    def add(X, mat, mir=False, ang=38):
        n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); X = X[np.linalg.norm(n, axis=1) > 1e-10]; S = smooth(X, M[mat], ang); out.append(S)
        if mir: out.append(S.move(np.diag([-1., 1, 1])))
    def put(S, mir=False, bd=True):
        if bd: S = B['Soup'](bend(S.T), S.N, S.m, S.p)
        out.append(S); mir and out.append(S.move(np.diag([-1., 1, 1])))
    bx = lambda lo, hi, mat, bev=.012, mir=False, bd=True: put(box(lo, hi, mat, bev), mir, bd)
    def tube(pts, r, mat, mir=False, n=10):
        p = np.array(pts, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, [0.02, 1, .03]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u); a = np.arange(n + 1) / n * 2 * np.pi; P = p[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); add(B['grid'](P), mat, mir, 60)
    rect = lambda a, b, c, d: G.box(min(a, c), min(b, d), max(a, c), max(b, d))
    def arch(z, r, top, w): return G.Polygon([(z - r * 1.10, 0), (z - r * 1.06, WR + .10), (z - r * w, top), (z + r * w, top), (z + r * 1.06, WR + .10), (z + r * 1.10, 0)])
    ra, fa = arch(RZ, .50, .925, .60), arch(FZ, .50, .925, .60)
    # ---- tub: quarter panels, sills and doors with real gaps
    tub = rnd(G.Polygon([(-1.84, .50), (-1.86, .62), (-1.86, 1.13), (.62, 1.13), (.62, .44), (-.72, .44)]).difference(ra), .018); door = rnd(G.Polygon([(.52, 1.13), (.55, .80), (.50, .53), (-.42, .53), (-.52, .66), (-.52, 1.13)]), .035); gap = .0045
    plate(tub.difference(door.buffer(gap)), 'side', .70, .815, 'paint', .007, True); plate(door, 'side', .72, .817, 'paint', .007, True); bx((.62, .46, -.60), (.80, 1.12, .60), 'void', .01, True)
    crease = [(-1.80, 1.012), (.60, 1.012), (.60, 1.030), (-1.80, 1.030)]; plate(G.Polygon(crease).difference(G.box(-.53, 1, -.515, 1.1)).difference(G.box(.515, 1, .53, 1.1)), 'side', .80, .8225, 'paint', .006, True)
    plate(rect(-.50, .565, .47, .625), 'side', .80, .836, 'plast', .010, True, rounds=.012) # rubbing strip
    bx((.815, .945, -.455), (.846, .972, -.315), 'gloss', .008, True); bx((.812, .930, -.44), (.8175, .986, -.33), 'void', .003, True)
    for y in (.72, .93): bx((.80, y, .515), (.838, y + .05, .60), 'plast', .008, True)
    # ---- wings: a step lower than the bonnet, squared off, with black cladding round all four wheels
    wing = rnd(G.Polygon([(.60, .44), (.60, 1.055), (1.70, 1.025), (1.80, .98), (1.82, .72), (1.70, .62), (1.70, .44)]).difference(fa), .02); plate(wing, 'side', .52, .835, 'paint', .022, True)
    for a, lim in ((fa, (.62, 1.84)), (ra, (-1.88, -.70))): clad = a.buffer(.062, join_style=2).difference(a.buffer(-.004, join_style=2)).intersection(G.box(lim[0], .445, lim[1], 1.2)); plate(rnd(clad, .008), 'side', .74, .905, 'plast', .016, True)
    bx((.834, .955, .70), (.842, .995, .90), 'gloss', .004, True); [bx((.840, .961 + i * .011, .715), (.846, .966 + i * .011, .885), 'plast', .002, True) for i in range(3)]; bx((.834, .90, 1.735), (.850, .955, 1.785), 'amber', .005, True)
    # ---- bonnet, with a flat raised panel, and the scuttle
    plate([(-.665, .625), (.665, .625), (.655, 1.72), (.60, 1.775), (-.60, 1.775), (-.655, 1.72)], 'top', .98, 1.128, 'paint', .030, rounds=.02); plate([(-.40, .70), (.40, .70), (.34, 1.62), (-.34, 1.62)], 'top', 1.11, 1.150, 'paint', .016, rounds=.05)
    for x in (.14, .20, .26): plate(rect(x, .80, x + .022, 1.12), 'top', 1.13, 1.1535, 'void', .003, True)
    bx((-.70, 1.08, .545), (.70, 1.128, .632), 'plast', .01)
    for z in (1.50,): bx((.648, 1.035, z), (.682, 1.105, z + .05), 'plast', .008, True) # catches
    # ---- face: a full-width black band with square lamps joined by a light line, three broad bars under it
    face = rnd(rect(-.80, .625, .80, 1.045), .03); band = rnd(rect(-.755, .80, .755, .985), .03); low = rnd(rect(-.50, .655, .50, .765), .025); plate(face.difference(band).difference(low), 'face', 1.70, 1.800, 'paint', .012); bx((-.79, .63, 1.66), (.79, 1.035, 1.735), 'void', .01)
    plate(band.buffer(-.004).difference(rect(-.40, .815, .40, .915)), 'face', 1.73, 1.782, 'gloss', .006); plate(rect(-.41, .81, .41, .92), 'face', 1.73, 1.744, 'mesh', .002); [plate(rect(-.395, y, .395, y + .016), 'face', 1.74, 1.776, 'gloss', .004) for y in (.838, .872)]
    plate(rect(-.44, .938, .44, .950), 'face', 1.77, 1.787, 'head', .003)
    for x in (.475, .610):
        q = rnd(G.box(x, .825, x + .118, .943), .02); plate(q, 'face', 1.75, 1.7845, 'chrome', .008, True); plate(q.buffer(-.014), 'face', 1.775, 1.7875, 'head', .006, True)
    plate(low.buffer(-.002), 'face', 1.73, 1.745, 'mesh', .002); [plate(rect(x - .010, .655, x + .010, .765), 'face', 1.73, 1.790, 'paint', .006) for x in (-.25, 0, .25)]
    # ---- bumpers, skid plate, tow eyes, steps
    plate(rnd(G.Polygon([(-.90, .50), (-.90, .655), (.90, .655), (.90, .50), (.70, .425), (-.70, .425)]), .02), 'face', 1.66, 1.925, 'plast', .035); plate(rnd(rect(-.36, .515, .36, .60), .02), 'face', 1.90, 1.932, 'void', .006); plate(G.Polygon([(-.33, .385), (.33, .385), (.40, .50), (-.40, .50)]), 'face', 1.80, 1.940, 'alum', .02, rounds=.015)
    for x in (.46,): bx((x, .50, 1.90), (x + .035, .575, 1.985), 'red', .012, True)
    plate(rnd(rect(.60, .53, .72, .60), .015), 'face', 1.90, 1.930, 'gloss', .006, True); plate(rnd(rect(.612, .54, .708, .59), .012), 'face', 1.91, 1.934, 'head', .006, True)
    plate(rnd(G.Polygon([(-.90, .48), (-.90, .62), (.90, .62), (.90, .48), (.74, .42), (-.74, .42)]), .02), 'face', -1.74, -1.965, 'plast', .032); bx((.70, .535, -1.972), (.80, .565, -1.955), 'red', .004, True)
    plate(rnd(rect(-.62, .355, .64, .405), .015), 'side', .70, .895, 'plast', .014, True, back=True); [bx((.50, .37, z), (.74, .41, z + .05), 'plast', .01, True) for z in (-.45, .42)]; [bx((.76, .404, z), (.875, .409, z + .16), 'gun', .002, True) for z in (-.42, -.10, .22)]
    # ---- tail: side-hinged gate, tall lamps, spare wheel
    back_ = rnd(rect(-.80, .52, .80, 1.13), .02); gate = rnd(rect(-.60, .56, .60, 1.13), .025); plate(back_.difference(gate.buffer(gap)), 'face', -1.78, -1.864, 'paint', .010); plate(gate, 'face', -1.78, -1.866, 'paint', .008); bx((-.78, .54, -1.80), (.78, 1.12, -1.76), 'void', .01)
    t = rnd(rect(.648, .72, .775, 1.06), .02); plate(t, 'face', -1.84, -1.884, 'gloss', .008, True); plate(rnd(rect(.660, .885, .763, 1.048), .014), 'face', -1.87, -1.892, 'brake', .006, True); plate(rect(.660, .825, .763, .875), 'face', -1.87, -1.890, 'amber', .006, True); plate(rect(.660, .735, .763, .815), 'face', -1.87, -1.890, 'lens', .006, True)
    bx((-.52, .66, -1.872), (-.24, .77, -1.862), 'gloss', .004); bx((.52, .96, -1.905), (.585, 1.0, -1.86), 'gloss', .008)
    for y in (.68, .98): bx((-.69, y, -1.89), (-.56, y + .05, -1.855), 'plast', .008)
    sp = B['wheel'](dict(R=.375, W=.235, rr=.375 * .64, rim='block', lug=1), 1); sp = sp[sp.p == 1]; sp = sp[~np.isin(sp.m, [M['disc']])]; sp.p[:] = 0; sp.m[sp.m == M['rubber']] = M['plast']; out.append(sp.move([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], (.06, .955, -2.005))); bx((-.02, .90, -1.98), (.14, 1.01, -1.86), 'plast', .02, bd=False)
    # ---- windscreen, hard top and glass
    ws = lambda y: .615 - .26 * (y - 1.12) / .66 # the screen leans back
    def lean(fn, k): # plates built upright at z 0, then leaned
        n = len(out); fn()
        for S in out[n:]: S.T[..., 2] += k(S.T[..., 1])
        for i in range(n, len(out)): out[i] = smooth(out[i].T, out[i].m, 38)
    fr = rnd(G.Polygon([(-.735, 1.115), (.735, 1.115), (.735, 1.775), (-.735, 1.775)]), .03); gl = rnd(G.box(-.672, 1.165, .672, 1.715), .035)
    lean(lambda: (plate(fr.difference(gl), 'face', -.045, .012, 'gloss', .010), plate(gl.buffer(.006), 'face', -.012, -.006, 'glass', .001)), ws)
    for x in (-.42, .16): lean(lambda: (bx((x, 1.172, .004), (x + .46, 1.182, .016), 'plast', .003), bx((x - .01, 1.150, .0), (x + .02, 1.19, .02), 'plast', .006)), ws)
    top = rnd(G.Polygon([(.605, 1.132), (.36, 1.80), (-1.76, 1.80), (-1.845, 1.132)]), .025); w1 = rnd(G.Polygon([(.515, 1.150), (.535, 1.165), (.325, 1.725), (-.455, 1.725), (-.455, 1.150)]), .03); w2 = rnd(G.Polygon([(-.62, 1.215), (-.62, 1.70), (-1.60, 1.70), (-1.665, 1.215)]), .05)
    plate(top.difference(w1).difference(w2), 'side', .70, .795, 'plast', .012, True); plate(w1.buffer(.006), 'side', .768, .776, 'glass', .001, True); plate(w2.buffer(.006), 'side', .776, .784, 'glass', .001, True); plate(rect(-.475, 1.14, -.462, 1.79), 'side', .78, .7965, 'void', .001, True)
    plate([(-.795, .385), (.795, .385), (.795, -1.795), (-.795, -1.795)], 'top', 1.76, 1.835, 'plast', .035, rounds=.06); [plate(rnd(rect(x - .035, .20, x + .035, -1.62), .02), 'top', 1.82, 1.848, 'plast', .010) for x in (-.45, -.15, .15, .45)]
    rw = rnd(rect(-.56, 1.20, .56, 1.68), .04); rk = lambda y: -1.858 + .085 * (y - 1.13) / .67; lean(lambda: (plate(rnd(rect(-.79, 1.128, .79, 1.80), .02).difference(rw), 'face', .06, -.004, 'plast', .010), plate(rw.buffer(.006), 'face', .012, .006, 'glass', .001)), rk); bx((-.12, 1.735, -1.815), (.12, 1.758, -1.79), 'red', .004)
    # ---- mirrors, handles, aerial
    bx((.80, 1.175, .44), (1.02, 1.36, .53), 'gloss', .035, True, False); bx((.825, 1.195, .4365), (1.0, 1.34, .4415), 'mirror', .002, True, False); bx((.74, 1.15, .45), (.84, 1.20, .52), 'plast', .012, True, False); tube([(.60, 1.09, .60), (.605, 1.4, .55), (.61, 1.72, .50)], .0035, 'gloss', False, 6)
    # ---- cabin
    for s in (1, -1): out.append(seat(.36 * s, .80, -.22, .22))
    for s in (1, -1): bx((.12 * s - .0 if s > 0 else -.62, .72, -1.20), (.62 if s > 0 else -.12, .86, -.74), 'seat', .04); bx((.12 if s > 0 else -.62, .82, -1.30), (.62 if s > 0 else -.12, 1.34, -1.18), 'seat', .04)
    bx((-.70, .92, .28), (.70, 1.118, .60), 'plast', .05); bx((-.13, .55, -.5), (.13, .82, .36), 'plast', .04); bx((-.72, .50, -1.78), (.72, .56, .62), 'void', .01); bx((.64, .56, -1.76), (.72, 1.12, -.55), 'plast', .02, True)
    for z in (-.50, -1.40): tube([(.60, 1.0, z), (.60, 1.60, z), (.55, 1.70, z), (.40, 1.725, z), (0, 1.73, z)], .024, 'gun', True)
    # ---- ladder frame, axles, exhaust, arch liners
    bx((.34, .40, -1.85), (.44, .50, 1.75), 'void', .01, True, False); bx((-.72, .42, -1.80), (.72, .47, 1.70), 'void', .01, False, False)
    for z in (FZ, RZ): tube([(-.70, WR, z), (-.3, WR, z), (0, WR, z), (.3, WR, z), (.70, WR, z)], .042, 'gun'); bx((-.02, WR - .13, z - .13), (.22, WR + .13, z + .13), 'gun', .06, False, False); tube([(.52, WR + .06, z + .10), (.50, .62, z + .12), (.48, .80, z + .14)], .030, 'red', True)
    tube([(-.42, .40, -.6), (-.52, .40, -1.2), (-.60, .39, -1.7), (-.62, .37, -2.0)], .028, 'alum')
    for z in (FZ, RZ): out.append(liner(dict(R=WR, y=.02, z=z, x1=.88), .50, .085))
    for z in (-1.80,): bx((.66, .22, z - .012), (.88, .50, z), 'plast', .004, True, False)
    return cat(*out)
