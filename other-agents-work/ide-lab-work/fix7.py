p='ide_lab_catalog.gd'
s=open(p).read()
bad = 'var lines := text.replace("\r", "").split("\n", false)'
print('bad present', bad in s)
s=s.replace(bad, 'var lines := text.replace(String.chr(13), "").split("\\n", false)')
open(p,'w').write(s)
