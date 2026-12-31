"""Controller for a single uncommitted transaction. No evaluator or workload imports."""
import sys
from pathlib import Path
from copy import deepcopy as cp
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root/'official21'),str(root/'audit19')]
from canonical22 import delta,pointer,missing,code,policy,learner20,plan
from alternatives import rules

def normalize(x):
    x=cp(x)
    meta=x.get('template',{}).get('metadata',{})
    if meta.get('creationTimestamp') is None:meta.pop('creationTimestamp',None)
    if meta.get('annotations')=={}:meta.pop('annotations')
    return x

def assign(o,path,value):
    if not path:raise policy.Refusal('unbounded mutation')
    for k in path[:-1]:o=o[k]
    if value is missing:o.pop(path[-1],None)
    else:o[path[-1]]=cp(value)

def edit(a,b,current,gate):
    # Atomic lists unless named and aligned. Missing and explicit null remain distinct.
    x=cp(current)
    for path,pre,post,now in delta(a,b,current):
        if gate(path,pre,post,now):assign(x,path,post)
    return x

def reverse(history,live,uid,method,report):
    result=cp(live)
    protected=set()
    for own,b,p in reversed(history):
        if not own:
            if method=='owner':
                protected.update(r[0] for r in delta(b,p,p))
            continue
        if method=='direct':
            rows=list(delta(b,p,result))
            values=[dict(uid=uid,data={pointer(r[0]):code(r[j]) for r in rows}) for j in (1,2,3)]
            try:patch,_=rules(*values,[],None,policy)
            except policy.Refusal:
                report('conflict',uid=uid)
                continue
            for path,old,new,now in rows:
                if pointer(path) in patch:assign(result,path,old)
        else:
            def eligible(path,post,pre,now):
                return code(post)==code(now) and not any(path[:len(q)]==q or q[:len(path)]==path for q in protected)
            result=edit(p,b,result,eligible)
    return result

class Journal:
    def __init__(self,inventory):
        self.initial={x['uid']:normalize(x['spec']) for x in inventory}
        self.latest=cp(self.initial)
        self.shadow=cp(self.initial)
        self.events={u:[] for u in self.initial}
        self.keys=set()
        self.order=[]
    def observe(self,event):
        u=event['uid']
        if u not in self.initial:raise policy.Refusal('object changed identity')
        if event['id'] in self.keys:return
        self.keys.add(event['id'])
        b=self.latest[u]
        p=normalize(event['spec'])
        own=event['self']
        if b==p:return
        self.events[u].append((own,b,p))
        self.latest[u]=p
        if own:
            if u in self.order:self.order.remove(u)
            self.order.append(u)
        else:
            self.shadow[u]=edit(b,p,self.shadow[u],lambda *args:True)
    def goal(self,u,live,method,report):
        if self.latest[u]!=normalize(live):raise policy.Refusal('unobserved drift')
        if method=='ours':return self.shadow[u]
        return reverse(self.events[u],self.latest[u],u,method,report)

def compile_patch(method,u,rv,live,target,history):
    def wrap(spec):return dict(metadata=dict(uid=u,resourceVersion=rv),spec=spec)
    live=normalize(live)
    if method=='ours':
        ops,expected=plan(wrap(target),wrap(live),wrap(live),history)
        if expected!=target:raise policy.Refusal('inexact compilation')
    else:
        ops=[dict(op='test',path='/metadata/resourceVersion',value=rv)]
        for path,b,p,_ in delta(live,target,live):
            op=dict(path=pointer(path))
            if p is missing:op.update(op='remove')
            else:op.update(op='add' if b is missing else 'replace',value=p)
            ops.append(op)
    return [dict(op='test',path='/metadata/uid',value=u),*ops]
