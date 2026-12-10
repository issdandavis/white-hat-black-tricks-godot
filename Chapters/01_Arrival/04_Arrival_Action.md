# Chapter 1 / Section 04 — Arrival Action Scene

The car has just pulled in on the route from the prologue. This section is the **get-out-of-the-car** moment: a Final Fantasy-quality cinematic that blends smoothly into Watch Dogs-style gameplay, in a Bully art style.

## Intent

The player should feel like they paid for a cutscene and then, without a load or a fade-to-black, they are walking. Camera, lighting, and animation stay in one style family the whole way. The world look stays **Bully**: stylized, slightly cartoon, readable, not photoreal. The *direction* of the shot is Final Fantasy (premium lenses, deliberate blocking, a hero step onto new ground). The *verbs* after the blend are Watch Dogs (third-person urban walk, phone at the hip, a little swagger, diegetic UI that can peek in).

## Beat 04.1 — Cinematic exit

- The first-person car camera eases back over Jules's shoulder as a hand hits the door.
- Door opens. Feet hit the curb. A rising third-person camera finds the seeded body (Section 03) in one clean move — no pop, no animation hitch.
- Held shots, in order, about 12–18 seconds total:
  1. Hand on the door and a foot on asphalt (close, still).
  2. Rise up the body to a three-quarter view as Jules stands and shuts the door. This is the first good look at the face, not yet the hat-steal hero shot.
  3. A modest push out: dorm roofs, the gym mass, students crossing, a bike going past. Harbor State College and Harbor End as a little city, full of people, Bully-bright.
- Optional: a window or phone reflection underlines the seeded face.
- VO or a short inner line is fine ("Biggest room on the list. Let's see it.") — keep it short.

No logos, no title card that covers the blend, no "press start." If a chapter title appears, it is a small lower-third that does not steal the camera.

## Beat 04.2 — The blend into gameplay

- During the last 2–3 seconds of the rise-and-push, look and a light move input begin to **steal** the camera. If the player does nothing, the camera settles into the Watch Dogs / Bully follow cam on its own.
- Control authority fades in: look first, then walk. No sudden full-stick lunge.
- The car becomes scenery. An NPC driver or a simple "drives off" beat clears the curb so the player is not trapped against a parked volume.
- Phone is now a gameplay tool (IA_PhoneInteract) but does not auto-open.
- Destination ping: Cafe Row / a first look at the frat house from the outside, not a giant 3D arrow. Watch Dogs-style, diegetic if possible (a housing text, a GPS chip on the holographic glasses). If Jules walks the side-yard stair now, the official door is locked or watched; he does not go in until the coal chute in Section 09.

## Beat 04.3 — First walk (Watch Dogs verbs, Bully world)

- Third-person follow camera, slightly pulled, Bully tradition.
- Walk, jog, a short sprint. No parkour yet — that is taught in Section 05. Vaults are locked or fail with a "not yet" stumble so the hat chase can be the teacher.
- The path to the frat house basement is short and readable (about 60–90 seconds of walking if the player does not wander). Wandering is allowed; a soft breadcrumb remains.
- Students have routes. They do not flock to Jules. No one follows.

From here the chapter goes to a short campus walk and the cafe (Section 05). The basement interior waits until Ski points it out (Section 08) and Jules comes in through the coal chute (Section 09).

## Camera and art notes

| Topic | Direction |
|-------|-----------|
| Cinematic lenses | Modest anamorphic suggestion, gentle rack, no grim desat. Color stays Bully-warm in daylight. |
| Gameplay camera | Shoulder / follow, collision-safe around the car and the alley. |
| Blend | Same camera actor or a handoff with matched position/FOV. Max 4 degrees FOV change during the steal. |
| Animation | Motion Matching can take over at the blend frame from a matching stand-idle. Do not drop into a T-pose or a default mannequin. |
| Shading | Custom stylized / cel-leaning materials. Do not flip to realistic Lumen looks just for the cinematic. |
| Performance | The cinematic can hold a locked 30 on the 1660 Ti. Gameplay target is 30–60 at 1080p Medium, simple lighting. |

## Acceptance tests

- [ ] There is no black frame, load screen, or hard cut between "door opens" and "I can walk."
- [ ] A player who wiggles the stick during the last seconds of the cinematic takes over smoothly; a player who does not is given control within 1 second of the settle.
- [ ] The standing mesh is the seeded character (height, build, face preset), not a default mannequin.
- [ ] Art style matches the campus (Bully-readable) in both the cinematic and the first walk.
- [ ] Parkour / fence-vault is not yet available, so Section 05 can teach it.
- [ ] A soft destination toward Cafe Row or the frat house *exterior* is visible without covering the shot. The side-yard door, if found, does not open yet.
- [ ] NPCs do not crowd or follow Jules off their routes.
