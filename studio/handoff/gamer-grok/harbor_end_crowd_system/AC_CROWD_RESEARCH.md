# Assassin's Creed crowd systems → Harbor End crowd kit
Graphy 2 (Graphics & Art Direction) · Dec 16, 2026 (PT) · for *White Hat, Black Tricks* (Godot 4.7.2 Forward+, GTX 1660 Ti)
We borrow the ideas only. No Ubisoft code, art, names or text are copied.

## Summary in plain words
Assassin's Creed (AC) doesn't run thousands of real NPCs. It runs a few smart ones near you, a cheaper copy of them a bit further out, and very cheap stand-ins far away, and it swaps people between those levels without you noticing. It makes streets feel alive by putting tagged spots in the world (shops, performers, things to look at) that pull people in. And it keeps walkers from jamming by letting fast walkers pass and by just nudging people apart instead of running physics. We built all four of those ideas into the Harbor End crowd.

## 1. Distance / ring LOD ("AI LOD", not just mesh LOD)
**Verified (AC Unity, GDC 2015, François Cournoyer, "Massive Crowd on Assassin's Creed Unity: AI Recycling"):**
- Unity was built around a limit of **40 real AIs and 120 high-res models**, and still put **10,000 crowd NPCs on screen** [1].
- The crowd is split into three "bulk" tiers by distance [2][3]:
  - **Autonomous bulk (< 12 m):** the full NPC, ~20k polys, ~300 bones, all features, 500 µs-5 ms CPU each, max 40.
  - **Puppet bulk (12-40 m):** high-res look, but the simple low-res brain (< 150 µs each).
  - **Low-res bulk (> 40 m):** ~1,700-2,000 polys, **11 bones**, simplified animation (hands don't move), very basic reactions, < 25 µs each. 29 swap patterns.
- Low-res bulks skip Havok. They use a 2D spatial-partition map for queries, and on contact they **just shift position, with no reaction**. They move only along predefined navmesh paths [2].
- "Shepherds" host and drive groups of bulks, and level designers set density, spawn points and shepherd scripts [2][3].
- When a bulk has to do something complex, it is fully **replaced by a real NPC with the same look and state** [3].
- Unity's crowd team described a "bolt crowd" flow layer that real AIs dip in and out of: "If they go away from you they become part of that bolt crowd, and when they step out, boom, full AI" [4].
- Rendering: Unity's GPU-driven pipeline (mesh clusters, GPU culling, heavy batching) was built partly for "massive crowds" [5].
- *Note:* the "How Games Work" summary says 60 real NPCs [3]. The GDC abstract says 40 [1], and we use the GDC number.

**Borrow → Godot:** `harbor_crowd_manager.gd` runs three rings around the active camera, with 2 m hysteresis:
- **Tier 0 (0-24 m):** full rig, 60 Hz steering, every-frame animation, life spots, and a head/spine turn toward the partner or window.
- **Tier 1 (24-55 m):** same rig, steering throttled to 10 Hz (movement still integrated every frame, so it stays smooth), animation stepped at 20 Hz, no head IK.
- **Tier 2 (55-140 m):** one `MultiMeshInstance3D`. A 144-tri walker swings its legs and arms in the vertex shader (0 bones, which is the "11-bone low-res bulk" idea taken further). It draws in **1 draw call**.
- A rigged agent that walks past 55 m hides its body and takes a MultiMesh "proxy" slot with the same jacket tint, which is the bulk ↔ puppet swap.
- Our rings are wider than AC's 12/40 m because the street is a long downhill sight-line.

## 2. Smart objects / ambient life spots
**Verified:**
- AC Unity (GDC 2015, Christine Blondeau, "Designing Systemic Crowd Events") splits NPC behaviour into three kinds [6]:
  - **Wanderers:** aimless walkers whose density and direction designers paint.
  - **Object Carriers:** people with a job of carrying things from A to B.
  - **Crowd Stations:** people who stop others and draw interest, like shop criers, performers and street cranks. Most employed NPCs get a Crowd Station.
- On top of that there is an interaction layer: people who know each other greet or argue, a wanderer drawn to a shop chats with the owner, and couples may walk off hand in hand [6].
- Unity's crowd team: "We have over 500 types of crowd life… Different elements will be stimuli that attract crowd" (markets, kitchens, tanneries) [4].
- AC II added **"cycle breakers"** (a cough or a hand gesture every few minutes) and a **"look axis"** system, so NPCs stare at landmarks, at the player or at each other [7].

**Borrow → Godot:** `crowd_life_spot.gd` is a `@tool` `Node3D` marker with:
- a type: `WINDOW_SHOP`, `CHAT_PAIR`, `LEAN_CURB`, `AWNING_SHELTER` or `PHONE_PAUSE`
- a facing direction (local +Z)
- an occupancy lock (claim/release) and a re-use cooldown
- min/max dwell time
- `start_occupied` for set dressing

How it plays out:
- Walkers check every 1.5-3.5 s (`spot_interest` 22 %) for a free spot 2-16 m ahead on their own sidewalk. They claim it, walk to it, face it and dwell.
- `CHAT_PAIR` spots take two people facing each other. They are only claimed by a **walking pair** (who stop together) or by someone joining a person already waiting, which is the "people who know each other" beat.
- Head-look ("look axis") targets: the chat partner's head, the shop window (with a slow scan along the glass), a 0.5 rad head-down for phone pauses, and random glances or a look at your walking buddy every 4-9 s (cycle breaker).
- 20 spots are placed along TIDELINE CAFE, OLYMPIC HARDWARE, HARBOR END BOOKS, NETSIDE REPAIR, the awnings, the cherry tree and the rockery curb.

## 3. Sidewalk flow, flocking & avoidance
**Verified:**
- AC II's crowd lead (Chris Weiler) said AC1 had traffic-jam "shockwaves" when walkers moved at different speeds. The fix was to make NPCs "mindful drivers" who **let faster walkers pass**, plus **wider streets** [7].
- AC Unity described crowd motion as flock-like ("bolt crowd") [4]. Its low-res bulks resolve contacts by a simple position shift and follow predefined paths, with no per-NPC physics [2].
- AC Mirage (Ubisoft Bordeaux): AC II's "pattern of NPCs grouping in their lane… was a bit artificial". Mirage moves to a more organic, Unity-like approach, aiming for a "richer and denser" Baghdad [8].

**Borrow → Godot** (`harbor_crowd_agent.gd`, steering in the street's lane space):
- **Bidirectional keep-right lanes** on both sidewalks: near side x 0.9 uphill / 1.75 downhill, far side x −12.7 uphill / −11.2 downhill. Each person gets ±0.22 m lane jitter.
- **Head-on dodge:** both people step to their own right when someone is coming at them within 3.6 m.
- **Overtake:** a faster walker eases off 15 % and slides left to pass instead of stacking up (Weiler's anti-jam rule).
- **Separation:** a quadratic falloff within 1.5 m, with standing people as stronger obstacles. Then a **contact pass** nudges anyone closer than 0.55 m apart (AC's "just shift position").
- **Player parting:** within 1.9 m people slow to as little as 55 % speed and slide aside. A **shoulder bump** under 0.62 m makes them stagger and glance at you, and it is counted in `bumps`.
- **Static obstacles:** the utility poles at x 2.7 are circles. Sidewalk clamps keep bodies off the brick curb and out of the storefront glass.
- **No NavMesh queries per pedestrian:** a 2 m uniform grid answers neighbour queries, and the street frame handles the 4° slope. Measured: **0.73-0.88 ms per 60 Hz tick for all 28 rigged agents + 44 far walkers, including the test's own checks** (on the build box CPU).
- **Walking pairs** hold a 0.72 m side offset and match speed, and they only stop together at a free chat spot.

## 4. Visual variety on a budget
**Verified:**
- AC Unity's low-res bulks had 29 swap patterns, against effectively unlimited combinations for autonomous NPCs [2].
- Players noticed clothes "changing" as they approached, which is the LOD swap showing [9]. Lesson: keep the far proxy's main colour the same as the near body's.
- AC II's cycle breakers and look axis break up repetition in movement [7].

**Borrow → Godot:**
- `crowd_cloth_tint.gdshader` re-tints the garment (hoodie/top, jeans/pants, vest/apron/cap) while keeping its texture detail (luminance × palette tint). It is PBR, with no toon ramp and no outline, and it gets a slight rain dampness.
- 20 palettes: 15 come from the WITNESSED → Harbor End NPC bible (`witnessed_npcs/npcs.json`) plus 5 generic locals. Each person gets ±hue/sat/value jitter.
- Prop toggles: cap, backpack and apron on/off per look.
- Height jitter is ×0.95-1.05 and speed 1.0-1.42 m/s.
- The clip is picked by speed (`walk` vs `walk_brisk`) with speed_scale = speed / measured clip speed, so feet don't slide. A **random start phase** means no two walkers step in lockstep.
- Far proxies keep the same jacket tint as the rigged body, so the 55 m swap doesn't "change clothes".

## Open questions
- **The 15 WITNESSED NPCs are concept-only.** There are no unique `.glb` meshes yet, so the crowd uses the shared 55-bone bodies (mara, theo, gus) with their palettes. Unique heads/outfits would give the biggest jump in variety.
- **Missing clips:** no lean, phone or sit clip exists. LEAN_CURB and PHONE_PAUSE use idle/idle_relaxed plus head pitch for now. The rig's `laugh` throws both arms up, so it is excluded from street chat.
- **Not measured on the GTX 1660 Ti:** GPU frame time hasn't been measured on Issac's laptop yet. All renders came from llvmpipe on the box.

## Works Cited
1. Cournoyer, François. "Massive Crowd on Assassin's Creed Unity: AI Recycling." *GDC Vault*, Game Developers Conference 2015, www.gdcvault.com/play/1022411/massive-crowd-on-assassin-s. Accessed 16 Dec. 2026.
2. Tanigawa, Hajime. "「アサシン クリード ユニティ」の大群集はマイクロ秒単位の積み重ね!!" *GAME Watch*, Impress, 7 Mar. 2015, game.watch.impress.co.jp/docs/news/691715.html. Accessed 16 Dec. 2026.
3. "Massive Crowds of Assassin's Creed: Unity | How Games Work." *YouTube*, 20 Feb. 2020, www.youtube.com/watch?v=gXT0nHy_rLE. Accessed 16 Dec. 2026.
4. Langley, Hugh. "Inside Assassin's Creed Unity, Ubisoft's 'Leap of Faith'." *TechRadar*, 9 Oct. 2014, www.techradar.com/news/gaming/inside-assassin-s-creed-unity-ubisoft-s-leap-of-faith-1268435/2. Accessed 16 Dec. 2026.
5. Haar, Ulrich, and Sebastian Aaltonen. "GPU-Driven Rendering Pipelines." *Advances in Real-Time Rendering in Games*, SIGGRAPH 2015, www.realtimerendering.com/advances/s2015/aaltonenhaar_siggraph2015_combined_final_footer_220dpi.pdf. Accessed 16 Dec. 2026.
6. Nishikawa, Zenji. "「生き生きとした18世紀のパリ」を表現してみせた「Assassin's Creed Unity」の群集とイベント制御手法." *4Gamer.net*, 14 Mar. 2015, www.4gamer.net/games/251/G025157/20150313114/. Accessed 16 Dec. 2026.
7. Warren, Jamin. "Advancing the Art and Science of Virtual Crowds: How Assassin's Creed 2 Captures the Rhythms of the Masses." *GOOD*, 23 Dec. 2009, www.good.is/articles/advancing-the-art-and-science-of-virtual-crowds. Accessed 16 Dec. 2026.
8. Birch, Nathan. "Assassin's Creed Mirage Has a 'Richer, Denser' Map than Classic AC Titles, Stealth Updated." *Wccftech*, 12 Jan. 2023, wccftech.com/assassins-creed-mirage-richer-denser-map-than-classic-games-stealth-blending-updated/. Accessed 16 Dec. 2026.
9. "Why do people in crowds CONSTANTLY change clothes as I approach them?" *GameFAQs*, Assassin's Creed Unity board, 14 Nov. 2014, gamefaqs.gamespot.com/boards/772633-assassins-creed-unity/70570139. Accessed 16 Dec. 2026.
Also related: Cournoyer's GDC 2015 talk video, www.gamedeveloper.com/programming/video-behind-the-massive-crowds-of-i-assassin-s-creed-unity-i- (Game Developer, 21 Jan. 2021).
