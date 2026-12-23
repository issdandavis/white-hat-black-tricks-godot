import json, collections
m=json.load(open('/workspace/hand-joint-ml/videos/commons_meta.json'))
d=json.load(open('/workspace/hand-joint-ml/tracking/hands_clean.json'))
cnt=collections.Counter(r['video'] for r in d['records']); cat={}
for r in d['records']: cat[r['video']]=r['category']
test={'Touch_Typing_example._Monkeytype_160WPM+.webm','ASL_Video_Series-_Managing_Stress_and_Anxiety.webm','Double_hand_gestures_lesson_in_Bharatanatyam_dance_(2019).webm','Woman_counting_on_fingers.webm','Clean_hands_short.webm','HandWaveExample.webm'}
rows=[]
for k,v in m.items():
    f=v['file'].split('?')[0].split('/')[-1]
    rows.append((cnt.get(f,0), k.replace('File:',''), v['license'], v.get('artist',''), cat.get(f,'-'), 'held-out test' if f in test else ('train' if cnt.get(f,0) else 'no kept hands'), v['page']))
rows.sort(key=lambda r:-r[0])
L=["# SOURCES: hand reference videos and motion data","",
"Collected Dec 20, 2026 (PT) for learning finger-joint bending. All videos come from Wikimedia Commons; each file's license was read from the Commons file page metadata (LicenseShortName) at download time.",
"Downloaded clips and extracted frames stay in the working folder /workspace/hand-joint-ml/videos/ and frames/. They are NOT copied into the game handoff. Only derived numbers (joint angles, the trained model, pose rotations) and renders of the game characters are staged.",
"",
"No private photos or videos of Issac, and no attachments, were used.","",
"## Videos","",
"| # | Commons file | License | Author / source | Category | Kept hands | Split | Page |","|---|---|---|---|---|---|---|---|"]
for i,r in enumerate(rows,1):
    L.append(f"| {i} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[0]} | {r[5]} | {r[6]} |")
tot=sum(r[0] for r in rows)
bylic=collections.Counter()
for r in rows: bylic[r[2]]+=r[0]
L+=["",f"Totals: {len(rows)} clips downloaded, {sum(1 for r in rows if r[0]>0)} contributed kept hands, {tot} kept hand detections.",
"Kept hands by license: "+", ".join(f"{k}: {v}" for k,v in bylic.most_common())+".","",
"License notes:",
"- CC0 and public domain: free to use, including in game files.",
"- CC BY 3.0/4.0: usable with credit to the author.",
"- CC BY-SA 3.0/4.0: usable with credit, but adaptations must be shared under the same license. Only numeric joint angles were derived from these clips, and no footage is shipped. If the team wants to avoid share-alike obligations entirely, the model can be retrained on the CC0, public-domain and CC BY clips only (the scripts support this by filtering videos).",
"- Real people appear in these videos. Only derived landmark coordinates and angles are used downstream, and no frame or likeness is placed in game files.","",
"## Animation data used for the fingertip (DIP) correction","",
"| Source | License | Location | Use |","|---|---|---|---|",
"| Quaternius Universal Animation Library 1 and 2 (Standard) | CC0 1.0 | /workspace/shared-tools/motion_packs/raw/art_packs/quaternius_ual/ | 5,174 sampled hand poses (1,165 unique within 2 deg) from 86 clips, used to fit DIP = f(PIP) per finger. Hand-keyed animation, not video. |","",
"## Checked but NOT used","",
"| Dataset | License found | Reason |","|---|---|---|",
"| FreiHAND | research purposes only, commercial use prohibited (dataset page) | not permissive |",
"| InterHand2.6M | CC BY-NC 4.0 (project page) | non-commercial |",
"| AssemblyHands | CC BY-NC 4.0 (project page) | non-commercial |",
"| DexYCB | reported CC BY-NC 4.0 in earlier checks; the saved page did not show license text | non-commercial / unconfirmed, not used |",
"| HO-3D, H2O | license text not found on the saved pages | unconfirmed, not used |",
"| HanCo | page could not be fetched | unconfirmed, not used |",
"| CMU BVH (/workspace/college-hacker-game/art-work/vendor/cmu_bvh/) | CMU mocap, free | skeleton has only one finger base and a thumb per hand, no per-joint finger data |",
"| 100STYLE BVH | | skeleton stops at the wrists |",
"| /workspace/youtube_refs | ordinary copyrighted gameplay | not hand references, not used |",
"| MediaPipe Hand Landmarker model | Apache-2.0 | tracking tool only, not training data |",
]
open("/workspace/hand-joint-ml/SOURCES.md","w").write("\n".join(L)+"\n")
print("\n".join(L))
