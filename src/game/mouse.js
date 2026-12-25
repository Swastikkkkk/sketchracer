// The mouse (or a finger on the open part of the screen). In the menu a drag turns the car and the wheel comes closer. On the road a drag looks around the car, the wheel sets how far back
// the camera sits, and a double click puts it back. With "Steer with: Mouse" the pointer is the steering wheel instead, left button the throttle and right button the brake.
import { clamp } from './noise.js';
const FREE = (t) => t === document.documentElement || t === document.body || t?.id === 'gl' || t?.id === 'root'; // nothing of the interface under the pointer
export class Mouse {
  constructor(game) { this.g = game; this.yaw = this.pitch = 0; this.zoom = 1; this.vy = this.vp = 0; this.idle = 9; this.id = null; this.x = null; this.gas = this.brake = 0;
    const steer = (e) => game.settings.mouse && game.driving && e.pointerType === 'mouse', drop = () => { this.id = null; document.documentElement.style.cursor = ''; };
    addEventListener('pointerdown', (e) => { if (!FREE(e.target)) return; if (steer(e)) { if (e.button === 2) this.brake = 1; else if (!e.button) this.gas = 1; return; } if (e.button || this.id != null) return; if (!game.show.on && !game.driving) return; this.id = e.pointerId; this.px = e.clientX; this.py = e.clientY; this.vy = this.vp = 0; document.documentElement.style.cursor = 'grabbing'; });
    addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') this.x = e.clientX / innerWidth * 2 - 1; if (e.pointerId !== this.id) return; const dx = e.clientX - this.px, dy = e.clientY - this.py; this.px = e.clientX; this.py = e.clientY; if (game.show.on) return game.show.drag(dx, dy); this.yaw -= dx * .0062; this.pitch = clamp(this.pitch + dy * .004, -.16, 1.15); this.idle = 0; });
    addEventListener('pointerup', (e) => { if (e.pointerType === 'mouse') { if (e.button === 2) this.brake = 0; else if (!e.button) this.gas = 0; } if (e.pointerId === this.id) drop(); }); addEventListener('pointercancel', drop); addEventListener('blur', () => { this.gas = this.brake = 0; drop(); });
    addEventListener('wheel', (e) => { if (!FREE(e.target)) return; const k = Math.exp(clamp(e.deltaY, -120, 120) * .0011); if (game.show.on) game.show.zoom = clamp((game.show.zoom || 1) * k, .62, 1.35); else if (game.driving) this.zoom = clamp(this.zoom * k, .7, 2.2); }, { passive: true });
    addEventListener('dblclick', (e) => { if (FREE(e.target) && !game.settings.mouse) this.reset(); }); addEventListener('contextmenu', (e) => { if (FREE(e.target) && game.state === 'race') e.preventDefault(); }); }
  reset() { this.yaw = this.pitch = 0; this.zoom = 1; this.idle = 9; }
  // let go while moving and the view swings back behind the car after a moment; standing still it stays where it was put
  tick(dt, speed) { if (this.id != null) { this.idle = 0; return; } this.idle += dt; if (this.idle > 1.2 && speed > 3) { this.yaw -= Math.PI * 2 * Math.round(this.yaw / (Math.PI * 2)); const k = Math.exp(-dt * 3.2); this.yaw *= k; this.pitch *= k; if (Math.abs(this.yaw) + Math.abs(this.pitch) < .002) this.yaw = this.pitch = 0; } }
  // the pointer as a wheel: a small dead patch in the middle, full lock well before the edge of the screen
  steer(out) { if (!this.g.settings.mouse || this.x == null) return false; const a = Math.abs(this.x), v = clamp((a - .02) / .55, 0, 1); out.gas = this.gas; out.brake = this.brake; out.steer = -Math.sign(this.x) * v ** 1.35; return true; }
}
