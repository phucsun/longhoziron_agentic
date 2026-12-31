import sys; from an import *
print('edit          base  skill  oracle-per-instance  max-follow(own values)')
g=[]
for e in E[1:]:
    b=[VV['base',h][0][M[h]['s0']] for h in BOX]; k=[VV[e,h][0][M[h]['s0']] for h in BOX]; mf=[]
    for h in BOX:
        m=M[h]; v=np.zeros(m['n'])
        for t in range(H-1,-1,-1):
            nx=np.where(m['N']>=0,v[m['N']],0); q={p:(m['P'][p]*(m['R']+nx)).sum(1) for p in('base',e)}
            v=np.where(VV[e,h][t]>VV['base',h][t],q[e],q['base'])
        mf.append(v[m['s0']])
    o=np.maximum(b,k).mean(); print(f"{e:12s} {np.mean(b):.3f} {np.mean(k):.3f} {o:.3f} {np.mean(mf):.3f}")
    if np.mean(k)-np.mean(b)>.02: g.append(np.mean(mf)-o)
print('useful skills: mean gain over per-instance oracle',np.mean(g) if g else None,len(g))
