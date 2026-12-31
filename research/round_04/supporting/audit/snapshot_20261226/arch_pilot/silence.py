"""Chỉ CPU, thăm dò trên trace E2 nhánh A. Truy vấn rỗng (không chunk nào trả kết quả): tên trong truy vấn có mặt trong tài liệu không?
Không dùng nhãn để phân loại; nhãn chỉ dùng khi đếm sau."""
from common import *
from collections import Counter
E=[json.loads(l) for l in open(P+'/e2.jsonl')];CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
SW={'Who','What','When','Where','Which','The','A','An','Is','Are','Was','Were','Did','Do','How','In','Of','Find','List','Film','Movie','Director'}
def names(q): return [n for n in re.findall(r"(?:[A-Z0-9][\w'’.\-]*)(?:\s+(?:of|the|and|de|von|van|[A-Z0-9][\w'’.\-]*))*",q) if len(re.sub(r'\W','',n))>3 and n not in SW]
def kind(q,doc):
    N=names(q)
    if not N: return 'không có tên riêng'
    h=[' '+norm(n)+' ' in doc for n in N];return 'mọi tên có trong tài liệu' if all(h) else 'không tên nào có' if not any(h) else 'có một phần'
c=Counter();nx={};typ={}
for e in E:
    doc=' '+norm(CT[e['id']])+' ';R=e['A']['rounds'];c['truy vấn']+=len(R)
    for k,r in enumerate(R):
        em=not r['found']
        if not em: continue
        allu=all(re.match(r'\W*unknown',t,re.I) for t in r['raw']);t=kind(r['q'],doc);c['rỗng']+=1;c['rỗng do lỗi xoá']+=not allu;typ[t]=typ.get(t,0)+1
        z=nx.setdefault(t,[0,0]);
        if k+1<len(R): z[1]+=1;z[0]+=bool(R[k+1]['found'])
print(len(E),'câu',dict(c));print('loại im lặng:',typ);print('truy vấn kế tiếp có kết quả:',{k:f'{a}/{b}' for k,(a,b) in nx.items()})
