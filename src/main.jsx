import { createRoot } from 'react-dom/client'; import './ui/style.css'; import { Game } from './game/game.js'; import App from './ui/App.jsx';
import { FOLD, jump } from './game/fold.js'; import { PLACES } from './ncr/places.js';
if (/^\/fold/.test(location.pathname)) { FOLD.on = true; Object.assign(PLACES.ncr, { path: '/fold', name: 'Fold', title: 'Fold · SketchRacer', desc: 'Drive through a real city while it folds over your head, twists and closes around you. Free in your browser.', text: 'Drive through a real city while it folds over your head. The faster you go, the more it bends.', laps: false, spots: ['Chandni Chowk', 'Connaught Place', 'Cyber City', 'Sector 18'].map((n) => PLACES.ncr.spots.find((s) => s.name === n)).filter(Boolean).concat(PLACES.ncr.spots.filter((s) => !['Chandni Chowk', 'Connaught Place', 'Cyber City', 'Sector 18'].includes(s.name))) }); }
const canvas = document.getElementById('gl'); let game, err;
try { if (!document.createElement('canvas').getContext('webgl2')) throw new Error('webgl'); game = new Game(canvas); } catch (e) { console.error(e); err = e; }
if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) { window.G = game; window.foldTo = jump; }
if (!err && /^\/(muj|race)/.test(location.pathname) && !navigator.connection?.saveData) import('./ncr/artwork.js').then((a) => a.early('soil', 'bloom', 'plants')); // the campus is what this visitor will drive: its painted pictures begin with the page
createRoot(document.getElementById('root')).render(<App game={game} err={err} />);
