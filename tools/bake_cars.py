# Source models (CC BY 4.0, listed in src/game/cars.js) -> public/a/mdl/<id>.glb, three levels of detail each.
#   python3 tools/bake_cars.py SRC_DIR [id ...]      needs: bpy numpy scipy embreex meshoptimizer pillow
# Body space: metres, +x driver's left, +y up, +z forward, y 0 = ground, z 0 = centre of mass. Every vertex carries
# (material, ambient occlusion, part, 0); carview.js owns the look of each material id. Parts: 0 body, 1 wheel, 5 caliper, 9 steering wheel.
# Wheels are built here (tyre, rim, disc, caliper) and stored once, hub-local, as the front left one.
import sys, os, json, struct, re, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
MATS = 'paint gloss plast void rubber chrome alum gun carbon glass lens head brake amber disc cal rim seat seat2 mirror red mesh'.split()
M = {k: i for i, k in enumerate(MATS)}; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'a', 'mdl'); TMP = '/tmp/bake_cars'
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# ---- source import
def load(src, path):
    f = f'{TMP}/{src}.npz'
    if not os.path.exists(f):
        import bpy, logging; os.makedirs(TMP, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path, loglevel=logging.ERROR); bpy.context.view_layer.update(); P, N, U, G, names = [], [], [], [], []
        for o in bpy.data.objects:
            if o.type != 'MESH': continue
            me = o.data; me.calc_loop_triangles(); W = np.array(o.matrix_world); nt = len(me.loop_triangles); g = lambda c, a, n, t: (lambda b: (c.foreach_get(a, b), b)[1])(np.empty(n, t))
            lt = g(me.loop_triangles, 'loops', nt * 3, np.int32); mi = g(me.loop_triangles, 'material_index', nt, np.int32); lv = g(me.loops, 'vertex_index', len(me.loops), np.int32); co = g(me.vertices, 'co', len(me.vertices) * 3, np.float32).reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; cn = nz(g(me.corner_normals, 'vector', len(me.loops) * 3, np.float32).reshape(-1, 3) @ np.linalg.inv(W[:3, :3])); uv = g(me.uv_layers[0].data, 'uv', len(me.loops) * 2, np.float32).reshape(-1, 2) if me.uv_layers else np.zeros((len(me.loops), 2), np.float32); lt = lt.reshape(-1, 3)
            if np.linalg.det(W[:3, :3]) < 0: lt = lt[:, ::-1]
            for k in np.unique(mi): l = lt[mi == k]; P.append(co[lv[l]]); N.append(cn[l]); U.append(uv[l]); G.append(np.full(len(l), len(names), np.int32)); names.append(o.name + '|' + (me.materials[k].name if me.materials else ''))
        np.savez(f, P=np.concatenate(P), N=np.concatenate(N), U=np.concatenate(U), G=np.concatenate(G), names=names)
    z = np.load(f); return z['P'].astype(np.float64), z['N'].astype(np.float64), z['U'], z['G'], list(z['names'])

# ---- triangle soup: T (n,3,3) positions, N (n,3,3) normals, m (n) material, p (n) part
class Soup:
    def __init__(s, T, N, m, p=None): s.T = np.asarray(T, float).reshape(-1, 3, 3); s.N = np.asarray(N, float).reshape(-1, 3, 3); s.m = np.broadcast_to(m, len(s.T)).astype(np.int32).copy(); s.p = np.broadcast_to(0 if p is None else p, len(s.T)).astype(np.int32).copy()
    def __getitem__(s, k): return Soup(s.T[k], s.N[k], s.m[k], s.p[k])
    def __len__(s): return len(s.T)
    def move(s, R=None, t=(0, 0, 0)): R = np.eye(3) if R is None else np.asarray(R, float); f = np.linalg.det(R) < 0; T = s.T @ R.T + np.asarray(t); N = nz(s.N @ np.linalg.inv(R)); return Soup(T[:, ::-1] if f else T, N[:, ::-1] if f else N, s.m, s.p)
def cat(*a): a = [x for x in a if x is not None and len(x)]; return Soup(np.concatenate([x.T for x in a]), np.concatenate([x.N for x in a]), np.concatenate([x.m for x in a]), np.concatenate([x.p for x in a]))
def ids(X, tol): return np.unique(np.round(X / tol).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)
def smooth(T, m, ang=35, p=None): # corner normals averaged over neighbouring faces within an angle
    T = np.asarray(T, float).reshape(-1, 3, 3); fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.linalg.norm(fn, axis=1) > 1e-12; T, fn = T[k], fn[k]; m = np.broadcast_to(m, len(k))[k]; u = nz(fn); v = ids(T.reshape(-1, 3), 1e-5); f = np.repeat(np.arange(len(T)), 3); o = np.argsort(v, kind='stable'); st = np.searchsorted(v[o], np.arange(v.max() + 2)); N = np.zeros((len(T) * 3, 3)); c = np.cos(np.radians(ang)); n = np.diff(st)
    for s in np.unique(n): # vectorised by valence
        q = np.where(n == s)[0]; C = o[st[q][:, None] + np.arange(s)]; F = f[C]; d = np.einsum('aik,ajk->aij', u[F], u[F]) > c; N[C.reshape(-1)] = np.einsum('aij,ajk->aik', d, fn[F]).reshape(-1, 3)
    return Soup(T, nz(N).reshape(-1, 3, 3), m, p)
def comps(T, tol=1e-5): v = ids(T.reshape(-1, 3), tol).reshape(-1, 3); n = v.max() + 1; return connected_components(coo_matrix((np.ones(2 * len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), shape=(n, n)), directed=False)[1][v[:, 0]]
def grid(P, wrap=False): # quad grid (a,b,3) -> triangles
    P = np.asarray(P, float); Q = np.concatenate([P, P[:1]]) if wrap else P; a, b, c, d = Q[:-1, :-1], Q[1:, :-1], Q[1:, 1:], Q[:-1, 1:]; return np.stack([np.stack([a, b, c], 2), np.stack([a, c, d], 2)], 2).reshape(-1, 3, 3)

# ---- wheels: x outward, hub at the origin
def lathe(pr, seg, mat, ang=35): a = np.arange(seg) / seg * 2 * np.pi; pr = np.asarray(pr, float); P = np.stack([np.broadcast_to(pr[:, 0], (seg, len(pr))), pr[:, 1] * np.cos(a)[:, None], pr[:, 1] * np.sin(a)[:, None]], 2); return smooth(grid(P, True), mat, ang)
def tyre(R, W, rr, q):
    h = [(W * .40, rr - .006), (W * .455, rr + .004), (W * .475, rr + .012), (W * .497, rr + (R - rr) * .45), (W * .495, rr + (R - rr) * .62), (W * .475, R - .020), (W * .445, R - .0085), (W * .40, R - .0025)] if q == 0 else [(W * .40, rr - .006), (W * .475, rr + .010), (W * .497, rr + (R - rr) * .5), (W * .46, R - .014), (W * .38, R - .001)] if q == 1 else [(W * .42, rr - .004), (W * .5, rr + (R - rr) * .5), (W * .42, R - .003)]
    g = [] if q else [y for c in (.235, .078) for y in ((W * c + .0045, R), (W * c + .0032, R - .007), (W * c - .0032, R - .007), (W * c - .0045, R))]; s = h + g; return lathe(s + [(-x, r) for x, r in s[::-1]], (72, 28, 12)[q], M['rubber'], 40)
def spoke(r0, r1, w0, w1, x0, x1, d0, d1, q, swirl=0, off0=0, off1=0, bow=1.6, ch=.004, face=None, side=None, waist=0): # one spoke, straight up (+y)
    n = (9, 3, 1)[q]; s = np.linspace(0, 1, n + 1); r = r0 + (r1 - r0) * s; w = (w0 + (w1 - w0) * s) * (1 - waist * np.sin(np.pi * s)); x = x0 + (x1 - x0) * s ** bow; d = d0 + (d1 - d0) * s; t = off0 + (off1 - off0) * s + swirl * s ** 1.5; c = min(ch, .4 * min(w0, w1))
    sec = [(-w, -d), (-w, 0 * w - c), (-w + c, 0 * w), (w - c, 0 * w), (w, 0 * w - c), (w, -d)] if q < 2 else [(-w, 0 * w), (w, 0 * w)]
    P = np.stack([np.stack([x + dx, r, t + dz], 1) for dz, dx in sec], 0); tl = np.hypot(P[..., 1], P[..., 2]); P = P[::-1]; S = smooth(grid(P), M['rim'], 30); fx = np.abs(S.N[:, :, 0].mean(1)) > .8; S.m[~fx] = M[side or 'rim']; S.m[fx] = M[face or 'rim']; return S
def rot(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rim(kind, R, W, rr, q):
    seg = (72, 28, 12)[q]; o = []; ri = rr - .017; X = W * .5; rep = lambda S, n, a=0: [S.move(rot(2 * np.pi * i / n + a)) for i in range(n)]; lip = 'alum' if kind in ('twin', 'classic') else 'rim'
    if q < 2: o += [lathe([(-X * .86, rr - .002), (-X * .84, ri - .012), (X * .1, ri - .022), (X * .55, ri - .004)], seg, M['gun']), lathe([(X * .55, ri - .004), (X * .74, ri), (X * .845, rr - .008), (X * .865, rr - .003), (X * .86, rr + .003), (X * .80, rr + .002)], seg, M[lip])]
    else: o += [lathe([(X * .35, .02), (X * .35, rr)], seg, M['void']), lathe([(X * .8, ri - .012), (X * .86, rr + .002)], seg, M[lip])]
    xe = X * .60; e = ri + .001
    if kind == 'yfork': # five forked blades
        o += rep(spoke(.045, .125, .026, .019, xe - .030, xe - .020, .035, .028, q, face='rim'), 5); o += rep(spoke(.115, e, .0125, .010, xe - .021, xe + .010, .028, .018, q, off0=.008, off1=.062), 5) + rep(spoke(.115, e, .0125, .010, xe - .021, xe + .010, .028, .018, q, off0=-.008, off1=-.062), 5)
    if kind == 'turbine': o += rep(spoke(.05, e, .012, .023, xe - .035, xe + .012, .03, .016, q, swirl=.085, face='alum', side='gun'), 9)
    if kind == 'fine': o += rep(spoke(.045, e, .0085, .0075, xe - .030, xe + .012, .030, .016, q, waist=.12), 14)
    if kind == 'pairs': o += rep(spoke(.05, e, .0095, .0095, xe - .026, xe + .010, .03, .018, q, off0=.012, off1=.034), 6) + rep(spoke(.05, e, .0095, .0095, xe - .026, xe + .010, .03, .018, q, off0=-.012, off1=-.034), 6)
    if kind == 'twin': o += rep(spoke(.045, e, .034, .042, xe - .036, xe + .004, .035, .02, q, waist=.42), 5) + (rep(spoke(.07, e - .01, .006, .012, xe - .0345, xe - .002, .004, .004, q, face='gun', side='gun'), 5) if q == 0 else [])
    if kind == 'block': o += rep(spoke(.050, e, .026, .036, xe - .034, xe + .004, .036, .024, q, waist=.12, ch=.006, face='rim', side='gun'), 6)
    if kind == 'classic': o += rep(spoke(.052, e, .030, .050, xe - .070, xe - .028, .03, .02, q, bow=1.0, waist=.10, ch=.007, face='rim'), 5)
    xh = {'classic': xe - .066, 'turbine': xe - .030}.get(kind, xe - .025); o.append(lathe([(xh - .03, .075), (xh - .002, .073), (xh + .002, .068), (xh + .003, .040), (xh + .012, .035), (xh + .015, .028), (xh + .017, 0.0005)][(0 if q < 2 else 2):], (32, 14, 8)[q], M['rim']))
    if q == 0:
        nut = lathe([(0, .0085), (.010, .0085), (.013, .005), (.013, .0003)], 6, M['chrome'], 20); o += [nut.move(rot(2 * np.pi * (i + .5) / 5), rot(2 * np.pi * (i + .5) / 5) @ [xh + .001, .054, 0]) for i in range(5)]
    return cat(*o)
def disc(rd, x, q): return lathe([(x - .016, rd * .52), (x - .016, rd), (x + .016, rd), (x + .016, rd * .60), (x + .020, rd * .58), (x + .045, rd * .54), (x + .047, .03)], (56, 24)[q], M['disc'], 30)
def caliper(rd, x, q, a0, span=1.15): # rounded six-pot block hugging the disc
    n = (12, 4)[q]; a = a0 + np.linspace(-.5, .5, n + 1) * span; sec = np.array([(-.040, -.062), (-.044, -.030), (-.044, .012), (-.034, .022), (.034, .022), (.044, .012), (.044, -.030), (.040, -.062), (.018, -.066), (.018, .002), (-.018, .002), (-.018, -.066)]); k = np.clip(np.minimum(np.arange(n + 1), n - np.arange(n + 1)) / 1.5, .0, 1) ** .5; k = .72 + .28 * k
    P = np.stack([np.stack([x + sec[:, 0] * 1.0, (rd + sec[:, 1] * kk + (1 - kk) * -.02) * np.cos(t), (rd + sec[:, 1] * kk + (1 - kk) * -.02) * np.sin(t)], 1) for t, kk in zip(a, k)], 1); T = grid(P, True); cap = lambda c, f: np.stack([np.broadcast_to(c.mean(0), c.shape), c, np.roll(c, -1, 0)], 1)[:, ::f]; S = smooth(np.concatenate([T, cap(P[:, 0], 1), cap(P[:, -1], -1)]), M['cal'], 40, 5)
    if (S.N * (S.T - S.T.mean((0, 1)))).sum() < 0: S = Soup(S.T[:, ::-1], -S.N[:, ::-1], S.m, S.p)
    return S
def lugs(R, W, q): # open blocks and shoulder bars of an all-terrain tyre
    n = 30; o = []
    for x, w, d, r, tw in ((.12, .062, .56, 0, .5), (-.12, .062, .56, .5, .5), (.33, .072, .52, .25, -.35), (-.33, .072, .52, .75, -.35)):
        for i in range(n):
            a = (i + r) / n * 2 * np.pi; h = d * np.pi * R / n; t = np.array([(-w * W, -h), (w * W, -h), (w * W, h), (-w * W, h)]); z = t[:, 1] + tw * t[:, 0]; u = np.stack([x * W + t[:, 0], np.full(4, R + .0005), z], 1); b = u.copy(); b[:, 1] = R - .012; b[:, 0] = x * W + t[:, 0] * 1.1; b[:, 2] *= 1.1; T = [u[[0, 2, 1]], u[[0, 3, 2]]]
            for j in range(4): k = (j + 1) % 4; T += [np.array([u[j], u[k], b[k]]), np.array([u[j], b[k], b[j]])]
            o.append(np.array(T) @ rot(a).T)
    S = smooth(np.concatenate(o), M['rubber'], 20); f = np.einsum('ij,ij->i', S.N.mean(1), S.T.mean(1) * [0, 1, 1]) < -1e-3; return S
def wheel(c, q):
    R, W, rr = c['R'], c['W'], c['rr']; o = [tyre(R - (.011 if c.get('lug') else 0), W, rr, q), *([lugs(R, W, q)] if c.get('lug') and q < 2 else []), rim(c['rim'], R, W, rr, q)]
    if q < 2: rd = rr * c.get('disc', .80); x = W * .5 * .60 - .098; o.append(disc(rd, x, q))
    w = cat(*o); w.p[:] = 1; return cat(w, caliper(rd, x, q, np.pi * .5 + 1.35)) if q < 2 else w

# ---- helpers for the per-car tables
def sheet(T, ax, n=(26, 14), pad=0, side=1): # replaces a modelled wire grille by one curved sheet along axis ax
    u, v = [i for i in range(3) if i != ax]; X = T.reshape(-1, 3); lo, hi = X.min(0), X.max(0); a = np.linspace(lo[u], hi[u], n[0] + 1); b = np.linspace(lo[v], hi[v], n[1] + 1); A, B = np.meshgrid(a, b, indexing='ij'); t = cKDTree(X[:, [u, v]]); d, i = t.query(np.stack([A, B], -1).reshape(-1, 2), k=8); z = np.median(X[i, ax], axis=1).reshape(A.shape); d = d[:, 0].reshape(A.shape); P = np.zeros(A.shape + (3,)); P[..., u], P[..., v], P[..., ax] = A, B, z + pad
    cell = max((hi[u] - lo[u]) / n[0], (hi[v] - lo[v]) / n[1]); q = grid(P); ok = d < cell * .75; k = np.repeat((ok[:-1, :-1].astype(int) + ok[1:, :-1] + ok[1:, 1:] + ok[:-1, 1:]).reshape(-1) >= 3, 2); return smooth(q[k], M['mesh'], 80)
def box(lo, hi, mat, bev=.03): # soft-edged box for simple interiors
    lo, hi = np.array(lo, float), np.array(hi, float); c, h = (lo + hi) / 2, (hi - lo) / 2; b = min(bev, *(h * .9)); y = [(-h[1], .0), (-h[1], 1), (-h[1] + b, 0), (h[1] - b, 0), (h[1], 1), (h[1], .0)]; R = []
    for k, (yy, i) in enumerate(y):
        f = 0 if k in (0, 5) else 1; e = b if i else 0; X, Z = (h[0] - e) * f, (h[2] - e) * f; d = min(b, X, Z) * f; R.append([(X - d, yy, -Z), (X, yy, -Z + d), (X, yy, Z - d), (X - d, yy, Z), (-X + d, yy, Z), (-X, yy, Z - d), (-X, yy, -Z + d), (-X + d, yy, -Z)])
    return smooth(grid(np.transpose(np.array(R), (1, 0, 2)), True) + c, M[mat], 50)
def seat(x, y, z, tilt=.32): # bucket seat, hip point at (x, y, z)
    c, s = np.cos(tilt), np.sin(tilt); R = np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); B = [box((-.19, 0, -.05), (.19, .52, .05), 'seat', .04), box((-.25, .02, -.03), (-.17, .44, .12), 'seat', .035), box((.17, .02, -.03), (.25, .44, .12), 'seat', .035), box((-.11, .53, -.045), (.11, .72, .045), 'seat', .04)]
    return cat(*[b.move(R, (x, y, z)) for b in B], box((x - .24, y - .12, z), (x + .24, y + .02, z + .50), 'seat', .04))
def cabin(x, y, z, w, dash, belt, floor=.18): # seats, dash and a dark tub below the belt line for shells without an interior
    return cat(seat(x, y, z), seat(-x, y, z), box((-w, belt - .20, dash - .20), (w, belt, dash + .28), 'plast', .05), box((-.12, floor, z - .3), (.12, belt - .22, dash), 'plast', .04), box((-w, floor - .02, z - .42), (w, floor, dash + .3), 'void', .005), box((-w, floor, z - .46), (w, belt, z - .42), 'void', .005))

def glaze(X, ax=None, n=(56, 7), mat='glass'): # curved pane filling a closed window frame
    from scipy.interpolate import RBFInterpolator; X = np.unique(np.round(X, 3), axis=0); c = X.mean(0); e = np.linalg.svd(X - c, full_matrices=False)[2]; Y = (X - c) @ e.T; a = np.arctan2(Y[:, 1] / np.ptp(Y[:, 1]), Y[:, 0] / np.ptp(Y[:, 0])); b = np.floor((a + np.pi) / (2 * np.pi) * n[0]).astype(int) % n[0]; O = []
    for i in range(n[0]): k = np.where(b == i)[0]; O.append(Y[k].mean(0) if len(k) else [np.nan] * 3)
    O = np.array(O); ok = ~np.isnan(O[:, 0]); i = np.arange(n[0]); O = np.stack([np.interp(i, i[ok], O[ok, j], period=n[0]) for j in range(3)], 1); f = RBFInterpolator(O[:, :2] + np.random.default_rng(1).normal(0, 1e-5, (n[0], 2)), O[:, 2], smoothing=1e-4); s = np.linspace(0, 1, n[1] + 1)[1:]; P = O[:, None, :2] * s[None, :, None]; z = f(P.reshape(-1, 2)).reshape(P.shape[:2]); z0 = f(np.zeros((1, 2)))[0]; P = np.dstack([P, z]); T = np.concatenate([grid(P, True), np.stack([np.broadcast_to([0, 0, z0], (n[0], 3)), np.roll(P[:, 0], -1, 0), P[:, 0]], 1)]); return smooth(T @ e + c, M[mat], 80)
def back(T, ax, pad, lo, hi, n=(28, 14), mat='void', sm=9): # dark panel behind slats, following their outer edge
    u, v = [i for i in range(3) if i != ax]; X = T.reshape(-1, 3); a = np.linspace(lo[0], hi[0], n[0] + 1); b = np.linspace(lo[1], hi[1], n[1] + 1); A, B = np.meshgrid(a, b, indexing='ij'); i = cKDTree(X[:, [u, v]] * [1, .15]).query(np.stack([A, B * .15], -1).reshape(-1, 2), k=sm)[1]; z = X[i, ax]; P = np.zeros(A.shape + (3,)); P[..., u], P[..., v], P[..., ax] = A, B, ((z.min(1) if pad > 0 else z.max(1)) + pad).reshape(A.shape); return smooth(grid(P), M[mat], 80)
def under(S, T): g = tracer(T); O = S.T.reshape(-1, 3); return S[(g(O, np.tile([0, 1., 0], (len(O), 1))) < .5).reshape(-1, 3).all(1)] # keeps what the bodywork covers
def liner(w, x0, gap=.035, seg=20): # wheel arch liner: half tube plus inner wall
    a = np.linspace(-.25, np.pi + .25, seg + 1); r = w['R'] + gap; P = np.stack([np.stack([np.full(seg + 1, x), w['y'] + w['R'] + r * k * np.sin(a), w['z'] + r * k * np.cos(a)], 1) for x, k in ((w['x1'] - .02, 1), (x0, 1), (x0, .02))], 1); S = smooth(grid(P), M['void'], 50); return cat(S, S.move(np.diag([-1, 1, 1])))

# ---- per car: canonical axes, material of every source part (None drops it), wheels
class Ctx: pass
FY, BY = [[1, 0, 0], [0, 0, 1], [0, -1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]]
def named(c, tab, default=None): # {material: 'regex'} tried in order on 'object|material'
    m = np.full(len(c.names), -1); [m.__setitem__(i, next((M[k] if k else -1 for k, r in tab if re.search(r, n)), -1 if default is None else M[default])) for i, n in enumerate(c.names)]; c.S.m = m[c.G].astype(np.int32)
def part(c, *n): return np.isin(c.G, [i for i, s in enumerate(c.names) if any(re.search(x, s) for x in n)])
def inbox(c, lo, hi): q = c.S.T.mean(1); return ((q > lo) & (q < hi)).all(1)
def corsaro(c):
    from PIL import Image; import bpy; ims = {}
    d = open(c.path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]; import io
    A, B = [np.array(Image.open(io.BytesIO(b[(v := j['bufferViews'][j['images'][i]['bufferView']]).get('byteOffset', 0):][:v['byteLength']])).convert('RGB')) / 255. for i in (3, 4)]
    u = c.U.mean(1); x = (u[:, 0] % 1 * 1024).astype(int) % 1024; y = ((1 - u[:, 1]) % 1 * 512).astype(int) % 512; A, B = A[y, x], B[y, x]; k = comps(c.S.T, 1e-7); lum = A.mean(1); m = np.full(len(A), M['plast'])
    m[(B[:, 1] > B[:, 0] * 1.2) & (B[:, 1] > .4)] = M['paint']; m[(B.min(1) > .8) & (lum < .1)] = M['gloss']; m[lum > .5] = M['alum']; m[(A[:, 0] > .25) & (A[:, 1] < .5 * A[:, 0]) & (A[:, 2] < .3 * A[:, 0])] = M['brake']; m[(A[:, 0] > .4) & (A[:, 1] > .5 * A[:, 0]) & (A[:, 2] < .4 * A[:, 0])] = M['amber']
    m[part(c, 'car_shadow', 'clearcoat', 'car_wheel', 'car_brake')] = -1; m[part(c, 'car_glass')] = M['glass']; c.S.m = m.astype(np.int32); c.k = k
    q = c.S.T.mean(1); z0 = (q[m >= 0][:, 2].min() + q[m >= 0][:, 2].max()) / 2; f = q[:, 2] > z0; front = f & (np.abs(q[:, 2] - z0) > .04)
    for i in np.unique(k[c.S.m >= 0]): # badges, plate and lamp innards by connected piece
        t = k == i; mm = c.S.m[t]; n = {a: int((mm == M[a]).sum()) for a in ('brake', 'amber', 'alum', 'paint', 'plast')}; w = np.ptp(c.S.T[t].reshape(-1, 3), axis=0) * 4.6 / .1181; X = np.abs(c.S.T[t].mean((0, 1)) - [np.mean([c.S.T[m >= 0][..., 0].min(), c.S.T[m >= 0][..., 0].max()]), 0, 0])[0] * 4.6 / .1181
        if n['brake'] == t.sum() and w.max() < .14: c.S.m[t] = -1
        elif X < .01 and n['alum'] == 34: c.S.m[t] = -1
        elif X < .1 and n['alum'] == 22: c.S.m[t] = -1
        elif n['paint'] > 1000: s = t & (c.S.m == M['alum']); c.S.m[s] = M['paint']
        elif front[t].all() and n['brake'] + n['amber'] > 0: s = t & np.isin(c.S.m, [M['brake'], M['amber']]); c.S.m[s] = M['head'] if n['brake'] > 5 else M['amber']
        elif front[t].all() and t.sum() == 4: c.S.m[t] = M['head']
def nocturne(c):
    named(c, [(None, 'Bugatti|^Object_(10|64|3|103|101|100|14|15|16|50|47|48|46|44|43|41|40|39|5[3-8]|6[0-5]|96|97|99|105|106|107|120|122|123|132|73|83|87|74|88|36)\\|'), ('lens', '^Object_28\\|'), ('carbon', '^Object_(9|67|70)\\|'), ('head', '^Object_24\\|'), ('chrome', '^Object_111\\|'), ('paint', 'paint'), ('glass', 'glass'), ('gloss', 'black_gloss'), ('void', 'black_black'), ('seat', 'leather'), ('brake', 'emission_red'), ('chrome', 'chrome'), ('alum', 'metal'), ('plast', '')])
    g = np.where(part(c, '^Object_(18|19|20)\\|'))[0]; T = c.S.T[g]; k = comps(T); q = T.mean(1); keep = np.zeros(len(g), bool); o = [] # wire grilles -> sheets
    for lo, hi, ax, n in [((-.71, .28, -2.14), (.71, .57, -1.88), 2, (30, 8)), ((-.39, .67, -2.14), (.39, .84, -1.42), 1, (14, 12)), ((-.54, .55, 1.23), (.54, .67, 1.65), 1, (20, 8)), ((-.72, .11, 1.7), (.72, .31, 2.02), 2, (30, 6)), ((.61, .08, -.81), (.94, .72, -.46), 0, (8, 10)), ((-.94, .08, -.81), (-.61, .72, -.46), 0, (8, 10))]: s = ((q > lo) & (q < hi)).all(1); o.append(sheet(T[s], ax, n))
    c.S.m[g] = -1; c.S.m[part(c, '^Object_22\\|')] = -1; g = np.where(part(c, '^Object_9\\|'))[0]; T = c.S.T[g]; k = comps(T)
    for i in np.unique(k): # emblems and the plate carrier
        t = T[k == i]; lo, hi = t.min((0, 1)), t.max((0, 1)); w = hi - lo
        if abs(lo[0] + hi[0]) < .01 and (w[0] < .06 and w.max() < .1 or w[0] < .34 and lo[2] < -2.05 and w[1] < .17 and len(t) == 300): c.S.m[g[k == i]] = -1
    W = np.array([(.76, .955), (.80, .60), (.80, .20), (.775, -.215), (.93, -.235), (1.08, -.25), (1.11, -.10), (1.12, .15), (1.09, .42), (1.03, .58), (.92, .78), (.83, .90)]) # side windows (y, z), missing in the source
    xs = np.interp(W[:, 0], [.76, 1.12], [.775, .53]); w = glaze(np.concatenate([np.linspace(a, b, 8) for a, b in zip(np.c_[xs, W], np.roll(np.c_[xs, W], -1, 0))])); o += [w, w.move(np.diag([-1, 1, 1]))]; c.extra = cat(*o)
def falcata(c): # the Khronos car concept, without its emblems, number plate and lettering
    named(c, [(None, '^Wheel|Tire|^License|Emblem|Handle[LR]\\||^Axles|^Engine|Pedal'), ('paint', 'Paint 1'), ('carbon', 'BodyPanelsColor2|BodyHoodTopgrill|BodyDoor.Color2'), ('gloss', 'Paint 2'), ('glass', 'Glass'), ('head', 'Headlight'), ('brake', 'Brakelight'), ('amber', 'Signallight'), ('mirror', 'Mirror\\|Mirror'), ('rubber', 'Gasket|Wipers'), ('gloss', 'TaillightsPanels|Handle'), ('seat2', 'Interior 3'), ('seat', 'Interior 2|SeatsFrame|Floormat'), ('chrome', 'Hardware'), ('void', 'Mechanical|HoodUnder|HoodInterior|InteriorFloor'), ('plast', '')])
def kaida(c):
    named(c, [(None, 'Rueda|Freno|Llanta|Pinzas'), ('carbon', 'Object001|Line006_Material #31'), ('glass', '_50'), ('head', 'frontal'), ('brake', 'trasera'), ('gloss', '')]); c.S.m[part(c, '_37$')] = M['paint']; c.S.m[part(c, 'Plane00[34]_Material #31')] = M['mirror']
def rampart(c):
    named(c, [('seat', 'pCube6_'), ('plast', 'pPipe42|pCylinder5_'), (None, 'pasted_|pCube3_phong12'), ('gloss', 'pCube1_phong8'), ('mirror', 'phong10$'), ('gloss', 'phong(13|15|18|23|30|9|25)$'), ('brake', 'phong19'), ('paint', 'phong[12]$'), ('plast', 'phong3$'), ('glass', 'phong[46]$'), ('void', 'phong(5|21|16)$'), ('carbon', 'phong7'), ('chrome', 'phong17'), ('head', 'phong22'), ('mesh', 'phong(24|14)$')], 'plast')
def brute(c):
    named(c, [('paint', 'BD262A'), ('chrome', 'C8B5F8|AAA9A9'), ('alum', '8C8C8C|737373'), ('gloss', '1B1B22|122B37|0F1111'), ('amber', 'FFC800'), ('void', '110C10|000000|0F070D'), ('seat', '625750|A3B1C2|27221F'), ('seat2', '5E0E00'), ('lens', '9BFCFC'), ('head', '52BEFF'), ('plast', '')]); T = c.S.T; q = T.mean(1); m = c.S.m; t = T[part(c, 'Standard_070C05')].reshape(-1, 3); g = np.arange(len(c.names))
    for f in (1, -1): u = t[(t[:, 2] * f > 0) & (t[:, 0] > 0)]; lo, hi = u.min(0), u.max(0); r = np.hypot(T[..., 1] - (lo[1] + hi[1]) / 2, T[..., 2] - (lo[2] + hi[2]) / 2).max(1); m[(r < (hi[1] - lo[1]) * .505) & (np.abs(q[:, 0]) > .6)] = -1
    m[part(c, 'Standard_070C05')] = -1; m[(m == M['head']) & (q[:, 2] < 2)] = M['plast']; m[(m == M['lens']) & (q[:, 2] < 2)] = M['plast']
    for i in g: # lettering, emblems and the plate
        k = c.G == i; X = T[k].reshape(-1, 3); w = np.ptp(X, axis=0); x = np.abs(X[:, 0]).max(); z = X[:, 2].mean()
        if (x < .2 and z < -2.52 and w[1] < .2) or (x < .06 and z > 2.40) or re.search('F3FFDE|D2E3BD', c.names[i]) and abs(z) > 2.3: m[k] = -1
        elif 'Cartoon_BD262A' in c.names[i] and z < -2.4: m[k] = M['brake']
        elif 'Reflective_BD262A' in c.names[i] and z < -2.4 and k.sum() < 2000: m[k] = M['red']
    m[part(c, 'Cartoon_0F1111') & (np.abs(q[:, 0]) < .47) & (q[:, 2] > 2.2)] = M['mesh']; F = '122B37'; o = []; f = [i for i in g if F in c.names[i]]
    for i in f: X = T[c.G == i].reshape(-1, 3); w = np.ptp(X, axis=0); o.append(glaze(X, 0 if w[0] < .3 else None))
    c.extra = cat(*o)

def fin_kaida(c):
    f = part(c, r'^Line0(1\d|2[0-2])_'); r = part(c, '^Plane0(0[5-9]|1|2)'); F, B = c.S.T[f], c.S.T[r]
    pt = c.S.T[c.S.m == 0]; g = under(back(F, 2, -.15, (-.93, .12), (.93, .64), n=(40, 18)), pt); q = g.T.mean(1); g = g[(np.abs(q[:, 0]) > .42) | (q[:, 1] > .285)]; c.add += [g, under(back(B, 2, .14, (-.95, .28), (.95, .93)), pt), *[liner(w, .62) for w in c.w], cabin(.36, .30, -.55, .66, .55, .78)]
def fin_nocturne(c): c.add += [box((-.035, .653, -2.054), (.035, .741, -2.015), 'gloss', .008), box((-.025, .663, -2.059), (.025, .731, -2.04), 'brake', .004)] # rain light where the emblem sat
def fin_falcata(c): [w.update(x0=.78, x1=1.055) for w in c.w]; c.add += [liner(w, .50) for w in c.w]
def fin_rampart(c): c.add += [liner(w, .50) for w in c.w]
CARS = dict(
    corsaro=dict(src='goblin', ax=BY, fn=corsaro, L=4.62, wb=.56, rim='yfork', tyres='car_tire'),
    nocturne=dict(src='selva', ax=FY, fn=nocturne, fin=fin_nocturne, n2=(4300, .02), L=4.50, wb=.547, rim='turbine', x1=(.985, 1.03), tyres='tyre'),
    falcata=dict(src='concept', ax=FY, fn=falcata, fin=fin_falcata, n0=90000, L=4.106, wb=.558, x1=(1.045, 1.055), W=(.245, .285), rim='turbine', tyres='Tire'),
    kaida=dict(src='zxr', ax=FY, fn=kaida, fin=fin_kaida, L=4.60, wb=.511, rim='pairs', tyres='Rueda'),
    rampart=dict(src='muscle1', ax=FY, fn=rampart, fin=fin_rampart, R=(.684, .694), L=4.74, wb=.511, rim='twin', tyres='pPipe4?5_'),
    brute=dict(src='gsketch', ax=FY, fn=brute, L=4.96, wb=.495, rim='classic', W=(.225, .255), tyres='Standard_070C05', rr=.70),
    dhora=dict(make='car_dhora', rim='block', lug=1, W=(.255, .255), rr=.60, disc=.72, n0=70000, n2=(3400, .03)),
)
def prepare(id, src): # source -> classified soup in metres plus wheel data
    if 'make' in CARS[id]: # modelled by code
        m = __import__(CARS[id]['make']); c = Ctx(); c.S = m.build(globals()); c.w = [dict(R=m.WR, z=z, x1=.875, x0=.60, y=0) for z in (m.FZ, m.RZ)]; return c
    K = CARS[id]; c = Ctx(); c.path = f"{src}/{K['src']}.glb"; P, N, c.U, c.G, c.names = load(K['src'], c.path); R = np.array(K['ax'], float); c.S = Soup(P @ R.T, N @ R.T, 0); c.extra = None; c.id = id; K['fn'](c)
    ty = part(c, K['tyres']); s = c.S.m >= 0; X = c.S.T[s].reshape(-1, 3); k = K['L'] / np.ptp(X[:, 2]); cx = (X[:, 0].min() + X[:, 0].max()) / 2; T = c.S.T[ty].reshape(-1, 3); T = T[T[:, 0] > cx]; f = T[:, 2] > X[:, 2].mean(); w = []
    for q in (T[f], T[~f]): w.append(dict(R=(q[:, 1].max() - q[:, 1].min()) / 2 * k, z=(q[:, 2].max() + q[:, 2].min()) / 2, x1=(q[:, 0].max() - cx) * k, x0=(q[:, 0].min() - cx) * k, y=q[:, 1].min()))
    z0 = w[1]['z'] + (w[0]['z'] - w[1]['z']) * (1 - K['wb']); y0 = min(w[0]['y'], w[1]['y']); mv = lambda S: S.move(np.eye(3) * k, (-cx * k, -y0 * k, -z0 * k)) if S is not None else None; c.k = k; c.map = lambda p: (np.array(p) - [cx, y0, z0]) * k
    for q in w: q['z'] = (q['z'] - z0) * k; q['y'] = (q['y'] - y0) * k
    c.S = mv(c.S); c.w = w; c.add = [mv(c.extra)]; [q.update(R=K['R'][i] / 2, y=0) for i, q in enumerate(w) if 'R' in K]; K.get('fin', lambda c: 0)(c); s = c.S.m >= 0; c.S = cat(c.S[s], *c.add); return c

# ---- visibility, occlusion, simplification
_r = np.random.default_rng(7)
def dirs(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * np.pi * (3 - 5 ** .5); r = np.sqrt(1 - z * z); return np.stack([r * np.cos(a), z, r * np.sin(a)], 1)
def tracer(T):
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh; s = rs.EmbreeScene(); TriangleMesh(s, T.astype(np.float32))
    def go(O, D, far=1e9): d = s.run(O.astype(np.float32), D.astype(np.float32), query='DISTANCE'); return np.where(d > 1e30, 1e9, d)
    return go
def orient(S): # winding follows the side that sees more sky; normals follow the winding
    g = tracer(S.T); D = dirs(48); k = comps(S.T); fn = nz(np.cross(S.T[:, 1] - S.T[:, 0], S.T[:, 2] - S.T[:, 0])); ar = np.linalg.norm(np.cross(S.T[:, 1] - S.T[:, 0], S.T[:, 2] - S.T[:, 0]), axis=1) + 1e-12; pick = _r.permutation(len(S)); c = S.T.mean(1); sc = np.zeros((k.max() + 1, 2)); cnt = np.zeros(k.max() + 1, int); o = np.argsort(k[pick], kind='stable'); pk = pick[o]; st = np.r_[0, np.cumsum(np.bincount(k, minlength=k.max() + 1))]; use = np.concatenate([pk[a:min(b, a + 260)] for a, b in zip(st[:-1], st[1:])])
    for f, sg in ((0, 1), (1, -1)): n = fn[use] * sg; O = np.repeat(c[use] + n * 1e-3, len(D), 0); Q = np.tile(D, (len(use), 1)); h = (Q * np.repeat(n, len(D), 0)).sum(1) > .05; v = np.zeros(len(Q)); v[h] = np.minimum(g(O[h], Q[h]), 3); np.add.at(sc[:, f], k[use], v.reshape(len(use), -1).sum(1) * ar[use])
    fl = (sc[:, 1] > sc[:, 0] * 1.05)[k]; T, N = S.T.copy(), S.N.copy(); T[fl] = T[fl][:, ::-1]; N[fl] = N[fl][:, ::-1]; fn[fl] *= -1; b = (N.mean(1) * fn).sum(1) < 0; N[b] *= -1; return Soup(T, N, S.m, S.p)
def visible(S, wheels, n=40, clear=True): # faces that some camera above the road can see, looking through glass
    gl = np.isin(S.m, [M['glass'], M['lens']]); g = tracer(np.concatenate([S.T[~gl | (not clear)], wheels.T])); D = dirs(n * 2); D = D[D[:, 1] > -.22]; c = S.T.mean(1); fn = nz(np.cross(S.T[:, 1] - S.T[:, 0], S.T[:, 2] - S.T[:, 0])); vis = gl.copy(); pts = [c] + [c * .15 + S.T[:, i] * .85 for i in range(3)]
    for f in (1, -1):
        for p in pts:
            t = np.where(~vis & ((f > 0) | (S.m != 0)))[0]
            for j in range(0, len(t), 60000): u = t[j:j + 60000]; nn = fn[u] * f; O = np.repeat(p[u] + nn * 8e-4, len(D), 0); Q = np.tile(D, (len(u), 1)); h = (Q * np.repeat(nn, len(D), 0)).sum(1) > .02; v = np.zeros(len(Q), bool); v[h] = g(O[h], Q[h]) > 50; vis[u[v.reshape(len(u), -1).any(1)]] = True
    return vis
def occlusion(P, N, occ, both, n=160): # cosine-weighted, the road counts as a dim light
    g = tracer(occ); D = dirs(n); O = np.zeros(len(P))
    for f in (1, -1):
        for j in range(0, len(P), 30000):
            u = np.arange(j, min(j + 30000, len(P))); u = u if f > 0 else u[both[u]]
            if not len(u): continue
            nn = N[u] * f; Q = nz(np.repeat(nn, n, 0) + np.tile(D, (len(u), 1)) * .999); d = g(np.repeat(P[u] + nn * 2e-3, n, 0), Q); v = np.clip((d - .05) / 1.1, 0, 1) ** .7; road = (d > 50) & (Q[:, 1] < -.03); v[road] = .55; O[u] = np.maximum(O[u], v.reshape(len(u), n).mean(1))
    return O
def index(S): # shared vertices
    P, N = S.T.reshape(-1, 3), S.N.reshape(-1, 3); m, p = np.repeat(S.m, 3), np.repeat(S.p, 3); k = np.concatenate([np.round(P / 2e-5), np.round(N * 200), m[:, None], p[:, None]], 1).astype(np.int64); _, f, i = np.unique(k, axis=0, return_index=True, return_inverse=True); return P[f], N[f], m[f], p[f], i.reshape(-1).astype(np.uint32)
def lampmap(S): # distance from the middle of each lamp element, for the lens pattern
    k = np.isin(S.m, [M['head'], M['brake'], M['amber'], M['red']]); T = S.T[k]; c = comps(T, 1e-4) if k.any() else []; X, r = [np.zeros((1, 3))], [np.zeros(1)]
    for i in np.unique(c): t = T[c == i].reshape(-1, 3); lo, hi = t.min(0), t.max(0); X.append(t); r.append(np.hypot(*(t - (lo + hi) / 2)[:, :2].T) / max((hi - lo)[:2].max() / 2, 1e-4))
    t = cKDTree(np.concatenate(X)); r = np.concatenate(r); return lambda P: np.clip(r[t.query(P)[1]], 0, 1.25)
def simplify(V, target, err, wn=.35, opt=0):
    import meshoptimizer as mo, ctypes as C; Z = C.c_size_t; F = C.POINTER(C.c_float); mo.simplifier.lib.meshopt_simplifyWithAttributes.argtypes = [C.POINTER(C.c_uint)] * 2 + [Z, F, Z, Z, F, Z, F, Z, C.POINTER(C.c_ubyte), Z, C.c_float, C.c_uint, F]; mo.simplifier.lib.meshopt_simplifyWithAttributes.restype = Z; P, N, m, p, I = V; I = np.ascontiguousarray(I, np.uint32)
    if len(I) <= target * 3: return V
    u = np.unique(np.round(P / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); PP = P[u[1]][u[2].reshape(-1)].astype(np.float32); out = np.zeros_like(I); n = mo.simplify_with_attributes(out, I, np.ascontiguousarray(PP), np.ascontiguousarray(N, np.float32), np.full(3, wn, np.float32), target_index_count=target * 3, target_error=err, options=opt | 4); return compact((P, N, m, p, out[:n]))
def compact(V): P, N, m, p, I = V; u, i = np.unique(I, return_inverse=True); return P[u], N[u], m[u], p[u], i.reshape(-1).astype(np.uint32)
def soup(V): P, N, m, p, I = V; I = I.reshape(-1, 3); return Soup(P[I], N[I], m[I[:, 0]], p[I[:, 0]])
def dense(S, cap): # thin out over-tessellated pieces first, hidden error, by material
    o = []
    for a in np.unique(S.m): s = S[S.m == a]; o.append(soup(simplify(index(s), cap.get(MATS[a], 60000), .0006 if a in (0, 5) else .002)))
    return cat(*o)
def wheelset(c, q): # all four in place, for occlusion
    o = []
    for i, w in enumerate(c.w): S = wheel(c.wc[i], q); o += [S.move(None, (c.wc[i]['x'], w['R'] + w['y'], w['z'])), S.move(np.diag([-1, 1, 1]), (-c.wc[i]['x'], w['R'] + w['y'], w['z']))]
    return cat(*o)

# ---- glb writer (meshopt compressed, quantised)
def pack(path, prims):
    import meshoptimizer as mo; J = dict(asset=dict(version='2.0', generator='sketchracer bake_cars'), extensionsUsed=['EXT_meshopt_compression', 'KHR_mesh_quantization'], extensionsRequired=['EXT_meshopt_compression', 'KHR_mesh_quantization'], buffers=[], bufferViews=[], accessors=[], meshes=[], nodes=[], scenes=[dict(nodes=[])], scene=0, materials=[dict(name='x')]); B = b''; raw = 0
    def view(data, count, stride, mode, tgt):
        nonlocal B, raw; e = mo.encode_vertex_buffer(data, count, stride) if mode == 'ATTRIBUTES' else mo.encode_index_buffer(data, count, nv); e = bytes(e); B += b'\0' * (-len(B) % 4); J['bufferViews'].append(dict(buffer=1, byteOffset=raw, byteLength=count * stride, target=tgt, **(dict(byteStride=stride) if mode == 'ATTRIBUTES' else {}), extensions=dict(EXT_meshopt_compression=dict(buffer=0, byteOffset=len(B), byteLength=len(e), byteStride=stride, mode=mode, count=count)))); B += e; raw += count * stride; raw += -raw % 4; return len(J['bufferViews']) - 1
    acc = lambda v, t, n, ty, **k: (J['accessors'].append(dict(bufferView=v, componentType=t, count=n, type=ty, **k)), len(J['accessors']) - 1)[1]
    for name, V, ao, rr in prims:
        P, N, m, p, I = V; I = mo_cache(I, len(P)); f = np.full(len(P), 2 ** 32 - 1, np.uint32); u, first = np.unique(I, return_index=True); od = u[np.argsort(first)]; f[od] = np.arange(len(od)); I = f[I].astype(np.uint32); P, N, m, p, ao, rr = P[od], N[od], m[od], p[od], ao[od], rr[od]; nv = len(P); q = np.zeros((nv, 4), np.int16); q[:, :3] = np.round(P * 8192); nn = np.zeros((nv, 4), np.int16); nn[:, :3] = np.round(nz(N) * 4095) * 8; a = np.stack([m, np.clip(np.round(ao * 255), 0, 255), p, rr * 200], 1).astype(np.uint8)
        pos = acc(view(np.ascontiguousarray(q), nv, 8, 'ATTRIBUTES', 34962), 5122, nv, 'VEC3', min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()); nor = acc(view(np.ascontiguousarray(nn), nv, 8, 'ATTRIBUTES', 34962), 5122, nv, 'VEC3', normalized=True); at = acc(view(np.ascontiguousarray(a), nv, 4, 'ATTRIBUTES', 34962), 5121, nv, 'VEC4'); ix = acc(view(I, len(I), 4, 'TRIANGLES', 34963), 5125, len(I), 'SCALAR')
        J['meshes'].append(dict(name=name, primitives=[dict(attributes=dict(POSITION=pos, NORMAL=nor, _MAT=at), indices=ix, material=0)])); J['nodes'].append(dict(name=name, mesh=len(J['meshes']) - 1, scale=[1 / 8192] * 3)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'] = [dict(byteLength=len(B)), dict(byteLength=raw, extensions=dict(EXT_meshopt_compression=dict(fallback=True)))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); B += b'\0' * (-len(B) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); return os.path.getsize(path)
def mo_cache(I, n): import meshoptimizer as mo; o = np.zeros_like(I); mo.optimize_vertex_cache(o, np.ascontiguousarray(I), len(I), n); return o

def bake(id, src):
    import time; t0 = time.time(); K = CARS[id]; c = prepare(id, src); c.wc = []
    for i, w in enumerate(c.w): W = min(w['x1'] - w['x0'], K.get('W', (.275, .325))[i]); w['x1'] = K.get('x1', (w['x1'],) * 2)[i]; c.wc.append(dict(R=w['R'], W=W, rr=w['R'] * K.get('rr', .765), rim=K['rim'], lug=K.get('lug'), disc=K.get('disc', .80), x=w['x1'] - W / 2))
    wh = wheelset(c, 1); S = orient(dense(c.S, K.get('cap', {}))); S = S[visible(S, wh)]; print(id, 'visible faces', len(S), '%.0fs' % (time.time() - t0)); pr = []; V = index(S); L = []; lm = lampmap(S)
    for q, (n, e, wn) in enumerate(((K.get('n0', 62000), .0012, .30), (10500, .008, .16), (*K.get('n2', (2300, .045)), .05))):
        if q == 1: S1 = soup(V); k = np.isin(S1.m, [M[i] for i in ('seat', 'seat2', 'void', 'alum', 'plast', 'mirror')]); V = index(cat(S1[~k], soup(simplify(index(S1[k]), int(k.sum() * .16), .02, .1, 8))))
        if q == 2: S2 = soup(V); V = index(S2[visible(S2, wh, clear=False)])
        V = simplify(V, n, e, wn, 8 if q else 0); L.append(V)
    for q, V in enumerate(L):
        P, N, m, p, I = V; so = soup(V); gl = np.isin(so.m, [M['glass'], M['lens']]); ao = occlusion(P, N, np.concatenate([so.T[~gl], wh.T]), m != 0, (160, 96, 64)[q]); f = m[I.reshape(-1, 3)[:, 0]]; grp = [('p', f == 0), ('t', (f != 0) & ~np.isin(f, [M['glass'], M['lens']])), ('g', np.isin(f, [M['glass'], M['lens']]))] if q < 2 else [('t', f >= 0)]
        for k, s in grp:
            if s.any(): u, i = np.unique(I.reshape(-1, 3)[s], return_inverse=True); pr.append((f'{k}{q}', (P[u], N[u], m[u], p[u], i.reshape(-1).astype(np.uint32)), ao[u], lm(P[u])))
        for j in (0, 1): w = wheel(c.wc[j], q); W = index(w); pr.append((f'{"fr"[j]}{q}', W, occlusion(W[0], W[1], w.T, W[2] >= 0, 96), W[2] * 0.))
    os.makedirs(OUT, exist_ok=True); sz = pack(f'{OUT}/{id}.glb', pr); tri = {n: len(v[4]) // 3 for n, v, *_ in pr}; tot = [sum(v * (2 if k[0] in 'fr' else 1) for k, v in tri.items() if k[1] == str(q)) for q in range(3)]
    b = [s for s in (S.T[..., 0], S.T[..., 1], S.T[..., 2])]; info = dict(tris=tot, kb=sz // 1024, front=round(c.w[0]['z'], 3), rear=round(-c.w[1]['z'], 3), track=round(c.wc[0]['x'], 3), trackR=round(c.wc[1]['x'], 3), radius=round(c.w[0]['R'], 3), radiusR=round(c.w[1]['R'], 3), x=float(b[0].max().round(3)), y=float(b[1].max().round(3)), z=[float(b[2].min().round(3)), float(b[2].max().round(3))])
    for k in ('head', 'brake', 'chrome', 'alum'): t = S.T[S.m == M[k]]; info[k] = [t.min((0, 1)).round(2).tolist(), t.max((0, 1)).round(2).tolist()] if len(t) else None
    print(json.dumps(info), tri, '%.0fs' % (time.time() - t0), flush=True)
if __name__ == '__main__': src = sys.argv[1]; [bake(i, src) for i in (sys.argv[2:] or CARS)]
