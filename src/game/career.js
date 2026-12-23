// Career: twelve events in four tiers, plus the scoring for drift and knockout. Every car is lent, nothing is bought.
import { clamp } from './noise.js';
const ev = (id, tier, name, mode, track, light, car, goals, blurb, x = {}) => ({ id, tier, name, mode, track, light, car, goals, blurb, ...x });
export const TIERS = [['Rookie', 0], ['Club', 4], ['Pro', 9], ['Master', 15]];
export const EVENTS = [
  ev('e1', 0, 'First light', 'race', 'valdorna', 'day', 'falcata', [1, 2, 3], 'Two laps against five others in light, mid-engine cars.', { laps: 2, field: 6, diff: 'easy', cars: ['falcata', 'kaida'] }),
  ev('e2', 0, 'Coast road', 'time', 'costa', 'late', 'kaida', [100.5, 104, 110], 'Three laps to set a time around Porto Salina.', { laps: 3 }),
  ev('e3', 0, 'Rubber tax', 'drift', 'redrock', 'day', 'rampart', [3000, 1600, 700], 'Seventy-five seconds. Hang the tail out and link the corners.', { limit: 75 }),
  ev('e4', 1, 'Harbour sprint', 'race', 'costa', 'sunset', 'kaida', [1, 2, 3], 'A full grid of turbo coupes and lightweights.', { laps: 2, field: 8, diff: 'medium', cars: ['kaida', 'falcata'] }),
  ev('e5', 1, 'Last one out', 'knockout', 'valdorna', 'overcast', 'kaida', [1, 2, 3], 'Wet road. Every 35 seconds the last car is out.', { field: 6, diff: 'easy', every: 35, cars: ['kaida', 'corsaro'] }),
  ev('e6', 1, 'Seventy and sideways', 'drift', 'costa', 'sunset', 'brute', [2400, 1200, 500], 'A 1970 big block on skinny tyres. You know what to do.', { limit: 75 }),
  ev('e7', 2, 'Red Mesa record', 'time', 'redrock', 'late', 'corsaro', [113, 117, 124], 'The V12, an empty circuit and three laps.', { laps: 3 }),
  ev('e8', 2, 'Muscle memory', 'race', 'redrock', 'sunset', 'rampart', [1, 2, 3], 'Eight V8s, three laps, not much grip.', { laps: 3, field: 8, diff: 'medium', cars: ['rampart', 'brute'] }),
  ev('e9', 2, 'Night shift', 'knockout', 'costa', 'night', 'corsaro', [1, 2, 3], 'Seven rivals under the lights. Stay off the back.', { field: 8, diff: 'medium', every: 30, cars: ['corsaro', 'nocturne'] }),
  ev('e10', 3, 'Thousand horses', 'time', 'valdorna', 'sunset', 'nocturne', [114.5, 119, 127], 'The Nocturne on the fastest circuit here.', { laps: 3 }),
  ev('e11', 3, 'Ice hands', 'drift', 'valdorna', 'overcast', 'rampart', [3200, 1700, 700], 'Drift the long circuit in the rain.', { limit: 90 }),
  ev('e12', 3, 'Midnight final', 'race', 'valdorna', 'night', 'nocturne', [1, 2, 3], 'Five laps, full grid, no mercy.', { laps: 5, field: 10, diff: 'hard', cars: ['nocturne', 'corsaro'] }),
];
// 3 gold, 2 silver, 1 bronze, 0 nothing
export const medalFor = (e, v) => { if (v == null) return 0; const up = e.mode === 'drift'; for (let i = 0; i < 3; i++) if (up ? v >= e.goals[i] : v <= e.goals[i] + (e.mode === 'time' ? .0005 : 0)) return 3 - i; return 0; };
export const stars = (P) => EVENTS.reduce((a, e) => a + (P[e.id]?.m || 0), 0);
export const unlocked = (P, e) => stars(P) >= TIERS[e.tier][1];
export const nextEvent = (P) => EVENTS.find((e) => unlocked(P, e) && !P[e.id]?.m) || EVENTS.find((e) => unlocked(P, e) && P[e.id].m < 3) || null;

// Drift scoring: points grow with slip angle and speed, links raise the multiplier, walls and grass drop the run.
export class DriftRun {
  constructor(limit) { this.limit = limit; this.total = 0; this.run = 0; this.mult = 1; this.hold = 0; this.time = 0; this.best = 0; this.dir = 0; this.ang = 0; }
  step(dt, c, say) {
    this.time += dt; const sp = Math.hypot(c.vf, c.vs), a = this.ang = sp > 7 && c.vf > 2 ? Math.abs(Math.atan2(c.vs, c.vf)) * 57.3 : 0, on = a > 11 && a < 100 && (c.off || 0) < 3;
    if (this.run > 0 && (c.hit > .12 || (c.off || 0) === 4)) { if (this.run > 60) say('Run lost', 'bad'); this.run = 0; this.mult = 1; this.hold = 0; return; }
    if (on) { const d = Math.sign(c.vs); if (d !== this.dir && this.run > 0) { this.mult = Math.min(5, this.mult + .5); } this.dir = d; this.hold = 1.1; this.dur = (this.dur || 0) + dt; this.mult = Math.min(5, this.mult + dt * .22); this.run += Math.min(a, 48) * Math.min(sp, 45) * .11 * dt; }
    else if (this.run > 0 && (this.hold -= dt) <= 0) this.bank(say);
  }
  bank(say) { const p = Math.round(this.run * this.mult); if (p > 40) { this.total += p; this.best = Math.max(this.best, p); say('+' + p.toLocaleString('en'), p > 900 ? 'gold' : 'info'); } this.run = 0; this.mult = 1; this.dur = 0; }
  get left() { return clamp(this.limit - this.time, 0, 999); }
}
