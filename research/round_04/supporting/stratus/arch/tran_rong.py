"""Nới họ luật: mọi tổ hợp 0-3 điều kiện từ chối, mọi thứ tự kiểm; ngưỡng/giảm giá/phí tự do; sàn, xả, thứ tự hai phép; nhập hàng có thể cùng lúc có tối thiểu, trần, chặn giá.
Prior: đều theo từng phần cấu trúc rồi đều theo tham số. Vẫn là ORACLE về từ vựng điều kiện. python3 arch/tran_rong.py N"""
import sys,itertools,random,collections,json,os
import tran as T
from tran import *
def stat(p,a,st,q):
    for c,m in p:
        if c=='inactive' and not a or c=='limit' and q>=m or c=='het' and st<q:return dict(inactive='inactive',limit='limit',het='backorder')[c]
    return 'ok'
def tot(p,pr,q):
    Th,pc,ph,FE,FT=p;t=pr*q;t=t*(100-pc)//100 if q>=Th else t;return t+FE if ph and t<FT else t
def shop2(p,a,pr,st,q):
    u=stat(p[0],a,st,q);return(u,tot(p[1],pr,q) if u=='ok' else 0)
def rep2(p,a,c,m,st):
    san,xa,od,K,CL,cp=p
    if not a:return None
    v=c*(100+m)//100;f=lambda v:max(v,c+K) if san else v;g=lambda v:v*(100-cp)//100 if xa and st>CL else v
    return f(g(v)) if od==0 else g(f(v))
def reo2(p,a,c,st,rp):
    lo,cap,cx=p
    if not a or st>=rp or(cx and c>cx):return None
    q=2*rp-st;q=max(q,lo) if lo else q;return min(q,cap) if cap else q
def post2(D):
    P={};O=list(D['shop'].items());A=[]
    for n in range(4):
        for c in itertools.permutations(['inactive','limit','het'],n):
            for m in(range(1,14) if 'limit' in c else(0,)):
                p=tuple((x,m) for x in c)
                if all(stat(p,a,st,q)==u for (a,pr,st,q),(u,t) in O):A.append((p,1/4/len(list(itertools.permutations(range(3),n)))/(13 if 'limit' in c else 1)))
    B=[];ok=[(pr,q,t) for (a,pr,st,q),(u,t) in O if u=='ok']
    for Th in range(1,14):
        for pc in range(1,51):
            if all(tot((Th,pc,0,0,0),pr,q)==t for pr,q,t in ok):B.append((Th,pc,0,0,(0,0),1/650/2))
            lo,hi,fe=1,1000,None
            for pr,q,t in ok:
                z=tot((Th,pc,0,0,0),pr,q);d=t-z
                if d==0:hi=min(hi,z)
                elif 1<=d<100 and fe in(None,d):fe=d;lo=max(lo,z+1)
                else:lo=1e9;break
                if lo>hi:break
            if lo<=hi:B.append((Th,pc,1,fe,(lo,hi),1/650/2*(hi-lo+1)/1000*(1 if fe is None else 1/99)))
    P['shop']=(A,B);O=[(k,v) for k,v in D['repricer'].items() if k[0]];R=[]
    for san,xa,od in((0,0,0),(1,0,0),(0,1,0),(1,1,0),(1,1,1)):
        for CL in(range(0,121,1) if xa else(0,)):
            for cp in(range(1,61) if xa else(1,)):
                if not san:
                    if all(rep2((0,xa,0,0,CL,cp),*k)==v for k,v in O):R.append(((0,xa,0,(0,0),CL,cp),1/5/(7260 if xa else 1)))
                    continue
                lo,hi=0,200
                for k,v in O:       # nghiệm K là một khoảng vì giá đơn điệu theo K
                    c=k[1];f=lambda K:rep2((1,xa,od,K,CL,cp),*k)
                    if f(lo)>v or f(hi)<v:lo=1;hi=0;break
                    a,b=lo,hi
                    while a<b:
                        m=(a+b)//2
                        if f(m)>=v:b=m
                        else:a=m+1
                    if f(a)!=v:lo=1;hi=0;break
                    l2=a;a,b=l2,hi
                    while a<b:
                        m=(a+b+1)//2
                        if f(m)<=v:a=m
                        else:b=m-1
                    lo,hi=l2,a
                if lo<=hi:R.append(((1,xa,od,(lo,hi),CL,cp),1/5/(7260 if xa else 1)*(hi-lo+1)/201))
    P['repricer']=R;O=list(D['reorder'].items());Q=[]
    for lo in range(0,61):
        for cap in range(0,81):
            if lo and cap and lo>cap:continue
            for cx in(0,1):
                l,h=20,300
                for (a,c,st,rp),v in O:
                    if not a or st>=rp:
                        if v is not None:l=999;break
                        continue
                    z=reo2((lo,cap,0),a,c,st,rp)
                    if v is None:
                        if not cx:l=999;break
                        h=min(h,c-1)
                    elif v!=z:l=999;break
                    else:l=max(l,c)
                if l<=h:Q.append(((lo,cap,(l,h) if cx else 0),1/8/(60 if lo else 1)/(80 if cap else 1)*((h-l+1)/281 if cx else 1)))
    P['reorder']=Q;return P
def draw2(P,r):
    c=lambda L,w=lambda x:x[-1]:r.choices(L,[w(x) for x in L])[0];A,B=P['shop'];a=c(A)[0];b=c(B);R=c(P['repricer'])[0];Q=c(P['reorder'])[0]
    return dict(shop=(a,(b[0],b[1],b[2],b[3] if b[3] is not None else r.randint(1,99),r.randint(*b[4]))),repricer=(R[0],R[1],R[2],r.randint(*R[3]),R[4],R[5]),reorder=(Q[0],Q[1],r.randint(*Q[2]) if Q[2] else 0))
T.shop,T.rep,T.reo,T.draw=shop2,rep2,reo2,draw2
def one2(a):
    s,j=a;h=E.nw(M.rules(s)[0],s);v=E.nw(M.rules(s)[0],11000+j);cur,rt=fl(v['st']),fl(v['rt']);D=rows(v['s0'],v['E'],rows(h['s0'],h['E']));Q=post2(D);assert all(len(x) for x in(*Q['shop'],Q['repricer'],Q['reorder'])),a
    R,nz=T.decide(Q,v);return dict(seed=s,v=j,can=H(cur,rt),nz=nz,sz=[len(Q['shop'][0]),len(Q['shop'][1]),len(Q['repricer']),len(Q['reorder'])])|{k:H(x,rt) for k,x in R.items()}
if __name__=='__main__':
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:R=list(ex.map(one2,[(s,j) for s in range(1400,1412) for j in range(20)],chunksize=4))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tran_rong.jsonl'),'w').write('\n'.join(map(json.dumps,R)))
    S=sorted({r['seed'] for r in R});rg=random.Random(0);BS=[rg.choices(S,k=len(S)) for _ in range(1000)];g=collections.defaultdict(list)
    for r in R:g[r['seed']].append(r)
    for k in('nhat_tri','mode','bayes'):
        f=lambda ss:100*(1-sum(r[k] for s in ss for r in g[s])/sum(r['can'] for s in ss for r in g[s]));v=sorted(map(f,BS));print(f"họ nới rộng {k:10s} gỡ {f(S):.1f} [{v[25]:.1f};{v[974]:.1f}] | khôi phục đúng hoàn toàn",sum(r[k]==0 for r in R),'/',len(R))
    print('số R(0) khả dĩ: trung vị',sorted(r['nz'] for r in R)[120],'| còn 1:',sum(r['nz']==1 for r in R));print('cỡ tập cơ chế trung vị (từ chối, tổng tiền, giá, nhập):',[sorted(r['sz'][i] for r in R)[120] for i in range(4)])
    print('theo cơ chế (nhat_tri / bayes):',{s:[round(100*(1-sum(r[k] for r in g[s])/sum(r['can'] for r in g[s])),1) for k in('nhat_tri','bayes')] for s in S})
