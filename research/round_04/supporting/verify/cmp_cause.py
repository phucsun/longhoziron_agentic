import json,re
from collections import Counter
K=json.load(open('blind40_key.json'));B={p[0]:p[1:] for l in open('cause_claude.txt') if '|' in l and l[0]!='#' for p in [l.strip().split('|')]}
C={};[C.__setitem__(K[int(m[1])-1],[x.strip() for x in m[0].split('|',4)[1:]]) for l in open('../codex_raw/L54_answer.md') if (m:=re.match(r'\s*(\d+)\|.*\|.*',l))]
print(len(C));W=[i for i in K if i in B];G=[i for i in K if i not in B]
for n,Z in(('sai',W),('đúng',G)):print(n,len(Z),'L',dict(Counter(C[i][0] for i in Z)),'N',dict(Counter(C[i][1] for i in Z)),'K',dict(Counter(C[i][2] for i in Z)))
print('N trùng',sum(C[i][1]==B[i][0] for i in W),'K trùng',sum(C[i][2]==B[i][1] for i in W),'/',len(W))
for i in W:print(i,'Claude',B[i],'Codex',C[i])
for M in('','Q'):
    try:o={x['id']:x for x in json.load(open(f'smoke40{M}.json'))}
    except OSError:continue
    f=lambda i:bool(o[i]['S'] is None or o[i]['dif'] or any(s['state']!='VERIFIED' for s in o[i]['S'])) if o[i].get('dif') is not None else bool(o[i]['S'] is None or any(s['state']!='VERIFIED' for s in o[i]['S']))
    print('model 4B',M or 'thấy đáp án','| báo chưa vững: câu sai',sum(map(f,W)),'/',len(W),'câu đúng',sum(map(f,G)),'/',len(G),'| so Codex L≠V: bắt',sum(f(i) for i in K if C[i][0]!='V'),'/',sum(C[i][0]!='V' for i in K),'báo nhầm',sum(f(i) for i in K if C[i][0]=='V'),'/',sum(C[i][0]=='V' for i in K))
