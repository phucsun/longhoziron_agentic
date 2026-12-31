"""Evaluator-only audit of budgets. No data passes to learning."""
import csv,json
from pathlib import Path
old=Path('../audit31')
def read(name):return list(csv.DictReader((old/name).open()))
raw=[json.loads(l) for l in Path('../active30/confirmation.jsonl').read_text().splitlines()]
ident=read('identity.csv')
traces={(int(r['i']),r['arm'],int(r['b'])):r for r in read('traces.csv')}
assert len(ident)==len(raw)==96
for i,j in enumerate(raw):
    assert int(ident[i]['i'])==i==j['i']
    d=j['decisions']['B']
    t=traces[i,'B',1]
    assert t['pred']==('' if d['plan'] is None else str(d['plan']))
    assert int(t['cost'])==d['cost']
    for b in range(4):
        s=traces[i,'B',b]
        for k in ('q','answers','cost','pred','truth','ok','wrong'):
            assert s[k]==traces[i,'enum',b][k]
        assert int(s['ok'])==int(s['pred']==s['truth'])
        assert int(s['wrong'])==int(bool(s['pred']) and s['pred']!=s['truth'])
        if b>0:
            prev=traces[i,'B',b-1]
            for k in ('q','answers'):assert s[k].startswith(prev[k])
            assert 0<=int(s['cost'])-int(prev['cost'])<=1
for b in (1,2,3):
    for method in ['A','B']:
        for tag in ['all','P','R-P','outside']:
            a=[traces[i,method,b] for i,r in enumerate(ident) if tag in ('all','P' if int(r['inP']) else 'R-P' if int(r['inR']) else 'outside')]
            ok,wrong,cost=[sum(int(v[k]) for v in a) for k in ('ok','wrong','cost')]
            print(b,method,tag,len(a),ok,wrong,len(a)-ok-wrong,cost)
