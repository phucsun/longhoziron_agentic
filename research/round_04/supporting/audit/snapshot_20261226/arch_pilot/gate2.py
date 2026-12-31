"""Chỉ CPU. Tài liệu dài mô phỏng: chunk của câu + 24 chunk lạ (112K, câu khác). So cùng SỐ LƯỢT ĐỌC trung bình:
cổng từ vựng (số chunk thay đổi theo truy vấn) / BM25 top-k cố định / BM25 ngưỡng điểm tương đối. Đích: đoạn vàng mà E2 từng trích đúng ở truy vấn đó.
Có hiệu chỉnh: chọn ngưỡng trên nửa câu để mất <= 5% lượt trích vàng, đo ở nửa kia. Lạc quan: chunk lạ ngẫu nhiên, truy vấn sinh ở 14K."""
from common import *
import io,contextlib,math,random
from collections import Counter
with contextlib.redirect_stdout(io.StringIO()): exec(open('gate.py').read().split("D=[];Q=[]")[0].split('"""',2)[2].replace('from common import *',''))
R=random.Random(1);FT=[Counter(norm(k).split()) for r in R.sample(B,24) for k in ck(r['context'])];X=[]
for e in E:
    K=ck(CT[e['id']]);T=[Counter(norm(k).split()) for k in K];GP={p.strip() for p in e['gp']};T=T+R.sample(FT,24);N=len(T);df=Counter(w for t in T for w in t);L=sum(sum(t.values()) for t in T)/N
    for r in e['A']['rounds']:
        g={i for i,t in enumerate(r['raw']) if not re.match(r'\W*unknown\W*$',t.strip(),re.I) and paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i])&GP}
        S=[sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in ws(r['q']) if t[w]) for t in T];m=max(S) or 1;rk={i:n for n,i in enumerate(sorted(range(N),key=lambda i:-S[i]))}
        X.append((e['id'],N,g,[ov(r['q'],t) for t in T],[s/m for s in S],[-rk[i] for i in range(N)]))
print(len(X),'truy vấn, TB',f'{sum(x[1] for x in X)/len(X):.0f} chunk; cặp vàng',sum(len(x[2]) for x in X))
def ev(Y,j,th): return sum(sum(s>=th for s in x[j]) for x in Y)/sum(x[1] for x in Y),sum(sum(x[j][i]>=th for i in x[2]) for x in Y)/max(1,sum(len(x[2]) for x in Y))
G={'cổng từ vựng':(3,[i/20 for i in range(1,21)]),'BM25 ngưỡng tương đối':(4,[i/20 for i in range(1,21)]),'BM25 top-k':(5,[-k for k in range(0,20)])}
for nm,(j,ths) in G.items(): print(nm,' '.join(f'{100*a:.0f}%→{100*b:.0f}' for a,b in (ev(X,j,t) for t in ths[:14])),'(đọc→giữ)')
ids=sorted({x[0] for x in X})
for a in(.05,.02):
    print('hiệu chỉnh để mất <=',a)
    for nm,(j,ths) in G.items():
        z=[]
        for s in range(40):
            h=set(random.Random(s).sample(ids,len(ids)//2));c=[x for x in X if x[0] in h];t=[x for x in X if x[0] not in h];ok=[(ev(c,j,th)[0],th) for th in ths if ev(c,j,th)[1]>=1-a]
            z.append(ev(t,j,min(ok)[1]) if ok else (1,1))
        print('  ',nm,f'đọc {100*sum(x for x,_ in z)/40:.0f}% | giữ TB {100*sum(y for _,y in z)/40:.1f}%, tệ nhất {100*min(y for _,y in z):.1f}%')
