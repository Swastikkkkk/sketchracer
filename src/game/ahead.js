// Asks for every file a land needs in one go, so that nothing waits for the group before it. The loaders find them in the browser's cache, or still on their way
import { grab } from './gfx.js'; import LIST from './ahead.json'; import { LIGHTS } from './sky.js'; import { trackById } from './tracks.js';
const ask = (p, low) => { grab(p, low).catch(() => {}); };
export function ahead(def, light) { const l = def.land || def.id, id = def.base || def.id; for (const k of 'hrcfs') ask(`land/${l}_${k}.webp`); if (def.land) ask(`land/${l}_a.webp`); ask(`sky/${(LIGHTS[light] || LIGHTS.day).file}.webp`); (LIST[id] || []).forEach((p) => ask(p)); }
// the same from the menu, the moment a circuit is pointed at
export function early(id, light) { const d = trackById(id); if (d.id === id && LIST[d.base || d.id] && !navigator.connection?.saveData) ahead(d, light || d.light); }

// While the menu stands idle, the grounds of the other circuits come in one after another, so that none is waited for later. Only on a computer with a good line
let idle = 0; export async function stock(ids, busy) { const N = navigator.connection; if (idle++ || N?.saveData || N && N.effectiveType !== '4g' || matchMedia('(pointer:coarse)').matches) return; for (const id of ids) for (const k of 'hrcfs') { while (busy()) await new Promise((r) => setTimeout(r, 1500)); await grab(`land/${id}_${k}.webp`, true).catch(() => {}); } }
