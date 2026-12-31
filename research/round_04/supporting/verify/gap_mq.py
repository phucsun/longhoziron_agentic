"""Trần của truy hồi NHẮM ĐÚNG mắt xích thiếu trên MuSiQue diag (tập phát triển). Không gọi model.
Tại mỗi chặng k>=1: đã có các chặng trước; đoạn vàng chặng k có nằm trong 5 đoạn không?
ans = câu hỏi + đáp án các chặng trước (truy vấn chung, đang dùng) · gap = câu hỏi con đúng của chặng thiếu (oracle: verifier hoàn hảo) · gap+q0 · chia 3+2 (3 chung, 2 nhắm)"""
import json,re,sys,random;sys.path.insert(0,'../actions')
import loop as L
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));print({k:(str(v)[:200]) for k,v in D[0]['hops'][1].items()});B=[]
def top(ix,q,S,n=5):s=ix(q);return [j for j in sorted(range(ix.N),key=lambda j:-s[j]) if j not in S][:n]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=set();A=[]
    for k,h in enumerate(r['hops']):
        j=num.index(h['doc']);sub=re.sub(r'#(\d+)',lambda m:A[int(m[1])-1] if int(m[1])<=len(A) else '',h.get('q') or h.get('question') or '')
        if k and j not in S:
            a=top(ix,r['input']+' '+' '.join(A),S);g=top(ix,sub,S);B.append((r['id'],k,j in a,j in g,j in top(ix,r['input']+' '+sub,S),j in list(dict.fromkeys(a[:3]+g))[:5],j in a[:2],j in g[:2]))
        S.add(j);A.append(h['a'])
n=len(B);nm=['ans@5','gap@5 (oracle)','q0+gap@5','3 chung+2 nhắm','ans@2','gap@2']
for K in(None,1,2,3):Z=[b for b in B if K is None or b[1]==K];print(K or 'tất cả',len(Z),*(f'{m} {100*sum(b[2+i] for b in Z)/len(Z):.0f}%' for i,m in enumerate(nm)))
Q={};[Q.setdefault(b[0],[]).append(b) for b in B];print('chặng cuối thiếu, bù đủ:',*(f'{m} {100*sum(q[-1][2+i] for q in Q.values())/len(Q):.0f}%' for i,m in enumerate(nm)))
ids=sorted(Q);R=random.Random(0);z=sorted((lambda Z:100*sum(b[3]-b[2] for b in Z)/len(Z))([b for i in R.choices(ids,k=len(ids)) for b in Q[i]]) for _ in range(2000));print(f'gap-ans @5 {100*sum(b[3]-b[2] for b in B)/n:+.1f} [{z[50]:+.1f};{z[-51]:+.1f}]')
