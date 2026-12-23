# Deep Dive 11 — Kingdom Come: Deliverance (2018)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md`
- `/workspace/college-hacker-game/art-work/research/PA_SEATTLE_TOWN_MICROPATHS_DEC10.md`
- `/workspace/college-hacker-game/art-work/research/PNW_AERIALS_PZ42_43_UE5_DEC9.md`

---

## 1. Making Of
- **Studio:** Warhorse Studios (Prague, Czech Republic), directed by Daniel Vávra; published by Deep Silver.
- **Engine:** **CryEngine 3** (chosen when UE4 was not yet available, specifically for CryEngine's real-time SVOGI — Sparse Voxel Octree Global Illumination — and lush European forest rendering) ([GameSpace Tech Interview](https://gamespace.com/featured/kingdom-come-deliverance-the-tech-behind-henrys-quest/); [CryEngine Developer Insights](https://www.cryengine.com/news/view/developer-insights-kingdom-come-deliverance)).
- **Art pipeline & terrain:** Built directly from real-world 15th-century Bohemian topography (Sázava river valley aerial/elevation data), layered with multi-tier vegetation (canopy trees, understory saplings, ferns, roadside nettles, grass medians down dirt wagon tracks) and physically based natural daylight.
- **Sources:**
  - *Kingdom Come: Deliverance – The Tech Behind Henry's Quest* (GameSpace, 2018) — https://gamespace.com/featured/kingdom-come-deliverance-the-tech-behind-henrys-quest/
  - *CryEngine Developer Insights: Kingdom Come: Deliverance* — https://www.cryengine.com/news/view/developer-insights-kingdom-come-deliverance
  - *KCD Video Update #1: Our World* (Warhorse Studios) — https://www.youtube.com/watch?v=XAbHmE73p7o

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *Kingdom Come Deliverance Gameplay Walkthrough FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=9AMPPZqZ2VY (**30.0 minutes**, 15:00–45:00, 20 sampled frames) — Contact sheet: `sheets/11_kingdom_come_deliverance_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Trails & real terrain (key Issac reference!):** Look at `27:43`, `35:18`, `38:20`, and `39:51`: roads and footpaths never look like flat painted stripes. Dirt tracks have **wheel ruts, grass strips growing down the center median, uneven mud-to-weed transitions, and organic fence/hedge edges** curving over real rolling hills.
- **Camera & movement:** Grounded first-person walking with physical head-bob and full-body arms/hands in frame (`23:10`, `33:47`), cutting smoothly into third-person dialogue shots (`17:06`, `18:37`, `26:12`, `41:22`).
- **Lighting & faces:** Natural, slightly overcast Central European daylight (`21:39`, `26:12`, `30:45`) that avoids fake neon saturation, paired with warm forge/hearth interiors (`41:22`) and dim timber rooms (`29:14`, `36:49`). Faces are grounded and unglamorous — ordinary people rather than supermodels.
- **UI:** Ultra-clean narrow top compass bar (`24:41`, `27:43`) and slim bottom health/stamina bars — almost zero screen clutter while exploring.
- **What works / what doesn't:** Works: best-in-class natural dirt trails, organic hillside village placement, believable foliage layers, ultra-clean exploration HUD. Doesn't work as well: dialogue camera cuts can feel stiff when NPCs stand in rigid lines (`21:39`), and CryEngine's heavy foliage was notorious for CPU/GPU draw-call bottlenecks at launch.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Warhorse Studios had to modify CryEngine (originally built for corridor shooters like *Crysis*) into a full RPG engine with layered clothing/armor (16+ slots), NPC daily schedules, and dense forests. Their breakthrough for believable woods was **strict botanical layering** (tall beech/spruce + mid-height shrubs + ground cover + fallen logs + worn footpaths) driven by terrain slope and moisture masks ([CryEngine Insights](https://www.cryengine.com/news/view/developer-insights-kingdom-come-deliverance)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Real-terrain wooded trails with grass medians & messy edges:** For the forested trails and hillside paths around Harbor End (Issaquah/Port Angeles inspiration), blend at least 3 terrain splat layers (packed dirt, damp gravel/mud, mossy grass) with a grass-tuft MultiMesh3D along trail shoulders and center medians — never hard-edged painted roads.
- **Borrow — 3-tier PNW forest layering:** Use instanced `MultiMeshInstance3D` for Douglas fir/cedar canopy, salal/sword-fern understory, and fallen-needle ground decals so woods feel thick and authentic within our GTX 1660 Ti 6 GB budget.
- **Borrow — Slim top compass bar:** Keep exploration HUD unobtrusive like KCD's narrow top strip when walking trails.
- **Do NOT borrow:** Don't copy KCD's stiff standing-line dialogue blocking or ultra-slow hardcore survival pacing.
