import json,random,collections
Z=[json.loads(l) for l in open('ep13_conf.jsonl')];r=random.Random(0)
so=lambda z:z['set_own']['n']==1 and not z['set_own']['bad'] and not z['set_own']['badq'];a=lambda z:so(z) and z['set_own']['ok'];b=lambda z:z['own_ok'] and z['ok']
g=collections.defaultdict(list)
for z in Z:g[z['seed'],z['v']].append(z)
S=sorted({z['seed'] for z in Z});D=[]
for _ in range(4000):
    vb=r.choices(range(20),k=20);R=[z for s in r.choices(S,k=10) for v in vb for z in g[s,v]];D.append(100*(sum(map(a,R))-sum(map(b,R)))/len(R))
D.sort();print('nhận-đúng set_own − own_replay: %.1f điểm [%.1f;%.1f] (bootstrap hai chiều cơ chế × vết)'%(100*(sum(map(a,Z))-sum(map(b,Z)))/800,D[100],D[3899]))
for s in S:
    E=[z for z in Z if z['seed']==s];print(s,'set_own',sum(map(a,E)),'own_replay',sum(map(b,E)),'bác cấu trúc',sum(bool(z['set_own']['badq']) for z in E),'mơ hồ',sum(z['set_own']['n']>1 and not z['set_own']['badq'] for z in E),'/80')
