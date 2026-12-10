# Day Two content plan

By Peyton, Sat Dec 5, 2026, about 4:35 AM PT (America/Los_Angeles).

A scoped plan for the week of campus life **after** the first playable section. It turns New Bot 1's six short seeds in `docs/writing/10_day_two_and_beyond.md` into build-sized pieces. That writing file was read only and was not edited. Nothing here goes into the game until Issac says so, and every seed is still marked `[NEW, needs Issac OK]`.

Tone, as already set: fun first, Fable-style humor, Greek gods, knights, adventure and sci-fi. No edgy dark arts. Jules stays grounded. One quiet beat can sit without a joke on top.

## What I read

- `docs/writing/10_day_two_and_beyond.md` (the six seeds)
- `docs/research/story_canon_conflicts.md`
- `docs/research/issac_decision_sheet.md` (**recommendations only; Issac has not approved them yet**)
- `Chapters/01_Arrival/` (overview and the current basement plan)
- `docs/research/frat_basement_dorm_reference.md`
- `docs/research/library_open_books_spec.md`
- `docs/research/first_playable_gameplay_brief.md` (hangouts, linger menus, the last-bus Hearing)
- `docs/research/floor_plans_and_home_building_reference.md` (Condition + Comfort + Favors)

**Not on disk:** `docs/research/basement_home_system_spec.md` does not exist yet. The home fix-up idea lives in the two files above (rehab stages 1–8, Condition / Comfort / Favors). `docs/research/essay_hearing_spec.md` is also not on disk yet. Until it is, treat the Hearing as described in the first-playable brief and in writing file 04.

## How this sits after the first playable

The first playable loop, in New Bot 1's drafts, is files 01–06: moving day at the laundromat apartment, Mara at the cafe, the bag on the railing, the last-bus essay and Hearing, the Python lab, and a day on the block. **C12 is still open.** The decision sheet *recommends* keeping that town loop as the first playable, and building the frat-house basement (C05, already decided) later as the story's start. These six seeds all take place in town — an office, a hall, the arcade, the bus, the stop, the footpaths — so they fit after 01–06. If Issac instead makes the Arrival chapter the first playable, these seeds wait until Jules is living in town.

Seeds S1 (office hours), S2 (the lecture) and S4 (the ledger) already have sample lines in file 04's essay track. In that draft, the first visit can happen *during* the first playable, before the Hearing. Day Two then adds return visits and the three new evenings (S3, S5, S6). This plan keeps that split, so we do not rebuild file 04 by accident.

The basement home fix-up (muck-out, lights, leaks, later the armory inspection) is a later slice. None of these six seeds need it. The only light hook is the moving-day toolbox, which S5 can use to hold a lamp post.

The in-game library is also optional flavor here, not a requirement. The one natural hook is Ines* the librarian as a possible Lantern Night volunteer, already suggested in the seed.

New Bot 1's own note still holds: these evenings need a linger, a flyer, and a door that's already open — not a new villain, a new lab, or a new engine system.

## Open decisions (not yet approved)

Mark any seed that depends on one of these. Recommendations from `issac_decision_sheet.md` are **not** locked in.

| Decision | What it changes here |
|---|---|
| **C12** — where the first playable starts | All six seeds. They assume Day Two is town life after files 01–06. If the first playable is the Arrival basement chapter instead, hold this whole plan. |
| **C09** — who the villains are | S4, lightly. The seed already keeps the "sync-ping" unnamed. Do not add a named organizer until C09 is settled. The other seeds name no villain. |
| **C17** — Mara's personality | Optional Mara cameos in S2, S3 and S6. New Bot 1 already wrote both takes. The seeds play fine if she simply does not appear. |
| **Q16** (writing index) — is Izack an ordinary emeritus, or the Architect with a wink? | S1 and S2. Both takes are playable; do not lock a reveal in this slice. |
| **Q19 / Q29** — is Lantern Night a real event, or just a flyer? And when is it? | S6. Easy to cut back to the flyer. |
| **Q30** — keep the name Clayborn*, or leave him "the busker"? | S5 only. |
| **Suno / ElevenLabs** (decision sheet item 8) | S5, only if we want a real sung second verse. The recommended answer is not to subscribe yet, so a hummed or instrumental verse plus his short spoken lines is enough. |
| **C01, C08, C15, C24**, and the two music-tone questions | No seed is blocked. Plan the work for the Godot slice we already have, and keep Jules's look grounded. C24 already points at Fable-playful humor. |

---

## The six seeds

### S1. Office hours with Professor Izack Thorne — **Small**

**Pitch:** The office door is already open; Jules can talk about the lab, the essay, or just sit with the chalk dust and the unnamed mug.

**What the player does:** Walk into a small office any time the lab or essay is in progress (or come back after). Pick a topic for that visit: the lab ("what is it *for*?"), the essay ("where's the thing that stopped?"), a lab-retry reset if Lab 1 is out of tries, or "Just sit." Leave whenever they want. Izack never follows them into the hall.

**Systems it reuses:** The linger / topic menu from the landing hangout (`first_playable_gameplay_brief.md`, writing file 01). Essay and lab flags from files 04 and 05, including `visited_izack`. A lab-retry reset, if Gamer Grok wants office hours to mean something. Optional later hook: Izack can point Jules at one public-domain title, which uses the library checkout if that feature is already in.

**New assets needed:** One small office: open door, chalk dust, a shelf of five mismatched mugs (one with no name). Izack's character, if he is not already in the town slice. A short visit menu.

**Dependencies:** **C12** (when this week happens). **Q16** (both Izack takes stay playable). First-visit sample lines already live in file 04; Day Two is the visit menu and return trips. No C09 or C17 required.

**Recommended order:** **1st.** Cheapest campus visit, already advertised, and it helps the lab and the essay without a new plot.

---

### S2. Guest lecture: "The Seventh Silence" — **Medium**

**Pitch:** A public talk that hands Jules the Hearing's question early: the database knows who rode, and has no column for who it stopped carrying.

**What the player does:** See a flyer, sit in the back row, hear three or four short beats (comedy first, then the thesis), optionally ask a question, and leave with the room as the cardboard "CHAIRS ARE NOT LOAD-BEARING" sign falls over. No evidence flag; it just means the Hearing can skip the preamble if the same professor is asking "Who did your count leave out?"

**Systems it reuses:** Flyers already written in files 04 and 08. The Hearing question from file 04 and the first-playable brief. Flag `heard_lecture`. Optional: Ada* and Ottilie* as ambient students.

**New assets needed:** A mid-size hall, a lectern, free-tea table, and the cardboard sign. This is the main cost. If the first-playable Hearing already covers the same idea, this hall can wait.

**Dependencies:** **C12**. **Q16** (same Izack question as S1). No villain and no Mara required (**C17** only if she happens to sit in the back and leave on her own). Best *before* the Hearing, which means this may belong in the first playable (as file 04 already drafts it), not in Day Two.

**Recommended order:** **5th**, or keep it inside file 04 if that script is built as written. Do not stand up a lecture hall just to repeat a question the Hearing will ask anyway.

---

### S3. Tabletop night — **Medium**

**Pitch:** Thursday at the arcade's back table, Theo* is the dungeon master, and the only rule is the one from the landing: "What would you like to do?"

**What the player does:** Show up on Thursday (Theo* has already mentioned it). Linger through a short, silly session — a laundromat dragon, a couch that will not climb stairs, a bus that is also a ship. Leave at any time; Theo* saves the character sheet under a soda can. Once, Jules can run one scene and watch Theo* be a terrible player. Pip* only sits here if Jules punched up at the railing (and the redemption beat is done if they piled on). Tanner* is not invited.

**Systems it reuses:** The hangout / linger menu and "once per visit" rapport tick (`qualify()`, writing files 01 and 06). Railing flags from file 03. The expression wheel, for optional in-character jokes. No new morality test.

**New assets needed:** The arcade's back table (the town already has an arcade on Cafe Row; this is a back-room corner, dice, a soda can, a paper sheet). A short mock-epic script. Optional snacks if Pip* comes.

**Dependencies:** **C12**. Needs the landing advertise from files 01 and 06, and a Thursday on the clock. Railing outcome changes who sits, but the night still runs if Jules comes alone. **C17** only for an optional Mara spectator who leaves on her own. No C09.

**Recommended order:** **4th.** The best new hangout, but it needs the arcade corner and more writing than S1 or S4. Strong runner-up for the first Day Two slice if the team would rather deepen Theo* than add a busker.

---

### S4. The driver's name ledger (return visit) — **Small**

**Pitch:** After the Hearing, Jules sits again with Gus* and the coffee-ringed notebook that keeps first names the ridership app will not.

**What the player does:** If this is the first interview, play file 04's existing visit. If it is a return (`interviewed_driver` already set), sit on the empty bus or in the depot office, examine the notebook (names in three pens; some ticks stop, and nothing is crossed out), and hear a short after-Hearing line. Jules may not copy the names. A Strong essay gets one quiet beat: "Somebody counted." No joke after it.

**Systems it reuses:** The last-bus ride, Gus* interview, evidence notebook, and Hearing results from file 04 and the first-playable brief. Flags `interviewed_driver`, `tipped_fund`, and the Strong-essay outcome. The Name Log notebook art (quiet-piece prop) can stand in for Gus*'s battered book if Graphy 2 is willing to reuse the shape, not the same cover.

**New assets needed:** Almost none if the bus already exists. At most, a depot-office corner and the coffee-ringed notebook. No new character.

**Dependencies:** **C12**. Best after the Hearing, so the first playable should be done. **C09:** keep the "paper doesn't ping the registrar" line unnamed; do not turn this into a villain clue yet. Theme A stays gentle: names survive a system that only wants numbers. Do not invent a tribute, and do not make the stopped names a list of the dead.

**Recommended order:** **2nd.** Tiny, already written in spirit, and it is the right quiet beat the morning after the Hearing.

---

### S5. Clayborn* the busker, a whole song — **Small** (Medium only if a new character model and a sung verse are both new)

**Pitch:** The street musician at the stop is already ambient; this is what happens if Jules stays for the second verse.

**What the player does:** Stand and listen. A hat is there; a tip is optional and does not buy the scene. After a long linger, the second verse and the quiet line: "Most people don't stay for the second verse." Optional tiny help: the lamp post hums off-key. Jules can just listen while Clayborn* retunes it, or hold the post if the moving-day toolbox is unpacked. Then the last bus arrives, or it rains, and he packs up on his own.

**Systems it reuses:** Ambient busker lines from files 06, 07 and 08. The linger leave-when-you-want rule. Optional toolbox from moving-day unpacking (file 01), not the full basement rehab. A later nod at the stop is enough; no rapport machine is required. Flag `heard_second_verse` (new, once).

**New assets needed:** A busker at the Cafe Row stop or plaza, with an instrument "somewhere between a cello and a theorem." A lamp post that can change pitch. A short second-verse cue (instrumental or hummed is enough).

**Dependencies:** **C12**. **Q30** (name vs. "the busker"). **Suno / ElevenLabs** only if someone wants a real sung verse; the recommended answer is not to subscribe yet, so MELON can keep this free and original. **Do not** make him a golem or a campaign reveal in this slice. He is a busker who talks in short, kind sentences.

**Recommended order:** **3rd.** A new evening verb the first playable does not have — stay and listen — with almost no plot risk.

---

### S6. Lantern Night — **Medium**

**Pitch:** Students walk the footpaths with cheap paper lanterns and may say their own names at the gate, so "the path knows who's walking it."

**What the player does:** Pick up a lantern, walk, linger, or go home. At the gate: say your name (a small tick in a paper book, toast: "The path has you down."), just walk through (allowed, no scold), or watch. Optional ambient cameos: Theo* forgets the last line of a short poem; Pip* says his name too loud, then whispers it; if the essay was Strong, Gus* stays on the bus, pats the dashboard, and mouths his own name once. Lanterns dim from gold to ember, and people go home. No grade, no evidence, no morality test.

**Systems it reuses:** Flyers from files 06 and 08. Linger and leave-when-you-want. Optional Ines* from the library spec as the gate volunteer (or a generic RA*). Strong-essay flag for Gus*'s cameo only — it is a rhyme, not a gate. **C17** Mara takes are already written, and only if it is already her night off.

**New assets needed:** Paper lanterns (root-light look, amber, cheap), a gate table, the paper book, and a dusk lighting pass on the footpaths. Cameo placements, not new cast, if those people already exist.

**Dependencies:** **C12**. **Q19 / Q29** (real event vs. flyer; end of term vs. a Friday in the Summer slice). **C17** only for the optional Mara walk. This is the warm Theme A ending for the first-playable week, and it is also the easiest seed to cut.

**Recommended order:** **6th.** A lovely closer, but it waits on Issac's event call and needs more art than the first three.

---

## Recommended build order (all six)

| Order | Seed | Size | Why here |
|---|---|---|---|
| 1 | S1 Office hours | Small | Already hooked in file 04; reuses the visit menu; helps lab and essay |
| 2 | S4 Ledger return | Small | The quiet after-Hearing scene; almost no new assets |
| 3 | S5 Busker, second verse | Small | New "stay and listen" verb; optional toolbox; no plot twist |
| 4 | S3 Tabletop night | Medium | Best new hangout; needs the arcade corner and a short mock-epic |
| 5 | S2 Lecture | Medium | Build only if it is not already in file 04; otherwise leave it there, before the Hearing |
| 6 | S6 Lantern Night | Medium | Week-ending treat, after Q19 is answered |

---

## Suggested Day Two slice: build these three first

**S1 Office hours, S4 the ledger return, and S5 the second verse.**

Why these, and not the hall, the arcade night, or the festival:

1. They reuse systems the first playable is already supposed to have — a linger menu, the lab and essay flags, the Hearing's aftermath, the last bus, and the moving-day toolbox — instead of asking for a new lecture hall, a tabletop ruleset, or a campus-wide event.
2. S1 and S4 are already sampled in file 04, so the writing is further along. Day Two just gives office hours a real visit menu, and gives Gus* a reason to see Jules again after the vote.
3. Together they feel like a full next day: campus in the afternoon (Izack), a quiet evening on the bus (Gus*), and a reason to stand still at the stop (the second verse). That is a week of campus life without starting a new act.
4. None of them need a locked villain (C09), a locked Mara personality (C17), or a paid music tool. The open questions they do touch (Q16, Q30, a hummed verse) can stay as two takes or a placeholder name.

**Runner-up:** swap S5 for S3 if the team would rather spend the evening with Theo* at the arcade. That is a good trade, just a bit more art and script.

**What waits:** S2 stays in the first-playable essay track unless Issac wants the hall as its own event. S6 waits on whether Lantern Night is a real date on the calendar. The basement home fix-up and the library's fading-ink checkout stay on their own tracks; they can flavor these evenings later, but they should not block Day Two.

Issac can still keep all six as small evenings, pick two, or cut freely (writing index Q28). This slice is only the first build, so the rest of the week stays easy to trim.
