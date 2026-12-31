import json,sys,numpy as np
f=sys.argv[1];G=4;L=[json.loads(l) for l in open(f)]
print('phi0>=.5:',sum(d['r']['phi|0|0']>=.5 for d in L),'/',len(L))
sv={1:[],2:[]};
for d in L:
    r=d['r']
    V={t:[np.mean([r[f'V|{g}|{t}|{i}'] for i in range(6)]) for g in range(G)] for t in (1,2)}
    fin=[r[f'phi|{g}|3'] for g in range(G)]
    ph={t:[round(r[f'phi|{g}|{t}'],2) for g in range(G)] for t in (1,2)}
    u=[len({m for m in [M[t] for M in d['M']]}) for t in (1,2,3)]
    print(d['seed'],'phi0 %.2f'%r['phi|0|0'],'V1',np.round(V[1],2),'phi1',ph[1],'V2',np.round(V[2],2),'phi2',ph[2],'fin',np.round(fin,2),'uniq',u)
    for t in V: sv[t].append(np.var(V[t]))
for t in sv: a=np.sort(sv[t])[::-1]; print('t',t,'share SS top3 questions %.2f'%(a[:3].sum()/a.sum()),'n with sd>.1',(np.sqrt(a)>.1).sum())
