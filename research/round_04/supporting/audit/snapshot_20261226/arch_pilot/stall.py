"""Chỉ CPU, trace E2 nhánh A. Lượt 'đứng' = không có câu trích nào tới lead mà chưa từng tới trước đó (so theo tập từ, chứa >=80%).
Tín hiệu không dùng nhãn. Tập này đã được đọc để lập giả thuyết: chỉ là thăm dò, phải kiểm trên câu mới."""
from common import *
from collections import Counter
E=[json.loads(l) for l in open(P+'/e2.jsonl')]
def ev(t):
    if 'unknown' in t.lower(): return None
    d=parse_sub(t);x=str((d or {}).get('evidence') or '') if isinstance(d,dict) else '';w=set(norm(x).split());return w if len(w)>=3 else None
def flags(e):
    seen=[];o=[]
    for r in e['A']['rounds']:
        new=0
        for t in r['raw']:
            w=ev(t)
            if w and not any(len(w&s)>=.8*len(w) for s in seen): new+=1;seen.append(w)
        o.append(new)
    return o
for nm,X in(('tất cả',E),('46+',E[45:])):
    L=[(e,flags(e)) for e in X];tot=sum(len(f) for _,f in L);z=sum(x==0 for _,f in L for x in f);print(nm,len(X),'câu | lượt',tot,'| lượt đứng',z,f'{100*z/tot:.0f}%')
    for k in(1,2,3):
        T=[(e,next((i for i in range(len(f)-k+1) if not any(f[i:i+k])),None),f) for e,f in L];a=[(e,i,f) for e,i,f in T if i is not None];b=[e for e,i,f in T if i is None]
        if a: print(f'  >= {k} lượt đứng liên tiếp: {len(a)} câu, A đúng {sum(bool(e["A"]["sub_em"]) for e,_,_ in a)} | F đúng {sum(bool(e["F"]["sub_em"]) for e,_,_ in a)} | G đúng {sum(bool(e["G"]["sub_em"]) for e,_,_ in a)} | lượt sau điểm báo chiếm {100*sum(len(f)-i-k for _,i,f in a)/tot:.0f}% tổng lượt, trong đó còn bằng chứng mới ở {sum(any(f[i+k:]) for _,i,f in a)} câu || không báo {len(b)}, A đúng {sum(bool(e["A"]["sub_em"]) for e in b)}')
W=[e for e in E if not e['A']['sub_em']];print('phân bố số lượt: đúng',sorted(Counter(len(e['A']['rounds']) for e in E if e['A']['sub_em']).items()),'sai',sorted(Counter(len(e['A']['rounds']) for e in W).items()))
# câu trích mất chủ ngữ: bắt đầu bằng đại từ, không có tiêu đề
pr=n=0
for e in E:
    for r in e['A']['rounds']:
        for t in r['raw']:
            if ev(t): x=str(parse_sub(t).get('evidence'));n+=1;pr+=bool(re.match(r'\W*(he|she|it|they|his|her|its|the (film|album|song|series|movie))\b',x,re.I))
print('câu trích tới lead mở đầu bằng đại từ/danh từ trống:',pr,'/',n)
h=[(e,flags(e)) for e in E]
for k in(1,2,3):
    D=[e['id'] for e,f in h if any(not any(f[i:i+k]) for i in range(len(f)-k+1)) and not e['F']['sub_em'] and e['G']['sub_em']];print(f'trần: đứng >= {k}, F sai mà G (đoạn vàng) đúng: {len(D)}/{len(E)}',D)
print('mọi câu F sai mà G đúng:',sum(not e['F']['sub_em'] and bool(e['G']['sub_em']) for e in E),'| F đúng mà G sai:',sum(bool(e['F']['sub_em']) and not e['G']['sub_em'] for e in E))
same=tot=0
for e in E:
    s=set()
    for r in e['A']['rounds']: q=norm(r['q']);tot+=1;same+=q in s;s.add(q)
print('truy vấn lặp y nguyên',same,'/',tot)
print('mốc cố định: chỉ xét câu có >= k+1 lượt; đứng = lượt k-1 và k đều không có gì mới')
for k in(2,3,4,5):
    X=[(e,f) for e,f in h if len(f)>k];s=[e for e,f in X if not any(f[k-2:k])];n=[e for e,f in X if any(f[k-2:k])];r=lambda L:f'{sum(bool(e["A"]["sub_em"]) for e in L)}/{len(L)}';print(' sau lượt',k,'| đứng: A đúng',r(s),'| không đứng:',r(n))
