# Blackout

Single-player survival prototype set in downtown Memphis during a total blackout. Third-person, desktop and mobile, no build step. The streets are real OpenStreetMap footprints around Beale Street, from the river east through downtown.

## Play

Play in the browser: https://autoxstrades.github.io/blackout/

Or open `index.html` directly in a desktop or phone browser. It loads Three.js r128 from a CDN, so you need an internet connection the first time. If the browser restricts local files, serve the folder instead:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Day 1

**New Game** wakes you in the Gayoso House Apartments hideout at 6:00 AM on Day 1. The power is out.

1. Move out of the bedroom.
2. Check the kitchen. Take the food and water, then eat or drink (E / USE when nothing else is in reach).
3. Check the dead flashlight on the nightstand.
4. Miss Odessa knocks. Talk to her. She sends you to Blues City General Store: "Baby, it ain't coming back on tonight. Get what you can and be home 'fore dark."
5. Leave by the stairwell door. The hideout door is on the Gayoso House Apartments building.
6. Scavenge Blues City General Store for food, water, and a working flashlight. No enemies there on Day 1.
7. Go home. Around 18:00 you get a warning to be home before dark.
8. Sleep in the bed. Sleep is allowed after 18:00, or once you have the working flashlight. Sleeping fades to 6:00 AM the next day and saves.

**Continue** on the start screen loads that save and puts you back in the hideout. The stash box stores or returns food, water, meds, and batteries.

A. Schwab, 266 Lofts, the church basement, and Old Dominick's Distillery stay closed until Day 2. Their earlier story code is still in the game.

## Controls

**Desktop**
- **WASD** or arrow keys: move
- **Mouse**: drag to look, or click the canvas to lock the pointer
- **Right mouse** or hold **C**: free-look
- **Shift**: sprint
- **E** or **Space**: interact, pick up, talk, use the bed or stash, enter or leave a doorway, or advance dialogue. With nothing nearby, E eats, drinks, or uses meds.
- **F**, **J**, or left click: attack
- **Q**: cycle weapons
- **L**: toggle the flashlight
- **T**: debug time scale (x1, x30, x120, x600)

**Mobile**
- Left stick: move
- Drag on the right side: look
- Two-finger drag or **LOOK**: free-look
- **USE**, **ATTACK**, **LIGHT**, **RUN**, **LOOK**, **WPN**
- Tap near an item, person, bed, stash, or doorway to interact; tap dialogue to continue

## Time

One in-game hour is 1 real minute (`REAL_SECONDS_PER_GAME_HOUR = 60`). A day is about 24 real minutes, and a full run is about 3 hours. Nights run from 20:00 to 06:00. Use **T** to speed time up while testing.

## Visuals

Procedural mannequin characters, canvas brick/concrete/glass building textures, window grids, parapets, Beale storefronts and dim neon, brick paving, sidewalks, street props, animated river, sky dome, fog, and a flashlight beam. **HIGH / LOW** in the HUD toggles quality. Touch devices start on LOW.

## Map data

Cleaned OpenStreetMap extracts live in `map-data/`. The game embeds the building and road data inline so it runs from `file://`.

© OpenStreetMap contributors

See `GAME_DESIGN.md` for the locked story.

## Google 3D test page

Experimental page that streams Google's Photorealistic 3D Tiles of downtown Memphis (Beale Street toward the river) in the browser. It is separate from the game and does not change `index.html`.

Open: https://autoxstrades.github.io/blackout/google3d.html

On first load the page asks for a Google Maps Platform API key. The key is saved only in that browser's localStorage; **Change key** clears it. You can also pass it once as `?key=...`, which stores it and removes it from the address bar. No key is committed to this repo.

- **Aerial** orbits above downtown. **Street** walks at eye height: WASD and drag to look on desktop, left joystick and right-side drag on mobile. Ground height comes from raycasting the tiles.
- **Normal / Blackout / Cyber** switches the look. Blackout darkens and desaturates the tiles with a blue cast and fog; Cyber grades them magenta and cyan.
- The Google Maps logo and the tile copyright data are shown at the bottom right, as the Map Tiles API policies require. The tiles stream live from Google and are not stored.

Libraries (pinned, from jsDelivr, no build step): Three.js 0.185.1 and NASA-AMMOS 3DTilesRendererJS (`3d-tiles-renderer`) 0.5.5, using `TilesRenderer` with `GoogleCloudAuthPlugin`, `ReorientationPlugin`, and `GLTFExtensionsPlugin` (Draco).

### Getting a Google Maps API key

1. Open [Google Cloud Console](https://console.cloud.google.com/) and create a project.
2. Enable billing for the project.
3. Enable the **Map Tiles API**.
4. Create an API key under APIs & Services → Credentials.
5. Restrict the key to the Map Tiles API and to the HTTP referrer `https://autoxstrades.github.io/*`.

Usage is billed by Google according to [Google Maps Platform pricing](https://mapsplatform.google.com/pricing/).
