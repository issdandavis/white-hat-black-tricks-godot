"""Round 3 (Dec 5): the dense re-storyboard from docs/research/storyboard_density_micro_movements.md.
Moving Day = 25 panels (the doc's 24 + the offered-can insert it names first), Last Bus = 19 (the doc's 18 with the F2 counter line split
into the anticipation finger and the tap). Writes clean masters (2208x1242), 1920x1080 copies, lettered 1920x1080 panels, an 800 px strip,
and panels.json (beat, camera, pan/zoom, hold seconds, lines) for the Godot panel player.
usage: python3 md_strip_r3.py md|lb|both"""
import os, sys, json, shutil, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import md_lettering as L
from md_lettering import INK, CREAM, GOLD, CORAL
from md_strip import letter, frame_full, save_png, choices
from md_strip8 import art, master_p6
from artlib import font

A = "/workspace/college-hacker-game/art-work/cutscenes"
PAPER = (250, 240, 218); NIGHT = (30, 28, 52)

def paper_master(tag, bg):
    """a tall insert (1104x1242 render) centred on paper"""
    a = art(tag); M = Image.new("RGB", (2208, 1242), bg)
    h = 1242 - 72; w = int(a.width * h / a.height); a = a.resize((w, h), Image.LANCZOS)
    x = (2208 - w) // 2; M.paste(a, (x, 36)); ImageDraw.Draw(M).rectangle([x, 36, x + w - 1, 36 + h - 1], outline=INK, width=8)
    return M

def thunk_master():
    """the hit: punch in on the couch in the p6 wide (no face insets this time); the toad goes on in lettering"""
    a = art("p6"); W, H = a.size
    return a.crop((int(W * 0.12), int(H * 0.08), int(W * 0.88), int(H * 0.08) + int(W * 0.76 * 1242 / 2208))).resize((2208, 1242), Image.LANCZOS)

def cutin(base, ins, punch=False, night=False, rot=-3, pos="right", scale=0.62):
    """Persona / Max Payne style cut-in: the insert laid over a neighbouring master instead of a new full-width painting.
    base is dimmed a little so the cut-in reads; punch=True adds a sunburst in our own palette (gold/cream/coral by day, gold/violet-navy by night)."""
    from PIL import ImageEnhance, ImageFilter
    M = art(base).resize((2208, 1242), Image.LANCZOS)
    M = ImageEnhance.Brightness(M.filter(ImageFilter.GaussianBlur(2.5))).enhance(0.62 if night else 0.72).convert("RGBA")
    a = art(ins); w = int(2208 * scale); h = int(a.height * w / a.width)
    if h > 1000: h = 1000; w = int(a.width * h / a.height)
    a = a.resize((w, h), Image.LANCZOS).convert("RGBA")
    x = 2208 - w - 150 if pos == "right" else (150 if pos == "left" else (2208 - w) // 2); y = (1242 - h) // 2
    if punch:
        bw_, bh_ = int(w * 1.5), int(h * 1.45)
        bur = L.burst_bg(bw_, bh_, *(((255, 204, 64), (60, 52, 110), (140, 110, 200)) if night else ((255, 214, 110), (255, 245, 220), CORAL)), n=30, seed=3)
        m = Image.new("L", (bw_, bh_), 0); ImageDraw.Draw(m).ellipse([0, 0, bw_ - 1, bh_ - 1], fill=255)
        bur.putalpha(m.filter(ImageFilter.GaussianBlur(18)))
        M.alpha_composite(bur, (max(0, x + w // 2 - bw_ // 2), max(0, y + h // 2 - bh_ // 2)) if x + w // 2 - bw_ // 2 + bw_ <= 2208 else (2208 - bw_, max(0, y + h // 2 - bh_ // 2)))
    f = L.frame(a, bw=10, rot=rot)
    M.alpha_composite(f, (max(0, min(2208 - f.width, x - 24)), max(0, min(1242 - f.height, y - 24))))
    return M.convert("RGB")

def portrait(base, face, xy=(1600, 380), size=520, rot=-3):
    """Disco-style portrait for talk: a face inset laid on the neighbouring master"""
    M = art(base).resize((2208, 1242), Image.LANCZOS).convert("RGBA")
    f = art(face).resize((size, size), Image.LANCZOS).convert("RGBA")
    M.alpha_composite(L.frame(f, bw=8, rot=rot), xy)
    return M.convert("RGB")

def B(text, c, t, w=300, shape="round"): return (text, c, t, w, shape)

FULL = (0, 0, 1, 1); INS = (0.25, 0.04, 0.75, 0.96)
# n, slug, source, beat, camera, pan/zoom, hold s, lines [(speaker, id, text)], bubbles, sfx, strip crop, extra
MD = [
 (1, "wide_arrival", "p1", "Wide arrival, Front St; tiny Jules, duffel, gulls; bus at rest", "28mm high wide over Front St", "slow pan L->R 6%, fade in", 4.0,
  [("BUS DRIVER", "md_arr_01", "Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'")], [B("Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'", (0.2, 0.2), (0.335, 0.6), 330)], [], FULL, {"cap": "Harbor End · Front St / Cafe Row · 5:42 PM"}),
 (2, "bus_doorway", "p1b", "Anticipation: Jules in the bus doorway, hand tightens on the rail, weight onto the front foot", "32mm low from the sidewalk", "hold, 3% push", 2.0, [], [], [], FULL, {}),
 (3, "feet_on_the_curb", "p2", "Follow-through of the step; duffel in hand; the FREE sign whole", "35mm curb level, couch foreground", "slow zoom 5% to the couch", 3.0,
  [("JULES", "md_arr_02", "Bye, dorm. Hello, apartment above a laundromat.")], [B("Bye, dorm. Hello, apartment above a laundromat.", (0.16, 0.12), (0.24, 0.55), 320)], [], FULL, {}),
 (4, "hand_on_the_sign", lambda: cutin("p2", "p3h", rot=3, pos="right"), "Hand insert: fingertips under the lettering, small head tilt down", "45mm insert on the sign", "hold", 1.6, [], [], [], FULL, {}),
 (5, "the_quest_sign", lambda: paper_master("p3a", PAPER), "Sign insert, eyes on the words", "50mm insert", "hold, 2% push", 3.0,
  [("JULES", "md_arr_03", "'Free if you can get it upstairs.' That's not a sign. That's a quest.")], [B("'Free if you can get it upstairs.' That's not a sign. That's a quest.", (0.5, 0.86), (0.5, 0.74), 520)], [], INS, {}),
 (6, "the_stamp", lambda: paper_master("p3b", PAPER), "Stamp insert, the relic", "45mm insert on the back cushion", "hold", 3.2,
  [("JULES", "md_arr_04", "'Property of Harbor Community College.' It's older than the university. It's a relic.")], [B("'Property of Harbor Community College.' It's older than the university. It's a relic.", (0.5, 0.14), (0.5, 0.3), 560)], [], INS, {}),
 (7, "the_pause", "p4r", "Thought-change blink; eyes drop from the stamp to the couch; a breath (no gag)", "60mm, chest-up, same sidewalk", "very slow push 3%", 1.8, [], [], [], FULL, {}),
 (8, "its_hideous", "p4h", "Close-up, mouth set flat", "85mm f/2 close-up", "hold", 1.6,
  [("JULES", "md_arr_05a", "It's hideous.")], [B("It's hideous.", (0.84, 0.2), (0.66, 0.42), 260)], [], FULL, {}),
 (9, "its_perfect", "p4", "Same lens, follow-through: the smirk lands, shoulders drop, a breath out", "85mm f/2 close-up (0.3 s dissolve from 8)", "hold", 2.2,
  [("JULES", "md_arr_05b", "...It's perfect.")], [B("...It's perfect.", (0.84, 0.2), (0.66, 0.45), 260)], [], FULL, {}),
 (10, "mara_before_she_speaks", "p5a", "Anticipation: Mara's hands on the basket rim, eyes on the couch, about to speak", "58mm from Jules's side of the street", "hold", 1.5, [], [], [], FULL, {}),
 (11, "mara_in_the_doorway", "p5", "Weight in the door, basket against her hip, amused eyes", "40mm over Jules's shoulder", "pan 6% from Jules's shoulder to Mara", 3.6,
  [("MARA", "md_arr_06", "You're the new kid above the laundromat? That couch is NOT making it up those stairs.")], [B("You're the new kid above the laundromat? That couch is NOT making it up those stairs.", (0.72, 0.15), (0.585, 0.3), 420)], [], FULL, {}),
 (12, "bet_you_a_latte", "p5b", "Reverse over Mara's shoulder: Jules's small offer-hand", "42mm OTS reverse (same 180 line)", "hold", 1.8,
  [("JULES", "md_arr_07", "Bet you a latte.")], [B("Bet you a latte.", (0.72, 0.14), (0.52, 0.3), 240)], [], FULL, {}),
 (13, "youre_on", "p5c", "Mara has stepped out and set the basket down; hand freed, chin tilt", "26mm low single on Mara", "hold, 2% push", 3.2,
  [("MARA", "md_arr_08", "Oh, you're on. I'll even spot you. I've got forty minutes on the dryer.")], [B("Oh, you're on. I'll even spot you. I've got forty minutes on the dryer.", (0.26, 0.15), (0.4, 0.3), 380)], [], FULL, {}),
 (14, "hands_on_the_fabric", lambda: cutin("p6", "p6a", rot=-3, pos="left"), "Anticipation of the lift: fingers plant and dig into the couch fabric", "38mm insert at the couch end", "hold", 1.4, [], [], [], FULL, {}),
 (15, "first_heave", "p6h", "Action: legs drive, the couch rises an inch", "26mm side-on from the rail", "quick 4% push", 1.2, [], [], [("HNNGH", (0.3, 0.2), -6)], FULL, {}),
 (16, "pivot", master_p6, "Stair shove with both face insets", "28mm Dutch -7 up the stairs + two 70mm face insets", "insets pop (0.15 s overshoot)", 2.4,
  [("MARA", "md_arr_09", "Pivot. PIVOT!")], [B("Pivot. PIVOT!", (0.4, 0.14), (0.22, 0.22), 260, "jag")], [], FULL, {}),
 (17, "slipping_hands", lambda: cutin("p6", "p6s", rot=3, pos="right"), "Insert: Jules's fingers lose the fabric, follow-through of a failed push", "40mm insert on his hand", "hold", 1.8,
  [("JULES", "md_arr_10", "Why is it heavier going UP?")], [B("Why is it heavier going UP?", (0.3, 0.15), (0.4, 0.4), 300)], [], FULL, {}),
 (18, "tenured_professor", lambda: portrait("p6r", "p6rf"), "Mara replants her hands on the fabric; portrait inset carries the dry head tilt", "38mm from two steps down + 70mm portrait inset", "hold", 3.0,
  [("MARA", "md_arr_11", "Gravity's a tenured professor. It doesn't have to explain itself.")], [B("Gravity's a tenured professor. It doesn't have to explain itself.", (0.3, 0.13), (0.72, 0.36), 380)], [], FULL, {}),
 (19, "thunk", thunk_master, "The hit: the couch jams. THUNK. The toad (the one gag)", "punch-in crop of the p6 wide", "hard cut, 0.1 s shake", 2.2,
  [("JULES", "md_arr_12", "...It's stuck.")], [B("...It's stuck.", (0.84, 0.12), (0.74, 0.3), 240)], [("THUNK!", (0.5, 0.5), -9)], FULL, {"toad": True}),
 (20, "lives_here_now", "p6d", "After: breath out, shoulders drop, Jules's head hangs a second", "30mm low from the bottom of the stairs", "very slow pull 3%", 2.8,
  [("MARA", "md_arr_13", "It's not stuck. It lives here now.")], [B("It's not stuck. It lives here now.", (0.24, 0.14), (0.42, 0.3), 300)], [], FULL, {}),
 (21, "great_couch", "p6sit", "Mara flops onto one end: the couch bounces, she settles", "32mm across the landing", "hold", 2.6,
  [("MARA", "md_arr_14", "Honestly? Great couch.")], [B("Honestly? Great couch.", (0.15, 0.12), (0.3, 0.3), 260)], [], FULL, {}),
 (22, "door_creak", "p7a", "Anticipation: 3A door opens a sliver, the cans come out before the face", "40mm on the door", "hold", 1.4, [], [], [("creeak", (0.72, 0.22), 8)], FULL, {}),
 (23, "halt", "p7", "Theo in the doorway: cans up like trophies, mock-epic face", "30mm low from the landing over the couch back", "2% push; frame break in strip", 3.6,
  [("THEO", "md_arr_15", "Halt! Who disturbs the landing?"), ("THEO", "md_arr_16", "Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all.")],
  [B("Halt! Who disturbs the landing?", (0.2, 0.14), (0.4, 0.3), 280, "jag"), B("Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all.", (0.8, 0.2), (0.6, 0.32), 360)], [], FULL, {"stages": 2}),
 (24, "ambrosia", lambda: cutin("p7", "p7b", punch=True, rot=-3, pos="center", scale=0.6), "Insert: the offered can; Theo's hand gives, Jules's hand comes up", "50mm insert, side-on", "hold", 3.0,
  [("THEO", "md_arr_17", "Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible.")], [B("Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible.", (0.5, 0.09), (0.45, 0.2), 560)], [], FULL, {}),
 (25, "landing_hold", "p8b", "Landing hold: Jules's hand near the can, Mara has claimed her end; breath loop; choice", "28mm high from the stair top", "slow breath zoom 2%, no auto-advance", 0,
  [("MARA", "md_arr_18", "Take the soda, new kid. You owe me a latte.")], [B("Take the soda, new kid. You owe me a latte.", (0.27, 0.12), (0.455, 0.4), 300)], [], FULL, {"choices": True}),
]
LB = [
 (1, "empty_stop", "lb_bg", "Empty Cafe Row stop, night first; timetable may flutter", "28mm, the bg camera", "slow push 4%, fade in", 3.0, [], [], [], FULL, {"cap": "Cafe Row stop · 11:31 PM · last bus 23:45"}),
 (2, "mara_after_close", "lbm", "Mara at the shelter, weight on one hip, looking down the street", "40mm mid", "hold, breath loop ok", 2.2, [], [], [], FULL, {}),
 (3, "jules_approaches", "lbj", "Jules walks up, hands in his hoodie pocket, half silhouette", "38mm low from the curb", "slow 3% pan with him", 1.8, [], [], [], FULL, {}),
 (4, "night_creature", "lb1", "Her head turns; a thought-change blink; small smile. His hands stay in his pocket", "35mm mid-wide, shelter and street", "hold", 2.6,
  [("MARA", "02F_familiar", "Look at you. A night creature.")], [B("Look at you. A night creature.", (0.72, 0.16), (0.585, 0.33), 300)], [], FULL, {}),
 (5, "headlights", "lbh", "Anticipation: headlight bloom catches their faces; slight lean, no blink", "40mm two-shot from the street", "hold", 1.6, [], [], [], FULL, {}),
 (6, "bus_arrives", "lbbus", "The bus pulls in, darker body, door open, cabin spill on the curb", "28mm low from the stop", "2% push", 2.4,
  [("GUS (off)", "eb_g1", "Harbor loop. Sit anywhere.")], [B("Harbor loop. Sit anywhere.", (0.3, 0.14), (0.5, 0.4), 260)], [], FULL, {}),
 (7, "closers_ride", "lb2", "Curb, the two of them and the bus; she tips her head to the door", "32mm wide at the curb", "hold; two lettering stages", 3.6,
  [("MARA", "02F_closers", "Closers ride the last bus. Every night. Count us."), ("MARA", "02F_scripted", "Last bus. Gus doesn't wait, so don't make him.")],
  [B("Closers ride the last bus. Every night. Count us.", (0.25, 0.14), (0.4, 0.33), 320), B("Last bus. Gus doesn't wait, so don't make him.", (0.25, 0.86), (0.4, 0.62), 320)], [], FULL, {"stages": 2}),
 (8, "boarding_rail", lambda: cutin("lbbus", "lbrail", night=True, rot=3, pos="right"), "Boarding insert: Jules's hand closes on the rail, weight up the step", "42mm insert", "hold", 1.3, [], [], [], FULL, {}),
 (9, "every_night", "lbaisle", "Aisle: they walk in past empty seats (no invented riders)", "30mm from the back of the bus", "slow 3% push", 3.0,
  [("MARA", "F1", "Every night. Me, the dish guy, two nurses off the clinic shift.")], [B("Every night. Me, the dish guy, two nurses off the clinic shift.", (0.78, 0.16), (0.56, 0.36), 360)], [], FULL, {}),
 (10, "the_finger", "lb2b", "Anticipation: Mara's finger heads for the dead counter", "36mm over her shoulder", "hold", 2.4,
  [("MARA", "F2a", "See the rider counter by the door? Dead for weeks.")], [B("See the rider counter by the door? Dead for weeks.", (0.22, 0.14), (0.36, 0.32), 320)], [], FULL, {}),
 (11, "beep", lambda: cutin("lb2b", "lb3", punch=True, night=True, rot=-3, pos="right", scale=0.4), "The tap: it beeps; the numbers do not change", "50mm insert, tight on the box", "hard cut on the beep", 2.0,
  [("MARA", "F2b", "Beeps, then nothing.")], [B("Beeps, then nothing.", (0.22, 0.16), (0.3, 0.32), 280)], [("beep.", (0.45, 0.2), 6)], FULL, {}),
 (12, "counts_zero", "lbjq", "Jules glances at the box: small head tilt, a squint", "60mm single", "hold", 1.8,
  [("JULES", "F2c", "So it counts zero.")], [B("So it counts zero.", (0.2, 0.15), (0.38, 0.35), 240)], [], FULL, {}),
 (13, "with_confidence", "lb3b", "One-sided smile; she flicks the counter with a knuckle", "44mm from Jules's side", "hold", 2.8,
  [("MARA", "F2d", "It counts zero with confidence. Like the dean.")], [B("It counts zero with confidence. Like the dean.", (0.78, 0.15), (0.62, 0.32), 320)], [], FULL, {}),
 (14, "clipboard", lambda: cutin("lbaisle", "lbclip", night=True, rot=-3, pos="left"), "Insert: the driver's clipboard tally, coffee ring; Gus off-panel", "45mm insert on the dash", "hold", 2.6,
  [("MARA", "F3", "Driver keeps a clipboard tally. Nobody ever asks for it.")], [B("Driver keeps a clipboard tally. Nobody ever asks for it.", (0.25, 0.14), (0.4, 0.3), 340)], [], FULL, {}),
 (15, "not_counted", "lbsit", "Just sat: she looks at him, then away; a weight shift into the seat", "30mm from the front of the aisle", "hold, breath", 3.2,
  [("MARA", "F4", "So when the dean says 'empty'... he means 'not counted.'")], [B("So when the dean says 'empty'... he means 'not counted.'", (0.75, 0.14), (0.8, 0.36), 340)], [], FULL, {}),
 (16, "the_quiet_part", "lbwide", "Wider: empty bus, shoulders settle, the town in the glass", "24mm from the back", "very slow push 2%", 3.2,
  [("MARA", "F5", "...You can just ride. I like the quiet part.")], [B("...You can just ride. I like the quiet part.", (0.5, 0.12), (0.4, 0.4), 320)], [], FULL, {}),
 (17, "eleven_minutes", "lb4", "Through the window: she looks out, his profile still, heads clear", "40mm through the glass", "very slow pan 3%", 4.0,
  [("MARA", "F6", "This is my favorite part of the day. Nobody needs anything from me for eleven minutes.")], [B("This is my favorite part of the day. Nobody needs anything from me for eleven minutes.", (0.78, 0.16), (0.62, 0.4), 380)], [], FULL, {}),
 (18, "stop_talking", "lb4j", "Closer on Jules: he almost speaks; a hesitant hand", "62mm through the glass", "hold", 2.2,
  [("JULES", "F7", "Want me to stop talking?")], [B("Want me to stop talking?", (0.22, 0.15), (0.4, 0.36), 260)], [], FULL, {}),
 (19, "keep_doing_that", "lb4b", "Hold: a blink, a small smile, her head to the glass", "58mm through the glass", "lingerable, no auto-advance", 0,
  [("MARA", "F8a", "You weren't talking."), ("MARA", "F8b", "...Keep doing that.")], [B("You weren't talking.", (0.78, 0.14), (0.62, 0.36), 260), B("...Keep doing that.", (0.8, 0.84), (0.64, 0.6), 240)], [], FULL, {"stages": 2}),
]

def build(which):
    rows = MD if which == "md" else LB
    out = f"{A}/moving_day_test" if which == "md" else f"{A}/last_bus_stop"
    pre = "md" if which == "md" else "lb"; bgc = PAPER if which == "md" else NIGHT
    pd = f"{out}/panels"; os.makedirs(pd, exist_ok=True)
    old = [f for f in glob.glob(f"{pd}/*.png") if not os.path.basename(f).startswith(pre + "_r3_")]
    if old:
        os.makedirs(f"{pd}/round2", exist_ok=True)
        for f in old: shutil.move(f, f"{pd}/round2/{os.path.basename(f)}")
    meta = []; blocks = []; W = 800; sx = 1.45
    def gap(h): return Image.new("RGBA", (W, h), bgc + (255,))
    t = gap(190); d = ImageDraw.Draw(t)
    d.text((40, 24), "MOVING DAY" if which == "md" else "LAST BUS", font=font("bangers", 96), fill=INK if which == "md" else CREAM)
    d.text((44, 124), f"{len(rows)} panels  ·  round 3 acting pass  ·  Dec 5", font=font("ui", 20), fill=(110, 90, 120) if which == "md" else (190, 180, 220))
    d.rectangle([40, 168, 200, 174], fill=CORAL); d.rectangle([200, 168, 260, 174], fill=GOLD); blocks.append(t)
    for (n, slug, src, beat, cam, pan, hold, lines, bub, sfx, crop, ex) in rows:
        M = art(src) if isinstance(src, str) else src()
        if M.size != (2208, 1242): M = M.resize((2208, 1242))
        name = f"{pre}_r3_{n:02d}_{slug}"
        save_png(M, f"{pd}/{name}_2208x1242.png"); save_png(M.resize((1920, 1080), Image.LANCZOS), f"{pd}/{name}_1920x1080.png")
        spec = dict(bubbles=bub, sfx=sfx, caps=[(ex["cap"], (0.02, 0.03), 760)] if "cap" in ex else [])
        im = letter(M, (0, 0, 1, 1), (1920, 1080), spec)
        if ex.get("toad"): im.alpha_composite(L.frame(L.toad_couch((400, 286)), rot=3), (1460, 740))
        if ex.get("choices"): choices(im, (1920, 1080))
        save_png(im, f"{pd}/{name}_lettered_1920x1080.png")
        # strip block
        h = int(round(W * 1242 * (crop[3] - crop[1]) / (2208 * (crop[2] - crop[0]))))
        sp = dict(spec); sp["caps"] = []
        blk = frame_full(letter(M, crop, (W, h), sp, sx_font=sx))
        if ex.get("toad"):
            blk.alpha_composite(L.frame(L.toad_couch((300, 214)), rot=3), (W - 330, h - 240))
        if "cap" in ex:
            c = gap(56); L.caption(c, ex["cap"], (40, 14), maxw=720, size=22, anchor="lt", bw=2); blocks.append(c)
        blocks.append(blk)
        if ex.get("choices"):
            cb = Image.new("RGBA", (W, 300), (36, 30, 58, 255)); dd = ImageDraw.Draw(cb)
            L.caption(cb, "The couch is wedged on the landing like a sword in a stone.", (40, 24), maxw=700, size=24, fill=(36, 30, 58), border=GOLD, ink=CREAM)
            for i, tx in enumerate(("Keep wrestling the couch.", "Sit and meet him.")):
                y0 = 108 + i * 84
                dd.rounded_rectangle([40, y0, 760, y0 + 66], radius=14, fill=CREAM, outline=GOLD, width=4)
                dd.rounded_rectangle([54, y0 + 12, 96, y0 + 54], radius=9, fill=GOLD if i == 0 else CORAL, outline=INK, width=3)
                dd.text((75 - dd.textlength(str(i + 1), font=font("bangers", 32)) / 2, y0 + 12), str(i + 1), font=font("bangers", 32), fill=INK)
                dd.text((116, y0 + 16), tx, font=font("ui", 30), fill=INK)
            blocks.append(cb)
        # rhythm: tight gaps inside a beat, longer air where a feeling needs it
        air = {"md": {9: 140, 13: 110, 19: 40, 20: 130, 21: 110, 24: 60}, "lb": {1: 90, 4: 100, 7: 90, 13: 160, 16: 140, 17: 120, 18: 150}}[which]
        blocks.append(gap(air.get(n, 46 if not bub else 70)))
        meta.append(dict(n=n, file=f"panels/{name}_2208x1242.png", lettered=f"panels/{name}_lettered_1920x1080.png", beat=beat, camera=cam, pan_zoom=pan,
                         hold_s=hold, linger=(hold == 0), lines=[dict(speaker=a, id=b, text=c) for a, b, c in lines], render_tag=src if isinstance(src, str) else None))
        print("panel", n, name)
    H = sum(b.height for b in blocks); S = Image.new("RGBA", (W, H), bgc + (255,)); y = 0
    for b in blocks: S.alpha_composite(b, (0, y)); y += b.height
    sn = "webtoon_strip_800w.png" if which == "md" else "last_bus_strip_800w.png"
    if os.path.exists(f"{out}/{sn}") and not os.path.exists(f"{pd}/round2/{sn.replace('.png', '_round2.png')}"): shutil.copy(f"{out}/{sn}", f"{pd}/round2/{sn.replace('.png', '_round2.png')}")
    save_png(S, f"{out}/{sn}")
    json.dump(dict(cutscene=which, panels=meta, note="hold_s 0 = lingerable hold, never auto-advance; lines are in-engine text"), open(f"{out}/panels_round3.json", "w"), indent=1)
    print("STRIP", which, len(rows), "panels", W, "x", H)

if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "both"
    for k in (["md", "lb"] if w == "both" else [w]): build(k)
