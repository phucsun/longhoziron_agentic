"""Đáp án được nhận đến từ đâu? Quét log, không gọi model. Nhãn đúng/sai chỉ để so.
QUOTE: từ nội dung của đáp án nằm đủ trong câu trích · FIELD: chỉ đủ khi cộng trường `answer` của reader · LEAD: không có ở cả hai · INQ: không có từ mới so với câu hỏi (có/không, so sánh)
trim: đoạn đã trích nhưng phần bị reader cắt bỏ mới chứa đáp án vàng (chẩn đoán, dùng nhãn vàng)
anon: câu trích mở đầu bằng đại từ/không chứa tên đoạn nguồn"""
import sys,re;sys.path.insert(0,'../close')
from common_log import *
from run import norm
SW=set('the a an of in on at for to and or is was were are be been by with from as it its he she his her that this which who born city country based answer question information evidence film agent'.split())
tk=lambda s:{w for w in norm(str(s)).split() if w not in SW}
def last(p):
    b=re.findall(r'\*\*(.+?)\*\*',p);return b[-1] if len(p.split())>12 and b else p
def main(f):
    T=traj(f);C={};an=[0,0];tr=[];fl=[0,0];hed={}
    for i,t in T.items():
        if t['st']!='answered':continue
        D=[(d,L.IX.src(IX[i],d,int(a[6:]))) for r in t['R'] for a,d in r['found'].items()];ev=lambda d:str(d.get('evidence') or d.get('raw_response') or '')
        E_=set().union(*[tk(ev(d)) for d,_ in D]) if D else set();A_=set().union(*[tk(d.get('answer') or '') for d,_ in D]) if D else set();P=tk(last(t['pred']));q=tk(t['q'])
        n=P-q;k='INQ' if not n else 'QUOTE' if n<=E_ else 'FIELD' if n<=E_|A_ else 'LEAD'
        C.setdefault((k,t['ok']),[]).append(i)
        for d,s in D:
            a=tk(d.get('answer') or '')-tk(ev(d))-q;fl[0]+=1;fl[1]+=bool(a)
            an[0]+=bool(s);an[1]+=bool(s) and not any(any(f' {x} ' in f' {norm(ev(d))} ' for x in L.titles(IX[i])[j]) for j in s)
        led=set().union(*[s for _,s in D]) if D else set();g=[norm(str(x)) for x in t['gold']]
        if not t['ok'] and any(f' {x} ' in f' {IX[i].n[j]} ' for x in g for j in led) and not any(f' {x} ' in f' {norm(" ".join(ev(d) for d,_ in D))} ' for x in g):tr.append(i)
    print(f);
    for k in('INQ','QUOTE','FIELD','LEAD'):
        o,w=len(C.get((k,True),C.get((k,1),[]))),len(C.get((k,False),C.get((k,0),[])));print(f'{k:6s} đúng {o:3d} sai {w:3d} | tỉ lệ sai {100*w/max(1,o+w):.0f}%')
    print('mảnh có trường answer vượt câu trích',fl[1],'/',fl[0],'| mảnh không nêu tên đoạn nguồn',an[1],'/',an[0],'| câu sai mà đoạn đã trích chứa đáp án vàng ở phần bị cắt',len(tr),tr)
    for k in('FIELD','LEAD'):print(k,'sai:',[(i,T[i]['pred'][:40]) for i in C.get((k,False),C.get((k,0),[]))])
for f in('e2.jsonl','e2s.jsonl'):main(f)
