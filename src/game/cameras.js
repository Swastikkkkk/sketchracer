import * as THREE from 'three';
import { clamp, lerp } from './noise.js'; import { TS } from '../ncr/decode.js';
const V = () => new THREE.Vector3(), wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), CELL = 32, NC = TS / CELL, FENCE = .16;
export const VIEWS = ['Chase', 'Close', 'Bonnet', 'Dash', 'Bumper', 'Side'];
// critically damped spring towards x1, exact for any frame time. s: [value, speed]
const spring = (s, x1, w, dt) => { const x = s[0] - x1, e = Math.exp(-w * dt), j = (s[1] + w * x) * dt; s[1] = (s[1] - w * j) * e; return (s[0] = x1 + (x + j) * e); };
const cross = (x0, z0, dx, dz, ax, az, bx, bz) => { const ex = bx - ax, ez = bz - az, k = dx * ez - dz * ex; if (Math.abs(k) < 1e-9) return 1; const t = ((ax - x0) * ez - (az - z0) * ex) / k, u = ((ax - x0) * dz - (az - z0) * dx) / k; return t > 0 && t < 1 && u > -.02 && u < 1.02 ? t : 1; };
// how far the way from the car to the camera is free, 0..1: building and boundary walls in the city, barriers on a circuit
function reach(T, car, x0, z0, x1, z1, o) {
  if (!T.city) { T.surface(x1, z1, car.hint, o); const L = Math.max(1, o.lim - .45), a = Math.abs(o.d), b = Math.min(Math.abs(car.d || 0), L - .05); return a > L && a > b ? clamp((L - b) / (a - b), 0, 1) : 1; }
  if (car.p[1] - car.restY - T.dem(car.p[0], car.p[2]) > 2.2) return 1; let f = 1; const dx = x1 - x0, dz = z1 - z0; let last = null, lc = -1;
  for (let q = 0; q < 2; q++) { const x = q ? x1 : x0, z = q ? z1 : z0, t = T.tile(x, z); if (!t) continue; const c = clamp(Math.floor((z - t.cz + TS / 2) / CELL), 0, NC - 1) * NC + clamp(Math.floor((x - t.cx + TS / 2) / CELL), 0, NC - 1); if (t === last && c === lc) break; last = t; lc = c;
    const B = t.wb, W = t.w; if (B) for (let k = B.n[c]; k < B.n[c + 1]; k++) { const m = B.i[k] * 4; f = Math.min(f, cross(x0, z0, dx, dz, W[m], W[m + 1], W[m + 2], W[m + 3])); } const F = t.fb, S = t.fence; if (F) for (let k = F.n[c]; k < F.n[c + 1]; k++) { const m = F.i[k] * 4; f = Math.min(f, cross(x0, z0, dx, dz, S[m] + t.cx, S[m + 1] + t.cz, S[m + 2] + t.cx, S[m + 3] + t.cz)); } }
  if (f < 1) f = Math.max(0, f - (.38 + FENCE) / Math.max(.4, Math.hypot(dx, dz))); return f;
}
export class CameraRig {
  constructor(cam, world) { this.c = cam; this.w = world; this.mode = 0; this.p = V(); this.look = V(); this.yaw = 0; this.init = false; this.shake = 0; this.fov = 58; this.tv = null; this.tvT = 0; this.a = V(); this.sYaw = [0, 0]; this.sY = [0, 0]; this.sArm = [0, 0]; this.sLead = [0, 0]; this.sX = [0, 0]; this.sZ = [0, 0]; this.sB = [0, 0]; this.pit = 0; this.free = 1; this.side = 1; this.nos = 0; this.o = {}; }
  fit() { const w = this.w; if (w.W) this.c.aspect = w.W / w.H; } // the world sizes its canvas before the camera exists
  snap() { this.init = false; this.cut = true; }
  follow(view, car, dt, back) { // view.g holds the interpolated pose
    const D = view.car.dim, K = view.car.cam, m = this.mode, on = m > 1; if (!!back !== !!this.bk) { this.bk = !!back; if (on) this.snap(); else this.cut = true; } this.fit(); view.dash = m === 3 && !back; const first = !this.init, set = (s, v) => { s[0] = v; s[1] = 0; };
    const G = view.g, P = G.position, q = G.quaternion, c = this.c, sp = car.speed, f = this.a.set(0, 0, 1).applyQuaternion(q), fx = f.x, fy = f.y, fz = f.z, yaw = Math.atan2(fx, fz), k = clamp(sp / 80, 0, 1), k2 = k * k, wy = clamp(car.w[1], -2, 2) * clamp(sp / 6, 0, 1), gx = clamp(car.lonG || 0, -1.5, 1.2), gy = clamp(car.latG || 0, -1.8, 1.8);
    const N0 = clamp(car.nos || 0, 0, 1); this.nos = first ? N0 : lerp(this.nos, N0, 1 - Math.exp(-dt * (N0 > this.nos ? 5 : 2.2))); const N = this.nos; let fov;
    // road texture and impacts: three slow sines that never line up, a millimetre or two at the eye
    this.shake = Math.max(car.hit || 0, this.shake * Math.exp(-dt * 6)); const t = performance.now() / 1000, bz = Math.min(1, car.bump || 0) * .0065 + k2 * .0016 + N * .0012 + this.shake * .028, nx = (Math.sin(t * 43) + Math.sin(t * 61.7 + 1.1) + Math.sin(t * 26.3 + 2)) * bz * .33, ny = (Math.sin(t * 49.1 + 1) + Math.sin(t * 71.3) + Math.sin(t * 31.9 + 4)) * bz * .33;
    if (first) { set(this.sLead, 0); set(this.sX, 0); set(this.sZ, 0); set(this.sB, 0); this.pit = fy; this.free = 1; }
    if (m < 2) { // spring arm behind the car
      const near = m === 1, dist = D.halfLen + (near ? 2.15 : 3.4) + gx * .34 + k * .35 + N * .5, vy = sp > 2 ? Math.atan2(car.v[0], car.v[2]) : yaw; let dy = wrap(vy - yaw); const ad = Math.abs(dy), u = clamp((ad - .7) / .8, 0, 1); dy *= (1 - u * u * (3 - 2 * u)) * clamp((sp - 2) / 4, 0, 1); // follows the way the car travels, unless it spins or backs up
      const tgt = yaw + dy * .45, S = this.sYaw; if (first) set(S, tgt); else S[0] = tgt - wrap(tgt - S[0]); spring(S, tgt + wy * .055, 9.5 + k * 3.5, dt); if (first) set(this.sArm, dist); const Y = S[0] + (back ? Math.PI : 0), sg = back ? -1 : 1, lead = spring(this.sLead, clamp(wy * .17, -.17, .17), 5, dt) * sg, arm = spring(this.sArm, dist, 8, dt), sy = Math.sin(Y), cy = Math.cos(Y);
      const fr = reach(this.w.track, car, P.x, P.z, P.x - sy * (arm + .3), P.z - cy * (arm + .3), this.o); this.free = Math.min(fr, first ? fr : lerp(this.free, fr, 1 - Math.exp(-dt * 2.6))); const L = Math.max(arm * this.free, .9), sq = 1 - L / arm, px = P.x - sy * L, pz = P.z - cy * L; // pulled in at once by a wall, let out slowly
      const h = D.height + (near ? .24 : .66) + sq * .55, want = P.y + h - fy * L * .75 * sg, A = this.sY; if (first || Math.abs(want - A[0]) > 3) set(A, want); else spring(A, want + clamp(car.v[1], -8, 8) * .085, 20, dt); const o = this.w.track.surface(px, pz, car.hint, this.o); this.p.set(px, Math.max(A[0], o.h + .45), pz); c.position.copy(this.p);
      const ly = Y + lead; this.look.set(P.x + Math.sin(ly) * 4.2, P.y + .92 + fy * 3 * sg - sq * .35, P.z + Math.cos(ly) * 4.2); c.up.set(0, 1, 0); c.lookAt(this.look); c.rotateZ(-gy * .012 * sg + nx); c.rotateX(ny); fov = (near ? 60 : 56) + k2 * 15 + N * 9; if (car.hit > .5) this.shake = Math.max(this.shake, car.hit);
    } else if (back) { c.position.copy(this.a.set(0, D.height + .10, (D.back ?? -D.halfLen) * .42).applyQuaternion(q).add(P)); c.quaternion.copy(q); c.rotateX(-.085 + ny); c.rotateZ(nx); fov = 60; } // over the tail
    else if (m === 5) { // beside the rear wheel, looking along the flank
      const at = (s) => this.a.set(s * (D.halfWid + .52), .60, -D.rear - .95).applyQuaternion(q).add(P), hit = (s) => { at(s); return reach(this.w.track, car, P.x, P.z, this.a.x, this.a.z, this.o) < 1; }; if (hit(this.side) && !hit(-this.side)) { this.side *= -1; this.cut = true; } at(this.side); const s = this.side, o = this.w.track.surface(this.a.x, this.a.z, car.hint, this.o); this.a.y = Math.max(this.a.y, o.h + .28); c.position.copy(this.a);
      const lead = spring(this.sLead, clamp(wy * .1, -.12, .12), 4, dt); this.look.set(s * (D.halfWid - .30) + lead * 7, .62, 7).applyQuaternion(q).add(P); c.up.set(0, 1, 0); c.lookAt(this.look); c.rotateZ(nx * 1.3); c.rotateX(ny * 1.3); fov = 54 + k2 * 12 + N * 9;
    } else { // fixed to the body. The head leans out of the bend, nods under braking and keeps the horizon a little steadier than the car does
      const cock = m === 3, h = cock ? 1 : .35, x = spring(this.sX, clamp(-gy * .024, -.04, .04) * h, 8, dt), z = spring(this.sZ, clamp(-gx * .026, -.034, .034) * h, 7, dt), lead = cock ? spring(this.sLead, clamp(wy * .15, -.12, .12), 4.5, dt) : 0, W = car.wh, sus = spring(this.sB, clamp((W[0].comp - W[0].comp0 + W[1].comp - W[1].comp0) * -.10, -.012, .012), 22, dt), roll = Math.asin(clamp(this.look.set(1, 0, 0).applyQuaternion(q).y, -1, 1)); this.pit = lerp(this.pit, fy, 1 - Math.exp(-dt * 5)); const lvl = clamp(this.pit - fy, -.06, .06);
      const ws = K.ws, a = this.a; if (cock) a.set(K.eye[0] + x, K.eye[1] + sus * .8 + ny * .5, K.eye[2] + z); else if (m === 4) { const z = (D.nose ?? D.halfLen) - .10, e = z + .35; a.set(0, .43 + sus, Math.max(.5, Math.min(z, e * reach(this.w.track, car, P.x, P.z, P.x + fx * e, P.z + fz * e, this.o)))); } // nose against a wall: stay on this side of it
      else a.set(0, lerp(ws[1], ws[4], .5) + .15 + sus, lerp(ws[2], ws[5], .5) + .10); c.position.copy(a.applyQuaternion(q).add(P)); c.quaternion.copy(q); c.rotateY(Math.PI + lead); c.rotateX((cock ? -.07 + gx * .010 : m === 4 ? -.015 : -.085) + lvl * (cock ? .5 : .25) + ny * .8); c.rotateZ(roll * (cock ? .35 : .15) + x * .35 + nx * .8); fov = cock ? 60 + k2 * 6 + N * 6 : 62 + k2 * 10 + N * 9; }
    this.init = true; this.fov = first ? fov : lerp(this.fov, fov, 1 - Math.exp(-dt * 4)); const asp = c.aspect; c.fov = asp < 1.2 ? Math.min(95, this.fov * 1.35) : this.fov; c.updateProjectionMatrix(); const cut = this.cut; this.cut = false; return cut;
  }
  // broadcast cameras for the menu and replays
  broadcast(view, car, dt) {
    view.dash = false; this.fit();
    const T = this.w.track, G = view.g.position, c = this.c; this.tvT -= dt; let cut = false; const far = this.tv?.kind === 0 && Math.hypot(this.tv.x - G.x, this.tv.z - G.z) > 125;
    if (!this.tv || this.tvT <= 0 || far) { cut = true; const n = (this.tvN = ((this.tvN ?? -1) + 1) % 7), kind = [0, 1, 0, 2, 0, 3, 1][n]; this.tvT = [9, 5.5, 9, 5, 9, 5.5, 5.5][n]; this.tv = { kind, t: 0, side: Math.random() < .5 ? 1 : -1 }; if (kind === 0) { const s = car.s + 45 + car.speed * 1.1; const o = T.pos(s, 0), sd = T.k[o.i] > 0 ? 1 : -1; const d = sd * (T.hw[o.i] + 3.2 + Math.random() * 1.5), q = T.pos(s, d); this.tv.x = q.x; this.tv.z = q.z; this.tv.y = q.y + [.7, 2.6, 1.3][n % 3]; } }
    const tv = this.tv; tv.t += dt; const q = view.g.quaternion; let fov = 40; c.up.set(0, 1, 0);
    if (tv.kind === 0) { c.position.set(tv.x, tv.y, tv.z); const d = c.position.distanceTo(G); fov = clamp(2 * Math.atan(4.2 / d) * 57.3, 9, 62); this.look.set(G.x, G.y + .55, G.z); }
    else if (tv.kind === 1) { this.a.set(tv.side * (2.7 + tv.t * .12), .85, 3.9 - tv.t * .95).applyQuaternion(q); c.position.copy(G).add(this.a); this.look.copy(G); this.look.y += .55; fov = 46; }
    else if (tv.kind === 2) { this.a.set(tv.side * 1.62, .52, -2.1).applyQuaternion(q); c.position.copy(G).add(this.a); this.look.set(tv.side * .9, .45, 7).applyQuaternion(q).add(G); fov = 58; }
    else { const Y = tv.t * .22 + 2.4; c.position.set(G.x + Math.sin(Y) * 9, G.y + 3.4, G.z + Math.cos(Y) * 9); this.look.copy(G); this.look.y += .5; fov = 40; }
    if (tv.kind !== 0 || true) { const o = T.surface(c.position.x, c.position.z, car.hint, this.o ||= {}); c.position.y = Math.max(c.position.y, o.h + .3); } if (c.aspect < 1.2) fov *= 1.3; c.fov = fov; c.updateProjectionMatrix(); c.lookAt(this.look); this.init = false; return cut;
  }
  // showroom orbit for the menu: long lens, low camera, lingers on the front and rear three-quarter views; wide screens keep the car right of the menu
  orbit(view, dt, t) {
    view.dash = false; this.fit(); const G = view.g.position, c = this.c, D = view.car.dim, wide = c.aspect > 1.2, u = .5 - .5 * Math.cos(t * .11), e = u * u * (3 - 2 * u), Y = view.yaw0 + lerp(.56, 2.52, e), fov = wide ? 30 : 38, hw = Math.tan(fov / 114.6) * c.aspect, cY = Math.abs(Math.cos(Y - view.yaw0)), sY = Math.abs(Math.sin(Y - view.yaw0));
    const span = D.halfLen * 2 * sY + D.halfWid * 2 * cY, d = clamp(span / (2 * hw * (wide ? .56 : .86)) + D.halfLen * cY * .35, 5.2, 12), h = .62 + .28 * Math.sin(t * .09 + 1); c.up.set(0, 1, 0); c.position.set(G.x + Math.sin(Y) * d, G.y + h, G.z + Math.cos(Y) * d); const o = this.w.track.surface(c.position.x, c.position.z, view.hint || 0, this.o ||= {}); c.position.y = Math.max(c.position.y, o.h + .35);
    this.look.set(G.x, G.y + D.height * .42, G.z); c.lookAt(this.look); c.fov = fov; c.updateProjectionMatrix(); if (wide) c.rotateY(Math.atan(.42 * hw)); this.init = false; const cut = this.cut; this.cut = false; return cut;
  }
}
