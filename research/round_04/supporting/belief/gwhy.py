"""Vì sao AUC cao mà không tiết kiệm? Cấp vòng (vòng ≥2): tỉ lệ vòng vô ích loại được khi giữ 90/95/97/99% vòng trúng, và các vòng trúng nằm ở đuôi."""
import sys,math
import gstop as G,carry2 as K
from carry_fit import logit
a,b=(G.nap(f'obs_{x}.json') for x in('0_140','140_256'))
for ten,TR,TE in(('đo 140–256',a,b),('đo 0–140',b,a)):
    print('\n##',ten)
    for f in('M0 chỉ điểm sau sổ','+ số vòng','G đủ (thêm có tin vòng trước, điểm max)'):
        A=[x for v in TR.values() for x in v];w=logit([x['f'][f] for x in A],[x['det'] for x in A],it=1500)
        R=[(max(K.P(w,x['f'][f]) for x in v),any(x['det'] for x in v),q,v) for q,v in TE.items() if q[1]>0];y=sorted((p for p,h,*_ in R if h),reverse=True);n=[p for p,h,*_ in R if not h]
        print(f'  {f:42s} AUC {K.auc([p for p,*_ in R],[int(h) for _,h,*_ in R]):.3f} | {len(y)} trúng, {len(n)} vô ích | loại được',{r:f'{100*sum(p<y[math.ceil(r/100*len(y))-1] for p in n)/len(n):.0f}%' for r in(90,95,97,99)})
        for p,h,q,v in sorted((z for z in R if z[1]),key=lambda z:z[0])[:4]: print('      đuôi',q,'P=%.3f'%p,'đã đủ bằng chứng' if not v[0]['miss'] else 'còn thiếu','điểm max %.2f, giống %.2f'%(max(x['loc'] for x in v),v[0]['s']),'|',v[0]['q'][:70])
