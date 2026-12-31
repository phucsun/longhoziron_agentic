"""Truy vấn theo từng đáp án con riêng lẻ, xoay vòng (không ghép câu hỏi). Không gọi LLM. 5 đoạn.
MuSiQue diag: đáp án con vàng nhưng xoay vòng từ cũ tới mới (bất lợi) / mới tới cũ; thêm nhiễu 1 đáp án sai lấy từ câu khác. Rồi quỹ đạo thật E2/B1."""
from name_gap import *
from run import norm
def rr(Q,ix,S,n=5):
    R=[[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and j not in S] for s in map(ix,Q)];o=[]
    while len(o)<n:
        k=len(o)
        for r in R:
            c=next((j for j in r if j not in o),None)
            if c is not None and len(o)<n:o.append(c)
        if len(o)==k:break
    return o
def fillup(o,g,n=5):return (o+[j for j in g if j not in o])[:n]
if __name__=='__main__':
    D=json.load(open('../parser_pilot/data/musique16k_diag.json'));B=[];rn=random.Random(1)
    for r in D:
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=[];A=[]
        for k,h in enumerate(r['hops']):
            j=num.index(int(h['doc']))
            if k and j not in S:
                sn=set(S);g=bm(ix,r['input']+' '+' '.join(A),sn);z=rn.choice(rn.choice(D)['hops'])['a'];ti=lambda Q:rr(Q,ix,sn)
                B.append((r['id'],k,j in g,j in ti(A[::-1]),j in ti(A),j in ti([z]+A),j in fillup(ti(A[::-1])[:3],g),j in fillup(ti([z]+A)[:3],g),j in bm(ix,' '.join(A),sn)))
            S.append(j);A.append(h['a'])
    for i,m in enumerate(['chung','từng đáp án, mới→cũ','từng đáp án, cũ→mới','từng đáp án + 1 nhiễu đứng đầu','3 riêng + 2 chung','3 riêng (có nhiễu) + 2 chung','gộp mọi đáp án, bỏ câu hỏi']):print(f'{m:34s}',f'{100*sum(b[2+i] for b in B)/len(B):.0f}%',*(f'{k}: {100*sum(b[2+i] for b in B if b[1]==k)/sum(b[1]==k for b in B):.0f}%' for k in(1,2,3)))
    ids=sorted({b[0] for b in B});by={i:[b for b in B if b[0]==i] for i in ids};R=random.Random(0)
    for c,m in((3,'từng đáp án'),(6,'3+2'),(7,'3 nhiễu+2')):z=sorted((lambda Z:100*sum(b[c]-b[2] for b in Z)/len(Z))([b for i in R.choices(ids,k=100) for b in by[i]]) for _ in range(2000));print(m,'− chung [%+.1f;%+.1f]'%(z[50],z[-51]))
    sys.path.insert(0,'../close');from common_log import traj,IX,GO
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);c={};n=0
        for i,t in T.items():
            if t['st']!='answered':continue
            S=set().union(*[x['led'] for x in t['R']]);mi=GO[i]-S;A=list(dict.fromkeys(str(d.get('answer') or '')[:120] for x in t['R'] for d in x['found'].values() if d.get('answer')))
            if not mi:continue
            n+=1;ix=IX[i];g=bm(ix,t['q']+' '+' '.join(A),S);p=[t['pred']] if len(t['pred'].split())<=12 else [];V_={'chung':g,'từng đáp án':fillup(rr(A[::-1],ix,S),g),'đáp án cuối trước':fillup(rr(p+A[::-1],ix,S),g),'3 riêng+2 chung':fillup(rr(p+A[::-1],ix,S)[:3],g)}
            for k,J in V_.items():c[k]=c.get(k,0)+(mi<=set(J))
        print(f,'thiếu',n,c)
