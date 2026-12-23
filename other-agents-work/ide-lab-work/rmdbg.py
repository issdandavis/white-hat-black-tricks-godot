import sys
p=sys.argv[1]; s=open(p).read()
s=s.replace('\tprint("DBG ", core.labs.last_result)\n','')
open(p,'w').write(s)
