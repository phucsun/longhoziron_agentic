import json,statistics
d=list(map(json.loads,open('paired.jsonl')))
for n in [0,2]:
 for m in d[0]['a']:
    A=[x['a'][m] for x in d if x['L']>=4 and x['n']==n]
    print(n,m,*[sum(x[k] for x in A) for k in ['edits','total']],*[list(map(sum,zip(*(x[k] for x in A)))) for k in ('path','inv')],*[sum(x['finish']==i for x in A) for i in (0,1,2,3,None)])
