import json
D=list(map(json.loads,open('stress.jsonl')))
assert len(D)==2160
for m in dict.fromkeys(x['mode'] for x in D):
 A=[x for x in D if x['mode']==m]
 print(m,*[sum(x.get(k,0) for x in A) for k in ['cert','wrong','alarm','extra','flag','old_wrong','tied']],sum(x['flag'] and x['wrong'] for x in A))
