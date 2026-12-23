# In-game computer transitions: research for White Hat, Black Tricks

Codet, Dec 17 2026. Request from Issac (t36u): "look up gta 4 5 6 computers and other games where you get to access a pc so you can get the transition logic."
Ideas only. No game assets or code were copied.

**How to read this.** Every source link below was fetched on Dec 17 2026. GTA Wiki (Fandom) refused fetches (403), so GTA facts come from
other wikis, guides and forums. Where a source only covers part of a flow, the rest is marked **(observed pattern, not sourced)**:
it is how these games are generally known to behave, but no fetched page states it. **No source gave transition timings in seconds**,
so the timings in the recommendation are design choices, not measurements.

## Sources
| # | Source | Used for |
|---|---|---|
| S1 | https://gtaguide.net/gta4/walkthrough/story-missions/logging-on/ | GTA IV: approach a computer, interact key, mouse on screen, Esc several times to exit |
| S2 | https://www.grandtheftwiki.com/TW%40 | GTA IV: TW@ internet cafés, $1 per use |
| S3 | https://vandal.elespanol.com/en/grand-theft-auto-iv/gta-4-in-game-websites.html | GTA IV: web only on computers, not phones |
| S4 | https://gtaforums.com/topic/602513-accessing-a-computer/ | GTA V: home PCs, phone internet goes full screen, same web UI on every device |
| S5 | https://forum.cfx.re/t/code-snippet-detailed-hacking-animation/897030 | GTA Online heist laptop: enter / loop / exit animation phases |
| S6 | https://www.thegamer.com/gta-6-dev-explains-why-internet-removed/ | GTA VI: no browsable internet, apps instead (Rockstar interview) |
| S7 | https://www.eurogamer.net/all-phone-apps-social-media-gta-6 | GTA VI: phone apps and social media |
| S8 | https://vicedex.app/gta-6-fact-check/ | GTA VI: release facts (Nov 19 2026, consoles) |
| S9 | https://medium.com/did-you-know-the-journal-blog/the-best-video-game-ux-of-2017-part-2-be2f10e28ac7 | Prey 2017: click directly on screens, world does not pause |
| S10 | https://www.ign.com/wikis/cyberpunk-2077/How_to_Find_and_Use_Access_Points | Cyberpunk 2077: jack in at an access point, Breach Protocol screen |
| S11 | https://primagames.com/eguides/deus-ex-mankind-divided-eguide/gameplay/hacking | Deus Ex: time does not stop while hacking, guards can spot you |
| S12 | https://www.ign.com/wikis/deus-ex-human-revolution/Hacking | Deus Ex: hacking minigame, detection |
| S13 | https://primagames.com/eguides/watch-dogs-2-eguide/training/part-1-navigation-and-driving/smartphone | Watch Dogs 2: phone as the hub for apps |
| S14 | https://www.eurogamer.net/hypnospace-outlaw-review-resurrecting-a-forgotten-internet-warts-and-all | Hypnospace Outlaw: whole game is a desktop OS |
| S15 | https://www.eurogamer.net/emily-is-away-too-review | Emily is Away Too: faux desktop |
| S16 | https://www.dualshockers.com/emily-is-away-too-review-pc-new-indie/ | Emily is Away (full screen) vs Too (a window on a desktop) |
| S17 | https://arstechnica.com/gaming/2016/06/duskers-is-spooky-space-exploration-with-a-command-console/ | Duskers: typed console, real-time danger alerts on screen |
| S18 | https://www.thegamer.com/the-sims-4-computer-whiz-aspiration-guide/ | The Sims 4: interact with a computer, pick an activity |
| S19 | https://www.gamespot.com/articles/half-life-alyx-accessibility-options-full-guide/1100-6475045/ | VR comfort: blink teleport with a brief fade |
| S20 | https://vrmotionsickness.net/games/half-life-alyx/ | VR comfort: snap turn, vignette |

## Comparison
| Game | Trigger | Character | Camera move | UI takeover | Input / cursor | World / interrupts | Exit |
|---|---|---|---|---|---|---|---|
| GTA IV (TW@ cafés, Eyefind) | Walk near a computer, press E / LB / L1 (S1). Costs $1 (S2). Web is computer-only (S3). | Uses the computer **(observed pattern: seated at café desks, not sourced)** | Swings to a view of the monitor **(observed pattern, not sourced)** | Diegetic: the desktop is on the in-world monitor **(observed pattern, not sourced)** | On-screen mouse cursor, click icons (S1) | Not stated | Esc / B / Circle "several times" backs out, then leaves (S1) |
| GTA V (home PCs, laptops, phone) | Interact at a home computer, e.g. in Jimmy's room when he is out (S4) | Not stated | Not stated | Full-screen overlay: "the phone internet goes full screen when opened"; the web looks the same on phone, laptop or PC (S4) | Mouse / controller cursor **(observed pattern)** | Not stated | Back out **(observed pattern)** |
| GTA Online heists (hacking laptop) | Mission interaction | Three animation phases: enter, loop, exit (S5) | Not stated | Minigame overlay **(observed pattern)** | Keys | Not stated | Exit animation (S5) |
| GTA VI | Not confirmed for computers | - | - | - | - | - | - |
| Prey 2017 | Look at the screen and click: "simply clicking while you're looking at the screen will press buttons the screen itself" (S9) | None, stay standing (first person) | None needed: you walk up and use it | Diegetic, on the in-world screen (S9) | Direct click on screen buttons (S9) | "the world doesn't pause when you're interacting with computers"; enemies can be around (S9) | Look away / back off |
| Cyberpunk 2077 | Approach an access point (laptop, wall console), "jack in" if Intelligence is high enough (S10) | Plug in **(observed pattern)** | Not stated | Full-screen Breach Protocol minigame (S10) | Grid cursor | Not stated | Leave the minigame |
| Deus Ex (HR / MD) | Interact with a terminal or laptop (S11) | Standing at the terminal | Cut to the hacking view **(observed pattern)** | Full-screen node minigame (S11, S12) | Cursor on nodes | "Time doesn't stop when you're going after a network. Patrolling guards may spot your character" (S11) | Finish or abort |
| Alien: Isolation | Interact with terminals (a walkthrough lists terminals used to hack doors and read logs; not a transition source) | - | - | - | - | - | - |
| Watch Dogs 2 | Phone button | Holds phone up **(observed pattern)** | None: the phone is held in the world | Diegetic phone screen (S13 lists its apps) | Phone navigation | Real time **(observed pattern)** | Put the phone away |
| The Sims 4 | Click a computer, choose an activity such as "practice programming" (S18) | Sim walks over and sits **(observed pattern, not sourced)** | Free camera | No takeover: the Sim uses it on screen | None | Running (simulation) | Sim stands when done or cancelled |
| Emily is Away / Too | Starts at the desktop | - | - | Whole game is the PC: first game full screen, Too "runs like an application, that sits on your actual desktop" (S16) | Mouse, typing | N/A | Close |
| Hypnospace Outlaw | Starts at the desktop | - | - | Whole game is the HypnOS desktop (S14) | Mouse cursor | N/A | Close |
| Duskers | Starts at the console | - | - | Typed bash-like console (S17) | Keyboard | Real time; alerts such as "DOOR 22 IS BEING ATTACKED" appear on the console while you work (S17) | - |
| Fallout terminals | Interact **(observed pattern)** | - | - | Terminal text UI and hacking minigame (only the OS lore was fetched: https://fallout.wiki/wiki/RobCo_Industries_Termlink) | - | - | - |
| Half-Life: Alyx (VR) | Physical | Hands | Never move the player's view for them: blink teleport uses "a brief screen fade" (S19); snap turning and vignette for comfort (S20) | World-space | Hands / controllers | Running | - |
| Bully, Mafia, Sleeping Dogs, Hitman, Persona, Firewatch, Stardew Valley, Job Simulator | No usable source found in this lean pass (results were shops, unrelated pages, or Fandom pages that returned 403) | | | | | | |

**GTA VI.** Confirmed by Rockstar in an interview reported by TheGamer (S6): GTA VI has no browsable in-game internet.
"It didn't feel necessary for us," said head of development Rob Nelson; they leaned into apps instead. Eurogamer (S7) lists the
phone apps (WhatUp, Snapmatic, BuckMe and others). Nothing fetched describes a desk computer or its sit-down transition in GTA VI,
so none is claimed here. Any claim about GTA VI PC transitions would be a rumor.

## Takeaways
1. **Two families.** Immersive sims (Prey, Deus Ex) keep the UI on the real screen and keep the world running, so danger stays possible (S9, S11).
   GTA-style use goes to a clean full-screen view, and in GTA V the same full-screen UI is used from phone, laptop or PC (S4).
2. **Proximity plus a prompt.** GTA IV: go near a computer, then press the interact key (S1).
3. **Exit is layered.** Esc first leaves the inner view, then leaves the computer; GTA IV needs Esc "several times" (S1).
4. **Character phases are visible.** GTA Online's laptop hack has enter, loop and exit animations (S5). Other players can see a character using a device.
5. **Interrupts come from the world.** Deus Ex guards can spot you while hacking (S11). Duskers puts danger alerts right on the console (S17).
6. **Direct use is satisfying.** Prey lets you click buttons on the screen itself (S9).
7. **VR never moves the view for the player.** Use a fade or snap instead (S19, S20).

## Recommended transition for White Hat, Black Tricks
Default timings (design choices; no source measured them): prompt within 2.2 m; sit 0.8 s; camera lerp to the seated view 0.55 s
(runs with the sit); dolly in to the screen 0.45 s; interrupt pull-back to the glance view 0.35 s; exit dolly back 0.4 s; stand 0.7 s;
VR fade 0.25 s. Enter is about 1.8 s, exit about 1.1 s.

**Third person (default)**
1. IDLE -> APPROACH: within 2.2 m the station shows the prompt "E  Use PC", like GTA IV (S1). If an agent sits there, the prompt says the PC is in use.
2. Press E -> SITTING: the seat is reserved now, so nobody else can take it. The game plays the sit animation (signal sit_pose_requested).
   The camera lerps from the walking camera to a seated over-the-shoulder view (1.25 m back), then dollies in to the screen (0.62 m).
3. FOCUSED: diegetic on the monitor by default (Prey style, S9); F11 switches to fullscreen (GTA V style, S4). The mouse cursor is shown
   and keys go to the IDE. The world keeps running; nothing is paused.
4. Interrupt (interrupt(reason), e.g. an NPC walks up): the camera pulls back to the seated glance view, the IDE stops taking input,
   and the character stays seated and turns to look (SEATED_GLANCE). resume() goes back to the screen. A danger reason such as
   "danger", "alarm" or "caught" stands the character up and exits. interrupt(reason, true) forces an exit.
5. STANDING: Esc leaves fullscreen first, then exits (layered, S1). The camera dollies back, then returns to the walking view while the
   stand animation plays (signal stand_pose_requested). The seat frees when standing ends.
6. Accessibility: skip / instant mode jumps straight to FOCUSED and back, with no camera motion.

**First person.** The same states. The seated view is at seated eye height and the dolly leans in to the screen. No body is shown
unless the game has one; the sit and stand signals still fire so NPCs see the pose.

**VR.** No camera lerp, because moving the view causes motion sickness (S19). SITTING fades to black over 0.25 s, the IDE panels are
placed in front of the seated player (vr_panels_place_requested), then it fades back in. Esc or the menu fades out, hides the panels
and returns control. An interrupt fades out of focus and hides the panels; the player stays at the desk.

**AI agents as players.** An agent's sit through the API or MCP reserves the seat at once, as before, so its IDE calls keep working
straight away. The station then runs the same APPROACH -> SITTING -> FOCUSED states with the same timings, and emits
sit_pose_requested, transition_state_changed and focus_entered, so the game can walk the character to the chair (the game owns
pathfinding), play the sit animation and show the screen lighting up for other players and NPCs. stand runs STANDING with
stand_pose_requested. No human input is needed. An agent is made to glance or leave only by game logic, never by a key.
