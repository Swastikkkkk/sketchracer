import { createRoot } from 'react-dom/client'; import './ui/style.css'; import { Game } from './game/game.js'; import App from './ui/App.jsx';
import { jump } from './game/fold.js'; import { TEXT, LAB } from './game/lab.js'; import { PLACES } from './ncr/places.js';
{ const id = LAB.id, first = ['Chandni Chowk', 'Connaught Place', 'Cyber City', 'Sector 18']; if (id) { const P = PLACES.ncr; Object.assign(P, { path: '/' + id, ...TEXT[id], title: TEXT[id].name + ' · SketchRacer', laps: false, spots: first.map((n) => P.spots.find((s) => s.name === n)).filter(Boolean).concat(P.spots.filter((s) => !first.includes(s.name))) }); } }
const canvas = document.getElementById('gl'); let game, err;
try { if (!document.createElement('canvas').getContext('webgl2')) throw new Error('webgl'); game = new Game(canvas); if (LAB.neon) game.setup.cityLight = 'night'; } catch (e) { console.error(e); err = e; }
if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) { window.G = game; window.foldTo = jump; }
if (!err && /^\/(muj|race)/.test(location.pathname) && !navigator.connection?.saveData) import('./ncr/artwork.js').then((a) => a.early('soil', 'bloom', 'plants')); // the campus is what this visitor will drive: its painted pictures begin with the page
createRoot(document.getElementById('root')).render(<App game={game} err={err} />);
