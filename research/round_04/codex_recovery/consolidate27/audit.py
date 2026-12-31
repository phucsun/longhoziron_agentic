"""Exploratory reanalysis. Independent brute-force baseline, no proposed solver."""
import csv,json,time,statistics
from pathlib import Path
from itertools import product
from collections import Counter,defaultdict
root=Path('../transfer26/episodes')
def brute(rows,p,b,x):
    budgets=sorted({b}|{row[1] for row in rows})
    choices=set()
    for offsets in product(range(3),repeat=len(budgets)):
        c=dict(zip(budgets,offsets))
        ps=defaultdict(lambda:set(range(5)))
        for a,j,z,d,y,e in rows:
            ps[a,z]&=set(range(y-d-c[j]-e,y-d-c[j]+1))
        if all(ps.values()):
            choices.update((r+c[b],f+c[b]) for r,f in product(ps[p,1],ps[p,x]))
    return choices

def targets(opts,ys,meter,raw):
    result=set()
    for r,f in opts:
        u=raw-f
        if u not in range(4) or (meter is not None and u!=meter):continue
        vals=[min(5,r+u+j%3) for j in range(len(ys))]
        result.add((vals[-1],sum(vals)))
    return result

def ablate(mode,hist,p,b,x):
    import sys
    sys.path.insert(0,str(root.parent))
    from model import constraints,pairs
    if mode=='no_group':hist=[]
    if mode=='no_p':hist=[(str(i),*v[1:]) for i,v in enumerate(hist)]
    if mode=='no_b':hist=[(v[0],str(i),*v[2:]) for i,v in enumerate(hist)]
    if mode=='no_load':hist=[(a,c,z,0,y,e+3) for a,c,z,d,y,e in hist]
    if mode=='unknown_bound':hist=[(a,c,z,d,y,y-d if e else 0) for a,c,z,d,y,e in hist]
    if mode=='no_add':
        # Independent bounded table of joint responses, no separation.
        vals=defaultdict(lambda:set(range(7)))
        for a,j,z,d,y,e in hist:
            if (p,b)==(a,j): vals[z]&=set(range(y-d-e,y-d+1))
        return set(product(vals[1],vals[x]))
    C,base,r,f=constraints(hist,p,b,x)
    if mode=='wide':
        C=[(i,j,min(lo,-12),max(hi,12)) if i is None else (i,j,lo,hi) for i,j,lo,hi in C]
        return {(a,d) for a,d in pairs(C,base,r,f) if a>=0 and d>=0}
    return set(pairs(C,base,r,f))

def run():
    stats=Counter()
    times=[]
    detail=[]
    for i in range(96):
        def load(k):return json.loads((root/f'c{i}-{k}.json').read_text())
        hist,p,b,archive=load('archive')
        state,ys,reads,plan,*_=load('ours')
        goal=load('twin')[0]
        x=state['x']
        demand,raw=[int(v[2]['data']['value']) for v in archive[-2:]]
        u=None if i in range(60,72) else demand
        t=time.process_time_ns()
        opts=brute(hist,p,b,x)
        ts=targets(opts,ys,u,raw)
        times.append((time.process_time_ns()-t)/1000)
        assert opts==ablate('full',hist,p,b,x)
        assert (goal['y'],goal['total']) in ts
        assert (len(ts)==1)==(plan is not None)
        if plan:assert list(next(iter(ts)))==plan
        for mode in 'full no_group no_p no_b no_load unknown_bound no_add wide'.split():
            region=targets(ablate(mode,hist,p,b,x),ys,u,raw)
            assert (goal['y'],goal['total']) in region
            stats[mode]+=len(region)==1
        stats['no_child_edit']+=len(ts)==1 and (state['y'],state['total']) in ts
        for m in ['newfreq','newuniform']:
            assert [reads,plan]==load(m)[2:4]
        if 24<=i<60:
            # Evaluator-only counterfactual interventions using archived component data.
            tables={o['metadata']['uid']:o['data'] for op,r,o in archive if op=='POST'}
            P=int(tables[p]['1'])
            B=int(tables[b]['base'])
            pins=[(p,b,1,0,P+B,0)]
            def size(rows):return len(targets(brute(rows,p,b,x),ys,u,raw))
            pr=hist+[(p,'aux',1,0,P,0),(p,'aux',x,0,int(tables[p][str(x)]),0)]
            assert size(pr)==size(hist+pins)==1
            detail.append([i,['structural','parameter','unseen'][i//12-2],x,sum(a==p for a,*_ in hist),
                sum(c==b for a,c,*_ in hist),sum((a,z)==(p,1) for a,c,z,*_ in hist),
                sorted({v[0] for v in ts}),size([]),size(hist),size(pr),size(hist+pins),
                'identified' if len(ts)==1 else 'missing linked response contrast'])
    print(stats,'CPU median us',statistics.median(times))
    with open('drift.csv','w') as fp:
        w=csv.writer(fp)
        w.writerow('id group x profile_rows budget_rows ref_rows y_options no_history full_gets linked_pair current_ref finding'.split())
        w.writerows(detail)
if __name__=='__main__':run()
