# One Landscape, Six Districts: Night City Methods Applied to Harbor Valley
Graphy 2, Dec 9, 2026 (America/Los_Angeles). Companion to `WORLD_ART_SKATE_TRAILS_DEC9.md` and the World Graphics Kit
(`art-work/world_kit/`, handoff `studio/handoff/codet/world_graphics_kit/`).
Tags: **[V]** verified in a cited source, **[R]** reasonable inference from cited sources, **[O]** our design opinion.

## 1. What CD Projekt Red did with Night City
**One city, six districts, each with sub-districts.** Night City is split into six districts. Each one gets its own
architecture, demographics and function, then is split again into themed sub-districts, so that it "feels like its own
distinct zone, without feeling separated from the larger picture" and players can tell where they are "simply by
looking around" (Tost, *Night City Wire 3*) [V]. Tost compared this to Skellige, Kaer Morhen and Novigrad in *The
Witcher 3*: "Players will be able to recognize where they're at just by looking around" (Inven Global) [V]. Lead
concept artist Marthe Jonkers adds that every district should have "its very own atmosphere and vibe" and its own
history (GamesRadar+) [V].

**Four style eras as a shared vocabulary.** The art bible arranges four styles in chronological order:
- **Entropism:** "necessity over style", austerity, grey, decrepit, built where people "can't afford to modernise" [V].
- **Kitsch:** bold colour, bright plastic, rounded shapes, yellows and turquoise; "look over function" [V].
- **Neomilitarism:** corporate, sleek, domineering, "substance over style", mostly in the city centre [V].
- **Neokitsch:** the ultra-rich reusing kitsch with gold, real wood and marble, "pseudo-natural shape-driven" [V].

(VG247; Cyberpunk Wiki, *Neomilitarism* and *Neokitsch*; 80.lv interview with Knapik and Niepokólczycki.) The
styles are mixed per district: entropism in the suburbs, kitsch and entropism mixed in the inner and outer city,
neomilitarism in the centre, neokitsch on the green hills of North Oak (Digital Dragons 2022 talk) [V]. Knapik calls
them "synonyms, encoded visual patterns, and connotations that we used as a vocabulary", and says "every district had
its own story, with color coding that best matched its theme" (80.lv) [V].

**Colour and silhouette for orientation.** "We put colours in every district to help the player to subconsciously
locate themselves" (Niepokólczycki, GDC 2022 via BeyondGames) [V]. "The tall structures in the city act as a compass",
and Kabuki is built on a slope, "so whenever you're going down, you're going south" (ibid.) [V]. Each district also had
its own skyline rule seen from far away: the City Center was "more square", Watson more rhythmic (Digital Dragons) [V].
**The rule of contrast:** present-day small buildings sit at the bottom with megabuildings among them (GDC 2022), and
contrast is what keeps the districts apart (80.lv) [V].

**Transitions are physical.** Districts are "close to each other… but totally different" (GDC 2022) [V]. Night City
uses elevated megabuilding pillars, under-spaces, vertical shortcuts and alleys (Night City Wire 3) [V]. The general
pattern of using edges (rivers, rail cuts, highways, walls) as boundaries between districts comes from Lynch's urban
legibility model: paths, **edges**, **districts**, nodes and **landmarks**. Edges are "boundaries between two phases,
linear breaks in continuity: shores, railroad cuts, edges of development, walls" (Lynch 47–48) [V].

**Landmarks as weenies.** Disney's "weenie" is a landmark that "beckons" people down a path (Wikipedia, *Weenie*;
MousePlanet) [V]. Hench says it has to be staged so it is revealed at the end of a corridor (MousePlanet) [V]. Disney
left Adventureland without a weenie on purpose to keep it mysterious (ibid.) [V]. That fits our woods [O].

**Lamp colour temperature is a district signature.** High-pressure sodium streetlights run at about 2000 K (warm
orange; Wikipedia, *Sodium-vapor lamp*, plus manufacturer data) [V]. Clear mercury-vapor lamps "produce a greenish
light" and are used in "factories, warehouses" and for streetlights (Wikipedia, *Mercury-vapor lamp*) [V]. So a
warm-sodium Main St against greenish-white industrial work lights is physically motivated, not just stylised [R].

## 2. The method for a single continuous landscape (our version)
1. **Function first, then style era [O].** Give each district a job (learn, shop, work, wander, wade, look), then map
   it to an era-like vocabulary we own:
   - **Collegiate** (warm masonry; *neokitsch* warmth without the wealth message);
   - **Main Street** (*kitsch*: signage, colour, rounded awnings);
   - **Utility** (*entropism*: corrugated, patched, reused);
   - **Wild** (no architecture: the forest is the style);
   - **Wet** (boardwalk vernacular);
   - **Threshold** (stone and brass, hints of Aethermoor).
2. **Six identity layers per district**, so you recognise it from inside and from outside (Lynch) [R]:
   - ground material and wear;
   - foliage mix;
   - street furniture;
   - **lamp colour temperature**;
   - fog, ambient and grade tint;
   - a **landmark/weenie** with a unique silhouette.
3. **Physical thresholds instead of loading lines [R]:**
   - the creek footbridge (woods to town);
   - the road underpass and rail spur edge (town to industrial);
   - the elevation step up the campus stairs;
   - a dense 10–15 m forest edge band (town to woods);
   - the boardwalk start (industrial to wetland);
   - the switchback crest (woods to ridge).

   Each threshold sits inside the blend radius, so atmosphere and geometry change together.
4. **Smooth atmosphere blending [R].** CDPR's colour coding is subconscious, so ours must never "pop". Each district
   overrides the active mood (tints and multipliers, never absolute values) with a 60–140 m soft edge, plus
   exponential smoothing in time.
5. **Compass landmarks [V→O].** Tall silhouettes work as a compass (GDC 2022):
   - the campus bell tower (east);
   - the industrial water tower (north);
   - the ridge cairn lantern (south-west, glowing at night).

   Downhill always means toward town, like Kabuki's slope rule.
6. **Readable affordances [O].** Gold `#FFCC40` marks routes (trail blazes and glints), coral `#FF3D6B` marks things you climb or ride.
   The same in every district, so the language stays consistent while the dressing changes.

## 3. Harbor Valley's six districts (all inside the same 2 × 2 km heightmap)
Coordinates are world metres (+X east, +Z south); all values are machine-readable in `world_kit/districts/district_map.json`.

| # | District | Where | Era vocabulary | Lamps | Atmosphere | Furniture / prop | Landmark (weenie) | Threshold in / out |
|---|---|---|---|---|---|---|---|---|
| 1 | **Harbor State Campus Hill** | E bench above the valley floor (~45–60 m up), centre (690, 120) | Collegiate: warm brick, sandstone, crisp paths | 3000 K warm-white banner lanterns `#FFD9A8` | clear, slightly warm, +saturation, thinner fog | `campus_banner_post` (sandstone plinth, iron pole, crimson/gold banners) | bell tower, 34 m, at the end of the banner-post path (Hench corridor rule) | the ~40 m bench step east of Main St (banner path climbs it) |
| 2 | **Harbor End Main St** | the town pad, centre (60, 40) | Main Street (kitsch-lite): dense shopfronts, signage | **sodium 2000 K `#FF9A3C`** | neutral-warm, standard fog | `sodium_streetlamp` (existing), shopfront greybox | lit marquee block / town sign | road underpass N, forest edge band W |
| 3 | **Creek & Industrial Flats** | N of town along the road and creek, centre (40, -430) | Utility (entropism): corrugated metal, gravel, rust | mercury / metal-halide work lights `#D9F2E6` (greenish-white) | cooler, grey-green, denser low fog, −saturation | `industrial_utility_shed` (corrugated shed, guardrail, caged work light) | water tower, 30 m | rail-spur edge and pad edge (N) |
| 4 | **Wet-Side Wooded Trails & Gully** | W/SW of town, centre (-330, 330) | Wild: no architecture | none (darkness is the point); trail glints only | deep blue-green, cool mist, dappled sun | existing firs, ferns, mossy boulders, sign, footbridge | none on purpose (Adventureland rule) | creek footbridge (E), switchback crest (S) |
| 5 | **Wetland / Swamp Basin** | N end around the pond, centre (-430, -800) | Wet vernacular: boardwalk, posts | none; faint teal bounce | humid cool-teal mist, low and thick | `wetland_boardwalk_reeds` (boardwalk segment and reed clumps) | heron blind on stilts | start of the boardwalk from the industrial gravel |
| 6 | **High Ridge / Aethermoor Threshold** | the overlook, centre (-414, 802) | Threshold: stone and brass | brass lantern `#FFC870` | violet-gold-teal shift, clearer, more saturated | `ridge_lantern_cairn` (stacked granite, brass lantern, coral climb glint) | the cairn lantern itself, readable from town at night | switchback crest |

## 4. Implementation notes (what was built)
- `districts/district_map.json`: ellipse zones (centre, radii, rotation, blend radius), per-district overrides, lamp
  colour, ground and foliage tags, landmarks, threshold list, prop placements. Identical query maths in GDScript and Python.
- `scripts/district_zone_manager.gd`:
  - Reads the active mood's environment baseline from `world_lighting.gd` after every mood change.
  - Applies weighted district tints and multipliers on top, smoothed over time (no snaps).
  - Recolours street lamps by the district they stand in.
- Four original props plus a `route_glint.gd` MultiMesh helper (gold route and coral climb glints).

## Works Cited
Alger, Jonathan. "'Weenies.'" *Making the Museum*, 26 Aug. 2025, www.makingthemuseum.com/newsletter/weenies.

"Cyberpunk 2077 — Night City Wire: Episode 3." *YouTube*, uploaded by CD PROJEKT RED, 18 Sept. 2020. [URL not re-checked]

"Creating Diverse Dystopian Cyberpunk 2077 Night City." *YouTube*, uploaded by Digital Dragons, 28 June 2022, www.youtube.com/watch?v=kLL1zFQPE7s.

"GDC 2022: Behind the Scenes: The Creation of Cyberpunk 2077's Night City." *BeyondGames.biz*, 24 Mar. 2022, www.beyondgames.biz/21023/gdc-2022-building-cyberpunk-2097-night-city/.

Inven Global. "[E3] 'What Kind of Character Do You Wish to Be?' Interview with Cyberpunk 2077's Level Designer, Miles Tost." *Inven Global*, 14 June 2019. [URL not re-checked]

Knapik, Jakub, and Kacper Niepokólczycki. "Cyberpunk 2077 Night City Built by Hand: CDPR Art Directors." Interview. *80.lv*, 18 Sept. 2026, 80.lv/articles/interview-how-cyberpunk-2077-s-night-city-was-built-almost-entirely-by-hand.

Korkis, Jim [attrib.]. "The Origin of the Disneyland Wienie." *MousePlanet*, 6 Apr. 2016, mouseplanet.com/the-origin-of-the-disneyland-wienie/5245/.

Lynch, Kevin. *The Image of the City*. MIT Press, 1960.

"Mercury-Vapor Lamp." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Mercury-vapor_lamp. Accessed 9 Dec. 2026.

"Neokitsch." *Cyberpunk Wiki*, Fandom, cyberpunk.fandom.com/wiki/Neokitsch. Accessed 9 Dec. 2026.

"Neomilitarism." *Cyberpunk Wiki*, Fandom, cyberpunk.fandom.com/wiki/Neomilitarism. Accessed 9 Dec. 2026.

"Sodium-Vapor Lamp." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Sodium-vapor_lamp. Accessed 9 Dec. 2026.

"Cyberpunk 2077's Night City: Inside the Design Eras, the Communities, and How They Affect the Player." *VG247*, 27 Aug. 2019. [URL not re-checked]

"With Cyberpunk 2077, CDPR Wants Each District of Night City to Have 'Its Very Own Atmosphere and Vibe.'" *GamesRadar+*, 1 Oct. 2019. [URL not re-checked]

"Weenie (Design)." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Weenie_(design). Accessed 9 Dec. 2026.

*Entries marked [attrib.] or [URL not re-checked] were found through search summaries; confirm the byline or URL before any public use. Quotes come from the search excerpts read on Dec 9, 2026.*
