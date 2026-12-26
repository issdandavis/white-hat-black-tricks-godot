
from PIL import Image, ImageDraw
import numpy as np
B='/workspace/college-hacker-game/godot_slice/assets/characters/'
tiles=[('mara/mara_mara_hair_cards_rgba',True),('jules/jules_jules_hair_cards_rgba',True),('mara/mara_mara_face_albedo',False),('mara/mara_mara_face_normal',False),('jules/jules_jules_face_rough',False),('jules/jules_jules_eye_albedo',False),('mara/mara_face_sss',False),('jules/jules_hair_cards_flow',False)]
W=Image.new('RGB',(1600,800),(255,0,255))
for i,(n,a) in enumerate(tiles):
    im=Image.open(B+n+'.png').convert('RGBA')
    arr=np.array(im).astype(float)
    print(n,im.size,'mean rgb',arr[...,:3].mean((0,1)).round(1),'std',arr[...,:3].std((0,1)).round(1),'alpha>0.42 %.2f mid %.2f'%((arr[...,3]>107).mean(), ((arr[...,3]>12)&(arr[...,3]<243)).mean()))
    bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im) if a else None
    t=(bg if a else im).convert('RGB'); t.thumbnail((400,400)); x,y=(i%4)*400,(i//4)*400
    W.paste(t,(x,y)); ImageDraw.Draw(W).text((x+4,y+4),n.split('/')[-1],fill=(255,255,0))
W.save('/workspace/cover_quality_research_dec25/texture_sheet.png')
