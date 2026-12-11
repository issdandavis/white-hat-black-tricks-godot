"""Round 4 (Dec 9): the two landing-choice branches (wrestle / sit), built from masters + cut-ins/portraits per the density brief.
Writes panels/branch_wrestle/ and panels/branch_sit/ (2208, 1920, lettered), a strip per branch (800w), and panels_round4.json.
usage: python3 md_strip_r4.py [wr|sit|both]"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import md_lettering as L
from md_lettering import INK, CREAM, GOLD, CORAL
from md_strip import letter, frame_full, save_png
from md_strip8 import art
from md_strip_r3 import cutin, portrait, B, FULL
from artlib import font

A = "/workspace/college-hacker-game/art-work/cutscenes/moving_day_test"
PAPER = (250, 240, 218)

def tight(tag, box):
    M = art(tag); W, H = M.size
    return M.crop((int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H))).resize((2208, 1242), Image.LANCZOS)

# n, slug, source, beat, camera, pan/zoom, hold, lines [(speaker,id,text)], bubbles, sfx
WR = [
 (1, "on_three", lambda: art("p8b"), "Mara: hands on hips, then up off the couch end; Jules slumped at the stair top", "28mm high from the stair top (the lead-in hold)", "slow 2% push", 2.4,
  [("MARA", "md_wr_00", "Okay, okay, I'm up. On three. ...THREE!")], [B("Okay, okay, I'm up. On three. ...THREE!", (0.4, 0.1), (0.66, 0.38), 330, "jag")], []),
 (2, "the_chorus", lambda: portrait("p7", "p6j", xy=(60, 560), size=480, rot=3), "Theo in the doorway, cans down; Jules's strained face as a portrait inset", "30mm low from the landing + 70mm portrait", "hold; inset pops 0.15 s", 4.2,
  [("THEO", "md_wr_01", "And so the hero chose the hard way. As heroes, tragically, do."), ("JULES", "md_wr_02", "You could help."), ("THEO", "md_wr_03", "I am helping. I'm the chorus.")],
  [B("And so the hero chose the hard way. As heroes, tragically, do.", (0.78, 0.13), (0.6, 0.3), 380), B("You could help.", (0.14, 0.4), (0.12, 0.6), 220), B("I am helping. I'm the chorus.", (0.8, 0.5), (0.6, 0.5), 300)], []),
 (3, "an_inch", "p6h", "Action: the couch rises an inch, legs driving", "26mm side-on from the rail", "quick 4% push", 2.0,
  [("MARA", "md_wr_25", "It moved! It moved an inch! I'm counting that.")], [B("It moved! It moved an inch! I'm counting that.", (0.2, 0.14), (0.4, 0.3), 340)], [("HNNGH", (0.82, 0.58), -6)]),
 (4, "the_good_tilt", "wr_tilt", "Mara points at the good tilt; Jules strains under the high end", "32mm Dutch -5 from the stair top", "hold", 3.4,
  [("MARA", "md_wr_50a", "Tilt it. No, the OTHER tilt. The good tilt."), ("JULES", "md_wr_50b", "Why does it have a corner on every side?")],
  [B("Tilt it. No, the OTHER tilt. The good tilt.", (0.22, 0.12), (0.12, 0.35), 320), B("Why does it have a corner on every side?", (0.74, 0.14), (0.68, 0.35), 320)], []),
 (5, "strategically", "p6d", "Breath out, Jules's head hangs: he is resting", "30mm low from the bottom of the stairs", "very slow pull 3%", 3.4,
  [("JULES", "md_wr_drain1", "I'm resting. Strategically."), ("MARA", "md_wr_drain2", "Your strategy looks a lot like standing there.")],
  [B("I'm resting. Strategically.", (0.84, 0.55), (0.64, 0.3), 280), B("Your strategy looks a lot like standing there.", (0.22, 0.2), (0.38, 0.34), 330)], []),
 (6, "very_good_couch", "wr_pat", "Jules pats the armrest and pleads", "55mm over the couch end", "hold", 3.8,
  [("MARA", "md_wr_75a", "Almost! It's thinking about it! Talk to it nicely!"), ("JULES", "md_wr_75b", "You're a very good couch. Please go upstairs.")],
  [B("Almost! It's thinking about it! Talk to it nicely!", (0.78, 0.84), (0.97, 0.7), 320), B("You're a very good couch. Please go upstairs.", (0.22, 0.14), (0.42, 0.38), 340)], []),
 (7, "its_in", "wr_win", "The couch is in the door. Mara fist up, Jules bent over his knees, Theo's can raised", "30mm from the stair top", "2% push", 3.6,
  [("MARA", "md_wr_win1", "It's IN. ...Fine. I owe you a latte."), ("THEO", "md_wr_win2", "It is done. Let the bards record that a stranger out-stubborned the landing.")],
  [B("It's IN. ...Fine. I owe you a latte.", (0.2, 0.12), (0.2, 0.3), 300), B("It is done. Let the bards record that a stranger out-stubborned the landing.", (0.8, 0.12), (0.52, 0.2), 380)], []),
 (8, "all_the_bards", lambda: tight("wr_win", (0.0, 0.0, 0.8, 0.8)), "Tighter on the same picture: Jules, Theo's grin, Mara already heading for the dryer", "same master, 1.25x crop", "slow 2% push", 0,
  [("JULES", "md_wr_win3", "Are you the bards?"), ("THEO", "md_wr_win4", "I'm all the bards. It's a small building."), ("MARA", "md_wr_win5", "Dryer's buzzing. Bet's a bet. Come by the counter and collect, champ.")],
  [B("Are you the bards?", (0.3, 0.1), (0.45, 0.45), 220), B("I'm all the bards. It's a small building.", (0.84, 0.3), (0.66, 0.28), 300), B("Dryer's buzzing. Bet's a bet. Come by the counter and collect, champ.", (0.3, 0.88), (0.25, 0.5), 360)], []),
]
SIT = [
 (1, "five_minutes", "sit_j", "Jules drops onto the free end; the couch exhales dust; Mara watches", "34mm from the stair top, head-on", "hold, 2% push", 3.4,
  [("JULES", "md_sit_01", "...Okay. Five minutes."), ("MARA", "md_sit_02", "'Five minutes,' he says.")],
  [B("...Okay. Five minutes.", (0.8, 0.12), (0.7, 0.3), 260), B("'Five minutes,' he says.", (0.15, 0.12), (0.2, 0.3), 270)], []),
 (2, "welcome_to_the_landing", "sit_t", "Theo on the top stair, can in hand, like a throne; the couple behind him on the couch", "30mm over the stair top", "hold", 4.6,
  [("THEO", "md_sit_03", "Welcome to the landing. Population: us, and now the couch."), ("THEO", "md_sit_04", "The couch can be the landing's now. Like a porch. A porch with a past.")],
  [B("Welcome to the landing. Population: us, and now the couch.", (0.17, 0.8), (0.37, 0.63), 340), B("The couch can be the landing's now. Like a porch. A porch with a past.", (0.8, 0.82), (0.5, 0.68), 380)], []),
 (3, "landing_fee", lambda: cutin("sit_t", "p7b", punch=True, rot=-3, pos="center", scale=0.55), "Cut-in: the can changes hands; the joke is in the price", "50mm insert over the landing wide", "hard cut in, hold", 3.4,
  [("JULES", "md_sit_05", "Is there a landing fee?"), ("THEO", "md_sit_06", "Just stories. And you rinse your soda can. I'm not an animal.")],
  [B("Is there a landing fee?", (0.2, 0.12), (0.3, 0.35), 250), B("Just stories. And you rinse your soda can. I'm not an animal.", (0.76, 0.86), (0.66, 0.7), 360)], []),
 (4, "the_stamp", lambda: cutin("sit_t", "p3b", rot=3, pos="left", scale=0.34), "Cut-in: the stamp again; Mara respects the couch", "45mm insert on the back cushion", "hold", 5.2,
  [("JULES", "md_sit_c2a", "It says 'Harbor Community College.' The sign says 'University.' Which is it?"), ("THEO", "md_sit_c2b", "Depends who's paying for the sign."), ("MARA", "md_sit_c2c", "The dean got a shiny new name. The couch kept the old one. I respect the couch.")],
  [B("It says 'Harbor Community College.' The sign says 'University.' Which is it?", (0.7, 0.13), (0.62, 0.3), 380), B("Depends who's paying for the sign.", (0.84, 0.56), (0.56, 0.62), 260), B("The dean got a shiny new name. The couch kept the old one. I respect the couch.", (0.28, 0.9), (0.2, 0.7), 400)], []),
 (5, "nature_documentary", lambda: portrait("sit_t", "p6rf", xy=(110, 90), size=500, rot=-3), "Portrait: Mara, dry, about the bus; Theo's can lifted for the migration", "70mm portrait inset on the landing wide", "inset pops 0.15 s", 4.4,
  [("THEO", "md_sit_c2d", "The great steel beast, migrating home. You'll see. It glows."), ("MARA", "md_sit_c2e", "I *ride* the great steel beast. Closers do. Every night.")],
  [B("The great steel beast, migrating home. You'll see. It glows.", (0.78, 0.86), (0.5, 0.7), 360), B("I *ride* the great steel beast. Closers do. Every night.", (0.52, 0.1), (0.3, 0.3), 360)], []),
 (6, "socks_wait", lambda: cutin("sit_j", "p5c", rot=-3, pos="right", scale=0.34), "Cut-in: Mara's laundry basket; the dryer buzzes; she stands up", "26mm insert of her at the laundromat", "hold", 5.0,
  [("MARA", "md_sit_exit1", "That's me. Socks wait for no woman."), ("MARA", "md_sit_exit2", "You owe me a latte, new kid. Counter's open Tuesday to Saturday. I'll know if you forget."), ("THEO", "md_sit_exit3", "Fare thee well, Mara of the Laundry.")],
  [B("That's me. Socks wait for no woman.", (0.2, 0.13), (0.3, 0.35), 280), B("You owe me a latte, new kid. Counter's open Tuesday to Saturday. I'll know if you forget.", (0.18, 0.88), (0.3, 0.7), 420), B("Fare thee well, Mara of the Laundry.", (0.82, 0.88), (0.74, 0.7), 300)], []),
 (7, "just_sit", "sit_q", "Evening deepens; Mara is gone; Jules and Theo on the landing, nobody timing anybody", "32mm over the stair top", "very slow pull 2%; lingerable", 0,
  [("THEO", "md_sit_q1", "You can just sit. Nobody's timing you."), ("JULES", "md_sit_q2", "What if I don't know?"), ("THEO", "md_sit_q3", "Then you sit on the landing and find out. Same rules.")],
  [B("You can just sit. Nobody's timing you.", (0.2, 0.14), (0.38, 0.45), 330), B("What if I don't know?", (0.82, 0.12), (0.7, 0.22), 240), B("Then you sit on the landing and find out. Same rules.", (0.78, 0.88), (0.5, 0.7), 360)], []),
]

def build(which):
    rows, sub, title = (WR, "branch_wrestle", "KEEP WRESTLING") if which == "wr" else (SIT, "branch_sit", "SIT AND MEET HIM")
    pre = "wr" if which == "wr" else "sit"
    pd = f"{A}/panels/{sub}"; os.makedirs(pd, exist_ok=True)
    meta = []; blocks = []; W = 800; sx = 1.45
    def gap(h): return Image.new("RGBA", (W, h), PAPER + (255,))
    t = gap(190); d = ImageDraw.Draw(t)
    d.text((40, 24), title, font=font("bangers", 84), fill=INK)
    d.text((44, 124), f"Landing choice branch  ·  {len(rows)} panels  ·  Moving Day", font=font("ui", 20), fill=(110, 90, 120))
    d.rectangle([40, 168, 200, 174], fill=CORAL); d.rectangle([200, 168, 260, 174], fill=GOLD); blocks.append(t)
    for (n, slug, src, beat, cam, pan, hold, lines, bub, sfx) in rows:
        M = art(src) if isinstance(src, str) else src()
        if M.size != (2208, 1242): M = M.resize((2208, 1242), Image.LANCZOS)
        name = f"{pre}_{n:02d}_{slug}"
        save_png(M, f"{pd}/{name}_2208x1242.png"); save_png(M.resize((1920, 1080), Image.LANCZOS), f"{pd}/{name}_1920x1080.png")
        spec = dict(bubbles=bub, sfx=sfx)
        save_png(letter(M, FULL, (1920, 1080), spec), f"{pd}/{name}_lettered_1920x1080.png")
        blocks.append(frame_full(letter(M, FULL, (W, 450), spec, sx_font=sx)))
        blocks.append(gap(120 if (hold == 0 or len(lines) > 2) else 60))
        meta.append(dict(n=n, file=f"panels/{sub}/{name}_2208x1242.png", lettered=f"panels/{sub}/{name}_lettered_1920x1080.png", beat=beat, camera=cam, pan_zoom=pan,
                         hold_s=hold, linger=(hold == 0), lines=[dict(speaker=a, id=b, text=c) for a, b, c in lines], source=src if isinstance(src, str) else "cut-in/portrait/crop over an existing master"))
        print("panel", name, flush=True)
    H = sum(b.height for b in blocks); S = Image.new("RGBA", (W, H), PAPER + (255,)); y = 0
    for b in blocks: S.alpha_composite(b, (0, y)); y += b.height
    save_png(S, f"{A}/{sub}_strip_800w.png"); print("STRIP", which, len(rows), W, H, flush=True)
    return dict(branch=sub, choice="Keep wrestling the couch" if which == "wr" else "Sit and meet him", panels=meta)

if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else "both"
    out = [build(k) for k in (["wr", "sit"] if w == "both" else [w])]
    jp = f"{A}/panels_round4.json"
    cur = json.load(open(jp)) if os.path.exists(jp) else {}
    for o in out: cur.setdefault("branches", {})[o["branch"]] = o
    cur["note"] = "hold_s 0 = lingerable, never auto-advance; line ids md_wr_25/50a/50b/75a/75b/drain* and md_sit_c2*/exit*/q* are my labels for existing lines in docs/writing/01 sections B, C2, C4 and P5 (text verbatim)."
    json.dump(cur, open(jp, "w"), indent=1)
