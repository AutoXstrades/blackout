# Blackout — Game Design

Single-player browser survival prototype. Downtown Memphis, grid down. Third-person, desktop and mobile, one HTML file (Three.js r128).

Play: https://autoxstrades.github.io/blackout/

## Core survival loop

1. **Scavenge by day.** Start on the Beale Street pedestrian mall. Pick up canned food, bottled water, med packs, batteries, and weapons. Find the working flashlight on Beale first.
2. **Manage the body.** Hunger, thirst, and stamina drain as time passes and as you sprint. Eat, drink, and use meds from the inventory (E / USE when nothing is nearby and a stat is low).
3. **Enter buildings.** Marked doorways on real downtown buildings fade into hand-built interiors. Early rooms are quiet scavenging. Later rooms are guarded. The last is a gang fight.
4. **Survive the night.** From 20:00 to 06:00 the streets go near-black. Looters and stray dogs come out, and there are more of them each night. The flashlight helps you see and also draws attention.
5. **Follow the story.** A working radio, a guarded med stash, and a ring of keys each unlock the next interior and bring someone out to talk.
6. **Reach the river, or last seven days.** Clear the gang at Old Dominick's Distillery and board the relief boats, or survive until the morning of Day 8.

## Survival stats

| Stat | Behavior |
|---|---|
| Health | Drops when hunger or thirst is empty, or when a threat hits you. Med packs restore it. At 0, you lose. |
| Hunger | Drains slowly over game hours. Empty hunger damages health. |
| Thirst | Drains faster than hunger. Empty thirst damages health faster. |
| Stamina | Drains while sprinting, regenerates when not sprinting. No sprint at 0. |
| Flashlight battery | Drains while the light is on. Batteries restore it. |

Inventory tracks food, water, meds, batteries, weapons, and pistol ammo.

## Day-night cycle

- `REAL_SECONDS_PER_GAME_HOUR = 1200` (about 20 real minutes per in-game hour). One full day is about 8 real hours, so a 7-day run is long by design. **T** cycles a debug time scale (x1, x30, x120, x600).
- The game starts Day 1 at 07:00.
- Daylight is a dim, cool directional light. It falls toward near-black at night, with fog closing in.
- **Night (20:00–06:00)** spawns street threats: 3 on night 1, increasing by one each night, up to 8. They wander, then chase when close. A lit flashlight makes them notice you from farther away.
- At dawn, street threats despawn.
- Interiors keep a dim warm lamp so they stay readable during the blackout.

## Camera

Third-person, behind and above the shoulder. Free-look orbits the camera without turning the player: hold right mouse or **C** on desktop, or use the **LOOK** toggle or a two-finger drag on mobile. Releasing free-look eases the offset back.

## Combat and escalation

Attack with **F**, **J**, or click (**ATTACK** on mobile). Hits check distance and facing, not line of sight. **Q** / **WPN** cycles fists, pipe, bat, and pistol. The pistol uses limited ammo.

| Stage | Where | Resistance | Loot |
|---|---|---|---|
| Scavenge | Blues City General Store, A. Schwab | None | Food, water, batteries, meds, pipe, bat, the working radio |
| Guarded | 266 Lofts apartment, church bookstore basement | Patrol, chase, melee | Med stash, pistol, ammo, keys. Story loot stays put until the guards are down. |
| Boss | Old Dominick's Distillery | Four gang members and a tougher leader, with crates, barrels, and cars as cover | Ammo, meds, food. Clearing the leader opens the river road. |

Weapons and med packs can also drop from downed enemies.

## Interiors

Doorways sit just outside real OSM footprints. Walking in fades to black and loads a mini-scene placed far from the city. The exit door fades you back to the street. You cannot walk out through the exit gap; leave with E / USE.

| Interior | Real building | OSM id | Enemies | Loot |
|---|---|---|---|---|
| Convenience store | Blues City General Store, Beale | `w377310102` | None | Food, water, batteries, pipe, meds |
| Pharmacy shelves | A. Schwab, Beale (used as the pharmacy stand-in) | `w95136900` | None | Meds, water, food, bat, batteries, working radio |
| Apartment | 266 Lofts, South Front Street | `w779422854` | 2 guards | Med kit stash, pistol, ammo, food, water, meds |
| Church basement | Church of God in Christ Bookstore, East Pontotoc | `w478478772` | 3 guards | Ring of keys, food, water, meds, ammo, batteries |
| Gang warehouse | Old Dominick's Distillery, toward the river | `w779653608` | 4 gang members + boss | Ammo, meds, food |

These interiors are authored rooms, not the real floor plans.

## NPC encounters

No cutscenes. Short Memphis dialogue, triggered by proximity and story items.

| Name | Trigger | What they unlock |
|---|---|---|
| Miss Odessa | Present from the start, near spawn on Beale | Points to the flashlight, the two Beale stores, and a radio |
| Dre | Picking up the working radio in A. Schwab | Opens 266 Lofts and explains the MLGW failure |
| Mr. Marcus | Taking the med stash in 266 Lofts, after the guards are down | Opens the church bookstore basement and points to the distillery blocking the river road |
| Sgt. Reyes | The gang leader falls | Waits at the relief landing. Boarding the boat wins. |

Story chain: flashlight → scavenge the Beale stores and find the radio → apartment stash → church keys → distillery → boats.

Premise: a coordinated cyberattack hit grid-control systems, and an MLGW substation on the river side failed while switching load. Relief boats are staging on the river. The gang at Old Dominick's sits between downtown and that landing.

## Win and lose

- **Boats:** after the boss is dead, reach the relief landing west of the distillery and board.
- **Seven days:** survive until Day 8 begins.
- **Lose:** health reaches 0.

## OSM data status

Source: `map-data/`, cleaned from OpenStreetMap. © OpenStreetMap contributors.

- **245** cleaned buildings and **613** road segments.
- Bounding box: south 35.1378, west -90.0632, north 35.1450, east -90.0510. Origin 35.1414, -90.0571. Local x is meters east, z is meters south.
- Heights: 5 from a height tag, 70 from building levels, 170 defaults. Most buildings are therefore default heights.
- 121 buildings are named.
- Roads are mostly footways (348) and service roads (111), plus tertiary, secondary, primary, residential, steps, and cycleways.
- The box runs from Beale Street west to the riverbank, which is enough for the five story interiors and the boat landing.
- **Widening is not required for this slice.** All five interiors and the landing fit. Widening north toward Union Avenue and Peabody Place would add more named buildings for later interiors, at the cost of more geometry on phones. Do that when a later chapter needs those blocks, not before.

Buildings are low-poly extrusions of the footprints, merged per material, with a subtle edge overlay. Roads are dark strips. The river is a plane on the west. Collision uses footprint polygons outdoors and boxes indoors.

## What's stubbed

- Interior layouts are hand-built stand-ins, not surveyed floor plans.
- Characters are simple block figures. No animation beyond walk bob and a swing.
- Cover props block movement, but enemies do not use cover tactically.
- No save/load, minimap, or audio beyond procedural cues.
- Night streets are intentionally very dark without the flashlight.

## Roadmap: prototype to vertical slice

1. **Real city and story interiors (this build).** OSM Beale-to-river streets, third-person camera with free-look, day/night, five interiors with escalating fights, story unlocks, boats or 7-day win.
2. **Feel and readability.** Better character models, clearer street-level landmarks, an objective marker, save/load.
3. **Survival depth.** Shelter, crafting, noise, weather, injuries.
4. **Encounters.** Daytime groups, trading, enemies that use cover.
5. **Vertical slice.** One polished downtown district covering the full story chain, with an art and audio pass and a phone performance target. Widen the OSM extract north only if that slice needs Union or Peabody.
