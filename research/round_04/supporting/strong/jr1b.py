"""JR-1 sau sửa lỗi L65. Dùng lại cache; chỉ gọi thêm khi chỗ đứt đổi. python3 jr1b.py claude 16"""
import sys,json,re,itertools;import jr1 as X,joinlib as J,ur1 as U
from concurrent.futures import ThreadPoolExecutor
BAD=re.compile(r'^\W*(none|not |unknown|unspecified|n/?a\b)',re.I)
def cl(s):return re.split(r'[;,](?=\s*[a-z(])',re.sub(r'\([^)]*\)?','',str(s).replace('*','')))[0].strip(' .')
def clean(T):
    o=[]
    for t in T:
        if BAD.match(t[1]) or BAD.match(t[2]):continue
        z=(t[0],cl(t[1]) or t[1],cl(t[2]) or t[2],t[3])
        o.append(z)
    return o
def step(H,T,i,V):   # [(bộ, khớp chính xác?)]
    rf=X.refs(H[i-1]['q']);R=[t for t in T if t[0]==i]
    if not rf:
        q=f" {J.key(X.nat(H[i-1]['q']))} ";return [(t,1) for t in R if len(J.key(t[1]))>2 and f' {J.key(t[1])} ' in q]
    o=[]
    for t in R:
        m=[x for x in rf if U.same(t[1],V[x])]
        if m and all(x in m[:1] or U.same(t[2],V[x]) for x in rf):o.append((t,int(J.key(t[1])==J.key(V[m[0]]))))
    return o
def far(H,T,i,V):   # mọi đường; trả (chặng kế tiếp, V, số đường, mọi đáp án)
    A=[(V,0)];k=len(H);last=A;j=i
    while j<=k:
        B=[(v|{j:t[2]},s+e) for v,s in A for t,e in step(H,T,j,v)][:20000]
        if not B:break
        A=B;j+=1
    if not A:return j,V,0,[]
    c={}
    for v,s in A:key=J.key(v.get(j-1,''));c.setdefault(key,[]).append((s,v))
    bk=min(c,key=lambda a:(-max(s for s,_ in c[a]),-len(c[a]),a));v=min((x for x in c[bk]),key=lambda x:(-x[0],json.dumps(x[1],sort_keys=True)))[1]
    return j,v,len(A),sorted(c)
def walk(r,T,mode,base):
    ix=X.L.IX(r['context']);H=r['hops'];k=len(H);m=dict(base);cuts=[];i,V,n,al=far(H,T,1,{})
    while i<=k:
        if mode=='OPEN':return m|dict(a='NONE',cuts=[i],al=[])
        hint=[]
        if mode=='TWO' and i<k and all(X.refs(H[x]['q'])==[x] for x in range(i,k)):
            E=[(t[1],t[2]) for t in T if t[0]==i+1]
            for x in range(i+2,k+1):E=[(s,t[2]) for s,v in E for t in T if t[0]==x and U.same(t[1],v)]
            hint=sorted({J.key(s):s for s,_ in E}.values())[:15]
        s=re.sub(r'#(\d+)',lambda x:V[int(x[1])],X.nat(H[i-1]['q']));v=X.P1(ix,s,m,hint);m['depth']+=1;v=v if BAD.match(v) else (cl(v) or v)
        cuts.append(dict(i=i,s=s,v=v,hint=len(hint),has=any(U.same(x,H[i-1]['a']) for x in hint),gold=H[i-1]['a']));i,V,n,al=far(H,T,i+1,V|{i:v})
    return m|dict(a=V[k],cuts=cuts,V=[V[x] for x in sorted(V)],al=al)
def main(BK,n):
    Z=json.load(open(f"jr1_{BK.replace(':','_')}.json"))[:n];D={r['id']:r for r in U.D};print('câu có chặng nhiều tham chiếu',sum(any(len(X.refs(h['q']))>1 for h in D[z['id']]['hops']) for z in Z))
    def one(z):
        r=D[z['id']];T=clean(z['T']);o=dict(id=z['id'],G=z['G'],gold=z['gold'],T=T,**{a:z[a] for a in('FULL','SEQ','OPENL')});b={a:z['OPEN'][a] for a in('tin','tout','calls','depth')}
        for m in('OPEN','FWD','TWO'):o[m]=walk(r,T,m,b)
        H=r['hops'];f=lambda T:(lambda y:int(y[0]>len(H) and X.ok(cl(y[1][len(H)]),z['G'])))(far(H,T,1,{}));o['R']=f(T);o['D']=[o['R']-f([t for t in T if t[3]!=c]) for c in range(4)]
        # độ nhạy: đảo hàng bảng
        o['perm']=len({J.key(far(H,q,1,{})[1].get(len(H),'')) for q in(T,T[::-1],sorted(T,key=lambda t:t[2]))});return o
    with ThreadPoolExecutor(4 if BK in('claude','codex') else 1) as e:R=list(e.map(one,Z))
    json.dump(R,open(f"jr1b_{BK.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1);A=['FULL','SEQ','OPEN','OPENL','FWD','TWO']
    for z in R:print(z['id'][:22],'|',z['G'][0][:28],'|',' '.join(f"{a}{int(X.ok(cl(z[a]['a']),z['G']))}[{cl(z[a]['a'])[:22]}]" for a in A),'| đứt',[(c['i'],c['v'][:18],c['gold'][:18],int(c['has'])) for c in z['TWO']['cuts']],'D',z['D'],'hoán vị',z['perm'])
    for a in A:print(a,'khoá',sum(X.ok(z[a]['a'],z['G']) for z in R),'nới',sum(X.ok(cl(z[a]['a']),z['G']) for z in R),'độ sâu',round(sum(z[a]['depth'] for z in R)/len(R),2),'token vào',sum(z[a]['tin'] for z in R)//len(R))
    K=[c for z in R for c in z['TWO']['cuts']];print('chỗ đứt',len(K),'gợi ý chứa vàng',sum(c['has'] for c in K),'| đọc lại trúng FWD',sum(U.same(c['v'],c['gold']) for z in R for c in z['FWD']['cuts']),'/',sum(len(z['FWD']['cuts']) for z in R),'TWO',sum(U.same(c['v'],c['gold']) for c in K),'/',len(K),'| câu có R=1',sum(z['R'] for z in R),'câu có D_i khác 0',sum(any(z['D']) for z in R))
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
