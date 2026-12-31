import json,sys,numpy as np
R=[json.loads(l) for l in open(sys.argv[1])]; S=sorted({r['s'] for r in R}); rng=np.random.default_rng(1)
G={s:[r for r in R if r['s']==s] for s in S}
def ci(x): x=np.array(x); b=[rng.choice(x,len(x)).mean() for _ in range(10000)]; return f'{x.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]'
P=lambda s,k:min(G[s],key=lambda r:r[k])
for nm,sel in [('all',S),('right',[s for s in S if not G[s][0]['wrong']]),('wrong',[s for s in S if G[s][0]['wrong']])]:
    print('==',nm,len(sel))
    print(' summ mean - full ok',ci([np.mean([r['ok'] for r in G[s]])-G[s][0]['full_ok'] for s in sel]))
    print(' oracle best ok',ci([max(r['ok'] for r in G[s]) for s in sel]),' random',ci([np.mean([r['ok'] for r in G[s]]) for s in sel]))
    for k in ['now','dR','dO','dC','dF']: print(' sel',k,'- random ok',ci([P(s,k)['ok']-np.mean([r['ok'] for r in G[s]]) for s in sel]),'dF',ci([P(s,k)['dF']-np.mean([r['dF'] for r in G[s]]) for s in sel]))
    print(' sel C - evidence-style mean ok',ci([P(s,'dC')['ok']-np.mean([r['ok'] for r in G[s] if r['style']=='evidence']) for s in sel]))
    print(' within corr(dF, ok)',ci([np.corrcoef([np.log(r['dF']+1e-4) for r in G[s]],[r['ok'] for r in G[s]])[0,1] for s in sel]))
# within-history regression of log dF on logs of scores
X=[];y=[]
for s in S:
    A=np.array([[np.log(r[k]+1e-4) for k in('now','dR','dO','dC')] for r in G[s]]); t=np.array([np.log(r['dF']+1e-4) for r in G[s]])
    X.append(A-A.mean(0)); y.append(t-t.mean())
def fit(i): return np.linalg.lstsq(np.vstack([X[j] for j in i]),np.concatenate([y[j] for j in i]),rcond=None)[0]
b=fit(range(len(S))); B=np.array([fit(rng.integers(0,len(S),len(S))) for _ in range(4000)])
print('reg log dF ~ now,R,O,C'); [print(' ',n,round(b[i],3),np.percentile(B[:,i],[2.5,97.5]).round(3)) for i,n in enumerate(['now','R','O','C'])]
print('n rows',len(R),'hist',len(S))
