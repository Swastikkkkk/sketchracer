// Iron gates that swing open by themselves as a car comes near, and close behind it. Nothing to hit: they only give way
import * as THREE from 'three'; import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'; import { skr } from '../game/gfx.js';
const M = new THREE.Matrix4(), box = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
// one leaf, hinged at x = 0 and reaching to x = w: frame, spears, a scrolled band and the lock plate
function leaf(w, up) {
  const g = [box(.08, up ? 2.35 : 2.95, .08, .04, up ? 1.23 : 1.53, 0), box(up ? .11 : .08, up ? 3.2 : 2.75, .08, w - .04, up ? 1.65 : 1.43, 0)], top = (x) => up ? 2.35 + .75 * Math.sin(Math.PI * .5 * x / w) : 2.55 + .55 * Math.sin(Math.PI * .5 * (1 - x / w)); // it falls towards the middle; the ceremonial gate rises to it
  for (const y of [.18, .95, 1.15, 2.3]) g.push(box(w, .055, .05, w / 2, y, 0)); const n = Math.round(w / .15); for (let i = 1; i < n; i++) { const x = i * w / n, h = top(x); g.push(box(.026, h - .12, .026, x, .12 + (h - .12) / 2, 0)); g.push(new THREE.ConeGeometry(.035, .15, 4).translate(x, h + .07, 0)); }
  for (let i = 0; i < Math.round(w / .42); i++) g.push(new THREE.TorusGeometry(.085, .013, 4, 10).translate((i + .5) * w / Math.round(w / .42), 1.05, 0)); g.push(box(.22, .5, .07, w - .16, 1.55, 0)); return mergeGeometries(g.map((q) => q.index ? q.toNonIndexed() : q));
}
export class Gates {
  constructor(scene, L) {
    const iron = skr(new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: .45, metalness: .55 }), { key: 'gateiron', vert: ['', '#include <begin_vertex>'], frag: ['', ''] }); this.t = 0;
    this.L = L.map(([x, z, y, ry, w, kind]) => { const r = ry * Math.PI / 180, g = leaf(w / 2 - .03, kind === 2), c = Math.cos(r), s = Math.sin(r), o = { x, z, k: 0, v: 0, m: [] }; for (const e of [-1, 1]) { const m = new THREE.Mesh(g, iron); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; m.still = true; m.hx = x + e * w / 2 * c; m.hz = z - e * w / 2 * s; m.hy = y; m.r0 = e < 0 ? r : r + Math.PI; m.e = e; scene.add(m); o.m.push(m); } this.pose(o); return o; });
  }
  pose(o) { const a = (1 - Math.cos(o.k * Math.PI)) / 2 * 1.62; for (const m of o.m) { M.makeRotationY(m.r0 + (m.e < 0 ? a : -a)).setPosition(m.hx, m.hy, m.hz); m.matrix.copy(M); m.matrixWorld.copy(M); } }
  update(p, dt) { const v = this.q ? Math.min(90, Math.hypot(p.x - this.q[0], p.z - this.q[1]) / Math.max(dt, .004)) : 0; (this.q ||= [0, 0])[0] = p.x; this.q[1] = p.z; for (const o of this.L) { const d = Math.hypot(p.x - o.x, p.z - o.z), k = Math.min(1, Math.max(0, o.k + (d < 24 + v * 1.7 ? dt / 1.15 : -dt / 2.2))); if (k !== o.k) { o.k = k; this.pose(o); } } }
}
