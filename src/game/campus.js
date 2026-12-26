// Talks to the board of the campus races (supabase/functions/sr-campus). A run is announced when the lights go out. It goes on the board only when the driver says so, as the controls that drove it, and the server drives it again (api/campus.js).
import { me, pack } from './referee.js'; import { CSIM } from '../ncr/race.js';
const URL_ = 'https://oceaylrebzflgyxfjqfb.supabase.co/functions/v1/sr-campus';
export const YEARS = [[1, '1st year'], [2, '2nd year'], [3, '3rd year'], [4, '4th year'], [5, '5th year'], [6, 'Alumni'], [0, 'Visitor']], yearOf = (y) => YEARS.find((q) => q[0] === y)?.[1] || '', COURSE = 24; // longest course that fits
const call = async (body) => { const r = await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...body, key: me(), sim: CSIM }) }), j = await r.json().catch(() => ({})); if (!r.ok) throw Object.assign(new Error(j.error || 'offline'), { code: j.code || 'offline' }); return j; };
export const campusBoard = (race, name = '') => fetch(`${URL_}?race=${race}&name=${encodeURIComponent(name)}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
export class Judge {
  constructor(emit) { this.emit = emit; }
  reset() { this.id = null; this.emit({ sent: null }); }
  start(race) { this.id = call({ do: 'start', race }).then((r) => r.run, () => null); }
  // R: what cityrace.js kept of the run. who: { name, year, course }
  async post(R, who) { const id = this.id, say = (o) => { if (id === this.id) this.emit({ sent: { t: R.t, ...o } }); }; say({ state: 'checking' }); try { const run = await id; if (!run) throw Object.assign(new Error('run'), { code: 'run' }); const r = await call({ do: 'post', run, race: R.race, car: R.car, trees: R.trees, tape: await pack(R.tape), ...who }); say({ state: 'ok', ms: r.ms, best: r.best, rank: r.rank, players: r.players }); this.emit({ posted: Date.now() }); } catch (e) { say({ state: 'no', code: e.code || 'offline' }); } }
}
