# Graphy 2 checks: Mara's look, and the quiet-piece names

Peyton, Fri Dec 4, 2026, about 6:30 PM PT (America/Los_Angeles).

Chief of Staff asked for two checks for Graphy 2. This file is the answer. **I did not edit Graphy 2's files.** Graphy 2 can redraw from this. Issac can still say no to any name or look change.

Sources I used: `art-work/ART_DIRECTION.md` (especially §0, §0A, §5, and §11.y), `docs/research/darkness_tone_guide.md`, `docs/research/story_canon_conflicts.md`, `docs/lore/lore_and_tone_bible.md`, the Arrival chapters, the writing index, Graphy 2's Mara renders and in-game check sheet, and the quiet-poster source `art-work/src/posters_quiet.py`. I did not use *Witnessed*'s adult or self-harm material, and I did not copy unused Essay 3 text.

C17 (Mara's personality) is still open. This review judges **look only**. Where Graphy 2's notes assume a personality, I flag it and leave the decision alone.

---

## A. Mara's look (v1)

Graphy 2's write-up of the design (§11.y, and `art-work/proposed_for_gamer_grok/characters_3d/README.md` §7): about 1.66 m, mid-20s, light-medium warm skin, hazel-green eyes, arched brows; dark-brown hair dyed dark cherry toward the ends, in a messy bun; rust henley with the sleeves pushed up; dark olive canvas bib apron; dark plum jeans; mauve-grey canvas low-tops. One accent: a muted magenta hair tie (`#A8326C`). Dark beats change the light, not the outfit.

I compared that, and the actual renders (`art-work/characters/renders/mara/`) plus the Godot check sheet, against the tone: fun first, Fable-style humor, Greek gods / knights / adventure / sci-fi in the world, no edgy dark-arts look, darkness from literary consequences rather than gothic clothes.

**Overall: the look is on-tone and should ship after a few fixes.** It is a grounded cafe-worker outfit, warm and ordinary, not a costume and not a villain. The rust henley and olive apron already give her a clear silhouette (ART_DIRECTION §5). Nothing here is skulls, black lipstick, hoods, occult marks, or "edgy hacker" styling. Makeup is a warm rose-brown lip, not a goth mouth. Default clothes stay on for dark beats, which is the right rule.

### Pass (keep)

| Item | Why it passes |
|---|---|
| Rust henley, sleeves pushed up, three buttons | Everyday work clothes. Warm, storybook-friendly, not flashy. |
| Dark olive canvas bib apron, pocket, back bow | Practical cafe kit. The apron is her silhouette, the way Jules's cap is his. Works for a barista or a manager, so it does not lock her job. |
| Mid-20s, 1.66 m, light-medium warm skin, hazel-green eyes | Ordinary person. Mid-20s fits a student-worker or a young staffer, so it does not force an age that reads as "the boss." |
| Messy bun and one magenta hair tie | A bun is practical for cafe work. One small accent is the same rule Jules uses (one coral zip pull). |
| Natural makeup, no jewelry or tattoos in the default look | Clean and grounded. |
| Expression set (neutral, smirk, laugh, shock, deadpan, worried) | Same six as Jules. The laugh is open and warm; deadpan and worried will carry a quiet confession scene (Theme E) without a scary face. This is range, not a locked personality, as long as her default in-game face stays close to neutral. |
| No phone or camera on the model | Matches Theme E: "Mara, with no camera in the shot." |
| Dark beats change the light, not the outfit | Matches the tone guide and §0A. Keep this. |

### Fix (please change)

1. **Hair colour in the renders does not match the written design.** The brief says dark brown, with cherry only toward the ends. In the close-ups and the expression sheet, the hair reads as one solid wine / dark cherry, especially the bangs. That stacks with the plum jeans and mauve shoes and starts to look a bit "alt," which we don't need. **Change:** retint so roots and mid-lengths are clearly dark brown, and only the tips have a muted cherry. Keep the magenta hair tie as the one accent.

2. **The blunt, heavy bangs read as a fashion cut.** In close-up they sit low and straight, almost like a helmet, and the hair cards are still chunky (Graphy 2 already lists this as a quality gap). Combined with the wine colour, the fringe feels more styled than lived-in. **Change:** soften and thin the fringe, and let a few loose pieces sit out of the bun, so it looks like hair pulled back for a shift, not a sharp indie cut. This is a look fix, not a personality call.

3. **Too many purple-family colours at once.** The "one accent" rule is diluted by dark plum jeans (`#33222F`), mauve-grey shoes, cherry hair, and the magenta tie. **Change:** shift the jeans to ordinary dark indigo or charcoal (closer to everyday cafe pants). Keep the mauve shoes *or* the magenta tie, not every purple at once. I would keep the tie (it is the planned accent) and the rust + olive, and let the jeans go quieter.

4. **Do not treat the skateboard as part of her look.** The glb ships with `mara_skate_push` and `mara_skateboard.glb`, and the check sheet shows her riding. Nothing in the chapters or the design notes says Mara skates (Ski and Jules do). Walk, run, and both idles are fine to share. **Change:** leave the board files in the art folder if they are useful later, but do not attach the board or use the skate-push clip in the game until someone actually decides she skates.

### Flag only (C17 and job — do not settle)

These are not look failures. They are places Graphy 2's notes, or a default pose, lean on a personality or a job that is still open.

- **Do not describe the game's Mara with the book Mara's traits.** `ART_DIRECTION.md` §11.y and the handoff README say the docs give her personality as "keeps the lamp, warm, bossy, runs the cafe" and "moves the bread and water." The lore bible already records Issac's call (4 Dec 2026): the game's Mara is her own person, not the Mara from *The Miracle Was The Memory*. They share a first name only. Do not give her the book traits (the lamp, the bread, "counting what threats eat") or any shared history. C17 is still the open choice between Take A "Coach" and Take B "Keeper." This review does not pick one. **Just strip those book traits out of the art notes, and do not add a lamp, a bread prop, or a "bossy" default face to the model to lean either way.**

- **"Cafe owner" is not locked.** The build script and README call her the Cafe Row owner. The writing index still has an open question about where she works and her hours, and older docs also call her a cafe regular. The apron works either way. **Keep calling her a cafe worker in art notes until Issac settles the job.**

- **Default idle and default face.** The in-game sheet's standing pose has a hand on the hip, which reads a little sure of herself (closer to Take A). The relaxed, hands-at-sides idle is safer as the default until C17 is decided. Same for the face: keep the smirk in the set, but don't make smirk or a stern brow her resting look. Don't raise the arched brows any further, or they will start to look stern on purpose.

- **Age.** Mid-20s is fine for both takes. Don't age her up to look like "the manager" in order to sell Take A.

---

## B. Placeholder names on the quiet pieces

Graphy 2 already flagged this in `art-work/posters/README.md`: the three quiet pieces have no asterisks on purpose, and **Peyton must confirm the real names and wording** before anything ships. The source to redraw is `art-work/src/posters_quiet.py`. The carved-bird picture has no names; no change there.

The Name Log and the write-up are the Theme A / Theme B props from the darkness guide: Jules writes people by name, not as numbers, and a night IT tech was blamed for the HarborNet plant that created Jules's fake faculty-chief title. The player should be able to meet that person later.

### Why "Marcus Webb" cannot stay

- **Marcus Chen** is a lead in Issac's *Six Tongues Protocol*. The lore bible even proposes a cameo for him as a night-shift sysadmin who left a coffee and a login. A wrongly blamed night IT tech also named Marcus would collide with that wink, and with the other Marcus questions already on the board (Little Brother's hero, and Marcus Luminara in the campaign notes).
- The Name Log already lets the first name fade to grey ("Marcus") before Jules writes the full name back. If that first name is Marcus, it will look like the book character is being erased. That is the wrong idea.

The replacement below, **Nate Briggs**, was checked against the Arrival chapters, the writing drafts, the lore bible cameo list, and the other placeholder names (Theo\*, Tanner\*, Pip\*, Gus\*, Dot\*, Benji\*, Ravi\*, Ottilie\*, June\*, Rafa\*, Kip\*, Rex\*, Ines\*, Dev\*, Ski, Cassian Whitlock, Amari, Holland, Wren Calder). No clash.

### Other name and wording problems (not just Marcus)

- **Dev, Room 3B** clashes with **Dev\*** already proposed in the lore bible as a DC-1 tech. "Room 3B" also sits next to the writing draft's **Theo\* (3A)**, and that apartment may or may not be where Jules lives (C12 is still open). The note "lent me a charger" is a kindness. The Name Log is for people Jules's work *touched*, with names going grey until he makes it right (`darkness_tone_guide.md`, hook 3).
- **Tomás Reyes, the bus guy** clashes with **Gus\***, already used in writing and the lore bible as the last-bus driver. Tomás can stay if he is a rider, not "the bus guy."
- The write-up says the employee was **fired, badge revoked, and escorted out**. The darkness guide says the night IT tech was **written up and lost shifts**, and that the player meets him later. Firing him and marching him out is heavier than the hook, and it makes "making it right" harder to play. The system should feel dull and lazy, not theatrical.
- The write-up blames access to the **registrar database**. The registrar sync-ping is a different mystery (the last-bus / typed-absence thread). This page should point at the **HarborNet plant / faculty-chief title**, in plain words, with no real method.

Record numbers **#4469, #4470, and RECORD 4471** stay. The guide already uses "user 4471."

The margin note's rhythm stays. Graphy 2 already rewrote it in Issac's either/or style: "they could ask him or blame him. blaming was cheaper." I only swap "password" for "login," so it does not sound like a how-to.

### Placeholder to final name and wording

Line numbers are from `art-work/src/posters_quiet.py`, which is what Graphy 2 will edit. The same words appear on the PNGs (`art-work/posters/quiet_name_log_page_1024x1408.png` and `quiet_printed_write_up_1024x1408.png`) and are described in `art-work/posters/README.md` and ART_DIRECTION §0A.

| File | Line | Current (placeholder) | Final name or wording | Why |
|---|---|---|---|---|
| `art-work/src/posters_quiet.py` | 18 | `Mrs. Okafor, night custodian` | **Mrs. Okafor, night custodian** (keep) | Ordinary, specific, no clash. A person a building hack could have touched. |
| `art-work/src/posters_quiet.py` | 18 | `Dev, Room 3B (lent me a charger)` | **Riley Cho, 2nd-floor hall** | Drops the Dev\* clash and the 3A/3B apartment tie. Still a real person on a hall, not a number. |
| `art-work/src/posters_quiet.py` | 18 | `Lena Brandt` | **Lena Brandt** (keep) | No clash. A plain full name belongs on this page. |
| `art-work/src/posters_quiet.py` | 19 | `Tomás Reyes, the bus guy` | **Tomás Reyes, late-bus rider** | Keeps Tomás. Stops him from being a second bus driver next to Gus\*. |
| `art-work/src/posters_quiet.py` | 19 | `Walt, 3rd-floor lab` | **Walt, 3rd-floor lab** (keep) | No clash. Fits a lab-tool consequence later if we need one. |
| `art-work/src/posters_quiet.py` | 19 | `Imani` | **Imani Brooks** | Same person, now a full name, so she does not already look half-erased. |
| `art-work/src/posters_quiet.py` | 20 | `J. Park` | **J. Park** (keep) | Initials already feel like a name slipping toward a code, which is the point. |
| `art-work/src/posters_quiet.py` | 20 | `Marcus` | **Nate** | First name of the night IT tech, fading. Must not be Marcus. |
| `art-work/src/posters_quiet.py` | 42 | `His name was Marcus Webb.` | **His name was Nate Briggs.** | The name Jules writes back. This is the staffer from darkness-guide hook 1. |
| `art-work/src/posters_quiet.py` | 43 | `He worked nights. He fixed my wifi once.` | **He worked nights. He fixed my wifi once.** (keep) | Ordinary and kind. Keep it. |
| `art-work/src/posters_quiet.py` | 59 | `NETWORK SERVICES` | **HARBORNET NETWORK SERVICES** | Ties the form to the game's fictional system without making it look sinister. |
| `art-work/src/posters_quiet.py` | 60 | `INCIDENT SUMMARY · CONFIDENTIAL` | **INCIDENT SUMMARY · CONFIDENTIAL** (keep) | Dull, official, right tone. |
| `art-work/src/posters_quiet.py` | 62 | `DATE: Tuesday, 02:14 AM` | **Tuesday, 02:14 AM** (keep) | A night-shift timestamp. Fine as-is. |
| `art-work/src/posters_quiet.py` | 62 | `SYSTEM: Registrar database (read access)` | **HarborNet housing records** | Points at the prologue plant, not the separate registrar mystery. No method. |
| `art-work/src/posters_quiet.py` | 62 | `SHIFT: Overnight, IT support` | **Overnight, IT support** (keep) | Matches the hook. |
| `art-work/src/posters_quiet.py` | 74–77 | Findings / action / note (see current text in the file) | Use the final body below | Fired-and-escorted is too hard; registrar is the wrong system. |
| `art-work/src/posters_quiet.py` | 86 | `Director of Operations` (unsigned) | **Director of Operations** (keep, still unsigned) | The system is dull, not a named villain (C09 is still open). |
| `art-work/src/posters_quiet.py` | 91 | `Marcus Webb.` (margin, arrow to the black bar) | **Nate Briggs.** | Same person, written back in by hand. |
| `art-work/src/posters_quiet.py` | 92 | `it wasn't him.` | **it wasn't him.** (keep) | The whole point of the page. |
| `art-work/src/posters_quiet.py` | 94 | `check the logs. someone used his password.` / `they could ask him or blame him.` / `blaming was cheaper.` | **check the logs. someone used his login.** / **they could ask him or blame him.** / **blaming was cheaper.** | Same rhythm. "Login" is the ordinary word and does not sound like instructions. |

**Final write-up body** (replaces the `body = (...)` string at lines 74–77):

> FINDINGS: Unusual activity on HarborNet was traced to a login belonging to the employee named above. Per policy, the account holder is held responsible for activity on the account.
>
> ACTION: Written up. Overnight shifts suspended pending review.
>
> NOTE: No further investigation is required.

### Names I checked so I would not step on anyone

Already in use, so I did not reuse them: Jules, Mara, Ski, Cassian Whitlock, Amari, Holland, Wren Calder, Wren\*, Theo\*, Tanner\*, Pip\*, Gus\*, Dot\*, Benji\*, Ravi\*, Ottilie\*, June\*, Rafa\*, Kip\*, Rex\*, Ines\*, Dev\*, Porfiry (the help-desk idea), Hephaestus (the espresso machine), and the book / cameo list (Marcus Chen, Marcus Luminara, Polly, Senna, Bram, Kael, Nadia, Lyra, Izack Thorne, Mira, Jorren, Tovak, Aria, Sera, Clayborn, Dr. Sandforson, Dagan, Bryce). I also left the unnamed dean and professor unnamed.

Mrs. Okafor, Lena Brandt, Tomás Reyes, Walt, Imani Brooks, J. Park, Riley Cho, and Nate Briggs are new canon proposals for these two props. If Issac wants a different name for the night tech, swap both "Nate" and "Nate Briggs" together, including the fading first name on the log.

---

## What Graphy 2 should do with this

1. Apply the look fixes (hair colour and fringe, quieter jeans, no skateboard in her shipped default). Leave C17 and her job title alone.
2. Redraw the Name Log and the write-up from `posters_quiet.py` with the table above, then rebuild the two PNGs (and the contact sheet if you usually do).
3. In ART_DIRECTION §11.y and the Mara handoff notes, drop the book-Mara traits and the "cafe owner" wording.

Gamer Grok should wait for those redraws before putting the quiet pages or Mara v1 into the slice as final.
