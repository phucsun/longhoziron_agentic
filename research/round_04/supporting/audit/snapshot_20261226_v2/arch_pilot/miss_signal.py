"""CPU, thăm dò. Tín hiệu rẻ nào báo trước 'tra cứu top-5 bỏ sót'? Đơn vị: truy vấn E2 mà reader trích được đoạn vàng; dương = có đoạn vàng ngoài top-5.
AUC chỉ so trong E2; CI bootstrap theo câu. NoLiMa (nếu có thư mục) chỉ để xem phân bố, KHÔNG tính AUC gộp (khác tập dữ liệu là nhiễu)."""
import sys;NL=sys.argv[1] if len(sys.argv)>1 else None;sys.argv=['x','e2']
from p7_supp import *
STOP=set('a an the of in on and or is was were are be who whom which what when where why how did does do for to by with from as at it its his her their that this has have had not any'.split())
def feat(q,PT,sc):
    n=len(PT);df=Counter(w for t in PT for w in t);W=[w for w in dict.fromkeys(norm(q).split()) if w not in STOP];idf=lambda w:math.log(1+(n-df[w]+.5)/(df[w]+.5));O=sorted(range(n),key=lambda i:-sc[i]);tot=sum(map(idf,W)) or 1
    return dict(phu=sum(idf(w) for w in W if PT[O[0]][w])/tot,phu5=sum(idf(w) for w in W if any(PT[i][w] for i in O[:5]))/tot,vang=sum(df[w]==0 for w in W)/max(1,len(W)),cach=(sc[O[0]]-sc[O[min(5,n-1)]])/(sc[O[0]] or 1),dai=len(W))
X=[]
for x,d in zip(Q,D):
    PT=[Counter(norm(p).split()) for p in x['ps']]
    for (sc,sp,ev),z in zip(x['R'],d[3]):
        g=set().union(*ev)&x['gp']
        if g: top={x['ps'][i] for i in sorted(range(len(sp)),key=lambda i:-sp[i])[:5]};X.append(dict(id=x['id'],y=bool(g-top),**feat(z['q'],PT,sp)))
def auc(k,s,Y):
    p=[s*r[k] for r in Y if r['y']];n=[s*r[k] for r in Y if not r['y']]
    return sum((a>b)+.5*(a==b) for a in p for b in n)/len(p)/len(n) if p and n else None
ids=sorted({r['id'] for r in X});by={i:[r for r in X if r['id']==i] for i in ids};R=random.Random(0)
print(len(X),'truy vấn; bỏ sót',sum(r['y'] for r in X),'ở',len({r['id'] for r in X if r['y']}),'câu')
for k,s in(('phu',-1),('phu5',-1),('vang',1),('cach',-1),('dai',1)):
    b=sorted(v for _ in range(300) if (v:=auc(k,s,[r for i in R.choices(ids,k=len(ids)) for r in by[i]])) is not None);print(f'{k:5} AUC {auc(k,s,X):.2f} [{b[7]:.2f};{b[-8]:.2f}] | TB khi trúng {sum(r[k] for r in X if not r["y"])/sum(not r["y"] for r in X):.2f} khi sót {sum(r[k] for r in X if r["y"])/max(1,sum(r["y"] for r in X)):.2f}')
if NL:
    w=open(NL+'/b1.txt').read().split();P0=[' '.join(w[i:i+100]) for i in range(0,len(w),100)];PT=[Counter(norm(p).split()) for p in P0];F=[]
    for n in json.load(open(NL+'/needle_set.json')):
        for t in n['tests'].values():
            for q in n['questions'].values(): q=re.sub(r'\{(\d)\}',lambda m:t['input_args'][int(m[1])-1],q);F.append(feat(q,PT,bm(q,PT)))
    print('NoLiMa (luôn sót):',{k:round(sum(f[k] for f in F)/len(F),2) for k in F[0]},'n',len(F))
# giá trị khi dùng: chỉ gọi reader ở những truy vấn có 'cach' thấp nhất; vớt lại được bao nhiêu lượt bỏ sót, so với chọn ngẫu nhiên
O=sorted(X,key=lambda r:r['cach']);n1=sum(r['y'] for r in X)
for f in(.1,.25,.5): m=int(f*len(O));print(f'gọi reader ở {100*f:.0f}% truy vấn có khoảng cách thấp nhất: vớt {sum(r["y"] for r in O[:m])}/{n1} (ngẫu nhiên ~{f*n1:.0f})')
