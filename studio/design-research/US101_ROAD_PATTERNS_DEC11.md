# US 101 road patterns, Port Angeles to Hoquiam (Dec 11, 2026)

Map data: © OpenStreetMap contributors, Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright.
Fetched through the Overpass API on Dec 11, 2026 and cached in `/workspace/shared-tools/region_sim/data/osm_us101/`
(see `LICENSE_OSM.md` there). This note and the charts are derived statistics and pictures drawn from that data. The
game ships **only the numbers** (`profiles/olympic_101.json`); no OSM geometry goes into any build. If the cache folder
or the maps in `us101_road_patterns/` are redistributed, the ODbL attribution and share-alike apply.

Why we looked: the region simulator draws towns and highways between them, but the stretches between towns were bare.
A real rural highway is mostly side roads, so we measured one. The pictures are in `us101_road_patterns/`.

## What was measured

US 101 from Port Angeles west by Lake Crescent, Sappho, Beaver and Forks, south by Kalaloch and Queets to Amanda Park,
Humptulips and Hoquiam: 257.4 km of route. Every mapped road within about 4 km of the highway was pulled (9,160 ways,
about 3,770 km of road, band area about 1,916 km²), plus the spur roads to Joyce, Clallam Bay, Neah Bay and La Push.
For each place a side road leaves 101, we followed that road out up to 5 km to see whether it ends, loops back, or
forks, and tagged it as a driveway, farm lane, logging spur, trailhead road, resort lane, connector or subdivision street.

Pictures: `us101_corridor_map.png` (whole corridor), `us101_town_closeups.png` (Port Angeles, Forks, Amanda Park,
Hoquiam), `us101_side_road_spacing.png`, `us101_side_road_kinds.png`, `us101_town_patterns.png`, and the
`seed7_before_after_*.png` pair showing what the simulator now does with it.

## The short version

Outside the towns, 101 has a side road about every 320 m (the median), but the spacing is lumpy: a quarter of the
gaps are under 125 m (driveway clusters, little streets) and a tenth are over 1.1 km. Near a town the gaps shrink to a
median of 190 m. Real "nothing" stretches exist but are short: 57 gaps of 1 km or more in 257 km, only 9 of 3 km or
more, and the longest is 5.9 km, between Port Angeles and Lake Crescent. Almost half the highway length sits inside
gaps of a kilometre or more, so the road feels empty even though it is not.

## Junction spacing along the highway

| context | median gap | middle half | 90th percentile |
|---|---|---|---|
| open road | 323 m | 124 to 671 m | 1,124 m |
| the 2 km before or after a town | 191 m | 67 to 398 m | 848 m |
| inside a town frontage (Port Angeles) | about 43 m | | |
| inside a town frontage (Forks) | about 58 m | | |
| inside a town frontage (Hoquiam) | about 35 m | | |

The open-road count is about 20 side roads per 10 km when driveways are included. Driveways come in small clusters
(71 clusters, usually one or two, a median 190 m across, about 1 km apart). Section by section the density runs from
about 13 junctions per 10 km (Lake Crescent to Sappho, Forks to Kalaloch, Amanda Park to Humptulips) up to 27 per
10 km on the approach out of Port Angeles and 34 per 10 km on the short Sappho to Beaver stretch.

## What the side roads are

Share of side roads leaving the open highway (counted by what the road turns out to be):

| kind | share | dead-end | loops back | forks | typical reach |
|---|---|---|---|---|---|
| logging spur (track, forest road) | 28% | 65% | 34% | 74% | 2.0 km, often more |
| driveway or short drive cluster | 26% | 69% | 29% | 5% | 100 m |
| farm lane | 21% | 71% | 24% | 25% | 330 m |
| subdivision street | 18% | 40% | 60% | 92% | 2.2 km (a little network) |
| connector (tertiary or better, links on) | 4% | 35% | 60% | 85% | 4.5 km+ |
| resort lane (lodge, campground) | 3% | 74% | 0% | 21% | 260 m |
| trailhead road | under 1% | | | | 2.7 km |

Overall about 62% of side roads are dead ends. By length, the road network off the highway is dominated by `highway=track`
(55% of side-road kilometres), then service (16%), unclassified (11%), residential (10%), tertiary (4.5%), driveway
(1.8%) and secondary (1.2%). Forest and logging roads average 0.68 km per square kilometre in the band, and they
concentrate where the timber is: Queets to Amanda Park (42 forest-road junctions), Humptulips to Hoquiam (25) and
Forks to Kalaloch (22). Trailheads are
mapped about 8 per 100 km but mostly sit 0.4 to 3 km off the highway, so only a few show up as a road leaving 101 directly.

## Towns and how they meet the highway

All metrics are inside a circle around each place. "Grid alignment" is 1 for a perfect rectangular grid and near 0
for random angles. Block length is node to node along streets.

| place | type in the game | block (median) | junctions per km² | dead ends | loops | grid | T-junctions |
|---|---|---|---|---|---|---|---|
| Port Angeles | grid city | 57 m | 63 | 25% | 0.29 | 0.64 | 59% |
| Hoquiam | river mill town | 54 m | 53 | 19% | 0.26 | 0.35 | 70% |
| Forks | highway strip | 74 m | 30 | 32% | 0.18 | 0.60 | 82% |
| Neah Bay / Clallam Bay | coast strip | 66 m / 58 m | 27 / 22 | 29% / 32% | 0.18 / 0.19 | 0.21 / 0.45 | 82% / 86% |
| Humptulips, Kalaloch, Queets | crossing hamlet | 60 to 120 m | 14 to 20 | 31 to 41% | 0 to 0.21 | 0.38 to 0.58 | 90%+ |
| Amanda Park | lake hamlet | 61 m | 11 | 41% | 0 | 0.31 | 97% |
| Sappho, Joyce | roadside | 110 to 215 m | 7 to 12 | 50 to 57% | 0 | 0.33 | 90%+ |

* **Port Angeles** is a real grid: the blocks run at about 63° to north and sit within 4° of US 101's own direction
  as it comes through town, so the highway is one of the grid's own streets (on the close-up it shows as two parallel red lines downtown).
  The grid breaks up into curved residential streets at the edges and at the bluff to the sea.
* **Forks** is a strip. 101 runs straight north to south and about 42 side streets meet it in 3.6 km (one every
  58 m), nearly all T-junctions. The blocks behind the strip are a loose grid (0.60) with a lot of dead-end cul-de-sacs
  (32%) and the odd service road off the back.
* **Hoquiam** is a river grid, tight (54 m blocks, 53 junctions/km²) with a lot of loops, but the grid is bent by the
  Hoquiam and Chehalis rivers and the hills, so it is only a loose alignment (0.35) and it meets the highway at about
  25° off.
* **Amanda Park**, Humptulips, Queets, Kalaloch and Sappho are cluster villages: a handful of streets, dead ends in
  40% or more of cases, almost all T-junctions, one real intersection every 100 to 150 m along the highway.
  Lake Crescent has only the lodge road, so it doesn't count as a town.

## Bridges and crossings

101 crosses 39 mapped bridges in 257 km (about 15 per 100 km), median 46 m, mean 74 m, the longest around 174 m. About
3 bridges for every 100 km of side road too, so many branch roads cross a creek just off the highway. The Overpass
query returned river *centrepoints* rather than lines, so we count crossings as bridges.

## Services

Fuel stops sit in clumps: 16 stop sites in the corridor, 10 of them inside the main towns, the rest scattered. The
median gap between sites is 3.3 km, but the 75th percentile is 30 km: nothing for a long way, then a cluster. There are
about 4 roadside hamlets outside towns per 100 km (Elwha, Fairholm, Ruby Beach, Neilton, Axford, New London). About 24
lodging clusters (motels, RV parks, campgrounds), several at Lake Crescent and the Hoh, Kalaloch and Quinault.

## How the simulator uses it

* `profiles/olympic_101.json` carries these numbers: the gap table for open and approach stretches, the kind mix, each
  kind's length, dead-end, loop and fork shares, gas-stop and hamlet spacing, and a street preset per settlement type.
* `region-sim run --corridor-profile olympic_101` fills each highway link between towns with branch roads drawn from
  those tables, never into water, steep ground, or zoned land; towns pick one of four street presets (grid city, highway
  strip, lake hamlet, river mill town) plus a crossing hamlet preset.
* `region-sim corridor build-profile` rebuilds the profile from the cached data.
* Gas stops and hamlets use the measured spacing divided by 8, since a game link of 3 km stands for about 24 km of the real highway.

## Limits and honest caveats

* OSM is community-drawn. Logging tracks are often mapped heavily (or abandoned and gated), so side-road *counts*
  lean toward tracks; the forest stretches look busier on the map than a driver would feel.
* Reach was capped at 5 km, so very long logging networks all read as "5 km".
* River centrelines were not fetched as lines; crossings are counted by bridge.
* Town centres use the mapped OSM place nodes where they exist and a hand-set point otherwise; town radii are our choice (400 m to 2.6 km).
* Lake Crescent's town metrics are not meaningful (a single lodge road).
* Numbers come from one snapshot (Dec 11, 2026). Re-fetching later will change them slightly.
* The generated roads are **invented**; they follow the shape and rhythm of the real corridor, not its geometry.
