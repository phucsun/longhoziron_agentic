from pathlib import Path
import json,statistics,collections
home=Path('.pilot49')
for group,dirs in [('dev',['dev']),('main',['confirm','remaining']),('aba',['diagnostic'])]:
 rows=collections.defaultdict(list)
 for folder in dirs:
    for line in (home/folder/'raw.jsonl').read_text().splitlines():
        r=json.loads(line)
        d=home/folder/(r['case']+'-'+r['method'])
        e=json.loads((d/'evidence.json').read_text())
        t=json.loads((d/'twin.json').read_text())['spec']
        assert (e['post']['spec']==t)==r['correct'] and r['same_uid']
        assert (e['pre']['spec']!=t)==r['needed']
        if group!='dev':
            expected=e['base']['spec'].copy()
            c=r['case']
            if c in ['race','independent','opaque']:expected['minReadySeconds']=10
            if c in ['aba','same']:expected['replicas']=2 if c=='aba' else 3
            assert expected==t
        if r['method']=='semantic' and r['verified']:
            for p in r['proofs']:
                assert all(op['op']=='test' for op in p['ops'][:2])
            assert r['correct']
        r['changed']=e['pre']['spec']!=e['post']['spec']; rows[r['method']].append(r)
 print(group,'n right decisions changes unnecessary preserved eligible harm calls median_ms misses')
 for method,R in sorted(rows.items()):
    print(method,len(R),sum(r['correct'] for r in R),sum(not r['abstained'] for r in R),sum(r['changed'] for r in R),sum(r['needed'] and r['abstained'] and r['case']!='opaque' for r in R),sum(r['protected']==True for r in R),sum(r['protected']!=None for r in R),sum(r['harm'] for r in R),sum(len(r['calls']) for r in R),round(statistics.median(r['ms'] for r in R),2),[r['case'] for r in R if not r['correct']])
