# (id, speaker, line, mood, note)   * * marks stressed words; mood = MELON bark types: happy/annoyed/hmm/laugh/surprised/speak
SECTIONS = []
def sec(key, title, intro, rows, ref):
    SECTIONS.append(dict(key=key,title=title,intro=intro,rows=rows,ref=ref))

# ---------- PART 1 effort sounds and Theo's Respect ----------
sec("A","Effort sounds and one-word moments (MELON's missing couch-push 'HNNNG')",
"Mostly non-speech. They fill the gaps MELON listed (couch-push HNNNG). **[NEW, needs Issac OK]**: wording of the sound tags only. The gibberish column is a vocal sound, not words.",
[
("vo_j_eff_01","JULES","(effort grunt, short) Hnng.","annoyed","Couch push, tap 1. Breath through the nose. Not heroic yet."),
("vo_j_eff_02","JULES","(effort grunt, longer) HNNNNG.","annoyed","Couch push, mid-bar. Rising pitch. Slightly comic."),
("vo_j_eff_03","JULES","(big strain) HNNNNNNG!","annoyed","Couch push, last quarter. Pushed so hard the voice cracks."),
("vo_j_eff_04","JULES","(a whoosh of breath) Hahh. It moved.","surprised","Bar fills. Disbelief."),
("vo_j_eff_05","JULES","Ha! HA!","laugh","Couch lands in the apartment. One burst of laughter, like he surprised himself."),
("vo_j_eff_06","JULES","(exhale) Oof.","hmm","Sitting down at the end of the push. Spent."),
("vo_j_eff_07","JULES","(small ow) Ow. Fine. I'm fine.","annoyed","Stairs bonk. No pain, only pride."),
("vo_j_eff_08","JULES","(sheepish) Ah.","hmm","Failed slot or hits wall with the couch."),
],"01 P4, 09 B")

sec("B","Theo\\*'s \"Respect.\" (the line the build already plays after the couch wrestle)",
"Theo\\* says \"Respect.\" after the couch is wrestled upstairs (build README). These are **eight takes** of one word so it never gets stale. Every take is dry. The joke is how little he moves. **Real voice not approved**: use the babble bark that fits and keep the cue length around 0.6 s.",
[
("vo_theo_respect_01","THEO","Respect.","hmm","THE take. Flat. One beat after the couch lands. Nod only if the animation has one."),
("vo_theo_respect_02","THEO","Respect.","happy","A hair warmer. Sincere. Works when Jules is clearly exhausted."),
("vo_theo_respect_03","THEO","...Respect.","hmm","A pause first, as if he checked the couch's stats and agreed."),
("vo_theo_respect_04","THEO","*Respect.*","surprised","Slightly louder. 'Oh, you actually did it.'"),
("vo_theo_respect_05","THEO","Respect. Genuinely.","happy","Rare. Use when Athletic is now 2 or more."),
("vo_theo_respect_06","THEO","Respect. The couch respects you too.","laugh","Dry. The 'too' is the whole joke."),
("vo_theo_respect_07","THEO","(quietly, to nobody) Respect.","hmm","Plays when Jules is already out of earshot. Theo\\* is alone with the couch."),
("vo_theo_respect_08","THEO","Respect. ...Pizza?","happy","The only one with a second word. 1 in 20."),
],"build README; 01 F; 09 C4")

sec("C","Theo\\*: gesture replies on the landing (09 C4; ambient, he never seeks Jules)",
"One line per gesture. Mock-epic, deadpan. **[NEW, needs Issac OK]**",
[
("vo_theo_g_thumbs","THEO","A thumb! The Oracle has spoken! ...It said 'fine.'","laugh","Big voice for the first half, flat on 'fine'."),
("vo_theo_g_laugh","THEO","You dare mock the keeper of the landing? ...Do it again, I enjoy it.","laugh","Mock outrage, then drops to a real smile."),
("vo_theo_g_victory","THEO","A hero returns! Hold the pose. Hold it. Hold it. Okay, I'm getting tired for you.","laugh","Counting out loud. Fades into a mutter."),
("vo_theo_g_salute","THEO","At ease, soldier. The landing is safe.","happy","A soda can salute. Warm."),
("vo_theo_g_bow","THEO","I raise you one bow.","happy","Casual. The bow is the line."),
("vo_theo_g_shrug","THEO","The shrug! The oldest philosophy. Socrates would be proud, and also confused.","hmm","Teacher voice. 'Also confused' small and fond."),
],"09 C4")

# ---------- PART 3 knight taunts ----------
knight = [
"Unhand the satchel, foul knave!","Release the bag, thou rascal of the railing!","Hold, sir! The squire's satchel is under my protection!","By my honor, and my slightly damp sleeve, release it!","Stand and be reasoned with, villainous... person!","Lay down the satchel, or I shall be very mildly disappointed in you!","Hark! The knight of the Student Union demands justice!","Return the bag, sir, or I'll, I'll... say something stern!","I challenge thee, Lord of the Steps, to a duel of manners!","Out of respect for the bag, I ask you to step away.","A knight does not fight a man with a ponytail. ...A knight fights *whoever*. En garde!","Back, scoundrel! This is a cafe, not a coliseum! ...Okay, maybe it's a coliseum."]
greek = [
"You've angered Zeus, and also me.","Hades called. He says the line for you is short.","Prometheus would be ashamed. And *he* got his liver eaten.","You'll be remembered! In a footnote!","The Fates have a spot picked out for you. It's a bench.","By Athena's owl, put down the bag.","Behold: I bring *consequences*. Small ones. Medium-small.","You are a poor excuse for a Titan.","Even Sisyphus wouldn't carry this attitude uphill.","Odysseus took ten years to come home. You've been on the railing for ten minutes. Come *down*.","Medusa would've turned you to stone for that. I'm just going to *glare.*","Release the bag, or I summon the Furies. ...They're on call. Maybe."]
scifi = [
"This is a *hostage situation.* I've seen enough sci-fi to know how this goes.","Unhand the satchel, you rogue AI of the railing!","Initiating bag-rescue protocol. Stand by.","Warning: you are in violation of the Galactic Snack Accords.","By the laws of the Federation, return the bag.","I'm going to politely end you. On the *Prime Directive.*","I've got a laser sword and an extremely bad attitude.","The bag. The railing. You. We have a situation, Captain.","Your power level is... *underwhelming.*","Release the satchel, or I reroute your hot water to the *moon*."]
def mk(prefix,spk,lines,mood,note):
    return [(f"{prefix}_{i+1:02d}",spk,l,mood,note) for i,l in enumerate(lines)]
sec("D","Jules's knight taunts (`taunt.knight`; the brief's key) PRIORITY 1",
"The TAUNT step on the cafe steps. **The brief's own line is kept as `vo_tk_knight_01`** (Jules: \"Unhand the satchel, foul knave!\"). Delivery: mock-heroic, a little too proud of the vocabulary, and a hint that Jules knows it is silly. Never cruel; the joke is the costume, not the person.",
mk("vo_tk_knight","JULES",knight,"happy","Mock-heroic. Chest out, then a half-second of self-awareness."),"09 F1")
sec("E","Jules's Greek taunts (`taunt.greek`) PRIORITY 3",
"Same fight, cooler gods. Deadpan 'I read a lot of myths' energy.",
mk("vo_tk_greek","JULES",greek,"happy","Dry. Say it like an epigraph. The last word lands on a smile."),"09 F1")
sec("F","Jules's sci-fi taunts (`taunt.scifi`, new key) PRIORITY 3",
"Keep-for-now key (Issac 12/5). Clipped, nerdy, delighted.",
mk("vo_tk_scifi","JULES",scifi,"happy","Fast and clipped, like a ship's computer who's secretly having fun."),"09 F1")

tr = ["Did you just call me a KNAVE?","A *knave*? I'm the Lord of the Steps! I have a sash!","Oh, you're a Knight of the Student Union? I'm the *Duke* of Here.","Hades called? Tell him I'm busy.","A hostage situation! Okay, that's mine.","You've got no authority here, you've got a *hoodie.*","You dare? On *my* steps?","Foolish mortal! The railing is *mine*!","That's the funniest thing anyone's said all week. And I've been here a *week*.","I accept your challenge! Prepare to be... mildly inconvenienced!"]
tk = ["Hear me, peasant: the steps are mine by *royal decree*.","A challenger! How *quaint*.","Fear not, fair squire, I shall bag thee a *new bag*!","My lord's honor is *at stake!* The honor of my steps.","Kneel, fool, and kiss the hem of my sash.","I've been training for this. In my mirror. For two minutes.","Behold, the Lord of the Steps, undefeated! ...Mostly.","Come, challenger! Meet your *doom!* ...A mild doom.","No one defies the railing and lives! ...Okay, *some* have.","By my steaming latte, I shall prevail!"]
tg = ["Behold, Zeus's *favorite*!","I am the Lord of the Steps, Master of the Cafe, Slayer of Free Samples.","You'll take your hero's welcome and leave it on the sidewalk.","Even the Fates fear my wrath. And my coupon.","Hera herself would ask for my autograph.","Fall before me! Or sit. Sitting's fine, too.","The gods have blessed me with a *spare* sash.","I'll give you a head start. ...Not really. Run.","Prometheus stole fire. I stole a *bag*. Same energy.","You'll tell your grandkids about this. ...If they ask."]
fl = ["...You look like you lift. Do you lift?","Okay. Okay. Those are *real* shoulders.","I thought you were a *hoodie.* You're a *hero.*","Whoa. Okay. I was kidding about the steps. They're a community resource.","Do... do you do CrossFit? Please say no.","I respect the sleeves.","Look, I'm not saying I'm scared. I'm saying I'm *strategic.*","Okay. Nobody gets hurt. We just... *talk.*"]
idl = ["Are you going to say something? I've got a sash to wear.","The tension! Is it still tense?","I'm waiting. Dramatically.","Take your time. I've got *all day.* No I don't.","You can't leave me in suspense. I have a flair for it.","I'm hearing nothing. The silence is *deafening.*"]
yl = ["I yield! The Lord of the Steps *abdicates!*","Okay! OKAY! It's just a bag!","You win! I surrender! Please don't tell the other seniors!","I bow before your... *hoodie.*","The steps are yours. I'll take the *side* steps.","Mercy! My sash! Spare my *sash!*","Sir Jules! You're a *worthy foe.*","I... may have been a bit much. ...Just a bit.","I'm done. I'm *so* done. Where's my ride?","Fine. You win. Don't make it weird."]
pl = ["Stop pointing! It's *rude!*","I'm not red! It's the lighting!","...Is it that funny? Okay. It's a little funny.","Please stop. My sash is *damp.*","I *said* I yielded. You're being *tacky!*","Okay, laugh. See if I care. ...(I care.)","That finger is the most powerful weapon in the cafe.","Please stop. I'm going to cry. In a manly way."]
sec("G","Tanner\\*'s lines (replies, boasts, flinch, idle, yield, red face) PRIORITY 2",
"Tanner\\* is a placeholder bully (**C09: no named villain**). He loves being a character. Pompous, over-pleased, instantly deflates when it gets real. Never mean; the audience should be on the verge of liking him.",
mk("vo_tan_reply","TANNER",tr,"surprised","Offended-and-delighted. (reply_01 is the brief's own KNAVE line; 'Did you just' is the whole joke.)")+
mk("vo_tan_knight","TANNER",tk,"happy","Pompous. Voice goes up at the end like a trumpet that isn't sure.")+
mk("vo_tan_greek","TANNER",tg,"happy","Grand, then a tiny wobble on the second half.")+
mk("vo_tan_flinch","TANNER",fl,"surprised","Only if athletic ≥ 1. Eyes on the shoulders. Voice drops half an octave, then jumps back.")+
mk("vo_tan_idle","TANNER",idl,"annoyed","Impatient. Foot-tapping energy.")+
mk("vo_tan_yield","TANNER",yl,"surprised","One knee down. Defeated, but he is enjoying the drama a little.")+
mk("vo_tan_redface","TANNER",pl,"annoyed","After Point & Laugh at a defeated Tanner\\*. Indignant, red-faced, half a laugh hiding in it."),"09 F2, F5")

pk = ["I dub thee... *Sir Jules the Kind.*","Arise, Sir Jules! Of the cafe steps!","By the power of this baguette, I knight thee.","You're the bravest guy I've ever met. I've met, like, six guys.","Sir Jules, Defender of Bags!","I'd give you a sword, but I only have bread.","Please accept this baguette as a token of my gratitude.","*Arise,* Sir Jules! ...Sorry, I got excited."]
jw = ["Order is restored. The bag is safe. The cafe may resume its latte.","That was a *very* mild adventure.","The Lord of the Steps is now the Lord of the *Side* Steps.","I'd like a medal. Or a sandwich.","Another day, another railing.","Somebody tell the bards.","I'll be at the cafe if you need me.","Victory. Briefly. Then lunch.","That's what happens when you mess with a knight with a hoodie."]
sec("H","Pip\\* knights Jules, and Jules's victory lines",
"Pip\\* is a first-year, sincere to a fault, and just got his bag back. **He is the least cynical voice in the game.** Never mocked.",
mk("vo_pip_knight","PIP",pk,"happy","Wide-eyed, a little breathless. Taps each shoulder with the baguette.")+
mk("vo_j_win","JULES",jw,"laugh","Dry, a little out of breath. A man who knows he is being ridiculous and doesn't mind."),"09 F5")

# ---------- PART 4 Mara ----------
def mara_rows(prefix, pairs, mood, note):
    return [(f"{prefix}_{k}","MARA",l,mood,n or note) for k,l,n in pairs]
A_script=[("thumbs_s1","Thumbs up. Baseline. Five out of ten.",""),("thumbs_s2","Safe. Boring. Appreciated.",""),
("laugh_s1","Point & Laugh. 3/10. Who are we laughing at?","Cool. Slight frown."),("laugh_s2","Don't point at the customers.","Firm, small warning."),
("victory_s1","Victory Pose. 5/10. What did you win?",""),("victory_s2","Big energy. No receipt.","Dry. A small smile in the voice."),
("salute_s1","Heroic Salute. 6/10. Crisp. A little military.",""),("salute_s2","A salute? In my cafe? ...Permission granted.","Mock-formal. Gives in with a small laugh."),
("bow_s1","Dramatic Bow. 8/10. That's a *bow*.","Impressed, in spite of herself."),("bow_s2","Wow. A bow. Thank you, sir.","Sincere. Still scoring in her head."),
("shrug_s1","Shrug. 4/10. Use your words, new kid.",""),("shrug_s2","Efficient. Not impressive.","")]
A_fam=[("thumbs_f1","Thumbs up. 6/10. Warm, reliable, bread-and-butter.",""),("thumbs_f2","A thumb with substance. 7/10.",""),
("laugh_f1","Point & Laugh. 4/10. Funny gesture, wrong room.","Playful. She dislikes it but doesn't pull back."),("laugh_f2","You can point, but you can't point *here*.","Playful."),
("victory_f1","Victory Pose. 6/10. Needs more cape.",""),("victory_f2","Victory Pose: loud, proud, a little sweaty. 7/10.",""),
("salute_f1","Heroic Salute. 8/10. You can do that again, Sir Jules.","Warm. Real approval."),("salute_f2","(salutes back with a spoon) At ease, soldier.","Light and quick. The spoon is the joke."),
("bow_f1","Dramatic Bow: 9/10. I will think about it all week.","Her favorite. Soft, slightly stunned."),("bow_f2","That's the hand thing. I like the hand thing. 9/10.","Delighted."),
("bow_f3","Dramatic Bow. 9/10. Fart: disqualified.","The Fable joke. Perfect poker face. **Plays on 1 in 8.**"),
("shrug_f1","Shrug. 5/10. You can do better. You *can*.","Encouraging. A little teacherly."),("shrug_f2","A shrug with feeling. 6/10.","")]
B_rows=[("thumbs","(a small nod) Mm.","Take B. A small vocal, almost no words."),("laugh","Mm.","Take B. One eyebrow raised. Neutral."),
("victory","Okay. Good.","Take B."),("salute","Good salute.","Take B. A tiny smile in the voice."),
("bow","(one real laugh) That one, I like.","Take B. The only time Mara actually laughs on the wheel. Short and unplanned."),("shrug","Fair.","Take B.")]
sec("I","Mara's gesture ratings, Take A \"Coach\" (Scripted tier) PRIORITY 1",
"**C17 is open: Take A scores out loud, Take B nods.** Both are voice-sheet ready. Scripted tier is cooler and shorter. Cafe voice: low-key, crisp, quick. The numbers are always spoken as words, never as digits.",
mara_rows("vo_mara_a",A_script,"speak","Take A (Coach). Crisp, scoring-card voice. Numbers spoken as words."),"09 C4")
sec("J","Mara's gesture ratings, Take A \"Coach\" (Familiar tier, full score card) PRIORITY 1",
"Same scorecard, warmer. She never gives 10/10. **No Fart on the wheel; it lives only in her rulebook line.**",
mara_rows("vo_mara_a",A_fam,"speak","Take A (Coach), familiar. Warmer, with a little tease."),"09 C4")
sec("K","Mara's gesture reactions, Take B \"Keeper\" PRIORITY 1",
"Take B: no scores. A quiet reaction per gesture. Keep these under 1 second. For Take B, **most are sound-and-look**, not speech: use the gibberish as a murmur.",
mara_rows("vo_mara_b",B_rows,"hmm","Take B (Keeper)."),"09 C4")

# ---------- PART 5 Hearing ----------
dc=["Nobody rides the last bus.","The sensor counts are accurate.","Data never lies, and neither do I.","We've run the numbers. The numbers are *clear.*","I have a sign. It says 'University.' That's evidence enough.","The bus is empty. I've *seen* it. Once. From a car.","I'm told the bus has a *ghost.* I don't believe in ghosts or buses.","I'm a very busy man. Please keep it brief."]
sec("L","The dean's claims (`hearing.dean.claim`) PRIORITY 1",
"The dean is a pompous, unnamed placeholder (no villain, C09). **Claims 1 and 2 are the brief's two claims** and the player must answer them with evidence cards. Delivery: self-assured, a man who has never been wrong in a meeting.",
mk("vo_dean_claim","DEAN",dc,"speak","Pompous, unhurried. A small pause before the last word."),"09 H2")
dw=[("vo_dean_wobble_01","DEAN","...That's a very good point.","hmm","Said quietly, to himself. A first crack."),
("vo_dean_wobble_02","DEAN","I... may have been hasty.","surprised","His voice breaks very slightly on 'hasty'."),
("vo_dean_wobble_03","DEAN","(a small gasp) Hm!","surprised","Plays with the thunderclap. This is MELON's missing 'dean thunderclap voice moment'."),
("vo_dean_wobble_04","DEAN","(clears throat, twice) Ahem. AHEM.","annoyed","Regroups. Fools nobody."),
("vo_dean_shrug_01","DEAN","Interesting. Irrelevant.","annoyed","Waves it away. Smug."),
("vo_dean_shrug_02","DEAN","Noted.","annoyed","Means 'forgotten.' Flat."),
("vo_dean_shrug_03","DEAN","(a thin smile) Is that all?","hmm","Not kind. Lets it hang.")]
sec("M","The dean: wobble and shrug-off PRIORITY 1",
"`hearing.dean.wobble` plays when a **correct** card lands (with the tiny thunderclap and the toupée lift). `hearing.dean.shrug_off` plays on a weak card, gentle and never scolding. Narration-only entries in 09 H3 and H4 are UI text; see file 12.",
dw,"09 H3, H4")
gus=["Twenty-eight nights I sailed that loop, like Odysseus…","Ten stops, one driver, no Wi-Fi. That's an *odyssey.*","I've seen the nurses, the bakers, the dishwashers. The Sirens don't ride this bus. They go by taxi.","I've steered through fog, rain, and a very confused moose. All for the people.","My clipboard is my compass. My bus is my ship.","I've logged every rider. Names, faces, snacks.","The last bus doesn't leave. It *sails.*","Every night, the same route. And every night, a different story.","I don't need a sensor. I need *eyes.*","You know what the dean's seen? A map. You know what I've seen? The *sea.*","I'm not saying I'm a hero. I'm saying I'm *consistent.*","They call it the ghost bus. I call it the *good* bus."]
sec("N","Gus\\* the driver's epic voyage (`interview.gus.odyssey`) PRIORITY 1",
"MELON listed 'Gus's voyage speech' as missing. These twelve lines are the pool; **they are also meant to be strung together** as one speech (see the 'voyage speech' in the next block). Gus: gravel, patience, twenty-two years of tally marks. He believes every word and also knows it's funny.",
mk("vo_gus_odyssey","GUS",gus,"speak","Slow, warm, gravelly. He lets each line land."),"09 H5")
voy="Twenty-eight nights I sailed that loop, like Odysseus, but with more potholes. Ten stops, one driver, no Wi-Fi. I've seen the nurses, the bakers, the dishwashers. The Sirens don't ride this bus. They go by taxi. My clipboard is my compass. My bus is my ship. And the dean? The dean's seen a map. I've seen the *sea.*"
sec("O","Gus\\*'s full voyage speech (one take, about 20 seconds) `[NEW, needs Issac OK]`",
"A **single continuous take** MELON can use for the interview and the Hearing's emotional peak. It is built from `interview.gus.odyssey` and the Odysseus line in the real lab-sample clip. It is allowed to run. **Delivery:** start low and plain, build a little pride, end quiet. No joke on the last line.",
[("vo_gus_voyage_full","GUS",voy,"speak","One take, 18–22 s. Start low; a little pride in the middle; the last line quiet and unhurried.")],"09 H5, audio gap list")
hr_win=["The tribunal rules: the bus stays. The dean's toupée stays too, for now.","Order restored. The last bus lives to sail another night.","Zeus nods. The mural nods. Everybody nods.","Verdict: the bus runs. The riders count.","A victory for the clipboards. And the closers."]
hr_part=["A good start. The dean is shaky, but standing.","One claim stands, one falls. Revise, and finish the job.","The tribunal is *interested.* Give it more.","Half a win is still a win. Half."]
hr_none=["Nothing yet. The dean is smug. Go find some evidence.","The tribunal listens politely. Then looks at its watch.","You've got a point. Now you need a *proof.*","Try again. The clipboard is waiting.","Not yet. But you can revise. Once.","A gentle nudge: ride the bus, ask Gus\\*, run the parser."]
sec("P","The Herald: Hearing results and revision prompt (narrator) PRIORITY 2 `[NEW, needs Issac OK]`",
"An optional **Herald** (a tribunal clerk, a placeholder voice, MELON can use a townsfolk babble) reads the result line. Without a voice they stay as on-screen text. Cardboard-Zeus-tribunal energy. Never scolding.",
mk("vo_herald_win","HERALD",hr_win,"happy","A proud town-crier. The last syllable rises.")+
mk("vo_herald_partial","HERALD",hr_part,"hmm","Encouraging, a little formal.")+
mk("vo_herald_none","HERALD",hr_none,"hmm","Kind. A small shrug in the voice. Never smug.")+
mk("vo_herald_revise","HERALD",["You get one chance to revise. Use it wisely.","Rewrite. The evidence you missed is highlighted.","One more draft. Make it count.","The tribunal grants a revision. Don't waste it."],"hmm","Warm and a little weighty."),"09 H6")

# ---------- PART 6 bonus (Izack and tabletop) ----------
sec("Q","Bonus: Professor Izack Thorne (file 14, the four sample lines) PRIORITY 2",
"MELON already has Izack's Kokoro samples (slow, soft, warm). These are the first lines from file 14. Voice notes: **Fable-funny, a little tired, never in a hurry.** Pause before the punchline.",
[("vo_izack_door","IZACK","Door's open. It's always open. The hinge is the only thing in this building that needs calibrating, and I've given up.","speak","Unhurried. The last clause is the joke; let it land."),
("vo_izack_for","IZACK","Don't tell me what the program does. Tell me what it's *for*.","speak","The scene's key line. Soft, curious, not a lecture."),
("vo_izack_next","IZACK","The question isn't 'am I allowed to stay here forever.' It's 'what would I like to do next?'","speak","Warm. Almost a private aside."),
("vo_izack_mug","IZACK","That one's waiting for somebody.","hmm","The quiet beat. No smile. No music. Leave a long room-tone tail."),
("vo_izack_chalk","IZACK","I once spent a whole week patting my pockets for chalk. Chalk means I can write an equation. An equation means the world is still something I can think about.","speak","Wry, then sincere on the last sentence."),
],"14")
sec("R","Bonus: tabletop night (file 15, the four sample lines) PRIORITY 3",
"The Pixel Pit's back table. Theo\\* as DM. Everything here is warm and silly except the quiet beat.",
[("vo_tt_sit","THEO","Sit anywhere. The chairs are all the same chair. It's a very long meeting.","speak","Deadpan welcome."),
("vo_tt_baguette","THEO","Pip's baguette is a *legendary weapon* now. Respect.","happy","Reuse of the Respect take. Mock-grand then flat."),
("vo_tt_dragon","THEO","She's not mean. She's behind on her rent. What would you like to do?","speak","Warm, matter-of-fact. The question is sincere."),
("vo_tt_trick","THEO","That's the whole trick.","hmm","Quiet beat. No joke. Lower voice. Let the silence after it breathe."),
("vo_pip_mini","PIP","Can I be a knight? I have a baguette I can use as a mini.","happy","Sincere, a little breathless."),
],"15")
