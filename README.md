# SketchRacer

[![Tests](https://github.com/Swastikkkkk/sketchracer/actions/workflows/test.yml/badge.svg)](https://github.com/Swastikkkkk/sketchracer/actions/workflows/test.yml)

GT racing in the browser. Draw a track with your mouse or finger, then race on it. Free, nothing to install: **[sketchracer.com](https://sketchracer.com)**

![SketchRacer](public/og.jpg)

- **Draw your own track**, pick the land and the weather, and race it 1 to 50 laps, alone, against rivals or with friends.
- **Beat my lap**: any clean lap becomes a link. Your friend gets the same track, car and weather, and races your ghost.
- **Career** of twelve events with bronze, silver and gold.
- **Quick race** against up to nine rivals. They drive the same physics you do.
- **Knockout**, where the last car is out every 30 seconds, and **drift**, scored on angle, speed and links.
- **Daily**: one new track every day at midnight (India), same car, weather and nitro for everyone, with its own leaderboard. The server drives every lap again from its controls before it counts.
- **Time attack** against your own ghost, with a leaderboard per circuit.
- **Endless** highway traffic, and a **Lab** with Neon, Beat (the road follows the song) and Fold (the road folds up over your head).
- **Manipal University Jaipur**, the campus and the roads around it, built from map data and checked against street-level photos.
- **Race friends** in a private room of up to 8.
- Six race liveries in sixteen colours, chosen in the workshop.
- Duo Blindfolded: one player drives blind, the other sits beside with a tablet and talks them round six trails.
- Five fictional cars, from a V12 wedge to a 1970 big block, each with its own engine, gearbox, tyres, suspension and sound.
- Six circuits (Valdorna, Porto Salina, Red Mesa, Kurogane Pass, Nordfjell, Glen Varrich) and six lap circuits on real Delhi streets, in day, late sun, sunset, night or rain.
- Keyboard, gamepad (with rumble) and touch. Chrome, Edge and Safari 16.4 or newer.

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

- `src/game/vehicle.js`, `specs.js`: 6-DOF car at 240 Hz. Engine, turbo, gearbox and differentials per car; load-sensitive tyres with heat, relaxation and combined slip; springs, anti-roll bars, aero and slipstream; ABS, traction and stability control.
- `src/game/carview.js`, `cockpit.js`, `showroom.js`, `hall.js`: car rendering and liveries, the dashboard view and the workshop behind the menu.
- `src/game/career.js`: events, medals, drift scoring.
- `src/game/perf.js`: frame pacing and the governor that keeps the frame rate. Add `?fps` to the address to see it.
- `src/game/track.js`: circuits are corner points with radii. Elevation, banking, barriers, the minimum-curvature racing line and speed profile are generated from them.
- `src/game/post.js`, `gfx.js`, `terrain.js`, `veg.js`: HDR pipeline on three.js with live car reflections, sun shadows that hand over to a baked light map, ambient occlusion, screen-space reflections on wet asphalt, sun shafts, depth of field, bloom, camera motion blur, layered ground and wind-blown grass.
- `src/game/audio.js`: engines are real recordings (CC0) cut into single engine cycles, and an AudioWorklet plays the ones that match the current revs. A synthesised engine stands in until they load.
- `src/game/draw.js`: a drawn line becomes a circuit with corner radii, elevation, barriers and a racing line, and the whole track fits in the link.
- `src/game/referee.js`, `replay.js`, `api/replay.js`: the daily's referee. The physics give the same result in every browser and on the server, so a lap is sent as its controls and driven again there.
- `src/game/challenge.js`, `api/c.js`, `api/card.js`: challenge links, with a picture of the track for the chat.
- `worker/`: Cloudflare Worker for rooms and leaderboards.
- `supabase/`: tables and edge functions for the daily, the campus board and challenges.
- `tools/`: asset baking (HDR skies, scanned trees to card trees and impostors, car LODs) and headless tests.

```
npm install
npm run dev
npm test        # physics figures, AI laps and races, barriers, drifting, frame pacing
```

## Who makes this

I'm Swastik, a final-year CS student in India, and I build SketchRacer on my own. [Follow me on GitHub](https://github.com/Swastikkkkk) to see what ships next, and star the repo if you got a gold medal.

## Credits

Cars are fictional and based on ["Fictional supercar - V12 Goblin"](https://sketchfab.com/3d-models/0a20e49ad5774d778567cb5c3f345786) by ollitei, ["Selva Hypercar concept"](https://sketchfab.com/3d-models/e426a6e57b364b3fa6c29775c72cac05) by Max Hordin, ["Car Concept"](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept) by Unity Fan, Eric Chadwick and Khronos, ["ZX-R"](https://sketchfab.com/3d-models/8367a42e1e064740bcd4d17b37149e55) by Render Blue, ["Muscle car n°1"](https://sketchfab.com/3d-models/28f4c220763242cf9cd41206f703953c) by Jonathan Geoffroy, ["Car Design Model"](https://sketchfab.com/3d-models/df242b048c41425aa227857c7a2f0528) by MotionReel, all [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modified. Skies, ground scans, grass and trees: [Poly Haven](https://polyhaven.com), CC0. Facades: [ambientCG](https://ambientcg.com), CC0. Some UI motion follows [React Bits](https://reactbits.dev).
