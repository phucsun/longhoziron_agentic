"""P5a và chặn trên của P6 trên B1 (CPU). 'Đứng' theo stall.py, nhưng đọc cái lead THẬT nhận (found) vì B1 giữ JSON có chữ unknown."""
from common import *
import math
E=[json.loads(l) for l in open(P+'/e2s.jsonl')];assert len(E)==256
def W(k,n,z=1.96):p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n);return f'{k}/{n} = {100*k/n:.1f}% [{100*(c-h)/d:.1f};{100*(c+h)/d:.1f}]'
def run(e):
    seen=[];b=m=0
    for r in e['A']['rounds']:
        new=0
        for d in r['found'].values():
            w=set(norm(str(d.get('evidence') or '')).split())
            if len(w)>=3 and not any(len(w&s)>=.8*len(w) for s in seen):new+=1;seen.append(w)
        b=0 if new else b+1;m=max(m,b)
    return m
f=lambda e,m:e['F' if e['A']['status']!='answered' else 'A'][m]
for m in('sub_em','strict'):
    for n,X in(('tất cả',E),('từ câu 92',E[91:]),('hqa',[e for e in E if e['set']=='hqa']),('2wiki',[e for e in E if e['set']=='2wiki'])):
        C=[e for e in X if not f(e,m) and e['G'][m]];S=[e['id'] for e in C if run(e)>=2];print(m,n,'| P5a',W(len(S),len(X)),'| B1f sai & G đúng (chặn trên P6)',W(len(C),len(X)))
        if n=='tất cả':print('   ',S,'\n   ',[e['id'] for e in C])
