import json,itertools
D=list(map(json.loads,open('stress.jsonl')))
for n,o,m in itertools.product([0,2],[False,True],['lookup','small','wide']):
 A=[d for d in D if (d['n'],d['ood'],d['arm'])==(n,o,m)]
 print(n,o,m,len(A),*[sum(x[k] for x in A) for k in ['ok','cert','wrong']],round(sum(d['ns'] for d in A)/len(A)/1000,2))
