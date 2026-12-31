"""Loãng truy vấn do ghép câu hỏi gốc: chỉ BM25 hay cả dense? qwen3-embedding:0.6b, MuSiQue diag (phát triển), top 5, loại đoạn đã có. python3 dense.py LO HI"""
import sys,json,re,urllib.request,math;from name_gap import *;from ent import rr
def emb(X):
    b=json.dumps(dict(model='qwen3-embedding:0.6b',input=X,keep_alive='5m')).encode();return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/embed',b),timeout=300))['embeddings']
I='Instruct: Given a question, retrieve passages that help answer it\nQuery: ';B=[]
for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))[int(sys.argv[1]):int(sys.argv[2])]:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];E=[];[E.extend(emb(ix.P[i:i+32])) for i in range(0,ix.N,32)];S=[];A=[];K=[];Q=[]
    for k,h in enumerate(r['hops']):
        j=num.index(int(h['doc']))
        if k and j not in S:
            sub=re.sub(r'#(\d+)',lambda m:A[int(m[1])-1] if int(m[1])<=len(A) else '',h['q']);K.append((k,j,set(S)));Q+=[r['input']+' '+' '.join(A),A[-1],sub,r['input']+' '+sub]
        S.append(j);A.append(h['a'])
    V_=emb([I+q for q in Q])
    for n,(k,j,sn) in enumerate(K):
        o=[]
        for v in V_[4*n:4*n+4]:s=[sum(a*b for a,b in zip(v,e)) for e in E];o.append(j in [i for i in sorted(range(ix.N),key=lambda i:-s[i]) if i not in sn][:5])
        B.append(o);print(r['id'],k,o,flush=True)
print('TỔNG',len(B),{m:f'{100*sum(b[i] for b in B)/len(B):.0f}%' for i,m in enumerate(['q+đáp án con','chỉ đáp án con gần nhất','chỉ câu hỏi con đúng','q+câu hỏi con đúng'])})
