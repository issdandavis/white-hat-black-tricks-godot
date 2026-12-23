p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
B=chr(92)
L[216] = '\tvar rx := RegEx.create_from_string("' + B+B + '[' + '/?' + '[a-zA-Z]' + '[^' + B+B + ']' + ']*' + B+B + ']' + '")'
open(p,'w').write('\n'.join(L))
print(L[216])
