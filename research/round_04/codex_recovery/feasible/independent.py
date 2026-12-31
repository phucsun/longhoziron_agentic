from c6 import *
from metrics import risk
import that
sys.path.insert(0,str(G.parent/'arch'))
import tran
# Borrow only the rendering routine. Its formal input is a sampled parameter map.
render=type(that.code)(that.code.__code__,{'ts':lambda parameters:parameters})
def compile_sample(params):
    S,T,pc,M,FE,FT=params['shop']
    R,K,CL,cp=params['repricer']
    O,lo,cap,cx=params['reorder']
    return render(locals()).replace("""f"P{event['id']}-{k}" """.strip(), """"P%s-%s" % (event['id'], k)""")
# same synthesis, dependency injection of h0 rather than DEV cache lookup
def instantiate(src):
    return type(synth)(synth.__code__,{**synth.__globals__,'source':lambda s:src},'synth',synth.__defaults__)
def run(j,n,lib):
    s=61000+j
    logs=[world(s,71000+j)]+[world(s,73000+2*j+k) for k in range(n-1)]
    w=logs[0]
    # remove target before induction
    data=[{k:z[k] for k in ('s0','E','st')} for z in logs]
    D=None
    for z in data:D=tran.rows(z['s0'],z['E'],D)
    P=tran.post(D)
    rng=random.Random((82000 if n==1 else 85000)+j)
    src=compile_sample(tran.draw(P,rng))
    gen=instantiate(src)
    arm,meta=gen(s,data,{**lib,s:traced(src)})
    ref=[arm[0]]+[model(compile_sample(tran.draw(P,rng))) for _ in range(12)]
    for h in ref:
        for z in data:assert check(h,z['s0'],z['E'])==z['st']
    scores,ev,base=evidence(src,w['s0'],w['E'])
    g=Cube(w,arm)
    assert g.states[g.base]==base
    ix=reduce(w,arm)
    plain=[x for x,m in zip(arm,meta) if not m or not m[2]]
    pools={'guard':Cube(w,[arm[i] for i in ix]),'plain':Cube(w,[plain[i] for i in reduce(w,plain)]),'grammar':Cube(w,ref)}
    b,c,t=map(flat,(base,w['st'],w['rt']))
    keys=sorted(k for k in b.keys()|c.keys() if b.get(k)!=c.get(k))
    out={k:confidence(v,w) for k,v in pools.items()}
    out['S']=[(b.get(k)!=t.get(k),ev.get(k,1e9)) for k in keys]
    return dict(seed=s,n=n,damage=loss(w['st'],w['rt']),base=loss(base,w['rt']),risk=out,worlds=len(ix))
def show(a):
    assert len(a)==64 and len({x['seed'] for x in a})==64
    print('n',a[0]['n'],'damage',sum(x['damage'] for x in a),'base',sum(x['base'] for x in a))
    t=[sum(y for y,z in r['risk']['S']) for r in a]
    print(sum(t),sum(bool(i) for i in t),sum(len(x['risk']['S']) for x in a))
    def riskat(aa,k,c=.75):return risk([p for r in aa for p in r['risk'][k]],c)
    for k in ('guard','plain','grammar','S'):
        print(k,*(round(riskat(a,k,c),3) for c in (.5,.75,1)))
        if k=='guard':continue
        rng=random.Random(42)
        vals=sorted(riskat(v,'guard')-riskat(v,k) for v in (rng.choices(a,k=len(a)) for _ in range(2000)))
        print('guard minus',k,*[round(x,3) for x in (riskat(a,'guard')-riskat(a,k),vals[50],vals[1949])])
if __name__=='__main__':
    if len(sys.argv)==1:
        lib={s:traced(source(s)) for s in range(1300,1312)}
        for j in range(64):
            for n in (1,3):print(json.dumps(run(j,n,lib)),flush=True)
    else:
        for n in (1,3):show([r for r in rows('independent.jsonl') if r['n']==n])
