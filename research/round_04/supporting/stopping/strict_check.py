"""Kiểm kết quả thước chặt: khớp nửa này đo nửa kia, mốc đơn giản, tính ngưỡng triển khai chọn trên nửa khớp. python3 strict_check.py"""
import math,random
from est import V,VI,ALL,newton,key
from multiprocessing import Pool
HV={'0–140':'0_140','140–256':'140_256'}
FE={'M0':lambda x:x['F']['M0'],'+số vòng':lambda x:x['F']['G'][:2],'+vòng 1 hay sau':lambda x:[x['loc'],float(x['t']>0)],'+số vòng, độ giống':lambda x:x['F']['G'][:3],'G đủ':lambda x:x['F']['G']}
def cur(g,X,n,hits='chunk'):   # tính thẳng: với mỗi r, hạ ngưỡng từ cao xuống tới khi giữ đủ r% chunk trúng (hoà lấy cả nhóm)
    Y=sorted(((g[key(x)],x['det']) for x in X),reverse=True);H=sum(d for _,d in Y);out=[];c=h=0;i=0;tg=[math.ceil(r/100*H) for r in range(90,100)];k=0
    while i<len(Y) and k<10:
        j=i
        while j<len(Y) and Y[j][0]==Y[i][0]:h+=Y[j][1];j+=1
        c=j;i=j
        while k<10 and h>=tg[k]:out.append(c/n);k+=1
    return out
def job(a):
    te,f=a;tr=[x for x in ALL if x['h']!=HV[te]];X=[x for x in ALL if x['h']==HV[te]];m=newton([FE[f](x) for x in tr],[x['det'] for x in tr]);return {key(x):m(FE[f](x)) for x in ALL}
if __name__=='__main__':
    J=[(h,f) for h in HV for f in FE]
    with Pool(8) as p:R=dict(zip(J,p.map(job,J)))
    for h in HV:
        ids=sorted({x['id'] for x in ALL if x['h']==HV[h]});B={i:[x for v in VI[i] for x in v] for i in ids};n={i:len(VI[i]) for i in ids};X=lambda I:[x for i in I for x in B[i]];N=lambda I:sum(n[i] for i in I);r=random.Random(0);S=[r.choices(ids,k=len(ids)) for _ in range(120)]
        g0=R[h,'M0'];G={f:R[h,f] for f in FE};G['cắt sau vòng 6']={k:v*(1 if k[1]<6 else 1e-6) for k,v in g0.items()};G['ORACLE miss']={key(x):g0[key(x)]*(1 if x['miss'] else 1e-6) for x in ALL}
        c0=cur(g0,X(ids),N(ids));b0=[sum(cur(g0,X(s),N(s))) for s in S];print(f'\nđo {h}: nền {sum(c0)/10:.2f} chunk/vòng')
        for f,g in G.items():
            c=cur(g,X(ids),N(ids));z=sorted(100*(sum(cur(g,X(s),N(s)))/b-1) for s,b in zip(S,b0));tr=[x for x in ALL if x['h']!=HV[h]];y=sorted((g[key(x)] for x in tr if x['det']),reverse=True);th=y[math.ceil(.95*len(y))-1];T=X(ids);rd=sum(g[key(x)]>=th for x in T);D=[x for x in T if x['det']]
            print(f'  {f:20s} {100*(sum(c)/sum(c0)-1):+6.1f}% [{z[3]:+.1f};{z[-4]:+.1f}] | giữ 90/95/97/99%: {c[0]:.2f} {c[5]:.2f} {c[7]:.2f} {c[9]:.2f} | ngưỡng nửa kia (95%): {rd/N(ids):.2f} chunk/vòng, giữ {100*sum(g[key(x)]>=th for x in D)/len(D):.1f}%, mất hẳn: {len({x["id"] for x in D if g[key(x)]<th})} câu')
