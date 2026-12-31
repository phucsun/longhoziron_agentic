"""Bỏ lần lượt từng câu trên đúng đại lượng của gstop: mức giảm có do vài câu quyết định không? python3 gjack.py obs_140_256.json obs_0_140.json"""
import gstop as G,carry2 as K
from collections import defaultdict
from carry_fit import logit
a,b=(G.nap(f'obs_{x}.json') for x in('0_140','140_256'))
print('det mà không miss:',sum(x['det'] and not x['miss'] for V in(a,b) for v in V.values() for x in v))
for ten,TR,TE in(('đo 140–256',a,b),('đo 0–140',b,a)):
    G.I2=defaultdict(list)
    for (i,_),v in TE.items():G.I2[i].append(v)
    A=[x for v in TR.values() for x in v];pr={}
    for f in('M0 chỉ điểm sau sổ','+ số vòng','G đủ (thêm có tin vòng trước, điểm max)'):
        w=logit([x['f'][f] for x in A],[x['det'] for x in A],it=1500);pr[f]={id(x):K.P(w,x['f'][f]) for v in TE.values() for x in v}
    z=pr['M0 chỉ điểm sau sổ'];g={id(x):z[id(x)]*(1 if v[0]['miss'] else 1e-6) for v in TE.values() for x in v};pr['ORACLE đã đủ']=g;I=list(G.I2)
    for f in list(pr)[1:]:
        d=lambda J:100*(G.duong(J,pr[f])/G.duong(J,z)-1);J=sorted((d([i for i in I if i!=j]),j) for j in I)
        print(ten,f'{f:42s} {d(I):+.1f}% | bỏ 1 câu: từ {J[0][0]:+.1f}% ({J[0][1]}) đến {J[-1][0]:+.1f}% ({J[-1][1]})')
