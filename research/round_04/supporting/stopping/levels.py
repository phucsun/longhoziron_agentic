"""Oracle cũ đo gì? Tách 'đã đủ' thành các nấc. Nhãn vàng, chỉ chẩn đoán. Câu so sánh/yes-no không có chuỗi đáp án trong văn bản nên tách riêng."""
import sys,json,re
from collections import Counter,defaultdict
sys.path[:0]=['../arch_pilot','../parser_pilot'];import os;cw=os.getcwd()
import p8_closed as P8
from run import norm
os.chdir(cw);PP='../parser_pilot'
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
E={(e:=json.loads(l))['id']:e for l in open(PP+'/e2.jsonl')};O=json.load(open('rounds.json'));strip=lambda p:re.sub(r'^Paragraph \d+: ','',p).strip()
def has(G,t): t=f' {norm(t)} ';return any(f' {norm(g)} ' in t for g in G if len(norm(g))>=4 or norm(g).isdigit())   # bỏ bí danh quá ngắn ('in','W') vì khớp bừa
C=Counter();Q=defaultdict(Counter);RA=Counter();rows=[];sang=[]
for o in O:
    e=E[o['id']];ix=P8.IX(CT[o['id']]);P=[strip(b) for _,b in ix.fl];s=set();f=None
    for t,r in enumerate(o['R']):
        s|=set(r['raw'])
        if set(o['g'])<=s: f=t+1;break
    if not f: continue
    cmp=o['type'] in('comparison','bridge_comparison') or norm(str(e['gold'][0])) in('yes','no');gt=has(e['gold'],' '.join(P[j] for j in o['g']))
    ev='';led=set()
    for t,r in enumerate(e['A']['rounds']):
        R=o['R'][t]
        if t>=f:
            if cmp:k='so sánh (không xét được bằng chuỗi)'
            elif has(e['gold'],ev):k='A. lead đã có chuỗi đáp án, vẫn hỏi'
            elif gt:k='B. mảnh trích thiếu đáp án, đoạn nguồn có'
            else:k='C. đoạn vàng không chứa chuỗi đáp án'
            C[k]+=1;Q[k][o['id']]+=1
            S=ix(r['q']);m=max(S) or 1;hit={j for j in range(len(P)) if S[j]>=.7*m}
            if k[0]=='B':
                an=[j for j in o['g'] if has(e['gold'],P[j])];RA['vòng B']+=1;RA['đoạn chứa đáp án đã có mảnh trong sổ']+=any(j in led for j in an);RA['...và nằm trong nhóm điểm ≥0,7 của truy vấn (luật RA trả nguyên đoạn)']+=any(j in led and j in hit for j in an);RA['...là đoạn hạng 1']+=any(j in led and S[j]==m for j in an)
            if k[0]=='B' and not Q['in'][o['id']]: Q['in'][o['id']]=1;an=[j for j in o['g'] if has(e['gold'],P[j])][0];sang.append((o['id'],e['q'][:100],e['gold'][:2],[str(v.get('evidence'))[:200] for x in e['A']['rounds'][:t] for k2,v in x['found'].items() if an in o['R'][t-1]['led'] or 1][-2:],P[an][:260]))
        ev+=' '.join(str(v.get('evidence'))+' '+str(v.get('answer')) for v in r['found'].values())+' ';led|=set(R['led'])
    rows.append((o['id'],f))
n=sum(C.values());print('Vòng oracle cũ gọi là "đã đủ":',n)
for k,v in C.most_common(): print(f'  {k:46s} {v} vòng ({100*v/n:.0f}%), {len(Q[k])} câu, max_iter {sum(E[i]["A"]["status"]=="max_iter" for i in Q[k])}, đúng cuối {sum(E[i]["A"]["strict"] for i in Q[k])}')
print(dict(RA))
for x in sang[:9]: print('\n',*x,sep='\n  ')
json.dump({k:dict(v) for k,v in Q.items()},open('levels.json','w'),ensure_ascii=False)
