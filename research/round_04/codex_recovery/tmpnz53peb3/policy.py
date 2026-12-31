"""Input boundary: a scoped write receipt, current source, observable consumer contracts.
No Kubernetes client, evaluator, fixture labels or histories from a simulator."""
from dataclasses import dataclass
from collections import Counter
from itertools import product

@dataclass(frozen=True)
class Reader:
    name: str
    key: str
    kind: str
    continuous: bool
    allowed: frozenset

class Refusal(Exception):
    pass

def root(before,post,live):
    if len({o['uid'] for o in (before,post,live)})!=1:
        raise Refusal('source replaced')
    b,p,l = (o['data'] for o in (before,post,live))
    if b.keys()!=p.keys() or b.keys()!=l.keys():
        raise Refusal('unmodelled source schema')
    changed = {k for k in p if p[k]!=b[k]}
    if any(l[k] not in (p[k],b[k]) for k in changed):
        raise Refusal('superseded source may not regenerate consumed value')
    return {k:b[k] for k in changed if l[k]!=b[k]},changed

def least(r):
    # Ordered by disruptive effect, under the application's declared contract.
    for op in ('reload','recreate'):
        if op in r.allowed:
            return op
    return 'blocked'

def decide(before,post,live,readers,read,solver,arm='proposed',budget=2):
    patch,keys = root(before,post,live)
    target = live['data'] | patch
    selected = {}
    unknown = []
    for r in readers:
        if arm=='three': continue
        if arm=='all':
            selected[r.name]='recreate'
            continue
        if r.key not in keys: continue
        if arm=='dependency':
            selected[r.name]='recreate'
            continue
        if arm=='temporal':
            if not r.continuous: selected[r.name]='recreate'
            continue
        if arm=='blind':
            if r.kind=='follow': selected[r.name]='wait'
            elif not r.continuous: selected[r.name]=least(r)
            continue
        if arm=='readall':
            val = read(r.name)
            if val not in (before['data'][r.key],post['data'][r.key]):
                raise Refusal('unexpected consumed value')
            if r.kind=='follow': selected[r.name]='wait'
            elif val!=target[r.key]: selected[r.name]=least(r)
            continue
        if arm!='proposed': raise ValueError(arm)
        if r.kind=='follow':
            selected[r.name]='wait'  # verify later, never certify from a timer
        elif not r.continuous:
            unknown.append(r)

    # Original Exact DRD accepts integer target tuples. Encode minimal interventions
    # instead of values. Each unknown reader may have loaded either revision.
    # 0 = preserve, 1 = reload, 2 = recreate, 3 = no authorized repair.
    operations = ('keep','reload','recreate','blocked')
    if unknown:
        if len(unknown)>budget: raise Refusal('independent unresolved effects exceed read budget')
        belief = Counter()
        for answers in product((0,1),repeat=len(unknown)):
            signature = tuple(operations.index(least(r)) if y else 0
                              for r,y in zip(unknown,answers))
            belief[signature,answers]+=1
        def acquire(j):
            r=unknown[j]
            val=read(r.name)
            if val==before['data'][r.key]: return 0
            if val==post['data'][r.key]: return 1
            raise Refusal('outside observed revision support')
        plan,_,mass=solver(belief,(0,)*len(unknown),acquire,budget=budget,cap=len(unknown))
        if not mass or plan is None: raise Refusal('no common action')
        selected.update({unknown[j].name:operations[v] for j,v in plan.items()})
    for r in readers:
        if r.name in selected and selected[r.name] not in r.allowed:
            raise Refusal('no authorized consumer action')
    return patch,selected
