"""Có cần xoay vòng không? Mọi biến thể trên cùng thước: MuSiQue tĩnh 222 bước, và quỹ đạo thật E2/B1. Kèm phản chứng của Codex 55: đáp án gần nhất bị THAY bằng tên đoạn vừa đọc."""
from ent import *
sys.path.insert(0,'../close')
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));B=[]
def V6(q,A,c,ix,S):
    g=bm(ix,q+' '+' '.join(A),S);C=([c] if c else [])+A[::-1];return [g,bm(ix,q+' '+' '.join(A+([c] if c else [])),S),V.entity(C,ix,S,g),V.entity(A[::-1],ix,S,g),V.entity(C[:1],ix,S,g),bm(ix,C[0],S) if C else g]
nm=['chung','chung + đáp án dự kiến','ent (3+2)','ent bỏ đáp án dự kiến','last (3+2)','chỉ 1 đáp án, 5 đoạn']
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=[];A=[]
    for k,h in enumerate(r['hops']):
        j=num.index(int(h['doc']))
        if k and j not in S:B.append([[j in J for J in V6(r['input'],Z,Z[-1],ix,set(S))] for Z in(A,A[:-1]+[ix.P[S[-1]].split('\n')[0]])])
        S.append(j);A.append(h['a'])
for t,n in((0,'đúng'),(1,'đáp án gần nhất bị thay')):print('MuSiQue',n,{m:sum(b[t][i] for b in B) for i,m in enumerate(nm)},'/',len(B))
from common_log import traj,IX,GO
for f in('e2.jsonl','e2s.jsonl'):
    c=[0]*6;n=0
    for i,t in traj(f).items():
        S=set().union(*[x['led'] for x in t['R']]) if t['R'] else set();mi=GO[i]-S
        if t['st']!='answered' or not mi:continue
        n+=1;A=[str(d.get('answer'))[:120] for x in t['R'] for d in x['found'].values() if d.get('answer')];p=t['pred'] if len(t['pred'].split())<=12 else ''
        for k,J in enumerate(V6(t['q'],A,p,IX[i],S)):c[k]+=mi<=set(J)
    print(f,dict(zip(nm,c)),'/',n)
for M in 'QJ':
    o=[x for x in json.load(open(f'name_gap{M}.json')) if x['weak']];print('name_gap',M,'khi có báo thiếu:',len(o),'mục nêu ra kéo được đúng đoạn',sum(x['hit']['gap'] for x in o))
