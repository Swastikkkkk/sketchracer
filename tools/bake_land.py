# step 2 of the landscape bake: erosion, ground colour and distant ranges for each circuit.
#   node tools/bake_land.mjs W && gcc -O3 -march=native -ffast-math -shared -fPIC tools/erode.c -o W/erode.so -lm && python3 tools/bake_land.py W public/a/land [track]
# <id>_h.webp   near heights, 641^2 (4 m), 16 bit in RG, lossless      <id>_c.webp  near ground colour (RGB, sRGB) and bare soil (A), 2048^2
# <id>_r.webp   far ring heights, 16 bit in RG, polar grid             <id>_f.webp  far colour, polar        <id>_s.webp  far normal xz + occlusion, polar
import numpy as np, json, sys, ctypes, os, time
from scipy import ndimage as nd
from PIL import Image
W_, OUT = sys.argv[1:3]; ONLY = sys.argv[3:]; os.makedirs(OUT, exist_ok=True); L = ctypes.CDLL(W_ + '/erode.so' if os.path.exists(W_ + '/erode.so') else W_ + '/../erode.so'); F = np.float32
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); f_ = ctypes.c_float; i_ = ctypes.c_int
def spl(z, U, fix, tal, dx, its, K, m=.45): A = np.ones_like(z); L.spl(ptr(z), ptr(U), ptr(fix), ptr(tal), ptr(A), i_(z.shape[0]), f_(dx), i_(its), f_(K), f_(m)); return A
def rain(z, w, drops, life, seed, cell): S = np.zeros_like(z); L.rain(ptr(z), ptr(w), ptr(S), i_(z.shape[0]), i_(drops), i_(life), ctypes.c_uint(seed), f_(cell)); return S
# --- the same noise as noise.js
def hsh(x, y, s):
    x = x.astype(np.int64); y = y.astype(np.int64); M = 0xffffffff; h = ((x * 374761393) & M); h = (h + ((y * 668265263) & M) + ((s * 1274126177) & M)) & M; h = ((h ^ (h >> 13)) * 1274126177) & M; return ((h ^ (h >> 16)) & M).astype(F) / 4294967296
def vnoise(x, y, s=0):
    xi = np.floor(x); yi = np.floor(y); fx = (x - xi).astype(F); fy = (y - yi).astype(F); u = fx**3 * (fx * (fx * 6 - 15) + 10); v = fy**3 * (fy * (fy * 6 - 15) + 10); a, b, c, d = hsh(xi, yi, s), hsh(xi + 1, yi, s), hsh(xi, yi + 1, s), hsh(xi + 1, yi + 1, s); return (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) * 2 - 1
def fbm(x, y, o=5, s=0):
    a = .5; f = 0; n = 0
    for i in range(o): f = f + a * vnoise(x, y, s + i * 17); n += a; a *= .5; x, y = x * 1.62 - y * 1.18, x * 1.18 + y * 1.62
    return f / n
def ridged(x, y, o=5, s=0):
    a = .5; f = 0; n = 0; w = 1
    for i in range(o): v = 1 - np.abs(vnoise(x, y, s + i * 13)); v = v * v; f = f + a * v * w; n += a; w = np.clip(v * 1.6, 0, 1); a *= .5; x, y = x * 1.62 - y * 1.18, x * 1.18 + y * 1.62
    return f / n
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(F)
lerp = lambda a, b, t: a + (b - a) * t
def cells(x, y, s): # jittered grid parcels: id hash and distance to the border
    xi = np.floor(x); yi = np.floor(y); d1 = np.full(x.shape, 9., F); d2 = d1.copy(); idv = np.zeros(x.shape, F)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cx, cy = xi + a, yi + b; px = cx + .5 + .7 * (hsh(cx, cy, s) - .5); py = cy + .5 + .7 * (hsh(cx, cy, s + 1) - .5); d = np.maximum(np.abs(px - x), np.abs(py - y)) * .75 + (np.abs(px - x) + np.abs(py - y)) * .25; k = d < d1; d2 = np.where(k, d1, np.minimum(d2, d)); idv = np.where(k, hsh(cx, cy, s + 2), idv); d1 = np.where(k, d, d1)
    return idv, d2 - d1
smp = lambda A, X, Z, cell, o=1: nd.map_coordinates(A, [(Z / cell + (A.shape[0] - 1) / 2).ravel(), (X / cell + (A.shape[1] - 1) / 2).ravel()], order=o, mode='nearest', prefilter=o > 1).reshape(X.shape).astype(F)
FC, FN = 8., 2049 # far field: 8 m, 16.4 km across
RA, RR, R0, RK, SQ = 768, 96, 1210., 6.2, 26 / 56 # far mesh: angles, rings, first radius, ratio, share of rings morphing from square to circle. terrain.js uses the same numbers
TW, TH = 4096, 768 # far textures
def polar(a, r): # a, r in 0..1
    t = a * 2 * np.pi; rr = R0 * RK**r; m = np.maximum(np.abs(np.cos(t)), np.abs(np.sin(t))); q = np.where(r < SQ, lerp(1 / m, 1, np.minimum(1, r / SQ)), 1); return np.cos(t) * rr * q, np.sin(t) * rr * q
def terrace(p, H, hard): # desert strata: benches with cliffs between. p 0..1
    lv = np.array([0, .10, .16, .30, .36, .60, .66, 1.]); hv = np.array([0, .03, .20, .27, .52, .60, .96, 1.]); return np.interp(p, lv, hv).astype(F) * H
def far_design(d, X, Z, N0): # target landscape for the 16 km field
    b, s = d['biome'], d['seed']; R = np.hypot(X, Z); q = np.maximum(np.abs(X), np.abs(Z))
    if b == 'alpine':
        v = np.abs(Z - 500 * np.sin(X / 2100 + .6) + 250 * fbm(X / 1500, Z / 1500, 2, 5)); valley = sm(700, 3600, v) ; rim = sm(1100, 5200, R); big = .45 + .75 * ridged(X / 3600 + 3, Z / 3600, 4, s + 31)
        z = 40 + 40 * fbm(X / 700, Z / 700, 4, s) + 1000 * d.get('rise', 1) * rim * (.16 + .84 * valley) * big; U = .5 + z * .0032; return z, U, q
    if b == 'coast':
        cl = d['sea']['d'] + 46 * fbm(X / 210, np.full(X.shape, 3.3, F), 4, s + 2) ; head = 2100 * sm(1700, 3600, X) * (.45 + .55 * vnoise(X / 1100, X * 0 + 2., 9)) * sm(8300, 5200, X) + 1500 * sm(-2300, -4200, X) - 500 * sm(1250, 1900, np.abs(X)) * sm(2900, 2000, np.abs(X)); cl = cl + head + 160 * fbm(X / 420, Z / 420, 4, 8) * sm(1250, 1900, np.abs(X))
        e = cl - Z; land = sm(-10, 60, e); z = -40 + land * 44 + sm(0, 2600, e) * (200 + 330 * ridged(X / 2300 + 1, Z / 2300, 4, s + 31)) * (.5 + .5 * sm(900, 2600, R)) + sm(20, 500, e) * sm(1500, 2600, np.abs(X)) * 190 * (.5 + ridged(X / 900, Z / 900, 3, 4)) 
        for ix, iz, ir, ih in ((2600, 5400, 700, 230), (-900, 5900, 480, 150), (4600, 4700, 520, 260), (900, 6700, 900, 330)): g = np.hypot((X - ix) * .7, Z - iz) / ir + .35 * fbm(X / 330, Z / 330, 4, 12); z = np.maximum(z, -40 + (ih + 60) * sm(1, .1, g) * (.6 + .6 * ridged(X / 500, Z / 500, 3, 3)))
        return z, .3 + np.maximum(z, 0) * .004, q
    f = fbm(X / 1500 + 7, Z / 1500, 4, s + 40) + .55 * fbm(X / 420, Z / 420, 4, s + 41) + .22 * sm(1300, 5000, R) - .06; p = sm(-.02, .34, f) + .0; return p, None, q
def heights(d, id):
    rd = lambda k: np.fromfile(f'{W_}/{id}_{k}.f32', F); H = rd('H').reshape(641, 641); E = rd('E').reshape(641, 641); N0 = rd('N').reshape(657, 657); b, s = d['biome'], d['seed']; ax = (np.arange(FN) - (FN - 1) / 2) * FC
    X, Z = np.meshgrid(ax.astype(F), ax.astype(F)); q = np.maximum(np.abs(X), np.abs(Z)); nat = smp(N0, X, Z, 8.); near = smp(H, X, Z, 4.); e8 = np.where(q <= 1280, smp(E, X, Z, 4.), 999); t0 = time.time(); wy = d['waterY'] if b != 'desert' else -999
    if b == 'desert':
        P, _, _ = far_design(d, X, Z, nat); n1 = fbm(X / 300, Z / 300, 4, s + 9) + sm(700, 1100, np.hypot(X, Z * 1.08)) * .45 - .16; Pn = sm(-.10, .20, n1) * (.42 + .5 * sm(-.3, .5, fbm(X / 700, Z / 700, 2, 77))); P = lerp(Pn, P, sm(1000, 2100, q)); P = np.clip(P, 0, 1); pz = (P * 260).astype(F); fix = ((P < .015) | (e8 < 30)).astype(np.uint8); A = spl(pz, np.full_like(pz, .25), fix, np.full_like(pz, 1.6), FC, 14, .035); P = nd.gaussian_filter(np.clip(pz / 268, 0, 1), 1.6); P = P + .022 * fbm(X / 60, Z / 60, 3, 3) * sm(0, .1, P)
        base = lerp(nat - sm(-.05, .12, n1) * (48 + 14 * vnoise(X / 90, Z / 90, 4)), 10 * fbm(X / 900, Z / 900, 4, s + 3) + 8, sm(1000, 1900, q)); z = base + terrace(P, 1, 1) * lerp(92, 330, sm(900, 3200, np.hypot(X, Z)))
    else:
        D0, U, _ = far_design(d, X, Z, nat); t = sm(1000, 2300, np.hypot(X, Z) + 420 * fbm(X / 600, Z / 600, 3, 95)) if b == 'alpine' else np.maximum(sm(1150, 1900, np.abs(X)), sm(1300, 700, Z + 2000 + 200 * fbm(X / 500, Z / 500, 3, 95))) ; z = lerp(nat, D0, t).astype(F); U = lerp(.05 + np.maximum(nat - 20, 0) * .002, U, t).astype(F); z = z + (9 * fbm(X / 70, Z / 70, 3, 91) + 5 * vnoise(X / 19, Z / 19, 92)) * sm(30, 160, e8) * sm(wy + 3, wy + 14, z); lock = (e8 < 34) | (z < wy + 1); z = np.where(e8 < 34, near, z).astype(F); tal = np.full_like(z, 1.05 if b == 'alpine' else .75); tal += .35 * fbm(X / 300, Z / 300, 3, 6) + .5 * vnoise(X / 21, Z / 21, 7)
        # coarse pass at 16 m finds the valleys, a finer one cuts the gullies
        zc = z[::2, ::2].copy(); spl(zc, U[::2, ::2].copy() * 1.6, lock[::2, ::2].astype(np.uint8), tal[::2, ::2].copy(), 16., 45, .09 if b == 'alpine' else .07); up = nd.zoom(np.pad(zc, 0), (FN / zc.shape[0]), order=1)[:FN, :FN].astype(F); up = nd.gaussian_filter(up, 1); z = np.where(lock, z, up).astype(F); A = spl(z, U * .8, lock.astype(np.uint8), tal.astype(F), FC, 9, .09 if b == 'alpine' else .07)
        # soil creep rounds the foothills, the summits keep their edges
        for sg, lo, hi, k in ((7, 60, 330, .8), (3, 150, 620, .75), (1.8, 1e4, 1e5, .62)) if b == 'alpine' else ((5, 90, 420, .62), (2, 1e4, 1e5, .7)): g = nd.gaussian_filter(z, sg); z = np.where(lock, z, lerp(z, g, k * sm(hi, lo, g))).astype(F)
    print(id, 'spl', round(time.time() - t0, 1), z.min(), z.max()); z = z.astype(F); w = sm(30, 60, np.where(q < 1290, e8, 999)); w = np.maximum(w, 0).astype(F); w *= (z > wy - 3); S = rain(z, w * (.5 if b == 'alpine' else .9), 1500000 if b != 'alpine' else 2200000, 46, s, FC); z = nd.gaussian_filter(z, .45).astype(F)
    # near field: 4 m, blended into the untouched corridor
    an = (np.arange(641) - 320) * 4.; xn, zn = np.meshgrid(an.astype(F), an.astype(F)); hn = smp(z, xn, zn, FC, 3 if b != 'desert' else 1); k = sm(6, 62, E); amp = np.clip((hn - nd.gaussian_filter(hn, 6)) , -4, 4); hn = hn + (1.1 * fbm(xn / 38, zn / 38, 4, 21) + .5 * fbm(xn / 13, zn / 13, 2, 22)) * k * (hn > wy + 1); hn = lerp(H, hn, k).astype(F); Sn = rain(hn, (k * .7 * (hn > wy)).astype(F), 260000, 50, s + 3, 4.); hn = np.where(E < 6, H, hn).astype(F)
    if b != 'desert': hn = np.where((H > wy + 2) & (E < 90), np.maximum(hn, wy + 1), hn).astype(F)
    # keep the ground from burying the view: next to the road it may not rise more steeply than the original by much
    if id.startswith('b_'): pass # a land without a road
    else: hn = np.minimum(hn, H + 3 + .42 * np.maximum(E - 6, 0)).astype(F); hn = np.maximum(hn, H - 3 - .30 * np.maximum(E - 6, 0)).astype(F) if b != 'desert' else hn
    zz = z.copy(); m = q <= 1276; zz[m] = smp(hn, X[m], Z[m], 4.); return dict(H=H, E=E, X=X, Z=Z, z=zz, A=A, S=S, hn=hn, Sn=Sn, wy=wy)
def shade(z, cell, el=35, az=2.4): gy, gx = np.gradient(z, cell); n = np.dstack([-gx, np.ones_like(z), -gy]); n /= np.linalg.norm(n, axis=2, keepdims=True); l = np.array([np.cos(np.radians(el)) * np.cos(az), np.sin(np.radians(el)), np.cos(np.radians(el)) * np.sin(az)]); return np.clip(n @ l, 0, 1)
# ---- colour. every function works on any set of points, so the near map and the far ring agree where they meet
mx = lambda c, k, m: c + (np.asarray(k, F) - c) * m[..., None]
def occl(z, cell): a = np.ones_like(z); [a.__isub__(np.clip((nd.gaussian_filter(z, s) - z) / (s * cell) * k, -.10, .5)) for s, k in ((1.5, .55), (5, .8), (16, .9))]; return np.clip(a, .30, 1.1).astype(F)
def paint(d, X, Z, h, sl, nz, A, S, ao, E=None, px=2.): # sl: slope, nz: how much the ground faces north, px: metres per texel (E: distance beyond the barrier, near map only)
    b, s = d['biome'], d['seed']; far = E is None; C = np.zeros(X.shape + (3,), F); soil = np.zeros(X.shape, F); n1, n2, n3 = fbm(X / 210, Z / 210, 4, 51), fbm(X / 31, Z / 31, 3, 52), fbm(X / 7, Z / 7, 2, 53); f = fbm(X / 170, Z / 170, 3, s + 60); wetl = np.clip(np.log2(np.maximum(A, 1)) / 14, 0, 1).astype(F); can = np.zeros(X.shape, F)
    out = np.ones(X.shape, F) if far else sm(14, 60, E); a0 = .35 * np.sin(X / 900) + .5; u, v = X * np.cos(.5) + Z * np.sin(.5), Z * np.cos(.5) - X * np.sin(.5); u = u + 26 * vnoise(X / 260, Z / 260, 61); v = v + 26 * vnoise(X / 260, Z / 260, 62)
    if b == 'alpine':
        C[:] = (.078, .104, .032); C = mx(C, (.135, .135, .052), sm(-.25, .5, n1 + n2 * .6) * .75); C = mx(C, (.046, .078, .022), sm(.42, .8, wetl + n2 * .15) * .7); C = mx(C, (.16, .145, .07), sm(.15, .55, n3 * .6 + n2 * .7) * .35)
        id, br = cells(u / 170, v / 105, 71); fld = sm(.34, .2, sl) * sm(.16, .02, f) * out * sm(330, 230, h); g = np.zeros_like(C); r = (id * 977) % 1
        for lo, hi, c in ((0, .30, (.072, .108, .028)), (.30, .48, (.125, .145, .045)), (.48, .62, (.19, .175, .075)), (.62, .78, (.052, .088, .024)), (.78, .90, (.235, .19, .075)), (.90, 1.01, (.105, .078, .048))): g[(id >= lo) & (id < hi)] = c
        th = id * 3.14; ph = (u * np.cos(th * .5) + v * np.sin(th * .5)) * 2 * np.pi / 11; g *= (1 + (.13 if px < 4 else .05) * np.tanh(3 * np.sin(ph)) * (r > .3) + .22 * n2 + .12 * n3)[..., None]; C = C + (g - C) * (fld * .92)[..., None]; hedge = sm(.035, .02, br) * fld * (hsh(np.floor(u / 170), np.floor(v / 105), 3) > .35) * sm(-.4, .1, n3 + .2); C = mx(C, (.030, .042, .015), hedge * .85); can = np.maximum(can, hedge * .35)
        tl = 500 + 110 * n1 + 60 * n2; C = mx(C, (.125, .118, .058), sm(330, 620, h + 90 * n2)); fo = sm(-.10, .04, f + n3 * .12 + n2 * .1 + sm(.25, .6, sl) * .35 * (h > 60)) * sm(tl + 40, tl - 60, h) * sm(1.25, .9, sl) * (sm(5, 60, h) if far else 1); fo = fo * (sm(-.5, -.15, fbm(X / 420, Z / 420, 3, 97) + .1)); fk = fo if far else fo * (.45 + .4 * sm(120, 330, E)); tree = np.clip(.62 + .9 * vnoise(X / 6.5, Z / 6.5, 54) * .6 + .55 * vnoise(X / 15, Z / 15, 55), .25, 1.5); sp = sm(-.3, .4, fbm(X / 95, Z / 95, 3, 56))[..., None]; cc = (np.array((.016, .030, .013), F) * (1 - sp) + np.array((.030, .046, .016), F) * sp) * tree[..., None]; cc = cc * (1 if far else 1.25); C = C + (cc - C) * fk[..., None]; can = np.maximum(can, fo)
        rk = sm(.80, 1.12, sl + n2 * .3 + n3 * .22 + sm(500, 1000, h) * .26); band = .75 + .5 * vnoise(h / 21 + n2 * 1.6, n1 * 3, 57); rc = np.array((.205, .195, .18), F) * band[..., None] * (1 + .35 * n3)[..., None]; C = C + (rc - C) * rk[..., None]; can *= 1 - rk; scr = sm(.55, .75, sl) * (1 - rk) * sm(420, 720, h + 120 * n2); C = mx(C, (.24, .23, .21), scr * .8); soil = np.maximum(soil, scr * .7)
        lk = d.get('look'); q1, q2 = fbm(X / 55, Z / 55, 3, s + 101), vnoise(X / 9.5, Z / 9.5, s + 102)
        if lk == 'autumn': # whole slopes turn: maple red, copper, gold, with dark conifers left standing
            t = np.clip(.5 + .75 * q1 + .45 * q2, 0, 1); red, cop, gol = np.array((.175, .030, .012), F), np.array((.205, .078, .016), F), np.array((.245, .150, .026), F); lf = np.where(t[..., None] < .5, red + (cop - red) * (t[..., None] * 2), cop + (gol - cop) * (t[..., None] * 2 - 1)) * np.clip(.55 + .8 * tree, .5, 1.5)[..., None]; C = C + (lf - C) * (fk * sm(-.42, -.1, fbm(X / 120, Z / 120, 3, s + 103)) * .92)[..., None]
            C = mx(C, (.165, .135, .055), (1 - fk) * sm(-.5, .3, n1 + n2 * .5) * .55); C = mx(C, (.20, .085, .025), (1 - fk) * sm(.2, .6, n2 + n3 * .6) * .6)
        if lk == 'moor': # rough grass, burnt heather in patches, peat in the wet hollows, bare rock high up
            C[:] = (.128, .118, .046); C = mx(C, (.085, .098, .032), sm(-.2, .4, n1) * .7); hz_ = sm(.02, .16, fbm(X / 95, Z / 95, 4, s + 104) + .12 * n3); C = mx(C, (.092, .052, .052), hz_ * .85); C = mx(C, (.135, .062, .078), hz_ * sm(.2, .5, q2 + n3 * .5) * .6); C = mx(C, (.20, .165, .075), sm(.25, .6, n2 + n3 * .4) * .5); C = mx(C, (.045, .040, .022), sm(.45, .75, wetl) * .7); fo = fo * 0; can = hz_ * .06
            rk = sm(.62, .95, sl + n2 * .3 + n3 * .22 + sm(180, 520, h) * .30)
        if lk in ('autumn', 'moor'): band = .75 + .5 * vnoise(h / 21 + n2 * 1.6, n1 * 3, 57); C = C + (np.array((.185, .18, .17), F) * band[..., None] - C) * rk[..., None]
        if lk == 'snow': # everything flat enough holds snow; firs show through, wind bares the ridges
            wh = np.array((.80, .84, .91), F) * (1 + .05 * n1 + .035 * n2 + .03 * n3)[..., None]; hold = sm(1.25, .78, sl + n3 * .18 + n2 * .16); tr = (np.array((.030, .040, .034), F) * tree[..., None]); ft = fk * np.clip(.62 + .35 * q2, .2, .95); C = C + (wh - C) * hold[..., None]; C = C + (tr + (wh - tr) * sm(.75, 1.4, tree)[..., None] * .55 - C) * ft[..., None]
        sn = sm(-40, 120, h - (d.get('snowline', 2000 if lk in ('autumn', 'moor') else 590) + 140 * n1 + 100 * n2 + 40 * n3 - 170 * nz)) * sm(1.75, 1.05, sl + n3 * .25 + n2 * .2); C = mx(C, (.80, .83, .88), sn); can *= 1 - sn
    elif b == 'coast':
        C[:] = (.215, .175, .080); C = mx(C, (.135, .130, .055), sm(-.3, .4, n1 + n2 * .5) * .8); C = mx(C, (.27, .19, .115), sm(.05, .5, n2 + n3 * .5 - n1 * .4) * .55); C = mx(C, (.085, .10, .036), sm(.42, .8, wetl + n2 * .15) * .75)
        id, br = cells(u / 120, v / 80, 71); fld = sm(.45, .28, sl) * sm(.12, -.05, f) * out * sm(200, 130, h) * (id < .72); r = (id * 977) % 1; g = np.zeros_like(C)
        for lo, hi, c in ((0, .16, (.26, .205, .095)), (.16, .34, (.20, .14, .085)), (.34, .55, (.165, .155, .065)), (.55, .73, (.245, .165, .10))): g[(id >= lo) & (id < hi)] = c
        rows = np.sin((u if px < 4 else u * .5) * 2 * np.pi / 6.5) * np.sin(v * 2 * np.pi / 6.5); vine = np.sin((u * np.cos(id * 9) + v * np.sin(id * 9)) * 2 * np.pi / 4.4); grove = (id >= .34); g = g * (1 + .2 * n2)[..., None]; C = C + (g - C) * (fld * .85)[..., None]; C = mx(C, (.055, .066, .03), fld * np.where(grove, sm(.1, .5, rows) * .85, np.where(id < .16, 0, sm(0, .6, vine) * .55))); C = mx(C, (.05, .058, .024), sm(.035, .015, br) * fld * .8)
        ter = sm(.2, .3, sl) * sm(.75, .55, sl) * sm(-.1, .15, fbm(X / 330, Z / 330, 3, 44)) * sm(260, 150, h) * out; C = mx(C, (.33, .29, .22), ter * sm(.22, .10, np.abs(((h / 4.5) % 1) - .5)) * .5)
        mq = sm(-.16, .10, f + n2 * .3 + n3 * .16 + sm(.3, .7, sl) * .18) * out * sm(1.2, .85, sl) * sm(-13, -6, h); bush = np.clip(.75 + .8 * vnoise(X / 5.2, Z / 5.2, 54), .2, 1.6); cc = np.array((.044, .052, .021), F) * bush[..., None]; C = C + (cc - C) * (mq * (.9 if far else .30 + .5 * sm(100, 300, E)))[..., None]; can = np.maximum(can, mq * .5)
        rk = sm(.84, 1.12, sl + n2 * .3 + n3 * .22); band = .74 + .5 * vnoise(h / 9 + n2 * 2.2, n1 * 3, 57); rc = np.array((.36, .305, .225), F) * band[..., None] * (1 + .3 * n3)[..., None]; C = C + (rc - C) * rk[..., None]; can *= 1 - rk; sh = sm(-10.5, -12.6, h + n3); C = mx(C, (.40, .325, .215), sh); C = mx(C, (.16, .135, .10), sm(-13.2, -14.2, h) * .8); soil = np.maximum(soil, sh)
    else:
        C[:] = (.42, .225, .122); C = mx(C, (.47, .285, .165), sm(-.2, .5, n1 + n2 * .4) * .7); C = mx(C, (.36, .150, .072), sm(.0, .5, n2 - n1 * .5 + n3 * .3) * .6); C = mx(C, (.52, .36, .24), sm(.40, .72, wetl + n3 * .08) * sm(.5, .2, sl) * .8); C = mx(C, (.30, .155, .085), sm(.05, .5, np.log1p(np.maximum(S, 0)) * .6 + n2 * .2) * .35)
        scrub = sm(.18, .42, vnoise(X / 4.6, Z / 4.6, 54) + .35 * f + .25 * n1) * sm(.5, .3, sl); C = mx(C, (.115, .108, .052), scrub * (.62 if far else .42)); tal = sm(.42, .62, sl + .1 * n3); C = mx(C, (.33, .14, .068), tal * .75); soil = np.maximum(soil, sm(.30, .5, sl) * .8)
    path = np.zeros(X.shape, F)
    if not far:
        g = fbm(X / 330, Z / 330, 3, s + 88) + .02 * vnoise(X / 40, Z / 40, 89); gy, gx = np.gradient(g, px); dl = np.abs(g) / np.maximum(np.hypot(gx, gy), 1e-5); path = sm(2.3, 1.2, dl) * sm(9, 16, E) * sm(.42, .28, sl); pc = (.62, .65, .70) if d.get('look') == 'snow' else {'alpine': (.255, .22, .165), 'coast': (.37, .285, .185), 'desert': (.50, .335, .22)}[b]; C = mx(C, pc, path * .85); C = mx(C, (.72, .75, .80) if d.get('look') == 'snow' else (.09, .11, .035) if b == 'alpine' else C.mean((0, 1)), path * sm(.55, .2, dl) * .5 * (b != 'desert'))
        sr = sm(2.5, 3.1, E) * sm(5.9, 5.2, E); mud = .8 + .3 * n3; C = C + (np.array(pc, F) * mud[..., None] - C) * (sr * .85)[..., None]; path = np.maximum(path, sr)
        # worn ground: gates, crossings, spectator banks
        wr = (.25 if d.get('look') == 'snow' else 1) * sm(.22, .5, n2 + .5 * n3) * sm(40, 8, E) * sm(1, 6, E) * .55; C = mx(C, pc, wr); soil = np.maximum(soil, wr)
    if not far and b != 'desert': C *= (1 + .14 * n1 + .10 * n2)[..., None]
    return np.clip(C * np.clip(ao, .3, 1.08)[..., None], .004, .9), np.clip(np.maximum(soil, path), 0, 1), can.astype(F), path
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); u8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
def h16(z, p, lossless=True): lo, hi = float(z.min()), float(z.max()); q = np.clip(np.round((z - lo) / max(hi - lo, 1) * 8191), 0, 8191).astype(np.uint16); Image.fromarray(np.dstack([(q >> 5).astype(np.uint8), ((q & 31) * 8 + 4).astype(np.uint8), np.zeros(q.shape, np.uint8)])).save(p, lossless=True, quality=100, method=6); return [lo, hi]
def bake(d, id, f):
    G = np.fromfile(f'{W_}/{id}_G.f32', F).reshape(641, 641); Sx = np.fromfile(f'{W_}/{id}_S.f32', F).reshape(641, 641); E = f['E']; n = d['n']; ly = np.interp(Sx.ravel(), np.arange(n) * d['step'], d['y']).reshape(641, 641) - .45; q = np.where(Sx > d['length'] / 2, Sx - d['length'], Sx) # level ground for the paddock and the stands
    pw = np.maximum(sm(-60, -22, q) * sm(240, 200, q) * (G < 0) * sm(86, 50, E), np.maximum(sm(-160, -128, q), 0) * sm(310, 282, q) * (G > 0) * sm(84, 62, E)) * sm(-1, 4, E); f['hn'] = lerp(f['hn'], ly + .25 * fbm(q / 30, E / 30, 3, 5), nd.gaussian_filter(pw, .8) * (E > 0)).astype(F); M = {}; hn = f['hn']; J = OUT + '/' + id; M['h'] = h16(hn, J + '_h.webp'); SX = 2048; ax = ((np.arange(SX) + .5) / SX * 2560 - 1280).astype(F); X, Z = np.meshgrid(ax, ax); px = 2560 / SX; s4 = lambda a, o=1: smp(a, X, Z, 4., o)
    h = s4(hn, 3); gy, gx = np.gradient(hn, 4.); sl = s4(np.hypot(gx, gy)); An = s4(nd.gaussian_filter(np.where(np.abs(f['z']) < 1e9, f['A'], 1)[1025 - 161:1025 + 162, 1025 - 161:1025 + 162], .6).astype(F) if 0 else np.zeros_like(hn)); An = smp(f['A'], X, Z, FC); Sn = s4(np.maximum(f['Sn'], 0)); ao = s4(occl(hn, 4.)); nz = s4(gy / np.sqrt(1 + gx**2 + gy**2)); C, soil, can, path = paint(d, X, Z, h, sl, nz, An, Sn, ao, s4(E), px)
    e = s4(E); g = nd.map_coordinates(G, [(Z / 4 + 320).ravel(), (X / 4 + 320).ravel()], order=0).reshape(X.shape); q = nd.map_coordinates(q, [(Z / 4 + 320).ravel(), (X / 4 + 320).ravel()], order=0).reshape(X.shape) # paddock behind the pits and the ground around the stands
    pad = sm(-14, -4, q) * sm(196, 184, q) * (g < 0) * sm(1.5, 3, e) * sm(52, 47, e + 3 * fbm(X / 14, Z / 14, 2, 9)); C = mx(C, (.115, .112, .105) if d['biome'] != 'desert' else (.24, .165, .115), pad * .92); C *= (1 - pad * .25 * sm(-.2, .5, fbm(X / 9, Z / 9, 3, 19)))[..., None]; fan = sm(20, 40, q) * sm(290, 270, q) * (g > 0) * sm(3, 5, e) * sm(30, 24, e + 5 * fbm(X / 14, Z / 14, 2, 9)); C = mx(C, (.58, .60, .64) if d.get('look') == 'snow' else (.20, .175, .125) if d['biome'] != 'desert' else (.40, .25, .15), fan * .6); soil = np.maximum(soil, fan * .7); hard = np.maximum(path, np.maximum(pad, fan * .8))
    al = u8(np.maximum(soil * .62, hard * 1.) / 1.); al = (np.round(al / 17) * 17).astype(np.uint8); Image.fromarray(np.dstack([u8(srgb(C)), al])).save(J + '_c.webp', quality=74, alpha_quality=60, method=6, use_sharp_yuv=True, exact=True); print(id, 'near map', os.path.getsize(J + '_c.webp') // 1024, 'KB')
    # far ring
    a = np.arange(RA) / RA; r = np.arange(RR + 1) / RR; aa, rr = np.meshgrid(a, r); x, z_ = polar(aa, rr); hv = smp(f['z'], x.astype(F), z_.astype(F), FC); M['r'] = h16(hv, J + '_r.webp'); a = (np.arange(TW) + .5) / TW; r = (np.arange(TH) + .5) / TH; aa, rr = np.meshgrid(a, r); x, z_ = polar(aa, rr); X, Z = x.astype(F), z_.astype(F); s8 = lambda a, o=1: smp(a, X, Z, FC, o)
    zf = f['z']; h = s8(zf, 3 if d['biome'] != 'desert' else 1); gy, gx = np.gradient(zf, FC); sl = s8(np.hypot(gx, gy)); nz = s8(gy / np.sqrt(1 + gx**2 + gy**2)); C, soil, can, _ = paint(d, X, Z, h, sl, nz, s8(f['A']), s8(f['S']), s8(occl(zf, FC)), None, 8.)
    rough = sm(.5, 1, sl); hh = h + can * (7 + 1.8 * vnoise(X / 7.5, Z / 7.5, 54) + 2.2 * vnoise(X / 17, Z / 17, 55)) + rough * (5 * ridged(X / 60, Z / 60, 3, 66) + 1.6 * vnoise(X / 14, Z / 14, 67)); ha, hr = np.gradient(hh, axis=1), np.gradient(hh, axis=0); xa, xr, za, zr = np.gradient(X, axis=1), np.gradient(X, axis=0), np.gradient(Z, axis=1), np.gradient(Z, axis=0); xa[:, [0, -1]] = xa[:, [1, -2]]; za[:, [0, -1]] = za[:, [1, -2]]; ha[:, [0, -1]] = ha[:, [1, -2]]; dt = xa * zr - xr * za; dx = (ha * zr - hr * za) / dt; dz = (hr * xa - ha * xr) / dt; ln = np.sqrt(1 + dx * dx + dz * dz); ao = np.clip(s8(occl(zf, FC)), .35, 1)
    Image.fromarray(u8(srgb(C / np.clip(s8(occl(zf, FC)), .3, 1.08)[..., None]))).save(J + '_f.webp', quality=70, method=6, use_sharp_yuv=True); Image.fromarray(u8(np.dstack([-dx / ln * .5 + .5, ao, -dz / ln * .5 + .5]))).save(J + '_s.webp', quality=72, method=6, use_sharp_yuv=True); print(id, 'far', [os.path.getsize(J + k) // 1024 for k in ('_h.webp', '_r.webp', '_f.webp', '_s.webp')]); return M
if __name__ == '__main__': # CACHE=1 repaints without eroding again
    for id in ONLY or ['valdorna', 'costa', 'redrock']:
        d = json.load(open(f'{W_}/{id}.json')); c = f'{W_}/{id}_f.npz'
        if os.environ.get('CACHE') and os.path.exists(c): f = dict(np.load(c)); f['E'] = np.fromfile(f'{W_}/{id}_E.f32', F).reshape(641, 641)
        else: f = heights(d, id); np.savez(c, **{k: f[k] for k in ('z', 'hn', 'A', 'S', 'Sn')})
        m = bake(d, id, f); p = OUT + '/land.json'; J = json.load(open(p)) if os.path.exists(p) else {}; J[id] = m; json.dump(J, open(p, 'w'))
