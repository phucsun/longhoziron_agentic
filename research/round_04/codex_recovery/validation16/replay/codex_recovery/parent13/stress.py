from experiment import cases,truth
import recovery as r
import time,json
# Out-of-library challenger = constant 3. Exact same observations at input 3 as copy.
small=r.OPS
wide=small+(min,)+(tuple(lambda x,u,a=a:a for a in range(1,5)))
def lookup(log):
    pre,post,now,U,A,S,owned,_=log
    p={0:pre[0]};x=pre[0]
    for j,row in enumerate(S):
        x=next((c for a,b,c in row if a==x and b==U[j]),None)
        if x is None:break
        if not A[j] and x!=now[j+1]:p[j+1]=x
    return p,False
for i,(l,ks,n,log,live,t) in enumerate(cases()):
    if not ks:continue
    t=t.copy()
    for ood in [False,True]:
        if ood and ks[0]!=0:continue
        if ood:
            # constant first writer, keep coherent additional traces
            log[5][0]=[(a,b,3) for a,b,c in log[5][0]]
            t[1]=3
            for j in range(1,len(ks)):t[j+1]=truth(ks[j],t[j],log[3][j])
        for arm in ['lookup','small','wide']:
            r.OPS=wide if arm=='wide' else small
            start=time.perf_counter_ns()
            p,c=(lookup if arm=='lookup' else r.project)(log)
            dt=time.perf_counter_ns()-start
            y=[p.get(j,x) for j,x in enumerate(live)]
            for j,k in enumerate(ks):
                if log[4][j]:y[j+1]=3 if ood and j==0 else truth(k,y[j],log[3][j])
            if c and (arm=='wide' or not ood):assert t==y
            print(json.dumps(dict(i=i,n=n,ood=ood,arm=arm,ok=y==t,cert=c,wrong=c and t!=y,ns=dt)))
