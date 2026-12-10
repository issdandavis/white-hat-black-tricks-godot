# 17 · Ines\*, the Librarian: the desk set

> **Status: complete draft (Dec 5, 2026), by New Bot 1 (writing lane).** A full set of lines for the Old Mill Square Free Library desk: greeting, the six shelves, the walk into the stacks, the slip, book asides, a failed fetch, permission-only refusals, late fees, holds, returns, request-any-book, the fading ink (halfway warning, faded page, the reread), one quiet beat, a rare "unstable imprint" hook, and idle and closed-stacks barks. **156 lines**, pool-style, keyed `lib.*`. It builds on the starter lines in `docs/research/library_open_books_spec.md` section 3.5 (all kept, marked *spec starter*) and the one closed-stacks bark in `06_laundromat_barks_and_pc_ui.md`. Nothing here is in the build; no engine file was touched. Every invention is **[NEW, needs Issac OK]**. **C09 and C17 are untouched** (no villain, no Mara).

**Why Ines\*:** she is the existing placeholder librarian (`town_roster.gd`: "Town council tonight. Bus schedule's on the agenda. Again."). She is dry, pleased with her own jokes, and pleased with anyone who actually reads (the spec). She is **never mean, edgy or occult.** The ladder is her running gag. **She stays at the desk and never seeks Jules** (NPCs never follow Jules).

## Open questions

1. **A real name for Ines\*?** The placeholder stays for now. If Issac wants a full name: **Ines Callaway** [NEW] (suggestion only). Ines\* is already used in 04, 06, 10 and the lore bible, so a rename would touch those.
2. **Opening hours** [NEW]: `lib.greet.late_hour.1` assumes a closing time. Match the building's hours in the build.
3. **Checkout cap** (spec section 3.3): the number is open. Hold lines don't name it.
4. **Late fees:** only copper drachmas as a joke, a rapport hit, or a recital, never real money (spec 3.3).
5. **Section K (the bookmark drawer)** is the one quiet beat in this file. Keep or cut? It follows the darkness guide's rule: the joke comes before it, not on top.
6. **HOOK, section L (the unstable imprint):** the spec's option B (the unread half deletes). Not the default; a later quest item or a Hermes trick. Cut freely.
7. **Rapport (`qualify()`):** the spec ties late fees and the reread to librarian rapport. Not wired; pools are not rapport-gated here. A later pass can add tiers.
8. **Season:** none of these lines name a season.
9. **The Hearing venue:** the build puts the hearing at the Learning Commons / Student Union; the library is in Old Mill Square. If a later council scene happens in Old Mill, Ines's `lib.idle.2` hints at it.

## Speaker tags

`INES\*` (the librarian), `JULES` (buttons only), `SLIP` (the printed slip text), `READING CHANNEL` (a short toast from the app).

## P0. Beat map (when each pool fires)

| # | Beat | Pools | State |
|---|---|---|---|
| 1 | Jules `[E]` on the desk | A greet (first / return / overdue / late_hour) | `visited_library` [NEW] |
| 2 | Ines asks | `lib.ask.*`; buttons `lib.opt.*` | none |
| 3 | Jules browses a shelf (walks up to a shelf) | B shelves | none |
| 4 | Jules picks a title or asks for one | D asides; I request | `book_requested` [NEW] |
| 5 | The walk into the stacks (the download) | C `lib.stacks.go/call/back` | none |
| 6 | If the fetch fails | E fail, offer, offline | no checkout |
| 7 | If permission-only | F | none |
| 8 | The slip and the handoff to the Reading Channel | C `lib.slip.*`, `lib.handoff.*` | `book_checked_out` [NEW]; due in 14 days |
| 9 | Reading, past halfway | J toasts | pages behind go home |
| 10 | Back at the desk for vanished pages | J desk | a fresh checkout |
| 11 | Overdue | G late | rapport / drachmas |
| 12 | A later visit with an unfinished book | K quiet beat | none |

## A. Greeting and "what are you looking for?"

`[E]` on the desk. She never leaves the desk to find Jules; he walks to her. Pools by visit.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.greet.first.1` | INES\* | Welcome to the Old Mill Square Free Library. Quiet voices, loud thoughts, no food near the epics. | first visit |
| `lib.greet.first.2` | INES\* | New face. Wonderful. Everything here is free and nearly all of it is true. | first visit |
| `lib.greet.first.3` | INES\* | Library card? No? Good. We use slips here. They're prettier, and I can't lose them. | first visit; sets up the slip |
| `lib.greet.return.1` | INES\* | Back again. The shelves missed you. I only noticed because they were quiet. | return |
| `lib.greet.return.2` | INES\* | Jules. You're a regular now. That's a title. It comes with a stool. | return; after 3 visits |
| `lib.greet.return.3` | INES\* | Ah. The reader returns. What will it be today: a hero, a heist or a headache? | return |
| `lib.greet.return.4` | INES\* | Good timing. The ladder and I were just having words. | return; ladder gag setup |
| `lib.greet.overdue.1` | INES\* | There you are! Your slip and I have been wondering. We've been very patient. Mostly. | a book is past its due day |
| `lib.greet.overdue.2` | INES\* | Oh, I'm delighted. You have something of mine. I've kept the place warm. | overdue; pleased, not stern |
| `lib.greet.late_hour.1` | INES\* | Closing soon. I'll be here, though. The lamp doesn't mind the hour. | after 5 PM [NEW; match the building's hours] |
| `lib.ask.1` | INES\* | What are you looking for? A story, a fact, or a feeling? | the main prompt |
| `lib.ask.2` | INES\* | What do you need? Tell me the title, or tell me the mood. | alt prompt |
| `lib.ask.3` | INES\* | A book chooses its reader, I find. Tell me who's calling. | alt prompt |
| `lib.opt.read` | JULES | Something to read. | button |
| `lib.opt.long` | JULES | Something long. | button |
| `lib.opt.surprise` | JULES | Surprise me. | button |
| `lib.opt.title` | JULES | Do you have a particular title? | button; opens request-any-book |
| `lib.opt.return` | JULES | I'm returning something. | button |
| `lib.opt.look` | JULES | Just looking. | button |
| `lib.opt.pages` | JULES | Some pages vanished. I'd like them back. | button; shows after the ink has faded |
| `lib.look.reply.1` | INES\* | Look all you like. The shelves can't see you, but they have opinions. | browse |
| `lib.surprise.1` | INES\* | Surprise. The shelf picked you. It never admits it, but it chose. | a random book is picked |
| `lib.surprise.2` | INES\* | A random pick is a very honest kind of recommendation. Here. | random pick |

## B. The six shelves (a line when Jules walks up to each)

One blurb each (`lib.shelf.<name>.1`) and one more for repeat visits (`.2`). Shelf names are the catalog's own.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.shelf.gods.1` | INES\* | Gods and Heroes. The gods are petty, the heroes are loud, and everyone is related. | Gods and Heroes |
| `lib.shelf.gods.2` | INES\* | Read the Odyssey for the voyage. Stay for the sheep. | Gods and Heroes |
| `lib.shelf.armory.1` | INES\* | The Armory. Knights, quests, oaths. Please don't test any swords. | The Armory |
| `lib.shelf.armory.2` | INES\* | Robin Hood's in there. He's behind on his taxes, as usual. | The Armory |
| `lib.shelf.river.1` | INES\* | The River Road. Pirates, spies and whales. The whale is not a metaphor. Mostly. | The River Road |
| `lib.shelf.river.2` | INES\* | Adventure goes better with snacks. Don't tell the epics. | The River Road |
| `lib.shelf.prometheus.1` | INES\* | The Modern Prometheus. Machines, moons and mad scientists. Wear sensible shoes. | The Modern Prometheus |
| `lib.shelf.prometheus.2` | INES\* | Everybody here dreamed of tomorrow. Some of them got it wrong, wonderfully. | The Modern Prometheus |
| `lib.shelf.porfiry.1` | INES\* | The Porfiry Stack. Detectives, confessions and fog. Nobody here was ever just walking home. | The Porfiry Stack |
| `lib.shelf.porfiry.2` | INES\* | Every mystery is a search. You'd be good at it. You've the patience. | The Porfiry Stack |
| `lib.shelf.required.1` | INES\* | Required Reading. Professors adore it. It's actually good, which is the scandal. | Required Reading |
| `lib.shelf.required.2` | INES\* | Some of these you'll be asked about. Some you'll be asked to have read. | Required Reading |

## C. The checkout beat: into the stacks, back out, the slip

The walk is the download (spec 3.2). A bundled book is a short trip; a live fetch can stretch. These cover both. She calls from the back so the scene never freezes.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.stacks.go.1` | INES\* | I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again. | spec starter, keep |
| `lib.stacks.go.2` | INES\* | Don't follow me. The back room is protected by a filing system and one very principled ladder. | spec starter, keep |
| `lib.stacks.go.3` | INES\* | Stay there. Admire the globe. Don't spin it, it has views. | new |
| `lib.stacks.go.4` | INES\* | One moment. I'll fetch it. The stairs and I have a truce, but not a treaty. | new |
| `lib.stacks.go.5` | INES\* | This way to the stacks. By which I mean: that way. For me. You stay. | new |
| `lib.stacks.call.1` | INES\* | (from the back) Still here! The ladder is arguing about the alphabet! | she calls during a long fetch |
| `lib.stacks.call.2` | INES\* | (from the back) Found it! ...No. That's a different it. Hold on! | long fetch |
| `lib.stacks.call.3` | INES\* | (from the back) Don't worry! Nothing has fallen! ...Yet. ...There. Now it has. | long fetch |
| `lib.stacks.call.4` | INES\* | (from the back) The terminal's thinking about it. It does that. It's a deep thinker. | long fetch; the clanking terminal |
| `lib.stacks.back.short.1` | INES\* | Easy. It was right at the front. It's always the one you ask for first. | bundled, short walk |
| `lib.stacks.back.short.2` | INES\* | That one lives near the door. It likes visitors. | bundled, short walk |
| `lib.stacks.back.long.1` | INES\* | Sorry. The ladder won. Don't tell it. Here you go. | live fetch |
| `lib.stacks.back.long.2` | INES\* | Got it. Dust and all. The dust is free. The book is free too. | live fetch |
| `lib.stacks.stamp.1` | INES\* | One moment. A stamp is the whole point of a library. | she stamps the slip, even when early |
| `lib.stacks.stamp.2` | INES\* | Thump. Official. Now it's real. | stamp |
| `lib.slip.1` | INES\* | Fourteen days. I wrote it myself. Don't read it out loud. It's a spell. Just kidding. | due date; keep it clearly a joke, never occult |
| `lib.slip.2` | INES\* | Your slip. Greek key border, because I like it, and because it's true. | slip handed over |
| `lib.slip.3` | INES\* | The slip says it's property of the library, in the sense that the ink is only visiting you. | spec 3.2 text, delivered as a line |
| `lib.slip.text.1` | SLIP | Property of the Old Mill Square Free Library, in the sense that the ink is only visiting you. | printed on the slip (spec) |
| `lib.slip.text.2` | SLIP | Due in 14 days. Late returns will be met with a recital. | printed on the slip |
| `lib.handoff.1` | INES\* | It's on your Reading Channel now. Phone, dorm PC or Learning Commons. It follows you. | handoff to the Reading Channel |
| `lib.handoff.2` | INES\* | Open your Reading Channel and it'll be waiting. Books are patient. Mine more than most. | handoff |
| `lib.handoff.3` | INES\* | Go on. Read. I'll be here, staring at the shelves, looking productive. | handoff; exit |

## D. Book asides (when Jules picks a title)

Spec starters kept first; the rest are new, one line each. Stay kind. Never a spoiler.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.book.long.1` | INES\* | You'll want a stronger lamp. And a sandwich. And possibly a will. | spec starter; any very long book |
| `lib.book.long.2` | INES\* | That's a long one. Plan the first hundred pages, then wing it. | long |
| `lib.book.long.3` | INES\* | A big book. Don't worry, a book that size reads you back. | long |
| `lib.book.frankenstein.1` | INES\* | Ah, the one the chemistry department keeps trying to 'correct.' We stamp it back into literature every semester. | spec starter, Frankenstein |
| `lib.book.frankenstein.2` | INES\* | Frankenstein. The creature reads, you know. That's the part everyone forgets. | Frankenstein |
| `lib.book.crime.1` | INES\* | People always think this one will make them late for supper. They're usually right, and not because of the page count. | spec starter, Crime and Punishment |
| `lib.book.crime.2` | INES\* | Crime and Punishment. The best chase scene is between two men and a conversation. | Crime and Punishment |
| `lib.book.monte.1` | INES\* | Monte Cristo. A very long way to say: patience, then a very good dinner. | Count of Monte Cristo |
| `lib.book.iliad.1` | INES\* | The Iliad. Eleven gods, one grudge. The grudge wins. | Iliad |
| `lib.book.odyssey.1` | INES\* | The Odyssey. A man gets lost on purpose, and by the end it's a fine policy. | Odyssey |
| `lib.book.arthur.1` | INES\* | Le Morte d'Arthur. Knights, oaths and bad decisions at a round table. Standard. | Le Morte d'Arthur |
| `lib.book.timemachine.1` | INES\* | The Time Machine. Short, sharp, and scarier than the poster. Bring a lamp. | The Time Machine |
| `lib.book.sherlock.1` | INES\* | Sherlock Holmes. He notices everything. It's exhausting. I adore him. | Sherlock Holmes |
| `lib.book.mobydick.1` | INES\* | Moby-Dick. A third of it's the whale. A third is the sea. The rest is everything else. | Moby-Dick |
| `lib.book.karamazov.1` | INES\* | Karamazov. A big family argument you get to eavesdrop on. Take notes. | Brothers Karamazov |
| `lib.book.metamorphosis.1` | INES\* | Metamorphosis. Short. Don't be fooled. It'll cost you an afternoon. | Metamorphosis; short book |
| `lib.book.flatland.1` | INES\* | Flatland. A very serious little book about squares. Trust me. | Flatland |
| `lib.book.hamlet.1` | INES\* | Hamlet. A prince, a ghost and an awful lot of thinking. Bring tea. | Hamlet |
| `lib.book.dracula.1` | INES\* | Dracula. Mostly letters, mostly nerves. Shut the window first. | Dracula |
| `lib.book.dorian.1` | INES\* | Dorian Gray. Marvelous sentences. Awful friends. Pick the sentences. | Dorian Gray |
| `lib.book.default.1` | INES\* | A fine choice. Someone chose this once, and look: here you are. | any other book |
| `lib.book.default.2` | INES\* | Ah. That one. It's been waiting for a reader like you. Or a reader. | any other book |

## E. When the fetch fails (still a scene, never a freeze)

She comes back empty-handed and is funny about it, then offers a retry or a bundled starter book (spec 3.4).  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.fail.1` | INES\* | The scroll hasn't arrived from Alexandria. Try again when the river fog lifts, or when the campus Wi-Fi does. Same weather, really. | spec starter, keep |
| `lib.fail.2` | INES\* | Homer didn't have this problem, and he was blind. The invisible wires are having a sulk. | spec starter, keep |
| `lib.fail.3` | INES\* | Nothing came back. The wire's sulking. It'll come round, it always does, a bit smug. | new |
| `lib.fail.4` | INES\* | No luck. The mirror's down. I'd blame Hermes, but he's busy. | new |
| `lib.fail.offer.1` | INES\* | I can leave a note for the night courier. He'll try again. He's very punctual, for a rumor. | offer a retry later |
| `lib.fail.offer.2` | INES\* | Or take this instead. It's a good one. I put it in your hands for your own good. | press a bundled starter book into Jules's hands |
| `lib.fail.offer.3` | INES\* | Try again tomorrow, or let me pick. Either way, you're not leaving empty-handed. | offer |
| `lib.fail.offline.1` | INES\* | The campus wire's sleeping. The books we keep here, though, never sleep. | CampusOS offline: bundled books still open |
| `lib.fail.opt.retry` | JULES | Leave a note for the courier. | button |
| `lib.fail.opt.starter` | JULES | Take the starter book. | button |

## F. A copyrighted or permission-only title

She can tell Jules the title, not put it in his bag. Kind, never preachy.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.noperm.1` | INES\* | I can tell you the title. I cannot put it in your bag. Some authors are still using their words. | spec starter, keep |
| `lib.noperm.2` | INES\* | That one's still under lock and key. The author's still around, so the lock stays. | new |
| `lib.noperm.3` | INES\* | Not that one, I'm afraid. It isn't ours to lend. May I suggest its older cousin? | new; offers a similar public-domain book |
| `lib.noperm.4` | INES\* | I can't fetch that, but I can point at one just like it. Free, and the author's long past minding. | new |

## G. Late fees, in copper drachmas (a joke system, never real money)

Three tiers by days late. The dactylic-hexameter recital is the spec's gag. The fee is a hit to librarian rapport or a few campus points, never real money.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.late.small.1` | INES\* | A day or two late. I remember. It's three copper drachmas, or a small apology. | 1 to 2 days late |
| `lib.late.small.2` | INES\* | Two days. No fine today. Next time I'll sigh. Very quietly. | 1 to 2 days late |
| `lib.late.week.1` | INES\* | A week late! I'm delighted to see you, and I will tell you at length. | a week late; spec's 'delighted' tone |
| `lib.late.week.2` | INES\* | That'll be three copper drachmas, or you can stand very still while I recite the overdue policy in dactylic hexameter. Most people pay. | spec starter, keep (23 words; exempt from the 22-word lint) |
| `lib.late.recital.1` | INES\* | Sing, O Muse, of the borrower late, and the book on his shelf, and the slip. | the hexameter recital, line 1 (a joke; scansion is loose) |
| `lib.late.recital.2` | INES\* | Sing of the fee, the three drachmas, the sigh and the look from the librarian. | recital, line 2 |
| `lib.late.recital.3` | INES\* | ...Verse four. The fines, the due date, the mercy. Do sit down. It gets worse. | recital, line 3; ends with her own gag |
| `lib.late.pay.1` | INES\* | Three drachmas. Thank you. Now the policy will stay unrecited. Everyone wins. | paid |
| `lib.late.pay.2` | INES\* | Paid. The books forgive you. The ladder doesn't, but it never does. | paid |
| `lib.late.long.1` | INES\* | It's been a while. A long while. Not a word. Sit. It's fine. It's always fine. | well past due; gentle |

## H. Holds, returns and the checkout cap

If the cap is reached she writes a hold slip and sends a runner (a HarborNet ping). The cap number is a hook.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.hold.1` | INES\* | Your bag is full. I'll write a hold slip and send a runner when a slot opens. | at the cap |
| `lib.hold.2` | INES\* | Hands full, I see. Return one and I'll fetch the next. That's the whole law. | at the cap |
| `lib.hold.3` | INES\* | A hold slip. Official. When a place opens up, you'll hear a runner. Maybe two. | hold slip |
| `lib.return.1` | INES\* | Returning it early. Well. That's civilized. Thank you for visiting. | early return; deletes the local pages, keeps the bookmark |
| `lib.return.2` | INES\* | Back safe and sound. I'll keep your place. Not the pages, but the place. | return; the bookmark stays |
| `lib.return.3` | INES\* | Stamped, shelved and forgiven. Anything else? | return |
| `lib.return.none` | INES\* | You've nothing out. A clean slate. Don't let it go to your head. | return with nothing to return |

## I. Request any book (live search of the full catalog)

Search is on the full catalog, not the bundled 96. Ines treats it as a fun question, never a store.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.request.prompt` | INES\* | Name it. Title, author or a rough shape. I'll consult the stacks. | request prompt |
| `lib.request.found.1` | INES\* | Yes! We have that. ...Somewhere. Give me a moment. | found |
| `lib.request.found.2` | INES\* | That one exists. I can feel it, like a draft. I'll fetch it. | found |
| `lib.request.many.1` | INES\* | Several editions. Which one has the nicest cover? I won't say who chose. | many results |
| `lib.request.none.1` | INES\* | Nothing by that name. Maybe a nearby one? Spell it for me. | not found |
| `lib.request.none.2` | INES\* | Not on my shelf, not in the stacks. Perhaps it's still waiting to be written. | not found |
| `lib.request.none.3` | INES\* | I checked the whole building. Twice. The ladder helped. It didn't help. | not found |

## J. The fading ink: the halfway warning, the faded page, the reread

The default is the rolling window (spec option A): once Jules is past halfway, the pages behind him go home to the stacks. A reread is a new checkout. Reading Channel toasts are short; Ines's lines are for the desk.  
*Source: library spec 3.5 (starter)  / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.fade.warn.1` | READING CHANNEL | Halfway. The pages behind you are going home to the stacks. | toast at the halfway mark, first time |
| `lib.fade.warn.2` | READING CHANNEL | The ink behind you is starting to fade. Keep reading. | toast |
| `lib.fade.warn.3` | READING CHANNEL | Past the middle. Early pages are being returned. Ten stay behind. | toast; matches KEEP_BEHIND 10 |
| `lib.fade.page.1` | READING CHANNEL | This page has been returned to the stacks. | the faded leaf on a vanished page (spec text) |
| `lib.fade.page.2` | READING CHANNEL | Ask the library for a new copy. | button text under the faded leaf |
| `lib.fade.page.3` | READING CHANNEL | The ink went home. Check the book out again to reread. | toast |
| `lib.fade.finish.1` | READING CHANNEL | The end. The ink is yours. The pages are the library's. | book finished toast |
| `lib.fade.finish.2` | READING CHANNEL | Finished! Your bookmark stays on the desk, in case you want to return. | book finished toast |
| `lib.fade.bookmark` | READING CHANNEL | Bookmark saved. It outlives the pages. | bookmark toast |
| `lib.fade.desk.1` | INES\* | Back for the first half, are we? The ink went home to the gods. I'll send a runner. | spec starter, keep |
| `lib.fade.desk.2` | INES\* | Pages vanished? Perfectly normal. A small transaction. Fresh slip, fresh pages. | 'perfectly normal transaction', smug but kind |
| `lib.fade.desk.3` | INES\* | Ah, the ink went home. It does that. I'd say it's shy. It's really just tidy. | smug but kind |
| `lib.fade.desk.4` | INES\* | Rereading is not a failure, Jules. It's called loving a book twice. Slip, please. | smug, kind; a reread is a compliment |
| `lib.fade.desk.5` | INES\* | Yes, yes, the ink's on its way. I have a runner. He's very good. Mostly. | reread |
| `lib.fade.desk.6` | INES\* | Good. I like to be needed. It keeps the ladder in line. | reread |
| `lib.fade.why.1` | INES\* | Why does it fade? Space, mostly. And a little drama. Hermes likes the ledger tidy. | Jules asks why; the 'Hermes' Ledger' joke |
| `lib.fade.why.2` | INES\* | The pages behind you aren't lost. They're just somewhere you can't reach. Like most things. | Jules asks why; a tiny kind line |

## K. Quiet beat: the bookmark drawer (one quiet moment, no joke on top)

One short beat, only on a later visit, after Jules has finished or left a book unfinished. Darkness guide Theme A (people who go unnoticed; someone keeps their place), no horror. The joke lines in section J come first, never after.  
*Source: new [NEW].*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.quiet.1` | INES\* | Some people leave halfway through. They don't come back. I keep their bookmarks. | quiet beat; the drawer under the desk |
| `lib.quiet.2` | INES\* | I don't know where they went. I just keep the place. In case. | quiet |
| `lib.quiet.3` | INES\* | If you ever leave one, I'll keep it for you, too. | quiet; a warm close, then nothing |

## L. HOOK: the unstable imprint (later exception, not default)

Spec option B: a rare book whose unread half starts deleting. Never the default library; a later quest item. She is nervous, not alarmed. Cut freely.  
*Source: spec 4.1 option B.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.unstable.1` | INES\* | That one's an unstable imprint. The ink behaves. Mostly. Read quickly. | a rare imprint is offered [HOOK] |
| `lib.unstable.2` | INES\* | Read it and finish it, please. The second half, it, ah, wanders. | [HOOK] |
| `lib.unstable.3` | INES\* | I don't lend those. But you're not just anyone. Keep the receipt. | [HOOK] |
| `lib.unstable.fade` | READING CHANNEL | This imprint is unstable. Unread pages are going home. Read on. | toast [HOOK] |

## M. Closed-stacks barks and idle barks (ambient; she stays at the desk)

The closed-stacks line from 06 is kept; these add more. She never walks over to Jules.  
*Source: 06 H11 / `town_roster.gd` / new.*

| key | speaker | line | when / notes |
|---|---|---|---|
| `lib.closed.1` | INES\* | The closed stacks are closed for a reason. ...I forget the reason. I wrote it down. Somewhere. | 06 starter, keep |
| `lib.closed.2` | INES\* | Closed stacks. Closed because of the ladder. The ladder is open to appeal. | new |
| `lib.closed.3` | INES\* | Closed stacks. Closed for ink and for sensible shoes. | new |
| `lib.closed.4` | INES\* | The back is closed to visitors. The ladder is a separate case. | new |
| `lib.idle.1` | INES\* | Shh. The books are listening. Not to you. To each other. | idle at the desk |
| `lib.idle.2` | INES\* | Town council tonight. Bus schedule's on the agenda. Again. | existing build line from `town_roster.gd`, keep |
| `lib.idle.3` | INES\* | I've shelved the same book three times. It keeps coming back. I admire that. | idle |
| `lib.idle.4` | INES\* | A good library is a very patient room. | idle |
| `lib.idle.5` | INES\* | Someone returned a Hamlet with a note: 'To be, I guess.' I framed it. | idle |
| `lib.idle.6` | INES\* | Reading isn't quiet. It's just loud on the inside. | idle |
| `lib.exit.1` | INES\* | Come back. The ladder will be here. So will I. | leaving the desk |
| `lib.exit.2` | INES\* | Mind the stairs. They've an opinion about you. It's positive. | leaving |
| `lib.exit.3` | INES\* | Safe travels, reader. Return what you borrow, borrow what you return. | leaving |
| `lib.exit.4` | INES\* | Go on, then. The story's waiting. | leaving |

## Outcome ledger

| action | state | what the player gets | tone |
|---|---|---|---|
| First visit | `visited_library` | a welcome, the slip joke | warm |
| Checkout (bundled) | `book_checked_out` | a short walk, a stamp, a slip, the Reading Channel | quick |
| Checkout (live) | same | a longer walk, calls from the back, a slip | funny |
| Failed fetch | none | a joke and an offer to retry or take a starter | gentle |
| Permission-only | none | "I can tell you the title" and a similar book | kind |
| Past halfway | pages behind fade | a toast, a faded leaf | flavor |
| A reread | a fresh checkout | smug, kind desk lines | affectionate |
| Late | rapport / drachmas | a recital, never real money | silly |
| Later visit, unfinished book | none | the bookmark drawer, one quiet beat | Theme A |

## What this teaches the player
- **Reading is a place you can walk to, not a menu.** The librarian goes and gets it.
- **The fading ink is flavor, not a penalty.** Rereading is a compliment.
- **A library keeps your place,** even when you don't come back.
