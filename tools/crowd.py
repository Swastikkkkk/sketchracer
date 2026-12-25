# Spectators, photographed one by one from posed 3D people. Bodies: the MakeHuman base mesh, morphs and weights (CC0). Clothes, hair, caps and poses are made here.
# usage: python3 tools/crowd.py <makehuman/makehuman/data> <out dir> [first] [last]   then: python3 tools/crowd.py pack <out dir>
import sys, os, json, math, random, numpy as np
CW, CH, N = 128, 192, 16  # one cell, people per row; row 0 stands (from the hip up), row 1 sits
if sys.argv[1] == 'pack':
    from PIL import Image; from scipy import ndimage as nd
    A = np.zeros((CH * 2, CW * N, 4), np.uint8)
    for i in range(N * 2):
        c = np.asarray(Image.open(f'{sys.argv[2]}/{i}.png').convert('RGBA')).astype(np.float32); m = np.asarray(Image.open(f'{sys.argv[2]}/{i}_m.png').convert('RGBA')).astype(np.float32)
        a = c[..., 3] / 255; rgb = c[..., :3]; shirt = np.where(m[..., 3] > 0, m[..., 0] / 255, 0); solid = a > .75; j = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True); rgb = rgb[j[0], j[1]]; shirt = shirt[j[0], j[1]]
        out = np.dstack([rgb, 255 * a * (1 - .3 * shirt)]).clip(0, 255).astype(np.uint8); y, x = i // N * CH, i % N * CW; out[:, [0, -1], 3] = 0; out[0, :, 3] = 0; A[y:y + CH, x:x + CW] = out
    im = Image.fromarray(A); im.save('public/a/tex/crowd.webp', quality=88, alpha_quality=95, method=6, exact=True); bg = Image.new('RGBA', im.size, (90, 110, 90, 255)); B = A.copy(); B[..., 3] = np.minimum(255, B[..., 3].astype(int) * 10 // 7); bg.alpha_composite(Image.fromarray(B)); bg.convert('RGB').save(f'{sys.argv[2]}/sheet.jpg', quality=90); print(os.path.getsize('public/a/tex/crowd.webp')); sys.exit()
import bpy, bmesh; from mathutils import noise
MH, OUT = sys.argv[1:3]; A0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; A1 = int(sys.argv[4]) if len(sys.argv) > 4 else N * 2; os.makedirs(OUT, exist_ok=True)
V, F, G, g = [], [], [], ''
for l in open(MH + '/3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': V.append([float(x) for x in p[1:4]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f': F.append([int(x.split('/')[0]) - 1 for x in p[1:]]); G.append(g)
V = np.array(V); G = np.array(G); SK = json.load(open(MH + '/rigs/default.mhskel')); WT = json.load(open(MH + '/rigs/default_weights.mhw'))['weights']
def target(v, name, k):
    for l in open(f'{MH}/targets/macrodetails/{name}.target'):
        p = l.split()
        if len(p) == 4 and p[0][0] != '#': v[int(p[0])] += k * np.array([float(x) for x in p[1:]])
# weights of nine stiff parts: 0 trunk, 1 head, then for each side upper arm, lower arm, upper leg, lower leg
def part(b):
    if b in ('head', 'neck02', 'neck03') or any(b.startswith(q) for q in ('jaw', 'eye', 'levator', 'oculi', 'orbicul', 'oris', 'risor', 'special', 'temporal', 'tongue')): return 1
    s = 0 if b.endswith('.L') else 1
    if b.startswith('upperarm'): return 2 + s
    if b.startswith(('lowerarm', 'wrist', 'finger', 'metacarpal')): return 4 + s
    if b.startswith('upperleg'): return 6 + s
    if b.startswith(('lowerleg', 'foot', 'toe')): return 8 + s
    return 0
W = np.zeros((len(V), 10))
for b, L in WT.items():
    k = part(b)
    for i, w in L: W[i, k] += w
S = W.sum(1, keepdims=True); W = np.where(S > 0, W / np.maximum(S, 1e-9), np.eye(10)[0])
def rot(a, b):  # least turn that takes direction a to b
    a = a / np.linalg.norm(a); b = np.array(b, float) / np.linalg.norm(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
def euler(x, y): cx, sx, cy, sy = math.cos(x), math.sin(x), math.cos(y), math.sin(y); return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def mat(name, col, rough=.8, sss=0, shirt=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = .02; m['shirt'] = shirt; return m
def mesh(name, v, f, m, smooth=0, fat=0, nz=0, seed=0):
    ids = sorted({i for q in f for i in q}); mp = {i: k for k, i in enumerate(ids)}; me = bpy.data.meshes.new(name); me.from_pydata([(v[i][0] * .1, -v[i][2] * .1, v[i][1] * .1) for i in ids], [], [[mp[i] for i in q] for q in f]); me.validate(); bm = bmesh.new(); bm.from_mesh(me)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    for q in bm.verts: p = q.co; q.co = p + q.normal * (fat + nz * noise.noise((p.x * 9 + seed, p.y * 9, p.z * 5)) + nz * .5 * noise.noise((p.x * 22 + seed, p.y * 22, p.z * 13)))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for q in me.polygons: q.use_smooth = True
    return o
def look(o, at):
    d = np.array(at) - np.array(o.location); o.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2)
SKIN = [(.62, .38, .26), (.52, .30, .19), (.36, .19, .11), (.68, .45, .33), (.20, .10, .06), (.44, .25, .15), (.28, .15, .085)]; HAIR = [(.012, .009, .007), (.02, .012, .008), (.05, .028, .015), (.10, .055, .028), (.22, .20, .18), (.015, .012, .01)]; LEGS = [(.03, .045, .09), (.05, .07, .13), (.02, .02, .024), (.22, .17, .11), (.10, .10, .11), (.08, .11, .18)]
# arms: direction of the upper arm and of the forearm, for the left side (x to the person's left, y up, z forward)
ARMS = {'down': ((.18, -1, .02), (.10, -1, .22)), 'up': ((.55, .8, .15), (-.05, 1, .12)), 'wave': ((.75, .45, .2), (.1, 1, .1)), 'clap': ((.22, -.75, .5), (-.62, .45, .75)), 'phone': ((.2, -.62, .75), (-.35, .75, .55)), 'fold': ((.25, -1, .3), (-1, .12, .42)), 'hip': ((.62, -.8, -.12), (-.62, -.5, .32)), 'fist': ((.5, .55, .45), (0, 1, -.05)), 'lap': ((.15, -1, .25), (-.12, -.38, 1)), 'rail': ((.18, -.85, .5), (-.05, -.25, 1)), 'brow': ((.7, .05, .5), (-.85, .6, .1))}
STAND = ['down down', 'clap clap', 'up up', 'phone phone', 'fold fold', 'hip down', 'fist down', 'rail rail', 'down wave', 'clap clap', 'brow hip', 'fold fold', 'up fist', 'down phone', 'rail down', 'hip hip']; SIT = ['lap lap', 'clap clap', 'fold fold', 'lap phone', 'up up', 'lap lap', 'clap clap', 'phone phone', 'lap brow', 'fist lap', 'fold fold', 'lap lap', 'wave lap', 'clap clap', 'lap down', 'up fist']
for n in range(A0, A1):
    R = random.Random(n * 97 + 5); sit = n >= N; bpy.ops.wm.read_factory_settings(use_empty=True); fem = n % 5 in (1, 3); race = R.choice(['caucasian', 'asian', 'african', 'caucasian']); old = R.random() < .22; age = 'old' if old else 'young'; sex = 'female' if fem else 'male'; v = V.copy(); target(v, f'{race}-{sex}-{age}', 1)
    try: target(v, f'universal-{sex}-{age}-averagemuscle-{R.choice(["averageweight", "averageweight", "maxweight"])}', R.uniform(.4, .8))
    except FileNotFoundError: pass
    J = lambda b, e='head': v[SK['joints'][SK['bones'][b][e]]].mean(0)
    v -= [0, v[SK['joints']['foot.L____tail']].mean(0)[1], 0]; ar = (STAND + SIT)[n].split(); M = [np.eye(3)] * 10; P = [np.zeros(3)] * 10; jig = lambda d: [q + R.uniform(-.09, .09) for q in d]
    lean = euler(R.uniform(.0, .10) + (.12 if sit else 0), R.uniform(-.12, .12)); hip = J('spine05'); M[0] = lean; P[0] = hip - lean @ hip
    nk = J('neck02'); H = euler(R.uniform(-.10, .06), R.uniform(-.35, .35)) @ lean; M[1] = H; P[1] = (M[0] @ nk + P[0]) - H @ nk
    for s, sd in ((0, '.L'), (1, '.R')):
        U, L = ARMS[ar[s]]; f = -1 if s else 1; a, b, c = J('upperarm01' + sd), J('lowerarm01' + sd), J('wrist' + sd); U, L = jig(U), jig(L); U[0] *= f; L[0] *= f; m = rot(b - a, U); q = M[0] @ a + P[0]; M[2 + s] = m; P[2 + s] = q - m @ a; q = m @ b + P[2 + s]; m2 = rot(m @ (c - b), L) @ m; M[4 + s] = m2; P[4 + s] = q - m2 @ b
        a, b, c = J('upperleg01' + sd), J('lowerleg01' + sd), J('foot' + sd); u, l = ((.16 * f + R.uniform(-.05, .05), -.06, 1), (0, -1, .08)) if sit else ((.06 * f, -1, 0), (0, -1, 0)); m = rot(b - a, u); q = a; M[6 + s] = m; P[6 + s] = q - m @ a; q = m @ b + P[6 + s]; m2 = rot(m @ (c - b), l) @ m; M[8 + s] = m2; P[8 + s] = q - m2 @ b
    x = sum(W[:, k:k + 1] * (v @ M[k].T + P[k]) for k in range(10)); C = np.array([V[f].mean(0) for f in F]); arm = np.array([W[f][:, 2:6].sum(1).mean() for f in F]); fore = np.array([W[f][:, 4:6].sum(1).mean() for f in F]); wrist = np.linalg.norm(V[SK['joints']['wrist.L____head']].mean(0)); el = np.abs(C[:, 0]); eL = abs(V[SK['joints']['lowerarm01.L____head']].mean(0)[0]); wL = abs(V[SK['joints']['wrist.L____head']].mean(0)[0])
    waist = V[SK['joints']['upperleg01.L____head']].mean(0)[1] + .15; long = R.random() < .38; T = G == 'helper-tights'; neck = V[SK['joints']['neck01____head']].mean(0); top = T & (C[:, 1] > waist - .45) & (np.hypot(C[:, 0], C[:, 2] - neck[2]) + (C[:, 1] - neck[1]) * -1.2 > R.choice([.55, .75, .95]) )  & ((arm < .5) | (el < (wL - .1 if long else eL - .55))); legs = T & (C[:, 1] <= waist + .3) & (arm < .5); pick = lambda k: [F[i] for i in np.nonzero(k)[0]]
    hy, hz = V[SK['joints']['head____head']].mean(0)[1:]; tall = V[np.unique(np.concatenate([F[i] for i in np.nonzero(G == 'body')[0]]))][:, 1].max(); sk = SKIN[R.choice([4, 6, 2])] if race == 'african' else SKIN[R.choice([0, 1, 3, 5, 2])]; hc = HAIR[4] if old else R.choice(HAIR[:4]); body = G == 'body'
    mesh('body', x, pick(body & ~((arm < .5) & (C[:, 1] < neck[1] - 1.0))), mat('skin', sk, .55, .12)); mesh('eyes', x, pick((G == 'helper-l-eye') | (G == 'helper-r-eye')), mat('eye', (.06, .045, .04), .2)); sh = mat('shirt', (.78, .78, .78), .85, 0, True)
    mesh('legs', x, pick(legs), mat('legs', R.choice(LEGS), .9), 3, .012, .012, n); mesh('top', x, pick(top), sh, 4, .026 if not long else .036, .034, n * 3)
    head = body & (C[:, 1] > hy + .2); hairline = C[:, 2] - hz; up = (C[:, 1] - hy) / (tall - hy); scalp = head & (up > np.where(hairline > .75, .71, np.where(hairline > .2, .62, .28))) & ~((el > .62) & (up < .62) & (hairline > -.35)); hm = mat('hair', hc, .5)
    if fem: mesh('hair', x, pick((G == 'helper-hair') & (C[:, 1] > hy - (.2 if R.random() < .5 else 1.6)) & ((C[:, 2] < hz + .25) | (up > .86))), hm, 1, .002, .012, n)
    if not (old and not fem and R.random() < .5): mesh('scalp', x, pick(scalp), hm, 1, .010 if not fem else .006, .010, n + 9)
    if not fem and R.random() < .45: mesh('beard', x, pick(head & (up < .30) & (hairline > -.1) & (el < .75)), hm, 1, .003, .004, n)
    ec = x[np.unique(np.concatenate(pick((G == 'helper-l-eye') | (G == 'helper-r-eye'))))].mean(0); fw = M[1] @ np.array([0, 0, 1.]); uu = M[1] @ np.array([0, 1., 0]); rt = np.cross(uu, fw); W3 = lambda q: (q[0] * .1, -q[2] * .1, q[1] * .1); hr = R.random()
    def frame(o, at): o.matrix_world = __import__('mathutils').Matrix([[*(np.array(W3(k))[i] * 10 for k in (rt, fw, uu)), W3(at)[i]] for i in range(3)] + [[0, 0, 0, 1]])
    if hr < .34:  # cap: a crown and a peak
        cm = mat('cap', R.choice([(.7, .7, .68), (.02, .03, .07), (.35, .03, .02), (.02, .02, .02)]), .8); top_ = x[np.unique(np.concatenate(pick(head)))]; crown = ec + uu * .30 - fw * .78
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1); o = bpy.context.object; o.data.materials.append(cm); frame(o, crown); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < -.02], context='VERTS')
        for q in bm.verts: q.co = (q.co.x * .086, q.co.y * .108, q.co.z * .098)
        bm.to_mesh(o.data); bm.free(); [setattr(q, 'use_smooth', True) for q in o.data.polygons]
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=1); o = bpy.context.object; o.data.materials.append(cm); frame(o, crown + fw * 1.0)
        for q in o.data.vertices: q.co = (q.co.x * .074, q.co.y * .085, q.co.z * .006 - max(0, q.co.y) * .016 - abs(q.co.x) ** 2 * .012)
    if hr > .62:  # sunglasses
        gm = mat('glass', (.008, .008, .01), .12)
        for f in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1); o = bpy.context.object; o.data.materials.append(gm); frame(o, ec + rt * .33 * f + fw * .17)
            for q in o.data.vertices: q.co = (q.co.x * .029, q.co.y * .008, q.co.z * .020)
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.materials.append(gm); frame(o, ec + fw * .2 + uu * .08)
        for q in o.data.vertices: q.co = (q.co.x * .13, q.co.y * .006, q.co.z * .006)
    if 'phone' in ar:
        s = ar.index('phone'); w = M[4 + s] @ J('wrist' + ('.L', '.R')[s]) + P[4 + s] + np.array([-.35 * (1 - 2 * s), 1.1, .5]); bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.data.materials.append(mat('phone', (.02, .02, .022), .3)); o.location = W3(w); o.scale = (.15, .01, .075) if R.random() < .5 else (.075, .01, .15)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = CW, CH; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'
    hgt = (x[:, 1].max()) * .1; k = 1.0 if sit else min(1, 1.76 / 1.7); z0 = J('upperleg01.L')[1] * .1 - .10 if sit else J('upperleg01.L')[1] * .1 - .02; cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 1.35; cd.sensor_fit = 'VERTICAL'; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); ya = R.uniform(-.5, .5); mid = (0, -.05, z0 + .675); co.location = (math.sin(ya) * 5, -math.cos(ya) * 5, mid[2] + .5); look(co, mid); sc.camera = co
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.9, .95, 1, 1); bg.inputs[1].default_value = .75; sl = bpy.data.lights.new('s', 'SUN'); sl.energy = 1.7; sl.angle = .5; so = bpy.data.objects.new('s', sl); so.rotation_euler = (.55, .35, 0); sc.collection.objects.link(so)
    sc.render.filepath = f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
    # the same picture again as a mask of the shirt, which takes its colour in the game
    for m in bpy.data.materials: t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1) if m.get('shirt') else (0, 0, 0, 1); t.links.new(e.outputs[0], next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0])
    sc.cycles.samples = 16; sc.render.filepath = f'{OUT}/{n}_m.png'; bpy.ops.render.render(write_still=True)
