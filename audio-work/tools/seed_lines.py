"""Seeds voice/lines.csv — the ONE editable script for all real-speech voice lines.
  python3 seed_lines.py          -> writes ../voice/lines.csv only if it does not exist yet
  python3 seed_lines.py --force  -> rebuilds it from scratch (OVERWRITES hand edits; a .bak copy is kept)
Rows come from (1) docs/writing/11_vo_scripts.md (New Bot 1's drafts, NOT reviewed by Issac) and
(2) the PLACEHOLDER townsfolk lines below (written by MELON DIABLO as stand-ins; replace freely).
After seeding, edit lines.csv by hand (or merge in lines from research/voice_line_sources_*.md) and run make_lines.py."""
import csv, os, re, shutil, sys
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CSV = os.path.join(A, "voice", "lines.csv")
DOC = os.path.join(A, "..", "docs", "writing", "11_vo_scripts_v2.md")   # tightened v2 (260 rows); v1 is the longer draft
AUD = os.path.join(A, "..", "docs", "writing", "audio", "auditions_eleven")   # 27 ElevenLabs v3 audition clips already rendered by New Bot 1
FIELDS = ["id", "speaker", "text", "context", "mood", "status", "source", "group", "tagged", "engine", "el_voice", "el_src"]
SPEAKER_MAP = {"COURT": "herald"}   # COURT = a kind clerk with a gavel; uses the HERALD voice

# ---- townsfolk: placeholder writing by MELON DIABLO (PG, playful college town) -----------------------------------
# speaker -> {category: [lines]}.  Categories: greet (walk up / say hi), bump (you bump into them), idle (overheard
# muttering), react (something silly happens), walkby (a remark as you pass).
NPC = {
 "maya": {  # chatty sophomore, always late
  "greet":  ["Hey! Oh, hi! Sorry, I'm running late again.", "Morning! Is it still morning? It feels like morning."],
  "bump":   ["Whoa! Watch the coffee!", "Oops! My bad, totally my bad."],
  "idle":   ["Where did I put my student ID?", "Okay, five minutes to get across campus. I can do this.", "Why are all the good classes at eight in the morning?"],
  "react":  ["Did you see that? Tell me you saw that.", "Okay, that was actually kind of amazing."],
  "walkby": ["Nice day for it, whatever it is.", "I heard there's free pizza on the quad."]},
 "priya": {  # studious, stressed, kind
  "greet":  ["Oh, hello! Do you know if the library is open yet?", "Hi there. Have you started the reading? Please say no."],
  "bump":   ["Careful! These notes are color coded.", "Oh! Sorry. I wasn't looking. I never look. That's the problem."],
  "idle":   ["Chapter nine, chapter ten, chapter eleven. Okay. Okay.", "I'm going to start studying tomorrow. For real this time.", "Three exams in one week. That's just rude."],
  "react":  ["Oh my gosh, I need to sit down.", "That is not in the syllabus."],
  "walkby": ["Good luck with your essay, whatever it's about.", "If you see a missing highlighter, it's mine."]},
 "june": {  # laid-back skater, says dude a lot
  "greet":  ["Hey, what's up? Nice vibes today.", "Yo! Beautiful afternoon, right?"],
  "bump":   ["Easy there, friend!", "Whoa, no worries. We're cool."],
  "idle":   ["Just rolling along. Nowhere to be.", "Man, this hill is so much bigger on the way back.", "I should really fix my skateboard. One day."],
  "react":  ["Okay, that was awesome.", "Dude. Did that really just happen?"],
  "walkby": ["Watch out for the pigeons. They're organized.", "Great day to skip the shortcut."]},
 "ruby": {  # theater kid, dramatic
  "greet":  ["Greetings, traveler! Care to buy a ticket to our spring show?", "Ah, a fellow wanderer of the quad! Welcome!"],
  "bump":   ["Gasp! I have been struck!", "How dare you! ...Just kidding. Hi."],
  "idle":   ["To be, or not to be, late for rehearsal.", "Darling, the lighting out here is simply wonderful.", "I'm practicing my dramatic exit. Watch this."],
  "react":  ["Oh, the drama! I love it.", "Somebody write that down. It's pure theater."],
  "walkby": ["The world is a stage, and this is the lobby.", "Break a leg, friend. Metaphorically."]},
 "kai": {  # gamer, sleepy
  "greet":  ["Hey. Do you know a good place for breakfast at noon?", "Oh, hey. I've been up all night. Not studying, though."],
  "bump":   ["Ouch! Hey, I was in the middle of a combo.", "Oh, sorry. I thought you were an N P C."],
  "idle":   ["One more level. Then I'll go to class.", "I need a nap. A big, big nap.", "Do energy drinks count as breakfast?"],
  "react":  ["Okay, that was a critical hit.", "No way. That's a secret ending."],
  "walkby": ["Nice moves. Ten out of ten.", "If you find a controller, it's probably mine."]},
 "omar": {  # friendly, loves food
  "greet":  ["Hey, friend! Have you tried the new tacos by the fountain?", "Good morning! Have you eaten? You look hungry."],
  "bump":   ["Careful, careful! I'm carrying lunch for four.", "Oh, no worries! The fries survived."],
  "idle":   ["I wonder what's for dessert today.", "Tacos for lunch, pizza for dinner. It's a balanced diet.", "Is it too early for a second breakfast?"],
  "react":  ["That deserves a snack.", "Oh, wow! Somebody get this person a sandwich."],
  "walkby": ["The cafe has fresh cookies. Just saying.", "Try the soup. Trust me."]},
 "felix": {  # jock-ish but sweet
  "greet":  ["Hey, buddy! Great day for a jog, huh?", "What's up, champ? Nice hustle out there."],
  "bump":   ["Whoa, nice tackle! Kidding. You okay?", "Hey, watch it, chief! Just kidding. Mostly."],
  "idle":   ["Stretch, stretch, and stretch some more.", "Twenty push-ups before lunch. Maybe ten.", "Who left a sock on the bleachers again?"],
  "react":  ["That's some serious form!", "Okay, I'm impressed. Really."],
  "walkby": ["Keep it up, you've got this.", "Don't forget to drink water!"]},
 "leo": {  # nerdy, excited about facts
  "greet":  ["Oh, hello! Fun fact, this fountain is older than the whole campus.", "Hi! Did you know pigeons can recognize faces?"],
  "bump":   ["Oh! Excuse me. Physics lesson: that was an inelastic collision.", "Oops! Sorry, I was calculating something."],
  "idle":   ["Eleven times thirteen is one forty three. Easy.", "I should write this down. I should write everything down.", "Somebody once told me the library has a secret room."],
  "react":  ["That's statistically very unlikely!", "Fascinating. Truly fascinating."],
  "walkby": ["Look up! The clouds are doing something interesting.", "The shortcut through the garden saves ninety seconds."]},
 "ottilie": {  # warm older townsperson
  "greet":  ["Well, hello there, dear. Lovely day for a walk.", "Good morning, young one. Have you had your tea?"],
  "bump":   ["Oh my! Steady on, dear.", "Goodness me, you gave me a start."],
  "idle":   ["In my day, this fountain actually had water.", "I do love watching the students rush about.", "Now, where did I leave my umbrella?"],
  "react":  ["Well, I never. How delightful!", "Bless my soul. What a funny town this is."],
  "walkby": ["Mind the pigeons, dear. They know what they want.", "Do take a scarf. It gets breezy by the harbor."]},
 "hale": {  # grumpy-but-lovable older man
  "greet":  ["Hmph. Good day to you, I suppose.", "Ah, a young person. Do you know how to fix a bench?"],
  "bump":   ["Hey, hey, hey! Mind where you're going!", "Ah! Watch the knees, young one!"],
  "idle":   ["Kids these days and their speedy little scooters.", "I've been feeding these pigeons for thirty years.", "Hmph. They moved my bench again."],
  "react":  ["Well, I'll be. That's something.", "Hmph. Not bad. Not bad at all."],
  "walkby": ["Walk, don't run. The stairs don't care how late you are.", "Back in my day, we had one bus and it was always on time."]},
 "barista": {  # cafe-row regular energy
  "greet":  ["Welcome to Cafe Row! What can I get started for you?", "Hi there! Fresh pastries just came out."],
  "bump":   ["Careful, hot cup!", "Oh! No worries, I've got it. Almost."],
  "idle":   ["Large oat latte for Tyler. Tyler, your latte!", "We're out of the blueberry muffins. Again.", "Another day, another thousand coffees."],
  "react":  ["Okay, that deserves a free cookie.", "I'm going to be telling this story all week."],
  "walkby": ["Come by for a coffee later!", "Today's special is cinnamon."]},
 "rider": {  # a bus-stop commuter
  "greet":  ["Hey. Do you know if the bus is running late?", "Morning. Are you waiting for the ten fifteen too?"],
  "bump":   ["Oh, sorry! I'm half asleep.", "Hey, watch it! Oh, it's okay."],
  "idle":   ["The bus is probably coming. Probably.", "I should have left earlier. I say that every day.", "Is that the bus? No. That's a truck."],
  "react":  ["Now that is a story for the ride home.", "Ha! Worth the wait."],
  "walkby": ["If you see the bus, wave at it for me.", "Nice shoes! Great for standing around."]},
}
# overheard two-person snippets: (group id, [(speaker, line, mood)...])
SNIPS = [
 ("snip_01", [("maya", "Did you finish the reading?", "speak"), ("priya", "I finished the title. Does that count?", "laugh")]),
 ("snip_02", [("kai", "I think the vending machine owes me a dollar.", "speak"), ("leo", "Statistically, the vending machine owes everyone a dollar.", "speak")]),
 ("snip_03", [("omar", "Pizza or tacos for lunch?", "speak"), ("felix", "Yes.", "happy")]),
 ("snip_04", [("june", "Wait, is that a knight over by the fountain?", "surprised"), ("ruby", "It's probably the drama club. Probably.", "speak")]),
 ("snip_05", [("ottilie", "Have you seen my umbrella, Mr. Hale?", "speak"), ("hale", "It's on your head, Ottilie.", "hmm"), ("ottilie", "Oh! So it is.", "laugh")]),
 ("snip_06", [("barista", "Large latte for the person who ordered ten minutes ago!", "speak"), ("rider", "That was me! I forgot about me.", "laugh")]),
 ("snip_07", [("priya", "I've been awake for twenty hours.", "speak"), ("maya", "Same. Want to get a coffee and complain about it?", "happy")]),
 ("snip_08", [("kai", "I saw a pigeon steal a whole sandwich today.", "speak"), ("omar", "Which sandwich? Was it the turkey one?", "surprised")]),
 ("snip_09", [("felix", "Race you to the library steps!", "happy"), ("leo", "That's not a good idea. I'd lose, and also, it's uphill.", "speak")]),
 ("snip_10", [("ruby", "Tonight we perform the whole play in one breath.", "happy"), ("june", "Cool. I'll bring a snack and a stopwatch.", "speak")]),
 ("snip_11", [("hale", "The bus used to be on time.", "hmm"), ("rider", "When was that?", "speak"), ("hale", "Nineteen ninety-eight. It was glorious.", "speak")]),
 ("snip_12", [("maya", "Did you hear that the dean is giving a speech today?", "speak"), ("leo", "I hope it's short. Or that there are cookies.", "speak")]),
]

def clean(t):
    t = re.sub(r"\([^)]*\)", " ", t)                    # stage directions are not spoken
    t = t.replace("\\*", "").replace("*", "").replace("_", " ")
    t = t.replace("&", "and").replace("9/10", "nine out of ten").replace("0.71", "point seven one")
    t = re.sub(r"(\d+)/(\d+)", r"\1 out of \2", t)
    return re.sub(r"\s+", " ", t).strip()

def doc_rows():
    out = []
    for ln in open(DOC, encoding="utf-8"):
        m = re.match(r"\|\s*`(vo_[^`]+)`\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*(.*?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.*?)\s*\|\s*$", ln)
        if not m: continue
        i, spk, plain, tagged, _gib, ml, notes = m.groups()
        spk = spk.replace("\\*", "").strip()
        text = clean(plain)
        if not re.search(r"[A-Za-z]{3}", re.sub(r"\b[Hh]+[Nn]+[Gg]*\b", "", text)) or re.fullmatch(r"(?i)(h+n+g+h*|ha!? ?ha!?|oof|ow)[.!]*", text):
            continue        # pure effort grunts: not real speech, left out (see README)
        mood = ml.split("\u00b7")[0].strip()
        out.append(dict(id=i, speaker=SPEAKER_MAP.get(spk, spk).lower(), text=text,
                        context=re.sub(r"\s+", " ", notes)[:140], mood=mood, status="DRAFT by New Bot 1 (docs/writing/11_vo_scripts_v2.md); Issac has not reviewed",
                        source="docs/writing/11_vo_scripts_v2.md", group="", tagged=tagged.strip("` "), engine="kokoro", el_voice="", el_src=""))
    return out

# ---- extra lines taken from research/voice_line_sources_peyton.md (quotes of existing drafts; Issac has not reviewed) ----
PEY = "research/voice_line_sources_peyton.md"
PEYTON = {
 "dot":    ["Dryer four eats quarters. Don't fight it. It wins.", "Somebody washed a red hoodie with whites again.", "You're the kid upstairs? Keep the couch noise down.", "Folding is meditation. Don't tell anyone."],
 "rex":    ["Can't talk. Personal best.", "Stretching. Want to race to the bus stop? ...Kidding.", "Pheidippides ran twenty-six miles. I'm doing three. Respect the three.", "On your left! Also your right! I'm very fast!"],
 "rafa":   ["Seven across. Greek hero, four letters, weak heel. ...Steve?", "Night classes, day job. Sleep is a rumor.", "Ohhh."],
 "benji":  ["One oat-milk-half-caf-extra-hot-no-foam. Wait, yes foam. Oh no.", "Oh, thank the gods.", "Oat milk's on the left. Or right. ...Left.", "I've only dropped two cups today. Personal best.", "Hi! I'm Benji. I'm new. Please be kind to the milk.", "Thank you, napkin dispenser. ...Sorry. Habit."],
 "ines":   ["Welcome to the Old Mill Square Free Library. Quiet voices, loud thoughts, no food near the epics.", "New face. Wonderful. Everything here is free and nearly all of it is true.", "Good timing. The ladder and I were just having words.", "Still here! The ladder is arguing about the alphabet!", "Sorry. The ladder won. Don't tell it. Here you go."],
 "ottilie":["Morning! I count the buses from this porch. Tell the dean I said so.", "In my day this was all video stores. And we liked it.", "I've outlived three deans. I'll outlive this one.", "Athena's owl is out. The right cards are glowing. Shh."],
 "ski":    ["Floor: not sticky! Heroes have died in stickier mazes."],
 "amari":  ["I'm not mad. I'm just thorough.", "I'm always nice. I'm also thorough."],
 "holland":["It's a pass. Don't push it."],
 "dana":   ["Boring. Approved."],
 "trey":   ["I felt that in my molars."],
 "pell":   ["A throne is not an exit."],
 "oracle": ["The Oracle has seen your work. She says: Huh. Okay."],
 "townsfolk": ["Is it the university or the community college? I say the college. Safe.", "Bus was on time yesterday. Weird. Suspicious.", "The gulls stole my fries again. They're organized now.", "Get off where the video store used to be. That's how everyone gives directions.", "Town council tonight. Bus schedule's on the agenda. Again.", "Bus late. Song early."],
}
# generic-townsfolk lines are spread across a few of the placeholder townsfolk voices
TOWN_VOICES = ["maya", "hale", "june", "priya", "ottilie", "kai"]
# frat guys at the coal chute: nothing written yet, so these are PLACEHOLDER lines by MELON DIABLO (PG slapstick)
FRAT = {"frat_a": ["Whoa, whoa. Not through here, pal.", "This chute is for coal. And us. Mostly us.", "Okay, okay. You win. The chute is yours."],
        "frat_b": ["Hey! Private entrance! Very private!", "Do you know how long it took to get that sign crooked?", "Fine. Go ahead. But wipe your feet."]}

# the 27 ElevenLabs v3 audition clips (already generated; reused here at no extra credit). clip -> (row id, speaker, plain, tagged, ElevenLabs voice)
AUDITIONS = [
 ("jules_1","vo_tk_knight_01","jules","Unhand the satchel, foul knave!","[dramatic, mock-heroic, projecting] UNHAND the satchel... [excited] foul KNAVE!","Carl"),
 ("jules_2","vo_j_win_01","jules","Order is restored. The bag is safe. The cafe may resume its latte.","[deadpan, quietly pleased] Order is restored. The bag is safe. [dry chuckle] The cafe... may resume its latte.","Carl"),
 ("jules_3","vo_tk_greek_02","jules","Hades called. He says the line for you is short.","[dry, smirking] Hades called... [mischievously] He says the line for you is SHORT.","Carl"),
 ("mara_a_1","vo_mara_a_bow_f3","mara","Dramatic Bow. Nine out of ten. Fart: disqualified.","[crisp, judge-like, a hint of amusement] Dramatic Bow. Nine out of ten. [dry] Fart... disqualified.","Jennifer"),
 ("mara_a_2","vo_mara_a_thumbs_s1","mara","Thumbs up. Baseline. Five out of ten.","[flat, businesslike] Thumbs up. Baseline. [slight sigh] Five out of ten.","Jennifer"),
 ("mara_a_3","vo_mara_a_salute_s2","mara","A salute? In my cafe? Permission granted.","[arch, secretly delighted] A salute? In my cafe? [softly] ...Permission granted.","Jennifer"),
 ("mara_b_1","vo_mara_b_shrug","mara","Fair.","[quiet, understated, a small nod in the voice] Fair.","Julia"),
 ("mara_b_2","vo_mara_b_bow","mara","That one, I like.","[soft, low] That one... [quiet laugh] I like.","Julia"),
 ("mara_b_3","vo_mara_b_thanks","mara","Thanks for riding.","[whispers, warm] ...Thanks for riding.","Julia"),
 ("theo_1","vo_theo_respect_06","theo","Respect. The couch respects you too.","[deadpan, slow, deep] Respect. ...The couch respects you too.","Roger"),
 ("theo_2","vo_tt_trick","theo","That's the whole trick.","[low, quiet, sincere] That's the whole trick.","Roger"),
 ("theo_3","vo_tt_dragon","theo","She's not mean. She's behind on her rent. What would you like to do?","[gently amused, unhurried] She's not mean. She's behind on her rent. [warm] What would you like to do?","Roger"),
 ("izack_1","vo_izack_door","izack","Door's open. It always is. The hinge needs calibrating. I've given up.","[warm, wry, unhurried] Door's open. It always is. [sighs] The hinge needs calibrating... [soft laugh] I've given up.","Callum"),
 ("izack_2","vo_izack_mug","izack","That one's waiting for somebody.","[quiet, tender, ancient] That one's... waiting for somebody.","Callum"),
 ("izack_3","vo_izack_for","izack","Don't tell me what the program does. Tell me what it's for.","[gently curious, playful] Don't tell me what the program DOES. [leaning in] Tell me what it's FOR.","Callum"),
 ("gus_1","vo_gus_odyssey_06","gus","I've logged every rider. Names, faces, snacks.","[gravelly, proud, slow] I've logged every rider. Names... faces... [chuckles] snacks.","Bill"),
 ("gus_2","vo_gus_odyssey_12","gus","They call it the ghost bus. I call it the good bus.","[low, deadpan] They call it the ghost bus. [warm] I call it the GOOD bus.","Bill"),
 ("gus_3","vo_gus_odyssey_07","gus","The last bus doesn't leave. It sails.","[quiet, grand, steady] The last bus doesn't leave. ...It sails.","Bill"),
 ("dean_1","vo_dean_claim_05","dean","I have a sign. It says University. That's evidence enough.","[pompous, plummy, self-satisfied] I have a sign. It says 'University.' [smugly] That is evidence ENOUGH.","Arthur"),
 ("dean_2","vo_dean_claim_06","dean","The bus is empty. I've seen it. Once. From a car.","[stuffy, declarative] The bus is empty. I've seen it. [clears throat] Once. ...From a car.","Arthur"),
 ("dean_3","vo_ht_r2_break_machine","dean","A zero, while people boarded. Then the machine isn't accurate. It's merely confident.","[flustered, then composed] A zero... while people boarded. [clears throat] Then the machine isn't ACCURATE. [dry] It's merely... confident.","Arthur"),
 ("court_1","vo_ht_recess_1","herald","The court has run out of patience and biscuits. Recess.","[dry, official, hidden smile] The court has run out of patience... and biscuits. [taps gavel] Recess.","Aurora"),
 ("court_2","vo_ht_sentence_prompt","herald","By ancient custom, the defendant proposes a penalty.","[formal, amused] By ancient custom... the defendant proposes a penalty.","Aurora"),
 ("court_3","vo_ht_tie_1","herald","The vote is tied. By ancient custom, a tie goes to the defendant. Tabled.","[solemn, then a flicker of mirth] The vote is tied. By ancient custom, a tie goes to the defendant. [taps gavel] Tabled.","Aurora"),
 ("ines_1","vo_ines_stacks_go","ines","I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again.","[brisk, delighted with herself] I'll just pop into the stacks. [mischievously] If I'm not back in a minute... assume the card catalog has eaten me again.","Dot"),
 ("ines_2","vo_ines_fade_desk","ines","Back for the first half, are we? The ink went home to the gods. I'll send a runner.","[smug but kind] Back for the first half, are we? [sing-song] The ink went home to the gods. [warm] I'll send a runner.","Dot"),
 ("ines_3","vo_ines_quiet","ines","Some people leave halfway through. They don't come back. I keep their bookmarks.","[quiet, gentle, no joke] Some people leave halfway through. They don't come back. [softly] I keep their bookmarks.","Dot"),
]


# ---- lines from Issac's books, via research/voice_line_sources_books.md (Chief of Staff's list; top-15 first). ADAPTED = campus version of the quote.
# (id, speaker, plain, tagged, ElevenLabs voice, source citation, adapted?)
BOOKS = [
 ("book_01_izack_challenged","izack","Concerned? No. Professionally challenged? Absolutely.","[dry, delighted] Concerned? No. [beat] Professionally challenged? ABSOLUTELY.","Callum","STP Ch. 10 'The Architect's Children' L1995-1996 (entry E01); top-15 #1","verbatim"),
 ("book_02_izack_sandwich","izack","It's a sandwich. It's not a load-bearing wall.","[tired, fond] It's a sandwich. [dry] It's not a load-bearing wall.","Callum","STP interlude 'The Day That Didn't Move' L5278-5284 (E03); top-15 #2","ADAPTED (cut the name Aria)"),
 ("book_03_izack_tuesday","izack","Everyone keeps saying that like it's remarkable. It's Tuesday.","[wry, shrugging] Everyone keeps saying that like it's remarkable. [deadpan] It's... Tuesday.","Callum","STP interlude 'The Day That Didn't Move' L5331-5334 (E08); top-15 #3","verbatim"),
 ("book_04a_izack_shoes","izack","Shoes.","[sharp, parental] Shoes.","Callum","STP interlude L5313-5316 (E06); top-15 #4","verbatim"),
 ("book_04b_student_dimension","lyra","Can't hear you. I'm in another dimension.","[sing-song, cheeky] Can't hear you. I'm in another DIMENSION.","Lily","STP interlude L5313-5316 (E06); top-15 #4","verbatim"),
 ("book_05a_izack_calibration","izack","The calibration was very important.","[fond, a little defensive] The calibration was very important.","Callum","STP Interlude 'Polly's Vigil' (E-entry near L175 of the sources file); top-15 #5","verbatim"),
 ("book_05b_polly_tea","polly","It is always very important. The tea was also very important.","[dry, patient] It is always very important. [deadpan] The tea was also very important.","Alice","STP (same exchange); top-15 #5","verbatim"),
 ("book_06_polly_infrastructure","polly","Buddy, this is a serious universe. We have infrastructure.","[dry, unimpressed] Buddy, this is a serious universe. [beat] We have infrastructure.","Alice","STP Ch. 1 'Protocol Handshake' L153-161 (E22); top-15 #6","verbatim"),
 ("book_07_marcus_wands","marcus","You thought magic would be all wands and fireballs? Incantations and pointy hats?","[amused, teasing] You thought magic would be all wands and fireballs? [deadpan] Incantations... and pointy hats?","Liam","STP Ch. 1 L153-161 (E22); top-15 #7","verbatim"),
 ("book_08_marcus_linkedin","marcus","My LinkedIn is not prepared for this career pivot.","[weary, wry] My LinkedIn is not prepared for this career pivot.","Liam","STP Ch. 3 L558 (E26); top-15 #8","ADAPTED (cut to the punch line)"),
 ("book_09_jorren_grudges","jorren","I keep records and grudges in equal order.","[dry, deadpan] I keep records... and grudges... in equal order.","George","STP Ch. 5 L820-822 (E33); top-15 #9","verbatim"),
 ("book_10_jorren_hall","jorren","Down the hall, second left.","[flat, helpful] Down the hall, second left.","George","STP Ch. 5 L943-945 (E35); top-15 #10","ADAPTED (cut 'Draft')"),
 ("book_11a_marcus_beverage","marcus","I continue to believe this beverage is disciplinary action.","[grim, sipping] I continue to believe this beverage is disciplinary action.","Liam","STP Ch. 7 L1372 (E31); top-15 #11","verbatim"),
 ("book_11b_bram_drink","bram","Drink it anyway.","[gruff, kind] Drink it anyway.","Clyde","STP Ch. 7 L1370-1373 (E40); top-15 #11","verbatim"),
 ("book_12a_nadia_timestamps","nadia","Timestamps are a suggestion, Jorren.","[breezy, unrepentant] Timestamps are a suggestion, Jorren.","Sarah","STP Ch. 18 'The Fractal Proof' L4024-4028 (E44); top-15 #12","verbatim"),
 ("book_12b_jorren_legal","jorren","Timestamps are a legal record.","[stern, dry] Timestamps are a LEGAL record.","George","STP Ch. 18 L4024-4028 (E44); top-15 #12","verbatim"),
 ("book_13_kael_educational","kael","For the record, today's security failures were educational.","[prim, mock-solemn] For the record... today's security failures were [beat] educational.","Charlie","STP Ch. 10 L2028-2032 (E52); top-15 #13","ADAPTED (shorter Kael bark)"),
 ("book_14_rachel_coffee","rachel","There's coffee. It's bad coffee. I stand by it.","[cheerful, stubborn] There's coffee. [beat] It's bad coffee. I stand by it.","Matilda","WIT Ch. 17b 'The Day Off' (entry near L616 of the sources file); top-15 #14","verbatim"),
 ("book_15_waiter_shape","waiter","If you steal from the top, the shape changes.","[matter-of-fact, wise] If you steal from the top... the shape changes.","Daniel","MWM banquet scene (entry near L581 of the sources file); top-15 #15. Book-Mara is NOT cafe Mara; spoken by a waiter here","ADAPTED (waiter instead of book-Mara)"),
]

def book_rows():
    out = []
    for rid, spk, plain, tagged, voice, cite, ad in BOOKS:
        out.append(dict(id=rid, speaker=spk, text=plain, context="line from Issac's books: " + cite, mood="speak",
                        status=f"BOOK LINE ({ad}); Issac has not reviewed", source="research/voice_line_sources_books.md -> " + cite,
                        group="", tagged=tagged, engine="elevenlabs", el_voice=voice, el_src=""))
    return out

def extra_rows():
    out = []
    base = dict(mood="speak", group="", tagged="", engine="kokoro", el_voice="", el_src="")
    for who, lines in PEYTON.items():
        for k, t in enumerate(lines, 1):
            spk = TOWN_VOICES[(k - 1) % len(TOWN_VOICES)] if who == "townsfolk" else who
            out.append(dict(base, id=f"pey_{who}_{k}", speaker=spk, text=t, context=f"ambient bark ({who})",
                            status="from existing writing drafts (quoted in Peyton's notes); Issac has not reviewed", source=PEY))
    for who, lines in FRAT.items():
        for k, t in enumerate(lines, 1):
            out.append(dict(base, id=f"npc_{who}_{k}", speaker=who, text=t, context="coal-chute frat guys (PG slapstick)",
                            status="PLACEHOLDER writing by MELON DIABLO; nothing written yet; replace", source="seed_lines.py"))
    return out

# extra ElevenLabs hero lines for characters without an audition clip: row id -> (tagged text, ElevenLabs voice)
HERO_EXTRA = {
 "vo_tan_knight_07": ("[booming, pompous] BEHOLD, the Lord of the Steps... undefeated! [sheepish, quickly] ...Mostly.", "Jacob L. (Action Hero)"),
 "vo_tan_yield_01": ("[grandly, then deflating] I yield! [dramatic sigh] The Lord of the Steps... ABDICATES!", "Jacob L. (Action Hero)"),
 "vo_pip_knight_03": ("[breathless, earnest, thrilled] By the power of this baguette... [giddy] I KNIGHT thee!", "Jessica"),
 "vo_pip_knight_04": ("[shy, sincere] You're the bravest guy I've ever met. [small laugh] I've met, like... six guys.", "Jessica"),
}

def apply_auditions(rows):
    """Mark the 27 audition lines as ElevenLabs hero lines (clip already exists); add rows that the v2 sheet does not have."""
    by = {r["id"]: r for r in rows}
    for clip, rid, spk, plain, tagged, voice in AUDITIONS:
        src = os.path.join(AUD, clip + ".mp3")
        if rid in by:
            r = by[rid]
        else:
            r = dict(id=rid, speaker=spk, text=plain, context="audition clip with no row in the v2 sheet (file 20 / 17 / 09)", mood="speak",
                     status="DRAFT by New Bot 1 (docs/writing/20_voice_casting.md); Issac has not reviewed", source="docs/writing/20_voice_casting.md",
                     group="", tagged="", engine="kokoro", el_voice="", el_src="")
            rows.append(r); by[rid] = r
        r.update(tagged=tagged, engine="elevenlabs", el_voice=voice, el_src=os.path.relpath(src, A))
    for r in rows:
        if r['id'] in HERO_EXTRA:
            r['tagged'], r['el_voice'] = HERO_EXTRA[r['id']][0], HERO_EXTRA[r['id']][1]
            r['engine'] = 'elevenlabs'
    return rows

def npc_rows():
    out = []
    for who, cats in NPC.items():
        n = 0
        for cat, lines in cats.items():
            for k, t in enumerate(lines, 1):
                out.append(dict(id=f"npc_{who}_{cat}_{k}", speaker=who, text=t, context=f"ambient {cat} bark", mood="speak",
                                status="PLACEHOLDER writing by MELON DIABLO; replace", source="seed_lines.py", group="", tagged="", engine="kokoro", el_voice="", el_src=""))
    for g, turns in SNIPS:
        for k, (who, t, mood) in enumerate(turns, 1):
            out.append(dict(id=f"{g}_{k}", speaker=who, text=t, context="overheard two-person snippet", mood=mood,
                            status="PLACEHOLDER writing by MELON DIABLO; replace", source="seed_lines.py", group=g, tagged="", engine="kokoro", el_voice="", el_src=""))
    return out

if __name__ == "__main__":
    if os.path.exists(CSV) and "--force" not in sys.argv:
        print("voice/lines.csv exists; not touching it (use --force to rebuild)."); sys.exit(0)
    if os.path.exists(CSV):
        shutil.copy(CSV, CSV + ".bak")
    rows = apply_auditions(doc_rows() + npc_rows() + extra_rows()) + book_rows()
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)
    import collections
    print(len(rows), "rows;", dict(collections.Counter(r["speaker"] for r in rows)))
