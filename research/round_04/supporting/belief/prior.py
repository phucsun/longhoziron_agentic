"""Điểm tra cứu có phải xác suất không? Kho 2Wiki 800 đoạn, cắt lồng nhau 50…800 (giữ đoạn vàng, bớt nhiễu). Chỉ câu hỏi gốc, BM25. CPU."""
import json,re,sys,os,random,math
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../p9',H+'/../arch_pilot',H+'/../parser_pilot']
import p9 as N9
os.chdir(H);D=json.load(open(H+'/../arch_pilot/data_2wiki_800.json'));random.Random(1).shuffle(D);G=lambda g:g if isinstance(g,list) else eval(g)
O={};Q=0
for r in D:
    if Q==60: break
    P=[p.strip() for p in re.split(r'(?:^|\n)(?:Document|Passage|Paragraph)\s\d+:\s*',r['context']) if p.strip()];g=set(G(r['evidence_idx']));Q+=1
    if max(g)>=len(P): print('lệch chỉ số',len(P),g);continue
    rest=[i for i in range(len(P)) if i not in g];random.Random(Q).shuffle(rest)
    for n in(50,200,800):
        I=sorted(g)+rest[:n-len(g)];random.Random(n+Q).shuffle(I);S=N9.scores(r['input'],[P[i] for i in I]);o=sorted(range(len(I)),key=lambda i:-S[i]);y=[int(I[i] in g) for i in range(len(I))];m=max(S);ex=[math.exp(s-m) for s in S];z=sum(ex);tz=sum(S)
        O.setdefault(n,[]).append((r.get('type'),[y[i] for i in o],[ex[i]/z for i in o],[S[i]/tz for i in o],[S[i] for i in o],len(g)))
print('câu',Q)
for n,V in O.items():
    hit=lambda k:100*sum(sum(v[1][:k]) for v in V)/sum(v[5] for v in V)
    print(f'\nkho {n}: phủ đoạn vàng top-1/5/20/50',[round(hit(k),1) for k in(1,5,20,50)],'| điểm cao nhất TB',round(sum(v[4][0] for v in V)/len(V),1))
    for nm,k in(('softmax',2),('chia tổng',3)): print(f'  {nm}: xác suất gán cho hạng 1 TB {100*sum(v[k][0] for v in V)/len(V):.0f}% | thật (vàng ở hạng 1, chia theo số đoạn vàng để tổng = 1) {100*sum(v[1][0]/v[5] for v in V)/len(V):.0f}% | khối gán ngoài top-20 {100*sum(sum(v[k][20:]) for v in V)/len(V):.1f}% so với thật {100*sum(sum(v[1][20:])/v[5] for v in V)/len(V):.1f}%')
V=O[800]
for t in sorted({v[0] for v in V},key=str): W=[v for v in V if v[0]==t];print('loại',t,len(W),'câu: phủ top-5',round(100*sum(sum(v[1][:5]) for v in W)/sum(v[5] for v in W),1),'top-20',round(100*sum(sum(v[1][:20]) for v in W)/sum(v[5] for v in W),1))
