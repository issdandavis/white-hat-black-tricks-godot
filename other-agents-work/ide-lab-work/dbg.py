p='test_runner.gd'; s=open(p).read()
a='\tcore.execute("lab_submit")\n\tawait _wait_check(core)\n\teq(sig["passed"], [["last_bus", "harbor"]]'
assert a in s
s=s.replace(a, '\tcore.execute("lab_submit")\n\tawait _wait_check(core)\n\tprint("DBG ", core.labs.last_result, core.output.slice(-6))\n\teq(sig["passed"], [["last_bus", "harbor"]]',1)
open(p,'w').write(s)
