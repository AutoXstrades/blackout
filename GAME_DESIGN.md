# Blackout — Game Design

Single-player browser survival prototype. Downtown Memphis, grid down. Third-person, desktop and mobile, one HTML file (Three.js r128).

## Core survival loop

1. **Scavenge by day.** Move block by block through downtown. Pick up canned food, bottled water, first aid, and batteries. Find a working flashlight early — you start with a dead one.
2. **Manage the body.** Hunger, thirst, and stamina drain as time passes and as you sprint. Eat, drink, and use meds from the inventory (E / USE when nothing is nearby and a stat is low).
3. **Survive the night.** From 20:00 to 06:00 the streets go dark. Streetlights are dead, windows are dark, and the flashlight is the only real light. Looters and stray dogs come out, and there are more of them each night.
4. **Follow the story.** Key finds — a working radio, a city map, a med kit stash — unlock NPCs and move the objective toward the signal at the Pyramid.
5. **Last seven days.** Survive until the morning of Day 8, when relief boats reach the river landing.

## Survival stats

| Stat | Behavior |
|---|---|
| Health | Drops when hunger or thirst is empty, or when a threat hits you. First aid restores it. At 0, you lose. |
| Hunger | Drains slowly over game hours. Empty hunger damages health. |
| Thirst | Drains faster than hunger. Empty thirst damages health faster. |
| Stamina | Drains while sprinting, regenerates when not sprinting. No sprint at 0. |
| Flashlight battery | Drains while the light is on (about 4 real minutes per full charge). Batteries restore it. |

## Day-night cycle

- Time is compressed: `REAL_SECONDS_PER_GAME_HOUR = 1200` (about 20 real minutes per in-game hour). One full day is about 8 real hours, so a 7-day run is long by design; **T** cycles a debug time scale (x1, x30, x120, x600) for testing.
- The game starts Day 1 at 07:00.
- **Night (20:00–06:00) is the danger window.** Ambient light drops very low, fog closes in, and threats spawn: 3 on night 1, increasing by one each night up to 9.
- Threats wander, then chase when the player is close. A lit flashlight makes them notice you from farther away. Contact deals damage.
- Audio cues are procedural (WebAudio): footsteps, distant barks and shouts, and a heartbeat when a threat is near.
- At dawn, threats despawn.

## Planned threat types

| Threat | Prototype | Later |
|---|---|---|
| Looters | Simple chasers at night, melee contact damage | Groups, patrol routes, daylight shakedowns, trading |
| Stray dogs | Faster chasers, shorter aggro, bark cues | Packs that flank, noise attraction |
| Desperate survivors | Not yet | Beg, trade, or turn hostile depending on your supplies |
| Environmental | Darkness, hunger, thirst | Weather, fires, collapsed streets, contaminated water |

## Story premise

Three nights ago the lights went out across the Mid-South and never came back. It was not a storm. A coordinated cyberattack broke into grid-control systems, and when an MLGW substation on the river side tried to switch load around the fault, it failed and the cascade took downtown Memphis with it. The truth comes out in pieces: a looping broadcast on 91.1 FM, a looter whose cousin works an MLGW line crew, and a retired trolley driver who knows the riverfront. A relief crew is staging at the Pyramid and broadcasting that boats will come at the end of the week. Reaching them is the reason to push deeper into the city, beyond the seven-day clock.

## Story beats

1. **Day 1, Main Street.** Miss Odessa points you to a working flashlight and mentions a voice on the radio out by the Pyramid.
2. **The radio.** On the stalled trolley on Main St. The broadcast says relief is staging at the Pyramid, and that this "was not weather."
3. **Dre.** Appears after you find the radio. He passes on what his cousin on an MLGW line crew said: someone got into the control system, then a substation tripped.
4. **The map.** Visitor kiosk on Beale St. A red cross marks the clinic's med stash on the south side. Junie appears nearby and asks you to bring it back for her injured brother.
5. **The med kit stash.** South side. Taking it brings Mr. Marcus, the trolley driver, out by the trolley on Main.
6. **Mr. Marcus.** Explains the cause plainly: a coordinated cyber intrusion, then a failed switching operation at the river-side substation. He points you west through the riverfront park and north along the bank to the Pyramid.
7. **Sgt. Reyes at the Pyramid.** Confirms the attack and tells you to hold out until the seventh day turns.
8. **Day 8.** Boats arrive. The ending text notes whether you reached the Pyramid.

The key items gate the chain: the radio brings in Dre, the map brings in Junie, and the stash brings in Marcus, who sends you to the Pyramid.

## NPC encounters

| Name | Role | Trigger | Purpose |
|---|---|---|---|
| Miss Odessa | Survivor, guide figure | Present from the start, on the corner near spawn | Sets the tone, points to the flashlight and the radio |
| Dre | Looter (talks, not hostile by day) | Finding the working radio | First hint that the blackout was an attack; warns about nights past Beale |
| Junie | Survivor | Finding the city map | Sends you to the med kit stash; ties the stash to helping others |
| Mr. Marcus | Guide, retired Main St trolley driver | Finding the med kit stash; waits by the trolley on Main | Explains why the grid went down and gives directions to the Pyramid |
| Sgt. Reyes | Relief crew | Reaching the riverbank near the Pyramid after Marcus's directions | Confirms the cause and the rescue timeline |

Night looters and stray dogs are threats, not dialogue NPCs.

## Roadmap: prototype to vertical slice

1. **Prototype (this build).** Street grid, third-person controller for desktop and touch, survival stats, scavenging, day/night with blackout lighting, night threats, story chain, 7-day win/lose.
2. **Feel and readability.** Better character models and animation, camera collision polish, landmark signage that reads at a distance, a minimap or objective marker, save/load in localStorage.
3. **Survival depth.** Interiors you can enter and shelter in, crafting (batteries, bandages), noise and stealth, weather, injuries.
4. **Threats and encounters.** Looter groups, dog packs, daytime encounters, trading, simple combat or evasion choices, faction reputation.
5. **Vertical slice.** One polished district of downtown Memphis covering Days 1–3 with the full story chain, final art and audio pass, tuned pacing, and mobile performance targets.
