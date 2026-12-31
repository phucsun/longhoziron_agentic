from common import *
import ast
# Exploratory off-support stress: force factual prefix using logged writes even
# where h0 is inconsistent. Keep the exact original control probes.
def stress(fn):
    text=inspect.getsource(fn)
    lines=[l for l in text.splitlines() if 'assert sorted(observed)' not in l]
    assert len(lines)==len(text.splitlines())-1
    env=dict(fn.__globals__)
    exec('\n'.join(lines),env)
    return env[fn.__name__]
ev,inf=map(stress,(evidence,influence))
def run(s,t,h,src):
    w=world(s,t)
    true=I.M.rules(s)[0]
    errors=C(); types=C();exceptions=C()
    for x,e,y in obs(w):
        assert sorted(call(true,x,e))==y
        try:p=sorted(call(h,x,e))
        except (KeyError,ValueError,TypeError,IndexError,ZeroDivisionError) as exc:
            exceptions[type(exc).__name__]+=1
            errors[e['writer']]+=1
            continue
        if y==p:continue
        errors[e['writer']]+=1
        if {z[:3] for z in y}!={z[:3] for z in p}:types['shape']+=1
        elif any(isinstance(a[-1],str) and a!=b for a,b in zip(y,p)):types['categorical']+=1
        else:types['numeric']+=1
    out=dict(seed=s,t=t,errors=errors,types=types,exceptions=exceptions,damage=loss(w['st'],w['rt']))
    try:
        x,E=w['s0'],w['E']
        scores,_,base=ev(src,x,E)
        W,stats,peak=inf(src,x,E,scores,base)
        opts=select(W,scores,s,peak)
        lab=Graph(x,E,[h,true])
        assert lab.states[lab.targets[1]]==w['rt'] and lab.states[lab.base]==base
        L=lambda q:lab.distance(lab.run(1,q),lab.targets[1])
        flags=set().union(*W.values())
        a,b=flat(base),flat(w['rt'])
        wrong={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
        out.update(base=L(()),flagged=len(flags&wrong),results={k:[sum(L(q) for q in opts[k,j])/20 for j in (1,2,3)] for k in ('support','early','cover','constrained')})
    except (KeyError,ValueError,TypeError,IndexError,ZeroDivisionError) as exc:out['fail']=repr(exc)
    return out
if __name__=='__main__':
    for s in range(1300,1312):
        src=source(s)
        for t in range(30000,30020):print(json.dumps(run(s,t,model(src),src)),flush=True)
