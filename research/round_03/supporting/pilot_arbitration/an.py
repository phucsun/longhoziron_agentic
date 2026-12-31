import json,sys,numpy as np
from env import *
H=int(sys.argv[2]) if len(sys.argv)>2 else 14
Q={}
for l in open(sys.argv[1]):
    r=json.loads(l); Q[(r['e'],r['s'])]=r['p']
E=list(dict.fromkeys(k[0] for k in Q)); key=lambda s:repr((s[0],sorted(s[1]),s[2]))
rng=np.random.default_rng(0)
# index everything
M={}
for h in BOX:
    S=sorted(reach(h),key=key); ix={s:i for i,s in enumerate(S)}
    nA=max(len(acts(s)) for s in S); P={e:np.zeros((len(S),nA)) for e in E}; N=np.full((len(S),nA),-1); R=np.zeros((len(S),nA))
    for s in S:
        for j,a in enumerate(acts(s)):
            n,r=step(s,a,h); R[ix[s],j]=r; N[ix[s],j]=-1 if n is None else ix[n]
            for e in E: P[e][ix[s],j]=Q[(e,key(s))][atext(a)]
    M[h]=dict(P=P,N=N,R=R,s0=ix[START],n=len(S))
def V(e,h):  # exact value by DP, list over remaining time
    m=M[h]; v=np.zeros((H+1,m['n']))
    for t in range(H-1,-1,-1):
        nx=np.where(m['N']>=0,v[t+1][m['N']],0); v[t]=(m['P'][e]*(m['R']+nx)).sum(1)
    return v
VV={(e,h):V(e,h) for e in E for h in BOX}
val={e:np.mean([VV[e,h][0][M[h]['s0']] for h in BOX]) for e in E}
def nosw(e,h):  # exact P(no switch in the whole episode) under maximal coupling and mean TV on base visitation
    m=M[h]; d=np.zeros(m['n']); d[m['s0']]=1; g=d.copy(); tv=np.abs(m['P']['base']-m['P'][e]).sum(1)/2; T=0;W=0;end=0
    for t in range(H):
        T+=(g*tv).sum(); W+=g.sum()
        ov=np.minimum(m['P']['base'],m['P'][e]); nd=np.zeros(m['n']); ng=np.zeros(m['n'])
        for i in range(m['n']):
            for j in range(ov.shape[1]):
                k=m['N'][i,j]
                if k>=0: nd[k]+=d[i]*ov[i,j]; ng[k]+=g[i]*m['P']['base'][i,j]
                else: end+=d[i]*ov[i,j]
        d,g=nd,ng
    return end+d.sum(),T/W
if __name__=='__main__':
    print('edit          V(exact)  delta   P(no switch)  meanTV/step')
    for e in E:
        x=[nosw(e,h) for h in BOX]; print(f"{e:12s} {val[e]:.3f}  {val[e]-val['base']:+.3f}   {np.mean([a for a,_ in x]):.3f}   {np.mean([b for _,b in x]):.4f}")
