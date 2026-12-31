"""Bao nhiêu câu bị chấm sai chỉ vì cách viết? strict = cách chấm đã khoá. Tầng 1 (luật): đáp án ngắn và vàng bao nhau theo chuỗi, hoặc F1 token >= 0,6. Phần còn lại in ra để đọc tay. Không đổi thước đo đã khoá."""
import sys,re;sys.path[:0]=['../close','../actions'];from common_log import *
from run import norm
from collections import Counter
def f1(a,b):
    a,b=a.split(),b.split();c=sum((Counter(a)&Counter(b)).values());return 2*c/(len(a)+len(b)) if c else 0
for f in('e2.jsonl','e2s.jsonl'):
    C=Counter();R=[]
    for i,t in traj(f).items():
        if t['ok']:C['đúng strict']+=1;continue
        if t['st']!='answered':C['không trả lời']+=1;continue
        p=norm(t['pred']);g=[norm(x) for x in t['gold']]
        if any(x and (f' {p} ' in f' {x} ' or f' {x} ' in f' {p} ') or f1(p,x)>=.6 for x in g):C['sai vì cách viết (luật)']+=1;R.append(('L',i,t))
        else:C['cần đọc tay']+=1;R.append(('?',i,t))
    print(f,dict(C))
    if f=='e2s.jsonl':
        for k,i,t in R:print(k,i,'|',t['q'][:120],'|',re.sub(r'\s+',' ',t['pred'])[:170],'| VÀNG',t['gold'][:2],'| đủ' if GO[i]<=set().union(*[r['led'] for r in t['R']]) else '| THIẾU')
