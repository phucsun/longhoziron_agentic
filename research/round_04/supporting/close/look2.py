"""Cùng ĐÚNG 5 đoạn: link (bù BM25) so BM25, bằng mã thật trong loop.py. E2/B1 lúc trả lời; MuSiQue DIAG tĩnh (mảnh = câu bằng chứng ngắn của chặng, không phải cả đoạn)."""
import re,random
from common_log import *
from frontier import txt
from math import comb
def p2(u,v):m=u+v;return min(1,2*sum(comb(m,k) for k in range(max(u,v),m+1))/2**m) if m else 1
for f in('e2.jsonl','e2s.jsonl'):
    T=traj(f);a=[]
    for i,x in T.items():
        S=set().union(set(),*[r['led'] for r in x['R']]);miss=GO[i]-S
        if miss:a.append([miss<=set(L.look(IX[i],x['q'],txt(x['R']),S,k)) for k in('link','bm25')])
    u=sum(p and not q for p,q in a);v=sum(q and not p for p,q in a);print(f,len(a),'link',sum(p for p,_ in a),'bm25',sum(q for _,q in a),f'chỉ link {u}, chỉ bm25 {v}, p={p2(u,v):.3f}')
D=json.load(open(H+'/../parser_pilot/data/musique16k_diag.json'));B=[]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=set();tx=''
    for k,h in enumerate(r['hops']):
        j=num.index(h['doc'])
        if k and j not in S:B.append((r['id'],len(r['hops']),k,*[j in L.look(ix,r['input'],tx,S,m) for m in('link','bm25')]))
        S.add(j);tx+=' '+(h.get('text') or '')+' '+h['a']
n=len(B);u=sum(b[3] and not b[4] for b in B);v=sum(b[4] and not b[3] for b in B);ids=sorted({b[0] for b in B});R=random.Random(0);by={i:[b for b in B if b[0]==i] for i in ids}
z=sorted((lambda Z:100*(sum(b[3] for b in Z)-sum(b[4] for b in Z))/len(Z))([b for i in R.choices(ids,k=len(ids)) for b in by[i]]) for _ in range(2000))
print(f'MuSiQue diag {n} bước/{len(ids)} câu: link {100*sum(b[3] for b in B)/n:.0f}% bm25 {100*sum(b[4] for b in B)/n:.0f}% | chênh {100*(u-v)/n:+.1f} [{z[50]:+.1f};{z[-51]:+.1f}] (bootstrap theo câu); chỉ link {u}, chỉ bm25 {v}')
for k in(1,2,3):Z=[b for b in B if b[2]==k];print('  sau chặng',k,len(Z),'link',f'{100*sum(b[3] for b in Z)/len(Z):.0f}%','bm25',f'{100*sum(b[4] for b in Z)/len(Z):.0f}%')
