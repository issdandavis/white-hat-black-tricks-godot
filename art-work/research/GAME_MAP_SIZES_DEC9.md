# Game map sizes: what real games measure, how long our speeds take to cross them, and what scale White Hat, Black Tricks should build

**Graphy 2, Wed Dec 9 2026 (PT).** Asked by Issac: "research game map sizes" for Godot 4.7 Forward+ on a GTX 1660 Ti 6 GB, with walk 1.5, jog 3.3, sprint 5.2 and skateboard about 7 to 9 m/s, in a town plus wooded trails.

**Builds on:** `WORLD_ART_SKATE_TRAILS_DEC9.md` (KCD compression, Issaquah, the 2×2 / 3×3 / 4×4 options in its §4.3) and `DETROIT_ZOMBOID_DEC5.md`. I cite them and do not repeat them. **Nothing in `godot_slice` was changed. Nothing was pushed.** No assets were downloaded, so `LICENSES.md` has nothing new.

**Chart:** `art-work/research/map_sizes_comparison.png` (built by `art-work/research/map_sizes/make_chart.py`; the speed math is in `map_sizes/traversal.py` and `traversal.json`).

**Tags:** **[V]** engine data, official/developer statement, or a real-world figure with a stated source. **[R]** a press or community measurement (named, but not from the studio). **[U]** contested or unverifiable. **[O]** my own derivation or recommendation, with the arithmetic shown.

---

## 0. The answer in ten lines

1. **Almost no studio publishes a map area.** Rockstar never gave one for GTA V (GTA Top, Nov 2026). Every km² below that is not marked [V] is a fan or press measurement, and fan numbers for the same game differ by up to 2× (GTA IV: 8.1 vs 16.1 km²; GTA V: 49.8 km² of land vs about 76 km² with sea). **Treat sizes as ±30 %.**
2. **Real engine figures I could verify:** Skyrim's grid is 119 × 94 cells of 57.6 m = **37.1 km²** (about a quarter unreachable); GTA San Andreas's engine limits are ±3,000 m = **6 × 6 km = 36 km²** including sea; Warhorse built KCD1 first at 4×4 km and cut it to 3×3 km at the same scale.
3. **Dense on-foot hubs are small:** the real district behind Kamurocho (Kabukichō) is **0.35 km²** [V]; Novigrad in The Witcher 3 is about **0.26 km²** [R]. Firewatch is about **0.65 km²** [R] and was made by **11 people** [V].
4. **Our 2×2 km kit (4 km²)** is about the size of GTA III's Liberty City (4.4 km² [R]), 6× Firewatch, and a quarter of KCD1 (16.8 km² [R]). **Our 3×3 km proposal (9 km²)** is about GTA IV (8.1 km² [R]).
5. **Size is a time budget, not a number.** Nintendo sized Breath of the Wild by walking a Kyoto map at the player's speed [V]; Playground says Fable's world is smaller than a Horizon world because you "move at the speed of a horse at most" [V]. Same idea here.
6. **Crossing 2 km edge to edge:** walk **22:13**, jog **10:06**, sprint **6:25**, board at 8 m/s **4:10**, car at 50 km/h **2:24**. **3 km:** **33:20 / 15:09 / 9:37 / 6:15 / 3:36.**
7. **Same 10 minutes buys a very different distance:** walk 0.9 km, jog 2.0 km, sprint 3.1 km, board 4.8 km, car at 50 km/h 8.3 km. That is why GTA needs 5 to 50 km² and an on-foot game does not.
8. **Our trail already doubles perceived size:** 1,341 m of trail for a 742 m straight line (**×1.81**), so the overlook is 6:46 away at a jog, not 3:45.
9. **Recommendation:** make **2×2 km the whole playable v1 world**, add a **1 km non-walkable backdrop ring**, and keep a town core of about **0.4 km²** with the densest content. Only grow to 3×3 km if the extra ring is **skate roads** (6 minutes by board is fine; 33 minutes walking is not). This **revises** my Dec 9 note (§4.3 option B of the skate/trails doc) which assumed a 2.4 m/s walk. At the real 1.5 m/s walk, 3 km is too long on foot.
10. **Godot 4.7 is not the limit.** Godot's own docs say single-precision floats are fine for on-foot open worlds up to 8192 × 8192 m around the origin (about ±8 km for third-person, about ±4 km for first-person). Our kit spans x −958 to 1090 m. No double-precision build needed.

---

## 1. Verified map sizes and footprints

All areas are land plus inland water unless noted. "Equal-area side" is the square root of the area, which is how the chart draws them.

### 1.1 Tier 1: hyper-dense on-foot hubs

| Game / place | Area | Dimensions | Tag | Notes and sources |
|---|---|---|---|---|
| **Kabukichō, Shinjuku** (the real model of Kamurocho) | **0.35 km²** | about 0.59 km equal-area side | **[V]** (real district) | Wikidata lists 0.35 km² from the Tokyo Metropolitan Government 2020 census table. The game says it is "modeled on" Kabukichō and "the feel and layout of the streets are very close" (Tokyo Mapped, Oct 2026). **The game's own area is not published.** |
| **Yakuza 0, Kamurocho** (game) | not published | end to end by running: **2:36** | **[R]** time only | Community video, Yakuza 0 map 1. Kiryu's run speed is not published, so I cannot turn 2:36 into metres. |
| **Yakuza: Like a Dragon, Ijincho** | "3 to 4 times Kamurocho, not including dungeons" | not published | **[V]** for the statement (Famitsu, via Siliconera, Sept 2019); **[O]** for any km² | If Kamurocho is near Kabukichō's 0.35 km², Ijincho would be about 1.0 to 1.4 km². That is my arithmetic, not a studio figure. |
| **Bully, Bullworth** | not published | end to end: **7:48 running**, **2:52 by bike** (Southwest to Northeast) | **[R]** times only | Community videos (How Big Is the Map). Six districts, each with one job (see `WORLD_ART_SKATE_TRAILS_DEC9.md` §2.1). |
| **Shenmue** (Yokosuka) | not published | **6:14 walking** end to end | **[R]** time only | How Big Is the Map. |
| **Fable 2** | **no single map**; no published area | not applicable | **[U]** | The Fable Wiki lists many named regions rather than one landmass. I found no area and no hub dimensions. |
| **New Fable (2027), Bowerstone** | not published | three districts (Butterfield Market, Copperbottom, Bowerminster) | **[V]** for the statements | Director Ralph Fulton: the city "became so large that the team initially considered splitting it into multiple settlements" (Beebom, 17 Nov 2026, from the Xbox 25th Anniversary Magazine). |
| **The Witcher 3: Novigrad** (city only) | **≈0.26 km²** | 0.51 km equal-area side | **[R]** | Game Size Matters (measured from a map image). A good yardstick for "a big, packed town". |
| **Batman: Arkham City** | **≈1 km²** | about 0.93 km | **[R]** | DualShockers "smallest open world games" list. |

**Reading:** the hubs people call "dense" are **0.3 to 1 km²**, where an area exists, and the crossing times we do have are short (Kamurocho 2:36 run, Shenmue 6:14 walk, Bully 7:48 run). Our town core target of 0.3 to 0.6 km² sits right on that band.

### 1.2 Tier 2: wooded trail and mid-size on-foot / horse worlds

| Game | Area | Dimensions | Tag | Notes and sources |
|---|---|---|---|---|
| **Firewatch** | **≈0.65 km²** | "about 0.5 × 0.5 miles" = 0.80 × 0.80 km | **[R]** | Video Game Cartography (June 2018). **Walk end to end: 13:39** (How Big Is the Map). Team: **11 people, 8 in-house and 3 remote** (Wikipedia). The devs designed it so the forest does not feel like "a series of corridors", yet you cannot get lost. |
| **Kingdom Come: Deliverance 1** | **≈16 to 16.8 km²** | "4 km × 4 km" in press | **[R]** | Shacknews (2018) calls it the "official player space" of 16 km²; Dexerto, ScreenRant and Radio Times repeat 16 km²; Game Size Matters measures 16.8 km². **Caution:** Warhorse's own 2012 blog says they cut a **4×4 km prototype to 3×3 km at the same scale**, so 3×3 km (9 km²) was the *early* plan, not the shipped size. |
| **Kingdom Come: Deliverance 2** | **≈21.5 km²** (two maps) | Trosky **≈7 km²** + Kuttenberg **≈14.5 km²** | **[R]** | Game Size Matters. Developers say the pair is "over twice as large" as KCD1 (Radio Times, Feb 2025) and Kuttenberg is "some 10 times larger" than Rattay. **My note:** the measured sum (21.5) is only about 1.3× the KCD1 figure, so "double" probably counts content, not km². Kuttenberg is also "condensed compared to real life" (Radio Times). |
| **Skyrim** | **37.1 km² full grid; ≈25.4 km² playable** | 119 × 94 cells of 57.6 m | **[V]** grid (engine cell size; Arqade answer by Martin Sojka); **[R]** playable | "Around a quarter of this is not playable, stuck behind invisible borders" (Arqade). Game Size Matters gives 25.4 km²; other sites quote 38.8. |
| **Project Zomboid, Build 41** | **≈255.7 million tiles** inside a 19,800 × 15,900-tile bounding region | cell = **300 × 300 tiles**, about 2,841 cells | **[R]** | Community calculation from the Map Project coordinates (r/projectzomboid, Feb 2026). **Tile size in metres is not published.** If you take the common "1 tile ≈ 1 m" planning hack, that is about 256 km², mostly empty countryside; do not use that as a design number. |
| **Project Zomboid, Build 42** | **"surface area ... doubled since B41"**, **1,400 new unique buildings**, 20,000 new tiles, 400 procedural + 75 unique basements, 3 new towns | cell reported as **256 × 256 tiles** by one fan site | **[R]** | Gameoneer (27 July 2026) relaying the developers; PZ Fans for the 256-tile cell and 78 × 63-cell bounding box. **Conflict:** 300 (B41) vs 256 (B42) tiles per cell. Not resolved; I did not find an official statement. B42 art director Ayrton Orio says the art team hired four new map artists to do it. |

**Reading:** the on-foot / horse worlds that *feel* handmade are **0.65 km² (Firewatch, 11 people) up to about 17 to 25 km² (KCD1, Skyrim, big studios)**. Our 4 km² sits in the empty middle: much bigger than the small-team benchmark, much smaller than a studio RPG.

### 1.3 Tier 3: vehicle and GTA-scale worlds

| Game | Area | Dimensions | Tag | Notes and sources |
|---|---|---|---|---|
| **GTA III, Liberty City** | **≈4.4 km²** (land 4.38) | engine limits listed as x −2300 to +1540, y −1900 to +1900 m (page marks area "?.???") | **[R]** area; **[V]** coordinates (partial) | Game Size Matters (scaled to KeWiS figure); DualShockers says 4.38 km² of land. Insider Gaming says 8.12 km²; that does not match the others (likely includes water). **[U]** |
| **GTA IV, Liberty City** | **≈8.1 km²** or **≈16.1 km²** | not published | **[R]/[U]** | Game Size Matters 8.1 km²; Insider Gaming and Game Map Size 16.14 km². I could not resolve which is land only. The chart draws 8.1 with a dashed outline. |
| **GTA San Andreas** | **≈32.6 km²** (land ≈31) | **engine limits ±3,000 m = 6 × 6 km = 36 km²** including sea | **[V]** limits (GTAMods Wiki "Unit"); **[R]** land | Other sites give 26.4 or 38.2 km². |
| **GTA V** | **≈49.8 km²** land; about **76 km²** with sea | not published | **[R]** | Rockstar said only that V is bigger than San Andreas, GTA IV and RDR combined (Game Informer, Nov 2012, as cited by GTA Top). GTAForums coordinate counts: about 76 km² total, 48 km² land. The widely repeated "49 square miles / 127 km²" is an unverified press figure (Beebom). |
| **Speed check** | GTA V Adder (a Super-class car, 29th of 68 in its class for top speed) | top speed **203.18 km/h** (56.4 m/s) | **[R]** | Broughy1322's PC testing, published on GTACars.net. A Kotaku test drove GTA V "coast to coast" in "about six minutes" (headline; the drive is in a video). |

**Why vehicle worlds are bigger (the math, [O]):** at 50 km/h (13.9 m/s) a 2 km edge takes 2:24, and at 100 km/h 1:12. GTA III's 2.1 km equal-area side takes 2:31 at 50 km/h; GTA V's 7.06 km equal-area side takes **8:28 at 50 km/h, 4:14 at 100 km/h, 2:05 at the Adder's top speed**. A car covers **4.2× a jogger's** ground and **1.7× a skater's** per second (13.9 / 3.3 and 13.9 / 8). To keep a crossing worth 3 to 8 minutes, the map has to be 5 to 50 km². Playground says the same about Fable: its world is smaller than a Horizon world because "Horizon worlds are designed to be experienced at 250 miles per hour" while Fable moves "at the speed of a horse at most", and it built "far, far more detail" per metre instead (GamingBolt, Jan 2026, quoting IGN).

### 1.4 Tier 4: our own footprints

| Our area | Size | Tag | Source |
|---|---|---|---|
| **World Graphics Kit bounds** | x −958 to 1090, z −1026 to 1022 = **2.048 × 2.048 km = 4.19 km²** | **[V]** (our file) | `art-work/world_kit/terrain/heightmap_meta.json`; 1025 × 1025 samples at 2 m |
| **Our "2×2 km" box** | **4 km²**, equal-area side 2.0 km | **[V]** | same |
| **Proposed 3×3 km valley** | **9 km²** | **[V]** (proposal) | `ART_PUNCH_LIST.md` #62 and §4.3 of the skate/trails doc |
| **True-scale valley floor** | 0.76 × 0.90 km = **0.68 km²** | **[V]** | `world_kit/note.md`: only this central part is true scale; the rest is squeezed about 4× horizontally |
| **Flat town pad** | 420 × 320 m = **0.134 km²** | **[V]** | same |
| **Harbor End greybox** | "about half a kilometre across" ≈ **0.25 km²** | **[V]** | `docs/region_map.md` |
| **Town core target** | **0.3 to 0.6 km²** (Issac's range); I recommend **about 0.4 km²** (0.63 km square) | **[O]** | sits between Novigrad (0.26) and Kabukichō (0.35) and Arkham City (≈1) |
| **Our one trail** | **1,341 m**, median grade 5.7 %, max 17 % over 30 m | **[V]** | `world_kit/note.md` |

**Scale ratios [O]:** 4 km² is **6.2×** Firewatch, **11×** real Kabukichō, **0.91×** GTA III, **0.24×** KCD1 and **0.16×** Skyrim playable. 9 km² is **1.1×** GTA IV (8.1), **0.54×** KCD1, **0.35×** Skyrim playable.

---

## 2. Traversal speed and perceived size

Formula: **time = distance ÷ speed**. Edge = straight line across the square. Diagonal = edge × 1.414. Speeds: our `player.gd` (walk 1.5, jog 3.3, sprint 5.2; board pushes to 8.5 m/s, 10.5 while running, so 7 to 9 is a fair cruise), horse 25 km/h from the Warhorse 2012 blog, cars as scenarios (50 and 100 km/h) plus the Adder's measured top speed. Full numbers: `map_sizes/traversal.json`.

| Mode | m/s | **1 km** | **2 km** | **3 km** | 3 km diagonal (4.24 km) |
|---|---|---|---|---|---|
| Walk | 1.50 | 11:07 | **22:13** | **33:20** | 47:08 |
| Jog | 3.30 | 5:03 | **10:06** | **15:09** | 21:26 |
| Sprint | 5.20 | 3:12 | **6:25** | **9:37** | 13:36 |
| Skate 7 m/s | 7.00 | 2:23 | 4:46 | 7:09 | 10:06 |
| **Skate 8 m/s** | 8.00 | 2:05 | **4:10** | **6:15** | 8:50 |
| Skate 9 m/s | 9.00 | 1:51 | 3:42 | 5:33 | 7:51 |
| Horse 25 km/h | 6.94 | 2:24 | 4:48 | 7:12 | 10:11 |
| Car 50 km/h | 13.9 | 1:12 | 2:24 | 3:36 | 5:05 |
| Car 100 km/h | 27.8 | 0:36 | 1:12 | 1:48 | 2:33 |
| Car 203 km/h (Adder top) | 56.4 | 0:18 | 0:35 | 0:53 | 1:15 |

**Same 10 minutes, how far? [O]:** walk 900 m · jog 1,980 m · sprint 3,120 m · board (8 m/s) 4,800 m · horse 4,170 m · car 50 km/h 8,330 m · car 100 km/h 16,670 m.

**How that lines up with measured crossings in real games ([R], community videos):** Kamurocho run 2:36 · Shenmue walk 6:14 · Bully run 7:48 (bike 2:52) · Firewatch walk 13:39 · GTA V speeding coast to coast about 6 min. Our 2×2 km is a **10-minute jog** (about Firewatch for a jogger, between Bully's bike and run for a skater). Our 3×3 km is a **15-minute jog**, past Firewatch and fine only on a board.

**Perceived size beats real size.** Four levers, each with a source:

1. **Winding raises time without raising km² [O].** Our trail runs 1,341 m between points 742 m apart (trailhead (−41, 161) to overlook (−414, 802)): **×1.81**. At a jog that is 6:46 instead of 3:45; walking, 14:54 instead of 8:14. Warhorse learned the same by accident: "an elevation that does not look drastic at all in the engine is in fact a gigantic hill", and "a trip on foot between them takes ten minutes" for places that look close (2012 blog, via `WORLD_ART_SKATE_TRAILS_DEC9.md` §4.1).
2. **Blocking sightlines makes distance feel bigger.** The same blog praises Red Dead Redemption for places far enough apart that "from one place you cannot see the others", split by cliffs and a river. Nintendo's BotW method is the same on purpose: destinations are hidden and revealed again as you move so players take detours (Eurogamer, Oct 2017; GAME Watch, Sept 2017).
3. **Cut the empty bands, keep the scale.** Warhorse cut a 4×4 km prototype to 3×3 km "where everything remained almost the same" because 4×4 "seemed really enormously empty". Our kit already does this (true-scale floor, compressed walls, heights ×0.45).
4. **Match the map to the slowest gait the player uses.** Nintendo decided the field size from the player's movement ability by walking Kyoto: the player's movement ability was already fixed, so they walked around with the planning staff to see what size was needed (GAME Watch, 1 Sept 2017, my translation). Playground tested Fable's hero running around Forza's Surfers Paradise and "it took an eternity to get anywhere", which made them change their metrics (GamingBolt, Jan 2026).

---

## 3. Proven density rules (what was published, and what I derived)

### 3.1 Published practice

| Rule | Evidence | Tag |
|---|---|---|
| **Decide distance, density and tempo as three separate numbers.** Nintendo's field team worked with three "senses": distance (length and area), density (counts and probability) and tempo (time and pace) (my translation). | GAME Watch (CEDEC 2017 report of Fujibayashi and Yonezu) | **[V]** (press report of the talk; Nintendo later asked for the slides to be pulled, so I rely on the text) |
| **Get density from real-world counts.** To place attractor points they used counts of things like convenience stores and postboxes per area, looked up online, then applied them. The shrine count, set from density, was not changed from the first setting to the end of development (my translation). | same | **[V]** |
| **Attractors must pull at short and mid range.** Landmarks like stables were given jobs (beds, shops, gossip) so they pull players in when near; the first plan of 15 towers joined by guide lines was judged a failure because it felt forced. | same; Eurogamer | **[V]** |
| **Triangles (cones and hills) as the unit of terrain.** One large and one small triangle in view from any route means every approach shows a choice: go around or climb, and the thing behind is revealed as you go. | GAME Watch; Eurogamer | **[V]** |
| **Compress by cutting empty strips, not by shrinking.** | Warhorse blog 2012 | **[V]** |
| **Pick the real place with "as many interesting points on the smallest possible area".** | Warhorse blog 2012 | **[V]** |
| **Interiors cost map size.** New Fable: "every building needs an interior because you could rob it ... or buy it", so detail went to ground level and the world got smaller than a Horizon map. | GamingBolt (IGN interview) | **[V]** |
| **Unique buildings need a bigger art team.** PZ B42: 1,400 new unique buildings, every town reworked so no building repeats, enabled by four new map artists and an "enlarged team", four years after the last major update. | Gameoneer (relaying the dev announcement) | **[R]** |
| **Small team, small map, a forest that is not a corridor.** Firewatch: 11 people, about 0.65 km², developers worked to keep the forest from feeling like "a series of corridors" without letting players get lost; they cut optional gear-gated exploration because dialogue depends on order. | Wikipedia "Firewatch" | **[V]** |
| **Hubs are small and quick.** Yakuza keeps one tight district (2:36 crossing in Yakuza 0) and relies on density; Ijincho is 3 to 4× larger and that was newsworthy. | Famitsu via Siliconera; community timing | **[V]/[R]** |

**Not found:** no published *interior ratio* (enterable buildings per building), no published *POI spacing in metres* from Rockstar, Warhorse or Bethesda, and no verified "something every 30 seconds" quote. (Searches for a Todd Howard "30 seconds" line only found unsourced repeats; I do not use it.) The numbers below are **my derivations from your speeds, not industry facts.**

### 3.2 Derived spacing at our gaits [O]

Rule: a "beat" (a visible thing worth walking to) should appear every **30 to 45 s** at the speed the player actually moves in that zone.

| Zone | Main gait | Beat every | Distance | Why |
|---|---|---|---|---|
| Town streets | walk 1.5 / jog 3.3 | 30 to 45 s | **60 to 100 m** of street frontage (jog: 100 to 150 m) | matches the Kabukichō / Novigrad feel; at 1.5 m/s 100 m is 67 s, so keep walk-pace zones tighter |
| Wooded trail | jog 3.3 | 45 to 75 s | **150 to 250 m**, plus a clearing with a sightline every **300 to 500 m** | already the rule in `WORLD_ART_SKATE_TRAILS_DEC9.md` §4.4 |
| Skate roads | board 8 | 30 to 50 s | **250 to 400 m** | 250 m = 31 s at 8 m/s |

Beats per area on a square grid (1 / spacing²): **60 m → 278 per km², 100 m → 100, 150 m → 44, 250 m → 16, 400 m → 6.** Seconds between beats at 100 / 150 / 250 m spacing: walk 67 / 100 / 167 · jog 30 / 45 / 76 · sprint 19 / 29 / 48 · board (8) 12 / 19 / 31.

### 3.3 Interior ratio, verticality, and sightlines for our map [O]

- **Interior ratio:** the published extremes are "every building enterable" (new Fable, PZ B42's unique buildings) and almost none (Firewatch). For a small team I suggest **about 1 in 4 buildings enterable** in the 0.4 km² core, and the other three given a lit window, a door sound or a prop at the door. If the core has about 60 buildings that is **about 15 interiors**, which can be built from the existing room kit. **Decision for Issac.**
- **Verticality:** use the trail's grade budget (median 5.7 %, cap 18 %) and ridge walls, not extra floors. Put **one rooftop or ledge route per town block** for the skater (ties to the existing parkour).
- **Sightlines:** every trail clearing gets one hand-placed view to a landmark (campus spire, water tower, lake) and the next beat should be **hidden until about 60 to 100 m**.

---

## 4. Small-team content budget: how much map can we fill? [O]

No studio publishes a "km² per developer" figure, so this is my estimate from what *is* known:

- **Firewatch:** 11 people, about 0.65 km², crossing 13:39 on foot. Roughly **0.06 km² per person.**
- **PZ B42:** doubled its map and added 1,400 unique buildings with an enlarged art team (Gameoneer; four years after the last major update). That is the *cost of uniqueness*, and we should not try it.
- **KCD1:** about 16.8 km² only because Warhorse cut empty land and then filled the rest.

For our 2×2 km (4.2 km²) the **designed** content is much smaller than 4 km², because the kit's true-scale floor is only **0.68 km²** and the rest is slope and backdrop:

| Zone | Area / length | Beats at the §3.2 spacing | Notes |
|---|---|---|---|
| Town core | 0.4 km² | **40 to 110** (one per 60 to 100 m; the lower end is realistic) | about 15 interiors, a hero street, two plazas |
| Trails | 3 trails × about 1.3 km ≈ 4 km | **16 to 27** (150 to 250 m) + **8 to 13** clearings | one overlook, one bridge, one wetland |
| Skate roads | about 4 km of road | **10 to 16** (250 to 400 m) | long downhills cost little to build |
| Everything else | slopes, backdrop | **0** designed; scatter and fog only | the kit's 14.5k trees / 30k ferns / 650 boulders are the fill |

That totals roughly **75 to 165 hand-placed beats** for a 2×2 km world. A 3×3 km walkable world has 2.25× the area; at 250 m spacing the extra 5 km² alone is about **80 more beats**, which roughly doubles the work and is where a small team starts to leave the map empty. If the extra ring is **skate-only** (roads and downhill runs), it costs little and uses the board's speed, so it is the only 3×3 case I would approve.

---

## 5. Recommendation for White Hat, Black Tricks

1. **Playable v1 = 2×2 km (4 km²), the kit as built.** Edge to edge: 22 min walk / 10 min jog / 6.5 min sprint / 4 min board. The kit is already measured at 0.67 to 1.19 M primitives and 231 to 672 draw calls on its own tests, as primitive and draw-call counts (the note says use the counts, not the frame times, because it ran on a CPU Vulkan), so re-time on the 1660 Ti before adding more.
2. **Town core about 0.4 km² (0.63 km across).** Cross in about 7 min walking, about 3 min jogging. Put about 40 to 110 beats and about 15 interiors here. It is the Kabukichō / Novigrad / Arkham-City class of density.
3. **Add a 1 km non-walkable backdrop ring** (low-poly mesh with a baked texture, not Terrain3D regions). It makes the world feel 4 km across for almost no content cost. Same as option B in the skate/trails doc minus the walkable 3×3.
4. **Do not make 3×3 km walkable in v1.** At 1.5 m/s walking, 3 km is 33 minutes, and the diagonal 47 minutes. If Issac wants 3×3 later, make the outer ring **skate roads, long downhills and one bus line** (6:15 across by board).
5. **Design by time:** target **no destination more than 3 min at a jog (≈ 600 m)** from the town core, and **no long trail without a beat every 45 to 75 s**. Re-time with the real player each build.
6. **Keep the trail winding at about ×1.5 to ×1.8** (we have ×1.81). It is the cheapest way to make 4 km² feel like 8.

**Godot 4.7 notes:**
- **Float precision:** Godot's docs say that for on-foot open worlds "not exceeding 8192×8192 meters (centered around the world origin)" large world coordinates are not required, and list ±8,192 m as the recommended single-precision limit for a third-person game (±4,096 m first-person). Our ±1,000 m (2×2) or ±1,500 m (3×3) is well inside. **Keep the origin near the town and do not build a double-precision engine.**
- **Terrain3D memory** (from the skate/trails doc): about 12 bytes per pixel at 1 m spacing is ≈ 50 MB for 2×2 and ≈ 113 MB for 3×3. The kit's heightmap is 2 m spacing, so a Terrain3D port at 2 m would be about a quarter of that.
- **Distance and culling:** the kit's `visibility_range` classes and 128 m / 64 m MultiMesh cells already fit a 2 km world. A 3 km world mostly adds slope you cannot walk.
- **Speed constants:** keep walk 1.5 / jog 3.3 / sprint 5.2 as the design yardstick; any change to them changes every crossing time above. Board speeds of 7 to 9 m/s are the main reason bigger distances are affordable.

---

## 6. Decisions for Issac

1. **Scale:** 2×2 km playable plus a 1 km backdrop ring (my pick), or 3×3 km with a skate-only outer ring?
2. **Town core size:** about 0.4 km², or push to 0.6 km² (about 1.5× the content)?
3. **Interior ratio:** about 1 in 4 enterable, or fewer and richer?
4. **Time targets:** accept "10 min jog / 4 min board edge to edge" as the design rule?

---

## 7. What is unverified or not found

- **No official areas** for any game here. Everything marked [R] is a press or community measurement.
- **Kamurocho, Bullworth, Shenmue, Fable 2 hubs:** no published area or dimensions. I give the real model (Kabukichō) and crossing times only.
- **Project Zomboid:** no official tile size in metres, and B41 (300 tiles per cell) vs B42 (256 per cell, one fan site) disagree. I did not find the official B42 map size.
- **GTA IV and GTA III areas conflict** between sources (8.1 vs 16.1; 4.4 vs 8.1). GTA IV and V have no engine bounds I could verify.
- **KCD2 "double the first game"** does not match the measured 21.5 vs 16.8 km².
- **Bowerstone's area** and the new Fable's total size are not published.
- **A "something every N seconds" rule** from Bethesda or Rockstar: not found, not used.
- **GTA V "six minutes":** from Kotaku's headline; the distance is in a video I could not read, so I did not derive a speed from it.
- **Reddit and Fandom pages** were partly or not readable from this box (GTA Fandom returned a 403), so I used the GTAMods Wiki and other sources instead.

---

## Works Cited

"Area of Knox County in Square Tiles and Cells." *Reddit*, r/projectzomboid, Feb. 2026, www.reddit.com/r/projectzomboid/comments/1r42xln/area_of_knox_county_in_square_tiles_and_cells.

Arqade (Martin Sojka, answer). "How Large Is Skyrim?" *Arqade (Gaming Stack Exchange)*, question asked 30 Nov. 2011, gaming.stackexchange.com/questions/39338/how-large-is-skyrim.

Broughy1322. "Adder." *GTACars.net*, gtacars.net/gta5/adder. Accessed 9 Dec. 2026.

Chaurasia, Shubham. "Fable Finally Shows off Bowerstone's Full Map, and It's Huge." *Beebom*, 17 Nov. 2026, beebom.com/fable-bowerstone-full-map-revealed/.

"Firewatch – Walk Across the Map." *How Big Is the Map*, howbigisthemap.com/firewatch-walk-across-the-map/. Accessed 9 Dec. 2026.

"Firewatch Map." *Video Game Cartography*, 26 June 2018, www.videogamecartography.com/2018/06/firewatch-map.html.

"Firewatch." *Wikipedia*, en.wikipedia.org/wiki/Firewatch. Accessed 9 Dec. 2026.

"GTA 3 Map Size: How Big Is Liberty City?" *Game Size Matters*, gamesizematters.com/map/gta-3. Accessed 9 Dec. 2026.

"GTA 5 vs GTA San Andreas Map Size Comparison." *Game Size Matters*, gamesizematters.com/compare/gta-5-vs-gta-san-andreas. Accessed 9 Dec. 2026.

"GTA 6 Map Size Estimate: See It over Your City to Scale." *Game Map Size*, gamemapsize.com. Accessed 9 Dec. 2026.

"How Big Is the Kingdom Come: Deliverance 2 Map?" *Dexerto*, 9 Jan. 2025, www.dexerto.com/gaming/kingdom-come-deliverance-2-map-size-3025981/.

"HOW BIG IS THE MAP in Bully? Ride Across the Map." *YouTube*, uploaded by How Big Is the Map, 1 Aug. 2017.

"HOW BIG IS THE MAP in Bully? Walk Across the Map." *YouTube*, uploaded by How Big Is the Map, 14 July 2017, www.youtube.com/watch?v=eI_q8bszK5o.

"HOW BIG IS THE MAP in Yakuza 0? Run Across the Map (Map 1)." *YouTube*, uploaded by How Big Is the Map, 30 June 2020, www.youtube.com/watch?v=8yDNZe0_SYQ.

Impress Corporation (GAME Watch). "【CEDEC2017】「ゼルダ」のマップは京都から始まった！？" [CEDEC 2017: The Zelda map began in Kyoto?!]. Report by Iwaizumi Shigeru of the session by Fujibayashi Hidemaro and Yonezu Makoto, *GAME Watch*, 1 Sept. 2017, game.watch.impress.co.jp/docs/news/1078569.html. Translated by me.

"Kabukichō (Q665216)." *Wikidata*, www.wikidata.org/wiki/Q665216. Accessed 9 Dec. 2026. (Area 0.35 km², citing the Tokyo Metropolitan Government 2020 census table.)

"Kingdom Come: Deliverance 2 Map – Size, Images and KCD Comparison." *Radio Times*, 12 Feb. 2025, www.radiotimes.com/technology/gaming/kingdom-come-deliverance-2-map/.

"Kingdom Come: Deliverance 2's Map Size Compared to the Original." *Screen Rant*, 6 Feb. 2025, screenrant.com/kingdom-come-deliverance-2-map-size-comparison/.

"Large World Coordinates." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/stable/tutorials/physics/large_world_coordinates.html. Accessed 9 Dec. 2026.

"A List of Every GTA Map and Its Size." *Insider Gaming*, 8 Nov. 2023, insider-gaming.com/a-list-of-every-gta-map-and-its-size/.

Phillips, Tom. "A Rare Look at How Nintendo Built Zelda: Breath of the Wild's Hyrule." *Eurogamer*, 4 Oct. 2017, www.eurogamer.net/zelda-breath-of-the-wild-development-secrets-revealed.

PZ Fans. "How Big Is the Project Zomboid Map? 256×256 Tiles per Cell (Build 42)." *PZ Fans*, pzfans.com/HowBigIsProjectZomboidMap/. Accessed 9 Dec. 2026.

Ramsey, Robert. "Yakuza: Like a Dragon's Yokohama Map Is Bloody Huge." *Push Square*, 13 Oct. 2020, www.pushsquare.com/news/2020/10/yakuza_like_a_dragons_yokohama_map_is_bloody_huge.

Rayne, Alex. "The GTA 5 Map Covers Los Santos, Blaine County and More than You Might Think." *GTA Top*, updated 23 Nov. 2026, gta-top.com/en/gta-5/map.

"Shenmue – Walk Across the Map." *How Big Is the Map*, howbigisthemap.com/shenmue-walk-across-the-map/. Accessed 9 Dec. 2026.

Siliconera. "Yakuza: Like a Dragon's Ijincho Will Be 3-4 Times the Size of Kamurocho." *Siliconera*, 7 Sept. 2019, www.siliconera.com/yakuza-like-a-dragons-ijincho-will-be-3-4-times-the-size-of-kamurocho/. (Reports *Famitsu*.)

Singletary Jr., Charles. "How Big Is Kingdom Come: Deliverance's Map?" *Shacknews*, 13 Feb. 2018, www.shacknews.com/article/103324/how-big-is-kingdom-come-deliverances-map.

Sinha, Ravi. "Fable's Albion Is Smaller than a Forza Horizon World, but Still 'Massive' with 'Tons to Explore.'" *GamingBolt*, 23 Jan. 2026, gamingbolt.com/fables-albion-is-smaller-than-a-forza-horizon-world-but-still-massive-with-tons-to-explore. (Quotes Ralph Fulton, interview with IGN.)

SuperFu. "Project Zomboid Gets Its Biggest World Overhaul After 13 Years in Early Access." *Gameoneer*, 27 July 2026, gameoneer.com/project-zomboid-gets-its-biggest-world-overhaul-after-13-years-in-early-access/.

Tokyo Mapped Editorial Team. "Yakuza (Like a Dragon) in Real Life: Kabukicho, the Real Kamurocho." *Tokyo Mapped*, 18 Oct. 2026, tokyomapped.com/en/articles/yakuza-like-a-dragon-kabukicho-locations/.

Totilo, Stephen. "Speeding Coast to Coast through GTA V Takes About Six Minutes." *Kotaku*, 16 Sept. 2013, kotaku.com/driving-coast-to-coast-through-gta-v-takes-about-six-m-1325100776.

"12 Smallest Open World Games, Ranked by Size." *DualShockers*, 2025, www.dualshockers.com/smallest-open-world-games-ranked-by-size/.

"Unit." *GTAMods Wiki*, gtamods.com/wiki/Unit. Accessed 9 Dec. 2026.

"Video Game Map Sizes: Every Map and Popular Comparisons." *Game Size Matters*, gamesizematters.com/maps. Accessed 9 Dec. 2026.

Warhorse Studios ("Dan"). "A Lesson in Cartography in Potato Land." *Warhorse Studios Blog*, 21 June 2012, web.archive.org/web/20160401094438/http://warhorsestudios.cz/index.php?page=blog&entry=blog_011.
