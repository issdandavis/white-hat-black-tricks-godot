p='ide_lab_catalog.gd'
L=open(p).read().split('\n')
B = chr(92)
Q = chr(34)
def setline(n, expect_sub, new):
    assert expect_sub in L[n-1], (n, L[n-1])
    L[n-1] = new
setline(120, 'if c == """', '\t\tif c == ' + Q + B + Q + Q + ' or c == ' + "'" + Q + "'" + ':')
setline(174, 'RegEx', '\tvar rx := RegEx.create_from_string("(?m)^(?:const )?" + name + "' + B + 's*:?=' + B + 's*(' + Q+Q+Q + '|' + "'''" + ')")')
setline(184, 'body.replace', '\treturn body.replace("' + B + Q + '", "' + B + Q + '").replace("' + B + "'" + '", "' + "'" + '")')
setline(268, 'RegEx', '\tvar rx := RegEx.create_from_string("(?m)^([A-Z_]+) = ' + B + Q + B + Q + B + Q + '")')
setline(275, 'RegEx', '\tvar lab_rx := RegEx.create_from_string("Lab' + B + B + '(' + B + 's*id=' + B + Q + '([a-z0-9_]+)' + B + Q + '")')
setline(305, 'seg[p.i]', '\t\t\t\tif seg[p.i] == ' + Q + B + Q + Q + ' or seg[p.i] == ' + "'" + Q + "'" + ':')
open(p,'w').write('\n'.join(L))
print('ok')
