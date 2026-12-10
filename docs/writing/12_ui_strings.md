# 12 · UI Strings (for Gamer Grok)

> **Status: complete first pass (Dec 5, 2026), by New Bot 1 (writing lane).** A paste-ready table of in-game text, one string per row: **key | text | where it shows up**. **1041 strings.** Nothing here is in the build, and no engine file was touched. Strings new to this file are marked **[NEW, needs Issac OK]**; everything else is pulled from `09_first_playable_banter.md` and `05_intro_python_lab_pc.md` with the keys from `docs/research/first_playable_gameplay_brief.md`. **C17 and C09 stay open:** Mara's Take A and Take B both appear (`...sent.mara.scripted/familiar` and `...sent.mara.keeper`), no villain is named. **Bryce is not used.** **Peyton's Name Log rename is applied** (Marcus Webb → **Nate Briggs**, plus the other renames) in section 9.

## How to use

- **One row = one string.** Pools (a key with a list in 09) are flattened to `key.01`, `key.02`, … in the same order as 09. To use a pool, collect every row whose key starts with the same stem (for example all `taunt.knight.*`) into a flat array. The stem matches the key in the brief (`taunts.json` → `knight`, `greek`, new `scifi`; `evidence.json`; `hangouts/mara.json`; `labs/last_bus.json`).
- **Placeholders.** `{n}`, `{name}`, `{score}` are filled by code. `Gus\*`-style names are placeholder NPCs (asterisk is part of the placeholder; strip it if Issac approves the names).
- **Italic and stage directions.** `*(thunderclap)*` or `*(salutes back with a spoon)*` is a stage direction or animation cue, not spoken text; Gamer Grok can drop it or show it as a small toast. `*word*` is a stressed word.
- **Real lab names.** Hints use the real lab (`sensor_ok`, `manual_count`, `analyze(rows)`), not the brief's sample `SENSOR=DROP`. The four check names in section 6 should match whatever the grader prints.
- **Dedupe.** Pools are written to avoid immediate repeats. If a pool has fewer than 8 left, reshuffle (09 note I2).
- **No-penalty rule.** Wrong cards, declined hangouts and failed checks never show a punishing or shaming string. Every "no" string is gentle.
- **The empty stop** is now called **Old Clinic** (renamed from "Harbor End", which is the whole town, per Peyton's canon check). The `ui.stop.*` keys in section 8 use it. The lab CSV still says "Harbor End"; that needs the same rename later.

## Sections

| section | strings |
|---|---|
| 1. Gesture wheel: names, tooltips, wheel text | 16 |
| 2. Gesture toasts and reactions (all NPC types, Mara in both C17 takes, Theo\*) | 211 |
| 3. Hanging out and myth trivia | 211 |
| 4. The cafe-steps fight (taunts, Tanner\*, props, yield, Pip\*) | 257 |
| 5. Moving day | 32 |
| 6. Python lab: hints, fail, pass, errors, unlock | 147 |
| 7. Evidence cards and the Hearing | 84 |
| 8. Menus, prompts and HUD text | 53 |
| 9. Name Log and the HarborNet write-up (Nate Briggs applied) | 30 |

## Open questions and items for Gamer Grok

1. **Key bind text.** `ui.wheel.hint` says `[Q]`; Gamer Grok owns the real binding.
2. **Check names** (`lab.check.*`) are suggestions; use whatever `last_bus_lab.py` prints.
3. **Take A / Take B (C17).** Keep both `scripted/familiar` and `keeper` rows; switch by one flag when Issac decides.
4. **Name Log wording on the quiet props** is Peyton's, from `graphy2_mara_look_and_names.md`. Graphy 2 redraws the PNGs; these rows are the text to match. The write-up's body is the *written-up and lost shifts* version, not the *fired and escorted* one. If Issac prefers a different name for the night tech, swap "Nate" and "Nate Briggs" together, including the fading first name.
5. **Hearing strings** here are the keys the brief supports (the three cards, two claims, wobble, results, revise). `13_essay_hearing.md` now holds all the Hearing v2 `ht.*` keys (about 110: statements, press, cards, COURT, Recess, hints, stamps, Step 2); the new menu and HUD buttons are in **section 10** below.
6. **No Fart on the wheel.** "Fart: disqualified" appears only as Mara's rulebook line in `gesture.dramatic_bow.sent.mara.familiar.03`.

---

## 1. Gesture wheel: names, tooltips, wheel text

| key | text | where it shows up |
|---|---|---|
| `gesture.thumbs_up.label` | Thumbs Up | Expression wheel: the slice label |
| `gesture.thumbs_up.tooltip` | The universal sign for 'sure, fine.' | Expression wheel: hover tooltip |
| `gesture.point_laugh.label` | Point & Laugh | Expression wheel: the slice label |
| `gesture.point_laugh.tooltip` | Use on the deserving. Never on the tired. | Expression wheel: hover tooltip |
| `gesture.victory_pose.label` | Victory Pose | Expression wheel: the slice label |
| `gesture.victory_pose.tooltip` | You did a thing. Tell the world. | Expression wheel: hover tooltip |
| `gesture.heroic_salute.label` | Heroic Salute | Expression wheel: the slice label |
| `gesture.heroic_salute.tooltip` | For knights, captains and cats. | Expression wheel: hover tooltip |
| `gesture.dramatic_bow.label` | Dramatic Bow | Expression wheel: the slice label |
| `gesture.dramatic_bow.tooltip` | Low. Slow. With the hand thing. | Expression wheel: hover tooltip |
| `gesture.shrug.label` | Shrug | Expression wheel: the slice label |
| `gesture.shrug.tooltip` | The honest gesture. | Expression wheel: hover tooltip |
| `ui.wheel.title` | Expressions | Expression wheel: heading while open (hold to open) |
| `ui.wheel.hint` | Hold [Q] and pick. Be kind. Or funny. | Expression wheel: footer line **[NEW; key bind is Gamer Grok's]** |
| `ui.wheel.blocked` | Not at them. Some jokes only go up. | Toast when Point & Laugh is blocked at a first-year or staff **[NEW]** |
| `ui.wheel.cooldown` | Give them a second. | Toast if the wheel is spammed **[NEW]** |

## 2. Gesture toasts and reactions (all NPC types, Mara in both C17 takes, Theo\*)

| key | text | where it shows up |
|---|---|---|
| `gesture.thumbs_up.toast.01` | Jules gives a thumbs up. The universe has been approved. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.02` | A thumbs up, deployed with confidence. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.03` | Thumbs up. No notes. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.04` | Jules approves. Of something. Probably. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.05` | The thumb has spoken. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.06` | A tiny thumbs-up for a tiny victory. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.07` | He gave the thumb. The thumb gave back. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.toast.08` | Jules endorses this message. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.01` | Jules points and laughs. A pigeon feels judged. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.02` | Point. Laugh. Repeat as needed. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.03` | A finger and a chuckle. The oldest weapon. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.04` | Jules laughs *at*. Use wisely. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.05` | The finger of justice, wielded with joy. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.06` | He laughed. The sound traveled. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.07` | Jules found it funny. Whatever it was. | Floating text above Jules when he performs the gesture |
| `gesture.point_laugh.toast.08` | Pointing, laughing, committing. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.01` | Jules strikes a victory pose. The wind helps. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.02` | Arms up. Chest out. Cape not included. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.03` | Victory! (Pending verification.) | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.04` | A pose of great consequence and no evidence. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.05` | Jules has won. He'd like you to know. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.06` | He's earned this. Probably. Let him have it. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.07` | VICTORY, with a flourish. | Floating text above Jules when he performs the gesture |
| `gesture.victory_pose.toast.08` | The pose holds for exactly one second too long. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.01` | Jules salutes. Somewhere, a knight nods. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.02` | A salute worthy of the Round Table's break room. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.03` | He saluted the air. The air saluted back. Allegedly. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.04` | Heroic. Dignified. A bit sudden. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.05` | A salute for the ages. Or at least the afternoon. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.06` | Sir Jules salutes the realm. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.07` | That salute had legs. And a plan. | Floating text above Jules when he performs the gesture |
| `gesture.heroic_salute.toast.08` | Respect, extended. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.01` | Jules bows with great drama. The audience is a lamp post. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.02` | A bow so slow it has a second act. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.03` | Low. Slow. Theatrical. Perfect. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.04` | Jules bows as though a standing ovation were pending. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.05` | The hand thing is crucial. He did the hand thing. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.06` | A bow, committed to completely. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.07` | Jules took a bow. Nobody asked for the encore. | Floating text above Jules when he performs the gesture |
| `gesture.dramatic_bow.toast.08` | Curtain. Applause. (There is no applause.) | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.01` | Jules shrugs. A full sentence in two shoulders. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.02` | He shrugged. The shrug said 'maybe.' | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.03` | Honest, effective, a little tired. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.04` | The shrug: when words would be overkill. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.05` | Jules shrugs. The universe shrugs back. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.06` | A shrug with its own opinions. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.07` | No comment. In shoulder form. | Floating text above Jules when he performs the gesture |
| `gesture.shrug.toast.08` | Shoulders up. Shoulders down. Meaning delivered. | Floating text above Jules when he performs the gesture |
| `gesture.thumbs_up.sent.stranger.01` | Thanks? I think? You're welcome. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.stranger.02` | ...Is that a 'yes' thumb or a 'bye' thumb? | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.kid.01` | PIP\*: "Oh! Thumbs! I... thumbs back!" | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.kid.02` | A thumbs up from a *real* student. I'm framing this. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.senior.01` | Cute. Don't get comfortable. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.senior.02` | ...Okay. Fine. Thumbs accepted. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.staff.01` | Thank you! That means a lot. It really does. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.staff.02` | Oh, thanks. First compliment all day. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.authority.01` | That's... encouraging. I think. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.authority.02` | Thumbs up from a student. I'll take it. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.stranger.01` | Excuse me? ...Okay, that was a little funny. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.stranger.02` | Did you just point at me? Rude. ...Accurate, but rude. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.senior.01` | TANNER\*: "Oh, you think that's funny? ...I'm a little red. It's the lighting." | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.senior.02` | You *pointed* at me. Nobody points at me. I'm a *senior*. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.blocked.01` | ...Jules reconsiders. Pointing is for the deserving. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.blocked.02` | He lowers his hand. That one wasn't a target. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.blocked.03` | Jules decides not to. The pigeons nod. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.authority.01` | Young man. Do you need a moment? | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.point_laugh.sent.authority.02` | I'd ask what's funny, but I'm afraid of the answer. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.stranger.01` | Congratulations? On what? | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.stranger.02` | I don't know what you won, but I'm happy for you. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.kid.01` | PIP\*: "Did you win?! What did you win?!" | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.kid.02` | I wanna do the pose too! ...Okay, I did it. How was it? | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.senior.01` | Show-off. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.senior.02` | Oh, here comes the speech. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.staff.01` | Hey, nice. Good for you. Seriously. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.staff.02` | Okay! Somebody won today! | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.authority.01` | A touch theatrical, but earned, I assume. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.victory_pose.sent.authority.02` | Let's save the pose for when the paper's graded. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.stranger.01` | ...Sir? Is that a salute? Yes, ma'am? | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.stranger.02` | A knight! Out here! In the *wild*! | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.kid.01` | PIP\*: *(salutes back, wobbling)* "At your service, Sir Jules!" | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.kid.02` | That was so cool. Do it again. No, don't. Do it once more. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.senior.01` | You're not a knight. You're a freshman with a salute. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.senior.02` | Salute received. Do not salute again. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.staff.01` | BENJI\*: "I... salute back? I salute back." | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.staff.02` | GUS\*: "Captain. At ease. Mind the step." | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.authority.01` | A tad militaristic for a Tuesday, but I appreciate the energy. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.heroic_salute.sent.authority.02` | Acknowledged. Please lower your hand before someone reports us. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.stranger.01` | ...Was that for me? It was, wasn't it. Thank you. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.stranger.02` | I feel like I should clap. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.kid.01` | PIP\*: "A BOW! I've never been bowed to! Is this what being important feels like?" | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.kid.02` | Sir Jules does *bows*. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.senior.01` | Don't be sarcastic. ...Okay, that was a good bow. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.senior.02` | Fine. Bow. I've seen better. Slightly. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.staff.01` | Oh! Thank you. Truly. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.staff.02` | Careful, you'll make me blush. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.authority.01` | Theatre department's loss is our gain, I suppose. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.dramatic_bow.sent.authority.02` | A bow. In 2026. Thank you. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.stranger.01` | Fair enough. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.stranger.02` | Honestly, same. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.kid.01` | PIP\*: "Is that a... no? Maybe? Both?" | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.kid.02` | Okay! Shrugs are valid! | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.senior.01` | Not an answer. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.senior.02` | Shrugs are for people without plans. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.staff.01` | That's the energy today. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.staff.02` | You and me both. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.authority.01` | I'll take that as a 'we'll see.' | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.shrug.sent.authority.02` | A shrug is not a thesis, but it's a start. | Speech bubble from a nearby NPC (by type) after Jules gestures |
| `gesture.thumbs_up.sent.mara.scripted.01` | Thumbs up. Baseline. Five out of ten. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.thumbs_up.sent.mara.scripted.02` | Safe. Boring. Appreciated. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.thumbs_up.sent.mara.familiar.01` | Thumbs up. 6/10. Warm, reliable, bread-and-butter. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.thumbs_up.sent.mara.familiar.02` | A thumb with substance. 7/10. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.point_laugh.sent.mara.scripted.01` | Point & Laugh. 3/10. Who are we laughing at? | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.point_laugh.sent.mara.scripted.02` | Don't point at the customers. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.point_laugh.sent.mara.familiar.01` | Point & Laugh. 4/10. Funny gesture, wrong room. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.point_laugh.sent.mara.familiar.02` | You can point, but you can't point *here*. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.victory_pose.sent.mara.scripted.01` | Victory Pose. 5/10. What did you win? | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.victory_pose.sent.mara.scripted.02` | Big energy. No receipt. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.victory_pose.sent.mara.familiar.01` | Victory Pose. 6/10. Needs more cape. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.victory_pose.sent.mara.familiar.02` | Victory Pose: loud, proud, a little sweaty. 7/10. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.heroic_salute.sent.mara.scripted.01` | Heroic Salute. 6/10. Crisp. A little military. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.heroic_salute.sent.mara.scripted.02` | A salute? In my cafe? ...Permission granted. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.heroic_salute.sent.mara.familiar.01` | Heroic Salute. 8/10. You can do that again, Sir Jules. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.heroic_salute.sent.mara.familiar.02` | *(salutes back with a spoon)* "At ease, soldier." | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.dramatic_bow.sent.mara.scripted.01` | Dramatic Bow. 8/10. That's a *bow*. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.dramatic_bow.sent.mara.scripted.02` | Wow. A bow. Thank you, sir. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.dramatic_bow.sent.mara.familiar.01` | Dramatic Bow: 9/10. I will think about it all week. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.dramatic_bow.sent.mara.familiar.02` | That's the hand thing. I like the hand thing. 9/10. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.dramatic_bow.sent.mara.familiar.03` | Dramatic Bow. 9/10. Fart: disqualified. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.shrug.sent.mara.scripted.01` | Shrug. 4/10. Use your words, new kid. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.shrug.sent.mara.scripted.02` | Efficient. Not impressive. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.shrug.sent.mara.familiar.01` | Shrug. 5/10. You can do better. You *can*. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.shrug.sent.mara.familiar.02` | A shrug with feeling. 6/10. | Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up) |
| `gesture.recv.thumbs_up.01` | *Toast:* "Mara gives you a thumbs up. It counts." | Toast when an NPC gestures at Jules |
| `gesture.recv.thumbs_up.02` | *Toast:* "A quiet thumbs up from across the room." | Toast when an NPC gestures at Jules |
| `gesture.recv.thumbs_up.03` | JULES (reply): "Thanks. I'll treasure it." | Toast when an NPC gestures at Jules |
| `gesture.recv.thumbs_up.04` | JULES: "That might be the nicest thing that's happened today." | Toast when an NPC gestures at Jules |
| `gesture.recv.point_laugh.01` | *Toast:* "THEO\* points and laughs at the stairs." | Toast when an NPC gestures at Jules |
| `gesture.recv.point_laugh.02` | *Toast:* "RAFA\* points at the crossword and laughs. It wins today." | Toast when an NPC gestures at Jules |
| `gesture.recv.point_laugh.03` | JULES (reply): "What's so funny?" / THEO\*: "The stairs. They don't know what's coming." | Toast when an NPC gestures at Jules |
| `gesture.recv.point_laugh.04` | JULES: "Is it me?" / MARA: "It's never you. It's the *vibe*." | Toast when an NPC gestures at Jules |
| `gesture.recv.victory_pose.01` | *Toast:* "PIP\* strikes a victory pose with a baguette." | Toast when an NPC gestures at Jules |
| `gesture.recv.victory_pose.02` | *Toast:* "BENJI\* did the thing! Nobody dropped anything!" | Toast when an NPC gestures at Jules |
| `gesture.recv.victory_pose.03` | JULES (reply): "Look at that form." | Toast when an NPC gestures at Jules |
| `gesture.recv.victory_pose.04` | JULES: "Somebody give that kid a medal." | Toast when an NPC gestures at Jules |
| `gesture.recv.heroic_salute.01` | *Toast:* "GUS\* salutes with the clipboard." | Toast when an NPC gestures at Jules |
| `gesture.recv.heroic_salute.02` | *Toast:* "THEO\* gives you a heroic salute from the landing." | Toast when an NPC gestures at Jules |
| `gesture.recv.heroic_salute.03` | JULES (reply): "At ease, soldier." | Toast when an NPC gestures at Jules |
| `gesture.recv.heroic_salute.04` | JULES: "I'm not a captain. ...But I'll take it." | Toast when an NPC gestures at Jules |
| `gesture.recv.dramatic_bow.01` | *Toast:* "THEO\* bows low. His soda stays upright." | Toast when an NPC gestures at Jules |
| `gesture.recv.dramatic_bow.02` | *Toast:* "MARA bows with a tray. Nothing spills." | Toast when an NPC gestures at Jules |
| `gesture.recv.dramatic_bow.03` | JULES (reply): "You're too kind." | Toast when an NPC gestures at Jules |
| `gesture.recv.dramatic_bow.04` | JULES: "I'm going to need a bigger bow." | Toast when an NPC gestures at Jules |
| `gesture.recv.shrug.01` | *Toast:* "RAFA\* shrugs at the crossword." | Toast when an NPC gestures at Jules |
| `gesture.recv.shrug.02` | *Toast:* "DOT\* shrugs at Dryer 4. Dryer 4 shrugs back." | Toast when an NPC gestures at Jules |
| `gesture.recv.shrug.03` | JULES (reply): "Same, honestly." | Toast when an NPC gestures at Jules |
| `gesture.recv.shrug.04` | JULES: "The shrug is catching." | Toast when an NPC gestures at Jules |
| `gesture.spam.any.01` | ...You're really committed to that. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.02` | Okay, that's a lot of gesture. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.03` | That's the third one. I'm keeping count. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.04` | Do you need something? A drink? A hug? | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.05` | I get it. You're expressive. We've established it. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.06` | Please, pace yourself. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.07` | Is that a tic? Be honest. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.08` | Okay, okay. I see you. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.09` | Save some energy for the rest of the shift. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.any.10` | The wheel is not a personality. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.mara.01` | Jules, I'm going to put you on the gesture waitlist. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.mara.02` | This is a cafe, not a mime school. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.mara.03` | If you bow one more time I'm charging a cover. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.mara.04` | Hephaestus is getting jealous. He's the only one allowed to be dramatic. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.theo.01` | The landing is not an audience. Well. It is. But a tired one. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.theo.02` | Easy, bard. Save it for the ballad. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.spam.theo.03` | You're stealing my act. | Speech bubble when the same gesture is repeated 3+ times |
| `gesture.alone.any.01` | Jules performs for an empty street. The street takes it well. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.02` | A gesture, unwitnessed. The pigeons are neutral. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.03` | He did it for himself. It still counts. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.04` | No one saw it. It was good, though. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.05` | A lamp post is an excellent audience. It never walks away. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.06` | Rehearsal. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.07` | That was for the archives. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.08` | He bowed to a trash can. It was a dignified trash can. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.09` | Alone, but committed. | Toast when Jules gestures with nobody in range |
| `gesture.alone.any.10` | A quiet moment of expression. Nobody has to know. | Toast when Jules gestures with nobody in range |
| `gesture.animal.pigeon.01` | The pigeon looks at you. The pigeon is unimpressed. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.02` | The pigeon takes a bow of its own. Show-off. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.03` | The pigeon salutes. It might just be itching. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.04` | The pigeon flaps off. You hurt its feelings. ...Or it just flew. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.05` | A pigeon gives you a thumbs up. ...That's a foot. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.06` | The pigeon shrugs. With wings. Impressive. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.07` | Pigeons don't care for victory poses. They have seen too many. | Toast when Jules gestures at an animal or object |
| `gesture.animal.pigeon.08` | The pigeon looks at the sky, then at you. It has seen things. | Toast when Jules gestures at an animal or object |
| `gesture.object.couch.01` | The couch does not react. Respectfully. | Toast when Jules gestures at an animal or object |
| `gesture.object.couch.02` | You bow to the couch. The couch has seen worse. | Toast when Jules gestures at an animal or object |
| `gesture.object.couch.03` | A salute to the old surplus couch. It's been through a lot. | Toast when Jules gestures at an animal or object |
| `gesture.object.couch.04` | The couch accepts your thumbs up. It doesn't have to. | Toast when Jules gestures at an animal or object |
| `gesture.object.espresso.01` | Hephaestus gleams. Possibly in response. | Toast when Jules gestures at an animal or object |
| `gesture.object.espresso.02` | You salute the machine. It lets out a little steam. Respect. | Toast when Jules gestures at an animal or object |
| `gesture.object.espresso.03` | The machine does not care about your victory pose. | Toast when Jules gestures at an animal or object |
| `gesture.object.espresso.04` | Hephaestus rumbles. Maybe approval. Maybe the pipes. | Toast when Jules gestures at an animal or object |
| `gesture.thumbs_up.sent.mara.keeper` | (a small nod) | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.point_laugh.sent.mara.keeper` | (raises an eyebrow) Mm. | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.victory_pose.sent.mara.keeper` | Okay. Good. | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.heroic_salute.sent.mara.keeper` | (a tiny smile) Good salute. | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.dramatic_bow.sent.mara.keeper` | (she actually laughs, once) That one, I like. | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.shrug.sent.mara.keeper` | Fair. | Speech bubble from Mara, **Take B "Keeper" only** (C17 open; use instead of the scripted/familiar scores) |
| `gesture.thumbs_up.sent.theo` | A thumb! The Oracle has spoken! ...It said 'fine.' | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |
| `gesture.point_laugh.sent.theo` | You dare mock the keeper of the landing? ...Do it again, I enjoy it. | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |
| `gesture.victory_pose.sent.theo` | A hero returns! Hold the pose. Hold it. Hold it. Okay, I'm getting tired for you. | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |
| `gesture.heroic_salute.sent.theo` | (salutes with a soda) At ease, soldier. The landing is safe. | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |
| `gesture.dramatic_bow.sent.theo` | (bows back, lower) I raise you one bow. | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |
| `gesture.shrug.sent.theo` | The shrug! The oldest philosophy. Socrates would be proud, and also confused. | Speech bubble from Theo\* on the landing (ambient; he never seeks Jules) |

## 3. Hanging out and myth trivia

| key | text | where it shows up |
|---|---|---|
| `hangout.invite.mara.01` | Mind if I sit? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.02` | Is this seat taken, or is it just a chair with opinions? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.03` | Got a minute? Or a sandwich? Either works. | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.04` | Room for a raccoon? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.05` | I'm on my lunch too. Want company or want quiet? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.06` | I won't talk if you don't want me to. | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.07` | Is it okay if I join you? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.08` | Window table's free. Want to share it? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.09` | I brought nothing. Sit with me anyway? | Jules's invite line in the hangout prompt |
| `hangout.invite.mara.10` | Not an invitation. Just... a chair's available. | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.01` | Mind if I take a seat on the throne? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.02` | Mind if I join the council? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.03` | Is the landing in session? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.04` | Got room for a bard's audience? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.05` | Soda for a story? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.06` | Do I need a password? | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.07` | I'm here for the landing. | Jules's invite line in the hangout prompt |
| `hangout.invite.theo.08` | Permission to sit, Keeper. | Jules's invite line in the hangout prompt |
| `hangout.accept.mara.01` | Sit. Don't hover. | NPC's accept line |
| `hangout.accept.mara.02` | Always. You bring good small talk. | NPC's accept line |
| `hangout.accept.mara.03` | Fine. But if you steal my pickle, we're done. | NPC's accept line |
| `hangout.accept.mara.04` | Pull up a chair, new kid. | NPC's accept line |
| `hangout.accept.mara.05` | Yes. I was just about to be bored. | NPC's accept line |
| `hangout.accept.mara.06` | Course. Mustard's on your side. Use it wisely. | NPC's accept line |
| `hangout.accept.mara.07` | Sure. But I'm eating. You're talking. | NPC's accept line |
| `hangout.accept.mara.08` | If you're quiet, you're welcome. | NPC's accept line |
| `hangout.accept.mara.09` | Okay. Sit. Be a person. | NPC's accept line |
| `hangout.accept.mara.10` | You can sit. You can also stay. | NPC's accept line |
| `hangout.accept.theo.01` | The council is in session! Sit! | NPC's accept line |
| `hangout.accept.theo.02` | Yes, friend! The landing welcomes you. Mind the dust. | NPC's accept line |
| `hangout.accept.theo.03` | You may sit. The couch and I agree. | NPC's accept line |
| `hangout.accept.theo.04` | The throne room is open. Please rinse your soda. | NPC's accept line |
| `hangout.accept.theo.05` | Come in, come in. Tell me everything. Or nothing. I'm easy. | NPC's accept line |
| `hangout.accept.theo.06` | Always. You're the only audience I trust. | NPC's accept line |
| `hangout.accept.theo.07` | Of course. It's a public landing. Technically. | NPC's accept line |
| `hangout.accept.theo.08` | A new chapter begins. Pull up a stair. | NPC's accept line |
| `hangout.decline.mara.01` | Not now, Jules. Counter's calling. | Polite decline (never a penalty) |
| `hangout.decline.mara.02` | Can't. Rush. Ask me at lunch. | Polite decline (never a penalty) |
| `hangout.decline.mara.03` | I'm on shift. Come back at noon. | Polite decline (never a penalty) |
| `hangout.decline.mara.04` | Hephaestus needs me. Ask again later. | Polite decline (never a penalty) |
| `hangout.decline.mara.05` | I'd love to. I can't. Tomorrow? | Polite decline (never a penalty) |
| `hangout.decline.mara.06` | Not today. The line is long. | Polite decline (never a penalty) |
| `hangout.decline.mara.07` | I'm busy. You can watch, though. | Polite decline (never a penalty) |
| `hangout.decline.mara.08` | Ask Rafa. He's got nothing to do. | Polite decline (never a penalty) |
| `hangout.decline.mara.09` | Raincheck. I owe you a seat. | Polite decline (never a penalty) |
| `hangout.decline.mara.10` | Ten minutes. Get a coffee. Then ask. | Polite decline (never a penalty) |
| `hangout.decline.theo.01` | I'm composing. The landing demands silence. ...Just kidding. I'm eating. | Polite decline (never a penalty) |
| `hangout.decline.theo.02` | The council is in recess. | Polite decline (never a penalty) |
| `hangout.decline.theo.03` | I'd say yes, but a pigeon has the seat. | Polite decline (never a penalty) |
| `hangout.decline.theo.04` | Not tonight, friend. A man must nap. | Polite decline (never a penalty) |
| `hangout.decline.theo.05` | A rain check, my liege. I'm in the middle of a chapter. | Polite decline (never a penalty) |
| `hangout.decline.theo.06` | Come back at nine. The soda's still cold. | Polite decline (never a penalty) |
| `hangout.decline.theo.07` | I'm sorry. A prior engagement with a sandwich. | Polite decline (never a penalty) |
| `hangout.decline.theo.08` | Tomorrow. I promise. The couch is patient. | Polite decline (never a penalty) |
| `hangout.jules_declines.01` | Rain check. I have a thing. | Polite decline (never a penalty) |
| `hangout.jules_declines.02` | Maybe later. I'm on a mission. | Polite decline (never a penalty) |
| `hangout.jules_declines.03` | Not now. But thanks. | Polite decline (never a penalty) |
| `hangout.jules_declines.04` | I'd love to, but I have a bus. | Polite decline (never a penalty) |
| `hangout.jules_declines.05` | Tomorrow? I'll bring snacks. | Polite decline (never a penalty) |
| `hangout.jules_declines.06` | Next time. I promise. | Polite decline (never a penalty) |
| `hangout.jules_declines.07` | I'd say yes, but my to-do list is screaming. | Polite decline (never a penalty) |
| `hangout.jules_declines.08` | Save my seat. | Polite decline (never a penalty) |
| `hangout.idle.cafe_table.01` | MARA: "The sandwich shop on Fifth is doing a 'deconstructed sandwich.' It's bread. And a pile." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.02` | MARA: "If you ever hear Hephaestus sigh, he's tired. Don't take it personally." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.03` | MARA: "Rafa's got a new crossword. It's 'gods of the sea.' He's stuck on 'Poseidon,' which is odd." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.04` | MARA: "I once served a customer who ordered 'a coffee, but make it sad.' I gave him decaf." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.05` | MARA: "Benji said 'thank you' to the napkin dispenser yesterday. It's going well." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.06` | MARA: "I know a guy who knows a guy who has a Wi-Fi password. We don't talk about it." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.07` | MARA: "There's a pigeon that's been here since August. We call him 'Dean.'" | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.08` | MARA: "Do you ever notice how all the cafes have a plant that's *almost* dead? Ours is Linda. Linda is thriving." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.09` | MARA [A]: "The trick to lunch is eating slow and talking faster." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.10` | MARA [B]: *(chewing)* "...It's good to sit down." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.11` | MARA: "The Oracle Muffin said 'rain' today. It rained. The Oracle's batting five hundred." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.cafe_table.12` | MARA: "I once sold a whole tray of cookies to a guy who said he 'wasn't hungry.'" | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.01` | THEO\*: "The landing has three rules: rinse your can, mind the third step, and never name the pigeon." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.02` | MARA: "The pigeon's name is Percival." / THEO\*: "We *do not name the pigeon.*" | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.03` | THEO\*: "Fun fact: the stairs have twenty-two steps. I counted twice. Once in a poem." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.04` | MARA: "That poem was twenty-three lines long. I counted." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.05` | THEO\*: "This couch has a spring with ambitions. Left cushion. Do not trust it." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.06` | MARA: "He says that about all the springs." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.07` | THEO\*: "That's Dryer Four. It eats quarters and spits out sorrow." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.08` | THEO\*: "A historian once sat on this couch and said, 'This is uncomfortable.' That's why I like him." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.09` | MARA: "The streetlight outside just flickered. It does that when somebody's thinking." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.10` | THEO\*: "Or when the bulb is dying. Both are valid." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.11` | MARA: "You know, nobody's ever lost an argument on this landing." / THEO\*: "Because nobody's ever *won* one." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.landing.12` | THEO\*: "Quiet's nice sometimes." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.01` | MARA: "Every night, same loop. I could do it blindfolded." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.02` | MARA: *(watching the window, as the bus passes Union Steps)* "That's the new clinic. They keep the lights on all night. Gus says the old one moved up here." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.03` | MARA: "The seat by the door is cold. Don't sit there." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.04` | MARA: "Gus hums when he's happy. He's humming today." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.05` | MARA: "Old video store. People still get off there by habit." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.06` | MARA: "The sixth stop's got a tree that blooms purple in March. You'll see." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.07` | MARA: "If you see a raven, that's good luck." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.08` | MARA: "This is the only time all day I'm not on." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.09` | MARA: *(a long quiet, then)* "...Thanks for riding." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.10` | MARA [A]: "You get more done on a bus than at a desk. Don't tell my boss." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.idle.last_bus.11` | MARA [B]: *(says nothing; eventually points at a lit window)* "...Somebody's baking." | Idle chatter while seated at a hangout spot (one per 30-60 s) |
| `hangout.ambient.pair.01` | THEO\* / MARA: "Do you ever think the couch is alive?" / "The couch has a spring. That's not alive. That's a hazard." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.02` | RAFA\* / MARA: "Five across: 'To linger in the afterglow.'" / "Rafa. It's 'bask.'" / "That's... four letters." / "You count." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.03` | BENJI\* / RAFA\*: "I made a spreadsheet of the drinks." / "That's the most Benji sentence I've ever heard." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.04` | DOT\* / THEO\*: "Dryer Four ate my last quarter." / "Dryer Four takes tribute." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.05` | GUS\* / MARA: "Last bus tonight?" / "Always." / "Good. I like a full bus." / "It's three people and a bag." / "That's full." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.06` | PIP\* / BENJI\*: "Do you get nervous too?" / "Constantly. It's a feature." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.07` | THEO\* / DOT\*: "I wrote you a ballad about the lint trap." / "I don't want it." / "You'll want it." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.08` | RAFA\* / BENJI\*: "What's a seven-letter word for 'almost done'?" / "...Never?" / "That's *five*." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.09` | MARA / DOT\*: "How's the machine?" / "Fine." / "Fine like... fine?" / "Fine like 'don't look at it.'" | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.10` | GUS\* / THEO\*: "You're on the landing again." / "I'm always on the landing." / "That's what I like about you." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.11` | DOT\* / BENJI\*: "You new here?" / "Three weeks." / "Good. Stay." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.ambient.pair.12` | RAFA\* / GUS\*: "Do buses have feelings?" / "Mine does." / "What does she feel?" / "Tired. Mostly tired." | Overheard NPC-to-NPC exchange when Jules is nearby |
| `hangout.stories.mara.01` | Last winter, a man ordered a latte, sat down, and *cried* quietly for twenty minutes. I brought him a muffin. He left a twenty. Never saw him again. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.02` | My cousin once got stuck in a revolving door for an hour. He said it was the most relaxing hour of his week. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.03` | I used to work at a bowling alley. The shoes were the most honest part of the building. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.04` | There was a guy who played the same song on the jukebox every night for a year. One day he stopped. We all noticed. Nobody said anything. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.05` | My first day here, I dropped a whole tray. The dean was watching. He said 'Brava.' | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.06` | I once saw a pigeon steal a croissant from a tourist, walk it to the other end of the plaza, and *share* it with another pigeon. That's the only romance I believe in. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.07` | Rafa proposed to his crossword once. It said no. Politely. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.08` | A kid came in last year and asked if we had 'a quiet table for a first date.' We did. It was a table by the dumpster. He said it was perfect. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.09` | The Oracle Muffin was an accident. I mislabeled a tray. It became a tradition. | Hangout activity: a story (one per visit) |
| `hangout.stories.mara.10` | Gus once drove the last bus with a goose in the front seat. Nobody said a word. The goose paid. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.01` | Nineteen years ago, I won an argument with a landlord about a doorknob. It's still my proudest day. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.02` | I once DM'd a game for four hours with no players. I narrated the whole thing to a lamp. The lamp survived. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.03` | The landing used to have a ghost. Then I moved in and he left. Rent increase. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.04` | I proposed to a vending machine once. It gave me a snack and no answer. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.05` | When I was a kid, I thought 'villain' and 'villager' were the same word. It explained a lot. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.06` | I once hosted a feast in this stairwell. Eleven people. One folding table. Twelve plates. I still don't know who the twelfth was. | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.07` | This building has an elevator. It doesn't work. We call it 'The Philosopher.' | Hangout activity: a story (one per visit) |
| `hangout.stories.theo.08` | A dragon once perched on the roof. It was a kite. It was glorious. | Hangout activity: a story (one per visit) |
| `hangout.trivia.intro.01` | Okay. Myth round. Don't cheat. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.intro.02` | Trivia time. The gods are watching. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.intro.03` | Ready? Answer fast and with feeling. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.intro.04` | Question for the learned knight. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.intro.05` | Quiz. Winner gets the last half of the sandwich. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.intro.06` | This one's easy. Don't let it humble you. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.01` | That's three. You're dangerous. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.02` | Round over. The gods approve. Mostly. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.03` | Nice. Next time, I'll bring harder ones. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.04` | You're better at this than Rafa. Don't tell him. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.05` | Not bad, new kid. Not bad. | Hangout activity: myth trivia intro/outro |
| `hangout.trivia.outro.06` | I'd say you're hired. But you're not applying. | Hangout activity: myth trivia intro/outro |
| `hangout.gesture.host.01` | Round one. Show me your best. Don't overthink it. | Hangout activity: gesture host line |
| `hangout.gesture.host.02` | I'm judging. Take this seriously. | Hangout activity: gesture host line |
| `hangout.gesture.host.03` | You have six gestures. I have a stopwatch. | Hangout activity: gesture host line |
| `hangout.gesture.host.04` | I've seen better, but not today. | Hangout activity: gesture host line |
| `hangout.gesture.host.05` | The judges are ready. | Hangout activity: gesture host line |
| `hangout.gesture.host.06` | Pick one. I'll rate it. | Hangout activity: gesture host line |
| `hangout.tier_up.mara.01` | MARA: "You know, Jules... you're the only customer who asks how *my* day was." *(beat)* "...Thanks." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.tier_up.mara.02` | MARA: "That's three. I think we're friends. Don't make it weird." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.tier_up.mara.03` | MARA: "Okay. You're Familiar now. That means I know your coffee order *and* your tells." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.tier_up.mara.04` | *Toast:* "Mara is Familiar now. She knows your usual." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.tier_up.mara.05` | *Toast (Take B):* "Mara is Familiar now. She nods when you walk in." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.tier_up.mara.06` | MARA [B]: "...You're easy to make coffee for. That's rare." | Tier-up scene and toast (Familiar unlocked) |
| `hangout.trivia.t01.q` | Who stole fire from the gods? | Trivia card: the question |
| `hangout.trivia.t01.answer` | Prometheus | Trivia card: the correct choice |
| `hangout.trivia.t01.joke` | Gary from IT | Trivia card: the joke choice |
| `hangout.trivia.t01.right` | Correct. Zeus was *furious*. Also, he's still got the liver bill. | Result line when Jules picks the correct choice |
| `hangout.trivia.t01.joke_line` | Gary from IT stole *Wi-Fi\* from the gods. Close. | Result line when Jules picks the joke choice |
| `hangout.trivia.t02.q` | Who had to roll a boulder uphill forever? | Trivia card: the question |
| `hangout.trivia.t02.answer` | Sisyphus | Trivia card: the correct choice |
| `hangout.trivia.t02.joke` | The couch guy | Trivia card: the joke choice |
| `hangout.trivia.t02.right` | Sisyphus! Good. He'd have *loved* armrests. | Result line when Jules picks the correct choice |
| `hangout.trivia.t02.joke_line` | The couch guy has Mondays, but sure. | Result line when Jules picks the joke choice |
| `hangout.trivia.t03.q` | Which hero had twelve labors? | Trivia card: the question |
| `hangout.trivia.t03.answer` | Hercules | Trivia card: the correct choice |
| `hangout.trivia.t03.joke` | Dave from payroll | Trivia card: the joke choice |
| `hangout.trivia.t03.right` | Hercules! The twelfth labor was *the paperwork*. | Result line when Jules picks the correct choice |
| `hangout.trivia.t03.joke_line` | Dave's labors are 'Excel' and 'lunch.' | Result line when Jules picks the joke choice |
| `hangout.trivia.t04.q` | What's the name of the winged horse? | Trivia card: the question |
| `hangout.trivia.t04.answer` | Pegasus | Trivia card: the correct choice |
| `hangout.trivia.t04.joke` | Brenda | Trivia card: the joke choice |
| `hangout.trivia.t04.right` | Pegasus! Fly high, Brenda. | Result line when Jules picks the correct choice |
| `hangout.trivia.t04.joke_line` | Brenda's a horse. Pegasus doesn't confirm. | Result line when Jules picks the joke choice |
| `hangout.trivia.t05.q` | Who sailed home for ten years and met a one-eyed giant? | Trivia card: the question |
| `hangout.trivia.t05.answer` | Odysseus | Trivia card: the correct choice |
| `hangout.trivia.t05.joke` | Lenny the intern | Trivia card: the joke choice |
| `hangout.trivia.t05.right` | Odysseus! Ten years. Seven nights of rest. Zero of Wi-Fi. | Result line when Jules picks the correct choice |
| `hangout.trivia.t05.joke_line` | Lenny interned for ten years. Different epic. | Result line when Jules picks the joke choice |
| `hangout.trivia.t06.q` | Who's the Greek god of the sea? | Trivia card: the question |
| `hangout.trivia.t06.answer` | Poseidon | Trivia card: the correct choice |
| `hangout.trivia.t06.joke` | The guy at the pool | Trivia card: the joke choice |
| `hangout.trivia.t06.right` | Poseidon! Also earthquakes, which is a bonus feature. | Result line when Jules picks the correct choice |
| `hangout.trivia.t06.joke_line` | The guy at the pool is only lifeguard-level. | Result line when Jules picks the joke choice |
| `hangout.trivia.t07.q` | Who wore armor and lifted Excalibur? | Trivia card: the question |
| `hangout.trivia.t07.answer` | Arthur | Trivia card: the correct choice |
| `hangout.trivia.t07.joke` | Sir Brad | Trivia card: the joke choice |
| `hangout.trivia.t07.right` | Arthur! Excalibur: the first rule of sword club. | Result line when Jules picks the correct choice |
| `hangout.trivia.t07.joke_line` | Sir Brad is a knight of the Gym. Not canon. | Result line when Jules picks the joke choice |
| `hangout.trivia.t08.q` | Who was cursed to turn people to stone? | Trivia card: the question |
| `hangout.trivia.t08.answer` | Medusa | Trivia card: the correct choice |
| `hangout.trivia.t08.joke` | Your landlord | Trivia card: the joke choice |
| `hangout.trivia.t08.right` | Medusa! She was the original eye-contact skeptic. | Result line when Jules picks the correct choice |
| `hangout.trivia.t08.joke_line` | Your landlord's look is *similar*, but she's not a myth. | Result line when Jules picks the joke choice |
| `hangout.trivia.t09.q` | Which goddess was born from Zeus's head? | Trivia card: the question |
| `hangout.trivia.t09.answer` | Athena | Trivia card: the correct choice |
| `hangout.trivia.t09.joke` | A migraine | Trivia card: the joke choice |
| `hangout.trivia.t09.right` | Athena! Wisdom, strategy, and a very strong skull. | Result line when Jules picks the correct choice |
| `hangout.trivia.t09.joke_line` | A migraine is a *symptom*, Jules. | Result line when Jules picks the joke choice |
| `hangout.trivia.t10.q` | Which robot said 'I'm sorry, Dave'? | Trivia card: the question |
| `hangout.trivia.t10.answer` | HAL 9000 | Trivia card: the correct choice |
| `hangout.trivia.t10.joke` | The microwave | Trivia card: the joke choice |
| `hangout.trivia.t10.right` | HAL! Open the pod bay doors. | Result line when Jules picks the correct choice |
| `hangout.trivia.t10.joke_line` | The microwave says 'beep.' It's not as dramatic. | Result line when Jules picks the joke choice |
| `hangout.trivia.t11.q` | Who's the Greek god of thunder? | Trivia card: the question |
| `hangout.trivia.t11.answer` | Zeus | Trivia card: the correct choice |
| `hangout.trivia.t11.joke` | The upstairs neighbor | Trivia card: the joke choice |
| `hangout.trivia.t11.right` | Zeus! Mug of Thunder checks out. | Result line when Jules picks the correct choice |
| `hangout.trivia.t11.joke_line` | The upstairs neighbor is *also* thunder. Different type. | Result line when Jules picks the joke choice |
| `hangout.trivia.t12.q` | What is the name of the three-headed dog? | Trivia card: the question |
| `hangout.trivia.t12.answer` | Cerberus | Trivia card: the correct choice |
| `hangout.trivia.t12.joke` | A very good boy | Trivia card: the joke choice |
| `hangout.trivia.t12.right` | Cerberus! Three heads. Three times the belly rubs. | Result line when Jules picks the correct choice |
| `hangout.trivia.t12.joke_line` | *All* dogs are very good. Cerberus is just *extra* good. | Result line when Jules picks the joke choice |

## 4. The cafe-steps fight (taunts, Tanner\*, props, yield, Pip\*)

| key | text | where it shows up |
|---|---|---|
| `taunt.knight.01` | Unhand the satchel, foul knave! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.02` | Release the bag, thou rascal of the railing! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.03` | Hold, sir! The squire's satchel is under my protection! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.04` | By my honor, and my slightly damp sleeve, release it! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.05` | Stand and be reasoned with, villainous... person! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.06` | Lay down the satchel, or I shall be very mildly disappointed in you! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.07` | Hark! The knight of the Student Union demands justice! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.08` | Return the bag, sir, or I'll, I'll... say something stern! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.09` | I challenge thee, Lord of the Steps, to a duel of manners! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.10` | Out of respect for the bag, I ask you to step away. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.11` | A knight does not fight a man with a ponytail. ...A knight fights *whoever*. En garde! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.knight.12` | Back, scoundrel! This is a cafe, not a coliseum! ...Okay, maybe it's a coliseum. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.01` | You've angered Zeus, and also me. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.02` | Hades called. He says the line for you is short. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.03` | Prometheus would be ashamed. And *he* got his liver eaten. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.04` | You'll be remembered! In a footnote! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.05` | The Fates have a spot picked out for you. It's a bench. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.06` | By Athena's owl, put down the bag. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.07` | Behold: I bring *consequences*. Small ones. Medium-small. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.08` | You are a poor excuse for a Titan. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.09` | Even Sisyphus wouldn't carry this attitude uphill. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.10` | Odysseus took ten years to come home. You've been on the railing for ten minutes. Come *down*. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.11` | Medusa would've turned you to stone for that. I'm just going to *glare.* | Fight: Jules's TAUNT line, speech bubble |
| `taunt.greek.12` | Release the bag, or I summon the Furies. ...They're on call. Maybe. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.01` | This is a *hostage situation.* I've seen enough sci-fi to know how this goes. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.02` | Unhand the satchel, you rogue AI of the railing! | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.03` | Initiating bag-rescue protocol. Stand by. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.04` | Warning: you are in violation of the Galactic Snack Accords. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.05` | By the laws of the Federation, return the bag. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.06` | I'm going to politely end you. On the *Prime Directive.* | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.07` | I've got a laser sword and an extremely bad attitude. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.08` | The bag. The railing. You. We have a situation, Captain. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.09` | Your power level is... *underwhelming.* | Fight: Jules's TAUNT line, speech bubble |
| `taunt.scifi.10` | Release the satchel, or I reroute your hot water to the *moon*. | Fight: Jules's TAUNT line, speech bubble |
| `taunt.menu.01` | `Knight`: "Unhand the satchel, foul knave!" | Fight: TAUNT step 3-way menu |
| `taunt.menu.02` | `Greek`: "Hades called. He says the line for you is short." | Fight: TAUNT step 3-way menu |
| `taunt.menu.03` | `Sci-fi`: "Initiating bag-rescue protocol." | Fight: TAUNT step 3-way menu |
| `taunt.enemy.reply.01` | Did you just call me a KNAVE? | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.02` | A *knave*? I'm the Lord of the Steps! I have a sash! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.03` | Oh, you're a Knight of the Student Union? I'm the *Duke* of Here. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.04` | Hades called? Tell him I'm busy. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.05` | A hostage situation! Okay, that's mine. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.06` | You've got no authority here, you've got a *hoodie.* | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.07` | You dare? On *my* steps? | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.08` | Foolish mortal! The railing is *mine*! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.09` | That's the funniest thing anyone's said all week. And I've been here a *week*. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.reply.10` | I accept your challenge! Prepare to be... mildly inconvenienced! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.01` | Hear me, peasant: the steps are mine by *royal decree*. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.02` | A challenger! How *quaint*. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.03` | Fear not, fair squire, I shall bag thee a *new bag*! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.04` | My lord's honor is *at stake!* The honor of my steps. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.05` | Kneel, fool, and kiss the hem of my sash. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.06` | I've been training for this. In my mirror. For two minutes. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.07` | Behold, the Lord of the Steps, undefeated! ...Mostly. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.08` | Come, challenger! Meet your *doom!* ...A mild doom. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.09` | No one defies the railing and lives! ...Okay, *some* have. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.knight.10` | By my steaming latte, I shall prevail! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.01` | Behold, Zeus's *favorite*! | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.02` | I am the Lord of the Steps, Master of the Cafe, Slayer of Free Samples. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.03` | You'll take your hero's welcome and leave it on the sidewalk. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.04` | Even the Fates fear my wrath. And my coupon. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.05` | Hera herself would ask for my autograph. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.06` | Fall before me! Or sit. Sitting's fine, too. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.07` | The gods have blessed me with a *spare* sash. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.08` | I'll give you a head start. ...Not really. Run. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.09` | Prometheus stole fire. I stole a *bag*. Same energy. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.greek.10` | You'll tell your grandkids about this. ...If they ask. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.01` | ...You look like you lift. Do you lift? | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.02` | Okay. Okay. Those are *real* shoulders. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.03` | I thought you were a *hoodie.* You're a *hero.* | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.04` | Whoa. Okay. I was kidding about the steps. They're a community resource. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.05` | Do... do you do CrossFit? Please say no. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.06` | I respect the sleeves. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.07` | Look, I'm not saying I'm scared. I'm saying I'm *strategic.* | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.flinch_athletic.08` | Okay. Nobody gets hurt. We just... *talk.* | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.01` | Are you going to say something? I've got a sash to wear. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.02` | The tension! Is it still tense? | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.03` | I'm waiting. Dramatically. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.04` | Take your time. I've got *all day.* No I don't. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.05` | You can't leave me in suspense. I have a flair for it. | Fight: Tanner\*'s speech bubble |
| `taunt.enemy.idle_windup.06` | I'm hearing nothing. The silence is *deafening.* | Fight: Tanner\*'s speech bubble |
| `fight.crowd.01` | Ooooh. | Fight: toast or speech bubble |
| `fight.crowd.02` | He called him a *knave*! | Fight: toast or speech bubble |
| `fight.crowd.03` | Somebody get a *popcorn*. | Fight: toast or speech bubble |
| `fight.crowd.04` | Fifty bucks on the new kid. | Fight: toast or speech bubble |
| `fight.crowd.05` | I've got a hundred on the sash. | Fight: toast or speech bubble |
| `fight.crowd.06` | This is the best Tuesday ever. | Fight: toast or speech bubble |
| `fight.crowd.07` | Do it, do it, do it! | Fight: toast or speech bubble |
| `fight.crowd.08` | Whoa, did you see that? | Fight: toast or speech bubble |
| `fight.crowd.09` | This is better than the dining hall. | Fight: toast or speech bubble |
| `fight.crowd.10` | Please let Pip get his bag back. | Fight: toast or speech bubble |
| `fight.crowd.11` | Is this a duel? A *formal* duel? | Fight: toast or speech bubble |
| `fight.crowd.12` | Someone should be recording this. Not me, I'm eating. | Fight: toast or speech bubble |
| `fight.crowd.pip.01` | PIP\*: "Please be careful! That bag has my *lunch!*" | Fight: toast or speech bubble |
| `fight.crowd.pip.02` | PIP\*: "You don't have to do this! ...But thank you!" | Fight: toast or speech bubble |
| `fight.crowd.pip.03` | PIP\*: "I think the strap is holding! The strap is *strong!*" | Fight: toast or speech bubble |
| `fight.crowd.pip.04` | PIP\*: "Sir Jules! You're doing great!" | Fight: toast or speech bubble |
| `fight.crowd.pip.05` | PIP\*: "I believe in you! Also in the bag!" | Fight: toast or speech bubble |
| `fight.crowd.pip.06` | PIP\*: "Don't mind the muffins, they're fine!" | Fight: toast or speech bubble |
| `fight.prop.grab.01` | Jules grabs the cafe's A-frame sign. It reads 'TODAY'S SPECIAL: DRAMA.' | Fight: toast or speech bubble |
| `fight.prop.grab.02` | Jules lifts the sign. It's heavier than it looks. And has *wisdom.* | Fight: toast or speech bubble |
| `fight.prop.grab.03` | A chair! Jules wields it like a lute. | Fight: toast or speech bubble |
| `fight.prop.grab.04` | The sign: perfect for a shield. The chair: perfect for... sitting. | Fight: toast or speech bubble |
| `fight.prop.grab.05` | Jules picks up the sign. The sign has *opinions.* | Fight: toast or speech bubble |
| `fight.prop.grab.06` | A sandwich board enters the chat. | Fight: toast or speech bubble |
| `fight.prop.grab.07` | He grabs the menu sign. Fate takes notice. | Fight: toast or speech bubble |
| `fight.prop.grab.08` | A chair becomes a weapon. A *polite* weapon. | Fight: toast or speech bubble |
| `fight.prop.grab.09` | The chalkboard says 'ASK ABOUT THE OAT MILK.' Jules does. With his *fists.* | Fight: toast or speech bubble |
| `fight.prop.grab.10` | Jules wields a cafe chair. It's a *medieval* chair now. | Fight: toast or speech bubble |
| `fight.prop.hit.01` | BONK! The sign bounces. The sign is fine. | Fight: toast or speech bubble |
| `fight.prop.hit.02` | WHAM! A chair, *gently* lifted. | Fight: toast or speech bubble |
| `fight.prop.hit.03` | The sign goes *sproing*. | Fight: toast or speech bubble |
| `fight.prop.hit.04` | Tanner\* spins like a top, then recovers. | Fight: toast or speech bubble |
| `fight.prop.hit.05` | A *tasteful* bonk. | Fight: toast or speech bubble |
| `fight.prop.hit.06` | The chair says 'thud.' Tanner\* says 'oof.' | Fight: toast or speech bubble |
| `fight.prop.hit.07` | The cafe sign lives to bonk another day. | Fight: toast or speech bubble |
| `fight.prop.hit.08` | Tanner\* bounces off the A-frame like a cartoon. | Fight: toast or speech bubble |
| `fight.prop.shield.01` | The sign blocks it! 'TODAY'S SPECIAL: DENIED.' | Fight: toast or speech bubble |
| `fight.prop.shield.02` | SHIELD! The A-frame holds. | Fight: toast or speech bubble |
| `fight.prop.shield.03` | Tanner\* punches a sandwich board. The sandwich board wins. | Fight: toast or speech bubble |
| `fight.prop.shield.04` | The sign absorbs it. The sign has *tenure.* | Fight: toast or speech bubble |
| `fight.prop.shield.05` | Tanner\* hits the sign. The sign says 'OAT MILK: ASK US.' | Fight: toast or speech bubble |
| `fight.prop.shield.06` | *Clang!* The menu is mightier than the sword. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.01` | Jules looks at Pip\*, then the sign. He puts the sign down. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.02` | No. Not Pip\*. That's not that kind of knight. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.03` | The sign wants to be used on the *villain.* Not the snack kid. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.04` | Jules stops. Nobody punches the snack kid. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.05` | A good knight picks his targets. This isn't one. | Fight: toast or speech bubble |
| `fight.prop.pip_refuse.06` | He lowers the chair. Pip\* hands him a muffin. *(The muffin is a gift. Not a weapon.)* | Fight: toast or speech bubble |
| `fight.yield.offer.01` | Let him yield. | Fight: toast or speech bubble |
| `fight.yield.offer.02` | Offer a truce. | Fight: toast or speech bubble |
| `fight.yield.offer.03` | Accept his surrender. | Fight: toast or speech bubble |
| `fight.yield.offer.04` | Show mercy. Dramatically. | Fight: toast or speech bubble |
| `fight.yield.offer.05` | Lower the sign. Raise the stakes. ...Raise the *mood*. | Fight: toast or speech bubble |
| `fight.yield.tanner.01` | I yield! The Lord of the Steps *abdicates!* | Fight: toast or speech bubble |
| `fight.yield.tanner.02` | Okay! OKAY! It's just a bag! | Fight: toast or speech bubble |
| `fight.yield.tanner.03` | You win! I surrender! Please don't tell the other seniors! | Fight: toast or speech bubble |
| `fight.yield.tanner.04` | I bow before your... *hoodie.* | Fight: toast or speech bubble |
| `fight.yield.tanner.05` | The steps are yours. I'll take the *side* steps. | Fight: toast or speech bubble |
| `fight.yield.tanner.06` | Mercy! My sash! Spare my *sash!* | Fight: toast or speech bubble |
| `fight.yield.tanner.07` | Sir Jules! You're a *worthy foe.* | Fight: toast or speech bubble |
| `fight.yield.tanner.08` | I... may have been a bit much. ...Just a bit. | Fight: toast or speech bubble |
| `fight.yield.tanner.09` | I'm done. I'm *so* done. Where's my ride? | Fight: toast or speech bubble |
| `fight.yield.tanner.10` | Fine. You win. Don't make it weird. | Fight: toast or speech bubble |
| `fight.pip.knighting.01` | PIP\*: *(taps Jules on each shoulder with a baguette)* "I dub thee... *Sir Jules the Kind.*" | Fight: toast or speech bubble |
| `fight.pip.knighting.02` | PIP\*: "Arise, Sir Jules! Of the cafe steps!" | Fight: toast or speech bubble |
| `fight.pip.knighting.03` | PIP\*: "By the power of this baguette, I knight thee." | Fight: toast or speech bubble |
| `fight.pip.knighting.04` | PIP\*: "You're the bravest guy I've ever met. I've met, like, six guys." | Fight: toast or speech bubble |
| `fight.pip.knighting.05` | PIP\*: "Sir Jules, Defender of Bags!" | Fight: toast or speech bubble |
| `fight.pip.knighting.06` | PIP\*: "I'd give you a sword, but I only have bread." | Fight: toast or speech bubble |
| `fight.pip.knighting.07` | PIP\*: "Please accept this baguette as a token of my gratitude." | Fight: toast or speech bubble |
| `fight.pip.knighting.08` | PIP\*: "*Arise,* Sir Jules! ...Sorry, I got excited." | Fight: toast or speech bubble |
| `fight.win.jules.01` | Order is restored. The bag is safe. The cafe may resume its latte. | Fight: toast or speech bubble |
| `fight.win.jules.02` | That was a *very* mild adventure. | Fight: toast or speech bubble |
| `fight.win.jules.03` | The Lord of the Steps is now the Lord of the *Side* Steps. | Fight: toast or speech bubble |
| `fight.win.jules.04` | I'd like a medal. Or a sandwich. | Fight: toast or speech bubble |
| `fight.win.jules.05` | Another day, another railing. | Fight: toast or speech bubble |
| `fight.win.jules.06` | Somebody tell the bards. | Fight: toast or speech bubble |
| `fight.win.jules.07` | I'll be at the cafe if you need me. | Fight: toast or speech bubble |
| `fight.win.jules.08` | Victory. Briefly. Then lunch. | Fight: toast or speech bubble |
| `fight.win.jules.09` | That's what happens when you mess with a knight with a hoodie. | Fight: toast or speech bubble |
| `fight.win.jules.10` | "Pip, how do you feel?" / PIP\*: "*Great!* My lunch is alive!" | Fight: toast or speech bubble |
| `fight.win.toast.01` | The bag is free. The railing sighs in relief. | Fight: toast or speech bubble |
| `fight.win.toast.02` | Pigeons scatter in a cartoon burst. The day is saved. | Fight: toast or speech bubble |
| `fight.win.toast.03` | A great deed, a small snack. | Fight: toast or speech bubble |
| `fight.win.toast.04` | Justice was served. With foam. | Fight: toast or speech bubble |
| `fight.win.toast.05` | Order has returned to the cafe steps. Mostly. | Fight: toast or speech bubble |
| `fight.win.toast.06` | You dethroned the Lord of the Steps. First-years +1 · Seniors −1. | Fight: toast or speech bubble |
| `fight.pigeons.01` | A cartoon burst of pigeons. Cinematic. | Fight: toast or speech bubble |
| `fight.pigeons.02` | The pigeons erupt like confetti. | Fight: toast or speech bubble |
| `fight.pigeons.03` | All the pigeons left. They're going to tell everybody. | Fight: toast or speech bubble |
| `fight.pigeons.04` | *Fwoom!* Pigeons. | Fight: toast or speech bubble |
| `fight.pigeons.05` | A dozen pigeons take flight. A thirteenth stays and watches. | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.01` | TANNER\*: *(red-faced)* "Stop pointing! It's *rude!*" | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.02` | TANNER\*: "I'm not red! It's the lighting!" | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.03` | TANNER\*: "...Is it that funny? Okay. It's a little funny." | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.04` | TANNER\*: "Please stop. My sash is *damp.*" | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.05` | TANNER\*: "I *said* I yielded. You're being *tacky!*" | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.06` | TANNER\*: "Okay, laugh. See if I care. *(I care.)*" | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.07` | TANNER\*: "That finger is the most powerful weapon in the cafe." | Fight: toast or speech bubble |
| `fight.point_laugh.tanner.08` | TANNER\*: "Please stop. I'm going to cry. In a manly way." | Fight: toast or speech bubble |
| `fight.lose.jules.01` | I'm fine. I'm resting. Strategically. | Fight: toast or speech bubble |
| `fight.lose.jules.02` | The sky is very blue. I should look at it more. | Fight: toast or speech bubble |
| `fight.lose.jules.03` | I'd like to lodge a complaint with the railing. | Fight: toast or speech bubble |
| `fight.lose.jules.04` | That was a *tactical* nap. | Fight: toast or speech bubble |
| `fight.lose.jules.05` | I'm not down. I'm *reflecting.* | Fight: toast or speech bubble |
| `fight.lose.jules.06` | Ow. ...Worth it? ...Maybe. | Fight: toast or speech bubble |
| `fight.lose.jules.07` | The ground is a lot closer than I remember. | Fight: toast or speech bubble |
| `fight.lose.jules.08` | Tell my mother I fell with *honor*. And with my sandwich. | Fight: toast or speech bubble |
| `fight.lose.jules.09` | I'll get him next time. Or the time after that. | Fight: toast or speech bubble |
| `fight.lose.jules.10` | Good news: I'm not dead. Bad news: I'm *sore.* | Fight: toast or speech bubble |
| `fight.lose.tanner.01` | Behold! The Lord of the Steps *prevails!* | Fight: toast or speech bubble |
| `fight.lose.tanner.02` | You were a worthy foe. Not *that* worthy. | Fight: toast or speech bubble |
| `fight.lose.tanner.03` | Don't let this get you down. ...Pun intended. | Fight: toast or speech bubble |
| `fight.lose.tanner.04` | I'm going to tell everyone about this. They won't believe me. | Fight: toast or speech bubble |
| `fight.lose.tanner.05` | Let this be a lesson: never mess with a man in a sash. | Fight: toast or speech bubble |
| `fight.lose.tanner.06` | I'd help you up, but I have *poise* to maintain. | Fight: toast or speech bubble |
| `fight.lose.tanner.07` | Okay, fine. I'll help. But I'm doing it *dramatically.* | Fight: toast or speech bubble |
| `fight.lose.tanner.08` | Don't tell my mom I did that. She thinks I'm a *barista.* | Fight: toast or speech bubble |
| `fight.lose.crowd.01` | Awww. | Fight: toast or speech bubble |
| `fight.lose.crowd.02` | That's gonna leave a mark. A small one. | Fight: toast or speech bubble |
| `fight.lose.crowd.03` | We saw nothing. | Fight: toast or speech bubble |
| `fight.lose.crowd.04` | Rematch! Rematch! | Fight: toast or speech bubble |
| `fight.lose.crowd.05` | Someone get him a muffin. | Fight: toast or speech bubble |
| `fight.lose.crowd.06` | That was *brave.* Stupid. But brave. | Fight: toast or speech bubble |
| `fight.lose.pip.01` | PIP\*: "Are you okay?! I'll get you a muffin!" | Fight: toast or speech bubble |
| `fight.lose.pip.02` | PIP\*: "You were *so* close! The bag's fine! The bag's *fine!*" | Fight: toast or speech bubble |
| `fight.lose.pip.03` | PIP\*: "I'm going to fix this. I have a *plan.* It's a bad plan." | Fight: toast or speech bubble |
| `fight.lose.pip.04` | PIP\*: "Please don't be sad. I'm *proud* of you." | Fight: toast or speech bubble |
| `fight.timeout.01` | A bell rings somewhere. The fight is over. Nobody knows who rang it. | Fight: toast or speech bubble |
| `fight.timeout.02` | Both fighters look at the clock. A nice moment of mutual exhaustion. | Fight: toast or speech bubble |
| `fight.timeout.03` | The sun sets. The railing is still there. | Fight: toast or speech bubble |
| `fight.timeout.04` | A truce, by exhaustion. | Fight: toast or speech bubble |
| `fight.timeout.05` | A very slow wind blows. The fight is done. | Fight: toast or speech bubble |
| `fight.timeout.06` | A pigeon lands between them. The fight ends out of respect. | Fight: toast or speech bubble |
| `fight.walk_away.jules.01` | I have a bus to catch. A metaphorical bus. | Fight: toast or speech bubble |
| `fight.walk_away.jules.02` | I'd love to stay, but I'm needed *elsewhere.* | Fight: toast or speech bubble |
| `fight.walk_away.jules.03` | Some battles aren't worth the dry cleaning. | Fight: toast or speech bubble |
| `fight.walk_away.jules.04` | Not today, destiny. ...Not today, *Tanner.* | Fight: toast or speech bubble |
| `fight.walk_away.jules.05` | I'm going to go. Quickly. Casually. With purpose. | Fight: toast or speech bubble |
| `fight.walk_away.jules.06` | There's a time to fight and a time to be in a different place. | Fight: toast or speech bubble |
| `fight.walk_away.jules.07` | I have an essay. It's a great excuse. | Fight: toast or speech bubble |
| `fight.walk_away.jules.08` | Look, I'm just passing through. | Fight: toast or speech bubble |
| `fight.walk_away.jules.09` | Tell Pip I'm sorry. I'll make it up to him. | Fight: toast or speech bubble |
| `fight.walk_away.jules.10` | Fighting's overrated. Latte's not. | Fight: toast or speech bubble |
| `fight.walk_away.tanner.01` | Smart man! Knows a lord when he sees one! | Fight: toast or speech bubble |
| `fight.walk_away.tanner.02` | He runs! The Lord of the Steps *prevails!* | Fight: toast or speech bubble |
| `fight.walk_away.tanner.03` | Don't forget to tip your lord on the way out. | Fight: toast or speech bubble |
| `fight.walk_away.tanner.04` | A fine retreat. Well executed. | Fight: toast or speech bubble |
| `fight.walk_away.tanner.05` | You're a coward. ...A *wise* one. | Fight: toast or speech bubble |
| `fight.walk_away.tanner.06` | Run, little squire! Run! | Fight: toast or speech bubble |
| `fight.walk_away.tanner.07` | That's right! Back to your little *lectures!* | Fight: toast or speech bubble |
| `fight.walk_away.tanner.08` | Come back when you've leveled up! | Fight: toast or speech bubble |
| `fight.walk_away.crowd.01` | Boo. | Fight: toast or speech bubble |
| `fight.walk_away.crowd.02` | Awwww. | Fight: toast or speech bubble |
| `fight.walk_away.crowd.03` | He's leaving?! | Fight: toast or speech bubble |
| `fight.walk_away.crowd.04` | Aw, come on. | Fight: toast or speech bubble |
| `fight.walk_away.crowd.05` | That's okay. We understand. | Fight: toast or speech bubble |
| `fight.walk_away.crowd.06` | Honestly, same. | Fight: toast or speech bubble |
| `fight.beg_off.01` | Truce! I call a truce! I have a snack! | Fight: toast or speech bubble |
| `fight.beg_off.02` | Time out! Time out! This sign is heavy! | Fight: toast or speech bubble |
| `fight.beg_off.03` | I yield. I yield to the sign. | Fight: toast or speech bubble |
| `fight.beg_off.04` | Okay. I'm out. You win. I'll... go get a muffin. | Fight: toast or speech bubble |
| `fight.beg_off.05` | Gentlemen, can we *talk*? | Fight: toast or speech bubble |
| `fight.beg_off.06` | Hold, hold. My honor is intact, my sleeves are not. | Fight: toast or speech bubble |
| `fight.beg_off.07` | I surrender. To the *railing.* | Fight: toast or speech bubble |
| `fight.beg_off.08` | This was fun. Never again. | Fight: toast or speech bubble |
| `fight.after.firstyears.01` | That's the guy! The one who saved Pip's bag! | Fight: toast or speech bubble |
| `fight.after.firstyears.02` | Sir Jules! Sir Jules! | Fight: toast or speech bubble |
| `fight.after.firstyears.03` | He's the one who got Tanner\* to *yield.* | Fight: toast or speech bubble |
| `fight.after.firstyears.04` | I heard he did a *backflip.* ...I'm not sure that's true. | Fight: toast or speech bubble |
| `fight.after.firstyears.05` | He's, like, a legend. | Fight: toast or speech bubble |
| `fight.after.seniors.01` | Watch it, railing guy. | Fight: toast or speech bubble |
| `fight.after.seniors.02` | Don't mess with Tanner\*'s sash. | Fight: toast or speech bubble |
| `fight.after.seniors.03` | Tanner says he *let* you win. | Fight: toast or speech bubble |
| `fight.after.seniors.04` | Nice work. Don't tell him I said that. | Fight: toast or speech bubble |
| `fight.after.seniors.05` | That was... *acceptable.* | Fight: toast or speech bubble |

## 5. Moving day

| key | text | where it shows up |
|---|---|---|
| `move.hero_toast.01` | HERCULES' 13th LABOR: THE COUCH. | Moving day: toast |
| `move.hero_toast.02` | ODYSSEY, BOOK ONE: THE COUCH AND THE STAIRS. | Moving day: toast |
| `move.hero_toast.03` | THE COUCH AWAITS. LET THE CHOIR SING. | Moving day: toast |
| `move.hero_toast.04` | SISYPHUS HAD A ROCK. YOU HAVE ARMRESTS. | Moving day: toast |
| `move.hero_toast.05` | QUEST ACCEPTED: GET THE COUCH UPSTAIRS. | Moving day: toast |
| `move.hero_toast.06` | THE LEGEND OF THE LANDING (PART 1 OF 1). | Moving day: toast |
| `move.hero_toast.07` | LEVEL 1 BOSS: A COUCH. | Moving day: toast |
| `move.hero_toast.08` | WARNING: LANDING CONTAINS COUCH. AND THEO. | Moving day: toast |
| `move.slot_wrong.01` | That doesn't go there. The room has opinions. | Moving day: toast |
| `move.slot_wrong.02` | Nope. The slot says no. | Moving day: toast |
| `move.slot_wrong.03` | The desk would like a different item. The desk has standards. | Moving day: toast |
| `move.slot_wrong.04` | Try the other glowing spot. | Moving day: toast |
| `move.slot_wrong.05` | Not here. It's not in the prophecy. | Moving day: toast |
| `move.slot_wrong.06` | That's a bed thing. Not a desk thing. | Moving day: toast |
| `move.slot_wrong.07` | Close. The room is being picky. | Moving day: toast |
| `move.slot_wrong.08` | The slot is shy. Try another. | Moving day: toast |
| `move.all_placed.01` | Moved in. The walls have started to learn your name. | Moving day: toast |
| `move.all_placed.02` | Home, technically. A little more, with a rug. | Moving day: toast |
| `move.all_placed.03` | Done. The room is yours. The room has accepted you. | Moving day: toast |
| `move.all_placed.04` | Everything's where it belongs. Even the duck. | Moving day: toast |
| `move.all_placed.05` | One apartment, populated. | Moving day: toast |
| `move.box_open.01` | `desk_box`: "The desk box. Smells like pencil shavings and secrets." | Moving day: toast |
| `move.box_open.02` | `bed_box`: "The bed box. Sixty percent blanket, forty percent regret." | Moving day: toast |
| `move.box_open.03` | `fun_box`: "The fun box. It rattles like it knows something." | Moving day: toast |
| `move.box_open.04` | `any`: "Another box. Your life, in cardboard sections." | Moving day: toast |
| `move.box_open.05` | `any`: "Opening it feels like a small ceremony." | Moving day: toast |
| `move.helmet_wear.01` | You are now a knight. It's cardboard. It counts. | Moving day: toast |
| `move.helmet_wear.02` | The helmet fits. The helmet has always fit. | Moving day: toast |
| `move.helmet_wear.03` | A knight, a laundry bag, and a dream. | Moving day: toast |
| `move.helmet_wear.04` | You can't see out of the left eye hole. That's part of the charm. | Moving day: toast |
| `move.helmet_wear.05` | Sir Jules of the Third Floor. | Moving day: toast |
| `move.helmet_wear.06` | A fine helm. Dubious armor. Strong vibes. | Moving day: toast |

## 6. Python lab: hints, fail, pass, errors, unlock

| key | text | where it shows up |
|---|---|---|
| `lab.last_bus.hints.01` | The Pythia says: keep only the `LAST` route rows. | Python lab terminal output |
| `lab.last_bus.hints.02` | Athena says: the numbers are text. Turn them into ints. | Python lab terminal output |
| `lab.last_bus.hints.03` | Hermes says: a broken sensor writes zero. That's not 'nobody rode.' It's 'nobody counted.' | Python lab terminal output |
| `lab.last_bus.hints.04` | Athena says: `manual_count` is the driver's tally. Use it when the sensor failed. | Python lab terminal output |
| `lab.last_bus.hints.05` | The Pythia asks: how do you average per stop? Totals, counts, divide at the end. | Python lab terminal output |
| `lab.last_bus.hints.06` | Hermes says: pick the stop with the highest *corrected* average. | Python lab terminal output |
| `lab.last_bus.hints.07` | Athena says: return a dict with exactly four keys. Round to 2 places. | Python lab terminal output |
| `lab.last_bus.hints.08` | Hephaestus grunts: run it on three rows first. Then run it on all of them. | Python lab terminal output |
| `lab.cassandra.01` | Cassandra warns: 'You forgot the broken sensor.' (Nobody ever listens to Cassandra.) | Python lab terminal output |
| `lab.cassandra.02` | Cassandra warns: 'Your average includes the daytime bus.' (It's fine. I'm sure it's fine.) | Python lab terminal output |
| `lab.cassandra.03` | Cassandra warns: 'That's text, not a number.' (She said it twice. It didn't help.) | Python lab terminal output |
| `lab.cassandra.04` | Cassandra warns: 'You've counted the zeros as riders.' (A tragic and foreseeable error.) | Python lab terminal output |
| `lab.cassandra.05` | Cassandra warns: 'The busiest stop is not that one.' (She's *always* right.) | Python lab terminal output |
| `lab.cassandra.06` | Cassandra warns: 'That dictionary has no divisions yet.' (She tried.) | Python lab terminal output |
| `lab.cassandra.07` | Cassandra warns: 'You forgot to round.' (Nobody ever forgets *rounding* and lives.) | Python lab terminal output |
| `lab.cassandra.08` | Cassandra warns: 'The manual count is blank on some rows.' (Don't convert a blank. She tried.) | Python lab terminal output |
| `lab.cassandra.09` | Cassandra warns: 'Your function returns nothing.' (Silence is a bad return value.) | Python lab terminal output |
| `lab.cassandra.10` | Cassandra warns: 'You're averaging the average.' (A prophecy of woe.) | Python lab terminal output |
| `lab.fail.01` | Not yet. The Oracle sighs, but kindly. | Python lab terminal output |
| `lab.fail.02` | Not quite. The gods are patient. Mostly. | Python lab terminal output |
| `lab.fail.03` | Close, but the bus keeps going. | Python lab terminal output |
| `lab.fail.04` | The tests say no. The tests have been wrong before. They aren't now. | Python lab terminal output |
| `lab.fail.05` | Your function has been judged. It was found *interesting.* | Python lab terminal output |
| `lab.fail.06` | An earnest attempt. The grader remains unmoved. | Python lab terminal output |
| `lab.fail.07` | That's a start. The finish line is a little further. | Python lab terminal output |
| `lab.fail.08` | The grader has notes. | Python lab terminal output |
| `lab.fail.09` | Somewhere, a bus driver shakes his head. Gently. | Python lab terminal output |
| `lab.fail.10` | Nothing is broken that can't be fixed. | Python lab terminal output |
| `lab.fail.11` | The suite is red. Red is a *learning color.* | Python lab terminal output |
| `lab.fail.12` | Even Hermes took a wrong turn once. | Python lab terminal output |
| `lab.pass.01` | Suite green. The Oracle is pleased. (It doesn't get out much.) | Python lab terminal output |
| `lab.pass.02` | The grader nods. A small, grudging nod. | Python lab terminal output |
| `lab.pass.03` | You did it. The bus is no longer empty on paper. | Python lab terminal output |
| `lab.pass.04` | Hermes smiles. It's rare. | Python lab terminal output |
| `lab.pass.05` | Athena approves. She's making notes in a tiny book. | Python lab terminal output |
| `lab.pass.06` | The ledger is balanced. The ledger is *thrilled.* | Python lab terminal output |
| `lab.pass.07` | Your function is correct. Your function is also elegant. That's two for one. | Python lab terminal output |
| `lab.pass.08` | Green across the board. Somewhere, a statistician cheers quietly. | Python lab terminal output |
| `lab.pass.09` | The Oracle has seen your work. It says: 'Huh. Okay.' | Python lab terminal output |
| `lab.pass.10` | A passing grade, a good deed, and a solid *Tuesday.* | Python lab terminal output |
| `lab.pass.11` | The clipboard has been vindicated. | Python lab terminal output |
| `lab.pass.12` | That's a pass. The dean won't like it. We do. | Python lab terminal output |
| `lab.pass.perfect.01` | Perfect score. Somewhere, a statistics professor felt a warm breeze and didn't know why. | Python lab terminal output |
| `lab.pass.perfect.02` | A flawless run. The Oracle has no notes. This has never happened. | Python lab terminal output |
| `lab.pass.perfect.03` | 100%. The gods have run out of adjectives. | Python lab terminal output |
| `lab.pass.perfect.04` | Perfect. Please don't let it go to your head. It's a small head. | Python lab terminal output |
| `lab.pass.perfect.05` | Hermes just did a cartwheel. Ignore it. | Python lab terminal output |
| `lab.pass.perfect.06` | All checks green. Hephaestus is polishing a trophy. | Python lab terminal output |
| `lab.pass.partial.01` | Almost! Two checks passed. The others are just shy. | Python lab terminal output |
| `lab.pass.partial.02` | Strong effort. The Oracle sees a pass on the horizon. | Python lab terminal output |
| `lab.pass.partial.03` | A partial pass. A partial victory. A *full* effort. | Python lab terminal output |
| `lab.pass.partial.04` | You're really close. Don't stop now. | Python lab terminal output |
| `lab.pass.partial.05` | Half the bus is on the road. The other half needs a push. | Python lab terminal output |
| `lab.pass.partial.06` | The tests like your start. The finish is a little shy. | Python lab terminal output |
| `lab.error.syntax.01` | The Oracle can't read that line. It's gentle about it. | Python lab terminal output |
| `lab.error.syntax.02` | A tiny typo has brought down an empire. | Python lab terminal output |
| `lab.error.syntax.03` | Python is picky. Like a cat. Like a *very literal* cat. | Python lab terminal output |
| `lab.error.syntax.04` | Check the colon. It's usually the colon. | Python lab terminal output |
| `lab.error.syntax.05` | A missing bracket: the smallest villain. | Python lab terminal output |
| `lab.error.syntax.06` | The Oracle blinks. 'Is that... a sentence?' | Python lab terminal output |
| `lab.error.syntax.07` | Syntax errors: the exercise bike of programming. | Python lab terminal output |
| `lab.error.syntax.08` | Count your parentheses. Then count them again. Then ask a friend. | Python lab terminal output |
| `lab.error.syntax.09` | That isn't a bug. It's a *typo wearing a bug costume.* | Python lab terminal output |
| `lab.error.syntax.10` | Nothing ran, which means nothing broke. | Python lab terminal output |
| `lab.error.timeout.01` | Your code is still running. It has been running for a *very* long time. | Python lab terminal output |
| `lab.error.timeout.02` | A loop that never ends: the Sisyphus special. | Python lab terminal output |
| `lab.error.timeout.03` | The sandbox pulled the plug. Gently. | Python lab terminal output |
| `lab.error.timeout.04` | Infinite loop detected. The gods are aware. | Python lab terminal output |
| `lab.error.timeout.05` | Time's up. The bus has left without your code. | Python lab terminal output |
| `lab.error.timeout.06` | Look for a `while` that never stops, or a loop that isn't moving. | Python lab terminal output |
| `lab.error.empty_return.01` | Your function returned nothing. The Oracle appreciates the *silence*, but needs more. | Python lab terminal output |
| `lab.error.empty_return.02` | A return value of `None`. Technically honest. Practically unhelpful. | Python lab terminal output |
| `lab.error.empty_return.03` | Your function ended without returning anything. It's like a bus that never arrives. | Python lab terminal output |
| `lab.error.empty_return.04` | Add a `return`. Please. | Python lab terminal output |
| `lab.error.empty_return.05` | The grader asked for a dict. You gave it *vibes.* | Python lab terminal output |
| `lab.error.empty_return.06` | Return something. Anything. A dict. The grader's begging. | Python lab terminal output |
| `lab.open.first.01` | The Oracle clears her throat. 'Take your time. The bus isn't going anywhere. It's the *last* one, after all.' | Python lab terminal output |
| `lab.open.first.02` | Pythia here. I'll answer questions with questions. It's a whole thing. | Python lab terminal output |
| `lab.open.first.03` | Welcome to the lab. No pressure. Some pressure. Mostly vibes. | Python lab terminal output |
| `lab.hint.first.01` | Ask and the Oracle shall answer. Eventually. Vaguely. | Python lab terminal output |
| `lab.hint.first.02` | Hint requested. The Oracle is *delighted.* | Python lab terminal output |
| `lab.hint.first.03` | A hint, free of charge. The gods are generous today. | Python lab terminal output |
| `lab.hint.exhausted.01` | The Oracle has told you everything she knows. The rest is yours. | Python lab terminal output |
| `lab.hint.exhausted.02` | No more hints. Now it's just you and the code. And a little hope. | Python lab terminal output |
| `lab.hint.exhausted.03` | Hephaestus grunts: 'Run it on three rows. See what breaks.' | Python lab terminal output |
| `lab.hint.exhausted.04` | That's all the hints. Time to try. | Python lab terminal output |
| `lab.hint.exhausted.05` | The Oracle is out of riddles. She's very sorry. | Python lab terminal output |
| `lab.hint.exhausted.06` | All hints used. No shame in it. Hermes uses a map. | Python lab terminal output |
| `lab.submit.first.01` | Submitting to the grader. Please hold. The grader is dramatic. | Python lab terminal output |
| `lab.submit.first.02` | Your code has been sent to the Oracle's chambers. She's reading it. | Python lab terminal output |
| `lab.submit.first.03` | Running tests. This might take... a second. | Python lab terminal output |
| `lab.submit.first.04` | First submission! A rite of passage. | Python lab terminal output |
| `lab.submit.first.05` | The sandbox runs your code. Nobody gets hurt. Not even the bus. | Python lab terminal output |
| `lab.submit.repeat.01` | Back again! The grader recognizes you. | Python lab terminal output |
| `lab.submit.repeat.02` | Another try. The gods are watching. *Encouragingly.* | Python lab terminal output |
| `lab.submit.repeat.03` | The grader is warming up. It's heating its coffee. | Python lab terminal output |
| `lab.submit.repeat.04` | Try number {n}. Every try is a better try. | Python lab terminal output |
| `lab.submit.repeat.05` | The Oracle's door is open. Come in. | Python lab terminal output |
| `lab.submit.repeat.06` | Retry! Third time's the charm. Probably. | Python lab terminal output |
| `lab.offline.01` | The Oracle is asleep. Wake her up with the instructions below. | Python lab terminal output |
| `lab.offline.02` | CampusOS is out for lunch. Here's how to wake it. | Python lab terminal output |
| `lab.offline.03` | The server is dreaming. Gently tap it. | Python lab terminal output |
| `lab.offline.04` | Hephaestus is on break. The forge is cold. | Python lab terminal output |
| `lab.offline.05` | No answer from the Oracle. Try the steps below. | Python lab terminal output |
| `lab.offline.06` | The temple is empty. We need to light the lamps. | Python lab terminal output |
| `lab.offline.07` | Offline. Not broken. Just napping. | Python lab terminal output |
| `lab.offline.08` | Cassandra warned you about this. Nobody listened. Try the steps below. | Python lab terminal output |
| `lab.hint.step1.nudge` | The Pythia asks: "How many routes are in this file? Which one is on trial?" | Terminal: reply to `hint` (step 1, nudge tier) |
| `lab.hint.step1.clearer` | Athena advises: "Keep only the rows where `route` is `"LAST"`. The daytime bus isn't the defendant." | Terminal: reply to `hint` (step 1, clearer tier) |
| `lab.hint.step1.strong` | Hermes, god of the transit log, says: "The dean's whole claim is about one route. If you average *everything*, you're measuring the wrong bus. A list comprehension or a loop with an `if` will keep just the LAST rows." | Terminal: reply to `hint` (step 1, strong tier) |
| `lab.hint.step2.nudge` | The Pythia asks: "What does `"4" + "1"` become?" | Terminal: reply to `hint` (step 2, nudge tier) |
| `lab.hint.step2.clearer` | Athena advises: "Every value arrives as text, like a raw CSV. Turn numbers into whole numbers before you add or compare." | Terminal: reply to `hint` (step 2, clearer tier) |
| `lab.hint.step2.strong` | Hermes says: "`"4" + "1"` is `"41"`, not 5. Wrap a column in `int(...)` before you do math. If it's blank, don't convert it. A blank can't be a number." | Terminal: reply to `hint` (step 2, strong tier) |
| `lab.hint.step3.nudge` | The Pythia asks: "A counter that shows zero: is that *nobody rode*, or *nobody counted*?" | Terminal: reply to `hint` (step 3, nudge tier) |
| `lab.hint.step3.clearer` | Athena advises: "Rows where `sensor_ok` is `"0"` are rows where the machine was broken. Count those rows: that's `faulty_rows`." | Terminal: reply to `hint` (step 3, clearer tier) |
| `lab.hint.step3.strong` | Hermes says: "The sensor flag is also text. Compare to the string `"0"`, not the number 0. Counting a filtered list is `len(...)`. Each faulty row is a night the machine said nobody rode." | Terminal: reply to `hint` (step 3, strong tier) |
| `lab.hint.step4.nudge` | The Pythia asks: "When the machine is broken, who else counted?" | Terminal: reply to `hint` (step 4, nudge tier) |
| `lab.hint.step4.clearer` | Athena advises: "The driver's tally is `manual_count`. When the sensor failed, use that number instead of `boardings`." | Terminal: reply to `hint` (step 4, clearer tier) |
| `lab.hint.step4.strong` | Hermes says: "For each LAST row, pick *one* number: `manual_count` if `sensor_ok` is `"0"` and the clipboard isn't blank, otherwise `boardings`. Do that choice *before* you average. Otherwise you're averaging a broken machine." | Terminal: reply to `hint` (step 4, strong tier) |
| `lab.hint.step5.nudge` | The Pythia asks: "How would you keep a running total for each stop?" | Terminal: reply to `hint` (step 5, nudge tier) |
| `lab.hint.step5.clearer` | Athena advises: "Use two dictionaries keyed by stop: one for totals, one for counts. Divide at the end." | Terminal: reply to `hint` (step 5, clearer tier) |
| `lab.hint.step5.strong` | Hermes says: "Loop once. For each row, add its number to `totals[stop]` and bump `counts[stop]`. When the loop is done, divide each total by its count and round to 2 places. Don't divide inside the loop. That's an average of averages." | Terminal: reply to `hint` (step 5, strong tier) |
| `lab.hint.step6.nudge` | The Pythia asks: "Once you have the corrected averages, who's on top?" | Terminal: reply to `hint` (step 6, nudge tier) |
| `lab.hint.step6.clearer` | Athena advises: "Pick the stop with the highest *corrected* average. Not the raw one." | Terminal: reply to `hint` (step 6, clearer tier) |
| `lab.hint.step6.strong` | Hermes says: "Python's `max` can choose a dictionary key *by its value*; look up its `key=` argument. Use the corrected dictionary you already built. If you use the raw numbers, you'll crown the wrong stop." | Terminal: reply to `hint` (step 6, strong tier) |
| `lab.hint.step7.nudge` | The Pythia asks: "What does the grader expect to get back?" | Terminal: reply to `hint` (step 7, nudge tier) |
| `lab.hint.step7.clearer` | Athena advises: "Return a dict with four keys: `dean_avg`, `faulty_rows`, `corrected_avg_by_stop`, `busiest_stop`." | Terminal: reply to `hint` (step 7, clearer tier) |
| `lab.hint.step7.strong` | Hermes says: "Average numbers round to 2 decimal places: `round(x, 2)`. `faulty_rows` is a plain whole number. `corrected_avg_by_stop` is a dict of stop → rounded average. Spelling matters: the keys are exact." | Terminal: reply to `hint` (step 7, strong tier) |
| `lab.unlock.title` | NEW ARTIFACT ACQUIRED | Unlock screen: title |
| `lab.unlock.name` | HarborNet Transit Log Parser | Unlock screen: tool name |
| `lab.unlock.small` | (a.k.a. "Hermes' Ledger") | Unlock screen: small print |
| `lab.unlock.toast` | TOOL UNLOCKED: harbornet_transit_log_parser (type transit) | Toast after unlock |
| `lab.mail.subject` | Lab 1: The Last Bus Runs Empty? | Terminal `mail`: subject |
| `lab.mail.from` | ADA* (CS 101) | Terminal `mail`: from |
| `lab.mail.body` | Hi Jules. The dean says the last bus runs empty. I'd like you to check. Don't trust the sensor. Don't trust the dean. Trust the data. Use analyze(rows) and return four things (see lab). If you get stuck, type hint. The Oracle's good with riddles. I'm better with office hours. — Prof. Ada\*, CS 101 | Terminal `mail`: body |
| `lab.oracle.pythia` | The Pythia asks: … | Terminal: nudge-tier prefix |
| `lab.oracle.athena` | Athena advises: … | Terminal: clearer-tier prefix |
| `lab.oracle.hermes` | Hermes, god of the transit log, says: … | Terminal: strong-tier prefix |
| `lab.oracle.cassandra` | Cassandra warns: … | Terminal: wrong-guess prefix |
| `lab.oracle.hephaestus` | Hephaestus grunts: … | Terminal: fix-it prefix |
| `lab.check.dean_avg` | dean_avg: the dean's number (all rows, sensor only) | Check list line label **[NEW; match the grader's real check names]** |
| `lab.check.faulty_rows` | faulty_rows: nights the sensor failed | Check list line label |
| `lab.check.corrected_avg_by_stop` | corrected_avg_by_stop: average riders per stop, corrected | Check list line label |
| `lab.check.busiest_stop` | busiest_stop: where the riders really are | Check list line label |
| `lab.check.pass` | PASS | Check list: passed line suffix **[NEW]** |
| `lab.check.fail` | NOT YET | Check list: failed line suffix **[NEW]** |
| `lab.score` | Score: {score} (pass is 0.75) | Terminal: after submit **[NEW]** |

## 7. Evidence cards and the Hearing

| key | text | where it shows up |
|---|---|---|
| `evidence.pickup.clipboard_count.01` | Evidence: Gus\*'s clipboard. The driver counts what the machine can't. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.clipboard_count.02` | A clipboard, a pencil, a number. A *real* number. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.clipboard_count.03` | Evidence acquired: the driver's tally. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.clipboard_count.04` | Gus\* keeps a notebook. The dean doesn't know it exists. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.clipboard_count.05` | A sheet of paper. A small miracle. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.sensor_drop.01` | Evidence: the sensor dropped to zero that night. It wasn't empty. It was *blind.* | Toast when an evidence card is added to the notebook |
| `evidence.pickup.sensor_drop.02` | A broken counter, caught in the act. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.sensor_drop.03` | Evidence acquired: the sync-ping. Not a ghost. A glitch. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.sensor_drop.04` | The sensor said 'no.' The clipboard said 'six.' Somebody's wrong. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.sensor_drop.05` | Hermes' Ledger found a gap. A *glaring* one. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.closers.01` | Evidence: cafe closers ride it home. They count too. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.closers.02` | The people who clean up the city ride the last bus. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.closers.03` | A bus with riders is a bus that matters. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.closers.04` | Nurses, dishwashers, bakers. The late shift is the full shift. | Toast when an evidence card is added to the notebook |
| `evidence.pickup.closers.05` | Evidence acquired: the people the number left out. | Toast when an evidence card is added to the notebook |
| `hearing.dean.claim.01` | Nobody rides the last bus. | Hearing: on-screen line or toast |
| `hearing.dean.claim.02` | The sensor counts are accurate. | Hearing: on-screen line or toast |
| `hearing.dean.claim.03` | Data never lies, and neither do I. | Hearing: on-screen line or toast |
| `hearing.dean.claim.04` | We've run the numbers. The numbers are *clear.* | Hearing: on-screen line or toast |
| `hearing.dean.claim.05` | I have a sign. It says 'University.' That's evidence enough. | Hearing: on-screen line or toast |
| `hearing.dean.claim.06` | The bus is empty. I've *seen* it. Once. From a car. | Hearing: on-screen line or toast |
| `hearing.dean.claim.07` | I'm told the bus has a *ghost.* I don't believe in ghosts or buses. | Hearing: on-screen line or toast |
| `hearing.dean.claim.08` | I'm a very busy man. Please keep it brief. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.01` | *(thunderclap)* The dean's toupée lifts. Slightly. Respectfully. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.02` | The dean takes a step back. His chair doesn't. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.03` | A tiny bolt of lightning. The mural of Zeus winks. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.04` | The dean adjusts his collar. His collar adjusts him. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.05` | 'That's... a very good point,' says the dean, to nobody. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.06` | The dean looks at his notes. His notes look back. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.07` | *(gentle thunder)* Even the cardboard Zeus seems impressed. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.08` | The dean's face does something a face shouldn't. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.09` | 'I... may have been hasty,' says the dean. His toupée agrees. | Hearing: on-screen line or toast |
| `hearing.dean.wobble.10` | A small gasp from the gallery. A very *educated* gasp. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.01` | The dean waves it away. 'Interesting. Irrelevant.' | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.02` | The dean says 'noted,' which means 'forgotten.' | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.03` | That card didn't land. Try another. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.04` | The mural of Zeus yawns. Politely. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.05` | The dean smiles. It's not a kind smile. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.06` | A swing and a miss. The judges are patient. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.07` | That card is true, but it's not *that* kind of true. Try again. | Hearing: on-screen line or toast |
| `hearing.dean.shrug_off.08` | The thunder holds. The toupée stays. | Hearing: on-screen line or toast |
| `interview.gus.odyssey.01` | Twenty-eight nights I sailed that loop, like Odysseus… | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.02` | Ten stops, one driver, no Wi-Fi. That's an *odyssey.* | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.03` | I've seen the nurses, the bakers, the dishwashers. The Sirens don't ride this bus. They go by taxi. | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.04` | I've steered through fog, rain, and a very confused moose. All for the people. | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.05` | My clipboard is my compass. My bus is my ship. | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.06` | I've logged every rider. Names, faces, snacks. | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.07` | The last bus doesn't leave. It *sails.* | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.08` | Every night, the same route. And every night, a different story. | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.09` | I don't need a sensor. I need *eyes.* | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.10` | You know what the dean's seen? A map. You know what I've seen? The *sea.* | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.11` | I'm not saying I'm a hero. I'm saying I'm *consistent.* | Interview with Gus\*: speech bubble |
| `interview.gus.odyssey.12` | They call it the ghost bus. I call it the *good* bus. | Interview with Gus\*: speech bubble |
| `hearing.result.win.01` | The tribunal rules: the bus stays. The dean's toupée stays too, for now. | Hearing: on-screen line or toast |
| `hearing.result.win.02` | Order restored. The last bus lives to sail another night. | Hearing: on-screen line or toast |
| `hearing.result.win.03` | Zeus nods. The mural nods. Everybody nods. | Hearing: on-screen line or toast |
| `hearing.result.win.04` | Verdict: the bus runs. The riders count. | Hearing: on-screen line or toast |
| `hearing.result.win.05` | A victory for the clipboards. And the closers. | Hearing: on-screen line or toast |
| `hearing.result.partial.01` | A good start. The dean is shaky, but standing. | Hearing: on-screen line or toast |
| `hearing.result.partial.02` | One claim stands, one falls. Revise, and finish the job. | Hearing: on-screen line or toast |
| `hearing.result.partial.03` | The tribunal is *interested.* Give it more. | Hearing: on-screen line or toast |
| `hearing.result.partial.04` | Half a win is still a win. Half. | Hearing: on-screen line or toast |
| `hearing.result.none.01` | Nothing yet. The dean is smug. Go find some evidence. | Hearing: on-screen line or toast |
| `hearing.result.none.02` | The tribunal listens politely. Then looks at its watch. | Hearing: on-screen line or toast |
| `hearing.result.none.03` | You've got a point. Now you need a *proof.* | Hearing: on-screen line or toast |
| `hearing.result.none.04` | Try again. The clipboard is waiting. | Hearing: on-screen line or toast |
| `hearing.result.none.05` | Not yet. But you can revise. Once. | Hearing: on-screen line or toast |
| `hearing.result.none.06` | A gentle nudge: ride the bus, ask Gus\*, run the parser. | Hearing: on-screen line or toast |
| `hearing.revise.prompt.01` | You get one chance to revise. Use it wisely. | Hearing: on-screen line or toast |
| `hearing.revise.prompt.02` | Rewrite. The evidence you missed is highlighted. | Hearing: on-screen line or toast |
| `hearing.revise.prompt.03` | One more draft. Make it count. | Hearing: on-screen line or toast |
| `hearing.revise.prompt.04` | The tribunal grants a revision. Don't waste it. | Hearing: on-screen line or toast |
| `evidence.clipboard_count.label` | Gus\*'s clipboard says 6 riders | Evidence card: title (brief label; keep exactly) |
| `evidence.clipboard_count.found_via` | Found via the ride at 23:45 (or Gus\*'s interview) | Evidence card: footer |
| `evidence.clipboard_count.desc` | A clipboard page in pencil: one tally mark per rider, in a driver's careful hand. The sensor can't count this. | Evidence card: body text **[NEW]** |
| `evidence.clipboard_count.fact_tag` | fact: count | Evidence card: small print (brief `fact` field) |
| `evidence.sensor_drop.label` | Sensor dropped to 0 that night | Evidence card: title (brief label; keep exactly) |
| `evidence.sensor_drop.found_via` | Found via the transit log parser | Evidence card: footer |
| `evidence.sensor_drop.desc` | A single line of log: the sensor reads 0 at the same time the clipboard reads 6. One of them is wrong. | Evidence card: body text **[NEW]** |
| `evidence.sensor_drop.fact_tag` | fact: sensor | Evidence card: small print (brief `fact` field) |
| `evidence.closers.label` | Cafe closers ride it home | Evidence card: title (brief label; keep exactly) |
| `evidence.closers.found_via` | Found via an interview (Mara, Gus\*, or the cafe) | Evidence card: footer |
| `evidence.closers.desc` | A list of people who work until the sign goes off and take the last bus home. They are not in the dean's number. | Evidence card: body text **[NEW]** |
| `evidence.closers.fact_tag` | fact: riders | Evidence card: small print (brief `fact` field) |

## 8. Menus, prompts and HUD text

| key | text | where it shows up |
|---|---|---|
| `ui.prompt.push` | [E] Push | Couch wrestle: hold-to-push prompt |
| `ui.prompt.get_up` | [E] Get up (whenever you want) | Any hangout: always shown while seated |
| `ui.prompt.sit` | [E] Sit | Any hangout seat |
| `ui.choice.couch.wrestle` | Keep wrestling | Couch choice, button 1 |
| `ui.choice.couch.sit` | Sit and meet him | Couch choice, button 2 |
| `ui.hangout.title` | Hang out | Hangout menu heading |
| `ui.hangout.sit` | Just sit | Hangout menu: close menu, keep sitting |
| `ui.hangout.stories` | Trade stories | Hangout menu: activity `stories` |
| `ui.hangout.trivia` | Myth trivia | Hangout menu: activity `myth_trivia` |
| `ui.hangout.gesture` | Try a gesture | Hangout menu: activity `gesture` |
| `ui.hangout.leave` | Never mind | Hangout menu: back out, no penalty |
| `ui.hangout.react.laugh` | Laugh | Reaction option after a story (kind) |
| `ui.hangout.react.follow` | Ask a follow-up | Reaction option after a story (kind) |
| `ui.hangout.react.tease` | Tease her | Reaction option after a story (teasing; Familiar only) |
| `ui.hangout.rapport` | {name}: rapport +1 (once per shift) | Toast on a qualifying visit **[NEW]** |
| `ui.choice.railing.punch_up` | Punch up | Cafe steps choice 1 |
| `ui.choice.railing.walk_away` | Walk away | Cafe steps choice 2 |
| `ui.choice.railing.pile_on` | Pile on | Cafe steps choice 3 |
| `ui.choice.railing.talk_down` | Talk him down | Cafe steps optional choice 4 (file 03 P; Issac's call) |
| `ui.fight.taunt_prompt` | Say something knightly. | Fight: TAUNT step header **[NEW]** |
| `ui.fight.taunt.knight` | Knight | Fight: style button |
| `ui.fight.taunt.greek` | Greek | Fight: style button |
| `ui.fight.taunt.scifi` | Sci-fi | Fight: style button (keep for now, trim later; Issac 12/5) |
| `ui.fight.grab` | [E] Grab | Fight: prop prompt (A-frame sign, cafe chair) |
| `ui.fight.sign_shield` | The sign blocks one hit. | Fight: toast after the A-frame sign absorbs a hit **[NEW]** |
| `ui.fight.yield_offer` | Let him yield | Fight: choice when Tanner\* is at 1 heart |
| `ui.fight.beg_off` | Beg off | Fight: choice, no shame |
| `ui.essay.title` | Last Bus Essay | Essay editor: title |
| `ui.essay.prompt` | Does the last bus run empty? Say what you found. | Essay editor: prompt line **[NEW wording]** |
| `ui.essay.workshop` | Workshop 10:00–11:00 | HUD: workshop clock |
| `ui.essay.submit` | Hand it in | Essay editor: submit button **[NEW]** |
| `ui.notebook.title` | Evidence | Evidence notebook: heading **[NEW]** |
| `ui.notebook.empty` | Nothing yet. Ride the bus, ask Gus\*, run the parser. | Evidence notebook: empty state **[NEW]** |
| `ui.hearing.title` | The Hearing | Hearing: heading **[NEW]** |
| `ui.hearing.present` | Present | Hearing: button to present the selected card |
| `ui.hearing.no_cards` | You have nothing to present yet. Go find some. | Hearing: if the notebook is empty (never a game over) |
| `ui.hearing.hologram` | HOLOGRAM · EVIDENCE | Hearing: card header (sci-fi hologram pop-up) |
| `ui.hearing.score` | {n} / 2 | Hearing: score pips |
| `ui.hearing.revise` | Revise (1 left) | Hearing: button, once only |
| `ui.hearing.revise_used` | Revision used | Hearing: disabled state |
| `ui.hearing.claim1` | Claim 1: "Nobody rides the last bus." | Hearing: claim header (brief) |
| `ui.hearing.claim2` | Claim 2: "The sensor counts are accurate." | Hearing: claim header (brief) |
| `ui.save.saved` | Saved. | Toast |
| `ui.pause.title` | Paused | Pause menu |
| `ui.pause.resume` | Resume | Pause menu |
| `ui.pause.quit` | Quit to title | Pause menu |
| `ui.stop.cafe_row` | Cafe Row | Bus stop sign, map, bus HUD |
| `ui.stop.old_clinic` | Old Clinic | Bus stop sign, map, bus HUD **[NEW, needs Issac OK]**: renamed from "Harbor End" (Harbor End is the whole town). The lab CSV still says "Harbor End"; rename it later (Gamer Grok / Peyton). |
| `ui.stop.laundry_corner` | Laundry Corner | Bus stop sign, map, bus HUD |
| `ui.stop.library_loop` | Library Loop | Bus stop sign, map, bus HUD |
| `ui.stop.dorm_gate` | Dorm Gate | Bus stop sign, map, bus HUD |
| `ui.stop.union_steps` | Union Steps | Bus stop sign, map, bus HUD |
| `ui.terminal.offline_title` | CampusOS offline | Terminal: heading (brief); keep the real fix steps below it |

## 9. Name Log and the HarborNet write-up (Nate Briggs applied)

| key | text | where it shows up |
|---|---|---|
| `ui.namelog.title` | Name Log | Quiet prop: page heading **[NEW]** |
| `ui.namelog.entry.okafor` | Mrs. Okafor, night custodian | Name Log line (kept from Graphy 2's draft) |
| `ui.namelog.entry.cho` | Riley Cho, 2nd-floor hall | Name Log line (renamed from "Dev, Room 3B (lent me a charger)") |
| `ui.namelog.entry.brandt` | Lena Brandt | Name Log line (kept) |
| `ui.namelog.entry.reyes` | Tomás Reyes, late-bus rider | Name Log line (renamed from "Tomás Reyes, the bus guy"; he is a rider, not the driver) |
| `ui.namelog.entry.walt` | Walt, 3rd-floor lab | Name Log line (kept) |
| `ui.namelog.entry.brooks` | Imani Brooks | Name Log line (was "Imani") |
| `ui.namelog.entry.park` | J. Park | Name Log line (kept; initials already slipping toward a code, on purpose) |
| `ui.namelog.entry.nate_fading` | Nate | Name Log: fading first-name entry in grey (was "Marcus"; **Peyton renamed Marcus Webb to Nate Briggs**) |
| `ui.namelog.restored.line1` | His name was Nate Briggs. | Name Log: line Jules writes back in (was "Marcus Webb") |
| `ui.namelog.restored.line2` | He worked nights. He fixed my wifi once. | Name Log: second line (kept) |
| `ui.namelog.fading_hint` | Grey names are people you haven't made it right with yet. | Name Log: tooltip on a grey entry **[NEW]** |
| `ui.namelog.examine` | A page of names. Some are in ink. A few have gone grey. | Examine text on the Name Log prop **[NEW]** |
| `ui.writeup.org` | HARBORNET NETWORK SERVICES | Quiet prop (printed form): header |
| `ui.writeup.title` | INCIDENT SUMMARY · CONFIDENTIAL | Printed form: title (kept) |
| `ui.writeup.date` | DATE: Tuesday, 02:14 AM | Printed form: date (kept) |
| `ui.writeup.system` | SYSTEM: HarborNet housing records | Printed form: system (was "Registrar database (read access)") |
| `ui.writeup.shift` | SHIFT: Overnight, IT support | Printed form: shift (kept) |
| `ui.writeup.employee` | EMPLOYEE: Nate Briggs | Printed form: employee line **[NEW wording for the redrawn form; Graphy 2's file has the exact field label]** |
| `ui.writeup.findings` | FINDINGS: Unusual activity on HarborNet was traced to a login belonging to the employee named above. Per policy, the account holder is held responsible for activity on the account. | Printed form: findings (Peyton's final body) |
| `ui.writeup.action` | ACTION: Written up. Overnight shifts suspended pending review. | Printed form: action (was fired and escorted) |
| `ui.writeup.note` | NOTE: No further investigation is required. | Printed form: note |
| `ui.writeup.signed` | Director of Operations | Printed form: signature line (left unsigned) |
| `ui.writeup.margin.name` | Nate Briggs. | Handwritten margin note, arrow to the black bar (was "Marcus Webb.") |
| `ui.writeup.margin.1` | it wasn't him. | Handwritten margin note (kept) |
| `ui.writeup.margin.2` | check the logs. someone used his login. | Handwritten margin note ("password" became "login") |
| `ui.writeup.margin.3` | they could ask him or blame him. | Handwritten margin note |
| `ui.writeup.margin.4` | blaming was cheaper. | Handwritten margin note |
| `ui.writeup.examine` | A printed form with a name hidden under a black bar. Someone wrote the name back in, by hand. | Examine text on the write-up prop **[NEW]** |
| `ui.writeup.records` | RECORD 4471 | Printed form: record labels kept (#4469, #4470, RECORD 4471) |

## 10. Hearing v2 menu and HUD buttons (added with file 13; the `ht.*` line keys are in `13_essay_hearing.md`)

| key | text | where / notes |
|---|---|---|
| `ui.hearing.ask_more` | Ask more | Hearing menu: free, unlimited **[NEW]** |
| `ui.hearing.show_card` | Show a card | Hearing menu: opens the shelf **[NEW]** |
| `ui.hearing.next` | Next statement | Hearing menu **[NEW]** |
| `ui.hearing.prev` | Previous statement | Hearing menu **[NEW]** |
| `ui.hearing.nothing_more` | I have nothing more for now | Hearing menu: ends the round gently, no penalty **[NEW]** |
| `ui.hearing.take_tabled` | Take the tabled result | Recess menu: leave with the result so far **[NEW]** |
| `ui.hearing.leaves` | Court's patience | HUD: label for the five laurel leaves **[NEW]** |
| `ui.hearing.leaves_count` | {n} / 5 | HUD: leaves left **[NEW]** |
| `ui.hearing.recess_title` | RECESS | Recess header **[NEW]** |
| `ui.hearing.claims_broken` | {n} of 2 claims broken | verdict line (replaces the old score wording) **[NEW]** |
| `ui.hearing.revise_note` | The essay revision happens once. Recess retries are unlimited. | revise screen note; keep the two rules apart **[NEW]** |
| `ui.hearing.stamp_title` | Hearing stamp | notebook: heading for the stamp **[NEW]** |
| `ui.hearing.owl_glow` | The owl is watching | shelf: caption when level-3 hint glows the right cards **[NEW]** |
| `ui.hearing.shaky` | Shaky | optional: marker on a statement after a level-1 hint **[NEW]** |
| `ui.hearing.q_title` | The Question | Step 2: Round 3 heading (no meter, no grade) **[NEW]** |
| `ui.hearing.q_pick` | Choose up to 3 cards | Step 2: shelf prompt **[NEW]** |
| `ui.hearing.claim1` / `claim2` (update) | Claim 1 / Claim 2 (a round now has four statements) | **Gamer Grok:** spec 14.7: reword the revise screen to say "claims", not statements |

