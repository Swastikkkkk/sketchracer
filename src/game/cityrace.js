// One race on the streets of a real map, alone against the clock and your own ghost, or in a room. The course itself is in ncr/race.js
import { Course, Run, launch, putBack } from '../ncr/race.js'; import { RaceView } from '../ncr/raceview.js'; import { Tape, level } from './replay.js'; import { DT } from './vehicle.js';
const WAIT = 45000; // nobody waits longer than this for a friend whose map is still loading
export class CityRace {
  constructor(g, def, C) { this.g = g; this.def = def; this.C = C; this.solo = g.mode === 'trial'; this.view = new RaceView(g.world.scene, g.world.track, C, g.ribbon.gain); const N = g.nav; N.end(); N.dest = { name: def.name }; N.route = { pts: C.pts, cum: C.cum, len: C.end, secs: 0, steps: [] }; N.i = 1; N.ver++; g.ribbon.mid = true; this.me = null; this.trees = { low: 0, medium: 1, high: 2, ultra: 3 }[g.world.qn] ?? 1; }
  grid(e, i) { const p = this.C.slot(i), c = e.car; e.run = new Run(this.C); e.slot = i; c.drop(p.x, p.z, p.tx, p.tz, 0); for (let k = 0; k < 90; k++) { c.save(); c.step(); } c.save(); e.view.yaw0 = Math.atan2(p.tx, p.tz); if (e === this.g.mine) this.me = e; }
  // the lights are out
  go() { const g = this.g; for (const e of g.cars) { e.lap = 1; e.t0 = 0; } if (!this.solo) return; const c = g.me, a = c.auto; launch(c, this.C, 0); c.auto = a; g.tape = new Tape(); g.tape.mark(a ? 3 : 4); this.onGo?.(); }
  step() { const g = this.g; for (const e of g.cars) { if (e.peer) { e.prog = e.peer.prog ?? e.prog; e.lap = e.peer.lap || 1; continue; } if (!e.run) continue; const q = e.run.step(e.car, g.raceT, DT); if (!e.fin) e.prog = e.run.prog; if (q) this.took(e, q); } }
  took(e, q) {
    const g = this.g, me = e === g.mine; if (q.line) { const t = q.t - e.t0; e.laps.push(t); e.last = t; if (!e.best || t < e.best) e.best = t; if (!q.last) { e.lap++; e.t0 = q.t; } } if (!me) return;
    if (!q.last) { const d = g.delta(); g.audio.beep?.(q.line ? 880 : 660, .12, .12); if (q.line) g.flash(e.lap === this.C.laps ? 'Final lap' : `Lap ${e.lap}`, 'gold', 2200); else { const t = d == null ? '' : `${d < 0 ? '−' : '+'}${Math.abs(d).toFixed(2)}`; if (q.name || t) g.flash([q.name, t].filter(Boolean).join('   '), t && d < 0 ? 'go' : 'info', q.name ? 1900 : 1300); } return; }
    e.fin = q.t; e.prog = this.C.end - this.C.start; g.audio.beep?.(990, .4, .16); if (this.solo) this.kept(e, q.t); g.finish();
  }
  // a finished run: the best one is kept here with its ghost, and any of them can go on the board
  kept(e, t) { const g = this.g, k = 'run_' + this.def.id, was = g.LS.get(k, null); this.old = was?.t ?? null; this.result = { race: this.def.id, t, car: e.def.id, trees: this.trees, tape: g.tape.bytes() }; if (!was || t < was.t) g.LS.set(k, { t, c: e.def.id, d: g.rec }); }
  reset() { const g = this.g, e = g.mine; if (g.count || g.finished || !e?.run) return; e.view.mend(); g.tape?.mark(0); putBack(e.car, e.run); g.rig.snap(); }
  rules(dt) { const g = this.g, c = g.me, r = g.mine.run; if (c.flip > 1.6) this.reset(); g.wrong = r.along < -.4 && c.speed > 4 ? g.wrong + dt : 0; g.miss = r.missed; }
  // past the finish the car rolls out along the street
  coast(c) { const r = this.g.mine.run, C = this.C; return { think() { const I = c.input, A = C.at(r.s + 6 + c.speed * .45), x = A.x - c.p[0], z = A.z - c.p[2], R = c.R, lx = x * R[0] + z * R[6], lz = x * R[2] + z * R[8]; I.steer = Math.max(-1, Math.min(1, Math.atan2(2 * c.wb * lx, lx * lx + lz * lz) / c.maxSteer(c.speed))); I.throttle = 0; I.brake = c.speed > .5 ? .55 : 0; I.hand = c.speed < 1 ? 1 : 0; } }; }
  draw(dt) { const g = this.g, r = (this.me || g.mine).run, N = g.nav, L = g.world.sky.L; N.s = r.s; N.i = r.i; N.d = r.d; N.left = this.C.end - r.s; g.ribbon.update(N, g.world.track, dt, g.settings.ribbon !== false && !g.finished, L.night, L.wet); g.ribbon.pin.visible = g.ribbon.disc.visible = false; this.view.next(r.k); }
  // the landmark ahead and how far it is
  get ahead() { const r = this.me?.run, q = r?.next; return q ? { name: q.name || '', k: r.k + 1, d: Math.max(0, q.s - r.s) } : null; }
  get turn() { const s = this.me?.run.s ?? 0; for (const t of this.C.turns) if (t.e > s) return t.s - s < 130 ? { t, d: Math.max(0, t.s - s) } : null; return null; }
  // ---- rooms: maps take a different time to load on every machine, so the lights wait until everyone stands on the grid
  ready() { const g = this.g; this.at = Date.now(); g.room.send({ k: 'rdy', id: g.room.id, rid: g.raceId }); }
  // milliseconds since the moment the count began, or null while someone is still loading. The same sum on every machine
  since(wall) { const g = this.g, now = performance.now(); if (!this.T) { let last = this.mine ??= now; const slow = []; for (const e of g.cars) if (e.peer) { const y = e.peer.rdy; if (y?.rid === g.raceId) last = Math.max(last, y.t); else slow.push(e.name); } if (slow.length && now - wall < WAIT) { const k = slow.join(' and '); if (k !== this.slow) { this.slow = k; g.flash(`Waiting for ${k}`, 'info', WAIT + 5000); } return null; } if (this.slow) g.msg = null; this.T = Math.min(last, wall + WAIT); } return now - this.T; }
  dispose() { this.view.dispose(); const g = this.g; g.ribbon.mid = false; g.miss = false; g.nav.end(); }
}
