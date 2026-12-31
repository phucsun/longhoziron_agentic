"""Nhắm đích KHÔNG gọi LLM: phần câu hỏi chưa được đoạn nào trong sổ phủ. MuSiQue diag, 222 bước, 5 đoạn. Phát triển: thử đúng các biến thể liệt kê dưới đây, báo hết."""
from name_gap import *
from run import norm
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));R=[]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=[];A=[];T=''
    for k,h in enumerate(r['hops']):
        j=num.index(int(h['doc']))
        if k and j not in S:
            sn=set(S);q=r['input'];cp=set(' '.join(ix.n[i] for i in S).split());ce=set(norm(T).split());a=' '.join(A);rp=' '.join(w for w in norm(q).split() if w not in cp);re_=' '.join(w for w in norm(q).split() if w not in ce)
            g=bm(ix,q+' '+a,sn);x=bm(ix,rp+' '+a,sn);y=bm(ix,re_+' '+a,sn);z=bm(ix,rp+' '+A[-1],sn)
            R.append((r['id'],k,j in g,j in x,j in y,j in z,j in bm(ix,rp,sn),j in bm(ix,A[-1],sn),j in list(dict.fromkeys(g[:3]+z))[:5]))
        S.append(j);A.append(h['a']);T+=' '+h['text']
nm=['chung (q+đáp án con)','phần dư theo đoạn + đáp án','phần dư theo câu trích + đáp án','phần dư theo đoạn + đáp án cuối','chỉ phần dư','chỉ đáp án cuối','3 chung + 2 phần dư']
for i,m in enumerate(nm):print(f'{m:34s}',f'{100*sum(x[2+i] for x in R)/len(R):.0f}%','| sau chặng',*(f'{k}: {100*sum(x[2+i] for x in R if x[1]==k)/sum(x[1]==k for x in R):.0f}%' for k in(1,2,3)))
