"""Chỉ CPU, trace E2 nhánh A: câu trích tới lead có mang tên chủ thể (tiêu đề đoạn nguồn, bỏ ngoặc) không?"""
from common import *
from collections import Counter
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
nz=lambda t:set(norm(re.sub(r'\([^)]*\)','',t)).split())
c=Counter();q={0:[],1:[]};rows=[]
for e in E:
    K=chunks(CT[e['id']],lambda s:len(s)/3.75,4096);GP={p.strip() for p in e['gp']};bad=0
    for r in e['A']['rounds']:
        for i,t in enumerate(r['raw']):
            if re.search('[uU]nknown',t): continue
            d=parse_sub(t)
            if not d: continue
            ev=str(d.get('evidence') or '');ps=paras(ev,K[i]);c['finding']+=1
            if not ps: c['không định vị được nguồn']+=1;continue
            w=set(norm(ev+' '+str(d.get('answer'))).split());miss=[p for p in ps if not (nz(p.split('\n')[0])&w)]
            c['định vị được']+=1;c['không có TỪ NÀO của tên chủ thể']+=bool(miss)
            if miss and any(p in GP for p in miss): c['  thuộc đoạn vàng']+=1;bad=1
            if miss and all(not(nz(p.split('\n')[0])&(w|set(norm(r['q']).split()))) for p in miss): c['  và truy vấn cũng không nhắc tên']+=1
            if miss: rows.append((e['id'],r['q'][:60],miss[0].split('\n')[0],ev[:90]))
    q[bad].append(bool(e['A']['sub_em']))
print(len(E),'câu',dict(c));print('câu có finding vàng mất chủ thể: A đúng',sum(q[1]),'/',len(q[1]),'| còn lại',sum(q[0]),'/',len(q[0]))
for x in rows[::max(1,len(rows)//7)]: print('  ',x)
X=E[:95];print({k:(sum(bool(e[k]['sub_em']) for e in X),sum(bool(e[k].get('strict')) for e in X)) for k in('A','F','G','GF')})
