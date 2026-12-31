"""Mốc BM25 mạnh hơn cho cùng 5 đoạn trên MuSiQue diag. RRF = trộn thứ hạng."""
import re
from common_log import *
D=json.load(open(H+'/../parser_pilot/data/musique16k_diag.json'));c={};n=0
def rr(*S):
    sc={}
    for s in S:
        for r,j in enumerate(sorted(range(len(s)),key=lambda j:-s[j])):sc[j]=sc.get(j,0)+1/(60+r)
    return [sc[j] for j in range(len(S[0]))]
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=set();ev='';an=''
    for k,h in enumerate(r['hops']):
        j=num.index(h['doc'])
        if k and j not in S:
            n+=1;q=ix(r['input']);e=ix(ev);a=ix(an);la=ix(r['hops'][k-1]['a']);top=lambda s:[x for x in sorted(range(ix.N),key=lambda x:-s[x]) if x not in S][:5]
            for m,v in {'câu hỏi+mảnh (đang dùng)':top(ix(r['input']+' '+ev+' '+an)),'câu hỏi+mọi đáp án con':top(ix(r['input']+' '+an)),'câu hỏi+đáp án con cuối':top(ix(r['input']+' '+r['hops'][k-1]['a'])),'RRF câu hỏi, mảnh':top(rr(q,e)),'RRF câu hỏi, đáp án con':top(rr(q,a)),'RRF câu hỏi, đáp án con cuối':top(rr(q,la)),'link':L.look(ix,r['input'],ev+' '+an,S,'link'),'link, chỉ mảnh, KHÔNG có đáp án con':L.look(ix,r['input'],ev,S,'link')}.items():c[m]=c.get(m,0)+(j in v)
        S.add(j);ev+=' '+(h.get('text') or '');an+=' '+h['a']
for m,v in sorted(c.items(),key=lambda z:-z[1]):print(f'{m:40s} {100*v/n:.0f}%')
