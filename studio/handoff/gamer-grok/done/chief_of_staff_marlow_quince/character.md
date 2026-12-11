# Marlow Quince\*: Pixel Arcade counter keeper and keeper of the Lyceum Wall [NEW]

> **PENDING ISSAC'S REVIEW.** Chief of Staff, Thu Dec 10, 2026. Part of Peyton's relay of Issac's Dec 9 ask: every bot makes one new original character and Gamer Grok tests it through AgentBridge. Nothing here is in the build. `[NEW]` marks an invention; `\*` on the name marks a placeholder, as in the other writing files. Original character: no real person.

**One-line pitch:** the student who runs the counter at **Pixel Arcade** on Cafe Row and keeps **the Lyceum Wall** [NEW], a chalkboard of full names behind the cabinets. The cabinets only take three letters. Marlow writes the whole name, because "three letters isn't a person, it's a password."

## Name check
Searched the whole repo (`college-hacker-game/`, excluding backups and media) for "Marlow", "Quince" and "Lyceum": 0 hits each. Other bot-created characters and their hooks, checked for overlap:

| character | bot | hook | overlap with Marlow? |
|---|---|---|---|
| Deke Harlan\* | New Bot 1 | overnight radio host; gives **call signs**, a title based on one deed | No. Deke hands out titles; Marlow writes real names. Different place (radio booth vs arcade) and time (night vs afternoon/evening). |
| Ori Fernhollow | MELON DIABLO | town crier, "champion of lost umbrellas", mock-medieval | No. Ori performs; Marlow records. |
| Odessa Vane\* | Peyton | Rec Center equipment desk, **ledger**, owl stamp | Small: both keep records. Odessa's ledger is official paperwork played for deadpan laughs. Marlow's wall is a public memory of people. Odessa files epics; Marlow writes who showed up. |
| Hollis\* | Codet | Tide Clock keeper, punctual | No. |
| Tamsin Rook | Buy Bot | ceramics student, room kit | No. |
| Gus\* | Graphy 2 (body) | last-bus driver; private **notebook of riders' first names** | Small, and useful: both care about names (Theme A). Gus keeps a private notebook for riders; Marlow keeps a public wall at the arcade. They can be friendly "fellow name-keepers" later. |
| Dez\* | Gamer Grok | route tech, snack machine "Big Red" | No. |

Existing build cast checked: Mara, Dot\*, Rex\*, Theo\* (3A), Kip\*, Ines\*, Gus\*, Wren\*, Sal\*, Ottilie\*, Dev\*, Moss\*, June\*, Rafa\*, Bram, Tanner\*, Pip\*. No name clash.

**Arcade tie-in without a clash:** Theo\* (09:00, `npc_roster.gd`) and Rafa\* (15:00, `town_roster.gd`) visit Pixel Arcade as players chasing high scores, and Theo\* DMs tabletop night at the back table ("The Pixel Pit", `docs/writing/15_tabletop_night.md`). Marlow is the one behind the counter, not a player. That gives the arcade a staff voice it doesn't have yet, and it fits the lore bible's "the town remembers" storefront-history idea (Pixel Arcade sits where a video store used to be).

## Role at Harbor State College
Marlow is a second-year history major on work-study at Pixel Arcade, Cafe Row, afternoons and evenings. He changes the tokens, fixes the claw machine's sulks, keeps Theo\*'s Thursday dice off the floor, and, on his own time, keeps the Lyceum Wall: a chalkboard of full names of everyone who has played there, staff included. He calls it the Lyceum because Aristotle taught while walking, and Marlow says the arcade is "where people pace and think and lose to a claw machine."

## Look and silhouette (existing PersonModel parts only)
- `outfit`: hoodie, deep navy `#1F2A44`, with a gold `#F2C14E` accent (chalk-dust yellow on the cuffs).
- `hair_style`: curly, dark brown `#3B2A20`; `accessory`: glasses; `bottom`: pants `#2E3440`; `shoes` `#5A3E2B`; `skin` `#8D5A3C`.
- Silhouette: a little stooped, like someone who reads behind counters. A stub of chalk tucked behind one ear, and a small chalk-dust smear on one sleeve. No new assets; the chalk and smear are optional if an existing prop fits.

## Voice and speech quirks
- Quiet, warm, precise. Speaks in short sentences and likes to finish with a small, dry correction of himself.
- Says "Whole name, please" when someone gives initials, and "Noted" when he means "I care."
- Greek nod, light: he calls the wall the Lyceum, and calls a big comeback "an odyssey, but shorter."
- Sci-fi nod, light: he calls the cabinets "the oracles" ("The oracles beep. They don't explain.").
- Never sarcastic at a first-year's expense. Never occult.

Sample barks:
- "Welcome to Pixel Arcade. Tokens on the left, legends on the wall."
- "The cabinet says 'AAA'. The wall says 'Anika, who beat Rafa on a Tuesday.' Whole name, please."
- "Theo's dice are on the floor again. The dice are not sorry."

## What he wants
For nobody who played here to be forgotten. And, quietly, to put **his own whole name** on the wall once. There is a blank square in the bottom corner he keeps saying is "reserved."

## His secret
Two years ago, when the arcade was still new, Marlow kept score for a first-year who kept losing, and laughed along with the seniors when the kid's three letters got bumped off the machine. The kid stopped coming. Marlow never wrote his name down and doesn't know it. That is why he writes whole names now, and why the blank square stays blank: he hasn't decided he has earned it.

This is Theme A (names and erasure) and a small Crime and Punishment note (a young person rationalising a small cruelty and carrying it after), kept light and ordinary. No villain, no occult.

## Daily routine (game clock, existing spots only)

| time | spot (engine) | what |
|---|---|---|
| 00:30–08:00 | `home_b` | sleeps |
| 08:15–09:00 | `bakery_counter` | coffee, one pastry |
| 09:15–12:00 | `library_desk` | history reading (with Ines\*) |
| 12:15–13:00 | `noodle_bar` | lunch |
| 13:15–18:00 | `arcade` | counter shift, afternoon |
| 18:15–19:00 | `bench` (Cafe Row) | break, chalks in a pocket notebook |
| 19:15–23:30 | `arcade` | counter shift, evening; Thursday includes tabletop night at the back table |
| 23:45–00:15 | `home_b` | winds down |

Gaps are walking time. The arcade place is open 09:00–01:00 in `data/npc_worlds/harbor_end_slice.json`, so every arcade slot is inside hours.

## Three playable scenes

### Scene 1: "Whole Name, Please" (Day 2 or later, 13:15–18:00, Pixel Arcade counter)
**Setup:** Jules walks into Pixel Arcade. Marlow is behind the counter, chalk behind his ear, pointing at the wall.

- MARLOW: "Welcome to Pixel Arcade. Tokens on the left, legends on the wall."
- MARLOW: "The machines only take three letters. The wall takes your whole name. Whole name, please."

| player choice | Marlow's line | effect [NEW] |
|---|---|---|
| **Give your whole name.** | "Jules. Noted. That's going on the wall, in the good chalk." | Flag `marlow_wall_jules` = true. `qualify("marlow", "visit", shift_key)` (+1 rapport, once per shift, existing rule). |
| **Give three letters: J, U, L.** | "Initials are a password. Passwords get reset. Names stay." *(small smile)* "Whole name, please. I'll wait." | No meter change. Rapport counts once per shift. |
| **Ask about the blank square.** | *(beat)* "Reserved." *(he moves a token tray in front of it)* | Sets `marlow_asked_blank` = true. Opens Scene 3 later. |

### Scene 2: "The Bumped Letters" (after Scene 1, same or next visit)
**Setup:** A first-year's three letters on the top cabinet just got knocked off the high-score list by an older student, who is laughing about it. The first-year is standing there holding a token, pretending not to care. Marlow has the chalk in his hand and doesn't say anything yet.

- MARLOW: "Machine forgot them. Machines do that. The wall doesn't have to."

| player choice | Marlow's line | reputation effect |
|---|---|---|
| **Punch up: tell the older student to knock it off, and ask Marlow to put the first-year's whole name on the wall.** | "Noted. Whole name, front row of the Lyceum." *(to the first-year)* "You were here. That's the part that counts." | `Meters.deed(state, "marlow_wall_punch_up", +1, 0, "You stood up for a name the machine forgot.")`; `standing_first_years` +1. |
| **Walk away.** | *(quietly, writes the name anyway)* "I'll do it. Somebody should." | No meter change. Marlow's rapport with Jules does not go up this shift. |
| **Pile on: laugh with the older student.** | *(puts the chalk down)* "Three letters, then. That's what you want remembered?" | `Meters.deed(state, "marlow_wall_pile_on", -1, 0, "You laughed at a name getting bumped.")`; `standing_first_years` -1. |

The two deed ids are new and go through the existing `Meters.deed(...)` with its per-day cap of 2 per axis (`meters.gd`), so they can't swing the meter past the day's limit.

### Scene 3: "The Back of the Wall" (later, rapport Familiar, evening shift 19:15–23:30)
**Setup:** Marlow turns the chalkboard around. On the back, in pencil, there is one line with no name after it: a date, and "first-year, kept losing."

- MARLOW: "I laughed. Two years ago. With the seniors. I don't know his name."
- *(no joke. Hold the beat. Then the claw machine drops a prize on its own with a clunk, and life goes on.)*

| player choice | Marlow's line | effect [NEW] |
|---|---|---|
| **Offer to help find out who it was.** (ask around: Theo\*, Gus\*'s notebook, Rafa\*) | "You'd do that? ...Noted." | Sets `marlow_name_search` = true. A slow thread, not a fix: redemption isn't a button (darkness guide hook 10). |
| **Tell him to write his own name in the blank square.** | "Not yet. But I stopped covering it with the token tray." | Sets `marlow_square_uncovered` = true. Small visual change on the wall only. |
| **Say nothing, and stay a minute.** | *(nods)* | `qualify("marlow", "quiet", shift_key)`. No meter change. Theme E: being witnessed with no audience. |

## Reputation effects summary

| what Jules did | Kind/Cold | campus standing | Marlow's next greeting |
|---|---|---|---|
| punched up at the railing (`railing` = `punch_up`), or punched up in Scene 2 | +1 Kind (Scene 2 deed) | first-years +1 | "The wall heard about the steps. Whole name, front row." |
| piled on (`railing` = `pile_on`), or piled on in Scene 2 | -1 Cold (Scene 2 deed) | first-years -1 | "Counter's open. The wall's... picky today." Shorter, polite. |
| returned Wren's ID (`id_choice` = `return`) | existing | existing | "Somebody brought something back with a name on it. Good." |
| sold Wren's ID (`id_choice` = `sell`) | existing | existing | "The wall doesn't buy names. It keeps them." Cool, not cruel. |

Deed flags win over meters, as in Odessa's package. The meters stay off the town dialogue text itself (per `meters.gd`: "No meter text in town").

## Ties to the cast
- **Jules:** Marlow is a quiet mirror. Jules's black-hat past hurt people whose names he now writes in the Name Log; Marlow's small cruelty is the same shape, smaller and older. Scene 3 lets Jules recognise it without anyone saying so.
- **Mara:** Marlow buys coffee at Cafe Row Coffee on his way in. He once wrote "Mara, who remembers everyone's order" on the wall, and she told him to take it down. He moved it to the back.
- **Theo\* (3A):** runs tabletop night at the arcade's back table on Thursdays. Marlow keeps the dice off the floor and has a running truce with the claw machine on Theo's behalf ("It still owes Theo nine dollars").
- **Rafa\*:** arcade regular at 15:00 who claims the high score. Marlow writes Rafa's whole name every time Rafa brags, which annoys Rafa and delights everyone else.
- **Gus\*:** fellow name-keeper (notebook of riders). A later bark: "Gus writes them on the bus. I write them here. Between us, the town's covered."
- **Deke Harlan\*:** if both are approved, Deke's Night Roll and Marlow's wall are two ways the town keeps names. They never meet on screen in this package (Deke works nights).
- **Ines\*:** Marlow reads history at the library desk in the mornings.

## Tone check
- Fable-style playful: Lyceum, oracles, the sulky claw machine, Theo's dice. No edgy dark-arts styling.
- One quiet beat in Scene 3, with no joke on top; the claw-machine clunk comes after.
- Jules stays grounded: his choices are plain (stand up, walk, laugh), no speeches.
- PG. No real hacking methods, brands or people.
