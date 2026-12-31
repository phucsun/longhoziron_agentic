"""H1–H5 và belief vị trí, đo lại bằng thước chặt (giữ 90–99% CHUNK trúng), kiểm chéo 5 phần theo câu, 256 câu. Thăm dò."""
import random,math
from est import V,VI,ALL,IDS,FO,newton,gbdt,key
from strict_check import cur
from multiprocessing import Pool
f3=lambda x:x['F']['G'][:3]
FE={'M0':lambda x:x['F']['M0'],'R3 = điểm, số vòng, độ giống':f3,'G':lambda x:x['F']['G'],'HET':lambda x:x['F']['HET'],'VT chỉ lịch sử của chunk (im lặng, có tin)':lambda x:[x['loc'],min(x['sil'],3)/3,min(x['hist'],3)/3],'R3 + lịch sử của chunk':lambda x:f3(x)+[min(x['sil'],3)/3,min(x['hist'],3)/3]}
def job(a):
    f,mo,ch,di,fr,sd=a;o={};r=random.Random(sd)
    for q in range(5 if ch=='cv' else 1):
        te=[x for x in ALL if ch!='cv' or FO[x['id']]==q];tr=te if ch!='cv' else [x for x in ALL if FO[x['id']]!=q]
        if fr<1:I=sorted({x['id'] for x in tr});I=set(r.sample(I,int(fr*len(I))));tr=[x for x in tr if x['id'] in I]
        m=(newton if mo=='logit' else gbdt)([FE[f](x) for x in tr],[x[di] for x in tr])
        for x in te:o[key(x)]=m(FE[f](x))
    return o
if __name__=='__main__':
    J=[(f,'logit',c,'det',1,0) for f in FE for c in('cv','trong')]+[(f,'gbdt',c,'det',1,0) for f in('G','HET') for c in('cv','trong')]+[('G','logit','cv','miss',1,0)]+[(f,'logit','cv','det',fr,s) for f in('M0','G') for fr in(.15,.3,.6) for s in range(4)]
    with Pool(9) as p:R=dict(zip(J,p.map(job,J,chunksize=1)))
    B={i:[x for v in VI[i] for x in v] for i in IDS};X=lambda I:[x for i in I for x in B[i]];N=lambda I:sum(len(VI[i]) for i in I);A=lambda g,I=IDS:sum(cur(g,X(I),N(I)));r=random.Random(0);S=[r.choices(IDS,k=len(IDS)) for _ in range(100)];b=R['M0','logit','cv','det',1,0];b0=[A(b,s) for s in S]
    def so(g,h=None):z=[A(g,s) for s in S];y=b0 if h is None else [A(h,s) for s in S];d=sorted(100*(p/q-1) for p,q in zip(z,y));return '%+.1f%% [%+.1f;%+.1f]'%(100*(A(g)/A(b if h is None else h)-1),d[2],d[-3])
    for k in J:
        if k[4]==1 and k[3]=='det' and k!=('M0','logit','cv','det',1,0):print(f'{k[0]:44s}{k[1]:6s}{k[2]:6s}',so(R[k]))
    m=R['G','logit','cv','miss',1,0];print('đích "còn thiếu" × điểm M0 (H5)               ',so({k:b[k]*v for k,v in m.items()}))
    for fr in(.15,.3,.6):print(f'học trên {int(fr*205)} câu: G so M0 cùng cỡ',' '.join('%+.1f%%'%(100*(A(R['G','logit','cv','det',fr,s])/A(R['M0','logit','cv','det',fr,s])-1)) for s in range(4)))
    print('belief vị trí thêm gì ngoài R3?',so(R['R3 + lịch sử của chunk','logit','cv','det',1,0],R['R3 = điểm, số vòng, độ giống','logit','cv','det',1,0]))
    cut={k:v*(1 if k[1]<6 else 1e-6) for k,v in b.items()};print('R3 so với "cắt sau vòng 6"',so(R['R3 = điểm, số vòng, độ giống','logit','cv','det',1,0],cut))
