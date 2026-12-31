"""Local predicate witnesses. Each witness is an exception on one
(event id, counterfactual state, decision occurrence); never an oracle label."""
import ast,collections,json,random,sys
from itertools import combinations
from dev import I,G,model,evaluate
from mutate import evidence,fixed
from replay import flat,apply,call,loss

class Probe(ast.NodeTransformer):
    def __init__(self):
        self.n=0
    def visit_If(self,node):
        self.generic_visit(node)
        self.n+=1
        node.test=ast.Call(ast.Name('_probe',ast.Load()),[ast.Constant(self.n),node.test],[])
        return node
    visit_IfExp=visit_If

def influence(src,start,E,ids,base):
    h=model(ast.unparse(Probe().visit(ast.parse(src))))
    trace=[]
    flip=None
    def probe(site,v):
        trace.append((site,bool(v)))
        return not v if len(trace)==flip else v
    h['_probe']=probe
    count=collections.Counter()
    x=start
    for e in E:
        trace.clear()
        observed=call(h,x,e)
        assert sorted(observed)==sorted(map(tuple,e['writes']))
        count.update(set(trace))
        x=apply(x,e['writes'])
    target=flat(base)
    events=[e for e in E if e['writer']!='agent']
    stats=collections.Counter()
    x=start
    weight={q:{} for q in ids}
    peak=dict.fromkeys(ids,0)
    for j,e in enumerate(events):
        trace.clear()
        w=call(h,x,e)
        decisions=trace.copy()
        q=e['id']
        if q in weight:
            for i,key in enumerate(decisions,1):
                stats['tried']+=1
                trace.clear()
                flip=i
                try:
                    ww=call(h,x,e)
                    flip=None
                    if sorted(ww)==sorted(w):
                        stats['noop']+=1
                        continue
                    y=apply(x,ww)
                    for future in events[j+1:]:
                        y=apply(y,call(h,y,future))
                    z=flat(y)
                except (KeyError,ValueError,IndexError,TypeError,UnboundLocalError,ZeroDivisionError):
                    stats['exception']+=1
                    continue
                finally:
                    flip=None
                changes={k for k in target.keys()|z.keys() if k not in z or k not in target or z[k]!=target[k]}
                stats['survive' if changes else 'overwritten']+=1
                peak[q]=max(peak[q],len(changes)/(1+count[key]))
                for k in changes:
                    weight[q][k]=max(weight[q].get(k,0),1/(1+count[key]))
        x=apply(x,w)
    assert x==base
    return weight,dict(stats),peak

def utility(W,Q,unit=False):
    scores={}
    for q in Q:
        for k,v in W[q].items():
            scores[k]=max(scores.get(k,0),1 if unit else v)
    return round(sum(scores.values()),12)

def select(W,scores,s,peak):
    ids=list(scores)
    rng=random.Random(s)
    perms=[rng.sample(ids,len(ids)) for _ in range(20)]
    res=fixed(scores,s)
    for b in (1,2,3):
        res['early',b]=[tuple(sorted(ids,key=lambda i:(scores[i],i))[:b])]*20
        single={q:utility(W,[q]) for q in ids}
        res['top',b]=[tuple(sorted(p,key=single.get,reverse=True)[:b]) for p in perms]
        for name,key in [('peak',lambda q:peak[q]),('constrained',lambda q:(-scores[q],peak[q])),('union',lambda q:(-scores[q],single[q]))]:
            res[name,b]=[tuple(sorted(p,key=key,reverse=True)[:b]) for p in perms]
        for n in ('cover','unit'):
            opts={Q:utility(W,Q,n=='unit') for Q in combinations(ids,b)}
            best=max(opts.values())
            ties=[Q for Q,v in opts.items() if v==best]
            def choose(p):
                rank={i:1<<k for k,i in enumerate(reversed(p))}
                return max(ties,key=lambda Q:sum(rank[i] for i in Q))
            res[n,b]=[choose(p) for p in perms]
    return res

def run(cd):
    z={x['seed']:x for x in map(json.loads,(G/'it_ct_dev.jsonl').read_text().splitlines()) if x['cd']==cd and x['k']==0}
    assert set(z)==set(range(1300,1312))
    for s,x in sorted(z.items()):
        assert x['khop']
        src=I.M.Y.code(x)
        w=I.ca(s,cd)
        scores,cells,base=evidence(src,w['s0'],w['E'])
        assert base==x['r']
        W,stats,peak=influence(src,w['s0'],w['E'],scores,base)
        opts=select(W,scores,s,peak)
        row=evaluate(s,w,{'DIV':[(model(src),base)]},lambda g,seed:opts)
        row['arms']['h0']=row['arms'].pop('DIV')
        cur,ref,truth=map(flat,(w['st'],base,w['rt']))
        flag={k:max(v.get(k,0) for v in W.values()) for k in set().union(*W.values())}
        row.update(stats=stats,mode=cd,plans={f'{n}-{b}':q for (n,b),q in opts.items()})
        row['cells']=[[ref.get(k)!=truth.get(k),ref.get(k)!=cur.get(k),cells.get(k,1e9),-flag.get(k,0)] for k in sorted(set(cur)|set(ref)|set(truth)) if ref.get(k)!=cur.get(k) or ref.get(k)!=truth.get(k)]
        print(json.dumps(row),flush=True)
if __name__=='__main__':
    assert sys.argv[1] in ('ca','sau')
    run(sys.argv[1])
