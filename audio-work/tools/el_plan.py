"""Plan the ElevenLabs paid-plan generation for ALL lines in voice/lines.csv (Dec 2026, creator tier).
 * writes acting-tagged text into lines.csv ('tagged') for every row, sets engine=elevenlabs and el_voice
 * hero rows (the 50 curated rows that already had hand-written tags) are generated one line per call
 * all other rows are packed per speaker (<= 6 lines for main cast, <= 12 for townsfolk), blank-line separated, one call per pack;
   tools/el_split.py then cuts each pack into per-line files with word-level speech-recognition timestamps
 * prompts are written to ../voice/elevenlabs/_packs/pack_NNN.txt and the plan to ../voice/elevenlabs/_packs.json
Run: python3 el_plan.py   (idempotent; keeps lines.csv.pre_el.bak the first time)"""
import csv, json, os, re, shutil, hashlib
A = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CSVP = os.path.join(A, "voice", "lines.csv"); D = os.path.join(A, "voice", "elevenlabs"); PK = os.path.join(D, "_packs")
os.makedirs(PK, exist_ok=True)
VOICES = {   # name: voice_id (all from creative_list_voices)
 "Carl": "BisSY1UaEgMipJLxtUuX", "Roger": "CwhRBWXzGAHq8TQ4Fs17", "Jacob L. (Action Hero)": "g7S4FQ2DWsoSDG2djJf4", "Jessica": "cgSgspJ2msm6clMCkdW9",
 "Jennifer": "ktKyGIhgZlWuw9Scb5cF", "Julia": "PISHAuUdpudHJD4YWh9r", "Arthur": "HUhzc6T3O7ac6SwrrqL2", "Bill": "pqHfZKP75CvOlQylNhV4",
 "Callum": "N2lVS1w4EtoT3dr4eOWO", "Aurora": "36vXZVpHB6kztsgZIQYZ", "Dot": "VWH2c3eNaWZMOIq4VMUS", "Alice": "Xb7hH8MSUJpSbSDYk0k2", "Liam": "TX3LPaxmHKxFdv7VOQHJ",
 "George": "JBFqnCBsd6RMkjVDRZzb", "Brian": "nPczCjzI2devNBz1zQrb", "Sarah": "EXAVITQu4vr4xnSDxMaL", "Charlie": "IKne3meq5aSn9XLyUdCD", "Matilda": "XrExE9yKIg1WjnnlVkGX",
 "Daniel": "onwK4e9ZLuTAKqWW03F9", "Lily": "pFZP5JQG7iQjIQuC4Bku", "Laura": "FGY2WhTYpPnrIDTdsKH5", "Bella": "hpp4J3VqNfWAUOO0d1Us", "Will": "bIHbv24MWmeRgasZH58o",
 "Harry": "SOYHLrjzK2X1ezoPC6cr", "Chris": "iP95p4xoKVk53GoZ742B", "Eric": "cjVigY5qzO86Huf0OWal", "Elodie": "WwCnx4CdUkpmrh5ic6qJ", "Phalguni": "L3byiSo8keRhAPMA93vd",
 "Genie": "BOJvo8WJ82GISb40oWi9", "Jabari": "zzv1vRXMJbN36YsI0e3f", "Alan Ace": "1riC9LCgsmhq4ZULTvAz", "Nan": "jVMsZEw3hfmEAe9OUUtS", "Khadija": "qZLtY3uKOvI5JQ6oKpEr",
 "Kaylee": "Mq1xODcoHXXzYXUO0ImV", "Diego": "bzJeEp3MF2SS8KECamtH", "Zoe": "v8k6SLWEkG5MBLwGuscW", "Yammin": "74th2NNf9HCuFWBfw0cf", "Solange": "nBSuKxmxOadQQOUqOo9N",
 "Duke": "tJ8jLnWyrU40ZNjdube1", "Julie": "bsvxKjMCUkN29aCsYy8o", "Sean": "OjbpSzYRxIC0qMQF7c0E", "Lucy": "k3aBLZ4CYlclaAsNbEhg", "Autumn": "xlicDQTKpL4FQEp0IehJ",
 "Brock": "9y21fr6xHTsnvrCz9bGK", "Clyde": "nPczCjzI2devNBz1zQrb"}
CAST = {   # speaker -> default voice name. Mains keep the audition casting (docs/writing/20_voice_casting.md); townsfolk get varied age/accent/gender
 "jules": "Carl", "theo": "Roger", "tanner": "Jacob L. (Action Hero)", "pip": "Jessica", "mara": "Jennifer", "dean": "Arthur", "gus": "Bill", "izack": "Callum", "herald": "Aurora",
 "ines": "Dot", "polly": "Alice", "marcus": "Liam", "jorren": "George", "bram": "Brian", "nadia": "Sarah", "kael": "Charlie", "lyra": "Lily", "rachel": "Matilda", "waiter": "Daniel",
 "maya": "Elodie", "priya": "Phalguni", "june": "Sarah", "ruby": "Genie", "kai": "Liam", "omar": "Jabari", "felix": "Will", "leo": "Alan Ace", "ottilie": "Nan", "hale": "Daniel",
 "barista": "Khadija", "rider": "Kaylee", "dot": "Bella", "rex": "Harry", "rafa": "Diego", "benji": "Zoe", "ski": "Yammin", "amari": "Solange", "holland": "Duke", "dana": "Julie",
 "trey": "Sean", "pell": "Lucy", "oracle": "Autumn", "frat_a": "Brock", "frat_b": "Chris"}
MAIN = {"jules", "theo", "tanner", "pip", "mara", "dean", "gus", "izack", "herald"}
MOODTAG = {"happy": "cheerful", "surprised": "surprised", "annoyed": "annoyed", "hmm": "thoughtful", "laugh": "chuckling"}
CTXTAG = {"walkby": "friendly, calling out", "idle": "casual, relaxed", "react": "reacting", "greet": "warm greeting", "bump": "startled, flustered"}
VOCAB = [("deadpan", "deadpan"), ("dry", "dry"), ("pompous", "pompous"), ("grand", "grandly"), ("mock-heroic", "mock-heroic"), ("impatient", "impatient"), ("smug", "smug"),
         ("proud", "proud"), ("flat", "flat"), ("dramatic", "dramatic"), ("whisper", "whispering"), ("warm", "warm"), ("sheepish", "sheepish"), ("breathless", "breathless"),
         ("panic", "panicked"), ("excit", "excited"), ("tired", "tired"), ("nervous", "nervous"), ("calm", "calm"), ("earnest", "earnest"), ("sarcas", "sarcastic"),
         ("gentle", "gentle"), ("bored", "bored"), ("sad", "sad"), ("gleeful", "gleeful"), ("awed", "awed"), ("fast", "fast"), ("disbelief", "disbelieving"), ("flustered", "flustered"),
         ("stern", "stern"), ("solemn", "solemn"), ("tender", "tender"), ("playful", "playful"), ("wry", "wry"), ("weary", "weary"), ("thrilled", "thrilled"), ("apolog", "apologetic"),
         ("defensive", "defensive"), ("firm", "firm"), ("exasperat", "exasperated"), ("amused", "amused"), ("smirk", "smirking"), ("cheerful", "cheerful"), ("hushed", "hushed")]
def tags_for(r):
    ctx = r["context"].lower(); out = []
    for k, v in VOCAB:
        if k in ctx and v not in out: out.append(v)
        if len(out) == 2: break
    if r["id"].startswith(("npc_", "pey_", "snip_")) or not out:
        m = MOODTAG.get(r["mood"])
        c = next((v for k, v in CTXTAG.items() if f"_{k}_" in r["id"]), None)
        for t in (m, c):
            if t and t not in out and len(out) < 2: out.append(t)
    return out
def emphasize(text, ctx):
    for w in re.findall(r"\(stress: '([^']+)'", ctx):
        text = re.sub(r"\b" + re.escape(w) + r"\b", w.upper(), text, count=1) if w.lower() in text.lower() else text
    return text
rows = list(csv.DictReader(open(CSVP, encoding="utf-8"))); fields = list(rows[0].keys())
bak = CSVP + ".pre_el.bak"
if not os.path.exists(bak): shutil.copy(CSVP, bak)
hero = [r for r in rows if r["engine"] == "elevenlabs" and r["tagged"]]
hero_ids = {r["id"] for r in hero} if not os.path.exists(os.path.join(D, "_hero_ids.json")) else set(json.load(open(os.path.join(D, "_hero_ids.json"))))
json.dump(sorted(hero_ids), open(os.path.join(D, "_hero_ids.json"), "w"))
for r in rows:
    if r["id"] in hero_ids:
        nm = r["el_voice"] if r["el_voice"] in VOICES else CAST[r["speaker"]]
    else:
        t = tags_for(r); r["tagged"] = (f"[{', '.join(t)}] " if t else "") + emphasize(r["text"], r["context"])
        nm = CAST[r["speaker"]]
    r["engine"] = "elevenlabs"; r["el_voice"] = nm
    r["el_src"] = ""            # the old free-tier audition clips are replaced by paid-plan generations (kept archived)
with open(CSVP, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
packs = []; n = 0
def add(speaker, rs):
    global n
    n += 1; pid = f"pack_{n:03d}"; nm = rs[0]["el_voice"]
    prompt = " [long pause]\n\n".join(r["tagged"] for r in rs)
    open(os.path.join(PK, pid + ".txt"), "w", encoding="utf-8").write(prompt)
    packs.append(dict(pack=pid, speaker=speaker, voice=nm, voice_id=VOICES[nm], ids=[r["id"] for r in rs], plain=[r["text"] for r in rs], chars=len(prompt)))
hb = {}
for r in rows:
    if r["id"] in hero_ids: hb.setdefault((r["speaker"], r["el_voice"]), []).append(r)
for (sp, nm), rs in hb.items():          # hero lines: same speaker+voice, up to 5 per call (each line keeps its own hand-written acting tags)
    for i in range(0, len(rs), 5): add(sp, rs[i:i + 5])
by = {}
for r in rows:
    if r["id"] in hero_ids: continue
    by.setdefault((r["speaker"], r["el_voice"]), []).append(r)
for (sp, nm), rs in by.items():
    k = 10 if sp in MAIN else 14
    sizes = [6] if sp == "maya" else []        # maya's first 6 lines were generated first as the [long pause] test (pack_maya_test, kept)
    i = 0
    while i < len(rs):
        c = sizes.pop(0) if sizes else k
        add(sp, rs[i:i + c]); i += c
json.dump(packs, open(os.path.join(D, "_packs.json"), "w"), indent=1)
print(len(packs), "packs;", sum(p["chars"] for p in packs), "prompt characters;", sum(len(p["ids"]) for p in packs), "lines")
print(len([p for p in packs if len(p["ids"]) == 1]), "single-line calls")
