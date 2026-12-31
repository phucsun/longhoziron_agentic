from collections import Counter
from math import comb
import json
D=list(map(json.loads,open('fresh.jsonl')))
assert len(D)==900
for regime in ['normal','drift','hidden']:
 A=[x for x in D if x['regime']==regime]
 def valid(r):return r['cert'] and not r['bad']
 for m in ['scope','snapshot','one','oracle','union']:
    vals=Counter(int(valid(x['R']['all']))-int(valid(x['R'][m])) for x in A)
    n=vals[1]+vals[-1]
    print(regime,m,vals,min(1,2*sum(comb(n,j) for j in range(1+min(vals[1],vals[-1])))/2**n))
 for m in ['all','scope','union']:
    print(m,'nontrivial valid',sum(x['live']!=x['t'] and valid(x['R'][m]) for x in A),'empty',sum(x['R'][m]['options']==0 for x in A))
for k in ['known','unknown']:
 A=[x for x in map(json.loads,open('roots.jsonl')) if x['k']==k]
 print(k,len(A),*[sum(x[m] for x in A) for m in ('cert','root','needed','did')])
Z=[x for x in D if x['regime']=='normal']
print('lag',Counter((j+4 in s) for x in Z for j,s in enumerate(x['axes'])))
print('scope sets contain actual',sum(t in z for x in Z for z,t in zip(x['inferred'],x['axes'])))
print('nontrivial lag',sum(any(j+4 in s for j,s in enumerate(x['axes'])) for x in Z))
