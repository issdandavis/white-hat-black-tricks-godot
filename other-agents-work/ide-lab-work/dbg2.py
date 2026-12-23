p='addon/ingame_ide/ide_labs.gd'; s=open(p).read()
s=s.replace('"\\n\\n// ---- lab check', '"\\n\\n# ---- lab check')
open(p,'w').write(s)
p='tests/test_runner.gd'; s=open(p).read()
s=s.replace('\tprint("DBG ", core.labs.last_result, core.output.slice(-6))\n','')
a='\teq(sig["passed"], [["last_bus", "harbor"]], "REAL LAB last_bus passes in HarborScript")'
s=s.replace(a, '\tprint("DBG ", core.labs.last_result)\n'+a,1)
open(p,'w').write(s)
