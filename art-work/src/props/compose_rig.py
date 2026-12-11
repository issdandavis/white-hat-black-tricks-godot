from PIL import Image, ImageDraw, ImageFont
S="/workspace/jules-godot-check/props_shots/"; O="/workspace/college-hacker-game/art-work/props/renders/"
F=lambda s,b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"%("-Bold" if b else ""),s)
a=Image.open(S+"rig_built_open_side.png").convert("RGB"); b=Image.open(S+"rig_ghost_open_side.png").convert("RGB")
W=Image.new("RGB",(a.width*2,a.height+90),(20,20,24)); d=ImageDraw.Draw(W)
W.paste(a,(0,90)); W.paste(b,(a.width,90))
d.text((16,12),"Rig corner: the Fractal tower with every part in its slot_* marker (Godot 4.7.2)",font=F(28,True),fill=(255,204,64))
d.text((16,54),"owned / arrived look: finished models",font=F(20),fill=(210,210,215)); d.text((a.width+16,54),"planned look: gold #FFCC40 pulse outline (ghost_outline.gdshader)",font=F(20),fill=(210,210,215))
W.save(O+"RIG_CORNER_BUILT_VS_PLANNED.png"); print(W.size)
