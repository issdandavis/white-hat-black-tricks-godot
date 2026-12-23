import random, re, math
from vo_data import SECTIONS
PAL={"JULES":("d m l k b n r f t v","a i o e u"),"TANNER":("br gr h v d m g b","o u a oh"),
"THEO":("m d n b p","m o u ee"),"MARA":("k r n sh t l v","a e i o"),
"DEAN":("h b v m d g t","ur or en um ar"),"GUS":("g m h d w b","ar oh ul oo ag"),
"PIP":("p w b y g n","i ee a u o"),"IZACK":("m l th w s r","ah el en ori ol u"),
"HERALD":("t d k v h r","a ah or ail o")}
SPECIAL={"vo_j_eff_01":"hnh.","vo_j_eff_02":"hnnnh.","vo_j_eff_03":"HNNNNH!","vo_j_eff_04":"hahh. mi-DO.","vo_j_eff_05":"Ha! HA!","vo_j_eff_06":"oof.","vo_j_eff_07":"ow. fi-ne, mi fo-ne.","vo_j_eff_08":"ah.",
"vo_dean_wobble_03":"hm!","vo_dean_wobble_04":"hurm, HURM.","vo_theo_respect_01":"Reh-SPEHKT.","vo_theo_respect_02":"Reh-SPEHKT.","vo_theo_respect_03":"...Reh-SPEHKT.","vo_theo_respect_04":"REH-spekt.","vo_theo_respect_05":"Reh-SPEHKT. Jen-yu-ine-lee.","vo_theo_respect_06":"Reh-SPEHKT. Doo kow-ch reh-spekt-s yoo doo.","vo_theo_respect_07":"Reh-spehkt.","vo_theo_respect_08":"Reh-SPEHKT. ...Pee-zah?"}
def words(s):
    s=re.sub(r"\([^)]*\)","",s).replace("\\","")
    toks=s.split()
    out=[]
    for t in toks:
        emph = "*" in t
        w=re.sub(r"[^A-Za-z']","",t)
        p=re.search(r"[.,!?…]+$",t.replace("*",""))
        p=p.group(0) if p else ""
        if "..." in t: p="..."
        if w: out.append((w,emph,p))
    return out
def gib(i,spk,line):
    if i in SPECIAL: return SPECIAL[i]
    ws=words(line)
    if not ws: return line
    rng=random.Random(i)
    on,vo=PAL[spk]; on=on.split(); vo=vo.split()
    nchunk=min(len(ws),7 if len(ws)<30 else 16)
    chunks=[[] for _ in range(nchunk)]
    for k,w in enumerate(ws): chunks[min(nchunk-1,k*nchunk//len(ws))].append(w)
    out=[]
    for c in chunks:
        L=sum(len(w[0]) for w in c)
        n=1 if L<=3 else 2 if L<=8 else 3
        syl=[rng.choice(on)+rng.choice(vo) for _ in range(n)]
        emph=any(w[1] for w in c)
        if emph: k=rng.randrange(n); syl[k]=syl[k].upper()
        wd="-".join(syl) if n>1 else syl[0]
        p=c[-1][2]
        out.append(wd+p)
    g=" ".join(out)
    g=g[0].upper()+g[1:]
    if not re.search(r"[.!?…]$",g) and not g.endswith("..."): g+="."
    return g
def plain(s): return s.replace("\\*","\u2217").replace("*","").replace("\u2217","\\*")
def cues(line):
    c=[]
    em=re.findall(r"\*([^*]+)\*",line.replace("\\*","\u2217"))
    em=[e.strip(".,!?") for e in em if "\u2217" not in e]
    if em: c.append("stress: "+", ".join(f"'{e}'" for e in em))
    if "..." in line: c.append("pause at '...'")
    if line.rstrip().endswith("!"): c.append("ends up/bright")
    return "; ".join(c)
def lc(line):
    n=len(re.sub(r"\([^)]*\)","",line).split())
    return "S" if n<=3 else "M" if n<=9 else "L"
def esc(s): return s.replace("|","\\|")
HEAD="| ID | speaker | plain line | gibberish (placeholder) | mood · len | delivery notes |\n|---|---|---|---|---|---|\n"
out=[]
total=0
for s in SECTIONS:
    out.append(f"## {s['key']}. {s['title']}\n\n{s['intro']}  \n*Source: {s['ref']}.*\n\n"+HEAD)
    for i,spk,line,mood,note in s['rows']:
        total+=1
        cu=cues(line); nt=note+(" ("+cu+".)" if cu else "")
        out.append(f"| `{i}` | {spk} | {esc(plain(line))} | {esc(gib(i,spk,line))} | {mood} · {lc(line)} | {esc(nt)} |\n")
    out.append("\n")
open('vo_body.md','w').write("".join(out))
print(total)
