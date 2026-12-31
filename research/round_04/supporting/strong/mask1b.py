import json,re,sys;sys.argv=['x','claude','0'];import jr1 as X,jr1b as Y,joinlib as J
from concurrent.futures import ThreadPoolExecutor
Z=json.load(open('jr1b_claude.json'));D={r['id']:r for r in X.U.D}
def g(z):
    H=D[z['id']]['hops'];k=len(H);E={}
    for t in z['T']:
        for v in t[1:3]:E.setdefault(J.key(v),(f'E{len(E)+1}',v))
    K=list(E.values());q0=f" {J.key(H[0]['q'])} "
    def go(name):
        e=lambda v:(lambda c:f'{c} = {v}' if name else c)(E[J.key(v)][0])
        s="Facts found in a document, as (entity | value) under each step. Every entity or value has a code.\n"+''.join(f"Step {i}: {re.sub(r'#(\d+)',r'[answer of step \1]',X.nat(h['q']))}\n"+('\n'.join(f'- {e(t[1])} | {e(t[2])}' for t in z['T'] if t[0]==i) or '(nothing found)')+'\n' for i,h in enumerate(H,1))
        s+="\nNotes on names:\n"+'\n'.join([f'- {a} and {b} may be the same entity' for i,(a,u) in enumerate(K) for b,v in K[i+1:] if X.U.same(u,v)]+[f'- {c} is "{v}", mentioned in step 1' for kk,(c,v) in E.items() if kk and f' {kk} ' in q0])
        a=X.f(s+f"\n\nFollow the steps in order and pick the code of the value that answers step {k}. If the facts do not connect directly, pick the code they best support. Reply with exactly one code such as E5 and nothing else.\nAnswer:",dict(tin=0,tout=0,calls=0));c=re.findall(r'E\d+',a);v=dict((a,b) for a,b in K).get(c[-1] if c else '','NONE');return v,len(c)==1
    return go(1),go(0)
with ThreadPoolExecutor(4) as ex:R=list(ex.map(g,Z))
S=[0]*4
for z,(p,c) in zip(Z,R):
    av=any(X.ok(t[2],z['G']) for t in z['T'] if t[0]==len(z['gold']));o=[int(X.ok(Y.cl(z['OPEN']['a']),z['G'])),int(X.ok(p[0],z['G'])),int(X.ok(c[0],z['G'])),int(av)];S=[a+b for a,b in zip(S,o)];print(z['id'][:22],z['G'][0][:25],'| nối',o[0],'tên',o[1],p[0][:28],'mã',o[2],c[0][:28],'| ô đúng có trong bảng',o[3],'một mã',p[1],c[1])
print('nối, chọn ô có tên, chọn ô chỉ có mã, ô đúng có trong bảng:',S)
