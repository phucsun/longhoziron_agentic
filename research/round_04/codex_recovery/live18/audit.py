"""Post-run paired observational checks, without calling the policy or cluster."""
from pathlib import Path
from collections import Counter
import json
counts=Counter()
spaces=set()
for group in ('data','rights','joined'):
    for f in (Path(__file__).resolve().parent/group).glob('*.json'):
        r=json.loads(f.read_text())
        assert r['namespace'] not in spaces
        spaces.add(r['namespace'])
        assert r['namespace'].startswith('lh18-')
        assert 'error' not in r and (not r['initial'] or r['released'])
        counts[group]+=1
        assert r['before']['uid']==r['end']['uid']
        if not r.get('certificate'):continue
        assert r['stack']==0 and r['end']==r['after']
        assert r['end']['data']==r['live']['data']|r['patch']
        assert r['patch'].keys()<={k for k,v in r['before']['data'].items() if r['post']['data'][k]!=v}
        assert {n:o for n,o,*t in r['actions']}==r['plan']
        assert not any(rc for phase,_,_,_,rc,_ in r['api'] if phase=='execute')
        for n,x in r['final'].items():
            assert r['verified'][n]==x['value']
            assert x['deployment']==r['initial'][n]['deployment']
            assert (r['plan'].get(n)=='recreate')==(x['identity']!=r['initial'][n]['identity'])
        counts[group+'_accepted']+=1
print(len(spaces),'unique namespaces',counts)
assert len(spaces)==237
