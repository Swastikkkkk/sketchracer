// Asks for every file a land needs in one go, so that nothing waits for the group before it. The loaders find them in the browser's cache, or still on their way
import LIST from './ahead.json'; import { LIGHTS } from './sky.js'; import { trackById } from './tracks.js';
const base = (import.meta.env?.BASE_URL || '/') + 'a/', asked = new Set();
const ask = (p) => { if (asked.has(p)) return; asked.add(p); fetch(base + p + '?v=' + __ART__).then((r) => r.ok ? r.blob() : Promise.reject(), () => asked.delete(p)).catch(() => asked.delete(p)); };
export function ahead(def, light) { const l = def.land || def.id, id = def.base || def.id; for (const k of 'hrcfs') ask(`land/${l}_${k}.webp`); if (def.land) ask(`land/${l}_a.webp`); ask(`sky/${(LIGHTS[light] || LIGHTS.day).file}.webp`); (LIST[id] || []).forEach(ask); }
// the same from the menu, the moment a circuit is pointed at
export function early(id, light) { const d = trackById(id); if (d.id === id && LIST[d.base || d.id] && !navigator.connection?.saveData) ahead(d, light || d.light); }
