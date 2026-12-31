import json,sys,numpy as np
R=[json.loads(l) for l in open(sys.argv[1])]; S=sorted({r['s'] for r in R}); rng=np.random.default_rng(0)
G={s:[r for r in R if r['s']==s] for s in S}
def ci(x): x=np.array(x); b=[rng.choice(x,len(x)).mean() for _ in range(4000)]; return f'{x.mean():+.3f} [{np.percentile(b,2.5):+.3f},{np.percentile(b,97.5):+.3f}]'
for nm,sel in [('all',S),('right',[s for s in S if not G[s][0]['wrong']]),('wrong',[s for s in S if G[s][0]['wrong']])]:
    print('==',nm,len(sel),'full',round(np.mean([G[s][0]['full_ok'] for s in sel]),3),'bayes',round(np.mean([G[s][0]['bayes'] for s in sel]),3),'mean summ',round(np.mean([r['ok'] for s in sel for r in G[s]]),3))
    pick={}
    for k in ['now','dR','dO','dC']:
        pick[k]=[min(G[s],key=lambda r:r[k]) for s in sel]
        w=[np.corrcoef([np.log(r[k]+1e-4) for r in G[s]],[np.log(r['dF']+1e-4) for r in G[s]])[0,1] for s in sel]
        print(' ',k,'ok',ci([p['ok'] for p in pick[k]]),'dF',ci([p['dF'] for p in pick[k]]),'within-corr dF',ci(w))
    print('   C-O ok',ci([a['ok']-b['ok'] for a,b in zip(pick['dC'],pick['dO'])]),'dF',ci([a['dF']-b['dF'] for a,b in zip(pick['dC'],pick['dO'])]))
    print('   O-R ok',ci([a['ok']-b['ok'] for a,b in zip(pick['dO'],pick['dR'])]),'dF',ci([a['dF']-b['dF'] for a,b in zip(pick['dO'],pick['dR'])]))
    for st in ['default','progress','conclude','evidence']: print('   style',st,'ok',ci([np.mean([r['ok'] for r in G[s] if r['style']==st]) for s in sel]),'dF',ci([np.mean([r['dF'] for r in G[s] if r['style']==st]) for s in sel]))
