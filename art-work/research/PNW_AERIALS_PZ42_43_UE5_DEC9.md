# PNW aerial transects, Project Zomboid Build 42 / 43, and "would Unreal help?": research for White Hat, Black Tricks

**Graphy 2, Wed Dec 9 2026 (PT).** Asked by Issac (owner message pt53u): *"Would unreal help? I really like the trails. Look up air photos of pnw and moving east and north. Look up project zomboid build 42 n 43."*
**Our target, unchanged:** realistic ("GTA 4 or better") with Fable-style fun, true scale, no toon shading, no outlines, PG, Godot 4.7 Forward+, GTX 1660 Ti 6 GB, shared 55-bone rig.
**Builds on (not repeated here):** `WORLD_ART_SKATE_TRAILS_DEC9.md` (KCD, Issaquah measurements, Terrain3D pipeline, VRAM budget §4.5–4.6), `DETROIT_ZOMBOID_DEC5.md` §2 (Zomboid's lived-in towns, Build 42 lighting quote, moodles, day loop, Build 42.20 art-director notes), `docs/research/sims_skate3_zomboid.md`.

**Tags.** **[V]** verified: I opened the source and it says this. **[V-2]** verified in a *secondary* source that mirrors or summarises an official post (aggregator or press). **[W]** community wiki or fan site. **[U]** unverified, speculation, or I could not confirm. **[O]** ours: Graphy 2's own observation, measurement or design number. Every number in a "rule" table is **[O]** unless it carries a source. Reference games and real places are inspiration only: we copy no maps, art, names, code or text, and the game map stays fictional. No copyrighted images are saved; the aerials are US Government public domain.

---

## 0. Summary in plain words

1. **Aerial photos (Part 1).** I pulled 16 real public-domain aerial photos (USGS / USDA "NAIP", flown Jul–Oct 2017), each 5 km × 5 km at the same scale, along two routes out of Puget Sound: **East** (Issaquah → Snoqualmie → the pass → Alpine Lakes → Cle Elum → Wenatchee → Dry Falls scabland → Drumheller Channels) and **North** (Snohomish delta → Skagit farmland → Bellingham ridges → San Juan Islands → Concrete → Mount Baker → Skagit Gorge → Diablo/Ross lakes). They are on one labelled sheet: `art-work/research/pnw_aerials/pnw_east_north_aerial_sheet.png`. Biggest lessons: **(a)** wet-side forest is *very dark blue-green* (my tile colour samples #1E3336–#3E5447) and runs right up to the edge of town; **(b)** crossing the Cascades turns the picture from "green with a town in it" to "tan with a river in it" within roughly 100–150 km (Issaquah to Cle Elum to Wenatchee), so the *colour, fog and tree-density shift is the biome transition*; **(c)** the north route is not a drier-to-wetter story, it is a **land-and-water-shape** story: delta grid, forested ridge, island shoreline, then glaciated rock.
2. **Zomboid B42 (Part 2).** Build 42 reached public Stable on **Jul 29 2026** (42.20), after an Unstable start on **Dec 17 2024**. Latest: 42.22 Stable (Nov 9), 42.23 Release Candidate 3 on the Pre-Release branch (Dec 9). What matters for us: **light that bounces and leaks through windows with really dark nights**, **every house unique with one style per town**, **400 procedural + 75 unique basements**, **a wilderness border that runs out forever**, **deer that migrate and leave tracks**, **randomised door and light states**, and **"XXL trees" that cut away when they block you**.
3. **Zomboid B43.** Official line: **B43 = first human NPCs, no date, "NPCs will take time"**. The detailed design is in two 2022 dev posts: an off-screen "metaverse" of story events (Crusader Kings-style, weighted by personality traits) that NPCs recount as dialogue and that **change the map when you come back**. Factions, relationship meters, daily routines as such are **not** officially confirmed in anything I read. Fan-made NPC mods exist and are not the studio.
4. **Would Unreal help? (Part 3).** **Not on a GTX 1660 Ti.** Epic's own page lists Lumen and MegaLights as needing **RTX 2000 / RX 6000 / Arc or newer**, recommends **8 GB+** VRAM, and labels **Nanite Foliage "Experimental … use caution when shipping."** The 1660 Ti is a Turing card with **no ray-tracing cores**. Unreal would give better content tools, but it would not make *this* game look better on *this* card, and it would throw away the Godot slice. The "Unreal-like jump" is mostly **baked light, atmosphere, foliage density with LOD/impostors, and ground detail**, all doable in Godot 4.7. Top five upgrades are in §3.4.
5. **Decisions for Issac** are in §4. The rule tables for Godot (tree density, ground cover, water, roads/towns, fog/colour per zone) are in §1.5 and §1.6.

---

# PART 1. Aerial photos of the Pacific Northwest, east and north

## 1.1 What I pulled and how [V, method]

- **Source:** USGS The National Map **NAIP imagery service** (aerial photos flown for the US Department of Agriculture's Farm Service Agency). The service page says it is "a mosaic primarily of 0.6 meter resolution 4-band imagery" and that "The National Map Downloader application allows free downloads of public domain, NAIP compressed orthoimagery." [V] https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer?f=json
- **Licence:** US Government work, public domain. Credit line used on the sheet: "USGS The National Map, NAIP (USDA FSA)". Logged in `art-work/LICENSES.md`.
- **Method:** `pnw_aerials/fetch_tiles.py` asks the service for a **5 km × 5 km** window around each point (equal ground size in every tile, north up), at 1800 px (about **2.8 m per pixel**), as 4-band RGB+near-infrared. It also asks for each tile's footprint to read the real flight date, and asks USGS 3DEP for the tile-centre elevation. `pnw_aerials/build_sheet.py` makes the sheet. I **looked at every tile by eye** and moved three that missed their target (Cle Elum, Drumheller, Bellingham).
- **Vintage:** the service returned **2017** frames for all 16 points (flown **16 Jul – 16 Oct 2017**, 1 m class). I did not find newer frames on this service. [V from the footprint query; I cannot say whether newer NAIP exists elsewhere.]
- **Caveats [O]:**
  1. **Season and sun.** E6–E8 are July (high sun, flat light). E3–E5 and N5–N8 are late September to mid-October: **long shadows**, patchy autumn colour. So the mountain tiles read darker than the lowlands. The Enchantments tile (E4) is half in shadow.
  2. **Smoke.** E3 (pass) shows a hazy streak that may be smoke; 2017 was a regional wildfire year, but I did not verify it. [U]
  3. **Diablo/Ross lakes are not turquoise in this frame.** They look dark navy. That colour comes from glacial flour seen in strong sun and different imagery; I did not get a frame showing it. [O: observation, not a claim about the real lake in other conditions.]
  4. **"Green cover"** on the sheet = share of pixels with NDVI > 0.3 from NAIP's near-infrared band. NAIP's NIR is not radiometrically calibrated, so treat it as a **relative** number between tiles. [O]
  5. **Swatches** are three median-cut colours per tile. They are *lit* colours including shadow, **not material albedo**. Real albedo for conifer foliage is darker and less saturated than a lit aerial suggests; tune in engine under our `day_night.gd` sun.

## 1.2 The contact sheet and tile list

**Sheet:** `art-work/research/pnw_aerials/pnw_east_north_aerial_sheet.png` (3498 × 4812; a half-size `pnw_east_north_aerial_sheet_preview.jpg` sits beside it). Individual tiles are `pnw_aerials/tiles/E1.jpg … N8.jpg` with `tiles/meta.json` (coordinates, flight dates, stats) and `tiles/sheet_stats.json`. The 4-band `.tif` source files are kept locally and git-ignored (15 MB each; `fetch_tiles.py` rebuilds them).

| ID | Place (tile centre) | lat, lon | Elev (m) | Flown | Green cover | Mean RGB | Three tile colours |
|---|---|---|---|---|---|---|---|
| E1 | Issaquah, WA | 47.5300, -122.0300 | 36 | 2017-08-15 | 68% | 57,76,74 | #1E3336 #384E49 #717B72 |
| E2 | Snoqualmie / North Bend | 47.5150, -121.8000 | 130 | 2017-08-21 | 71% | 60,80,71 | #233B39 #3E5447 #6C7764 |
| E3 | Snoqualmie Pass + Keechelus Lake | 47.3900, -121.3700 | 1058 | 2017-10-16 | 60% | 53,71,74 | #152A32 #314545 #7B8681 |
| E4 | Enchantment Lakes (Alpine Lakes) | 47.4700, -120.8100 | 2336 | 2017-10-09 | 13% | 100,108,109 | #2F3B43 #7B817E #B8B9B3 |
| E5 | Cle Elum + Teanaway | 47.2100, -120.9300 | 727 | 2017-10-15 | 53% | 55,68,67 | #1F3035 #394643 #63685F |
| E6 | Wenatchee + Columbia River | 47.4200, -120.3200 | 240 | 2017-07-19 | 24% | 92,99,96 | #6B6F69 #404B4D #878880 |
| E7 | Sun Lakes – Dry Falls area | 47.5900, -119.3600 | 365 | 2017-07-18 | 3% | 125,114,102 | #85796A #6D665E #938572 |
| E8 | Drumheller Channels | 46.9750, -119.1964 | 363 | 2017-07-16 | 14% | 119,110,94 | #887866 #5F6053 #937F6B |
| N1 | Snohomish River delta / Everett | 47.9800, -122.1700 | 3 | 2017-08-15 | 46% | 94,113,97 | #3E584E #687B65 #959986 |
| N2 | Skagit Valley / Fir Island | 48.3400, -122.4000 | 2 | 2017-09-02 | 23% | 98,109,102 | #3D5151 #A19B88 #6B756D |
| N3 | Chuckanut Mtn / Lake Padden, Bellingham | 48.6900, -122.4600 | 198 | 2017-09-02 | 70% | 30,51,60 | #112634 #1B353C #3C4D4E |
| N4 | San Juan Island / Friday Harbor | 48.5400, -123.0100 | 2 | 2017-08-27 | 26% | 36,56,76 | #082140 #1B3447 #646B67 |
| N5 | Concrete + Baker River | 48.5500, -121.7500 | 147 | 2017-09-27 | 36% | 69,92,93 | #3E5D60 #334B52 #6C7970 |
| N6 | Mount Baker | 48.7750, -121.8100 | 2963 | 2017-09-27 | 0% | 198,198,199 | #DDDDDE #AAAAAC #E4E4E4 |
| N7 | Skagit Gorge / Newhalem | 48.6900, -121.2000 | 1067 | 2017-10-03 | 39% | 55,63,69 | #192636 #3A4446 #6F6A64 |
| N8 | Diablo Lake + Ross Dam | 48.7200, -121.1000 | 412 | 2017-10-03 | 61% | 39,51,60 | #182636 #27363D #434949 |

Place names: the Drumheller Channels coordinate is from the Wikipedia article (46.975°N, 119.196°W), which I used only to position the tile. I did not find a more official coordinate page. [W]

## 1.3 The ecological backbone (what the botany sources say) [V]

I use these only to *label* what the photos show. They are not our game's plant list.

- **West side zones.** North Cascades National Park's "life zones" page: **Western Hemlock Zone** (lowland west-side river valleys): "Dominant trees are western hemlock, western redcedar and Douglas fir. Shrubs and ground cover include vine maple, red huckleberry bushes, thimbleberry, sword fern, trillium and foam flower. In undisturbed areas the ground, tree trunks and branches are covered with mosses, mushrooms and lichens." **Silver Fir Zone** 2,000–4,000 ft; **Mountain Hemlock Zone** 4,000–5,000+ ft ("the highest area of continuous forest on the west side"); **Subalpine** 5,000–7,000 ft meadows, shrubfields, "patches of stunted trees"; **Alpine** above 7,000 ft. Tree sizes: redcedar "up to 200' tall and more than 10' in diameter"; Douglas fir "up to 300' tall and 6' in diameter", thriving "in areas cleared by fire where sunlight is plentiful." [V] NPS, *Natural Notes 2002–2003*: https://npshistory.com/nature_notes/noca/nn2002a.htm
- **East side zones.** Same page: **Douglas fir & lodgepole pine zone** (2,000–4,000 ft) "mixed with Ponderosa pine, grand fir and western larch", understory "Douglas maple, oceanspray, bitterbrush, pine grass…"; **Eastside Meadow & Subalpine Fir zone** (4,000–6,500 ft) with "subalpine fir, Engelmann spruce, subalpine larch and whitebark pine… The understory is much more open in this drier community due to less precipitation… The mountains act as a barrier against wet air moving inland… casting a rainshadow across the eastern slopes." Ponderosa pine is "extremely drought resistant" and grows to about 170 ft. [V]
- **Dry basin.** WDFW: shrubsteppe is "dominated by rolling, grassy plains or 'steppe,' with an overstory of sagebrush and other woody shrubs"; "Wyoming big sagebrush is the most widespread shrub", with antelope bitterbrush, three-tip and stiff sagebrush; grasses include Idaho fescue, bluebunch wheatgrass, Sandberg bluegrass, needle-and-thread; a "cryptobiotic crust" holds the soil; "an estimated 80% of historic shrubsteppe lost or degraded to development and agriculture." [V] https://wdfw.wa.gov/species-habitats/ecosystems/shrubsteppe
- **Scablands.** USGS describes the Channeled Scabland as "a 30,000-km² landscape of coulees and cataracts carved into the regional basalt" by Ice Age megafloods. [V, from the search excerpt of the USGS page; I did not open the full paper] https://www.usgs.gov/publications/missoula-and-bonneville-floods-a-review-ice-age-megafloods-columbia-river-basin
- **Skagit delta.** WDFW: farmed "since the late 1800s", "some of the most agriculturally productive and valuable farmland in the world", made possible by **drainage and dikes**; "since the 1800s about 72% of the historic tidal marsh habitat has been lost"; snow geese in "tens of thousands each year between October and April." [V] https://wdfw.wa.gov/species-habitats/habitat-recovery/puget-sound/estuary-restoration-projects/fir-island-farm-reserve-restoration-project
- **Ecoregion names (EPA).** Puget Lowland (2); Cascades (4) with "Western Cascades Lowlands and Valleys", "Montane Highlands", "Cascade Crest Montane Forest", "Subalpine/Alpine"; Eastern Cascades Slopes and Foothills (9); Columbia Plateau (10) including "Channeled Scablands"; North Cascades (77). [V] EPA/Oregon State, "Ecoregions of Washington" map: https://dmap-prod-oms-edc.s3.us-east-1.amazonaws.com/ORD/Ecoregions/wa/wa_eco.pdf
- **Rain shadow in numbers** (NOAA 1991–2020 normals, via a secondary table): Everett 33.4 in, Seattle 39.3, Bellingham 34.7, **Friday Harbor 18.5** (San Juans are dry for the west side), **Baker Lake Dam 98.2**, **Baring 109.9**, Ross Dam 60.8, Leavenworth 25.7, Chelan 12.0, **Wenatchee 9.0**, Moses Lake 7.8. I could not find normals for Issaquah, Snoqualmie Pass or Cle Elum in this table. [V-2] https://www.currentresults.com/Weather/Washington/average-yearly-precipitation.php

## 1.4 What the photos show (my reading) [O]

This is what I see in the tiles. Look at the sheet while reading.

**East route**
- **E1 Issaquah.** A dense town and an I-90 interchange pressed directly against **unbroken dark forest**. The town–forest edge is *hard*, not a gradient. The tile's forest is the darkest warm-green in the east set (#1E3336 base). Straight, narrow **utility corridors** cut through the forest. Hilltop houses fade into forest as a speckled "suburb in the trees" band before the solid forest.
- **E2 Snoqualmie / North Bend.** The same forest, but now a **meandering river with an oxbow**, a patchwork of pasture and small fields in the floor, a golf course, and a highway and rail line running along the valley. Town is small and clustered at the lower right.
- **E3 Snoqualmie Pass.** A highway winding through steep dark forest to a **lake** and bare **talus and snow patches** on the high ridges (frame is mid-October). Almost no buildings. Green cover is still 60%, but the lit forest is near-black blue (#152A32).
- **E4 Enchantment Lakes.** **Bare pale granite**, scattered tarns, snow and deep shadow. Green cover 13%. Tree cover shrinks to thin dark ribbons along gullies and lower slopes. (Subalpine larch is the botanical story here per NPS; it is not legible at 2.8 m/px in a shadowed Oct frame. [U for the photo])
- **E5 Cle Elum.** A small town strung **along a river and a highway** at the bottom of **open, dry-looking forested hills**. Compared with E1 the hills are a **mix of dark dense stands and paler, more open patches** (the open patches look drier), with tan clearings and bare tracks.
- **E6 Wenatchee.** A **gridded city on a big river** with **brown, treeless hillsides** right behind it (lower left). The green is mostly **yard and street trees plus the river corridor**. Green cover 24%.
- **E7 Sun Lakes / Dry Falls area.** **Basalt scabland**: a flat tan plateau pitted with hundreds of small dark **potholes and ponds**, dark exposed rock, and almost **no trees** (3% green). Linear scars are coulee edges and roads.
- **E8 Drumheller Channels.** **Braided basalt channels** in tan steppe with ponds in the low spots, and **bright green irrigation circles** and a reservoir at the top. The contrast between *irrigated* (saturated green) and *natural* (tan) is the whole look.

**North route**
- **N1 Snohomish delta.** City, **river channels, ponds, wetland and floodplain fields**, flat and low. Water is dark, vegetation light green-grey.
- **N2 Skagit.** A **strict field grid** in many colours (green, cream, brown, grey) beside **grey tide flats** and winding **sloughs**. No forest at all. Bright, high-contrast ground.
- **N3 Bellingham edge.** A city edge, a **small lake with a golf course**, **I-5**, and then **long parallel forested ridges** (the ribbing is the slope structure). Very dark (mean luminance 47).
- **N4 San Juan Island.** **Dark navy water** dominates. Land is forest in blobs with **small open fields**, one **harbour town** with a straight **airstrip**, ragged coastline and small islets.
- **N5 Concrete.** A **reservoir with a teal tint** (#3E5D60), a river valley with big meanders, a small town, and a **patchwork of dark forest and lighter regrowth or cleared patches** on the slopes. This is the only north tile where logging-like patterns show. [O; I did not verify which patches are clearcuts]
- **N6 Mount Baker.** Snow, ice, and bare rock. **0% vegetation.** Nearly white; cuts our "no bloom" rule for exposure.
- **N7 Skagit Gorge.** A **steep V-valley** with a river; slopes show **autumn orange/brown shrub patches** among dark conifers. Almost no roads, no buildings.
- **N8 Diablo Lake / Ross Dam.** A **long thin dark reservoir** between steep forested walls, a dam, switchback roads. Same family as N7.

**Cross-tile observations**
1. **The brightness ramp going east is huge:** mean luminance **72 (Issaquah) → 97 (Wenatchee) → 115 (Dry Falls)**, and the dominant colour moves from dark blue-green to tan (#85796A). In our game that means a day-lit scene on the dry side must be **brighter, warmer, lower saturation, and with much less fog**, or it will look like a wet-side scene wearing a filter.
2. **Towns sit where flat land and water meet** in every tile: river valleys (E1, E2, E5, E6, N5), delta (N1, N2), harbour (N4). None sits on a ridge. Roads follow the valley floor and one side wall.
3. **Straight edges tell you "people":** farm grids (N2), utility corridors (E1), highway cuts (E3), irrigation circles (E8), clearcut blocks (N5). Natural edges are wavy and follow contour or water.
4. **Forest edges are different on each side of the pass:** *hard* and dark on the wet side, *soft and speckled with open ground* on the dry side (E5).

## 1.5 Biome rules for Godot 4.7 (East route) [O]

These are **starting values to tune in engine**, not facts about the real places. They build on the Terrain3D / foliage plan in `WORLD_ART_SKATE_TRAILS_DEC9.md` §4.5–4.6 (32 m instancer cells; trees LOD0 <8k tris to 25 m, billboard to 400 m; under 1.5 M visible tris and 2,500 draw calls on Medium; terrain + foliage under 0.6 GB VRAM). **Terrain3D texture slots:** I use at most 8 slots per world (we only load what a zone needs). Counts are "per 32 m cell" (1,024 m²).

| Zone (tile ref) | Canopy trees / cell | Tree mix (from NPS §1.3) | Ground cover / splat | Water & wetland | Roads & town shape | Fog & colour |
|---|---|---|---|---|---|---|
| **Z1 Puget lowland valley town (E1, E2)** | forest 14–20; town edge 2–5; fields 0–1 | western hemlock, western redcedar, Douglas fir; vine maple at edges | moss-green litter, needle duff, sword fern clumps, salal/huckleberry shrub clumps; **mud/gravel** only on trails; grass in lawns and fields | streams in ravines (grade up to ~24% p90 from our Issaquah data); small ponds; **river meanders with oxbows (E2)** | town in the valley, one or two arterials, **hard town-to-forest edge**, straight power-line cuts for sightlines and "people" markers | **Moist, cool, dark.** Fog density medium (see §3.3). Forest lit-colour target near #1E3336–#3E5447; do not brighten above mean lum ~75 outside clearings; blue-green ambient; sun mostly filtered |
| **Z2 Cascade crest / pass (E3, E4)** | 8–14 stunted-conifer clumps then 0–3 | mountain hemlock, subalpine fir; stunted patches | talus/rock, heather meadow, snow patches; thin gravel | a lake in the bowl; many small tarns | one highway, **no town**, switchbacks; trailheads | **Cold, hard light.** Higher contrast, cooler white balance, thin haze, snow/rock albedo cap ~0.6–0.7 so exposure holds |
| **Z3 Rain-shadow dry pine valley (E5)** | forest 5–9 in dense stands, **1–4 in the open dry patches**; town 1–3 | ponderosa pine, Douglas fir, western larch; bitterbrush, pine grass | **tan pine-grass, bare soil and needle litter**, open ground between crowns | **river with green ribbon only** (riparian), seasonal draws | town linear along river and highway | **Warm, clearer.** Fog density low; saturation −25 to −35% vs Z1; warm light, harder shadows |
| **Z4 Dry canyon city (E6)** | 0–1 outside irrigated land and parks | irrigated trees only | **bare tan/brown slopes**, rock; irrigated green only in a narrow band | big river | **dense town on river**, grid, bridges | **Bright, dry, dusty.** Light haze rather than fog; mean lum ≥ 90 |
| **Z5 Scabland / sagebrush (E7, E8)** | 0 trees; **shrub clumps 6–12/cell**, grass clumps 30–60 | big sagebrush, bitterbrush; bunchgrasses | **tan soil, dark basalt rock, pale caliche**, crust-like dark patches | **potholes and ponds in lows**; reservoir; no streams | one straight road, **irrigation circles** (saturated green discs) for contrast | **Widest views, almost no fog.** Warmest, brightest zone; long shadows at low sun; wind particles |

**Transition rules (East) [O]**
- Drive the blend with **three noise-modulated gradients** in the splat-painting script: *rain* (west→east), *elevation* (crest as a mid-map high point), and *aspect* (south slopes drier). Each zone's textures fade over **150–400 m** with a noise-broken edge; trees thin out first, then ground texture shifts, then fog/colour shifts last (so the "feel" change leads the "geometry" change by a few hundred metres).
- **East of the crest the forest gets "holes":** raise the *clearing* probability from ~10% (Z1) to ~35% (Z3) and push shrub clumps into the gaps.
- A 3 × 3 km map cannot hold all five zones at KCD-like scale. See decision D1 in §4: the realistic options are **(A) one biome in the playable map, others as backdrop only**, **(B) a "road trip" strip of small destination maps** for the other zones, or **(C) a compressed east–west gradient inside the playable map** (about 1 km per zone, mountains at 0.4–0.5× from the previous doc).

## 1.6 Biome rules for Godot 4.7 (North route) [O]

| Zone (tile ref) | Canopy trees / cell | Tree mix / plants | Ground cover / splat | Water & wetland | Roads & town shape | Fog & colour |
|---|---|---|---|---|---|---|
| **N-A Delta farmland & wetland (N1, N2)** | 0–1 (hedgerow lines 2–4); wetland willow/alder clumps 6–10 | hedgerows, riverside trees; marsh reeds | **flat field patchwork in 5–6 colours** (green, cream, brown, fallow dark), drainage ditches, **tidal mud grey** | **sloughs and ditches in straight and curvy lines; tide flats; ponds** | **grid** of farm roads, farmsteads on small rises, dikes as raised lines | **Open, bright, soft.** Low sun haze; mean lum ~105; sky dominates the screen |
| **N-B Forested coastal ridges, bays (N3)** | forest 14–20 | wet-side mix (as Z1) | moss, needle duff, rock outcrop at ridge tops | small lakes, bay shoreline | city edge → arterial → forest with **parallel ridges** | **Very dark, damp.** The darkest tile; fog medium-high |
| **N-C Islands & harbours (N4)** | 4–10 forest blobs; 0–2 in fields | conifers on ridge, madrone-like open edges [U] | grass fields, rock, gravel beach | **sea, harbour, islets, marinas** | one small harbour town, airstrip, island road loops | **Dark navy water, bright land.** Cooler, windier, gulls |
| **N-D Foothill valley & logging mosaic (N5)** | mature 12–18; regrowth 20–30 *small*; clearcut 0–1 | Douglas fir plantation rows, regrowth alder-like broadleaf [U] | stumps, slash, **bare soil and logging roads** in clearcuts | **teal lake** and river | small town, logging roads as spiders | **Mixed mood.** Hard lit edges between clearcut and stand |
| **N-E Glaciated peaks & rock (N6)** | 0 | none | **snow, ice, rock, scree** | meltwater streams | none | Very bright; clamp exposure; whiteout fog option |
| **N-F Gorge and reservoirs (N7, N8)** | 10–16 on slopes (steep), 0 on rock faces | wet-side forest + **autumn shrub patches (orange/brown)** | scree, bare rock, shrub patches | **long thin reservoir, river**; waterfalls on side walls | **one road, dam, switchbacks**; no town | **Dark, steep, dramatic.** Narrow sky; strong rim light; fog pooling in valley |

**Transition rules (North) [O]**
- The north route is about **terrain *shape***, not moisture. In the terrain heightmap: **flat (delta) → ridge-and-bay (coast) → V-valley (gorge)**. Slope drives splat: delta < 2°, forest ridges 12–25° (our Issaquah forest median 12.9° from the previous doc), gorge walls 30–45°.
- **Water is the biome here:** keep **sea level / tidal level** as a controllable plane (Terrain3D mask + a simple water plane) so N-A and N-C read right even in a small area.
- The **straight-edge language** is how players read "people": field grid (N-A), dikes, logging roads (N-D), dam (N-F). Use it for roads/trails, not just buildings.

## 1.7 Putting it together for White Hat, Black Tricks [O]

- **Best fit for the "trails I really like" feeling:** the *Issaquah-like wet-side valley* (E1/E2/N3) is the mood: dark forest, a small town, trails in the trees. **Z1 + N-B** should be the playable heart. The rest are destinations or backdrops.
- **One cheap trick for variety:** use the **1 km backdrop ring** (from the previous doc) to show *one other biome on the horizon* per direction: east = dry brown hills, north = snow peak. It tells the player the world is bigger without costing terrain data.
- **Colour script per zone** (for punch item #67): a three-swatch palette per zone from §1.2, **graded for albedo** (darker, less saturated), then checked under the three times of day.

---

# PART 2. Project Zomboid Build 42 and Build 43

## 2.1 Release timeline [V unless marked]

Dated from official posts where I could open them; **[V-2]** means a secondary mirror of the official Steam post.

| Date | Release | What the official text says |
|---|---|---|
| **Dec 17 2024** | **Build 42 Unstable** | "Build 42 Unstable is now available to play!" Work in progress; some features (multiplayer) disabled; "Build 41 saves and mods are NOT compatible." [V-2 via SteamDB] https://steamdb.info/patchnotes/16526698/ |
| Jan 21 2025 | 42.1 Unstable | Regular update (title only seen in the Steam news list). [V-2] |
| May 11 / Jun 1 2026 | 42.18 / 42.19 Unstable | Titles and one-line summaries only, via an aggregator. [V-2] |
| Jul 9 2026 | "NEXT STEPS" post | 42.20 chosen as the build that moves to Stable. [V] |
| **Jul 29 2026** | **42.20 Stable** | "Project Zomboid version 42.20 has been released to the public Stable branch!" Hotfixes 42.20.1–.4 followed (Aug 5, Aug 5, Aug 17, Aug 26). [V], hotfix dates [V-2] |
| Sep 23 → Sep 28 2026 | **42.21** Unstable → Stable | "Re-population of the Dead": zombie-disappearing-on-chunk-reload fix, MP duplication fix, **XXL tree cutaway** changes. "A new update goes to Unstable, it's tested by you… ultimately the release goes to Stable." [V] |
| Oct 27 → Nov 9 2026 | **42.22** Pre-Release → Stable (42.22.2) | Ladders (E key), crowbar to force locked doors/windows, act-while-walking actions; the **Pre-Release** branch replaced Unstable in the pipeline. [V-2] (allpatchnotes.com, game-rack.com mirror the Steam posts); the official site header reads "Stable Build: 42.22 | Pre-Release: 42.23.0" [V] |
| Nov 30 → Dec 9 2026 | **42.23.0** RC1 → RC3 (Pre-Release) | ModStorage for modders; **two new challenge modes, "In the Woods" and "The Bunker"**; many balance tweaks. RC3 (Dec 9) fixes door/Walk To and disassemble bugs. [V for RC1 text; V-2 for RC3] |

**What the studio says is next (Build 42 Support Update, through the end of 2026):** "optimization, additional modding support, and some player-requested features and polish that didn't quite make the Build 42 Stable cutoff", plus WorldZed/TileZed mapping tools and the AnimZed animation tool for modders, after hotfixes settle. [V] "NEXT STEPS," 9 Jul 2026.

## 2.2 What actually shipped in Build 42 (official feature overview) [V]

From the official **Features Overview: Build 42.20** (28 Jul 2026) and the **Big Glow Up** post:

- **Lighting overhaul.** "…letting light bounce off walls and leak through windows, doors and other spaces more realistically… a complete lighting pass that has been made to reflect 1990's era-bulbs, with streetlights and exterior lighting especially looking better than ever before. Nights are darker, blacker, and more beautiful now – and also a lot more dangerous." Plus **light overlays for any source of light** and **snow overlays** (Big Glow Up).
- **Ragdolls** for zombies hit by vehicles, gunfire, explosions.
- **Bigger world.** "The map surface area… has doubled." **Three new towns** (Ekron, Irvington, Brandenburg) and a rework of **seven existing towns** (Riverside, West Point, Rosewood, Fallas Lake, Muldraugh, Ekron, Dixie) with these standards: "An idiosyncratic style for each town; All buildings and houses are now unique; Consistent landscaping between buildings; Unique tiles where necessary." Totals: **1,400 new unique buildings, 20,000 new tiles, 35,000 tiles in all.** Extras: a Wild West tourist town, steamboat, race track, lakeside guesthouse, sanatorium, orphanage, logging compound, prison, boy-scout camp.
- **Basements and skyscrapers.** "…greatly exceed our map's previous height limits": basements, bunkers, panic rooms "via a combination of unique and generated locations"; "up to **32** zombie-filled floors in Louisville skyscrapers." Counts from the Big Glow Up: **400 procedural basements and 75 unique ones.**
- **"(Nearly) endless map."** "The edges of the map now have huge expanses of randomised wilderness, allowing players to leave civilization behind and live in the forest." World **seeds** fix generated elements (basements, zombie distribution, wilderness).
- **Interior details.** "The states of interior doors and lights are now randomized"; some houses "already looted and trashed by others"; removable wall grime.
- **Animals and farming.** Sheep, chickens, pigs, cows, rats, rabbits, deer; "Wild animals can be tracked by their paw prints and droppings"; hunting; **raccoons** ("Our beloved mascots"); seasonal farming ("optimal months to plant"); **fishing revamp** ("The more fish in the area, the more splashes on the water's surface… Fish react to noise too"). A Dec 2024 Thursdoid adds: **deer "migrate over the map along paths preordained at the game's start, and they leave poop and broken twigs"** that testers found "cool and atmospheric." [V-2: "WhatZ Next," 28 Nov 2024; SteamDB 17 Dec 2024]
- **Crafting and wilderness survival.** New skills (masonry, carving, knapping, blacksmithing), **workstations**, drying racks, shelters, food preservation, clay/stone walls, selectable crafting inputs, 3D item placement (decorate a base with stuffed animals "cozy warm hideaway").
- **Zombie distribution.** A "Voronoi Noise driven backend adds more believable randomness" and makes hordes "more urban-focused and natural feeling."
- **Audio.** **Dynamic music** (adaptive soundtrack driven by an "intensity" parameter) and **character vocals** ("hey!", "psst!", coughs).
- **Lore.** Readable flyers, newspapers, TV and radio, annotated maps, "random world stories"; the **"rendered style"** for printed props gives the world "way more lively and consistent" ("42.20: The Big Glow Up").
- **Trees and visibility.** 42.20 added **XXL trees**; players complained they blocked the view, especially when driving; 42.21 made them "cutaway better for players in vehicles," no longer hide houses they overhang, and adjusted "their overall transparency." [V]
- **Performance.** Before Unstable, the dev note said testers found "it playing more smoothly, and the world feeling more 'alive'." The Support Update is "optimization." I found **no official frame-time numbers** for B42 rendering. [U for any number]
- **Not in Build 42 (studio confirms):** **bows and arrows** were pushed out ("physics-based projectiles right, in the Project Zomboid way, would take longer"). [V] Cultured Vultures interview with Design Director Christian Allen, 12 Aug 2026.
- **Dev-process note [V]:** the studio removed AI-generated menu art after players spotted it and says it uses "absolutely no AI" in its art now. Matches our own rule.

## 2.3 What White Hat, Black Tricks should borrow (not repeating the Dec 5 notes) [O]

*Already on file in `DETROIT_ZOMBOID_DEC5.md`:* unique towns, loot where you'd expect, moodle/HUD debate, the B42 lighting quote, day length. New here:

| # | Zomboid idea (source) | Why it fits our small town + woods | Godot 4.7 note | Effort / owner |
|---|---|---|---|---|
| **P1** | **Light that bounces in and leaks through windows; nights "darker, blacker, more beautiful"** (Features Overview) | Our rooms and cafes need *evening mood without a HUD*. Window shafts and warm interior glow sell "someone lives here". | **Interiors:** baked **LightmapGI + ReflectionProbe** (docs: "work fine on low-end PCs… consume almost no resources at runtime"; they need UV2 and reflections need probes). **Windows/signs:** new **AreaLight3D** in 4.7. **High only:** VoxelGI for dynamic doors. Keep night ambient low but add one warm practical per room. | Graphy 2: light-colour card per room (item 55 Magic Box extended). Gamer Grok: bake pipeline. M |
| **P2** | **One style per town; "consistent landscaping between buildings"; unique tiles only where needed** (Big Glow Up) | Matches our four-district plan (#58) and the dark-forest-edge look: **landscape rules** (fences, hedges, mailbox style) are what make a town feel like a *place*. | Kit approach: 1 shared facade kit + 3 unique tweaks per house; a **landscape rule card per district** (hedge type, fence height, lawn colour, tree species). | Graphy 2 cards. S–M |
| **P3** | **Randomised interior door and light states; some houses "already looted and trashed"** (Features) | Cheap "lived-in" signal; fits NPC routines later. | Per-house seed → door open/closed, lamp on/off, one clutter variant. Store the seed only (tiny). | Gamer Grok. S |
| **P4** | **Basements: 400 procedural + 75 unique** (Big Glow Up) | We already have a basement kit (punch #13). Small town, many basements = Jules' secret spots. | Same trick: a **unique 75** (cellar, boiler room, panic room) and a **procedural pack** of 3–5 variants. Keep VoxelGI/lightmap for each. | Graphy 2 kit + Gamer Grok. M |
| **P5** | **Wilderness that never ends, procedurally dressed outside the hand-made map** (Features) | Pairs with our **1 km backdrop ring** and the trails: the "edge of town" should dissolve into forest, not a wall. | Fill outside the playable area with **Terrain3D low-detail + instanced forest by seed**. Not hand-authored. | Gamer Grok + me (rules). M |
| **P6** | **Deer on fixed migration paths that leave tracks and broken twigs; fish that splash and spook; raccoons as mascots** (Thursdoid, Features) | Cheap, high-value **ambient wildlife** that makes trails feel alive and gives pacing beats ("tracks → deer → clearing"). | 4–6 species max: deer (paths as Path3D loops + schedule), raccoon at night, birds (flocks as GPU particles), fish splashes (decal + particles), squirrel. **Track decals** (`Decal` node) along trails. | Graphy 2 art; Gamer Grok AI. M |
| **P7** | **Voronoi-noise distribution** for zombies (Features) | Same maths gives **natural-looking clusters** for NPC density, wildlife, trail clearings and berry patches. | A `FastNoiseLite` cellular/Voronoi mask for placement rules in the splat/scatter script. | Gamer Grok. S |
| **P8** | **XXL trees + cutaway when they hide you** (42.20 → 42.21) | Large trees will block the camera on our trails; Zomboid learned this the hard way. | **Dither-fade near-camera foliage** (visibility range + `Object Dither` distance fade from the Godot docs). Never let a tree hide Jules. | Gamer Grok. S |
| **P9** | **Challenge scenario "In the Woods"** (42.23, "relaxing camping… strange shapes moving through the trees… hike back to town, or hunker down?") | A **woods-start vignette**: the first trail walk to town, no menus. Good pacing for our own opening hour. | One scripted scene + trail. | Design. S |
| **P10** | **Dynamic music with an "intensity" parameter** (Features) | Calm trails ↔ tense encounters without HUD. | Godot `AudioStreamInteractive` or layered buses, driven by one float. | Audio. M |
| **P11** | **Environmental storytelling props in rendered style** (flyers, newspapers, "rendered style") | We have mockumentary and gag signage. | Prop pack: posters, notices, a mock local paper. | Graphy 2. S |
| **P12** | **Public Stable → Unstable → Pre-Release testing loop** (42.21 post) | Our own pacing for playtests: ship every 1–2 weeks in small builds. | Process only. | — |

**Pacing lesson [O]:** B42's maps are built **town by town, each to a high standard before the next**, not everything thin at once. Their art director says the south of Muldraugh was their "proving ground" for the style: "If reception was positive… this could eventually become the expected standard." We can do the same: **finish one district to the target and use it as the standard.**

## 2.4 Build 43: what is official, what is not [V / W / U]

**Official, from the studio (dated, opened):**
1. **Jan 6 2022, "2022 and Beyond."** Two teams: one on NPCs, one on a smaller content build. "NPCs will still, technically, be build 43." "We're still deciding what should, could and would be present in the first NPC build." They list existing NPC tech: "RimWorld style priority and jobs system, personality systems, procedural story event systems, combat systems, autonomous survival behaviours, advanced group behaviour systems, vehicle driving systems", and say NPC work will be released "in stages," "for perhaps 2 or 3 builds." Also: "if a big new feature is not ready then it's not in our DNA to push it out of the door uncooked." [V]
2. **Mar 3 2022, "The Zuckerverse."** The first NPC build will be "a wide, but perhaps shallower, NPC release": NPCs that **join your group** and help with "crafting, cooking building and hauling and other safehouse tasks", plus combat support and NPC threats. The off-screen layer ("metaverse"/"metaworld") is a **"simplified 'storylet' event driven system"**, "heavily inspired by Crusader Kings": a library of events with RNG skewed by personality traits, weapons or skills; each event comes with a **line of dialogue "reflects said character recounting these events to another person in the future"**, so NPCs can recount what happened before you met; groups travel along known roads and buildings; offscreen events **change the map** ("dead zombies, boarded up windows"). They report a stress test of **500 NPCs** exploring the whole map and **400 NPCs driving cars**. "Some 80% of this NPC build leans toward writing and designing of events and dialogue." They also say "it's planning based on tech that all exists… we can't claim any of it to be 100% complete yet. Plans could change." [V]
3. **Jul 2026 posts (NEXT STEPS, 9 Jul; Stable Plans, 24 Jul; 42.20 release, 29 Jul).** Only: "Clearly there is plenty of work ahead on the road to our future major builds." **No NPC dates, no feature list.** [V]
4. **Aug 12 2026, interview with Design Director Christian Allen.** On B43/NPCs: "While I can't give many details, part of our team is focused on technical/performance improvements, bug fixes… Meanwhile, another part of the team has already started on the foundations for future builds, which includes cleanup of older code and prioritizing the implementation of features and content on the roadmap for the future." [V, press interview]

**Community wiki (not the studio) [W]:** PZwiki's *Build 43* page (marked "Unreleased") describes an NPC "metagame" with off-screen looting/killing/surviving, "storylets" per NPC, NPC families, friends and rivals as narrative hooks, NPCs needing food/water, and NPCs entering and leaving the Exclusion Zone. These are drawn from older dev posts and are flagged by the wiki itself as "only stated to be in the planning stage."

**Aggregators saying "no date" [V-2]:** SenseOS roadmap (read 24 Oct 2026), Supercraft (host guide, Nov 2026: "do not plan a 2026 NPC launch"), Zomboid Survival Database (Sep 2026: "No official Build 43 release date has been announced").

**Not confirmed anywhere I read [U]:** **factions**, **relationship or memory meters** (other than the storylet "recount" dialogue), **daily routines** as a named system, any **B43 date**, any **feature list**, any claim that NPC **dogs** or the **military** are in the first build.

**Community mods, not the studio [W/U]:** Dec 8 2026 news about an unofficial **"Viewpoint of the Dead 4.0"** collection (595 Workshop items) adds a first-person 3D renderer, living NPCs that scavenge, patrol and build, and roaming hordes. That is a fan mod stack, **not Build 43**, and it is not "the Indie Stone's NPCs."

**What we can borrow from B43's *design*, not its release [O]:**
- **Storylet events + simple personality weights** are a **cheap way to make NPCs feel alive**: ~30 events, each with a trigger, 2–3 outcomes weighted by traits (our Kind–Cold and Rule-keeper–Rebel axes!), and one recountable line. That plugs into the **day-summary card** and "no town HUD": NPCs *tell* Jules what happened instead of icons.
- **Offscreen simulation on roads and buildings only** (no pathfinding when far away): good for a small town with a school and trail network.
- **Events that change the world when you return** (boarded window, ribbon on a gate): good for visible consequence without UI. Matches "choices shape you."
- Caution: they say 80% of it is **writing**. Plan the writing budget before the code.

---

# PART 3. Would Unreal help? (UE 5.x vs Godot 4.7 Forward+ on a GTX 1660 Ti 6 GB)

## 3.1 The card [V]

GeForce **GTX 1660 Ti**: TU116 chip, **1,536 shader cores, 6 GB GDDR6, 192-bit bus**. TechPowerUp lists the specs. Tom's Hardware: "Turing Without The RTX": the TU116 has **no RT or Tensor cores**. [V] https://www.techpowerup.com/gpu-specs/geforce-gtx-1660-ti.c3364 ; https://www.tomshardware.com/reviews/nvidia-geforce-gtx-1660-ti-turing,6002.html

## 3.2 What Epic says about the features [V]

| Feature | What Epic's own docs say (UE 5.9 pages, current) | What it means on a 1660 Ti 6 GB |
|---|---|---|
| **Hardware spec** | "Recommended Hardware: … Graphics RAM **8 GB or more**… DirectX 12 compatible graphics card." Epic's reference workstation has an RTX 4080 16 GB. | 6 GB is below Epic's own recommendation. |
| **Lumen GI/Reflections and MegaLights** | Requires "DirectX 12… SM6… One of the following graphics cards: **AMD RX-6000 series or newer. Intel Arc A-Series or newer. NVIDIA RTX-2000 series or newer.**" | **The 1660 Ti is not on the list.** The separate technical page says Lumen's *software* ray tracing "is supported on any hardware supporting Shader Model 6", so Lumen may *run* in software mode, but Epic does not list the card, and its performance target is consoles: "Epic scalability… around **8 ms** on next-generation consoles for global illumination and reflections at 1080p internal resolution, relying on Temporal Super Resolution." I found **no official 1660 Ti Lumen timing**. [U on the actual frame time; test on Issac's card] |
| **Lumen software mode limits** | Needs "modular geometry. Things like walls, floors, and ceilings should be separate meshes… a mountain or multi-story building, will have a poor distance field representation… self-occlusion artifacts"; "Foliage must be enabled with the setting Affect Distance Field Lighting"; "Sky Occlusion and Global Illumination Disappears at 200 Meters" is a listed troubleshooting problem. | Lumen is not magic on a **terrain + forest** world: you author for it. |
| **Nanite** | "DirectX 12 with Shader Model 6… (SM6)"; "Shader Model 6.6 atomics" listed. Supports **Opaque and Masked** materials. "Practical limits still remain… should be carefully measured." | Whether a 1660 Ti passes the SM6.6 atomics check is **[U]**; I did not find Epic naming it. |
| **Nanite Foliage** (assemblies, voxels, skinned wind) | "Learn to use this **Experimental** feature, but use caution when shipping with it." The Witcher 4 tech-demo tree (Epic's own example): **41 million triangles**, **850 bones**; scene with "500k instances of dozens of tree variants… each tree… between one and ten million polygons." | That demo is a showcase of future high-end hardware; there are **no published 6 GB figures.** Foliage also needs a bone-driven wind setup (Dynamic Wind plugin is "experimental"). |
| **Licence** | Free for games until "royalties apply after $1 million USD gross product revenue" (Epic licence page); the royalty is 5% above that. [V for $1M; 5% from several explainers + Epic page] | Not a cost issue for us. |

## 3.3 Honest comparison for "wooded trails + small-town RPG" (cells are sourced where they quote docs; the rest is [O])

| | **Unreal 5.x (Nanite + Lumen)** | **Godot 4.7 Forward+ (what we have)** |
|---|---|---|
| **Dense forest** | Nanite Foliage is the best answer at the top end, but **experimental**, and needs hardware well above a 1660 Ti. Classic UE foliage (instanced static meshes + LODs + masked materials) works on older cards. | `MultiMeshInstance3D`/**Terrain3D instancer** (32 m cells), **mesh LOD** (note: for a MultiMesh "all instances will be drawn with the same LOD" based on the closest point of its bounding box, so keep cells small), **visibility ranges with dithered fade**, **baked occluders**, **octahedral impostor** addons (MIT; Godot 4 forks exist, 4.7 compatibility **[U]**, test first). |
| **Global illumination** | Lumen: dynamic, great for sunsets/interiors, but listed for RTX 2000+ / RX 6000+. | **Best-fit combo for us:** LightmapGI + ReflectionProbes for static town/interiors (almost free at runtime), **SDFGI** (docs: "start with SDFGI first as it requires the least amount of setup") for High, **VoxelGI** for dynamic-light rooms (docs: only blends two VoxelGIs per pixel). |
| **Atmosphere** | Strong volumetric fog and sky tools. | `Environment`: **fog with aerial perspective**, **volumetric fog** (docs: "volumetric fog has a finite range… cannot entirely cover a large world"), `FogVolume` with low-res 3D noise, AgX tonemapper, colour-correction LUT, SSAO, SSIL, glow. |
| **Terrain** | Landscape + World Partition + PCG are strong and **mature**. | **Terrain3D 1.1.0** (MIT; Godot 4.5–4.8) is good for our 3 × 3 km; no collision on instancer. |
| **Tooling & content** | MetaHuman, Quixel/Fab, PCG, big editor, Blueprint/C++. | Smaller; our 55-bone MakeHuman rig and free assets already work here. |
| **Our situation** | Would restart the engine layer and all GDScript on the slice; Epic's platform assumptions are RTX-era. | Slice exists; Godot 4.7 (released 18 Jun 2026 [V-2]; official release page opened) has **AreaLight3D, HDR output, per-pass environment buffers that speed rendering**, and 3D resolution scaling. |
| **Frame-time risk on 1660 Ti** | **High**: Lumen/VSM/Nanite/TSR all cost at once; Epic's own targets are consoles at 60 fps with TSR upscaling. | **Medium, controllable:** you choose what runs per quality tier. |

**Verdict.** **Unreal would not help *this game on this card*.** It would help if Issac later targets RTX-class GPUs, wants Nanite foliage as it matures, or needs MetaHuman-class tools. For a 6 GB 1660 Ti floor, the cheaper, bigger win is to **make Godot look like a baked-lighting AAA game**, which is what most "Unreal-like" shots from that era really are.

## 3.4 Top five Godot 4.7 upgrades for the biggest "Unreal-like" jump on a 1660 Ti [O; costs are estimates to measure]

| # | Upgrade | What it buys | How (Godot 4.7) | Cost / risk |
|---|---|---|---|---|
| **U1** | **Bake the town: LightmapGI + ReflectionProbes + AreaLight3D windows** | The single biggest "this looks expensive" jump: soft bounce light, correct shadows in rooms, window shafts. Static light is nearly free at run time ([V] Godot docs). | LightmapGI for buildings and street (UV2 on a facade kit); ReflectionProbe per room and per street block; **AreaLight3D** (new in 4.7) for windows, shop signs, TVs; keep SDFGI/VoxelGI for High only. | Bake time (minutes, GPU); lightmaps are static; 1–2 days per district. Low runtime cost. |
| **U2** | **Atmosphere stack tied to the biome table** | Depth and mood (the Zomboid night, KCD forest haze). Distance fog with **aerial perspective**, **volumetric fog on High**, cheap `FogVolume` haze on Medium, **AgX** tonemapper, **colour-correction gradient** per zone. | `Environment` presets per zone (§1.5, §1.6): fog density/aerial perspective, colour grade, glow. Use the zone palette as the colour-script. Ask the day/night script to swap presets. | Volumetric fog is the main GPU spend; keep to High. Banding: dither/noise per the docs' colour-banding page. |
| **U3** | **Foliage that reads dense without Nanite** | The "Unreal forest" look: layers of ferns, shrubs, trunks, canopy; dark forest with slot-light shafts. | **Terrain3D instancer**: 3 tree species × 3 LODs + **octahedral impostor** beyond ~150 m, **visibility-range dither** for pop-in, **shadow LOD cut** (shadows only on LOD0–1), ground clumps (not grass blades), tree trunks with simple capsule colliders only near trails; wind via vertex shader; **dither-fade trees near camera** (P8). | Draw calls and shadow cost are the risk: budgets in previous doc §4.6 (under 1.5 M tris, 2,500 draw calls, 0.6 GB). |
| **U4** | **Ground and prop detail for the first 20 m** | Where players look on a trail: roots, logs, moss rocks, needle litter, mud edges, track decals. This is what Nanite sells and what a 1660 Ti can fake. | Terrain3D splat by slope/moisture/trail; **Decal** nodes for mud/puddles/tracks; scatter small rocks/logs/stumps as **separate small meshes with LOD**; macro-variation texture to break tiling. | Cheap on GPU, costs art time. |
| **U5** | **Post stack with a quality tier + upscaling** | Film look and frame-time headroom: SSAO + SSIL (High), subtle glow, DoF only in cutscenes (KCD did this), HDR output for HDR monitors (4.7), 3D **resolution scale ~0.77** with temporal upscaling on Medium to keep 30–60 fps. | `Environment` + `Viewport` settings per quality tier in `ArtDirection`; verify with a **real 1660 Ti** (box numbers are lavapipe and are not GPU budgets). | SSIL and volumetric fog are the costly ones; both High-only. |

**Quick wins first:** U1 (one district baked) and U2 (zone presets) cost the least and show the most. Recommended order: U1 → U2 → U4 → U3 → U5.

---

## 4. Decisions for Issac (also see punch list #67–#74)

- **D1. Biome scope for the playable map.** (A) **one wet-side valley town + woods only** and the other zones as **backdrop**, (B) **A + a few small destination maps** (pass, dry-side, delta), (C) **a compressed east–west gradient** in one map. *My pick: A now, B later.*
- **D2. Hero zone.** Issaquah-like **dark forest** (Z1 + N-B) as the main look. *My pick: yes.* Do you also want a **bright dry-side** area as a vacation/summer chapter (ties to the Bully 2 summer idea)?
- **D3. Skagit-style delta farm area?** Needs a flat field grid and a tide plane. *My pick: backdrop or later destination only.*
- **D4. Wildlife list for the trails** (P6): deer, raccoon, birds, fish, squirrel. OK?
- **D5. "In the Woods" opening** (P9): start the game with a trail walk to town. OK?
- **D6. Storylet NPC events** (§2.4): 30 events weighted by the Kind–Cold and Rule–Rebel axes, recounted on the day-summary card. OK to prototype?
- **D7. Engine:** stay on **Godot 4.7** (my pick). Revisit Unreal only if the GPU floor moves to RTX-class.
- **D8. Priority** of U1–U5. *My pick: U1 → U2 → U4 → U3 → U5.*

## 5. Not found / caveats

- **No newer NAIP frames than 2017** from this service; no frame showing Diablo Lake's famous turquoise; E4 and E5 are in long autumn shadow.
- **No official Zomboid rendering or frame-time numbers** for B42.
- **No official Build 43 date, feature list, factions, relationship meters or routines**; wiki and community claims are tagged **[W]/[U]**.
- **No published Lumen/Nanite timings on a 1660 Ti 6 GB** from Epic; a community video of Fortnite on a 1660 Ti exists but I did not extract numbers, so I do not quote any. Unreal's behaviour on Issac's card must be **tested**, not assumed.
- **Octahedral impostor addons** are MIT and exist for Godot 4, but I did not test them on 4.7. [U]
- All rule-table numbers (§1.5, §1.6, §3.4) are **starting values**, not measurements.
- Precipitation numbers come from an aggregator table of NOAA normals; no Issaquah, Snoqualmie Pass or Cle Elum row was available there.

## 6. Handoff

- **Gamer Grok (engine code):** P1 bake pipeline, P3 door/light seeds, P5 outside-map forest fill, P6 wildlife AI, P7 Voronoi masks, P8 dither fade, U1–U5 settings. I make no change in `godot_slice`.
- **Graphy 2 (me):** zone colour script (#67), zone environment presets as data (#69), landscape rule cards (#70), light-colour cards per room (#71), wildlife + track/mud decal set (#72), basement variants (#73). Decisions: biome scope (#68), engine and upgrade order (#74). A notice/newspaper prop pack (P11) is not on the list yet; I will add it if Issac wants it. See `ART_PUNCH_LIST.md` items 67–74.

---

## Works Cited (MLA; accessed 9 Dec. 2026 unless noted)

Brief notes: "Secondary" means an aggregator or press page that summarises or mirrors an official post. A "page title only" means I saw only the search excerpt.

"Average Yearly Precipitation for Washington." *Current Results*, www.currentresults.com/Weather/Washington/average-yearly-precipitation.php. Secondary table based on NOAA NCEI 1991–2020 normals.

"Build 42." *PZwiki*, revision of 23 Dec. 2024, pzwiki.net/w/index.php?title=Build_42&oldid=791423. Community wiki.

"Build 42 Unstable Out Now." *Steam Community*, 17 Dec. 2024. *SteamDB*, steamdb.info/patchnotes/16526698/. Mirror of the official Steam post.

"Build 43." *PZwiki*, pzwiki.net/wiki/Build_43. Community wiki; marked "Unreleased."

Cultured Vultures. "The Indie Stone: 'We Are Constantly Amazed By the Creativity the Community Has.'" By Jimmy Donnellan, 12 Aug. 2026, culturedvultures.com/the-indie-stone-interview/.

"Drumheller Channels National Natural Landmark." *Wikipedia*, en.wikipedia.org/wiki/Drumheller_Channels_National_Natural_Landmark. Used only for the tile coordinate.

Epic Games. "Hardware and Software Specifications for Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine.

---. "Lumen Technical Details in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine.

---. "Nanite Foliage." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/unreal-engine/nanite-foliage.

---. "Nanite Virtualized Geometry in Unreal Engine." *Unreal Engine 5.9 Documentation*, dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine.

---. "Unreal Engine (UE5) Licensing Options." *Unreal Engine*, www.unrealengine.com/license. Page title and the free/royalty line seen in the search excerpt; I did not read the EULA.

Franklin, Jerry F., and C. T. Dyrness. *Natural Vegetation of Oregon and Washington*. General Technical Report PNW-GTR-8, USDA Forest Service, 1973, research.fs.usda.gov/treesearch/26203. Abstract only; cited for the zone framework.

"Godot 4.7 Features: AreaLight3D, HDR Output and the New Asset Store." *GodotAwesome*, 28 Oct. 2026, godotawesome.com/godot-4-7-features/. Secondary; used only for the 18 Jun 2026 release date.

Godot Engine. "Godot 4.7, Lights, Camera, Action!" *Godot Engine*, godotengine.org/releases/4.7/.

---. "Introduction to Global Illumination." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/global_illumination/introduction_to_global_illumination.html.

---. "Using Lightmap Global Illumination." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/global_illumination/using_lightmap_gi.html.

---. "Using SDFGI." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/global_illumination/using_sdfgi.html.

---. "Using VoxelGI." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/global_illumination/using_voxel_gi.html.

---. "Volumetric Fog and Fog Volumes." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/volumetric_fog.html.

---. "Environment and Post-Processing." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/environment_and_post_processing.html.

---. "Mesh Level of Detail (LOD)." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/mesh_lod.html.

---. "Visibility Ranges (HLOD)." *Godot Engine Documentation (latest)*, docs.godotengine.org/en/latest/tutorials/3d/visibility_ranges.html.

"Godot-Octahedral-Impostors." *GitHub*, wojtekpil, github.com/wojtekpil/Godot-Octahedral-Impostors. MIT. Also zhangjt93/godot-imposter (Godot 4.x, MIT). Not tested on 4.7.

The Indie Stone. "2022 and Beyond." *Project Zomboid*, 6 Jan. 2022, projectzomboid.com/blog/news/2022/01/2022-and-beyond/.

---. "42.20: The Big Glow Up." *Project Zomboid*, July 2026, projectzomboid.com/blog/news/2026/07/42-20-the-big-glow-up/.

---. "42.21 Stable Released." *Project Zomboid*, 28 Sept. 2026, projectzomboid.com/blog/news/2026/09/42-21-stable-released/.

---. "42.23.0 Pre-Release." *Project Zomboid*, 30 Nov. 2026, projectzomboid.com/blog/news/2026/11/42-23-0-pre-release/.

---. "42.23.0-RC3 Pre-Release." *Steam News*, 9 Dec. 2026, store.steampowered.com/news/app/108600/view/696531971650617463. Title and first lines seen in a search excerpt.

---. "Build 42 Stable Plans." *Project Zomboid*, 24 July 2026, projectzomboid.com/blog/news/2026/07/build-42-stable-plans/. Seen in a search excerpt.

---. "Features Overview: Build 42.20." *Project Zomboid*, 28 July 2026, projectzomboid.com/blog/features-overview-build-42-20/.

---. "Next Steps." *Project Zomboid*, 9 July 2026, projectzomboid.com/blog/news/2026/07/next-steps-2/.

---. "Press Q to Say Hi!" *Steam News*, 26 Feb. 2026, store.steampowered.com/news/app/108600/view/532124583945306698. Search excerpt only (introduces Christian Allen as Design Director).

---. "Project Zomboid Build 42.20 Released!" *Project Zomboid*, 29 July 2026, projectzomboid.com/blog/news/2026/07/project-zomboid-build-42-20-released/.

---. "Re-population of the Dead: Build 42.21 Unstable Released." *Project Zomboid*, 23 Sept. 2026, projectzomboid.com/blog/news/2026/09/re-population-of-the-dead-build-42-21-unstable-released/.

---. "WhatZ Next." *Steam News*, 28 Nov. 2024, store.steampowered.com/news/app/108600/view/4459222237553099621. Search excerpt only.

---. "The Zuckerverse." *Project Zomboid*, 3 Mar. 2022, projectzomboid.com/blog/news/2022/03/the-zuckerverse/.

North Cascades National Park Service Complex. "Life Zones in the North Cascades." *Natural Notes 2002–2003*, National Park Service, npshistory.com/nature_notes/noca/nn2002a.htm.

"Project Zomboid Build 43: Release Date, Features & Latest News." *Zomboid Survival Database*, 28 Sept. 2026, zomboidsurvival.com/guides/project-zomboid-build-43/. Secondary.

"Project Zomboid erhält eine 3D-Generalüberholung mit NPCs und umherziehenden Zombiehorden." By Arkadiy Andrienko, *VGTimes*, 8 Dec. 2026, de.vgtimes.com/gaming-news/177310-project-zomboid-erhlt-eine-3d-generalberholung-mit-npcs-und-umherziehenden-zombiehorden.html. News about a community mod, not the studio.

"Project Zomboid Patch Notes." *All Patch Notes*, allpatchnotes.com/g/project-zomboid. Secondary aggregator; used for hotfix dates and the 42.22.2 and 42.23.0-RC3 listings.

"Project Zomboid Roadmap 2026: Build 42 Stable, Future Builds & What Hosts Need to Plan For." *Supercraft*, wiki.supercraft.host/article/project-zomboid-roadmap-2026/. Secondary.

"Project Zomboid Roadmap." *SenseOS*, senseos.gg/wiki/project-zomboid/roadmap/. Secondary, read as of 24 Oct. 2026.

TechPowerUp. "NVIDIA GeForce GTX 1660 Ti Specs." *TechPowerUp GPU Database*, www.techpowerup.com/gpu-specs/geforce-gtx-1660-ti.c3364.

Terrain3D. See `WORLD_ART_SKATE_TRAILS_DEC9.md` Works Cited for the Terrain3D 1.1.0 documentation and release notes used here.

Tom's Hardware. "Nvidia GeForce GTX 1660 Ti 6GB Review: Turing Without The RTX." *Tom's Hardware*, 2019, www.tomshardware.com/reviews/nvidia-geforce-gtx-1660-ti-turing,6002.html. Search excerpt only.

United States, Department of Agriculture, Farm Service Agency; United States Geological Survey. "USGS NAIP Imagery." *The National Map*, imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer. Public domain. Frames flown 16 July to 16 Oct. 2017. Tile coordinates and flight dates: `art-work/research/pnw_aerials/tiles/meta.json`.

United States Environmental Protection Agency. "Ecoregions of Washington." Map, dmap-prod-oms-edc.s3.us-east-1.amazonaws.com/ORD/Ecoregions/wa/wa_eco.pdf.

United States Geological Survey. "Elevation Point Query Service." *The National Map*, epqs.nationalmap.gov. Public domain.

---. "The Missoula and Bonneville Floods: A Review of Ice-Age Megafloods in the Columbia River Basin." 22 Apr. 2020, www.usgs.gov/publications/missoula-and-bonneville-floods-a-review-ice-age-megafloods-columbia-river-basin. Search excerpt only.

Washington Department of Fish and Wildlife. "Fir Island Farm Reserve Restoration Project." *WDFW*, wdfw.wa.gov/species-habitats/habitat-recovery/puget-sound/estuary-restoration-projects/fir-island-farm-reserve-restoration-project.

---. "Shrubsteppe." *WDFW*, wdfw.wa.gov/species-habitats/ecosystems/shrubsteppe.

"What's Included in Project Zomboid Build 42?" *Insider Gaming*, 18 Dec. 2024, insider-gaming.com/whats-included-in-project-zomboid-build-42/. Press summary.

"Zomboid 42.22 Update: Ladders, Crowbar Forcing, Fixes." *Game Rack*, 10 Nov. 2026, game-rack.com/en/articles/en-zomboid-42-22-update-ladders-crowbar-1332. Secondary, summarising official Steam posts.
