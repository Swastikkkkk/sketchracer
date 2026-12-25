# Small architectural modelling kit for landmarks.py: everything ends up as flat triangles with colour, surface kind and baked occlusion
import numpy as np, mapbox_earcut as ec, gzip, struct, trimesh, contextlib
RED, MARBLE, CREAM, PLASTER, GOLD, GRASS, WATER, DARK, GLASS, STEEL, CONC, COPPER = range(12)
COL = {RED: (.36, .135, .085), MARBLE: (.74, .71, .65), CREAM: (.56, .43, .28), PLASTER: (.70, .68, .63), GOLD: (.62, .40, .10), GRASS: (.075, .11, .03), WATER: (.03, .11, .13), DARK: (.035, .028, .024), GLASS: (.05, .075, .09), STEEL: (.46, .48, .50), CONC: (.40, .385, .36), COPPER: (.10, .115, .10)}
class B:
    def __init__(s, lod=0): s.V = []; s.C = []; s.K = []; s.N = []; s.M = np.eye(4); s.lod = lod; s.solids = []
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, ry=0, k=1, sy=None): # ry in degrees, +z turns towards +x
        o = s.M; c, n = np.cos(np.radians(ry)), np.sin(np.radians(ry)); T = np.array([[c * k, 0, n * k, x], [0, sy or k, 0, y], [-n * k, 0, c * k, z], [0, 0, 0, 1.]]); s.M = o @ T; yield s; s.M = o
    def tri(s, P, mat, col=None, N=None): # P: (n,3,3). col: one colour, one per triangle or (n,3,3); mat: a number or (n,3)
        P = np.asarray(P, float).reshape(-1, 3, 3)
        if not len(P): return
        Q = P @ s.M[:3, :3].T + s.M[:3, 3]; n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); l = np.linalg.norm(n, axis=1); k = l > 1e-7; Q, n, l = Q[k], n[k], l[k]
        if not len(Q): return
        if N is None: nn = np.repeat((n / l[:, None])[:, None], 3, 1)
        else: R = np.linalg.inv(s.M[:3, :3]).T; nn = (np.asarray(N, float).reshape(-1, 3, 3)[k] @ R.T); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9)
        c = np.asarray(COL[mat] if col is None else col, float); c = np.broadcast_to(c, (len(k), 3))[k] if c.ndim == 1 else c[k]; s.V.append(Q); s.N.append(nn); s.C.append(c if c.ndim == 3 else np.repeat(c[:, None], 3, 1)); s.K.append(np.asarray(mat)[k] if np.ndim(mat) else np.full((len(Q), 3), mat))
    def quad(s, a, b, c, d, mat, col=None): s.tri([[a, b, c], [a, c, d]], mat, col)
    def grid(s, P, mat, col=None, N=None, flip=False): # P (r,c,3)
        a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]; f = (lambda a, b, c, d: np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])); o = (lambda A: f(A[:-1, :-1], A[1:, :-1], A[1:, 1:], A[:-1, 1:]) if flip else f(A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1])); 
        if col is not None and np.ndim(col) == 3: col = np.concatenate([np.asarray(col).reshape(-1, 3)] * 2)
        s.tri(o(P), mat, col, None if N is None else o(N))
    def box(s, w, h, d, x=0, y=0, z=0, mat=RED, col=None, top=True, bottom=False, taper=0): # y: underside
        a, b, e = w / 2, d / 2, taper; L = [[-a, 0, b], [a, 0, b], [a, 0, -b], [-a, 0, -b]]; U = [[-a + e, h, b - e], [a - e, h, b - e], [a - e, h, -b + e], [-a + e, h, -b + e]]; o = np.array([x, y, z]); L, U = np.array(L) + o, np.array(U) + o
        for i in range(4): j = (i + 1) % 4; s.quad(L[i], L[j], U[j], U[i], mat, col)
        if top: s.quad(*U, mat, col)
        if bottom: s.quad(*L[::-1], mat, col)
    def prism(s, R, y0, y1, mat=RED, col=None, holes=(), top=True, wall=True, topmat=None, topcol=None): # R: ring in x,z
        rings = [orient(R, 1)] + [orient(h, -1) for h in holes]
        if wall:
            for r in rings:
                q = np.roll(r, -1, 0); n = len(r); A = np.c_[r[:, 0], np.full(n, y0), r[:, 1]]; D = np.c_[q[:, 0], np.full(n, y0), q[:, 1]]; U = A.copy(); W = D.copy(); U[:, 1] = W[:, 1] = y1; s.tri(np.concatenate([np.stack([A, D, W], 1), np.stack([A, W, U], 1)]), mat, col)
        if top:
            pts = np.concatenate(rings); T = ec.triangulate_float64(pts, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3); P = np.c_[pts[:, 0], np.full(len(pts), y1), pts[:, 1]][T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[n < 0] = P[n < 0][:, ::-1]; s.tri(P, topmat if topmat is not None else mat, topcol if topcol is not None else col)
    def lathe(s, prof, n=24, mat=MARBLE, col=None, x=0, z=0, smooth=True, stripe=None, a0=0, rib=0, ribn=16): # prof: (r, y) going up; stripe: (every, colour)
        n = n if not s.lod else max(6, n // 2); p = np.array(prof, float); a = a0 + np.arange(n + 1) / n * 2 * np.pi; R = p[:, :1] * (1 + rib * np.abs(np.cos(a * ribn / 2))[None]); P = np.stack([x + R * np.sin(a), np.repeat(p[:, 1:2], n + 1, 1), z + R * np.cos(a)], 2); N = None
        if smooth: d = np.gradient(p, axis=0); nr, ny = d[:, 1], -d[:, 0]; l = np.maximum(np.hypot(nr, ny), 1e-9); N = np.stack([(nr / l)[:, None] * np.sin(a), np.repeat((ny / l)[:, None], n + 1, 1), (nr / l)[:, None] * np.cos(a)], 2)
        c = col
        if stripe: base = np.array(COL[mat] if col is None else col); c = np.broadcast_to(base, (len(p) - 1, n, 3)).copy(); c[:, ::stripe[0]] = stripe[1]
        s.grid(P, mat, c, N)
    def cyl(s, r, h, x=0, y=0, z=0, mat=RED, col=None, n=10, r1=None, cap=True, smooth=True): r1 = r if r1 is None else r1; s.lathe([(r, y), (r1, y + h)] + ([(1e-3, y + h)] if 0 else []), n, mat, col, x, z, smooth); cap and s.disc(r1, x, y + h, z, mat, col, n)
    def disc(s, r, x, y, z, mat, col=None, n=16): n = n if not s.lod else max(6, n // 2); a = np.arange(n + 1) / n * 2 * np.pi; P = np.stack([x + r * np.sin(a), np.full(n + 1, y), z + r * np.cos(a)], 1); s.tri(np.stack([np.repeat([[x, y, z]], n, 0), P[:-1], P[1:]], 1), mat, col)
    def bar(s, a, b, t, mat=STEEL, col=None, n=4): # strut
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0] if abs(d[1]) < .95 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); w = np.arange(n + 1) / n * 2 * np.pi + .785; o = (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v) * t / 2 * 1.2; s.grid(np.stack([a + o, b + o]), mat, col)
def orient(r, sg): r = np.asarray(r, float); r = r[:-1] if np.allclose(r[0], r[-1]) else r; q = np.roll(r, -1, 0); A = np.sum(r[:, 0] * q[:, 1] - q[:, 0] * r[:, 1]); return r if A * sg < 0 else r[::-1] # +1: edge direction e with outside at (-ez, ex)
def arch(w, rise, n, kind='mughal'):
    t = np.linspace(-1, 1, n + 1); u = np.abs(t); c = np.sqrt(np.maximum(0, 1 - u * u)); y = c if kind == 'round' else .80 * c + .20 * (1 - u)
    if kind == 'cusp': y = y - .09 * np.abs(np.sin(np.arccos(np.clip(t, -1, 1)) * 4.5)) * (u < .995)
    return np.c_[t * w / 2, y * rise]
def panel(b, w, h, aw, sp, rise, depth, mat, col=None, x=0, y=0, z=0, back=DARK, bcol=None, kind='mughal', n=10, inner=None, icol=None): # wall piece w x h with an arched recess, front at z
    n = max(4, n // 2) if b.lod else n; A = arch(aw, rise, n, kind) + [0, sp]; H = w / 2; a = aw / 2; inner = mat if inner is None else inner; icol = col if icol is None and inner == mat else icol
    with b.at(x, y, z):
        for s in (-1, 1): p = [(-H, 0, 0), (-a, 0, 0), (-a, sp, 0), (-H, sp, 0)] if s < 0 else [(a, 0, 0), (H, 0, 0), (H, sp, 0), (a, sp, 0)]; H > a and b.quad(*p, mat, col)
        X = np.r_[-H, A[:, 0], H]; Y = np.r_[sp, A[:, 1], sp]; lo = np.c_[X, Y, 0 * X]; hi = np.c_[X, np.full(len(X), h), 0 * X]; b.grid(np.stack([lo, hi]), mat, col)
        E = np.r_[[[-a, 0]], A, [[a, 0]]]; f = np.c_[E, np.zeros(len(E))]; k = np.c_[E, np.full(len(E), -depth)]
        if depth: b.grid(np.stack([f, k]), inner, icol, flip=True)
        if back is not None: c = np.array([0, sp * .5, -depth]); b.tri(np.stack([np.repeat(c[None], len(E), 0), k, np.roll(k, -1, 0)], 1)[:, ::-1], back, bcol)
ONION = [(1.0, 0), (1.05, .10), (1.10, .26), (1.09, .45), (1.0, .66), (.84, .86), (.62, 1.04), (.38, 1.19), (.17, 1.31), (.05, 1.42)]
PERS = [(1.0, 0), (1.03, .12), (1.03, .30), (.985, .5), (.88, .70), (.72, .88), (.52, 1.03), (.30, 1.14), (.12, 1.21), (.04, 1.26)]
HEMI = [(np.cos(t), np.sin(t)) for t in np.linspace(0, 1.55, 9)]
def dome(b, r, y, prof=ONION, mat=MARBLE, col=None, x=0, z=0, n=28, h=1, stripe=None, fin=True, lotus=True):
    pr = prof if not b.lod else prof[::2] + [prof[-1]]; b.lathe([(p * r, y + q * r * h) for p, q in pr], n, mat, col, x, z, stripe=stripe); t = y + prof[-1][1] * r * h
    if lotus and not b.lod: b.lathe([(r * .05, t - r * .13 * h), (r * .30, t - r * .10 * h), (r * .26, t - r * .04 * h), (r * .06, t)], 12, mat, col, x, z)
    if fin: b.lathe([(r * .05, t - .02), (r * .10, t + r * .05), (r * .035, t + r * .10), (r * .075, t + r * .16), (r * .03, t + r * .22), (.02, t + r * .42)], 6, GOLD, None, x, z)
def chhatri(b, r, h, x=0, y=0, z=0, sides=8, mat=RED, col=None, dmat=MARBLE, dcol=None, prof=ONION, dh=1, eave=1.45, a0=None): # domed kiosk; h: column height
    a0 = np.pi / sides if a0 is None else a0; ring = lambda R: [(x + R * np.sin(a0 + i * 2 * np.pi / sides), z + R * np.cos(a0 + i * 2 * np.pi / sides)) for i in range(sides)]
    b.prism(ring(r * 1.18), y, y + h * .10, mat, col)
    for px, pz in ring(r): b.cyl(r * .10, h * .84, px, y + h * .10, pz, mat, col, 5, cap=False)
    R1 = np.array(ring(r * 1.12)); E = np.array(ring(r * eave)); q = lambda A, Y: np.c_[A[:, 0], np.full(len(A), Y), A[:, 1]][list(range(sides)) + [0]]; t = y + h * .90; b.grid(np.stack([q(E, t - h * .10), q(R1, t + h * .07)]), mat, col); b.grid(np.stack([q(R1 * 0 + np.array(ring(r * .9)), t), q(E, t - h * .11)]), mat, np.array(COL[mat] if col is None else col) * .55, flip=False); b.prism(ring(r * 1.04), t, t + h * .20, mat, col); dome(b, r * .92, t + h * .20, prof, dmat, dcol, x, z, 14, dh)
def merlons(b, L, y, z, mat, col=None, w=1.1, h=1.5, t=.35): # row along x from 0 to L, pointed
    if b.lod: b.box(L, h * .7, t, L / 2, y, z, mat, col); return
    n = max(1, int(L / (w * 1.25))); st = L / n; x = (np.arange(n) + .5) * st; o = np.array([[-.5, 0], [.5, 0], [.5, .55], [0, 1.], [-.5, .55]]) * [w, h]; F = [(0, 1, 2), (0, 2, 4), (4, 2, 3)]; P = []
    for q, sg in ((z + t / 2, 1), (z - t / 2, -1)):
        for f in F: P.append(np.stack([np.stack([x + o[i, 0], np.full(n, y + o[i, 1]), np.full(n, q)], 1) for i in (f if sg > 0 else f[::-1])], 1))
    for i, j in ((2, 3), (3, 4)): a, c = o[i], o[j]; g = lambda p, q: np.stack([x + p[0], np.full(n, y + p[1]), np.full(n, q)], 1); P += [np.stack([g(a, z + t / 2), g(a, z - t / 2), g(c, z - t / 2)], 1), np.stack([g(a, z + t / 2), g(c, z - t / 2), g(c, z + t / 2)], 1)]
    b.tri(np.concatenate(P), mat, col)
def edges(b, R, minl=0): # walks a ring: frame with x along the wall from its start, z outwards
    r = orient(R, 1)
    for i in range(len(r)):
        a, c = r[i], r[(i + 1) % len(r)]; e = c - a; l = np.hypot(*e)
        if l <= minl: continue
        with b.at(a[0], 0, a[1], np.degrees(np.arctan2(-e[1], e[0]))): yield l
def grow(R, d): import shapely; p = shapely.Polygon(R).buffer(d, join_style=2, mitre_limit=2.5); p = max(p.geoms, key=lambda g: g.area) if p.geom_type != 'Polygon' else p; return np.array(p.exterior.coords)[:-1]
def cornice(b, R, y, h, out, mat, col=None): # sloping stone eave
    a, c = grow(R, .02), grow(R, out)
    b.prism(c, y + h * .35, y + h, mat, col, top=False); b.prism(c, y, y + h, mat, col, wall=False, top=True)
    if len(a) == len(c): 
        for i in range(len(c)): j = (i + 1) % len(c); k = np.argmin(np.hypot(*(a - c[i]).T)); m = np.argmin(np.hypot(*(a - c[j]).T)); b.tri([[(a[k][0], y, a[k][1]), (c[j][0], y + h * .35, c[j][1]), (c[i][0], y + h * .35, c[i][1])], [(a[k][0], y, a[k][1]), (a[m][0], y, a[m][1]), (c[j][0], y + h * .35, c[j][1])]], mat, np.array(COL[mat] if col is None else col) * .6); 
def stairs(b, w, h, run, x, y, z, mat, col=None, n=None): # climbing towards -z, foot at z + run
    n = n or max(3, int(h / .5)); n = min(n, 5) if b.lod else n
    for i in range(n): b.box(w, h * (n - i) / n, run / n, x, y, z + run * (i + .5) / n, mat, col)
# ---- occlusion, welding, packing
def finish(b, rays=40, reach=14, ground=True, seed=1):
    V = np.concatenate(b.V); N = np.concatenate(b.N); C = np.concatenate(b.C); K = np.concatenate(b.K); P = V.reshape(-1, 3); n = N.reshape(-1, 3); c = C.reshape(-1, 3); k = K.reshape(-1); cen = np.repeat(V.mean(1), 3, 0)
    key = np.c_[np.round(P * 64), np.round(n * 100), np.round(c * 200), k].astype(np.int64); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); P, n, c, k, cen = P[ix], n[ix], c[ix], k[ix], cen[ix]; T = inv.reshape(-1, 3)
    m = trimesh.Trimesh(V.reshape(-1, 3), np.arange(len(V) * 3).reshape(-1, 3), process=False); rng = np.random.default_rng(seed); d = rng.normal(size=(rays, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); from trimesh.ray.ray_pyembree import RayMeshIntersector; I = RayMeshIntersector(m, scale_to_box=False); s = np.zeros(len(P)); w = np.zeros(len(P)); e = cen - P; el = np.linalg.norm(e, axis=1, keepdims=True); O = P + e * np.minimum(.35, 2.2 / np.maximum(el, 1e-6)) + n * .06 # sampled a little inside the face, so a big wall is not darkened by what its corners touch
    for q in d: D = n + q * .98; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-6); loc, ir, _ = I.intersects_location(O, D, multiple_hits=False); t = np.full(len(P), 1e9); t[ir] = np.linalg.norm(loc - O[ir], axis=1); g = np.where((D[:, 1] < -.02) & ground, O[:, 1] / np.maximum(-D[:, 1], .02), 1e9); s += np.minimum(1, t / reach) ** .6 * np.where(g < t, .45 + .55 * np.minimum(1, g / 12), 1)
    ao = np.round(np.clip(s / rays, .06, 1) * 31) / 31; P = P.copy(); P[np.abs(P[:, 1]) < 1e-6, 1] = -2.5 if ground else 0; return P, n, c, k, ao, T
def pack(path, lods, meta):
    H = []; body = b''; tri = []
    for P, n, c, k, ao, T in lods:
        lo, hi = P.min(0), P.max(0); st = .01 if (hi - lo).max() < 650 else .02; q = np.round((P - lo) / st).astype('<u2'); hi = lo + st * 65535; first = np.unique(T.reshape(-1), return_index=True)[1]; o = np.argsort(first); inv = np.empty_like(o); inv[o] = np.arange(len(o)); q, n, c, k, ao, T = q[o], n[o], c[o], k[o], ao[o], inv[T]; P = P[o]; nn = np.round(n * 127).astype(np.int8); cc = np.round(np.sqrt(np.clip(c, 0, 1)) * 255).astype(np.uint8); I = T.astype('<u4' if len(P) > 65535 else '<u2'); H.append(dict(n=len(P), i=int(T.size), w=4 if len(P) > 65535 else 2, lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi])); tri.append(len(T))
        # delta coded per component so that gzip works
        dl = lambda a: np.diff(a.astype(np.int64), axis=0, prepend=0); body += dl(q).astype('<u2').T.tobytes() + nn.T.tobytes() + cc.T.tobytes() + np.round(ao * 255).astype(np.uint8).tobytes() + k.astype(np.uint8).tobytes() + dl(I.reshape(-1)).astype(I.dtype).tobytes()
    import json; h = json.dumps(H).encode(); h += b' ' * (-len(h) % 4); raw = struct.pack('<II', 0x314d4c4e, len(h)) + h + body; z = gzip.compress(raw, 9, mtime=0); open(path, 'wb').write(z); return tri, len(z)
