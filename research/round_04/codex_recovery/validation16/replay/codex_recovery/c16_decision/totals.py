import json
D=list(map(json.loads,open('evidence.jsonl')))
for panel in ['dev','fresh']:
 A=[x for x in D if x['split']==panel]
 print(panel,len(A),sum(not x['rootloss'] for x in A))
 for m in A[0]['arms']:
    B=[x['arms'][m] for x in A]
    print(m,sum(not x['loss'] for x in B),*[sum(x[k] for x in B) for k in ['loss','cert','model','state','exact','need','edits']],sum(len(x['asked']) for x in B))
