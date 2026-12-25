// The national flag on its tall mast: three by two, saffron, white and green with the wheel of 24 spokes, hanging in soft folds and stirring in the wind. One small sheet, moved here, only while it is near enough to see
import * as THREE from 'three'; import { canvasTex, skr } from '../game/gfx.js';
const W = 7.5, H = 5, NX = 22, NY = 8, FAR = 700;
const cloth = () => canvasTex(768, 512, (g, w, h) => { const c = ['#e8701a', '#f2f0ea', '#0d6b2c']; c.forEach((q, i) => { g.fillStyle = q; g.fillRect(0, i * h / 3, w, h / 3 + 1); }); g.translate(w / 2, h / 2); const r = h / 3 * .46; g.strokeStyle = g.fillStyle = '#0b1d6b'; g.lineWidth = r * .11; g.beginPath(); g.arc(0, 0, r * .945, 0, 7); g.stroke(); g.beginPath(); g.arc(0, 0, r * .17, 0, 7); g.fill();
  for (let i = 0; i < 24; i++) { g.save(); g.rotate(i * Math.PI / 12); g.beginPath(); g.moveTo(0, -r * .02); g.lineTo(r * .5, -r * .042); g.lineTo(r * .92, 0); g.lineTo(r * .5, r * .042); g.fill(); g.rotate(Math.PI / 24); g.beginPath(); g.arc(r * .88, 0, r * .035, 0, 7); g.fill(); g.restore(); } });
export class Flags {
  constructor(scene, L) {
    this.map = cloth(); this.mat = skr(new THREE.MeshStandardMaterial({ map: this.map, side: THREE.DoubleSide, roughness: .85 }), { key: 'flagcloth', vert: ['', '#include <begin_vertex>'], frag: ['', ''] }); this.t = 0;
    this.L = L.map(([x, z, y, h, ry]) => { const g = new THREE.PlaneGeometry(W, H, NX, NY); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(W / 2, -H, 0), 9); const m = new THREE.Mesh(g, this.mat); m.position.set(x, y + h - .45, z); m.rotation.y = (ry + 14) * Math.PI / 180; m.updateMatrix(); m.updateMatrixWorld(true); m.matrixAutoUpdate = false; m.still = true; m.castShadow = true; m.name = 'flag'; this.wave(g, 0); scene.add(m); return m; });
  }
  wave(g, t) { // the hoist stays on the mast; the cloth swings out, sinks under its own weight and gathers into folds that run away from the mast
    const p = g.attributes.position, gust = .5 + .3 * Math.sin(t * .31) + .2 * Math.sin(t * .83 + 1), c = .60 + .16 * gust, s = .60 - .22 * gust; let i = 0;
    for (let a = 0; a <= NY; a++) for (let b = 0; b <= NX; b++, i++) { const u = b / NX * W, v = a / NY * H, k = Math.min(1, u / 2.2), q = u * 2.05 - v * .32 - t * 2.3, f = (.34 * Math.sin(q) + .13 * Math.sin(u * 3.7 + v * .7 - t * 3.6)) * k; p.setXYZ(i, .11 + u * c + .10 * k * Math.cos(q * 2) * c, - v - u * s * (.72 + .28 * u / W) - .05 * f, f + .35 * Math.sin(t * .42) * u / W); }
    p.needsUpdate = true; g.computeVertexNormals();
  }
  update(p) { const n = performance.now(); if (n - this.t < 33) return; this.t = n; for (const m of this.L) { const d = Math.hypot(p.x - m.position.x, p.z - m.position.z); m.visible = d < FAR * 2; if (d < FAR) this.wave(m.geometry, n / 1000); } }
  dispose() { for (const m of this.L) { m.removeFromParent(); m.geometry.dispose(); } this.mat.dispose(); this.map.dispose(); }
}
