# Dive worlds: what anime and manhwa teach us about worlds, levels and progression

*Written Dec 11, 2026 for Issac's ask: "we need the VR part of the game to pull on anime and manhwas to build the dive
worlds and levels." Companion tool: `/workspace/shared-tools/dive_worlds/` (`dive-gen`). Demo:
`/workspace/college-hacker-game/tools/dive_worlds_demo/`.*

## How to read this
- **Patterns, not property.** We study how these stories *structure* their worlds. We take shapes (floors, gates, ranks,
  tests, scenario windows, keyword gates). We never take names, characters, monsters, places, logos, art or text. The
  tool has a ban list, and tests fail if any of those names appear in game data or LLM output.
- **Our canon wins.** The design doc says a Dive always has a log-out button, nobody dies (avatars "de-res" and reload at
  the lobby), nothing is grim, and hacking is fiction on made-up systems. Where a source is deadly or trapping, we keep
  the *tension* and drop the harm.
- **Sources.** Each source was checked on Dec 11, 2026. Wikipedia pages returned HTTP 200. Fandom wiki pages block
  plain curl, so they were read through a fetch tool. Fandom wikis are fan-written, so treat them as good summaries,
  not as official text.

## The short version (what we're stealing, in one line each)
| Source | The pattern | How it shows up in `dive-gen` |
|---|---|---|
| Sword Art Online | A tower of stacked **floors**. Each has towns, wild areas and a labyrinth, and the **only stair up is past the floor boss's room**. Unlocked town gates link to each other. | `floors[]`; room 0 is a **safe town** (no combat, waypoint save); the **boss gate** is the deepest room; `stair_to` points at the next floor's safe town. |
| Solo Leveling | **Gates** ranked **E to S** by the energy they give off. A gate stays open until its boss falls; ignore it and you get a **dungeon break**. **Red gates** (B rank and up only) seal the way out, can hold a whole biome, and run time faster inside. | `rank` E→S drives everything; `red_gate` (B+ only) seals floor exits, runs the Dive clock 4x and **keeps log-out**; `overflow` = our harmless dungeon break into a real Harbor End spot. |
| Tower of God | You climb floor by floor only by **passing tests** of strength, dexterity and wit. Each floor has a place where people live, a place where they're tested, and a network between. | **Trials** and **puzzles** award **sigils**; the boss gate opens only while you hold every sigil on the floor. Trial kinds cover strength (waves), dexterity (parkour bells, no-hit runs) and wit (plates, beams, glyphs). |
| Omniscient Reader's Viewpoint | **Scenario windows** with a fixed shape: name, category (main, sub, hidden, bounty), difficulty, clear conditions, time limit, reward, failure. **Constellations** watch and sponsor, and can post **bounties**. | Every floor opens with a full **scenario window** message. Three original **Watchers** cheer you on, and hidden rooms carry a Watcher **bounty**. Failure text is always "logged out to the lobby", never death. |
| Log Horizon | A big **adventurer city** that's a safe zone: fighting isn't allowed inside, and it's the hub for guilds, trade and crafting. It looks like old concrete grown over with green. | Safe towns are hubs with services (`waypoint_save`, `vendor`, `repair_bench`, `party_board`, `log_out_pad`). The data forest theme borrows the overgrown-ruin look in general terms. |
| The Gamer | Real life turns into a game: a dialogue box appears, stats go up with training, and a **protected space** works as a **shadow of the real world** where powers can be used freely. Some spaces hold monsters, some are empty. | The **corrupted campus mirror** theme is Harbor State College reflected wrong, a shadow copy of a real place. Stats and level-ups fit our `levelup` message style. |
| Overlord | The player-built **guild base**: a tomb dungeon with many **themed floors** (grave, lake, glacier, jungle, lava, ...), each with its own guardian, and a throne at the bottom. | Each floor gets its own name, a **floor guardian** boss and phases. Themes give each world one look; floors vary the mood. |
| .hack | **Root towns** with no combat. A town gate takes you to a field or dungeon built from **three keywords**, and each keyword changes things like the field type, monster level and population. | **Keyword mode**: `--keywords rusted,boiling,giant`. Slot 1 sets the field/theme, slot 2 sets level, population and light, and slot 3 adds a twist rule. Any word works (unknown words are hashed onto an entry), and the same code always opens the same world. |
| Shangri-La Frontier | A full-dive game with normal monsters, **area bosses** between towns, and a few **unique monsters** you can't beat until you trigger a hidden **unique scenario**. Beating one moves the whole world's story. **Hidden areas** sit off the main path. | Hidden rooms with a **discover condition** ("return here at in-game night", "follow the glitching sign"). Bosses have mechanics, not just HP. A room the player has to *figure out* how to enter matters more than a bigger number. |
| Mushoku Tensei | A seven-floor **labyrinth** joined by **teleport circles**, full of teleport traps. The last room on one floor has three fake circles, and the real way down is a **hidden stair**. A **guide book** from earlier explorers makes the early floors easy. The party splits into an exploring team and a **support team** waiting outside. | Code locks open the door toward the boss, and some floors offer more than one path. The **support team** idea matches our "one friend at the pod, one inside" beat from the Sightline doc. A guide-book item that reveals the floor map is a natural future loot item. |
| Visual language | **Speed lines** show movement direction and are common in action anime. **Webtoons scroll vertically**, so new panels come into view one at a time. Game-style fiction made **status screens and level-up pop-ups** familiar. | `intro_panels` and `cutscenes.world_clear`: panel scripts with a shot (`impact_frame`, `extreme_closeup_eyes`, `vertical_reveal_scroll`, ...), effects (`speed_lines_radial`, `screen_tone`, `glow_rim`, ...), a caption, an SFX word, a hold time and a scroll distance. The system-window styles are `window`, `warning`, `scenario`, `watcher` and `levelup`. |

## Reusable patterns, spelled out

### 1. Room archetypes (every floor is built from these)
| Archetype | What the player does | Why it exists | Rule in the generator |
|---|---|---|---|
| Safe town | Rest, trade, save, form a party, log out | A breath between fights (SAO towns, .hack root towns, Log Horizon's city) | Exactly one per floor, always room 0, never has enemies |
| Trial | A skill test: race, waves, no-hit run, escort, rooftop bells | Floor tests | Grants a **sigil** |
| Puzzle | Plates in order, mirrors and beams, glyph memory, scales | The "wit" part of a test | Grants a **sigil** |
| Code lock | Write a tiny program at a terminal | **Our** hook: CampusOS hacking skills become Dive keys | On the main path it opens the door toward the boss. Off the path it opens a sigil cache. The examples are checked against a reference solution. |
| Mob arena | Clear waves, hold a point, tag elites | Pacing and loot | Enemies drop as **de-res** |
| Boss gate | Fight the floor guardian with 1 to 4 phases | Boss room, stair beyond | Deepest dead end; opens only with **every** floor sigil |
| Hidden room | Find the way in, then open the cache | Hidden areas and scenarios | Reached by a hidden passage; carries a discover condition, better loot, a carry-back cosmetic and a Watcher bounty |

### 2. Ranks (E→S)
One rank sets the whole world's size and danger, the same way gate and hunter ranks work. In `dive-gen`, rank sets the
floor count (E 1 to S 5), grid size, rooms per floor, enemy level band, boss phases, loot odds, the chance of a red gate
(B 15%, A 25%, S 35%; never below B) and the overflow timer (C 7 days down to S 3 days). Keyword mode adds up three
level deltas to get the rank, so `quiet` words make easy gates and `boiling` words make hard ones.

### 3. Boss-gate rules
- The boss room is the **deepest dead end** of the floor's room tree, so you always cross the floor to reach it.
- The gate opens **only while you hold every sigil** on that floor (trials, puzzles and off-path code caches give them).
- The stair to the next floor is **beyond** the boss room. The last floor's stair goes to `exit:lobby`.
- A **code-locked door** sits on the main path before the boss, but never on the boss's own doorway, so the two gates
  stay separate beats.
- A **red gate** seals the floor's exits until the guardian falls. **Log-out always works** (that's our canon, not the source's).
- The validator walks each floor like a player (open paths, solve locks you can reach, collect sigils, try the gate). If
  the boss can't be reached, or any room can't be reached, that's an error.

### 4. System-message UI (the "neon window" layer)
- **Window** (glass panel with a chime): `[System] Safe zone: Lantern Square. Combat is disabled.`
- **Warning** (red double frame with an alarm): `[Warning] Floor Guardian detected: The Proctor Eternal (Lv 57).`
- **Scenario** (tall bracketed panel), always the same shape:
  `[Main Scenario 1 has arrived] / < Scenario 1: Floor 1: ... > / Category / Difficulty / Clear conditions / Time limit / Reward / Failure`
- **Watcher** (chat bubble with a whisper): `[The Watcher 'Patron of Late Buses' likes your style.]`
- **Level-up** (gold burst): `[System] Floor 2 cleared! The stair is open.`
- Each message has a `trigger` (`on_enter_room:f1.r03`, `on_boss_phase:f1.r09:2`, ...) and a colour from the theme's
  palette, so the UI can just play the script.
- Visual rules for the UI team: a dark glass panel with a 1 to 3 px neon border and a soft outer glow; bracketed titles;
  monospace for scenario windows; the warning colour only for warnings; keep text to one or two short lines except for
  scenario windows.

### 5. Tone palettes (one per theme, plus room overrides)
| Theme | Tone | Look | Light preset |
|---|---|---|---|
| Cyber ruin | Rust & Signal | Copper sky, cable vines, cyan UI | `copper_dusk` |
| Floating archipelago | Sky Glass | Blue sky, cream horizon, white and cyan light bridges | `high_noon_sky` |
| Tower floor | Marble & Test | Marble halls, gold trim, violet night | `golden_hall` |
| Corrupted campus mirror | Inverted Harbor | Harbor State reflected wrong: magenta and mint, the bell tower counting backwards | `mirror_night` |
| Neon night market | Lantern Neon | Paper lanterns, pink and gold neon, steam | `neon_midnight` |
| Data forest | Moss Code | Trees made of text, firefly cursors, lime and cyan | `firefly_dusk` |

Room overrides: safe towns get **warmer** light, boss rooms are **darker with a rim of glow**, hidden rooms are **dim**
and a red gate floor turns **red**. Each preset is Godot `WorldEnvironment`-ready (sun colour, energy and pitch, ambient,
fog, glow, tonemap and exposure).

### 6. Keyword gates (.hack pattern, our words)
Three words make a world: field + mood + twist. For example, `rusted . boiling . giant` gives a cyber ruin at rank A
with more enemies, tank-heavy packs and a giant boss with an extra phase. `mirrored . restless . clock` gives a campus
mirror with timed floors. This works great as a **phone or PC mini-game**: a CampusOS "gate code" app where students
trade codes, which ties straight into the town's social life.

### 7. Manhwa cutscene language (boss intros and world clears)
- **Vertical reveal:** the camera scrolls down one panel at a time (webtoon pacing).
- A normal beat runs **establishing → close-up of the eyes → low-angle hero shot → impact frame → face-off split**.
- **Speed lines** (radial for impact, parallel for rushes), **screen tone** for mood, a **glow rim** on silhouettes,
  and a quick **chibi beat** for comic relief in the world-clear scene ("the last train!").
- Each panel is data: `{shot, fx[], caption, sfx, hold_s, scroll_px, colors}`. Gamer Grok can play these with the
  SubViewport panel and pan/zoom approach already in `docs/research/manhwa_webtoon_backgrounds_cutscenes.md`.

## Guardrails (what we deliberately leave out)
- No trapped players, no "die in the game, die for real", no hospitals. **Log-out always works**, and a defeat means you
  de-res and reload at the floor's safe town with unbanked loot dropped.
- No names, monster names, place names, skill names or UI text from any source. The tool's `originality.py` ban list
  covers the main names from all ten works, and tests run it over the data tables, generated worlds and LLM output.
- No copied art or screenshots. All map art is drawn by code, and world_build uses only its own placeholder shapes.
- Hacking stays fiction: code locks are tiny teaching programs graded like CampusOS labs, on made-up hosts.

## What couldn't be verified this pass
- The exact in-story wording of rules was read from summaries (Wikipedia and fan wikis), not from the books or episodes.
  None of our data depends on exact wording, only on the general shapes above.
- The Tower of God fan wiki's "test" page wasn't at the address tried (404), so the floor-test pattern rests on the
  Wikipedia summary.
- No official publisher pages were used for the specific mechanics.

## Works cited (accessed Dec 11, 2026, Pacific Time)
- "Sword Art Online." Wikipedia, https://en.wikipedia.org/wiki/Sword_Art_Online (HTTP 200).
- "Aincrad." Sword Art Online Wiki (Fandom), https://swordartonline.fandom.com/wiki/Aincrad (read via fetch).
- "Solo Leveling." Wikipedia, https://en.wikipedia.org/wiki/Solo_Leveling (HTTP 200).
- "Gates." Solo Leveling Wiki (Fandom), https://solo-leveling.fandom.com/wiki/Gate (read via fetch).
- "Tower of God." Wikipedia, https://en.wikipedia.org/wiki/Tower_of_God (HTTP 200).
- "Omniscient Reader's Viewpoint." Wikipedia, https://en.wikipedia.org/wiki/Omniscient_Reader%27s_Viewpoint (HTTP 200).
- "Scenario." Omniscient Reader's Viewpoint Wiki (Fandom), https://omniscient-readers-viewpoint.fandom.com/wiki/Scenario (read via fetch).
- "Log Horizon." Wikipedia, https://en.wikipedia.org/wiki/Log_Horizon (HTTP 200).
- "Akiba." Log Horizon Wiki (Fandom), https://log-horizon.fandom.com/wiki/Akiba (read via fetch).
- "The Gamer." Wikipedia, https://en.wikipedia.org/wiki/The_Gamer (HTTP 200).
- "Protected Space." The Gamer Wiki (Fandom), https://the-gamer.fandom.com/wiki/Protected_Space (read via fetch).
- "Overlord (novel series)." Wikipedia, https://en.wikipedia.org/wiki/Overlord_(novel_series) (HTTP 200).
- "Great Tomb of Nazarick." Overlord Wiki (Fandom), https://overlordmaruyama.fandom.com/wiki/Great_Tomb_of_Nazarick (read via fetch).
- ".hack (video game series)." Wikipedia, https://en.wikipedia.org/wiki/.hack_(video_game_series) (HTTP 200).
- "Chaos Gate." .hack//Wiki (Fandom), https://dothack.fandom.com/wiki/Chaos_Gate (read via fetch).
- "Shangri-La Frontier." Wikipedia, https://en.wikipedia.org/wiki/Shangri-La_Frontier (HTTP 200).
- "Seven Colossi." Shangri-La Frontier Wiki (Fandom), https://shangrila-frontier.fandom.com/wiki/Seven_Colossi (read via fetch).
- "Monsters." Shangri-La Frontier Wiki (Fandom), https://shangrila-frontier.fandom.com/wiki/Monsters (search result summary only).
- "Mushoku Tensei." Wikipedia, https://en.wikipedia.org/wiki/Mushoku_Tensei (HTTP 200).
- "Teleportation Labyrinth." Mushoku Tensei Wiki (Fandom), https://mushokutensei.fandom.com/wiki/Teleportation_Labyrinth (read via fetch).
- "Manga iconography." Wikipedia, https://en.wikipedia.org/wiki/Manga_iconography (HTTP 200; speed lines).
- "Motion lines." Wikipedia, https://en.wikipedia.org/wiki/Motion_lines (HTTP 200).
- "Webtoon." Wikipedia, https://en.wikipedia.org/wiki/Webtoon (HTTP 200; vertical scrolling).
- "LitRPG." Wikipedia, https://en.wikipedia.org/wiki/LitRPG (HTTP 200; status screens and level-up notifications).
- In-house: `docs/research/real_vs_vr_world_reference.md` (Sightline, the log-out and no-death rules),
  `docs/research/manhwa_webtoon_backgrounds_cutscenes.md` (panel pipeline in Godot), and
  `docs/designs/white-hat-black-tricks-design-doc.md` ("The Real World and the Dive Worlds", "Dive mode").
