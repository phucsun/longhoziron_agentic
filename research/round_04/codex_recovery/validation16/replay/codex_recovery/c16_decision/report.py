import json
D=list(map(json.loads,open('holdout.jsonl')))
assert len(D)==480
for m in D[0]['R']:
 A=[x['R'][m] for x in D]
 print(m,sum(x['c'] for x in A),sum(len(x['p']) for x in A),sum(len(x['a']) for x in A),*[sum(not x[k] for x in A) for k in ('stable','late')],sum(x['c'] and x['late']>0 for x in A))
