# Blackout

Single-player survival prototype set in downtown Memphis during a total blackout. Third-person, desktop and mobile, no build step.

## Play

Open `index.html` in a desktop or phone browser. It loads Three.js r128 from a CDN, so you need an internet connection the first time. If the browser restricts local files, serve the folder instead:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Goal

Survive 7 in-game days. You lose if your health reaches 0, including from starvation or dehydration. Follow the objective in the HUD to find out why the grid went down and reach the signal at the Pyramid.

## Controls

**Desktop**
- **WASD** or arrow keys: move
- **Mouse**: drag to look, or click the canvas to lock the pointer
- **Shift**: sprint
- **E** or **Space**: interact, pick up, talk, or advance dialogue. With nothing nearby, E uses food, water, or meds if you need them.
- **F**: toggle the flashlight
- **T**: debug time scale (x1, x30, x120, x600)

**Mobile**
- Left stick: move
- Drag on the right side: look
- **RUN**, **LIGHT**, **USE** buttons
- Tap near an item or person to interact; tap the dialogue box to continue

## Time

One in-game hour is about 20 real minutes (`REAL_SECONDS_PER_GAME_HOUR = 1200`). Nights run from 20:00 to 06:00 and are dangerous. Use **T** to speed time up while testing.

See `GAME_DESIGN.md` for the design.
