# 05 · First Intro to Python Lab on Jules's PC (CampusOS / HarborNet copy)

**Status: complete draft (v2, Dec 5, 2026).** Read **section P** (the playable script, at the bottom) first: it runs the PC session in beat order (boot, mail, the lab loop, pass or fail, the unlock, the first `transit` run, optional easter eggs, and a hand-off to the essay). Sections A–I are the line library it draws from and are unchanged. For Issac to review. Nothing here is in the build. No engine or `tools/campusos/` was touched.

**Remaining open questions (short list; the long list is below):**
1. **Which lab is "first"?** This script uses the build's last-bus ridership lab. Section F is the Grade Calculator alternate.
2. **The inbox doesn't exist yet.** Section B messages can print at login, so no new UI is required.
3. **The Oracle personality** for CampusOS, and the `help tongues` / 03:14 easter eggs, are **[NEW]**. Issac said generate freely and trim later (t207u).
4. **Retry rule** ("office hours tomorrow reset one retry") is new wording. Check it against the mode table.
5. **Does the fixed clock run during labs?** The build only freezes it during the workshop. Flagged in section G.


**Tone:** Fable-style. CampusOS has a personality: a polite, slightly theatrical teaching computer that thinks it's the Oracle of Delphi with a help desk. Errors stay **honest and helpful first, funny second**. A joke must never hide what went wrong.
**Safety:** everything is fictional and sandboxed. HarborNet hosts are made up (`*.harborstate.edu` / `*.harbor.campus`) and never resolve. No real exploits, no real attack technique, no real targets. The lab is data cleanup (filter, count, average). Nothing in this file teaches a live attack.
**Design doc:** Intro to Python ("a brief prompt, a code editor, a run button, and a hidden test set. Success is a green suite, not a cinematic hack"), The in-game PC, and MVP ("One Intro to Python lab on Jules's in-world PC that unlocks one tool").
**Engine hooks it maps to (read-only reference):** `terminal.gd` commands `help`, `status`, `lab`, `submit`, `transit`, `run`, `workshop`, `done`, `clear`, `exit`; its title bar, welcome text and offline text. `labs/last_bus_lab.py` (CHECKS `dean_avg` 0.2, `faulty_rows` 0.2, `busiest_stop` 0.3, `corrected_avg_by_stop` 0.3; pass at 0.75; unlocks `harbornet_transit_log_parser`). `campus_os/transit.py` (summary, locked message).

## Open canon questions and conflicts (read first)

1. **Which lab is the "first" lab?** There are two:
   - The **Godot build's** first lab is the last-bus ridership lab (`last_bus_lab.py`, tool `harbornet_transit_log_parser`).
   - The audited **CampusOS** (`tools/campusos/labs.py`) has `intro_python_01`, the *Grade Calculator*, with the tool unlock in that package.

   This draft writes full copy for the **last-bus lab** (it matches the slice) and a short alternate set for the Grade Calculator (section F). Issac or Gamer Grok picks one.
2. **The inbox doesn't exist yet.** The build's terminal has no mail. The HarborNet messages in section B are **[NEW]**. They could show as lines printed at login, so no new UI is needed.
3. **Two backends.** The Godot build talks to `campus_os/` (HTTP routes `/lab/submit`, `/tool/transit`). The audited `tools/campusos/` speaks NDJSON. Copy here works for either. No engine or backend file was touched.
4. **The professor is unnamed** (see file 04). Messages are signed "Intro to Python, Section 1".
5. **The "Oracle" personality** for CampusOS is **[NEW, needs Issac OK]**. The plain-text fallback for every line is the build's existing wording.

---

## A. Boot and login (prints when the PC opens)

Title bar (build): `CampusOS v0.1 · Jules's PC · SANDBOX (fake files, no real network) [Esc] close`

| id | line | note |
|---|---|---|
| pc_boot_1 | `Welcome home, Jules. Fresh apartment, fresh shell.` | build |
| pc_boot_2 | `Type help to see what this box can do.` | build |
| pc_boot_3 | `CampusOS consults the Oracle... the Oracle says: "you have 3 unread messages."` | NEW |
| pc_boot_4 (first boot only) | `Reminder: everything on this machine is a sandbox. HarborNet is pretend. Your homework is real.` | NEW |
| pc_boot_5 (after the couch sit) | `Login from: Apartment 2B (above Suds & Duds*). Couch status: LANDING.` | NEW, a joke tied to `couch_choice` |
| pc_boot_5 alt (wrestle) | `Login from: Apartment 2B. Couch status: INSIDE. Victory logged.` | NEW |
| `status`, online | `CampusOS online · service=…` *(build)* · alt flavor: `The Oracle is awake. Ask your question in Python.` | |
| `status`, offline | build text, kept exactly, since it gives real fix steps: `CampusOS is offline (...)` plus the run instructions | **keep plain** |
| unknown command | `not a command here. try help` *(build)* · alt: `The Oracle doesn't know that word. Try help.` | |

---

## B. HarborNet messages (in-world; all fictional) [NEW]

Shown at login with `[MAIL]` tags, or printed by a future `mail` command. Each is 2–5 lines.

**1. From: Intro to Python, Section 1** `<intro-python@harborstate.edu>`
> Subject: Lab 1 is live. It's about the bus.
> Welcome to Intro to Python. Lab 1 uses real-looking (fictional) ridership logs from the Harbor loop. The dean says the last bus runs empty. Your job isn't to agree or disagree. It's to count properly.
> Type `lab` to open it. Hidden tests grade your function. Three tries on Normal.
> — P.S. "It looked right when I ran it" is not a test.

**2. From: Office of the Dean** `<dean@harborstate.edu>` *(a mass email; Jules is BCC'd with everyone)*
> Subject: ✨ Harbor State UNIVERSITY: A New Chapter ✨
> Friends! As we polish our beautiful new sign, we're also polishing our budget. Routes that serve under one rider per stop (like the 23:45 "ghost bus") are under review. Data never lies!
> Warmly, The Dean
> *(signature includes a picture of the sign)*

**3. From: HarborNet IT (automated)** `<noreply@it.harbor.campus>`
> Subject: Your sandbox account is ready
> Your home folder is `/home/jules`. You can't break anything real from here; that's the point. Please stop naming files `final_FINAL_v2.py`.
> This is an automated message. Replies go into a well.

**4. (Optional, after the couch sit) From: Theo\*** `<theo3a@harbor.campus>` **[NEW]**
> Subject: landing report
> couch still there. i put a blanket on it. it looks dignified now. like a retired general.

**5. (Optional, after the punch-up) From: Pip\*** `<pip@harborstate.edu>`
> Subject: thank you (sir jules)
> I returned the library book. Also I'm in your Python section!! Front row. Third from the left. I'll save you a seat. I won't be weird about it. (I'll be a little weird about it.)

---

## C. The lab prompt (`lab`)

Build lines (kept):
> `Lab open on the right. The dean says the last bus averages under one rider per stop.`
> `Your job: find who the headline number left out. Then type submit.`

**Expanded prompt (NEW; prints right after, or shows as the README pane)**
```
INTRO TO PYTHON · LAB 1 · "The Last Bus Runs Empty?"
----------------------------------------------------
The file: last_bus_ridership.csv  (fictional; one row per stop per run)
Columns:  date, weekday, route, trip_id, depart, stop,
          boardings, sensor_ok, manual_count

Write analyze(rows). Every value arrives as text, like a raw CSV.
Return a dict with:
  dean_avg               average boardings per stop on route "LAST"
                         (the dean's number, broken sensors and all)
  faulty_rows            how many LAST rows have sensor_ok == "0"
  corrected_avg_by_stop  {stop: average}, using manual_count
                         whenever the sensor failed
  busiest_stop           the stop with the highest corrected average

Round averages to 2 places. Hidden tests decide. Pass = 75%.
The Oracle's advice: count first, judge later.
```

**Hints** (Normal mode; one appears per `hint` request or after a failed submit; New Game+ charges office-hours tokens)
1. `Hint 1: Start by keeping only the rows where route == "LAST". The daytime bus is a different story.`
2. `Hint 2: Everything is text. "4" + "1" is "41", not 5. Turn numbers into ints before you add them.`
3. `Hint 3: A broken sensor writes 0. That's not "nobody rode." That's "nobody counted." The driver's clipboard is in manual_count.`
4. `Hint 4: For averages by stop, keep two running dicts, totals and counts, then divide at the end.`

---

## D. Grading feedback (`submit`)

Build format, kept: `Score: 0.xx passed: true/false`, then one ✔ or ✘ line per check, then `EVIDENCE:` and `TOOL UNLOCKED:`.

**Per-check lines** (NEW wording to print next to the build's ✔/✘ marks)
| check | ✔ pass | ✘ fail |
|---|---|---|
| `dean_avg` | `dean_avg — you reproduced the dean's number. It's real. It's also not the whole story.` | `dean_avg — not matching yet. Average every LAST row's boardings, broken ones included. You're copying his math on purpose.` |
| `faulty_rows` | `faulty_rows — you found the broken sensor rows. Each one is a night somebody rode and the machine said nobody.` | `faulty_rows — off. Count LAST rows where sensor_ok is the text "0" (not the number 0).` |
| `corrected_avg_by_stop` | `corrected_avg_by_stop — the clipboard and the sensor now agree on what happened.` | `corrected_avg_by_stop — close but not there. When sensor_ok is "0", use manual_count instead of boardings. Round to 2.` |
| `busiest_stop` | `busiest_stop — found it.` | `busiest_stop — not this one. Pick the stop with the highest *corrected* average, not the raw one.` |

**EVIDENCE receipt** (printed after the checks; shown with real numbers from the current data)
- On pass: `EVIDENCE: Cafe Row averages 4.04 riders a night once the broken counter is corrected. All 20 sensor failures were at Cafe Row. The dean's 0.71 was counting a broken machine.`
- On a partial (busiest_stop correct, but averages are off): `EVIDENCE (partial): Cafe Row is the busiest stop. You can't say by how much yet.`

**Pass** (score ≥ 0.75)
```
✔ Suite green. The Oracle is pleased. (It doesn't get out much.)
TOOL UNLOCKED: harbornet_transit_log_parser   (type transit)
Saved to /home/jules/tools/. It only works inside HarborNet. Like a sword that only cuts cardboard.
```

**A perfect score** (1.00)
- `Perfect score. Somewhere, a statistics professor felt a warm breeze and didn't know why.`

**Fail** (score < 0.75; retries left)
```
✘ Not yet. Score 0.40. Pass is 0.75.
The checks above tell you what's off. Nothing is broken that can't be fixed.
Retries left: 2. (Normal mode. The bus doesn't care how many tries you take.)
```

**Out of retries** (Normal)
- `Out of tries for today. Office hours tomorrow at 14:00 reset one retry. Bring a question; the professor likes questions.` *(**[NEW]** retry rule wording. Check it against the mode table: Normal has 3 lab retries.)*

**Sandbox errors** (honest first; the build already prints `sandbox said: <error> <detail>`, so these are friendly prefixes)
| error | friendly line |
|---|---|
| syntax error | `The Oracle can't read line N. Check for a missing colon, a bracket or a quote.` |
| name not defined | `"X" isn't defined yet. Did you spell it the same way both times? Python is very literal. Like a genie.` |
| type error (str + int) | `You're adding text to a number. Wrap it in int(...) first.` |
| division by zero | `Something got divided by zero. A stop with no rows? Check your counts before you divide.` |
| time or step limit | `Your code ran too long and the sandbox stopped it. Look for a loop that never ends.` |
| disallowed feature | `The teaching sandbox doesn't allow that feature. The lab can be solved with loops, ifs, lists and dicts.` |
| wrong return shape | `analyze() needs to return a dict with these four keys: dean_avg, faulty_rows, corrected_avg_by_stop, busiest_stop.` |

---

## E. The unlocked tool (`transit`)

- **Locked** (build message, kept): `This tool is still locked. Finish the last-bus lab on your PC first...`. Alt prefix: `The gate is shut. Pass Lab 1 and it opens.`
- **Unlocked, first run** (prints before the build's summary): `harbornet_transit_log_parser · read-only · /campus/harbornet/transit only · permission granted for this folder and revoked when done.` *(This matches the tool's real behavior: a read-only grant for one folder, revoked afterward. It's the "consent token" idea from the design doc, said out loud.)*
- **After the summary, if the clue shows up:** the build already prints the `!! ODD PATTERN` lines. Suggested Jules journal note, **[NEW]**, with evidence labels from the lore bible 5.5:
  - `MEASURED: sync-ping at 23:41 on every dropout night.`
  - `UNKNOWN: who runs it.`
  - `PROPOSED: tell someone who can fix it. Don't poke it.`
- See file 04, section E, for the punch-down temptation this tool opens up (naming riders). The tool shows stops and nights, never people.

---

## F. Alternate copy: the CampusOS Grade Calculator lab (`intro_python_01`)
Use this only if Issac picks the CampusOS lab as the first lab. The function names come from `tools/campusos/labs.py` (read-only).

- Prompt flavor: `Lab 1: Grade Calculator. Build the machine that will judge you. Poetic, isn't it?`
- `average([])`, edge case hint: `An empty list has no average. The spec says return 0. Don't divide by nothing; the gods frown on it.`
- `letter_grade` hint: `90 A, 80 B, 70 C, 60 D, everything else F. Check the high grades first.`
- `count_passing` hint: `"At or above the cutoff" means >=, not >.`
- Pass: `Suite green. You've built a grade calculator. Please don't use it on your friends.`
- Fail: `Not yet. The hidden tests found N problems. Fix one, run again.`

---

## G. PC system toasts used by this scene
- `Lab 1 passed. Tool unlocked: transit log parser.`
- `Lab 1: 2 tries left. No rush. The fixed clock doesn't run during labs.` *(**Check:** does the fixed clock run during labs? The build only freezes it during the workshop.)*
- `New message from Intro to Python, Section 1.`

---

## H. Optional addition from file 07 (Izack campaign mining): helpers and easter eggs `[NEW, needs Issac OK]`
Appended only. Hook refs are to `07_izack_campaign_mining.md`. All fictional and sandboxed. No new command, backend or exploit: just text for a possible `play beach` easter egg and flavor for the unlocked tool. **Nothing here changes `tools/campusos/`.**

**H3: the unlocked tool as a little helper (shown after `TOOL UNLOCKED`)**
```
transit_parser is now a helper.
  Lifespan: one hour of your time. It's an Unseen Servant, not a golem.
  Personality: patient. Slightly proud. Will not ask for a raise.
```
- Alt pass text: `Suite green. Your helper wakes up. It doesn't know why it likes counting buses, but it does.`

**H2: the `play beach` easter egg (text only; each line is a possible print)**
```
> play beach
You wake on a beach. A mast sticks out of the sand like a bent finger.
Your memory is a book with the pages out of order.
What would you like to do?
> look
Sand. Water. A suspicious amount of sand.
> help
Try: look, wait, build servant, build golem.
> build golem
CampusOS: Not precisely a golem. A helper. Close enough.
```
*(echoes the DM's "Though not precisely a golem", p1)*

**H17: a hint line for the checklist habit**
- `Hint: write the plan first. Then run it. The plan is the fun part, and the run is the part that tells you if it's true.`

**H18: the Oracle forgets**
- On exit without saving: `The Oracle forgets everything you haven't saved. It's not rude. It's just the Oracle. Save things.`

---

## I. Optional addition from file 08 (*Six Tongues* mining): easter eggs and a bonus lab `[NEW, needs Issac OK]`
Appended only. Hook refs T3, T7, T11, T14 are to `08_six_tongues_mining.md`. All **fictional HarborNet text only**. **No new command, backend or exploit**, and `tools/campusos/` is not touched: Gamer Grok decides whether any of this is buildable. No Mara, no villain (C17 and C09 untouched).

**T3: Oracle `help tongues` easter egg (text only)**
- ORACLE: "Six services keep this campus honest: Forms, Buses, the Handbook, the Grade Calculator, Privacy, and the Transcript."
- ORACLE *(if asked for a seventh)*: "There is a seventh, but nobody has filed a ticket for it."

**T7: bonus lab "Closest isn't correct" (alternate to the first lab)**
- PROMPT: "The mail router resolves names by *closest match*. Find out why three students received each other's notices. Fix the match so it checks for an exact ID first."
- HINT 1: "Closest and correct are different words. Only one of them has your name on the envelope."
- PASS: `Notices delivered: 3 of 3 to the right person. Nearest is not the same as right.`

**T11: guest-pass and pulse strings (UI)**
- TOAST: "HarborNet GuestPass active · 72h · Please don't pet the router."
- STATUS BAR: "sync · 0.3s · ok"

**T14: clock and coffee (boot and status)**
- BOOT: "[03:14:00] clock ok. coffee not found."
- STATUS: "Coffee: three hours cold. Status: loyal."

---

## P. THE PLAYABLE SCRIPT (complete draft) `[NEW, needs Issac OK]` where marked

**How to read this:** one sitting at Jules's PC, in play order. Existing copy is referenced by **section and id** (A–I above). The deeper hint ladder, fail/pass flavor and unlock screen also live in `09_first_playable_banter.md` section G; this script says *when* they fire and which file's wording to prefer if they overlap. **Safety, unchanged:** fictional HarborNet only, no real exploits, no attack steps, honest errors first and jokes second. **C17 / C09:** no Mara personality lines, no named villain. The sync-ping stays UNKNOWN.

**When this plays:** whenever Jules sits at the PC, typically Day 2 after the cafe (file 02) or after unpacking (file 01 P7). The lab can be left and resumed. The workshop clock does **not** need to be running.

**Which lab:** this script is the **last-bus ridership lab** (the build). If Issac picks the Grade Calculator instead, use section F and skip beats 3–6's last-bus specifics; the boot, mail and easter eggs still apply.

### P0. Beat map

| # | Beat | Fires | Text | Flags |
|---|---|---|---|---|
| 1 | Boot and login | every open | section A + P1 easter eggs | reads `couch_choice` |
| 2 | Mail | first boot, plus later flags | section B | none, or Pip\*/Theo\* mail |
| 3 | Open the lab | `lab` command | section C | none |
| 4 | The loop: edit, `hint`, `submit` | as often as the player wants | section D, file 09 G | `hints_used` (no penalty) |
| 5 | Fail, or out of retries | score < 0.75 | section D | retries (Normal: 3) |
| 6 | Pass and unlock | score ≥ 0.75 | section D pass + G9 unlock | `lab_passed`; tool `harbornet_transit_log_parser` |
| 7 | First `transit` run | once, after unlock | section E | `ran_transit` |
| 8 | Optional easter eggs | anytime at the prompt | P5 (sections H and I) | none required |
| 9 | Hand-off | after beat 6 or 7 | P6 | none |

### P1. Beats 1–2: Boot and mail

Print pc_boot_1 through pc_boot_4 in order. Then pc_boot_5 or its wrestle alt, depending on `couch_choice`.

**Fold-in (T14, section I), first boot only, harmless:**
- `BOOT: [03:14:00] clock ok. coffee not found.`
- After login, status may also show: `Coffee: three hours cold. Status: loyal.`

**Fold-in (T11):** `TOAST: HarborNet GuestPass active · 72h · Please don't pet the router.` and `STATUS BAR: sync · 0.3s · ok`. Cosmetic only. No new command, no network, no exploit.

Mail: print or list messages 1–3 always. Message 4 only if `couch_choice=="sit"`. Message 5 only if `railing=="punch_up"`. If the inbox UI does not exist, print them as `[MAIL]` lines at login (open question 2).

`status` and unknown-command lines: section A (keep the real offline fix steps plain; file 09 `lab.offline` may add one friendly line *before* those steps, never instead of them).

### P2. Beat 3: Open the lab

Command: `lab`. Build lines first, then the expanded prompt in section C (or the README pane).

File 09 `lab.open.first` may print once after that ("The Oracle clears her throat…").

### P3. Beat 4: The loop

The player writes `analyze(rows)` in the editor. `submit` grades it. `hint` shows the next hint.

**Hints, two layers (Gamer Grok picks one, or uses both):**
- **Flat list (section C, 4 hints; or file 09 G3, 8 one-liners).** One per `hint`, no penalty.
- **Tiered ladder (file 09 G2):** 7 steps × nudge / clearer / strong, spoken by the Pythia, Athena and Hermes. After a failed submit, the next `hint` targets the first failing check and escalates that step. **Never full solution code.** Names used are the **real lab names** (`sensor_ok`, `manual_count`, `route == "LAST"`), not the brief's sample (`SENSOR=DROP`, `CLIPBOARD`).

File 09 `lab.hint.first` / `lab.hint.exhausted` flavor the first request and the empty ladder.

**Submit flavor:** file 09 `lab.submit.first` / `lab.submit.repeat`. Then the build's `Score: 0.xx` and the per-check lines in section D. File 09 `lab.cassandra` can attach to a failed check (one line, no repeats). Sandbox errors: section D prefixes first (honest), then optional file 09 G7 color.

### P4. Beats 5–6: Fail or pass

**Fail (score < 0.75, retries left):** section D fail block, plus one line from file 09 `lab.fail`. Normal mode has 3 tries. Out of retries: section D office-hours wording (new; check the mode table).

**Pass (score ≥ 0.75):** section D pass block. Prefer its TOOL UNLOCKED wording, and dress it with the brief's unlock screen (file 09 G9):
- Title: `NEW ARTIFACT ACQUIRED`
- Name: `HarborNet Transit Log Parser`
- Small print: `(a.k.a. "Hermes' Ledger")`
- One flavor line from that pool.

Perfect score (1.00): section D / file 09 `lab.pass.perfect`. Toast (section G): `Lab 1 passed. Tool unlocked: transit log parser.`

Sets `lab_passed`. The tool only works inside HarborNet. "Like a sword that only cuts cardboard."

### P5. Beat 7: First `transit` run

Locked message until pass (section E). First run: the permission-grant line in section E (read-only, one folder, revoked after — say it out loud). Then the build's summary.

If the `!! ODD PATTERN` lines appear, print the journal notes:
- `MEASURED: sync-ping at 23:41 on every dropout night.`
- `UNKNOWN: who runs it.`
- `PROPOSED: tell someone who can fix it. Don't poke it.`

Sets `ran_transit`. **Do not name a villain. Do not suggest poking the registrar or the Wi-Fi.** The Theme C temptation that can follow (naming riders) is in **file 04 section E**, not here. This tool shows stops and nights, never people.

### P6. Beat 8: Optional easter eggs (anytime at the prompt)

All **text only**. No new backend, no new real command unless Gamer Grok adds a harmless alias. `tools/campusos/` is not touched.

| hook | how it fires | text (sections H and I) |
|---|---|---|
| T3 `help tongues` | `help tongues` or a typo of `help` | Six campus services (Forms, Buses, Handbook, Grade Calculator, Privacy, Transcript). If asked for a seventh: "There is a seventh, but nobody has filed a ticket for it." |
| T7 bonus lab | later, or a second `lab` once Lab 1 is passed | "Closest isn't correct." Mail-router names. Hints explain *why*, never full solution code. |
| H3 little helpers | after the player saves a script | a named helper with a one-hour personality, sandbox step cap only |
| `play beach` (file 07 / section H) | a junk command | flavor only, no world change |
| H17 | a hint if Jules seems stuck on planning | "Write the plan first. Then run it." |
| H18 | exit without saving | "The Oracle forgets everything you haven't saved. It's not rude. It's just the Oracle. Save things." |

### P7. Beat 9: Hand-off

No forced route. Jules can `[Esc]` close anytime.
- **Essay track:** file 04. `lab_passed` and `ran_transit` are now evidence he can bring to the hearing.
- **Cafe / bus:** file 02. Lunch with Mara still works the same day if the workshop hasn't eaten the clock — labs should not freeze the day (open question 5).
- **If he failed and is out of retries:** office hours (file 04, 2g, Professor Izack) can flavor the retry reset, or the unnamed "Intro to Python" office hours at 14:00.

### P8. Outcome ledger

| result | Flags | Unlocks | What the essay can use |
|---|---|---|---|
| Pass (≥ 0.75) | `lab_passed` | `transit` tool | the 4.04 / 20-failures receipt |
| Perfect (1.00) | same | same, plus a perfect-score line | same |
| First `transit` run | `ran_transit` | the summary + optional journal notes | stops and nights, **not** names; Theme C prompt may follow in file 04 |
| Fail, retries left | none | nothing yet | he can still ride the bus and interview people |
| Fail, no retries | none | office hours tomorrow reset one retry | same |
| Easter eggs only | none | flavor | none |

### P9. What this scene teaches the player
- **The box is a sandbox, and it says so.** Homework is real. HarborNet is pretend.
- **Hints explain why, never the finished function.**
- **A green suite is the win,** not a cinematic hack.
- **The tool is a ledger, not a weapon.** It shows what the machine missed. It does not publish people.
