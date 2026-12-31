import json,re,sys;sys.argv=['x','claude','0'];import jr1 as X,joinlib as J
from concurrent.futures import ThreadPoolExecutor
Z=json.load(open('jr1_claude_cb.json'));D={r['id']:r for r in X.U.D};cl=lambda s:re.sub(r'\([^)]*\)?','',s.replace('*','')).strip()
def g(z):
    H=D[z['id']]['hops'];T=z['T'];k=len(H);E={}
    for t in T:
        for v in t[1:3]:E.setdefault(J.key(v),(f'E{len(E)+1}',v))
    def go(code):
        e=lambda v:E[J.key(v)][0] if code else v;s="Facts found in a document, as (entity | value) under each step:\n"
        for i,h in enumerate(H,1):s+=f"Step {i}: {re.sub(r'#(\d+)',r'[answer of step \1]',X.nat(h['q']))}\n"+('\n'.join(f'- {e(t[1])} | {e(t[2])}' for t in T if t[0]==i) or '(nothing found)')+'\n'
        if code:
            K=[(c,v) for c,v in E.values()];s+="\nNotes on names:\n"+'\n'.join(f'- {a} and {b} may be the same entity' for i,(a,u) in enumerate(K) for b,v in K[i+1:] if X.U.same(u,v))
            q=J.key(H[0]['q']);s+='\n'+'\n'.join(f'- {c} is "{v}"' for kk,(c,v) in E.items() if kk and f' {kk} ' in f' {q} ' and len(kk)>3)
        a=X.f(s+f"\n\nFollow the steps in order. Give the answer of step {k} with the shortest possible answer. If the facts do not state it directly, give the answer they best support. Reply with the answer only.\nAnswer:",dict(tin=0,tout=0,calls=0)).split('\n')[0]
        if code:
            m=re.search(r'E\d+',a);v=next((v for c,v in E.values() if m and c==m[0]),'NONE');return a,v
        return a,a
    return go(0),go(1)
with ThreadPoolExecutor(4) as ex:R=list(ex.map(g,Z))
n=[0,0,0]
for z,(p,c) in zip(Z,R):
    o=[X.ok(cl(v),z['G']) for v in(p[1],c[1])];w=X.ok(cl(z['OPEN']['a']),z['G']);n=[a+b for a,b in zip(n,(w,*o))];print(z['id'][:22],'VÀNG',z['G'][0][:30],'| PLAN',int(o[0]),p[0][:60],'| CODE',int(o[1]),c[0][:12],'→',c[1][:50])
print('OPEN, PLAN, CODE:',n)
