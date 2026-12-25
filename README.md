<h1 align="center">
  <img src="docs/poster.jpg" width="100%" alt="Saltmere · An open-world harbour city">
</h1>

<p align="center">
  <img alt="Three.js WebGL2" height="20" src="https://img.shields.io/badge/Three.js-WebGL2-267494?logo=threedotjs&logoColor=white">
  <img alt="Blender world pipeline" height="20" src="https://img.shields.io/badge/Blender-world%20pipeline-e87d0d?logo=blender&logoColor=white">
  <img alt="JavaScript no build step" height="20" src="https://img.shields.io/badge/JavaScript-no%20build%20step-c99700?logo=javascript&logoColor=white">
</p>

**Saltmere is a made-up harbour city with six kilometres of country around it, playable in your browser.** Walk its wet streets at night, take a car out to the farms, earn money, and buy a place of your own. The same world plan is also rendered in Blender and exported for Unreal.

## Quick start

### With an AI coding agent

Paste this into Claude Code, Codex or another agent.

```text
Clone https://github.com/CMG-Official/saltmere, serve it locally and open the game in a desktop browser.
```

### By hand

You need Git, Python 3, a browser with WebGL 2 and an internet connection.

```sh
git clone https://github.com/CMG-Official/saltmere.git
cd saltmere/game
python3 -m http.server 8000
```

Then open [localhost:8000](http://localhost:8000).

## Gallery

<p align="center">
  <img src="docs/night.jpg" width="49%" alt="A rainy street at night">
  <img src="docs/village.jpg" width="49%" alt="Shops along a city street">
  <img src="docs/farm.jpg" width="49%" alt="Hills below the mountains">
  <img src="docs/dusk.jpg" width="49%" alt="Evening in the city">
</p>

## Controls

| Key | Does |
|---|---|
| <kbd>WASD</kbd>, <kbd>mouse</kbd> | walk, look |
| <kbd>Shift</kbd>, <kbd>Ctrl</kbd> | run / walk slowly |
| <kbd>Space</kbd> | jump, climb; handbrake in a car |
| <kbd>E</kbd>, <kbd>R</kbd> | use, enter a car / get out |
| <kbd>V</kbd>, <kbd>Q</kbd> | first person, other shoulder |
| <kbd>Tab</kbd>, <kbd>M</kbd>, <kbd>B</kbd> | bag, map, build |
| <kbd>H</kbd>, <kbd>P</kbd> | hide everything on screen, free camera |
| <kbd>F</kbd> | horn |

**Picture** on the title screen offers Fast, Balanced and Best.

## What is in it

- **Places:** city of 64 blocks, docks, works and power plant, airfield, suburb, village, farms, forest, mountains with a cave, desert, a shut asylum, a hidden camp. About 25,000 placed things.
- **You:** walk, run, jump, climb ledges up to about 2.4 m, swim, drive six kinds of car. Feet are placed on uneven ground by two-bone IK.
- **People:** 300 residents, each with a home, a job and hours, who walk the pavements and wait at crossings. 22 more keep to one spot. Traffic obeys the lights, keeps its distance and brakes for people.
- **Time:** a day lasts 40 minutes. Six kinds of weather, four seasons of four days, wet ground that dries.
- **Living:** health, food, water, rest, warmth; shops whose prices move; parcels and taxi fares; flats, shops, farms and factories to buy; five things to build; new houses every second day; two towers on day nine.

## What is not in it

No multiplayer, no combat, no police. You cannot walk into buildings, apart from what you see through windows; the cave is shallow and there is no underground. No clothes to change in the game. Trains are a ride, not a vehicle. Boats and planes only stand there. Clothing and characters are at game quality, not film quality.

## The Blender side: `world/`

The `assets/`, `build/` and `renders/` folders are not in the repository: `py fetch_assets.py` downloads the textures and the steps below recreate the rest. Run in this order. `bl` is Blender 5.2 , `py` is Python with numpy .

| Step | Command | Makes |
|---|---|---|
| Plan | `py plan.py` | terrain, erosion, river, roads, where everything stands → `build/` |
| Map | `py map_preview.py` | a flat picture of the plan |
| People | `bl -b -P people.py` | four rigged characters and 14 movements → `build/people.blend` |
| Pictures | `./final.sh [names]` | 2560×1440 Cycles renders → `renders/`. Skips finished ones, so it can be restarted |
| One test picture | `bl -b -P shots.py -- neon out.png 960 540 48` | shots: sodium, neon, skyline, asylum, hideout, valley |
| Game data | `bl -b -P export.py -- game people`, then `py ../game/dev/pack.py` | `game/data/` |
| Unreal | `bl -b -P export.py -- engine` | `build/engine/*.glb` |

`config.py` holds sizes, regions and the city grid. `meshkit.py` is the small modelling kit; `buildings_city.py`, `buildings_far.py`, `props.py` and `vehicles.py` are one function per model. To add a model, write a function there and place it in `plan.py`: it then appears in Cycles, the game and the Unreal set. `mats.py` has the Cycles materials, `render.py` camera, light, fog and AgX.

## Into Unreal Engine 5

This has been exported but not opened in Unreal.

1. **Landscape:** import `build/height.r16` (1025×1025). One pixel is 6 m, so X and Y scale 600. Heights run from the two numbers in `height_range` in `build/world.json`; Z scale = range in cm ÷ 512, and Z position = the middle of the range (Unreal puts zero at half height).
2. **Meshes:** import `build/engine/SM_*_LOD*.glb`. LOD0, 1 and 2 belong together. `SM_ground_city`, `SM_ground_roads` and `SM_ground_fields` go at the origin.
3. **Placement:** `build/world.json` → `things`: each model has a list of `[x, y, z, turn, size]` in metres and radians, right-handed with z up. Unreal is left-handed: use `(100x, −100y, 100z)` and yaw `−turn`. Use instanced meshes.
4. **Materials** keep the same names everywhere. Make one per name; textures are in `assets/`.
5. **People:** `game/data/people.glb`. Bones use the Unreal mannequin names, so movements can be retargeted.

## The game side: `game/js/`

`load` fetches, `world` places and picks detail levels, `shade` lights, `post` does fog, reflections and film tones, `sky` time and weather, `collide` what is solid, `player`, `people`, `town` (residents and traffic), `sim` (rules, with no drawing in it), `sound`, `main`.

`dev/play.mjs` opens the game in a real browser, runs steps and takes pictures.

## Credits

Human base meshes: Blender Studio, CC0. Surface textures: Poly Haven, CC0. Engine library: three.js, MIT. Everything else was made for this project.
