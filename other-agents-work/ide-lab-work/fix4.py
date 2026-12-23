p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
Q = chr(34)
for n in (174, 268):
    print(n, L[n-1])
L[173] = '\tvar tq := Q3()' + '\n' + '\tvar rx := RegEx.create_from_string("(?m)^(?:const )?" + name + "' + chr(92) + 's*:?=' + chr(92) + 's*(" + tq + "|' + "'''" + ')")'
L[267] = '\tvar tq3 := Q3()' + '\n' + '\tvar rx := RegEx.create_from_string("(?m)^([A-Z_]+) = " + tq3)'
open(p,'w').write('\n'.join(L))
s=open(p).read()
s = s.replace('static func triple(src: String, name: String) -> String:', 'static func Q3() -> String:\n\treturn String.chr(34) + String.chr(34) + String.chr(34)\n\n\nstatic func triple(src: String, name: String) -> String:', 1)
open(p,'w').write(s)
