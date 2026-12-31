from data import *
from collections import Counter
from scipy.stats import binomtest
from math import comb
D=list(map(json.loads,open('panel.jsonl')))
for m in ('robust','modelGuard','decision2','ec22fixed'):
 B=[x['R'][m] for x in D]
 for t in ['stable','late']:
    for scope in ['success','coverage','false']:
        n,k={'success':(480,sum(not x[t] for x in B)),'coverage':(480,sum(x['c'] for x in B)),'false':(sum(x['c'] for x in B),sum(x['c'] and x[t]>0 for x in B))}[scope]
        ci=binomtest(k,n).proportion_ci()
        print(m,t,scope,k,n,round(100*ci.low,2),round(100*ci.high,2))
print('primary exact p',2**-90)
print('cert discordant',Counter((x['R']['robust']['c'],x['R']['modelGuard']['c']) for x in D))
print('strict delays coverage matched damage')
for m in ['robust','modelGuard']:
 for t in ['stable','late']:
    d=sum(x['R'][m][t] if x['R'][m]['c'] else sim(x['x'],{},t=='late')[1] for x in D)
    print(m,t,d)
