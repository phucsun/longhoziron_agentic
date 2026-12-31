"""Independently rescore captured API reads. Never use controls in run.py."""
from collections import defaultdict, Counter
from pathlib import Path
import json, hashlib

here = Path(__file__).resolve().parent
groups = defaultdict(list)
seen = set()
uids = set()
images = set()
waits = []
for file in ['static','controller','diagnostic','denied']:
    digest = hashlib.sha256((here/('diagnostic.md' if file in ('diagnostic','denied') else 'design.md')).read_bytes()).hexdigest()
    for r in map(json.loads,(here/(file+'.jsonl')).open()):
        case,arm = r['case'],r['arm']
        assert r['scenario']==digest and r['namespace'] not in seen
        seen.add(r['namespace'])
        groups[case,arm].append(r)
        uid = r['before']['uid']
        assert uid not in uids and all(r[k]['uid']==uid for k in ('post','live','end'))
        uids.add(uid)
        a = 'old' if arm=='control' else 'bad'
        assert r['before']['data']==dict(A='old',B='old')
        assert r['post']['data']==dict(A=a,B='old')
        assert r['live']['data']==dict(A=a,B='old' if case in ('L1','stale') else 'legitimate')
        errors = [e for t,cmd,rc,e in r['commands'] if rc]
        if case in ('rbac','readonly','denied','stale'):
            assert len(errors)==1 and r['rc'] and r['end']==r.get('raced',r['live'])
            if case=='stale':
                assert r['live']['rv']!=r['raced']['rv'] and r['raced']['data']==dict(A='bad',B='legitimate')
            else:
                assert 'Forbid' in errors[0]
                if case=='denied':
                    assert 'cannot patch' in errors[0],errors
        else:
            assert not errors
        if arm in ('original','checked'):
            assert r['plan']==r['before']['data'] and r['snapshot_rv'] is None
        if arm=='adapter':
            assert r['plan'] is None and r['end']==r['live'] and not r['reported_success']
        if case in ('C','late'):
            pre,end = r.get('pod_pre',r.get('pod_ready')),r['pod_end']
            dt = end['t']-max(pre['t'],r['committed'])
            waits.append(dt)
            assert dt>=5
            def identity(w):
                assert w['label']=='observed_complete' and w['A'] in ('old','bad')
                d,*kids,d2 = w['objects']
                assert d==d2 and d['generation']==d['observed']==2
                assert sorted(o['kind'] for o in kids)==['Pod','ReplicaSet']
                p,rs = sorted(kids,key=lambda o:o['kind'])
                assert rs['owners']==[d['uid']] and p['owners']==[rs['uid']]
                assert rs['generation']==rs['observed']
                (image,cid,restarts), = p['containers']
                assert restarts==0
                images.add(image)
                return d['uid'],rs['uid'],p['uid'],cid
            assert identity(pre)==identity(end)
            assert pre['A']==(a if case=='C' else 'old')
assert len(groups)==33 and len(seen)==165 and len(images)==1
print('namespaces',len(seen),'image',*images,'min_delay_s',round(min(waits),3))
print('case arm n A_old B_target Pod_old full_target rc_zero reported_success retained_stack')
for (case,arm),rs in sorted(groups.items()):
    assert sorted(r['i'] for r in rs)==list(range(5))
    counts = Counter()
    for r in rs:
        data = r['end']['data']
        a = data['A']=='old'
        b = data['B']==('old' if case=='L1' else 'legitimate')
        pod = r.get('pod_end',{}).get('A')=='old'
        counts.update(dict(A=a,B=b,P=pod,F=a and b and (pod or case not in ('C','late')),
                           R=r['rc']==0,S=r.get('reported_success',False),K=r['stack']==1))
    print(case,arm,len(rs),*(counts[k] if k!='P' or case in ('C','late') else '-' for k in 'ABPFRSK'))
