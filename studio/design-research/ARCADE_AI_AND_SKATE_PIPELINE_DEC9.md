# Arcade AI sandbox + seeded skate-path animation pipeline: research and design spec

**White Hat, Black Tricks** · design research · Wed Dec 9, 2026 (PT) · written for Issac's review, then Gamer Grok (engine), Graphy 2 (rig and clips) and Codet (world kit).
**Status:** design only. Nothing in `godot_slice/`, `docs/designs/` or `renders/` was touched, and Godot was not run. No code was written or pushed.
**Companion handoff:** `studio/handoff/gamer-grok/arcade_and_skate_spec/note.md` (engine hooks list).
**Builds on, and does not repeat:** `art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md` (Graphy 2: THPS, skate., GRAIL, Kingdom Come, Issaquah topography, the `prop_board` bone, the `AnimationTree` layout), `godot_slice/docs/design/core_loop.md` (Phase 2 skating, Phase 3 open city) and `godot_slice/docs/phase1_status.md` (the Cafe Row arcade station and the AgentBridge obs).

**How claims are tagged.**
**[V]** verified: I read the page in this session (web search or fetch, Dec 9 2026) and the claim is cited in MLA.
**[R]** reported: a credible outlet reports it, but I could not read the publisher's own page.
**[C]** community: a fan or user wiki. Treat as a lead, not a fact.
**[O]** ours: a design number, assumption or inference by me. Every threshold in sections 3 and 4 is **[O]** unless a citation sits next to it, and all of them are meant to be re-tuned.
**[U]** unconfirmed: I searched and could not verify it. It is listed so nobody builds on it by accident.
Reference games are inspiration only. We copy no maps, art, names, code or text.

---

## 0. Top takeaways (read this first)

1. **Weight versus snap is the whole skateboard question, and GTA's own history frames it.** GTA IV chose heavy, momentum-driven handling. GTA V "pivoted hard towards lightweight, forgiving arcade physics." GTA VI is reported to settle in the middle, with "realistic weight and inertia" that does not sacrifice "responsiveness" (Judd). Rockstar's gameplay animation director says GTA VI was built to "feel fast and responsive" while keeping a weight that "grounds our world in realism" (Dwiar). Our Jules should do the same: a grounded board with a short, forgiving input path. The arcade sandbox exists to find those numbers.
2. **Bully already proves the shape of our school-town loop.** Classes are mini-games that pay out abilities. A trouble meter ties rule-breaking to authority, and riding the board indoors raises it a little ("Bully"; "Skateboard"). Our Cafe Row arcade cabinets can be the same thing for Jules: fast skill loops that pay Fun now and tuned numbers to the game later.
3. **Physics-driven stumbles are a *game mechanic*, not just a ragdoll.** IGN's 2008 look at GTA IV describes a drunk-walk mini-game that runs entirely on Euphoria and a truck-climb mission that needs counterbalancing (Kolan). That is the design pattern for our *Balance Bar* cabinet and for the skate bail. We should bake bails from simulation to keep them replayable.
4. **GTA VI (released Nov 19, 2026) adds a modern lesson for heat and sightlines.** Digital Foundry's hands-on review says police now "abandon instant omniscience," dispatch from real stations, and need "line-of-sight visual confirmation" before pursuing (Linneman). That is exactly the *Hall Monitor* cabinet's job, and it fits Phase 3 heat. I found **no verified GTA VI skateboarding**. Our skateboard has to come from Bully, THPS and our own tests, not from GTA VI.
5. **The two pipelines share one spine: seeded, deterministic, lock-step runs through AgentBridge.** The arcade lab runs 2D sims headless at high speed (action model) and renders a few frames for a vision critic. The skate lab runs seeded agents over a path graph built from mesh data, logs per-tick contact telemetry, and **bakes that telemetry into `Animation` resources**. The same graph, seed and replay-hash rules apply to both, so nothing new needs inventing.
6. **Vision models should critique, not play.** VideoGameBench found frontier vision-language models "struggle to progress beyond the beginning of each game" and that "inference latency [is] a major limitation" in real time. Its fix was a "Lite" mode where "the game pauses while waiting" (Zhang et al.). Our AgentBridge is already lock-step, so a vision model is a *paused-frame critic* (readability, tells, HUD, juice) while a cheap action model plays.

**What needs Issac's decision (full list in section 6):** the AnimationTree-versus-AnimationPlayer question for skate mode, the `prop_board` bone, and whether arcade cabinets may be written by AI agents at all before a human ear/eye check (I recommend yes, in a separate lab project, never straight into the game).

---

## 1. Gameplay research (MLA-cited)

### 1.1 Bully (2006) and Scholarship Edition (2008)

**Verified facts**
- Bully is an open-world, third-person action-adventure about a student, Jimmy Hopkins, set in the fictional New England town of Bullworth. The school is "the game's primary setting, while the rest of the town is gradually unlocked as the story progresses." The town has four main boroughs (a commercial town, a rich suburb with a funfair, a run-down urban area and an industrial park) plus an asylum between the industrial park and the school ("Bully"). **[V]**
- **Classes are mini-games.** Each course has five classes of rising difficulty, and passing all five passes the course. Rewards are abilities: English lets you apologize to authority figures after breaking rules, Chemistry lets you make throwables, Geography highlights collectibles on the minimap, Gym unlocks fighting moves. Skipping an available class counts as a rule violation ("Bully"). **[V]**
- Scholarship Edition has **ten classes**, each with five levels. The Shop class is described as rhythm input ("rotate the stick or press buttons in rhythm as they appear") and as the hardest, and each level unlocks a new BMX bike ("Bully: Scholarship Edition"). Funfair tickets are redeemed at a store for prizes such as the scooter. **[C]** (Giant Bomb user wiki)
- **Authority and busting.** A "trouble" meter shows how severe your rule-breaking is. Prefects, police and orderlies respond. At maximum severity the player "can no longer fight back" and is instantly "busted" if grabbed. Busting respawns you at a police station or the principal's office, confiscates weapons (but not the slingshot, skateboard or camera), and forces you into a class if one is running ("Bully"). **[V]**
- **Skateboard.** Jimmy can "grab onto the back of a moving car while on a skateboard" (skitching) but cannot drive cars ("Bully"). **[V]** A fan wiki adds: the board is slower than a bike and faster than walking; it speeds up downhill and slows uphill; it is "very slow on grass and dirt"; snow cuts traction; ollies are a single button at speed; skitching raises the trouble meter a bit; riding indoors in the main building raises trouble slowly but never past pale yellow; riding reduces fall damage, but riding upstairs or into a wall crashes you ("Skateboard"). **[C]**
- Reception: critics liked the short class and race diversions in "short sessions," and one reviewer said players had "little reason to return" to classes once passed. Another disliked the fast clock making classes hard to reach on time ("Bully"). **[V]** (as reported by Wikipedia)

**Lessons for us [O]**
- **Mini-games should pay in the main game.** Bully's classes unlock *abilities*. Our cabinets should return *tuned numbers and small perks* (a title, a score board, maybe a Fun bonus), not just Fun.
- **Make the rules cost a little, not a lot.** Indoor skating raising a gentle meter is a good template for our Phase 3 heat: a low, visible, recoverable cost.
- **Surface matters more than tricks for a school-town board.** Grass and dirt kill momentum. Slope gives speed. That is exactly what our path graph must measure (section 4).
- **Don't gate the replay value.** The reviewer complaint ("little reason to return") warns us: cabinets need a score board and a skill ceiling, or they are one-visit gimmicks.

### 1.2 Grand Theft Auto IV (2008)

**Verified facts**
- GTA IV's character animation was built on NaturalMotion's **Euphoria**, running with Rockstar's RAGE engine. The technology "combines on-the-fly animation with AI, biomechanics, and physics, all without the need for motion capture" (McKeand). **[V]** Rockstar's lead, Sam Houser, was first told Euphoria "would be impossible or only limited to cutscenes," and engineers from NaturalMotion worked on-site at Rockstar North to integrate it ("Grand Theft Auto IV"). **[V]**
- Euphoria characters react dynamically: "grabbing at bullet wounds, tripping down staircases, stumbling while intoxicated, bouncing off objects." Rockstar added a button to shove NPCs (McKeand). **[V]**
- IGN's 2008 preview: Niko's stance adjusts to the slope he stands on, he takes steps one at a time, "never clips through stairs and when he falls too far, he'll automatically duck into a commando roll." Bodies "roll end over end or side-on, before coming to a natural pause" in crashes (Kolan). **[V]**
- **Physics as gameplay.** A side mission has you guide a drunk Niko and cousin Roman out of a bar. "Euphoria simulates the drunken, stumbling shamble" while the camera blurs and bobs. A mission has you climb a moving truck and "counterbalance" as it turns (Kolan). **[V]**
- Activities: bowling and darts, a vigilante mini-game and in-game TV ("Grand Theft Auto IV"). ESPN adds that GTA IV "also had billiards and introduced darts and bowling" (Gharib). **[V]** I found **no verified claim about arcade cabinets in GTA IV**, so none is made.
- Vehicle handling: GTA IV's cars had "heavy, momentum-driven" handling "with pronounced body roll that divided opinion" (Judd). **[V]**

**Lessons for us [O]**
- **Weight is a feel you can *measure*:** time to reach speed, time to stop, how much a bump costs. Our arcade *Balance Bar* and skate suite should log those, not just pass/fail.
- **Make the stumble readable and recoverable.** Euphoria's "tumbles" were fun because the player could see the cause. Our bail needs a cause tag (wall, drop, sideways, off-rail) in telemetry and on screen.
- **Don't run live ragdoll for film replay.** Bake it. See section 4.6.

### 1.3 Grand Theft Auto V (2013)

**Verified facts**
- Rockstar "reworked the driving mechanics to correct" GTA IV's "awkward vehicle controls" ("Grand Theft Auto V"). Reviewers found land vehicles "more responsive and easier to control," and Game Informer said "cars have a proper sense of weight, while retaining the agility necessary for navigating through traffic at high speeds" ("Grand Theft Auto V"). **[V]**
- Retrospective: GTA V "pivoted hard towards lightweight, forgiving arcade physics" (Judd). **[V]**
- **Seamless activity transitions.** Players switch among three protagonists at will outside missions, and the game switches automatically in missions. Each character has a smartphone for "starting activities" and an in-game internet. Polygon likened rapid switching in heists to "film editing" ("Grand Theft Auto V"). **[V]**
- Activities: ESPN notes GTA V "debut[ed]" tennis and golf and had hunting and darts (Gharib). **[V]**
- **Camera and animation across modes:** the PS4/Xbox One re-release added an on-foot first-person view, which "required the development team to overhaul the animation system." VideoGamer praised first-person details such as "camera lean when players take corners on motorcycles" ("Grand Theft Auto V"). **[V]**
- Euphoria and the Bullet physics library "handle additional animation and rendering tasks" ("Grand Theft Auto V"). **[V]**

**Not verified [U]:** I did not find a citable source comparing GTA V *on-foot* responsiveness with GTA IV. The "snappier" claim above rests on *vehicle* sources only.

**Lessons for us [O]**
- **Tune for the second hour, not the first minute.** GTA V's forgiving handling made quick mastery possible, while IV's heavy handling made some players love and others quit. Our parry and flip windows should be *wide for the first clear and narrow for the high score*, which is what Dive Focus (0.18 / 0.22 / 0.25 s) already does.
- **One input vocabulary across activities.** The phone/activity hand-off means the player never feels they left the sandbox. Our cabinet should open from the same `[E]` interact the noodle bar uses, and close the same way.
- **Camera follows speed.** Camera lean at speed is a verified GTA V detail worth stealing for the skate camera (Phantom Camera is already on the shortlist).

### 1.4 Grand Theft Auto VI (released Nov 19, 2026; verified public information only)

**What is confirmed.** Rockstar moved the game from "2025" to May 26, 2026 (May 2, 2025 post), then to **Thursday, November 19, 2026** (Nov 6, 2025 post), and its Nov 19, 2026 post says it "is now available worldwide for PlayStation 5 and XBOX Series X|S" (Powell). **[R]** (Powell quotes Rockstar Newswire; Rockstar's own pages need JavaScript and I could not load them.) A 26-minute "Extended Look" premiered on Netflix on Aug 27, 2026 and then on YouTube (Conditt). **[V]** The launch trailer is 90 seconds and "captured entirely on a PlayStation 5" ("Rockstar Has Revealed"). **[V]**

**What the verified reporting says about the shipped game** (Digital Foundry's hands-on review, Nov 18, 2026; these are reviewer observations, not Rockstar claims):
- **NPC behaviour.** Players can use "a dedicated contextual focus menu" to "engage in dialogue, issue threats or exchange greetings with virtually any civilian." Pedestrians show "remarkable behavioural autonomy," such as "starting altercations after traffic accidents or fleeing into nearby shops during street shootouts" (Linneman). **[V]**
- **Law enforcement.** The revamped system "abandon[s] instant omniscience in favour of a proper emergency services network." Officers "despatch from actual stations," need "line-of-sight visual confirmation before initiating an active pursuit," and suspect recognition depends on "clothing, getaway vehicles, disguises and visible weaponry" (Linneman). **[V]**
- **Life-sim texture.** Choose food and drink from shops, vending machines or your fridge; play "surprisingly deep" games on the protagonists' console; "spend hours just playing minigames" (Linneman). **[V]**
- **Handling.** "GTA 6 bridges that gap" between IV's weight and V's arcade physics "by restoring realistic weight and inertia to car chassis without sacrificing responsiveness" (Judd). **[V]** The review also says the game runs at a locked 30 fps by design and that this "compromises absolute responsiveness" (Linneman). **[V]**
- **Traversal and animation (developer account).** Mike Jones, Director of Animation: Gameplay Animation, said Rockstar wanted GTA VI to "feel fast and responsive" while keeping weight "which grounds our world in realism," put "significant effort into vaulting and climbing over obstacles and fences, always trying to maintain momentum," and that "traversal is far more fluid than anything we've achieved before" (Dwiar). **[R]** (developer notes sent to TechRadar)
- **Activities as stats.** GTA VI characters have strength, cardio and focus that rise with sports and fall with neglect, tracked on a fitness app, and sports such as fishing, mini golf and a punching bag are new (Gharib). **[V]** This is close to our four needs plus Dive Focus.
- Rockstar's studio heads said the engine, tools and team built for GTA VI will carry over to the next project (VGC, "Rockstar Has Revealed"). **[V]** (relevant only as a reminder that Rockstar iterates on one tuned toolchain)

**Not confirmed / not found [U]**
- No verified GTA VI skateboarding. (A report says electric scooters; I did not read it, so I do not rely on it.)
- No verified detail on GTA VI's character-animation *blending* technique (motion matching, Euphoria, or otherwise). The only developer statements I found are the ones above. Do not write "GTA VI uses X" in any doc.
- Leaked footage and "leak" reporting were deliberately ignored.

**Lessons for us [O]**
- **Sightlines, not omniscience, make heat fair.** A visible observer with a line of sight, a "recognition" state and a search area is a rule a player can learn. *Hall Monitor* tests that rule.
- **Side activities are a stat system.** GTA VI's fitness stats and our four needs agree: activities should feed needs, and neglect should cost a little.
- **Momentum-preserving traversal beats clever traversal.** Rockstar's own words ("always trying to maintain momentum") are a rule for our curb-cut and gap test: if a line loses more than X% speed for no reason, it is a bug, not a challenge.

### 1.5 Cross-game synthesis for the board (Bully + GTA IV/V/VI + our existing THPS/skate. notes)

| Question | Bully | GTA IV | GTA V | GTA VI (verified) | **Our rule [O]** |
|---|---|---|---|---|---|
| Weight vs snap | Simple, forgiving; slope and surface matter ("Skateboard" [C]) | Heavy, momentum, stumbles | Lightweight, forgiving | Middle: weight with responsiveness (Judd) | Grounded momentum + a 0.15 s input buffer (already in the sword pass) |
| Failing | Crash into wall or stairs ([C]) | Euphoria tumble | Simplified | Damage affects handling (Linneman) | Bail with a *cause tag*; short, never gory |
| Authority | Trouble meter, prefects, bust | Wanted stars | Wanted stars | Stations, line of sight, recognition | Phase 3 heat with line-of-sight observers |
| Mini-games | Classes pay abilities | Bowling, darts, drunk walk | Phone activities | Console games, many sports | Cabinets pay Fun now and tuned numbers later |
| Camera | Reviewers found camera trouble in tight spaces and cycling ("Bully") | Reactive | Speed-aware lean | 30 fps compromise (Linneman) | Skate camera needs speed look-ahead; 60 fps target |

---

## 2. Project context I built on (read-only skim)

- **Cafe Row arcade today:** a `need:*` station in `phase1_status.md`: **Fun +20, Energy −2, $1, 15 game minutes**. Separate from that, `dive.gd` already has a first-person "Pixel Arcade: Neon Joust" Dive (CADET). The new cabinets are *2D/2.5D machines inside the town*, not Dives.
- **AgentBridge:** lock-step NDJSON on 127.0.0.1; `--agent-fast` = `--headless --fixed-fps 60`, "no rendering. Screenshots are refused"; rendered copies can capture first/second/third views via SubViewports (`agent_views.gd`, `UPDATE_ONCE`, 640×360). Replay proof is a per-step `obs_hash` (`replay_check.py`). Speed on the loaded box was about 4 game-seconds per wall-second per copy (Dec 5 log). Godot RL Agents is vendored in `addons/godot_rl_agents` but **not enabled, with no training yet** (`agent_bridge_status.md`).
- **Board code today** (`player.gd`, read only): push +1.7 m/s per push (cap 8.5, 10.5 with Run), ollie vertical speed `5.4 + 0.05·speed`, friction `0.22 + 0.008·v²` on pavement (5.0 on grass), downhill gain `g·sinθ`, grind snaps to `RouteNet` edges of kind `rail`/`ledge` within 0.65 m horizontally and −0.35..+0.55 m vertically, bail on walls above 6.5 m/s, drops above 4.5 m, and sideways landings between 65° and 125°. Bridge actions: `board_on`, `board_off`, `skate_trick` (ollie, manual, push) and `low`.
- **Animation today:** `hero_model.gd skate_pose(delta, crouch, lean, push)` plus the single `skate_push` clip. v10 deliberately used **AnimationPlayer only** (root motion through the mixer, code overlays). Graphy 2's #61 proposes an `AnimationTree` for Phase 2.
- **World kit:** `art-work/world_kit/` is a 1025×1025 `r16` heightmap at 2 m spacing (x −958..1090, z −1026..1022; elevation −25.7..247.6 m), `HeightMapShape3D` collision, a 420×320 m flat town pad at y = 0, a **1,341 m** trail (median grade 5.7 %, p90 12.4 %, max 17.0 % over 30 m), creeks, a footbridge, and `features.json` (trail polyline every 1 m).

---

## 3. Design A: the Cafe Row "Flash game" AI sandbox (vision + action models)

"Flash game" here means the *style* (short, 2D or 2.5D, one-button-to-learn, a few minutes to master). No Adobe Flash technology and no copied game. Every cabinet is original, PG, and uses our palette (coral `#FF3D6B`, gold `#FFCC40`).

### 3.1 Purpose in one paragraph
Cabinets are tiny, deterministic games whose **tunable numbers are the same numbers the 3D game needs** (parry window, flick threshold, sightline cone, balance gain, prompt timing). AI agents *write* cabinets, *play* them thousands of times with an action model, and *look* at them with a vision model. When a cabinet's numbers pass the promotion gate (3.7), they are exported as a small JSON "tuning pack" for Gamer Grok to apply to `godot_slice/`. The cabinets themselves stay in the Cafe Row arcade as playable Fun refills for Jules, and as a living lab.

### 3.2 Two homes, one contract

| Home | What | Who can write there |
|---|---|---|
| **`arcade_lab/`** (a *separate* Godot 4.7 project, outside `godot_slice/`) | Fast sandbox: loads one cabinet, no town, no story. AI agents draft and iterate cabinets here. | AI agents (Codet, Gamer Grok's helpers) |
| **`godot_slice/arcade/approved/<id>/`** | The in-game machines Jules can play | **Gamer Grok only**, after the promotion gate |

Reason: GDScript cannot be sandboxed inside the game process, and the game must never load agent-written code that nobody reviewed. A separate lab project plus a human-reviewed copy step keeps `godot_slice/` clean, matches the existing rule that Gamer Grok is the only agent who edits it, and lets the lab run on any box without the town's load cost.

### 3.3 Cabinet contract
Each cabinet is a folder with four things.

```
<cabinet_id>/
  cabinet.json     manifest (id, title, version, seed_default, tick_hz=60, tunables{}, inputs{}, obs_schema{}, score{}, targets{})
  sim.gd           pure logic: extends ArcadeSim (no Node, no Time, no wall clock, no file or network access)
  view.tscn        draws the sim state to a SubViewport (default 480x270; phone-safe)
  README.md        one paragraph: what mechanic it tests, what number it tunes, who owns it
```

`ArcadeSim` interface (the only thing agents and the host call):

| Method | Meaning |
|---|---|
| `reset(seed: int, tuning: Dictionary)` | Build state from the seed and tunables; no other randomness |
| `step(inputs: Dictionary, dt: float)` | Advance exactly one fixed tick (`dt = 1/60`) |
| `observe() -> Dictionary` | Compact state for the action model (numbers, no pixels) |
| `events() -> Array` | Typed events since last call: `tell_start`, `hit`, `parry`, `perfect`, `bail`, `caught` … |
| `is_done() -> bool`, `score() -> int` | End state |
| `state_hash() -> String` | sha256 of canonical state; replay check |

Rules: fixed step; seeded RNG owned by the sim; no `Time.*`, `OS.*`, `FileAccess`, `HTTPRequest`; inputs are a dictionary of named actions, so the same sim is driven by a keyboard, a pad, a bot or a model.

### 3.4 Starter cabinets (original titles; each tunes a real game number)

| Cabinet | Mini-game in one line | Tunables | Main-game target (what the result feeds) |
|---|---|---|---|
| **Parry Pulse** | Pulses telegraph from a core; hit PARRY in the window, DODGE to sidestep rings | `tell_s` (start at **0.467–0.60**, the Floor-1 range), `parry_window_s` (**0.18 / 0.22 / 0.25** Dive Focus tiers), `dodge_cooldown_s`, `input_buffer_s` (**0.15**), `hold_heavy_s` (**0.40**) | Dive Floor 1–3 timing; Dive Focus tiers; pad vs keyboard fairness |
| **Flip Rhythm** | A flick prompt (direction + speed) scrolls in; flick the stick or mouse to land it on the beat | `flick_deadzone`, `flick_min_speed`, `window_s`, `combo_decay_s`, `modifier_hold_s` | Phase 2 flick-trick thresholds (right stick or mouse), grab modifier |
| **Hall Monitor** | Top-down hallway: a monitor with a vision cone patrols; slip past, hide, or get "busted" | `cone_deg`, `cone_range_m`, `recognition_s`, `lose_time_s`, `noise_radius_m` | Phase 3 heat: observer sightlines, recognition and search timers (the Bully trouble meter plus GTA VI's line-of-sight rule) |
| **Balance Bar** | A stumbling meter on a rail/manual: keep the marker centred against drift and gusts | `drift_gain`, `input_gain`, `assist`, `fail_threshold`, `recover_rate` | Grind and manual balance (rails left/right, manuals front/back), bail thresholds, the pad/mouse assist level |
| **Prompt Dash** | Interact prompts pop up on a busy street; press the right glyph before it fades | `prompt_s`, `glyph_size_px`, `contrast`, `max_simultaneous` | HUD/prompt legibility (Graphy's glyph set), world-space prompt timing |

Each cabinet ships with a **default tuning equal to today's game values**, so the first lab run reproduces what the game does now. That makes every later change an *improvement over a baseline*, not a guess.

Future cabinets (not in v1): *Needs Juggle* (Energy/Hunger/Social/Fun trade-offs), *Line Builder* (combo scoring for skate lines), *Heat Run* (chase pacing).

### 3.5 The dual-model loop

```
 AI author ──writes──► cabinet (sim.gd + view.tscn + cabinet.json)
                │
                ▼
        lint + determinism check  (same seed twice => same state_hash)
                │
   ┌────────────┴─────────────┐
   ▼                          ▼
ACTION MODEL (headless)    VISION MODEL (rendered, small)
 hundreds-thousands of      a few sampled frames and
 seeded runs, state obs     frame strips, paused
   │                          │
   └──────────► report.json + report.md + frames/ ◄──────────┘
                │
                ▼
     AI author edits tunables or code  →  repeat (budgeted)  →  promotion gate (3.7)
```

**Action model (plays, fast).**
- **Runs the sim directly in a SceneTree script** (`godot --headless --script …`) with no sockets, for batches of 10³–10⁴ runs. The sim is pure logic, so this is far faster than driving the 3D game. The AgentBridge path (`arcade_start / arcade_step`, hooks in section 6) is used only to prove the *in-game* cabinet still behaves the same as the lab copy.
- **Bot ladder (all seeded):** `RANDOM`, `SPAMMER` (mash 10 Hz), `NAIVE` (reacts after a fixed 400 ms), `HUMAN-ISH` (reaction time about N(230, 40) ms, 3 % lapses), `PRO` (about N(160, 25) ms), `ORACLE` (zero latency, perfect). The reaction numbers are **[O] assumptions** to be replaced with Issac's real play logs once the in-game cabinet records inputs.
- **Learned policies (tier 2):** Godot RL Agents, already vendored (MIT). It "enables automated game-play testing with an RL agent," exposes a standard Gym interface, and reports about 12k interactions per second on a four-core laptop (Beeching et al.). **[V]** Use it for exploit hunting and skill-ceiling estimates, not for the first gate. The status file notes there is no `AIController` wrapping the observation yet, so tier 2 starts as a follow-up.
- **What it measures:** win rate and score by bot; fail-reason histogram; *skill separation* (does ORACLE > PRO > HUMAN-ISH > NAIVE > RANDOM?); sensitivity curves (sweep each tunable over 7 values); input-buffer effect; **exploit score** (best score reached by a degenerate policy such as button-mashing or camping); time-to-first-clear for the learning-curve bot.

**Vision model (looks, paused).**
- **Rendered mode only.** Godot's `--headless` is "`--display-driver headless --audio-driver Dummy`" ("Command Line Tutorial"), so there is nothing to look at. Frames come from a rendered copy (xvfb on the box, as the existing renders do) via `SubViewport` textures (`Viewport.get_texture()`) or `--write-movie` ("Viewport"; "Command Line Tutorial"). Capture only sampled ticks: tell onset ±3 frames, every hit, the HUD at 1× and at a phone-size downscale.
- **The vision model never has to keep up with real time.** VideoGameBench found latency is the main failure in real-time play and fixed it by pausing the game while the model thinks (Zhang et al.). Our capture is lock-step and offline by design.
- **Rubric (each item scored by the model on 3 independent runs plus a cheap pixel metric where one exists):**

| # | Check | How |
|---|---|---|
| V1 | **Tell readability.** Show a strip of frames around a tell and ask "in which frame does it first look like an attack is coming?" | Compare to the known tell tick. Pass: within ±2 sampled frames in ≥ 8 of 10 episodes |
| V2 | **HUD legibility.** "Read the score, timer and bars." | Exact-match transcription ≥ 95 % at 1× and at phone width (Graphy's 2400×1080 mock) |
| V3 | **Juice / hit-stop.** Pairwise A/B of two feedback variants, position-swapped | Prefer-consistency 2 of 3; back it with a frame-difference energy metric around the impact |
| V4 | **Colour and contrast.** Tells must survive a protan/deutan colour filter | Contrast ratio between tell and background above a floor, checked by script, not by the model |
| V5 | **Clutter.** Count distractors on screen when a tell is active | Fewer than a set cap (default 3) |

Vision scores are **advisory**. They are repeated, cross-checked with pixel metrics, and a human looks at the contact sheet at the gate.

**Budgets [O].** Cabinet view 480×270; capture ≤ 200 frames per iteration; vision calls ≤ 10 per iteration; iteration cap 12 per cabinet per session. The box renders on software GL (Gamer Grok's Dec 9 benches show roughly 150–280 ms frames at 1280×720), so keep views small.

### 3.6 AI authoring workflow and safety

1. **Template:** `arcade_lab/templates/minimal/` (a ball-and-paddle style sim with every interface filled in).
2. **Author:** an AI agent copies the template, writes `sim.gd`, `view.tscn`, `cabinet.json`.
3. **Static lint:** reject forbidden identifiers (`OS.`, `FileAccess`, `DirAccess`, `HTTPRequest`, `Time.`, `JavaScriptBridge`, `ClassDB.instantiate`, `load("res://` outside the cabinet folder). This is *defence in depth, not a sandbox*.
4. **Contract tests:** manifest schema valid; `reset` + 600 steps twice gives the same `state_hash`; zero script errors in 100 seeded runs.
5. **Lab run:** bot ladder + sweeps + vision strips → `reports/<cabinet>/<run_id>/report.{json,md}` and `frames/`.
6. **Iterate** within the budget. Every iteration is a new `run_id`; nothing is overwritten.
7. **Promote** only through 3.7. Agent-written code **never** loads in the game directly.

### 3.7 Promotion gate (lab → `godot_slice/`)

| Gate | Check | Pass (all **[O]**, tune later) |
|---|---|---|
| **P0 Contract** | Determinism, lint, no errors | Replay-identical hash in 3 fresh processes; 0 errors in 500 runs |
| **P1 Skill ladder** | Bots separate cleanly on the default tuning | ORACLE ≥ 99 %; PRO ≥ 85 %; HUMAN-ISH 50–80 %; NAIVE ≤ 25 %; RANDOM and SPAMMER ≤ 5 % and ≤ HUMAN-ISH − 30 points |
| **P2 Robustness** | Sweeps are smooth, not cliffs | No step in a 7-point sweep moves HUMAN-ISH by more than 25 points; no exploit policy beats HUMAN-ISH by more than 10 points |
| **P3 Readability** | Vision rubric V1–V5 | ≥ 4 of 5 pass in 3 separate runs; V4 (script) always passes |
| **P4 Human check** | Issac (or a named reviewer) plays 5 minutes | "Fun" yes/no recorded in `reports/…/human.md` |
| **P5 Port pack** | Tuned numbers exported with provenance | `tuning/<mechanic>.json` = `{key, value, default, cabinet_id, run_id, seed_set, bot, confidence}` |

**Porting rule:** Gamer Grok applies a tuning pack only through `data/tuning/<mechanic>.json` read by a small `TuningDB` (missing file = today's behaviour), then re-runs `controls_regression`, `sword_input_check`, the Day 1 and Day 2 replays and the relevant bridge play script. A 2D cabinet result is a **starting point**, not a proof: the 3D game must confirm it with the existing parry/attack counters (for example, Day 2's 17 parries, 13 perfect).

**Cabinets stay playable.** After promotion the cabinet moves into `godot_slice/arcade/approved/`, shows on the Cafe Row machine, keeps the flat **Fun +20 / $1 / 15 min** for the first release, and keeps a local score board in the save (an additive `flags.arcade = {hi: {cabinet: score}, plays}` key, so no save-version bump is needed). A later pass can scale Fun by score tier.

### 3.8 Build steps (arcade), sized like the roadmap

| Step | Deliverable | Size |
|---|---|---|
| A1 | `ArcadeSim` base + manifest schema + template + lint + determinism test (in `arcade_lab/`) | S |
| A2 | **Parry Pulse** end-to-end: sim, view, bot ladder, sweep report, vision strips | M |
| A3 | `ArcadeHost` in the game (modal SubViewport at the Cafe Row machine), `interact arcade`, bridge actions | M |
| A4 | Promotion gate script + `TuningDB` + first tuning pack (Dive Focus tiers) | S |
| A5 | Flip Rhythm, Balance Bar | M |
| A6 | Hall Monitor, Prompt Dash | M |
| A7 | RL Agents wrapper (`AIController`) for exploit hunting | M |

---

## 4. Design B: seeded skateboard path testing and mesh-driven animation

### 4.1 Goal and shape
Agents test *every* skate path in Harbor End and the 2×2 km valley with **seeded, repeatable maneuvers**, record per-tick contact telemetry, and turn that telemetry plus the mesh data into **animation resources** that fit the real geometry. Four stages:

```
S0 mesh scan ─► S1 path graph ─► S2 seeded maneuver suite ─► S3 telemetry ─► S4 clip baking + fit check ─► rig / game
   (offline)       (offline)        (AgentBridge, lock-step)     (JSONL)         (offline + Godot @tool)
```
Vision critics look at S4 output (contact sheets and replay strips), never at raw physics.

### 4.2 S0: mesh scan (what to extract)

Two scanners, because the world has two kinds of geometry.

**(a) Heightfield scanner (valley, roads, trail)**, pure Python on the `r16` (decode `y = min + v/65535·(max−min)`, `x = min_x + col·2`, `z = min_z + row·2`, per `heightmap_meta.json`). Output per cell: slope grade, slope direction, curvature, surface class (from the R road / G pad / B trail-distance masks, so asphalt vs town gravel vs trail dirt vs forest duff vs mud), and "rollable" (grade ≤ a limit). Heightmap collision is at **2 m spacing**, so this finds long rolls, banks and drops, **not** curbs.

**(b) Object scanner (Harbor End greybox, props, kit meshes)**. Needs a one-time export from the game (Gamer Grok runs it): `colliders.json` with each `StaticBody3D` shape (transform, box extents or trimesh faces), `RouteNet` edges with kinds (`rail`, `ledge`), and `SkateSpot` markers. From horizontal and near-vertical faces it extracts:

| Feature | Detected from | Attributes stored |
|---|---|---|
| **Curb / lip** | Step in a walkable surface | height, run, direction |
| **Ledge / bench / planter** | Horizontal top, long axis | length, width, height, edge radius, ends (open/closed) |
| **Stair set** | ≥ 3 repeated risers | step count, riser, tread, total drop, landing clearance |
| **Rail** | Thin line or `rail` edge | polyline/spline, height, slope, length, end clearance |
| **Gap** | Two surfaces with void between | gap length, drop, landing slope, run-up length available |
| **Bank / ramp** | Continuous slope between surfaces | grade, length, transition radius |
| **Manual pad** | Flat run ≥ L with clear ends | length, surface |
| **Hazard** | Grass/dirt patches in a line, walls at the end, doors | type, position |

All thresholds live in `skate_scan_thresholds.yaml` as **[O] starting values** (for example `curb: 0.08–0.25 m`, `ledge: 0.30–0.65 m`, `rail_height: 0.6–1.2 m`, `roll_max_grade: 0.20`), reviewed by Gamer Grok and Graphy 2 against the real greybox before the first run.

### 4.3 S1: the path graph

`skate_graph.json`:
- **Nodes:** spots (named `SkateSpot`s such as Cafe Row ledges, Hill Stairs, Ferry Landing rail, Mill Square planters, the quad bench), junctions, trail features (trailhead, footbridge, overlook), and a coarse waypoint grid along roads and the trail.
- **Edges (directed):** `roll` (length, mean/max grade, surface, width, clearance), `grind` (feature id, length, height, entry/exit directions), `gap` (length, drop, landing slope, needed min speed), `stairs`, `bank`, `manual`, `bridge`.
- **Derived, per edge:** terminal speed from the board's friction model; entry/exit speed bands; hazards.
- **Reachability:** flood fill from the player's spawn gives a **coverage universe** the suite must visit, and a list of *unreachable* skate-looking edges (design bugs).

**Useful grounding numbers [O], derived from `player.gd`'s constants:** downhill gain is `g·sinθ` and friction is `0.22 + 0.008·v²`, so the terminal speed on a grade is `v = √((g·sinθ − 0.22)/0.008)`.

| Trail grade (from the kit) | `g·sinθ` | Terminal speed on pavement |
|---|---|---|
| 5.7 % (median) | 0.56 m/s² | about 6.5 m/s |
| 12.4 % (p90) | 1.21 m/s² | about 11.1 m/s |
| 17.0 % (max) | 1.64 m/s² | about 13.3 m/s |

The wall-bail threshold is 6.5 m/s, so even the median trail grade reaches wall-bail speed. That is a **tuning question for the suite to answer**, not a verdict. (In the code, `grass` is the one sticky surface, with friction 5.0, so those slopes will not roll there. Whether the trail's dirt tread counts as `grass` depends on `_surface_below()`, which is a question for Gamer Grok. A real trail is likely walkable rather than rollable unless Phase 3 adds a paved section.) Also a flag: with `OLLIE = 5.4` and `g = 9.8`, apex height is about 1.5 m at standstill and about 1.7 m at 8 m/s. That is high for a "grounded" ollie. The suite will measure it, and I flag it for Graphy's realism target.

### 4.4 S2: the seeded maneuver suite

**Maneuver library** (each is a short, named macro of low-level inputs through the bridge's `low {move, buttons, frames}`): `push`, `carve_l/r`, `brake`, `ollie`, `ollie_gap`, `flick_*` (when Phase 2 adds flick tricks), `manual`, `grind_50`, `grind_board` (boardslide), `curb_hop`, `stair_gap`, `bank_ride`, `bail_forced` (deliberate bad landing to exercise the bail).

**Planner and controller.** A* over the graph picks edge sequences. A pure-pursuit controller follows each edge's polyline, a speed controller pushes to the entry band, and the maneuver macro fires at a computed `t_trigger` before the feature (`distance_to_feature / speed − pop_lead`).

**Seeding.** `seed = hash(world_version, edge_id, maneuver, k)` for run `k`. Each run jitters, from that seed only, the entry lateral offset (±0.3 m), entry speed (±10 %), heading (±5°) and pop timing (±60 ms). The same seed plus the same build gives the same trajectory (verified by obs hash, as `replay_check.py` already does).

**Coverage rule:** every edge, **both directions where physically sensible**, **three entry speed bands**, **K seeds each (default K = 8)**; every feature edge with **every maneuver that applies**; every spot with a "line" of three or more features. The first dry run reports the real edge count and wall time; I did not guess a count.

**Budget estimate [O].** The Dec 5 log shows about 4 game-seconds per wall-second per copy on a loaded box. A 10 s run is then about 2.5 wall-seconds, so 1,000 runs is about 40 minutes per copy; two to four copies in parallel is practical. A skate-only test scene without the town should be faster than that.

**Outcome classes** (computed from telemetry, not from the player's own trick text):

| Class | Rule [O] |
|---|---|
| `PASS` | Finished the maneuver, landed or exited cleanly, no bail |
| `SLOW` | Passed, but lost more than 40 % speed with no brake input (a "snag-lite") |
| `SNAG` | Speed fell below 20 % in under 0.5 s while push/roll was held and no wall/bail was logged |
| `CLIP` | Board, foot or pelvis proxy penetrates a collider by more than 2 cm (shape query each tick) |
| `FLOAT` | Wheels report grounded but board is more than 3 cm off the surface for more than 0.3 s |
| `BAIL` | With a **cause tag**: `wall`, `drop`, `sideways`, `off_rail`, `stairs` |
| `STUCK` | No progress along the edge for 3 s |

**Outputs.** `skate_report.json` (per edge, maneuver, speed band: pass rate across seeds, median/p95 speed loss, apex, air time, landing clearance margin); `snags.json` (position, normal, cause, a suggested fix such as "add 3 cm chamfer", "insert ramp", "widen gap landing"); a **top-down overlay PNG** per district (pass rate as colour); and a ranked fix list for Codet and Graphy 2.

### 4.5 S3: per-tick telemetry (the animation source)

Logged at the 60 Hz physics tick (downsampled to 30 Hz for fitting), JSONL, one object per tick:

```
{ "t": 12.483, "run": "hill_stairs/ollie_gap/s3/k5",
  "pos": [x,y,z], "vel": [..], "speed": 7.8, "heading": 1.57, "yaw_rate": 0.4,
  "state": "ride|air|grind|manual|bail",
  "wheels": [ {"id":"fl","grounded":true,"pos":[..],"n":[..]}, ... x4 ],
  "floor_n": [..], "grade": 0.057, "surface": "asphalt",
  "feet": {"l":[..],"r":[..]}, "pelvis_y": 0.93,
  "input": {"move":[0,-1], "jump":false, "manual":false},
  "events": ["pop","land","grind_start","bail:wall"],
  "clearance": {"to_feature": 0.18, "landing_margin": 0.42} }
```

Four wheel rays per tick are the key new data: they give true board pitch and roll on any surface and are also useful at runtime (4.6 item 1).

### 4.6 S4: mesh-driven animation generation

**Principle.** Graphy 2's authored and mocap clips stay the *look* of the body. Generated data fixes what authored clips cannot know: **where the world actually is**. So generated tracks are:
- **Authoritative** for the board (pitch, roll, yaw, flip rotation) and the root contact path;
- **Additive corrections** for the body (crouch depth, knee flex, lean, pelvis offset, arm lag), laid over Graphy's clips;
- **Fully baked** only for bails and for per-spot "signature" clips.

**Generated clip families**

1. **Slope-conforming ride (runtime, procedural).** Board pitch from the two truck ray heights over the wheelbase (`pitch = atan2(y_front − y_rear, wheelbase)`), roll from the left/right pair; body lean from lateral acceleration (`tanφ = v·yaw_rate / g`); crouch from speed and grade. Cheap and always correct, so it ships as code reading `wheels[]`, with the telemetry used only to *validate and tune gains*.
2. **Pop-timing curves over real heights (baked parameters).** For each curb, ledge or gap, fit `crouch_start`, `pop`, `apex` and `land_prep` times to the measured jump: `apex_time = v_y0/g`, `air_time` from telemetry, with the crouch starting about `0.18 s` before the pop **[O]** and knee flex scaled by `(feature_height + margin) / apex`. Output: Bezier tracks (4.7).
3. **Flip and shove-it board rotation.** A kickflip is a 360° roll about the board's long axis spread over the air time (shove-it is 180° yaw); the rotation curve is solved against the *measured* air time so the board is level again before the landing tick.
4. **Grind lock (spline-aligned).** Root and board follow the rail `Curve3D` offset; the board yaw relative to the rail is 0° (50-50) or 90° (boardslide) from the approach angle; a `balance` time series from lateral error feeds Graphy's grind `BlendSpace1D(balance)` or its AnimationPlayer equivalent.
5. **Contact-driven bail.** Classify the impact (front / back / side, from the normal and velocity), choose the matching `bail_*` clip family, and for physics-driven bails **bake the ragdoll to an `Animation`** by sampling bone transforms at 30 Hz. This makes the Phase 2 filming ring buffer and replays deterministic, with `PhysicalBoneSimulator3D` (`physical_bones_start_simulation`) used only to *record*.
6. **Per-spot signature clips.** For each named spot and trick (for example `hill_stairs_ollie_gap_med`), a fully baked clip with a validity envelope (entry-speed range, lateral tolerance). Runtime uses it only when the player's entry is inside the envelope and falls back to procedural otherwise. It also gives Filming a polished replay.

**Feeding Graphy 2's rig exact contact targets.** For every clip, export `contacts.json` per frame: `FootSocket_L/R` world and board-local targets, ball-of-foot contact flags, wheel contact points and normals, pelvis height target, `ik_weight` curves (1.0 riding and grinding, 0.3 in flips, 0 in bails: Graphy's numbers), and **event keys** (`foot_plant`, `wheel_land`, `grind_lock`, `grind_end`, `bail_impact`) for audio and FX. `TwoBoneIK3D` "provides deterministic results" and "requires a pole target" ("TwoBoneIK3D"), so the pole positions are exported too. **[V]**

**Output format: regenerate, do not hand-edit.** Clips are described as small JSON specs (`clip_specs/*.json`) and built by a `@tool` script (`skate_clip_builder.gd`) that creates `Animation` resources with `add_track` and the `position_track_insert_key`, `rotation_track_insert_key` and `bezier_track_insert_key` calls ("Animation"). **[V]** The built `.tres`/`.res` files are therefore reproducible and diff-friendly. A `skate_clips.json` manifest lists clip name, phase, blend parameters, validity envelope and contact events.

**The AnimationTree question (Graphy #61 vs v10).** Godot's docs say that when an `AnimationTree` is linked to an `AnimationPlayer`, "playback and transitions should be handled using only the AnimationTree," and the player "should be used solely for adding, deleting, and editing animations" ("AnimationTree"). **[V]** That is almost certainly why v10 kept AnimationPlayer-only (its root-motion seek and code overlays use the player directly). The pipeline is therefore built to **work with either choice**:

| | **Option 1: AnimationPlayer only (v10 style)** | **Option 2: AnimationTree for skate mode only (Graphy #61)** |
|---|---|---|
| Playback | `AnimationPlayer.play()`; crossfades | Tree owns playback while riding; player is just the clip library |
| Generated body data | **Baked composites**: generated deltas are pre-added onto Graphy's base clips offline, one full clip per variant | **Additive layers** (`Add2`/`OneShot`) over base clips, blended at runtime |
| Pros | No change to the working v10 locomotion/root-motion path | Fewer clips; live blending of balance and lean |
| Cons | More clips on disk; no live blend | Needs a **spike**: toggle `tree.active` on `board_on/off` and prove root motion and code overlays recover |
| My recommendation | Ship Phase 2 slice 1 on Option 1 | Move to Option 2 only after the spike passes |

Either way the *board* animates identically. It is either a `prop_board` bone track (Graphy's 56-bone proposal, pending Issac) or a node track on `Board:position/rotation` today. The builder emits both targets from one spec.

### 4.7 Fit check (does the animation match the world?)

Automated, per generated clip, replayed against the colliders:
- **Float:** wheel contact expected but board more than 3 cm off the surface.
- **Clip:** any proxy (board corners, foot, pelvis, hands) more than 2 cm inside a collider.
- **Foot-to-socket error** more than 2 cm while IK weight is 1.
- **Pelvis floor:** below a minimum height (no sitting through the ground).
- **Timing:** pop and land ticks within 2 ticks of the telemetry events.

Then the **vision critic** looks at an 8-frame contact sheet per clip from two angles and answers: are the feet on the board, is the board on the surface, is the landing visible to the camera, does anything pop? Scores are advisory and are logged next to the numeric check; a clip is "green" only when the numeric check passes and the model flags nothing on 2 of 3 runs. Human review of a sampled contact sheet stays in the loop.

### 4.8 Determinism, storage, repo hygiene
- Seeds and `obs_hash` per step, exactly like `phase1_check.py` / `replay_check.py`. Two fresh processes must agree.
- Ragdoll determinism across runs is **unverified [U]**, which is one more reason to bake it.
- Telemetry and frames are large. Keep them in `skate_lab/runs/` and `arcade_lab/reports/` and **gitignore** `runs/`, `reports/**/frames/`, `*.npz`, `*.mp4`. Commit the small outputs: specs, manifests, graph, the summary report and tuning packs.
- **Repo note for the GitHub task:** `/workspace/college-hacker-game` and its subfolders are **not a git repository** (all four probes returned "not a git repository"). Nothing here was initialised or pushed.

### 4.9 Build steps (skate), sized like the roadmap

| Step | Deliverable | Size |
|---|---|---|
| S-1 | Collider/spot exporter in the game (`colliders.json`) and `skate_snapshot()` + 4 wheel rays | S |
| S-2 | Heightfield + object scanners → `skate_graph.json` (Python), thresholds file | M |
| S-3 | Bridge hooks: `skate_setup`, telemetry stream, `probe`/`height_at`; maneuver macros + controller in the Python client | M |
| S-4 | Suite on Harbor End first (all spots), report + overlay | M |
| S-5 | Extend to the valley (roll lines, trail, bridge) | M |
| S-6 | Clip builder + fit check; procedural ride layer; pop curves | M |
| S-7 | Bail baking; per-spot signature clips | M |
| S-8 | Vision critic pass and Graphy 2 review loop | S |

---

## 5. How the two pipelines help each other

- *Balance Bar* and *Flip Rhythm* produce the **thresholds** (balance gain, flick deadzone) the skate suite then **exercises in 3D**.
- The skate suite's pass-rate and snag maps tell Codet where the world kit blocks skating, and tell Graphy which clips need which envelopes.
- *Hall Monitor* results (cone angle, recognition time) become the Phase 3 trespass-spot rules, so skating a "trespass" spot has the learnable heat rule described in 1.4.
- Same tooling: seeds, lock-step, JSONL, `obs_hash`, small outputs committed, big outputs ignored.

## 6. Decisions and risks

**Decisions for Issac**
1. Should AI agents write arcade cabinets in the separate `arcade_lab/` project (my recommendation), with Gamer Grok copying approved ones into the game?
2. Skate animation: **Option 1** for the first slice (my recommendation) or Option 2 now? And the `prop_board` bone (56 bones) now or node-track mode first?
3. Do you want the ollie apex retuned toward a grounded height (about 1.5–1.7 m by the current constants) before Phase 2?
4. Cabinet rewards: keep flat Fun +20 for v1, or scale with score?

**Risks**
- **Vision-model noise.** Mitigation: repeats, pixel metrics, human gate.
- **2D numbers may not transfer to 3D.** Mitigation: tuning packs are starting points confirmed by the bridge counters.
- **Heightmap collision is 2 m**, so valley skating is rolls and banks only; discrete features must come from props and greybox. Mitigation: the object scanner plus Codet adding spot metadata in the district dressing.
- **Box is slow and shared.** Mitigation: small views, sampled frames, batch off-peak.
- **GTA VI facts are mostly reviewer reports** and I could not load Rockstar's own pages. Mitigation: they are tagged and used only as design inspiration.

---

## 7. Verified vs. unconfirmed (one-page audit)

| Claim | Status |
|---|---|
| GTA VI released Nov 19, 2026 on PS5 and Xbox Series X\|S; two delays announced May 2, 2025 and Nov 6, 2025 | **[R]** via Powell quoting Rockstar Newswire; also stated in VGC |
| GTA VI Extended Look: 26 minutes, Netflix then YouTube, Aug 27, 2026 | **[V]** (Conditt) |
| GTA VI police use stations and line-of-sight; NPC focus menu; weighty-but-responsive vehicles | **[V]** as hands-on review (Linneman; Judd) |
| GTA VI traversal quotes from the animation director | **[R]** (Dwiar; developer notes to TechRadar) |
| GTA VI skateboarding | **[U]** none found |
| GTA VI animation technique (Euphoria, motion matching, etc.) | **[U]** none found |
| GTA IV used Euphoria; drunk-walk and truck-climb used it as gameplay | **[V]** (McKeand; Kolan) |
| GTA IV arcade cabinets | **[U]** none found |
| GTA V on-foot feel vs GTA IV | **[U]** only vehicle sources found |
| Bully classes are mini-games; trouble meter; busting; skitching | **[V]** ("Bully") |
| Bully board slope/surface/indoor-trouble details, ollie button | **[C]** ("Skateboard") |
| Bully Shop class is rhythm input; carnival tickets | **[C]** ("Bully: Scholarship Edition") |
| Godot 4.7 facts (`--headless`, `AnimationTree` note, `Animation` key methods, `TwoBoneIK3D`) | **[V]** (docs) |
| Reaction times, thresholds, budgets, gates | **[O]** design numbers |

---

## Works Cited

Beeching, Edward, et al. "Godot Reinforcement Learning Agents." *arXiv*, 2021, arxiv.org/abs/2112.03636. Accessed 9 Dec. 2026.

"Bully (Video Game)." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Bully_(video_game). Accessed 9 Dec. 2026.

"Bully: Scholarship Edition." *Giant Bomb*, giantbomb.com/wiki/Games/Bully_Scholarship_Edition. Accessed 9 Dec. 2026.

Conditt, Jessica. "Guns, Cars and Chihuahuas: Breaking Down the GTA 6 Extended Look." *Engadget*, 27 Aug. 2026, www.engadget.com/2245942/guns-cars-and-chihuahuas-breaking-down-the-gta-6-extended-look/. Accessed 9 Dec. 2026.

Dwiar, Rob. "'Traversal Is Far More Fluid Than Anything We've Achieved Before': GTA 6 Dev Explains How Leonida Demanded 'Faster Pacing.'" *TechRadar*, 29 Nov. 2026, www.techradar.com/gaming/traversal-is-far-more-fluid-than-anything-weve-achieved-before-gta-6-dev-explains-how-leonida-demanded-faster-pacing-in-our-world-of-realism-compared-to-red-dead-redemption-2s-appropriate-slower-heartbeat. Accessed 9 Dec. 2026.

Godot Engine. "AnimationTree." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/classes/class_animationtree.html. Accessed 9 Dec. 2026.

---. "Animation." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/classes/class_animation.html. Accessed 9 Dec. 2026.

---. "Command Line Tutorial." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/tutorials/editor/command_line_tutorial.html. Accessed 9 Dec. 2026.

---. "PhysicalBoneSimulator3D." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/classes/class_physicalbonesimulator3d.html. Accessed 9 Dec. 2026.

---. "TwoBoneIK3D." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/classes/class_twoboneik3d.html. Accessed 9 Dec. 2026.

---. "Viewport." *Godot Engine Documentation (Stable)*, docs.godotengine.org/en/stable/classes/class_viewport.html. Accessed 9 Dec. 2026.

Gharib, Anthony. "A Breakdown of 'Grand Theft Auto VI' Sports and Activities across Leonida." *ESPN*, 27 Nov. 2026, www.espn.com/gaming/story/_/id/50600354/gta-vi-sports-activities. Accessed 9 Dec. 2026.

"Grand Theft Auto IV." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Grand_Theft_Auto_IV. Accessed 9 Dec. 2026.

"Grand Theft Auto V." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Grand_Theft_Auto_V. Accessed 9 Dec. 2026.

Judd, William. "Is GTA 6 the Best-Looking Racing Game Ever?" *Digital Foundry*, 19 Nov. 2026, www.digitalfoundry.net/features/is-gta-6-the-best-looking-racing-game-ever. Accessed 9 Dec. 2026.

Kolan, Patch. "GTA IV: NaturalMotion's Euphoria Technology." *IGN*, 24 Jan. 2008, updated 13 May 2012, www.ign.com/articles/2008/01/24/gta-iv-naturalmotions-euphoria-technology. Accessed 9 Dec. 2026.

Linneman, John. "Review: Grand Theft Auto 6: A Landmark Achievement That Redefines a Console Generation." *Digital Foundry*, 18 Nov. 2026, www.digitalfoundry.net/reviews/grand-theft-auto-6-a-landmark-achievement-that-redefines-a-console-generation. Accessed 9 Dec. 2026.

McKeand, Kirk. "Nine Years Later, One Feature in GTA4 Has Never Been Bettered: Here's Its Story." *Eurogamer*, 12 Feb. 2017, www.eurogamer.net/one-thing-about-gta4-has-never-been-bettered. Accessed 9 Dec. 2026.

Powell, Chevaugn. "Every GTA 6 Delay, with Rockstar's Own Dates." *Technobezz*, 5 Dec. 2026, www.technobezz.com/gta-6-delays. Accessed 9 Dec. 2026.

"Rockstar Has Revealed the Official Launch Trailer for Grand Theft Auto 6." *VGC*, 15 Oct. 2026, www.videogameschronicle.com/news/rockstar-has-revealed-the-official-launch-trailer-for-grand-theft-auto-6/. Accessed 9 Dec. 2026.

"Skateboard." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Skateboard. Accessed 9 Dec. 2026.

Zhang, Alex L., et al. "VideoGameBench: Can Vision-Language Models Complete Popular Video Games?" *arXiv*, 2025, revised 14 May 2026, arxiv.org/abs/2505.18134. Accessed 9 Dec. 2026.

**Project documents consulted (internal; not MLA sources):** Graphy 2, `art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md`; `godot_slice/docs/design/core_loop.md`; `godot_slice/docs/phase1_status.md`; `godot_slice/docs/design/agent_bridge.md`; `godot_slice/docs/agent_bridge_status.md`; `godot_slice/docs/v10_status.md`; `art-work/world_kit/note.md` and `terrain/heightmap_meta.json`; read-only skims of `godot_slice/scripts/player.gd` and `agent_actions.gd`.
