# 18 · Prop Inspect Lines: the rig corner and the quiet props

> **Status: complete draft (Dec 5, 2026), by New Bot 1 (writing lane).** One-line **inspect** text (the `[E]` examine) for **(1)** the 13 purchase props in Jules's rig corner, in the three states `owned` / `ordered` / `planned` (from `docs/research/dorm_purchase_props_spec.md` and `/workspace/dorm-sim-assets/items.json`), placed in the **current 13.5 x 10.5 m basement** (`rig_storage`, 5.5 x 2.5 m); **(2)** the room as a whole (pile, boxes, cord, desk, shelf, tray, tower, price tag), the unbox and RAM-install moments and the build-plan sheet on the wall; and **(3)** the **quiet props**: the Name Log (every entry), the HarborNet write-up, Riley Cho, Tomás Reyes, Nate Briggs and a three-line carved-bird hook. **137 lines**, keyed `insp.*`. Nothing here is in the build; no engine, asset or `tools/campusos/` file was touched. Every invention is **[NEW, needs Issac OK]**. **C09 and C17 untouched.**

**Real purchases:** these props mirror things Issac really buys (owned / ordered / planned). Prices appear **only** on the planned tags and the wall sheet, through the placeholders `{price}` and `{total}` (Gamer Grok fills them from `items.json`). The lines never state a dollar amount, and **no line says anything is paid for when it is only planned.** The Dorm Room Simulator is read-only input owned by Buy Bot.

## Open questions

1. **Update the props spec:** `dorm_purchase_props_spec.md` still puts the rig corner in the old 9.0 x 6.0 m chapter room. The basement spec (`basement_home_system_spec.md` section 2) moved it to `rig_storage` (5.5 x 2.5 m at (4.0, 0.0)). The placement below follows the basement spec. **For Peyton.**
2. **The 'friend to help install' note:** the real record says the RAM is "waiting for a friend to help install." In the game Jules can do it **alone, carefully** (once the strap is owned), or **offer** to a friend (`insp.ram.friend.*`). **Who the friend is stays open** (Theo\*, Ski, someone else). NPCs never seek Jules.
3. **The Ruggard case** is a placeholder card (model to be confirmed). The line says so in plain words.
4. **The tower and parts** are all *planned* now, so most lines are the ghost-PC jokes. When statuses change in `items.json` the other-state lines take over.
5. **Quiet props (sections F to I) carry the darkness guide's Themes A, B and D.** No joke is stacked on them. Specific harms and some details are **[NEW]** and vague on purpose: Riley Cho "cost her a week," J. Park's first name "Jordan." Issac decides what is true.
6. **Hooks, not scenes:** the in-person Riley, Tomás and Nate lines (section H) and the carved-bird lines (section I) are **hooks**. The bird's whole story is Issac's.
7. **Inspect framing:** Graphy 2's README frames the bird and the notebook (0.25 m, 0.40 m, 0.60 m). The 13 dorm props have no inspect framing yet; the general rule in that README works.

## Speaker tags

`JULES` (the inspect line, his inner voice), `TOAST` (a short HUD toast), `SHEET` (printed text on the build plan), `RILEY CHO` / `TOMÁS REYES` / `NATE BRIGGS` (section H hooks only).

---

## A. Where each prop goes (rig corner `rig_storage`)

`rig_storage` is **5.5 x 2.5 m** with its south-west corner at **(4.0, 0.0)** in the basement's 13.5 x 10.5 m frame (basement spec zone 11). It borders the sleeping alcove to the west and the gym-corner workshop to the east, with the opening to the main hall on its north edge. **Local** coordinates are metres from the zone's SW corner; **basement** coordinates add (4.0, 0.0). All positions are suggestions for Gamer Grok [NEW].

| prop / slot | local (x, y) | basement (x, y) | notes |
|---|---|---|---|
| `desk` (folding table) | (1.1, 0.3) | (5.1, 0.3) | against the south wall; 1.2 m wide x 0.6 m deep [NEW size] |
| `pc_case` hp_pavilion (open laptop) | (0.8, 0.3) | (4.8, 0.3) | on the desk, side open; shows `ram_1`, `m2_1` |
| `shelf` | (1.2, 0.1) | (5.2, 0.1) | on the south wall above the desk, 1.45 m high, 1.4 m long; SanDisk and the Ruggard card |
| `toolbox` (tool tray) | (1.7, 0.3) | (5.7, 0.3) | right end of the desk |
| `wall` (pegboard with the build plan) | (2.9, 0.05) | (6.9, 0.05) | south wall, 1.4 m wide; sheet at 1.4 m high; planned tags can hang near the tower instead |
| `floor`: ordered boxes (iFixit, Kingston) | (0.7, 2.0) | (4.7, 2.0) | by the opening to `main_hall`, where the pile also sits before Stage 2 |
| `floor`: the pile (before `s2_cord`) | (1.0, 1.6) | (5.0, 1.6) | owned items in a heap until the corner opens |
| `floor`: gpu_build tower (Fractal outline) | (4.4, 0.4) | (8.4, 0.4) | east end, open left side facing the desk; footprint 0.24 x 0.50 m, 0.51 m tall |
| power: extension cord and strip | (0.3, 0.2) | (4.3, 0.2) | the `s2_cord` task ends here; powers the desk |
| walk-in from `main_hall` | (2.7, 2.5) | (6.7, 2.5) | the opening on the north edge of the zone |

**Unlock:** after Stage 2's `s2_cord` the corner has power and the slots open; until then owned things lie in the pile and boxes stack by the opening (props spec). The Stage 1 `s1_bag_trash` also leaves one trash pile here.

## B. The 13 purchase props: inspect lines by state

Two lines in the **current** state (what `items.json` says today), one line for each of the other two states (so the text still works when a status changes). `{price}` is filled on planned outlines.

| key | speaker | line | prop and state |
|---|---|---|---|
| `insp.rig.crucial_ddr4_16gb.owned.1` | JULES | Sixteen gigs of memory, still in its sleeve. It's waiting for steady hands and a bit of patience. | Crucial 16GB DDR4 (RAM); **current state: owned**; slot: desk, then pc_case/ram_1 (hp_pavilion) |
| `insp.rig.crucial_ddr4_16gb.owned.2` | JULES | A memory stick, small and flat. My laptop is about to get a lot less forgetful. | same prop, second look |
| `insp.rig.crucial_ddr4_16gb.ordered.1` | JULES | A box with memory in it, on its way. The laptop doesn't know yet. | if `items.json` later says **ordered** |
| `insp.rig.crucial_ddr4_16gb.planned.1` | JULES | A ghost of a memory stick. It's a plan with a price on it. | if `items.json` later says **planned** |
| `insp.rig.kingston_nv3_2tb.ordered.1` | JULES | Arriving soon. Signature required. I will be home. I will be extremely home. | Kingston NV3 2TB (M.2 drive); **current state: ordered**; slot: floor box, then pc_case/m2_1 (hp_pavilion) |
| `insp.rig.kingston_nv3_2tb.ordered.2` | JULES | A drive the size of a stick of gum. It will hold my whole life, twice. | same prop, second look |
| `insp.rig.kingston_nv3_2tb.owned.1` | JULES | The new drive, out of its box. Tiny, cold and very sure of itself. | if `items.json` later says **owned** |
| `insp.rig.kingston_nv3_2tb.planned.1` | JULES | A ghost drive. Someday it holds more than I can fill. | if `items.json` later says **planned** |
| `insp.rig.sandisk_portable_ssd_2tb.owned.1` | JULES | Everything I'd grab if the fire alarm went off. In this building, that's most Tuesdays. | SanDisk 2TB Portable SSD; **current state: owned**; slot: shelf |
| `insp.rig.sandisk_portable_ssd_2tb.owned.2` | JULES | The backup of my backups. Two terabytes of just-in-case. | same prop, second look |
| `insp.rig.sandisk_portable_ssd_2tb.ordered.1` | JULES | A backup drive, still on its way. Backups are always late. | if `items.json` later says **ordered** |
| `insp.rig.sandisk_portable_ssd_2tb.planned.1` | JULES | A ghost backup. The plan to have a plan. | if `items.json` later says **planned** |
| `insp.rig.ruggard_case.owned.1` | JULES | A card with a drawing of a case on it. The real one is somewhere else, being modest. | Ruggard SSD case (model to be confirmed); **current state: owned**; slot: shelf, beside the SanDisk (placeholder card) |
| `insp.rig.ruggard_case.owned.2` | JULES | A case for the drive. The card is a sketch. The model is still a mystery. | same prop, second look |
| `insp.rig.ruggard_case.ordered.1` | JULES | A case in a box, on its way. Nobody knows the model yet. Maybe the box knows. | if `items.json` later says **ordered** |
| `insp.rig.ruggard_case.planned.1` | JULES | A ghost case for a drive. It will fit. Probably. | if `items.json` later says **planned** |
| `insp.rig.ifixit_essential_toolkit.ordered.1` | JULES | Arriving soon. Label says iFixit. Order M00IL8P50, shared with a wrist strap. | iFixit Essential Electronics Toolkit; **current state: ordered**; slot: floor box, then toolbox |
| `insp.rig.ifixit_essential_toolkit.ordered.2` | JULES | A box of tiny screwdrivers on their way. I can hear them rattle. That's me making it up. | same prop, second look |
| `insp.rig.ifixit_essential_toolkit.owned.1` | JULES | The toolkit, unboxed. Every bit has a slot. This is my kind of drawer. | if `items.json` later says **owned** |
| `insp.rig.ifixit_essential_toolkit.planned.1` | JULES | A ghost toolkit. Little screwdrivers, waiting to be real. | if `items.json` later says **planned** |
| `insp.rig.ifixit_antistatic_strap.ordered.1` | JULES | Same box as the toolkit. Arriving soon. A leash for static. I'll need it. | iFixit Anti-Static Wrist Strap; **current state: ordered**; slot: floor box (same order), then toolbox |
| `insp.rig.ifixit_antistatic_strap.ordered.2` | JULES | A wrist strap so I don't zap the memory. Tiny. Sensible. Very unlike me. | same prop, second look |
| `insp.rig.ifixit_antistatic_strap.owned.1` | JULES | The strap, ready. The clip goes on something metal and the zap goes away. | if `items.json` later says **owned** |
| `insp.rig.ifixit_antistatic_strap.planned.1` | JULES | A ghost strap. Safe hands on the way. | if `items.json` later says **planned** |
| `insp.rig.case_fractal_north_xl.planned.1` | JULES | A glowing outline of a tower. A ghost PC, waiting for a body. {price}, planned. | Fractal North XL (the tower); **current state: planned**; slot: floor, the gpu_build tower |
| `insp.rig.case_fractal_north_xl.planned.2` | JULES | Bigger than anything I own. It already looks like it has opinions. | same prop, second look |
| `insp.rig.case_fractal_north_xl.ordered.1` | JULES | The tower, in a very large box. I measured the door twice. | if `items.json` later says **ordered** |
| `insp.rig.case_fractal_north_xl.owned.1` | JULES | The tower, real at last. Walnut and white, with a window to see the future in. | if `items.json` later says **owned** |
| `insp.rig.mobo_asus_proart_x870e.planned.1` | JULES | The motherboard. Everything else plugs into this, so the outline is the biggest. {price}, planned. | ASUS ProArt X870E-Creator WiFi (motherboard); **current state: planned**; slot: pc_case/board (gpu_build) |
| `insp.rig.mobo_asus_proart_x870e.planned.2` | JULES | A ghost board in a ghost tower. The city plan for my future computer. | same prop, second look |
| `insp.rig.mobo_asus_proart_x870e.ordered.1` | JULES | The board's on its way. Very carefully, I hope. | if `items.json` later says **ordered** |
| `insp.rig.mobo_asus_proart_x870e.owned.1` | JULES | The board, in its sleeve. Ports for everything I haven't bought. | if `items.json` later says **owned** |
| `insp.rig.cpu_ryzen9_9950x.planned.1` | JULES | The brain. A glowing square the size of a coaster. {price}, planned. | AMD Ryzen 9 9950X (CPU); **current state: planned**; slot: pc_case/cpu (gpu_build) |
| `insp.rig.cpu_ryzen9_9950x.planned.2` | JULES | A ghost processor. When it's real, a lot of things get faster. Including me, maybe. | same prop, second look |
| `insp.rig.cpu_ryzen9_9950x.ordered.1` | JULES | The processor, on its way. Small, precious, probably padded. | if `items.json` later says **ordered** |
| `insp.rig.cpu_ryzen9_9950x.owned.1` | JULES | The processor. Tiny gold pins, and a lot of promise. | if `items.json` later says **owned** |
| `insp.rig.ram_klevv_64gb_ddr5.planned.1` | JULES | Two glowing sticks of future memory. {price}, planned. A lot of memory for a kid with a folding table. | KLEVV Bolt V 64GB DDR5 (RAM kit); **current state: planned**; slot: pc_case/ram_1 + ram_2 (gpu_build) |
| `insp.rig.ram_klevv_64gb_ddr5.planned.2` | JULES | Sixty-four gigs. I could run every tool I know and a fan club. | same prop, second look |
| `insp.rig.ram_klevv_64gb_ddr5.ordered.1` | JULES | Two sticks of memory, on their way, in a single careful box. | if `items.json` later says **ordered** |
| `insp.rig.ram_klevv_64gb_ddr5.owned.1` | JULES | The kit, unboxed. Two sticks and a lot of heat-sink pride. | if `items.json` later says **owned** |
| `insp.rig.ssd_samsung_990pro_2tb.planned.1` | JULES | A glowing slot for the fast drive. {price}, planned. Fast is a feeling. | Samsung 990 Pro 2TB (drive); **current state: planned**; slot: pc_case/m2_1 (gpu_build) |
| `insp.rig.ssd_samsung_990pro_2tb.planned.2` | JULES | A ghost drive with a name that sounds like an elven sword. | same prop, second look |
| `insp.rig.ssd_samsung_990pro_2tb.ordered.1` | JULES | The fast drive, on its way. Fast, as promised, even in the post. | if `items.json` later says **ordered** |
| `insp.rig.ssd_samsung_990pro_2tb.owned.1` | JULES | The fast drive, flat in my palm. It weighs about a feeling. | if `items.json` later says **owned** |
| `insp.rig.gpu_msi_rtx5080.planned.1` | JULES | The biggest glow in the tower. {price}, planned. The goal at the end of the wall. | MSI RTX 5080 Ventus 3X (graphics card); **current state: planned**; slot: pc_case/gpu (gpu_build) |
| `insp.rig.gpu_msi_rtx5080.planned.2` | JULES | A ghost graphics card. When it's real, the password cracker stops thinking and starts sprinting. | same prop, second look |
| `insp.rig.gpu_msi_rtx5080.ordered.1` | JULES | The graphics card, in a big box, on its way. The mail carrier looked impressed. | if `items.json` later says **ordered** |
| `insp.rig.gpu_msi_rtx5080.owned.1` | JULES | The card, white and three fans wide. I wasn't ready for it. I'm ready. | if `items.json` later says **owned** |
| `insp.rig.psu_corsair_rm1000x_shift.planned.1` | JULES | The power supply, an outline at the bottom of the tower. {price}, planned. Dull, essential, perfect. | Corsair RM1000x Shift (power supply); **current state: planned**; slot: pc_case/psu (gpu_build) |
| `insp.rig.psu_corsair_rm1000x_shift.planned.2` | JULES | A ghost power supply. Nobody ever thanks the power supply. I will. | same prop, second look |
| `insp.rig.psu_corsair_rm1000x_shift.ordered.1` | JULES | The power supply, on its way. Heavy and unglamorous, the best kind. | if `items.json` later says **ordered** |
| `insp.rig.psu_corsair_rm1000x_shift.owned.1` | JULES | The power supply, a brick with cables. It holds up the whole dream. | if `items.json` later says **owned** |

## C. The rig corner as a room: pile, first look, boxes, the cord

Before Stage 2's `s2_cord`, owned things sit in a pile and boxes stack by the opening (props spec). After it, the corner is live and the slots open.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.rig.pile.1` | JULES | A pile of my stuff on the floor. It's a start. Piles always are. | before the rig corner opens: owned items in a heap |
| `insp.rig.pile.2` | JULES | Everything I own that plugs into something, in one spot. A tidy kind of chaos. | pile, 2nd look |
| `insp.rig.boxes.1` | JULES | Boxes by the opening. Arriving soon, every one of them. I'm very patient. Outwardly. | the stack of shipping boxes by the door |
| `insp.rig.cord.1` | JULES | The extension cord, from the main hall. It runs all the way here. A very long promise. | `s2_cord` done: the corner has power |
| `insp.rig.cord.2` | JULES | Power in the corner. Small thing. Biggest thing since the lights. | `s2_cord`; the first time he walks in |
| `insp.rig.first.1` | JULES | My rig corner. Folding table, a shelf and a ghost. It's a start. | first entry after the corner opens |
| `insp.rig.first.2` | JULES | Room for everything I own, and a lot of everything I don't. Yet. | first entry |
| `insp.rig.desk.1` | JULES | A folding table, saved from the heap. It wobbles a little. It has a good attitude. | `desk`: the table |
| `insp.rig.desk.2` | JULES | The HP Pavilion, side open, like it's waiting for a checkup. | `desk`: the current machine (hp_pavilion), case open |
| `insp.rig.pc_current.1` | JULES | Two slots up top for memory, one for a drive. The rest is just dust and good intentions. | the open laptop innards |
| `insp.rig.shelf.1` | JULES | A shelf, level-ish. For the drives I trust. And the card for the case I haven't met. | `shelf` |
| `insp.rig.toolbox.1` | JULES | A tray for tools. Empty until the box arrives. It's very optimistic. | `toolbox`, before the iFixit order is owned |
| `insp.rig.toolbox.2` | JULES | The tray, full of tiny tools. Every one in its slot. Immaculate. | `toolbox`, after the iFixit order is owned |
| `insp.rig.tower.empty` | JULES | An empty tower made of light. It hums, even though nothing's in it. | `floor`: the gpu_build outline with nothing installed |
| `insp.rig.tower.partial` | JULES | The ghost is filling in. Part by part, the outline is becoming a computer. | some parts owned, some planned |
| `insp.rig.tower.full` | JULES | The tower, whole. Every slot full. I could cry. I'll just turn it on. | all seven parts owned and installed [NEW] |
| `insp.rig.tag.1` | JULES | A price tag on a ghost. Nobody's paid yet. It's a reminder, not a bill. | the planned price tag; shows `{price}` and the word 'planned' |
| `insp.rig.tag.2` | JULES | Coral tag, gold outline. That's the colour of a goal. | tag; the look guide's accents |

## D. Unboxing, the RAM install and the 'no static!' moment

When `items.json` flips a box to owned, the next load plays the unbox moment (props spec). The RAM install needs the iFixit strap once it is owned. Real parts give honest perks, never pay-to-win.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.unbox.1` | JULES | The box came. Open it. Slowly. Like it's the last of something. | unbox, any item |
| `insp.unbox.2` | JULES | Out of its box and into my hands. It was real the whole time. | unbox |
| `insp.unbox.3` | JULES | A box's whole job is to be opened. I'll let it finish. | unbox |
| `insp.unbox.strap.1` | JULES | The strap. Now I can touch the memory and not zap it. Progress. | unbox: the strap arrives |
| `insp.ram.start.1` | JULES | Time to install the memory. Slow hands. No sneezing. | `[E]` on the open laptop, strap not owned yet: a warning |
| `insp.ram.nostrap.1` | JULES | No strap, no static guard. I'd rather not fry sixteen gigs of hope. | install blocked until the strap is owned |
| `insp.ram.strap.1` | JULES | Clip on the metal. Strap on the wrist. Now I'm a grounded man. | strap on |
| `insp.ram.nostatic` | JULES | No static! Okay. Breathe. Seat the stick. One click, two. | the moment: a pun on 'no static'; Jules is careful |
| `insp.ram.click.1` | JULES | Click. It's in. I'd like to be modest about this, but I won't. | the memory seats |
| `insp.ram.done.1` | JULES | Sixteen gigs, and a laptop that suddenly has more open tools. Small. Honest. | the perk: slightly more open tools at once |
| `insp.ram.friend.1` | JULES | I could wait for a friend to help. Or I could be careful and brave. | an optional line for the real note 'waiting for a friend to help install' |
| `insp.ram.friend.2` | JULES | Handing the stick to a friend feels like trust. I'll offer. | optional [NEW]; NPCs never seek Jules, so he offers |
| `insp.m2.done.1` | JULES | The new drive's in. Room for scripts and loot. And nothing else, yet. | the NV3 installs into `m2_1`; the perk is storage |
| `insp.perk.toast` | TOAST | Rig upgrade: more tools open at once. | toast after the RAM install |
| `insp.perk.toast2` | TOAST | Rig upgrade: more room for scripts. | toast after the NV3 install |
| `insp.refresh.1` | JULES | Refresh the list. If I bought something real, the room should know. | optional terminal refresh command |
| `insp.refresh.2` | JULES | The room reads the list. It's just a list, but it's mine. | after a refresh |

## E. The wall: the build-plan sheet

The pegboard `wall` carries a build plan sheet that lists the seven planned parts and a running total (from the listed prices; planned, not paid). The total is a placeholder `{total}`; do not hard-code it in text.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.wall.sheet.1` | JULES | The plan. Seven parts, a running total, and a lot of hope. | examine the build-plan sheet |
| `insp.wall.sheet.2` | JULES | Total at the bottom: {total}. Planned. Not paid. It's a map, not a bill. | reading the total; keep the 'planned' wording |
| `insp.wall.sheet.3` | JULES | Each line on this sheet is a future me. He's very tall. | tiny joke on the sheet |
| `insp.wall.sheet.4` | JULES | A good plan is just a wish with a spreadsheet. | alt |
| `insp.wall.sheet.title` | SHEET | BUILD PLAN: the ghost PC | the sheet's header text [NEW] |
| `insp.wall.sheet.sub` | SHEET | Planned parts. Not paid. | sheet sub-line |

## F. Quiet props: the Name Log (each entry, ink and grey)

The Name Log is Theme A, 'I write the names'. A grey entry means Jules hasn't made it right yet; ink means he has. **No joke is stacked on any of these.** Lines are Jules's, one line each, plain. The names are Peyton's Name Log renames (Nate Briggs, Riley Cho, Tomás Reyes the late-bus rider, Imani Brooks). Specific harms here are **[NEW, needs Issac OK]** and kept vague on purpose.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.namelog.closed.1` | JULES | A notebook. The word 'names' on the cover. I wrote it myself. | examine the closed notebook |
| `insp.namelog.closed.2` | JULES | A small book for names. Not numbers. People. | closed, 2nd look |
| `insp.namelog.open.1` | JULES | A page of names. Some are in ink. A few have gone grey. | open the notebook |
| `insp.namelog.open.2` | JULES | Grey names are the ones I haven't made right. | tooltip-style, 2nd look |
| `insp.namelog.okafor.grey` | JULES | Mrs. Okafor, night custodian. She cleaned up after my mess. She never knew it was mine. | grey |
| `insp.namelog.okafor.ink` | JULES | Mrs. Okafor, night custodian. I told her. She said 'thank you for telling me.' | ink |
| `insp.namelog.cho.grey` | JULES | Riley Cho, 2nd-floor hall. She lent me a charger once. Then my hack cost her a week. | grey [NEW; the harm is vague on purpose] |
| `insp.namelog.cho.ink` | JULES | Riley Cho, 2nd-floor hall. I told her. We're fine. I still owe her a charger. | ink [NEW] |
| `insp.namelog.brandt.grey` | JULES | Lena Brandt. A name on a list. I never learned her face. | grey |
| `insp.namelog.brandt.ink` | JULES | Lena Brandt. I met her. She has a face. It's kind. | ink |
| `insp.namelog.reyes.grey` | JULES | Tomás Reyes, late-bus rider. The count says nobody rides. He does. | grey; ties to the Last Bus essay [NEW] |
| `insp.namelog.reyes.ink` | JULES | Tomás Reyes, late-bus rider. His ride got counted. He noticed. He nodded. | ink [NEW] |
| `insp.namelog.walt.grey` | JULES | Walt, 3rd-floor lab. I broke something of his, and I won't say what. | grey |
| `insp.namelog.walt.ink` | JULES | Walt, 3rd-floor lab. I fixed it, mostly. He let me keep the stool. | ink |
| `insp.namelog.brooks.grey` | JULES | Imani Brooks. I have her whole name now. I'll learn the rest. | grey |
| `insp.namelog.brooks.ink` | JULES | Imani Brooks. We talked. I listened for once. | ink |
| `insp.namelog.park.grey` | JULES | J. Park. Just initials. Just a record. I'm trying to learn the rest. | grey; initials slipping toward a code, on purpose |
| `insp.namelog.park.ink` | JULES | J. Park. Jordan. Not a code, a person. | ink [NEW first name; change freely] |
| `insp.namelog.nate.fading` | JULES | Nate. The first name's going grey. I know the rest of it. | the fading first-name entry (was 'Marcus') |
| `insp.namelog.nate.restored.1` | JULES | His name was Nate Briggs. | Jules writes it back in |
| `insp.namelog.nate.restored.2` | JULES | He worked nights. He fixed my wifi once. | second line (Graphy 2's) |
| `insp.namelog.hint` | JULES | Grey ones first. The ink can wait. | optional hint after a long idle with the book open |

## G. Quiet props: the HarborNet write-up (state-by-state)

A printed form with a name under a black bar. System: **HarborNet housing records** (the prologue plant, not the registrar mystery). Action: **written up, shifts suspended** (not fired). The wording is Peyton's final body; Jules's lines are plain, and **no joke is stacked on any of them.** The player meets Nate Briggs later (hook 1).

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.writeup.1` | JULES | A printed form. A name hidden under a black bar. Somebody wrote the name back by hand. | first look |
| `insp.writeup.2` | JULES | HarborNet Network Services. Incident summary. Confidential. Dull. Like it was meant to be. | reading the header |
| `insp.writeup.system` | JULES | System: HarborNet housing records. That's the one I made up the title in. | reading the system line [NEW; ties to the prologue plant] |
| `insp.writeup.findings` | JULES | 'Traced to a login belonging to the employee.' The login was a path I walked. | reading findings; Theme B, no joke |
| `insp.writeup.action` | JULES | Written up. Overnight shifts suspended. Because of me. | reading action; plain |
| `insp.writeup.note` | JULES | 'No further investigation is required.' That's the line that hurts. | reading the note |
| `insp.writeup.margin.1` | JULES | In the margin, in pen: Nate Briggs. It wasn't him. | the handwritten margin |
| `insp.writeup.margin.2` | JULES | Check the logs. Someone used his login. They could ask him or blame him. Blaming was cheaper. | the margin note (Graphy 2's wording; 18 words) |
| `insp.writeup.set_right.1` | JULES | I know what I have to do with this. Not today. But soon. | an optional line after the first look [NEW] |
| `insp.writeup.restored` | JULES | His name was Nate Briggs. He worked nights. He fixed my wifi once. | after Jules writes the name back in the Name Log; matches `ui.namelog.restored` |
| `insp.writeup.records` | JULES | Records 4469, 4470 and 4471. Three people, three numbers. They were people. | the record numbers; plain |
| `insp.writeup.meet.hook` | JULES | HOOK: when Jules finds Nate in person, a short scene is for Issac to approve. | not written; hook 1 of the darkness guide |

## H. Quiet props: Riley Cho and Tomás Reyes, in person (hooks; optional lines)

The Name Log entries can pay off in person, with ordinary short lines. **They never seek Jules.** These are 'if Issac wants them' lines. Each is a quiet beat; no joke on top.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.person.cho.1` | RILEY CHO | Oh. It's you. Charger's fine. Keep it. I mean it. | Riley, 2nd-floor hall, if Jules goes to her [HOOK, NEW] |
| `insp.person.cho.2` | RILEY CHO | Everyone messes up a week. It's okay to say so. | Riley, after Jules says it plainly [HOOK, NEW] |
| `insp.person.reyes.1` | TOMÁS REYES | Last bus is the only one I've got. Thanks for noticing. | Tomás, a late-bus rider at the Union Steps [HOOK, NEW] |
| `insp.person.reyes.2` | TOMÁS REYES | It's quiet back there. But it's mine. Don't take it off the map. | Tomás, if the essay saved the bus [HOOK, NEW] |
| `insp.person.nate.1` | NATE BRIGGS | I don't remember you. But I remember the shift. Thanks for coming. | Nate Briggs, at a night desk [HOOK, NEW] |
| `insp.person.nate.2` | NATE BRIGGS | Nobody asked me. That was the worst part. Not the shifts. | Nate Briggs [HOOK, NEW]; Theme A, no joke |

## I. Quiet props: the carved bird (a hook, three lines)

From the darkness guide's hook 8: a small thing Jules keeps from his black-hat days, tied to someone he hurt; he admits his story about why he kept it is a lie. **The whole story is Issac's.** These lines do not say who it was or what happened. A dusted look is for the model's `Dust_*` nodes.

| key | speaker | line | when / notes |
|---|---|---|---|
| `insp.bird.1` | JULES | A small carved bird. It's been on my shelf a long time. I have a reason for that. | first look [HOOK, NEW] |
| `insp.bird.2` | JULES | I tell people I keep it for luck. That isn't true. | second look [HOOK, NEW] |
| `insp.bird.3` | JULES | It's dusty. I keep meaning to clean it. I keep not meaning to. | dust nodes visible [HOOK, NEW] |
| `insp.bird.noclutter` | JULES | I can't throw this out. Not yet. | if the player tries to throw it away or sell it [HOOK, NEW] |

## Outcome ledger

| action | state | what the player gets | tone |
|---|---|---|---|
| Inspect a planned part | none | a ghost-PC joke and a `{price}` tag | playful |
| Inspect an ordered box | none | 'Arriving soon' and a wink | patient |
| Items flip to owned | unbox moment | a short unbox line, the prop moves to its slot | satisfying |
| Install the RAM | strap needed | 'No static!' and a small perk | honest |
| Read the wall sheet | none | a map of the ghost build | motivating |
| Open the Name Log | grey or ink entries | one plain line per name | Theme A |
| Read the write-up | none | the name under a black bar, then the margin note | Theme B |
| Meet Riley, Tomás or Nate | hook | a short plain scene | quiet |

## What this teaches the player
- **The room is the player's ledger:** real parts, real perks, no pay-to-win.
- **A planned thing is a goal, not a debt.** The tag says 'planned.'
- **Names matter.** The quiet props are the only ones with no jokes.
