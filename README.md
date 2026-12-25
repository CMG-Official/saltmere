# Saltmere

A made-up harbour city and six kilometres of country around it. One plan of the world is used three ways: rendered in Blender Cycles, played in a browser, and exported for Unreal.

## Play it

    cd game && python3 -m http.server 8000      then open http://localhost:8000

Needs WebGL 2 and an internet connection (three.js 0.180 comes from jsdelivr). **Picture** on the title screen: Fast, Balanced, Best. Automatic changes the resolution to hold the frame rate.

| Key | Does |
|---|---|
| WASD, mouse | walk, look |
| Shift / Ctrl | run / walk slowly |
| Space | jump, climb; handbrake in a car |
| E / R | use, enter a car / get out |
| V, Q | first person, other shoulder |
| Tab, M, B | bag, map, build |
| H, P | hide everything on screen, free camera |
| F | horn |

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
