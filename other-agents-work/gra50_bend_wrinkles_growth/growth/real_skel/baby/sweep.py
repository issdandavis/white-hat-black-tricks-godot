import subprocess, os
from PIL import Image, ImageDraw
base = dict(shoulder_flex=28.0, elbow=62.0)
variants = [(28,62),(15,80),(10,100),(0,110),(35,90)]
ims=[]
for k, (sf, el) in enumerate(variants):
    src = open('baby_growth.py').read()
    src = src.replace('shoulder_flex=28.0', 'shoulder_flex=%f' % sf).replace('elbow=62.0', 'elbow=%f' % el)
    open('_bg_tmp.py','w').write(src)
    code = open('preview.py').read().replace("open('baby_growth.py')", "open('_bg_tmp.py')")
    open('_pv_tmp.py','w').write(code)
    subprocess.run(['/workspace/gra50_bend_wrinkles_growth/.venv/bin/python','_pv_tmp.py'], env=dict(os.environ, AGES='-0.5,0.0', VIEW='both', OUTP='_sw%d.png' % k), check=True)
    im = Image.open('_sw%d.png' % k).copy(); ims.append(((sf,el), im))
W = max(i.width for _, i in ims); H = ims[0][1].height
S = Image.new('RGB', (W, len(ims)*(H+22)), (0,0,0))
for k,(v,im) in enumerate(ims):
    S.paste(im, (0, k*(H+22)+22)); ImageDraw.Draw(S).text((5, k*(H+22)+3), 'shoulder_flex=%s elbow=%s  (-0.5 before/front/side, 0.0 before/front/side)' % v, fill=(255,255,0))
S.save('sweep_arms.png')
