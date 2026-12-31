"""Bản sửa: belief có điều kiện, dùng cho DỪNG. python3 repair.py FILE [FILE_HUAN_LUYEN]. Mọi đặc trưng có sẵn lúc chạy.
M0: chỉ điểm BM25 (quên hẳn). MA: + lịch sử không điều kiện. MB: + lịch sử có cổng (chỉ tính phần truy vấn cũ giống truy vấn hiện tại).
Đo: số chunk/vòng để giữ được r% số vòng trúng (ngưỡng quét trên xác suất ngoài mẫu), và diện tích trung bình r∈[90;99]."""
import sys,json,random,math
from collections import defaultdict
import carry2 as K, why_lib as W
from carry_fit import logit
A=K.idx(json.load(open(sys.argv[1]))['CH']);TR=K.idx(json.load(open(sys.argv[2]))['CH']) if len(sys.argv)>2 else None;k='loc'
def dac(X):
    rn=defaultdict(int);T={(x['id'],x['t'],x['c']):x for x in X}
    for x in X: rn[x['id'],x['t']]+=x['non']
    for x in X:
        g=0.;h=0.;i,t=x['id'],x['t'];mx=0
        for z in x['cu']:
            s=K.jac(W.tk(z['q']),W.tk(x['q']));mx=max(mx,s)
            if z['non']: h+=s
            else: g+=s
        last=t>0 and rn[i,t-1]==0
        x['fA']=[x[k],min(x['sil'],3)/3,min(x['hist'],3)/3];x['fB']=[x[k],min(g,2),min(h,2)];x['fC']=[x[k],min(g,2),min(h,2),float(last)];x['f0']=[x[k]]
dac(A);TR and dac(TR)
ids=sorted({x['id'] for x in A});random.Random(0).shuffle(ids);fo={i:j%5 for j,i in enumerate(ids)};pr={}
TEN={'f0':'M0 chỉ BM25','fA':'MA + lịch sử không điều kiện','fB':'MB + lịch sử có cổng độ giống','fC':'MC = MB + "vòng trước không có tin"'}
for f in TEN:
    for q in range(5):
        tr=TR or [x for x in A if fo[x['id']]!=q];w=logit([x[f] for x in tr],[x['det'] for x in tr],it=600)
        if q==0: print(f'{TEN[f]:40s} hệ số',[round(a,2) for a in w])
        for x in A:
            if fo[x['id']]==q: pr[f,id(x)]=K.P(w,x[f])
V=defaultdict(list)
for x in A:V[x['id'],x['t']].append(x)
def duong(I,f):   # I: danh sách câu (có lặp) -> chunk/vòng để giữ r%
    P=[];n=h=0
    for i in I:
        for v in VI[i]: n+=1;b=max([pr[f,id(x)] for x in v if x['det']],default=None);h+=b is not None;P.append((v,b))
    B=sorted((b for _,b in P if b is not None),reverse=True);C=sorted((pr[f,id(x)] for v,_ in P for x in v),reverse=True);import bisect
    neg=[-c for c in C];o=[]
    for r in range(90,100): th=B[math.ceil(r/100*h)-1];o.append(bisect.bisect_right(neg,-th)/n)
    return o
VI=defaultdict(list)
for (i,t),v in V.items(): VI[i].append(v)
b0=duong(ids,'f0');print(f'{len(V)} vòng. chunk/vòng để giữ 90/95/97/99% vòng trúng:');r=random.Random(0);S=[r.choices(ids,k=len(ids)) for _ in range(400)];Z0=[duong(s,'f0') for s in S]
for f in TEN:
    c=duong(ids,f);d=sorted(sum(a)/sum(b)-1 for a,b in zip([duong(s,f) for s in S],Z0)) if f!='f0' else [0]*400;print(f'  {TEN[f]:40s}',[round(c[j],2) for j in(0,5,7,9)],f'| TB 90–99%: {sum(c)/10:.3f}, chênh so M0 {100*(sum(c)/sum(b0)-1):+.1f}% [{100*d[10]:+.1f};{100*d[-10]:+.1f}]')
t1={q for q in V if q[1]>0}
y=[x['det'] for x in A if x['t']>0]
for f in TEN: print(f'  AUC vòng ≥2 {TEN[f]:40s} {K.auc([pr[f,id(x)] for x in A if x["t"]>0],y):.3f}')
