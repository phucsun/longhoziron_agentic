"""Tiền đề của ý 'quay lui cầu nối': trong E2/B1, câu có cầu nối bị sai vì chốt SAI cầu nối, vì KHÔNG thấy cầu nối, hay vì có cầu nối đúng mà bước sau hỏng?
Cầu nối vàng = tiêu đề đoạn vàng không được nhắc trong câu hỏi. Khớp chuỗi trong đáp án con hoặc truy vấn sau. Chỉ câu bridge/compositional có đúng 1 cầu nối như vậy. Không gọi model."""
import sys,re;sys.path[:0]=['../close','../actions'];from common_log import *
from run import norm
from collections import Counter
for f in('e2.jsonl','e2s.jsonl'):
    C=Counter();ex=[]
    for i,t in traj(f).items():
        if TY[i] not in('bridge','compositional'):continue
        ix=IX[i];q=norm(t['q']);ti=[]
        for j in GO[i]:
            x=norm(re.sub(r'\(.*?\)','',ix.P[j].split('\n')[0])) if 're' in globals() else ''
            if x and f' {x} ' not in f' {q} ':ti.append((x,j))
        if len(ti)!=1:C['bỏ (không đúng 1 cầu nối)']+=1;continue
        b,j=ti[0];A=[norm(str(d.get('answer') or '')) for r in t['R'] for d in r['found'].values()];Q=[norm(r['q']) for r in t['R'][1:]];g=[norm(x) for x in t['gold']]
        key=set(b.split());hit=lambda s:len(key&set(s.split()))>=max(1,min(2,len(key)))
        saw=any(map(hit,A));used=any(map(hit,Q));k='đáp án là cầu nối' if any(b==x for x in g) else 'cầu nối đúng trong đáp án con' if saw else 'chỉ có trong truy vấn' if used else 'KHÔNG BAO GIỜ thấy cầu nối'
        led=set().union(*[r['led'] for r in t['R']]) if t['R'] else set()
        C[('đúng' if t['ok'] else 'sai' if t['st']=='answered' else 'bỏ cuộc',k,'đủ nguồn' if GO[i]<=led else 'thiếu')]+=1
        if not t['ok']:ex.append((i,b,k,t['q'][:110],A[:4],t['pred'][:50],t['gold'][0]))
    print('\n',f);[print('  ',v,k) for k,v in sorted(C.items(),key=str)]
    if f=='e2s.jsonl':[print(*e,sep=' | ') for e in ex]
