# Cafe Loop Spec — Cafe Row Coffee, Rook's gig, and the next home event (Dec 12, 2026)

**From:** Peyton (design side) · **For:** Gamer Grok · **Asked by:** Issac ("Help gamer out on his work so he is not lonely")
**Status:** proposal only. Nothing under `godot_slice/` was touched. Everything here is additive: keep what already works and add to it.

## 0. Where the loop is right now (read from the build, 2:31 AM PT)

`godot_slice/docs/loop_status.md` and the six `renders/loop/` stills show the loop already built end to end:

| Step | Built as |
|---|---|
| Leave the dorm | 3A stairs to Front St, walk or [Q] skate |
| Cafe as a separate interior | `Interiors` + `cafe_row_coffee.tscn`, door at (15, 0, -3.3), open 06:00–23:00 |
| Order and sit | Mara's latte **$4**: Energy **+35**, Fun **+2**, `flags.fatigue = false`; Jules sits at the window table |
| Gig | **Rook\***, the window-table regular: $20 to fix Pixel Arcade's router; pick the blinking amber cable |
| Pawnshop (Gamer's addition) | Vic\* sells a used laptop for $30 |
| Home event | Theo\* (3A) with leftover pizza: Social +6; slice Hunger +25, Fun +3 |
| Surf | [L] laptop opens HarborNet; loop done |

So this spec doesn't redesign the loop. It fills in the parts that are still thin: menu depth, banter, a real Tap for the gig, lived-in customers, and a second home event that points at the next adventure. It also flags one mismatch with Issac's brief (section 4).

**Existing names and numbers this spec keeps:** Mara (barista, `data/npcs/mara.json`), Rook\* (regular, placeholder name), Theo\* (3A), Vic\* (pawn). Needs are 0–100. Fatigue is the boolean `flags.fatigue`, which slows sprinting to x0.85 and is cleared by coffee (`FreeLoop.drink`) or sleep (`Needs.slept`). Loop state lives in `flags.loop`. Saves stay v4.

## 1. Coffee shop interior layout

The room is 12 × 10 m, 3.4 m high, room-local, with the street door on +Z and the counter at -Z, which matches `cafe_interior.gd`. The anchors already in the script stay as they are: `spawn` (0, 0.1, 3.4), `exit_door` (0, 0, 4.6), `counter_front` (0, 0, -2.2), `seat` (2.6, 0.05, 0.9), `regular_pos` (1.1, 0.05, 0.9).

| Zone | Position (local) | Interact |
|---|---|---|
| Counter, till, espresso machine | counter at z -3.2, Mara behind at (0.3, 0, -4.1) | `counter_front`: [E] order (opens the menu once the menu exists) |
| Menu board | wall, (-3.4, 2.0, -4.85) | [E] read menu (optional) |
| Tip jar | counter top, (1.2, 1.1, -3.0) | [E] leave $1: Kind +0 is fine, just a line from Mara |
| Window table (Jules + Rook\*) | (1.85, 0, 0.9) | `seat`: sit; while seated, [E] talk to Rook\* |
| Left tables, two | (-3.6, 0, 0.6), (-3.6, 0, 2.8) | Sit spots for ambient customers; Jules can sit too |
| Big window | right wall, x 6 | View onto Cafe Row (outside keeps running) |
| Pastry case | counter right end, (2.2, 0.6, -3.2) | Shows "Mara's mystery muffin" |
| Community board | left wall, (-5.9, 1.7, -1.0) | [E] read flyers: gig teasers, lost-cat poster, band flyer (idle fun) |
| Condiment station | (-1.0, 0.9, -2.8) or by the door | [E] stir: tiny joke line |
| Street door / exit | (0, 0, 4.6), sign "EXIT · Cafe Row" | [E] back out to the same street spot |

Keep the path from spawn to counter to seat to exit clear of furniture, so the scripted walk no longer needs collision off.

## 2. People and banter (PG-13)

**Mara** (barista, bossy and teasing, bets lattes on everything):
- Greeting, tired Jules: "Look who's alive. Barely. Counter's this way."
- Order: "Latte. Extra shot, because I can see your face. Sit."
- Broke: "On the house. You look like a phone at 2%."
- Drip: "Drip coffee. For people who like their coffee honest and a little sad."
- Muffin: "Mystery muffin. Don't ask. It's good. Probably."
- Tip: "Oh, a tipper. Careful, I'll start expecting things."
- Idle: "Rook's been at that table since eight. I think he lives there now."
- Idle: "Bet you a latte you can't finish that essay by Friday."

**Rook\*** (regular, dry, always at the window table, knows everybody's business):
- Offer: "You're the CampusOS kid, right? Pixel Arcade's router keeps dropping. Twenty bucks if you fix it."
- Decline: "No stress. I'll be here. I'm always here. That's kind of the problem."
- Accept: "Legend. Pixel Arcade, across the street. Router box by the door. It's always the cable. Always."
- After: "Arcade's back. Twelve kids owe you their Saturday."
- Idle: "The muffin changes flavor every week. Mara says it's 'seasonal'. I say it's whatever's left."
- Idle: "Don't sit in that chair. That's the chair. You'll see."

**Ambient customers** (greybox people, no schedules needed yet):
- **Study pair** at the left front table: "If I read one more page about mitosis I'm going to divide." / "That's meiosis." / "See? Already happening."
- **Skater** with a board by the door: "Cafe Row's got the best curb. Don't tell the plaza."
- **Retired regular** with a newspaper: "Back in my day the Wi-Fi was a newspaper."

## 3. Menu

| Item | Price | Effect | Clears fatigue | Minutes |
|---|---|---|---|---|
| Latte (built) | $4 | Energy +35, Fun +2 | yes | 5 |
| Drip coffee | $3 | Energy +22, Fun +1 | yes | 4 |
| Mara's mystery muffin | $2 | Hunger +15, Fun +3 | no | 2 |
| Latte + muffin combo | $5 | Energy +35, Hunger +15, Fun +4 | yes | 6 |
| Free latte when broke (built) | $0 | same as latte | yes | 5 |

The latte numbers are the built ones (`FreeLoop.COFFEE`). The others are new proposals scaled against the built stations (bakery roll $3 = Hunger +25). Every coffee clears fatigue; food alone doesn't, which keeps "coffee or sleep" true.

## 4. Rook's gig and the Tap

**Mismatch to decide:** Issac's brief says the regular offers "a short puzzle called a Tap". The built gig is a three-way cable menu at the router box, not a Tap. It works and passes the check, so keep it as the first, easy version. The suggestion is to make Rook's **second** gig a real Tap, or swap the cable menu for this Tap if Gamer prefers.

**Second gig: "The double-charge"** (from the districts doc: Cafe Row Coffee's POS double-charges; pays favors and free coffee, tied to Mara's latte bet). Target is a broken till, not a person, so it punches at nobody and costs no Kind.

Tap parameters (Tap = 20–60 s abstract puzzle, touch-playable, teaches no real attack):
- **Node type:** Terminal (POS).
- **Setup:** a 4 × 4 grid of receipt tiles. Each tile shows a time and an amount. Most are pairs; three are doubles (same order, charged twice).
- **Goal:** tap the three double-charged receipts, then press "refund".
- **Time:** 45 s soft timer; running out just resets the grid with a new shuffle, no penalty.
- **Mistakes:** tapping a normal receipt shakes it and costs 2 s. Three wrong taps reshuffles.
- **Fail state:** none permanent; retry freely.
- **Reward:** $15, free latte tomorrow (`flags.loop.free_latte`), Social +4 with Mara, Long Table favor +1.

Lines: Mara: "The till's been charging twice. People are being very polite about it, which is worse." Rook\*: "Told you. It's always the machine. Machines are petty." Done: "Refunded. The till says sorry. It doesn't, but I do."

## 5. Home events

**Built:** Theo\* brings leftover pizza.

**Next home event (next morning or after the pawnshop loop):** a sticky note on Jules's laptop, or on the door if there's no laptop: *"Jules: the laundromat dryers ate my hoodie. Again. The coin thing is haunted. You do computers. — Theo\*"* plus a flyer for "TABLETOP NIGHT, 3A LANDING, FRIDAY".
- Theo\*: "Hear ye. The dryer demands tribute and returns nothing but warm socks that aren't mine."
- Sets up the next adventure: the Harbor Coin Laundry gig (districts doc: re-flash the coin counter, a quiet Drop in the dryer-room Wi-Fi).
- Reward for reading: Fun +2. Flags: `flags.loop.note_laundry = true`.

## 6. Lived-in touches

- Customers change by time: study pair in the morning, skater after school, retired regular midday, closers near 23:00.
- Espresso machine hisses every so often; cups clink; quiet cafe music.
- The community board changes flyers daily.
- Window view: pedestrians and traffic pass outside, so the town feels alive from inside.
- Idle actions: sit at any table, read the board, stir a drink, tip, people-watch (Fun +1 once per visit).
- Late night: the cafe closes at 23:00, before the 1–2 AM tired window, so late coffee needs another source (dorm coffee maker or vending) if Issac wants one.

## 7. Data (same shapes as the existing docs; new file `data/cafe_loop.json`, optional)

```json
{
  "schema_version": "1.0",
  "interior": {
    "id": "cafe_row_coffee", "district": "cafe_row", "place_id": "cafe_counter",
    "tier": "shell",
    "door": {"kind": "hours", "spot": "cafe_front", "hours": ["06:00", "23:00"]},
    "gate": {"kind": "none"},
    "owner": "mara",
    "gigs": ["rook_arcade_router", "cafe_pos_double_charge"],
    "drops": [], "booth": true, "crash_spot": null
  },
  "menu": [
    {"id": "latte", "name": "Latte", "price": 4, "minutes": 5, "needs": {"energy": 35.0, "fun": 2.0}, "clears_fatigue": true},
    {"id": "drip", "name": "Drip coffee", "price": 3, "minutes": 4, "needs": {"energy": 22.0, "fun": 1.0}, "clears_fatigue": true},
    {"id": "mystery_muffin", "name": "Mara's mystery muffin", "price": 2, "minutes": 2, "needs": {"hunger": 15.0, "fun": 3.0}, "clears_fatigue": false},
    {"id": "combo", "name": "Latte + muffin", "price": 5, "minutes": 6, "needs": {"energy": 35.0, "hunger": 15.0, "fun": 4.0}, "clears_fatigue": true}
  ],
  "gigs": [
    {"id": "rook_arcade_router", "place": "pixel_arcade", "giver": "rook", "target": "neutral",
      "tap": "cable_menu", "reward": {"cash": 20}, "needs": {"social": 4.0, "fun": 6.0},
      "meters": {"kind_cold": 0, "rule_rebel": 0}},
    {"id": "cafe_pos_double_charge", "place": "cafe_row_coffee", "giver": "mara", "target": "neutral",
      "tap": "terminal",
      "tap_params": {"grid": [4, 4], "doubles": 3, "soft_timer_s": 45, "wrong_penalty_s": 2, "reshuffle_after_wrong": 3, "permanent_fail": false},
      "reward": {"cash": 15, "favor": 1, "free_latte": true}, "needs": {"social": 4.0},
      "meters": {"kind_cold": 0, "rule_rebel": 0}}
  ],
  "home_events": [
    {"id": "theo_pizza", "npc": "Theo* (3A)", "needs": {"social": 6.0},
      "slice": {"hunger": 25.0, "fun": 3.0}},
    {"id": "theo_laundry_note", "npc": "Theo* (3A)", "needs": {"fun": 2.0},
      "sets_flag": "loop.note_laundry", "next": "laundry_coin_counter"}
  ],
  "ambient": [
    {"id": "study_pair", "table": [-3.6, 0, 0.6], "hours": ["07:00", "12:00"]},
    {"id": "retired_regular", "table": [-3.6, 0, 2.8], "hours": ["11:00", "15:00"]},
    {"id": "skater", "spot": [1.5, 0, 3.8], "hours": ["15:00", "19:00"]}
  ]
}
```

## 8. Suggested order for Gamer Grok (only if wanted)

1. Finish the end-to-end run and screenshots.
2. Menu choice at the counter (drip, muffin, combo).
3. Banter pools and ambient customers.
4. Second gig as a Terminal Tap.
5. Laundry-note home event.

Open for Issac, low priority: whether Rook\* keeps the placeholder name, and whether the first gig should become a Tap or stay the cable pick.
