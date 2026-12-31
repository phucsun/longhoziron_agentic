import json
from collections import Counter
r=lambda *F:{(p:=l.strip().split('|'))[1]:p for f in F for l in open(f) if l.count('|')>=4}
A,B=r('labels_claude.txt','labels20_claude.txt'),r('labels_codex.txt','labels20_codex.txt');E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};O={o['id']:o for o in json.load(open('../stopping/rounds.json'))}
W=[i for i in E if not E[i]['A']['strict']];assert set(W)<=set(A)&set(B);print('câu sai strict',len(W));a=Counter(A[i][3] for i in W);b=Counter(B[i][3] for i in W);both=Counter(A[i][3] for i in W if A[i][3]==B[i][3]);print('Claude',dict(a));print('Codex',dict(b));print('cả hai',dict(both))
k=lambda c,I:(lambda po,ca,cb:(po,(po-(pe:=sum(ca[x]*cb[x] for x in ca)/len(I)**2))/(1-pe)))(sum(A[i][c]==B[i][c] for i in I)/len(I),Counter(A[i][c] for i in I),Counter(B[i][c] for i in I))
print('kappa S,L trên 73:',[tuple(round(z,2) for z in k(c,W)) for c in(2,3)])
an=[i for i in W if E[i]['A']['status']!='max_iter'];ev=[i for i in an if A[i][3]==B[i][3]=='EVA'];print('đã trả lời, cả hai nói EVA',len(ev),'| strict',256-len(W),'/256 -> tính lại',256-len(W)+len(ev),f'= {100*(256-len(W)+len(ev))/256:.1f}%')
for ten,X in(('dừng sớm: đã trả lời, ACQ',[i for i in an if 'ACQ' in(A[i][3],B[i][3])]),('đã trả lời, ACQ cả hai',[i for i in an if A[i][3]==B[i][3]=='ACQ'])):print(ten,len(X),X,'G đúng',sum(E[i]['G']['strict'] for i in X))
F=[i for i in E if E[i]['F']['strict']>E[i]['A']['strict']];H=[i for i in E if E[i]['F']['strict']<E[i]['A']['strict']];print('F sửa',len(F),Counter(A[i][3] for i in F),'F hỏng',len(H))
print('\n| Câu | Vòng | Vòng cuối có đoạn mới | Đủ nghĩa từ vòng | Truy vấn lặp y hệt | Nút thắt (Claude / Codex) | Ép trả lời | Cho đoạn vàng |\n|---|---:|---:|---:|---:|---|---|---|')
z=Counter();aft=0
for i in E:
    if E[i]['A']['status']!='max_iter':continue
    o=O[i];s=set();last=0;q=[x['q'].lower().strip() for x in o['R']]
    for t,x in enumerate(o['R']):
        if set(x['led'])-s:last=t+1
        s|=set(x['led'])
    z['vòng']+=len(q);z['sau đoạn mới cuối']+=len(q)-last;z['lặp']+=len(q)-len(set(q))
    if A[i][2]=='1':z['sau đủ']+=len(q)-int(A[i][4])
    print(f"| {i} | {len(q)} | {last} | {A[i][4] if A[i][2]=='1' else '–' if A[i][2]=='0' else '?'} | {len(q)-len(set(q))} | {A[i][3]} / {B[i][3]} | {'đúng' if E[i]['F']['strict'] else 'sai'} | {'đúng' if E[i]['G']['strict'] else 'sai'} |")
print(dict(z))
