"""Evidence of present state only. No inference of future liveness."""
def inspect_deployment(dep,uid,generation,n):
    meta=dep['metadata'];s=dep.get('status',{})
    if meta.get('uid')!=uid or meta.get('generation')!=generation or dep['spec'].get('replicas')!=n or meta.get('deletionTimestamp'):
        return 'invalidated'
    if s.get('observedGeneration',0)<generation:return 'unobserved'
    return 'complete' if all(s.get(k,0)==n for k in ('replicas','updatedReplicas','availableReplicas','readyReplicas')) else 'pending'

def evidence(before,after,children,uid,generation,n):
    states=[inspect_deployment(d,uid,generation,n) for d in [before,after]]
    if 'invalidated' in states:return 'invalidated'
    if states!=['complete']*2:return 'unresolved'
    if before['metadata']['resourceVersion']!=after['metadata']['resourceVersion']:return 'unresolved'
    def owns(r,key):
        return any(v.get('controller') and v.get('uid')==key for v in r['metadata'].get('ownerReferences',[]))
    rs=[r for r in children if r['kind']=='ReplicaSet' and owns(r,uid) and r['spec'].get('replicas')]
    if len(rs)!=1:return 'unresolved'
    r=rs[0];meta=r['metadata'];s=r.get('status',{})
    if meta.get('deletionTimestamp') or s.get('observedGeneration',0)<meta['generation'] or r['spec']['replicas']!=n or s.get('readyReplicas')!=n:return 'unresolved'
    pods=[p for p in children if p['kind']=='Pod' and owns(p,meta['uid'])]
    if len(pods)!=n or any(p['metadata'].get('deletionTimestamp') or not any(c['type']=='Ready' and c['status']=='True' for c in p.get('status',{}).get('conditions',[])) for p in pods):return 'unresolved'
    return 'observed_complete'
