# Deep Dive 18 — Cities: Skylines II (2023)

**Builds on existing project research:**
- Previously only checked briefly from Paradox patch notes (Dec 14); this file is our first full deep dive.
- Related town-layout notes: `/workspace/college-hacker-game/art-work/research/PA_SCALE_MAP_DEC11.md`, `/workspace/college-hacker-game/art-work/research/GAME_MAP_SIZES_DEC9.md`

---

## 1. Making Of
- **Studio:** Colossal Order (Tampere, Finland); published by Paradox Interactive (2023).
- **Engine:** **Unity (HDRP + DOTS/ECS)** — Colossal Order built a custom **road-spline and zoning backbone** where roads automatically generate sidewalks, curbs, utility pipes, intersections, roundabouts, and dirt/gravel terrain blending along edges ([Game Developer — Roads as Backbone](https://www.gamedeveloper.com/design/how-colossal-order-turned-roads-into-the-backbone-of-cities-skylines-ii); [Colossal Order Dev Diary #1: Road Tools](https://colossalorder.fi/news/development-diary-1-road-tools/)).
- **Art pipeline & look:** Grounded Nordic/North-American urban realism — muted realistic asphalt, subtle curb wear, soft coastal haze, realistic parcel/lot zoning proportions, and clean seasonal daylight.
- **Sources:**
  - *How roads and roundabouts became the 'backbone' of Cities: Skylines II* (Game Developer) — https://www.gamedeveloper.com/design/how-colossal-order-turned-roads-into-the-backbone-of-cities-skylines-ii
  - *Development Diary #1: Road Tools* (Colossal Order) — https://colossalorder.fi/news/development-diary-1-road-tools/
  - *Colossal Order's biggest mistake working on CS2? Banking on not-quite-ready Unity features* (Rock Paper Shotgun) — https://www.rockpapershotgun.com/colossal-orders-biggest-mistake-working-on-cities-skylines-2-banking-on-not-quite-ready-unity-features

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *Cozy Real-time City Build | Cities: Skylines II Longplay (No Commentary)* — https://www.youtube.com/watch?v=49HOm2V3OCM (**30.0 minutes**, 10:00–40:00, 20 sampled frames) — Contact sheet: `sheets/18_cities_skylines_ii_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Road & lot geometry (key lesson!):** Look at `13:37`, `16:39`, `18:10`, `28:47`, and `31:49`: even from aerial distance, towns look instantly believable because of **road hierarchy** (arterial boulevard → collector street → residential lane → dirt driveway) and **parcel-depth rhythm** (front yard setback, driveway, house, backyard fence, tree buffer) curving smoothly to follow coastal waterlines (`18:10`, `31:49`).
- **Terrain-to-road edge blending:** Rural and edge-of-town roads (`13:37`, `16:39`) blend softly into dirt shoulders and grass verges instead of cutting razor-sharp rectangular strips into terrain.
- **Lighting & atmosphere:** Soft coastal sky haze (`28:47`, `30:18`, `31:49`) separates foreground neighborhoods from distant trees and water cleanly.
- **What works / what doesn't:** Works: realistic road hierarchy, curb/intersection geometry, coastal town setback rhythm, soft atmospheric distance haze. Doesn't work as well: launch-era over-detailed citizen meshes (famously rendering individual teeth on tiny pedestrians!) tanked GPU performance — a classic lesson in LOD discipline.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Colossal Order candidly acknowledged that banking on unfinished Unity HDRP/DOTS features and shipping without aggressive character/prop LODs caused severe launch performance pain, forcing months of post-launch LOD and virtual-texturing fixes ([Rock Paper Shotgun](https://www.rockpapershotgun.com/colossal-orders-biggest-mistake-working-on-cities-skylines-2-banking-on-not-quite-ready-unity-features)). Meanwhile, their road-spline toolset succeeded because intersections, roundabouts, and curb cuts auto-conform to underlying terrain.

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Road hierarchy & curb-verge blending:** Give Harbor End distinct road widths and edge treatments: paved downtown main street with concrete curbs, campus pedestrian brick paths, residential streets with grass parking strips, and gravel/dirt shoulders on the wooded hills.
- **Borrow — Lot setback & roofline rhythm:** Stagger house/shop setbacks slightly and vary gable/flat rooflines along Harbor End's blocks (`18:10`, `31:49`) so streets feel organically grown like Issaquah/Port Angeles rather than copy-pasted boxes.
- **Borrow the cautionary tale — Strict LODs on GTX 1660 Ti 6 GB:** Never render high-poly teeth, fingernails, or dense interior props on distant NPCs; enforce Godot `visibility_range` / mesh LOD tiers from day one.
- **Do NOT borrow:** Don't build a top-down city-builder UI or oversized highway interchanges.
