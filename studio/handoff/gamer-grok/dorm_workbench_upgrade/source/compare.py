
from PIL import Image, ImageDraw, ImageFont
R='/workspace/college-hacker-game/art-work/src/dorm_workbench_dec16/ref/'; S='/workspace/dorm-preview/shots/'
rows=[('wide dorm corner','target_1_wide.jpg','before_1_wide.png','dorm_wide_pbr.png'),
      ('workbench idle','target_3_idle.jpg','before_3_idle.png','workbench_closeup_pbr.png'),
      ('scanner HUD','target_2_hud.jpg','before_2_hud.png','workbench_hud_pbr.png')]
W,Hh=640,360; pad=8; top=50; lab=26
sheet=Image.new('RGB',(3*W+4*pad, top+3*(Hh+lab)+3*pad),(24,22,20)); d=ImageDraw.Draw(sheet)
fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
for i,t in enumerate(['GEMINI TARGET','OLD IN-GAME (greybox)','NEW · Godot 4.7.2 Forward+ Vulkan']):
    d.text((pad+i*(W+pad)+10,14),t,font=fb,fill=(240,205,120))
for r,(name,*fs) in enumerate(rows):
    y=top+r*(Hh+lab+pad)
    for c,fn in enumerate(fs):
        im=Image.open((R if c<2 else S)+fn).convert('RGB').resize((W,Hh),Image.LANCZOS)
        x=pad+c*(W+pad); sheet.paste(im,(x,y+lab))
    d.text((pad+4,y+3),name,font=f,fill=(220,220,220))
sheet.save('/workspace/dorm-preview/shots/dorm_workbench_compare.png'); print(sheet.size)
