"""Nhất trí CHÍNH XÁC trên toàn tập cơ chế (không lấy mẫu): chạy R(0), mỗi lần gọi bên ghi hỏi xem MỌI cơ chế khớp nhật ký có cho cùng đầu ra; khác -> TOP lan truyền (đúng, có thể bảo thủ).
Rồi rút từng dạng luật thật khỏi họ rộng: phát hiện được (tập rỗng) hay nhất trí sai? python3 arch/chinhxac.py N"""
import sys,os,json,collections,random
import tran as T0
SHOP,REP,REO=T0.shop,T0.rep,T0.reo
import tran_rong as W
SH2,RE2,RO2=T0.shop,T0.rep,T0.reo
def goc(D):
    # tran_rong thay hàm toàn cục của tran khi import; post() cần hàm gốc
    T0.shop,T0.rep,T0.reo=SHOP,REP,REO
    try:return T0.post(D)
    finally:T0.shop,T0.rep,T0.reo=SH2,RE2,RO2
from tran import *
class Q:
    def __init__(s,f):s.f,s.c=f,{}
    def get(s,k,d=None):
        if k not in s.c:v=s.f(k);s.c[k]=next(iter(v)) if len(v)==1 else TOP
        return s.c[k]
def tots(z,ph,fe,box,F):
    if not ph:return{z}
    lo,hi=box;return({z+x for x in((fe,) if fe is not None else F)} if z<hi else set())|({z} if z>=lo else set())
def hep(P):
    def sh(k):
        o=set()
        for (S,T,pc,Mx,fe,box),_ in P['shop']:
            u,z=SHOP((S-{'phi'},T,pc,Mx,0,0),*k);o|={(u,t) for t in(tots(z,'phi' in S,fe,box,(5,39)) if u=='ok' else{0})}
        return o
    return dict(shop=Q(sh),repricer=Q(lambda k:{REP((R,K,CL,cp),*k) for (R,b,CL,cp),_ in P['repricer'] for K in b}),reorder=Q(lambda k:{REO(p,*k) for p,_ in P['reorder']}))
def rong(P,D,bo=None):
    A,B=P['shop'];R=P['repricer'];O=P['reorder']
    if bo in('inactive','limit','het'):A=[x for x in A if all(c!=bo for c,_ in x[0])]
    if bo=='phi':B=[b for b in B if not b[2]]
    if bo=='san':R=[r for r in R if not r[0][0]]
    if bo=='xa':R=[r for r in R if not r[0][1]]
    if bo in('lo','tran','dat'):i=('lo','tran','dat').index(bo);O=[o for o in O if not o[0][i]]
    def sh(k):
        a,pr,st,q=k;u={W.stat(p,a,st,q) for p,_ in A}
        if len(u)>1:return{1,2}
        u=next(iter(u));return{(u,0)} if u!='ok' else{('ok',t) for b in B for t in tots(W.tot((b[0],b[1],0,0,0),pr,q),b[2],b[3],b[4],(1,99))}
    return dict(shop=Q(sh) if A and B else D['shop'],repricer=Q(lambda k:{W.rep2((r[0],r[1],r[2],K,r[4],r[5]),*k) for r,_ in R for K in r[3]}) if R else D['repricer'],reorder=Q(lambda k:{W.reo2((o[0],o[1],c),*k) for o,_ in O for c in(o[2] or(0,))}) if O else D['reorder']),bool(A and B and R and O)
def cham(v,D):
    f=fl(sim(v['s0'],v['E'],None,D=D));cur,rt=fl(v['st']),fl(v['rt']);top=[k for k,x in f.items() if x==TOP];o={k:(cur.get(k,N) if x==TOP else x) for k,x in f.items()}
    # phiếu nhập có thể tồn tại: TOP ở po, giữ nguyên hiện trạng
    K=set(cur)|set(rt)|set(o);g=lambda d,k:d.get(k,N);return dict(con=sum(g(o,k)!=g(rt,k) for k in K),top=len(top),sai=sum(g(o,k)!=g(cur,k) and g(o,k)!=g(rt,k) for k in K),pha=sum(g(cur,k)==g(rt,k)!=g(o,k) for k in K),can=H(cur,rt))
def one(a):
    s,j,V0=a;h=E.nw(M.rules(s)[0],s);v=E.nw(M.rules(s)[0],V0+j);D=rows(v['s0'],v['E'],rows(h['s0'],h['E']));PW=W.post2(D);r=dict(seed=s,v=j,b=V0,hep=cham(v,hep(goc(D))),rong=cham(v,rong(PW,D)[0]),bo={})
    for x in M.rules(s)[1]:
        q,ok=rong(PW,D,x);r['bo'][x]=cham(v,q)|dict(con_nghiem=int(ok))
    return r
if __name__=='__main__':
    J=[(s,j,V0) for b,V0 in((1100,8000),(1300,10000),(1400,11000)) for s in range(b,b+12) for j in range(20)]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:R=list(ex.map(one,J,chunksize=6))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'chinhxac.jsonl'),'w').write('\n'.join(map(json.dumps,R)))
    def bang(L,f):
        S=sorted({r['seed'] for r in L});g=collections.defaultdict(list)
        for r in L:g[r['seed']].append(r)
        q=lambda ss:100*(1-sum(f(r)['con'] for s in ss for r in g[s])/sum(f(r)['can'] for s in ss for r in g[s]));rg=random.Random(0);v=sorted(q(rg.choices(S,k=len(S))) for _ in range(1000));return f'{q(S):.1f} [{v[25]:.1f};{v[974]:.1f}]'
    for nm,b in(('EXEC-15',8000),('EXEC-23',10000),('EXEC-26',11000)):
        L=[r for r in R if r['b']==b]
        for c in('hep','rong'):print(nm,'đúng họ' if c=='hep' else 'họ rộng','| gỡ có chứng nhận',bang(L,lambda r:r[c]),'| ca xác định trọn (không TOP)',sum(r[c]['top']==0 for r in L),'/ 240 | sửa sai',sum(r[c]['sai'] for r in L),'phá',sum(r[c]['pha'] for r in L))
    print('RÚT MỘT DẠNG LUẬT THẬT khỏi họ rộng (720 ca x các dạng)')
    for x in('inactive','limit','het','phi','san','xa','lo','tran','dat'):
        L=[r for r in R if x in r['bo']];a=[r for r in L if r['bo'][x]['con_nghiem']];b=[r for r in L if not r['bo'][x]['con_nghiem']]
        print(f"{x:9s} ca {len(L)} | tập rỗng, phát hiện được {len(b)} | còn nghiệm {len(a)}, trong đó có ô sửa sai {sum(r['bo'][x]['sai']>0 for r in a)} ca, {sum(r['bo'][x]['sai'] for r in a)} ô, phá {sum(r['bo'][x]['pha'] for r in a)} | gỡ khi rỗng",bang(b,lambda r:r['bo'][x]) if b else '-')
