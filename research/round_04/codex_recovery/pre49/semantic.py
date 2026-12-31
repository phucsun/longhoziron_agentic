"""Finite, closed transition contracts. Inputs contain no goal or scenario ID."""
from copy import deepcopy
from dataclasses import dataclass

class Unknown(Exception): pass
def need(condition,reason):
    if not condition:raise Unknown(reason)
def changes(a,b,path=()):
    if a==b:return set()
    if isinstance(a,dict) and isinstance(b,dict):
        return set().union(*(changes(a[k],b[k],path+(k,)) if k in a and k in b else {path+(k,)} for k in a.keys()|b.keys()))
    return {path} # collections atomic
def overlap(p,q):
    return p[:len(q)]==q or q[:len(p)]==p

@dataclass
class Transition:
    token:str
    before:str
    after:str
    state:dict
    tests:tuple=()
    writes:tuple=()
    kind:str='unknown'

def replay(base,live,version,events,agent_token):
    """Return a certified projection for a single committed write followed by
    autonomous literal/conditional assignments and projection-preserving transitions."""
    need(events and events[0].token==agent_token,'missing agent receipt')
    factual=events[0].state
    target=deepcopy(base)
    tip=events[0].after
    seen={agent_token}
    provenance=[]
    for event in events[1:]:
        need(event.token not in seen and event.before==tip,'broken history')
        seen.add(event.token)
        tip=event.after
        if event.kind=='invariant':
            need(event.state==factual,'invariant violation')
            continue
        need(event.kind=='assignment','unknown dependency')
        active=True
        for path,value in event.tests:
            need(read(factual,path)==value,'invalid factual guard')
            if read(target,path)!=value:active=False
        predicted=deepcopy(factual)
        for path,value in event.writes:
            replace(predicted,path,value)
            if active:replace(target,path,value)
        need(predicted==event.state,'unexpected effect or admission')
        provenance.append(dict(token=event.token,reads=[p for p,_ in event.tests],
            writes=[p for p,_ in event.writes],active=active))
        factual=predicted
    need(tip==version and live==factual,'uncovered suffix')
    return target,provenance

def read(obj,path):
    for key in path:
        need(isinstance(obj,dict) and key in obj,'unsupported path')
        obj=obj[key]
    return obj
def replace(obj,path,value):
    read(obj,path)
    read(obj,path[:-1])[path[-1]]=deepcopy(value)
