import json,sys,random,collections
R=[json.loads(l) for l in open(sys.argv[1])];S=sorted({r['seed'] for r in R});N=len(R);g=collections.defaultdict(list)
for r in R:g[r['seed']].append(r)
q=random.Random(0);BS=[q.choices(S,k=len(S)) for _ in range(1000)]
print(sys.argv[1],N,'ca',len(S),'cơ chế | ô lệch hiện tại',sum(r['can'] for r in R),'| vi phạm bất biến hiện tại',sum(r['inv0']>0 for r in R),'đích',sum(r['invT']>0 for r in R),'| lệch sau 30 sự kiện nếu không sửa',sum(r['fcur'] or 0 for r in R))
for m in [k for k in R[0] if any(isinstance(r[k],dict) for r in R)]:
    X=[r for r in R if r[m]];h=lambda L,f:(lambda a:100*a[0]/max(1,a[1]))((sum(f(r)[0] for r in L if r[m]),sum(f(r)[1] for r in L if r[m])));ci=lambda f:(lambda v:f'[{v[25]:.1f};{v[974]:.1f}]')(sorted(h([x for s in b for x in g[s]],f) for b in BS))
    con=lambda r:(r['can']-r[m]['con'],r['can']);fu=lambda r:((r['fcur'] or 0)-(r[m]['fut'] or 0),r['fcur'] or 0);x=lambda r:(r[m]['sai']>0,1)
    o=f"{m:7s} hư hại gỡ được {h(R,con):.1f}% {ci(con)} | sau 30 sự kiện {h(R,fu):.1f}% {ci(fu)} | ca khác R(τ) thật {sum(r[m]['sai']>0 for r in X)}/{N} ({h(R,x):.1f}% {ci(x)}; ô {sum(r[m]['sai'] for r in X)}) | ca vi phạm bất biến {sum(r[m]['inv']>0 for r in X)} | ca xấu hơn hiện tại {sum(r[m]['con']>r['can'] for r in X)}"
    if 'tau' in X[0][m]:o+=f" | hoàn tác trọn {sum(all(t==n for _,t,n in r[m]['tau']) for r in X)} | hành động bù từ đầu {sum(t==n for r in X for _,t,n in r[m]['tau'])}/{sum(len(r[m]['tau']) for r in X)} | ms {sorted(r[m]['ms'] for r in X)[len(X)//2]}"
    print(o)
