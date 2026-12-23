import re,sys
sys.path.insert(0,'/workspace/nb1_work')
src=open('/workspace/nb1_work/build11.py').read().split("HEAD=")[0]
exec(src)
PAL["COURT"]=PAL["HERALD"]; PAL["OTTILIE\\*"]=("m p d b w","ah o oo ee")
D='/workspace/college-hacker-game/docs/writing/'
t=open(D+'11_vo_scripts.md').read().split('\n')
CUT="""tk_greek_08 tk_knight_11 tk_scifi_08 tk_scifi_09 j_win_07 j_win_09
tan_reply_03 tan_reply_07 tan_reply_09 tan_knight_02 tan_knight_08 tan_knight_09 tan_greek_01 tan_greek_03 tan_greek_05 tan_greek_07 tan_greek_09 tan_greek_10
tan_flinch_02 tan_flinch_05 tan_flinch_07 tan_idle_02 tan_idle_04 tan_idle_05 tan_idle_06 tan_yield_02 tan_yield_04 tan_yield_09 tan_yield_10 tan_redface_01 tan_redface_05 tan_redface_07
dean_claim_04 herald_partial_03 herald_none_03 herald_none_04 herald_none_05 herald_revise_04
ht_warning_4 ht_ribbon_2 ht_welcomeback_3 ht_dean_seat_2""".split()
CUT=set("vo_"+c for c in CUT)
EDIT={
"vo_theo_g_thumbs":"A thumb. The Oracle has spoken. ...It said 'fine.'",
"vo_theo_g_victory":"A hero returns. Hold the pose. Hold it. Hold it. Okay, I'm getting tired for you.",
"vo_theo_g_shrug":"The shrug. The oldest philosophy. Socrates would be proud, and also confused.",
"vo_mara_a_thumbs_f1":"Thumbs up. 6/10. Warm and dependable.",
"vo_mara_a_bow_s2":"A bow. In my cafe. ...Thank you, sir.",
"vo_mara_b_laugh":"(a short breath through the nose) ...Not here.",
"vo_izack_door":"Door's open. It always is. The hinge needs calibrating. I've given up.",
"vo_izack_chalk":"Chalk means I can write an equation. An equation means the world still makes sense.",
"vo_ht_recess_2":"Recess. The court requires a snack and a lie-down.",
"vo_ht_stamp_2":"Steady Laurel. A few leaves fell. The tree is fine.",
"vo_ht_warning_3":"That doesn't fit. No leaf lost. The bench is feeling generous.",
"vo_ht_onelast_1":"One leaf left. The bench is, for now, still listening.",
"vo_ht_welcomeback_1":"Back from recess, refreshed. Five leaves. Proceed.",
}
pat=re.compile(r"^\| `(vo_[a-z0-9_]+)` \| ([^|]+) \| (.*?) \| ([^|]*) \| ([a-z]+) · ([SML]) \| (.*) \|$")
out=[];cut=0;ed=0;sec=None;secn={}
seen=set()
for l in t:
    m=pat.match(l)
    if m:
        i=m.group(1)
        if i in CUT: cut+=1; seen.add(i); continue
        if i in EDIT:
            spk=m.group(2).strip().replace('\\*','*')
            pal=spk if spk in PAL else ("HERALD" if spk=="COURT" else spk)
            if spk=="OTTILIE*": pal="OTTILIE\\*"
            line=EDIT[i]
            esc=lambda s:s.replace('|','\\|')
            g=gib(i,pal if pal in PAL else "HERALD",line)
            note=m.group(7)
            cu=cues(line)
            note=re.sub(r"\s*\((stress|pause|ends)[^)]*\.\)$","",note)
            l=f"| `{i}` | {m.group(2)} | {esc(plain(line))} | {esc(g)} | {m.group(5)} · {lc(line)} | {note}{(' ('+cu+'.)') if cu else ''} **(v2)** |"
            ed+=1; seen.add(i)
        secn[sec]=secn.get(sec,0)+1
    else:
        h=re.match(r"^## ([A-S])\. ",l)
        if h: sec=h.group(1)
    out.append(l)
assert seen==CUT|set(EDIT), (CUT|set(EDIT))-seen
txt='\n'.join(out)
# section counts
total=0
def rep(m):
    global total
    k=m.group(1); n=secn[k]; total+=n
    return f"| {k} | {m.group(2)} | {n} |"
txt=re.sub(r"^\| ([A-S]) \| (.*?) \| \d+ \|$",rep,txt,flags=re.M)
txt=re.sub(r"\| \| \*\*Total\*\* \| \*\*\d+\*\* \|",f"| | **Total** | **{total}** |",txt)
txt=txt.replace("# 11 · VO Line Sheets (for MELON DIABLO)","# 11 (v2) · VO Line Sheets, tightened (for MELON DIABLO)")
txt=txt.replace("> **Status: complete first pass (Dec 5, 2026), by New Bot 1 (writing lane).**",f"> **Status: v2, review pass applied (Dec 5, 2026, t213u), by New Bot 1 (writing lane). `11_vo_scripts.md` (v1) is untouched.** v2 **cuts {cut} rows and tightens {ed}** (list in `19_voice_review.md`; IDs of the other {total} rows are unchanged). **Changelog:** Tanner\\* 62 → {secn['G']} (flat repeats, a CrossFit brand line, 'Same energy' and 'Don't make it weird' meme phrasing cut); a meme line ('Your power level…') and three flat Jules lines cut; Theo\\*'s gesture replies lose their exclamation marks (he is deadpan); Mara's one bread idiom is gone; Mara Take B's second 'Mm.' is now 'Not here.'; Izack's two long lines are trimmed; six Herald rows and six COURT rows are cut or varied (the Herald is superseded by COURT; keep the Herald only if the build keeps the 09 H6 pool). Original v1 status follows.\n>\n> **v1 status:**",1)
txt=txt.replace("3. **A Herald voice** for the Hearing results (section P)? It is optional. With no voice, they stay as on-screen text.","3. **A Herald voice** for the Hearing results (section P)? v2 recommends **dropping the Herald and using COURT** (one voice for the whole Hearing). With no voice, they stay as on-screen text.")
open(D+'11_vo_scripts_v2.md','x').write(txt)
print(cut,ed,total,secn)
