import sys, os
sys.argv=['x']
exec(open('offline/solid_preview.py').read().split("if __name__")[0])
for a in [float(x) for x in os.environ.get('AGES','1.5').split(',')]:
    st,s_,H=stage_np(N,a); morph_skull(st,a); pose_baby(st,a)
    print('age',a)
    for n in sorted(st):
        V=st[n]
        if any(k in n.lower() for k in ['humerus','radius','ulna','hand','femur','skull','mandible','cranium']) or n.lower().startswith(('metacarpal','phalanx')):
            print('  %-40s y %7.3f..%7.3f z %7.3f..%7.3f'%(n,V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
