import { createRoot } from 'react-dom/client'; import './ui/style.css'; import { Game } from './game/game.js'; import App from './ui/App.jsx';
const canvas = document.getElementById('gl'); let game, err;
try { if (!document.createElement('canvas').getContext('webgl2')) throw new Error('webgl'); game = new Game(canvas); } catch (e) { console.error(e); err = e; }
if (import.meta.env.DEV || new URLSearchParams(location.search).has('debug')) window.G = game;
createRoot(document.getElementById('root')).render(<App game={game} err={err} />);
