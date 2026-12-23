import ast, json, re
src=open('tools/campusos/labs.py').read()
tree=ast.parse(src)
consts={}
labs=None
for n in tree.body:
    if isinstance(n, ast.AnnAssign):
        n = ast.Assign(targets=[n.target], value=n.value)
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name):
        nm=n.targets[0].id
        if isinstance(n.value, ast.Constant): consts[nm]=n.value.value
        if nm=='LABS': labs=n.value
def lit(node):
    if isinstance(node, ast.Name): return consts[node.id]
    return ast.literal_eval(node)
camps=[]
for k, call in zip(labs.keys, labs.values):
    kw={x.arg:x.value for x in call.keywords}
    tests=[]
    for t in kw['hidden_tests'].elts:
        a=[lit(x) for x in t.args]
        tests.append(dict(fn=a[0], args=list(a[1]), expected=a[2], weight=a[3] if len(a)>3 else 1))
    sf={ast.literal_eval(kk): lit(v) for kk, v in zip(kw['starter_files'].keys, kw['starter_files'].values)}
    camps.append(dict(id=lit(kw['id']), title=lit(kw['title']), course=lit(kw['course']), solution_file=lit(kw['solution_file']),
        starter_files=sf, tests=tests, unlock_tool=lit(kw['unlock_tool']), unlock_description=lit(kw['unlock_description'])))
term=open('godot_slice/scripts/terminal.gd').read()
def gd_arr(name):
    m=re.search(r'const '+name+r' := \[(.*?)\n\]', term, re.S)
    items=re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    return [re.sub(r'\[/?[a-zA-Z][^\]]*\]','',x) for x in items]
starter=re.search(r'const STARTER := """(.*?)"""', term, re.S).group(1)
csv=open('labs/data/last_bus_ridership.csv').read()
def gd(v):
    if isinstance(v,str): return json.dumps(v)
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,(int,float)): return repr(v)
    if isinstance(v,(list,tuple)): return '['+', '.join(gd(x) for x in v)+']'
    if isinstance(v,dict): return '{'+', '.join(json.dumps(str(k))+': '+gd(x) for k,x in v.items())+'}'
    if v is None: return 'null'
    raise Exception(v)
out = "\n\n# ---------------- baked copies (used only when the source files are not on disk) ----------------\n"
out += "const BAKED_LAST_BUS_STARTER := " + json.dumps(starter) + "\n"
out += "const BAKED_LAST_BUS_MAIL := " + gd(gd_arr('LAB_MAIL')) + "\n"
out += "const BAKED_LAST_BUS_HINTS := " + gd(gd_arr('HINTS')) + "\n"
out += "const BAKED_LAST_BUS_CSV := " + json.dumps(csv) + "\n"
out += "const BAKED_CAMPUSOS := " + gd(camps) + "\n"
open('/workspace/ide-lab-work/baked.gd','w').write(out)
print(len(out), [c['id'] for c in camps], len(gd_arr('HINTS')))
