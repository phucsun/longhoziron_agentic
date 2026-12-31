"""Bản 2 (sau Codex lượt 39). python3 carry2.py FILE [FILE_HUAN_LUYEN]
Bayes: tiên nghiệm P(y|bm) khớp trên y; độ nhạy P(det|y=1,bm); quan sát cũ là {im lặng, có tin}, likelihood ratio P(o_s|y_t=1,bm_s)/P(o_s|y_t=0,bm_s), y_t là đích ở vòng HIỆN TẠI, khớp trên dữ liệu.
Điểm = P(y | bm hiện tại, κ·Σ log LR các vòng trước) · d(bm). κ chọn trên tập huấn luyện trong {-.5,0,.25,.5,1}: κ=0 là quên hẳn. Biến thể: κ × độ giống truy vấn.
Hai câu hỏi: (1) THỨ TỰ đọc; (2) DỪNG: lịch sử có giúp đoán 'đọc chunk này sẽ có đoạn mới cần' trên MỌI vòng, kể cả vòng đã đủ bằng chứng."""
import json,sys,random,math
from collections import defaultdict
from carry_fit import logit
A=json.load(open(sys.argv[1]))['CH'];TR=json.load(open(sys.argv[2]))['CH'] if len(sys.argv)>2 else None
SO='bm'                       # 'bm' = sổ thô, 'loc' = sổ đúng theo thứ lead nhận
sg=lambda s:1/(1+math.exp(-max(-30,min(30,s))));lo=lambda p:math.log(p/(1-p));cl=lambda p:min(max(p,1e-4),1-1e-4)
def idx(X):
    T={(x['id'],x['t'],x['c']):x for x in X}
    for x in X: x['cu']=[T[x['id'],s,x['c']] for s in range(x['t'])];x['w']=set(x['q'].lower().split())
    return X
def jac(a,b): return len(a&b)/max(1,len(a|b))
def fit(tr,k):
    M=[x for x in tr if x['miss']];m={}
    lg=lambda X,y:logit([[x[k]] for x in X],[y(x) for x in X])
    m['y']=lg(M,lambda x:x['y']);m['d']=lg([x for x in M if x['y']],lambda x:x['det']);Q=[(x['y'],z) for x in M for z in x['cu']]   # cặp (đích HIỆN TẠI, quan sát cũ): LR nói thẳng về mục tiêu hiện tại
    m['n1']=lg([z for y,z in Q if y],lambda x:x['non']);m['n0']=lg([z for y,z in Q if not y],lambda x:x['non'])
    m['kap']={g:min((-.5,0,.25,.5,1),key=lambda ka:(round(tb([x for x in M if x['t']>0],lambda x:bay(m,x,k,ka,g)),6),abs(ka))) for g in(0,1)}
    f=lambda x:[x[k],min(x['sil'],3)/3,min(x['hist'],3)/3,min(x['t'],5)/5]
    m['s0']=logit([[x[k]] for x in tr],[x['det'] for x in tr]);m['s1']=logit([f(x) for x in tr],[x['det'] for x in tr]);m['f']=f;return m
P=lambda w,x:cl(sg(w[0]+sum(a*b for a,b in zip(w[1:],x))))
def bay(m,x,k,ka,giong):
    o=lo(P(m['y'],[x[k]]))
    for z in x['cu']:
        a,b=P(m['n1'],[z[k]]),P(m['n0'],[z[k]]);r=math.log(a/b) if z['non'] else math.log((1-a)/(1-b));o+=ka*(jac(x['w'],z['w']) if giong else 1)*r
    return sg(o)*P(m['d'],[x[k]])
def first(v,s,y='det'): 
    S=[(s(x),x[y]) for x in v];b=max(a for a,q in S if q);e=[q for a,q in S if a==b];return sum(a>b for a,_ in S)+(len(e)+1)/(sum(e)+1)
def grp(X,y='det'):
    R=defaultdict(list)
    for x in X: R[x['id'],x['t']].append(x)
    return {k:v for k,v in R.items() if any(x[y] for x in v)}
def tb(X,s): R=grp(X);return sum(first(v,s) for v in R.values())/len(R)
def boot(d,B=3000):   # d: câu -> list
    K=list(d);r=random.Random(0);f=lambda I:(lambda z:sum(z)/len(z))([a for i in I for a in d[i]]);b=sorted(f(r.choices(K,k=len(K))) for _ in range(B));return f(K),b[B//40],b[-B//40]
def auc(p,y):
    o=sorted(zip(p,y));r=0;i=0;n1=sum(y);n0=len(y)-n1
    while i<len(o):
        j=i
        while j<len(o) and o[j][0]==o[i][0]: j+=1
        r+=sum(q for _,q in o[i:j])*(i+j+1)/2;i=j
    return (r-n1*(n1+1)/2)/(n1*n0)
def main():
    idx(A);TR and idx(TR);ids=sorted({x['id'] for x in A});random.Random(0).shuffle(ids);fo={i:k%5 for k,i in enumerate(ids)};OUT={}
    for k in('bm','loc'):
        m1=fit(TR,k) if TR else None;Ms=[m1 or fit([x for x in A if fo[x['id']]!=f],k) for f in range(5)];mo=lambda x:Ms[fo[x['id']]]
        pol={'quên lịch sử':lambda x:x[k],'Bayes, κ học được':lambda x:bay(mo(x),x,k,mo(x)['kap'][0],0),'Bayes, κ học được × độ giống truy vấn':lambda x:bay(mo(x),x,k,mo(x)['kap'][1],1),'Bayes, κ=1 (giữ nguyên)':lambda x:bay(mo(x),x,k,1,0),'không sổ':lambda x:x['tho'],'im lặng xếp cuối':lambda x:(x['sil']==0,x[k])}
        L=[x for x in A if x['t']>0 and x['miss']]
        for y in('det','y'):
            R=grp(L,y);print(f'\n## sổ={k} | thứ tự đọc, đích={y}: {len(R)} vòng, {len({i for i,_ in R})} câu | κ học được theo fold',[tuple(m['kap'].values()) for m in Ms[:1 if TR else 5]])
            b={q:first(v,pol['quên lịch sử'],y) for q,v in R.items()}
            for n,s in pol.items():
                d=defaultdict(list);z=0
                for q,v in R.items(): a=first(v,s,y);z+=a;d[q[0]].append(a-b[q])
                c=boot(d);OUT[k,y,n]=c;print(f'  {n:42s} {z/len(R):.3f} | chênh %+.3f [%+.3f;%+.3f]'%c)
        # dừng: mọi vòng
        p0={id(x):P(mo(x)['s0'],[x[k]]) for x in A};p1={id(x):P(mo(x)['s1'],mo(x)['f'](x)) for x in A};G=defaultdict(list)
        for x in A: G[x['id']].append(x)
        def dA(I): X=[x for i in I for x in G[i]];y=[x['det'] for x in X];return auc([p1[id(x)] for x in X],y)-auc([p0[id(x)] for x in X],y),auc([p0[id(x)] for x in X],y)
        r=random.Random(0);K=list(G);B=sorted(dA(r.choices(K,k=len(K)))[0] for _ in range(400));a=dA(K);OUT[k,'auc']=(a[0],B[10],B[-10]);print(f'  DỪNG, mọi vòng ({len({(x['id'],x['t']) for x in A})} vòng): AUC chỉ bm {a[1]:.3f}; thêm lịch sử %+.3f [%+.3f;%+.3f]'%OUT[k,'auc'])
        V=defaultdict(list)
        for x in A: V[x['id'],x['t']].append(x)
        def fr(sel):
            d=defaultdict(lambda:[0,0,0])
            for q,v in V.items(): s=sel(v);e=d[q[0]];e[0]+=len(s);e[1]+=any(x['det'] for x in s);e[2]+=any(x['det'] for x in v)
            return d
        T=lambda D:tuple(sum(e[j] for e in D) for j in range(3));top=lambda n:lambda v:sorted(v,key=lambda x:-x[k])[:n];ng=lambda p,t:lambda v:[x for x in v if p[id(x)]>=t]
        for n,s in [(f'cố định {i}',top(i)) for i in(1,2,3)]+[(f'ngưỡng {t}',ng(p0,t)) for t in(.3,.2,.1,.05)]+[(f'ngưỡng {t} + lịch sử',ng(p1,t)) for t in(.3,.2,.1,.05)]: c,h,t=T(fr(s).values());print(f'    {n:24s} {c/len(V):.2f} chunk/vòng, giữ {100*h/t:.1f}%')
        a,b=fr(top(2)),fr(ng(p0,.1));r=random.Random(0);Z=[]
        def ss(I): x,y=T([b[i] for i in I]),T([a[i] for i in I]);return x[0]/y[0],100*(x[1]/x[2]-y[1]/y[2])
        for _ in range(3000): Z.append(ss(r.choices(K,k=len(K))))
        q=lambda j:(ss(K)[j],sorted(z[j] for z in Z)[75],sorted(z[j] for z in Z)[-75]);OUT[k,'c4']=(q(0),q(1));print('  ngưỡng 0,1 so cố định 2: tỉ lệ chunk %.2f [%.2f;%.2f]'%q(0),'| chênh giữ %+.1f [%+.1f;%+.1f] điểm'%q(1))
    if TR: phan(OUT)
def lab(c,m):   # c=(điểm, dưới, trên) của số chunk (có lịch sử − quên); thứ tự khoá: biên m
    return 'không có lợi đáng kể' if c[1]>-m else 'có lợi' if c[2]<0 and c[0]<=-m else 'chưa kết luận'
def phan(O):
    a=lab(O['loc','det','Bayes, κ học được'],.05);u=O['loc','auc'];b='có lợi' if u[1]>0 and u[0]>=.02 else 'không có lợi đáng kể' if u[2]<.02 else 'chưa kết luận';s=O['loc','det','không sổ'];(r,g)=O['loc','c4']
    print('\nPHÁN QUYẾT (sổ theo thứ lead nhận)\nC1a thứ tự đọc:',a,'\nC1b dừng:',b,'\nC2 im lặng xếp cuối có hại:','giữ' if O['loc','det','im lặng xếp cuối'][1]>0 else 'không giữ','\nC3 sổ dương có lợi:','giữ' if s[1]>0 else 'không giữ','\nC4 ngưỡng 0,1 rẻ hơn cố định 2 mà không kém:','giữ' if r[2]<=.8 and g[1]>=-2 else 'không giữ' if r[1]>.8 or g[2]<-2 else 'chưa kết luận')
if __name__=='__main__': main()
