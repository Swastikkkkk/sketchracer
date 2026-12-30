// The first drive of a newcomer: a short, wide loop, three slow rivals, a standing start and four tips that go away when they have been followed
const LS = 'skgt_first', TRACK = 'x1ABhStTfitTdytTcitTaztLZGsxX8sTXFryWTrLVnqdVEpoUzo8UuodUvn-U2nfVDnDVrmSXFlQYmkYaIjjbsivdSiCePhvfOhkgOhhhNhoi5iHkfi0mCjonkkepFlWp6l6qommq7m_rJnbrRn5rToYrFpVqmqNp8q9pMrmoWsJmvs1lCtMkCtSiStT.First lap';
export const isNew = () => { try { return !Object.keys(localStorage).some((k) => k === LS || k === 'skgt_career' || k === 'skgt_drawn' || k === 'skgt_daily' || /^skgt_(best|run|lap|drift|endless)_/.test(k)); } catch { return false; } };
export const done = () => { try { localStorage.setItem(LS, '1'); } catch {} };
export const firstRace = (car) => ({ id: 'first', first: true, name: 'First race', mode: 'race', track: TRACK, light: 'late', car, laps: 2, field: 4, diff: 'easy' });
const TXT = { go: ['Hold W or ↑ to go', 'Hold Gas to go'], steer: ['Steer with A and D, or ← and →', 'Steer with the two arrows'], brake: ['Corner coming. Let go of W, S brakes', 'Corner coming. Let go of Gas, Brake slows you'], nos: ['Straight ahead. Hold Shift for nitro', 'Straight ahead. Hold Nitro'] };
export class Coach {
  constructor(touch) { this.i = touch ? 1 : 0; this.k = 0; this.t = 0; this.tip = ''; }
  step(dt, g) { const c = g.me, I = c.input, T = g.world.track; if (g.finished || this.k > 3) return this.say(''); if (this.k === 0) { this.say(TXT.go[this.i]); if (g.raceOn && c.speed > 9) this.next(); return; } if (!g.raceOn) return; this.t += dt;
    if (this.k === 1) { this.say(TXT.steer[this.i]); if (Math.abs(I.steer) > .2) this.used = true; if (this.used && this.t > 3 || this.t > 9) this.next(); return; }
    if (this.k === 2) { const d = T.corners.map((q) => (q.a * T.step - c.s + T.length) % T.length).reduce((a, b) => Math.min(a, b), 1e9), near = d < 60 + c.speed * 2.2; if (!this.on && near) { this.on = true; this.t = 0; } if (!this.on) return this.say(''); this.say(TXT.brake[this.i]); if (this.t > 5) this.next(); return; }
    const bend = Math.abs(T.k[(c.hint + 12) % T.n]) > .006; if (!this.on && !bend && this.t > 2.5) { this.on = true; this.t = 0; } if (!this.on) return this.say(''); this.say(TXT.nos[this.i]); if (I.nos || this.t > 7) this.next(); }
  next() { this.k++; this.t = 0; this.on = this.used = false; this.say(''); }
  say(t) { this.tip = t; }
}
