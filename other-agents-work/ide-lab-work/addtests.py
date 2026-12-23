p='test_runner.gd'; s=open(p).read()
a='	_group = "api_roundtrip"; await t_api_roundtrip()\n'
assert a in s
s=s.replace(a, a + '	_group = "lab_mode"; await t_labs()\n	_group = "embodied_agents"; await t_presence()\n',1)
s += open('/workspace/ide-lab-work/labs_tests.gd').read()
open(p,'w').write(s)
print('ok')
