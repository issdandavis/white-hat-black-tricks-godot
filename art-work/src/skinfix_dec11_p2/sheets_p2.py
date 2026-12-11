# pass 2 comparison sheets (PIL). Columns per character, label strip on top.
from PIL import Image, ImageDraw, ImageFont
R='/workspace/college-hacker-game/art-work/renders_skinfix_dec11'
OUT='/workspace/college-hacker-game/studio/handoff/gamer-grok/skin_mesh_movement_fix/previews'
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
FS=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
CH=['jules','mara','theo','gus']
def crop(p,box=None,size=(360,270)):
    im=Image.open(p).convert('RGB')
    if box: w,h=im.size; im=im.crop((int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)))
    return im.resize(size)
def sheet(title,rows,cols,cells,out,size=(360,270)):
    W,H=size; lw=170; th=40; ch=26
    S=Image.new('RGB',(lw+W*len(cols),th+ch+H*len(rows)),(24,24,26)); d=ImageDraw.Draw(S)
    d.text((10,10),title,font=F,fill=(240,240,240))
    for j,c in enumerate(cols): d.text((lw+j*W+8,th+4),c,font=FS,fill=(220,220,200))
    for i,r in enumerate(rows):
        d.text((8,th+ch+i*H+H//2-10),r,font=FS,fill=(220,220,200))
        for j,c in enumerate(cols):
            p=cells(r,c)
            if p: S.paste(crop(*p,size=size) if isinstance(p,tuple) else crop(p,size=size),(lw+j*W,th+ch+i*H))
    S.save(out); print(out,S.size)
fb=(0.15,0.05,0.85,0.95)
# 1 faces golden / night: pass 1 vs pass 2
sheet('Pass 2 skin: pass 1 vs pass 2, golden hour and current night (sodium)',
  ['golden  pass 1','golden  pass 2','night  pass 1','night  pass 2'],CH,
  lambda r,c: f"{R}/{'after_final' if 'pass 1' in r else 'after_p2'}/{c}_{r.split()[0]}_face_idle_relaxed.png",
  f'{OUT}/p2_compare_faces_golden_night.png')
# 2 night lighting compare
M=[('night','current night (HPS #FF9A3C)'),('nhps','HPS 2100K #FFA552'),('nled','LED 3500K #FFDDB4'),('nmoon','moon only, yellow-white'),('nporch','porch 2700K #FFB86E')]
sheet('Night lighting proposal (pass 2 skin): current vs bulb mix and moon-only',[m[1] for m in M],CH,
  lambda r,c: f"{R}/after_p2/{c}_{[m[0] for m in M if m[1]==r][0]}_face_idle_relaxed.png",
  f'{OUT}/p2_night_lighting_compare.png',size=(300,225))
# 3 hair close-ups
sheet('Hair close-ups (day): pass 1 vs pass 2 (smoother alpha, no blue sheen)',['pass 1','pass 2'],CH,
  lambda r,c: f"{R}/{'p1_hair' if r=='pass 1' else 'after_p2'}/{c}_day_hair_idle_relaxed.png",
  f'{OUT}/p2_compare_hair.png')
# 4 Jules vs Theo
sheet('Jules vs Theo: pass 1 vs pass 2 (Theo jaw/nose/brow/cheek push)',['golden face','day eyes'],
  ['Jules p1','Theo p1','Jules p2','Theo p2'],
  lambda r,c: f"{R}/{'after_final' if 'p1' in c else 'after_p2'}/{c.split()[0].lower()}_{'golden_face' if r=='golden face' else 'day_eyes'}_idle_relaxed.png",
  f'{OUT}/p2_compare_jules_vs_theo.png')
# 5 cloth + Gus clips (day bend jog)
sheet('Cloth and jog pose (day, jog bend): pass 1 vs pass 2 (Gus now has his own jog)',['pass 1','pass 2'],CH,
  lambda r,c: f"{R}/{'after_final' if r=='pass 1' else 'after_p2'}/{c}_day_bend_jog.png",
  f'{OUT}/p2_gus_clips_and_cloth.png')
