"""S2G-RAG: top-6 mỗi lượt, truy vấn = câu hỏi ⊕ mục thiếu, bỏ đoạn đã lấy theo tiêu đề, trích câu theo mục thiếu HIỆN TẠI. Đoạn vàng của chặng k có hay tới TRƯỚC khi biết cầu nối của nó không?
Mô phỏng với mục thiếu VÀNG (lượt 1: câu hỏi gốc; lượt t: câu hỏi ⊕ câu hỏi con của chặng chưa có đoạn đầu tiên). Tất định, không gọi model. MuSiQue diag 100 câu. Đây là cận về tần suất tới sớm, chưa phải tần suất bị mất."""
import sys,json,re;sys.path[:0]=['../actions','../verify'];import loop as L
from run import norm
from collections import Counter
D=json.load(open('../parser_pilot/data/musique16k_diag.json'))
C=Counter();early=[]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];J=[num.index(int(h['doc'])) for h in H];n=len(H);dep=[[int(x)-1 for x in re.findall(r'#(\d+)',h['q'])] for h in H];sub=lambda k:re.sub(r'#(\d+)',lambda m:H[int(m[1])-1]['a'],H[k]['q'])
    g0=next(k for k in range(n) if not dep[k]);seen=set();known=set();gap=sub(g0);q=r['input']+' '+gap;bad=[]
    for t in range(4):
        new=[];s=ix(q);top=[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and j not in seen][:6];seen|=set(top);kb=set(known)
        for k in range(n):
            if J[k] in top:
                if not set(dep[k])<=kb:new.append(k)   # tới khi chưa biết cầu nối
        while True:   # trong cùng lượt, biết dần các chặng có đủ phụ thuộc
            z=[k for k in range(n) if k not in known and J[k] in seen and set(dep[k])<=known]
            if not z:break
            known|=set(z)
        for k in new:strict=not set(dep[k])<=known;bad.append(k);C[n,'  trong đó cầu nối cũng chưa tới (hẳn)']+=strict;C[n,'  cầu nối tới cùng lượt']+=not strict;early.append(dict(id=r['id'],k=k,t=t,strict=strict,gap=gap,top=[j for j in top]))
        m=[k for k in range(n) if k not in known and set(dep[k])<=known]
        if not m:break
        gap=sub(m[0]);q=r['input']+' '+gap
    C[n,'câu']+=1;C[n,'có đoạn tới sớm']+=bool(bad);C[n,'chặng cần cầu nối']+=sum(map(bool,dep));C[n,'chặng tới sớm']+=len(bad);C[n,'đủ mọi chặng']+=len(known)==n
    C[n,'câu có tới sớm hẳn']+=any(x['strict'] and x['id']==r['id'] for x in early)
for k,v in sorted(C.items()):print(k,v)
json.dump(early,open('early.json','w'))
