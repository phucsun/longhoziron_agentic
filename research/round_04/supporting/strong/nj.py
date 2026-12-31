"""Bước 2 (cận trên rẻ, không gọi model): với mỗi chặng MuSiQue diag, bao nhiêu đoạn trong ngữ cảnh 16K NÓI VỀ cùng loại quan hệ? Dùng BM25 theo từ của quan hệ, bỏ tên chủ thể.
Chỉ đo từ khoá quan hệ: vừa đếm thừa (có từ mà không nêu quan hệ) vừa đếm sót (diễn đạt khác). Kèm hạng của đoạn vàng khi chưa biết/đã biết chủ thể."""
import sys,json,re,statistics as st;sys.path[:0]=['../actions','../verify'];import loop as L
from run import norm
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));A=[];B=[];K=[]
STOP=set('the a an of in on to is was were what which who whom where when did does do for by from that it its has have had and or how many much with name located'.split())
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl]
    for h in r['hops']:
        if '#' not in h['q']:continue
        w=[x for x in norm(re.sub(r'#\d+','',h['q'])).split() if x not in STOP]
        if not w:continue
        j=num.index(int(h['doc']));sub=re.sub(r'#(\d+)',lambda m:r['hops'][int(m[1])-1]['a'],h['q']);n=sum(all(x[:5] in ix.n[t] for x in w) for t in range(ix.N));K.append(n)
        rk=lambda q:sorted(range(ix.N),key=lambda t:-ix(q)[t]).index(j)+1
        A.append(rk(' '.join(w)));B.append(rk(sub))
q=lambda x:[sorted(x)[int(p*(len(x)-1))] for p in(.1,.25,.5,.75,.9)]
print('chặng có biến',len(K),'| số đoạn/ngữ cảnh',st.mean(L.IX(r['context']).N for r in D[:10]))
print('số đoạn chứa đủ từ quan hệ p10-25-50-75-90',q(K));print('hạng đoạn vàng, chỉ biết quan hệ',q(A),'trong top5',sum(a<=5 for a in A));print('hạng đoạn vàng, đã biết chủ thể',q(B),'trong top5',sum(b<=5 for b in B))
