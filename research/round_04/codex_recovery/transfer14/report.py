from collections import defaultdict
import json
d=defaultdict(list)
for i,a,x,t,y,q in map(json.loads,open('bridge.jsonl')):
 d[a].append((t==y,x['D']=='1' and y['D']=='1',any(x[k]==t[k]!=y[k] for k in x),q,sum(x[k]!=y[k] for k in x),sum(y[k]!=t[k] for k in x),any(y[k] not in '012' for k in 'XABC'),y!=x))
for a,rows in d.items():
 assert len(rows)==240
 print(a,*map(sum,zip(*rows)))
