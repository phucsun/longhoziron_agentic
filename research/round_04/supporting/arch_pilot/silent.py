"""Chỉ CPU, chỉ đọc trace E2. (1) Im lặng có thừa không? (2) BM25 chọn chunk giữ được bao nhiêu bằng chứng? (3) Mất mát có khôi phục được không?"""
from common import *
import math
from collections import Counter
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
def bm(q,D):
    T=[norm(d).split() for d in D];df=Counter(w for t in T for w in set(t));N=len(T);L=sum(map(len,T))/N;o=[]
    for t in T:
        c=Counter(t);o.append(sum(math.log(1+(N-df[w]+.5)/(df[w]+.5))*c[w]*2.5/(c[w]+1.5*(.25+.75*len(t)/L)) for w in set(norm(q).split()) if c[w]))
    return o
def split(K): return [re.sub(r'^Paragraph \d+: ','',b).strip() for b in re.split(r'(?:^|\n\n)(?=Paragraph \d+: )',K) if b.strip()]
c=Counter();nc=0;R={'câu hỏi+truy vấn':Counter(),'truy vấn':Counter()};rec=Counter()
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);PP=[split(k) for k in K];GP={p.strip() for p in e['gp']};gc=[bool(GP&set(p)) for p in PP];ever=set();miss={}
    for k,r in enumerate(e['A']['rounds']):
        hit=[]
        for i,t in enumerate(r['raw']):
            un=bool(re.match(r'\W*unknown',t,re.I));g=set() if un else paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i])&GP
            c['gọi']+=1;c['im']+=un;c['im, chunk không có đoạn vàng']+=un and not gc[i];c['im, chunk có đoạn vàng']+=un and gc[i]
            if g: hit.append(i);ever|=g
        for name,q in(('truy vấn',r['q']),('câu hỏi+truy vấn',e['q']+' '+r['q'])):
            S=[max(bm_) for bm_ in [[x for x in y] for y in (lambda sc:[sc[sum(map(len,PP[:i])):sum(map(len,PP[:i+1]))] for i in range(len(PP))])(bm(q,sum(PP,[])))]];O=sorted(range(len(K)),key=lambda i:-S[i])
            for i in hit:
                R[name]['n']+=1
                for f in(1,2,3): R[name][f]+=i in O[:f]
    c['đoạn vàng']+=len(GP);c['đoạn vàng từng được trích']+=len(ever);nc+=len(K);c['câu']+=1
print(dict(c),'chunk/câu %.1f'%(nc/len(E)))
for n,r in R.items(): print('BM25',n,{f'giữ top-{f}':f"{100*r[f]/r['n']:.0f}%" for f in(1,2,3)},'n',r['n'])
