import sys;sys.argv=['x','obs_0_140.json']
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import repair as R
from why_lib import tk
H=[x for x in R.A if x['det'] and x['t']>0];rk=lambda f:{id(x):sum(R.pr[f,id(y)]>R.pr[f,id(x)] for y in R.A) for x in R.A if x['det']}
a,b=rk('f0'),rk('fB');D=sorted(H,key=lambda x:b[id(x)]-a[id(x)])
import json
def show(x): p=[z['q'][:75] for z in x['cu']][-2:];print(f"  {x['id']} t{x['t']} c{x['c']} bm {x['loc']:.2f} im {x['fB'][1]:.2f} tin {x['fB'][2]:.2f} hạng {a[id(x)]}→{b[id(x)]} | trước: {p} | nay: {x['q'][:90]}")
print('G3: làm hỏng (tụt hạng nhiều nhất)');[show(x) for x in D[-12:]]
print('G2: ca KHÔNG trúng được đẩy xuống đúng, nhiều nhất');N=[x for x in R.A if not x['det'] and x['t']>0];rr=lambda f:{id(x):R.pr[f,id(x)] for x in N};p0,p1=rr('f0'),rr('fB')
for x in sorted(N,key=lambda x:p1[id(x)]-p0[id(x)])[:10]: print(f"  {x['id']} t{x['t']} c{x['c']} bm {x['loc']:.2f} p {p0[id(x)]:.2f}→{p1[id(x)]:.2f} im {x['fB'][1]:.2f} tin {x['fB'][2]:.2f} thiếu={x['miss']} | nay: {x['q'][:80]}")
def tb(L,n): print(n,len(L),{k:round(sum(f(x) for x in L)/len(L),2) for k,f in dict(bm=lambda x:x['loc'],im=lambda x:x['fB'][1],tin=lambda x:x['fB'][2],vong=lambda x:x['t'],co_tin_truoc=lambda x:x['hist']>0).items()})
tb(H,'trúng vòng≥2');tb([x for x in H if x['hist']>0],'  trúng, chunk từng có tin');tb([x for x in H if not x['hist']],'  trúng, chunk luôn im lặng');tb([x for x in N if x['loc']>.6],'không trúng nhưng bm>0,6')
for nm,f in(('chunk từng có tin',lambda x:x['hist']>0),('chunk luôn im lặng',lambda x:not x['hist'])):
    for lo,hi in((.8,1.01),(.5,.8),(0,.5)):
        v=[x for x in R.A if x['t']>0 and f(x) and lo<=x['loc']<hi];w=[x for x in v if x['miss']];print(f'  {nm}, điểm {lo}-{hi}: P(trúng) {sum(x["det"] for x in v)/max(1,len(v)):.2f} n={len(v)}; chỉ vòng còn thiếu {sum(x["det"] for x in w)/max(1,len(w)):.2f} n={len(w)}')
