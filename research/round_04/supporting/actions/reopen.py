"""Phân rã 59 vòng 'mở lại': in từng câu để đọc nghĩa."""
import json,re,os,sys
sys.path[:0]=['../stopping','../arch_pilot','../parser_pilot'];cw=os.getcwd()
import p8_closed as P8
from levels_lib import has,cmpq
os.chdir(cw)
from run import norm
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))}
E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};O=json.load(open('../stopping/rounds.json'));tx=lambda r:' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in r['found'].values());Z={}
for o in O:
    e=E[o['id']];ix=P8.IX(CT[o['id']]);P=[re.sub(r'^Paragraph \d+: ','',b).strip() for _,b in ix.fl];an={j for j in o['g'] if has(e['gold'],P[j])};led=set();ev='';W=[]
    if cmpq(o,e):continue
    for t,r in enumerate(o['R']):
        S=ix(r['q']);m=max(S) or 1;hot={j for j in range(len(P)) if S[j]>=.7*m}
        if hot&led and an&led and not has(e['gold'],ev):W.append((t+1,int(has(e['gold'],tx(e['A']['rounds'][t]))),int(bool(an&led&hot))))
        led|=set(r['led']);ev+=tx(e['A']['rounds'][t])+' '
    if W:
        Z[o['id']]=W;print('##',o['id'],e['q'],'| vàng',e['gold'][:2],'| A/F/G',e['A']['strict'],e['F']['strict'],e['G']['strict'],o['status'],len(o['R']),'vòng | (vòng, đọc lại lấy được, luật mở trúng)',W)
        for j in an:
            for s in re.split(r'(?<=[.;])\s*',P[j]):
                if has(e['gold'],s):print('     nguồn:',s[:230])
json.dump(Z,open('reopen59.json','w'));print(len(Z),sum(map(len,Z.values())))
