"""Inputs include only observable receipts, binding contracts and prior probes."""
from collections import defaultdict,Counter
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'audit19'))
from history import signature,key,traces

def train():
    return traces(here.parent/'live18/data')

class Evidence:
    def __init__(self,history):
        self.cells=defaultdict(Counter)
        for x,y in history:self.cells[x][y]+=1
        # #14 deterministic signatures applied to *sets* of observed outcomes.
        self.models=signature([(x,tuple(sorted(c))) for x,c in self.cells.items()]) if history else []
    def risks(self,x):
        if x not in self.cells:return []
        risks=[]
        for s,t in self.models:
            pool=sum((c for z,c in self.cells.items() if key(s,z)==key(s,x)),Counter())
            assert tuple(sorted(pool))==t[key(s,x)]
            risks.append((pool[0]+1)/(pool.total()+2))
        return risks
    def estimate(self,x,branch):
        if branch in ('cold','direct','shared','readall'):return .5
        if branch=='static':return float(x[0]!='env')
        c=self.cells.get(x)
        if not c:return .5
        if branch=='lookup':return float(set(c)!={1})
        if branch=='point':return float(max(self.risks(x))>.5)
        if len(c)>1:return .5
        return max(self.risks(x))

def choose(policy,b,p,l,readers,probe,branch,history,trace,groups=None,audit=False,
           budget=2,price=.10):
    patch,keys=policy.root(b,p,l)
    evidence=Evidence(history)
    trace.update(scopes=[s for s,t in evidence.models],decisions=[],observed=[],audit=audit)
    units=defaultdict(list)
    plans={}
    for r in readers:
        if r.key not in keys:continue
        unit=groups[r.name] if groups else r.name
        if r.kind=='follow':
            if 'wait' not in r.allowed:raise policy.Refusal('no convergence contract')
            plans[unit]='wait'
            continue
        if r.continuous and r.kind=='env' and branch!='readall':continue
        units[unit].append(r)
    count=0
    for unit,rs in units.items():
        # Multi-binding adapter permits only complete, independently restart-safe units.
        ops=set.intersection(*(set(r.allowed) for r in rs))
        op=next((v for v in ('reload','recreate') if v in ops),None)
        if op is None:raise policy.Refusal('no common intervention')
        xs={r.name:(r.kind,r.continuous,l['data'][r.key]==p['data'][r.key]) for r in rs}
        # P(all unaffected) <= min marginal. No assumption of independent loads.
        risk=min(evidence.estimate(x,branch) for x in xs.values())
        skip=not audit and risk*({'reload':.5,'recreate':1}[op])<price
        grouped=branch in ('shared','static','full','online')
        batches=[rs] if grouped else [[r] for r in rs]
        trace['decisions'].append(dict(unit=unit,features=xs,risk=risk,skip=skip))
        if skip:
            plans[unit]=op
            continue
        for batch in batches:
            if count>=budget:raise policy.Refusal('probe limit')
            count+=1
            values=probe([r.name for r in batch])
            for r in batch:
                v=values[r.name]
                if v not in (b['data'][r.key],p['data'][r.key]):raise policy.Refusal('unexpected value')
                y=int(v==p['data'][r.key])
                trace['observed'].append((xs[r.name],y))
                if y:plans[unit]=op
    return patch,plans
