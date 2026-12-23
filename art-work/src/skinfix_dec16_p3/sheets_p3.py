# pass 3 comparison sheets (PIL): pass 2 ("before", slice-skinfix-merge) vs pass 3 ("after", slice-skinfix-check)
from PIL import Image, ImageDraw, ImageFont
import os
R='/workspace/college-hacker-game/art-work/renders_skinfix_dec16'
OUT='/workspace/college-hacker-game/studio/handoff/gamer-grok/skin_mesh_movement_fix/previews'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
CH=['jules','mara','theo','gus']
def crop(p,box=None,size=(360,270)):
    im=Image.open(p).convert('RGB')
    if box: w,h=im.size; im=im.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    return im.resize(size, Image.LANCZOS)
def sheet(title,rows,cols,cells,out,size=(360,270)):
    W,H=size; lw=190; th=40; ch=26
    S=Image.new('RGB',(lw+W*len(cols),th+ch+H*len(rows)),(24,24,26)); d=ImageDraw.Draw(S)
    d.text((10,10),title,font=F,fill=(240,240,240))
    for j,c in enumerate(cols): d.text((lw+j*W+8,th+4),c,font=FS,fill=(220,220,200))
    for i,r in enumerate(rows):
        d.text((8,th+ch+i*H+H//2-10),r,font=FS,fill=(220,220,200))
        for j,c in enumerate(cols):
            p=cells(r,c)
            if p is None: continue
            path=p[0] if isinstance(p,tuple) else p
            if not os.path.exists(path): d.text((lw+j*W+20,th+ch+i*H+20),'missing',font=FS,fill=(255,80,80)); continue
            S.paste(crop(*p,size=size) if isinstance(p,tuple) else crop(p,size=size),(lw+j*W,th+ch+i*H))
    S.save(out); print(out,S.size)
B=lambda r: 'before_p3' if 'pass 2' in r else 'after_p3'
fb=(0.22,0.08,0.78,0.92)
sheet('Pass 3 faces: pass 2 vs pass 3, golden hour and night (HPS 2100K proposal), dialogue close-up',
  ['golden  pass 2','golden  pass 3','night HPS  pass 2','night HPS  pass 3'],CH,
  lambda r,c: (f"{R}/{B(r)}/{c}_{'golden' if 'golden' in r else 'nhps'}_face3_idle_relaxed.png",fb),
  f'{OUT}/p3_compare_faces_golden_night.png')
sheet('Pass 3 eyes + brows (day): procedural iris/cornea, clean brow strands, painted face detail',
  ['pass 2','pass 3'],CH, lambda r,c: (f"{R}/{B(r)}/{c}_day_eyes2_idle_relaxed.png",(0.1,0.15,0.9,0.75)),
  f'{OUT}/p3_compare_eyes_brows.png',size=(400,240))
sheet('Pass 3 hair (day): Mara coiled bun, strand-sheen shell; cards unchanged',
  ['pass 2','pass 3'],CH, lambda r,c: (f"{R}/{B(r)}/{c}_day_hair_idle_relaxed.png",(0.2,0.2,0.85,0.95)),
  f'{OUT}/p3_compare_hair.png')
sheet('Pass 3 necklines + collars (golden, pass-2 framing): rims Taubin-smoothed, no see-through holes',
  ['pass 2','pass 3','night pass 2','night pass 3'],CH,
  lambda r,c: (f"{R}/{B(r)}/{c}_{'night' if 'night' in r else 'golden'}_face_idle_relaxed.png",(0.25,0.55,0.85,1.0)),
  f'{OUT}/p3_compare_collars.png',size=(360,180))
sheet('Pass 3 cast lineup (golden hour + night HPS): Jules, Mara, Theo, Gus',['pass 2','pass 3'],['golden','night HPS'],
  lambda r,c: f"{R}/{B(r)}/cast_{'golden' if c=='golden' else 'nhps'}_lineup_idle_relaxed.png",
  f'{OUT}/p3_cast_lineup_compare.png',size=(640,480))
sheet('Faces at the 3.8 m gameplay distance (golden): pass 2 vs pass 3',['pass 2','pass 3'],['cast'],
  lambda r,c: (f"{R}/{B(r)}/cast_golden_lineup_faces_idle_relaxed.png",(0.0,0.2,1.0,0.8)),
  f'{OUT}/p3_gameplay_distance_faces.png',size=(960,432))
# hero still: pass 3 golden lineup at full size
im=Image.open(f"{R}/after_p3/cast_golden_lineup_idle_relaxed.png").convert('RGB'); im.save(f'{OUT}/p3_cast_lineup_golden.png'); print('lineup still', im.size)
