import ast,collections,random,json
from dev import G,I,model,load,evaluate
from replay import Graph,flat,plans,call,apply,check
import quyetdinh as QD

def source(s):
    return I.M.Y.code(next(x for x in map(json.loads,(G/'it_ct_dev.jsonl').read_text().splitlines()) if x['seed']==s and x['cd']=='sau' and x['k']==0))

def evidence(src,start,events):
    log=set()
    def probe(i,v):
        log.add((i,bool(v)))
        return v
    def extrema(i,f,*a):
        v=(max if f=='max' else min)(a)
        log.add((i,1000+a.index(v)))
        return v
    h=model(QD.do(src))
    h.update(_p=probe,_m=extrema)
    cnt=collections.Counter()
    counts=collections.Counter()
    factual={}
    x=start
    for e in events:
        log.clear()
        w,i=e['writer'],e['id']
        factual[i]=x
        observed=call(h,x,e)
        assert sorted(observed)==sorted(map(tuple,e['writes']))
        cnt.update((w,k) for k in log)
        counts[w]+=1
        x=apply(x,e['writes'])
    scores={}
    cells={}
    x=start
    for e in events:
        w,i=e['writer'],e['id']
        if w=='agent':continue
        log.clear()
        ws=call(h,x,e)
        if w!='user' and any(x.get(k)!=factual[i].get(k) for k in ('item','cat')):
            scores[i]=min([cnt[w,k] for k in log] or [counts[w]])
            for t,r,f,v in ws+e['writes']:
                cells[t,r,f]=min(cells.get((t,r,f),1e9),scores[i])
        x=apply(x,ws)
    return scores,cells,x

def mutants(src):
    tree=ast.parse(src)
    for j,n in enumerate(ast.walk(tree)):
        if isinstance(n,(ast.If,ast.IfExp)):
            orig=n.test
            for v in (True,False):
                n.test=ast.Constant(v)
                yield (j,v),ast.unparse(tree)
            n.test=orig

def build(src,start,events,h0,r0,gen=mutants):
    arm=[(h0,r0)]
    stats=collections.Counter()
    for key,c in gen(src):
        h=model(c)
        stats['tried']+=1
        try:
            check(h,start,events)
            stats['fit']+=1
            x=start
            for e in events:
                if e['writer']!='agent':x=apply(x,call(h,x,e))
        except AssertionError:continue
        except (IndexError,KeyError,TypeError,ValueError,UnboundLocalError):
            stats['exception']+=1
            continue
        if flat(x)!=flat(r0):
            stats['rivals']+=1
            arm.append((h,x))
    return arm,dict(stats)

def fixed(scores,seed):
    rng=random.Random(seed)
    perm=[rng.sample(list(scores),len(scores)) for _ in range(20)]
    return {('support',b):[tuple(sorted(p,key=scores.get)[:b]) for p in perm] for b in (1,2,3)}

def diagnostics(arm,w,cells):
    cur,rt=flat(w['st']),flat(w['rt'])
    base,*rr=[flat(x) for h,x in arm]
    missing=object()
    keys=set(cur)|set(rt)|set(base)
    for r in rr:keys.update(r)
    def errors(k):
        val=base.get(k,missing)
        t=rt.get(k,missing)
        votes=[r.get(k,missing) for r in rr]
        return [val!=t,val!=cur.get(k,missing),cells.get(k,1e9), (1+votes.count(val))/(1+len(rr)),t in votes]
    return [errors(k) for k in sorted(keys) if base.get(k,missing)!=cur.get(k,missing) or base.get(k,missing)!=rt.get(k,missing)]

def experiment(s,w,arms,gen=mutants):
    src=source(s)
    start,events=w['s0'],w['E']
    h,r=arms['DIV'][0]
    scores,cells,x=evidence(src,start,events)
    assert x==r
    arm,stats=build(src,start,events,h,r,gen)
    def planner(g,seed):
        assert g.ids==list(scores)
        return plans(g,seed)|fixed(scores,seed)
    row=evaluate(s,w,{'DIV':arm},planner)
    row.update(stats=stats,cells=diagnostics(arm,w,cells))
    return row

if __name__=='__main__':
    for args in load():print(json.dumps(experiment(*args)),flush=True)
