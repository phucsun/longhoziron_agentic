"""Phản ví dụ Codex 48: chỉ buộc giữ 90–99% chunk trúng từ vòng 2; chi phí (a) mọi vòng, (b) chỉ các vòng ≥2. Khớp nửa kia."""
import math
from est import ALL,newton,key
fs={'M0':lambda x:[x['loc']],'3 tín hiệu':lambda x:x['F']['G'][:3]}
for te in('0_140','140_256'):
    tr=[x for x in ALL if x['h']!=te];T=[x for x in ALL if x['h']==te];o={}
    for n,f in fs.items():
        m=newton([f(x) for x in tr],[x['det'] for x in tr]);g=[(m(f(x)),x) for x in T];b=sorted((p for p,x in g if x['det'] and x['t']>0),reverse=True);th=[b[math.ceil(r/100*len(b))-1] for r in range(90,100)];o[n]=[sum(sum(p>=h and x['t']>=k for p,x in g) for h in th) for k in(0,1)]
    d=[x for x in T if x['det']];print(te,f'chunk trúng ở vòng đầu {sum(x["t"]==0 for x in d)}/{len(d)} | ba tín hiệu so M0: mọi chi phí {100*(o["3 tín hiệu"][0]/o["M0"][0]-1):+.1f}%, chỉ chi phí vòng ≥2 {100*(o["3 tín hiệu"][1]/o["M0"][1]-1):+.1f}%')
