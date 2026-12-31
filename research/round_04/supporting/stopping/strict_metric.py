"""Kết quả cục bộ chính, đo lại bằng thước chặt: giữ r% số CHUNK trúng (mọi đoạn mới), thay vì r% số vòng có ≥1 trúng. Mức 90–99%."""
import json,bisect,math,random
from est import V,VI,IDS,ALL,key
P=json.load(open('est_pred.json'));kk=lambda x:'~'.join(map(str,key(x)))
def du(g,I):
    X=[x for i in I for v in VI[i] for x in v];n=sum(len(VI[i]) for i in I);b=sorted((g[kk(x)] for x in X if x['det']),reverse=True);C=sorted(-g[kk(x)] for x in X);return sum(bisect.bisect_right(C,-b[math.ceil(r/100*len(b))-1]) for r in range(90,100))/10/n
b=P['M0|logit|cv'];Q={'G logit':P['G|logit|cv'],'gộp hết logit':P['HET|logit|cv'],'gộp hết cây':P['HET|gbdt|cv'],'ORACLE miss':{kk(x):b[kk(x)]*(1 if x['miss'] else 1e-6) for x in ALL}}
r=random.Random(0);S=[r.choices(IDS,k=len(IDS)) for _ in range(150)];print('nền %.2f chunk/vòng'%du(b,IDS))
for n,g in Q.items():z=sorted(100*(du(g,s)/du(b,s)-1) for s in S);print(f'{n:16s} %+.1f%% [%+.1f;%+.1f]'%(100*(du(g,IDS)/du(b,IDS)-1),z[3],z[-4]))
