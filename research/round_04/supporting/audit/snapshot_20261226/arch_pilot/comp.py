"""Chỉ CPU, trace E2 nhánh A. (1) A và F có bổ trợ không. (2) Đổi truy vấn có làm agent đọc trích được đoạn vàng mà truy vấn trước bỏ sót không.
(3) oracle ăn may: mô phỏng nhiều chiến lược GIỐNG HỆT nhau."""
from common import *
import random
from collections import Counter
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
n=len(E);print('n',n)
for a,b in(('A','F'),('F','G'),('F','GF')):
    x=[(bool(e[a]['sub_em']),bool(e[b]['sub_em'])) for e in E];print(a,b,'| cả hai',x.count((1,1)),'| chỉ',a,x.count((1,0)),'| chỉ',b,x.count((0,1)),'| không',x.count((0,0)))
c=Counter()
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);GP={p.strip() for p in e['gp']}
    for g in GP:
        i=next((i for i,k in enumerate(K) if g in k),None)
        if i is None: c['không định vị']+=1;continue
        h=[];un=[];dr=[]
        for r in e['A']['rounds']:
            t=r['raw'][i];u=bool(re.match(r'\W*unknown',t,re.I));ps=set() if u else paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i]);h.append(g in ps);un.append(u);dr.append(g in ps and bool(re.search('[uU]nknown',t)))
        c['đoạn vàng']+=1
        f=next((k for k,x in enumerate(h) if x),None)
        c['trích ngay truy vấn 1']+=f==0;c['chỉ trích từ truy vấn 2+']+=f is not None and f>0;c['không bao giờ']+=f is None
        if f is None: c['  trong đó chỉ có 1 truy vấn']+=len(h)==1;c['  trong đó mọi lần đều im lặng']+=all(un)
        # đã trích ở lượt trước rồi mất ở lượt sau (đổi truy vấn cũng làm hỏng)
        c['trích nhưng luôn bị xoá do unknown']+=any(h) and all(d for x,d in zip(h,dr) if x)
print(dict(c))
R=random.Random(0)
print('mô phỏng: K chiến lược giống hệt nhau, độ đúng TB 0,78; câu dao động có p~Beta')
for a,b,nm in((.78*20,.22*20,'nhiễu cao'),(.78*1,.22*1,'nhiễu vừa'),(.78*.15,.22*.15,'gần tất định')):
    N=20000;ps=[R.betavariate(a,b) for _ in range(N)]
    for K in(3,5):
        nv=xs=0
        for p in ps:
            u=[[R.random()<p for _ in range(4)] for _ in range(K)];nv+=max(z[0] for z in u);j=max(range(K),key=lambda j:(sum(u[j][:2]),R.random()));xs+=sum(u[j][2:])/2
        print(' ',nm,'K',K,f'| một lần: {sum(ps)/N:.3f} | oracle ngây thơ: {nv/N:.3f} | oracle chọn trên nửa seed, chấm trên nửa kia: {xs/N:.3f}')
