"""Còn tìm được không (khả năng phục hồi), và nó có đổi theo tín hiệu quan sát được ngoài số vòng hụt liên tiếp không? Chỉ câu còn thiếu đoạn vàng (nhãn vàng để chẩn đoán) và mọi câu.
Đích: từ vòng t trở đi (theo quỹ đạo thật) lead còn nhận thêm đoạn vàng mới. Kiểm chéo 5 phần theo câu."""
import json,random
from est import newton,tk,jac,V,E,RO,FO
O=RO;D=[]
for i,o in O.items():
    led=set();dry=0;G=set(o['g']);sq=[]
    for t,r in enumerate(o['R']):
        n=set(r['led'])-led;q=tk(r['q']);s=max([jac(q,x) for x in sq],default=0);sq.append(q);led|=n;dry=0 if n else dry+1
        if t+1<len(o['R']):
            m=max(x['loc'] for x in V[i,t]);later=set().union(*[set(x['led']) for x in o['R'][t+1:]]);D.append(dict(id=i,y=int(bool((later&G)-led)),miss=int(not G<=led),dry=min(dry,5)/5,t=min(t,10)/10,s=s,m=m,nl=min(len(led),8)/8,nf=min(r['nfound'],3)/3))
def auc(p,y):P=[a for a,b in zip(p,y) if b];N=[a for a,b in zip(p,y) if not b];return sum((a>b)+.5*(a==b) for a in P for b in N)/len(P)/len(N)
SETS={'số hụt liên tiếp':['dry'],'số vòng':['t'],'hụt + vòng':['dry','t'],'+ độ giống, điểm max, cỡ sổ, số finding':['dry','t','s','m','nl','nf']}
for nm,X in(('mọi trạng thái lead đã hỏi tiếp',D),('chỉ trạng thái còn thiếu đoạn vàng',[x for x in D if x['miss']])):
    print(f'\n{nm}: {len(X)} trạng thái, {len({x["id"] for x in X})} câu, tỉ lệ còn nhận đoạn vàng mới {sum(x["y"] for x in X)/len(X):.2f}');P={}
    for k,F in SETS.items():
        p=[0]*len(X)
        for f in range(5):
            m=newton([[x[a] for a in F] for x in X if FO[x['id']]!=f],[x['y'] for x in X if FO[x['id']]!=f])
            for j,x in enumerate(X):
                if FO[x['id']]==f:p[j]=m([x[a] for a in F])
        P[k]=p
    y=[x['y'] for x in X];I=sorted({x['id'] for x in X});W={i:[j for j,x in enumerate(X) if x['id']==i] for i in I};r=random.Random(0);B=[[j for i in r.choices(I,k=len(I)) for j in W[i]] for _ in range(300)]
    for k,p in P.items():
        z=sorted(auc([p[j] for j in b],[y[j] for j in b])-auc([P['hụt + vòng'][j] for j in b],[y[j] for j in b]) for b in B);print(f'  {k:44s} AUC {auc(p,y):.3f} | so "hụt + vòng" {auc(p,y)-auc(P["hụt + vòng"],y):+.3f} [{z[7]:+.3f};{z[-8]:+.3f}]')
    if nm[:3]=='chỉ':
        for d in range(6): Z=[x['y'] for x in X if round(x['dry']*5)==d];print(f'    hụt {d}{"+" if d==5 else ""} vòng: còn nhận thêm {sum(Z)}/{len(Z)}')
