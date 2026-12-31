"""Chỉ CPU. Có cần reader không? Mỗi truy vấn của trace đưa THẲNG top-k đoạn BM25 (bỏ đoạn đã đưa) cho lead, so với đoạn vàng mà reader đọc HẾT chunk trích được.
Truy vấn cố định theo quỹ đạo PARSER. python norag.py [p7|e2]"""
import sys
from p7_supp import *
def rag(x,k,drop=True,first=False):
    seen=set();tok=0;add=0
    for sc,sp,_ in x['R']:
        s=x['sq'] if first else sp;O=[p for a,p in sorted(zip(s,x['ps']),key=lambda z:-z[0]) if a>0 and not(drop and p in seen)][:k];seen|=set(O);add+=sum(len(p)/3.75 for p in O)
        if first: break
    g=len(seen&x['gp']);return dict(g=g,b=len(seen&x['br']),full=g==len(x['gp']),tok=add)
base=[play(x,'chunk',1) for x in Q];n=len(Q);G=sum(len(x['gp']) for x in Q);BR=sum(len(x['br']) for x in Q)
print(f"{SRC} {n} câu | reader đọc hết: đoạn vàng {100*sum(b['uq'] for b in base)/G:.0f}% bắc cầu {100*sum(b['br'] for b in base)/BR:.0f}% đủ câu {sum(b['full'] for b in base)}/{n} | token đọc/câu {sum(b['coldall'] for b in base)/n:.0f}")
for nm,kw in(('chỉ câu hỏi gốc, một lần',dict(first=True)),('mỗi truy vấn, có lặp',dict(drop=False)),('mỗi truy vấn, bỏ đã đưa',{})):
    for k in(1,2,3,5,10): r=[rag(x,k,**kw) for x in Q];print(f"{nm} k={k}: đoạn vàng {100*sum(z['g'] for z in r)/G:.0f}% bắc cầu {100*sum(z['b'] for z in r)/BR:.0f}% đủ câu {sum(z['full'] for z in r)}/{n} | token vào lead/câu {sum(z['tok'] for z in r)/n:.0f}")
# đoạn reader trích được nhưng top-5 bỏ sót và ngược lại
