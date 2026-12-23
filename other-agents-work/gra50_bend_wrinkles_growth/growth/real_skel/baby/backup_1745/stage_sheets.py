import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.dirname(os.path.abspath(__file__)) + '/../renders/baby'
def font(sz,b=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''), sz)
ST=[(-0.5,'fetus ~5 mo'),(0.0,'newborn'),(0.75,'crawling ~9 mo'),(1.5,'walking toddler'),(4.0,'4 y'),(8.0,'8 y'),(13.0,'13 y'),(18.0,'18 y adult')]
PW,PH=300,520
def tile(path):
    return Image.open(path).convert('RGB').resize((PW,PH), Image.LANCZOS)
# baby stages: rows = views, columns = stages, normal and disuse blocks
babies=ST[:4]
views=[('','front'),('_side','side'),('_tq','three-quarter')]
for cond in ('normal','disuse'):
    S=Image.new('RGB',(PW*4+20, 70+(PH+34)*3+30),(24,26,30)); d=ImageDraw.Draw(S)
    d.text((S.width//2,12),'Baby stages, %s: real skeleton, camera fitted to each stage'%('normal activity' if cond=='normal' else 'disuse after birth'),font=font(26,True),fill=(240,240,235),anchor='ma')
    for j,(a,lab) in enumerate(babies):
        for i,(suf,vn) in enumerate(views):
            x=10+j*PW; y=70+i*(PH+34)
            S.paste(tile(os.path.join(D,'real_baby_%s_%+.2f%s.png'%(cond,a,suf))),(x,y))
            d.text((x+PW//2,y+PH+6),'%s, %s'%(lab,vn),font=font(20,True),fill=(225,225,220),anchor='ma')
    S.save(os.path.join(D,'baby_stages_%s_labeled.png'%cond))
# all stages front, normal vs disuse
S=Image.new('RGB',(PW*8+20,70+(PH+34)*2+30),(24,26,30)); d=ImageDraw.Draw(S)
d.text((S.width//2,12),'Growth stages from the real skeleton: normal (top) and disuse (bottom), front view, camera fitted per stage',font=font(26,True),fill=(240,240,235),anchor='ma')
for i,cond in enumerate(('normal','disuse')):
    for j,(a,lab) in enumerate(ST):
        x=10+j*PW; y=70+i*(PH+34)
        S.paste(tile(os.path.join(D,'real_baby_%s_%+.2f.png'%(cond,a))),(x,y))
        d.text((x+PW//2,y+PH+6),'%s, %s'%(lab,cond),font=font(20,True),fill=(225,225,220),anchor='ma')
S.save(os.path.join(D,'baby_stages_all_front_labeled.png'))
print('ok')
