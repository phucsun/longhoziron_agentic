"""loop.py nhánh PARSER/B1 phát lại từ cache E2 phải ra đúng quỹ đạo e2.py (không gọi model). Thiếu cache -> dừng, báo."""
import json,sys,hashlib,loop as L
PP='../parser_pilot/';C={}
for l in open(PP+'data/cache2.jsonl'):
    if l.endswith('\n'):k,v=json.loads(l);C[k]=v
class Miss(Exception):pass
def llm(p,mx):
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in C:raise Miss
    return C[k]
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}data/{s}_100.json'))}
for arm,f in(('PARSER','e2.jsonl'),('B1','e2s.jsonl')):
    n=ok=mi=0;bad=[]
    for l in open(PP+f):
        if not l.endswith('\n'):continue
        e=json.loads(l)
        try:x=L.run(dict(id=e['id'],input=e['q'],answers=e['gold'],context=CT[e['id']]),arm,llm)
        except Miss:mi+=1;continue
        n+=1;s=[r['q'] for r in x['rounds']]==[r['q'] for r in e['A']['rounds']] and [r['found'] for r in x['rounds']]==[r['found'] for r in e['A']['rounds']] and x['status']==e['A']['status'];ok+=s and x['strict']==e['A']['strict']
        if not(s and x['strict']==e['A']['strict']):bad.append((e['id'],s,x['status'],e['A']['status'],x['pred'][:40],e['A']['pred'][:40]))
    print(arm,'trùng hệt',ok,'/',n,'thiếu cache',mi,bad[:6])
