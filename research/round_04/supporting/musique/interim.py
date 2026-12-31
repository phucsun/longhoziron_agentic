import json,sys,random,collections
from arms import *
from ext2 import score,sim
D={r['id']:r for r in json.load(open('test.json'))};L=[json.loads(l) for l in open('test_x.jsonl')][:int(sys.argv[1])];n=len(L)
XA=[(D[l['id']],goldmix(D[l['id']],l['ext'])) for l in L]
print('n',n,'A: đủ memory %.2f'%(sum(derivable(full(X),r) for r,X in XA)/n))
for f in (.1,.2,.3,.45,.6,.75):
    print('%d%%'%(f*100),{f"{'ghép' if c else 'giữ'}-{p}":'%.2f'%(sum(derivable(run(X,int(f*size(full(X))),c,p),r) for r,X in XA)/n) for p in ('short','long','old') for c in (1,0)})
R=random.Random(0);d=[derivable(run(X,int(.45*size(full(X))),1,'short'),r)-derivable(run(X,int(.45*size(full(X))),0,'short'),r) for r,X in XA]
z=sorted(sum(R.choices(d,k=n))/n for _ in range(4000));print('45%% ghép-short − giữ-short %.3f [%.3f, %.3f] thắng %d thua %d'%(sum(d)/n,z[100],z[3899],d.count(1),d.count(-1)))
# Phần B: trích
H=[];cls=collections.Counter()
for l in L:
    r=D[l['id']];X=[clean(e) for e in l['ext']];s=score(r,X);H.append(s)
    for k,i in enumerate(r['sup']):
        g=r['gold'];es=[e for e in X[i]]
        if s[k]: cls['đúng']+=1
        elif any(sim(e[2],g[k]) and e[0]==k+1 for e in es): cls['đáp án đúng, sai tên đầu']+=1
        elif any(sim(e[2],g[k]) or sim(e[1],g[k]) for e in es): cls['có thực thể đúng, sai bước/vai']+=1
        elif any(e[0]==k+1 for e in es): cls['đúng bước, sai đáp án']+=1
        elif es: cls['chỉ trích bước khác']+=1
        else: cls['không trích gì']+=1
m=sum(map(len,H));print('B: bước đúng %.2f, chuỗi đủ %d/%d'%(sum(map(sum,H))/m,sum(map(all,H)),n));print({k:'%.2f'%(v/m) for k,v in cls.most_common()})
print('B: số bước đúng theo vị trí',['%.2f'%(sum(h[k] for h in H if len(h)>k)/sum(len(h)>k for h in H)) for k in range(4)],'số bước thiếu mỗi câu',sorted(collections.Counter(len(h)-sum(h) for h in H).items()))
print('B: fact nhiễu mỗi đoạn %.1f'%(sum(len(clean(e)) for l in L for i,e in enumerate(l['ext']) if i not in D[l['id']]['sup'])/sum(20-len(D[l['id']]['sup']) for l in L)))
