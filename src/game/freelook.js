// Free look: click the road once and the mouse turns the camera all the way round the car, with no button held, until Esc gives the cursor back.
// The direction is kept in the world, not relative to the car, so neither steering nor braking nor the way the car travels moves it, and nothing here is read by the controls or the physics.
import { clamp, lerp } from './noise.js';
const RAD = .0022, LOW = -.10, HIGH = 1.30; // radians per count of the mouse at sensitivity 1, and how far down and up the view goes
export class FreeLook {
  constructor(game, el) { this.g = game; this.el = el; this.on = this.free = this.again = false; this.yaw = this.ty = this.el_ = this.tl = this.k = 0; this.out = -1e9; this.dx = this.dy = 0;
    addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse' && !e.button && (e.target === el || e.target?.id === 'root')) this.ask(); });
    document.addEventListener('pointerlockchange', () => { const was = this.on; this.on = document.pointerLockElement === el; if (this.on) { game.mouse.id = null; document.documentElement.style.cursor = ''; this.used = true; try { localStorage.setItem('skgt_look', '1'); } catch {} } else if (was) { this.out = performance.now(); this.free = false; this.dx = this.dy = 0; } });
    document.addEventListener('mousemove', (e) => { if (!this.on || Math.abs(e.movementX) > 500 || Math.abs(e.movementY) > 500) return; /* some browsers report one wild jump as they catch the cursor */ this.dx += e.movementX; this.dy += e.movementY; });
    // the Esc that frees the cursor does only that; pressed again it opens the pause menu as before
    addEventListener('keydown', (e) => { if (e.code !== 'Escape' || !(this.on || performance.now() - this.out < 250)) return; e.stopImmediatePropagation(); this.again = false; this.release(); }, true);
    try { this.used = !!localStorage.getItem('skgt_look'); } catch {} }
  ask() { const g = this.g; if (this.on || !g.driving || g.settings.mouse || g.settings.free === false || !this.el.requestPointerLock) return; try { this.el.requestPointerLock()?.catch?.(() => {}); } catch {} } // refused (some browsers wait a second after Esc): dragging still works
  release() { if (document.pointerLockElement === this.el) document.exitPointerLock(); }
  // menus need the cursor. Coming back from one the player opened while looking around, the mouse is caught again
  watch() { if (this.on && (!this.g.driving || this.g.settings.mouse || this.g.settings.free === false)) { this.again = this.g.paused; this.release(); } }
  resume() { if (this.again) { this.again = false; this.ask(); } }
  // a double click: swing round behind the car, and stay there until the mouse moves
  back() { this.home = true; this.free = false; this.g.mouse.zoom = 1; }
  level() { this.home = this.free = false; this.k = 0; this.dx = this.dy = 0; }
  // az, el: where the ordinary camera stands, seen from the car. M: the drag camera, which draws the picture and eases home by itself once the cursor is free again
  tick(M, az, el, inside, dt) { const s = RAD * (this.g.settings.look ?? 1), dx = this.dx * s, dy = this.dy * s; this.dx = this.dy = 0;
    if (!this.on) { this.k *= Math.exp(-dt * 5); if (this.k < .002) this.k = 0; this.home = false; return; } M.idle = 0;
    if (this.home && (dx || dy)) this.home = false; if (this.home) { const e = Math.exp(-dt * 6); M.yaw *= e; M.pitch *= e; this.k *= e; if (Math.abs(M.yaw) + Math.abs(M.pitch) + this.k < .004) { M.yaw = M.pitch = this.k = 0; this.home = false; } return; }
    if (inside) { this.free = false; this.k = 0; M.yaw -= dx; M.pitch = clamp(M.pitch + dy, -.3, .45); return; }
    if (!this.free) { if (!dx && !dy) return; this.free = true; this.yaw = this.ty = az + M.yaw; this.el_ = this.tl = clamp(el + M.pitch, LOW, HIGH); }
    this.ty -= dx; this.tl = clamp(this.tl + dy, LOW, HIGH); const a = 1 - Math.exp(-dt * 24); this.yaw += (this.ty - this.yaw) * a; this.el_ += (this.tl - this.el_) * a; this.k = lerp(this.k, 1, 1 - Math.exp(-dt * 9)); const d = this.yaw - az; M.yaw = d - Math.PI * 2 * Math.round(d / (Math.PI * 2)); M.pitch = this.el_ - el; }
  get low() { return LOW; }
}
