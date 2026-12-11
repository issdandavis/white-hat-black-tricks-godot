import sys, time
from PIL import Image
t = str(int(time.time()) % 100000)
for n in sys.argv[1:]:
    im = Image.open("/workspace/college-hacker-game/art-work/posters/" + n).convert("RGB")
    im.thumbnail((1200, 1200))
    im.save("/tmp/pv_%s_%s.png" % (n[:12], t))
    print("/tmp/pv_%s_%s.png" % (n[:12], t))
