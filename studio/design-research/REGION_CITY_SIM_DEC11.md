# Growing the region: city-builder + Sims + small-town research for Harbor End

*Written Dec 11, 2026 for Issac's ask: "have some creative agents go and live in the city and make it bigger and run
like a real city, like City Skylines plus The Sims ... while others build the topology and rivers and streams ... a
few different cities ... little side towns like gas station town ... look up Omak and small towns, or in GTA 5 how
the small outskirts acted as peripheral systems to the main town and city ... a big city area, a college campus, a
residential district." Companion tool: `/workspace/shared-tools/region_sim/` (`region-sim`). Godot demo:
`/workspace/college-hacker-game/tools/region_sim_demo/`. Handoff: `studio/handoff/gamer-grok/region_sim/note.md`.*

## How to read this
- **Patterns, not property.** We borrow how these games and places *work* (zoning rules, needs, resource chains,
  how a small town hangs off a highway). No names, maps, art or text from any game. Town names are ours.
- **Our canon wins.** `region_map.md` already says: Spirewater is the big city up the Alder River, Harbor End is the
  college town at the river mouth, Gantry Ridge is the junction town, Saltgrass Landing is the river hamlet. The tool
  keeps those. It adds two **placeholder** names that need Issac's OK: **Coldwater Bend** (the Omak-style town) and
  **Hemlock Hollow** (a logging town). Faction names are placeholders too.
- **Sources.** Checked Dec 11, 2026. Wikipedia, HistoryLink, grandtheftwiki.com, arXiv, GitHub, Islands.com and the Paradox wiki
  returned HTTP 200 to curl. Fandom pages (Stronghold, GTA) and the ACM paper page returned **403 to curl**; they were
  confirmed through web search results instead. Fan wikis are fan-written: good summaries, not official text.

## The short version
| Source | The pattern | How it shows up in `region-sim` |
|---|---|---|
| Cities: Skylines | You draw roads; you can only **zone along roads**; zones are Residential / Commercial / Industrial / Office; a **demand (RCI) bar** says what the city wants; buildings level up; **road hierarchy** (highway → arterial → collector → local) keeps traffic flowing. Highways don't get zoning. | Zoning only within one cell of a street or arterial, never along a highway. Each day every town computes RCI-style demand; the town's `mayor` agent zones the block with the best demand × suitability. Density levels 1–3. `road_engineer` upgrades congested streets to arterials. |
| The Sims | Sims have **needs** that decay (hunger, energy, fun, social...). Objects **advertise** how much they'd fix each need; a Sim scores the offers (weighted by how low the need is and how far away) and picks among the best few, so behaviour looks alive without a script. | Every resident has needs (hunger, energy, fun, social, money, comfort). Zones advertise gains (diner = hunger, park = fun, campus = knowledge/social...). Residents pick among the **top 3 offers** with a seeded random pick, then walk/drive there, which loads the roads. |
| Stronghold | A **stockpile** of raw goods (wood, stone, iron, food); production chains; buildings cost resources; **popularity** (food, taxes, fear, religion, ale) decides whether peasants arrive or leave. | One shared market stockpile: wood, stone, food, goods, fuel, knowledge. Building costs wood + stone. Each town's popularity (needs met, jobs, crowding) drives arrivals and departures. Logging depletes the forest. |
| GTA V: Blaine County | The countryside north of the big city is its **own world**: Sandy Shores (desert trailer town by a dry lake, rough, meth-lab feel), Paleto Bay (quiet logging/fishing town far north, one main road), Grapeseed (farms). They're joined to the city by one or two highways (Route 68, Senora Freeway, Great Ocean Highway). Different economy, different faction, different mood, and you **feel the drive** between them. | 2–4 **satellite towns**, each with its own `economy`, `faction`, `mood` and `links`. `highway_dept` ties each one back to the cores with named routes (Route 9, 10, ...). The report lists drive minutes between them. |
| Omak, WA | A small town on the **Okanogan River**, strung along **US 97** (a highway strip of gas, motels, fast food) with one older **Main Street** downtown, a bridge, and the **rodeo grounds** by the river (the Omak Stampede and its Suicide Race). Farms, orchards and the river shape it. | `river_highway_town` (placeholder name **Coldwater Bend**): sits on a river far from the cores, `main_street` / `strip` layouts, `roadside`, `farm` and `rodeo` zones. |
| Crossroads / gas-station towns (Breezewood PA, Zion Crossroads VA) | A town that exists **because two highways meet**: a "town of motels", gas stations and diners at an interchange; travellers are the economy. | `crossroads` (**Gantry Ridge**): placed inland and dry between the cores, `strip` layout, `roadside` (fuel, diner, motel) + truck-stop industry, and the region's interstate to the outside world. |
| Procedural terrain | **Hydraulic erosion** with water droplets (Beyer's thesis; erodr), **Priority-Flood** to fill pits and find lakes (Barnes 2014), **D8 flow directions + flow accumulation**, then carve streams/rivers where enough water gathers, forced to run downhill. | Terrain agents in order: `ridge_shaper` → `rain_eroder` → `lake_keeper` → `river_carver` → `forest_warden`. Checks: every river runs downhill and reaches an outlet; some reach the sea. |

## Design notes for White Hat, Black Tricks
1. **Two cores, several satellites.** Harbor End (college, harbor, the player's home) and Spirewater (the big job
   market) are the cores. Satellites are short drives out, each with a reason to visit: Gantry Ridge (fuel, diners,
   the interstate), Coldwater Bend (river, rodeo weekend, farms), Hemlock Hollow (timber, quiet, woods), Saltgrass
   Landing (fish, docks). That's the GTA V feel: the city is the centre, the outskirts are their own little worlds.
2. **Districts inside a core.** Harbor End: campus, residential, harbor, commercial, a park; Spirewater: downtown,
   industrial, commercial, residential rings. That gives Issac's "big city area, college campus, residential
   district" without hand-placing them.
3. **Agents with jobs.** Terrain agents act once (day 0). City agents (site scouts, highway department, street
   layout, one mayor per town, road engineer) act every day. Any of them can be a rule bot or an LLM (Grok etc.);
   every decision is logged with a reason, so you can read *why* the city grew the way it did.
4. **Residents create demand.** People need homes, jobs and things to do. When a town has more workers than jobs,
   commercial/industrial demand rises; when it has jobs but no homes, residential demand rises. That's the Cities:
   Skylines loop driven by Sims-style people.
5. **Scale.** The default map is 160 × 160 cells of 32 m (about 5 km square). That's a game-sized region (GTA V's
   map is roughly 8 × 13 km for comparison). `--size 256` makes a bigger one.

## Sources (checked Dec 11, 2026)
- Cities: Skylines roads and zoning: <https://skylines.paradoxwikis.com/Roads>, <https://skylines.paradoxwikis.com/Zoning>
- Road hierarchy explained (Czardus, YouTube): <https://www.youtube.com/watch?v=WhtN_DiK1sk>
- The Sims' needs/advertisement AI (Game Maker's Toolkit): <https://gmtk.substack.com/p/the-genius-ai-behind-the-sims>
- Stronghold (2001): <https://en.wikipedia.org/wiki/Stronghold_(2001_video_game)>; fan wiki on food and resources:
  <https://stronghold.fandom.com/wiki/Food> and <https://stronghold.fandom.com/wiki/Resources> (403 to curl, seen via search)
- GTA V countryside: <https://www.grandtheftwiki.com/Blaine_County>, <https://www.grandtheftwiki.com/Sandy_Shores>,
  <https://www.grandtheftwiki.com/Paleto_Bay>, <https://www.grandtheftwiki.com/Route_68>; Fandom copies
  (<https://gta.fandom.com/wiki/Blaine_County>) gave 403 to curl.
- Omak: <https://en.wikipedia.org/wiki/Omak,_Washington>, <https://www.historylink.org/File/21300>,
  <https://www.omakstampede.org/>, <https://omakvisitorcenter.org/>, <https://en.wikipedia.org/wiki/U.S._Route_97_in_Washington>
- Crossroads towns: <https://en.wikipedia.org/wiki/Breezewood,_Pennsylvania>, <https://www.islands.com/2200939/breezewood-between-pittsburgh-philadelphia-pennsylvania-town-motels-dripping-americana-charm/>,
  <https://en.wikipedia.org/wiki/Zion_Crossroads,_Virginia>
- Terrain: Priority-Flood (Barnes, Lehman, Mulla 2014) <https://arxiv.org/abs/1511.04463>; droplet erosion (Beyer
  2015) implementation <https://github.com/henrikglass/erodr>; erosion survey <https://arxiv.org/html/2210.14496v1>;
  "Terrain generation using procedural models based on hydrology" (Génevaux et al., SIGGRAPH 2013)
  <https://dl.acm.org/doi/10.1145/2461912.2461996> (403 to curl, seen via search).

## Next steps (ideas, not done)
- Gamer Grok: load a region into Godot as the drive-out map (demo shows the pattern).
- Peyton: name the factions and decide whether Coldwater Bend / Hemlock Hollow keep those names.
- MELON DIABLO: a mood/music cue per town (each settlement already has a `mood` field).
- Later: day/night traffic, bus lines between towns, events (rodeo weekend in Coldwater Bend fills the highway).
