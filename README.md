# Dirtshot

An endless drill game by **Studio.grane**. A heavy metal drill falls from the sky, dives into the ground and drills tunnels through soil, clay, gravel, rock and magma.

## Play
Open `index.html` in a browser (mobile or desktop). Single file.

## Studio kit (Studio.grane intro)
The Studio.grane logo intro comes from the shared studio kit (`studio-kit/`, a copy of `thurbohnek/studio-kit`), not from the game.
`node studio-kit/build/studio-build.mjs` puts the kit into `index.html` itself, between `<!--studio-kit:start-->` and
`<!--studio-kit:end-->` (settings: `studio.config.json`, so far only `"modules": ["intro"]`). Don't edit between the markers;
run the build again after changing `index.html` (it replaces the old kit part, never adds a second one). The intro does not
show in automated browsers (Playwright); add `?intro=1` to force it, `?nointro` to skip it.

## Controls
- Hold the **right** side of the screen: rotate clockwise ↻
- Hold the **left** side: rotate counter-clockwise ↺
- Let go: the drill goes straight
- Keyboard: ←/→ (or A/D), P/Esc to pause

## Features
- Fixed-step physics (120 Hz), heavy drill with fins that pop out in the air
- Tiled destructible terrain with real chunk cave-ins, boulders, old bombs, gas, coal, water and lava
- Biomes: meadow → desert → tundra → volcano
- Old mine shafts, groundwater flow, fossils and treasures (collection)
- Workshop upgrades, missions, depth and distance records
- Daily run with ghost of your best run
- Day/night cycle, darkness and headlight underground
