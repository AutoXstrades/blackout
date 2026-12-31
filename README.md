# Blackout

Single-player survival prototype set in downtown Memphis during a total blackout. Third-person, desktop and mobile, no build step. The streets are real OpenStreetMap footprints around Beale Street, from the river east through downtown.

## Play

Play in the browser: https://autoxstrades.github.io/blackout/

Or open `index.html` directly in a desktop or phone browser. It loads Three.js r128 from a CDN, so you need an internet connection the first time. If the browser restricts local files, serve the folder instead:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Goal

Start on Beale Street. Find a flashlight, scavenge the stores, and follow the radio and the people you meet toward the river. A gang holding Old Dominick's Distillery blocks the road to the relief boats. Clear them, including their leader, and board a boat — or survive until the morning of Day 8.

You lose if your health reaches 0, including from starvation, dehydration, or a fight.

## Controls

**Desktop**
- **WASD** or arrow keys: move
- **Mouse**: drag to look, or click the canvas to lock the pointer
- **Right mouse** or hold **C**: free-look. Orbit the camera without turning the character.
- **Shift**: sprint
- **E** or **Space**: interact, pick up, talk, enter or leave a doorway, or advance dialogue. With nothing nearby, E uses food, water, or meds if you need them.
- **F**, **J**, or left click: attack
- **Q**: cycle weapons
- **L**: toggle the flashlight
- **T**: debug time scale (x1, x30, x120, x600)

**Mobile**
- Left stick: move
- Drag on the right side: look
- Two-finger drag: free-look
- **USE**, **ATTACK**, **LIGHT**, **RUN**, **LOOK**, **WPN** buttons
- **LOOK** toggles free-look
- Tap near an item, person, or doorway to interact; tap the dialogue box to continue

## Time

One in-game hour is about 20 real minutes (`REAL_SECONDS_PER_GAME_HOUR = 1200`). Nights run from 20:00 to 06:00 and are dangerous. Use **T** to speed time up while testing.

## Map data

Cleaned OpenStreetMap extracts live in `map-data/`. The game embeds the building and road data inline so it runs from `file://`.

© OpenStreetMap contributors

See `GAME_DESIGN.md` for the design.
