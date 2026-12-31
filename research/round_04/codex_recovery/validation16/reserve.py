import json
D=list(map(json.loads,open('stress.jsonl')))
for m in dict.fromkeys(x['mode'] for x in D):
 A=[x for x in D if x['mode']==m]
 guarded=[x for x in A if x['cert'] and not (x['flag'] and len(x['asked'])<2)]
 print(m,len(guarded),sum(x['wrong'] for x in guarded),sum(x['extra'] and len(x['asked'])<2 for x in A))
