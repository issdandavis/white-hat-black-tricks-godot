s=open('sculpt_v10e.py').read()
s=s.replace("    thumb=E('thumb', 0.5),","    thumb=E('thumb', 0.5),\n    hold=E('hold', 0),          # 1 = v10e target-width mode\n    tref=E('tref', 0.66),      # reference station for target width\n    ku_hold=E('ku_hold', 0.95),# target lateral half-width at td, as fraction of ref\n    kv_hold=E('kv_hold', 0.97),# target thickness half at td, as fraction of ref\n    rnd_p=E('rnd_p', 2.0),     # rounding exponent past td (2 = ellipse)\n    wmax=E('wmax', 1.6),       # max widen factor\n",1)
old="""        t0=0.45 if isth else 0.15
"""
new="""        t0=0.45 if isth else 0.15
        hu_ref=float(np.interp(P['tref'],tb,HU)); hv_ref=float(np.interp(P['tref'],tb,HV))
        if isth:
            hu_ref=float(np.interp(0.60,tb,HU)); hv_ref=float(np.interp(0.60,tb,HV))
        kuh=P['ku_hold'] if not isth else 1-(1-P['ku_hold'])*0.8
        kvh=P['kv_hold'] if not isth else 1-(1-P['kv_hold'])*0.8
        tref=P['tref'] if not isth else 0.60
"""
assert old in s; s=s.replace(old,new,1)
old2="""            pl=plateau(t)
            su=1+(fwu-1)*pl; sv=1+(fwv-1)*pl
"""
new2="""            pl=plateau(t)
            su=1+(fwu-1)*pl; sv=1+(fwv-1)*pl
            if P['hold']>0:
                # target-width mode: bring distal section toward a target width that holds to td
                tt=min(t,0.999)
                hu_c=max(np.interp(tt,tb,HU),1e-5); hv_c=max(np.interp(tt,tb,HV),1e-5)
                tu=hu_ref*(1-(1-kuh)*ss(tref,td,t)); tv=hv_ref*(1-(1-kvh)*ss(tref,td,t))
                if t>td:
                    q=min(1.0,(t-td)/(1.0-td)); rp=P['rnd_p']
                    dm=max(0.0,1-q**rp)**(1.0/rp)
                    tu=hu_ref*kuh*dm; tv=hv_ref*kvh*dm
                gu=min(P['wmax'], tu/hu_c); gv=min(P['wmax'], tv/hv_c)
                bl=ss(tref-0.08, tref+0.04, t)
                su=su*(1-bl)+gu*bl; sv=sv*(1-bl)+gv*bl
                if t>td:
                    dlt=lat*(u*(su-1))+dn*(v*(sv-1))
                    if not isth:
                        pass
                    displ[i]+=dlt*infl
                    continue
"""
assert old2 in s; s=s.replace(old2,new2,1)
open('sculpt_v10e.py','w').write(s)
