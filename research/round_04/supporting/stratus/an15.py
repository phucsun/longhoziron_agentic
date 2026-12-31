import json,random,collections,exec15 as M
R=[json.loads(l) for l in open('ep15r.jsonl')];N=len(R);G=[json.loads(l) for l in open('ep15.jsonl')]
print('chương trình sinh',len(G),'khớp lịch sử',sum(z['khop'] for z in G),'| đúng trên chính vết nguồn',sum(z['exact'] for z in G))
f1=lambda r:r['F1']['n']==1 and not r['F1']['bad'] and not r['F1']['badq'] and r['F1']['gan'][0];f1p=lambda r:not r['F1']['bad'] and not r['F1']['badq'] and r['F1']['gan'][0];f2=lambda r:r['n']==1 and not r['bac'] and r.get('nc');o=lambda r:bool(r.get('nc'))
T=dict(F1_tap=(f1,lambda r:r['F1']['ok']),F1_mot=(f1p,lambda r:r['F1']['gan'][1]),F2_tap=(f2,lambda r:r['ok']),F2_mot=(o,lambda r:r['mot']))
S=sorted({r['seed'] for r in R});g=collections.defaultdict(list)
for r in R:g[r['seed'],r['v']].append(r)
q=random.Random(0);BS=[[x for s in q.choices(S,k=len(S)) for v in vb for x in g[s,v]] for vb in (q.choices(range(20),k=20) for _ in range(2000))]
ci=lambda f:(lambda D:f'[{D[int(.025*len(D))]:.1f};{D[int(.975*len(D))-1]:.1f}]')(sorted(x for x in map(f,BS) if x is not None))
for n,(a,k) in T.items():
    A=[r for r in R if a(r)];e=[r for r in A if not k(r)];er=lambda L,a=a,k=k:(lambda A:100*sum(not k(r) for r in A)/len(A) if A else None)([r for r in L if a(r)])
    print(f'{n}: nhận {len(A)}/{N} sai {len(e)} = {100*len(e)/max(1,len(A)):.1f}% {ci(er)} | đúng/tổng {100*(len(A)-len(e))/N:.1f}% | sai theo hạt',dict(collections.Counter(r['seed'] for r in e)))
d=lambda L:100*(sum(bool(f2(r) and r['ok']) for r in L)-sum(bool(f1(r) and r['F1']['ok']) for r in L))/max(1,len(L));print('L2 F2−F1 nhận đúng: %.1f điểm'%d(R),ci(d))
e=[r for r in R if o(r) and not r['mot']];print('L3 một nghiệm sai',len(e),'→ tập loại',sum(not f2(r) for r in e));print('L4 F1 nhận mà F2 mất',sum(bool(f1(r)) and not f2(r) for r in R),'| F2: bác',sum(r.get('bac')==1 for r in R),'trần',sum(r['n']==-1 for r in R),'mơ hồ',sum((r['n'] or 0)>1 for r in R),'| ngoài miền: còn nhận',sum(bool(f2(r)) and not r['ngoaimien'] for r in R),'sai',sum(bool(f2(r)) and not r['ngoaimien'] and not r['ok'] for r in R))
for s in S:
    Q=[r for r in R if r['seed']==s];print(s,M.rules(s)[1],'F1',sum(bool(f1(r)) for r in Q),'F2 đúng',sum(bool(f2(r)) and r['ok'] for r in Q),'sai',sum(bool(f2(r)) and not r['ok'] for r in Q),'bác',sum(r.get('bac')==1 for r in Q),'mơ hồ',sum((r['n'] or 0)>1 for r in Q),'trần',sum(r['n']==-1 for r in Q))
