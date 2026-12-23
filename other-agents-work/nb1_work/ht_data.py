# (key, speaker, line, note)
G = {}
def g(name,title,intro,rows): G[name]=dict(title=title,intro=intro,rows=rows)
g("door","Door check (the Student Union sign; three states) [extra, not in the slot list]","The sign by the hearing-room door counts your cards. Nothing changes if you walk away.",[
("ht.door.ready","COURT","READY: you hold two or more cards. The court is in session.","sign text"),
("ht.door.thin","COURT","THIN: one card. You may go in, or go find another.","sign text"),
("ht.door.empty","COURT","EMPTY: no cards yet. Ride the bus, ask Gus, run the parser.","sign text; matches v7's 'go find some' path")])
g("tut","Tutorial tooltips (COURT; shown once, first hearing only)","`ht.tutorial.1..5`, under 14 words each.",[
("ht.tutorial.1","COURT","Ask more is free. Ask as often as you like.","tooltip 1"),
("ht.tutorial.2","COURT","Show a card to break a shaky statement. Only cards you found.","tooltip 2"),
("ht.tutorial.3","COURT","These laurels are the court's patience. Five leaves a round.","tooltip 3"),
("ht.tutorial.4","COURT","A wrong card costs a leaf. The first one each round is a warning.","tooltip 4"),
("ht.tutorial.5","COURT","Out of leaves means a Recess. A Recess is not the end.","tooltip 5")])
g("r1","Round 1: \"Nobody rides the last bus\" (statements, press, near-misses, break, loop)","Statement 1 is v7's claim (reuse). Statement 2 is the decoy, 3 is the people door, 4 is the joke. Fact tags and fitting cards are in section 4.3 of the spec and in the card table below.",[
("ht.r1.st1","DEAN","Nobody rides the last bus. It runs empty.","v7 claim, REUSE. Weak spot (numbers door): accepts `count`, `riders`."),
("ht.r1.st2","DEAN","The sensors average 0.71 riders a stop. Point seven one. Framed.","DECOY: true but incomplete. Accepts nothing."),
("ht.r1.st3","DEAN","The so-called riders are anecdotes, cousins and rumors. Nothing I can chart.","Weak spot (people door): accepts `riders`."),
("ht.r1.st4","DEAN","The bus is empty. I've seen it. Once. From a car.","JOKE (reuse 09 H2). Accepts nothing."),
("ht.r1.press.1","DEAN","Empty! Entirely! Well, mostly. The chart says so. I haven't, strictly, looked.","press st1: a tell (he hedges)"),
("ht.r1.press.2","DEAN","Point seven one. Accurate to the decimal. Complete? That's a different chart.","press st2: a nudge toward 'true but incomplete'"),
("ht.r1.press.3","DEAN","Names? I don't keep names. Names don't fit on a chart.","press st3: a tell (he changes the subject)"),
("ht.r1.press.4","DEAN","A quick glance. The car was moving. So was the bus. Possibly together.","press st4: a joke"),
("ht.r1.press2.st4","DEAN","It was a nice car.","second press (press ladder), a bigger joke"),
("ht.r1.press2.st3","DEAN","I don't know the riders. I know the average rider. He's lovely. He doesn't exist.","second press st3: a bigger tell"),
("ht.r1.nearmiss.1","DEAN","A fascinating sensor. We are discussing people, not machines. Try again.","wrong card: `sensor_drop`, `lab_receipt` shown at a people statement"),
("ht.r1.nearmiss.2","DEAN","Yes, I assume things. We are discussing riders, not my habits.","wrong card: `dean_unchecked` shown in Round 1"),
("ht.r1.nearmiss.3","DEAN","The chart is true. Does your card say it is also complete?","wrong card on the decoy (st2) or the joke (st4): nudge toward the real doors"),
("ht.r1.break.people","DEAN","People. On the bus. With names, apparently. I may have said 'nobody' broadly.","the wobble after the people door breaks (the numbers door uses v7's good line)"),
("ht.r1.loop.1","DEAN","As I was saying...","after statement 4, the loop gag"),
("ht.r1.loop.2","DEAN","Where was I? Ah yes. The empty bus.","after statement 4, the loop gag")])
g("r2","Round 2: \"The sensor counts are accurate\" (statements, press, near-misses, break, loop)","Statement 1 is v7's opener (not a door). 2 is his own words, 3 the machine door, 4 the joke (reuse 04 eb_d7).",[
("ht.r2.st1","DEAN","And the ridership counts are accurate. The sensor says so.","v7 claim, REUSE. Opener, not a door. Accepts nothing."),
("ht.r2.st2","DEAN","Facilities checks the sensors. Regularly. One assumes.","Weak spot (his own words): accepts `admission`."),
("ht.r2.st3","DEAN","A broken sensor would sound an alarm. It would not quietly log a zero.","Weak spot (machine door): accepts `sensor`, `count`."),
("ht.r2.st4","DEAN","Numbers are the closest thing we have to the gods. They don't lie, and they don't ask for raises.","JOKE, REUSE 04 eb_d7 (19 words; exempt from the 18-word lint). Accepts nothing."),
("ht.r2.press.1","DEAN","The sensor says so. It has never lied to me. We have never discussed it.","press st1: a joke"),
("ht.r2.press.2","DEAN","Who checks? Facilities. I assume. I have not asked. They're Facilities.","press st2: a tell (the admission)"),
("ht.r2.press.3","DEAN","An alarm? Is there an alarm? I've never heard one. Which is what a quiet alarm sounds like.","press st3: a tell"),
("ht.r2.press.4","DEAN","The gods are very accurate. Ask three oracles. They'll agree, vaguely.","press st4: a joke"),
("ht.r2.press2.st4","DEAN","Numbers have never once asked me for a day off. That's loyalty.","second press st4"),
("ht.r2.press2.st3","DEAN","Fine. Perhaps the sensor is shy. Shy is not broken.","second press st3: a bigger tell"),
("ht.r2.nearmiss.1","DEAN","Admirable. But I asked who checks the machine, not who rides it.","wrong card: `closers`, `clipboard_count` shown at the admission statement"),
("ht.r2.nearmiss.2","DEAN","A quote is charming. A quote is not a log.","wrong card: `mara_quote` shown at the machine statement"),
("ht.r2.nearmiss.3","DEAN","A fine card. It has nothing to do with that statement.","wrong card on the opener (st1) or the joke (st4)"),
("ht.r2.break.machine","DEAN","A zero, while people boarded. Then the machine isn't accurate. It's merely confident.","the wobble after the machine door breaks"),
("ht.r2.loop.1","DEAN","As I was saying: numbers, gods, accuracy.","loop gag"),
("ht.r2.loop.2","DEAN","From the top. The sensor is accurate.","loop gag")])
CARDS=[("lab_receipt","Lab: 20 broken rows, real average 4","Twenty sensor failures, all at Cafe Row. With the driver's counts swapped in, the average is over four.","Receipt acquired: twenty broken nights, all at Cafe Row.","The lab doesn't lie. The dean's number was a broken sensor's opinion.","Twenty broken rows. All at Cafe Row. Check the numbers.","`sensor`, `count`","passing the first Python lab (`lab_passed`)"),
("ride_memory","The counter beeps and records nothing","You heard it on the ride: the rider counter beeps at every boarding and writes down nothing.","Memory logged: the counter beeps and records nothing.","You were there. The counter beeped. The page stayed blank.","I rode it. The counter beeps and records nothing.","`riders`, `sensor`","riding with Mara aboard / the driver's counter remark (`heard_bus_detail`)"),
("dean_unchecked","Dean: 'Facilities checks. I assume.'","You asked who checks the sensors. The dean said Facilities, then said he assumes. He never asked.","Quote noted: the dean assumes Facilities checks the sensors.","'I assume' is not a maintenance record. You asked. He didn't.","You said Facilities checks. You assumed.","`admission`","asking the dean 'Who checks the sensors?' (`interviewed_dean`)"),
("mara_quote","Mara: 'Nobody's counting us.'","Mara says the counter reads zero because nobody counts them. She said you could quote her.","Quote acquired: Mara's, with permission, spelled right.","You asked first. Her words carry weight because of that.","Mara says nobody's counting them. I'm quoting her, with permission.","`riders`","asking Mara first (`quoted_mara`)")]
g("cards","Four new cards: label, description, pickup toasts, and the line Jules says when he shows them","`ht.card.<id>.label` (under 45 characters), `.text`, `evidence.pickup.<id>` (2 each), `ht.present.<id>`. The three v7 cards keep their labels and their pickup toasts (09 H1); only their `ht.present` lines are new here.",
 sum([[ (f"ht.card.{c[0]}.label","(card)",c[1],"label, title of the card"),
  (f"ht.card.{c[0]}.text","(card)",c[2],"description, 1 to 2 sentences"),
  (f"evidence.pickup.{c[0]}.1","narration",c[3],"pickup toast"),
  (f"evidence.pickup.{c[0]}.2","narration",c[4],"pickup toast"),
  (f"ht.present.{c[0]}","JULES",c[5],f"shown as a hologram; fits {c[6]}; earned by {c[7]}")] for c in CARDS],[])+[
("ht.present.clipboard_count","JULES","Six riders on the driver's clipboard.","v7 card `clipboard_count`: fits `count`, `riders`"),
("ht.present.sensor_drop","JULES","The sensor read zero while people boarded.","v7 card `sensor_drop`: fits `sensor`"),
("ht.present.closers","JULES","The cafe closers ride it home every night.","v7 card `closers`: fits `riders`")])
g("court","COURT lines: warning, one leaf left, ribbon, Recess, welcome back","The COURT voice (new speaker tag) runs the rules and the Recess. In v7 it can be a caption with the gavel sound. Kind and funny, never scolding.",[
("ht.warning.1","COURT","A card, not a hit. The first one in a round is a warning.","first wrong card in a round: 0 leaves"),
("ht.warning.2","COURT","Not that one. Consider it a friendly cough from the bench.","warning"),
("ht.warning.3","COURT","That doesn't fit. No leaf lost. The court is feeling generous.","warning"),
("ht.warning.4","COURT","Gently. That card belongs somewhere else. Try another.","warning"),
("ht.onelast.1","COURT","One leaf left. The court is, for now, still listening.","at 1 leaf"),
("ht.onelast.2","COURT","One leaf. The mural of Zeus has started to fidget.","at 1 leaf"),
("ht.onelast.3","COURT","Last leaf. Choose kindly. Or choose well. Ideally both.","at 1 leaf"),
("ht.ribbon.1","COURT","You wrote about this. The court allows it. No leaf lost.","wrong but ribboned card: 0 leaves"),
("ht.ribbon.2","COURT","It's in your essay, so the court lets it slide.","ribbon"),
("ht.ribbon.3","COURT","Mentioned in your essay. No penalty. The court appreciates homework.","ribbon (never mentions the essay's wording)"),
("ht.recess.1","COURT","The court has run out of patience and biscuits. Recess.","at 0 leaves"),
("ht.recess.2","COURT","Recess! The court requires a snack and a lie-down.","at 0 leaves"),
("ht.recess.3","COURT","Leaves gone. The court takes five. Please bring biscuits. (Squeak.)","at 0 leaves; the gavel is now a rubber chicken after the first Recess (gag 3, cut if unfunny)"),
("ht.sentence.prompt","COURT","By ancient custom, the defendant proposes a penalty.","Recess: the Socrates gag"),
("ht.sentence.opt.1","JULES (button)","Free lunch at the Union, for life.","harmless penalty 1; its callback bark appears later in a cafeteria"),
("ht.sentence.opt.2","JULES (button)","A stern look from Ottilie.","harmless penalty 2"),
("ht.sentence.opt.3","JULES (button)","Dust the cardboard Zeus.","harmless penalty 3"),
("ht.sentence.react.1","COURT","Denied. But the cafeteria heard you, and so did the soup.","reaction to option 1"),
("ht.sentence.react.2","COURT","Granted. Ottilie's look is terrifying, and she's only warming up.","reaction to option 2"),
("ht.sentence.react.3","COURT","Granted. Zeus hasn't been dusted since the Bronze Age.","reaction to option 3"),
("ht.welcomeback.1","COURT","The court returns, refreshed. Five leaves. Proceed.","back from Recess"),
("ht.welcomeback.2","COURT","Order. Biscuits consumed. Leaves restored. Carry on.","back from Recess"),
("ht.welcomeback.3","COURT","Back in session. The round begins again from the top.","back from Recess")])
g("hints","Hints from the gallery (Ottilie\\* for Round 1, Gus\\* for Round 2; clearer each Recess)","Level 1 names a shaky statement, level 2 names the kind of evidence, level 3 is the owl (the right cards glow).",[
("ht.hint.r1.l1","OTTILIE*","Number three sounds like he's guessing, dear.","Round 1, Recess 1"),
("ht.hint.r1.l2","OTTILIE*","Somebody who actually rides it would know. Think who.","Round 1, Recess 2"),
("ht.hint.r1.l3","OTTILIE*","Athena's owl is out. The right cards are glowing. Shh.","Round 1, Recess 3: owl glow on the shelf"),
("ht.hint.r2.l1","GUS*","Statement two. 'One assumes.' Sounds like nobody asked.","Round 2, Recess 1"),
("ht.hint.r2.l2","GUS*","He never asked Facilities. Who has proof of the machine?","Round 2, Recess 2"),
("ht.hint.r2.l3","GUS*","The owl's out. Right cards glow. You didn't hear it from me.","Round 2, Recess 3: owl glow")])
g("end","Stamps, the tied-vote gag, and the dean's seat","Stamps are fun only and change nothing else. Names can be changed.",[
("ht.stamp.1","COURT","Flawless Owl. Not one leaf lost. The mural is jealous.","no leaf lost in the whole hearing"),
("ht.stamp.2","COURT","Steady Laurel. A few leaves fell. None were lost for good.","1 to 3 leaves lost, no Recess"),
("ht.stamp.3","COURT","Scrappy Knight. Many leaves lost. Honor intact.","4 or more leaves lost, no Recess"),
("ht.stamp.4","COURT","Recess Hero. You rested, returned and won. That's good form.","one or more Recesses (a compliment, not a scold)"),
("ht.tie.1","COURT","The vote is tied. By ancient custom, a tie goes to the defendant. Tabled.","Partial (1 of 2 claims broken)"),
("ht.tie.2","COURT","Tabled, not thrown out. Athena did the same once. She had an owl.","Partial; Eumenides nod"),
("ht.dean.seat.1","COURT","The court names the dean Honorary Keeper of the Counter. He accepts.","after a Strong result: a face-saving title, quiet, no gloating"),
("ht.dean.seat.2","COURT","A seat at the counter is kept for the dean. He seems moved. And confused.","alternate")])
g("step2","Step 2: Round 3, the Question, the tainted card, and the after-lines (about 10 lines)","Round 3 has no meter and does not change the grade. 04 D3 to D5 remain the base; these fill the gaps. The empty stop is now called **Old Clinic** (04 alignment); the spec's card `harbor_end_zero` should be renamed `old_clinic_zero` (the CSV still says Harbor End).",[
("ht.q.shelf","COURT","Izack's question. Choose up to three cards for your answer.","prompt before Round 3 (or PROFESSOR)"),
("ht.close.sensor_drop","JULES","The sensor logged zero while people boarded. The machine couldn't see them.","the one closing line missing from 04 D4"),
("ht.close.dean_unchecked","JULES","The dean's chart is accurate. It's accurately measuring a sensor nobody checked.","adapted from 04 D4's `interviewed_dean` line, to fit this card"),
("ht.q.none","JULES","...The people who, um. Ride it? Probably?","04 D4's opinion-only fallback, confirmed as written"),
("ht.tainted.pre","JULES","I could line up the clinic shifts with the logs. That would prove it.","only if `shift_list` is chosen (04 section E)"),
("ht.tainted.quiet","PROFESSOR","And did the nurses say you could put their shift times in front of a court?","quiet beat: no music, no joke on top; adapted from 04 D5 ('council' became 'court')"),
("ht.tainted.after","OTTILIE*","I could've told you all this from my porch! Item five: the gulls.","life comes back"),
("ht.after.keep","COURT","The motion carries. The last bus runs, pending a sensor repair.","`essay_position = keep`, after a Strong result"),
("ht.after.change","COURT","The loop is shortened. The Old Clinic stop retires. Cafe Row stays.","`essay_position = change`"),
("ht.after.replace","COURT","A small van called Closer Carriage will run from Cafe Row at 23:45.","`essay_position = replace`")])
