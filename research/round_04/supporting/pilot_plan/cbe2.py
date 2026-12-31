# v2: chỉ ghép khi hai nhãn nối tiếp nhau trong kế hoạch câu hỏi (plan-adjacent). Dùng lại comp/S của cbe.
from cbe import comp,S,inv
def merge(a,b,v,plan):
    """a, b chung nút v. Trả cạnh ghép có hướng theo plan, hoặc None nếu nhãn không kề nhau trong plan."""
    for x,y in ((a,b),(b,a)):
        for x2 in (x,(x[2],inv(x[1]),x[0])):
            for y2 in (y,(y[2],inv(y[1]),y[0])):
                if x2[2]==v and y2[0]==v:
                    p=(x2[1]+' > '+y2[1]).split(' > ')
                    if plan is None or any(p==plan[i:i+len(p)] for i in range(len(plan))): return (x2[0],' > '.join(p),y2[2])
def fit2(E,q,B,con,plan=None,sym=()):
    E=list(dict.fromkeys(E))
    while con and len(S(E))>B:
        hit=None
        for x in E:
            for v in (x[0],x[2]):
                inc=[e for e in E if v in (e[0],e[2])]
                if v in q or len(inc)!=2: continue
                m=merge(*inc,v,plan)
                if m and m[0]!=m[2]: hit=(inc,m); break
            if hit: break
        if not hit: break
        inc,m=hit; k=min(E.index(e) for e in inc); E=[e for e in E if e not in inc]; E.insert(k,m)
    while len(S(E))>B:
        f=next((c for e in E for c in [comp(E,e)] if not any(x in q for d in c for x in (d[0],d[2]))),None)
        if f: E=[e for e in E if e not in f]; continue
        k=next((i for i,e in enumerate(E) if e[0] not in q and e[2] not in q),0); E.pop(k)
    return E
