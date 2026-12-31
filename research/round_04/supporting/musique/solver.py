# Bộ giải tất định, không xem đáp án vàng: liệt kê mọi đích tới được qua đủ các bước. Hậu nghiệm, thăm dò.
import json,sys
from arms import *
D={r['id']:r for r in json.load(open('test.json'))};L=[json.loads(l) for l in open('test_x.jsonl')][:100]
def ends(M,n):
    st=[(1,None)];seen=set();E={}
    while st:
        s,v=st.pop()
        if s==n+1:
            if v is not None:E[key(v)]=v
            continue
        if (s,v) in seen:continue
        seen.add((s,v))
        for i,p in M:
            j=s-i
            if 0<=j<len(p)-1 and ((s==1 and j==0) or (p[j] is not None and v is not None and sim(p[j],v))):st.append((i+len(p)-1,p[-1]))
    return list(E.values())
for f in(.3,.45,.6):
    for c,n in((1,'ghép'),(0,'giữ')):
        cov=uni=ok=0;k=0
        for l in L:
            r=D[l['id']];X=goldmix(r,l['ext']);B=int(f*size(full(X)));e=ends(run(X,B,c,'short'),len(r['steps']));g=[any(sim(v,a) for a in r['a']+[r['gold'][-1]]) for v in e]
            cov+=any(g);k+=len(e);uni+=len(e)==1;ok+=len(e)==1 and g[0]
        print(f'{f:.0%} {n}: phủ {cov}/100, số đích TB {k/100:.1f}, đích duy nhất {uni}, trong đó đúng {ok}')
