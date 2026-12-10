# Chapter 1 / Section 05 — Cafe, Campus, and the Hat Chase

This section starts after the Arrival Action walk (Section 04). Jules may have seen the frat house from outside, but he has not been inside the basement yet. He goes to Mara's cafe on Cafe Row, then moves across the campus. A "random" mission fires: a first-year on a skateboard steals the hat, the camera shows Jules's face, and a chase teaches parkour.

## Cast

- **Jules** — seeded appearance. Wearing a hat from the arrival (a simple college cap is fine).
- **Mara** — cafe regular at the Cafe Row cafe counter (from the design doc); her bus directions come later that week. Scripted or Familiar tier only in this chapter. She does not leave her shift or follow Jules.
- **Ski** — college first-year, 18 or older, skateboard, a little too fast on the quad. Default recruitable tour guide (`ACHTourGuideNPC`). Not a minor.

## Beat 05.1 — Cafe visit

- Jules enters Mara's cafe on Cafe Row. This is a short, authored visit, not a date and not a shop sim.
- Mara takes an order or a "you look new" line. Tone here is a morality seed (decent, dismissive, or pushy) that the Habits system can remember later.
- Jules can sit for a moment. A window or the door frames the quad so the next walk is invited.
- When Jules leaves, Mara stays at the counter. No "follow them off shift" action exists.

### Acceptance tests

- [ ] The visit can be completed in under two minutes, or lingered on without breaking later triggers.
- [ ] Mara never leaves the cafe to pursue Jules.
- [ ] A tone choice is recorded, even if Adaptive behavior is stubbed.

## Beat 05.2 — Crossing the campus (Assassin's Creed-style traversal)

- Out on the quad and the paths between dorms, the gym, and the union, movement opens up a little: jog, short sprint, curb hops, authored ledges.
- The feel is Assassin's Creed *traversal* — reading a route, vaulting what is in the way — on a compact college town, not a climb-every-building sandbox. Most facades stay blocked. Parkour *training* is still held for the chase.
- Students fill the paths. Bikes and one or two boards go by as foreshadowing.
- After a short authored wander (or a breadcrumb toward housing / a bulletin board / the rec room), the random mission is allowed to fire.

### Acceptance tests

- [ ] The campus reads as large and full, even if the playable block is one World Partitioned corner.
- [ ] Full fence-vault and chase parkour are still gated until Beat 05.3.
- [ ] The trigger volume for the hat steal only arms after the cafe visit has completed.

## Beat 05.3 — The hat is stolen (face shot)

- Ski rolls past on a skateboard and snatches Jules's hat.
- The camera **swings to Jules's face** — the seeded face, the hero reaction, mid-lose-the-hat. This is the debut close-up promised in Section 03.
- Gameplay is not yet frozen. A beat of readable reaction, then a prompt or an auto-nudge: run.

### Acceptance tests

- [ ] The face shot uses the seeded mesh, clearly lit, held long enough to read (~1.2–1.8s) without stealing the whole chase.
- [ ] The hat is a visible attached item that leaves Jules's head and stays on Ski or in Ski's hand during the run.
- [ ] The chase cannot start before the cafe visit.

## Beat 05.4 — Chase, then first-person fence cutscene

- Jules runs after Ski. This is the parkour intro in gameplay: sprint, slide or shimmy past students, a low vault if one is in the path.
- When Jules closes to the service-alley fence (the same kind of gap previewed by the cyberspace router), a **cutscene takes over**:
  1. Jules sees it happening — Ski will clear the fence, the hat is still in play.
  2. Jules runs.
  3. The camera **pushes into first person** as Jules takes the fence. The player is in Jules's eyes for the jump.
- The first-person run-up is short (about 2 seconds) and locked to the approach line, 2.4 m from the fence when the first prompt appears.

### Acceptance tests

- [ ] If the player is slow, Ski waits on a hidden rail just enough that the fence beat still happens (fail-forward, no missed-trigger soft lock).
- [ ] The camera transition into first person is a push, not a cut to black.
- [ ] The first-person hands and the fence rail are in frame before the QTE starts.

## Beat 05.5 — Fence QTE (X / Y / B)

Implemented by `UCHQTESequenceComponent::LoadHatChaseFenceSequence()`. Input context `IMC_QTE` replaces on-foot move/look for the duration. Prompts are Xbox face buttons **X, Y, B** (not A, so the south button can stay jump/confirm elsewhere).

Keyboard: **Q / E / F**. PlayStation: **Square / Triangle / Circle**. Nintendo: **Y / X / A**.

Between steps there is a 0.18 s gap. A press in the last 0.08 s of a gap is buffered as an early Good for the next step. A wrong button inside a window is a miss for that step. The sequence always finishes; there is no game-over.

### Prompt 1 — Forward jump (X)

| | |
|--|--|
| Button | X / Square / Q |
| Label | JUMP |
| When it appears | Lead foot plants on the approach line, ~2.4 m from the fence |
| Total window | **0.50 s** |
| Perfect inner | **0.26 s**, centered |
| Early buffer | 0.08 s |
| On hit | First-person jump launches clean toward the rail |
| On miss or wrong button | A stumble-jump still leaves the ground, lower and slower. Prompt 2's window shrinks by **0.08 s**. |

### Prompt 2 — Fence vault (Y)

| | |
|--|--|
| Button | Y / Triangle / E |
| Label | VAULT |
| When it appears | Jump apex, hands reaching the rail |
| Total window | **0.42 s** (0.34 s if Prompt 1 was missed) |
| Perfect inner | **0.22 s**, centered |
| Early buffer | 0.08 s |
| On hit | Clean vault, camera stays first person through the hands |
| On miss or wrong button | Jules hangs and rolls over, lands a beat later. Prompt 3's window shrinks by **0.06 s**. |

### Prompt 3 — Board kick (B)

| | |
|--|--|
| Button | B / Circle / F |
| Label | KICK |
| When it appears | On landing. Ski is 1.5–2 m ahead, board under the back foot |
| Total window | **0.35 s** (0.29 s if Prompt 2 was missed) |
| Perfect inner | **0.19 s**, centered |
| Early buffer | 0.08 s |
| On hit | Jules kicks the board up from under Ski. The board slides to Jules's side. Jules gets the hat back and **keeps the board**. |
| On miss or wrong button | Jules still recovers the hat (a short tackle or grab — story continues). The board stays with Ski unless a later talk shares it. Ski is recruitable either way, but saltier if the board was taken, and a little smug if it was not. |

### QTE acceptance tests

- [ ] All three prompts can be hit in one take; a "full success" sets `WasFullSuccess()` true and grants hat + board.
- [ ] Missing X still plays a jump and still offers Y. Missing Y still lands and still offers B. Missing B still returns the hat.
- [ ] Wrong-button presses resolve as `WrongButton`, not as a freeze.
- [ ] Late presses after a window closes do not consume the next window unless they fall inside that step's 0.08 s buffer.
- [ ] On a 1660 Ti at 1080p Medium, windows are frame-stable (authored in seconds, not frames).
- [ ] A, Space, and click do not accidentally clear a prompt unless remapped.

## Beat 05.6 — Hat back, board, recruit

- After the kick (or the fallback grab), first person eases back to the third-person follow cam.
- Jules has the hat. On a successful B, the board is at Jules's side and can be kept as a traversal unlock (a later short skate verb, or just a carried prop in Chapter 1).
- Ski sits up, winded, not destroyed. This is a check, not a humiliation.
- A short talk: Jules can **recruit Ski as a campus tour guide**. Optional. `ACHTourGuideNPC::TryRecruit()` succeeds only after the chase has resolved and the hat is back.
- If recruited, Ski will lead authored campus tours **when asked**. Ski never seeks, follows, or stalks Jules. After a tour, Ski returns to a hangout (quad rails, rec-room steps) and waits. This is the Habits rule, same as Mara.
- If Jules declines, Ski still hangs out on the quad and can be recruited later in the chapter.
- Either way, Ski says he has **another board**. That line is the handoff into the campus-tour cutscene (Section 08), which still happens as a story beat even if the formal recruit is later.

### Acceptance tests

- [ ] Hat is back on Jules's head (or in inventory and wearable) after every outcome.
- [ ] Board ownership matches the B-prompt result.
- [ ] Recruit is optional and can be done immediately or later, as long as the chase has resolved.
- [ ] A recruited Ski does not follow Jules off a tour. There is no "come with me everywhere" stealth follow.
- [ ] Ski's schedule and hangouts remain valid if Jules never comes back.
- [ ] The "I have another board" line always plays after the chase and queues Section 08.
