#!/usr/bin/env python3
"""Collect reports/*.json (right-hand reports) into reports/SUMMARY.md.
Run: python3 scripts/summary_table.py
"""
import json, os, glob, sys
ROOT = '/workspace/graphy_mesh_toolkit'
order = ['mpfb_base_hand_r', 'jules_sculpt_v1', 'jules_sculpt_v8', 'mara_sculpt_v8', 'jules_sculpt_v9an']
keys = ['pip_bead', 'dip_bead', 'bead_width', 'shaft_dip', 'tip_fullness', 'taper', 'thenar_pad', 'hypothenar_pad', 'mcp_knuckle_mm']
rows = {}
for p in glob.glob(os.path.join(ROOT, 'reports', '*.json')):
    n = os.path.basename(p)[:-5]
    if n.endswith('_left'): continue
    rows[n] = json.load(open(p))
names = [n for n in order if n in rows] + sorted(n for n in rows if n not in order)
L = ['| mesh | ' + ' | '.join(keys) + ' |', '|' + '---|' * (len(keys) + 1)]
tg = None
for n in names:
    R = rows[n]; tg = tg or R
    cells = []
    for k in keys:
        v = R['average'].get(k, float('nan'))
        g = R['grades'].get(k, '')
        cells.append(('%.2f' if k == 'mcp_knuckle_mm' else '%.3f') % v + ('' if g in ('', 'ok') else f' ({g})'))
    L.append(f'| {n} | ' + ' | '.join(cells) + ' |')
if tg:
    sys.path.insert(0, os.path.join(ROOT, 'scripts'))
    from measure_hand import TARGETS
    L.append('| target range | ' + ' | '.join(
        ('%.2f..%.2f' % TARGETS[k][:2]) if k in TARGETS else '-' for k in keys) + ' |')
open(os.path.join(ROOT, 'reports', 'SUMMARY.md'), 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
