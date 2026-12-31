"""Nhìn thêm lúc trả lời: biên, BM25 k đoạn, hợp hai. (a) E2/B1 lúc trả lời thật; (b) MuSiQue DIAG tĩnh: đã có các chặng trước, đoạn chặng kế nằm ở đâu? Tập xác nhận không được đọc."""
import re
from guard_log import *
from run import norm
def ref(ix,text,q0,seen,T):   # liên kết NGƯỢC: đoạn chưa xem có nhắc tên (viết hoa, >=2 từ hoặc hiếm) xuất hiện trong mảnh nhưng không có trong câu hỏi
    E=set()
    for m in re.finditer(r"\b[A-Z][\w'’.-]+(?:\s+(?:of|the|de|von|and)?\s*[A-Z][\w'’.-]+)*",text):
        a=norm(m[0])
        if len(a)>3 and f' {a} ' not in f' {norm(q0)} ':
            df=sum(f' {a} ' in f' {n} ' for n in ix.n)
            if 0<df<=8:E.add(a)
    return [j for j in range(ix.N) if j not in seen and any(f' {a} ' in f' {ix.n[j]} ' for a in E)]
if __name__=='__main__':
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);n=0;c={};z={}
        for i,x in T.items():
            S=set().union(set(),*[a['led'] for a in x['R']]);ix=IX[i];t=txt(x['R']);miss=GO[i]-S;rest=[j for j in range(ix.N) if j not in S];B=rk(ix,x['q']+' '+t,rest);F=rk(ix,x['q'],frontier(ix,x['q']+' '+t,S,TT[i]))[:3]
            P={'biên≤3':F,**{f'BM25@{k}':B[:k] for k in(1,2,3,5)},'BM25@5 trừ biên':[j for j in B[:5] if j not in F],'biên∪BM25@5':set(F)|set(B[:5])}
            for k,v in P.items():z[k]=z.get(k,0)+len(v)/256;c[k]=c.get(k,0)+(bool(miss) and miss<=set(v))
            n+=bool(miss)
        print(f,f'{n} câu thiếu đoạn vàng; chứa ĐỦ phần thiếu:',{k:(c[k],round(z[k],1)) for k in c})
    D=json.load(open(H+'/../parser_pilot/data/musique16k_diag.json'));c={};z={};n=0
    for r in D:
        ix=L.IX(r['context']);TI=titles(ix);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=set();tx=''
        for k,h in enumerate(r['hops']):
            j=num.index(h['doc'])
            if k and j not in S:
                n+=1;rest=[a for a in range(ix.N) if a not in S];last=' '.join(ix.P[a] for a in S)
                pq=lambda s:rk(ix,s,rest);sub=h['q']
                for a in range(k):sub=sub.replace(f'#{a+1}',r['hops'][a]['a'])
                F=rk(ix,r['input'],frontier(ix,r['input']+' '+tx,S,TI));Rv=rk(ix,r['input'],ref(ix,tx,r['input'],S,TI))
                P={'biên≤3':F[:3],'ngược≤3':Rv[:3],'BM25(câu hỏi)@5':pq(r['input'])[:5],'BM25(câu hỏi+mảnh)@5':pq(r['input']+' '+tx)[:5],'BM25(..)@10':pq(r['input']+' '+tx)[:10],'biên∪ngược≤5':list(dict.fromkeys(F[:3]+Rv))[:5],'biên∪BM25@5':set(F[:3])|set(pq(r['input']+' '+tx)[:5]),'BM25(câu hỏi con vàng)@1':pq(sub)[:1],'BM25(câu hỏi con vàng)@5':pq(sub)[:5]}
                for a,v in P.items():c[a]=c.get(a,0)+(j in v);z[a]=z.get(a,0)+len(v)
            S.add(j);tx+=' '+h['a']+' '+ix.P[j]
    print(f'\nMuSiQue diag: {n} bước chặng kế (từ chặng 2); tỉ lệ chứa đoạn kế, số đoạn TB:');[print(f'  {a:28s} {100*c[a]/n:.0f}%  {z[a]/n:.1f}') for a in c]
