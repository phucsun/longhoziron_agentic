from learn import *
def outside(P):
 def shop(s,e):
    y=P['shop'](s,e)
    fee=sum(b['margin'] for b in s['cat'].values())%17
    return [(t,i,f,v+fee if f=='total' and v else v) for t,i,f,v in y]
 return dict(P,shop=shop)
def experiment(j):
 s=81000+j
 if 24<=j<32:
    target=sorted(I.M.rules(1300+j-24)[1])
    s=next(v for v in range(82000+j*1000,83000+j*1000) if sorted(I.M.rules(v)[1])==target)
 P=I.M.rules(s)[0]
 if j>=32:P=outside(P)
 def gen(t):return I.J(I.E.nw(P,91000+20*j+t))
 w=gen(0);data=visible(w)
 logs=[data]+[visible(gen(t)) for t in range(1,10)]
 test=gen(10);rec=list(obs(visible(test)))
 for n in (1,2,3,5,10):
    models={}
    for m,side in [(11,0),(12,0),(12,1)]:
        start=time.perf_counter()
        h=train(logs[:n],m,side)
        dt=time.perf_counter()-start
        for v in logs[:n]:assert check(h,v['s0'],v['E'])==v['st']
        models[str(m)+str(side)]=(h,dt)
    if j<32:models['family']=(prior(logs[:n],s)(),0)
    out={};states={}
    for k,(h,dt) in models.items():
        g=Cube(data,[h,P])
        assert g.states[g.targets[1]]==w['rt']
        y=states[k]=g.states[g.base]
        err=sum(sorted(call(h,x,e))!=a for x,e,a in rec)
        b=Cube(visible(test),[h])
        out[k]=dict(sec=dt,err=err,N=len(rec),transfer=loss(b.states[b.base],test['rt']),**report(0,y,w))
    yield dict(j=j,s=s,n=n,d=loss(w['st'],w['rt']),td=loss(test['st'],test['rt']),alarm=int(states['120']!=states['121']),R=out)
def group(j):return list(experiment(j))
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:
    for a in pool.map(group,range(40)):
        for x in a:print(json.dumps(x),flush=True)
