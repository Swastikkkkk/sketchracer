import * as THREE from 'three';
import { clamp, lerp } from './noise.js';
const V = () => new THREE.Vector3();
export const VIEWS = ['Chase', 'Close', 'Bonnet', 'Dash'];
export class CameraRig {
  constructor(cam, world) { this.c = cam; this.w = world; this.mode = 0; this.p = V(); this.look = V(); this.yaw = 0; this.init = false; this.shake = 0; this.fov = 58; this.lean = 0; this.tv = null; this.tvT = 0; this.a = V(); this.g = V(); }
  fit() { const w = this.w; if (w.W) this.c.aspect = w.W / w.H; } // the world sizes its canvas before the camera exists
  snap() { this.init = false; this.cut = true; }
  follow(view, car, dt, back) { // view.g holds the interpolated pose
    const D = view.car.dim, K = view.car.cam; view.dash = this.mode === 3; this.fit();
    const G = view.g, q = G.quaternion, c = this.c, sp = car.speed, f = this.a.set(0, 0, 1).applyQuaternion(q); const yaw = Math.atan2(f.x, f.z), k = clamp(sp / 80, 0, 1); let fov;
    const acc = (car.vf - (this.pv ?? car.vf)) / Math.max(dt, .004); this.pv = car.vf; this.g.x = lerp(this.g.x, clamp(acc / 12, -1.4, 1), 1 - Math.exp(-dt * 5)); const lat = car.w[1] * car.vf; this.g.y = lerp(this.g.y, clamp(lat / 14, -1.3, 1.3), 1 - Math.exp(-dt * 5));
    this.shake = Math.max(car.hit || 0, this.shake * Math.exp(-dt * 7)); const t = performance.now() / 1000, bz = (car.bump || 0) * .016 + k * k * .0045 + this.shake * .05, nx = (Math.sin(t * 57) + Math.sin(t * 91.7)) * bz * .5, ny = (Math.sin(t * 68.3 + 1) + Math.sin(t * 113)) * bz * .5;
    if (this.mode < 2) {
      const dist = D.halfLen + (this.mode ? 2.2 : 3.45) + this.g.x * .5 + k * .35, h = D.height + (this.mode ? .24 : .66); const vy = sp > 3 ? Math.atan2(car.v[0], car.v[2]) : yaw; let dy = vy - yaw; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI; if (Math.abs(dy) > 1.4) dy = 0; let tgt = yaw + dy * .42; if (!this.init) this.yaw = tgt; let e = tgt - this.yaw; while (e > Math.PI) e -= 2 * Math.PI; while (e < -Math.PI) e += 2 * Math.PI; this.yaw += e * (1 - Math.exp(-dt * (6.5 + k * 4))); const Y = this.yaw + (back ? Math.PI : 0);
      const ty = G.position.y + h, px = G.position.x - Math.sin(Y) * dist, pz = G.position.z - Math.cos(Y) * dist; const pitch = f.y * dist * .75 * (back ? -1 : 1); this.p.set(px, 0, pz); const wantY = ty - pitch; this.p.y = this.yy = this.init ? lerp(this.yy, wantY, 1 - Math.exp(-dt * 14)) : wantY; const o = this.w.track.surface(px, pz, car.hint, this.o ||= {}); this.p.y = Math.max(this.p.y, o.h + .45); c.position.copy(this.p); this.look.set(G.position.x + Math.sin(Y) * 4, G.position.y + .92 + f.y * 3 * (back ? -1 : 1), G.position.z + Math.cos(Y) * 4); c.up.set(0, 1, 0); c.lookAt(this.look); c.rotateZ(-this.g.y * .018 + nx); c.rotateX(ny); fov = (this.mode ? 60 : 56) + k * k * 15; if (car.hit > .5) this.shake = Math.max(this.shake, car.hit);
    } else { const cock = this.mode === 3; const e = cock ? K.eye : K.bonnet; this.a.set(e[0] + this.g.y * .025, e[1], e[2] - this.g.x * .025); c.position.copy(this.a.applyQuaternion(q).add(G.position)); c.quaternion.copy(q); c.rotateY(back ? 0 : Math.PI); c.rotateX((cock ? -.07 : -.05) + ny * .6); c.rotateZ(nx * .6); fov = (cock ? 60 : 62) + k * k * 9; }
    this.init = true; this.fov = lerp(this.fov, fov, 1 - Math.exp(-dt * 4)); const asp = c.aspect; c.fov = asp < 1.2 ? Math.min(95, this.fov * 1.35) : this.fov; c.updateProjectionMatrix(); const cut = this.cut; this.cut = false; return cut;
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
