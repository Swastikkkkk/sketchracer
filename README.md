# SketchRacer

GT racing in the browser. Free, nothing to install: **[sketchracer.com](https://sketchracer.com)**

![SketchRacer](public/og.jpg)

- **Race** a field of up to nine AI rivals. They drive the same car physics you do.
- **Time attack** against your own ghost, with a global leaderboard per circuit.
- **Race friends** in a private room of up to 8.
- Three circuits (Valdorna, Porto Salina, Red Mesa), each in afternoon, late sun, sunset or wet.
- Keyboard, gamepad (with rumble) and touch.

| Key | Action |
| --- | --- |
| Arrows / WASD | Drive |
| Space | Handbrake |
| C / B | Change camera / look back |
| R | Put the car back on track |
| E, Q | Shift up, down (manual gearbox) |
| L, H, M | Racing line, horn, mute |
| Esc | Pause |

## How it works

- `src/game/vehicle.js`: 6-DOF car at 240 Hz. Ray-cast suspension, combined-slip tyres with load sensitivity, 7-speed gearbox, aero, ABS, traction and stability control.
- `src/game/track.js`: circuits are corner points with radii. Elevation, banking, barriers, the minimum-curvature racing line and speed profile are generated from them.
- `src/game/post.js`, `gfx.js`, `terrain.js`, `veg.js`: HDR pipeline on three.js with live car reflections, sun shadows that hand over to a baked light map, ambient occlusion, bloom, camera motion blur, layered ground and wind-blown grass.
- `src/game/audio.js`: the engine is synthesised in an AudioWorklet, one firing pulse at a time.
- `worker/`: Cloudflare Worker for rooms and leaderboards.
- `tools/`: asset baking (HDR skies, scanned trees to card trees and impostors, car LODs) and headless tests.

```
npm install
npm run dev
npm test        # an AI driver laps every circuit with the real physics
```

The first version of the game (draw a track, daily track, typing race) is kept at [/classic](https://sketchracer.com/classic).

## Credits

Car body: "Car Concept" by Eric Chadwick, © Darmstadt Graphics Group GmbH, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modified. Skies, ground scans, grass and trees: [Poly Haven](https://polyhaven.com), CC0. Some UI motion follows [React Bits](https://reactbits.dev).
