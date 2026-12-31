import json, collections
from pathlib import Path
p = Path(__file__).resolve().parents[1]/'pilot17'
counts = collections.Counter()
for f in ['static','controller']:
    for r in map(json.loads,(p/(f+'.jsonl')).open()):
        if r['arm']!='adapter': continue
        assert r['reason']=='no attested writer history'
        assert r['queries']==[] and r['plan'] is None and r['stack']==1
        assert r['live']==r['end'] and r['rc'] is None
        diff=lambda a,b: sorted(k for k,v in r[a]['data'].items() if r[b]['data'][k]!=v)
        counts[r['case'],str(diff('before','post')),str(diff('post','live')),r.get('pod_pre',{}).get('A')]+=1
assert sum(counts.values())==15
print(counts)
