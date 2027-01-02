import './cdn.js'; import { createRoot } from 'react-dom/client'; import './ui/style.css'; import { Game } from './game/game.js'; import App from './ui/App.jsx';
import { jump } from './game/fold.js'; 
for (const k of ['gesturestart', 'gesturechange']) document.addEventListener(k, (e) => e.preventDefault(), { passive: false }); // Safari would zoom the page when both thumbs steer and brake, or on a trackpad pinch
const canvas = document.getElementById('gl'); let game, err;
try { if (!document.createElement('canvas').getContext('webgl2')) throw new Error('webgl'); game = new Game(canvas); } catch (e) { console.error(e); err = e; }
if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) { window.G = game; window.foldTo = jump; }
if (!err && /^\/(muj|race)/.test(location.pathname) && !navigator.connection?.saveData) import('./ncr/artwork.js').then((a) => a.early('soil', 'bloom', 'plants')); // the campus is what this visitor will drive: its painted pictures begin with the page
createRoot(document.getElementById('root')).render(<App game={game} err={err} />);
