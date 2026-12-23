import re
S=open('/workspace/college-hacker-game/docs/writing/09_first_playable_banter.md').read().split('\n')
def esc(t):
    t=t.replace('|','\\|')
    return re.sub(r'(?<![*\w\\])([A-Z][a-z]+)\*(?![*\w])',r'\1\\*',t)
def clean(t):
    t=t.strip()
    t=re.sub(r'\s*\*\([^)]*\)\*\s*$','',t).strip()
    if len(t)>1 and t[0]=='"' and t[-1]=='"' and t.count('"')==2: t=t[1:-1]
    return t
STAR=lambda t: re.sub(r'(?<![*\w\\])([A-Z][a-z]+)\*(?![*\w])',r'\1\\*',t)
rows=[]   # (section, key, text, where)
def add(sec,key,text,where): rows.append((sec,key,esc(text),where))

# ---- gesture labels (C1 table)
for l in S:
    m=re.match(r'^\| `(thumbs_up|point_laugh|victory_pose|heroic_salute|dramatic_bow|shrug)` \| ([^|]+) \| "([^"]+)" \|',l)
    if m:
        k,lab,tip=m.groups()
        add("1","gesture.%s.label"%k,lab.strip(),"Expression wheel: the slice label")
        add("1","gesture.%s.tooltip"%k,tip,"Expression wheel: hover tooltip")
add("1","ui.wheel.title","Expressions","Expression wheel: heading while open (hold to open)")
add("1","ui.wheel.hint","Hold [Q] and pick. Be kind. Or funny.","Expression wheel: footer line **[NEW; key bind is Gamer Grok's]**")
add("1","ui.wheel.blocked","Not at them. Some jokes only go up.","Toast when Point & Laugh is blocked at a first-year or staff **[NEW]**")
add("1","ui.wheel.cooldown","Give them a second.","Toast if the wheel is spammed **[NEW]**")

# ---- parse keyed pools
def where_for(k):
    if k.startswith("gesture.") and k.endswith(".toast"): return "Floating text above Jules when he performs the gesture"
    if re.match(r'gesture\.\w+\.sent\.mara',k): return "Speech bubble from Mara after Jules gestures at her (Take A scores; scripted = early tier, familiar = after tier-up)"
    if re.match(r'gesture\.\w+\.sent\.',k) or k=="gesture.point_laugh.blocked": return "Speech bubble from a nearby NPC (by type) after Jules gestures"
    if k.startswith("gesture.recv"): return "Toast when an NPC gestures at Jules"
    if k.startswith("gesture.spam"): return "Speech bubble when the same gesture is repeated 3+ times"
    if k.startswith("gesture.alone"): return "Toast when Jules gestures with nobody in range"
    if k.startswith("gesture.animal") or k.startswith("gesture.object"): return "Toast when Jules gestures at an animal or object"
    if k.startswith("hangout.invite"): return "Jules's invite line in the hangout prompt"
    if k.startswith("hangout.accept"): return "NPC's accept line"
    if k.startswith("hangout.decline") or k=="hangout.jules_declines": return "Polite decline (never a penalty)"
    if k.startswith("hangout.idle"): return "Idle chatter while seated at a hangout spot (one per 30-60 s)"
    if k.startswith("hangout.ambient"): return "Overheard NPC-to-NPC exchange when Jules is nearby"
    if k.startswith("hangout.stories"): return "Hangout activity: a story (one per visit)"
    if k.startswith("hangout.trivia"): return "Hangout activity: myth trivia intro/outro"
    if k.startswith("hangout.gesture"): return "Hangout activity: gesture host line"
    if k.startswith("hangout.tier_up"): return "Tier-up scene and toast (Familiar unlocked)"
    if k=="taunt.menu": return "Fight: TAUNT step 3-way menu"
    if k=="taunt.knight" or k=="taunt.greek" or k=="taunt.scifi": return "Fight: Jules's TAUNT line, speech bubble"
    if k.startswith("taunt.enemy"): return "Fight: Tanner*'s speech bubble"
    if k.startswith("fight."): return "Fight: toast or speech bubble"
    if k.startswith("move."): return "Moving day: toast"
    if k.startswith("lab."): return "Python lab terminal output"
    if k.startswith("evidence.pickup"): return "Toast when an evidence card is added to the notebook"
    if k.startswith("hearing."): return "Hearing: on-screen line or toast"
    if k.startswith("interview.gus"): return "Interview with Gus*: speech bubble"
    return "see 09"
SEC={"gesture":"2","hangout":"3","taunt":"4","fight":"4","move":"5","lab":"6","evidence":"7","hearing":"7","interview":"7"}
def sec_for(k):
    if k.startswith("move."): return "5"
    return SEC.get(k.split('.')[0],"8")
i=0
skip={"lab.hint.first"}  # keep all
while i<len(S):
    l=S[i]
    key=None
    m=re.match(r'^`([a-z_.0-9]+)`',l)
    if m and '<' not in m.group(1): key=m.group(1)
    m2=re.match(r'^#### `\w+`.*\(`([a-z_.]+)`\)',l) or re.match(r'^### `(move\.[a-z_]+)`',l)
    if m2: key=m2.group(1)
    if key and key not in ("lab.hint.step"):
        j=i+1; items=[]
        while j<len(S) and (S[j].startswith('- ') or re.match(r'^\d+\. ',S[j]) or S[j].strip()=='' and j==i+1):
            if S[j].startswith('- ') or re.match(r'^\d+\. ',S[j]):
                items.append(re.sub(r'^(- |\d+\. )','',S[j]))
            j+=1
        if items and key not in ("hangout.trivia",):
            for n,t in enumerate(items,1):
                add(sec_for(key),f"{key}.{n:02d}",clean(t),where_for(key))
        i=j; continue
    i+=1
# ---- Take B mara, theo gestures
TB={"thumbs_up":"(a small nod)","point_laugh":"(raises an eyebrow) Mm.","victory_pose":"Okay. Good.","heroic_salute":"(a tiny smile) Good salute.","dramatic_bow":"(she actually laughs, once) That one, I like.","shrug":"Fair."}
for g,t in TB.items(): add("2",f"gesture.{g}.sent.mara.keeper",t,"Speech bubble from Mara, **Take B \"Keeper\" only** (C17 open; use instead of the scripted/familiar scores)")
TH={"thumbs_up":"A thumb! The Oracle has spoken! ...It said 'fine.'","point_laugh":"You dare mock the keeper of the landing? ...Do it again, I enjoy it.","victory_pose":"A hero returns! Hold the pose. Hold it. Hold it. Okay, I'm getting tired for you.","heroic_salute":"(salutes with a soda) At ease, soldier. The landing is safe.","dramatic_bow":"(bows back, lower) I raise you one bow.","shrug":"The shrug! The oldest philosophy. Socrates would be proud, and also confused."}
for g,t in TH.items(): add("2",f"gesture.{g}.sent.theo",t,"Speech bubble from Theo* on the landing (ambient; he never seeks Jules)")
# ---- hint ladder
step=None
for l in S[1085:1126]:
    m=re.match(r'^\*\*Step (\d): (.+)\*\*$',l)
    if m: step=m.group(1)
    m=re.match(r'^- (NUDGE|CLEARER|STRONG): (.*)$',l)
    if m and step: add("6",f"lab.hint.step{step}.{m.group(1).lower()}",m.group(2),"Terminal: reply to `hint` (step %s, %s tier)"%(step,m.group(1).lower()))
# ---- trivia
for l in S:
    m=re.match(r'^\| (t\d\d) \| "([^"]+)"(?: \*\(brief\)\*)? \| ([^|]+) \| ([^|]+) \| "([^"]+)" \| "([^"]+)" \|',l)
    if m:
        t,q,a,j,r,jl=m.groups()
        base=f"hangout.trivia.{t}"
        add("3",base+".q",q,"Trivia card: the question")
        add("3",base+".answer",a.strip(),"Trivia card: the correct choice")
        add("3",base+".joke",j.strip(),"Trivia card: the joke choice")
        add("3",base+".right",r,"Result line when Jules picks the correct choice")
        add("3",base+".joke_line",jl,"Result line when Jules picks the joke choice")
# ---- G9 lab unlock hand text
G=[("lab.unlock.title","NEW ARTIFACT ACQUIRED","Unlock screen: title"),
("lab.unlock.name","HarborNet Transit Log Parser","Unlock screen: tool name"),
("lab.unlock.small","(a.k.a. \"Hermes' Ledger\")","Unlock screen: small print"),
("lab.unlock.toast","TOOL UNLOCKED: harbornet_transit_log_parser (type transit)","Toast after unlock"),
("lab.mail.subject","Lab 1: The Last Bus Runs Empty?","Terminal `mail`: subject"),
("lab.mail.from","ADA* (CS 101)","Terminal `mail`: from"),
("lab.mail.body","Hi Jules. The dean says the last bus runs empty. I'd like you to check. Don't trust the sensor. Don't trust the dean. Trust the data. Use analyze(rows) and return four things (see lab). If you get stuck, type hint. The Oracle's good with riddles. I'm better with office hours. — Prof. Ada*, CS 101","Terminal `mail`: body"),
("lab.oracle.pythia","The Pythia asks: …","Terminal: nudge-tier prefix"),
("lab.oracle.athena","Athena advises: …","Terminal: clearer-tier prefix"),
("lab.oracle.hermes","Hermes, god of the transit log, says: …","Terminal: strong-tier prefix"),
("lab.oracle.cassandra","Cassandra warns: …","Terminal: wrong-guess prefix"),
("lab.oracle.hephaestus","Hephaestus grunts: …","Terminal: fix-it prefix")]
for k,t,w in G: add("6",k,t,w)
# ---- check names (real lab)
for k,t,w in [
("lab.check.dean_avg","dean_avg: the dean's number (all rows, sensor only)","Check list line label **[NEW; match the grader's real check names]**"),
("lab.check.faulty_rows","faulty_rows: nights the sensor failed","Check list line label"),
("lab.check.corrected_avg_by_stop","corrected_avg_by_stop: average riders per stop, corrected","Check list line label"),
("lab.check.busiest_stop","busiest_stop: where the riders really are","Check list line label"),
("lab.check.pass","PASS","Check list: passed line suffix **[NEW]**"),("lab.check.fail","NOT YET","Check list: failed line suffix **[NEW]**"),
("lab.score","Score: {score} (pass is 0.75)","Terminal: after submit **[NEW]**")]:
    add("6",k,t,w)
# ---- menu & prompts
MENU=[
("ui.prompt.push","[E] Push","Couch wrestle: hold-to-push prompt"),
("ui.prompt.get_up","[E] Get up (whenever you want)","Any hangout: always shown while seated"),
("ui.prompt.sit","[E] Sit","Any hangout seat"),
("ui.choice.couch.wrestle","Keep wrestling","Couch choice, button 1"),
("ui.choice.couch.sit","Sit and meet him","Couch choice, button 2"),
("ui.hangout.title","Hang out","Hangout menu heading"),
("ui.hangout.sit","Just sit","Hangout menu: close menu, keep sitting"),
("ui.hangout.stories","Trade stories","Hangout menu: activity `stories`"),
("ui.hangout.trivia","Myth trivia","Hangout menu: activity `myth_trivia`"),
("ui.hangout.gesture","Try a gesture","Hangout menu: activity `gesture`"),
("ui.hangout.leave","Never mind","Hangout menu: back out, no penalty"),
("ui.hangout.react.laugh","Laugh","Reaction option after a story (kind)"),
("ui.hangout.react.follow","Ask a follow-up","Reaction option after a story (kind)"),
("ui.hangout.react.tease","Tease her","Reaction option after a story (teasing; Familiar only)"),
("ui.hangout.rapport","{name}: rapport +1 (once per shift)","Toast on a qualifying visit **[NEW]**"),
("ui.choice.railing.punch_up","Punch up","Cafe steps choice 1"),
("ui.choice.railing.walk_away","Walk away","Cafe steps choice 2"),
("ui.choice.railing.pile_on","Pile on","Cafe steps choice 3"),
("ui.choice.railing.talk_down","Talk him down","Cafe steps optional choice 4 (file 03 P; Issac's call)"),
("ui.fight.taunt_prompt","Say something knightly.","Fight: TAUNT step header **[NEW]**"),
("ui.fight.taunt.knight","Knight","Fight: style button"),
("ui.fight.taunt.greek","Greek","Fight: style button"),
("ui.fight.taunt.scifi","Sci-fi","Fight: style button (keep for now, trim later; Issac 12/5)"),
("ui.fight.grab","[E] Grab","Fight: prop prompt (A-frame sign, cafe chair)"),
("ui.fight.sign_shield","The sign blocks one hit.","Fight: toast after the A-frame sign absorbs a hit **[NEW]**"),
("ui.fight.yield_offer","Let him yield","Fight: choice when Tanner* is at 1 heart"),
("ui.fight.beg_off","Beg off","Fight: choice, no shame"),
("ui.essay.title","Last Bus Essay","Essay editor: title"),
("ui.essay.prompt","Does the last bus run empty? Say what you found.","Essay editor: prompt line **[NEW wording]**"),
("ui.essay.workshop","Workshop 10:00–11:00","HUD: workshop clock"),
("ui.essay.submit","Hand it in","Essay editor: submit button **[NEW]**"),
("ui.notebook.title","Evidence","Evidence notebook: heading **[NEW]**"),
("ui.notebook.empty","Nothing yet. Ride the bus, ask Gus*, run the parser.","Evidence notebook: empty state **[NEW]**"),
("ui.hearing.title","The Hearing","Hearing: heading **[NEW]**"),
("ui.hearing.present","Present","Hearing: button to present the selected card"),
("ui.hearing.no_cards","You have nothing to present yet. Go find some.","Hearing: if the notebook is empty (never a game over)"),
("ui.hearing.hologram","HOLOGRAM · EVIDENCE","Hearing: card header (sci-fi hologram pop-up)"),
("ui.hearing.score","{n} / 2","Hearing: score pips"),
("ui.hearing.revise","Revise (1 left)","Hearing: button, once only"),
("ui.hearing.revise_used","Revision used","Hearing: disabled state"),
("ui.hearing.claim1","Claim 1: \"Nobody rides the last bus.\"","Hearing: claim header (brief)"),
("ui.hearing.claim2","Claim 2: \"The sensor counts are accurate.\"","Hearing: claim header (brief)"),
("ui.save.saved","Saved.","Toast"),
("ui.pause.title","Paused","Pause menu"),
("ui.pause.resume","Resume","Pause menu"),
("ui.pause.quit","Quit to title","Pause menu"),
("ui.stop.cafe_row","Cafe Row","Bus stop sign, map, bus HUD"),
("ui.stop.old_clinic","Old Clinic","Bus stop sign, map, bus HUD **[NEW, needs Issac OK]**: renamed from \"Harbor End\" (Harbor End is the whole town). The lab CSV still says \"Harbor End\"; rename it later (Gamer Grok / Peyton)."),
("ui.stop.laundry_corner","Laundry Corner","Bus stop sign, map, bus HUD"),
("ui.stop.library_loop","Library Loop","Bus stop sign, map, bus HUD"),
("ui.stop.dorm_gate","Dorm Gate","Bus stop sign, map, bus HUD"),
("ui.stop.union_steps","Union Steps","Bus stop sign, map, bus HUD"),
("ui.terminal.offline_title","CampusOS offline","Terminal: heading (brief); keep the real fix steps below it"),
]
for k,t,w in MENU: add("8",k,t,w)
# ---- evidence cards
EV=[("clipboard_count","Gus*'s clipboard says 6 riders","count","the ride at 23:45 (or Gus*'s interview)","A clipboard page in pencil: one tally mark per rider, in a driver's careful hand. The sensor can't count this."),
("sensor_drop","Sensor dropped to 0 that night","sensor","the transit log parser","A single line of log: the sensor reads 0 at the same time the clipboard reads 6. One of them is wrong."),
("closers","Cafe closers ride it home","riders","an interview (Mara, Gus*, or the cafe)","A list of people who work until the sign goes off and take the last bus home. They are not in the dean's number.")]
for i,lab,fact,src,desc in EV:
    add("7",f"evidence.{i}.label",lab,"Evidence card: title (brief label; keep exactly)")
    add("7",f"evidence.{i}.found_via","Found via "+src,"Evidence card: footer")
    add("7",f"evidence.{i}.desc",desc,"Evidence card: body text **[NEW]**")
    add("7",f"evidence.{i}.fact_tag","fact: "+fact,"Evidence card: small print (brief `fact` field)")
# ---- name log
NL=[("ui.namelog.title","Name Log","Quiet prop: page heading **[NEW]**"),
("ui.namelog.entry.okafor","Mrs. Okafor, night custodian","Name Log line (kept from Graphy 2's draft)"),
("ui.namelog.entry.cho","Riley Cho, 2nd-floor hall","Name Log line (renamed from \"Dev, Room 3B (lent me a charger)\")"),
("ui.namelog.entry.brandt","Lena Brandt","Name Log line (kept)"),
("ui.namelog.entry.reyes","Tomás Reyes, late-bus rider","Name Log line (renamed from \"Tomás Reyes, the bus guy\"; he is a rider, not the driver)"),
("ui.namelog.entry.walt","Walt, 3rd-floor lab","Name Log line (kept)"),
("ui.namelog.entry.brooks","Imani Brooks","Name Log line (was \"Imani\")"),
("ui.namelog.entry.park","J. Park","Name Log line (kept; initials already slipping toward a code, on purpose)"),
("ui.namelog.entry.nate_fading","Nate","Name Log: fading first-name entry in grey (was \"Marcus\"; **Peyton renamed Marcus Webb to Nate Briggs**)"),
("ui.namelog.restored.line1","His name was Nate Briggs.","Name Log: line Jules writes back in (was \"Marcus Webb\")"),
("ui.namelog.restored.line2","He worked nights. He fixed my wifi once.","Name Log: second line (kept)"),
("ui.namelog.fading_hint","Grey names are people you haven't made it right with yet.","Name Log: tooltip on a grey entry **[NEW]**"),
("ui.namelog.examine","A page of names. Some are in ink. A few have gone grey.","Examine text on the Name Log prop **[NEW]**"),
("ui.writeup.org","HARBORNET NETWORK SERVICES","Quiet prop (printed form): header"),
("ui.writeup.title","INCIDENT SUMMARY · CONFIDENTIAL","Printed form: title (kept)"),
("ui.writeup.date","DATE: Tuesday, 02:14 AM","Printed form: date (kept)"),
("ui.writeup.system","SYSTEM: HarborNet housing records","Printed form: system (was \"Registrar database (read access)\")"),
("ui.writeup.shift","SHIFT: Overnight, IT support","Printed form: shift (kept)"),
("ui.writeup.employee","EMPLOYEE: Nate Briggs","Printed form: employee line **[NEW wording for the redrawn form; Graphy 2's file has the exact field label]**"),
("ui.writeup.findings","FINDINGS: Unusual activity on HarborNet was traced to a login belonging to the employee named above. Per policy, the account holder is held responsible for activity on the account.","Printed form: findings (Peyton's final body)"),
("ui.writeup.action","ACTION: Written up. Overnight shifts suspended pending review.","Printed form: action (was fired and escorted)"),
("ui.writeup.note","NOTE: No further investigation is required.","Printed form: note"),
("ui.writeup.signed","Director of Operations","Printed form: signature line (left unsigned)"),
("ui.writeup.margin.name","Nate Briggs.","Handwritten margin note, arrow to the black bar (was \"Marcus Webb.\")"),
("ui.writeup.margin.1","it wasn't him.","Handwritten margin note (kept)"),
("ui.writeup.margin.2","check the logs. someone used his login.","Handwritten margin note (\"password\" became \"login\")"),
("ui.writeup.margin.3","they could ask him or blame him.","Handwritten margin note"),
("ui.writeup.margin.4","blaming was cheaper.","Handwritten margin note"),
("ui.writeup.examine","A printed form with a name hidden under a black bar. Someone wrote the name back in, by hand.","Examine text on the write-up prop **[NEW]**"),
("ui.writeup.records","RECORD 4471","Printed form: record labels kept (#4469, #4470, RECORD 4471)")]
for k,t,w in NL: add("9",k,t,w)
# ---- output
order={"1":"1. Gesture wheel: names, tooltips, wheel text","2":"2. Gesture toasts and reactions (all NPC types, Mara in both C17 takes, Theo\\*)","3":"3. Hanging out and myth trivia","4":"4. The cafe-steps fight (taunts, Tanner\\*, props, yield, Pip\\*)","5":"5. Moving day","6":"6. Python lab: hints, fail, pass, errors, unlock","7":"7. Evidence cards and the Hearing","8":"8. Menus, prompts and HUD text","9":"9. Name Log and the HarborNet write-up (Nate Briggs applied)"}
out=[]
cnt={}
for sec in "123456789":
    rs=[r for r in rows if r[0]==sec]
    if not rs: continue
    cnt[sec]=len(rs)
    out.append(f"## {order[sec]}\n\n| key | text | where it shows up |\n|---|---|---|\n")
    for _,k,t,w in rs: out.append(f"| `{k}` | {t} | {STAR(w)} |\n")
    out.append("\n")
open('ui_body.md','w').write("".join(out))
print(cnt,len(rows))
