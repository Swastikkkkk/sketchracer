// The mouse (or a finger on the open part of the screen). In the menu a drag turns the car and the wheel comes closer. On the road a drag looks around the car, the wheel sets how far back
// the camera sits, and a double click puts it back. With "Steer with: Mouse" the pointer is the steering wheel instead.
import { clamp } from './noise.js';
const FREE = (t) => t === document.documentElement || t === document.body || t?.id === 'gl' || t?.id === 'root'; // nothing of the interface under the pointer
export class Mouse {
  constructor(game) { this.g = game; this.yaw = this.pitch = 0; this.zoom = 1; this.vy = this.vp = 0; this.idle = 9; this.id = null; this.x = null; this.x0 = this.w = 0; this.gas = this.brake = 0;
    const steer = (e) => game.settings.mouse && game.driving && e.pointerType === 'mouse', drop = () => { this.id = null; document.documentElement.style.cursor = ''; };
    addEventListener('pointerdown', (e) => { if (!FREE(e.target)) return; if (steer(e)) { if (e.button === 2) this.brake = 1; else if (!e.button) this.gas = 1; return; } if (e.button || this.id != null) return; if (!game.show.on && (!game.driving || (game.settings.free === false && e.pointerType === 'mouse'))) return; this.id = e.pointerId; this.px = e.clientX; this.py = e.clientY; this.vy = this.vp = 0; document.documentElement.style.cursor = 'grabbing'; });
    addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') { const x = e.clientX / innerWidth * 2 - 1; this.x0 *= Math.exp(-Math.abs(x - (this.x ?? x)) * .8); this.x = x; } /* straight ahead drifts back to the middle of the screen as the hand moves */ if (e.pointerId !== this.id) return; const dx = e.clientX - this.px, dy = e.clientY - this.py; this.px = e.clientX; this.py = e.clientY; if (game.show.on) return game.show.drag(dx, dy); this.yaw -= dx * .0062; this.pitch = clamp(this.pitch + dy * .004, -.16, 1.15); this.idle = 0; });
    addEventListener('pointerup', (e) => { if (e.pointerType === 'mouse') { if (e.button === 2) this.brake = 0; else if (!e.button) this.gas = 0; } if (e.pointerId === this.id) drop(); }); addEventListener('pointercancel', drop); addEventListener('blur', () => { this.gas = this.brake = 0; drop(); });
    addEventListener('wheel', (e) => { if (!FREE(e.target)) return; const k = Math.exp(clamp(e.deltaY, -120, 120) * .0011); if (game.show.on) game.show.zoom = clamp((game.show.zoom || 1) * k, .62, 1.35); else if (game.driving && (game.settings.free !== false || game.settings.mouse)) this.zoom = clamp(this.zoom * k, .7, 2.2); }, { passive: true });
    addEventListener('dblclick', (e) => { if (FREE(e.target) && !game.settings.mouse) game.fl?.on ? game.fl.back() : this.reset(); }); addEventListener('contextmenu', (e) => { if (FREE(e.target) && game.state === 'race') e.preventDefault(); }); }
  reset() { this.yaw = this.pitch = 0; this.zoom = 1; this.idle = 9; }
  // let go while moving and the view swings back behind the car after a moment; standing still it stays where it was put
  tick(dt, speed) { if (this.id != null) { this.idle = 0; return; } this.idle += dt; if (this.idle > 1.2 && speed > 3) { this.yaw -= Math.PI * 2 * Math.round(this.yaw / (Math.PI * 2)); const k = Math.exp(-dt * 3.2); this.yaw *= k; this.pitch *= k; if (Math.abs(this.yaw) + Math.abs(this.pitch) < .002) this.yaw = this.pitch = 0; } }
  // the pointer as a wheel: wherever it rests when the car sets off counts as straight ahead, small moves do little, and the wheel follows the hand smoothly.
  // On a circuit the car keeps the throttle on by itself, so a hand has one thing to do, and any button slows it. On the open maps and in drift the left button is the throttle
  steer(out, dt) { if (!this.g.settings.mouse || this.x == null) return false; this.w = wheel(this.w, this.x, this.x0, dt); const auto = this.auto; out.brake = this.brake || (auto && this.gas) ? 1 : 0; out.gas = out.brake ? 0 : auto ? 1 : this.gas; out.steer = this.w; return true; }
  get auto() { return this.g.mode !== 'city' && this.g.mode !== 'drift'; }
  level() { this.x0 = this.x ?? 0; this.w = 0; }
}
export function wheel(w, x, x0, dt) { const d = x - x0, a = Math.abs(d), v = clamp((a - .03) / .82, 0, 1); return w + (-Math.sign(d) * v ** wheel.p - w) * (1 - Math.exp(-dt * 9)); }
wheel.p = 1.6;
