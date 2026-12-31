"""Chỉ CPU. Cổng từ vựng: bỏ lượt đọc khi tỉ lệ từ của truy vấn có trong chunk < ngưỡng.
(1) E2 14K: mất bao nhiêu bằng chứng (mọi loại / đoạn vàng). (2) Tài liệu dài: chunk lạ lấy từ 112K của CÂU KHÁC, đo tỉ lệ bị bỏ.
Chunk lạ ngẫu nhiên có thể dễ hơn nhiễu thật nên (2) là ước lượng lạc quan."""
from common import *
import random
src=open('cost.py').read();exec(re.search(r"STOP=.*",src)[0])
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
ck=lambda c:chunks(c,lambda s:len(s)/3.75,4096);ws=lambda t:set(norm(t).split())
def ov(q,W):
    r=[w for w in ws(q)-STOP if len(w)>3];return sum(w in W for w in r)/len(r) if r else 1.0
R=random.Random(0);B=json.load(open('data_2wiki_800.json'));F=[ws(k) for r in R.sample(B,20) for k in ck(r['context'])];print('chunk lạ',len(F),'từ 20 tài liệu 112K')
D=[];Q=[]
for e in E:
    K=ck(CT[e['id']]);W=[ws(k) for k in K];GP={p.strip() for p in e['gp']}
    for r in e['A']['rounds']:
        Q.append((e['id'],r['q']))
        for i,t in enumerate(r['raw']):
            un=bool(re.match(r'\W*unknown\W*$',t.strip(),re.I));g=set() if un else paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i])&GP;D.append((ov(r['q'],W[i]),not un,bool(g),(e['id'],i,frozenset(g)),e['id']))
allg={(d[3][0],x) for d in D for x in d[3][2]}
print('n lượt',len(D),'| có trích',sum(d[1] for d in D),'| trích đoạn vàng',sum(d[2] for d in D),'| đoạn vàng riêng biệt',len(allg))
S=R.sample(Q,min(150,len(Q)))
for th in(.01,.26,.34,.51,.67):
    cut=[d for d in D if d[0]<th];keep={(d[3][0],x) for d in D if d[0]>=th for x in d[3][2]};f=sum(ov(q,w)<th for _,q in S for w in F)/len(S)/len(F)
    print(f'ngưỡng {th:.2f}: 14K bỏ {100*len(cut)/len(D):.0f}% lượt | mất lượt trích vàng {sum(d[2] for d in cut)}/{sum(d[2] for d in D)}, đoạn vàng mất hẳn {len(allg-keep)}/{len(allg)} | chunk lạ 112K bị bỏ {100*f:.0f}%')
