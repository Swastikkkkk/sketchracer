// Frame cost: GPU timer, rolling stats, the controller that keeps the frame rate, and the ?fps overlay.
export class GpuClock { // EXT_disjoint_timer_query: results arrive a few frames late and never stall
  constructor(gl) { this.gl = gl; this.x = gl.getExtension('EXT_disjoint_timer_query_webgl2'); this.free = []; this.wait = []; this.ms = 0; this.on = false; }
  poll() { const x = this.x, gl = this.gl; while (this.wait.length && gl.getQueryParameter(this.wait[0], gl.QUERY_RESULT_AVAILABLE)) { const q = this.wait.shift(), bad = gl.getParameter(x.GPU_DISJOINT_EXT), ns = gl.getQueryParameter(q, gl.QUERY_RESULT); this.free.push(q); if (!bad && ns > 0 && ns < 5e8) this.ms = ns / 1e6; } }
  begin() { const x = this.x, gl = this.gl; if (!x || this.on) return; this.poll(); if (this.wait.length > 5) return; /* slow results used to pile up here and stop the clock for good */ const q = this.free.pop() || gl.createQuery(); gl.beginQuery(x.TIME_ELAPSED_EXT, q); this.q = q; this.on = true; }
  end() { if (!this.on) return; const x = this.x, gl = this.gl; gl.endQuery(x.TIME_ELAPSED_EXT); this.wait.push(this.q); this.on = false; }
  lost() { this.free = []; this.wait = []; this.on = false; this.x = this.gl.getExtension('EXT_disjoint_timer_query_webgl2'); }
}
// Never more than two pictures waiting in the graphics chip. The browser draws its own windows and tabs through the same queue: when a game fills it, all of Chrome or Edge stands still
export class Queue {
  constructor(gl) { this.gl = gl; this.q = []; this.at = 0; }
  full(now) { const gl = this.gl, q = this.q; if (gl.isContextLost()) { q.length = 0; return false; } while (q.length) { const s = gl.getSyncParameter(q[0], gl.SYNC_STATUS); if (s !== gl.SIGNALED) break; gl.deleteSync(q.shift()); this.at = now; } if (q.length < 2) return false; if (now - this.at > 1500) { for (const s of q) gl.deleteSync(s); q.length = 0; this.at = now; return false; } return true; }
  add(now) { const gl = this.gl, s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); if (!s) return; if (!this.q.length) this.at = now; this.q.push(s); gl.flush(); }
}
const N = 240; const pct = (A, n, p, T) => { T.set(A.subarray(0, n)); const s = T.subarray(0, n).sort(); return s[Math.min(n - 1, Math.floor(n * p))]; };
export class Stats {
  constructor() { this.dt = new Float32Array(N); this.cpu = new Float32Array(N); this.gpu = new Float32Array(N); this.tmp = new Float32Array(N); this.reset(); this.T = 1 / 60; }
  reset() { this.i = 0; this.n = 0; }
  push(dt, cpu, gpu) { const i = this.i; this.dt[i] = dt; this.cpu[i] = cpu; this.gpu[i] = gpu; this.i = (i + 1) % N; if (this.n < N) this.n++; }
  q(k, p) { return this.n ? pct(this[k], this.n, p, this.tmp) : 0; }
}
// Removes timer jitter: a frame that took about k refreshes is given exactly k refreshes, and the rounding error is paid back slowly.
export class Pacer {
  constructor() { this.T = 1 / 60; this.debt = 0; this.h = new Float32Array(31); this.t = new Float32Array(31); this.n = 0; }
  reset() { this.debt = 0; }
  step(raw) { this.h[this.n++ % 31] = raw; if (this.n > 30 && this.n % 16 === 0) { this.t.set(this.h); this.t.sort(); const q = this.t[8]; let m = 0, c = 0; for (const v of this.h) if (Math.abs(v - q) < q * .3) { m += v; c++; } m /= c; if (m > 1 / 400 && m < 1 / 24) this.T += (m - this.T) * (Math.abs(m - this.T) > this.T * .08 ? 1 : .1); } if (this.n < 32) return raw; const T = this.T, k = Math.max(1, Math.round(raw / T)), s = k * T; if (Math.abs(raw - s) > T * .35 && k < 2) { this.debt = 0; return raw; } this.debt += raw - s; const pay = Math.max(-T * .03, Math.min(T * .03, this.debt * .12)); this.debt -= pay; if (Math.abs(this.debt) > T * 3) this.debt = 0; return s + pay; }
}
// Frame budget: whole refreshes, as close to 60 as the screen allows (60, 75, 120 as 60, 144 as 72)
// A steady 30 or 20 is a slow machine on a 60 Hz screen, not a slow screen.
export const refresh = (T) => (T > 1 / 45 ? T / Math.ceil(T * 60 - .1) : T);
export const budget = (T) => T * Math.max(1, Math.floor(1 / 60 / T + .06));
// Resolution follows the measured cost in small steps. Relief levels switch off costly extras, one at a time, once the floor is not enough.
export class Governor {
  constructor(w) { this.w = w; this.reset(); }
  reset() { this.f = 0; this.miss = 0; this.t = 0; this.bad = 0; this.good = 0; this.cap = 1; this.capT = 0; this.cs = 0; this.gs = 0; this.gn = 0; }
  // dt, cpu, gpu in seconds, T: refresh interval. Returns true when the picture settings changed
  push(dt, cpu, gpu, T) {
    const B0 = budget(refresh(T)), B = B0 * (this.w.half ? 2 : 1); this.f++; this.t += dt; this.cs += cpu; if (gpu > 0) { this.gs += gpu; this.gn++; } if (dt > B * 1.3) this.miss++; if (this.t < .5 || this.f < 12) return false;
    const W = this.w, c = this.cs / this.f, g = this.gn ? this.gs / this.gn : 0, ours = !g || g > B * .62 || c > B * .55, miss = ours ? this.miss / this.f : 0, /* late frames while both chips are half idle come from something else on the machine: a plainer picture would not help */ k0 = W.dyn, Bg = B * (W.soft ? .76 : .84), over = g > Bg * 1.05, floor = W.city && !W.soft && W.relief < 3 ? Math.max(W.q.floor, .8) : W.q.floor; /* soft: graphics shared with the rest of the laptop. A game that fills them freezes everything else, sound included, so a quarter stays free */ this.load = { miss, cpu: c, gpu: g, budget: B }; const span = this.t; this.f = this.miss = this.t = this.cs = this.gs = this.gn = 0; if (this.capT > 0) this.capT -= span; else this.cap = Math.min(1, this.cap + .02 * span);
    this.run = miss > .1 ? (this.run || 0) + 1 : 0; const cpuBound = c > B * .8 && (!g || g < B * .75); let k = k0;
    if (over || (miss > .1 && !cpuBound)) { if (!g && this.run < 2 && miss < .3) return false; const want = g ? Math.sqrt(Bg * .88 / Math.max(g, Bg * .4)) : .93; k = k0 * Math.max(.86, Math.min(.97, want)); this.good = 0; if (k0 > floor) { this.cap = Math.max(floor, k * 1.01); this.capT = 12; } }
    else if (miss < .03 && (!g || g < Bg * (W.soft ? .86 : .78))) { if ((this.good += span) > 1.5) k = k0 * (g && g < Bg * .55 ? 1.035 : 1.015); } else this.good = 0;
    // in the city sharp walls matter more than soft extras: those go first
    if (W.city && W.relief < 3 && k < .9 && k < k0) { W.setRelief(W.relief + 1); this.cap = 1; W.setDyn(Math.max(.9, k0)); return true; }
    k = Math.max(floor, Math.min(1, this.cap, k)); if (Math.abs(k - k0) > .004 || (k === 1 && k0 < 1)) W.setDyn(k);
    if ((miss > .18 || (over && g > Bg * 1.12)) && (k <= floor + .001 || cpuBound)) { if ((this.bad += span) > 2 && W.relief < 3) { W.setRelief(W.relief + 1); this.bad = 0; return true; } } else this.bad = Math.max(0, this.bad - span * .5);
    // nothing left to switch off and still too much: every second picture only, evenly, so that the machine keeps room for the rest
    if (W.relief > 2 && k <= floor + .001 && (g ? g > B * .95 : miss > .3)) { if ((this.sat = (this.sat || 0) + span) > 3) W.half = true; } else { this.sat = 0; if (W.half && g && g < B0 * .6) W.half = false; } return false;
  }
}
// ?fps
export class Overlay {
  constructor() { const e = this.e = document.createElement('div'); e.style.cssText = 'position:fixed;left:50%;bottom:6px;transform:translateX(-50%);z-index:99;font:12px/1.35 ui-monospace,Consolas,monospace;color:#fff;background:rgba(0,0,0,.6);padding:4px 9px;border-radius:6px;white-space:pre;pointer-events:none;text-align:center;contain:content'; document.body.appendChild(e); }
  show(p) { this.e.textContent = `${p.fps.toFixed(0)} fps   median ${p.ms.toFixed(1)}   p95 ${p.p95.toFixed(1)}   max ${p.max.toFixed(1)} ms   screen ${p.hz} Hz\ncpu ${p.cpu.toFixed(1)}   p95 ${p.cpu95.toFixed(1)} ms   gpu ${p.gpu ? p.gpu.toFixed(1) + ' ms' : 'n/a'}   ${p.draws} draws   ${(p.tris / 1e3).toFixed(0)}k tris   ${p.w}x${p.h} (${(p.scale * 100).toFixed(0)}%)   ${p.quality}${p.relief ? ' -' + p.relief : ''}`; }
}
