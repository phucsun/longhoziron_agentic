import json,sys
Z=list(map(json.loads,open(sys.argv[1])))
for regime in dict.fromkeys(x['regime'] for x in Z):
 D=[x for x in Z if x['regime']==regime]
 print(regime,len(D),'nontrivial',sum(d['live']!=d['t'] for d in D),'pre wrong',sum(d['pre']!=d['t'][0] for d in D),'keep wrong',sum(d['live'][0]!=d['t'][0] for d in D),'exact scopes',sum(g==[t] for d in D for g,t in zip(d['inferred'],d['axes'])))
 for m in D[0]['R']:
    A=[d['R'][m] for d in D]
    print(m,*[sum(a[k] for a in A) for k in ('cert','bad','ok','loss','writes')],sum(len(a['calls']) for a in A))
