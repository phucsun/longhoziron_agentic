"""Bộ lọc có đổi mục tiêu. python3 filt.py FILE [FILE_HUAN_LUYEN]
p(c) = P0(trúng | điểm hiện tại) · F_t(c).  Sau khi đọc vòng u: F ← F·(1 − δ_o·d(bm_u)), o ∈ {im lặng, có tin}.  Sang vòng kế: F ← s + (1−s)·F.
s = xác suất nhu cầu đổi. LC: s hằng. LS: s = 1 − γ·độ giống truy vấn liền trước. s=1 là quên hẳn, s=0 là mục tiêu đứng yên (không chặn dưới).
Tham số chọn trên tập huấn luyện bằng log-loss. Đo như repair.py."""
import sys,io,contextlib,random,math,itertools,json
with contextlib.redirect_stdout(io.StringIO()): import repair as R
import carry2 as K
from why_lib import tk
from carry_fit import logit
from collections import defaultdict
k='loc'
def chuan(X):
    T={(x['id'],x['t'],x['c']):x for x in X}
    for x in X: x['pre']=T.get((x['id'],x['t']-1,x['c']));x['J']=K.jac(tk(x['pre']['q']),tk(x['q'])) if x['pre'] else 0
def F(X,m,s,ds,di,kieu):   # gán x['F'] theo thứ tự vòng
    for x in sorted(X,key=lambda x:x['t']):
        z=x['pre']
        if z is None: x['F']=1.;continue
        f=z['F']*(1-(di if z['non'] else ds)*z['dd']);q=s if kieu=='LC' else 1-(1-s)*x['J'];x['F']=q+(1-q)*f
def fit(tr,kieu):
    M=[x for x in tr if x['miss'] and x['y']];d=logit([[x[k]] for x in M],[x['det'] for x in M]);p=logit([[x[k]] for x in tr if x['t']==0],[x['det'] for x in tr if x['t']==0])
    for x in tr: x['dd']=K.P(d,[x[k]]);x['p0']=K.P(p,[x[k]])
    best=None
    for s,ds,di in itertools.product((0,.1,.2,.35,.5,.75,1) if kieu!='S0' else (0,),(0,.5,1),(0,.5,1)):
        F(tr,None,s,ds,di,kieu if kieu!='S0' else 'LC');l=-sum(math.log(K.cl(x['p0']*x['F']) if x['det'] else 1-K.cl(x['p0']*x['F'])) for x in tr)/len(tr)
        if best is None or l<best[0]-1e-9: best=(l,s,ds,di)
    return d,p,best
A,TR=R.A,R.TR;chuan(A);TR and chuan(TR);TEN={'S0':'mục tiêu đứng yên (s=0)','LC':'LỌC, s hằng','LS':'LỌC, s theo độ giống truy vấn'}
for f in TEN:
    ps=[]
    for q in range(5):
        te=[x for x in A if R.fo[x['id']]==q];d,p,b=fit(TR or [x for x in A if R.fo[x['id']]!=q],f);ps.append(b[1:])
        for x in te: x['dd']=K.P(d,[x[k]]);x['p0']=K.P(p,[x[k]])
        F(te,None,*b[1:],f if f!='S0' else 'LC')
        for x in te: R.pr[f,id(x)]=x['p0']*x['F']
    print(TEN[f],'(s, δ im lặng, δ có tin):',ps[:1] if TR else ps)
def thutu(f,goc='f0'):   # số chunk tới khi trúng, vòng ≥2 còn thiếu, chênh so gốc
    d=defaultdict(list);a=b=0;RR=K.grp([x for x in A if x['t'] and x['miss']])
    for q,v in RR.items(): u,w=(K.first(v,lambda x:R.pr[h,id(x)]) for h in(f,goc));a+=u;b+=w;d[q[0]].append(u-w)
    return a/len(RR),b/len(RR),K.boot(d,1500)
if __name__=='__main__':
    ids=R.ids;L=[('f0','M0 chỉ BM25'),('fA','lịch sử thô (logistic)'),('fB','lịch sử có cổng (logistic)')]+list(TEN.items());r=random.Random(0);S=[r.choices(ids,k=len(ids)) for _ in range(400)];Z0=[R.duong(s,'f0') for s in S];c0=R.duong(ids,'f0');OUT={}
    print('chunk/vòng để giữ 90/95/97/99% số vòng trúng')
    for f,n in L:
        c=R.duong(ids,f);o=[]
        for lo,hi in((0,10),(0,5),(5,10)): g=lambda a,b:100*(sum(a[lo:hi])/sum(b[lo:hi])-1);z=sorted(g(R.duong(s,f),b) for s,b in zip(S,Z0)) if (lo,hi)==(0,10) else None;o.append((g(c,c0),z[10],z[-10]) if z else (g(c,c0),))
        OUT[f]=o[0];print(f'  {n:34s}',[round(c[j],2) for j in(0,5,7,9)],'| so M0: 90–99%% %+.1f%% [%+.1f;%+.1f]'%o[0],'| 90–94%% %+.1f%%, 95–99%% %+.1f%%'%(o[1][0],o[2][0]),'| AUC vòng ≥2 %.3f'%K.auc([R.pr[f,id(x)] for x in A if x['t']],[x['det'] for x in A if x['t']]))
    # log-loss ghép theo câu: có hơn M0 không
    for f in('fA','fB','LC','LS'):
        d=defaultdict(list);ll=lambda f,x:-math.log(K.cl(R.pr[f,id(x)]) if x['det'] else 1-K.cl(R.pr[f,id(x)]))
        for x in A:
            if x['t']: d[x['id']].append(ll(f,x)-ll('f0',x))
        print('  log-loss vòng ≥2 so M0 (âm là tốt hơn)',f,'%+.4f [%+.4f;%+.4f]'%K.boot(d,1500))
    for f in('S0','LS'): a,b,c=thutu(f);print(f'  thứ tự {TEN[f]:32s} {a:.3f} so quên {b:.3f}: chênh %+.3f [%+.3f;%+.3f]'%c)
    a=R.duong(ids,'LS');b=R.duong(ids,'S0');z=sorted(100*(sum(R.duong(s,'LS'))/sum(R.duong(s,'S0'))-1) for s in S);v=(100*(sum(a)/sum(b)-1),z[10],z[-10]);print('  LS so S0, 90–99%%: %+.1f%% [%+.1f;%+.1f]'%v)
    e=OUT['LS'];print('PHÁN QUYẾT C6:','có lợi' if e[0]<=-5 and e[2]<0 else 'ngang nhau (±5%)' if e[1]>-5 and e[2]<5 else 'có hại' if e[1]>0 else 'chưa kết luận','| C7 (mô tả):','sửa đúng chỗ' if v[2]<0 else 'chưa thấy' )
