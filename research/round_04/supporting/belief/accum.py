"""Đúng một thay đổi (Codex lượt 42): cộng điểm tra cứu cũ, giảm theo độ giống truy vấn liên tiếp. Thăm dò trên 0–140. python3 accum.py FILE [TRAIN]
E_t = J_t·(E_{t-1} + điểm_{t-1} căn giữa trong vòng). M0a: M0 khớp lại; M1: + E."""
import sys,io,contextlib,random
with contextlib.redirect_stdout(io.StringIO()): import filt as Fm
from carry_fit import logit
from collections import defaultdict
R=Fm.R;K=Fm.K;k='loc'
def dac(X):
    s=defaultdict(list)
    for x in X: s[x['id'],x['t']].append(x[k])
    for x in sorted(X,key=lambda x:x['t']): z=x['pre'];x['E']=0. if z is None else x['J']*(z['E']+z[k]-sum(s[z['id'],z['t']])/len(s[z['id'],z['t']]))
dac(R.A);R.TR and dac(R.TR)
for f,g in(('a0',lambda x:[x[k]]),('a1',lambda x:[x[k],x['E']])):
    for q in range(5):
        tr=R.TR or [x for x in R.A if R.fo[x['id']]!=q];w=logit([g(x) for x in tr],[x['det'] for x in tr],it=1200)
        for x in R.A:
            if R.fo[x['id']]==q:R.pr[f,id(x)]=K.P(w,g(x))
    if q==4: print(f,'hệ số',[round(a,2) for a in w])
a,b,c=Fm.thutu('a1','a0');print('thứ tự vòng ≥2: %.3f so %.3f, chênh %+.3f [%+.3f;%+.3f]'%(a,b,*c))
r=random.Random(0);S=[r.choices(R.ids,k=len(R.ids)) for _ in range(300)];g=lambda I:100*(sum(R.duong(I,'a1'))/sum(R.duong(I,'a0'))-1);z=sorted(map(g,S));print('chunk/vòng 90–99%% so M0: %+.1f%% [%+.1f;%+.1f]'%(g(R.ids),z[7],z[-8]))
