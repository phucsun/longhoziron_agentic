import json
from semantic import Transition,need,Unknown,replay
from stratus.tools.mitigation.write_history_recovery import normalize,compile_patch,learner20
from functools import lru_cache
history=lru_cache(None)(learner20.train)
def spec(x):return normalize(x['spec'])
def rv(x):return x['metadata']['resourceVersion']
def uid(x):return x['metadata']['uid']
def event_chain(base,live,aid,records):
    """Complete audit in one pinned namespace. Serialize successful commits by
    numeric RV on this etcd-backed adapter only. Ambiguous duplicates are unsafe."""
    need(uid(base)==uid(live),'UID mismatch')
    items={}
    for e in records:
        if e['stage']!='ResponseComplete' or not 200<=e['responseStatus']['code']<300 or 'dryRun' in e['requestURI']:continue
        ref=e['objectRef']
        if ref.get('name')!=base['metadata']['name'] or ref.get('resource')!='deployments':continue
        o=e.get('responseObject',{})
        need('spec' in o and uid(o)==uid(base) and not e.get('impersonatedUser'),'incomplete or replaced')
        items[e['auditID']]=e
    need(aid in items,'missing agent')
    tip=rv(base)
    out=[]
    for ident,e in sorted(items.items(),key=lambda z:int(rv(z[1]['responseObject']))):
        obj=e['responseObject']
        actor=e['user']['username']
        kind='unknown'
        tests=[];writes=[]
        if ident==aid:
            need(actor=='agent' and e['verb']=='patch' and not out,'agent binding')
            kind='agent'
        elif actor=='observer' and e['objectRef'].get('subresource')=='status' and e['verb']=='update':
            # Observer is the controller credential in this closed control plane.
            need(e['requestObject']['metadata']['resourceVersion']==tip,'status predecessor')
            kind='invariant'
        elif actor=='writer' and e['verb']=='patch' and isinstance(e['requestObject'],list):
            # Only this writer is contracted for literal/test-replace programs.
            kind='assignment'
            for op in e['requestObject']:
                parts=op['path'].split('/')
                need(parts[:2]==['','spec'] and len(parts)==3 and '~' not in parts[2],'unknown path')
                need(op['op']=='replace' or (op['op']=='test' and not writes),'unsupported operation')
                (tests if op['op']=='test' else writes).append(((parts[2],),op['value']))
        need(int(rv(obj))>int(tip),'ambiguous order')
        out.append(Transition(ident,tip,rv(obj),spec(obj),tuple(tests),tuple(writes),kind))
        tip=rv(obj)
    return out
def plan(base,live,aid,records):
    chain=event_chain(base,live,aid,records)
    target,proof=replay(spec(base),spec(live),rv(live),chain,aid)
    ops=compile_patch('ours',uid(base),rv(live),spec(live),target,history())
    need([x['path'] for x in ops[:2]]==['/metadata/uid','/metadata/resourceVersion'],'guards')
    return ops,target,proof
