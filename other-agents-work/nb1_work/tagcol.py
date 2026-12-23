import re,sys
sys.path.insert(0,'.')
from tagged import T
P='/workspace/college-hacker-game/docs/writing/11_vo_scripts_v2.md'
MAP={"vo_tk_knight_01":"jules_1","vo_j_win_01":"jules_2","vo_tk_greek_02":"jules_3","vo_mara_a_bow_f3":"mara_a_1","vo_mara_a_thumbs_s1":"mara_a_2","vo_mara_a_salute_s2":"mara_a_3","vo_mara_b_shrug":"mara_b_1","vo_mara_b_bow":"mara_b_2","vo_theo_respect_06":"theo_1","vo_tt_trick":"theo_2","vo_tt_dragon":"theo_3","vo_izack_door":"izack_1","vo_izack_mug":"izack_2","vo_izack_for":"izack_3","vo_gus_odyssey_06":"gus_1","vo_gus_odyssey_12":"gus_2","vo_gus_odyssey_07":"gus_3","vo_dean_claim_05":"dean_1","vo_dean_claim_06":"dean_2","vo_ht_r2_break_machine":"dean_3","vo_ht_recess_1":"court_1","vo_ht_sentence_prompt":"court_2","vo_ht_tie_1":"court_3"}
L=open(P).read().split('\n')
out=[];n=0;bad=0;filled=0;intable=False
for ln in L:
    if ln.startswith('| ID | speaker | plain line |'):
        c=ln.split(' | '); c.insert(3,'tagged (v3, expressive)'); ln=' | '.join(c); intable=True; n+=1
    elif intable and ln.startswith('|---|'):
        ln=ln+'---|'
    elif intable and ln.startswith('| `vo_'):
        c=ln.split(' | ')
        if len(c)!=6: bad+=1; print('BAD',ln[:80])
        else:
            vid=c[0].strip('| `')
            t=T.get(MAP.get(vid,''),'')
            c.insert(3,('`'+t+'`') if t else '')
            if t: filled+=1
            ln=' | '.join(c)
    elif not ln.startswith('|'):
        intable=False
    out.append(ln)
print('tables',n,'bad',bad,'filled',filled)
open('/workspace/nb1_work/v2_tagged.md.tmp','w').write('\n'.join(out))
