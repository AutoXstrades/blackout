# Blackout — Game Design

Single-player browser survival prototype. Downtown Memphis, grid down. Third-person, desktop and mobile. This iteration is still one HTML file (Three.js r128).

Play: https://autoxstrades.github.io/blackout/

## Story (locked)

### Hideout
Gayoso House Apartments, the real 5-story residential building in the OSM set (`w344533404`, 130 South Front Street). It is small: a kitchen, a bedroom with a bed that sleeps to morning and saves, a stash box, and a dark stairwell to the street. You return home every night.

### Opening
Wake in the hideout at 6:00 AM on Day 1 with the power out. Check the kitchen (this teaches hunger and thirst). The flashlight is dead. Miss Odessa, the neighbor down the hall, knocks and sends you out. This is a playable 60–90 second tutorial, not a cutscene.

### Days
- **Day 1:** Blues City General Store, pure scavenging (food, water, working flashlight). Odessa: "Baby, it ain't coming back on tonight. Get what you can and be home 'fore dark."
- **Day 2:** A. Schwab, no enemies (meds, batteries). Dre has a crank radio. Sgt. Reyes broadcasts that relief boats come to Beale Street Landing at dawn on Day 8 and won't wait.
- **Day 3:** 266 Lofts. The first hostiles are looters guarding Mr. Marcus's med stash. Junie trades a hand-drawn map.
- **Day 4:** At the hideout, Marcus (retired MLGW lineman) explains the cyberattack and substation cascade, and warns that a Front Street crew holds Old Dominick's Distillery between you and the landing.
- **Day 5:** Church basement (COGIC Bookstore placeholder; a real church or rename is TBD). A guarded fight that gets you the distillery back-door keys.
- **Day 6:** The crew raids the hideout at night. Defend the base. Odessa is hurt, so meds matter.
- **Day 7:** The distillery arena and boss. Reyes and two guardsmen push up from the river at the end.
- **Win at dawn on Day 8:** Help Odessa onto the boat at Beale Street Landing. The evacuation point moved here from the Pyramid, which is really north of downtown and outside the map.
- **Lesser ending:** Survive to Day 8 without finishing the story, and the boats have left without you.

### Clock
1 real minute per game hour (`REAL_SECONDS_PER_GAME_HOUR = 60`), so about 24 real minutes per day and about 3 hours for a full run. **T** still cycles the debug time scale.

### Asset plan
- Characters: Mixamo / Quaternius, with custom models only for Odessa and the boss.
- Props: Kenney / Quaternius.
- Audio: Freesound (check licenses).
- Dialogue: text-only, with per-character blips for now.
- UI: HTML/CSS.

### File structure
Moving from one HTML file to `index.html` plus an `assets/` folder once real models and audio arrive. Still no build step, still GitHub Pages.

## What this build implements
Day 1 loop only. Later interiors and the older story chain are still in the code, but A. Schwab, 266 Lofts, the church basement, and the distillery are gated until Day 2 so Day 1 stays clean.

- New Game starts in the hideout bed at 06:00, Day 1.
- Tutorial prompts: move, check the kitchen (take food and water, eat or drink), find the dead flashlight, then Miss Odessa knocks.
- Blues City General Store has food, water, and a working flashlight, and no enemies.
- Around 18:00 on Day 1, a "home before dark" warning appears.
- Sleeping in the bed is allowed after 18:00, or once the Day 1 store flashlight is found. Sleep fades to 06:00 the next day and saves to localStorage: stats, inventory, stash, day, story flags, and position (hideout).
- The start screen offers Continue when a save exists, and New Game.

## Survival stats

| Stat | Behavior |
|---|---|
| Health | Drops when hunger or thirst is empty, or when a threat hits you. Med packs restore it. At 0, you lose. |
| Hunger | Drains over game hours. Empty hunger damages health. |
| Thirst | Drains faster than hunger. |
| Stamina | Drains while sprinting. |
| Flashlight battery | Drains while the light is on. |

## Roadmap
1. **Day 1 loop (this build).** Hideout at Gayoso House Apartments, opening tutorial, Blues City General Store scavenging, return home, sleep and save, Continue / New Game.
2. **Days 2–4.** A. Schwab and Dre's crank radio, Reyes broadcast about Beale Street Landing, 266 Lofts looters and Junie's map, Marcus at the hideout.
3. **Days 5–6.** Church basement keys, then the night raid on the hideout. Odessa is hurt.
4. **Day 7 and Day 8.** Distillery arena and boss, Reyes and guardsmen from the river, boat ending at Beale Street Landing, lesser ending if the story is unfinished.
5. **Art and audio pass.** Mixamo/Quaternius characters, Kenney/Quaternius props, licensed Freesound audio, and the move to `index.html` plus `assets/`.
