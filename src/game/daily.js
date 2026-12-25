// The circuit of the day: one track, one car and one kind of weather for everybody, new at midnight in India. They are drawn and test driven ahead of time by tools/daily.mjs.
import { rename } from './draw.js';
const IST = 5.5 * 36e5, DAY = 864e5, LS = 'skgt_daily';
export const dayOf = (ms = Date.now()) => new Date(ms + IST).toISOString().slice(0, 10);
export const shift = (d, n) => new Date(Date.parse(d) + n * DAY).toISOString().slice(0, 10);
export const keyFor = (d) => 'd' + d.replace(/-/g, ''); // what times are kept under, here and on the server
export const left = () => DAY - (Date.now() + IST) % DAY; // until the next one
export const nice = (d, o = { day: 'numeric', month: 'long' }) => new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', { ...o, timeZone: 'UTC' });
const months = new Map();
export async function daily(d = dayOf()) { const m = d.slice(0, 7); if (!months.has(m)) months.set(m, fetch(`/a/daily/${m}.json`).then((r) => { if (!r.ok) throw new Error('no daily'); return r.json(); }).catch((e) => { months.delete(m); throw e; })); const q = (await months.get(m)).find((x) => x.d === d); if (!q) throw new Error('no daily'); return { id: 'daily-' + d, daily: d, name: 'Daily, ' + nice(d), mode: 'time', track: rename(q.t, 'Daily ' + nice(d, { day: 'numeric', month: 'short' })), light: q.l, car: q.c, goals: q.g, laps: 5, km: q.k / 1000 }; }
// days driven, best laps and medals, kept in this browser
export const log = () => { try { return JSON.parse(localStorage.getItem(LS)) || {}; } catch { return {}; } };
export function note(d, t, m) { const L = log(), o = L[d]; L[d] = { t: o ? Math.min(o.t, t) : t, m: Math.max(o?.m || 0, m) }; try { localStorage.setItem(LS, JSON.stringify(L)); } catch {} return L; }
export function streak(L = log(), d = dayOf()) { let n = 0; if (!L[d]) d = shift(d, -1); while (L[d]) { n++; d = shift(d, -1); } return n; }
