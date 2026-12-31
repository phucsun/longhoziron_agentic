from bench import sample
from context import match
from collections import Counter
import json
D=list(map(json.loads,open('new.jsonl')))
assert len(D)==2400
for m in ['tables','wrong_parent','pair','shift','memory']:
 A=[x for x in D if x['mode']==m]
 for y in A:
    v=y['out']
    assert v['match']['cert']==v['reference']['cert'] and v['match']['edits']==v['reference']['edits']
    assert v['match']['cert'] or y['live']!=y['target'] or v['match']['loss']==0
    assert len(v['match']['q'])<=2
    if m=='memory':
        z=next(t for t in D if t['mode']=='tables' and t['i']==y['i'])
        assert all(y[k]==z[k] for k in ('root','old','live','Q','Y','done'))
        assert z['target']!=y['target']
 def valid(x,k):
    r=x['out'][k]
    return r['cert'] and not r['loss']
 print(m,'valid vs no_event',Counter((valid(x,'match'),valid(x,'no_event')) for x in A),'direct writes on valid decisions',sum(x['out']['match']['edits'] for x in A if valid(x,'match')))
# Conflicting provenance for identical context must force refusal.
assert match(1,(2,0,0),(0,0),[],False,None,side=[((0,2,None),1)])[0]==None
print('contradiction test ok')
