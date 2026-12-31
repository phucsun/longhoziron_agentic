"""Hồ sơ ca để gán nhãn mù: (a) 24 câu hết lượt, (b) câu lead đã nhận mảnh từ mọi đoạn vàng mà đáp án vẫn bị chấm sai. python3 packet.py -> packet.md, cases.json"""
import json,re,os,sys
sys.path[:0]=['../stopping','../arch_pilot','../parser_pilot'];cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
from run import norm
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))}
E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};O=json.load(open('../stopping/rounds.json'));out=[];C=[]
sh=lambda s,n:(s:=re.sub(r'\s+',' ',str(s)))[:n]+('…' if len(s)>n else '')
for o in O:
    e=E[o['id']];cov=set(o['g'])<=set().union(*[set(r['led']) for r in o['R']]);mx=o['status']=='max_iter'
    if not(mx or cov and not o['strict0']):continue
    P=[re.sub(r'^Paragraph \d+: ','',b).strip() for _,b in P8.IX(CT[o['id']]).fl];F=[];seen=set()
    for t,r in enumerate(e['A']['rounds']):
        for a,d in r['found'].items():
            q=sh(d.get('evidence') or d.get('raw_response'),330);k=norm(q)
            if k not in seen:seen.add(k);F.append(f'  - v{t+1} "{q}" → {sh(d.get("answer"),90)}')
    C.append(o['id']);out.append(f"## {len(C)}. {o['id']} [{'HẾT LƯỢT' if mx else 'đã trả lời'}, {len(o['R'])} vòng, {o['type']}]\nHỏi: {e['q']}\nVàng: {e['gold'][:4]}\nPARSER: {sh(e['A']['pred'],220)}\nÉp trả lời (F): {sh(e['F']['pred'],140)} ({'đúng' if e['F']['strict'] else 'sai'})\nCho đoạn vàng (G): {sh(e['G']['pred'],100)} ({'đúng' if e['G']['strict'] else 'sai'})\nĐoạn vàng:\n"+'\n'.join(f'  * {sh(P[j],620)}' for j in o['g'])+f"\nMảnh lead đã nhận ({len(F)} khác nhau):\n"+'\n'.join(F[:14])+(f'\n  … còn {len(F)-14} mảnh' if len(F)>14 else '')+f"\nTruy vấn cuối: {[sh(r['q'],70) for r in o['R'][-2:]]}\n")
open('packet.md','w').write('\n'.join(out));json.dump(C,open('cases.json','w'));print(len(C),'ca',sum(E[i]['A']['status']=='max_iter' for i in C),'hết lượt',len('\n'.join(out)),'ký tự')
