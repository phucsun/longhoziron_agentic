"""Offline only. Join sibling outcomes by case, block and role, never by deployment name."""
import json
import statistics
import sys
from pathlib import Path
from collections import defaultdict
from resume20 import queue, here, arms
from vector20 import variants
from score import score

def load(*dirs):
    rows = {}
    for folder in dirs:
        for f in sorted((here/folder).glob('*.json')):
            r = json.loads(f.read_text())
            idx = r['case'],r['arm'],r['block']
            assert idx not in rows and f.stem == '%s-%s-%d'%idx and 'error' not in r, f
            rows[idx] = r
    assert len({r['namespace'] for r in rows.values()}) == len(rows)
    return rows

def metrics(raw):
    out = defaultdict(dict)
    for (c,a,i),r in raw.items():
        sibling = raw[c,'control',i]
        assert sibling['post']==sibling['before'] and not sibling['actions']
        m = score(r,sibling)
        assert all(rc==0 for _,_,_,_,rc,_ in r['api'])
        assert len(r['actions']) == len(r['plan'])
        assert dict((n,op) for n,op,*_ in r['actions']) == r['plan']
        assert m['queries'] == sum(p=='decision' and cmd[0]=='exec' for p,_,_,cmd,*_ in r['api']) <= 2
        assert m['restart'] == sum(op=='recreate' for _,op,*_ in r['actions'])
        m['scalars'] = sum(len(q) if isinstance(q,list) else 1 for q,*_ in r['queries'])
        m['fence'] = sum(p=='fence' for p,*_ in r['api'])
        m['abstain'] = int('refusal' in r)
        m['cost'] = (m['queries'] + 5*m['redundant'] + 10*m['unnecessary'])/10
        m['plan'] = {r['roles'][n]:op for n,op in r['plan'].items()}
        if c in ('before','between','after'):
            init, = r['initial'].values()
            goal, = sibling['final'].values()
            m['affected'] = sum(v!=goal['value'][k] for k,v in init['value'].items())
        out[a][c,i] = m
    return out

def show(name, rows):
    def total(k):
        return round(sum(x[k] for x in rows),3)
    keys = 'ok external harm cert false abstain queries scalars restart unnecessary reload redundant commands verify fence cost'
    down = [x['down'] for x in rows if x['down'] is not None]
    print(name,len(rows),*(total(k) for k in keys.split()),round(sum(down),2),len(rows)-len(down),
          round(statistics.median(x['elapsed'] for x in rows),3))

def report(raw):
    data = metrics(raw)
    print('arm n ok ext harm cert false abstain probes scalars restart extra reload wasted commands verify fence regret noReady missingWatch median_s')
    for a in sorted(data):
        show(a,list(data[a].values()))
    for a in ['direct','static','lookup','uncertain','shared','point']:
        common = sorted(data[a].keys() & data['full'].keys())
        print('pair',a,'vs full, different plans',sum(data[a][k]['plan']!=data['full'][k]['plan'] for k in common))
        for b in [a,'full']:
            show(b,[data[b][k] for k in common])
    if 'online' in data:
        for (c,i),row in sorted(data['online'].items(),key=lambda entry:entry[0][1]):
            print('online',i,raw[c,'online',i]['evidence']['training'],row['queries'],row['unnecessary'])
    if 'fence' in data:
        for a in sorted(data):
            print('by phase (affected, queries, extra)',a,[(x['affected'],x['queries'],x['unnecessary'])
                    for k,x in sorted(data[a].items(),key=lambda e:e[0][1])])

if __name__=='__main__':
    panels = {'primary':load('primary','tail'),'shift':load('shift'),'vector':load('vector')}
    assert set(queue())-set(panels['primary']) == set(queue()[67:72]) and len(panels['primary'])==85
    assert set(panels['shift']) == {(c,a,i) for i,c in enumerate(['early']*3+['C'],411) for a in arms+['online']}
    assert set(panels['vector']) == {(c,a,i) for i,c in enumerate(['before','between','after'],421) for a in variants}
    assert len({r['namespace'] for panel in panels.values() for r in panel.values()}) == 168
    for name,rows in panels.items():
        print(name)
        report(rows)
