"""Bảng cấp vòng cho phân tích dừng, từ log E2 nhánh A (CPU, chỉ đọc). python3 build.py -> rounds.json
raw_ok[g]  : phản hồi THÔ có câu trích khớp đoạn vàng g (định nghĩa cũ của oracle miss)
got_ok[g]  : LEAD thật sự nhận được câu trích đó (qua `found`, tức sau khi chuỗi dừng 'unknown' đã loại)
named[g]   : câu trích hoặc answer mà lead nhận có nêu tên (tiêu đề bỏ ngoặc) của đoạn g
Chỉ các trường obs_* là quan sát được lúc chạy; các trường g_* dùng nhãn vàng, chỉ để chẩn đoán."""
import sys,os,json,re
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../arch_pilot',H+'/../parser_pilot'];cw=os.getcwd()
import p8_closed as P8
from run import norm
os.chdir(H);PP=H+'/../parser_pilot'
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
z=lambda x:re.sub(r'\W','',x.lower());strip=lambda p:re.sub(r'^Paragraph \d+: ','',p).strip()
def fr(ev): return [z(f) for f in re.split(r'\.\.\.|…|\\n|\n|"',re.sub(r'Paragraph \d+:','',str(ev or ''))) if len(f.split())>=5]
from run import parse_sub
from run import answer
from replay import scores
O=[];bad=0
for l in open(PP+'/e2.jsonl'):
    e=json.loads(l);ix=P8.IX(CT[e['id']]);P=[strip(b) for _,b in ix.fl];Z=[z(p) for p in P];co=[c for c,_ in ix.fl];tl=[re.sub(r'\(.*?\)','',p.split('\n')[0]).strip() for p in P]
    g=[next((j for j,p in enumerate(P) if p==x.strip()),None) for x in e['gp']]
    if None in g or not g: bad+=1;continue
    R=[];led=set()
    for t,r in enumerate(e['A']['rounds']):
        S=ix(r['q']);mx=max(S) or 1;F={int(k.split('_')[1]):v for k,v in r['found'].items()}
        raw={c:fr((parse_sub(x) or {}).get('evidence')) if not re.match(r'\W*unknown',x,re.I) else [] for c,x in enumerate(r['raw'])};lf={c:fr(v.get('evidence')) for c,v in F.items()}
        q_raw={j for j in range(len(P)) if any(f in Z[j] for f in raw.get(co[j],[]))};q_led={j for j in range(len(P)) if any(f in Z[j] for f in lf.get(co[j],[]))}
        nm={j for j in q_led if f' {norm(tl[j])} ' in f" {norm(str(F[co[j]].get('evidence'))+' '+str(F[co[j]].get('answer')))} "}
        n=len(ix.K);loc=[max([S[j] for j in range(len(P)) if co[j]==c and j not in led] or [0])/mx for c in range(n)];top=max(range(len(P)),key=lambda j:S[j])
        R.append(dict(q=r['q'],raw=sorted(q_raw),led=sorted(q_led),named=sorted(nm),nfound=len(F),loc=loc,top_in=int(top in led),nled=len(led),gap=1-max(loc),co=[co[j] for j in g],tho=[max(S[j] for j in range(len(P)) if co[j]==c)/mx for c in range(n)]))
        led|=q_led
    A=e['A'];seg=A['trace'].split('</tool_call>');lt=[(len(seg[t]) if t<len(seg) else 0)/3.75+len(json.dumps(r['found'],ensure_ascii=False))/3.75 for t,r in enumerate(A['rounds'])];O.append(dict(rtok=sum(map(len,ix.K))/3.75,ltok=lt,strict0=scores(answer(A['trace']),e['gold'])['strict'],id=e['id'],type=e['type'],q=e['q'],g=g,ti=[tl[j] for j in g],status=A['status'],sub_em=A['sub_em'],strict=A['strict'],nch=len(ix.K),R=R))
json.dump(O,open('rounds.json','w'),ensure_ascii=False);print(len(O),'câu, bỏ',bad,'|',sum(len(o['R']) for o in O),'vòng')
