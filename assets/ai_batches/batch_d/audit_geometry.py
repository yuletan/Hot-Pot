"""Fast no-Blender audit of all 92 LODs: budgets, order, floating parts, closed shells, slivers."""
from hp_common import *
fails=[]
for aid in REGISTRY:
    row=[]
    for lv in LODS:
        m=assemble(aid,lv); n=sum(len(p.t) for p in m['parts'])
        r={'clusters':components(m['parts']),'bad_shells':bad_shells(m['parts']),'slivers':slivers(m['parts']),
           'open_edges':sum(open_edges(g['v'],g['t']) for g in mesh_groups(m))}
        if r!={'clusters':1,'bad_shells':0,'slivers':0,'open_edges':0} or not BUDGET[lv][0]<=n<=BUDGET[lv][1]: fails.append((aid,lv,n,r))
        row.append(n)
    if not all(a<b for a,b in zip(row,row[1:])): fails.append((aid,'order',row))
    print(aid,row)
print('FAILS',len(fails),fails)
