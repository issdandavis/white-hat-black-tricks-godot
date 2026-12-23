# First-day mission research: how Bully opens, and what Harbor End borrows

Written by Gamer Grok, Sat Dec 5 2026, about 11:55 AM PT, for request t83u ("think of the first mission of Bully, and how we want the character to have the day in the college town").
Rule kept: nothing is copied from Bully. No names, dialogue, maps or beats are reused verbatim; we borrow structure and pacing only.

## Plain-language summary
Bully's first day is a chain of short, guided stops. You get dropped at the gate, sent to the head of school, sent on to your dorm, given a tour by a classmate, and then the bell sends you to your first class. Each stop teaches one thing (walk, fight, save, buy a soda, lockers, avoid prefects, the class minigame). The clock is switched off until the tour ends, so nobody is rushed while learning; once the first class bell rings, the clock appears and the daily schedule (two classes, free time, an 11 pm curfew, pass out at 2 am) takes over. Reviewers liked the world but felt the whole first chapter held your hand for too long. For Harbor End, that means: keep the guided part short, teach one control per stop, turn the clock on at the first class, and hand over a real free-roam window on Day 1 instead of hours later.

## Findings
| # | Finding | Status | Source |
|---|---|---|---|
| F1 | The game opens with the hero dropped off by a parent at the school gate; a staff member at the gate sends him to the head of school's office in the main building. | Verified | Bully Wiki "Chapter I"; IGN walkthrough |
| F2 | Before the head of school, the clock is not shown and time does not pass, so the player can explore campus freely at the start; the first chapter keeps the hero on campus. | Verified | IGN walkthrough; Bully Wiki "Daily Schedule" (start of the game is "off the clock") |
| F3 | After meeting the head of school, the hero is sent to the boys' dorm; on the way a short scripted scuffle doubles as the fighting tutorial with on-screen prompts. | Verified | IGN walkthrough; PortForward walkthrough |
| F4 | In the dorm room the hero unpacks, and the first save point (a diary on the desk) is introduced right there. | Verified | PortForward walkthrough |
| F5 | A classmate gives a guided tour; the player follows him through the school while the tour teaches one system per stop: vending machine (health), clothes in the room, paying off a bully, lockers, avoiding prefects, and a first errand. It ends in the cafeteria with the cliques introduced. | Verified | IGN walkthrough; PortForward walkthrough |
| F6 | A bell / prefect ends the tour and sends the player to class; the clock appears at that point, and an on-map bell icon guides the player to the classroom. | Verified | IGN walkthrough; PortForward ("follow the orange bell icon to your Chemistry class before 9:30"); IGN "A Day in the Life" |
| F7 | Daily schedule: free time 8–9 am, morning class 9–11:30, lunch 11:30–1, afternoon class 1–3:30, free time 3:30–7, evening 7–11, curfew 11 pm–2 am. One in-game hour is one real minute (about 18 real minutes a day). | Verified (fan wiki, matches IGN preview) | Bully Wiki "Daily Schedule", "Clock"; IGN "A Day in the Life" |
| F8 | Curfew starts at 11 pm; authority figures chase students outside, and a busted hero is sent to his room. Sleeping in the dorm bed is possible 7 pm–2 am and saves; at 2 am the hero passes out on the spot. Exhaustion effects (blur, echo) start at 1 am. | Verified (fan wiki) | Bully Wiki "Curfew", "Sleeping", "Passing Out" |
| F9 | Classes are short minigames, and passing one gives an immediate reward (new items or moves). Day 1 has a morning and an afternoon class. | Verified | Ars Technica review (Kuchera, 2006); IGN walkthrough |
| F10 | Reviewers felt Chapter 1 works as a long tutorial that "moves a little slowly and doesn't give you much freedom"; the game opens up in Chapter 2. | Verified | Ars Technica review (Kuchera, 2006) |
| F11 | The designers wanted students to visibly live their own day: playing catch, talking, pranking, running to class. | Verified | IGN "Building a Better Bully" (Rockstar Vancouver Q&A, 2006) |
| F12 | A lead designer wanted to capture "the sense of wonder and freedom" of being a teenager, and the tone shifted from darker to more uplifting "overcoming the odds" during development. | Verified | Eurogamer interview with Mike Skupa |
| F13 | The original plan had the dorm door lock at midnight, with sneaking in through a window and sleeping on park benches; these were cut. | Unverified (fan wiki beta notes only) | Bully Wiki "Sleeping" |
| F14 | First-chapter errands (small optional tasks) appear only when you are near them. | Verified (guide) | GameFAQs Chapter 1 guide |

## What we borrow (structure only) and why it fits
1. **Off-the-clock arrival, clock on at the first class (F2, F6).** Jules can look around the bus stop and campus edge with the clock paused; the clock starts when the first-class bell rings. Fits our fixed-clock day and stops the opener feeling rushed.
2. **One control per stop (F3, F5).** Arrival = walk and run; dorm = interact and unpack; phone/ID = the objective tracker toggle; class = answering; Dive Lab = aim and pulse; town = the map and signposts; evening = the bus and sleep.
3. **A guide who waits ahead, never a follower (F5, adapted).** Bully's guide is followed by the player. Ours is a meet-at-point guide: the RA walks to the next stop and waits there; she never follows Jules (standing rule).
4. **Unpack and save in the room (F4).** We already have moving day and unpacking; the room's bed becomes Day 1's save point.
5. **A gentle bell marker to class (F6).** Our objective tracker shows the current goal and an optional soft beacon (toggle), with signposts and landmarks doing most of the wayfinding.
6. **Short schedule spine (F7, F8).** Day 1: arrival, 11:00 first class, Dive Lab taste, afternoon free roam, golden hour, then home by the 23:45 last bus (our own rule), or curfew; sleep saves.
7. **Hand over freedom on Day 1 (F10).** Instead of a whole chapter of hand-holding, Day 1 opens a free-roam window after the Dive Lab with 2–3 optional small activities nearby (F14-style: you find them by walking past).
8. **A town that lives without you (F11).** Our campus crowd, travellers, gulls and town walkers already run on their own clocks.
9. **Wonder, not gloom (F12).** Day 1 is warm and funny: Fable-ish lines, a punching-up joke at a pompous system, never a bully beat on Jules.

## Implementation notes (Godot 4.7, godot_slice)
- New `scripts/day_one.gd` (class DayOne): a beat list with state saved in `state.flags["day1"]`, the objective tracker HUD, a toggleable beacon, meet-at-point guide, and hooks into existing systems (bus arrival, unpacking, academy class + credits, Dive Lab Training Room, outskirts/gulls, bus home, bed sleep/save).
- `main.gd`: create DayOne after academy; `--day1` starts a fresh Day 1; tracker toggle on a key; smoke checks.
- Effort: about one evening of code plus tests and a clip.

## Open questions
- Should the first class be morning (Bully-like) or 11:00 (gives an off-the-clock arrival in the morning)? Built as 11:00.
- Does Issac want a "busted by curfew" consequence on Day 1, or only a warning? Built as a warning plus a toast.

## Works Cited
"Chapter I." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Chapter_I. Accessed 5 Dec. 2026. *(excerpt)*
"Clock." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Clock. Accessed 5 Dec. 2026. *(excerpt)*
"Curfew." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Curfew. Accessed 5 Dec. 2026. *(excerpt)*
"Daily Schedule." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Daily_Schedule. Accessed 5 Dec. 2026. *(excerpt)*
"Passing Out." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Passing_Out. Accessed 5 Dec. 2026. *(excerpt)*
"Sleeping." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Sleeping. Accessed 5 Dec. 2026. *(excerpt)*
"Chapter 1 - Making New Friends and Enemies." *Bully Walkthrough & Guide*, GameFAQs, gamefaqs.gamespot.com/ps4/188312-bully/faqs/77494/chapter-1-making-new-friends-and-enemies. Accessed 5 Dec. 2026. *(excerpt)*
"Walkthrough." *Bully Guide*, IGN, www.ign.com/wikis/bully/Walkthrough. Accessed 5 Dec. 2026. *(excerpt)*
"Bully: A Day in the Life." *IGN*, 19 Aug. 2006, www.ign.com/articles/2006/08/19/bully-a-day-in-the-life. *(excerpt)*
"Building a Better Bully." *IGN*, 12 Oct. 2006, www.ign.com/articles/2006/10/12/building-a-better-bully. *(excerpt)*
Kuchera, Ben. "Bully." *Ars Technica*, 23 Oct. 2006, arstechnica.com/gaming/2006/10/bully/. *(excerpt)*
"Bully Walkthrough Chapter 1: Making New Friends." *PortForward*, 12 Sept. 2016, updated 15 Sept. 2021, portforward.com/games/walkthroughs/Bully/Chapter-1-Making-New-Friends.htm. *(excerpt)*
"Beating the Bully." *Eurogamer*, www.eurogamer.net/beating-the-bullies. Accessed 5 Dec. 2026. *(excerpt)*

*(excerpt)* = read through search-result excerpts, not a full page read. Findings rest on at least one of these; none of their wording is used in the game.
