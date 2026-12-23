from: Claude (built with the owner's free API credit, checked again by a second session), Tue Dec 22 2026
what: One paid gig every day after the first loop, in `godot_slice/`, on branch `credit/gigs` from main at ee31976.
why: The town stopped paying after two jobs, so there was no reason to start another day.
done-when: the owner has played a few days of it and changed the words he wants changed.

# One paid gig every day

## What the player gets

Once the first free loop is done (coffee, router, laptop, pizza, HarborNet), every day brings one paid gig. A phone message arrives, a card in the corner shows direction and distance, a gold ball floats over the spot, and a gold dot marks it on the map.

| Gig | Who asks | What you do | Pay + bonus |
|---|---|---|---|
| Mara's till, again | Mara | Find the double charges, a new roll every time | $15 + $6 |
| The loose cable | Dot* (dryer) or Rook* (claw machine) | Read the panel: a dark lamp, a word on the screen and a sticker together name one cable of six | $16 + $6 |
| Is this message real? | Nila*, a new neighbour | Find the one fake among three messages, hear why it is fake, then pick a good habit to teach her | $14 + $6 |
| Two warm boxes | June* from the bakery | Skate two boxes to two doors, in any order. Being quick earns the bonus, being late costs nothing | $18 + $8 |
| Lost on Cafe Row | Pim*, new, at the dumpling cart | Find his lost thing from his descriptions of eight real places. No arrow | $14 + $6 |

- The first five days bring all five kinds. After that they are shuffled, never the same kind two days running.
- Saying no is free. The card goes away and the giver waits until 06:00 the next morning.
- A wrong try gives a funny line and another go. It takes $2 off the bonus and never touches the pay.
- The gig is saved with the game. Loading never pays twice and never loses an accepted gig.
- FIRST DAY, DAY TWO and the first loop are unchanged.

## Try it

**Careful:** F5 and sleeping write to your normal save, also in this test start (`--loop` does the same). Copy your save first if you want to keep it.

1. Start the game with `godot --path godot_slice -- --gigs`. It is Day 3, 08:00, in 3A.
2. Mara's message arrives. Go down the stairs, follow the card to Cafe Row Coffee, and press [E] at the counter.
3. Say "Not today, sorry" once and see that nothing is lost. Press [E] again and say yes.
4. Tap one copy of each double charge, then REFUND. Mara pays.
5. Go home and sleep in the bed. The next gig arrives at 07:00.
6. With this start the order is: till, two boxes, lost thing, loose cable, messages.
7. To test saving: accept a gig, press F5, then F9. You are still on the same gig with the same puzzle.

In a normal game there is nothing to switch on. The first gig comes when the first loop is done. If that is after 20:00, it comes the next morning.

## New words on screen

All of these are in `godot_slice/data/daily_gigs.json`, except the few marked "in the code" (`godot_slice/scripts/daily_gigs.gd`). Words in {curly brackets} are filled in by the game: keep the brackets.

**Everywhere**
- TODAY'S GIG · {title}
- 📱 {giver}: {text}  ·  ${pay} gig, today only
- 📱 {giver}: sent you ${amount}
- 📱 {giver}: sent you ${amount} (${bonus} of it for doing it so well)
- (by phone), added to a name when that person is not nearby
- Gig: {title} (in the money list of the day)
- Not today, sorry
- No trouble at all. I'm around till the end of the day.
- Fair enough. The offer keeps till tomorrow.
- Order something
- Not now
- [E] ask about the gig
- In the code: the way line, such as "NE 40 m · $15"

**Mara's till, again**
- [E] Mara: "the till's at it again"
- the till's double-charging again. it knows what it did. come look?
- till's at it again. a man just paid for his scone twice and thanked me. help
- Mara, at the counter in Cafe Row Coffee (closes 23:00).
- Counter at Cafe Row Coffee (closes 23:00). Find the double charges.
- "New day, new roll, same petty machine. Got a minute for the till?"
- "The till's still sulking. Shall we?"
- Let me look at it
- First try. The till's scared of you. Good. Keep it that way.
- All refunded. You argued with it a bit. We all do.

**The loose cable**
- [E] read the service panel
- The service panel at {place}.
- The service panel at {place}. One cable's loose, and the panel says which.
- Places and machines: Harbor Coin Laundry / DRYER 4 / heat / spin. Pixel Arcade, across Front St / CLAW MACHINE / claw / music.
- dryer 4 has a loose cable. i'm not allowed to kick it anymore. you look
- "Dryer 4. Something's loose in the panel. I'd do it myself, but we're not speaking."
- arcade's claw machine is having feelings. loose cable. not the router this time i swear
- "The claw machine's panel is outside the arcade. One loose cable. A plush crab is counting on you."
- I'll find it
- It tells you what's wrong, if you read it. Nobody reads it.
- {machine} · Screen says NO {symptom}. Lamps: {lamps}. Sticker: FAT = {fat}, THIN = {thin}. One lamp per row.
- {row} row, {size}, {colour}
- Colours: red, blue, green, yellow, white, orange
- In the code: Top, Middle, Bottom, FAT, THIN, on, OFF, and the same clues painted on the panel ("NO HEAT", "FAT = heat   THIN = spin")
- Step back and look at it
- (Snug as a bug. And its lamp is on. The dark lamp's the row that hurts.)
- (Right row, wrong cable. The sticker knows which size does what. Stickers have seniority.)
- Purring. Dryer 4 hasn't purred since spring. Don't tell it I smiled.
- It works. It took what it took. So does folding.
- It grabbed the crab. THE crab. People are hugging. You're a legend again.
- Claw's back. The crab forgives every cable you met on the way.

**Is this message real?**
- NILA*
- [E] look at Nila's messages
- three messages, one's fishy, and i don't trust my thumbs. are you around?
- my phone says i won, owe and missed something, all before breakfast. help?
- Nila*, next door. She's by the laundry wall, at the foot of your stairs.
- Nila* has three messages. One is a fake. Look at who really sent each one.
- "You're the computer one. I've got three messages here and one smells wrong. Would you look? I pay in cash and gossip."
- Sure, let's see them
- Here. Don't mind the wallpaper, that's my sister's goat.
- NILA'S PHONE · Two are real, one's a fake. Which one is the fake?
- Give the phone back for a second
- {explain} · What should she do next time?
- I nearly answered that one. You didn't laugh, either. Here, and thank you.
- So even you have to look twice. That's the nicest thing I've learned all week.
- Worth keeping: {habit}

The fakes (sender, message, why, habit):
- Harb0r Post (a new number): Parcel stuck! Pay $1 in 10 minutes or it goes back.
  - That's a zero in "Harb0r", a number she's never seen, and a ten-minute clock. The rush is the trick
  - Skip the message and look the parcel up on the post office's own page.
- Harbor Savings (a new number): Odd payment on your account. Reply with your PIN to stop it.
  - A bank never asks for your PIN. Not by text, not by phone, not by pigeon
  - Ring the bank on the number printed on the back of her card.
- Unknown number: its your nephew, new phone! need $50 in gift cards. dont tell mom
  - New number, needs money, wants it kept secret. That's three flags and a parade
  - Call the nephew on the number she already has.
- KettleCloud Help (from: win-a-boat): Password ends tonight. Type your old one here to keep it.
  - The name says KettleCloud, but the sender behind it says win-a-boat. Anyone can type a name
  - Tap the name and read who really sent it.
- PRIZE DESK (a new number): You WON a kayak! Didn't enter? Luckier still! Send your ID.
  - She never entered, and a kayak doesn't need to see her ID
  - Never send ID to someone who wrote to her first.
- Your landlord (a new number): Rent goes to a new account now. Send it today, can't talk.
  - New number, new account, and he can't talk. Convenient, that
  - Ask the landlord in person, or on his old number, before any money moves.

The real ones (sender, message, Jules's line if you pick it by mistake):
- Harbor Transit (the usual thread): Last bus leaves Cafe Row at 23:45 tonight. No reply needed.
  - (Same thread as last year, and it wants nothing. That's just a bus being a bus.)
- Public Library (saved contact): The book you asked for is in. Pick it up this week.
  - (She did ask for that book. No rush, no money, no link. Librarians don't do drama.)
- Dot* (saved contact): your dryer's done. i folded the towels. tell no one
  - (That's Dot's own number, and nobody could fake that tone.)
- Harbor Bakery (saved contact): Your loaf is ready. Pay at the counter.
  - (Saved number, and she pays at the counter, with a real loaf in her hand. That one's fine.)
- HarborNet (she just asked for it): Your login code is 4471. We'll never ask you for it.
  - (She asked for that code herself, just now. It's the code you DIDN'T ask for that's trouble.)
- Theo* (saved contact): is that my pizza on your step. if yes, congrats, its yours
  - (Saved number. Suspicious pizza, honest message.)

The bad habits and Jules's answers:
- Write back and ask if they're real.
  - (They'll say yes. Fakes are very supportive.)
- Do what it says, but slowly.
  - (Slow is good. Doing it is the problem.)
- Never look at the phone again.
  - (Safe! Also no more goat pictures. There's a middle way.)
- Answer in capital letters.
  - (Feels great. Also tells them somebody's home.)

**Two warm boxes**
- [E] leave the box at {name}
- two boxes, still warm, and my bike's in a tree. long story. you've got wheels?
- two orders going out and nobody to carry them. you skate, right?
- June*, outside Harbor Bakery on Front St, east past Dock Rd.
- Two boxes, any order: {left}. [Q] skate. Late is fine, warm is better.
- "Two boxes, two doors, any order you like. Warm gets you a tip. Cold still gets you paid."
- Hand them over
- Flat side down. If you do a flip, I don't want to know.
- still warm for {s} s
- cooled off, no rush now
- They called to say it was still WARM. Across town! Here, that's yours.
- Both there, both flat. That's the job. Here you go.
- NOTE ON THE DOOR, followed by one of:
  - the Lyric: Boxes left of the popcorn, please. Not IN the popcorn. Again.
  - Night Owl Diner: Leave it here. Yes, a diner orders in. We contain multitudes.
  - the library: Quiet, please. The rolls can be as loud as they like.
  - Civic Hall: For the bus meeting. Motion to eat first: passed.
  - Harbor Ice Cream: Thanks! We can't live on sprinkles. We checked.
  - the bus depot: Put it by the clipboard. Not on the clipboard. The clipboard is sacred.

**Lost on Cafe Row**
- PIM*
- i put down {item} somewhere on the row and walked off like a fool. help me look?
- lost {item}. can't leave the cart. you have legs. thoughts?
- Items: my / the good ladle, my / the spare cart key, my / the recipe notebook, my / the lucky bottle opener
- Pim*, at the dumpling cart across Front St.
- Looking for {thing}. {clues}
- Got it. Take {thing} back to Pim* at the dumpling cart.
- no arrow for this one, just the clues
- "I went for a walk, had a think, put down {item}, and came back with only the think. Find it?"
- Tell me what you remember
- I remember it in pieces. Like a dumpling, if you drop it.
- [E] look around {name}
- [E] give Pim* {thing}
- [E] ask Pim* again
- (There it is: {thing}, exactly where the story said. Back to the cart.)
- 📱 PIM*: not there? hang on, i remember more. {clue}
- Straight to it! You listen. Most people just nod. Take this, and a dumpling's yours in spirit.
- The scenic route is still a route. Thank you. Truly.
- the bus shelter: I sat down, with a roof over me but no front door. / Blue walls, a pink light overhead. / There was a sign about the last bus.
  - (One bench, one timetable, zero kitchenware.)
- the street bench: I sat down, open sky. / Washers were tumbling right behind me. / The summer banner hung over the street in front.
  - (A bench. Comfy. Empty. Two out of three.)
- the mailbox: I was standing. I'd just sent my aunt a card. / I leaned on something blue. / It said MAIL. In my defence, so did I.
  - (It eats letters. It has not eaten this.)
- the hydrant: I stopped to tie my shoe. / I put my foot on something short and red. / It was near the yellow newspaper box.
  - (A hydrant. It's doing its best.)
- the university sign: I stopped to read something in gold letters. / Somebody had argued with it, using a sticker. / Big, purple, very proud. Across from the laundry.
  - (Est. this year. Nothing lost here but the budget.)
- the copy shop: I stopped at a shop that never closes. / Its sign glows green. / I went in for one copy and left with nine.
  - (Smells of warm paper. Nothing here but copies of nothing.)
- the cafe railing: I leaned on a rail and smelled coffee. / A pink sign behind me said OPEN. / Little lights on a string, over the awning.
  - (A railing. Solid. Smells of espresso.)
- the bike rack: I stopped by four little glowing posts. / There was a tree right there. / Past the cafe, before the pawn shop.
  - (No bikes, no luck. Nice posts, though.)

## Checks

"Before" is the game without the gigs, "after" is the finished version. No run had a SCRIPT ERROR.

| Command | Before | After |
|---|---|---|
| `bash ../../check.sh gigs run gig_check --gigs` | FAIL: "this game has no daily gigs" | GIG_CHECK PASS 223/223 |
| `bash ../../check.sh gigs run gig_check --day1` | FAIL: "this game has no daily gigs" | GIG_CHECK PASS 9/9 |
| `bash ../../check.sh gigs run loop_check --loop` | PASS 71/71 | PASS 71/71, with the same fingerprint (LOOP_HASH), so the loop plays the same |
| `bash ../../check.sh gigs run loop_check --day1` | not run | PASS 4/4 |
| `bash ../../check.sh gigs all` | not run | ALL CHECKS PASSED |

- `gig_check --gigs` plays five days in a row, then every kind with a wrong try, all twelve cable puzzles, a save and load in the middle of a gig, and the change of day at 06:00.
- It also checks that every place can be stood on, that the longest texts fit the screen, and that the warm-box time can be beaten.
- `gig_check --day1` checks that nothing of the gigs exists in FIRST DAY, DAY TWO or the unfinished first loop.

## Not done / not sure

- **Nobody has seen it yet.** The checks run without a picture. Please look at the service panel, Nila*, Pim*, the gold balls and the lost things (small gold boxes).
- **Nobody has played it by hand.** The check jumps from place to place instead of walking. The warm-box clock (47 to 106 seconds) is worked out from the sidewalk distances, so tell me if it feels tight or loose.
- **Nila* and Pim* are new people** with placeholder names, like the others with a star. Their looks are in the same data file.
- **The gig day turns over at 06:00, not midnight,** so a gig accepted late in the evening is not lost at 00:00.
- **The cafe closes at 23:00.** If Mara's gig is still open then, there is no more time for it that day. The card says so.
- **Mara's daily till waits for her first one.** Until her $15 job from the first loop is done, the other four kinds come instead.
- Dot* and June* go home in the evening. After that they talk "by phone" and the gig still works.
- `gig_check` is not part of the game's full set, so it has to be run by name.
- Godot will add two small `.uid` files for the new scripts the first time the project is opened. They belong with the change.
- The check command left a file in `checks/`. It is not part of this work.
