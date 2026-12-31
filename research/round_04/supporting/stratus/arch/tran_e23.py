"""Trần thông tin cho EXEC-26 (ORACLE ĐẶC QUYỀN: biết đúng họ luật exec15.rules và prior của bộ sinh). Chẩn đoán, không phải phương pháp.
python3 arch/tran.py kiem | chay N BUOC > arch/tran.txt"""
import sys,os,random,itertools,collections,json
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import exec15 as M,exec13 as E,exec8 as X
from concurrent.futures import ProcessPoolExecutor
fl=lambda s:{(t,i,f):v for t in s for i in s[t] for f,v in s[t][i].items()}
N='∅';TOP='⊤'
# ---- hàm từng đơn vị theo tham số
def shop(p,a,pr,st,q):
    S,T,pc,Mx,FE,FT=p
    if 'inactive' in S and not a:return('inactive',0)
    if 'limit' in S and q>=Mx:return('limit',0)
    if 'het' in S and st<q:return('backorder',0)
    t=pr*q;t=t*(100-pc)//100 if q>=T else t
    if 'phi' in S and t<FT:t+=FE
    return('ok',t)
def rep(p,a,c,m,st):
    R,K,CL,cp=p
    if not a:return None
    v=c*(100+m)//100
    if 'xa' in R and st>CL:v=v*(100-cp)//100
    return max(v,c+K) if 'san' in R else v
def reo(p,a,c,st,rp):
    O,lo,cap,cx=p
    if not a or st>=rp or(O=='dat' and c>cx):return None
    q=2*rp-st;return max(q,lo) if O=='lo' else min(q,cap) if O=='tran' else q
def truth(seed):
    r=random.Random(seed*13+5);T,pc=r.randint(3,9),r.choice([5,10,20]);S=r.sample(['het','inactive','limit','phi'],2);R=r.sample(['san','xa'],r.choice([1,1,2]));O=r.choice(['lo','tran','dat']);Mx,FE,FT=r.randint(9,12),r.randrange(5,40),r.randrange(80,400);K,CL,cp=r.randrange(8,60),r.randrange(40,81),r.choice([10,20,30]);lo,cap,cx=r.randrange(12,30),r.randrange(18,45),r.randrange(150,260)
    return dict(shop=(frozenset(S),T,pc,Mx,FE,FT),repricer=(frozenset(R),K,CL,cp),reorder=(O,lo,cap,cx))
# ---- quan sát
def rows(s0,EE,D=None,upto=None):
    s=X.copy.deepcopy(s0);D=D or dict(shop={},repricer={},reorder={})
    for e in EE[:upto]:
        w=e['writer']
        if w=='shop':
            i=e['input'];x=s['item'][i['item']];o={f:v for t,k,f,v in e['writes'] if t=='ord'};D[w][x['active'],x['price'],x['stock'],i['qty']]=(o['status'],o['total'])
        elif w in('repricer','reorder'):
            W=collections.defaultdict(dict)
            for t,k,f,v in e['writes']:
                if t=='item':W[k][f]=v
            for k,x in s['item'].items():
                c=s['cat'][x['cat']]
                if w=='repricer':D[w][x['active'],x['cost'],c['margin'],x['stock']]=W[k].get('price',x['price']) if x['active'] else None
                else:D[w][x['active'],x['cost'],x['stock'],c['reorder_point']]=W[k]['stock']-x['stock'] if k in W else None
        X.put(s,e['writes'])
    return D
SS=[frozenset(c) for c in itertools.combinations(['het','inactive','limit','phi'],2)]
def post(D):
    """hậu nghiệm chính xác: danh sách (tham số hoặc hộp, trọng số)"""
    P=dict(shop=[],repricer=[],reorder=[]);O=sorted(D['shop'].items(),key=str)
    for S in SS:
        for T in range(3,10):
            for pc in(5,10,20):
                for Mx in(range(9,13) if 'limit' in S else(9,)):
                    lo,hi,fe,ok=80,399,None,1
                    for (a,pr,st,q),(u,t) in O:
                        z=shop((S-{'phi'},T,pc,Mx,0,0),a,pr,st,q)
                        if z[0]!=u:ok=0;break
                        if u!='ok':
                            if t!=0:ok=0;break
                            continue
                        d=t-z[1]
                        if 'phi' not in S:
                            if d:ok=0;break
                        elif d==0:hi=min(hi,z[1])           # t>=FT
                        elif 5<=d<40 and fe in(None,d):fe=d;lo=max(lo,z[1]+1)
                        else:ok=0;break
                    if not ok or lo>hi:continue
                    w=1/len(SS)/21/(4 if 'limit' in S else 1)
                    if 'phi' in S:w*=(hi-lo+1)/320*(1 if fe is None else 1/35)
                    P['shop'].append(((S,T,pc,Mx,fe,(lo,hi)),w))
    O=list(D['repricer'].items())
    O=[(k,v) for k,v in O if k[0]]
    for R in(frozenset(['san']),frozenset(['xa']),frozenset(['san','xa'])):
        for CL in(range(40,81) if 'xa' in R else(40,)):
            for cp in((10,20,30) if 'xa' in R else(10,)):
                lo,hi,ok=8,59,1
                for (a,c,m,st),v in O:
                    b=rep((R-{'san'},0,CL,cp),a,c,m,st)
                    if 'san' not in R:
                        if b!=v:ok=0;break
                    elif v==b:hi=min(hi,b-c)
                    elif v>b:lo,hi=max(lo,v-c),min(hi,v-c)
                    else:ok=0;break
                    if lo>hi and 'san' in R:ok=0;break
                if ok:P['repricer'].append(((R,(lo,hi) if 'san' in R else(8,8),CL,cp),1/3*((hi-lo+1)/52 if 'san' in R else 1)/(123 if 'xa' in R else 1)))
    O=list(D['reorder'].items())
    for o,rg in(('lo',range(12,30)),('tran',range(18,45)),('dat',range(150,260))):
        for z in rg:
            p=(o,z,z,z)
            if all(reo(p,*k)==v for k,v in O):P['reorder'].append((p,1/3/len(rg)))
    return P
def draw(P,r):
    c=lambda L:r.choices([x for x,_ in L],[w for _,w in L])[0];S,T,pc,Mx,fe,(a,b)=c(P['shop']);R,(k0,k1),CL,cp=c(P['repricer'])
    return dict(shop=(S,T,pc,Mx,fe if fe is not None else r.randrange(5,40),r.randint(a,b)),repricer=(R,r.randint(k0,k1),CL,cp),reorder=c(P['reorder']))
def sim(s0,EE,h,skip=1,t=None,D=None):
    """chạy lại. h=tham số; hoặc D=bảng tra (hàm bất kỳ): đầu vào chưa thấy -> TOP. skip: bỏ ghi của agent"""
    s=X.copy.deepcopy(s0)
    def call(w,f,k):
        if TOP in k:return TOP
        return D[w].get(k,TOP) if D is not None else f(h[w],*k)
    for e in EE:
        w=e['writer'];i=e['input']
        if w=='agent' and skip:continue
        if w in('user','agent'):s[i['table']][i['id']][i['field']]=i['value']
        elif w=='shop':
            x=s['item'][i['item']];o=call(w,shop,(x['active'],x['price'],x['stock'],i['qty']))
            u,tt=o if o!=TOP else(TOP,TOP);s['ord'][i['order']]=dict(item=i['item'],qty=i['qty'],total=tt,status=u)
            if u==TOP:x['stock']=TOP
            elif u=='ok':x['stock']-=i['qty']
        elif w=='repricer':
            for x in s['item'].values():
                o=call(w,rep,(x['active'],x['cost'],s['cat'][x['cat']]['margin'],x['stock']))
                if o is not None:x['price']=o
        else:
            for k,x in s['item'].items():
                o=call(w,reo,(x['active'],x['cost'],x['stock'],s['cat'][x['cat']]['reorder_point']))
                if o==TOP:s['po'][f"P{e['id']}-{k}"]=dict(item=TOP,qty=TOP);x['stock']=TOP
                elif o is not None:s['po'][f"P{e['id']}-{k}"]=dict(item=k,qty=o);x['stock']+=o
    return s
def H(a,b):return sum(a.get(k,N)!=b.get(k,N) for k in set(a)|set(b))
def decide(P,v,n=200,seed=0):
    """các luật quyết định trên hậu nghiệm; trả về các bản sửa và mẫu"""
    r=random.Random(seed);cur=fl(v['st']);C=collections.Counter()
    for _ in range(n):C[tuple(sorted(fl(sim(v['s0'],v['E'],draw(P,r))).items()))]+=1
    Z=[(dict(z),c) for z,c in C.items()];K=set(cur).union(*[set(z) for z,_ in Z]);bayes={};uni={}
    for k in K:
        q=collections.Counter()
        for z,c in Z:q[z.get(k,N)]+=c
        b,m=max(q.items(),key=lambda x:x[1]);bayes[k]=b;uni[k]=b if m==n else cur.get(k,N)
    cl=lambda d:{k:x for k,x in d.items() if x!=N}
    return dict(bayes=cl(bayes),nhat_tri=cl(uni),mode=max(Z,key=lambda x:x[1])[0]),len(Z)
def one(a):
    s,j=a;P=M.rules(s)[0];h=E.nw(P,s);v=E.nw(P,10000+j);T=truth(s);cur,rt=fl(v['st']),fl(v['rt']);out=dict(seed=s,v=j,can=H(cur,rt))
    D0=rows(h['s0'],h['E']);D1=rows(v['s0'],v['E'],{w:dict(x) for w,x in D0.items()})
    # quan sát thêm sau lỗi: bù ngay ba ô agent rồi để hệ chạy 30 sự kiện mới (không can thiệp gì khác)
    z=X.copy.deepcopy(v['st']);ag=[e for e in v['E'] if e['writer']=='agent']
    for e in ag:
        i=e['input'];b=v['s0'][i['table']][i['id']][i['field']]
        for q in v['E']:
            if q['writer']=='user' and (q['input']['table'],q['input']['id'],q['input']['field'])==(i['table'],i['id'],i['field']):b=q['input']['value']
        z[i['table']][i['id']][i['field']]=b
    F=[dict(e,id=e['id']+500,input={**e['input'],**({'order':'R'+str(500+e['id'])} if 'order' in e['input'] else {})}) for e in E.nw(P,99000+j)['E'][:30] if e['writer']!='agent'];z0=X.copy.deepcopy(z)
    for e in F:e['writes']=[list(q) for q in P[e['writer']](z,e)];X.put(z,e['writes'])
    D2=rows(z0,F,{w:dict(x) for w,x in D1.items()})
    # trần trên của quan sát: chính các đầu vào phản thực (agent KHÔNG ghi) được trả lời
    big=dict(D0)
    LB={}
    for nm,D in(('chi_lich_su',D0),('nhat_ky',D1),('+30 su kien',D2)):
        Q=post(D);ins=all(any(shop((x[0],x[1],x[2],x[3],x[4] if x[4] is not None else T['shop'][4],T['shop'][5]),*k)==shop(T['shop'],*k) for x,_ in Q['shop']) for k in D['shop']) and bool(Q['repricer']) and bool(Q['reorder']);assert ins
        R,nz=decide(Q,v);out[nm]={k:H(x,rt) for k,x in R.items()}|dict(pha=sum(cur.get(k,N)==rt.get(k,N)!=R['bayes'].get(k,N) for k in set(cur)|set(rt)|set(R['bayes'])),nz=nz,vs=[len(Q[w]) for w in Q])
        f=fl(sim(v['s0'],v['E'],None,D=D));f={k:(cur.get(k,N) if x==TOP else x) for k,x in f.items()}
        # ô ngoài f nhưng có ở cur: phiếu nhập/đơn mà phản thực chắc chắn không sinh ra
        out[nm]['tra_bang']=H({k:x for k,x in f.items() if x!=N},rt)
    return out
def kiem(a):
    s,j=a;P=M.rules(s)[0];v=E.nw(P,10000+j);T=truth(s);return H(fl(sim(v['s0'],v['E'],T,skip=0)),fl(v['st']))+H(fl(sim(v['s0'],v['E'],T)),fl(v['rt']))
if __name__=='__main__':
    SE=[(s,j) for s in range(1300,1300+12) for j in range(20)]
    if sys.argv[1]=='kiem':print('lệch giữa mô hình tham số và luật gốc:',sum(map(kiem,SE)));sys.exit()
    with ProcessPoolExecutor(int(sys.argv[2])) as ex:R=list(ex.map(one,SE[::int(sys.argv[3])],chunksize=4))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tran_e23.jsonl'),'w').write('\n'.join(map(json.dumps,R)))
    S=sorted({r['seed'] for r in R});rg=random.Random(0);BS=[rg.choices(S,k=len(S)) for _ in range(1000)];g=collections.defaultdict(list)
    for r in R:g[r['seed']].append(r)
    for nm in('chi_lich_su','nhat_ky','+30 su kien'):
        for k in('tra_bang','nhat_tri','mode','bayes'):
            f=lambda ss:100*(1-sum(r[nm][k] for s in ss for r in g[s])/sum(r['can'] for s in ss for r in g[s]));v=sorted(map(f,BS));print(f"{nm:14s}{k:10s} gỡ {f(S):.1f} [{v[25]:.1f};{v[974]:.1f}]",'| ca khôi phục đúng hoàn toàn',sum(r[nm][k]==0 for r in R),'/',len(R))
        print('   số trạng thái R(0) khả dĩ trung vị',sorted(r[nm]['nz'] for r in R)[len(R)//2],'| ca chỉ còn 1:',sum(r[nm]['nz']==1 for r in R),'| phá ô đúng (bayes)',sum(r[nm]['pha'] for r in R))
