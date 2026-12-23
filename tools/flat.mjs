// An endless plane with the same interface as Track, for repeatable physics measurements.
// grade: rise per metre along +z; bank: rise per metre to the left; wall: barrier distance either side.
const F = (v) => new Float32Array(2).fill(v);
export const flat = ({ grade = 0, bank = 0, wall = 1e6, type = 0 } = {}) => ({ n: 2, step: 1e6, length: 2e6, x: F(0), z: F(0), tx: F(0), tz: F(1), k: F(0), y: F(0), grade: F(grade), bank: F(bank), hw: F(1e6), bL: F(wall), bR: F(wall), line: F(0), lk: F(0), H: null,
  locate(x, z, hint, o) { o.i = o.q = 0; o.u = 0; o.hint = 0; o.d = x; o.s = z; o.tx = 0; o.tz = 1; return o; }, at(a, o) { return a[o.i]; }, corridorY(o) { return o.s * grade + o.d * bank; },
  surface(x, z, h, o) { this.locate(x, z, h, o); o.e = -5; o.hw = 1e6; o.lim = wall; o.type = type; o.h = z * grade + x * bank; return o; },
  pos(s, d, o = {}) { o.i = o.q = 0; o.u = 0; o.d = d; o.s = s; o.tx = 0; o.tz = 1; o.x = d; o.z = s; o.y = s * grade + d * bank; return o; } });
