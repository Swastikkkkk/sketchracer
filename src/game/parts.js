// The page opens with what the garage needs. The rest of the code comes in parts: the other screens, driving, the real maps, the cars of the highway.
// They are fetched one after another once the menu stands idle, and at once when something asks for them
const AT = { screens: () => import('../ui/screens.jsx'), drive: () => import('./drive.js'), city: () => import('../ncr/all.js'), traffic: () => import('../ncr/traffic.js') };
export const have = {}; const wait = {}, tell = {};
// f gets the part as soon as it is here, before anyone who waited for it goes on
export const when = (k, f) => { if (have[k]) f(have[k]); else (tell[k] ||= []).push(f); };
export const get = (k) => (wait[k] ||= AT[k]().then((m) => { have[k] = m; for (const f of tell[k] || []) f(m); return m; }, (e) => { wait[k] = null; throw e; }));
export const got = (ks) => ks.every((k) => have[k]);
// what the player waits for. After a new release the files of an old tab are gone: then the page is loaded again, once, and opens on the screen that was asked for. If that does not help either, it throws
const KEY = 'skgt_again', all = (ks) => Promise.all(ks.map(get)); let view = ''; export const at = (v) => { view = v; };
export async function need(ks) {
  try { return await all(ks); } catch {} await new Promise((r) => setTimeout(r, 500)); try { return await all(ks); } catch (e) {
    let go = false; try { const o = JSON.parse(sessionStorage.getItem(KEY) || '{}'); go = navigator.onLine !== false && !(Date.now() - o.t < 300000); if (go) sessionStorage.setItem(KEY, JSON.stringify({ t: Date.now(), view })); } catch { go = false; } if (!go) throw e; location.reload(); return new Promise(() => {}); }
}
// the screen to open after such a reload, told once
export function again() { try { const o = JSON.parse(sessionStorage.getItem(KEY) || '{}'), v = o.view; if (v) sessionStorage.setItem(KEY, JSON.stringify({ t: o.t })); return v || ''; } catch { return ''; } }
const idle = () => new Promise((r) => (self.requestIdleCallback ? requestIdleCallback(r, { timeout: 1500 }) : setTimeout(r, 300))); let on = false;
export async function stockUp() { if (on) return; on = true; for (const k of Object.keys(AT)) { await idle(); await get(k).catch(() => {}); } }
